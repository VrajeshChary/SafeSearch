import csv
import io
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

port = sys.argv[1] if len(sys.argv) > 1 else "8501"
expect.set_options(timeout=20000)
with sync_playwright() as p:
    b = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL", "msedge") or None)
    a, c = [b.new_page() for _ in range(2)]
    start = time.monotonic()
    for tab in (a, c):
        tab.route(
            "**/*",
            lambda r: (
                r.continue_()
                if r.request.url.startswith("http://127.0.0.1:" + port + "/")
                else r.abort()
            ),
        )
        tab.goto("http://127.0.0.1:" + port + "/")

    def up(tab, data):
        tab.locator("input[type=file]").set_input_files(
            {"name": "shared.csv", "mimeType": "text/csv", "buffer": data}
        )

    sample = Path("samples/performance_1000.csv").read_bytes()
    up(a, sample)
    up(c, b"Phone,Comments\n7891234500,hello")
    expect(a.get_by_text("Mask 959 selected entries")).to_be_visible(timeout=20000)
    expect(c.get_by_text("Mask 1 selected entry")).to_be_visible(timeout=20000)
    c.get_by_text("Full redaction", exact=True).click()
    expect(c.get_by_text("→ [REDACTED]", exact=True)).to_be_visible()
    c.get_by_text("Mask 1 selected entry").click()
    a.get_by_text("Mask 959 selected entries").click()

    def export(tab):
        with tab.expect_download() as dl:
            tab.get_by_text("Download masked CSV", exact=True).click()
        return list(csv.reader(io.StringIO(dl.value.path().read_text(encoding="utf8"))))

    rows = export(a)
    original = list(csv.reader(io.StringIO(sample.decode())))
    assert len(rows) == 1001 and rows[0] == original[0]
    for i, row in enumerate(rows[1:]):
        o = original[i + 1]
        assert row[:3] == o[:3] and row[6:8] == o[6:8]
        assert row[3] == (
            "u" + "X" * (3 + len(str(i))) + "@example.org" if i % 3 == 0 else ""
        )
        assert row[4] == ("XXXXXX" + o[4][-4:] if i % 4 == 0 else "")
        assert row[5] == ("XXXX XXXX 0123" if i % 8 == 0 else "")
        assert row[8] == (
            "Call XXXXXX6789, or ask oXXXXX@example.org" if i % 8 == 0 else ""
        )
    a.get_by_role("button", name="Reset", exact=True).click()
    assert export(c) == [["Phone", "Comments"], ["[REDACTED]", "hello"]]
    print(
        "PASS two independent sessions, 1000 records / 9000 cells, 959 targets, full redaction, reset, offline requests",
        round(time.monotonic() - start, 2),
    )
