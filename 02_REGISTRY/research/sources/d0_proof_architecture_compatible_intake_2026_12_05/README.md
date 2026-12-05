# Compatible proof architecture intake — 2026-12-05

This intake brings 38 Lean modules from draft [#402](https://github.com/gvakhrushev/d0_15/pull/402), source commit `e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39`, into the existing `D0.Research.ProofArchitectureIntake` support root. Thirty-six source files are byte-identical to that branch; two remove only extra blank lines at end of file, with both blob identities recorded. All were individually built against current main. The combined proof build includes the existing `D0.All` release roots. The original task and #402 remain in progress.

`manifest.json` records source blobs, modes and outcomes for all 59 candidate modules. Five failed against current main and 14 dependent modules were not built. Two more passed when compiled against current main but remain in draft because their historical symlink target differs from the maintained certificate; this preserves the boundary recorded in the earlier intake. Their original source is retained in the historical recovery archive.

Compilation uses the definitions on current main; it does not by itself establish equivalence to every definition or scientific interpretation in the old branch. No claim registry, owner or research status is promoted by this support intake. Physical GR remains open (`GR_closed=false`).
