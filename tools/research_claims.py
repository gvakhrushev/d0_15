"""Locate records, direct assumptions, literal mentions and candidate declaration lines."""
from __future__ import annotations

from pathlib import Path

if __package__:
    from .audit_lean_claim_references import declarations, module_path
    from .book_claim_coverage import book_references
    from .research_graph import _read
else:
    from audit_lean_claim_references import declarations, module_path
    from book_claim_coverage import book_references
    from research_graph import _read

SCOPE = ("Registry and source locations only. Book mentions, declarations and "
         "registered checks each require a separate reading of their scope.")


def fields(value):
    return [v.strip() for v in value.split(";") if v.strip()]


def find_claims(root: Path, query: str, limit: int) -> dict:
    needle = query.strip().casefold()
    if not needle:
        raise ValueError("provide a claim ID, label, assumption or literal text")
    reg = root / "02_REGISTRY"
    records = _read(reg / "claims.csv", "claim_id")
    aliases = _read(reg / "aliases.csv", "legacy_id")
    assumptions = _read(reg / "assumptions.csv", "assumption_id")
    refs = book_references(root)
    related = {}
    for key, row in assumptions.items():
        related.setdefault(row["claim_id"], []).append(key)

    def mentions(name):
        return [f"{p.relative_to(root)}#L{n}" for p, n in refs.get(name, ())]

    label = aliases.get(needle.upper())
    if label:
        label = dict(label, mentions=mentions(label["legacy_id"]))
        needle = label["canonical_claim_id"].casefold()
    exact = needle.upper()
    matches = []
    source_lines = {name: line for line, name in enumerate(records, 2)}
    if exact in records:
        matches.append((0, exact))
    elif needle:
        for name, row in records.items():
            meta = (row["lean_theorem"], row["lean_module"], row["python_cert"],
                    row["assumption_ids"], *related.get(name, ()))
            if needle in name.casefold():
                matches.append((1, name))
            elif any(needle == item.casefold() for value in meta for item in fields(value)):
                matches.append((2, name))
            elif any(needle in s.casefold() for s in (*row.values(), *meta)):
                matches.append((3, name))

    index = {}
    results = []
    for _, name in sorted(matches)[:limit]:
        row = records[name]
        sites = {}
        for module in fields(row["lean_module"]):
            path = module_path(root, module)
            if path not in index:
                index[path] = declarations(path)
            for term in fields(row["lean_theorem"]):
                lines = index[path].get(term.rsplit(".", 1)[-1], ())
                sites.setdefault(term, []).extend(f"{path.relative_to(root)}#L{n}" for n in lines)
        results.append(dict(
            row, source=f"02_REGISTRY/claims.csv#L{source_lines[name]}",
            mentions=mentions(name), declaration_sites=sites,
            certificates=["04_CERTIFICATES/" + filename for filename in fields(row["python_cert"])],
            declared_assumptions=fields(row["assumption_ids"]),
            related_assumptions=related.get(name, []),
        ))
    keys = {key for result in results
            for key in result["declared_assumptions"] + result["related_assumptions"]}
    if exact in assumptions:
        keys.add(exact)
    return dict(scope=SCOPE, query=query, label=label, match_count=len(matches), results=results,
                assumptions={key: assumptions[key] for key in sorted(keys)})


def render_claims(data):
    lines = [data["scope"]]
    if label := data["label"]:
        target = label["canonical_claim_id"] or "historical label without a release status"
        lines.extend([f"{label['legacy_id']} → {target}", label["note"], *label["mentions"]])
    results = data["results"]
    if not results and not label and not data["assumptions"]:
        lines.append("No registered claim or historical label matched this query.")
    if data["match_count"] > 1:
        lines.append(f"{data['match_count']} matches, showing {len(results)}. Use --claim ID for details.")
    for row in results:
        lines.append(f"{row['claim_id']}  {row['release_status']}  {row['lean_status']}  {row['source']}")
        lines.append(f"  {row['book']}  {row['section']}")
        if data["match_count"] != 1:
            aid = data["query"].strip().upper()
            if aid in row["declared_assumptions"]:
                lines.append("  Claim declares " + aid)
            if aid in row["related_assumptions"]:
                lines.append("  Named by assumption row " + aid)
            continue
        lines.append(row["notes"])
        lines.extend(row["mentions"] or ["No literal ID in the books."])
        for term, sites in row["declaration_sites"].items():
            lines.append(f"  {term}  " + (", ".join(sites) or "no matching declaration"))
        lines.extend(row["certificates"])
        if row["declared_assumptions"]:
            lines.append("Declared by claim  " + ", ".join(row["declared_assumptions"]))
        if row["related_assumptions"]:
            lines.append("Assumption rows naming claim  " + ", ".join(row["related_assumptions"]))
    for key, assumption in data["assumptions"].items():
        if data["match_count"] == 1 or key.casefold() == data["query"].strip().casefold():
            lines.append(f"{key}  {assumption['status']}  {assumption['justification']}")
            lines.append(f"  {assumption['failure_meaning']}")
    return "\n".join(lines)
