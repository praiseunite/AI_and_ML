"""Build the standalone TL02 student page from its authoring sources."""

from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
first_lesson = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first_lesson, re.S).group(1)
first_script = re.search(r"<script>(.*?)</script>", first_lesson, re.S).group(1)
runner = first_script[first_script.index("let pythonWorker="):]
template = (root / "sources/TL02/lesson.html").read_text(encoding="utf-8")
script = (root / "sources/TL02/page.js").read_text(encoding="utf-8")
script = script.replace("/* PYTHON_RUNNER */", runner)
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("/* LESSON_SCRIPT */", script)
target = root / "students/TL02/index.html"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
