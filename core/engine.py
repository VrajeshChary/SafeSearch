"""Local CSV processing. Locations are positional, including duplicate headings."""

import codecs
import csv
import io
import re
from dataclasses import dataclass

import pandas as pd


@dataclass
class Sheet:
    data: pd.DataFrame
    delimiter: str
    encoding: str
    formulas: int


def delimiter(text: str) -> str:
    """Ignore separators inside quoted fields, including multiline headers."""
    quoted = False
    options: list[str] = []
    for ch in text:
        if ch == '"':
            quoted = not quoted
        elif not quoted and ch in "\r\n":
            break
        elif not quoted and ch in ",;\t" and ch not in options:
            options.append(ch)
    if len(options) > 1:
        for candidate in options:
            reader = csv.reader(
                io.StringIO(text, newline=""), delimiter=candidate, strict=True
            )
            try:
                width = len(next(reader))
                if width > 1 and all(len(row) == width for row in reader):
                    return candidate
            except (csv.Error, StopIteration):
                continue
    return options[0] if options else ","


def read(raw: bytes) -> Sheet:
    if not raw or len(raw) > 10 * 1024**2:
        raise ValueError("Choose a nonempty CSV up to 10 MB.")
    enc = "utf-8"
    bom = b""
    for marker, encoding in (
        (codecs.BOM_UTF8, "utf-8-sig"),
        (codecs.BOM_UTF16_LE, "utf-16-le"),
        (codecs.BOM_UTF16_BE, "utf-16-be"),
    ):
        if raw.startswith(marker):
            enc = encoding
            if enc != "utf-8-sig":
                bom = marker
            break
    try:
        s = raw[len(bom) :].decode(enc)
    except UnicodeError:
        raise ValueError("Save the CSV as UTF-8 and try again.") from None
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", s):
        raise ValueError("Binary or control characters found. Use plain CSV.")
    sep = delimiter(s)
    rows = []
    reader = csv.reader(io.StringIO(s, newline=""), delimiter=sep, strict=True)
    formulas = 0
    try:
        head = next(reader, [])
        if not head or any(not t.strip() for t in head):
            raise ValueError("Add a nonempty heading for each column.")
        if len(head) > 500:
            raise ValueError("Limit the file to 500 columns.")
        for i, row in enumerate(reader, 2):
            if len(row) != len(head):
                raise ValueError(
                    f"Record {i} has {len(row)} fields. Expected {len(head)}. Check separators and blank rows."
                )
            if i > 100001 or len(head) * (i - 1) > 1000000:
                raise ValueError(
                    "Limit input to 100,000 records and one million cells."
                )
            formulas += sum(x.lstrip().startswith(("=", "+", "-", "@")) for x in row)
            rows.append(row)
    except csv.Error:
        raise ValueError(
            f"Check quotes or field length near line {reader.line_num}."
        ) from None
    return Sheet(
        pd.DataFrame(rows, columns=head, dtype=object),
        sep,
        enc,
        formulas + sum(x.lstrip().startswith(("=", "+", "-", "@")) for x in head),
    )


@dataclass(frozen=True)
class Match:
    row: int
    col: int
    start: int
    end: int
    kind: str
    review: bool
    reason: str


LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
PATTERNS = {
    "Email": re.compile(
        rf"(?<![\w.+@-])[a-z0-9_%+-]+(?:\.[a-z0-9_%+-]+)*@(?:{LABEL}\.)+[a-z]{{2,63}}(?![\w@-]|\.\w)",
        re.IGNORECASE | re.ASCII,
    ),
    "PAN": re.compile(r"(?<!\w)[A-Z]{5}[0-9]{4}[A-Z](?!\w)", re.IGNORECASE | re.ASCII),
    "Aadhaar-style": re.compile(
        r"(?<![a-zA-Z0-9])[2-9][0-9]{3}(?:[ -]?[0-9]{4}){2}(?![a-zA-Z0-9])"
    ),
    "Mobile": re.compile(
        r"(?<![a-zA-Z0-9+])(?:\+?91[ -]?)?[6-9](?:[ -]?[0-9]){9}(?![a-zA-Z0-9])"
    ),
}
CONFLICT = re.compile(
    r"order|invoice|transaction|tracking|product|serial|roll|student.?id|reference|quantity|price|score|^marks"
)


def scan(sheet: Sheet) -> list[Match]:
    """Prefer complete email and ID spans over contained number patterns."""
    found = []
    headers = [str(x).lower() for x in sheet.data.columns]
    for i, row in enumerate(sheet.data.itertuples(index=False, name=None)):
        for j, value in enumerate(row):
            if not value:
                continue
            occupied = bytearray(len(value))
            for kind, pattern in PATTERNS.items():
                if kind == "Email" and "@" not in value:
                    continue
                for m in pattern.finditer(value):
                    a, b = m.span()
                    if kind in ("Mobile", "Aadhaar-style") and (
                        re.search(r"[0-9]-$", value[max(0, a - 2) : a])
                        or re.match(r"-[0-9]", value[b : b + 2])
                    ):
                        continue
                    header = headers[j]
                    if (
                        kind == "Aadhaar-style"
                        and re.fullmatch(r"91[6-9][0-9]{9}", re.sub("[ -]", "", m[0]))
                        and (
                            re.search("mobile|phone|contact", header)
                            or value[max(0, a - 1) : a] == "+"
                        )
                    ):
                        continue
                    if any(occupied[a:b]):
                        continue
                    occupied[a:b] = b"1" * (b - a)
                    ambiguous = kind in ("Mobile", "Aadhaar-style") and bool(
                        CONFLICT.search(header)
                    )
                    if kind == "Aadhaar-style" and not re.search(
                        "aadhaar|aadhar|uid|identity", header
                    ):
                        ambiguous = True

                    reason = f"{kind} format" + (
                        " · ambiguous numeric context"
                        if ambiguous
                        else " · pattern match"
                    )
                    if (
                        kind == "PAN"
                        and m[0].startswith("XXXXX")
                        and m[0].endswith("X")
                    ):
                        ambiguous = True
                        reason = "PAN format · possibly already masked"
                    found.append(Match(i, j, a, b, kind, ambiguous, reason))
                    if len(found) > 20000:
                        raise ValueError(
                            "More than 20,000 findings. Split the CSV and try again."
                        )
    return found


def mask(value: str, kind: str, full: bool = False) -> str:
    if full:
        return "[REDACTED]"
    if kind == "Email":
        user, domain = value.split("@")
        alias = user[:1] + "X" * (len(user) - 1) if len(user) > 1 else "X"
        return (alias if alias != user else "[hidden]") + "@" + domain
    if kind == "PAN":
        alias = "XXXXX" + value[5:9] + "X"
        return alias if alias != value else "[REDACTED]"
    digits = sum(c in "0123456789" for c in value)
    return re.sub("[0-9]", "X", value, count=digits - 4)


def transform(sheet: Sheet, selected: list[Match], full: bool = False) -> pd.DataFrame:
    """Use original offsets from right to left to keep earlier spans stable."""
    data = sheet.data.copy()
    groups: dict[tuple[int, int], list[Match]] = {}
    for f in selected:
        groups.setdefault((f.row, f.col), []).append(f)
    for key, items in groups.items():
        v = data.iat[key]
        for f in sorted(items, key=lambda t: -t.start):
            v = v[: f.start] + mask(v[f.start : f.end], f.kind, full) + v[f.end :]
        data.iat[key] = v
    return data


def encode(sheet: Sheet, data: pd.DataFrame) -> bytes:
    # Retain quoting when a heading contains another candidate separator.
    quoting = (
        csv.QUOTE_ALL
        if any(re.search("[,;\t]", h) for h in data.columns)
        else csv.QUOTE_MINIMAL
    )
    csv_bytes = data.to_csv(
        index=False, sep=sheet.delimiter, quoting=quoting, lineterminator="\r\n"
    ).encode(sheet.encoding)
    if sheet.encoding == "utf-16-le":
        return codecs.BOM_UTF16_LE + csv_bytes
    if sheet.encoding == "utf-16-be":
        return codecs.BOM_UTF16_BE + csv_bytes
    return csv_bytes


def verify(
    sheet: Sheet, raw: bytes, selected: list[Match], full: bool = False
) -> tuple[Sheet, list[Match]]:
    """Rebuild expected cells independently of the replacement order."""
    out = read(raw)
    if out.data.shape != sheet.data.shape or not out.data.columns.equals(
        sheet.data.columns
    ):
        raise ValueError("Structure check failed.")
    groups: dict[tuple[int, int], list[Match]] = {}
    for f in selected:
        groups.setdefault((f.row, f.col), []).append(f)
    after = out.data.to_numpy(copy=False)
    for i, row in enumerate(sheet.data.itertuples(index=False, name=None)):
        for j, v in enumerate(row):
            pos = 0
            chunks: list[str] = []
            for f in sorted(groups.get((i, j), ()), key=lambda t: t.start):
                part = v[f.start : f.end]
                replacement = mask(part, f.kind, full)
                if replacement == part or f.start < pos:
                    raise ValueError(
                        "Mask unchanged or overlapping. Try full redaction."
                    )
                chunks.extend((v[pos : f.start], replacement))
                pos = f.end
            if "".join(chunks) + v[pos:] != after[i, j]:
                raise ValueError("Content verification failed. Export stopped.")
    return out, scan(out)
