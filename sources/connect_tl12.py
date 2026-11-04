"""Connect TL12, update availability and tidy visible teaching prose."""
from pathlib import Path
import re

root=Path(__file__).resolve().parents[1]
assert (root/"students/TL12/index.html").exists()
home=root/"students/index.html"
text=home.read_text(encoding="utf-8")
text=text.replace("Current availability: 11 of 20 lessons.","Current availability: 12 of 20 lessons.")
text=text.replace("Sessions 01–11 are available. Sessions 12–20 are planned","Sessions 01–12 are available. Sessions 13–20 are planned")
text=text.replace("Sessions 01–11 available; remaining lessons","Sessions 01–12 available; remaining lessons")
pattern=r'<article class="lesson(?: ready)?"><div class="lesson-top"><span class="number">SESSION 12 · 2 HOURS</span>.*?</article>'
card='<article class="lesson ready"><div class="lesson-top"><span class="number">SESSION 12 · 2 HOURS</span><span class="badge">Available</span></div><h3>Choose and improve customer groups</h3><p>Connect segmentation to a use, choose features, compare DBSCAN stability and GMM candidates, and explain tuning.</p><a class="action" href="TL12/index.html">Open lesson →</a></article>'
text,count=re.subn(pattern,lambda match:card,text,flags=re.S)
assert count==1 and text.count('class="lesson ready"')==12
home.write_text(text,encoding="utf-8")
previous=root/"sources/TL11/lesson.html"
text=previous.read_text(encoding="utf-8")
text=text.replace("Next: Session 12 continues customer-segmentation applications, feature selection, algorithm choice and tuning. It is planned and not yet available.", 'Next: <a href="../TL12/index.html">Session 12 — segmentation applications, feature selection, algorithm choice and tuning →</a>.')
text=text.replace("Session 12 planned</p>",'<a href="../TL12/index.html">Session 12 →</a></p>')
assert '../TL12/index.html' in text and "It is planned and not yet available" not in text
previous.write_text(text,encoding="utf-8")
readme=root/"students/README.txt"
text=readme.read_text(encoding="utf-8").replace("01-11","01-12").replace("02-11","02-12").replace("12-20","13-20")
readme.write_text(text,encoding="utf-8")
readme=root/"students/TL11/README.txt"
text=readme.read_text(encoding="utf-8").replace("Session12 continues segmentation applications, selection and tuning; planned.","Session12 is available: ../TL12/index.html (applications, selection, tuning).")
readme.write_text(text,encoding="utf-8")
source=root/"sources/TL12/lesson.html"
text=source.read_text(encoding="utf-8")
text=re.sub(r'\b(Session|Month|eps|min_points|radius|divisor|K|spend|visits|floor|mean|integer)(?=\d)',r'\1 ',text)
for old,new in {"Spend10":"Spend 10",";10":"; 10","of12 hours":"of 12 hours","leaving6":"leaving 6","and12 EM":"and 12 EM","this1D":"this 1D","average1.5":"average 1.5","average7.5":"average 7.5","Separated:2 and7":"Separated: 2 and 7","Identical:4.5 and4.5":"Identical: 4.5 and 4.5"}.items():
    text=text.replace(old,new)
source.write_text(text,encoding="utf-8")
print("Connected TL12 homepage/previous-session links; 12 lessons available.")
