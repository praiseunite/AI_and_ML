"""Build the standalone Class 9 lesson using the course's Python workspace."""
from html import escape
import json
from pathlib import Path
import re


root = Path(__file__).resolve().parents[1]
source = root / "sources/Class09"
student = root / "students/Class09"
template = (source / "lesson.html").read_text(encoding="utf-8")
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
runner_source = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = runner_source[runner_source.index("let pythonWorker="):]

reference = (root / "sources/TL09/lesson.html").read_text(encoding="utf-8")
workspace = re.search(r'<section id="workspace">.*?</section>', reference, re.S).group(0)
workspace = workspace.replace('<div class="eyebrow">08 / Use throughout the lesson</div>', "")
workspace = re.sub(r'<p><a href="flow_novelty.py".*?</p>',
                   '<p><a href="federated_average.py" download>Download the round simulator</a></p>', workspace)
workspace = re.sub(r'<select id="example-choice" data-persist>.*?</select>',
                   '<select id="example-choice" data-persist><option value="federated_average.py">Federated averaging — one round</option></select>', workspace)
workspace = workspace.replace("Choose a complete example", "Choose a Python example")
workspace = workspace.replace("flow_novelty.py", "federated_average.py")
workspace = workspace.replace("the core novelty detector", "the federated averaging simulator")

shared = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
shared = shared[:shared.index('byId("load-example").addEventListener')]
shared = shared.replace("tl09-v1", "class09-v1").replace("SESSION 9", "CLASS 9")
shared = shared.replace("session-09", "class-09").replace("session_09", "class_09")
shared = shared.replace("FLOW AND MODEL INPUTS", "ROUND SETTINGS")
shared = shared.replace("Features are packets/second and bytes/packet; min-max scaling is fitted on each training set.",
                        "Each participating site starts from the same model and takes one local step.")
shared = shared.replace("Novelty uses strict distance > threshold; supervised uses nearest training label. Outputs do not establish causes.",
                        "The weighted mean of local deltas uses the participating record count.")
shared = shared.replace('+(field.value||"[Blank]")', '+(field.type==="checkbox"?(field.checked?"Yes":"No"):(field.value||"[Blank]"))')
shared = shared.replace('[field.id,field.value]', '[field.id,field.type==="checkbox"?String(field.checked):field.value]')
shared = shared.replace('field.value=previous.inputs[field.id];',
                        '{if(field.type==="checkbox")field.checked=previous.inputs[field.id]==="true";else field.value=previous.inputs[field.id];}')
script = shared + (source / "page.js").read_text(encoding="utf-8")

example = (student / "federated_average.py").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("<!-- PYTHON_WORKSPACE -->", workspace)
page = page.replace("<!-- DEFAULT_CODE -->", escape(example))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps({"federated_average.py": example}).replace("<", "\\u003c"))
page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
target = student / "index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
