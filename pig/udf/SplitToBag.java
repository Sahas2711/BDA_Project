package p4;

import java.io.IOException;
import java.util.regex.Pattern;

import org.apache.pig.EvalFunc;
import org.apache.pig.data.BagFactory;
import org.apache.pig.data.DataBag;
import org.apache.pig.data.Tuple;
import org.apache.pig.data.TupleFactory;

/**
 * Pig UDF: SplitToBag(input, delimiter) -> DataBag of 1-field tuples.
 *
 * Explodes a delimited string into a bag suitable for FLATTEN without the
 * arity ambiguity of FLATTEN(STRSPLIT(...)) (which misaligns sibling fields
 * when the split yields more than one token).
 *
 * Usage:  FLATTEN(p4.SplitToBag(genres, '|')) AS genre:chararray
 */
public class SplitToBag extends EvalFunc<DataBag> {

    private static final TupleFactory TF = TupleFactory.getInstance();
    private static final BagFactory BF = BagFactory.getInstance();

    @Override
    public DataBag exec(Tuple input) throws IOException {
        DataBag bag = BF.newDefaultBag();
        if (input == null || input.size() == 0) {
            return bag;
        }
        Object value = input.get(0);
        if (value == null) {
            return bag;
        }
        String delim = "|";
        if (input.size() > 1 && input.get(1) != null) {
            delim = input.get(1).toString();
        }
        String text = value.toString();
        for (String part : text.split(Pattern.quote(delim))) {
            Tuple t = TF.newTuple(1);
            t.set(0, part);
            bag.add(t);
        }
        return bag;
    }
}
