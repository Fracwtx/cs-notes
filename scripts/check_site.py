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
    chapters = {}
    guide = (root / "index.md").read_text(encoding="utf-8")
    config = (root.parent / ".vitepress/config.ts").read_text(encoding="utf-8")
    for doc in root.glob("*.md"):
        text = doc.read_text(encoding="utf-8")
        match = re.match(r"# (\d+|[AB])　", text)
        if not match:
            continue
        ch = match[1]
        if (ch in chapters or f"./{doc.name}" not in guide
                or f"./compiler/{doc.stem}.html" not in home
                or f"'/compiler/{doc.stem}'" not in config
                or f"./answers.md#chapter-{ch.lower()}" not in text):
            raise ValueError(f"Chapter navigation mismatch: {doc.name}")
        chapters[ch] = doc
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
        ch = item[1:].split("-")[0].lstrip("0")
        if status in ("已讲解", "已讲解并验证", "待核实") and (
                ch not in chapters or f"./{chapters[ch].name}#sec-{ch.lower()}-" not in location):
            raise ValueError(f"Coverage row linked to wrong chapter: {item}")
        counts[status] += 1
    if f"当前共 {len(seen)} 项" not in coverage or f"现有 {len(seen)} 项" not in audit:
        raise ValueError("Coverage totals are out of date")
    for state in statuses:
        if f"{state} {counts[state]} 项" not in coverage:
            raise ValueError(f"Outdated coverage count: {state}")
    questions = re.findall(r"^### (\d+|[AB])\.(\d+)　", answers, re.M)
    if set(chapters) != {ch for ch, _ in questions}:
        raise ValueError("Missing chapter or answers")
    for chapter, doc in chapters.items():
        ids = [int(q) for ch, q in questions if ch == chapter]
        text = re.sub(r"```.*?```", "", doc.read_text(encoding="utf-8"), flags=re.S)
        numbers = [int(q) for q in re.findall(r"^(\d+)\. ", text, re.M)]
        if numbers[-len(ids):] != ids:
            raise ValueError(f"Exercise and answer numbers differ in {doc.name}")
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
    with ZipFile(DIST / "compiler/course.zip") as pack:
        root = DIST.parents[1] / "compiler"
        if pack.testzip() is not None:
            raise ValueError("Course archive failed its CRC check")
        for ext in (".md", ".py", ".cpp"):
            if sum(n.endswith(ext) for n in pack.namelist()) != len(list(root.rglob("*" + ext))):
                raise ValueError(f"Missing course files: {ext}")
        if pack.read("编译器工程/知识覆盖清单.md").decode("utf-8").count("| K") != (
                root / "coverage.md").read_text(encoding="utf-8").count("| K"):
            raise ValueError("Stale offline coverage list")
    print(f"{len(pages)} pages, {count} internal links and assets, "
          f"{sum(p.math for p in pages.values())} formulas, "
          f"{sum(p.graphs for p in pages.values())} diagrams")


if __name__ == "__main__":
    check()
