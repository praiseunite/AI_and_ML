"""Check TL8 teaching programs, statistical conventions, metrics and site links.

Emits Python comparison fixtures for JS. Does not render or run a real browser.
"""
from pathlib import Path
import json
import math
import re
import statistics
from lesson_checks import check_site, execute, fixture_elements

root = Path(__file__).resolve().parents[1]
output = root / "sources/.verification"
output.mkdir(exist_ok=True)
pages = check_site(root / "students")
page = pages[(root / "students/TL08/index.html").resolve()]
elements = fixture_elements(page)
ids = {item["attrs"]["id"]: item for item in elements if "id" in item["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples) == 3 and ids["code-editor"]["text"] == examples["statistical_detector.py"]
default = {}
for name, code in examples.items():
    assert code == (root / "students/TL08" / name).read_text(encoding="utf-8")
    namespace, printed = execute(code)
    default[name] = namespace
    print(name + ": " + printed.replace("\n", " / ").rstrip(" /"))
core = default["statistical_detector.py"]
assert core["model"] == {"mean": 20, "variance": 4, "sd": 2}
assert [row["flag"] for row in core["results"]] == [False, False, False, True, True, True, False, False]
iqr = default["iqr_detector.py"]
assert iqr["model"] == {"q1": 11.5, "q3": 15.5, "iqr": 4, "lower": 5.5, "upper": 21.5}
assert [row["flag"] for row in iqr["results"]] == [False] * 5 + [True, True]
evaluation = default["evaluation_report.py"]
assert evaluation["counts"] == {"TP": 2, "FP": 1, "FN": 1, "TN": 4}
assert math.isclose(evaluation["metrics"]["precision"], 2 / 3)
assert evaluation["metrics"]["accuracy"] == 0.75

for snippet in page.snippets:
    namespace, _ = execute(snippet["code"])
    if snippet["kind"] == "logical-error":
        assert namespace["z"] == -4 and namespace["flag"] is False
guide = (root / "instructor/TL08/teacher_guide.md").read_text(encoding="utf-8")
repairs = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(repairs) == 1
for value, expected in [(12, True), (27, True), (24, False)]:
    namespace, _ = execute(repairs[0].replace("value = 12", "value = " + str(value)))
    assert namespace["flag"] is expected


def configured(code, reference, observations=None, cutoff=2, factor=1.5, cases=None):
    settings = {"baseline": reference, "threshold": cutoff, "multiplier": factor}
    if observations is not None:
        settings["observations"] = observations
    for key, value in settings.items():
        code = re.sub(r"^" + key + r" = .*$", lambda _: key + " = " + repr(value), code, flags=re.M)
    if cases is not None:
        code = re.sub(r"^cases = \[.*?^\]", lambda _: "cases = " + repr(cases), code, flags=re.M | re.S)
    return execute(code)[0]


references = [[18, 18, 22, 22], [22, 18, 22, 18], [20, 20, 20, 20],
              [10, 11, 12, 13, 14], [10, 11, 12, 13, 14, 15, 16, 17],
              [-5, -3, -1, 1], [2, 10, 4, 6], [0, 0, 0, 0, 0, 0, 0, 1],
              [0, 1e-8, 2e-8, 3e-8], [10, 11, 12, 13, 14, 15, 16, 17, 100], [1, 3]]
queries = [-10, 0, 5.5, 12, 14, 16, 18, 20, 24, 27, 30, 100]
z_oracles = []
iqr_oracles = []
for reference in references:
    for cutoff in [0, 1, 2, 3, 6]:
        namespace = configured(examples["statistical_detector.py"], reference, queries, cutoff)
        model = namespace["model"]
        # Independent standard-library population-statistic checks.
        assert math.isclose(model["mean"], statistics.mean(reference), rel_tol=1e-12, abs_tol=1e-30)
        assert math.isclose(model["variance"], statistics.pvariance(reference), rel_tol=1e-12, abs_tol=1e-30)
        assert math.isclose(model["sd"], statistics.pstdev(reference), rel_tol=1e-12, abs_tol=1e-30)
        z_oracles.append({"reference": reference, "cutoff": cutoff, "model": model, "results": namespace["results"]})
    if len(reference) >= 4:
        for factor in [0, 1, 1.5, 3]:
            namespace = configured(examples["iqr_detector.py"], reference, queries, factor=factor)
            model = namespace["model"]
            extra = [model["lower"], model["upper"]]
            boundary = configured(examples["iqr_detector.py"], reference, extra, factor=factor)
            assert all(row["flag"] is (None if model["iqr"] == 0 else False) for row in boundary["results"])
            iqr_oracles.append({"reference": reference, "factor": factor, "model": model,
                                "results": namespace["results"] + boundary["results"]})
odd = configured(examples["iqr_detector.py"], [10, 11, 12, 13, 14])
assert odd["model"]["q1"] == 10.5 and odd["model"]["q3"] == 13.5
contaminated = configured(examples["iqr_detector.py"], references[9], [100])
assert contaminated["model"]["upper"] == 24 and contaminated["results"][0]["flag"] is True
masked = configured(examples["statistical_detector.py"], references[9], [100], 3)
assert masked["results"][0]["flag"] is False

base_cases = evaluation["cases"]
case_sets = [base_cases, [{**case, "actual": False} for case in base_cases],
             [{**case, "actual": True} for case in base_cases], [], base_cases[:1]]
metric_oracles = []
for reference in [[18, 18, 22, 22], [20, 20, 20, 20]]:
    for cases in case_sets:
        for cutoff in [0, 1, 1.5, 2, 2.5, 3, 3.5, 4, 6]:
            namespace = configured(examples["evaluation_report.py"], reference, cutoff=cutoff, cases=cases)
            assert sum(namespace["counts"].values()) == (len(cases) if namespace["sd"] else 0)
            metric_oracles.append({"reference": reference, "cases": cases, "cutoff": cutoff,
                                   "counts": namespace["counts"], "rows": namespace["rows"], "metrics": namespace["metrics"]})
for cutoff, expected in [(3, {"TP": 2, "FP": 0, "FN": 1, "TN": 5}),
                          (1, {"TP": 3, "FP": 2, "FN": 0, "TN": 3})]:
    namespace = configured(examples["evaluation_report.py"], [18, 18, 22, 22], cutoff=cutoff)
    assert namespace["counts"] == expected
changed_labels = configured(examples["evaluation_report.py"], [18, 18, 22, 22], cases=case_sets[1])
assert [row["flag"] for row in changed_labels["rows"]] == [row["flag"] for row in evaluation["rows"]]
assert changed_labels["mean"] == evaluation["mean"] and changed_labels["sd"] == evaluation["sd"]

html = (root / "students/TL08/index.html").read_text(encoding="utf-8")
schedule = re.findall(r"<tr><td>(\d+)–(\d+)</td>", html)
assert schedule[0][0] == "0" and schedule[-1][1] == "120"
assert all(schedule[i][1] == schedule[i + 1][0] for i in range(len(schedule) - 1))
assert sum(int(end) - int(start) for start, end in schedule) == 120
assert sum("data-complete" in item["attrs"] for item in elements) == 8
assert "--paper:#101a27" in html
assert all(marker not in html for marker in ("/* COURSE_STYLE */", "/* LESSON_SCRIPT */", "/* PYTHON_RUNNER */", "<!-- DEFAULT_CODE -->", "<!-- EXAMPLE_JSON -->", "<!-- REMAINING_LESSON -->"))
fixture = {"elements": elements, "script": page.scripts[0], "zOracles": z_oracles, "iqrOracles": iqr_oracles, "metricOracles": metric_oracles}
(output / "tl08_fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
(output / "tl08_script.js").write_text(page.scripts[0], encoding="utf-8")
print(f"PASS: {len(pages)} pages' IDs/labels/links; {len(page.snippets)} checkpoints; 120-minute schedule; {sum(len(row['results']) for row in z_oracles)} z-score and {sum(len(row['results']) for row in iqr_oracles)} IQR query cases; {len(metric_oracles)} metric cases; private repair and labels excluded from scoring.")
