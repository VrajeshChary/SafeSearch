# SafeShare 1.0.2 CSV compatibility tests

The 1.0.1 build rejected BOM-marked UTF-16 files and chose an incorrect separator on a semicolon file whose first twelve records were also consistent under comma parsing. The regression suite reproduces both issues. UTF-16 little- and big-endian exports now retain their encoding and BOM. When several separators appear outside quotes in the header, SafeShare checks the widths across all records. Multiple equally consistent interpretations still use the first candidate. Re-export as standard comma-separated CSV if a file is ambiguous.

## Public fixtures

Run `python -m benchmarks.csv_spectrum PATH_TO_CSV_SPECTRUM` in the repository root. This offline command checks CSV Spectrum commit d30e80f8b99d2eecb3778f1d7b9ed1cb425502ec. Fetch with `git -c core.autocrlf=false clone https://github.com/max-mapper/csv-spectrum.git` to preserve fixture bytes. All twelve files round-tripped. Eleven matched their paired JSON exactly. The coordinate fixture's JSON uses a different contact number and a single object. The check compared its shape and all other fields against JSON, then checked literal preservation for the whole CSV. The release includes the runner and result log. The third-party inputs stay outside the app and archive.

Cases include embedded LF and CRLF, escaped quotes, quoted commas, JSON in a field, empty cells, international characters and coordinates. Based on [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180.html) and [CSV Spectrum](https://github.com/max-mapper/csv-spectrum).

## Application checks

`tests/test_exotic.py` adds 80 deterministic combinations across comma, semicolon and tab, UTF-8 and UTF-16, quotes, embedded newlines, emoji, duplicate headers, blank cells and leading zeros. Each generated case verifies that a selected email is redacted and its neighboring unselected email and every other value are preserved. The Edge workflow uploads a UTF-16 tab-separated file and checks the actual download against literal expected rows. The 24-file synthetic detection holdout was rerun as a regression suite. Its entries were previously tested in version 1.0.1.

This update covers additional CSV formats. The existing detection categories and pattern limitations still apply. UTF-16 requires a byte-order mark. The deliberately exotic demo input is tab-delimited and uses a .csv extension so the existing uploader accepts it.

The full validation rerun passed. The 24-file regression holdout repeated 7,011 of 7,011 labelled detections, 184 extra candidates, and 72 verified exports. The new 1,000-row core median was 50.62 ms over three runs. See evidence/benchmark_results.csv for all sizes.
