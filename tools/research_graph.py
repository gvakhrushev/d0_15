"""Read conceptual claim links from the registry, separately from formal proof data."""
from __future__ import annotations

from collections import defaultdict, deque
import csv
import json
from pathlib import Path

SCOPE = "Conceptual links (claim → presupposes). Lean proof dependencies and GR acceptance are separate."


def _read(path: Path, column: str) -> dict:
    with path.open(encoding="utf-8", newline="") as stream:
        return {row[column]: row for row in csv.DictReader(stream)}


def _walk(links: dict, start: str, depth: int | None) -> dict:
    """Shortest distance and a reproducible predecessor in one direction only."""
    seen = {start: (0, None)}
    queue = deque([start])
    while queue:
        here = queue.popleft()
        distance = seen[here][0]
        if depth is None or distance < depth:
            for there in sorted(links.get(here, ())):
                if there not in seen:
                    seen[there] = (distance + 1, here)
                    queue.append(there)
    return seen


def graph(root: Path, key: str, depth: int, target: str | None) -> dict:
    """Two bounded neighborhoods or one shortest directed path over the full registry."""
    if depth < 0:
        raise ValueError("depth must be nonnegative")
    reg = root / "02_REGISTRY"
    claims = _read(reg / "claims.csv", "claim_id")
    for name in (key, target):
        if name is not None and name not in claims:
            raise ValueError(f"unknown claim ID {name!r} in 02_REGISTRY/claims.csv")
    ownership = _read(reg / "book_ownership_index.csv", "claim_id")
    assumptions = _read(reg / "assumptions.csv", "assumption_id")
    edges = json.loads((reg / "presupposition_edges.json").read_text(encoding="utf-8"))["edges"]
    forward, backward, evidence = defaultdict(set), defaultdict(set), defaultdict(list)
    for edge in edges:
        a, b = edge["claim"], edge["presupposes"]
        if a not in claims or b not in claims:
            raise ValueError(f"unregistered claim in conceptual edge {a} → {b}")
        evidence[a, b].append(edge)
        forward[a].add(b)
        backward[b].add(a)

    result = dict(scope=SCOPE, claim=key, target=target)
    result["coverage"] = dict(registered=len(claims), linked=len(set(forward) | set(backward)),
                              has_links=key in forward or key in backward)
    ids = {key}
    if target is not None:
        seen = _walk(forward, key, None)
        ids.add(target)
        path = []
        if target in seen:
            node = target
            while node is not None:
                path.append(node)
                node = seen[node][1]
            path.reverse()
            ids.update(path)
        pairs = list(zip(path, path[1:]))
        result["path"] = path
    else:
        result["depth"] = depth
        visible = set()
        for label, links in (("prerequisites", forward), ("consumers", backward)):
            seen = _walk(links, key, depth)
            ids.update(seen)
            result[label] = [dict(id=n, depth=d, via=v) for n, (d, v) in seen.items() if n != key]
            for n, (d, _) in seen.items():
                if d < depth:
                    visible.update((n, m) if label == "prerequisites" else (m, n)
                                   for m in links.get(n, ()))
        pairs = sorted(visible)
    result["edges"] = [e for pair in pairs for e in evidence[pair]]
    nodes = {}
    referenced = set()
    for name in sorted(ids):
        claim = claims[name]
        # These cross-references are asymmetric. Keep their provenance explicit.
        declared = [s for s in claim.get("assumption_ids", "").split(";") if s]
        related = [k for k, row in assumptions.items() if row["claim_id"] == name]
        referenced.update(declared + related)
        nodes[name] = dict(claim, ownership=ownership.get(name),
                           assumption_ids=declared, related_assumption_ids=related)
    result["nodes"] = nodes
    result["assumptions"] = {k: assumptions[k] for k in sorted(referenced) if k in assumptions}
    return result


def render_graph(data: dict, limit: int) -> str:
    """Keep a requested path intact. Limit each neighborhood independently."""
    def describe(name):
        node = data["nodes"][name]
        book = (node["ownership"] or {}).get("primary_book") or node.get("book", "")
        return f"{name}  {book}  {node.get('section', '')}".rstrip()

    key = data["claim"]
    node = data["nodes"][key]
    lines = [data["scope"], describe(key)]
    coverage = data["coverage"]
    if not coverage["has_links"]:
        lines.append(f"No links recorded here. The graph covers {coverage['linked']} of "
                     f"{coverage['registered']} registered IDs. Independence is undetermined.")
    if node.get("release_status"):
        lines.append("Registry status  " + node["release_status"])
    if node.get("python_cert"):
        lines.append("Certificate  " + node["python_cert"])
    if node.get("lean_module"):
        lines.append("Lean  " + node["lean_module"])
    for label, field in (("Declared assumptions", "assumption_ids"),
                         ("Assumption rows naming this claim", "related_assumption_ids")):
        if node[field] and (field == "assumption_ids" or set(node[field]) != set(node["assumption_ids"])):
            lines.append(label + "  " + ", ".join(node[field]))
    if data["target"] is not None:
        path = data["path"]
        if not path:
            lines.append(f"No directed path to {data['target']} in presupposition_edges.json.")
        else:
            lines.append(" → ".join(path))
            for edge in data["edges"]:
                lines.append(f"  {edge['claim']} → {edge['presupposes']}  {edge['evidence']}")
    else:
        for label in ("prerequisites", "consumers"):
            rows = data[label]
            lines.append(f"{label.capitalize()} through depth {data['depth']} ({len(rows)})")
            for row in rows[:limit]:
                via = f" via {row['via']}" if row["depth"] > 1 else ""
                lines.append(f"  [{row['depth']}] {describe(row['id'])}{via}")
            if len(rows) > limit:
                lines.append(f"  … {len(rows) - limit} more")
    return "\n".join(lines)
