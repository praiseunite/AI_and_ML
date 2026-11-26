"""Build the original TL11 lesson or reuse its segmentation workspace."""
from pathlib import Path
import html
import json
import re

root = Path(__file__).resolve().parents[1]


def build_page(template, *, class_number=None):
    first = (root / "students/TL01/index.html").read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", first, re.S).group(1)
    runner_source = re.search(r"<script>(.*?)</script>", first, re.S).group(1)
    runner = runner_source[runner_source.index("let pythonWorker="):]
    examples = {name: (root / "students/TL11" / name).read_text(encoding="utf-8")
                for name in ("customer_dbscan.py", "spend_gmm.py", "density_audit.py")}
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
    shared = (root / "sources/TL09/page.js").read_text(encoding="utf-8")
    shared = shared[:shared.index('byId("load-example").addEventListener')]
    lesson_id = "tl11" if class_number is None else f"class{class_number:02d}"
    label = "SESSION 11" if class_number is None else f"CLASS {class_number}"
    filename = "session-11" if class_number is None else f"class-{class_number:02d}"
    shared = shared.replace("tl09-v1", f"{lesson_id}-v1").replace("SESSION 9", label)
    shared = shared.replace("session-09", filename).replace("session_09", filename.replace("-", "_"))
    shared = shared.replace("FLOW AND MODEL INPUTS", "CLUSTERING SETTINGS AND SEPARATE GMM QUERY")
    shared = shared.replace("Features are packets/second and bytes/packet; min-max scaling is fitted on each training set.", "DBSCAN uses visits and spend/divisor; inclusive radius includes self. GMM uses spend/100 only and two Gaussian components.")
    shared = shared.replace("Novelty uses strict distance > threshold; supervised uses nearest training label. Outputs do not establish causes.", "Cluster IDs are arbitrary; GMM responsibilities are conditional on a fitted model. Noise is not a customer value judgment.")
    script = shared + (root / "sources/TL11/page.js").read_text(encoding="utf-8")
    if class_number is not None:
        workspace = re.sub(r'href="([a-z_]+[.]py)"', r'href="../TL11/\1"', workspace)
        workspace = workspace.replace('<div class="eyebrow">08 / Use throughout the lesson</div>', "")

    page = template.replace("<!-- WORKSPACE -->", workspace)
    page = page.replace("/* COURSE_STYLE */", style)
    page = page.replace("/* LESSON_SCRIPT */", script.replace("/* PYTHON_RUNNER */", runner))
    page = page.replace("<!-- DEFAULT_CODE -->", html.escape(examples["customer_dbscan.py"]))
    return page.replace("<!-- EXAMPLE_JSON -->", json.dumps(examples, ensure_ascii=True).replace("<", "\\u003c"))


if __name__ == "__main__":
    template = (root / "sources/TL11/lesson.html").read_text(encoding="utf-8")
    target = root / "students/TL11/index.html"
    target.write_text(build_page(template), encoding="utf-8")
    print(f"Built {target}")
