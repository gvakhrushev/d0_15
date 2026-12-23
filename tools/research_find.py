#!/usr/bin/env python3
"""Find claims, book sections, GR results, citations, prerequisites and Lean imports locally.

Use gr_assembly.py for reviewed applications and pilot_status.py for pilot work.
This reader neither executes the sources nor interprets a citation as acceptance.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

if __package__:
    from .book_markdown_audit import slug
    from .research_graph import graph, render_graph
    from .research_imports import imports, render_imports
else:
    from book_markdown_audit import slug
    from research_graph import graph, render_graph
    from research_imports import imports, render_imports

ROOT = Path(__file__).resolve().parents[1]
BOOKS = Path("01_BOOKS")
REGISTRY = Path("02_REGISTRY")
RESEARCH = REGISTRY / "research"
STUDIES = Path("90_ARCHIVE/d0_closure_2026_12_22")
NUMBERED = re.compile(r"(?:0[0-9]\.[\w-]+(?:\.[\w-]+)*|7\.\d+[а-яё]?(?:\.\d+)*)", re.I)
GR = RESEARCH / "sources/d0_gr_2026-11-18"
PAPER = RESEARCH / "A4D_NONVACUUM_SAME_REPRESENTATIVE_PAID_SOURCE_RESIDUAL_2026_10_20.md"
INDEX = GR / "FOLLOWUPS_RU.md"
ROUTE = RESEARCH / "D0_GR_PHYSICAL_DYNAMICS_RU.md"
ARGUMENT = RESEARCH / "D0_GR_CLOSURE_CONTRACT_RU.md"
PRICE = re.compile(r"\bCost\s*(?:[-−–]|и|and)\s*Info\b", re.I)
CONTRACT = RESEARCH / "A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md"
HEADING = re.compile(r"^#{1,6}\s+(.+)")
FENCE = re.compile(r"^ {0,3}(~~~+|```+)")
KINDS = ("formula", "heading", "title", "mention")
LINK = re.compile(r"\]\(([^():?#\s]+\.(?:md|lean|py|pdf))(#[^()\s]+)?\)")
PINNED = re.compile(
    r"\]\((https://github\.com/gvakhrushev/d0_15/blob/[0-9a-f]{40}/"
    r"(?:[\w-][\w.-]*/)*[\w-][\w.-]*\.(?:md|lean|py|pdf)(?:#[\w.-]+)?)\)")
DISPLAY = re.compile(r"\\(?:begin|end)\{(?:aligned|align\*?|split|gathered|equation\*?)\}")
SNIPPET = 175


def documents(root: Path):
    paths = [root / PAPER, root / INDEX, root / CONTRACT, root / GR / "README.md",
             *sorted((root / RESEARCH).glob("D0_GR_*.md")),
             *sorted((root / GR / "followups").rglob("*.md")),
             *sorted((root / BOOKS).glob("BOOK_*.md")),
             root / REGISTRY / "frontier/D0_RESEARCH_MONOGRAPH.md",
             root / REGISTRY / "RESEARCH_LEDGER.md", root / RESEARCH / "D0_RESEARCH_MAP_RU.md",
             *sorted((root / REGISTRY / "gr_assembly/reviews").glob("*.md")),
             root / "05_EXPERIMENTS/CausalIntervals/README.md", *sorted((root / STUDIES).glob("*.md"))]
    for path in paths:
        if path.is_file() and path.resolve().is_relative_to(root):
            yield path.relative_to(root)


def matcher(query: str):
    """Match an exact section, a label (including printed ranges), or literal text."""
    key = query.lstrip("§").strip()
    if NUMBERED.fullmatch(key):
        # A sentence may end in a period. A letter or a further component
        # belongs to the section number (07.31, 07.31a and 07.31.1 differ).
        return re.compile(r"(?<![\w.-])" + re.escape(key) + r"(?![\w-]|\.\w)", re.I).search
    if re.fullmatch(r"7[a-z]+(?:\.\d+)*", key, re.I):
        pattern = re.compile(r"(?<!\w)" + re.escape(key) + r"(?!\w|\.\d)", re.I)
        return pattern.search
    if PRICE.fullmatch(key):
        return PRICE.search
    label = re.fullmatch(r"([^\W\d_]+)(\d+)([^\W\d_]?)", query)
    if not label:
        return re.compile(re.escape(query), re.I).search

    prefix, number, suffix = label.groups()
    if suffix:
        return re.compile(r"(?<!\w)" + re.escape(query) + r"(?!\w)", re.I).search
    pattern = re.compile(rf"(?<!\w){prefix}(\d+)(?:[–—-](?:{prefix})?(\d+))?(?!\w)", re.I)

    def match(line):
        for m in pattern.finditer(line):
            if int(m[1]) <= int(number) <= int(m[2] or m[1]):
                return m
        return None

    return match


def sections(path: Path, focus: str = ""):
    """Ignore fenced programs, including Python comments that look like headings."""
    title, lines, fence = "", [], ""
    depth = 0
    with path.open(encoding="utf-8") as stream:
        for n, line in enumerate(stream, 1):
            if fence:
                if line.strip().startswith(fence) and not line.strip().lstrip(fence[0]):
                    fence = ""
                continue
            if opening := FENCE.match(line):
                fence = opening[1]
                continue
            if heading := HEADING.match(line.rstrip()):
                level = len(line) - len(line.lstrip("#"))
                label = heading[1].partition(" ")[0].rstrip(".").casefold()
                # Include examples inside the selected section, stopping at
                # a peer heading or a subsection with its own number.
                if depth and level > depth and not NUMBERED.fullmatch(label):
                    lines.append((n, line.rstrip()))
                    continue
                depth = level if focus and focus == label else 0
                if lines:
                    yield title, lines
                title, lines = heading[1], []
            lines.append((n, line.rstrip()))
    if lines:
        yield title, lines


def links(root: Path, path: Path, lines: list) -> list[str]:
    """Only return existing local targets, keeping published line fragments."""
    found = {}
    for _, line in lines:
        for name, anchor in LINK.findall(line):
            target = (root / path.parent / name).resolve()
            if target.is_relative_to(root) and target.is_file():
                found.setdefault(str(target.relative_to(root)) + anchor, None)
    return list(found)


def study_citations(root: Path, files: list[Path]) -> dict:
    """Index explicit book links to the studies by file and heading, never by title alone."""
    uses = {}
    for book in files:
        if book.parent != BOOKS:
            continue
        section = ""
        for title, lines in sections(root / book):
            label = title.partition(" ")[0].rstrip(".")
            if NUMBERED.fullmatch(label):
                section = "§" + label
            for n, line in lines:
                if STUDIES.name not in line:
                    continue
                for name, fragment in LINK.findall(re.sub(r"`+[^`]*`+", "", line)):
                    path = (root / BOOKS / name).resolve()
                    if not fragment or path.suffix != ".md" or path.parent != root / STUDIES:
                        continue
                    if not path.is_file():
                        continue
                    target = str(path.relative_to(root)) + fragment
                    uses.setdefault(target, []).append(
                        dict(path=str(book), line=n, section=section, target=target))
    return uses


def snippet(line: str, offset: int) -> str:
    start = min(max(0, offset - SNIPPET // 3), max(0, len(line) - SNIPPET))
    return ("…" if start else "") + line[start:start + SNIPPET].strip() + (
        "…" if start + SNIPPET < len(line) else "")


def formula_snippet(lines: list, index: int, tag: re.Match) -> str:
    r"""Keep the last equation and its tag, including wrapped display math."""
    excerpt = tag[0]
    # Inside a display, a continued fraction or closing brace need not
    # start with an operator. Outside one, avoid pulling in preceding prose.
    n, line = lines[index]
    closing = line[tag.end():].strip()
    if not closing and index + 1 < len(lines) and lines[index + 1][0] == n + 1:
        closing = lines[index + 1][1].strip()
    multiline = closing in ("$$", r"\]")
    for i in range(index, -1, -1):
        line = lines[i][1]
        text = (line[:tag.start()] if i == index else line).strip()
        if i != index and (not text or r"\tag{" in text or HEADING.match(text)):
            break
        if text in ("$$", r"\[", r"\]") or (excerpt != tag[0] and text.endswith(r"\\")):
            break
        multiline = multiline or bool(DISPLAY.search(text))
        opening = text.startswith((r"\begin{", "$$", r"\["))
        if text.startswith(("$$", r"\[")):
            text = text[2:].strip()
        text = DISPLAY.sub("", text).strip()
        if text:
            excerpt = text + " " + excerpt
            if len(excerpt) > SNIPPET:
                return "…" + excerpt[-SNIPPET:]
        if (opening or (text and not multiline and not text.startswith(
                ("<", ">", "=", "+", "-", r"\le", r"\ge", r"\approx")))
                or i == 0 or lines[i - 1][0] != lines[i][0] - 1):
            break
    return excerpt


def search(root: Path, query: str, limit: int) -> dict:
    root = root.resolve()
    match = matcher(query)
    tag = re.compile(r"\\tag\{" + re.escape(query) + r"\}", re.I)
    condition = re.fullmatch(r"(?:условие|condition)\s+([A-D])", query, re.I)
    key = query.lstrip("§").strip().casefold()
    number = NUMBERED.fullmatch(key)
    hits = []
    files = list(documents(root))
    citations = None
    for path in files:
        intro, chapter = [], ""
        # Most numbered queries occur in only a handful of documents.
        if number and key not in (root / path).read_text(encoding="utf-8").casefold():
            continue
        focus = key if number and path.parent == BOOKS else ""
        for title, lines in sections(root / path, focus):
            if lines[0][1].startswith("# "):
                intro = lines
                chapter = ""
            elif lines[0][1].startswith("## "):
                chapter = title
            candidates = []
            if path == CONTRACT and condition and title.startswith(condition[1].upper() + ". "):
                candidates.append((KINDS.index("heading"), 0, 0))
            for i, (_, line) in enumerate(lines):
                m = match(line)
                if not m:
                    continue
                if tag.search(line):
                    kind = "formula"
                elif i == 0 and title:
                    kind = "heading" if m.start() <= line.index(title) + 1 else "title"
                else:
                    kind = "mention"
                candidates.append((KINDS.index(kind), i, m.start()))
            if not candidates:
                continue
            rank, i, pos = min(candidates)
            kind = KINDS[rank]
            n, line = lines[i]
            if kind in ("heading", "title"):
                # A short opening excerpt gives context without printing the title twice.
                line = " ".join(text for _, text in lines[1:7])
                pos = 0
            context = lines[i:i + 1]
            if kind in ("heading", "title"):
                context = lines if path == CONTRACT else lines[:7]
            primary = (number and (path.parent == BOOKS or path == ARGUMENT) and
                       title.partition(" ")[0].rstrip(".").casefold() == key)
            if primary:
                context = lines
            targets = links(root, path, context)
            excerpt = snippet(line, pos)
            if kind == "formula":
                excerpt = formula_snippet(lines, i, tag.search(line))
                # Carry only explicit links, retaining the author's original fragment.
                for target in links(root, path, intro):
                    name = target.partition("#")[0]
                    if name == str(CONTRACT) or name.endswith((".py", ".lean")):
                        targets.append(target)
            row = dict(path=str(path), line=n, heading=title, kind=kind,
                       snippet=excerpt, links=list(dict.fromkeys(targets))[:5])
            # Keep citations at a revision separate from files in this checkout.
            pins = dict.fromkeys(url for _, text in context for url in PINNED.findall(text))
            if pins:
                row["pinned"] = list(pins)[:5]
            # Surface the paper, strategic roadmap and register before repeated mentions.
            priority = 0 if path in (ROUTE, INDEX) else 1 if path == PAPER else 2
            if path == ARGUMENT and PRICE.fullmatch(query):
                # The current physical premises are listed here even when no formula is tagged.
                priority, rank = -1, 0
            if primary:
                rank, priority = -1, 0
            elif path.parent == STUDIES:
                # An archived text is a source. Keep the current proof first.
                priority = 3
                if citations is None:
                    citations = study_citations(root, files)
                # A subsection may be cited directly or via its containing chapter.
                cited = [ref for heading in dict.fromkeys((title, chapter)) if heading
                         for ref in citations.get(f"{path}#{slug(heading)}", ())]
                if cited:
                    row["cited_by"] = cited
            hits.append(((rank, priority, str(path), n), row))
    hits.sort(key=lambda item: item[0])
    return dict(query=query, documents=len(files), matching_sections=len(hits),
                results=[row for _, row in hits[:limit]])


def print_sources(row, indent):
    for ref in row.get("cited_by", ()):
        print(f"{indent}← {ref['section']} {ref['path']}:{ref['line']} cites {ref['target']}")
    for target in row["links"]:
        print(indent + "→ " + target)
    for url in row.get("pinned", ()):
        print(indent + "→ Cited revision (not fetched) " + url)


def main(argv=None, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*", help="§07.53, IW34, §7fu, 7ic.33 or a literal phrase")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--citations", metavar="LABEL",
                      help="trace GR formulas and linked source equations (use LABEL@line for a paper label)")
    mode.add_argument("--claim", metavar="ID_OR_TEXT",
                      help="find claims by ID, exact book section (§07.31), text, assumption or topic label")
    mode.add_argument("--status-since", metavar="REV",
                      help="compare declared claim statuses and assumptions with a local Git commit")
    mode.add_argument("--graph", metavar="ID", help="look up a claim and its conceptual links")
    mode.add_argument("--imports", metavar="MODULE_OR_ID",
                      help="trace local Lean imports from a module, file or registered claim")
    direction = parser.add_mutually_exclusive_group()
    direction.add_argument("--reverse", action="store_true",
                           help="with --citations, show one shortest path per citing section")
    direction.add_argument("--common", metavar="LABEL",
                           help="with --citations, trace both formulas to common cited sections within --depth")
    extent = parser.add_mutually_exclusive_group()
    extent.add_argument("--depth", type=int, help="levels in each graph direction (default 1)")
    extent.add_argument("--to", metavar="TARGET", help="shortest forward path in the selected graph")
    parser.add_argument("--limit", type=int, default=8, help="maximum sections or text rows per graph direction (default 8)")
    parser.add_argument("--json", action="store_true", help="machine-readable locations")
    args = parser.parse_args(argv)
    query = " ".join(args.query).strip()
    if args.limit < 1:
        parser.error("--limit must be positive")
    if args.reverse and args.citations is None:
        parser.error("--reverse requires --citations")
    if args.common is not None and args.citations is None:
        parser.error("--common requires --citations")
    if args.status_since is not None:
        if args.query or args.depth is not None or args.to is not None:
            parser.error("use --status-since REV with --limit or --json")
        if __package__:
            from .research_claims import status_changes, render_changes
        else:
            from research_claims import status_changes, render_changes
        try:
            output = status_changes(root, args.status_since, args.limit)
        except (ValueError, OSError) as error:
            parser.error(str(error))
    elif args.claim is not None:
        if args.query or args.depth is not None or args.to is not None:
            parser.error("use --claim with one ID, book section (§07.31) or quoted phrase, --limit and/or --json")
        if __package__:
            from .research_claims import find_claims, render_claims
        else:
            from research_claims import find_claims, render_claims
        try:
            output = find_claims(root, args.claim, args.limit)
            if not (output["results"] or output["label"] or output["assumptions"] or output["topics"]):
                output["research"] = search(root, args.claim.strip(), args.limit)
        except (ValueError, OSError) as error:
            parser.error(str(error))
    elif args.citations is not None:
        if args.query:
            parser.error("run a text search separately from --citations")
        if __package__:
            from .research_citations import citations, render_citations
        else:
            from research_citations import citations, render_citations
        try:
            output = citations(root, args.citations, args.depth if args.depth is not None else 1,
                               args.limit, target=args.to, reverse=args.reverse, common=args.common)
        except (ValueError, OSError) as error:
            parser.error(str(error))
    elif args.graph is not None or args.imports is not None:
        if args.query:
            parser.error("run a text search separately from --graph or --imports")
        key, lookup, render = ((args.graph, graph, render_graph) if args.graph is not None
                               else (args.imports, imports, render_imports))
        try:
            output = lookup(root, key, args.depth if args.depth is not None else 1, args.to)
        except (ValueError, OSError) as error:
            parser.error(str(error))
    else:
        if args.depth is not None or args.to is not None:
            parser.error("--depth and --to require --citations, --graph or --imports")
        if not query or not query.strip("§ "):
            parser.error("provide a nonempty query or --graph ID")
        output = search(root, query, args.limit)
    if args.json:
        print(json.dumps(output, ensure_ascii=False, indent=2))
    elif args.status_since is not None:
        print(render_changes(output))
    elif args.claim is not None:
        print(render_claims(output))
        if output.get("research", {}).get("results"):
            print("Books and research sources outside the claim registry")
            for hit in output["research"]["results"]:
                print(f"  {hit['path']}:{hit['line']}  {hit['heading']}")
                if hit.get("cited_by") or (hit["kind"] == "heading" and Path(hit["path"]).parent == BOOKS):
                    print_sources(hit, "    ")
    elif args.citations is not None:
        print(render_citations(output))
    elif args.graph is not None or args.imports is not None:
        print(render(output, args.limit))
    else:
        print(f"{output['matching_sections']} matching sections in {output['documents']} "
              "local documents searched. Linked files have not been run.")
        for row in output["results"]:
            print(f"{row['path']}:{row['line']} [{row['kind']}] {row['heading']}")
            if row["snippet"]:
                print("  " + row["snippet"])
            print_sources(row, "  ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
