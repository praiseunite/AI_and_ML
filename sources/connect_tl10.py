"""Connect the completed TL10 lesson without changing later roadmap cards."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
assert (root / "students/TL10/index.html").exists()
home = root / "students/index.html"
text = home.read_text(encoding="utf-8")
text = text.replace("Current availability: 9 of 20 lessons.", "Current availability: 10 of 20 lessons.")
text = text.replace("Sessions 01–09 are available. Sessions 10–20 are planned", "Sessions 01–10 are available. Sessions 11–20 are planned")
text = text.replace("Sessions 01–09 available; remaining lessons", "Sessions 01–10 available; remaining lessons")
pattern = r'<article class="lesson(?: ready)?"><div class="lesson-top"><span class="number">SESSION 10 · 2 HOURS</span>.*?</article>'
card = '<article class="lesson ready"><div class="lesson-top"><span class="number">SESSION 10 · 2 HOURS</span><span class="badge">Available</span></div><h3>Practise inference and detection</h3><p>Supplementary Bayesian and detection labs, debugging, an individual build, review and assignment inventory.</p><a class="action" href="TL10/index.html">Open lesson →</a></article>'
text, count = re.subn(pattern, lambda match: card, text, flags=re.S)
assert count == 1
assert text.count('class="lesson ready"') == 10
home.write_text(text, encoding="utf-8")

previous = root / "sources/TL09/lesson.html"
text = previous.read_text(encoding="utf-8")
text = text.replace("Session 10 consolidates textbook sessions 3–4; it is planned.", '<a href="../TL10/index.html">Session 10 consolidates textbook sessions 3–4 →</a>.')
text = text.replace("Session 10 is planned.", '<a href="../TL10/index.html">Session 10 →</a>')
assert '../TL10/index.html' in text and "Session 10 is planned" not in text
previous.write_text(text, encoding="utf-8")
print("Connected TL10 homepage card and TL9 next-lesson links.")
