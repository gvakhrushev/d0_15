# Draft #334 research-source intake

The adjacent [`d0_gr_2026-11-18`](../d0_gr_2026-11-18/README.md) directory
is copied byte for byte from draft [PR #334](https://github.com/gvakhrushev/d0_15/pull/334)
head `fdb4565363c57cd23b0ee22e9bafdd7f5f3e973e`. Every one of its 729
files was checked against that commit's Git blob. This brings the existing
research index and its source releases into the main tree as research intake;
the draft remains the owner of the ongoing work and is not retired here.

The draft also changes shared task, assembly, memo and agent instructions.
Those changes are preserved as the **unapplied**
[`SHARED_FILES_DRAFT.patch`](SHARED_FILES_DRAFT.patch), against the draft's
original merge base `15f5b786ed912a0e91d660e337bf60a7c15c7cfa`. It is not a
patch against the current main tree. The source versions and patch are
identified by SHA-256 in [`INPUTS.json`](INPUTS.json); existing task status,
owners, generated overview and current text are not overwritten.

The seven public release archives can be reconstructed and verified from the
source directory using `python3 -B materialize.py verify`. These historical
materials and their finite tests retain their stated hypotheses; the physical
same-execution Cost−Info binding and GR remain open (`GR_closed=false`).

On the combined candidate snapshot, 124 documented/current entrypoints
exited successfully with Python 3.11, including three that require
`SYMPY_GROUND_TYPES=python` when `python-flint` is installed. The five
current entrypoint JSON outputs also matched their stored results. These
replays do not certify every statement in the research archive.
