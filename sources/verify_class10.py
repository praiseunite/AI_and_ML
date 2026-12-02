"""Verify Class 10 student site links, schedule, Python program, snippet and fixture."""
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
assert any(href == "Class10/index.html" for href in home.links)
c9 = pages[(root / "students/Class09/index.html").resolve()]
assert any(href == "../Class10/index.html" for href in c9.links)

page = pages[(root / "students/Class10/index.html").resolve()]
ids = {el["attrs"]["id"]: el for el in page.elements if "id" in el["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert list(examples) == ["qubit_demo.py"]
disk_code = (root / "students/Class10/qubit_demo.py").read_text(encoding="utf-8")
assert examples["qubit_demo.py"] == disk_code
assert ids["code-editor"]["text"] == disk_code

# Check 120-minute schedule totals 120 minutes.
rows = re.findall(r"<tr><td>(\d+)–(\d+)</td>", (root / "sources/Class10/lesson.html").read_text(encoding="utf-8"))
assert rows and int(rows[0][0]) == 0 and int(rows[-1][1]) == 120
assert all(int(a[1]) == int(b[0]) for a, b in zip(rows, rows[1:]))

# Check inline Python snippet.
assert len(page.snippets) == 1
ns_snip, out_snip = execute(page.snippets[0]["code"])
assert out_snip.splitlines() == [
    "H 0.707107 0.707107",
    "H 1.0 0.0",
    "P(0) 1.0 P(1) 0.0",
]

# Check qubit_demo.py default execution and required cases.
ns, printed = execute(disk_code)
assert "Gates: ['H', 'H']" in printed
assert "Exact: P(0)=1.000000, P(1)=0.000000" in printed
assert "40 shots: 40 zeros, 0 ones" in printed
assert "Angle 60 degrees: feature=0.250000" in printed
assert "Predicted label: Low" in printed

for seq, exp_p0, exp_p1, exp_ones in [
    ([], 1.0, 0.0, 0),
    (["H"], 0.5, 0.5, 25),
    (["H", "H"], 1.0, 0.0, 0),
    (["H", "Z"], 0.5, 0.5, 25),
    (["H", "Z", "H"], 0.0, 1.0, 40),
]:
    state = ns["circuit_state"](seq)
    p0, p1 = ns["probabilities"](state)
    assert math.isclose(p0, exp_p0, abs_tol=1e-12)
    assert math.isclose(p1, exp_p1, abs_tol=1e-12)
    assert ns["count_ones"](p1, 40) == exp_ones

protos = {"Low": 0, "High": 180}
for ang, exp_feat, exp_low, exp_high, exp_lbl in [
    (0, 0.0, 0.0, 1.0, "Low"),
    (60, 0.25, 0.25, 0.75, "Low"),
    (90, 0.5, 0.5, 0.5, "Tie"),
    (120, 0.75, 0.75, 0.25, "High"),
    (180, 1.0, 1.0, 0.0, "High"),
]:
    feat, dists, lbl = ns["classify_angle"](ang, protos)
    assert math.isclose(feat, exp_feat, abs_tol=1e-12)
    assert math.isclose(dists["Low"], exp_low, abs_tol=1e-12)
    assert math.isclose(dists["High"], exp_high, abs_tol=1e-12)
    assert lbl == exp_lbl

fixture = {
    "elements": fixture_elements(page),
    "script": page.scripts[-1],
}
(out / "class10-fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
print("PASS: Class 10 HTML links, schedule, snippet, qubit_demo.py cases, and fixture written.")
