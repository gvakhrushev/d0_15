# Compatible proof-architecture research intake

The 81 Lean files listed in [`INPUTS.json`](INPUTS.json) are byte-identical
copies from [draft PR #402](https://github.com/gvakhrushev/d0_15/pull/402)
head `e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39`. They were selected because
their new-module import graph does not require replacing existing files.
The `D0.Research.ProofArchitectureIntake` support root imports these modules
and is added to the generated `D0.All` closure. The combined build was checked
in an isolated cache copy; this support registration does not promote research
claims or change existing registry owners and statuses. PR #402 remains the
owner of the wider work.

Two otherwise selected modules were excluded because one is a symbolic link
to a different version of the pinned `a4d_native_weighted_dirac_boundary.lean`
and the other imports it. The remaining modules whose imports differ from the
maintained tree also stay in the draft until their dependencies are reconciled.
No physical GR conclusion follows from this intake (`GR_closed=false`).
