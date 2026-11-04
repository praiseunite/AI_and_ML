"""TL11 checks: independent density graph oracle, EM invariants and DOM fixtures."""
from pathlib import Path
from itertools import product
import json
import math
import re
from lesson_checks import check_site, execute, fixture_elements

root = Path(__file__).resolve().parents[1]
out = root / "sources/.verification"
out.mkdir(exist_ok=True)
pages = check_site(root / "students")
page = pages[(root / "students/TL11/index.html").resolve()]
ids = {e["attrs"]["id"]: e for e in page.elements if "id" in e["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples) == 3 and ids["code-editor"]["text"] == examples["customer_dbscan.py"]
programs = {}
for name, code in examples.items():
    assert code == (root / "students/TL11" / name).read_text(encoding="utf-8")
    programs[name], printed = execute(code)
    if name == "density_audit.py":
        assert programs[name]["result"] is None and "Starter unfinished" in printed
db, gm = programs["customer_dbscan.py"], programs["spend_gmm.py"]
assert db["result"]["labels"] == [0]*4+[1]*4+[-1]
assert db["result"]["roles"] == ["core"]*8+["noise"]
assert math.isclose(gm["responsibilities"](5.75, gm["result"]["model"])[0], .42700807909601485)
assert len(page.snippets) == 6
for snippet in page.snippets:
    ns, printed = execute(snippet["code"])
    if snippet["kind"] == "logical-error":
        assert printed.splitlines() == ["1", "False"]
    elif "print(queue)" in snippet["code"]:
        assert ns["queue"] == [0,1,2,3] and ns["cursor"] == 4
    elif "scores = [0.06, 0.04]" in snippet["code"]:
        assert all(math.isclose(a,b) for a,b in zip(ns["membership"],[.6,.4]))
    elif "variance =" in snippet["code"]:
        assert [ns[k] for k in ["mean","variance","weight"]] == [1.5,.75,.5]
guide = (root / "instructor/TL11/teacher_guide.md").read_text(encoding="utf-8")
repairs = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(repairs) == 2
for code in repairs:
    execute(code)
starter = examples["density_audit.py"]
completed = starter
for key, expression in {
    "distance": "((query[0] - point[0]) ** 2 + (query[1] - point[1]) ** 2) ** 0.5",
    "inside": "distance <= radius",
    "core": "count >= minimum",
}.items():
    assert completed.count(f"{key} = None") == 1
    completed = completed.replace(f"{key} = None", f"{key} = {expression}")
    ns, printed = execute(completed)
    if key != "core":
        assert ns["result"] is None and "Starter unfinished" in printed
audit = execute(completed)[0]["audit"]
line = [[i,0] for i in range(5)]
assert [row["neighbour_count"] for row in audit(line,1,3)] == [2,3,3,3,2]
assert [row["core"] for row in audit(line,1,3)] == [False,True,True,True,False]
assert db["dbscan"](line,1,3)["roles"] == ["border","core","core","core","border"]

def graph_oracle(points, radius, minimum):
    """Find connected components of the CORE graph; attach borders afterwards."""
    neighbourhoods = [[j for j,p in enumerate(points) if math.dist(q,p) <= radius] for q in points]
    core = {i for i,n in enumerate(neighbourhoods) if len(n) >= minimum}
    labels = [-1] * len(points)
    cluster = 0
    remaining = set(core)
    while remaining:
        component = {min(remaining)}
        while True:
            expanded = component | {j for i in component for j in neighbourhoods[i] if j in core}
            if expanded == component:
                break
            component = expanded
        for i in component:
            labels[i] = cluster
        remaining -= component
        cluster += 1
    for i in range(len(points)):
        if i not in core:
            reached = [labels[j] for j in neighbourhoods[i] if j in core]
            if reached:
                labels[i] = min(reached)  # First-discovered core component wins a shared border.
    roles = ["core" if i in core else "noise" if labels[i] == -1 else "border" for i in range(len(points))]
    return {"labels":labels,"roles":roles,"neighbourhoods":neighbourhoods,"cluster_count":cluster}

ambiguous = [[-1,0],[-1.7,0],[-1.7,.2],[-1.7,-.2],[1,0],[1.7,0],[1.7,.2],[1.7,-.2],[0,0]]
noncore_chain = [[-2,0],[-2.7,0],[-2.7,.2],[-2.7,-.2],[-1,0],[0,0],[1,0],[2,0],[2.7,0],[2.7,.2],[2.7,-.2]]
datasets = [db["scale_customers"](db["customers"], unit) for unit in [50,100,200,1000]]
datasets += [line, [[0,0],[0,0],[1,0]], [], ambiguous, noncore_chain]
oracles = []
for points, radius, minimum in product(datasets,[0,.9,1,1.1,math.sqrt(2),1.5,3,10],[1,2,3,4,10]):
    result = db["dbscan"](points,radius,minimum)
    expected = graph_oracle(points,radius,minimum)
    assert result == expected, (points,radius,minimum,result,expected)
    counts = audit(points,radius,minimum)
    assert [row["neighbour_count"] for row in counts] == [len(row) for row in expected["neighbourhoods"]]
    assert [row["core"] for row in counts] == [role == "core" for role in expected["roles"]]
    oracles.append({"points":points,"radius":radius,"minimum":minimum,"result":result})
assert db["dbscan"](ambiguous,1,4)["roles"][-1] == "border"
assert db["dbscan"](ambiguous,1,4)["labels"][-1] == 0
assert db["dbscan"](noncore_chain,1,4)["cluster_count"] == 2
assert db["dbscan"](noncore_chain,1,4)["roles"][5] == "noise"
reverse = db["dbscan"](list(reversed(db["points"])),1,3)
back = list(reversed(reverse["labels"]))
original = db["result"]["labels"]
for i,j in product(range(9),repeat=2):
    assert (original[i]==original[j]) == (back[i]==back[j])

initial = {"means":[2,7],"variances":[4,4],"weights":[.5,.5]}
def direct_membership(x,model):
    densities = [model["weights"][k] * math.exp(-.5*(x-model["means"][k])**2/model["variances"][k]) / math.sqrt(2*math.pi*model["variances"][k]) for k in range(2)]
    total = math.fsum(densities)
    if total == 0:
        return None  # Independent direct-density oracle underflows; log-space code remains valid.
    return [d/total for d in densities]
rows = [direct_membership(x,initial) for x in gm["values"]]
one = gm["fit_gmm"](gm["values"],1,.25)["model"]
for k in range(2):
    mass = math.fsum(row[k] for row in rows)
    mean = math.fsum(row[k]*x for row,x in zip(rows,gm["values"])) / mass
    variance = math.fsum(row[k]*(x-mean)**2 for row,x in zip(rows,gm["values"])) / mass
    assert math.isclose(one["means"][k], mean, rel_tol=1e-12)
    assert math.isclose(one["variances"][k], max(variance,.25), rel_tol=1e-12)
    assert math.isclose(one["weights"][k], mass/len(rows), rel_tol=1e-12)
assert gm["responsibilities"](4.5,initial) == [.5,.5]
assert gm["fit_gmm"](gm["values"],0,.25)["model"] == initial
assert gm["fit_gmm"]([],8,.25) is None
assert gm["fit_gmm"]([1e6]*3,8,.25) is None
fits,queries = [],[]
for data, steps, floor in product([gm["values"],[1,2,7,8],[2,2,2],[4],[],[1e6]*3],[0,1,2,8,20],[.01,.25,1,4]):
    result = gm["fit_gmm"](data,steps,floor)
    if result is not None:
        model = result["model"]
        assert math.isclose(sum(model["weights"]),1,rel_tol=1e-12)
        assert all(v >= floor for v in model["variances"])
        assert len(result["history"]) == steps+1
        assert all(b["log_likelihood"] >= a["log_likelihood"]-1e-9 for a,b in zip(result["history"],result["history"][1:]))
        for x,row in zip(data,result["rows"]):
            assert math.isclose(sum(row),1,rel_tol=1e-12)
            assert row == gm["responsibilities"](x,model)
        for query in [0,4,4.5,5.75,10,100,1e6]:
            r = gm["responsibilities"](query,model)
            assert all(math.isfinite(v) and 0 <= v <= 1 for v in r)
            assert math.isclose(sum(r),1,rel_tol=1e-12)
            if query <= 10 and max(data) <= 8:
                direct = direct_membership(query,model)
                if direct is not None:
                    assert all(math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-24) for a,b in zip(r,direct))
            queries.append({"query":query,"model":model,"result":r})
    fits.append({"data":data,"steps":steps,"floor":floor,"result":result})
same = {"means":[2,2],"variances":[1,1],"weights":[.5,.5]}
assert gm["responsibilities"](100,same) == [.5,.5]
queries.append({"query":100,"model":same,"result":[.5,.5]})
# Customer identifiers/order and the separate query do not alter fitted measurements.
renamed = [{**row,"name":"new"+str(i)} for i,row in enumerate(db["customers"])]
assert db["scale_customers"](renamed,100) == db["points"]
before = gm["fit_gmm"](gm["values"],8,.25)
gm["responsibilities"](0,before["model"])
gm["responsibilities"](100,before["model"])
assert before == gm["fit_gmm"](gm["values"],8,.25)
assert db["customers"][-1]["vector"] == [4,400]

html = (root / "students/TL11/index.html").read_text(encoding="utf-8")
route = re.search(r'<summary>Your exact two-hour route</summary>(.*?)</details>',html,re.S).group(1)
ranges = [(int(a),int(b)) for a,b in re.findall(r'<td>(\d+)–(\d+)</td>',route)]
assert ranges == [(0,10),(10,25),(25,45),(45,55),(55,60),(60,80),(80,95),(95,113),(113,120)]
assert sum(b-a for a,b in ranges) == 120
assert len([e for e in page.elements if "data-complete" in e["attrs"]]) == 8
assert "5.5 of 12 hours" in html and "leaving 6.5" in html
assert all(marker not in html for marker in ["/* COURSE_STYLE */","/* PYTHON_RUNNER */","<!-- WORKSPACE -->"])
fixture = {"elements":fixture_elements(page),"script":page.scripts[0],"dbscan":oracles,"fits":fits,"queries":queries}
(out / "tl11-fixture.json").write_text(json.dumps(fixture,allow_nan=False),encoding="utf-8")
print(f"PASS: {len(pages)} student HTML pages, 3 files, 6 checkpoints, 2 private answers, completed audit/guards, 120-minute route; {len(oracles)} independent density graphs, {len(fits)} EM fits and {len(queries)} membership fixtures.")
