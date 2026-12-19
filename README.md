# SafeShare
**Detect. Mask. Share Safely.**  ·  Hacksmiths United  ·  Cybersecurity & Privacy

A teacher sharing grades can accidentally include contact details in the same CSV, even inside remarks. SafeShare scans locally, lets the sender review individual matches and exports a separate copy while keeping useful data. Students, office staff and small businesses can use the same workflow.

## Windows quick start
Extract the whole archive. Install 64-bit Python 3.13 with python on PATH (tested on 3.13.11). Run setup.bat once with internet access, then run.bat. Open http://127.0.0.1:8501 if needed. Press Ctrl+C in the terminal to stop. If the port is occupied use run.bat --server.port 8565 and open that port. Use a trusted machine.

Manual setup from the project root in PowerShell

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m streamlit run app.py

requirements.txt pins the resolved runtime packages. requirements-tested.txt records the complete tested Windows environment for exact reproduction. Run from the project root to apply the local-only Streamlit settings. Keep the terminal open. No external API, cloud database or model is required after installation.

## Review and export
1. Choose a UTF-8 or BOM-marked UTF-16 CSV or click **Try a sample file**. The synthetic student sample contains eight matches, including an order number.
2. Filter by category or review status. Check each occurrence. Select all shown and Deselect shown operate across every filtered page. Row 1 is the first data row. Reset selection restores the defaults.
3. Use Reveal originals privately to inspect matches and the first 50 rows. Amber cells contain matches. Choose partial masking or Full redaction. Mobile and Aadhaar-style masks keep four final digits. Emails keep the domain and usually one initial. PAN masks keep four inner digits.
4. Mask your selection. Review the remaining matches and export preview before downloading. Reopen the file as text to check your results. Use Reset to replace the file.

The local Python process receives uploaded data in memory. No dataset is deliberately persisted by the app. The browser and downloaded copies may retain data. Reset is not secure memory erasure. No match does not guarantee anonymity.

![Reviewing the synthetic sample](evidence/sample.png)

## Reproduce the evidence
For tests, install the developer tools first. From this folder run

    .venv\Scripts\python -m pip install -r requirements-dev.txt
    .venv\Scripts\python -m pytest -q
    .venv\Scripts\python scripts/manage.py validate
    .venv\Scripts\python scripts/manage.py package

See [development, CI, Docker and recovery](docs/DEVOPS.md) and the [release checks](docs/RELEASE_AUDIT.md). Native Windows setup is the tested path. Docker and hosted automation are pending live verification. The benchmark regenerates synthetic samples and measurements. Optional browser check with Edge and Playwright installed in a separate test environment: start run.bat, then run python tests/browser.py 8501. This overwrites synthetic screenshots. Use samples/clean_data.csv, malformed.csv and performance_1000.csv for comparison. A local synthetic demo can show the review decision, masking, export and evidence in sequence.

[Architecture](docs/ARCHITECTURE.md) · [Validation](docs/VALIDATION.md) · [Failure cases](docs/FAILURE_CASES.md) · [Limitations](docs/LIMITATIONS.md) · [Changes](docs/CONCEPT_CHANGES.md) · [Contributions and eligibility](docs/CONTRIBUTIONS.md)


[Final results](FINAL_VALIDATION_SUMMARY.md) · [Submission checklist](SUBMISSION_CHECKLIST.md) · [Independent evaluation](docs/HOLDOUT.md) · [Regression register](docs/BUG_FIX_REGISTER.md)

Review every unchecked match. Mask-shaped PAN strings stay unchecked because they may already be protected. The validate command also rebuilds both independent cohorts and shape benchmarks. The delivered measurements describe the recorded run. Reproducing them overwrites local evidence.
