"""Build compressed Class 5 with the existing Bayesian explorer and examples."""
from html import escape
import json
from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
template = (root / "sources/Class05/lesson.html").read_text(encoding="utf-8")
bayesian_source = (root / "sources/TL07/lesson.html").read_text(encoding="utf-8")
first_lesson = (root / "students/TL01/index.html").read_text(encoding="utf-8")


def between(page, start, end):
    first = page.index(start)
    return page[first:page.index(end, first)]


shared_style = re.search(r"<style>(.*?)</style>", first_lesson, re.S).group(1)
bayesian_style = re.search(r"<style>(.*?)</style>", bayesian_source, re.S).group(1)
style = bayesian_style.replace("/* COURSE_STYLE */", shared_style)
graph = between(bayesian_source, '<svg class="network"', "\n<p>Condition")
explorer = between(bayesian_source, '<div class="card"><h3>Offline evidence and decision explorer', '<details><summary>Optional checks')
workspace = between(bayesian_source, '<section id="workspace">', "<footer>")
workspace = re.sub(r'href="([a-z_]+[.]py)"', r'href="../TL07/\1"', workspace)
workspace = workspace.replace('<div class="eyebrow">08 / Use throughout the lesson</div>', "")

examples = {}
for name in ("medical_reasoning.py", "decision_support.py", "diagnosis_enumeration.py"):
    examples[name] = (root / "students/TL07" / name).read_text(encoding="utf-8")

original_runner = re.search(r"<script>(.*?)</script>", first_lesson, re.S).group(1)
python_runner = original_runner[original_runner.index("let pythonWorker="):]
script = (root / "sources/TL07/page.js").read_text(encoding="utf-8")
script = script.replace("/* PYTHON_RUNNER */", python_runner)
script = script.replace("aptech-ai-ml-tl07-v1", "aptech-ai-ml-class05-v1")
script = script.replace("SESSION 7 — MY ANSWERS", "CLASS 5 — MY ANSWERS")
script = script.replace("session-07-my-answers.txt", "class-05-my-answers.txt")
script = script.replace("my_session_07.py", "my_class_05.py")

page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("<!-- DIAGNOSIS_GRAPH -->", graph)
page = page.replace("<!-- EVIDENCE_EXPLORER -->", explorer)
page = page.replace("<!-- PYTHON_WORKSPACE -->", workspace)
page = page.replace("<!-- DEFAULT_CODE -->", escape(examples["medical_reasoning.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
page = page.replace("/* LESSON_SCRIPT */", script)
target = root / "students/Class05/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
