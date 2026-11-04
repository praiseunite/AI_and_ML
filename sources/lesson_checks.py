"""Shared structural checks for standalone student lesson files; no browser use."""
from contextlib import redirect_stdout
from html.parser import HTMLParser
from io import StringIO
from urllib.parse import unquote, urlsplit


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
        exec(compile(code, "<lesson-example>", "exec"), namespace)
    return namespace, stream.getvalue()


def check_site(student_root):
    student_root = student_root.resolve()
    pages = {path.resolve(): Page(path.read_text(encoding="utf-8")) for path in student_root.rglob("*.html")}
    for path, page in pages.items():
        ids = [element["attrs"]["id"] for element in page.elements if "id" in element["attrs"]]
        assert len(ids) == len(set(ids)), (path, "duplicate ID")
        for element in page.elements:
            if element["tag"] == "label" and "for" in element["attrs"]:
                assert element["attrs"]["for"] in ids, (path, "missing label target")
        for href in page.links:
            link = urlsplit(href)
            if link.scheme or link.netloc:
                continue
            target = (path.parent / unquote(link.path)).resolve() if link.path else path
            assert target.is_relative_to(student_root), (path, href, "outside student directory")
            assert target.exists(), (path, href, "missing target")
            if link.fragment:
                assert target in pages
                assert unquote(link.fragment) in {element["attrs"].get("id") for element in pages[target].elements}, (path, href, "missing anchor")
    return pages


def fixture_elements(page):
    return [element for element in page.elements if "id" in element["attrs"] or element["tag"] == "label" or
            any(key in element["attrs"] for key in ("data-answer", "data-complete", "data-persist", "data-export", "data-print"))]
