"""uv run --with markdown==3.8.2 review/build.py"""

import csv, json, markdown, re, html
from pathlib import Path

root = Path(__file__).resolve().parent


def read(name):
    return (root / name).read_text(encoding="utf8")


def table(name):
    with (root / (name + ".tsv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def js(d):
    return json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )


notes = {}
for l in read("notes.txt").splitlines():
    if len(l) == 2:
        b = int(l)
        notes[b] = {}
    else:
        n, c = l.split(" ", 1)
        assert int(n) not in notes[b]
        notes[b][int(n)] = c
books = [{"sections": [], "lines": []} for _ in range(10)]
for r in table("lines"):
    b = int(r["book"][-2:])
    n = int(r["line"])
    assert len(books[b]["lines"]) + 1 == n
    books[b]["lines"].append([r["text"], r["lexical_signals"], r["literal_ID"]])
for r in table("sections"):
    b = int(r["book"][-2:])
    n = int(r["first"])
    k = max(j for j in notes[b] if j <= n)
    books[b]["sections"].append([n, int(r["last"]), r["title"], notes[b][k], k])
assert sum(len(d) for d in notes.values()) == 377
assert sum(len(x["sections"]) for x in books) == 377
assert sum(len(x["lines"]) for x in books) == 15604
assert all(
    any(s[0] == k for s in books[i]["sections"]) for i in notes for k in notes[i]
)
source = (
    "https://github.com/gvakhrushev/d0_15/blob/"
    + json.loads(read("summary.json"))["base"]
    + "/"
)
pages = ""
for k in ("REVIEW", "STRATEGY", "GEODESICS", "EVIDENCE"):
    md = read(k + ".md")
    md = re.sub(
        r"\]\((REVIEW|STRATEGY|GEODESICS|EVIDENCE)\.md\)",
        lambda m: "](#" + m[1].lower() + ")",
        md,
    )
    md = md.replace("](INDEX.html#books)", "](#books)").replace("](../", "](" + source)
    page = markdown.markdown(
        md,
        extensions=["tables", "fenced_code", "toc"],
        extension_configs={
            "toc": {
                "slugify": lambda s, sep: k.lower()
                + "-"
                + re.sub(r"[^a-z0-9а-яё]+", "-", s.lower()).strip("-")
            }
        },
    )
    page = page.replace("<table>", '<div class="scroll"><table>').replace(
        "</table>", "</table></div>"
    )
    pages += '<article id="' + k.lower() + '">' + page + "</article>"
claims = [
    [r[k] for k in ("id", "book", "section", "release", "lean", "lines", "notes")]
    for r in table("claims")
]
assert len(claims) == 889
out = (
    read("template.html")
    .replace("@@PAGES@@", pages)
    .replace("@@DATA@@", js(books))
    .replace("@@CLAIMS@@", js(claims))
)
(root / "INDEX.html").write_text(out, encoding="utf8")
