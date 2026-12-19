"""Group B. Reduced cases from exploratory round trips."""

import pytest

from core.engine import encode, read, scan, transform, verify


@pytest.mark.parametrize(
    "raw,want",
    [
        (b"Phone\n789-123-45-67", "XXX-XXX-45-67"),
        (b'"Group;name",Phone\nok,7843210987', "XXXXXX0987"),
        (b'"Group,name";Phone\nok;7843210987', "XXXXXX0987"),
    ],
)
def test_roundtrip(raw, want):
    s = read(raw)
    hits = scan(s)
    out, _ = verify(s, encode(s, transform(s, hits)), hits)
    assert out.data.iat[0, -1] == want


@pytest.mark.parametrize(
    "value", ["78564-32109-8", "12-7896543219", "2345-6732-1245-8901"]
)
def test_long_identifier(value):
    assert not scan(read(("Code\n" + value).encode()))


def test_literal_comma_in_semicolon_header():
    s = read(b"Record,code;Label;Phone\n007;test;7543982100")
    assert s.delimiter == ";" and s.data.shape == (1, 3)


def test_masked_pan_review():
    assert scan(read(b"PAN\nXXXXX6354X"))[0].review
