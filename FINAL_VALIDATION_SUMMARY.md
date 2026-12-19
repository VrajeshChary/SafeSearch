# SafeShare 1.0.2 · CSV compatibility follow-up

The follow-up release passed 67 automated tests, the two Edge scripts, the public CSV Spectrum fixtures, and the synthetic validation suite. The Edge test verifies bytes downloaded from a UTF-16 upload. SafeShare retains the BOM and byte order, and checks competing separators across the complete file. See [the follow-up results and scope](docs/EXOTIC_CSV.md). The validation record below documents the previous release.

# SafeShare 1.0.1 · Validation summary

**Native Windows path verified. Solo eligibility unresolved.** The official brief requires four members. See SUBMISSION_CHECKLIST.md. No hosted deployment or submission was performed.

- A clean setup in a path with spaces installed the runtime and development dependencies. The extracted candidate passed run_tests.bat. Launch, selective download, stop, restart and a different file passed via run.bat. The distribution manifest identifies the source by content. No commit exists.
- 62 pytest cases passed, zero failures or skips. Measured statement coverage 269/301 and branch coverage 110/122. Ruff, core mypy, pip check, source secret checks and YAML checks passed. Application Bandit and pinned runtime advisory scans returned no findings in their scope. Actionlint passed. No Docker runtime or hosted CI execution was available.
- Both Edge scripts passed. The sample through selective download including recovery took 6.20 seconds, the separate selective semicolon file took 1.68 seconds and the two-session check took 5.61 seconds. These timings exclude spoken explanation. The browser tests restrict HTTP requests to the loopback service. One earlier Windows server teardown printed a connection reset after closing a browser. Both exports passed and the final run completed cleanly.
- The blind evaluation found 7,011/7,011 expected spans across 24 valid CSVs. Cell false-positive rate 184/11,666 (1.58%). The default selection captured 5,445/7,011 true spans. Review all unchecked candidates. Four datasets contained extra matches. All 72 expected exports compared exactly after parsing. See docs/HOLDOUT.md and evidence/unseen-evaluation.
- Representative 1,000-row median 44.48 ms over three core runs. The two-second threshold is an internal interpretation of the unclear handwritten duration. See evidence/benchmark_results.csv for all eight sizes and shapes.csv for additional cases. Performance varies with hardware and load.
- Partial masking preserves some information. Check headings, uncommon formats and indirect identifiers manually. See docs/LIMITATIONS.md. No synthetic result guarantees accuracy on unfamiliar real records.

See docs/ACCEPTANCE.md for the checklist and docs/BUG_FIX_REGISTER.md for reproducible failures.

