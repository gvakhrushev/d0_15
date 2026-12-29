# Additional local D0 pilot recovery — 2026-12-05

[Complete snapshot and original instructions](https://github.com/gvakhrushev/d0_15/tree/a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f/90_ARCHIVE/d0_additional_local_recovery_2026_12_05) · [Canonical books](../../01_BOOKS)

The manifests describe the tagged tree, including unpublished draft versions. Recover it in a separate, new directory from the repository root. The tag must resolve to `a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f`.

```sh
git fetch origin tag d0-recovery-20261224
git worktree add --detach ../d0-recovered a66b2e73421a3cf476c90e0e74a32f2bb21a8a1f
cd ../d0-recovered/90_ARCHIVE/d0_additional_local_recovery_2026_12_05
```

Follow the README there. Historical conclusions have no automatic scientific acceptance.
