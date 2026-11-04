"""Build TL04 as a standalone dark-theme HTML lesson."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
first_script = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = first_script[first_script.index("let pythonWorker="):]
examples = {name: (root / "students/TL04" / name).read_text(encoding="utf-8")
            for name in ("collaborative_filter.py", "hybrid_recommender.py", "factor_demo.py")}
template = (root / "sources/TL04/lesson.html").read_text(encoding="utf-8")
script = (root / "sources/TL04/page.js").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["collaborative_filter.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
target = root / "students/TL04/index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
