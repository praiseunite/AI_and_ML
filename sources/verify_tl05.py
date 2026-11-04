"""Execute TL5 examples, check page links/schedule, and emit Node test fixtures.

No browser is opened or rendered. Fixtures stay outside the student website.
"""
from contextlib import redirect_stdout
from html.parser import HTMLParser
from io import StringIO
from itertools import product
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import math
import re

root = Path(__file__).resolve().parents[1]
output = root / "sources/.verification"
output.mkdir(exist_ok=True)


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.elements, self.stack, self.links, self.snippets, self.scripts = [], [], [], [], []
        self.pre = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element = {"tag": tag, "attrs": attrs, "text": ""}
        self.elements.append(element)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "pre" and "data-executable" in attrs:
            self.pre = {"kind": attrs["data-executable"], "code": ""}
        if tag not in {"meta", "link", "input", "br", "hr", "img"}:
            self.stack.append(element)

    def handle_data(self, data):
        for element in self.stack:
            element["text"] += data
        if self.pre is not None:
            self.pre["code"] += data

    def handle_endtag(self, tag):
        if tag == "pre" and self.pre is not None:
            self.snippets.append(self.pre)
            self.pre = None
        if tag == "script" and self.stack and self.stack[-1]["tag"] == "script":
            if self.stack[-1]["attrs"].get("type") != "application/json":
                self.scripts.append(self.stack[-1]["text"])
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                self.stack = self.stack[:index]
                break


def execute(code):
    namespace, stream = {"__name__": "__main__"}, StringIO()
    with redirect_stdout(stream):
        exec(compile(code, "<tl5-example>", "exec"), namespace)
    return namespace, stream.getvalue()


pages = {path.resolve(): Page(path.read_text(encoding="utf-8"))
         for path in (root / "students").rglob("*.html")}
for path, page in pages.items():
    ids = [el["attrs"]["id"] for el in page.elements if "id" in el["attrs"]]
    assert len(ids) == len(set(ids)), (path, "duplicate ID")
    for element in page.elements:
        if element["tag"] == "label" and "for" in element["attrs"]:
            assert element["attrs"]["for"] in ids, (path, "missing label target")
    for href in page.links:
        link = urlsplit(href)
        if link.scheme or link.netloc:
            continue
        target = (path.parent / unquote(link.path)).resolve() if link.path else path
        assert target.is_relative_to((root / "students").resolve()), (path, href, "private/outside target")
        assert target.exists(), (path, href, "missing file")
        if link.fragment:
            assert target in pages
            assert unquote(link.fragment) in {el["attrs"].get("id") for el in pages[target].elements}, (path, href, "missing anchor")

page = pages[(root / "students/TL05/index.html").resolve()]
elements = [el for el in page.elements if "id" in el["attrs"] or el["tag"] == "label" or
            any(key in el["attrs"] for key in ("data-answer", "data-complete", "data-persist", "data-export", "data-print"))]
ids = {el["attrs"]["id"]: el for el in elements if "id" in el["attrs"]}
examples = json.loads(ids["python-examples"]["text"])
assert ids["code-editor"]["text"] == examples["practice_foundations.py"]
assert len(examples) == 3
for name, code in examples.items():
    assert code == (root / "students/TL05" / name).read_text(encoding="utf-8")
    namespace, printed = execute(code)
    print(name + ": " + printed.replace("\n", " / ").rstrip(" /"))
    if name == "practice_foundations.py":
        assert namespace["predicted_time"] == 25
        assert math.isclose(namespace["mean_absolute_error"], 20 / 3)
        assert namespace["review_count"] == 1
    elif name == "practice_recommendations.py":
        assert namespace["nearest"]["user"] == "Bola"
        assert [row["title"] for row in namespace["content_ranked"]] == ["Python for AI", "Python Practice"]
        assert math.isclose(namespace["hybrid_ranked"][1]["score"], 17 / 24)
    else:
        assert namespace["preferences"] is None
        assert printed.startswith("Starter is unfinished")

for snippet in page.snippets:
    kind, code = snippet["kind"], snippet["code"]
    if kind == "true":
        execute(code)
    elif kind in {"broken-type", "broken-key"}:
        try:
            execute(code)
        except (TypeError if kind == "broken-type" else KeyError):
            pass
        else:
            raise AssertionError("Intentionally broken code failed to raise its declared error")
    elif kind == "logical-error":
        namespace, _ = execute(code)
        assert namespace["total_error"] == 10

guide = (root / "instructor/TL05/teacher_guide.md").read_text(encoding="utf-8")
guide_code = re.findall(r"```python\n(.*?)```", guide, re.S)
assert len(guide_code) == 4
for code in guide_code:
    execute(code)
worked = guide_code[-1]
expected_default = ["Build with Python", "Applied AI", "Creative Web"]
completed_starter = examples["resource_challenge.py"].replace("return None", "return (features[0] * preferences[0] + features[1] * preferences[1] + features[2] * preferences[2])")
completed_starter = completed_starter.replace("preferences = None", "preferences = [1, 0, 2]")
for source in (worked, completed_starter):
    namespace, _ = execute(source)
    assert [row["title"] for row in namespace["ranked"][:3]] == expected_default
    namespace, _ = execute(source.replace("preferences = [1, 0, 2]", "preferences = [0, 0, 0]"))
    assert namespace["ranked"] == []
    namespace, _ = execute(source.replace("preferences = [1, 0, 2]", "preferences = [0, 1, 0]"))
    assert [row["title"] for row in namespace["ranked"]] == ["AI Explained", "Applied AI"]
    extension = source.replace('    {"title": "Applied AI", "features": [1, 1, 1]},', '    {"title": "Applied AI", "features": [1, 1, 1]},\n    {"title": "AI Workshop", "features": [0, 1, 1]},')
    namespace, _ = execute(extension.replace("preferences = [1, 0, 2]", "preferences = [0, 2, 1]"))
    assert [row["title"] for row in namespace["ranked"][:3]] == ["Applied AI", "AI Workshop", "AI Explained"]

foundation_cases = []
for training, test, threshold in product([[20, 25, 30, 25], [30, 35, 40, 35], [0], [1.5, 2.5], [8, 12, 10]],
                                         [[20, 30, 35], [25, 25, 25], [0], [2.5, 3.5], [5, 5]], [0, 4, 5, 10]):
    code = examples["practice_foundations.py"]
    code = re.sub(r"^training_times = .*$", "training_times = " + repr(training), code, flags=re.M)
    code = re.sub(r"^test_times = .*$", "test_times = " + repr(test), code, flags=re.M)
    code = re.sub(r"^review_threshold = .*$", "review_threshold = " + repr(threshold), code, flags=re.M)
    namespace, printed = execute(code)
    errors = [float(value) for value in re.findall(r"absolute error: ([\d.]+)", printed)]
    foundation_cases.append({"training": training, "test": test, "threshold": threshold,
                             "prediction": namespace["predicted_time"], "mae": namespace["mean_absolute_error"],
                             "reviews": namespace["review_count"], "errors": errors})

recommendation_cases = []
original_ada = '"Ada": {"Python Basics": 5, "AI Concepts": 4}'
for python_rating, ai_rating in product([None, 1, 2, 3, 4, 5], repeat=2):
    ada = {title: rating for title, rating in [("Python Basics", python_rating), ("AI Concepts", ai_rating)] if rating is not None}
    for preferences, weight in product([[2, 1, 0], [0, 0, 0], [0, 0, 2], [0, 1, 0]], [0, 0.5, 1]):
        code = examples["practice_recommendations.py"].replace(original_ada, '"Ada": ' + repr(ada))
        code = code.replace("preferences = [2, 1, 0]", "preferences = " + repr(preferences))
        code = code.replace("content_weight = 0.5", "content_weight = " + repr(weight))
        namespace, _ = execute(code)
        recommendation_cases.append({"ada": ada, "preferences": preferences, "weight": weight,
                                     "neighbor": namespace["nearest"]["user"] if namespace["nearest"] else None,
                                     "content": namespace["content_ranked"][:3],
                                     "collaborative": namespace["collaborative_ranked"][:3],
                                     "hybrid": namespace["hybrid_ranked"][:3]})

html = (root / "students/TL05/index.html").read_text(encoding="utf-8")
schedule = re.findall(r"<tr><td>(\d+)–(\d+)</td>", html)
assert schedule[0][0] == "0" and schedule[-1][1] == "120"
assert all(schedule[i][1] == schedule[i + 1][0] for i in range(len(schedule) - 1))
assert sum(int(end) - int(start) for start, end in schedule) == 120
assert sum("data-complete" in el["attrs"] for el in elements) == 7
assert "--paper:#101a27" in html
assert all(marker not in html for marker in ("/* COURSE_STYLE */", "/* LESSON_SCRIPT */", "/* PYTHON_RUNNER */", "<!-- DEFAULT_CODE -->", "<!-- EXAMPLE_JSON -->"))
assert "Build with Python | match score: 3" not in html  # no hidden independent output key
assert "return None" in examples["resource_challenge.py"]
fixture = {"elements": elements, "script": page.scripts[0], "foundations": foundation_cases, "recommendations": recommendation_cases}
(output / "tl05_fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
(output / "tl05_script.js").write_text(page.scripts[0], encoding="utf-8")
print(f"PASS: {len(pages)} pages' IDs/labels/links, {len(page.snippets)} lesson snippets, private worked answers/starter variants, 120-minute schedule; {len(foundation_cases)} prediction and {len(recommendation_cases)} recommender Python oracles.")
