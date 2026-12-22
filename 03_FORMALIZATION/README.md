# D0 Lean formalization

Start with [VerificationCore](D0/Foundation/VerificationCore.lean) for the
retained record and future tests. [TheoryTransfer](D0/Foundation/TheoryTransfer.lean)
specifies what an interpretation must preserve. For a proposed application
read the assumptions at the use site. For example,
[ProspectiveExecution](D0/Foundation/ProspectiveExecution.lean#L147-L157)
takes optimality as an input. The [GR contract](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md)
lists what the application to gravity still requires.

## Check a change

Run from the repository root with the pinned [toolchain](lean-toolchain)
and [Lake manifest](lake-manifest.json). For an individual claim, find the
declaration and compile its module while editing.

```sh
python3 -B tools/research_find.py --claim D0-FIBONACCI-AF-TOWER-OWNER-001
python3 -B tools/lean_task_build.py narrow D0.Algebra.FibonacciAFTower
```

For an import or a declaration, the
[reference audit](../02_REGISTRY/LEAN_REFERENCE_AUDIT.md) explains what can
be inferred from a successful check. Inspect the statement and its hypotheses.
Run the relevant integration checks on final inputs.

```sh
python3 -B 03_FORMALIZATION/tools/check_no_sorry_in_core.py --all
python3 -B 03_FORMALIZATION/tools/check_claim_map_coverage.py
python3 -B tools/generate_lean_views.py --check
python3 -B tools/lean_task_build.py final
(cd 03_FORMALIZATION && lake env lean tools/CheckClaimReferences.lean)
```

The Unix helper locks the local Lake cache. Keep the cache and reuse the
incremental build according to the [validation budget](../00_WORK/README.md#validation-budget).
For direct Lake use, including native Windows, run `lake build D0.All` from
this directory. On a fresh checkout `lake exe cache get` can fetch Mathlib.

## Check a research proof

Some research proofs live outside `D0.All`. After the module build above,
compile the [correlated current example](../02_REGISTRY/research/certificates/a4d_native_engine_correlated_current_extension.lean#L275-L312)
against the current path recurrence and inspect the printed axioms.

```sh
(cd 03_FORMALIZATION && lake env lean ../02_REGISTRY/research/certificates/a4d_native_engine_correlated_current_extension.lean)
```

For the ten proofs from [#322](https://github.com/gvakhrushev/d0_15/pull/322)
run `python3 -B tools/check_native_checkpoint_compatibility.py`.
Add `--include-receipts` to cover the earlier proofs affected by the book
and source revision. This needs Git history. The command checks the original
proof texts, builds maintained modules and reports which axioms each proof
uses. Two additional proofs use the compiled decision procedure for
[finite matrix or degree identities](D0/Geometry/ArchiveCARRelations.lean).
Their allowed `native_decide` dependencies come from their recorded output.

[Historical Python replays](../02_REGISTRY/CERTIFICATE_INVENTORY.md#сверка-с-исходной-версией)
verify the data fixed by an earlier report. These Lean builds use the current
sources and never replace them with archived inputs.
