"""Build the Class 10 lesson with the shared course workspace and Python runner."""
from html import escape
import json
from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
source = root / "sources/Class10"
student = root / "students/Class10"
template = (source / "lesson.html").read_text(encoding="utf-8")
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
runner_source = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = runner_source[runner_source.index("let pythonWorker="):]

reference = (root / "sources/TL09/lesson.html").read_text(encoding="utf-8")
workspace = re.search(r'<section id="workspace">.*?</section>', reference, re.S).group(0)
workspace = workspace.replace('<div class="eyebrow">08 / Use throughout the lesson</div>', "")
workspace = re.sub(r'<p><a href="flow_novelty.py".*?</p>',
                   '<p><a href="qubit_demo.py" download>Download the qubit simulator</a></p>', workspace)
workspace = re.sub(r'<select id="example-choice" data-persist>.*?</select>',
                   '<select id="example-choice" data-persist><option value="qubit_demo.py">One-qubit simulator and angle classifier</option></select>', workspace)
workspace = workspace.replace("Choose a complete example", "Choose a Python example")
workspace = workspace.replace("flow_novelty.py", "qubit_demo.py")
workspace = workspace.replace("the core novelty detector", "the qubit simulator")
workspace = workspace.replace("The files use built-ins only.", "The simulator uses Python’s standard library.")

shared = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
shared = shared[:shared.index('byId("load-example").addEventListener')]
shared = shared.replace("tl09-v1", "class10-v1").replace("SESSION 9", "CLASS 10")
shared = shared.replace("session-09", "class-10").replace("session_09", "class_10")
shared = shared.replace("FLOW AND MODEL INPUTS", "CIRCUIT AND FEATURE SETTINGS")
shared = shared.replace("Features are packets/second and bytes/packet; min-max scaling is fitted on each training set.",
                        "Gates act on amplitudes; squaring amplitudes gives exact measurement probabilities.")
shared = shared.replace("Novelty uses strict distance > threshold; supervised uses nearest training label. Outputs do not establish causes.",
                        "The angle classifier compares exact P(1) values with two labelled prototypes.")
script = shared + (source / "page.js").read_text(encoding="utf-8")

example = (student / "qubit_demo.py").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("<!-- PYTHON_WORKSPACE -->", workspace)
page = page.replace("<!-- DEFAULT_CODE -->", escape(example))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps({"qubit_demo.py": example}).replace("<", "\\u003c"))
page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
target = student / "index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
