package p4;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStreamReader;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.FileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.io.DoubleWritable;
import org.apache.hadoop.io.IntWritable;
import org.apache.hadoop.io.LongWritable;
import org.apache.hadoop.io.NullWritable;
import org.apache.hadoop.io.Text;
import org.apache.hadoop.mapreduce.Counter;
import org.apache.hadoop.mapreduce.CounterGroup;
import org.apache.hadoop.mapreduce.Job;
import org.apache.hadoop.mapreduce.JobCounter;
import org.apache.hadoop.mapreduce.Mapper;
import org.apache.hadoop.mapreduce.Reducer;
import org.apache.hadoop.mapreduce.TaskCounter;
import org.apache.hadoop.mapreduce.lib.input.FileInputFormat;
import org.apache.hadoop.mapreduce.lib.input.TextInputFormat;
import org.apache.hadoop.mapreduce.lib.output.FileOutputFormat;
import org.apache.hadoop.mapreduce.lib.output.TextOutputFormat;

/**
 * Job A: average rating and rating count per movie, joined with movie metadata.
 *
 * Input : ratings.csv (header skipped), cache file movies.csv for the join.
 * Output: CSV lines "movieId,title,genres,rating_count,rating_sum,avg_rating".
 *
 * Run: hadoop jar movielens-mr.jar p4.MovieStats <ratings-path> <output-path>
 *      [movies-metadata-path]   (default /user/p4/raw/movies.csv)
 */
public final class MovieStats {

    static final String DEFAULT_MOVIES_PATH = "/user/p4/raw/movies.csv";

    private MovieStats() {
    }

    /** Parse one CSV record honoring double quotes (RFC 4180 subset). */
    static String[] parseCsv(String line) {
        java.util.ArrayList<String> fields = new java.util.ArrayList<String>();
        StringBuilder cur = new StringBuilder();
        boolean inQuotes = false;
        for (int i = 0; i < line.length(); i++) {
            char c = line.charAt(i);
            if (inQuotes) {
                if (c == '"') {
                    if (i + 1 < line.length() && line.charAt(i + 1) == '"') {
                        cur.append('"');
                        i++;
                    } else {
                        inQuotes = false;
                    }
                } else {
                    cur.append(c);
                }
            } else if (c == '"') {
                inQuotes = true;
            } else if (c == ',') {
                fields.add(cur.toString());
                cur.setLength(0);
            } else {
                cur.append(c);
            }
        }
        fields.add(cur.toString());
        return fields.toArray(new String[0]);
    }

    /** Quote a CSV field when it contains a comma, quote or newline. */
    static String csvQuote(String s) {
        if (s == null) {
            return "";
        }
        if (s.indexOf(',') >= 0 || s.indexOf('"') >= 0 || s.indexOf('\n') >= 0) {
            return '"' + s.replace("\"", "\"\"") + '"';
        }
        return s;
    }

    public static class StatsMapper
            extends Mapper<LongWritable, Text, IntWritable, DoubleWritable> {

        private final IntWritable movieId = new IntWritable();
        private final DoubleWritable rating = new DoubleWritable();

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
                double rt = Double.parseDouble(parts[2].trim());
                long ts = Long.parseLong(parts[3].trim());
                if (uid <= 0 || mid <= 0 || ts < 0 || rt < 0.5 || rt > 5.0) {
                    context.getCounter("P4", "INVALID_RATINGS").increment(1);
                    return;
                }
                movieId.set(mid);
                rating.set(rt);
                context.write(movieId, rating);
            } catch (NumberFormatException e) {
                context.getCounter("P4", "MALFORMED_RATINGS").increment(1);
            }
        }
    }

    public static class StatsReducer
            extends Reducer<IntWritable, DoubleWritable, NullWritable, Text> {

        private final Map<Integer, String[]> meta = new HashMap<Integer, String[]>();
        private final Text out = new Text();

        @Override
        protected void setup(Context context) throws IOException {
            String moviesPath = context.getConfiguration().get("p4.movies.path", DEFAULT_MOVIES_PATH);
            // 1) Distributed-cache localized file (task working directory)
            File local = new File(new Path(moviesPath).getName());
            if (local.exists()) {
                loadMovies(new FileInputStream(local), context, "distributed-cache");
                return;
            }
            // 2) Fallback: read directly from HDFS
            Configuration conf = context.getConfiguration();
            FileSystem fs = FileSystem.get(new Path(moviesPath).toUri(), conf);
            loadMovies(fs.open(new Path(moviesPath)), context, "hdfs");
        }

        private void loadMovies(java.io.InputStream in, Context context, String source)
                throws IOException {
            BufferedReader reader = new BufferedReader(
                    new InputStreamReader(in, StandardCharsets.UTF_8));
            try {
                String line = reader.readLine(); // header: movieId,title,genres
                int rows = 0;
                while ((line = reader.readLine()) != null) {
                    if (line.isEmpty()) {
                        continue;
                    }
                    String[] f = parseCsv(line);
                    if (f.length < 3) {
                        continue;
                    }
                    try {
                        meta.put(Integer.parseInt(f[0].trim()), new String[] {f[1], f[2]});
                        rows++;
                    } catch (NumberFormatException ignored) {
                        // skip invalid movieId
                    }
                }
            } finally {
                reader.close();
            }
            context.getCounter("P4", "MOVIES_LOADED").increment(meta.size());
            context.getCounter("P4", "MOVIES_SOURCE_" + source.toUpperCase().replace('-', '_'))
                    .increment(1);
        }

        @Override
        public void reduce(IntWritable movieId, Iterable<DoubleWritable> ratings, Context context)
                throws IOException, InterruptedException {
            int count = 0;
            double sum = 0.0;
            for (DoubleWritable r : ratings) {
                sum += r.get();
                count++;
            }
            if (count == 0) {
                return;
            }
            double avg = sum / count;
            String[] m = meta.get(movieId.get());
            String title = m != null ? m[0] : "";
            String genres = m != null ? m[1] : "";
            String line = String.format(Locale.US, "%d,%s,%s,%d,%.1f,%.4f",
                    movieId.get(), csvQuote(title), genres, count, sum, avg);
            out.set(line);
            context.write(NullWritable.get(), out);
        }
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 2 || args.length > 3) {
            System.err.println(
                    "Usage: p4.MovieStats <ratings-input> <output> [movies-metadata-path]");
            System.exit(2);
        }
        Configuration conf = new Configuration();
        if (args.length == 3) {
            conf.set("p4.movies.path", args[2]);
        }
        Job job = Job.getInstance(conf, "p4-movie-stats");
        job.setJarByClass(MovieStats.class);
        job.setMapperClass(StatsMapper.class);
        job.setReducerClass(StatsReducer.class);
        job.setNumReduceTasks(1);
        job.setMapOutputKeyClass(IntWritable.class);
        job.setMapOutputValueClass(DoubleWritable.class);
        job.setOutputKeyClass(NullWritable.class);
        job.setOutputValueClass(Text.class);
        job.setInputFormatClass(TextInputFormat.class);
        job.setOutputFormatClass(TextOutputFormat.class);
        job.addCacheFile(new URI(job.getConfiguration().get("p4.movies.path", DEFAULT_MOVIES_PATH)));

        FileInputFormat.addInputPath(job, new Path(args[0]));
        FileOutputFormat.setOutputPath(job, new Path(args[1]));

        long t0 = System.currentTimeMillis();
        boolean ok = job.waitForCompletion(true);
        long elapsed = System.currentTimeMillis() - t0;

        Counter launchedMaps = job.getCounters().findCounter(JobCounter.TOTAL_LAUNCHED_MAPS);
        Counter launchedReds = job.getCounters().findCounter(JobCounter.TOTAL_LAUNCHED_REDUCES);
        Counter inputRecords = job.getCounters().findCounter(TaskCounter.MAP_INPUT_RECORDS);
        Counter mapInputBytes = job.getCounters().findCounter(TaskCounter.SPLIT_RAW_BYTES);
        System.out.println("P4_STATS_RESULT input=" + args[0]
                + " success=" + ok
                + " maps=" + launchedMaps.getValue()
                + " reduces=" + launchedReds.getValue()
                + " map_input_records=" + inputRecords.getValue()
                + " map_input_bytes=" + mapInputBytes.getValue()
                + " elapsed_ms=" + elapsed);
        System.exit(ok ? 0 : 1);
    }
}
