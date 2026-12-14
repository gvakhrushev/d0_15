"""Local Lean header navigation. Registration attaches labels, never import edges."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import re

if __package__:
    from .research_graph import _read, _walk
else:
    from research_graph import _read, _walk

SCOPE = ("Local Lean module imports (source → imported module). "
         "Theorem use and claim prerequisites require separate evidence.")
COMMENT = re.compile(r"--|/-")
BLOCK = re.compile(r"/-|-/")
IMPORT = re.compile(r"(?:(?:public|meta)\s+)*import\s+(?:all\s+)?(\S+)")


def _header(path: Path):
    """Read only the import header, ignoring line comments and nested block comments."""
    level = 0
    with path.open(encoding="utf-8-sig") as stream:
        for number, line in enumerate(stream, 1):
            offset, code = 0, []
            while match := (BLOCK if level else COMMENT).search(line, offset):
                if not level:
                    code.append(line[offset:match.start()])
                    if match[0] == "--":
                        break
                level += 1 if match[0] == "/-" else -1
                offset = match.end()
            else:
                if not level:
                    code.append(line[offset:])
            text = " ".join(code).strip()
            if not text or text in ("module", "prelude"):
                continue
            command = IMPORT.fullmatch(text)
            if not command:
                break
            yield command[1], number


def _distances(links, roots, depth):
    """Pick one shortest predecessor for each node across all registered modules."""
    seen = {}
    for name in roots:
        for node, pair in _walk(links, name, depth).items():
            if node not in seen or pair[0] < seen[node][0]:
                seen[node] = pair
    return seen


def imports(root: Path, key: str, depth: int = 1, target: str | None = None) -> dict:
    if depth < 0:
        raise ValueError("depth must be nonnegative")
    base = root / "03_FORMALIZATION"
    files = [base / "D0.lean", *(base / "D0").rglob("*.lean")]
    directory = base.resolve()
    paths = {".".join(p.relative_to(base).with_suffix("").parts): p for p in files
             if p.is_file() and p.resolve().is_relative_to(directory)}
    claims = _read(root / "02_REGISTRY/claims.csv", "claim_id")
    registered = defaultdict(list)
    modules = {}
    for cid, row in claims.items():
        modules[cid] = sorted({m.strip() for m in row["lean_module"].split(";") if m.strip() in paths})
        for name in modules[cid]:
            registered[name].append(cid)

    def resolve(value):
        if value in modules:
            if not modules[value]:
                raise ValueError(f"claim {value} has no local Lean module")
            return modules[value]
        name = value
        if value.endswith(".lean"):
            name = value.removeprefix("03_FORMALIZATION/").removesuffix(".lean").replace("/", ".")
        if name not in paths:
            raise ValueError(f"unknown local Lean module or claim ID {value!r}")
        return [name]

    roots = resolve(key)
    targets = resolve(target) if target is not None else []
    forward, reverse, lines = defaultdict(set), defaultdict(set), defaultdict(list)
    for source, path in paths.items():
        for name, line in _header(path):
            if name in paths:
                forward[source].add(name)
                reverse[name].add(source)
                lines[source, name].append(line)

    data = dict(scope=SCOPE, query=key, roots=roots, target=target)
    ids = set(roots + targets)
    if target is not None:
        seen = _distances(forward, roots, None)
        candidates = []
        for node in targets:
            if node in seen:
                path = []
                while node is not None:
                    path.append(node)
                    node = seen[node][1]
                candidates.append(path[::-1])
        route = min(candidates, key=lambda p: (len(p), p), default=[])
        ids.update(route)
        data["path"] = route
        pairs = zip(route, route[1:])
    else:
        data["depth"] = depth
        visible = set()
        for label, links in (("imports", forward), ("importers", reverse)):
            seen = _distances(links, roots, depth)
            ids.update(seen)
            data[label] = [dict(id=n, depth=d, via=v) for n, (d, v) in sorted(
                seen.items(), key=lambda item: (item[1][0], item[0])) if d]
            for n, (d, _) in seen.items():
                if d < depth:
                    visible.update((n, m) if label == "imports" else (m, n)
                                   for m in links.get(n, ()))
        pairs = sorted(visible)
    data["nodes"] = {n: dict(path=str(paths[n].relative_to(root)), claims=sorted(registered[n]))
                     for n in sorted(ids)}
    data["edges"] = [dict(source=a, target=b, path=data["nodes"][a]["path"], line=i)
                     for a, b in pairs for i in lines[a, b]]
    return data


def render_imports(data: dict, limit: int) -> str:
    nodes = data["nodes"]

    def describe(name):
        claims = nodes[name]["claims"]
        if len(claims) > 2:
            claims = claims[:2] + [f"+{len(claims) - 2} more in JSON"]
        return name + ("  [" + ", ".join(claims) + "]" if claims else "")

    lines = [data["scope"]]
    for root in data["roots"]:
        lines.append(f"{describe(root)}  {nodes[root]['path']}")
    if data["target"] is not None:
        if not data["path"]:
            lines.append(f"No directed import path to {data['target']}.")
        else:
            lines.append(" → ".join(data["path"]))
            for edge in data["edges"]:
                lines.append(f"  {edge['path']}:{edge['line']} → {describe(edge['target'])}")
        return "\n".join(lines)

    locations = {}
    for edge in data["edges"]:
        locations.setdefault((edge["source"], edge["target"]), f"{edge['path']}:{edge['line']}")
    for label in ("imports", "importers"):
        # Display source modules before the generated aggregate and its package wrapper.
        rows = sorted(data[label], key=lambda row: row["id"] in ("D0.All", "D0"))
        lines.append(f"{label.capitalize()} through depth {data['depth']} ({len(rows)})")
        for row in rows[:limit]:
            name, via = row["id"], row["via"]
            edge = (via, name) if label == "imports" else (name, via)
            lines.append(f"  [{row['depth']}] {describe(name)} via {via}  {locations[edge]}")
        if len(rows) > limit:
            lines.append(f"  … {len(rows) - limit} more")
    return "\n".join(lines)
