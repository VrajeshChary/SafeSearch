# Final defect register · 1.0.1

The 1.0.0 baseline passed 54 tests. The first six additional cases failed against that baseline. The seventh failed during exploration. See tests/test_final.py and evidence/junit.xml.

| ID | Severity | Observed failure and cause | Repair and verification |
|---|---|---|---|
| F1 | Medium | 789-123-45-67 exposed three final digits because formatting was counted as a digit | Count decimal digits. Round trip and Edge download now give XXX-XXX-45-67. |
| F2 | High | Pandas removed optional quotes around headings containing the other delimiter. Reopening the export changed the schema or failed. | Quote all fields for these headings. Two regression inputs cover both separators. |
| F3 | Medium | Three longer hyphenated references yielded mobile or ID substrings | Exclude adjacent numeric hyphen groups. Three negative tests. This can also exclude adjacent hyphen-linked contacts. |
| F4 | High | Record,code;Label;Phone was read as two fields because the first literal comma won | Compare up to eight data widths for competing header separators. Regression and browser download passed. Ties still prefer the first separator. |
| F5 | Medium | Already masked PAN-shaped strings started selected and could become fully redacted | Flag the uppercase mask for manual review. Regression confirms unchecked status. The 127 residual detections remain counted as false positives. |
| F6 | Low | Single-entry controls used plural text | Corrected count label. Selective and isolated browser paths use the singular. |
| QA1 | Test | A repeated browser run saw two checkboxes during refresh | Wait for expected checked state and one mounted control. Repeated bulk and download checks passed. |

The exploratory generator initially rejected the structure case before classification. That input family remains in both cohorts. The pre-review exploration had 69 extra matches and 103 review items. The revised sparse and mixed fixtures mean the earlier totals are not a paired performance comparison.
