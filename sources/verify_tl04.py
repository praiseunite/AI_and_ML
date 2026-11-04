"""Check lesson structure, execute its examples, and prepare native Python oracles.

Run first, then run verify_tl04.js with Node. These checks do not render a browser
or prove learner mastery. Generated fixtures live outside the student website.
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
        self.elements = []
        self.stack = []
        self.links = []
        self.snippets = []
        self.script_text = []
        self.current_pre = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        element = {"tag": tag, "attrs": attrs, "text": ""}
        self.elements.append(element)
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "pre" and "data-executable" in attrs:
            self.current_pre = {"kind": attrs["data-executable"], "code": ""}
        if tag not in {"meta", "link", "input", "br", "hr", "img"}:
            self.stack.append(element)

    def handle_endtag(self, tag):
        if tag == "pre" and self.current_pre is not None:
            self.snippets.append(self.current_pre)
            self.current_pre = None
        if tag == "script" and self.stack and self.stack[-1]["tag"] == "script":
            if self.stack[-1]["attrs"].get("type") != "application/json":
                self.script_text.append(self.stack[-1]["text"])
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                self.stack = self.stack[:index]
                break

    def handle_data(self, data):
        for element in self.stack:
            element["text"] += data
        if self.current_pre is not None:
            self.current_pre["code"] += data


def execute(code):
    stream = StringIO()
    namespace = {"__name__": "__main__"}
    with redirect_stdout(stream):
        exec(compile(code, "<lesson-example>", "exec"), namespace)
    return namespace, stream.getvalue()


pages = {path: Page(path.read_text(encoding="utf-8"))
         for path in (root / "students").rglob("*.html")}
for path, page in pages.items():
    identifiers = [e["attrs"]["id"] for e in page.elements if "id" in e["attrs"]]
    assert len(identifiers) == len(set(identifiers)), (path, "duplicate ID")
    for element in page.elements:
        if element["tag"] == "label" and "for" in element["attrs"]:
            assert element["attrs"]["for"] in identifiers, (path, "missing label target")
    for href in page.links:
        link = urlsplit(href)
        if link.scheme or link.netloc:
            continue
        target = (path.parent / unquote(link.path)).resolve() if link.path else path
        assert target.is_relative_to(root / "students"), (path, href, "leaks outside students")
        assert target.exists(), (path, href, "missing target")
        if link.fragment:
            assert target in pages, (path, href)
            ids = {e["attrs"].get("id") for e in pages[target].elements}
            assert unquote(link.fragment) in ids, (path, href, "missing anchor")

page = pages[root / "students/TL04/index.html"]
elements = [e for e in page.elements if "id" in e["attrs"] or
            any(key in e["attrs"] for key in ("data-answer", "data-complete", "data-persist", "data-export", "data-print")) or e["tag"] == "label"]
by_id = {e["attrs"]["id"]: e for e in elements if "id" in e["attrs"]}
examples = json.loads(by_id["python-examples"]["text"])
assert len(examples) == 3
assert by_id["code-editor"]["text"] == examples["collaborative_filter.py"]
for filename, code in examples.items():
    assert code == (root / "students/TL04" / filename).read_text(encoding="utf-8")
    namespace, printed = execute(code)
    print(filename + ": " + printed.replace("\n", " / ").rstrip(" /"))
    if filename == "collaborative_filter.py":
        cf = namespace
        assert namespace["nearest"]["user"] == "Bola"
        assert [row["rating"] for row in namespace["ranked"]] == [5, 4, 2]
    elif filename == "hybrid_recommender.py":
        hybrid = namespace
        assert [row["title"] for row in namespace["ranked"]] == ["Python for AI", "Python Practice", "Web Design"]
        assert math.isclose(namespace["ranked"][1]["score"], 17 / 24)
    else:
        assert namespace["observations"][0][2] is None
        assert printed.splitlines()[1] == "Final observed MSE: 0.109"

for snippet in page.snippets:
    if snippet["kind"] == "true":
        execute(snippet["code"])
    elif snippet["kind"] == "requires-helper":
        exec(snippet["code"], dict(cf))
    elif snippet["kind"] == "broken":
        try:
            execute(snippet["code"])
        except TypeError:
            pass
        else:
            raise AssertionError("Expected None-subscript TypeError")

assert cf["user_similarity"]({}, {}) == 0
assert cf["user_similarity"]({"Python Basics": 5}, {"Python Basics": 5}) == 0
assert math.isclose(cf["user_similarity"]({"Python Basics": 5, "AI Concepts": 4}, {"Python Basics": 4, "AI Concepts": 2}), 0.4)
assert hybrid["content_signal"]([1, 1, 1], [0, 0, 0]) is None
assert hybrid["content_signal"]([0, 0, 1], [2, 1, 0]) == 0
assert hybrid["blend"](None, 0.75, 1) == 0.75
assert hybrid["blend"](0, 0.75, 0.5) == 0.375
assert hybrid["blend"](None, None, 0) is None
assert hybrid["blend"](0.3, None, 0) == 0.3

original_ada = '"Ada": {"Python Basics": 5, "AI Concepts": 4}'
oracles = []
for python_rating, ai_rating in product([None, 1, 2, 3, 4, 5], repeat=2):
    ada = {title: rating for title, rating in [("Python Basics", python_rating), ("AI Concepts", ai_rating)] if rating is not None}
    changed_cf = examples["collaborative_filter.py"].replace(original_ada, '"Ada": ' + repr(ada))
    cf_result, _ = execute(changed_cf)
    for preferences, weight in product([[2, 1, 0], [0, 0, 0], [1, 0, 2], [0, 1, 0]], [0, 0.5, 1]):
        changed_hybrid = examples["hybrid_recommender.py"].replace(original_ada, '"Ada": ' + repr(ada))
        changed_hybrid = changed_hybrid.replace("preferences = [2, 1, 0]", "preferences = " + repr(preferences))
        changed_hybrid = changed_hybrid.replace("content_weight = 0.5", "content_weight = " + repr(weight))
        hybrid_result, _ = execute(changed_hybrid)
        oracles.append({"ada": ada, "preferences": preferences, "weight": weight,
                        "neighbor": cf_result["nearest"]["user"] if cf_result["nearest"] else None,
                        "collaborative": cf_result.get("ranked", [])[:3],
                        "hybrid": hybrid_result["ranked"][:3]})

# The visible schedule is contiguous and ends at 120, including the break.
template = (root / "sources/TL04/lesson.html").read_text(encoding="utf-8")
schedule = re.findall(r"<tr><td>(\d+)–(\d+)</td>", template)
assert schedule[0][0] == "0" and schedule[-1][1] == "120"
assert all(schedule[i][1] == schedule[i + 1][0] for i in range(len(schedule) - 1))
assert sum(int(end) - int(start) for start, end in schedule) == 120
assert sum("data-complete" in e["attrs"] for e in elements) == 8
assert "/* COURSE_STYLE */" not in pages[root / "students/TL04/index.html"].script_text[0]
assert "<!-- DEFAULT_CODE -->" not in (root / "students/TL04/index.html").read_text(encoding="utf-8")

fixture = {"elements": elements, "script": page.script_text[0], "oracles": oracles}
(output / "tl04_fixture.json").write_text(json.dumps(fixture), encoding="utf-8")
(output / "tl04_script.js").write_text(page.script_text[0], encoding="utf-8")
print(f"PASS: {len(pages)} pages' IDs/labels/links; {len(page.snippets)} snippets; 120-minute schedule; {len(oracles)} native Python oracle cases.")
