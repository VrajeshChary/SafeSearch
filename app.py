import logging
import re
import time
import uuid
from collections import Counter
from pathlib import Path

import numpy as np
import streamlit as st

from core.engine import encode, mask, read, scan, transform, verify

st.set_page_config(
    page_title="SafeShare · CSV privacy", page_icon=":material/shield:", layout="wide"
)
st.markdown(
    """<style>
.block-container{max-width:1130px;padding-top:2.3rem}
[data-testid=stHeader]{background:transparent;height:1.8rem;visibility:hidden}
[data-testid=stMetric]{background:white;border:1px solid #dce4ef;padding:10px 18px;border-radius:14px}
[data-testid=stMetricValue]{font-weight:650;font-size:1.55rem}
h1,h2,h3{letter-spacing:-.035em}
.brand{font-size:23px;font-weight:750;letter-spacing:-1px;color:#10254c}
.brand span{color:#155eef}
.local{color:#086656;font-size:14px;font-weight:600}
[data-testid=stFileUploaderDropzone]{display:flex;align-items:center;gap:.75rem;min-height:0;padding:.875rem;background:#edf4ff;border:1px dashed #96b8ed}
[data-testid=stFileUploaderDropzoneInstructions]{margin:0}
[data-testid=stVerticalBlockBorderWrapper]{background:white}
[data-testid=stColumn]{min-width:0}
h1{overflow-wrap:anywhere}
@media (max-width: 720px){
  .block-container{padding-inline:1rem;padding-top:1.5rem}
  [data-testid=stHorizontalBlock]{flex-wrap:wrap}
  [data-testid=stHorizontalBlock] > [data-testid=stColumn]{flex:1 1 100%;width:100%;min-width:0}
  h1{font-size:clamp(1.6rem, 6vw, 2.4rem);line-height:1.15}
  [data-testid=stFileUploaderDropzone]{flex-wrap:wrap}
}
</style>""",
    unsafe_allow_html=True,
)
S = st.session_state
log = logging.getLogger("safeshare")
VERSION = Path("VERSION").read_text().strip()


def reset():
    S.clear()
    S.generation = uuid.uuid4().hex


a, b, c = st.columns([5, 2, 1])
a.markdown(
    '<div class="brand">◈ &nbsp;Safe<span>Share</span></div>', unsafe_allow_html=True
)
b.markdown(
    f'<div class="local">● &nbsp; Local · v{VERSION}</div>', unsafe_allow_html=True
)
if "sheet" in S:
    c.button("Reset", on_click=reset)
st.divider()


def load(raw: bytes, name: str) -> None:
    start = time.perf_counter()
    sheet = read(raw)
    items = scan(sheet)
    log.info("scan completed in %.3fs", time.perf_counter() - start)
    S.update(
        sheet=sheet,
        items=items,
        name=name,
        size=len(raw),
        choice={i for i, f in enumerate(items) if not f.review},
    )


if "sheet" not in S:
    left, right = st.columns([1.65, 1], gap="large")
    with left:
        st.title("Check your CSV before sharing")
        st.write("Find personal details, review each match and download a masked copy.")
        with st.container(border=True):
            up = st.file_uploader(
                "Choose a CSV · UTF-8 or UTF-16 with BOM, up to 10 MB",
                type=["csv"],
                key="file" + S.get("generation", ""),
            )
            sample = st.button(
                "Try a sample file", type="primary", icon=":material/table_view:"
            )
            if sample or up:
                try:
                    with st.spinner("Checking records…"):
                        if sample:
                            load(
                                Path("samples/students.csv").read_bytes(),
                                "students.csv",
                            )
                        else:
                            load(up.getvalue(), up.name)
                except ValueError as e:
                    st.error(str(e))
                except OSError:
                    st.error(
                        "Sample unavailable. Choose a CSV or extract the full project."
                    )
                else:
                    st.rerun()
    with right:
        st.subheader("How it works")
        for label, note in [
            ("01   Choose a file", "Your original stays unchanged."),
            (
                "02   Review matches",
                "Check mobile numbers, emails, PAN and Aadhaar-style identifiers.",
            ),
            (
                "03   Mask and download",
                "Keep the last four digits or redact the entire match.",
            ),
        ]:
            st.markdown("**" + label + "**")
            st.caption(note)
    with st.expander("What can a scan miss?"):
        st.write(
            "Only data rows are checked. Review headings, names, addresses, international numbers and unusual formats yourself. A match indicates a pattern, not a verified identity. Partial masking retains some details."
        )
    st.stop()

sheet = S.sheet
data = sheet.data
items = S["items"]
choice = S.choice


def invalidate():
    S.pop("result", None)


def bulk(ids, action):
    if action == "reset":
        S.choice = {i for i, f in enumerate(items) if not f.review}
    elif action:
        choice.update(ids)
    else:
        choice.difference_update(ids)
    # Synchronize only mounted widgets. Returning pages initialize from the set.
    for key in list(S):
        if key.startswith("pick_"):
            S[key] = int(key[5:]) in S.choice
    invalidate()


def toggle(i, key):
    if S[key]:
        choice.add(i)
    else:
        choice.discard(i)
    invalidate()


st.subheader("Review sensitive information")
st.text(
    f"{S.name}   ·   {len(data):,} {'row' if len(data) == 1 else 'rows'}   ·   {len(data.columns)} {'column' if len(data.columns) == 1 else 'columns'}   ·   {S.size:,} bytes"
)
if sheet.formulas:
    st.warning(
        "Some cells start with =, +, - or @. Spreadsheet apps may interpret them as formulas. Import as text."
    )
if not items:
    st.info(
        "No supported patterns detected. Review the file before sharing."
        if len(data)
        else "Only headings found. Choose a file with data rows."
    )
    st.button("Process another file", on_click=reset)
    st.stop()

for col, (label, value) in zip(
    st.columns(4),
    [
        ("Findings", len(items)),
        ("Affected columns", len({f.col for f in items})),
        ("Needs review", sum(f.review for f in items)),
        ("Selected", len(choice)),
    ],
):
    col.metric(label, value)
counts = Counter(f.kind for f in items)
st.caption(
    "    •    ".join(f"{k}  {n:,}" for k, n in counts.items())
    + "   |   Data rows only. Check headers separately."
)
a, b, c = st.columns([2, 2, 1.5])
category = a.selectbox("Category", ["All categories", *counts])
status = b.selectbox("Show", ["All findings", "Needs review", "Selected", "Unselected"])
full = c.toggle("Full redaction", on_change=invalidate)
reveal = c.toggle("Reveal originals")
ids = [
    i
    for i, f in enumerate(items)
    if (category == "All categories" or f.kind == category)
    and (
        status == "All findings"
        or status == "Needs review"
        and f.review
        or status == "Selected"
        and i in choice
        or status == "Unselected"
        and i not in choice
    )
]
a, b, c, d = st.columns([1, 1, 1, 1.7])
a.button("Select all shown", on_click=bulk, args=(ids, True))
b.button("Deselect shown", on_click=bulk, args=(ids, False))
c.button("Reset selection", on_click=bulk, args=([], "reset"))
selection_label = (
    "1 selected entry" if len(choice) == 1 else f"{len(choice):,} selected entries"
)
if d.button(
    f"Mask {selection_label}",
    type="primary",
    disabled=not choice,
    width="stretch",
):
    try:
        selected = [items[i] for i in choice]
        raw = encode(sheet, transform(sheet, selected, full))
        out, remaining = verify(sheet, raw, selected, full)
        S.result = (raw, out, len(remaining))
    except ValueError as e:
        st.error(str(e))
if not choice:
    st.info("Select at least one match to enable masking.")
if "result" in S:
    raw, out, n = S.result
    st.success(f"{selection_label} masked · Structure and values verified")
    if len(choice) < len(items):
        st.warning(
            f"Unmasked matches: {len(items) - len(choice)}. Review excluded entries before sharing."
        )
    st.caption(
        f"Rescan found {n} pattern matches. Masked text can still match a pattern. Review before sharing. Partial masking does not guarantee anonymity."
    )
    st.download_button(
        "Download masked CSV",
        raw,
        re.sub(r"[^\w.-]", "_", Path(S.name).stem) + "_masked.csv",
        "text/csv",
        type="primary",
    )
    if reveal:
        frame = out.data.iloc[:50].copy()
        frame.columns = [f"{j + 1} · {h}" for j, h in enumerate(frame.columns)]
        st.write("Export preview · first 50 rows, including unselected values")
        st.dataframe(frame, hide_index=True)
st.caption(
    f"{len(ids)} matches in filter · actions cover all matching pages. Record 1 is the first data row. Review unchecked numbers, especially in generic ID columns."
)
page = st.selectbox("Page", range(1, (len(ids) + 9) // 10 + 1)) if len(ids) > 10 else 1
for i in ids[(page - 1) * 10 : page * 10]:
    f = items[i]
    v = data.iat[f.row, f.col][f.start : f.end]
    with st.container(border=True):
        a, b, c = st.columns([1.2, 2, 2])
        key = f"pick_{i}"
        if key not in S:
            S[key] = i in choice
        a.checkbox(f.kind, key=key, on_change=toggle, args=(i, key))
        b.text(f"Row {f.row + 1} · {data.columns[f.col]} ({f.col + 1})")
        b.caption(("⚠ Review · " if f.review else "") + f.reason)
        if reveal:
            c.text(v)
        c.text(
            ("→ " + mask(v, f.kind, full)) if i in choice else "Unchanged · excluded"
        )
if reveal:
    with st.expander("Original data · first 50 rows"):
        frame = data.iloc[:50].copy()
        frame.columns = [f"{j + 1} · {h}" for j, h in enumerate(frame.columns)]
        hits = {(f.row, f.col) for f in items}

        def highlight(table):
            return np.array(
                [
                    [
                        "background-color:#ffe5aa;color:#492800"
                        if (r, j) in hits
                        else ""
                        for j in range(len(table.columns))
                    ]
                    for r in range(len(table))
                ]
            )

        st.caption("Amber cells contain matches. Some may be excluded from masking.")
        st.dataframe(frame.style.apply(highlight, axis=None), hide_index=True)
st.button("Process another file", on_click=reset)
