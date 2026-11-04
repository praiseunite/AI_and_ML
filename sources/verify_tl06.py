"""Verify TL6 structure, exact arithmetic and guided demonstrations.

Emits test fixtures for verify_tl06.js; does not open/render a browser.
"""
from itertools import product
from pathlib import Path
import json
import math
import re
from lesson_checks import check_site, execute, fixture_elements

root = Path(__file__).resolve().parents[1]
output = root / "sources/.verification"
output.mkdir(exist_ok=True)
pages = check_site(root / "students")
page = pages[(root / "students/TL06/index.html").resolve()]
elements = fixture_elements(page)
ids = {element["attrs"]["id"]: element for element in elements if "id" in element["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples) == 3
assert ids["code-editor"]["text"] == examples["bayesian_network.py"]
for name, code in examples.items():
    assert code == (root / "students/TL06" / name).read_text(encoding="utf-8")
    namespace, printed = execute(code)
    print(name + ": " + printed.replace("\n", " / ").rstrip(" /"))
    if name == "bayesian_network.py":
        assert math.isclose(namespace["posterior"], 69 / 181)
        assert math.isclose(namespace["evidence_mass"], 0.362)
        assert math.isclose(namespace["rain_mass"], 0.138)
        assert len(namespace["worlds"]) == 8
        expected = [0.054, 0.006, 0.084, 0.056, 0.168, 0.072, 0.056, 0.504]
        assert all(math.isclose(row["probability"], value) for row, value in zip(namespace["worlds"], expected))
    elif name == "elimination_demo.py":
        assert math.isclose(namespace["late_if_rain"], 0.69)
        assert math.isclose(namespace["late_if_no_rain"], 0.28)
        assert math.isclose(namespace["posterior"], 69 / 181)
    else:
        assert namespace["accepted"] == 3648 and namespace["accepted_rain"] == 1366
        assert math.isclose(namespace["estimate"], 1366 / 3648)
        assert abs(namespace["estimate"] - 69 / 181) < 0.02  # fixed teaching run, not general statistical promise

for snippet in page.snippets:
    if snippet["kind"] == "true":
        execute(snippet["code"])
    elif snippet["kind"] == "logical-error":
        namespace, _ = execute(snippet["code"])
        assert namespace["posterior"] == 0.138

guide = (root / "instructor/TL06/teacher_guide.md").read_text(encoding="utf-8")
corrected = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(corrected) == 1
namespace, printed = execute(corrected[0])
assert math.isclose(namespace["posterior"], 69 / 181)
_, printed = execute(corrected[0].replace("evidence_mass = 0.362", "evidence_mass = 0"))
assert "undefined" in printed.lower()


def model_code(source, p_rain, p_traffic, cpt, late, traffic=None):
    source = re.sub(r"^p_rain = .*$", "p_rain = " + repr(p_rain), source, flags=re.M)
    source = re.sub(r"^p_traffic = .*$", "p_traffic = " + repr(p_traffic), source, flags=re.M)
    source = re.sub(r"^late_true = \{.*?^\}", lambda _: "late_true = " + repr(cpt), source, flags=re.M | re.S)
    source = re.sub(r"^late_evidence = .*$", "late_evidence = " + repr(late), source, flags=re.M)
    source = re.sub(r"^traffic_evidence = .*$", "traffic_evidence = " + repr(traffic), source, flags=re.M)
    return source


tables = [[0.9, 0.6, 0.7, 0.1], [0, 0, 0, 0], [1, 1, 1, 1], [0.1, 0.4, 0.3, 0.9], [0, 1, 1, 0], [1e-12] * 4]
oracles = []
elimination_checks = 0
for p_rain, p_traffic, values in product([0, 0.2, 0.5, 1], [0, 0.3, 0.5, 1], tables):
    cpt = {True: {True: values[0], False: values[1]}, False: {True: values[2], False: values[3]}}
    model = {"pRain": p_rain, "pTraffic": p_traffic, "lateTrue": cpt}
    for late, traffic in product([True, False, None], repeat=2):
        namespace, _ = execute(model_code(examples["bayesian_network.py"], p_rain, p_traffic, cpt, late, traffic))
        worlds = namespace["worlds"]
        assert all(0 <= row["probability"] <= 1 for row in worlds)
        assert math.isclose(sum(row["probability"] for row in worlds), 1, abs_tol=1e-12)
        posterior = namespace.get("posterior")
        assert posterior is None or 0 <= posterior <= 1
        if late is None and namespace["evidence_mass"] > 0:
            assert math.isclose(posterior, p_rain, abs_tol=1e-12)
        if traffic is None:
            eliminated, _ = execute(model_code(examples["elimination_demo.py"], p_rain, p_traffic, cpt, late))
            other = eliminated.get("posterior")
            assert (posterior is None and other is None) or math.isclose(posterior, other, abs_tol=1e-12)
            elimination_checks += 1
        oracles.append({"model": model, "late": late, "traffic": traffic, "posterior": posterior,
                        "evidenceMass": namespace["evidence_mass"], "rainMass": namespace["rain_mass"], "worlds": worlds})

default_cpt = {True: {True: 0.9, False: 0.6}, False: {True: 0.7, False: 0.1}}
for late, traffic, expected in [(False, None, 31 / 319), (None, None, 0.2), (True, True, 9 / 37), (True, False, 0.6)]:
    namespace, _ = execute(model_code(examples["bayesian_network.py"], 0.2, 0.3, default_cpt, late, traffic))
    assert math.isclose(namespace["posterior"], expected)
namespace, _ = execute(model_code(examples["bayesian_network.py"], 0.4, 0.3, default_cpt, True))
assert math.isclose(namespace["posterior"], 23 / 37)

for values in ([0] * 4, [1e-12] * 4):
    cpt = {True: {True: values[0], False: values[1]}, False: {True: values[2], False: values[3]}}
    sampled, printed = execute(model_code(examples["rejection_sampling.py"], 0.2, 0.3, cpt, True))
    assert sampled["accepted"] == 0 and "cannot estimate" in printed
    exact, _ = execute(model_code(examples["bayesian_network.py"], 0.2, 0.3, cpt, True))
    assert (exact["evidence_mass"] == 0) == (values[0] == 0)
sampled, _ = execute(model_code(examples["rejection_sampling.py"], 0.2, 0.3, default_cpt, None))
assert sampled["accepted"] == sampled["sample_count"]

html = (root / "students/TL06/index.html").read_text(encoding="utf-8")
schedule = re.findall(r"<tr><td>(\d+)–(\d+)</td>", html)
assert schedule[0][0] == "0" and schedule[-1][1] == "120"
assert all(schedule[i][1] == schedule[i + 1][0] for i in range(len(schedule) - 1))
assert sum(int(end) - int(start) for start, end in schedule) == 120
assert sum("data-complete" in element["attrs"] for element in elements) == 8
assert "--paper:#101a27" in html
assert all(marker not in html for marker in ("/* COURSE_STYLE */", "/* LESSON_SCRIPT */", "/* PYTHON_RUNNER */", "<!-- DEFAULT_CODE -->", "<!-- EXAMPLE_JSON -->"))
fixture = {"elements": elements, "script": page.scripts[0], "oracles": oracles}
(output / "tl06_fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
(output / "tl06_script.js").write_text(page.scripts[0], encoding="utf-8")
print(f"PASS: {len(pages)} pages' IDs/labels/links; {len(page.snippets)} lesson snippets; 120-minute schedule; {len(oracles)} exact oracles and {elimination_checks} elimination agreements; sampling and undefined-evidence checks.")
