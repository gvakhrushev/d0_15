"""Locate records, direct assumptions, literal mentions and candidate declaration lines."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

if __package__:
    from .audit_lean_claim_references import declarations, module_path
    from .book_claim_coverage import book_index
    from .research_graph import _read
    from .frontier_links import topic_rows
else:
    from audit_lean_claim_references import declarations, module_path
    from book_claim_coverage import book_index
    from research_graph import _read
    from frontier_links import topic_rows

SCOPE = ("Registry and source locations only. Book mentions, declarations and "
         "registered checks each require a separate reading of their scope.")


def route_reviews(reg: Path, claim_ids) -> dict:
    """Read only explicit links. A comparison of arguments is not a proof dependency."""
    ledger = json.loads((reg / "forcing_routes.json").read_text(encoding="utf-8"))
    reviews = {}
    for group in ("verified", "repaired", "adjudicated_by_hand"):
        for index, row in enumerate(ledger[group], 1):
            keys = [row["claim_id"]] if "claim_id" in row else row["claim_ids"]
            source = f"02_REGISTRY/forcing_routes.json  {group} #{index}"
            if len(keys) != len(set(keys)):
                raise ValueError(f"{source} repeats a claim")
            for key in keys:
                if key not in claim_ids:
                    raise ValueError(f"{source} references unknown claim {key}")
                reviews.setdefault(key, []).append(dict(row, source=source))
    return reviews


def fields(value):
    return [v.strip() for v in value.split(";") if v.strip()]


STATUS_FIELDS = ("release_status", "lean_status", "uses_bridge_assumptions", "assumption_ids")


def _snapshot(text: str, source: str) -> dict:
    rows = csv.reader(io.StringIO(text, newline=""), strict=True)
    columns = next(rows, [])
    if len(columns) != len(set(columns)) or not {"claim_id", *STATUS_FIELDS} <= set(columns):
        raise ValueError(f"Missing or repeated status columns in {source}")
    index = {}
    end = rows.line_num
    for cells in rows:
        line, end = end + 1, rows.line_num
        if not cells:
            continue
        row = dict(zip(columns, cells))
        key = row.get("claim_id", "").strip()
        if not key or key in index or len(cells) != len(columns):
            raise ValueError(f"Invalid or repeated claim at {source}#L{line}")
        index[key] = dict(row, source=f"{source}#L{line}")
    return index


def status_changes(root: Path, ref: str, limit: int | None = None) -> dict:
    """Compare two actual registers by ID without ranking their scientific content."""
    name = "02_REGISTRY/claims.csv"
    git = ["git", "--no-replace-objects", "-C", str(root)]
    try:
        commit = subprocess.check_output(
            [*git, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"],
            stderr=subprocess.PIPE, text=True).strip()
        saved = subprocess.check_output([*git, "cat-file", "blob", f"{commit}:{name}"],
                                        stderr=subprocess.PIPE)
    except subprocess.CalledProcessError as error:
        raise ValueError(f"Cannot read {name} at local commit {ref!r}") from error
    current = (root / name).read_bytes()
    try:
        before = _snapshot(saved.decode("utf-8-sig"), f"{commit}:{name}")
        after = _snapshot(current.decode("utf-8-sig"), name)
    except csv.Error as error:
        raise ValueError(f"Cannot parse {name}: {error}") from error

    def value(row, field):
        text = row[field].strip()
        return sorted(fields(text)) if field == "assumption_ids" else text

    changes = []
    counts = dict.fromkeys((*STATUS_FIELDS, "added", "removed"), 0)
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if old is None or new is None:
            changed = ["added" if old is None else "removed"]
        else:
            changed = [f for f in STATUS_FIELDS if value(old, f) != value(new, f)]
        if changed:
            for field in changed:
                counts[field] += 1
            changes.append(dict(claim_id=key, before=old, after=new, changed=changed))
    return dict(scope="Declared status and assumptions only. Read both statements before comparing scope.",
                base=commit, current_sha256=hashlib.sha256(current).hexdigest(), counts=counts,
                match_count=len(changes), results=changes[:limit])


def render_changes(data):
    lines = [data["scope"], f"{data['base']} → working tree   {data['match_count']} affected IDs",
             "  ".join(f"{field}={n}" for field, n in data["counts"].items())]
    for row in data["results"]:
        a, b = row["before"], row["after"]
        lines.append(f"{row['claim_id']}  {(b or a)['source']}")
        for field in row["changed"]:
            if a and b:
                lines.append(f"  {field}  {a[field] or '∅'} → {b[field] or '∅'}")
            else:
                lines.append(f"  {field}  {(a or b)['release_status']}")
    if data["match_count"] > len(data["results"]):
        lines.append(f"Showing {len(data['results'])}. Use --limit {data['match_count']} for all IDs.")
    return "\n".join(lines)


def find_claims(root: Path, query: str, limit: int) -> dict:
    needle = query.strip().casefold()
    if not needle:
        raise ValueError("provide a claim ID, label, assumption or literal text")
    reg = root / "02_REGISTRY"
    records = _read(reg / "claims.csv", "claim_id")
    aliases = _read(reg / "aliases.csv", "legacy_id")
    assumptions = _read(reg / "assumptions.csv", "assumption_id")
    reviews = route_reviews(reg, records) if (reg / "forcing_routes.json").is_file() else {}
    refs, headings = book_index(root)
    related = {}
    for key, row in assumptions.items():
        related.setdefault(row["claim_id"], []).append(key)

    def mentions(name):
        return [f"{p.relative_to(root)}#L{n}" for p, n in refs.get(name, ())]

    key = needle.upper()
    label = aliases.get(key)
    topics = [
        dict(row, source=f"02_REGISTRY/frontier/{topic}_frontier.csv#L{number}")
        for topic, table in topic_rows(reg, required=False) for number, row in enumerate(table, 2)
        if key in (row["claim_id"], row["local_label"])
    ]
    if label:
        label = dict(label, mentions=mentions(label["legacy_id"]))
        needle = label["canonical_claim_id"].casefold()
    if topics:
        owners = {row["claim_id"] for row in topics}
        if len(owners) != 1 or (label and label["canonical_claim_id"] not in owners):
            raise ValueError(f"inconsistent registry links for {key}")
        target = owners.pop()
        if target and target not in records:
            raise ValueError(f"unregistered topic result {target}")
        needle = target.casefold()
    exact = needle.upper()
    matches = []
    source_lines = {name: line for line, name in enumerate(records, 2)}
    if needle.startswith("§"):
        # No prefix matching. §01.6 and §01.6.1 name different sections.
        matches = [(0, key) for key, row in records.items() if row["section"].casefold() == needle]
    elif exact in records:
        matches.append((0, exact))
    elif needle:
        slug = "-".join(needle.split())
        for name, row in records.items():
            meta = (row["lean_theorem"], row["lean_module"], row["python_cert"],
                    row["assumption_ids"], *related.get(name, ()))
            if slug == name.casefold().removeprefix("d0-").rsplit("-", 1)[0]:
                matches.append((0, name))
            elif needle in name.casefold() or slug in name.casefold():
                matches.append((1, name))
            elif any(needle == item.casefold() for value in meta for item in fields(value)):
                matches.append((2, name))
            elif any(needle in s.casefold() for s in (*row.values(), *meta,
                                                       headings.get(row["section"], {}).get("title", ""))):
                matches.append((3, name))

    index = {}

    def locations(path, term):
        if path not in index:
            index[path] = declarations(path)
        lines = index[path].get(term.rsplit(".", 1)[-1], ())
        return [f"{path.relative_to(root)}#L{n}" for n in lines]

    results = []
    for _, name in sorted(matches)[:limit]:
        row = records[name]
        sites = {}
        for module in fields(row["lean_module"]):
            path = module_path(root, module)
            for term in fields(row["lean_theorem"]):
                sites.setdefault(term, []).extend(locations(path, term))
        results.append(dict(
            row, source=f"02_REGISTRY/claims.csv#L{source_lines[name]}",
            reading=headings.get(row['section']), mentions=mentions(name), declaration_sites=sites,
            certificates=["04_CERTIFICATES/" + filename for filename in fields(row["python_cert"])],
            declared_assumptions=fields(row["assumption_ids"]),
            related_assumptions=related.get(name, []), route_reviews=reviews.get(name, []),
        ))
    keys = {key for result in results
            for key in result["declared_assumptions"] + result["related_assumptions"]}
    if exact in assumptions:
        keys.add(exact)
    for line, (key, a) in enumerate(assumptions.items(), 2):
        if key not in keys:
            continue
        a["source"] = f"02_REGISTRY/assumptions.csv#L{line}"
        a["declaration_sites"] = []
        a["named_uses"] = [name for name in fields(a.get("used_by_theorem", ""))
                           if name != a["claim_id"]]
        if a.get("lean_file") and a.get("lean_name"):
            path = root / "03_FORMALIZATION" / a["lean_file"]
            a["declaration_sites"] = locations(path, a["lean_name"]) or [str(path.relative_to(root))]
    return dict(scope=SCOPE, query=query, label=label, topics=topics, match_count=len(matches), results=results,
                assumptions={key: assumptions[key] for key in sorted(keys)})


def render_claims(data):
    lines = [data["scope"]]
    if label := data["label"]:
        target = label["canonical_claim_id"] or "historical label without a release status"
        lines.extend([f"{label['legacy_id']} → {target}", label["note"], *label["mentions"]])
    results = data["results"]
    for row in data["topics"]:
        ref = row["local_label"] or row["claim_id"]
        target = row["claim_id"] or "local question without a registered result"
        lines.append(f"{ref}  {row['source']}  {row['status']}")
        if row["local_label"]:
            lines.append(f"  → {target}")
        if row["exact_finite_object"]:
            lines.append("  Scope  " + row["exact_finite_object"])
        if row["exact_missing_artifact"]:
            lines.append("  Open  " + row["exact_missing_artifact"])
        if row["depends_on"]:
            lines.append("  Related inputs  " + row["depends_on"])
    if not results and not label and not data["assumptions"] and not data["topics"]:
        lines.append("No registered claim or historical label matched this query.")
    if data["match_count"] > 1:
        lines.append(f"{data['match_count']} matches, showing {len(results)}. Use --claim ID for details.")
    for row in results:
        lines.append(f"{row['claim_id']}  {row['release_status']}  {row['lean_status']}  {row['source']}")
        reading = row["reading"]
        if reading:
            lines.append(f"  {reading['title']}  {reading['path']}")
        else:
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
        if row["route_reviews"]:
            lines.append("Shared premises and alternatives in 02_REGISTRY/forcing_routes.json")
            for review in row["route_reviews"]:
                lines.append(f"  {review['section']}  {review['object']}")
                lines.append("    " + (review.get("repair") or review["verdict"]))
                if "negative_control" in review:
                    lines.append("    " + review["negative_control"])
        if row["declared_assumptions"]:
            lines.append("Declared by claim  " + ", ".join(row["declared_assumptions"]))
        if row["related_assumptions"]:
            lines.append("Assumption rows naming claim  " + ", ".join(row["related_assumptions"]))
    for key, assumption in data["assumptions"].items():
        if data["match_count"] == 1 or key.casefold() == data["query"].strip().casefold():
            lines.append(f"{key}  {assumption['status']}  {assumption['source']}")
            if assumption["declaration_sites"]:
                lines.append("  " + assumption["lean_name"] + "  " + ", ".join(assumption["declaration_sites"]))
            if assumption["named_uses"]:
                lines.append("  Named uses in ledger  " + ", ".join(assumption["named_uses"]))
            else:
                lines.append("  Scope of " + assumption["claim_id"] + ". No specific theorem named.")
            lines.extend(("  " + assumption["justification"], "  " + assumption["failure_meaning"]))
            if ref := assumption.get("external_source_or_cert"):
                lines.append("  " + ref)
    return "\n".join(lines)
