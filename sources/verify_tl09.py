"""Check TL9 feature pipelines, nearest-neighbour decisions, reports and structure.

Creates JS parity fixtures; does not render a browser or capture network traffic.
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
page = pages[(root / "students/TL09/index.html").resolve()]
elements = fixture_elements(page)
ids = {item["attrs"]["id"]: item for item in elements if "id" in item["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples) == 3 and ids["code-editor"]["text"] == examples["flow_novelty.py"]
programs = {}
for name, code in examples.items():
    assert code == (root / "students/TL09" / name).read_text(encoding="utf-8")
    namespace, printed = execute(code)
    programs[name] = namespace
    print(name + ": " + printed.replace("\n", " / ").rstrip(" /"))
core, supervised, evaluation = [programs[name] for name in ("flow_novelty.py", "supervised_flows.py", "flow_evaluation.py")]
assert core["model"] == {"minimum": [10, 100], "ranges": [10, 200]}
assert core["features"] == [15, 200] and core["nearest"]["name"] == "N1"
assert math.isclose(core["nearest"]["distance"], math.sqrt(0.5)) and core["flag"] is False
assert supervised["model"] == {"minimum": [10, 100], "ranges": [30, 400]}
assert supervised["nearest"]["name"] == "T1" and supervised["prediction"] is False
assert math.isclose(supervised["nearest"]["distance"], math.sqrt(13) / 12)
for report in evaluation["reports"].values():
    assert report["counts"] == {"TP": 3, "FP": 0, "FN": 1, "TN": 4}
    assert report["metrics"]["recall"] == 0.75

# Feature snapshots must match the raw reference/training programs exactly.
sets = {"novelty": evaluation["normal_reference"], "supervised": evaluation["labelled_training"]}
for method, raw, namespace in [("novelty", core["reference_flows"], core), ("supervised", supervised["training_flows"], supervised)]:
    assert [namespace["flow_features"](row) for row in raw] == [row["vector"] for row in sets[method]]
    assert [row["name"] for row in raw] == [row["name"] for row in sets[method]]
    if method == "supervised":
        assert [row["attack"] for row in raw] == [row["attack"] for row in sets[method]]

for snippet in page.snippets:
    namespace, _ = execute(snippet["code"])
    if snippet["kind"] == "logical-error":
        assert namespace["best_distance"] == 0
guide = (root / "instructor/TL09/teacher_guide.md").read_text(encoding="utf-8")
repairs = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(repairs) == 1
namespace, printed = execute(repairs[0])
assert namespace["best_distance"] == 2 and "True" in printed


def inspect(reference, vector, method, cutoff):
    model = evaluation["fit_scale"]([row["vector"] for row in reference])
    if model is None:
        return {"model": None, "scaled": None, "nearest": None, "flag": None}
    scaled = evaluation["scale_vector"](vector, model)
    training = [{**row, "vector": evaluation["scale_vector"](row["vector"], model)} for row in reference]
    nearest = evaluation["nearest_label"](scaled, training)
    # Independently check Euclidean distances with the standard library.
    distances = [math.dist(scaled, row["vector"]) for row in training]
    assert math.isclose(nearest["distance"], min(distances), rel_tol=1e-12, abs_tol=1e-30)
    return {"model": model, "scaled": scaled, "nearest": nearest,
            "flag": nearest["distance"] > cutoff if method == "novelty" else nearest["attack"]}


flows = [{"duration": duration, "packets": packets, "bytes": count}
         for duration, packets, count in product([5, 10, 20], [50, 100, 150, 200, 400], [0, 10000, 30000, 100000])]
feature_oracles = []
query_oracles = []
for flow in flows:
    vector = core["flow_features"](flow)
    assert vector == supervised["flow_features"](flow)
    feature_oracles.append({"flow": flow, "vector": vector})
    for method, cutoff in product(sets, [0, 0.5, 0.75, 1, 2]):
        query_oracles.append({"reference": sets[method], "vector": vector, "method": method, "cutoff": cutoff,
                              "result": inspect(sets[method], vector, method, cutoff)})
for flow in [{"duration": 0, "packets": 100, "bytes": 1000}, {"duration": 10, "packets": 0, "bytes": 1000}]:
    assert core["flow_features"](flow) is None and supervised["flow_features"](flow) is None
    feature_oracles.append({"flow": flow, "vector": None})

variants = [sets["novelty"], list(reversed(sets["novelty"])), [],
            [{"name": "X", "vector": [10, 100], "attack": False}, {"name": "Y", "vector": [10, 300], "attack": True}],
            [{"name": "X", "vector": [10, 100], "attack": False}, {"name": "Y", "vector": [20, 300], "attack": True}],
            sets["novelty"] + [{"name": "Injected", "vector": [40, 100], "attack": False}],
            [{"name": "X", "vector": [1e-8, 1e-8], "attack": False}, {"name": "Y", "vector": [2e-8, 3e-8], "attack": True}]]
for reference, vector, method, cutoff in product(variants, [[15, 200], [40, 100], [20, 500]], sets, [0.5, 1]):
    query_oracles.append({"reference": reference, "vector": vector, "method": method, "cutoff": cutoff,
                          "result": inspect(reference, vector, method, cutoff)})
assert inspect(variants[5], [40, 100], "novelty", 0.75)["flag"] is False
assert inspect(sets["novelty"], [40, 100], "novelty", 0.75)["flag"] is True


def configured_report(cases, cutoff=0.75, normal=None, training=None):
    code = examples["flow_evaluation.py"]
    for key, rows in {"cases": cases, "normal_reference": normal, "labelled_training": training}.items():
        if rows is not None:
            code = re.sub(r"^" + key + r" = \[.*?^\]", lambda _: key + " = " + repr(rows), code, flags=re.M | re.S)
    code = re.sub(r"^threshold = .*$", "threshold = " + repr(cutoff), code, flags=re.M)
    return execute(code)[0]


base_cases = evaluation["cases"]
case_sets = [base_cases, [{**row, "actual": False} for row in base_cases],
             [{**row, "actual": True} for row in base_cases], []]
report_oracles = []
for cases, cutoff in product(case_sets, [0, 0.5, 0.75, 1, 2, 10]):
    namespace = configured_report(cases, cutoff)
    for method, report in namespace["reports"].items():
        assert sum(report["counts"].values()) == len(cases)
        report_oracles.append({"method": method, "cutoff": cutoff, "cases": cases, "reference": sets[method], "report": report})
for method in sets:
    invalid_reference = variants[3]
    namespace = configured_report(base_cases, normal=invalid_reference, training=invalid_reference)
    report_oracles.append({"method": method, "cutoff": 0.75, "cases": base_cases, "reference": invalid_reference, "report": namespace["reports"][method]})
for cutoff, counts in [(1, {"TP": 2, "FP": 0, "FN": 2, "TN": 4}),
                        (0.5, {"TP": 3, "FP": 1, "FN": 1, "TN": 3})]:
    namespace = configured_report(base_cases, cutoff)
    assert namespace["reports"]["novelty"]["counts"] == counts
    assert namespace["reports"]["supervised"] == evaluation["reports"]["supervised"]
relabelled = configured_report(case_sets[1])
for method in sets:
    original = evaluation["reports"][method]
    changed = relabelled["reports"][method]
    assert changed["model"] == original["model"]
    assert [row["nearest"] for row in changed["rows"]] == [row["nearest"] for row in original["rows"]]
    assert [row["flag"] for row in changed["rows"]] == [row["flag"] for row in original["rows"]]

html = (root / "students/TL09/index.html").read_text(encoding="utf-8")
schedule = re.findall(r"<tr><td>(\d+)–(\d+)</td>", html)
assert schedule[0][0] == "0" and schedule[-1][1] == "120"
assert all(schedule[i][1] == schedule[i + 1][0] for i in range(len(schedule) - 1))
assert sum(int(end) - int(start) for start, end in schedule) == 120
assert sum("data-complete" in item["attrs"] for item in elements) == 8
assert "--paper:#101a27" in html
assert all(marker not in html for marker in ("/* COURSE_STYLE */", "/* LESSON_SCRIPT */", "/* PYTHON_RUNNER */", "<!-- DEFAULT_CODE -->", "<!-- EXAMPLE_JSON -->", "<!-- REMAINING_LESSON -->"))
fixture = {"elements": elements, "script": page.scripts[0], "sets": sets, "cases": base_cases,
           "features": feature_oracles, "queries": query_oracles, "reports": report_oracles}
(output / "tl09_fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
(output / "tl09_script.js").write_text(page.scripts[0], encoding="utf-8")
print(f"PASS: {len(pages)} pages' IDs/labels/links; {len(page.snippets)} checkpoints; 120-minute schedule; {len(feature_oracles)} feature cases, {len(query_oracles)} neighbour decisions, {len(report_oracles)} reports; labels excluded from fitting/scoring; private leakage repair.")
