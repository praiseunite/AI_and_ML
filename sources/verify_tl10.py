"""Verify TL10 learning programs, private repairs and JS/DOM fixtures; no browser."""
from pathlib import Path
from itertools import product
from copy import deepcopy
import json
import math
import re
import statistics
from lesson_checks import check_site, execute, fixture_elements

root = Path(__file__).resolve().parents[1]
output = root / "sources/.verification"
output.mkdir(exist_ok=True)
pages = check_site(root / "students")
page = pages[(root / "students/TL10/index.html").resolve()]
ids = {e["attrs"]["id"]: e for e in page.elements if "id" in e["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples) == 3 and ids["code-editor"]["text"] == examples["practice_bayes.py"]
programs = {}
for name, code in examples.items():
    assert code == (root / "students/TL10" / name).read_text(encoding="utf-8")
    programs[name], printed = execute(code)
    if name == "case_challenge.py":
        assert "Starter unfinished" in printed and programs[name]["result"] is None
    else:
        assert "Starter unfinished" not in printed
bayes, detector = programs["practice_bayes.py"], programs["practice_detection.py"]
assert math.isclose(bayes["result"]["posterior"], 69 / 181)
assert bayes["decision"]["choice"] == "Check route"
assert detector["reports"]["zscore"]["counts"] == dict(TP=1, FP=0, FN=3, TN=4)
assert detector["reports"]["novelty"]["counts"] == dict(TP=3, FP=0, FN=1, TN=4)
assert math.isclose(detector["reports"]["novelty"]["metrics"]["f1"], 6 / 7)

assert len(page.snippets) == 6
for snippet in page.snippets:
    ns, text = execute(snippet["code"])
    if "posterior = rain_weight" in snippet["code"]:
        assert ns["posterior"] == 0.138
    elif "flag = z >= 2" in snippet["code"]:
        assert text.splitlines() == ["-3 False", "-2 False", "2 True", "3 True"]
    elif "reference.append" in snippet["code"]:
        assert text.splitlines() == ["0.0", "False"]
guide = (root / "instructor/TL10/teacher_guide.md").read_text(encoding="utf-8")
repairs = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(repairs) == 4
for code in repairs:
    execute(code)

# Complete the actual student starter, keeping every original guard/notice.
starter = examples["case_challenge.py"]
replacements = {
    "rain_likelihood": "late_if_rain if late_evidence else 1 - late_if_rain",
    "no_rain_likelihood": "late_if_no_rain if late_evidence else 1 - late_if_no_rain",
    "rain_weight": "p_rain * rain_likelihood",
    "no_rain_weight": "(1 - p_rain) * no_rain_likelihood",
    "posterior": "rain_weight / evidence_mass",
    "check_loss": "(1 - posterior) * unnecessary_check_cost",
    "routine_loss": "posterior * miss_cost",
}
completed = starter
for key, value in replacements.items():
    assert completed.count(f"    {key} = None\n") == 1
    completed = completed.replace(f"    {key} = None\n", f"    {key} = {value}\n")
    ns, text = execute(completed)
    if key != "routine_loss":
        assert ns["result"] is None and "Starter unfinished" in text
ns, text = execute(completed)
assert math.isclose(ns["result"]["posterior"], 31 / 319)
assert ns["result"]["choice"] == "Routine route"
for late, miss, check in product([True, False], [1, 10, 30], [2, 8]):
    code = completed.replace("late_evidence = False", f"late_evidence = {late}").replace("miss_cost = 10", f"miss_cost = {miss}").replace("unnecessary_check_cost = 2", f"unnecessary_check_cost = {check}")
    result, _ = execute(code)
    oracle = bayes["infer"](late, None)
    assert math.isclose(result["result"]["posterior"], oracle["posterior"])
    expected = bayes["policy"](oracle["posterior"], miss, check)
    for key in ["check_loss", "routine_loss"]:
        assert math.isclose(result["result"][key], expected[key])
    assert result["result"]["choice"] == expected["choice"]
zero = completed.replace("p_rain = 0.2", "p_rain = 0").replace("late_if_no_rain = 0.28", "late_if_no_rain = 1")
ns, text = execute(zero)
assert ns["result"] is None and "Undefined posterior" in text and "Starter unfinished" not in text
tie = completed.replace("p_rain = 0.2", "p_rain = 0.5").replace("late_if_rain = 0.69", "late_if_rain = 0.5").replace("late_if_no_rain = 0.28", "late_if_no_rain = 0.5").replace("miss_cost = 10", "miss_cost = 2")
assert execute(tie)[0]["result"]["choice"] == "Equal modeled loss: review"

bayes_oracles = []
cpts = [[[0.1, 0.7], [0.6, 0.9]], [[0, 0], [0, 0]], [[1, 1], [1, 1]], [[1e-12, 1e-12], [1e-12, 1e-12]]]
for prior, traffic, cpt, late_obs, traffic_obs in product([0, .2, 1, 1e-12], [0, .3, 1], cpts, [True, False, None], [True, False, None]):
    bayes["p_rain"], bayes["p_traffic"] = prior, traffic
    bayes["late_true"] = {rain: {t: cpt[int(rain)][int(t)] for t in [True, False]} for rain in [True, False]}
    result = bayes["infer"](late_obs, traffic_obs)
    other = bayes["eliminate"](late_obs, traffic_obs)
    if result["posterior"] is None:
        assert other is None
    else:
        assert math.isclose(result["posterior"], other, rel_tol=1e-12, abs_tol=1e-24)
    assert math.isclose(sum(w["weight"] for w in result["worlds"]), 1)
    bayes_oracles.append({"model": {"pRain": prior, "pTraffic": traffic, "cpt": cpt}, "late": late_obs, "traffic": traffic_obs, "result": result, "elimination": other})
policies = [{"posterior": p, "miss": m, "check": c, "result": bayes["policy"](p, m, c)} for p, m, c in product([None, 0, .2, .5, 1, 1e-12], [2, 10, 1e200], [2, 8, 1e200])]

standard = detector["reference"]
original_cases = deepcopy(detector["cases"])
fits, scores, reports = [], [], []
references = [standard, [[10, 100], [20, 100]], [[10, 100], [10, 300]], [], [[1e-9, 1e-8], [2e-9, 2e-8]]]
for reference in references:
    model = detector["fit_reference"](reference)
    if model is not None:
        assert math.isclose(model["mean"], statistics.mean(row[0] for row in reference))
        assert math.isclose(model["sd"], statistics.pstdev(row[0] for row in reference), rel_tol=1e-12, abs_tol=1e-24)
    fits.append({"reference": reference, "result": model})
    for vector in [c["vector"] for c in original_cases] + [[0, 0], [2e-9, 1e-8]]:
        value = detector["score"](vector, model, reference)
        if value["distance"] is not None:
            scaled = detector["scale"](vector, model)
            assert math.isclose(value["distance"], min(math.dist(scaled, detector["scale"](v, model)) for v in reference), rel_tol=1e-12, abs_tol=1e-24)
        scores.append({"reference": reference, "vector": vector, "result": value})
    for records in [original_cases, [{**c, "actual": not c["actual"]} for c in original_cases], [], [{**c, "actual": False} for c in original_cases]]:
        detector["cases"] = records
        for method, cutoff in product(["zscore", "novelty"], [0, .5, .75, 1, 1.5, 2, 100]):
            result = detector["report"](method, model, reference, cutoff)
            reports.append({"reference": reference, "records": records, "method": method, "cutoff": cutoff, "result": result})
            if result["counts"] is not None:
                assert sum(result["counts"].values()) == len(records)
                if not records:
                    assert all(v is None for v in result["metrics"].values())
detector["cases"] = original_cases
constant_size = detector["fit_reference"]([[10, 100], [20, 100]])
assert detector["report"]("zscore", constant_size, [[10, 100], [20, 100]], 2)["counts"] is not None
assert detector["report"]("novelty", constant_size, [[10, 100], [20, 100]], .75)["counts"] is None
model = detector["fit_reference"](standard)
base = detector["report"]("novelty", model, standard, .75)
detector["cases"] = [{**c, "actual": not c["actual"]} for c in original_cases]
relabelled = detector["report"]("novelty", model, standard, .75)
assert [r["flag"] for r in base["rows"]] == [r["flag"] for r in relabelled["rows"]]
assert detector["fit_reference"](standard) == model
assert detector["score"]([40,100], model, standard)["distance"] == 2
contaminated = standard + [[40,100]]
assert detector["score"]([40,100], detector["fit_reference"](contaminated), contaminated)["distance"] == 0
assert standard == [[10,100],[20,100],[10,300],[20,300]]

html = (root / "students/TL10/index.html").read_text(encoding="utf-8")
route = re.search(r'<summary>Your exact two-hour practice route</summary>(.*?)</details>', html, re.S).group(1)
ranges = [(int(a), int(b)) for a, b in re.findall(r'<td>(\d+)–(\d+)</td>', route)]
assert ranges == [(0,10),(10,30),(30,55),(55,60),(60,75),(75,100),(100,112),(112,120)]
assert sum(b-a for a,b in ranges) == 120
assert len([e for e in page.elements if "data-complete" in e["attrs"]]) == 7
assert "original textbook and assignment questions have not been supplied" in html
assert "5 of 12 hours" in html and "leaving 7 hours" in html
assert all(marker not in html for marker in ["/* COURSE_STYLE */", "/* LESSON_SCRIPT */", "<!-- WORKSPACE -->", "/* PYTHON_RUNNER */"])
fixture = {"elements": fixture_elements(page), "script": page.scripts[0], "bayes": bayes_oracles, "policies": policies, "fits": fits, "scores": scores, "reports": reports}
(output / "tl10-fixture.json").write_text(json.dumps(fixture, allow_nan=False), encoding="utf-8")
print(f"PASS: {len(pages)} HTML pages, 3 programs, 6 checkpoints, 4 private repairs/solutions, staged starter and completed/guard/tie runs, 120-minute route; {len(bayes_oracles)} inference, {len(policies)} policy, {len(scores)} score and {len(reports)} report fixtures.")
