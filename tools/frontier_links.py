"""Check topic tables and result summaries against the claim registry. Never infer proof from an edge."""
from __future__ import annotations

import csv
import re
from pathlib import Path

TOPICS = ("alpha_dixmier", "continuation", "cosmology", "gauge_matter",
          "higgs_phason", "role_operator", "toral_markov")
COLUMNS = ("claim_id local_label layer status lean_module certificate depends_on "
           "exact_finite_object exact_missing_artifact is_global_blocker").split()
SCOPED = {"CERT-CLOSED", "NO-GO", "PASSPORT-CLOSED", "CORE-FORMALIZED",
          "BRIDGE-ASSUMPTIONS-EXPLICIT"}


def rows(path: Path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


def topic_rows(reg: Path, *, required=True):
    for topic in TOPICS:
        path = reg / "frontier" / (topic + "_frontier.csv")
        if not required and not path.exists():
            continue
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames != COLUMNS:
                raise ValueError(f"{path.name} has missing, reordered or extra fields")
            table = list(reader)
        if not table:
            raise ValueError(f"{path.name} is empty")
        for number, row in enumerate(table, 2):
            if None in row or None in row.values() or any("\n" in v or "\r" in v for v in row.values()):
                raise ValueError(f"{path.name}:{number} expected a complete single-line record")
        yield topic, table


def check_row(row, claims):
    cid, label, status = row["claim_id"], row["local_label"], row["status"]
    if not cid and not label:
        raise ValueError("missing claim and local label")
    if label and (label in claims or not re.fullmatch(r"D0-[A-Z0-9-]+-[0-9]{3}", label)):
        raise ValueError(f"invalid or shadowing local label {label}")
    if cid:
        if cid not in claims:
            raise ValueError(f"unknown claim {cid}")
        for key, ref in (("status", "release_status"), ("lean_module", "lean_module"),
                         ("certificate", "python_cert")):
            if row[key] != claims[cid][ref]:
                raise ValueError(f"{cid} {key} disagrees with claims.csv")
    elif status != "PROOF-TARGET" or row["certificate"] or row["lean_module"]:
        raise ValueError("an unregistered question cannot claim an owner or result")
    if status not in SCOPED | {"PROOF-TARGET"}:
        raise ValueError(f"unrecognized status {status}")
    if row["is_global_blocker"] != str(status == "PROOF-TARGET"):
        raise ValueError("blocker flag disagrees with status")
    artifact = row["exact_missing_artifact"].strip()
    if status == "PROOF-TARGET":
        if len(artifact) < 25 or re.fullmatch(
                r"(needs (proof|work)|future research|tbd|todo|open)[.! ]*", artifact, re.I):
            raise ValueError("missing or placeholder artifact")
    elif artifact or not (row["certificate"].strip() or row["lean_module"].strip()):
        raise ValueError("a scoped result requires an owner and no unresolved row artifact")


def check_topics(reg: Path):
    claims = {r["claim_id"]: r for r in rows(reg / "claims.csv")}
    assumptions = {r["assumption_id"] for r in rows(reg / "assumptions.csv")}
    aliases = {r["legacy_id"]: r["canonical_claim_id"] for r in rows(reg / "aliases.csv")}
    tables = dict(topic_rows(reg))
    labels = {}
    for topic, table in tables.items():
        seen = set()
        for i, row in enumerate(table, 2):
            try:
                check_row(row, claims)
                label, cid = row["local_label"], row["claim_id"]
                if (label or cid) in seen:
                    raise ValueError("duplicate row key")
                seen.add(label or cid)
                if label and (label in assumptions or aliases.get(label, cid) != cid
                              or labels.setdefault(label, cid) != cid):
                    raise ValueError(f"conflicting local label {label}")
            except ValueError as error:
                raise ValueError(f"{topic}_frontier.csv:{i} {error}") from error
    known = claims.keys() | assumptions | labels.keys()
    for topic, table in tables.items():
        for i, row in enumerate(table, 2):
            for ref in filter(None, map(str.strip, row["depends_on"].split(";"))):
                if ref not in known or ref == (row["local_label"] or row["claim_id"]):
                    raise ValueError(f"{topic}_frontier.csv:{i} unknown or self reference {ref}")
    return tables, claims


def check_campaign(reg: Path, topic: str, owners=()):
    """Replay the registered board checks, including mutations on actual records."""
    tables, claims = check_topics(reg)
    table = tables[topic]
    for key in owners:
        if not any(row["claim_id"] == key and row["status"] == "CERT-CLOSED" for row in table):
            raise ValueError(f"{topic} missing CERT-CLOSED campaign result {key}")
    pending = [row for row in table if row["status"] == "PROOF-TARGET"]
    scoped = [row for row in table if row["status"] in SCOPED]
    if not pending or not scoped:
        raise ValueError(f"{topic} expected both scoped results and unresolved work")
    print(f"PASS_ROWS_CONFORMANT  {topic} {len(scoped)} scoped results")
    print(f"PASS_FRONTIER_NONEMPTY  {len(pending)} open questions in this table")
    if owners:
        print(f"PASS_CAMPAIGN_OWNERS_REGISTERED  {len(owners)} scoped results")
    for tag, bad in (
        ("CLOSED_WITHOUT_OWNER", dict(scoped[0], certificate="", lean_module="")),
        ("WRONG_CERTIFICATE", dict(scoped[0], certificate=next(
            r["python_cert"] for r in claims.values() if r["python_cert"]
            and r["python_cert"] != scoped[0]["certificate"]))),
        ("STALE_STATUS", dict(scoped[0], status="PROOF-TARGET", is_global_blocker="True",
                              exact_missing_artifact=pending[0]["exact_missing_artifact"])),
        ("BROAD_ARTIFACT", dict(pending[0], exact_missing_artifact="needs work")),
        ("PROOFTARGET_WITHOUT_ARTIFACT", dict(pending[0], exact_missing_artifact="")),
    ):
        try:
            check_row(bad, claims)
        except ValueError:
            print(f"FAIL_{tag}_REJECTED")
        else:
            raise AssertionError(f"{topic} accepted {tag}")
# Counts describe the specific historical selections. Their status belongs to
# the cited statement only. Cross-references never certify an application.
SUMMARIES = {
    "closure_frontier": (10, "lane"),
    "research_closure_map": (17, "claim_id"),
    "core_completion_inventory": (8, "front"),
    "external_passports": (9, "boundary_id"),
    "passport_index": (5, "passport_id"),
    "root_operator_frontier": (5, "root"),
    "external_primitives": (9, "primitive_id"),
}
CAPSTONE = "D0-FINAL-CORE-COMPLETION-001"
AF_TARGET = "D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001"
AF_FORM = "D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001"


def check_summaries(reg: Path, *, mutations=False):
    def read(name):
        return rows(reg / "frontier" / (name + ".csv"))

    claims = {r["claim_id"]: r for r in rows(reg / "claims.csv")}
    status = {k: r["release_status"] for k, r in claims.items()}
    assumptions = {r["assumption_id"] for r in rows(reg / "assumptions.csv")}
    refs = status.keys() | assumptions
    catalog = {r["primitive_id"] for r in read("extension_primitives")}
    tables = {name: read(name) for name in SUMMARIES}
    local = {r["primitive_id"] for r in tables["external_primitives"] if not r["extension_id"]}
    primitives = catalog | local

    def require(test, message):
        if not test:
            raise ValueError(message)

    def check(name, table):
        n, key = SUMMARIES[name]
        require(len(table) == n and len({r[key] for r in table}) == n, f"expected {n} different {key}s")
        if "claim_id" in table[0]:
            require(len({r["claim_id"] for r in table}) == n, "duplicate primary result")
        for i, r in enumerate(table, 2):
            tag = f"{i} {r[key]}"
            require(None not in r and None not in r.values() and r[key].strip(), f"{tag} incomplete row")
            if "claim_id" in r:
                cid = r["claim_id"]
                require(cid in claims and status[cid] == r["status"], f"{tag} result or status {cid}")
                for col, field in (("lean_module", "lean_module"), ("certificate", "python_cert")):
                    if col in r:
                        require(r[col] == claims[cid][field], f"{tag} incorrect {col}")
            for col, allowed in (("external_passport", refs), ("external_ref", refs),
                                 ("application_ref", refs | primitives), ("related_claims", claims),
                                 ("minimum_new_primitive", primitives), ("primitive", primitives)):
                if r.get(col):
                    values = r[col].split(";")
                    require(len(set(values)) == len(values) and all(v in allowed for v in values)
                            and r.get("claim_id") not in values, f"{tag} invalid {col} {r[col]}")
            if name == "closure_frontier":
                lane = r["lane"].split()[0]
                expected = {"F": "PASSPORT-CLOSED", "H": "EMPIRICAL-PASSPORT",
                            "I": "CERT-CLOSED", "J": "CERT-CLOSED"}.get(lane, "NO-GO")
                require(r["status"] == expected, f"{tag} lane status")
                require(all(r[k].strip() for k in ("frozen_input", "allowed_next_move", "forbidden_route",
                                                   "related_claims", "exit_condition")), f"{tag} application")
                if lane in {"I", "J"}:
                    require(len(r["review_evidence"].strip()) >= 20, f"{tag} missing evidence")
                else:
                    require(r["minimum_new_primitive"] or r["external_passport"], f"{tag} missing input")
            elif name == "research_closure_map":
                need = r["required_for_proposed_extension"]
                require(r["status"] in SCOPED - {"BRIDGE-ASSUMPTIONS-EXPLICIT"} and r["scope"].strip(),
                        f"{tag} missing scoped result")
                require(need in {"True", "False"} and (need == "False" or r["primitive"]),
                        f"{tag} missing primitive")
                if r["open_target"]:
                    require(status.get(r["open_target"]) == "PROOF-TARGET", f"{tag} target is not open")
            elif name == "external_passports":
                owner, kind = r["external_owner"], r["owner_kind"]
                require(status.get(r["related_nogo"]) == "NO-GO", f"{tag} missing scoped exclusion")
                require((kind == "ASSUMP" and owner in assumptions)
                        or (kind == "BRIDGE" and status.get(owner) == "BRIDGE-ASSUMPTIONS-EXPLICIT")
                        or (kind == "CLAIM" and status.get(owner) == "PROOF-TARGET"),
                        f"{tag} wrong external owner {owner} or type {kind}")
                require(r["boundary_type"] in {"method", "data"} and r["notes"].strip(), f"{tag} boundary")
            elif name == "passport_index":
                require(status.get(r[key]) == "PASSPORT-CLOSED" and all(v.strip() for v in r.values()),
                        f"{tag} passport or requirements")
            elif name == "external_primitives":
                canonical = r["extension_id"]
                require(canonical in catalog if canonical else r[key] not in catalog, f"{tag} extension")
                require(r[key] not in catalog or canonical == r[key], f"{tag} shadowing canonical ID")
            elif name == "root_operator_frontier":
                require(r["status"] == "NO-GO" and all(v.strip() for v in r.values()), f"{tag} obstruction")
        ids = {r.get("claim_id") for r in table}
        if name == "closure_frontier":
            require({r["lane"].split()[0] for r in table} == set("ABCDEFGHIJ"), "expected A through J")
        if name == "root_operator_frontier":
            require({r["root"] for r in table} == {"R1", "R2", "R3", "R4", "R5"}, "expected R1 through R5")
        if name == "core_completion_inventory":
            require(CAPSTONE in ids and status[CAPSTONE] == "CORE-FORMALIZED"
                    and sum(status[k] == "NO-GO" for k in ids) == 6
                    and any(status[k] == "CERT-CLOSED" for k in ids), "six exclusions, result and capstone")
        if name == "research_closure_map":
            require(sum(status[k] in {"CERT-CLOSED", "NO-GO"} for k in ids) >= 8, "missing results")
            require(any(r["claim_id"] == AF_FORM and r["open_target"] == AF_TARGET for r in table),
                    "the finite GNS isometry and the proposed spectral triple must be distinguished")

    for name, table in tables.items():
        try:
            check(name, table)
        except (KeyError, IndexError, ValueError) as e:
            raise ValueError(f"{name}.csv {e}") from e
    if mutations:
        for name, table in tables.items():
            for row_number, changes, reason in summary_controls(name, table):
                mutated = table.copy()
                mutated[row_number] = dict(table[row_number], **changes)
                try:
                    check(name, mutated)
                except ValueError:
                    print(f"FAIL_{reason}_REJECTED")
                else:
                    raise AssertionError(f"{name} accepted {reason}")
    return tables


def summary_controls(name, table):
    if name == "closure_frontier":
        yield 0, dict(status="CERT-CLOSED"), "NONADMISSIBLE_TERMINAL"
        yield 0, dict(minimum_new_primitive="", external_passport=""), "UNNAMED_INPUT"
        yield 0, dict(related_claims="D0-FAKE-999"), "UNKNOWN_RELATED"
    elif name == "research_closure_map":
        i = next(i for i, r in enumerate(table) if r["required_for_proposed_extension"] == "True")
        yield i, dict(primitive=""), "BLOCKER_WITHOUT_PRIMITIVE"
        yield i, dict(primitive="PRIM-MISSING"), "UNKNOWN_PRIMITIVE"
        yield 0, dict(status="PROOF-TARGET"), "NONTERMINAL_STATUS"
        yield 0, dict(open_target=AF_FORM), "RESULT_AS_TARGET"
    elif name == "core_completion_inventory":
        yield 0, dict(status="CERT-CLOSED"), "STATUS_MISMATCH"
        i = next(i for i, r in enumerate(table) if r["claim_id"] == CAPSTONE)
        yield i, dict(claim_id="D0-FAKE-999"), "MISSING_CAPSTONE"
    elif name == "external_passports":
        yield 0, dict(external_owner="ASSUMP-MISSING"), "FABRICATED_OWNER"
        yield 0, dict(external_owner=CAPSTONE, owner_kind="CLAIM"), "CORE_AS_EXTERNAL"
        yield 0, dict(related_nogo=AF_FORM), "NON_NOGO_ISOLATOR"
    elif name == "passport_index":
        yield 0, dict(passport_id=AF_TARGET), "OPEN_PASSPORT"
    elif name == "external_primitives":
        yield 0, dict(extension_id="PRIM-MISSING"), "MISSING_EXTENSION"
    elif name == "root_operator_frontier":
        yield 0, dict(certificate=table[1]["certificate"]), "WRONG_OPERATOR_CHECK"
