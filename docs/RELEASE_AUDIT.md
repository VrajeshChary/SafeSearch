# Release checks

Baseline local main had no commit. The original server responded on loopback, 41 tests passed and Ruff passed. The repository lacked automation, a full runtime lock, container deployment and CI.

| Gate | Local outcome | Evidence |
|---|---|---|
| Functional | Pass | tests/browser.py, evidence/browser.txt and screenshots |
| Integrity | Pass on the tested cases | tests/test_pipeline.py, test_release.py and test_properties.py |
| Code quality | Pass | Ruff, mypy core, test_results.txt and XML |
| Privacy | Pass within the synthetic local checks | Restricted browser requests, no persistent application data layer, SECURITY.md |
| Defensive checks | Pass for scanned scope | Runtime advisory and application Bandit JSON, source secret check |
| Development automation | Pass locally | Native scripts, scripts/manage.py and installation verification |
| Container | Partially verified | Compose schema validated. Docker absent and registered WSL disk unavailable |
| CI and delivery | Partially verified | Workflow lint and equivalent local commands. No remote publication or hosted run |
| Evidence | Pass | Synthetic measurements and timing tables |
| Submission | Eligibility unresolved | Source ZIP, README, dependency pins, samples, test evidence, failure cases, limitations, changes and solo contribution record |

## Demonstration

Use students.csv. Inspect the ambiguous order number and two matches inside the remarks. Leave the order reference unchecked. Mask seven matches, open the downloaded file as text and compare the marks and original identifiers. Show the holdout counts and partial masking limitation. Automated interaction time is not a timed human presentation.

The engineering materials support the problem, design, implementation and validation criteria. Individual understanding and the unseen adaptation are evaluated by people. The four-member requirement remains an organizer decision for this solo entry.
