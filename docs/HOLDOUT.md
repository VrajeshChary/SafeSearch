# Independent CSV evaluation

Use Python 3.13 from the project root with the development requirements. Run python -m benchmarks.final and then python -m benchmarks.final blind. These runs reproduce the original split. They are no longer unseen once opened. benchmarks/fiction.py builds data and expected literal replacements without calling the detector. CSVs and labels are generated separately in memory. Hashes in the manifests identify the input bytes.

Group A (62153) explored 24 valid files and six invalid inputs. Group B retained eight regression cases in tests/test_final.py. Group C (926401) was first executed after engine corrections. It uses fresh values and shuffled fields in the same scenario families. This tests format generalization within a controlled generator, not a separate population. The 24 valid files include the final judge simulation. Six invalid cases are repeated controls. File replacement and isolation are exercised separately through Edge. All information is fictional.

| Cohort | Rows | Body cells | Sensitive spans | Negative cells | Missed spans | Extra spans |
|---|---:|---:|---:|---:|---:|---:|
| A | 14,461 | 86,526 | 10,232 | 77,872 | 0 | 69 |
| C | 2,922 | 16,897 | 7,011 | 11,666 | 0 | 184 |

C spans require file, record, column, start, end and category equality. No wrong category or boundary on expected spans. The 57 phone-shaped references and 127 masked PAN strings count against precision even if unchecked. All-candidate precision was 97.44%. Of 1,731 review matches, 1,566 were genuine and 165 were extra. Defaults selected 5,445 true and 19 extra matches. A user who skips review misses 22.34% of true occurrences.

Cell evaluation counts each body cell once per category, or once across the union for combined rows. A negative has no expected span for that category. Combined TP 5,231, FP 184, TN 11,482, FN 0. Cell recall 100%, precision 96.60%, F1 98.27%, FPR 1.58%, accuracy 98.91%. Mandatory combines email, mobile and Aadhaar-style. PAN is additional. See evidence/unseen-evaluation/category-metrics.csv. Span TN and FPR are undefined because there is no finite annotated negative span inventory. Blank ratios indicate undefined denominators.

For each file the oracle selects all known positives for partial and full policies and alternating positives for selective masking. False positives remain excluded. An independent CSV reader compares every exported value with the constructed expectations and compares the original table after each run. All 72 exports matched, including 17,534 selected replacements and 37,161 untouched cell comparisons. Six malformed cases were rejected. Four files have nonzero extras (transactions, banking, conflicting, masked). All 24 passed integrity and positive-span checks. Twenty had exact detection sets. See masking-integrity.csv and dataset-manifest.json in each evidence directory.
