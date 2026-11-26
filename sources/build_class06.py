"""Build Class 6 with the tested TL08 explorers, Python examples and runner."""
from html import escape
import json
from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
template = (root / "sources/Class06/lesson.html").read_text(encoding="utf-8")
anomaly_source = (root / "sources/TL08/lesson.html").read_text(encoding="utf-8")
first_lesson = (root / "students/TL01/index.html").read_text(encoding="utf-8")


def between(page, start, end):
    first = page.index(start)
    return page[first:page.index(end, first)]


shared_style = re.search(r"<style>(.*?)</style>", first_lesson, re.S).group(1)
anomaly_style = re.search(r"<style>(.*?)</style>", anomaly_source, re.S).group(1)
style = anomaly_style.replace("/* COURSE_STYLE */", shared_style)
explorers = between(anomaly_source, '<div class="card"><h3>Offline detector explorer',
                    '<details><summary>Optional checks')
explorers = explorers.replace("at least2", "at least 2").replace("at least4", "at least 4")
explorers = explorers.replace(
    "Enter <code>10, 11, 12, 13, 14, 15, 16, 17</code> to match the IQR Python example.",
    "Keep the default reference to compare the two methods on the class data.",
)
workspace = between(anomaly_source, '<section id="workspace">', "<footer>")
workspace = re.sub(r'href="([a-z_]+[.]py)"', r'href="../TL08/\1"', workspace)
workspace = workspace.replace('<div class="eyebrow">08 / Use throughout the lesson</div>', "")

examples = {}
for name in ("statistical_detector.py", "iqr_detector.py", "evaluation_report.py"):
    examples[name] = (root / "students/TL08" / name).read_text(encoding="utf-8")

original_runner = re.search(r"<script>(.*?)</script>", first_lesson, re.S).group(1)
runner = original_runner[original_runner.index("let pythonWorker="):]
script = (root / "sources/TL08/page.js").read_text(encoding="utf-8")
script = script.replace("/* PYTHON_RUNNER */", runner)
script = script.replace("aptech-ai-ml-tl08-v1", "aptech-ai-ml-class06-v1")
script = script.replace("SESSION 8 — MY ANSWERS", "CLASS 6 — MY ANSWERS")
script = script.replace("session-08-my-answers.txt", "class-06-my-answers.txt")
script = script.replace("my_session_08.py", "my_class_06.py")

page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("<!-- ANOMALY_EXPLORERS -->", explorers)
page = page.replace("<!-- PYTHON_WORKSPACE -->", workspace)
page = page.replace("<!-- DEFAULT_CODE -->", escape(examples["statistical_detector.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
page = page.replace("/* LESSON_SCRIPT */", script)
target = root / "students/Class06/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
