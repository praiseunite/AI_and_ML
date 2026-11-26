"""Build Class 8 with the TL11 segmentation explorers and runnable examples."""
import re

from build_tl11 import build_page, root


template = (root / "sources/Class08/lesson.html").read_text(encoding="utf-8")
reference = (root / "sources/TL11/lesson.html").read_text(encoding="utf-8")
segmentation_style = re.search(r"<style>(.*?)</style>", reference, re.S).group(1)
start = reference.index('<div class="card"><h3>Offline DBSCAN explorer')
end = reference.index('<label class="completion"><input type="checkbox" data-complete="lab">', start)
explorers = reference[start:end]
template = template.replace("/* SEGMENTATION_STYLE */", segmentation_style)
template = template.replace("<!-- SEGMENTATION_EXPLORERS -->", explorers)

target = root / "students/Class08/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(build_page(template, class_number=8), encoding="utf-8")
print(f"Built {target}")
