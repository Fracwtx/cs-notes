"""Check links and fragment IDs against generated files under the real Pages base."""
from collections import Counter
from html.parser import HTMLParser
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit, urljoin
from zipfile import ZipFile

DIST = Path(__file__).resolve().parents[1] / "docs/.vitepress/dist"
BASE = "/cs-notes/"
HOST = "https://fracwtx.github.io"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.urls = set()
        self.math = self.graphs = 0
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        classes = (attrs.get("class") or "").split()
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag in {"img", "script", "source"} and attrs.get("src"):
            self.urls.add(attrs["src"])
        if tag in {"a", "link"} and attrs.get("href"):
            self.urls.add(attrs["href"])
        self.math += "katex" in classes
        self.graphs += "diagram" in classes
        if "katex-error" in classes:
            raise ValueError("Invalid formula")


def check_curriculum():
    """Fail publication if a chapter and its coverage or answer index disagree."""
    root = DIST.parents[1] / "compiler"
    coverage = (root / "coverage.md").read_text(encoding="utf-8")
    audit = (root / "audit.md").read_text(encoding="utf-8")
    answers = (root / "answers.md").read_text(encoding="utf-8")
    home = (root.parent / "index.md").read_text(encoding="utf-8")
    statuses = ("未处理", "已讲解", "已讲解并验证", "合并至其他章节", "待核实")
    seen = set()
    counts = Counter()
    for line in coverage.splitlines():
        if not line.startswith("| K"):
            continue
        item, origin, topic, importance, location, status = (
            value.strip() for value in line.strip("|").split("|"))
        if item in seen or not re.fullmatch(r"K(?:\d{2}|[AB])-\d{2}", item):
            raise ValueError(f"Invalid or duplicate coverage ID: {item}")
        seen.add(item)
        if status not in statuses or not all((origin, topic, importance, location)):
            raise ValueError(f"Incomplete coverage record: {item}")
        if status in ("已讲解", "已讲解并验证") and ".md#sec-" not in location:
            raise ValueError(f"Missing section link: {item}")
        counts[status] += 1
    if f"当前共 {len(seen)} 项" not in coverage or f"现有 {len(seen)} 项" not in audit:
        raise ValueError("Coverage totals are out of date")
    for state in statuses:
        if f"{state} {counts[state]} 项" not in coverage:
            raise ValueError(f"Outdated coverage count: {state}")
    questions = re.findall(r"^### (\d+|[AB])\.(\d+)　", answers, re.M)
    for chapter in {ch for ch, _ in questions}:
        ids = [int(q) for ch, q in questions if ch == chapter]
        if ids != list(range(1, len(ids) + 1)):
            raise ValueError(f"Check answer numbers for chapter {chapter}")
    if f"<small>{len(questions)} 题</small>" not in home or f"共 {len(questions)} 道自测" not in audit:
        raise ValueError("Question totals are out of date")
    print(f"{len(seen)} knowledge items, {len(questions)} answers")


def check():
    check_curriculum()
    pages = {p.relative_to(DIST).as_posix(): Page(p) for p in DIST.rglob("*.html")}
    errors = []
    count = 0
    for name, page in pages.items():
        for url in page.urls:
            target = urlsplit(urljoin(HOST + BASE + name, url))
            if target.scheme not in {"https", "http"} or target.hostname != urlsplit(HOST).hostname:
                continue
            count += 1
            if not target.path.startswith(BASE):
                errors.append((name, url, "outside base"))
                continue
            path = unquote(target.path[len(BASE):])
            if not path or path.endswith("/"):
                path += "index.html"
            if not (DIST / path).is_file():
                errors.append((name, url, "missing target"))
            elif target.fragment and path in pages and unquote(target.fragment) not in pages[path].ids:
                errors.append((name, url, "missing fragment"))
    if errors:
        raise RuntimeError("\n".join(map(str, errors)))
    with ZipFile(DIST / "compiler/volume-1.zip") as pack:
        if pack.testzip() is not None:
            raise ValueError("Archive integrity check failed")
        if sum(f.endswith(".py") for f in pack.namelist()) != 6:
            raise ValueError("The offline labs are incomplete")
    print(f"{len(pages)} pages, {count} internal links and assets, "
          f"{sum(p.math for p in pages.values())} formulas, "
          f"{sum(p.graphs for p in pages.values())} diagrams")


if __name__ == "__main__":
    check()
