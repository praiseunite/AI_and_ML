"""Build the standalone TL11 lesson with established styling/editor/runtime."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
runner_source = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
runner = runner_source[runner_source.index("let pythonWorker="):]
examples = {name: (root / "students/TL11" / name).read_text(encoding="utf-8")
            for name in ("customer_dbscan.py", "spend_gmm.py", "density_audit.py")}
template = (root / "sources/TL11/lesson.html").read_text(encoding="utf-8")
previous = (root / "sources/TL09/lesson.html").read_text(encoding="utf-8")
workspace = re.search(r'<section id="workspace">.*?</section>', previous, re.S).group(0)
for old, new in {"flow_novelty.py": "customer_dbscan.py", "supervised_flows.py": "spend_gmm.py",
                 "flow_evaluation.py": "density_audit.py", "Download core novelty detector": "Download complete DBSCAN",
                 "Download guided classifier": "Download guided GMM training", "Download guided evaluation": "Download unfinished density audit",
                 "Choose a complete example": "Choose a guided file or unfinished starter",
                 "Flow novelty — core": "Customer DBSCAN — complete core", "Supervised flows — guided classifier": "Spend GMM — guided EM training",
                 "Flow evaluation — guided reports": "Density audit — unfinished starter",
                 "Editor starts with the core novelty detector": "Editor starts with customer DBSCAN"}.items():
    workspace = workspace.replace(old, new)
workspace = workspace.replace("Loading replaces editor text.", "The density audit intentionally prints an unfinished notice until you complete three assignments. Loading replaces editor text.")
template = template.replace("<!-- WORKSPACE -->", workspace)
shared = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
shared = shared[:shared.index('byId("load-example").addEventListener')]
shared = shared.replace("tl09-v1", "tl11-v1").replace("SESSION 9", "SESSION 11").replace("session-09", "session-11").replace("session_09", "session_11")
shared = shared.replace("FLOW AND MODEL INPUTS", "CLUSTERING SETTINGS AND SEPARATE GMM QUERY")
shared = shared.replace("Features are packets/second and bytes/packet; min-max scaling is fitted on each training set.", "DBSCAN uses visits and spend/divisor; inclusive radius includes self. GMM uses spend/100 only and two Gaussian components.")
shared = shared.replace("Novelty uses strict distance > threshold; supervised uses nearest training label. Outputs do not establish causes.", "Cluster IDs are arbitrary; GMM responsibilities are conditional on a fitted model. Noise is not a customer value judgment.")
script = shared + (root / "sources/TL11/page.js").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */", style).replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["customer_dbscan.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))
target = root / "students/TL11/index.html"
target.write_text(page, encoding="utf-8")
print(f"Built {target}")
