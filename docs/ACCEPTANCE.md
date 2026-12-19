# Release acceptance · 1.0.1

Scoped to executed cases. See docs/BUG_FIX_REGISTER.md for baseline failures. The ZIP manifest and checksum accompany the archive externally.

## APPLICATION

| Check | Status | Evidence |
|---|---|---|
| Application launches successfully. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Application processes unfamiliar CSV datasets. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| All mandatory detection categories work. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Findings are correctly displayed. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Context decisions are understandable. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Individual selection works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Category selection works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Multiple findings per cell work. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Masking works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Preview works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Download works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Output verification works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Reset works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| Sequential processing works. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |
| No stale data appears. | PASS | tests/browser.py, evidence/browser.txt and preview.png, tests/sessions.py |

## DETECTION QUALITY

| Check | Status | Evidence |
|---|---|---|
| Independent evaluation dataset created. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Positive examples evaluated. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Negative examples evaluated. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Ambiguous cases evaluated. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Final holdout evaluated. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Recall measured. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Precision measured. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| False-positive rate measured. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| F1 score measured. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Per-category performance measured. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| False negatives documented. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |
| Match-boundary errors evaluated. | PASS | docs/HOLDOUT.md and evidence/unseen-evaluation/category-metrics.csv |

## MASKING AND INTEGRITY

| Check | Status | Evidence |
|---|---|---|
| Every tested selected occurrence correctly masked. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Every tested deselected occurrence preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Unrelated data unchanged. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Original dataset unchanged. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Row count preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Column count preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Header names preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Row and column order preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Blank strings preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Leading zeros preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Unicode preserved. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |
| Export independently verified. | PASS | benchmarks/final.py, masking-integrity.csv, tests/test_properties.py, tests/test_release.py |

## RELIABILITY

| Check | Status | Evidence |
|---|---|---|
| Invalid file handling tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Empty files tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Clean datasets tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| High-density findings tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Low-density findings tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Same-filename replacement tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Multiple file sessions tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Application recovery tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| Browser interactions tested. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |
| No known unresolved critical defects. | PASS | tests/browser.py, tests/sessions.py, evidence/exploration/dataset-manifest.json and test_results.txt |

## PERFORMANCE

| Check | Status | Evidence |
|---|---|---|
| 1,000-row requirement evaluated. | PASS | docs/VALIDATION.md, evidence/benchmark_results.csv and shapes.csv |
| Larger datasets benchmarked. | PASS | docs/VALIDATION.md, evidence/benchmark_results.csv and shapes.csv |
| Actual processing time recorded. | PASS | docs/VALIDATION.md, evidence/benchmark_results.csv and shapes.csv |
| Benchmark methodology documented. | PASS | docs/VALIDATION.md, evidence/benchmark_results.csv and shapes.csv |
| Resource limitations documented. | PASS | docs/VALIDATION.md, evidence/benchmark_results.csv and shapes.csv |
| Performance regressions reviewed. | PASS | docs/VALIDATION.md, evidence/benchmark_results.csv and shapes.csv |

## PRIVACY

| Check | Status | Evidence |
|---|---|---|
| Local processing verified. | PASS | SECURITY.md, app.py, core/engine.py, .streamlit/config.toml and Edge route restrictions |
| No unnecessary external processing. | PASS | SECURITY.md, app.py, core/engine.py, .streamlit/config.toml and Edge route restrictions |
| No sensitive-value logging. | PARTIALLY VERIFIED | No explicit raw-value logging in the application. OS and framework logs are outside this guarantee. |
| No unintended shared dataset state. | PASS | SECURITY.md, app.py, core/engine.py, .streamlit/config.toml and Edge route restrictions |
| Appropriate input limits. | PASS | SECURITY.md, app.py, core/engine.py, .streamlit/config.toml and Edge route restrictions |
| Safe error handling. | PASS | SECURITY.md, app.py, core/engine.py, .streamlit/config.toml and Edge route restrictions |
| Accurate partial-masking explanation. | PASS | SECURITY.md, app.py, core/engine.py, .streamlit/config.toml and Edge route restrictions |
| Offline operation tested where possible. | PARTIALLY VERIFIED | Browser limited to localhost. Host network was not disabled. |

## DEVOPS

| Check | Status | Evidence |
|---|---|---|
| Clean installation verified. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Windows launch verified. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Dependency consistency verified. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Tests executed. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Quality checks executed. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Defensive security checks executed. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Docker status verified where available. | PARTIALLY VERIFIED | Compose schema only. No Docker executable. |
| Workflow configuration validated. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Release packaging verified. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |
| Checksum generated and verified. | PASS | docs/DEVOPS.md, FINAL_VALIDATION_SUMMARY.md and dist manifest on delivery |

## COMPETITION SUBMISSION

| Check | Status | Evidence |
|---|---|---|
| Official brief reviewed. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Handwritten submission reviewed. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Problem statement preserved. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Original solution preserved. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Original commitments mapped. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Technical refinements justified. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| README complete. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Setup instructions correct. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Dependencies present. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Sample inputs present. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Actual test evidence present. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Failure cases present. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Limitations documented. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Actual contributions recorded or missing details identified. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Submission archive generated. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Submission archive extracted and tested. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
| Demonstration workflow verified. | PASS | SUBMISSION_CHECKLIST.md and referenced files |
