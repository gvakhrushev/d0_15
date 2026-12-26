"""Read immutable git objects. Run from repository root. Python 3.9+."""

import subprocess as sp, pathlib as pl, re, csv, io, collections as co, json, hashlib

base = "256d3d715bcd45230117f159df82b8ba2faa845f"
out = pl.Path(__file__).resolve().parent


def git(*a):
    return sp.check_output(["git", *a])


def tree(ref):
    d = {}
    for t in git("ls-tree", "-rz", ref).split(b"\0"):
        if not t:
            continue
        x, p = t.split(b"\t", 1)
        mode, typ, h = x.decode().split()
        assert typ == "blob"
        d[p.decode()] = h
    return d


def emit(name, header, rows):
    with (out / (name + ".tsv")).open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def load(name):
    return list(
        csv.DictReader(
            io.StringIO(
                git("show", base + ":02_REGISTRY/" + name + ".csv").decode("utf8")
            )
        )
    )


files = tree(base)
proc = sp.Popen(["git", "cat-file", "--batch"], stdin=sp.PIPE, stdout=sp.PIPE)


def blob(h):
    proc.stdin.write((h + "\n").encode())
    proc.stdin.flush()
    size = int(proc.stdout.readline().split()[2])
    data = proc.stdout.read(size)
    assert proc.stdout.read(1) == b"\n"
    assert hashlib.sha1(b"blob " + str(size).encode() + b"\0" + data).hexdigest() == h
    return data


claims = load("claims")
ids = {r["claim_id"] for r in claims}
pat = re.compile(r"(?<![\w-])D0-[A-Z0-9]+(?:-[A-Z0-9]+)+")
rules = {
    "граница": r"\b(?:not|cannot|fails?|missing|unless|unresolved|unknown|no.go|open|counterexample|insufficient|outside|without)\b",
    "вход": r"\b(?:let|fix|given|suppose|assume\w*|require\w*|if|hypothes\w*|conditional|provided)\b",
    "вывод": r"\b(?:thus|hence|implies|unique\w*|forces?|proves?|theorem|therefore|iff|must|consequently|exactly)\b",
    "опыт": r"\b(?:data|observ\w*|predict\w*|falsif\w*|experiment\w*|empirical|measurement\w*|calibrat\w*)\b",
}
rules = {k: re.compile(v, re.I) for k, v in rules.items()}
lines = []
sections = []
inventory = []
mentions = co.defaultdict(list)
lean = {}
booktext = ""
stats = co.defaultdict(co.Counter)
extra = []
bybook = {}
for p, h in sorted(
    files.items(), key=lambda x: (not x[0].startswith("01_BOOKS/"), x[0])
):
    data = blob(h)
    area = p.split("/")[0] if "/" in p else "root"
    try:
        if b"\0" in data:
            raise UnicodeError()
        s = data.decode("utf8")
        rows = s.split("\n")
        rows = rows[:-1] if rows[-1] == "" else rows
        typ = "utf8"
    except UnicodeError:
        rows = []
        typ = "binary/other"
    stats[area].update(
        files=1, bytes=len(data), lines=len(rows), text=int(typ == "utf8")
    )
    inventory.append([p, h, len(data), typ, len(rows)])
    if typ != "utf8":
        continue
    if p.endswith(".lean"):
        lean[p] = set(
            re.findall(
                r"(?m)^\s*(?:@\[[^\]\n]+\]\s*)*(?:(?:private|protected|noncomputable|unsafe|partial|local)\s+)*(?:theorem|lemma|def|abbrev|structure|class|inductive|instance|axiom)\s+([^\s(:{]+)",
                s,
            )
        )
        for n, l in enumerate(rows, 1):
            if re.search(r"\b(sorry|admit|axiom)\b", l.split("--")[0]):
                extra.append([p, n, l.strip()[:160]])
    if area != "01_BOOKS":
        continue
    book = p[9:16]
    booktext += s
    sec = ""
    section = None
    fence = False
    bybook[book] = len(rows)
    for n, l in enumerate(rows, 1):
        if l.startswith("```"):
            fence = not fence
        if not fence and (l.startswith("## ") or n == 1):
            sec = l.strip("# ")
            section = [book, n, n, sec, 0, 0, 0, 0, 0]
            sections.append(section)
        section[2] = n
        tags = []
        for j, (k, r) in enumerate(rules.items()):
            if r.search(l):
                tags.append(k)
                section[4 + j] += 1
        hit = sorted(set(pat.findall(l)) & ids)
        for i in hit:
            mentions[i].append(book + ":" + str(n))
        section[8] += len(hit)
        lines.append([book, n, section[1], ",".join(tags), ",".join(hit), l])
emit("lines", "book line start lexical_signals literal_ID text", lines)
emit(
    "sections",
    "book first last title boundary input result observation ID_hits",
    sections,
)
emit("files", "path blob bytes type lines", inventory)
emit("lean_tokens", "path line lexical_hit", extra)
joined = []
for r in claims:
    ms = r["lean_module"].split(";")
    th = r["lean_theorem"].split(";")
    modules = [
        "03_FORMALIZATION/" + x.strip().replace(".", "/") + ".lean"
        for x in ms
        if x.strip().startswith("D0.")
    ]
    names = set().union(*(lean.get(x, set()) for x in modules))
    miss = (
        [
            t
            for t in th
            if t
            and not any(a.split(".")[-1] == t.strip().split(".")[-1] for a in names)
        ]
        if modules
        else []
    )
    joined.append(
        [
            r["claim_id"],
            r["book"],
            r["section"],
            r["release_status"],
            r["lean_status"],
            r["uses_bridge_assumptions"],
            ",".join(mentions[r["claim_id"]]),
            ";".join(x for x in modules if x not in files),
            ";".join(miss),
            r["notes"],
        ]
    )
emit(
    "claims",
    "id book section release lean bridge lines unresolved_paths lexical_misses notes",
    joined,
)
summary = dict(
    base=base,
    areas=stats,
    books=bybook,
    sections=len(sections),
    booklines=len(lines),
    claims=len(claims),
    literal_absent=sum(r["claim_id"] not in booktext for r in claims),
    lean=co.Counter(r["lean_status"] for r in claims),
    release=co.Counter(r["release_status"] for r in claims),
    bridge=co.Counter(r["uses_bridge_assumptions"] for r in claims),
    assumptions=len(load("assumptions")),
    paths_unresolved=sum(bool(a[7]) for a in joined),
    names_unresolved=sum(bool(a[8]) for a in joined),
    lean_tokens=len(extra),
)
proc.stdin.close()
assert proc.wait() == 0
(out / "summary.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
)
print(json.dumps(summary, ensure_ascii=False))
