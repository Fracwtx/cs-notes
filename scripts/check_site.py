"""Check links and fragment IDs against generated files under the real Pages base."""
from html.parser import HTMLParser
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


def check():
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
