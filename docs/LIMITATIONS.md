# Boundaries

UTF-8 or BOM-marked UTF-16 CSV with nonempty headers and uniform record width only. Prefer comma. Simple tab and semicolon headers are recognized using separators outside header quotes. For competing separators the first consistent width across all records wins. Mixed separators, blank records and unusual quoted headers can cause rejection or misinterpretation. Up to 10 MB, 500 columns, 100,000 records, a million cells and 20,000 findings. The Python CSV field length limit applies. Output may change quoting and line endings. A larger redacted output may exceed the same validation limits.

Only body fields are scanned. Inspect headings, names, addresses, unsupported international numbers, unusual email syntax, identifiers split across cells and indirect identifiers manually. Numeric references can resemble phones or IDs. Patterns do not validate ownership or official issuance. Partial masking retains identifiable fragments and masked emails may match on rescan. Full redaction applies only to selected spans. CSV files may contain formulas. Import as text and review untrusted content. Do not expose the local service to a network.

