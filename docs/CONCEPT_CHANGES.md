# Design decisions and changes

The CSV workflow, Python, pandas, Streamlit, regex, local processing, user confirmation and partial masking follow the original idea. A locally bound Streamlit process keeps files on the operator's machine. A remote deployment would send files to that host. Vercel was not used.

Python's strict CSV reader validates record widths before pandas builds an object table. Positional addressing preserves duplicate column names and strings like NA. Unlike deleting spreadsheet columns by hand, the scanner can flag individual spans inside notes and retain surrounding text.

Added PAN-like patterns, header hints, optional full redaction and a verification pass. Hints surface uncertain numbers for review, at the cost of more decisions. Full redaction removes the selected span's visible details but loses the ability to compare suffixes. Reopening output adds processing time and catches changed unselected cells. No model, database or cloud account is required.
