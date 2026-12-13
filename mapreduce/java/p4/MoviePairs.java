package p4;

import java.io.IOException;
import java.util.Iterator;
import java.util.TreeSet;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Counter;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.JobCounter;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.TaskCounter;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.input.TextInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.mapreduce.lib.output.TextOutputFormat;
import org.apache.hadoop.mapreduce.lib.reduce.IntSumReducer;

/**
 * Job B: movie co-occurrence ("people who liked this also liked").
 *
 * Stage 1 (per user): filter ratings >= 4.0, dedupe movie IDs, emit all
 *                     unordered pairs (movieA < movieB) with count 1.
 * Stage 2 (aggregate): sum pair counts across users.
 *
 * Input : ratings.csv
 * Output: CSV lines "movieA,movieB,cooccurrence_count"
 *
 * Run: hadoop jar movielens-mr.jar p4.MoviePairs <ratings-input> <output>
 */
public final class MoviePairs {

    static final float MIN_RATING = 4.0f;

    private MoviePairs() {
    }

    public static class PairMap
            extends Mapper<LongWritable, Text, IntWritable, IntWritable> {

        private final IntWritable user = new IntWritable();
        private final IntWritable movie = new IntWritable();

        @Override
        public void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (line.isEmpty() || line.startsWith("userId,")) {
                return;
            }
            String[] parts = line.split(",", 4);
            if (parts.length < 4) {
                context.getCounter("P4", "MALFORMED_RATINGS").increment(1);
                return;
            }
            try {
                int uid = Integer.parseInt(parts[0].trim());
                int mid = Integer.parseInt(parts[1].trim());
                float rt = Float.parseFloat(parts[2].trim());
                if (uid <= 0 || mid <= 0) {
                    context.getCounter("P4", "INVALID_RATINGS").increment(1);
                    return;
                }
                if (rt >= MIN_RATING) {
                    user.set(uid);
                    movie.set(mid);
                    context.write(user, movie);
                    context.getCounter("P4", "LIKED_RATINGS").increment(1);
                } else {
                    context.getCounter("P4", "SKIPPED_BELOW_4").increment(1);
                }
            } catch (NumberFormatException e) {
                context.getCounter("P4", "MALFORMED_RATINGS").increment(1);
            }
        }
    }

    /** Groups liked movies per user, dedupes, emits unordered pairs with count 1. */
    public static class PairGenReducer
            extends Reducer<IntWritable, IntWritable, Text, IntWritable> {

        private final Text pairKey = new Text();
        private final IntWritable one = new IntWritable(1);

        @Override
        public void reduce(IntWritable userId, Iterable<IntWritable> movies, Context context)
                throws IOException, InterruptedException {
            TreeSet<Integer> distinct = new TreeSet<Integer>();
            for (IntWritable m : movies) {
                distinct.add(m.get());
            }
            int n = distinct.size();
            if (n > 1) {
                context.getCounter("P4", "USERS_WITH_2PLUS_LIKES").increment(1);
            } else {
                context.getCounter("P4", "USERS_WITH_0_OR_1_LIKE").increment(1);
            }
            Integer[] arr = distinct.toArray(new Integer[0]);
            for (int i = 0; i < arr.length; i++) {
                for (int j = i + 1; j < arr.length; j++) {
                    // TreeSet already sorted -> arr[i] < arr[j] strictly
                    pairKey.set(arr[i] + "," + arr[j]);
                    context.write(pairKey, one);
                }
            }
            context.getCounter("P4", "DISTINCT_LIKED_MOVIES").increment(arr.length);
        }
    }

    /** Identity mapper for the aggregation stage. */
    public static class PairPassMapper
            extends Mapper<LongWritable, Text, Text, IntWritable> {

        private final Text outKey = new Text();
        private final IntWritable outVal = new IntWritable();

        @Override
        public void map(LongWritable key, Text value, Context context)
                throws IOException, InterruptedException {
            String line = value.toString();
            if (line.isEmpty()) {
                return;
            }
            int tab = line.lastIndexOf('\t');
            if (tab < 0) {
                return;
            }
            outKey.set(line.substring(0, tab));
            try {
                outVal.set(Integer.parseInt(line.substring(tab + 1)));
                context.write(outKey, outVal);
            } catch (NumberFormatException ignored) {
                // skip malformed
            }
        }
    }

    /** Sums pair counts and writes final CSV "movieA,movieB,count". */
    public static class PairSumReducer
            extends Reducer<Text, IntWritable, NullWritable, Text> {

        private final Text out = new Text();

        @Override
        public void reduce(Text pair, Iterable<IntWritable> counts, Context context)
                throws IOException, InterruptedException {
            int sum = 0;
            for (IntWritable c : counts) {
                sum += c.get();
            }
            out.set(pair.toString() + "," + sum);
            context.write(NullWritable.get(), out);
            context.getCounter("P4", "PAIRS_AGGREGATED").increment(1);
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("Usage: p4.MoviePairs <ratings-input> <output>");
            System.exit(2);
        }
        Path input = new Path(args[0]);
        Path output = new Path(args[1]);
        Path stage1 = new Path(output.getParent(), output.getName() + "_stage1");

        // ---- Stage 1: per-user pair generation ----
        Configuration conf1 = new Configuration();
        Job job1 = Job.getInstance(conf1, "p4-movie-pairs-stage1");
        job1.setJarByClass(MoviePairs.class);
        job1.setMapperClass(PairMap.class);
        job1.setReducerClass(PairGenReducer.class);
        job1.setNumReduceTasks(1);
        job1.setMapOutputKeyClass(IntWritable.class);
        job1.setMapOutputValueClass(IntWritable.class);
        job1.setOutputKeyClass(Text.class);
        job1.setOutputValueClass(IntWritable.class);
        job1.setInputFormatClass(TextInputFormat.class);
        job1.setOutputFormatClass(TextOutputFormat.class);
        FileInputFormat.addInputPath(job1, input);
        FileOutputFormat.setOutputPath(job1, stage1);

        long t0 = System.currentTimeMillis();
        boolean ok1 = job1.waitForCompletion(true);
        long elapsed1 = System.currentTimeMillis() - t0;
        System.out.println("P4_PAIRS_STAGE1 success=" + ok1
                + " maps=" + job1.getCounters().findCounter(JobCounter.TOTAL_LAUNCHED_MAPS).getValue()
                + " map_input_records=" + job1.getCounters().findCounter(TaskCounter.MAP_INPUT_RECORDS).getValue()
                + " elapsed_ms=" + elapsed1);
        if (!ok1) {
            System.exit(1);
        }

        // ---- Stage 2: aggregate pair counts ----
        Job job2 = Job.getInstance(new Configuration(), "p4-movie-pairs-stage2");
        job2.setJarByClass(MoviePairs.class);
        job2.setMapperClass(PairPassMapper.class);
        job2.setCombinerClass(IntSumReducer.class);
        job2.setReducerClass(PairSumReducer.class);
        job2.setNumReduceTasks(1);
        job2.setMapOutputKeyClass(Text.class);
        job2.setMapOutputValueClass(IntWritable.class);
        job2.setOutputKeyClass(NullWritable.class);
        job2.setOutputValueClass(Text.class);
        job2.setInputFormatClass(TextInputFormat.class);
        job2.setOutputFormatClass(TextOutputFormat.class);
        FileInputFormat.addInputPath(job2, stage1);
        FileOutputFormat.setOutputPath(job2, output);

        long t1 = System.currentTimeMillis();
        boolean ok2 = job2.waitForCompletion(true);
        long elapsed2 = System.currentTimeMillis() - t1;
        Counter pairsAgg = job2.getCounters().findCounter("P4", "PAIRS_AGGREGATED");
        System.out.println("P4_PAIRS_STAGE2 success=" + ok2
                + " maps=" + job2.getCounters().findCounter(JobCounter.TOTAL_LAUNCHED_MAPS).getValue()
                + " pairs_aggregated=" + pairsAgg.getValue()
                + " elapsed_ms=" + elapsed2);
        System.exit(ok2 ? 0 : 1);
    }
}
