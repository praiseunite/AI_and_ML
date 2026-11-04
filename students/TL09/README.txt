SESSION 09 — DETECT ANOMALIES WITH ML

Open index.html or choose Session 09 from the course homepage.
The dark-theme lesson fits a two-hour session with guided Python practicals.

Three independent Python 3 files use built-ins only:
- flow_novelty.py: engineer raw fictional flow features, fit normal-reference
  min/max scale, store usual exemplars, score a separate query by nearest distance.
- supervised_flows.py: guided nearest-labelled-example classifier with its own
  training scale; distance is not an attack probability and no reject rule is used.
- flow_evaluation.py: compare both methods using matching fixed feature snapshots.
  Actual comparison labels do not enter fitting/scoring. Threshold experiments
  are practice/tuning, not an unbiased final performance test.

Feature order is [packets per second, mean bytes per packet]. Duration and packet
count must be positive; counters/values must be finite and valid. A constant
training feature axis or unavailable feature stops classification. Queries are
never inserted into fitting or clipped to 0..1. Novelty uses strict distance >
threshold; equality is not flagged. Equal distances retain the first training row.

Offline JavaScript benches inspect one flow and compare fixed labelled cases;
their settings are separate and do not change Python editor code. Match method,
query, fixed training set and novelty threshold when comparing with Python.
The examples neither capture/scan real networks nor block traffic.

Browser Python requires internet to load. For offline execution use Python 3
installed locally, open a file in IDLE and Run > Run Module (F5), or use a
configured Python terminal in the file's folder. No third-party packages needed.

Loading an example replaces editor text. Download changes first. Undo retains
one pre-load copy while the page stays open. Export answers and download final
code before closing; local browser saving can be restricted. Nothing is submitted.

This is supplementary material aligned to the presenter's outline. The complete
textbook and original questions were not supplied. Private guides/answers stay
outside the student website and archive.
