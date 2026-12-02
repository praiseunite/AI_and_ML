"""Verify Class 11 student site links, schedule, Python program, snippet and fixture."""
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
assert any(href == "Class11/index.html" for href in home.links)
c10 = pages[(root / "students/Class10/index.html").resolve()]
assert any(href == "../Class11/index.html" for href in c10.links)

page = pages[(root / "students/Class11/index.html").resolve()]
ids = {el["attrs"]["id"]: el for el in page.elements if "id" in el["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert list(examples) == ["few_shot_adapt.py"]
disk_code = (root / "students/Class11/few_shot_adapt.py").read_text(encoding="utf-8")
assert examples["few_shot_adapt.py"] == disk_code
assert ids["code-editor"]["text"] == disk_code

# Check 120-minute schedule totals 120 minutes with suggested splits.
rows = re.findall(r"<tr><td>(\d+)–(\d+)</td>", (root / "sources/Class11/lesson.html").read_text(encoding="utf-8"))
durations = [int(b) - int(a) for a, b in rows]
assert rows and int(rows[0][0]) == 0 and int(rows[-1][1]) == 120
assert all(int(a[1]) == int(b[0]) for a, b in zip(rows, rows[1:]))
assert durations == [15, 20, 20, 5, 20, 20, 13, 7]

# Check inline Python snippet.
assert len(page.snippets) == 1
_, out_snip = execute(page.snippets[0]["code"])
assert out_snip.strip() == "24.0 7.0 3.0"

# Check few_shot_adapt.py default execution and lesson cases.
ns, printed = execute(disk_code)
assert "Adapted parameter: 24.000000" in printed
assert "Query MAE before adaptation: 7.000000" in printed
assert "Query MAE after adaptation:  3.000000" in printed

for w0, rate, sup, qry, exp_mean, exp_w1, exp_before, exp_after in [
    (20.0, 0.5, [26, 30], [25, 29], 28.0, 24.0, 7.0, 3.0),
    (20.0, 1.0, [26, 30], [25, 29], 28.0, 28.0, 7.0, 2.0),
    (10.0, 0.5, [26, 30], [25, 29], 28.0, 19.0, 17.0, 8.0),
    (20.0, 0.5, [26, 18], [25, 29], 22.0, 21.0, 7.0, 6.0),
    (20.0, 0.5, [10, 14], [11, 15], 12.0, 16.0, 7.0, 3.0),
]:
    mean, w1 = ns["adapt_one_step"](w0, sup, rate)
    before = ns["mean_absolute_error"](w0, qry)
    after = ns["mean_absolute_error"](w1, qry)
    assert math.isclose(mean, exp_mean, abs_tol=1e-12)
    assert math.isclose(w1, exp_w1, abs_tol=1e-12)
    assert math.isclose(before, exp_before, abs_tol=1e-12)
    assert math.isclose(after, exp_after, abs_tol=1e-12)

fixture = {
    "elements": fixture_elements(page),
    "script": page.scripts[-1],
}
(out / "class11-fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
print("PASS: Class 11 HTML links, 120-min schedule, snippet, few_shot_adapt.py cases, and fixture written.")
