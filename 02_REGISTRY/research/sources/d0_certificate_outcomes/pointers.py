"""Reconcile the pinned experimental references, without inferring scientific status.

current_* looks up the original reference on this checkout. retained tells
whether the present document still makes the reference. Only explicitly
pinned changes enter revised_documents, separately from the archived rows.
"""
import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path

if __package__:
    from . import inventory as inv, updates
else:
    import inventory as inv
    import updates

ROOT = inv.ROOT
POINTER_PIN = "f39d63cdbd0ffe84b3d66da9bfa1ea8ba39c54248cb78ed41c8e2f330f6c0a5b"
FILES_PIN = "4eb60e6eae2e3dbf48f39a651c8e2be23f1c4f224c3ba4a226b72e1f4f6e5015"
# Only live module listed in experiment-pointers.csv, at 1cc7a6992.
MODULE_PIN = "b7946a0ed42c794ad8c1f929364b4e00f819eb2375631f5d757f698e2cd302b1"


def _owners(registry, column):
    index = defaultdict(list)
    for cid, row in sorted(registry.items()):
        index["id", cid].append(cid)
        for script in row[column].split(";"):
            # A bare entry is relative to 04_CERTIFICATES. Never strip
            # directories from another path to manufacture an intersection.
            if script:
                path = script if script.startswith("04_CERTIFICATES/") else "04_CERTIFICATES/" + script
                index["certificate", path].append(cid)
        for module in row["lean_module"].split(";"):
            if module:
                index["module", module].append(cid)
    return index


def _local(root, relative):
    path = root
    for part in Path(relative).parts:
        path = path / part
        if path.is_symlink():
            raise OSError(f"symlink {path}")
    if not path.is_file():
        if path.exists():
            raise OSError(f"not a regular file {path}")
        raise FileNotFoundError(relative)
    return path


ID = re.compile(r"(?<![A-Z0-9_-])D0-[A-Z0-9-]+-[0-9]{3}(?![A-Z0-9_-])")


def _retained(row, raw):
    if raw is None:
        return None
    text = raw.decode("utf-8-sig")
    if row["kind"] == "id":
        return row["ref"] in ID.findall(text)
    doc = json.loads(text)
    if row["kind"] == "module":
        return row["ref"] in doc.get("lean_owners", [])
    return row["ref"] == doc.get(row["note"])


def audit(bindings, root=ROOT):
    """Join inventory()['bindings'] to the full registry and original pointers."""
    root = Path(root)
    archive = root / inv.ARCHIVE
    try:
        raw = (archive / "experiment-pointers.csv").read_bytes()
    except OSError as error:
        raise ValueError(str(error)) from error
    if hashlib.sha256(raw).hexdigest() != POINTER_PIN:
        raise ValueError("experiment-pointers.csv: archive SHA-256 mismatch")
    source_pins = inv._table(archive / "experiment-files.csv", "file", FILES_PIN)
    original = inv._table(archive / "claims.csv", pin=inv.PINS["claims.csv"])
    registered = inv._table(archive / "registered.csv", "cert", inv.PINS["registered.csv"])
    old = _owners(original, "scripts")
    expected = {(cid, name): registered[name]["sha256"]
                for cid, row in original.items() if row["lean_status"] == inv.STATUS
                for name in row["scripts"].split(";")}
    supplied = {}
    joined = defaultdict(list)
    for item in bindings:
        pair = item["claim_id"], item["cert"]
        if pair in supplied or pair not in expected or item["sha256"] != expected[pair]:
            raise ValueError(f"invalid or duplicate archived binding {pair}")
        supplied[pair] = item["match"] is True
        joined["04_CERTIFICATES/" + item["cert"]].append(item["claim_id"])
    if len(supplied) != len(expected):
        raise ValueError("incomplete archived bindings")

    issues = set()

    def registry(name, key, required):
        try:
            rows = inv._table(_local(root, "02_REGISTRY/" + name), key)
            if not rows or not required.issubset(next(iter(rows.values()))):
                raise ValueError(f"{name}: empty table or missing columns")
            return rows
        except OSError as error:
            issues.add(f"cannot read {name}: {error}")
            return None

    claims = registry("claims.csv", "claim_id", {"python_cert", "lean_module"})
    aliases = registry("aliases.csv", "legacy_id", {"kind", "canonical_claim_id"})
    current = _owners(claims or {}, "python_cert")
    hashes, sources = {}, {}

    def digest(relative):
        if relative not in hashes:
            try:
                raw_bytes = _local(root, relative).read_bytes()
                hashes[relative] = hashlib.sha256(raw_bytes).hexdigest()
                if relative.endswith(".json"):
                    sources[relative] = raw_bytes
            except FileNotFoundError:
                hashes[relative] = None
            except OSError as error:
                issues.add(f"unavailable {relative}: {error}")
                hashes[relative] = None
        return hashes[relative]

    changes = updates.compare(registered, source_pins, digest)
    issues.update(changes["issues"])
    revised = []
    for file, item in changes["files"].items():
        version = item["revision"]
        if file not in source_pins or version in {None, "snapshot"}:
            continue
        doc = json.loads(sources[file])
        direct = doc.get("claim_id")
        related = doc.get("related_claim_ids", [])
        cert = doc.get("cert", doc.get("cert_script"))
        for cid in ([direct] if direct else []) + related:
            if cid not in original or cid not in (claims or {}) or cid in (aliases or {}):
                issues.add(f"{file}: unknown or ambiguous revised claim {cid}")
        if cert:
            sha = registered[cert.removeprefix("04_CERTIFICATES/")]["sha256"]
            if updates.revision(cert, sha, digest(cert)) is None:
                issues.add(f"{file}: unrecognized certificate bytes {cert}")
            owners = current["certificate", cert]
            if direct not in owners or owners != old["certificate", cert]:
                issues.add(f"{file}: revised certificate and registry owners disagree")
        revised.append(dict(file=file, revision=version, claim_id=direct,
                            related_claim_ids=related, certificate=cert))

    rows = []
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True):
        file, kind, ref = row["file"], row["kind"], row["ref"]
        source_version = updates.revision(file, source_pins[file]["sha256"], digest(file))
        source_match = source_version is not None
        if not source_match and file not in changes["files"]:
            issues.add(f"{file}: missing or changed source SHA-256")
        retained = _retained(row, sources.get(file) if source_match else None)
        owners = current[kind, ref]
        if claims is not None and owners != old[kind, ref]:
            issues.add(f"{ref}: registry owners {old[kind, ref]} -> {owners}")
        target, path, target_match, target_version = "", "", None, None
        if kind == "id":
            alias = (aliases or {}).get(ref)
            if claims is None or aliases is None:
                status = "UNKNOWN"
            elif owners:
                status, path = "CLAIM", "02_REGISTRY/claims.csv"
                if alias:
                    issues.add(f"{ref}: both claim and alias")
            elif alias:
                status, path = "ALIAS", "02_REGISTRY/aliases.csv"
                target = alias["canonical_claim_id"]
                if target or alias["kind"] != row["note"]:
                    issues.add(f"{ref}: changed alias kind or target")
            else:
                status = "NOT_REGISTERED"
        else:
            actual = digest(row["path"])
            status = "NO_FILE" if actual is None else "OK"
            if actual is not None:
                path = row["path"]
            if row["status"] == "OK":
                pin = (MODULE_PIN if kind == "module"
                       else registered[ref.removeprefix("04_CERTIFICATES/")]["sha256"])
                target_version = updates.revision(row["path"], pin, actual)
                target_match = target_version is not None
                if not target_match:
                    issues.add(f"{ref}: missing or changed target SHA-256")
        if status != row["status"]:
            issues.add(f"{ref}: {row['status']} -> {status}")
        ids = sorted(joined[ref]) if kind == "certificate" else []
        for cid in ids:
            if not supplied[cid, ref.removeprefix("04_CERTIFICATES/")]:
                issues.add(f"{ref}: inventory mismatch for {cid}")
        rows.append(dict(row, source_match=source_match, target_match=target_match,
                         source_revision=source_version, target_revision=target_version,
                         retained=retained, current_status=status, current_path=path,
                         alias_target=target,
                         archived_claim_ids=old[kind, ref], current_claim_ids=owners,
                         binding_claim_ids=ids))

    labels = [r for r in rows if r["kind"] == "id"]
    certs = [r for r in rows if r["kind"] == "certificate"]
    summary = dict(
        rows=len(rows), sources=len({r["file"] for r in rows}),
        id_rows=len(labels), distinct_ids=len({r["ref"] for r in labels}),
        aliases=len({r["ref"] for r in labels if r["current_status"] == "ALIAS"}),
        not_registered=len({r["ref"] for r in labels if r["current_status"] == "NOT_REGISTERED"}),
        claim_ids=len({cid for r in labels for cid in r["current_claim_ids"]}),
        paths=len(rows) - len(labels),
        missing_paths=sum(r["current_status"] == "NO_FILE" for r in rows),
        certificate_paths=len(certs),
        registry_certificates=sum(bool(r["current_claim_ids"]) for r in certs),
        python_certificates=len({r["ref"] for r in certs if r["binding_claim_ids"]}),
        python_bindings=sum(len(r["binding_claim_ids"]) for r in certs),
        python_claims=len({cid for r in certs for cid in r["binding_claim_ids"]}),
    )
    return dict(rows=rows, summary=summary, issues=sorted(issues), revisions=changes,
                revised_documents=revised, retained=sum(r["retained"] is True for r in rows),
                retained_missing_paths=sum(r["retained"] is True and r["current_status"] == "NO_FILE"
                                           for r in rows))
