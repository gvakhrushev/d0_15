# D0 — Finite Verification Theory

Two observers inside one system want to check the same fact. Which distinctions
must the system retain so that either observer can check it again? D0 starts
with this question and studies how far the resulting constraints determine a
physical theory.

**[Карта доказательства на русском](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md)**
 · [Десять книг в одном аргументе](02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md)
 · [Books](#books) · [Results](#find-a-result) · [Checks](#reproduce-a-result)
 · [Working in the repository](AGENTS.md)

## Where the argument stands

**The derivation of general relativity is open.** The [assembly](02_REGISTRY/gr_assembly/VIEW.md)
records two results under their stated hypotheses. The
[verification kernel](03_FORMALIZATION/D0/Foundation/VerificationCore.lean)
identifies distinctions that an admissible future test can recover. A
[transfer theorem](03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L32-L47)
transports finite procedures when a concrete interpretation preserves steps
and observations and distinguishes the outcomes. An application must supply
that interpretation.

There is a [nonlinear solution with matter](02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md)
for specified finite field equations. Why should the actual record, with its
preparation, clock and work, generate that source? The
[argument on one execution](02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений)
identifies three steps still needed, in order.

1. **Identify the compulsory comparison.** Fix a preparation and the future
   questions. Could an allowed reader certify the same returned names while
   losing their order or the field response? Test both orientations. Either
   derive the required operations or establish equivalence of the full source.
2. **Derive the price on that history.** Account for recording, retention,
   preparation, controls and comparison. Relate [work minus information](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#L164-L176)
   to the [action including heat and return](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action).
   Bound any difference in the response on the same clock.
3. **Recover the equations and both limits.** Include independent internal
   variations and boundary terms. Control the gain and the norm of the lift
   under refinement. Prove that admitted limits solve the equations and that
   regular solutions of the stated class can be recovered.

A minimum over ways of implementing a task does not give a minimum over
physical fields. In [ProspectiveExecution](03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean#L147-L157)
optimality is an input. The original [raw response problem](02_REGISTRY/gr_assembly/VIEW.md)
has its own acceptance conditions. `GR_closed=false`.

[Current evidence on #334](02_REGISTRY/research/sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md)
 · [Physical binding and field tests](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md)
 · [December comparison tests, pending review](90_ARCHIVE/d0_strategy_2026_12_21/README.md)

<a name="3-the-10-book-derivation-chain-from-admissibility-to-interferometry"></a>
## Books

For the shortest route to the open physical step, read **00 → 01 → 02 → 03 → 07**.
Use 06 when the clock or memory changes. The final two books separate models
from observational tests.

| Book | Question to take to the evidence |
|---|---|
| [00 · Admissibility](01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md) | Which alternatives must a claim exclude, with which tests? |
| [01 · From records to a graph](01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) | What additional counting and return conditions select a finite scene? |
| [02 · Invariants and transfer](01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md) | Which statements survive a change of representation? |
| [03 · Operators and action](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) | Which variables enter the full price and which ones can vary? |
| [04 · Matter and selectors](01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md) | When does a finite spectrum identify a physical observable? |
| [05 · Evidence](01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) | What does each proof, certificate or data record establish? |
| [06 · Memory and time](01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md) | What is lost on forgetting, and when can a clock be identified? |
| [07 · Geometry and gravity](01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md) | Which field equations, sources, norms and limits have been obtained? |
| [08 · Cosmology](01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md) | Which predictions survive a comparison on the original measurements? |
| [09 · Waves and interferometry](01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md) | Which detector tests can be reproduced from the retained data? |

## Find a result

From the repository root, use one of these independent lookups.

```sh
python3 -B tools/gr_assembly.py firewall
python3 -B tools/research_find.py --claim D0-ARCHIVE-NAIVE-WEIGHTED-CAR-DEGREE-LEAKAGE-NOGO-001
python3 -B tools/research_find.py --claim 'M1 predicate'
python3 -B tools/research_find.py --claim '§07.31a' --limit 20
python3 -B tools/research_find.py Cost-Info --limit 3
python3 -B tools/research_find.py --citations Ск16 --limit 3
python3 -B tools/gr_assembly.py why positive_gr
```

The [registry guide](02_REGISTRY/CLOSURE_CONTRACT.md) explains how to read
[claims](02_REGISTRY/claims.csv), [assumptions](02_REGISTRY/assumptions.csv)
and the [research ledger](02_REGISTRY/RESEARCH_LEDGER.md). A claim's
formal status, its release scope and its use in the [GR assembly](02_REGISTRY/gr_assembly/README.md)
are different questions. Use [the book index](02_REGISTRY/book_claim_coverage.csv)
to find a starting section even when the text omits the ID. Search by that
section to see its claims or by ID for source locations and checks. For an assumption,
it gives the source, named uses and what would fail without it. The
[compiled check](02_REGISTRY/LEAN_REFERENCE_AUDIT.md) traces dependencies
in Lean types and proofs. Add `--json` for the
underlying fields. The [certificate inventory](02_REGISTRY/CERTIFICATE_INVENTORY.md)
explains direct and indirect checks. Use `python3 -B tools/run_registered_certs.py --list`
for a CSV of all scripts and their direct claim references without running them.

## Reproduce a result

Use Python 3.11 and [the project dependencies](requirements.txt).
The [Lean toolchain](03_FORMALIZATION/lean-toolchain) is pinned. Start with
the checks affected by the change, following the [validation budget](00_WORK/README.md#validation-budget).

<a name="9-local-verification--reproducibility"></a>

Check the books, local links, registry, Lean declaration names and generated
views without changing any files.

```sh
python3 -B tools/validate_repo.py
```

After editing the books or the registry, use `python3 -B tools/validate_repo.py --refresh`
to update the affected indexes, Lean views and work summary. Review the diff.
[How to read a claim](02_REGISTRY/CLOSURE_CONTRACT.md) explains the source fields.
A compiled reference check follows the Lean build.

For example, [Book 06](01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral-which-site-weights-preserve-the-differential)
uses a scalar point probe to detect the failure of nilpotency for every
strictly positive nonconstant site weight in the forward operator.
Reproduce the finite control and build its general theorem with

```sh
python3 -B -O 02_REGISTRY/research/sources/d0_weighted_leakage_2026_11_27/check_structural.py
python3 -B tools/lean_task_build.py narrow D0.Geometry.ArchiveWeightedExterior
```

For integration after the relevant inputs are final, run the affected suite.

```sh
python3 -B tools/lean_task_build.py final
(cd 03_FORMALIZATION && lake env lean tools/CheckClaimReferences.lean)
python3 -B tools/run_registered_certs.py --workers 6 --timeout 90 --exclude vp_scene_bartholdi_typed.py
python3 -B 04_CERTIFICATES/vp_scene_bartholdi_typed.py
```

For [research replays](02_REGISTRY/CERTIFICATE_INVENTORY.md#сверка-с-исходной-версией),
keep Git history available. Read the [Lean check](03_FORMALIZATION/README.md)
for the current definitions and the [certificate outcomes](02_REGISTRY/CERTIFICATE_INVENTORY.md)
for skipped data or open targets.

## Work and provenance

Use [open pull requests](https://github.com/gvakhrushev/d0_15/pulls) for
live assignments. The block below is generated from the branch manifest.

<!-- D0-WORK-STATUS:BEGIN -->
### Work Queue & Control Plane

- **Tracked Queue/Control Tasks**: CONTROL: 1, EXPENSIVE: 3, WORKER: 1 (Total: 5)
- **Runtime Execution**: see open GitHub pull requests; PR number = execution ID
- **WIP Utilization**: CONTROL: 1/2, EXPENSIVE: 0/3, WORKER: 0/10
- **Legacy Scaffolds Remaining**: 0
- **Detailed Status Report**: [00_WORK/STATUS.md](00_WORK/STATUS.md)
<!-- D0-WORK-STATUS:END -->

[Previous extended guide](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/README.md)
 · [Preserved branch snapshots](90_ARCHIVE/d0_branch_recovery_2026_12_04/README.md)
 · [Withdrawn comparisons](90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md)
 · [Contact](mailto:g.vakhrushev1993@gmail.com)
