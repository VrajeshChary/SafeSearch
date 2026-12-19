# Verification record

Windows, Python 3.13.11. See evidence/test_results.txt and browser.txt. The headless Edge test blocks non-loopback HTTP requests and exercises the synthetic sample, category filtering, bulk selection, original preview, reset, invalid upload recovery, selective masking, downloaded content, stale output removal and a clean file. The measured automated segment is not human speaking time.

## Detection
benchmarks/run.py generates 1,000 labelled single-cell examples with seed 714. The positives comprise 100 each of plain phones, prefixed phones, plus-addressed emails, PAN and grouped IDs. The negatives comprise 100 each of order IDs, scores, notes, prices and dates. Ten order IDs deliberately resemble phones. Labels are assigned during construction, independently of regex. A positive requires one exact span and the expected category. On a negative any finding counts as a false positive.

All candidates: TP 500, FN 0, FP 10, TN 490. Recall 100% (target ≥95%), false-positive rate 2% (target <5%), precision 98.04%, F1 99.01%. With the initial selection only, order IDs were excluded and all 500 positives selected. Masking matched the expected literal on 510/510 selected candidates. 490/490 unselected values survived. Defaults preserved all 500 negatives. Structural and multi-occurrence assertions are also in tests/test_pipeline.py.

This is a controlled synthetic benchmark with repeated format families, not a representative population estimate. A different column label can change the defaults. The ten ambiguous candidates demonstrate why review matters.


## Additional labelled cases
Run python -m benchmarks.holdout. Seed 44804 constructs 640 single-cell examples independent of the primary set. There are 80 examples per category and 320 negatives. See evidence/holdout.csv. For all candidates, TP 320, FN 0, FP 8, TN 312, precision 97.56%, recall 100%, F1 98.77%, false-positive rate 2.50%. Eight invoice references resemble mobiles. Default selections have 100% precision and 75% recall because all 80 grouped numbers under generic ID require review. No measurement here establishes issuance of an identifier. The script verifies the literal expected CSV for both policies.

The property suite also checks 60 generated Unicode and duplicate-span examples. Test coverage measures the app and core Python under pytest, excluding the separate browser process. Tests ran on Windows. The browser suite exercises 1366, 1440 and 1920 pixel desktop widths plus a narrow upload screen.

## Performance
Windows Python 3.13.11. Three timed passes per size with nine columns, including parse, scan, mask all candidates, serialize and verify. Stage medians need not sum to the median total. A separate tracemalloc pass measures Python allocations, excluding some native library memory. Files above 10,000 records use a sparse mix to stay within the finding limit. UI and startup are excluded.

| Rows | Median ms | Python peak MiB |
|---:|---:|---:|
|1|1.28|0.15|
|10|1.59|0.16|
|100|5.57|0.24|
|1,000|44.48|1.44|
|5,000|213.15|7.02|
|10,000|1042.26|13.93|
|50,000|2807.88|52.43|
|100,000|6375.86|104.81|

The 1,000-row result clears our provisional two-second target. See evidence/benchmark_results.csv for ranges and throughput.


Context rules are included in scan time. See shapes.csv for three runs per alternative shape, with the same units. Measurements may reflect concurrent local checks. The earlier baseline recorded 99.86 ms for 1,000 and 5,074 ms for 100,000. The current large result was slower under concurrent load. This comparison does not isolate a code effect.

See [independent testing](HOLDOUT.md) for the final split and [regressions](BUG_FIX_REGISTER.md) for corrections.
