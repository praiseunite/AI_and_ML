"""Build Class 7 using the original TL09 examples and offline explorers."""
from html import escape
import json
from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
template = (root / "sources/Class07/lesson.html").read_text(encoding="utf-8")
flow_source = (root / "sources/TL09/lesson.html").read_text(encoding="utf-8")
first_lesson = (root / "students/TL01/index.html").read_text(encoding="utf-8")


def between(page, start, end):
    first = page.index(start)
    return page[first:page.index(end, first)]


shared_style = re.search(r"<style>(.*?)</style>", first_lesson, re.S).group(1)
flow_style = re.search(r"<style>(.*?)</style>", flow_source, re.S).group(1)
style = flow_style.replace("/* COURSE_STYLE */", shared_style)
explorers = between(flow_source, '<div class="card"><h3>Offline fictional-flow explorer',
                    '<label class="completion"><input type="checkbox" data-complete="lab">')
workspace = between(flow_source, '<section id="workspace">', "<footer>")
workspace = re.sub(r'href="([a-z_]+[.]py)"', r'href="../TL09/\1"', workspace)
workspace = workspace.replace('<div class="eyebrow">08 / Use throughout the lesson</div>', "")

examples = {}
for name in ("flow_novelty.py", "supervised_flows.py", "flow_evaluation.py"):
    examples[name] = (root / "students/TL09" / name).read_text(encoding="utf-8")

original_runner = re.search(r"<script>(.*?)</script>", first_lesson, re.S).group(1)
runner = original_runner[original_runner.index("let pythonWorker="):]
script = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
script = script.replace("/* PYTHON_RUNNER */", runner)
script = script.replace("aptech-ai-ml-tl09-v1", "aptech-ai-ml-class07-v1")
script = script.replace("SESSION 9 — MY ANSWERS", "CLASS 7 — MY ANSWERS")
script = script.replace("session-09-my-answers.txt", "class-07-my-answers.txt")
script = script.replace("my_session_09.py", "my_class_07.py")

page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("<!-- FLOW_EXPLORERS -->", explorers)
page = page.replace("<!-- PYTHON_WORKSPACE -->", workspace)
page = page.replace("<!-- DEFAULT_CODE -->", escape(examples["flow_novelty.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
page = page.replace("/* LESSON_SCRIPT */", script)
target = root / "students/Class07/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
