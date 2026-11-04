"""Verify TL7 model arithmetic, teaching examples, site structure and policy.

Creates Python oracles for the offline JavaScript explorer; no browser rendering.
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
page = pages[(root / "students/TL07/index.html").resolve()]
elements = fixture_elements(page)
ids = {element["attrs"]["id"]: element for element in elements if "id" in element["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples) == 3
assert ids["code-editor"]["text"] == examples["medical_reasoning.py"]
for name, code in examples.items():
    assert code == (root / "students/TL07" / name).read_text(encoding="utf-8")
    namespace, printed = execute(code)
    assert math.isclose(namespace["posterior"], 36 / 55)
    print(name + ": " + printed.replace("\n", " / ").rstrip(" /"))
    if name == "diagnosis_enumeration.py":
        expected = [0.036, 0.004, 0.009, 0.001, 0.019, 0.171, 0.076, 0.684]
        assert all(math.isclose(row["probability"], value) for row, value in zip(namespace["worlds"], expected))

for snippet in page.snippets:
    namespace, _ = execute(snippet["code"])
    if snippet["kind"] == "logical-error":
        assert namespace["test_factor"] == 1
guide = (root / "instructor/TL07/teacher_guide.md").read_text(encoding="utf-8")
repair = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(repair) == 1
for observation, expected in [(True, 0.9), (False, 0.1), (None, 1)]:
    code = repair[0].replace("test_evidence = False", "test_evidence = " + repr(observation))
    namespace, _ = execute(code)
    assert math.isclose(namespace["test_factor"], expected)


def configured(code, prior, values, symptom, test, costs=(20, 2)):
    settings = {"p_condition": prior, "symptom_true": {True: values[0], False: values[1]},
                "test_positive": {True: values[2], False: values[3]},
                "symptom_evidence": symptom, "test_evidence": test,
                "miss_cost": costs[0], "unnecessary_review_cost": costs[1]}
    for name, value in settings.items():
        code = re.sub(r"^" + name + r" = .*$", lambda _: name + " = " + repr(value), code, flags=re.M)
    return execute(code)[0]


tables = [[0.8, 0.2, 0.9, 0.1], [0, 0, 0, 0], [1, 1, 1, 1],
          [0.2, 0.8, 0.1, 0.9], [1, 0, 0, 1], [1e-12] * 4]
cost_pairs = [(20, 2), (1, 2), (2, 2), (2, 20), (1e-12, 2), (20, 1e-12), (1e308, 1e308)]
oracles = []
policies = []
for prior, values, symptom, test in product([0, 0.05, 0.5, 1], tables, [True, False, None], [True, False, None]):
    core = configured(examples["medical_reasoning.py"], prior, values, symptom, test)
    enum = configured(examples["diagnosis_enumeration.py"], prior, values, symptom, test)
    total = sum(row["probability"] for row in enum["worlds"])
    assert math.isclose(total, 1, abs_tol=1e-12)
    assert math.isclose(core["evidence_mass"], enum["evidence_mass"], rel_tol=1e-12, abs_tol=1e-30)
    posterior = core["posterior"]
    if posterior is None:
        assert enum["posterior"] is None
    else:
        assert 0 <= posterior <= 1
        assert math.isclose(posterior, enum["posterior"], rel_tol=1e-12, abs_tol=1e-30)
    if symptom is None and test is None:
        assert math.isclose(posterior, prior, abs_tol=1e-12)
    model = {"prior": prior, "symptom": {True: values[0], False: values[1]},
             "test": {True: values[2], False: values[3]}}
    rows = [{"condition": state, "prior": prior if state else 1 - prior,
             "symptomLikelihood": core["likelihood"](symptom, values[0 if state else 1]),
             "testLikelihood": core["likelihood"](test, values[2 if state else 3]),
             "weight": core["condition_weight"] if state else core["no_condition_weight"]}
            for state in [True, False]]
    oracles.append({"model": model, "symptom": symptom, "test": test, "rows": rows,
                    "conditionWeight": core["condition_weight"], "evidenceMass": core["evidence_mass"],
                    "posterior": posterior})
    for miss, review in cost_pairs:
        decision = configured(examples["decision_support.py"], prior, values, symptom, test, (miss, review))
        assert decision["posterior"] == posterior or (posterior is not None and math.isclose(decision["posterior"], posterior))
        policy = decision["policy"]
        if posterior is None:
            assert policy == "No modeled choice: evidence impossible"
        else:
            assert math.isfinite(decision["threshold"])
            assert 0 <= decision["threshold"] <= 1
            expected = "Request review" if decision["review_loss"] < decision["routine_loss"] else "Routine path" if decision["routine_loss"] < decision["review_loss"] else "Equal modeled loss: human review"
            assert policy == expected
        policies.append({"posterior": decision["posterior"], "miss": miss, "review": review,
                         "reviewLoss": decision.get("review_loss"), "routineLoss": decision.get("routine_loss"),
                         "threshold": decision.get("threshold"), "policy": policy})

# Independent reference results for learner tasks and boundary policy choices.
for symptom, test, expected in [(True, False, 4 / 175), (True, None, 4 / 23),
                                (None, True, 9 / 28), (None, False, 1 / 172)]:
    case = configured(examples["medical_reasoning.py"], 0.05, tables[0], symptom, test)
    assert math.isclose(case["posterior"], expected)
homework = configured(examples["decision_support.py"], 0.01, tables[0], None, True)
assert math.isclose(homework["posterior"], 1 / 12)
assert homework["policy"] == "Routine path"
changed = configured(examples["decision_support.py"], 0.05, tables[0], True, True, (1, 2))
assert math.isclose(changed["posterior"], 36 / 55) and changed["policy"] == "Routine path"
tie = configured(examples["decision_support.py"], 0.5, tables[0], None, None, (2, 2))
assert tie["policy"] == "Equal modeled loss: human review"

html = (root / "students/TL07/index.html").read_text(encoding="utf-8")
schedule = re.findall(r"<tr><td>(\d+)–(\d+)</td>", html)
assert schedule[0][0] == "0" and schedule[-1][1] == "120"
assert all(schedule[i][1] == schedule[i + 1][0] for i in range(len(schedule) - 1))
assert sum(int(end) - int(start) for start, end in schedule) == 120
assert sum("data-complete" in element["attrs"] for element in elements) == 8
assert "--paper:#101a27" in html
assert all(marker not in html for marker in ("/* COURSE_STYLE */", "/* LESSON_SCRIPT */", "/* PYTHON_RUNNER */", "<!-- DEFAULT_CODE -->", "<!-- EXAMPLE_JSON -->"))
fixture = {"elements": elements, "script": page.scripts[0], "oracles": oracles, "policies": policies}
(output / "tl07_fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
(output / "tl07_script.js").write_text(page.scripts[0], encoding="utf-8")
print(f"PASS: {len(pages)} pages' IDs/labels/links; {len(page.snippets)} checkpoints; 120-minute schedule; {len(oracles)} factored/enumeration agreements; {len(policies)} policy cases; private repair and homework.")
