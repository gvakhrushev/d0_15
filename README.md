# D0 — Finite Verification Theory

Two observers inside one system want to check the same fact. Which distinctions
must the system retain so that either observer can check it again? D0 starts
with this question and studies how far the resulting constraints determine a
physical theory.

**[Карта доказательства на русском](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md)**
 · [Десять книг в одном аргументе](02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md)
 · [Books](#books) · [Results](#find-a-result) · [Checks](#reproduce-a-result)
 · [Working in the repository](AGENTS.md)

## When the GR derivation is finished

The [scope agreed in A–D](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md)
requires **one physically justified family**. Keep the complete price, independent
variations, forward limit and recovery on that family. Universal uniqueness of
the apparatus and RAW-216 are separate questions.

Run `python3 -B tools/gr_assembly.py finish` before starting. It reads the
existing assembly and shows which inputs are open and which need review.
The [Russian decision guide](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md#когда-вывод-ото-закончен)
and the [Lean consumer](02_REGISTRY/gr_assembly/GRFinish.lean) distinguish
the conditional theorem from an accepted physical application.
`finish --require-closed` fails while the GR assembly is open.

The [current percentage](02_REGISTRY/gr_assembly/VIEW.md) counts mandatory GR
obligations with independently accepted applications. Each PR shows its change.
A GR research PR needs a strict increase with no losses at Ready. Use
`python3 -B tools/gr_assembly.py progress --base origin/main --require-increase`
to [check the same rule](02_REGISTRY/gr_assembly/README.md#gr-progress).

## M1 and independent verification

**Assume the proposed rule fails. Which required check can a second observer
no longer perform?** Fix the preparation, allowed operations and the evidence
available to that observer. Say in advance [what would refute the claim](01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#L287-L301)
and how to repeat the test without relying on the first observer's verdict.

Suppose a future question requires different answers in two cases. If all
available evidence is identical, no reader can reliably tell which answer
to give. That contradiction forces the system to preserve the distinction.
It leaves open how the system records it.

[M1](01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#L513-L531) rules out
dependence on a compulsory external catalogue. Apply it **to the choice of
rule itself**, including our preferred rule. Can every alternative be shown
to lose a required distinction or to need an extra choice that the system
cannot supply? One admissible counterexample defeats necessity. A successful
replay of a chosen rule establishes only what that rule does.

Use the [proof by contradiction in Book 00](01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#L438-L460)
and the [D0 proof method](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#necessity-from-m1-and-independent-verification).
Before calculating, say which step in the full argument each outcome would
change. If neither would, stop and revisit the missing premise.

### Checking for extra conditions

**What breaks if we drop this condition?** Hold the task and the required
answer fixed. Try the existing proof with one less condition, then with a
weaker one. A failed proof step tells us where to look for a counterexample.
After a successful removal, test the remaining conditions again.

For a finite decision, label each case independently of the proposed test.
This example checks for the two distinct roots of $t^2-t-1$ in either order.
`A` checks that the sum is $1$ and `B` that the product is $-1$. A `1`
means the pair meets the goal or passes the named condition. The last two
rows show what each condition prevents.

```sh
python3 -B tools/check_criteria.py <<'CSV'
case,goal,A,B
phi-psi,1,1,1
"(1,-1)",0,0,1
"(0,1)",0,1,0
CSV
```

The [checker](tools/check_criteria.py) reports wrong decisions, then tests
for dispensable conditions on the supplied rows. To assert an exact,
irredundant test there, put the CSV in a `d0-criteria` fenced block in the
existing brief or PR body. Dispatch and CI check that claim. Use ordinary
`csv` for open experiments. See the [proof and limits](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#checking-for-extra-conditions)
and [пример на русском](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md#как-убрать-лишние-условия).

## Where the argument stands

**One local family has passed the [A–D review](02_REGISTRY/gr_assembly/VIEW.md#obligations).**
The [construction](02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале) gives the Einstein equations with two massless scalars.
It recovers every computable regular solution in the declared class in the stated
κ-topology. The finite comparison has 74 coordinates in both signs. Solving 32
internal equations leaves 42 components. Exact finite zeros are exhibited for
a particular curved vacuum.

The [verification kernel](03_FORMALIZATION/D0/Foundation/VerificationCore.lean)
requires retention of distinctions detectable by an admissible future test.
The [transfer theorem](03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L32-L47)
requires a concrete interpretation preserving operations and observations.
The family uses designated holders, deadlines, the binary gate, history weights
and the [Book 03 action](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action).
M1 alone leaves those choices open.

A separate Codex reviewer using the shared Git account checked the
[physical application](02_REGISTRY/gr_assembly/reviews/old-signal-and-paid-returns.md)
and [composition](02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md).
[Lean](02_REGISTRY/gr_assembly/GRFinish.lean) checks the implication under
`Limits`, `Admission` and `Work`. The reviews assess the applications of those inputs.

<a id="from-one-early-answer-to-the-full-cost"></a>

### One record, two tests

1. **Which letter returned?** A wrong first handover makes two occupied
   histories with different old answers indistinguishable at the deadline.
   The second pass restores both. A check deferred until the end misses
   the error. The [finite equivalence](02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L2945-L3025)
   bounds both signs before the field equations enter the argument.
2. **What did the history cost?** A common change on both arms can disappear
   from the final normalized answer. At the [first receipt](02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#как-прежний-приёмник-проверяет-оплату)
   one arm has already stopped. A shared partition of the outcomes detects
   a common loss. A second run checks the overlap and every failure.
   Together they determine the bill for this preparation.

[Book 07](01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#reading-the-field-test-directly-from-the-record)
and the [replay](02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py)
connect the counts to the field response. The [paired measurements](05_EXPERIMENTS/CausalIntervals/README.md)
test the scalar and energy rows independently.

A minimum over ways of implementing a task does not give a minimum over
physical fields. In [ProspectiveExecution](03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean#L147-L157)
optimality is an input. The original [raw response problem](02_REGISTRY/gr_assembly/VIEW.md)
has its own acceptance conditions. `GR_closed=false`.

[Current evidence on #334](02_REGISTRY/research/sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md)
 · [Accepted steps and open obligations](02_REGISTRY/gr_assembly/VIEW.md#obligations)
 · [Physical binding and field tests](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md)
 · [Order and field response](90_ARCHIVE/d0_strategy_2026_12_21/registration/exact/RESULT_RU.md)
 · [Six independent residuals](90_ARCHIVE/d0_paid_existence_2026_12_21/CLOSURE_RU.md#lapse)
 · [Conditional motion from repeated requests](90_ARCHIVE/d0_paid_existence_2026_12_21/SELECTION_RU.md#stop)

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
python3 -B tools/run_registered_certs.py --workers 6 --timeout 90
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
- **WIP Utilization**: CONTROL: 1/2, EXPENSIVE: 1/3, WORKER: 0/10
- **Legacy Scaffolds Remaining**: 0
- **Detailed Status Report**: [00_WORK/STATUS.md](00_WORK/STATUS.md)
<!-- D0-WORK-STATUS:END -->

[Previous extended guide](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/README.md)
 · [Preserved branch snapshots](90_ARCHIVE/d0_branch_recovery_2026_12_04/README.md)
 · [Withdrawn comparisons](90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md)
 · [Contact](mailto:g.vakhrushev1993@gmail.com)
