"""Build the standalone TL05 lesson with exact copies of its student examples."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
script = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = script[script.index("let pythonWorker="):]
examples = {name: (root / "students/TL05" / name).read_text(encoding="utf-8")
            for name in ("practice_foundations.py", "practice_recommendations.py", "resource_challenge.py")}
template = (root / "sources/TL05/lesson.html").read_text(encoding="utf-8")
page_script = (root / "sources/TL05/page.js").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("/* LESSON_SCRIPT */", page_script.replace("/* PYTHON_RUNNER */", runner))
page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["practice_foundations.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
target = root / "students/TL05/index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
