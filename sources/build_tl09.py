"""Build TL09 with shared course styling/runner and exact standalone programs."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
first_script = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = first_script[first_script.index("let pythonWorker="):]
examples = {name: (root / "students/TL09" / name).read_text(encoding="utf-8")
            for name in ("flow_novelty.py", "supervised_flows.py", "flow_evaluation.py")}
template = (root / "sources/TL09/lesson.html").read_text(encoding="utf-8")
script = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["flow_novelty.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
target = root / "students/TL09/index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
