"""Trace explicit formula mentions between tagged sections of local GR notes."""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
import re

if __package__:
    from .research_graph import _walk
else:
    from research_graph import _walk

SCOPE = ("Unverified mentions in tagged GR sections and explicit links to the source paper. "
         "An arrow points from the citing section to the definition. "
         "Proof dependencies and scientific acceptance require separate evidence.")
TAG = re.compile(r"\\tag\{([^\W\d_]+[0-9]+[^\W\d_]?)\}")
# A TeX command like \in2 is not a reference to IN2.
MENTION = re.compile(
    r"(?<![\w\\])([^\W\d_]+)([0-9]+)([^\W\d_]?)(?:[–—-](?:\1)?([0-9]+))?(?!\w)",
    re.IGNORECASE,
)
# Keep visible captions. Suppress destinations, bare URLs and reference definitions.
HIDDEN = re.compile(
    r"^ {0,3}\[[^]]+\]:\s*\S+|(?<=\])\((?:[^()]|\([^()]*\))*\)"
    r"|(?:[a-zA-Z][\w+.-]*://|www\.)[^\s<>]+|</?[A-Za-z][^>]*>"
)


# The source paper reuses labels. Only index a printed equation when a
# citation explicitly names it and points at the corresponding local lines.
PAPER_TAG = re.compile(r"^(?:    |\t).*?\s{2,}\(([A-Z]+\d+[a-z]?)\)\s*$")
PAPER_LINK = re.compile(r"\[([^][]+)\]\(([^()\s]+\.md)#L(\d+)(?:-L(\d+))?\)")


def _paper_targets(root, paper, sections, links, nodes):
    """Resolve explicit line references only, keeping label collisions distinct."""
    direct = defaultdict(dict)
    path = root / paper
    if not links or not path.is_file() or not path.resolve().is_relative_to(root):
        return direct
    rows = {}
    for title, block in sections(path):
        for line, text in block:
            if match := PAPER_TAG.match(text):
                rows[line] = match[1], title
    lines = sorted(rows)
    for key, line, caption, low, high in links:
        for at in lines[bisect_left(lines, low):bisect_right(lines, high)]:
            tag, title = rows[at]
            for ref in MENTION.finditer(caption):
                prefix, start, suffix, end = ref.groups()
                if end and not suffix:
                    label = re.fullmatch(re.escape(prefix) + r"([0-9]+)", tag, re.I)
                    if not label or not int(start) <= int(label[1]) <= int(end):
                        continue
                elif tag.upper() != ref[0].upper():
                    continue
                dst = str(paper), at
                nodes[dst] = dict(path=str(paper), line=at, heading=title, labels=[tag])
                direct[key, dst][line, tag] = dict(
                    line=line, label=tag, definition_line=at, text=ref[0])
    return direct


def _index(root: Path):
    # Import lazily so research_find can expose this lookup from its CLI.
    if __package__:
        from .research_find import PAPER, RESEARCH, sections
    else:
        from research_find import PAPER, RESEARCH, sections

    nodes, definitions, refs = {}, defaultdict(list), {}
    paper_links = []
    for path in sorted((root / RESEARCH).glob("D0_GR_*.md")):
        if not path.is_file() or not path.resolve().is_relative_to(root):
            continue
        name = str(path.relative_to(root))
        for title, lines in sections(path):
            key = name, lines[0][0]
            labels, mentions, linked = [], [], []

            for line, text in lines:
                # Never route an explicit paper citation to a local homonym.
                if PAPER.name in text:
                    def capture(link):
                        caption, dest, first, last = link.groups()
                        if dest != PAPER.name:
                            return link[0]
                        linked.append((key, line, caption, int(first), int(last or first)))
                        return " "

                    text = PAPER_LINK.sub(capture, text)
                visible = HIDDEN.sub(" ", text)
                for tag in TAG.findall(visible):
                    labels.append(tag)
                    definitions[tag.upper()].append((key, line, tag))
                mentions.extend((line, m) for m in MENTION.finditer(TAG.sub(" ", visible)))
            if labels:
                nodes[key] = dict(path=name, line=key[1], heading=title,
                                  labels=list(dict.fromkeys(labels)))
                refs[key] = mentions
                paper_links.extend(linked)
    direct = _paper_targets(root, PAPER, sections, paper_links, nodes)
    return nodes, definitions, refs, direct


def _edges(definitions, refs):
    # Resolve ranges over existing labels only, even for very large endpoints.
    unique = {k: v[0] for k, v in definitions.items() if len(v) == 1}
    numbers = defaultdict(list)
    for label in unique:
        if match := re.fullmatch(r"([^\W\d_]+)([0-9]+)", label):
            numbers[match[1]].append((int(match[2]), label))

    evidence = defaultdict(dict)
    for src, mentions in refs.items():
        for line, match in mentions:
            prefix, start, suffix, end = match.groups()
            if end and not suffix:
                lo, hi = int(start), int(end)
                labels = (label for n, label in numbers[prefix.upper()] if lo <= n <= hi)
            else:
                labels = [(prefix + start + suffix).upper()]
            for label in labels:
                if label not in unique:
                    continue
                dst, at, tag = unique[label]
                if src != dst:
                    evidence[src, dst].setdefault((line, tag), dict(
                        line=line, label=tag, definition_line=at, text=match[0]))
    return evidence


def citations(root: Path, label: str, depth: int = 1, limit: int = 8,
              target: str | None = None, *, reverse: bool = False,
              common: str | None = None) -> dict:
    """Find neighborhoods, directed paths or sections cited from both starting points."""
    if depth < 0:
        raise ValueError("depth must be nonnegative")
    if limit < 1:
        raise ValueError("limit must be positive")
    if common is not None and (target is not None or reverse):
        raise ValueError("common citations cannot be combined with a target or reverse paths")
    if reverse and target is not None:
        raise ValueError("reverse citation paths cannot be combined with a target")
    nodes, definitions, refs, direct = _index(root.resolve())
    # Existing note labels keep their meaning. Paper nodes are endpoints,
    # never implicit bridges through plain text in the much larger paper.
    book = defaultdict(dict)
    for _, dst in direct:
        tag = nodes[dst]["labels"][0]
        book[tag.upper()][dst[1]] = dst, dst[1], tag

    def resolve(name):
        label, sep, at = name.strip().upper().partition("@")
        if sep and at.isdecimal() and int(at) in book.get(label, {}):
            return book[label][int(at)]
        matches = definitions.get(label) if not sep else None
        if not matches and not sep and label in book:
            if len(book[label]) > 1:
                choices = ", ".join(f"{label}@{n}" for n in sorted(book[label]))
                raise ValueError(f"ambiguous source label {name!r}, choose {choices}")
            return next(iter(book[label].values()))
        if not matches:
            raise ValueError(f"unknown formula label {name!r} in GR notes or linked paper lines")
        if len(matches) != 1:
            raise ValueError(f"ambiguous formula label {name!r}: {len(matches)} definitions")
        return matches[0]

    start, at, tag = resolve(label)
    data = dict(label=tag, section=nodes[start], definition_line=at, scope=SCOPE)
    evidence = _edges(definitions, refs)
    evidence.update(direct)
    forward, reverse_links = defaultdict(list), defaultdict(list)
    for src, dst in evidence:
        forward[src].append(dst)
        reverse_links[dst].append(src)

    def edge(src, dst, distance):
        return dict(depth=distance, source=nodes[src], target=nodes[dst],
                    mentions=list(evidence[src, dst].values()))

    def forward_path(seen, end):
        path = []
        while seen[end][0]:
            distance, previous = seen[end]
            path.append(edge(previous, end, distance))
            end = previous
        return path[::-1]

    if target is not None:
        end, at, tag = resolve(target)
        data.update(target=tag, target_section=nodes[end], target_definition_line=at, path=None)
        seen = _walk(forward, start, None)
        if end in seen:
            data["path"] = forward_path(seen, end)
        return data

    data.update(depth=depth, limit=limit)
    if common is not None:
        other, at, tag = resolve(common)
        left = _walk(forward, start, depth)
        right = _walk(forward, other, depth)

        def rank(key):
            a, b = left[key][0], right[key][0]
            return max(a, b), a + b, key

        shared = sorted(left.keys() & right.keys(), key=rank)
        matches = [dict(section=nodes[key], left_path=forward_path(left, key),
                        right_path=forward_path(right, key)) for key in shared[:limit]]
        data.update(common=tag, common_section=nodes[other], common_definition_line=at,
                    matches_total=len(shared), matches=matches)
        return data

    if reverse:
        # One predecessor per section, even for cycles and tied shortest paths.
        # Trace only the displayed paths, in the actual direction of citation.
        seen = _walk(reverse_links, start, depth)
        paths = []
        for source, (distance, _) in seen.items():
            if source == start:
                continue
            if len(paths) >= limit:
                break
            path = []
            here = source
            while here != start:
                there = seen[here][1]
                path.append(edge(here, there, len(path) + 1))
                here = there
            paths.append(dict(source=nodes[source], depth=distance, path=path))
        data.update(paths=paths, paths_total=len(seen) - 1)
        return data

    for direction, links in (("outgoing", forward), ("incoming", reverse_links)):
        rows, total = [], 0
        for here, (distance, _) in _walk(links, start, depth).items():
            if distance >= depth:
                continue
            for there in sorted(links[here]):
                total += 1
                if total <= limit:
                    src, dst = (here, there) if direction == "outgoing" else (there, here)
                    rows.append(edge(src, dst, distance + 1))
        data[direction] = rows
        data[direction + "_total"] = total
    return data


def render_citations(data: dict) -> str:
    start = data["section"]
    lines = [data["scope"],
             f"{data['label']}  {start['path']}:{data['definition_line']}  {start['heading']}"]

    def show(rows, *, compact=False):
        for row in rows:
            source, target = row["source"], row["target"]
            mentions = row["mentions"]
            suffix = ""
            if compact:
                # One supporting mention per hop. JSON retains every occurrence.
                if len(mentions) > 1:
                    suffix = f" (+{len(mentions) - 1})"
                mentions = mentions[:1]
            else:
                lines.append(f"  [{row['depth']}] {source['heading']} → {target['heading']}")
            for ref in mentions:
                lines.append(f"    {source['path']}:{ref['line']} → {ref['label']}  "
                             f"{target['path']}:{ref['definition_line']}{suffix}")

    if "matches" in data:
        other = data["common_section"]
        lines.append(f"{data['common']}  {other['path']}:{data['common_definition_line']}  "
                     f"{other['heading']}")
        lines.append(f"Common sections ({len(data['matches'])}/{data['matches_total']})")
        for match in data["matches"]:
            section = match["section"]
            lines.append(f"{', '.join(section['labels'])}  {section['path']}:{section['line']}  "
                         f"{section['heading']}")
            for side, name in (("left_path", data["label"]), ("right_path", data["common"])):
                path = match[side]
                lines.append(f"  From {name} (length {len(path)})")
                show(path, compact=True)
    elif "paths" in data:
        lines.append(f"Shortest paths from citing sections ({len(data['paths'])}/{data['paths_total']})")
        for row in data["paths"]:
            source = row["source"]
            lines.append(f"{', '.join(source['labels'])}  {source['path']}:{source['line']}  "
                         f"{source['heading']}  (length {row['depth']})")
            show(row["path"])
    elif "path" in data:
        end = data["target_section"]
        lines.append(f"{data['target']}  {end['path']}:{data['target_definition_line']}  {end['heading']}")
        if data["path"] is None:
            lines.append("No directed citation path between these sections.")
        elif not data["path"]:
            lines.append("Same section (0 hops).")
        else:
            lines.append(f"Shortest directed citation path (length {len(data['path'])})")
            show(data["path"])
    else:
        for direction in ("outgoing", "incoming"):
            rows = data[direction]
            lines.append(f"{direction.capitalize()} ({len(rows)}/{data[direction + '_total']})")
            show(rows)
    return "\n".join(lines)
