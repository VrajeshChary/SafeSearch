# Observations

- Initial browser exercise failed because the session key items collided with a dictionary method. Explicit key lookup fixed the review screen. The sample browser path repeats this check.
- A 91-prefixed phone in a phone column was classified as a 12-digit ID. Phone context now resolves the overlap. The parameterized phone test checks it.
- A substring rule mistook Remarks for Marks. The context regression test now expects a contact in Remarks selected and the matching order ID unchecked.
- Rapid automated toggles reached the previous checkbox during UI refresh. The browser test waits for the checkbox state before clicking.
- Ten synthetic order IDs matched mobile patterns. They remain visible for review and start excluded. Choosing all includes them.
- The malformed sample has three fields under two headers. The reader rejects the row and lets the operator retry. A valid upload immediately afterward is tested.
- The original preview passed a label check while pandas raised a styling error. The style callback now returns an array and Edge checks for a rendered grid and displayed exceptions.
- Quoted commas inside semicolon headers could confuse detection. The parser now skips quoted separators.
- A PAN value already shaped like its partial mask would fail verification. It now receives full redaction instead.
- The baseline runtime had Pillow and Streamlit advisory matches. Updated to 13.0.0 and 1.68.0 respectively, resolved a packaging constraint conflict and repeated advisory checks.
- A clean-install browser run showed a stale unchecked box after rapid bulk selection. Stable widget keys now synchronize mounted entries with the selection set. Regression checks inspect actual checkbox state and the downloaded CSV.
