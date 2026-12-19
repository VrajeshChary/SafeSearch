import csv
import io

from hypothesis import given, settings
from hypothesis import strategies as st

from core.engine import encode, read, scan, transform, verify


@given(
    st.text(alphabet='abcdeféఈ😺,", \n\r%+123', max_size=90),
    st.booleans(),
    st.booleans(),
)
@settings(max_examples=60, derandomize=True)
def test_duplicate_match(prefix, first, second):
    source = io.StringIO(newline="")
    csv.writer(source).writerows([["A", "A"], [prefix, "a@b.org | a@b.org"]])
    s = read(source.getvalue().encode())
    hits = [f for f in scan(s) if f.col == 1]
    assert len(hits) == 2
    picked = [f for f, flag in zip(hits, [first, second]) if flag]
    result = encode(s, transform(s, picked, True))
    checked, _ = verify(s, result, picked, True)
    assert checked.data.iat[0, 0] == prefix
    assert checked.data.iat[0, 1] == " | ".join(
        "[REDACTED]" if flag else "a@b.org" for flag in [first, second]
    )
    assert s.data.iat[0, 1] == "a@b.org | a@b.org"
