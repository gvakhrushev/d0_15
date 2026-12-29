"""Check a previously reviewed, non-promoting delivery against the actual Git delta."""
from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

import gr_firewall as guard

GUIDE = "02_REGISTRY/gr_assembly/README.md"
PACKAGE = guard.RESEARCH + "sources/d0_theory_closure_2026-12-25/"
MAPS = {guard.RESEARCH + name for name in ("README.md", "D0_RESEARCH_MAP_RU.md")}
NOTICE = "> **Исследовательский черновик.** Научной приёмки нет. `GR_closed=false`."
FIELD = re.compile(r"(?im)^Draft-Material:[ \t]*(.*?)[ \t]*\r?$")
KEY = re.compile(r"[a-z][a-z0-9-]{0,39}")


def declaration(body):
    fields = FIELD.findall(body or "")
    if not fields:
        return None
    if len(fields) != 1 or not KEY.fullmatch(fields[0]):
        raise ValueError("Use one Draft-Material field with a single batch name")
    return fields[0]


def receipt(root, base, ref):
    """Bind paths, old and new object IDs and modes. Include deletions and type changes."""
    raw = guard.git_bytes(root, "diff", "--raw", "-z", "--no-abbrev", "--no-renames",
                          "--no-ext-diff", "--ignore-submodules=none", base, ref, "--")
    fields = raw.split(b"\0")
    paths = {}
    for meta, path in zip(fields[::2], fields[1::2]):
        old, new, _, _, status = meta.decode("ascii").split()
        paths[path.decode("utf-8")] = old[1:], new, status
    return hashlib.sha256(raw).hexdigest(), paths


def check_paths(batch, paths):
    if batch not in {"december-b", "december-c", "december-d"}:
        raise ValueError("Unknown draft delivery")
    series = batch[-1].upper()
    notice = PACKAGE + f"DRAFT_{series}_RU.md"
    if notice not in paths or len(paths) < 2:
        raise ValueError("Missing draft notice or sources")
    for path, mode in paths.items():
        if series == "B" and path in MAPS and mode == ("100644", "100644", "M"):
            continue
        if not path.startswith(PACKAGE) or mode != ("000000", "100644", "A"):
            raise ValueError(f"Outside the additive draft package: {path}")
        rel = path[len(PACKAGE):]
        if path == notice:
            continue
        group = re.match(r"work/([A-Z])[^/]*/", rel)
        if (group.group(1) if group else "B") != series:
            raise ValueError(f"Wrong series for {path}")
    return notice


def verify(root, change, batch, task):
    if task != "CONTROL-PLANE" or change["scope"] not in {"GR research", "GR dependency", "outside"}:
        raise ValueError("Draft delivery is separate from execution and proof applications")
    if (not change["before"]["assembly_complete"] or change["before"] != change["after"]
            or change["gained"] or change["lost"] or change["reviewed_exclusions"]):
        raise ValueError("The completed assembly and its decisions must stay identical")
    base, ref = change["base"], change["ref"]
    digest, paths = receipt(root, base, ref)
    notice = check_paths(batch, paths)
    old, new = guard.GitTree(root, base), guard.GitTree(root, ref)
    if NOTICE not in new(notice).splitlines():
        raise ValueError("The material must state the scientific boundary")
    # An intake PR can neither grant its own permission nor alter the gate.
    approvals = re.findall(r"^\| `" + re.escape(batch) + r"` \| `([0-9a-f]{64})` \|", old(GUIDE), re.M)
    if approvals != [digest]:
        raise ValueError(f"Delta differs from the single receipt on the base for {batch}: {digest}")
    return {"batch": batch, "receipt": digest, "paths": len(paths), "notice": notice}


if __name__ == "__main__":
    from gr_progress import compare

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch")
    parser.add_argument("--base", required=True)
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    here = Path(__file__).resolve().parents[1]
    try:
        result = compare(here, args.base, args.ref, task="CONTROL-PLANE")
        print(verify(here, result, args.batch, "CONTROL-PLANE"))
    except ValueError as exc:
        parser.error(str(exc))
