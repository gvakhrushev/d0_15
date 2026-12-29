"""Verify the one historical checkout reduction approved for PR 488."""
from __future__ import annotations

import subprocess

import gr_drafts
import gr_firewall as guard

NUMBER = 488
HEAD = "256d3d715bcd45230117f159df82b8ba2faa845f"
TAG = "refs/tags/d0-recovery-20261224"
RECOVERY = "a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f"
DIGEST = "70b3037d0f7d377d75a26ef988fc90be9cc74db7baa4d467985da5a8af4c8e62"
COPIES = 2852
OLD = "90_ARCHIVE/d0_branch_recovery_2026_12_04/"
MORE = "90_ARCHIVE/d0_additional_local_recovery_2026_12_05/"
DIRECTORIES = (OLD + "chunks/", OLD + "snapshots/", MORE + "snapshots/")
GUIDES = {OLD + "README.md", MORE + "README.md", "90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md"}


def verify(root, change, task):
    """Require the real merge parents, an unchanged recovery tree and the reviewed delta."""
    if task != "CONTROL-PLANE" or change["pr"] != NUMBER or change["head"] != HEAD:
        raise ValueError("Archive exception is limited to the original #488 head")
    if (not change["before"]["assembly_complete"] or change["before"] != change["after"]
            or change["gained"] or change["lost"] or change["reviewed_exclusions"]):
        raise ValueError("Archive transfer must preserve the completed assembly")
    base, ref = change["base"], change["ref"]
    if guard.git(root, "rev-list", "-1", "--parents", ref).split() != [ref, base, HEAD]:
        raise ValueError("Check the actual #488 merge against the current base")
    try:
        tagged = guard.revision(root, TAG)
    except subprocess.CalledProcessError as exc:
        raise ValueError("Fetch the recovery tag before checking #488") from exc
    if tagged != RECOVERY or guard.git_bytes(
            root, "diff", "--raw", "-z", "--no-renames", "--no-ext-diff",
            "--ignore-submodules=none", tagged, base, "--", *DIRECTORIES):
        raise ValueError("The tagged copies must match their paths, objects and modes on the base")
    digest, paths = gr_drafts.receipt(root, base, ref)
    if digest != DIGEST or len(paths) != COPIES + len(GUIDES) or not GUIDES <= paths.keys():
        raise ValueError("Archive transfer differs from the reviewed #488 delta")
    for path, mode in paths.items():
        if path in GUIDES and mode == ("100644", "100644", "M"):
            continue
        if not path.startswith(DIRECTORIES) or mode != ("100644", "000000", "D"):
            raise ValueError(f"Unexpected archive change at {path}")
    return {"receipt": digest, "copies": COPIES, "recovery": tagged, "tag": TAG}
