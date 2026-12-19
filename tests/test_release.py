"""Independent literal expectations and bounded round trips."""

import csv
import io

import pytest

from core.engine import encode, mask, read, scan, transform, verify


def test_quoted_delimiter():
    s = read(b'"Department, unit";Mail\nCSE;a@example.org')
    assert list(s.data.columns) == ["Department, unit", "Mail"]


def test_pan_already_like_mask():
    assert mask("XXXXX1234X", "PAN") != "XXXXX1234X"


def test_degenerate_email():
    assert mask("X@example.net", "Email") == "[hidden]@example.net"


def test_structural_tamper():
    with pytest.raises(ValueError, match="Structure"):
        verify(read(b"Name\nAnn"), b"Other\nAnn", [])


@pytest.mark.parametrize(
    "raw",
    [
        b"a," * 500 + b"b",
        b"x\n" + b"0\n" * 100001,
        b"x\n" + b"a" * 140000,
        b"x\n" + b"9876543210\n" * 20001,
    ],
)
def test_limits(raw):
    with pytest.raises(ValueError):
        scan(read(raw))


def test_blank_preservation():
    s = read(b"contact,memo\n,NA\n,")
    assert scan(s) == []
    assert s.data.equals(verify(s, encode(s, s.data), [])[0].data)


def test_end_to_end():
    raw = 'Key,Comment,Invoice ID\n0001,"లేఖ contact joe@example.org and joe@example.org",9876543210'.encode()
    s = read(raw)
    _a, b, c = scan(s)
    assert c.review
    out = encode(s, transform(s, [b]))
    assert list(csv.reader(io.StringIO(out.decode())))[1] == [
        "0001",
        "లేఖ contact joe@example.org and jXX@example.org",
        "9876543210",
    ]
    assert s.data.equals(read(raw).data)
    assert len(verify(s, out, [b])[1]) == 3
    with pytest.raises(ValueError, match="overlapping"):
        verify(s, out, [b, b])


def test_prefix_on_grouped_number():
    s = read(b"Mobile\n+919876 5432 10")
    assert [m.kind for m in scan(s)] == ["Mobile"]
