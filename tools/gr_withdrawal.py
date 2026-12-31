"""Recognize the withdrawal of the historical internal decisions, never a proof step."""
from __future__ import annotations

import hashlib
import json

import gr_firewall as guard


# The old tree is fixed by LEGACY_REVIEW_HEAD. Bind the corresponding
# document changes by path and new bytes. A reference to a deleted review
# must not authorize an arbitrary replacement of the mathematics in a note.
DOCUMENTS = "33ba73f82631d6adf78203d1aafb8f434ac89fdfb0b34647e181e1df1e97a335"


def documents_digest(paths, tree):
    rows = [(p, hashlib.sha256(tree.blob(p)).hexdigest()) for p in sorted(paths)]
    return hashlib.sha256(json.dumps(rows).encode()).hexdigest()


def withdrawn(intake):
    """Preserve every result, attempt, hypothesis, digest input and evidence pin."""
    for row in intake["applications"] + intake["attempts"]:
        review = row["review"]
        if review["state"] == "accepted":
            if review.get("external") or "Codex" not in review["by"]:
                raise ValueError("cannot withdraw an external decision as an internal one")
            row["review"] = {"state": "proposed"}
    return intake


def is_withdrawal(root, base, ref):
    """Only the transition off the last internal ledger can lose its credit.

    Recompute the changes from the two trees, including for the index. The
    conditional proof and its index may only redirect the two citations below.
    The ordinary scope and growth checks still apply to other GR changes.
    """
    from gr_assembly import LEGACY_REVIEW_HEAD
    from gr_finish import CONTRACT, CONSUMER, SCOPE
    from gr_progress import research_path, research_dependency

    if base != LEGACY_REVIEW_HEAD:
        return False
    old, new = guard.GitTree(root, base), guard.GitTree(root, ref)
    revs = (base, ref) if ref else ("--cached", base)
    paths = set(guard.git(root, "diff", "--no-renames", "--name-only", "-z", *revs, "--").split("\0")) - {""}
    if guard.INTAKE not in paths or paths.intersection({SCOPE, CONSUMER, guard.RUN, guard.LEAN}):
        return False
    if json.loads(new(guard.INTAKE)) != withdrawn(json.loads(old(guard.INTAKE))):
        return False
    if new(CONTRACT) != old(CONTRACT).replace(
            "Уже принятые основания дают способ применить доказанные теоремы.",
            "Формальные результаты о проверке и переносе применяются при своих гипотезах."):
        return False

    directory = "02_REGISTRY/gr_assembly/" + "reviews/"
    removed = set(guard.git(root, "ls-tree", "-r", "--name-only", base, "--", directory).splitlines())
    if not removed or not removed <= paths or any(p in new for p in removed):
        return False

    prefix = "https://github.com/gvakhrushev/d0_15/blob/"
    redirects = {
        "7a4702a76a010bad3c145ee1e7ffef854e711e78/" + directory + "central-bill-does-not-fix-matter-response.md":
            "90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#matter-bill",
        "38aec5f9b3b2178790e9a7573d194cb368c19a0e/" + directory + "sharp-receipts-do-not-select-fields.md":
            "90_ARCHIVE/d0_paid_existence_2026_12_21/NECESSITY_RU.md#L11-L89",
    }
    citations = {guard.ARGUMENT, guard.SOURCES + "FOLLOWUPS_RU.md"}
    for path in citations:
        text = old(path)
        for decision, source in redirects.items():
            text = text.replace(prefix + decision, prefix + base + "/" + source)
        if new(path) != text:
            return False

    other = paths - removed - citations - {json.loads(old(CONTRACT))["route"]}
    notes = {path for path in other
             if (path.startswith(guard.RESEARCH + "sources/") or
                 path == "03_FORMALIZATION/D0/GRClosure/README.md")
             and not path.startswith(guard.SOURCES)
             and path.endswith(".md") and path in old and path in new}
    if documents_digest(notes, new) != DOCUMENTS:
        return False
    other -= notes
    return not any(map(research_path, other)) and research_dependency(other, new, old) is None
