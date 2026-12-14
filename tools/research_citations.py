"""Trace explicit formula mentions between tagged sections of local GR notes."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import re

if __package__:
    from .research_graph import _walk
else:
    from research_graph import _walk

SCOPE = ("Unverified mentions between tagged sections in D0_GR_*.md. "
         "An arrow points from the citing section to the definition. "
         "Proof dependencies and scientific acceptance require separate evidence.")
TAG = re.compile(r"\\tag\{([A-Za-z]+[0-9]+[A-Za-z]?)\}")
# A TeX command like \in2 is not a reference to IN2.
MENTION = re.compile(
    r"(?<![\w\\])([A-Za-z]+)([0-9]+)([A-Za-z]?)(?:[–—-](?:\1)?([0-9]+))?(?!\w)",
    re.IGNORECASE,
)
# Keep visible captions. Suppress destinations, bare URLs and reference definitions.
HIDDEN = re.compile(
    r"^ {0,3}\[[^]]+\]:\s*\S+|(?<=\])\((?:[^()]|\([^()]*\))*\)"
    r"|(?:[a-zA-Z][\w+.-]*://|www\.)[^\s<>]+|</?[A-Za-z][^>]*>"
)


def _index(root: Path):
    # Import lazily so research_find can expose this lookup from its CLI.
    if __package__:
        from .research_find import RESEARCH, sections
    else:
        from research_find import RESEARCH, sections

    nodes, definitions, refs = {}, defaultdict(list), {}
    for path in sorted((root / RESEARCH).glob("D0_GR_*.md")):
        if not path.is_file() or not path.resolve().is_relative_to(root):
            continue
        name = str(path.relative_to(root))
        for title, lines in sections(path):
            key = name, lines[0][0]
            labels, mentions = [], []
            for line, text in lines:
                visible = HIDDEN.sub(" ", text)
                for tag in TAG.findall(visible):
                    labels.append(tag)
                    definitions[tag.upper()].append((key, line, tag))
                mentions.extend((line, m) for m in MENTION.finditer(TAG.sub(" ", visible)))
            if labels:
                nodes[key] = dict(path=name, line=key[1], heading=title,
                                  labels=list(dict.fromkeys(labels)))
                refs[key] = mentions
    return nodes, definitions, refs


def _edges(definitions, refs):
    # Resolve ranges over existing labels only, even for very large endpoints.
    unique = {k: v[0] for k, v in definitions.items() if len(v) == 1}
    numbers = defaultdict(list)
    for label in unique:
        if match := re.fullmatch(r"([A-Z]+)([0-9]+)", label):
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
              target: str | None = None) -> dict:
    """Walk both neighborhoods or one shortest directed path between tagged sections."""
    if depth < 0:
        raise ValueError("depth must be nonnegative")
    if limit < 1:
        raise ValueError("limit must be positive")
    nodes, definitions, refs = _index(root.resolve())

    def resolve(name):
        matches = definitions.get(name.strip().upper())
        if not matches:
            raise ValueError(f"unknown formula label {name!r} in D0_GR_*.md")
        if len(matches) != 1:
            raise ValueError(f"ambiguous formula label {name!r}: {len(matches)} definitions")
        return matches[0]

    start, at, tag = resolve(label)
    data = dict(label=tag, section=nodes[start], definition_line=at, scope=SCOPE)
    evidence = _edges(definitions, refs)
    forward, reverse = defaultdict(list), defaultdict(list)
    for src, dst in evidence:
        forward[src].append(dst)
        reverse[dst].append(src)

    def edge(src, dst, distance):
        return dict(depth=distance, source=nodes[src], target=nodes[dst],
                    mentions=list(evidence[src, dst].values()))

    if target is not None:
        end, at, tag = resolve(target)
        data.update(target=tag, target_section=nodes[end], target_definition_line=at, path=None)
        seen = _walk(forward, start, None)
        if end in seen:
            path = []
            while end != start:
                distance, previous = seen[end]
                path.append(edge(previous, end, distance))
                end = previous
            data["path"] = path[::-1]
        return data

    data.update(depth=depth, limit=limit)
    for direction, links in (("outgoing", forward), ("incoming", reverse)):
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

    def show(rows):
        for row in rows:
            source, target = row["source"], row["target"]
            lines.append(f"  [{row['depth']}] {source['heading']} → {target['heading']}")
            for ref in row["mentions"]:
                lines.append(f"    {source['path']}:{ref['line']} → {ref['label']}  "
                             f"{target['path']}:{ref['definition_line']}")

    if "path" in data:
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
