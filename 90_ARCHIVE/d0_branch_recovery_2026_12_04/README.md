# D0 consolidation recovery — 2026-12-04

This directory preserves historical source bytes while D0 work is reconciled with `main`. It does **not** merge research conclusions into the canonical books, change scientific status, retire a task, or establish physical GR. The source branches contain drafts, failed controls, conflicting edits and historical material; review each item and rerun its checks before using it.

## Published branches

`branch_manifest.json.gz` records the captured branch heads, merge bases and every changed path. `snapshots/` contains the branch-head versions that differed from or were absent on the pre-intake `main`. When identical bytes were already present on `main`, the manifest identifies their existing path instead. Deletions are recorded rather than applied. Historical symlink contents are stored as ordinary files and their original modes remain in the manifest.

The tag [`d0-history-snapshot-20261204`](https://github.com/gvakhrushev/d0_15/tree/d0-history-snapshot-20261204) points to an archival commit whose parents retain all audited divergent public branch heads and the independent legacy archive. The tag is a history anchor; it is not evidence that any draft task was completed. Open research PRs retain their owners and status.

## Local drafts and stashes

The `local_recovery` archive contains uncommitted local D0 files and 15 stash snapshots, with hashes, source revisions, patches and deletion records in its internal `manifest.json`. Lean caches and ignored files are excluded. One old `project.tar.gz` contained an embedded `.git` object store; only its filtered source files were included, and the exact original remains on the original computer. Accordingly, this archive alone is not proof that all local Git history has been published.

`local_branch_heads.json.gz` indexes locally found branch-head contents not already present in the same form on the pre-intake `main`. `local_branch_blob_index.json` locates each distinct content blob either in `snapshots/` or in the `local_branches` archive. These are head-content snapshots, not complete Git commit histories. Files byte-identical somewhere in the pre-intake `main` are counted but omitted from this index. The original local Git repositories should be retained until their complete history has been independently verified as recoverable.

To recover the unique content recorded for a local head into a new, empty directory:

```sh
python3 restore_local_snapshot.py --head <full-or-unambiguous-head-sha> --destination /path/to/new-empty-directory
```

The script verifies every blob before writing it. It does not overwrite current files, restore deleted paths, or reconstruct a complete historical Git checkout.

The two local archives are stored in verified pieces under `chunks/`. To assemble one without overwriting an existing file, run `python3 assemble_archive.py --archive local_recovery --output /path/to/local_recovery.tar.gz` (or use `--archive local_branches`). The restore tool assembles and verifies the branch archive automatically.

`loose_d0_manifest.json.gz` and the `loose_d0` archive preserve additional D0 documents and loose source files found outside Git worktrees. Large ZIP packages were expanded with Git internals and caches excluded; their exact original archives remain on the local computer. The manifest identifies reused blobs and the original source paths.

To restore captured files from one loose source, use `python3 restore_loose_d0.py --source "Downloads/do_15_v2" --destination /path/to/new-empty-directory`. For expanded ZIPs this restores captured members under a `.expanded` directory; it does not recreate the original ZIP bytes.
