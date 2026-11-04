SESSION 06 — REASON WITH BAYESIAN NETWORKS

Open index.html or choose Session 06 from the course homepage.
The lesson uses a dark theme and stays within its two-hour allocation.

Fictional model: Rain -> Late <- Traffic. Rain and Traffic are independent
roots by assumption. Supplied probabilities are not learned from data here.
True/False describe states; evidence None means unobserved, not False.

Three standalone Python 3 programs are included:
- bayesian_network.py: core exact enumeration; query Rain given Late/Traffic evidence.
- elimination_demo.py: guided exact elimination; query Rain given Late only,
  summing out unobserved Traffic. It does not accept Traffic evidence.
- rejection_sampling.py: guided approximate sampling extension with a fixed seed.
All use Python built-ins or the standard-library random module; no extra packages.

The website and exact explorer work offline in JavaScript. They do not run
or alter the Python editor. The optional browser Python runtime needs internet.
For offline Python, open the downloaded file in IDLE, Run > Run Module (F5),
or use a configured local Python 3 terminal in the file's folder.

The example loader replaces editor text. Download your changes first. Undo
keeps the text before the latest example load only until the page reloads/closes.
Export answers and download final code; browser saving may be restricted.
No answers or code are submitted automatically.

This material supplements the supplied presenter's outline; the complete
textbook and its original questions were not supplied. Teacher guides and
individual exercise answers remain outside the student distribution.
