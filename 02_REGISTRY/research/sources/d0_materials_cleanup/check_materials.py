#!/usr/bin/env python3
"""Read-only D0 route checks on Git objects. Standard library, no network.

The input is a revision, never a working copy. No example or embedded command
is executed. See RESULT_RU.md for the supported Markdown and historical routes.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from html import unescape
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
import sys
import tempfile
import unicodedata
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[4]
BASE = "06edfabc016923892e7c2985d202d6ec4dc2e62a"
DIR = "02_REGISTRY/research/sources/d0_materials_cleanup"
REPORT = DIR + "/RESULT_RU.md"
REVIEW = "02_REGISTRY/research/sources/d0_books_maintenance/REVIEW_RU.md"
ENTRY = {"AGENTS.md", "README.md", "00_WORK/README.md", "02_REGISTRY/gr_assembly/README.md",
         "02_REGISTRY/gr_assembly/VIEW.md", REVIEW, REPORT}
SCOPE = re.compile(r"02_REGISTRY/(?:research/)?[^/]+\.md|05_EXPERIMENTS/(?:[^/]+\.md|.+/README\.md)"
                   r"|03_FORMALIZATION/README\.md")
BOOK = re.compile(r"01_BOOKS/BOOK_0[0-9]_[^/]+\.md")
SLUG = "gvakhrushev/d0_15"
GITHUB = "https://github.com/" + SLUG + "/"
OID = re.compile("[0-9a-f]{40}")
LINE = re.compile(r"L([0-9]+)(?:-L?([0-9]+))?")
BR = "\x00"


def git(root, *args, stdin=b""):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0",
               GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR"):
        env.pop(key, None)
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-c", "core.hooksPath=/dev/null",
         "-C", os.fspath(root), *args], input=stdin, env=env)


def require(test, message):
    if not test:
        raise ValueError(message)


def revision(root, name):
    require(name and not name.startswith("-") and not re.search(r"[\0\r\n:]", name),
            f"invalid revision {name!r}")
    sha = git(root, "rev-parse", "--verify", "--end-of-options", name + "^{commit}").decode().strip()
    require(OID.fullmatch(sha), "expected one commit")
    return sha


def tree(root, sha):
    result = {}
    for entry in git(root, "ls-tree", "-rz", "--full-tree", sha).split(b"\0"):
        if entry:
            meta, path = entry.split(b"\t", 1)
            mode, _, oid = meta.decode().split()
            result[path.decode()] = (mode, oid)
    return result


def objects(root, oids):
    """Resolve each distinct blob once. Read its declared byte count, not lines."""
    names = sorted(set(oids))
    for start in range(0, len(names), 96):
        group = names[start:start+96]
        require(all(OID.fullmatch(o) for o in group), "expected blob ids")
        data = git(root, "cat-file", "--batch", stdin=("\n".join(group)+"\n").encode())
        i = 0
        for name in group:
            end = data.index(b"\n", i)
            fields = data[i:end].split()
            require(len(fields) == 3 and fields[:2] == [name.encode(), b"blob"],
                    f"missing blob {name}, check local Git history")
            i = end+1
            end = i+int(fields[2])
            require(data[end:end+1] == b"\n", "incomplete blob")
            yield name, data[i:end]
            i = end+1
        require(i == len(data), "extra Git output")


def lookup(root, keys):
    """Never read a same-named path at HEAD to satisfy an unavailable pin."""
    requests = sorted(set(keys))
    if not requests:
        return {}
    require(all(not re.search(r"[\r\n\0]", k) for k in requests), "unsafe Git path")
    raw = git(root, "cat-file", "--batch-check", stdin=("\n".join(requests)+"\n").encode())
    rows = raw.decode().split("\n")[:-1]
    require(len(rows) == len(requests), "incomplete object lookup")
    result = {}
    for k, row in zip(requests, rows):
        if row == k+" missing":
            continue
        oid, kind, _ = row.split()
        require(OID.fullmatch(oid), "ambiguous object")
        result[k] = (kind, oid)
    return result


@dataclass(frozen=True)
class Link:
    src: str
    line: int
    href: str


@dataclass
class Page:
    links: list[Link]
    anchors: set[str]
    lines: int


def slug(title):
    """Heading text, with visible inline labels and code but without markup."""
    title = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", title)
    title = unescape(re.sub(r"<[^>]*>", "", title)).strip().lower()
    title = re.sub(r"(?<!\w)_{1,2}([^_]+?)_{1,2}(?!\w)", r"\1", title)
    return "".join("-" if c == " " else c for c in title
                   if c in "- _" or unicodedata.category(c)[0] in "LM" or
                   unicodedata.category(c) in ("Nd", "Nl", "Pc"))


FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
ATX = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)\s*$")
SETEXT = re.compile(r"^ {0,3}(?:=+|-+)[ \t]*$")
HTML_ID = re.compile(r"""<(?:a|h[1-6]|span|div)\b[^>]*?\b(?:name|id)\s*=\s*["']([^"']+)["']""", re.I)
HTML_LINK = re.compile(r"""<(?:a|img)\b[^>]*?\b(?:href|src)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
REF = re.compile(r'^\s{0,3}\[(?!\^)([^\]]+)\]:\s*(?:<([^>]+)>|(\S+))')
BARE = re.compile(r"""(?<![\w"])(?:https?://|mailto:)[^\s<>"`\[\]\x00]+""", re.I)
TICKS = re.compile(r"(?<![`\\])(`+)(?!`)(.+?)(?<!`)\1(?!`)")
INLINE_MATH = re.compile(r"\\\(.+?\\\)|(?<![\\$])\$(?![\s$]).+?(?<![\\\s])\$(?![\d$])")
ANGLE = re.compile(r"<!--.*?-->|<(pre|code)\b[^>]*>.*?</\1\s*>", re.I | re.S)


def visible_lines(text):
    """Leave positions intact when masking comments, code and display math."""
    fence = math = None
    previous, indent, in_code = "", 0, False
    text = ANGLE.sub(lambda m: "\n"*m.group().count("\n"), text)
    for number, raw in enumerate(text.split("\n"), 1):
        line = re.sub(r"^(?: {0,3}>[ \t]?)+", "", raw)
        marker = FENCE.match(line)
        if line.strip() and not line.startswith(("    ", "\t")):
            item = re.match(r"^ {0,3}(?:[*+-]|\d+[.)]) +", line)
            indent = item.end() if item else (indent if line.startswith(" ") else 0)
        if not fence and not math and line.strip():
            in_code = (not previous.strip() or in_code) and line.expandtabs(4).startswith(" "*(indent+4))
        previous = line
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not line[marker.end():].strip():
                fence = None
        elif marker:
            fence = marker[1]
        elif math:
            if math in line:
                math = None
        elif in_code:
            pass
        elif line.lstrip().startswith("$$"):
            if "$$" not in line.lstrip()[2:]:
                math = "$$"
        elif line.strip() == r"\[":
            math = r"\]"
        else:
            yield number, line
            continue
        yield number, ""


def destination(line, start):
    """Return URL and exclusive end for ](url), including balanced parens."""
    begin = i = start
    while i < len(line) and line[i] in " \t":
        i += 1
    if line[i:i+1] == "<":
        end = line.find(">", i+1)
        if end < 0:
            return None
        href, i = line[i+1:end], end+1
    else:
        depth, begin = 0, i
        while i < len(line):
            c = line[i]
            if c == "\\":
                i += 2
                continue
            if c.isspace() or (c == ")" and depth == 0):
                break
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
            i += 1
        if depth:
            return None
        href = line[begin:i]
    tail = re.match(r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)""", line[i:])
    if tail:
        return re.sub(r"\\([()<>\\ ])", r"\1", href), i+tail.end()
    return None


# Literal expressions in four unmodified mathematical manuscripts. Mask only
# the inspected expression, never every extensionless URL or its whole line.
NOTATION = ("phi'^[1](x,x)", "phi'^[1](x,y)", "phi'^[1](lambda_a,lambda_b)",
            "Df_L(ρ)_ij=f^[1](l_i,l_j)ρ_ij", "(G⊗I)[P₀⊗X+P₁⊗I](G*⊗I)",
            "-[h_phi'(r0)-h_phi'(r1)](m/d) Dm", r"(E_{\eta,N}[S_{N,x}^{g,F}g](0))",
            r"-2G[g](x)+O(\varepsilon_N^2)")


def line_count(raw):
    return raw.count(b"\n")+int(bool(raw) and not raw.endswith(b"\n"))


def page(path, data, unsupported):
    lines = list(visible_lines(data.decode("utf-8")))
    anchors, seen, links, refs = set(), set(), [], {}
    previous = ""
    for n, line in lines:
        m = ATX.match(line)
        title = re.sub(r"\s+#+\s*$", "", m[1]) if m else ""
        if not m and previous.strip() and SETEXT.fullmatch(line) and not ATX.match(previous):
            title = previous
        previous = line
        if title:
            base = value = slug(title)
            index = 0
            while value in seen:
                index += 1
                value = base+"-"+str(index)
            seen.add(value)
            anchors.add(value)
        if "<" in line:
            anchors.update(unescape(x) for x in HTML_ID.findall(TICKS.sub("", line)))
        if line.lstrip().startswith("[") and (m := REF.match(line)):
            refs.setdefault(" ".join(m[1].casefold().split()), m[2] or m[3])
    continuation = -1
    for n, line in lines:
        if n == continuation:
            line = line[used:]
        if not ("]" in line or "http" in line or "<" in line or refs):
            continue
        clean = TICKS.sub(BR, line)
        if REF.match(clean):
            continue
        if "$" in clean or "\\(" in clean:
            clean = INLINE_MATH.sub(BR, clean)
        if "<" in clean:
            for m in HTML_LINK.finditer(clean):
                links.append(Link(path, n, unescape(next(v for v in m.groups() if v is not None))))
            clean = HTML_LINK.sub(BR, clean)
        if "](" in clean:
            for term in NOTATION:
                clean = clean.replace(term, BR)
        consumed = []
        for m in re.finditer(r"(?<!\\)\]\(", clean):
            if consumed and m.start() < consumed[-1][1]:
                continue
            hit = destination(clean, m.end())
            if not hit and n < len(lines) and not clean[m.end():].strip():
                hit_next = destination(lines[n][1], 0)
                if hit_next:
                    href, used = hit_next
                    hit = href, len(clean)
                    continuation = n+1
            if not hit:
                if re.search(r"[/#]|\.[a-zA-Z]+", clean[m.end():m.end()+240]):
                    unsupported.append(Link(path, n, clean[m.start():m.start()+100]))
                continue
            href, end = hit
            consumed.append((m.start(), end))
            links.append(Link(path, n, unescape(href)))
        for i, j in reversed(consumed):
            clean = clean[:i]+BR+clean[j:]
        if refs:
            for m in re.finditer(r"\[([^\]]+)\](?:\[([^\]]*)\])?", clean):
                name = " ".join((m[2] or m[1]).casefold().split())
                if name in refs:
                    links.append(Link(path, n, unescape(refs[name])))
        for m in BARE.finditer(clean):
            url = m.group().rstrip(".,;:!?*")
            while url.endswith(")") and url.count(")") > url.count("("):
                url = url[:-1]
            links.append(Link(path, n, unescape(url)))
    return Page(links, anchors, line_count(data))


@dataclass(frozen=True)
class Target:
    kind: str
    path: str
    anchor: str = ""
    sha: str = ""

    def key(self):
        return self.sha+":"+self.path if self.path else self.sha


def decode(value):
    text = unquote(value, errors="strict")
    require(not re.search(r"[\0\r\n]", text), "control character in URL")
    return text


def resolve(link):
    p = urlsplit(link.href)
    path, anchor = decode(p.path), decode(p.fragment)
    if p.netloc or p.scheme:
        if p.scheme not in ("https", "http", "mailto", ""):
            raise ValueError("unsupported URL scheme")
        if p.netloc.lower() != "github.com" or not path.startswith("/"+SLUG+"/"):
            return Target("external", link.href)
        bits = path[len(SLUG)+2:].split("/", 2)
        if bits[0] not in ("blob", "tree", "commit"):
            return Target("service", link.href)
        require(len(bits) >= 2 and OID.fullmatch(bits[1]), "expected a full Git commit id")
        dest = bits[2].rstrip("/") if len(bits) == 3 else ""
        require(bits[0] != "commit" or not dest, "path after commit id")
        require(dest != ".." and (not dest or posixpath.normpath(dest) == dest and
                not dest.startswith(("/", "../"))), "invalid pinned path")
        require(bits[0] != "blob" or dest, "empty pinned blob path")
        return Target(bits[0], dest, anchor, bits[1])
    if path:
        dest = posixpath.normpath(posixpath.join(posixpath.dirname(link.src), path))
        require(not dest.startswith(("/", "../")) and dest != "..", "path outside repository")
        if dest == ".":
            dest = ""
    else:
        dest = link.src
    return Target("local", dest, anchor)


def directories(index):
    parents = {""}
    for name in index:
        while "/" in name:
            name = name.rsplit("/", 1)[0]
            if name in parents:
                break
            parents.add(name)
    return parents


def primary(path):
    return bool(SCOPE.fullmatch(path))


def selected(path):
    return primary(path) or BOOK.fullmatch(path) or path in ENTRY


def problem(index, dirs, pins, target):
    """Return a failure or the actual blob needed for the fragment."""
    path = target.path
    if target.sha:
        if pins.get(target.sha, ("",))[0] != "commit":
            return "commit unavailable", None
        obj = pins.get(target.key())
        if not obj:
            return "pinned path missing", None
        kind, oid = obj
        expected = "commit" if target.kind == "tree" and not path else target.kind
        if kind != expected:
            return "wrong Git object type", None
    elif path in dirs:
        kind, oid = "tree", ""
    elif path not in index:
        return "path missing", None
    else:
        mode, oid = index[path]
        if not mode.startswith("100"):
            return "unsupported entry type", None
        kind = "blob"
    if not target.anchor:
        return "", None
    if kind != "blob":
        return "unsupported fragment on "+kind, None
    if not LINE.fullmatch(target.anchor) and not path.lower().endswith((".md", ".markdown")):
        return "unsupported fragment type", None
    return "", oid


def fragment_error(doc, anchor):
    m = LINE.fullmatch(anchor)
    if m:
        start, end = int(m[1]), int(m[2] or m[1])
        if not 1 <= start <= end <= doc.lines:
            return f"bad line range ({doc.lines} lines)"
    elif anchor not in doc.anchors:
        return "missing anchor"
    return ""


def describe(link, reason):
    return {"source": link.src, "line": link.line, "url": link.href, "reason": reason}


def collect(root, index, paths):
    pages, unsupported = {}, []
    by_oid = defaultdict(list)
    for name in paths:
        mode, oid = index[name]
        require(mode.startswith("100"), "expected a regular file: "+name)
        by_oid[oid].append(name)
    for oid, raw in objects(root, by_oid):
        for name in by_oid[oid]:
            pages[name] = page(name, raw, unsupported)
    return pages, unsupported


def historical_routes(root, index, pages, origin):
    """Match the printed crosswalk to actual failing links in the frozen inputs.

    A row identifies a line of the initial revision and a link position there.
    It cannot exempt a new link, a new break, a changed manuscript, a bad pin
    or a broken replacement. The latter is independently checked in the report.
    """
    if REPORT not in pages or not origin:
        return {}
    rows = defaultdict(list)
    for link in pages[REPORT].links:
        rows[link.line].append(link)
    number = re.compile(r"^\| \[[^]]+\]\([^)]+\) \| ([1-9]\d*) \| \[")
    raw = next(objects(root, [index[REPORT][1]]))[1]
    requests = {}
    for n, text in enumerate(raw.decode().split("\n"), 1):
        m = number.match(text)
        if not m:
            continue
        require(len(rows[n]) == 2, f"{REPORT}:{n}: expected a source and a destination")
        src, new = map(resolve, rows[n])
        require(src.kind == "blob" and src.sha == origin and
                src.path.startswith("02_REGISTRY/research/") and primary(src.path)
                and re.fullmatch(r"L[1-9]\d*", src.anchor), f"bad historical origin at {n}")
        require(new.kind in ("local", "blob", "tree") and new != src, f"bad destination at {n}")
        key = (src.path, int(src.anchor[1:]), int(m[1]))
        require(key not in requests, f"repeated historical position at {n}")
        requests[key] = rows[n][1].href
    if not requests:
        return {}
    initial = tree(root, origin)
    dirs = directories(initial)
    old, _ = collect(root, initial, sorted({p for p, _, _ in requests}))
    cache, routes = {}, {}
    for (name, line, pos), href in requests.items():
        items = [x for x in old[name].links if x.line == line]
        require(pos <= len(items), f"{name}:{line}: missing original link {pos}")
        link = items[pos-1]
        dest = resolve(link)
        require(dest.kind == "local", "history requires a relative old target")
        error, oid = problem(initial, dirs, {}, dest)
        if oid:
            if oid not in cache:
                data = next(objects(root, [oid]))[1]
                cache[oid] = page("", data, [])
            error = fragment_error(cache[oid], dest.anchor)
        require(error == "path missing" or error == "missing anchor" or
                error.startswith("bad line range"), f"unconfirmed old failure: {link}")
        if index.get(name) == initial[name]:
            routes[link] = href
    return routes


def first_on_line(root, sha, subset):
    """First appearance of these exact path/blob pairs on the first-parent line."""
    if not subset:
        return {}
    rows = git(root, "--literal-pathspecs", "log", "--first-parent", "-m", "--no-renames",
               "--no-abbrev", "--format=%H", "--raw", "-z", sha, "--", *sorted(subset))
    found, commit = {}, ""
    stream = iter(rows.decode().split("\0"))
    for meta in stream:
        row = meta.strip()
        if row.startswith(":"):
            path = next(stream)
            if path in subset and row.split()[3] == subset[path]:
                found[path] = commit
        elif row:
            require(OID.fullmatch(row), "unexpected Git history record")
            commit = row
    return found


def copies(root, sha, index, pages):
    """Evidence for manual review, not an unused-file detector.

    Exact Markdown edges, names local to an owning packet, literal full paths
    and content pins are separate. Textual matches need not be semantic uses.
    """
    groups = defaultdict(list)
    for path, (mode, oid) in index.items():
        if mode.startswith("100"):
            groups[oid].append(path)
    targets = {p: oid for oid, paths in groups.items()
               if len(paths) > 1 and any(map(primary, paths)) for p in paths}
    if not targets:
        return []
    require(git(root, "rev-parse", "--is-shallow-repository").strip() == b"false",
            "full history required for --copies")
    origins = first_on_line(root, sha, targets)
    digests = {oid: hashlib.sha256(data).hexdigest() for oid, data in objects(root, targets.values())}
    literal, pins, siblings, inbound = (defaultdict(set) for _ in range(4))
    package = {p: "/".join(p.split("/")[:4])+"/" if "/sources/" in p
               else posixpath.dirname(p)+"/" for p in targets}
    for doc in pages.values():
        for link in doc.links:
            try:
                t = resolve(link)
            except ValueError:
                continue
            if t.path in targets and t.kind == "local" and link.src != t.path:
                inbound[t.path].add(f"{link.src}:{link.line}")
    by_pin = {v: k for k, v in digests.items()}
    by_pin.update({k: k for k in digests})
    # Scan each blob once. A few archive indices have long individual lines.
    # Searching for a fixed suffix first avoids a huge regexp on those lines.
    dig = re.compile(rb"[0-9a-f]{40,}")
    endings = defaultdict(list)
    for p in targets:
        endings[Path(p).suffix.encode()].append((p, p.encode(), posixpath.basename(p).encode()))
    for oid, raw in objects(root, groups):
        if b"\0" in raw[:8192]:
            continue
        for m in dig.finditer(raw):
            text = m[0].decode()
            if text in by_pin:
                pins[by_pin[text]].update(groups[oid])
            elif len(text) > 40:
                # Adjacent labels such as "blob" or "SHA256" end in hex digits.
                for key, owner in by_pin.items():
                    if key in text:
                        pins[owner].update(groups[oid])
        for suffix, candidates in endings.items():
            if not suffix or suffix not in raw:
                continue
            for p, pbin, filename in candidates:
                if pbin in raw:
                    literal[p].update(q for q in groups[oid] if q != p)
                for q in groups[oid]:
                    if q != p and q.startswith(package[p]) and filename in raw:
                        siblings[p].add(q)
    return [
        {"blob": oid, "sha256": digests[oid], "pin_mentions": sorted(pins[oid]),
         "paths": [{"path": p, "first_parent_version": origins.get(p),
                    "from_examined_pages": sorted(inbound[p]),
                    "literal_mentions": sorted(literal[p]),
                    "name_in_packet": sorted(siblings[p])}
                   for p in sorted(groups[oid])]}
        for oid in sorted(digests)]



def audit(root, sha, base=None, strict=False, corpus=True, origin=None, with_copies=False):
    index = tree(root, sha)
    dirs = directories(index)
    paths = sorted(p for p in index if selected(p))
    pages, unsupported = collect(root, index, paths)
    broken, history, pending, pins = [], [], [], set()
    counts = Counter(documents=len(paths), scope=sum(map(primary, paths)),
                     books=sum(bool(BOOK.fullmatch(p)) for p in paths))
    if corpus:
        for name in sorted((ENTRY-{REPORT})-set(paths)):
            broken.append(describe(Link(name, 0, ""), "required entry missing"))
        for i in range(10):
            prefix = f"01_BOOKS/BOOK_{i:02}_"
            if sum(p.startswith(prefix) for p in paths) != 1:
                broken.append(describe(Link(prefix, 0, ""), "expected one book"))
    older = tree(root, base) if base else {}
    if base:
        changed = []
        for p in sorted(older):
            if not primary(p):
                continue
            if p not in pages:
                broken.append(describe(Link(p, 0, ""), "source removed or moved"))
            elif index[p] != older[p]:
                changed.append(p)
        original, _ = collect(root, older, changed)
        counts["compared_pages"] = len(changed)
        for p in changed:
            counts["old_anchors"] += len(original[p].anchors)
            for name in sorted(original[p].anchors-pages[p].anchors):
                broken.append(describe(Link(p, 0, "#"+name), "old anchor lost"))
    for name in paths:
        doc = pages[name]
        if primary(name):
            counts["scope_lines"] += doc.lines
        for link in doc.links:
            counts["links"] += 1
            try:
                dest = resolve(link)
            except ValueError as exc:
                broken.append(describe(link, "unsupported: "+str(exc)))
                continue
            counts[dest.kind] += 1
            if dest.kind in ("external", "service"):
                continue
            if dest.sha:
                pins.update((dest.sha, dest.key()))
            pending.append((link, dest))
    counts["commits"] = sum(":" not in k for k in pins)
    resolved = lookup(root, pins)
    errors, fragments = [], defaultdict(list)
    for link, dest in pending:
        error, oid = problem(index, dirs, resolved, dest)
        if error:
            errors.append((link, error))
        elif oid:
            counts["ranges" if LINE.fullmatch(dest.anchor) else "anchors"] += 1
            fragments[oid].append((link, dest))
    cache = {index[p][1]: doc for p, doc in pages.items()}
    for oid, raw in objects(root, set(fragments)-cache.keys()):
        if any(not LINE.fullmatch(t.anchor) for _, t in fragments[oid]):
            cache[oid] = page("", raw, [])
        else:
            cache[oid] = Page([], set(), line_count(raw))
    for oid, refs in fragments.items():
        for link, t in refs:
            error = fragment_error(cache[oid], t.anchor)
            if error:
                errors.append((link, error))
    routes = historical_routes(root, index, pages, origin)
    for link, error in errors:
        if link in routes:
            history.append(dict(describe(link, error), see=routes[link]))
            if not strict:
                continue
        broken.append(describe(link, error))
    broken.extend(describe(x, "unsupported Markdown") for x in unsupported)
    for items in (broken, history):
        items.sort(key=lambda x: (x["source"], x["line"], x["url"], x["reason"]))
    result = dict(commit=sha, preserve_from=base, counts=dict(sorted(counts.items())),
                  history=history, failures=broken)
    if with_copies:
        result["copies"] = copies(root, sha, index, pages)
    return result


def self_test():
    """Detached miniature history. Never use the caller's worktree or index."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        git(root, "init", "-q")

        def save(name, content):
            p = root/name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")

        def commit():
            git(root, "add", "-A")
            git(root, "-c", "user.name=D0", "-c", "user.email=test@example.invalid",
                "-c", "commit.gpgSign=false", "commit", "-qm", "fixture")
            return revision(root, "HEAD")

        guide = "02_REGISTRY/research/Guide.md"
        material = "data/Tree (A).md"
        save("old.md", "# Old\n")
        twin = "02_REGISTRY/Copy.md"
        save(twin, "# Copy\n")
        save("other/Copy.md", "# Copy\n")
        digest = hashlib.sha256(b"# Copy\n").hexdigest()
        save("use.txt", "SHA256"+digest+" "+twin)
        save(material, "# Тест\n## Тест\n<a id=\"ok\"></a>\nlast")
        save(guide, "# Start\n## Unlinked\n[old](wrong.md)\n")
        old = commit()
        (root/"old.md").rename(root/"new.md")
        pin = GITHUB+"blob/"+old+"/old.md"
        save(REPORT, f"| [Origin]({GITHUB}blob/{old}/{guide}#L3) | 1 | [route](../../../../new.md) | |\n")
        receipt = commit()
        matches = copies(root, receipt, tree(root, receipt), {})
        require(len(matches) == 1 and matches[0]["pin_mentions"] == ["use.txt"] and
                matches[0]["paths"][0]["literal_mentions"] == ["use.txt"] and
                [x["first_parent_version"] for x in matches[0]["paths"]] == [old, old],
                "version and literal witnesses for copies")
        reviewed = audit(root, receipt, old, corpus=False, origin=old)
        require(not reviewed["failures"] and len(reviewed["history"]) == 1, "source receipt")
        require(len(audit(root, receipt, old, True, False, old)["failures"]) == 1,
                "strict historical failure")
        save(REPORT, (root/REPORT).read_text().replace("new.md", "absent.md"))
        damaged = commit()
        require(len(audit(root, damaged, old, corpus=False, origin=old)["failures"]) == 1,
                "bad replacement must fail")
        save(REPORT, "# Results\n")
        good = f"""# Start
## Unlinked
[space](<../../{material}#тест-1>)
[escape](../../data/Tree%20%28A%29.md#%D1%82%D0%B5%D1%81%D1%82)
[reference][addr]
[addr]: <../../{material}#ok>
[moved](../../new.md#old)
[old]({pin}#L1)
[dir]({GITHUB}tree/{old}/data)
[two](
../../data/Tree%20(A).md#L1-L4)
[local](#start)
<img src="../../new.md">
[external](https://github.com/another/project/blob/{old}/file)
[review]({GITHUB}pull/1)

`[fake](none)`
<!-- [hidden](gone) -->
~~~~lang
[code](missing)
~~~~
```sh
[ignored](broken)
```

    [indented](void)
"""
        save(guide, good)
        ok = commit()
        save(guide, "[working tree](gone)\n")
        result = audit(root, ok, old, corpus=False)
        require(not result["failures"], result["failures"])
        expected = {"links": 11, "external": 1, "service": 1, "local": 7, "blob": 1, "tree": 1}
        require(all(result["counts"][k] == v for k, v in expected.items()), result["counts"])
        require(audit(root, ok, old, corpus=False) == result, "nondeterminism")
        save(guide, good.replace("## Unlinked\n", "")+f"""
[case](../../New.md)
[gone](../../old.md)
[absent](missing)
[duplicate](<../../{material}#тест-2>)
[range](../../new.md#L1-L2)
[reverse](<../../{material}#L4-L3>)
[pin]({GITHUB}blob/{old}/new.md)
[unknown]({GITHUB}blob/{'f'*40}/new.md)
[moving]({GITHUB}blob/main/new.md)
[escape](../../../outside.md)
[invalid](a%0Ab)
[child](../../data#not-a-heading)
""")
        bad = audit(root, commit(), old, corpus=False)
        detected = Counter(e["reason"].split(" (")[0] for e in bad["failures"])
        required = {"path missing": 3, "missing anchor": 1, "bad line range": 2,
                    "pinned path missing": 1, "commit unavailable": 1, "old anchor lost": 1,
                    "unsupported: expected a full Git commit id": 1,
                    "unsupported: path outside repository": 1,
                    "unsupported: control character in URL": 1,
                    "unsupported fragment on tree": 1}
        require(detected == required, detected)
        save(guide, "# Start\n## Unlinked\n[old](wrong.md)\n[extra](other)\n")
        save(REPORT, f"| [Origin]({GITHUB}blob/{old}/{guide}#L3) | 1 | [route](../../../../new.md) | |\n")
        altered = audit(root, commit(), old, corpus=False, origin=old)
        require(not altered["history"] and len(altered["failures"]) == 2,
                "a changed source cannot borrow an old receipt")
        print("PASS: Git snapshots, anchors, moves, pins, historical routes and negative controls")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--self-test", action="store_true")
    op.add_argument("--ref", help="local commit or ref to inspect")
    parser.add_argument("--preserve-from", default=BASE, help="baseline for old material headings")
    parser.add_argument("--strict-history", action="store_true", help="fail on original links too")
    parser.add_argument("--json", action="store_true", help="full findings as JSON")
    parser.add_argument("--copies", action="store_true", help="include copy provenance in JSON")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    results = audit(ROOT, revision(ROOT, args.ref), revision(ROOT, args.preserve_from),
                    args.strict_history, origin=BASE, with_copies=args.copies)
    if args.json or args.copies:
        print(json.dumps(results, indent=2, ensure_ascii=False, sort_keys=True))
    else:
        print("commit", results["commit"], "preserve from", results["preserve_from"])
        print(" ".join(f"{k}={v}" for k, v in results["counts"].items()))
        print("external and GitHub service URLs are counted only, without network requests")
        for group in ("history", "failures"):
            print(group, len(results[group]))
            for row in results[group]:
                print(f"{row['source']}:{row['line']}: {row['reason']}: {row['url']}"
                      +(" -> "+row["see"] if "see" in row else ""))
    return int(bool(results["failures"]))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit("check_materials: "+str(error))
