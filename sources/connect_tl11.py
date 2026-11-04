"""Connect TL11 and update student availability while preserving the roadmap."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
assert (root / "students/TL11/index.html").exists()
home = root / "students/index.html"
text = home.read_text(encoding="utf-8")
text = text.replace("Current availability: 10 of 20 lessons.", "Current availability: 11 of 20 lessons.")
text = text.replace("Sessions 01–10 are available. Sessions 11–20 are planned", "Sessions 01–11 are available. Sessions 12–20 are planned")
text = text.replace("Sessions 01–10 available; remaining lessons", "Sessions 01–11 available; remaining lessons")
pattern = r'<article class="lesson(?: ready)?"><div class="lesson-top"><span class="number">SESSION 11 · 2 HOURS</span>.*?</article>'
card = '<article class="lesson ready"><div class="lesson-top"><span class="number">SESSION 11 · 2 HOURS</span><span class="badge">Available</span></div><h3>Group customers from data</h3><p>Represent fictional customers, trace DBSCAN density groups, train a Gaussian mixture and explain membership.</p><a class="action" href="TL11/index.html">Open lesson →</a></article>'
text, count = re.subn(pattern,lambda match:card,text,flags=re.S)
assert count == 1 and text.count('class="lesson ready"') == 11
home.write_text(text,encoding="utf-8")
previous = root / "sources/TL10/lesson.html"
text = previous.read_text(encoding="utf-8")
text = text.replace("Next: Session 11 begins textbook Session 5 — customer segmentation, DBSCAN and Gaussian mixture models. That lesson is planned and not yet available.", 'Next: <a href="../TL11/index.html">Session 11 — customer segmentation, DBSCAN and Gaussian mixture models →</a>.')
text = text.replace("Session 11 planned</footer>", '<a href="../TL11/index.html">Session 11 →</a></footer>')
assert '../TL11/index.html' in text and "That lesson is planned" not in text
previous.write_text(text,encoding="utf-8")
student_readme = root / "students/README.txt"
text = student_readme.read_text(encoding="utf-8")
text = text.replace("01-10", "01-11").replace("02-10", "02-11").replace("11-20", "12-20")
student_readme.write_text(text,encoding="utf-8")
tl10_readme = root / "students/TL10/README.txt"
text = tl10_readme.read_text(encoding="utf-8").replace("Session 11 (customer segmentation) is planned, not yet available.", "Session 11 (customer segmentation) is available: ../TL11/index.html.")
tl10_readme.write_text(text,encoding="utf-8")
# Keep the visible teaching prose legible without changing any code snippets.
source = root / "sources/TL11/lesson.html"
text = source.read_text(encoding="utf-8")
for old,new in {"Session10":"Session 10","Session12":"Session 12","indices0":"indices 0","index0":"index 0",
                "cluster0":"cluster 0","cluster1":"cluster 1","a60%":"a 60%","variance4":"variance 4","SD2":"SD 2",
                "Spend10":"Spend 10","minutes10":"minutes 10","running10":"running 10","explaining10":"explaining 10",
                ";10 running":"; 10 running",";10 explaining":"; 10 explaining","of12 hours":"of 12 hours","leaving6.5":"leaving 6.5",
                "spend575":"spend 575","spend400":"spend 400","by100":"by 100","radius1":"radius 1","radius0.9":"radius 0.9"}.items():
    text = text.replace(old,new)
source.write_text(text,encoding="utf-8")
print("Connected TL11 homepage/TL10 links and updated student availability.")
