import csv
import io
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

url = sys.argv[1]
with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page()
    errors, requests = [], []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("request", lambda request: requests.append((request.method, request.url)))
    page.goto(url, wait_until="networkidle")
    page.get_by_role("button", name="Try a sample file").click()
    expect(page.locator("#summary")).to_contain_text("8 findings")
    expect(page.locator("#summary")).to_contain_text("7 selected")
    page.get_by_label("Needs review only").check()
    expect(page.locator("#matches")).to_contain_text("Needs review")
    with page.expect_download() as info:
        page.get_by_role("button", name="Download masked CSV").click()
    output = Path(info.value.path()).read_bytes()
    before = list(
        csv.reader(io.StringIO(Path("web/sample.csv").read_text(encoding="utf8")))
    )
    after = list(csv.reader(io.StringIO(output.decode("utf8"))))
    assert before[0] == after[0]
    assert len(before) == len(after)
    assert any(a != b for a, b in zip(before, after))
    page.get_by_role("button", name="Reset").click()
    baseline = len(requests)
    page.locator("#file").set_input_files(
        {
            "name": "exotic.csv",
            "mimeType": "text/csv",
            "buffer": 'Name\tNotes\tCode\r\n"美🌏"\t"multi\r\n""quote"";box+42@example.net"\t00007'.encode(
                "utf-16"
            ),
        }
    )
    expect(page.locator("#summary")).to_contain_text("1 findings")
    page.get_by_label("Full redaction").check()
    with page.expect_download() as info:
        page.get_by_role("button", name="Download masked CSV").click()
    data = Path(info.value.path()).read_bytes()
    assert data[:2] == b"\xff\xfe"
    rows = list(
        csv.reader(io.StringIO(data.decode("utf-16"), newline=""), delimiter="\t")
    )
    assert rows == [
        ["Name", "Notes", "Code"],
        ["美🌏", 'multi\r\n"quote";[REDACTED]', "00007"],
    ], rows
    assert not requests[baseline:], requests[baseline:]
    page.locator("#file").set_input_files(
        {"name": "bad.csv", "mimeType": "text/csv", "buffer": b'A,B\n"unclosed'}
    )
    expect(page.locator("#status")).to_contain_text("unfinished")
    expect(page.locator("#review")).to_be_hidden()
    assert not errors, errors
    print(
        "PASS sample, review filtering, UTF-16 selected redaction, actual downloads, no network activity during upload/export, malformed input recovery"
    )
