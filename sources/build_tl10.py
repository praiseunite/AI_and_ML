"""Build TL10 consolidation using shared styling/runner and exact programs."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
first_script = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = first_script[first_script.index("let pythonWorker="):]
examples = {name: (root / "students/TL10" / name).read_text(encoding="utf-8")
            for name in ("practice_bayes.py", "practice_detection.py", "case_challenge.py")}
template = (root / "sources/TL10/lesson.html").read_text(encoding="utf-8")
script = (root / "sources/TL10/page.js").read_text(encoding="utf-8")
# Keep established editor/export/runner controls consistent across lessons.
previous = (root / "sources/TL09/lesson.html").read_text(encoding="utf-8")
workspace = re.search(r'<section id="workspace">.*?</section>', previous, re.S).group(0)
for old, new in {"08 / Use throughout": "07 / Use throughout",
                 "flow_novelty.py": "practice_bayes.py", "supervised_flows.py": "practice_detection.py",
                 "flow_evaluation.py": "case_challenge.py", "Download core novelty detector": "Download Bayesian practice",
                 "Download guided classifier": "Download detection comparison", "Download guided evaluation": "Download unfinished individual starter",
                 "Choose a complete example": "Choose a guided file or unfinished starter",
                 "Flow novelty — core": "Bayesian practice", "Supervised flows — guided classifier": "Detection comparison",
                 "Flow evaluation — guided reports": "Individual case — unfinished starter",
                 "Editor starts with the core novelty detector": "Editor starts with Bayesian practice"}.items():
    workspace = workspace.replace(old, new)
workspace = workspace.replace('Loading replaces editor text.', 'The individual starter intentionally prints an unfinished notice until you complete seven assignments. Loading replaces editor text.')
template = template.replace("<!-- WORKSPACE -->", workspace)
shared = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
shared = shared[:shared.index('byId("load-example").addEventListener')]
shared = shared.replace("tl09-v1", "tl10-v1").replace("SESSION 9", "SESSION 10").replace("session-09", "session-10").replace("session_09", "session_10")
shared = shared.replace("FLOW AND MODEL INPUTS", "EVIDENCE, COSTS AND DETECTION THRESHOLDS")
shared = shared.replace("Features are packets/second and bytes/packet; min-max scaling is fitted on each training set.", "Rain inference uses independent roots and supplied CPTs; costs affect policy, not posterior.")
shared = shared.replace("Novelty uses strict distance > threshold; supervised uses nearest training label. Outputs do not establish causes.", "Detection compares rate-only strict |z| > threshold with two-feature strict nearest distance > threshold. Labels only evaluate outcomes.")
script = shared + script
page = template.replace("/* COURSE_STYLE */", style)
page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["practice_bayes.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
target = root / "students/TL10/index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
