"""Verify Class 12 student site links, schedule, Python program, snippet and fixture."""
import json
import math
from pathlib import Path
import re
from lesson_checks import check_site, execute, fixture_elements


root = Path(__file__).resolve().parents[1]
out = root / "sources/.verification"
out.mkdir(exist_ok=True)

pages = check_site(root / "students")
home = pages[(root / "students/index.html").resolve()]
assert any(href == "Class12/index.html" for href in home.links)
c11 = pages[(root / "students/Class11/index.html").resolve()]
assert any(href == "../Class12/index.html" for href in c11.links)

page = pages[(root / "students/Class12/index.html").resolve()]
ids = {el["attrs"]["id"]: el for el in page.elements if "id" in el["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert list(examples) == ["final_practical.py"]
disk_code = (root / "students/Class12/final_practical.py").read_text(encoding="utf-8")
assert examples["final_practical.py"] == disk_code
assert ids["code-editor"]["text"] == disk_code

# Check 120-minute schedule totals 120 minutes.
rows = re.findall(r"<tr><td>(\d+)–(\d+)</td>", (root / "sources/Class12/lesson.html").read_text(encoding="utf-8"))
assert rows and int(rows[0][0]) == 0 and int(rows[-1][1]) == 120
assert all(int(a[1]) == int(b[0]) for a, b in zip(rows, rows[1:]))

# Check inline Python snippet.
assert len(page.snippets) == 1
_, out_snip = execute(page.snippets[0]["code"])
assert out_snip.strip() == "0.5 0.5 0.707107 False"

# Check final_practical.py default execution and all case variations.
ns, printed = execute(disk_code)
assert "Case 1 — Recommendations: [(5, 'Quick Tips'), (4, 'Python Lab'), (3, 'Intro Script')]" in printed
assert "Case 2 — Posterior: 0.470588 | Loss(Inspect)=1.058824, Loss(Ignore)=4.705882 -> Inspect" in printed
assert "Case 3 — Raw: (15.0, 200.0) | Scaled: [0.500000, 0.500000] | Nearest: N1 (0.707107) -> No flag" in printed

assert ns["recommend"](ns["items"], [2, 3, 3]) == [(6, "Python Lab"), (5, "Intro Script"), (5, "Quick Tips")]
post, l_insp, l_ign, act = ns["bayesian_decision"](0.10, 0.80, 0.10, 2.0, 2.0)
assert math.isclose(post, 8 / 17)
assert math.isclose(l_insp, 18 / 17)
assert math.isclose(l_ign, 16 / 17)
assert act == "Ignore"

raw, scaled, nearest, dist, flagged = ns["check_flow_novelty"](10.0, 150, 30000, 0.60)
assert flagged is True
raw_b, scaled_b, nearest_b, dist_b, flagged_b = ns["check_flow_novelty"](10.0, 220, 44000, 0.75)
assert raw_b == (22.0, 200.0)
assert math.isclose(scaled_b[0], 1.2) and math.isclose(scaled_b[1], 0.5)
assert math.isclose(dist_b, math.hypot(0.2, 0.5))
assert flagged_b is False

fixture = {
    "elements": fixture_elements(page),
    "script": page.scripts[-1],
}
(out / "class12-fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
print("PASS: Class 12 HTML links, 120-min schedule, snippet, final_practical.py cases, and fixture written.")
