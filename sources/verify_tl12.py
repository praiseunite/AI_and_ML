"""Check TL12 model comparison, metric invariants, private answers and DOM fixtures."""
from pathlib import Path
from itertools import product
import json
import math
import re
import statistics
from lesson_checks import check_site,execute,fixture_elements

root = Path(__file__).resolve().parents[1]
out = root/"sources/.verification"
out.mkdir(exist_ok=True)
pages = check_site(root/"students")
page = pages[(root/"students/TL12/index.html").resolve()]
ids = {e["attrs"]["id"]:e for e in page.elements if "id" in e["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert len(examples)==3 and ids["code-editor"]["text"]==examples["segment_compare.py"]
programs = {}
for name,code in examples.items():
    assert code==(root/"students/TL12"/name).read_text(encoding="utf-8")
    programs[name],printed = execute(code)
    if name=="choice_audit.py":
        assert programs[name]["result"] is None and "Starter unfinished" in printed
db,gm = programs["segment_compare.py"],programs["gmm_selection.py"]
assert db["chosen"]["pair_jaccard"]==1
assert db["chosen"]["profiles_second"][0]["mean_spend"]==152.5
assert min(gm["reports"],key=lambda row:row["bic"])["k"]==2
assert max(gm["reports"],key=lambda row:row["validation_mean_ll"])["k"]==3
assert len(page.snippets)==4
for snippet in page.snippets:
    ns,printed = execute(snippet["code"])
    if snippet["kind"]=="logical-error":
        assert ns["agreement"]==.2
    elif "parameters =" in snippet["code"]:
        assert ns["parameters"]==5 and math.isclose(ns["bic"],44.986122886681095)
    elif "common =" in snippet["code"]:
        assert printed.splitlines()==["2 3","0.6666666666666666"]
    else:
        assert ns["distance"]==math.sqrt(2)
guide = (root/"instructor/TL12/teacher_guide.md").read_text(encoding="utf-8")
repairs = re.findall(r"```python\n(.*?)```",guide,re.S)
assert len(repairs)==2
for code in repairs:
    execute(code)
completed = examples["choice_audit.py"]
for key,number,value in [("same_group",1,"labels[i] != -1 and labels[i] == labels[j]"),
                         ("coverage",2,"assigned / len(labels)"),
                         ("agreement",3,"len(first & second) / len(union)")]:
    old=f"{key} = None  # TODO {number}:"
    assert completed.count(old)==1
    completed=completed.replace(old,f"{key} = {value}  # TODO {number}:")
    ns,printed=execute(completed)
    if number != 3:
        assert ns["result"] is None and "Starter unfinished" in printed
assert "agreement = None  # Genuine undefined metric; KEEP this guard." in completed
audit=execute(completed)[0]["run_audit"]
assert audit([0,0,1,1,-1],[8,8,3,3,-1])==dict(pair_jaccard=1,coverage_before=.8,coverage_after=.8)
assert audit([-1]*9,[-1]*9)==dict(pair_jaccard=None,coverage_before=0,coverage_after=0)
assert audit([],[])==dict(pair_jaccard=None,coverage_before=None,coverage_after=None)
try:
    audit([0],[0,0])
except ValueError:
    pass
else:
    raise AssertionError("Mismatched labels accepted")

def graph_oracle(points,radius,minimum):
    neighbourhoods=[[j for j,p in enumerate(points) if math.dist(q,p)<=radius] for q in points]
    core={i for i,n in enumerate(neighbourhoods) if len(n)>=minimum}
    labels=[-1]*len(points)
    remaining=set(core)
    cluster=0
    while remaining:
        component={min(remaining)}
        while True:
            expanded=component|{j for i in component for j in neighbourhoods[i] if j in core}
            if expanded==component:
                break
            component=expanded
        for i in component:
            labels[i]=cluster
        remaining-=component
        cluster+=1
    for i in range(len(points)):
        if i not in core:
            touched=[labels[j] for j in neighbourhoods[i] if j in core]
            if touched:
                labels[i]=min(touched)
    return dict(labels=labels,roles=["core" if i in core else "noise" if labels[i]==-1 else "border" for i in range(len(points))],cluster_count=cluster)

comparisons=[]
for choice,unit,radius,minimum in product(["visits_spend","visits_only","duplicate_spend"],[50,100,1000],db["radius_grid"],[1,3,4]):
    result=db["compare"](db["customers"],db["later_customers"],choice,unit,radius,minimum)
    for records,key in [(db["customers"],"first"),(db["later_customers"],"second")]:
        assert result[key]==graph_oracle(db["represent"](records,choice,unit),radius,minimum)
        for profile in result["profiles_"+key]:
            rows=[row for i,row in enumerate(records) if result[key]["labels"][i]==profile["cluster"]]
            assert profile["mean_visits"]==statistics.mean(row["vector"][0] for row in rows)
            assert math.isclose(profile["mean_spend"],statistics.mean(row["vector"][1] for row in rows))
    comparisons.append(dict(first=db["customers"],second=db["later_customers"],choice=choice,unit=unit,radius=radius,minimum=minimum,result=result))
assert db["compare"]([],[],"visits_spend",100,1,3)["pair_jaccard"] is None
comparisons.append(dict(first=[],second=[],choice="visits_spend",unit=100,radius=1,minimum=3,result=db["compare"]([],[],"visits_spend",100,1,3)))
try:
    db["compare"](db["customers"],list(reversed(db["later_customers"])),"visits_spend",100,1,3)
except ValueError:
    pass
else:
    raise AssertionError("Unaligned IDs accepted")
original=[0]*4+[1]*4+[-1]
renamed=[7]*4+[3]*4+[-1]
labels_list=[original,renamed,[-1]*9,[0]*9,list(range(9)),[0,0,1,1,-1,-1,2,2,-1]]
pair_cases=[]
for first,second in product(labels_list,repeat=2):
    result=dict(pair_jaccard=db["pair_jaccard"](first,second),coverage_before=db["coverage"](first),coverage_after=db["coverage"](second))
    assert audit(first,second)==result
    assert db["pair_jaccard"](first,second)==db["pair_jaccard"](second,first)
    pair_cases.append(dict(first=first,second=second,result=result))
assert db["pair_jaccard"](original,renamed)==1
assert db["pair_jaccard"](original,[0]*9)==1/3
assert db["pair_jaccard"](list(range(9)),list(range(9))) is None
assert db["co_pairs"]([-1,-1,-1])==set()
assert db["profiles"](db["customers"],[-1]*9)==[]
duplicate=db["compare"](db["customers"],db["later_customers"],"duplicate_spend",100,1,3)
assert duplicate["coverage_first"]==duplicate["coverage_second"]==0
assert duplicate["pair_jaccard"] is None

# Direct Gaussian densities independently check the first weighted EM update.
for initial in [[4.5],[2,7],[1,4,7.5]]:
    count=len(initial)
    rows=[]
    for x in gm["training"]:
        density=[math.exp(-.5*(x-m)**2/4)/math.sqrt(8*math.pi)/count for m in initial]
        rows.append([d/math.fsum(density) for d in density])
    fitted=gm["fit_gmm"](gm["training"],initial,1,.25)["model"]
    for k in range(count):
        mass=math.fsum(row[k] for row in rows)
        mean=math.fsum(row[k]*x for row,x in zip(rows,gm["training"]))/mass
        variance=math.fsum(row[k]*(x-mean)**2 for row,x in zip(rows,gm["training"]))/mass
        assert math.isclose(fitted["means"][k],mean,rel_tol=1e-12)
        assert math.isclose(fitted["variances"][k],max(variance,.25),rel_tol=1e-12)
        assert math.isclose(fitted["weights"][k],mass/len(rows),rel_tol=1e-12)
candidate_cases=[]
for train,valid,steps,floor,start in product([gm["training"],[1,2,7,8],[2,2,2],[]],[gm["validation"],[]],[0,1,12],[.01,.25,4],["separated","identical"]):
    reports=gm["candidate_report"](train,valid,steps,floor,start)
    for report in reports:
        assert report["parameters"]==3*report["k"]-1
        fit=report["fit"]
        if fit is None:
            assert report["bic"] is None and report["validation_mean_ll"] is None
            continue
        model=fit["model"]
        assert len(fit["history"])==steps+1
        assert all(b>=a-1e-9 for a,b in zip(fit["history"],fit["history"][1:]))
        assert math.isclose(sum(model["weights"]),1,rel_tol=1e-12)
        assert all(v>=floor for v in model["variances"])
        assert report["bic"]== -2*report["train_ll"]+(3*report["k"]-1)*math.log(len(train))
        for x,row in zip(train,fit["rows"]):
            assert row==gm["responsibilities"](x,model) and math.isclose(sum(row),1,rel_tol=1e-12)
        if steps>0 and report["k"]==1:
            assert math.isclose(model["means"][0],statistics.mean(train))
            assert math.isclose(model["variances"][0],max(statistics.pvariance(train),floor))
        if not valid:
            assert report["validation_mean_ll"] is None
    candidate_cases.append(dict(train=train,valid=valid,steps=steps,floor=floor,start=start,result=reports))
for start in ["separated","identical"]:
    candidate_cases.append(dict(train=gm["training"],valid=gm["validation"],steps=30,floor=.25,start=start,result=gm["candidate_report"](gm["training"],gm["validation"],30,.25,start)))
before=gm["candidate_report"](gm["training"],gm["validation"],12,.25,"separated")
changed=gm["candidate_report"](gm["training"],[30,50],12,.25,"separated")
for a,b in zip(before,changed):
    assert a["fit"]==b["fit"] and a["train_ll"]==b["train_ll"] and a["bic"]==b["bic"]
    assert a["validation_mean_ll"]!=b["validation_mean_ll"]
bad=gm["candidate_report"](gm["training"],gm["validation"],12,.25,"identical")
assert bad[0]==before[0] and bad[2]==before[2]
assert bad[1]["fit"]["model"]["means"][0]==bad[1]["fit"]["model"]["means"][1]
assert math.isclose(bad[1]["train_ll"],before[0]["train_ll"])
assert gm["nominal_bic"](-17,0,2) is None
assert gm["fit_gmm"]([1,2],[],1,.25) is None
collapsed=gm["candidate_report"]([1e6]*2,[],12,.25,"separated")
assert collapsed[0]["fit"] is not None and collapsed[1]["fit"] is None and collapsed[2]["fit"] is None
candidate_cases.append(dict(train=[1e6]*2,valid=[],steps=12,floor=.25,start="separated",result=collapsed))
queries=[]
for report in before+bad:
    for x in [0,4,5.75,100,1e6]:
        result=gm["responsibilities"](x,report["fit"]["model"])
        assert all(math.isfinite(v) and 0<=v<=1 for v in result)
        assert math.isclose(sum(result),1,rel_tol=1e-12)
        queries.append(dict(value=x,model=report["fit"]["model"],result=result))
html=(root/"students/TL12/index.html").read_text(encoding="utf-8")
route=re.search(r'<summary>Your exact two-hour route</summary>(.*?)</details>',html,re.S).group(1)
ranges=[(int(a),int(b)) for a,b in re.findall(r'<td>(\d+)–(\d+)</td>',route)]
assert ranges==[(0,10),(10,25),(25,40),(40,55),(55,60),(60,80),(80,95),(95,113),(113,120)]
assert sum(b-a for a,b in ranges)==120
assert len([e for e in page.elements if "data-complete" in e["attrs"]])==8
assert "6 of 12 hours" in html and "leaving 6" in html
fixture=dict(elements=fixture_elements(page),script=page.scripts[0],comparisons=comparisons,pairs=pair_cases,candidates=candidate_cases,queries=queries)
(out/"tl12-fixture.json").write_text(json.dumps(fixture,allow_nan=False),encoding="utf-8")
print(f"PASS: {len(pages)} HTML pages, 3 programs, 4 checkpoints, 2 private answers, starter/undefined guards, 120-minute route; {len(comparisons)} density comparisons, {len(pair_cases)} pair audits, {len(candidate_cases)} GMM reports, {len(queries)} responsibility cases.")
