"""Compare direct PYTHON_CERTIFIED bindings with 1cc7a6992 without running code."""
import csv
import hashlib
import io
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path

if __package__:
    from . import updates
else:
    import updates

ROOT = Path(__file__).resolve().parents[4]
ARCHIVE = Path("02_REGISTRY/audit_2026_12_29/inputs")
PINS = {
    "claims.csv": "71f0a6af48134a44de13d87d6d515ca2824d44efeee743790d9ae6fe69fb7d00",
    "python-reviews.csv": "44716e663e5d79ff3a7ff632a6a2faf4cf8ac994f5368b6b177e0ac9e56a0227",
    "registered.csv": "9210c510d07bf92bac06e22a07b9fb5af2c7b600b110aed4776c8137e8f7ec8e",
}
# Sorted JSON of the 130 complete claim_id -> row mappings from the original
# 02_REGISTRY/claims.csv (file SHA-256 ed88b7b8… in inputs/python_reviews.py).
ROW_PIN = "bc5f972fa2da069f96e1e8ebeb35fbdbc2258e6aa06dfe58480edb42a3aa551f"
STATUS = "PYTHON_CERTIFIED"
TOKEN = re.compile(r"[A-Za-z0-9_./-]+\.py")  # tools/run_registered_certs.py:registered


def _table(path, key="claim_id", pin=None):
    try:
        raw = path.read_bytes()
        if pin and hashlib.sha256(raw).hexdigest() != pin:
            raise ValueError(f"{path}: archive SHA-256 mismatch")
        reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
        if key not in header or len(set(header)) != len(header) or "" in header:
            raise ValueError(f"{path}: invalid CSV header")
        rows = {}
        for fields in reader:
            if len(fields) != len(header) or any("\0" in s for s in fields):
                raise ValueError(f"{path}:{reader.line_num}: wrong column count")
            row = dict(zip(header, fields))
            name = row[key]
            if not name.strip() or name in rows:
                raise ValueError(f"{path}:{reader.line_num}: blank or duplicate {key} {name!r}")
            rows[name] = row
        return rows
    except OSError as error:
        if not pin:
            raise
        raise ValueError(f"{path}: {error}") from error
    except (csv.Error, UnicodeError) as error:
        raise ValueError(f"{path}: {error}") from error


def _snapshot(root):
    def archived(name, key="claim_id"):
        return _table(root / ARCHIVE / name, key, PINS[name])

    claims = archived("claims.csv")
    reviews = archived("python-reviews.csv")
    registered = archived("registered.csv", "cert")
    if set(reviews) != {k for k, r in claims.items() if r["lean_status"] == STATUS}:
        raise ValueError("archive review IDs differ from archived PYTHON_CERTIFIED IDs")
    expected = {}
    for ident, review in reviews.items():
        row = claims[ident]
        # The archived scripts column sorts filenames. The review retains
        # the original python_cert order, which matters in three records.
        programs = review["programs"].split(";")
        if sorted(programs) != sorted(row["scripts"].split(";")):
            raise ValueError(f"{ident}: inconsistent archive programs")
        for name in programs:
            record = registered[name]
            if record["direct"] != "yes" or ident not in record["claims"].split(";"):
                raise ValueError(f"{ident}: no direct archived binding to {name}")
        expected[ident] = dict(
            claim_id=ident, book=row["declared_books"], section=row["section"],
            lean_module=row["lean_module"], lean_theorem=row["lean_names"],
            lean_status=STATUS, uses_bridge_assumptions=str(bool(row["declared_bridges"])),
            assumption_ids=row["declared_bridges"], python_cert=review["programs"],
            release_status=row["release_status"], notes=row["notes"],
        )
    encoded = json.dumps(expected, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    if hashlib.sha256(encoded.encode()).hexdigest() != ROW_PIN:
        raise ValueError("archive cannot reconstruct the original 130 registry rows")
    return expected, list(reviews.values()), registered, claims


def _paths(folder):
    """Same basename search as the runner, with unreadable subtrees reported."""
    index = defaultdict(list)
    errors = []
    if folder.is_symlink():
        return index, [f"symlink directory {folder.name}"]
    for directory, dirs, files in os.walk(folder, onerror=errors.append, followlinks=False):
        for name in dirs + files:
            if name.endswith(".py"):
                index[name].append(Path(directory) / name)
    return index, [f"incomplete certificate search: {error}" for error in errors]


def _program(folder, paths, name, pin):
    issues = []
    actual = version = None
    if not paths:
        return [f"missing program {name}"], actual, version
    if len(paths) > 1:
        locations = ", ".join(sorted(p.relative_to(folder).as_posix() for p in paths))
        issues.append(f"ambiguous program {name}: {locations}")
    for path in sorted(paths):
        location = path.relative_to(folder).as_posix()
        if location != name:
            issues.append(f"unexpected path {name}: {location}")
        try:
            if path.is_symlink() or not path.is_file():
                issues.append(f"symlink or non-regular program {location}")
            elif pin:
                observed = hashlib.sha256(path.read_bytes()).hexdigest()
                if location != name:
                    continue
                actual = observed
                version = updates.revision("04_CERTIFICATES/" + name, pin, actual)
                if version is None:
                    issues.append(f"changed program {location}: SHA-256 {actual} expected {pin}")
        except OSError as error:
            issues.append(f"unreadable program {location}: {error}")
    return issues, actual, version


def inventory(root=ROOT):
    """Keep each historical pair and its expected SHA even when comparison fails.

    match concerns a complete row and an entry point at any named revision.
    snapshot_match requires the original bytes. pointers checks whole groups.
    Dependencies, data, execution and scientific interpretation are outside it.
    """
    root = Path(root)
    expected, reviews, registered, all_original = _snapshot(root)
    folder = root / "04_CERTIFICATES"
    paths, common = _paths(folder)
    registry = root / "02_REGISTRY/claims.csv"
    try:
        if registry.parent.is_symlink() or registry.is_symlink() or not registry.is_file():
            raise OSError("missing, non-regular or symlinked registry")
        current = _table(registry)
    except OSError as error:
        common.append(f"cannot read claims.csv: {error}")
        current = {}
    issues = list(common)
    row_issues = {}
    program_issues, hashes, revisions = {}, {}, {}
    bindings = []
    # The runner joins *all* registry owners, including those whose status
    # falls outside this review. Both identity and release status enter classify.
    full = defaultdict(dict)
    for cid, row in current.items():
        for token in TOKEN.findall(row.get("python_cert", "")):
            full[Path(token).name][cid] = row.get("release_status")
    selected = {k for k, row in current.items() if row.get("lean_status") == STATUS}
    for ident in sorted(set(expected) | selected):
        old = expected.get(ident, {})
        new = current.get(ident, {})
        diffs = []
        if not old:
            diffs.append(f"new {STATUS} row")
        elif not new:
            diffs.append("missing registry row")
        else:
            changed = [k for k in sorted(old.keys() | new.keys()) if old.get(k) != new.get(k)]
            if changed:
                diffs.append("changed fields " + ", ".join(changed))
            if "python_cert" in changed:
                diffs.append(f"python_cert {old['python_cert']!r} -> {new.get('python_cert')!r}")
        before = Counter(old["python_cert"].split(";")) if old else Counter()
        after = Counter(Path(t).name for t in TOKEN.findall(new.get("python_cert", "")))
        if ident not in selected:
            after.clear()
        for name in sorted(before.keys() | after.keys()):
            if before[name] != after[name]:
                diffs.append(f"binding {name} count {before[name]} -> {after[name]}")
            if name not in program_issues:
                pin = registered.get(name, {}).get("sha256")
                failures, hashes[name], revisions[name] = _program(folder, paths[name], name, pin)
                if name in registered and registered[name]["direct"] == "yes":
                    original = {cid: all_original[cid]["release_status"]
                                for cid in registered[name]["claims"].split(";")}
                    if original != full[name]:
                        failures.append(f"{name}: runner owners or release status changed "
                                        f"from {original} to {dict(sorted(full[name].items()))}")
                program_issues[name] = failures
                issues.extend(failures)
        row_issues[ident] = [f"{ident}: {reason}" for reason in diffs]
        issues.extend(row_issues[ident])

    for ident, old in expected.items():
        for name in old["python_cert"].split(";"):
            problems = common + row_issues[ident] + program_issues[name]
            bindings.append(dict(claim_id=ident, cert=name, sha256=registered[name]["sha256"],
                                 match=not problems, issues=problems,
                                 current_sha256=hashes[name], revision=revisions[name],
                                 runner_owners=dict(sorted(full[name].items())),
                                 snapshot_match=not problems and revisions[name] == "snapshot"))
    return dict(bindings=bindings, issues=issues, reviews=reviews, registered=registered)
