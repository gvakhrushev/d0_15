"""Check the seven topic tables against the claim registry. Never infer proof from an edge."""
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
