"""Build TL12 from local authoring sources and exact downloadable programs."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]
first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
style = re.search(r"<style>(.*?)</style>",first,re.S).group(1)
runner_source = re.search(r"<script>(.*?)</script>",first,re.S).group(1)
runner = runner_source[runner_source.index("let pythonWorker="):]
examples = {name:(root/"students/TL12"/name).read_text(encoding="utf-8")
            for name in ("segment_compare.py","gmm_selection.py","choice_audit.py")}
template = (root/"sources/TL12/lesson.html").read_text(encoding="utf-8")
previous = (root/"sources/TL09/lesson.html").read_text(encoding="utf-8")
workspace = re.search(r'<section id="workspace">.*?</section>',previous,re.S).group(0)
for old,new in {"flow_novelty.py":"segment_compare.py","supervised_flows.py":"gmm_selection.py","flow_evaluation.py":"choice_audit.py",
                "Download core novelty detector":"Download DBSCAN comparisons","Download guided classifier":"Download GMM candidate fits",
                "Download guided evaluation":"Download unfinished choice audit","Choose a complete example":"Choose a guided file or unfinished starter",
                "Flow novelty — core":"DBSCAN — feature and period comparison","Supervised flows — guided classifier":"GMM — candidate selection",
                "Flow evaluation — guided reports":"Choice audit — unfinished starter","Editor starts with the core novelty detector":"Editor starts with DBSCAN comparisons"}.items():
    workspace = workspace.replace(old,new)
workspace = workspace.replace("Loading replaces editor text.","The choice audit has three TODO assignments; retain its genuine undefined-metric guard. Loading replaces editor text.")
template = template.replace("<!-- WORKSPACE -->",workspace)
shared = (root/"sources/TL09/page.js").read_text(encoding="utf-8")
shared = shared[:shared.index('byId("load-example").addEventListener')]
shared = shared.replace("tl09-v1","tl12-v1").replace("SESSION 9","SESSION 12").replace("session-09","session-12").replace("session_09","session_12")
shared = shared.replace("FLOW AND MODEL INPUTS","FEATURES, DBSCAN SETTINGS AND GMM COMPARISON SETTINGS")
shared = shared.replace("Features are packets/second and bytes/packet; min-max scaling is fitted on each training set.","DBSCAN compares aligned periods; noise is excluded from co-cluster pairs. Feature duplication changes weighting, not information.")
shared = shared.replace("Novelty uses strict distance > threshold; supervised uses nearest training label. Outputs do not establish causes.","GMM uses spend/100 only; nominal BIC is a same-feature comparison heuristic. Validation values compare/tune and never fit; they are not a final test.")
script = shared+(root/"sources/TL12/page.js").read_text(encoding="utf-8")
page = template.replace("/* COURSE_STYLE */",style).replace("/* LESSON_SCRIPT */",script.replace("/* PYTHON_RUNNER */",runner))
page = page.replace("<!-- DEFAULT_CODE -->",html.escape(examples["segment_compare.py"]))
page = page.replace("<!-- EXAMPLE_JSON -->",json.dumps(examples,ensure_ascii=True).replace("<","\\u003c"))
target = root/"students/TL12/index.html"
target.write_text(page,encoding="utf-8")
print(f"Built {target}")
