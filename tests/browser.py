"""Optional real Edge test. Run from project root with Playwright installed."""

import csv
import os
import sys
import time

from playwright.sync_api import expect, sync_playwright

expect.set_options(timeout=25000)
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel=os.getenv("BROWSER_CHANNEL", "msedge") or None, headless=True
    )
    page = browser.new_page(viewport={"width": 1366, "height": 768})
    page.set_default_timeout(25000)
    port = sys.argv[1] if len(sys.argv) > 1 else "8501"
    errors = []
    page.on("pageerror", lambda err: errors.append(type(err).__name__))
    page.route(
        "**/*",
        lambda r: (
            r.continue_()
            if r.request.url.startswith("http://127.0.0.1:" + port + "/")
            else r.abort()
        ),
    )
    page.goto("http://127.0.0.1:" + port)

    def button(s):
        return page.get_by_role("button", name=s, exact=False)

    def wait(s):
        expect(page.get_by_text(s, exact=False).first).to_be_visible()

    def snap(name, w, h):
        page.set_viewport_size({"width": w, "height": h})
        page.wait_for_timeout(400)
        page.screenshot(path=f"evidence/{name}.png")
        expect(page.locator('[data-testid="stException"]')).to_have_count(0)
        assert not errors
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")

    wait("Try a sample file")
    snap("upload", 1366, 768)
    snap("narrow", 390, 844)
    page.set_viewport_size({"width": 1440, "height": 900})
    start = time.perf_counter()
    button("Try a sample file").click()
    wait("Review sensitive information")
    wait("Mask 7 selected entries")
    snap("sample", 1440, 900)
    page.get_by_role("combobox").first.click()
    page.get_by_role("option", name="Email", exact=True).click()
    wait("3 matches in filter")
    button("Deselect shown").click()
    wait("Mask 4 selected entries")
    page.get_by_text("Reveal originals", exact=True).click()
    wait("Original data")
    page.get_by_text("Original data", exact=False).first.click()
    wait("Amber cells")
    expect(page.locator('[data-testid="stDataFrame"]').first).to_be_visible()
    snap("review", 1440, 900)
    button("Reset").first.click()
    wait("Try a sample file")

    def upload(data):
        page.locator("input[type=file]").set_input_files(
            {"name": "test.csv", "mimeType": "text/csv", "buffer": data}
        )

    upload(b"A,B\n1,2,3")
    wait("Check separators")
    snap("invalid", 1366, 768)
    upload(b'Code,Contact,Text\n0001,9876543210,"a@example.org, b@example.org"\n')
    wait("Mask 3 selected entries")
    button("Deselect shown").click()
    wait("Mask 0 selected entries")
    mobile = page.get_by_role("checkbox", name="Mobile")
    expect(page.get_by_role("checkbox", name="Mobile", checked=False)).to_have_count(1)
    expect(mobile).to_have_count(1)
    button("Select all shown").click()
    wait("Mask 3 selected entries")
    expect(page.get_by_role("checkbox", name="Mobile", checked=True)).to_have_count(1)
    expect(mobile).to_have_count(1)
    page.get_by_text("Mobile", exact=True).last.click()
    wait("Mask 2 selected entries")
    button("Mask 2 selected entries").click()
    wait("Download masked CSV")
    snap("download", 1920, 1080)
    with page.expect_download() as info:
        button("Download masked CSV").click()
    with open(info.value.path(), newline="", encoding="utf8") as file:
        assert list(csv.reader(file)) == [
            ["Code", "Contact", "Text"],
            ["0001", "9876543210", "X@example.org, X@example.org"],
        ]
    print(
        "Sample through downloaded CSV including reset and malformed input",
        round(time.perf_counter() - start, 2),
        "s",
    )
    page.get_by_text("Full redaction", exact=True).click()
    expect(button("Download masked CSV")).to_have_count(0)
    button("Reset").first.click()
    wait("Try a sample file")
    upload(b"ID,Points\n001,95")
    wait("No supported patterns detected")
    snap("clean", 1366, 768)
    button("Process another file").click()
    wait("Try a sample file")
    upload(b"Email\n" + b"review@example.org\n" * 12)
    wait("Mask 12 selected entries")
    page.get_by_role("combobox").last.click()
    page.get_by_role("option", name="2", exact=True).click()
    wait("Row 12")
    page.get_by_text("Email", exact=True).last.click()
    wait("Mask 11 selected entries")
    button("Mask 11 selected entries").click()
    wait("Download masked CSV")
    snap("page2", 1440, 900)
    button("Process another file").click()
    wait("Try a sample file")
    expect(button("Download masked CSV")).to_have_count(0)
    start = time.monotonic()
    upload(b"Record,code;Phone;Email\n0005;789-123-45-67;new.35@example.org")
    wait("Mask 2 selected entries")
    page.get_by_text("Email", exact=True).last.click()
    wait("Mask 1 selected entry")
    page.get_by_text("Reveal originals", exact=True).click()
    wait("789-123-45-67")
    button("Mask 1 selected entry").click()
    wait("Export preview")
    page.get_by_text("Export preview", exact=False).first.evaluate(
        "el => el.scrollIntoView({block: 'center'})"
    )
    snap("preview", 1280, 720)
    with page.expect_download() as dl:
        button("Download masked CSV").click()
    with open(dl.value.path(), newline="", encoding="utf8") as f:
        assert list(csv.reader(f, delimiter=";")) == [
            ["Record,code", "Phone", "Email"],
            ["0005", "XXX-XXX-45-67", "new.35@example.org"],
        ]
    print("Selective rehearsal seconds", round(time.monotonic() - start, 2))
    button("Process another file").click()
    wait("Try a sample file")
    upload(b"Mobile,Email\n" + b"7894321023,x23@example.net\n" * 500)
    wait("Mask 1,000 selected entries")
    for _ in range(2):
        button("Deselect shown").click()
        wait("Mask 0 selected entries")
        button("Select all shown").click()
        wait("Mask 1,000 selected entries")
    button("Mask 1,000 selected entries").click()
    wait("Download masked CSV")
    with page.expect_download() as dl:
        button("Download masked CSV").click()
    with open(dl.value.path(), newline="", encoding="utf8") as f:
        assert (
            list(csv.reader(f))
            == [["Mobile", "Email"]] + [["XXXXXX1023", "xXX@example.net"]] * 500
        )
    button("Process another file").click()
    wait("Try a sample file")
    upload(
        '名\tNotes\tCode\r\n"美🌏"\t"multi\r\n""quote"";box+42@example.net"\t00007'.encode(
            "utf-16"
        )
    )
    wait("Mask 1 selected entry")
    page.get_by_text("Full redaction", exact=True).click()
    button("Mask 1 selected entry").click()
    with page.expect_download() as dl:
        button("Download masked CSV").click()
    with open(dl.value.path(), newline="", encoding="utf-16") as f:
        assert list(csv.reader(f, delimiter="\t")) == [
            ["名", "Notes", "Code"],
            ["美🌏", 'multi\r\n"quote";[REDACTED]', "00007"],
        ]
    print("PASS UTF-16 tab-delimited upload and verified download")
    print("PASS")
    browser.close()
