"""CSV dialect regressions inspired by RFC 4180 and csv-spectrum."""

import codecs
import csv
import io

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from core.engine import encode, read, scan, transform, verify


@pytest.mark.parametrize(
    ("bom", "codec"),
    [(codecs.BOM_UTF16_LE, "utf-16-le"), (codecs.BOM_UTF16_BE, "utf-16-be")],
)
def test_utf16_tab_export(bom, codec):
    raw = (
        bom
        + '名\tNote\tCode\r\n"美🌏"\t"line\r\n""quoted"";box+42@example.net"\t00007'.encode(
            codec
        )
    )
    source = read(raw)
    hits = scan(source)
    assert len(hits) == 1
    result = encode(source, transform(source, hits, full=True))
    verify(source, result, hits, full=True)
    assert result.startswith(bom)
    assert list(
        csv.reader(io.StringIO(result.decode("utf-16"), newline=""), delimiter="\t")
    ) == [
        ["名", "Note", "Code"],
        ["美🌏", 'line\r\n"quoted";[REDACTED]', "00007"],
    ]


def test_late_disambiguation():
    raw = (
        b"Key,label;Notes\r\n"
        + b"001,old;spare\r\n" * 12
        + b'009;"note; box+42@example.net"\r\n'
    )
    source = read(raw)
    assert source.delimiter == ";"
    assert source.data.iloc[-1].tolist() == ["009", "note; box+42@example.net"]
    hits = scan(source)
    assert len(hits) == 1
    result = encode(source, transform(source, hits, full=True))
    checked, _ = verify(source, result, hits, full=True)
    assert checked.data.iloc[-1].tolist() == ["009", "note; [REDACTED]"]


def test_short_email_expands_under_full_redaction():
    raw = b"Email\na@b.co\r\n"
    source = read(raw)
    hits = scan(source)
    result = encode(source, transform(source, hits, full=True))
    assert len(result) > len(raw)
    assert verify(source, result, hits, full=True)[0].data.iat[0, 0] == "[REDACTED]"


@settings(max_examples=80, derandomize=True)
@given(
    st.sampled_from([",", ";", "\t"]),
    st.sampled_from(["utf-8", "utf-8-sig", "utf-16"]),
    st.text(alphabet='乙é🌏",;\t\r\n010', max_size=100),
)
def test_nested_csv_round_trip(sep, encoding, note):
    rows = [
        ["000 ID", "Nested\r\nheader", "Nested\r\nheader", "Contact"],
        ["000012", note, '{"values": ["a,b", null]}', "x+42@example.org"],
        ["000013", "", note, "keep@example.net"],
    ]
    buffer = io.StringIO(newline="")
    csv.writer(buffer, delimiter=sep).writerows(rows)
    source = read(buffer.getvalue().encode(encoding))
    targets = [m for m in scan(source) if m.row == 0 and m.col == 3]
    assert len(targets) == 1
    output = encode(source, transform(source, targets, full=True))
    verify(source, output, targets, full=True)
    rows[1][3] = "[REDACTED]"
    decoded = output.decode(encoding)
    assert list(csv.reader(io.StringIO(decoded, newline=""), delimiter=sep)) == rows
