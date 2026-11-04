"""Build TL07 using the existing course style/runner and exact student programs."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
first_script = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = first_script[first_script.index("let pythonWorker="):]
examples = {name: (root / "students/TL07" / name).read_text(encoding="utf-8")
            for name in ("medical_reasoning.py", "decision_support.py", "diagnosis_enumeration.py")}
template = (root / "sources/TL07/lesson.html").read_text(encoding="utf-8")
script = (root / "sources/TL07/page.js").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["medical_reasoning.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
target = root / "students/TL07/index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
