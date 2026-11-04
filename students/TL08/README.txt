SESSION 08 — FIND UNUSUAL OBSERVATIONS

Open index.html or choose Session 08 from the course homepage.
The dark-theme lesson fits one two-hour teaching session.

Three independent Python 3 programs use built-ins only:
- statistical_detector.py: core point detector with a separate fitted reference.
  Population SD divides by n. Strict abs(z) > threshold; equality is not flagged.
- iqr_detector.py: guided median-of-halves quartiles and strict outside-fence rule.
  Exclude the overall middle value for odd n. Its reference differs from the core.
- evaluation_report.py: fixed fictional labels, confusion counts and metrics.
  Labels evaluate flags and never enter fitting/scoring. Cutoff experiments here
  are practice/tuning, not a new independent final evaluation.

Z-score needs at least two finite reference values; IQR needs at least four.
Queries must be finite; thresholds/multipliers must be finite and nonnegative.
Zero spread returns an undefined detector; zero metric denominators are undefined.
A flag does not establish a cause, error, fraud or confirmed actual anomaly.

Two offline JavaScript benches inspect a query and evaluate fixed labelled cases.
They have separate settings. They do not execute or alter Python editor code.
Use matching reference, method, query and parameters when comparing with Python.
Enter reference numbers without list brackets, separated by commas/whitespace.

Browser Python needs internet to load its runtime. For offline execution use
locally installed Python 3: open the file in IDLE and Run > Run Module (F5),
or run it in a configured Python terminal in the file's folder. No packages needed.

The example loader replaces editor text. Download changes first. Undo retains
one pre-load copy only while the page stays open. Export answers and download
final code before closing; browser saving may be restricted. Nothing is submitted.

These exercises supplement the presenter's manual; the complete textbook and
original questions were not supplied. Teacher guides/assessment keys stay private.
