# D0 consolidation recovery — 2026-12-04

[Complete snapshot and original instructions](https://github.com/gvakhrushev/d0_15/tree/a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f/90_ARCHIVE/d0_branch_recovery_2026_12_04) · [Canonical books](../../01_BOOKS)

The manifests describe the tagged tree, including unpublished draft versions. The local restore scripts also read missing chunks and snapshots from the pinned Git tree and verify their hashes. Recover the full tree in a separate, new directory from the repository root. The tag must resolve to `a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f`.

```sh
git fetch origin tag d0-recovery-20261224
git worktree add --detach ../d0-recovered a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f
cd ../d0-recovered/90_ARCHIVE/d0_branch_recovery_2026_12_04
```

Follow the README there. Historical conclusions have no automatic scientific acceptance.
