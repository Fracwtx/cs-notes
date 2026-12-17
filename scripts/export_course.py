"""Export the compiler book with relative links and runnable local examples."""
import posixpath
import re
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1] / "docs"
SRC = ROOT / "compiler"
ARCHIVE = ROOT / "public/compiler/course.zip"
INDEX = {"index": "00-阅读指南", "answers": "参考答案", "labs": "实验指南",
         "coverage": "知识覆盖清单", "textbook": "原书目录", "figures": "图表定位",
         "audit": "阅读与核对记录"}


def file_map():
    names = INDEX.copy()
    for p in SRC.glob("*.md"):
        if p.stem not in names:
            chapter = re.match(r"# (\d+|[AB])　", p.read_text(encoding="utf-8"))
            if not chapter:
                raise ValueError(f"Unmapped chapter: {p.name}")
            n = chapter[1]
            names[p.stem] = n.zfill(2) if n.isdigit() else n
    if len(set(names.values())) != len(names):
        raise ValueError("Duplicate output file")
    return names


def convert(text, names, sources, lab):
    text = re.sub(r"\A---\n.*?\n---\n+", "", text, flags=re.S)
    text = re.sub(r"^(#+ .+?) \{#([^}]+)\}$", r'<a id="\2"></a>\n\n\1', text, flags=re.M)
    text = text.replace("先[下载全书离线包](/compiler/course.zip)，解压后进入", "解压后进入")
    text = text.replace("[下载全书离线包](/compiler/course.zip)　", "本离线版")
    text = text.replace("[离线包](/compiler/course.zip)　·　", "")
    text = re.sub("下面的链接供查阅站点仓库中的源码。.*",
                  "实验源码位于 `实验` 文件夹。`check.py` 会读取 `04.md` 和 `05.md`，请保留这些文件名。", text)
    if lab:
        text = re.sub(r"　·　\[下载[^]]*\]\(https://raw\.githubusercontent\.com/[^)]+\)", "", text)
    text = text.replace("](./labs/", "](./实验/")
    for name, local in names.items():
        for prefix in ("./", "../"):
            text = text.replace("](" + prefix + name + ".md", "](" + prefix + local + ".md")

    def embed(m):
        name = m[1]
        lang = "cpp" if name.endswith(".cpp") else "python"
        return f"[本地源文件](./{name})\n\n```{lang}\n{sources[name].rstrip()}\n```"

    return re.sub(r"^<<< @/compiler/labs/(.+)$", embed, text, flags=re.M)


def validate(files):
    links = 0
    for name, text in files.items():
        if not name.endswith(".md"):
            continue
        if "<<< @/" in text:
            raise ValueError(f"Unexpanded source in {name}")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for url in re.findall(r"\]\(([^)]+)\)", text):
            if url.startswith(("https:", "http:")):
                continue
            path, _, fragment = url.partition("#")
            target = posixpath.normpath(posixpath.join(posixpath.dirname(name), path)) if path else name
            if target not in files or (fragment and f'id="{fragment}"' not in files[target]):
                raise ValueError(f"Broken link in {name}: {url}")
            links += 1
    return links


def export():
    names = file_map()
    sources = {p.name: p.read_text(encoding="utf-8") for p in (SRC / "labs").iterdir()
               if p.suffix in (".py", ".cpp")}
    for stem in ("03-lr-parsing", "03-syntax-analysis"):
        sources["check.py"] = sources["check.py"].replace(stem + ".md", names[stem] + ".md")
    files = {"实验/" + name: text for name, text in sources.items()}
    for p in SRC.rglob("*.md"):
        lab = p.parent.name == "labs"
        target = "实验/" + p.name if lab else names[p.stem] + ".md"
        files[target] = convert(p.read_text(encoding="utf-8"), names, sources, lab)
    links = validate(files)
    ARCHIVE.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(ARCHIVE, "w") as archive:
        for name in sorted(files):
            entry = ZipInfo("编译器工程/" + name)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, files[name].encode("utf-8"), compress_type=ZIP_DEFLATED)
    print(f"Exported {len(files)} files with {links} checked local links")


if __name__ == "__main__":
    export()
