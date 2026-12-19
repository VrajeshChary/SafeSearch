# SafeShare 1.0.2

Added BOM-marked UTF-16 spreadsheet exports and full-record delimiter validation for competing separators. Added public CSV Spectrum checks, an 80-example generated round-trip test and a UTF-16 browser download check.

# SafeShare 1.0.1

Corrected split phone masking, delimiter ambiguity, quoted header export and numeric boundary handling. Already masked PAN candidates require review. Added independent synthetic evaluation, shape benchmarks and browser checks. See docs/BUG_FIX_REGISTER.md.

# SafeShare 1.0.0

First packaged engineering release. Supports local UTF-8 CSV review, mobile, PAN, email and Aadhaar-style patterns, selective masking, full redaction, verification and download.

Compared with the initial prototype, this release handles quoted separators in headers, redacts PAN values unchanged by the partial policy, fixes original preview highlighting and highlights excluded entries before download. The runtime lock upgrades Streamlit and Pillow. Verification now uses an array view instead of repeated positional dataframe lookups. Added automated Windows setup, release checks, browser testing, optional container files and restricted CI workflows.

Docker execution and hosted workflows require a compatible runner. Solo eligibility is unresolved under the four-person event rule.
