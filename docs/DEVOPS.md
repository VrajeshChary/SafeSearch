# Development, CI and recovery

Use Python 3.13 in a fresh virtual environment. From the root in Windows PowerShell run setup.bat then install developer tools using .venv\Scripts\python -m pip install -r requirements-dev.txt. Activate the environment or replace python with its full interpreter path. Linux uses python3.13 -m venv .venv and .venv/bin/python. Linux execution is pending. Edge is the local default for browser checks. Alternatively install Chromium using python -m playwright install chromium and set BROWSER_CHANNEL=chromium.

| Command | Purpose |
|---|---|
| python scripts/manage.py quick | Ruff, formatting, YAML and JSON parsing, source secret checks |
| python -m pre_commit install | Optional local hook using the active development environment |
| python scripts/manage.py check | Quick checks, pip check, mypy core, tests, XML/HTML coverage and synthetic startup |
| python scripts/manage.py test | Pytest, JUnit and branch coverage. Windows run_tests.bat wraps this |
| python scripts/manage.py browser | Start a private temporary port, run browser journeys, stop the test process |
| python scripts/manage.py health 8501 | HTTP liveness plus independent synthetic processing in this interpreter |
| python scripts/manage.py security | Bandit on application code and pip-audit on runtime pins |
| python scripts/manage.py benchmark | Regenerate samples and timings, including the separate memory pass |
| python scripts/manage.py validate | Benchmark plus independent labelled cases and target checks |
| python scripts/manage.py package | Checks, security, validation, real browser, packaging and extracted startup |
| python scripts/manage.py verify-release | Check the existing dist manifest, ZIP members, hashes and extracted startup |

Use only synthetic samples and clean evidence folders for release. The package command regenerates measurements. Reconcile any changes with the historical release notes before distribution. VERSION is the authoritative release number. To update pins, resolve Streamlit and pandas in a new runtime environment, freeze exact packages to requirements.txt and mirror requirements-tested.txt, install development requirements and rerun all checks. Review dependency proposals manually.

## Delivery flow

Push or PR → Windows and Linux checks + Ubuntu Compose job + defensive checks. The release workflow runs on version tags or manual dispatch → validation → package → verified artifact. It does not deploy the app. GitHub jobs use read-only repository permissions, SHA-pinned actions, timeouts and pip caches. The CI and security workflows are independent. Require successful runs before distributing a tagged artifact. Local tests do not establish hosted CI status.

## Optional deployment

Browser → 127.0.0.1:8501 → non-root container on port 8501 → in-memory Python processing. Use docker compose config, docker compose up --build --wait, docker compose ps, docker compose logs, docker compose restart and docker compose down. Do not mount personal data directories. Check python tests/browser.py 8501 after startup. The runtime image contains only application files, lock, synthetic sample and configuration. No privileged mode or Docker socket. The root filesystem is read-only with temporary writable space. This configuration needs live verification on a Docker host.

## Recovery

Keep the previous verified ZIP and trusted checksum outside dist. Stop the current service with Ctrl+C or docker compose down. Compare Get-FileHash on the previous ZIP against the recorded SHA-256 from a trusted copy. Checksums detect changes but do not authenticate authors. Extract to a fresh folder, run setup.bat, run.bat and the synthetic sample workflow. Verify the download before switching back. No database migration is involved. Keep independent copies of user documents.

| Symptom | Recovery |
|---|---|
| Missing interpreter or module | Check python -V for 3.13 and run setup.bat again from the extracted folder |
| Installation cannot reach the package index | Restore connectivity for setup and rerun pip check. Installed runtime processing works locally |
| Port busy | Run run.bat --server.port 8565. Leave unrelated sessions running |
| Browser refresh cleared selections | Reload the original CSV and review the selection again |
| CSV rejected | Check UTF-8, headings, equal field counts, quoting and file limits |
| Unable to download | Check selected entries, reapply masking after changes and inspect browser download permissions |
| Container unavailable | Verify docker version or use native setup and run scripts |
The browser command also runs tests/sessions.py. It isolates two Edge contexts and checks 9,000 cells after downloading a 1,000-row file in one context and fully redacting a phone in another.
