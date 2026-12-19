# Data flow

Browser → localhost Streamlit session → strict CSV parser → pandas table → pattern matches → operator selection → copy and replace → CSV bytes → reparse, compare and rescan → download.

- app.py owns per-session state. Selection changes clear the last download. Page controls operate on match indices and bulk actions cover every filtered page. Reset discards session keys and replaces the uploader.
- core/engine.py read keeps strings and detects the separator from the header. scan visits every field below the header. Compiled expressions prioritize email, PAN, Aadhaar-style then mobile. Occupied character positions prevent overlap. A phone column or leading plus can disambiguate a 91 prefix. Numeric identifiers in conflicting columns start unchecked.
- Match stores row, column and half-open character offsets. transform edits from right to left on a copy. verify rebuilds expected cells left to right from the original, compares decoded output and rescans. It shares mask policy with transform, so tests also assert literal expected strings independently.
- Cost depends on total input characters, pattern matching and sorting the selected spans in each cell. The complete input, tables, findings and output live in memory. Preview pagination reduces rendering work only.
- tests/test_pipeline.py checks literals, difficult formatting, tampering and large input. tests/browser.py drives Edge through the local workflow. benchmarks/run.py creates synthetic samples and labelled measurements.
