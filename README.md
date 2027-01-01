# D0 — Finite Verification Theory

> **External Referee Entry**: Start with [00_CORE_PAPER/REFEREE_PACKAGE.md](00_CORE_PAPER/REFEREE_PACKAGE.md) for the 14-module Lean 4.30 verification spine and 51/51 finite certificates (`GR_closed=false`).

**[Scientific status · GR_closed=false](02_REGISTRY/STATUS_BOARD.md)**

The [Lean proof](03_FORMALIZATION/D0/Foundation/ComparisonExchange.lean) shows which verdict every faithful transfer preserves. On the occupied clock it bounds how many old alternatives any other route must distinguish. The submitted signs themselves can carry this information.
The local A–D derivation uses additional physical assumptions, and external scientific review is outstanding. Read [Book 05](01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) for the evidence rules.

Two observers inside one system want to check the same fact. Which distinctions
must the system retain so that either observer can check it again? D0 starts
with this question and studies how far the resulting constraints determine a
physical theory.

**[Core Paper](00_CORE_PAPER/D0_CORE_PAPER.md)**
 · [Monograph](02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md)
 · [Books](#books) · [Results](#find-a-result) · [Checks](#reproduce-a-result)
 · [Working in the repository](AGENTS.md)

## Referee quickstart

Start with the [Core Paper](00_CORE_PAPER/D0_CORE_PAPER.md). Its opening table
separates algebraic identities, estimates with explicit inputs and analytical
results for prescribed geometries. The [assumption index](02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md)
and [open targets](02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md) give the scope of
each claim. The [Lean inventory](02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md)
counts source declarations. For proof strength, inspect the hypotheses.

Run the finite examples and inspect the one-family applications
from the repository root. Keep Python assertions enabled.

```sh
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py
python3 -B tools/gr_assembly.py finish
python3 -B tools/lean_task_build.py narrow D0.Foundation.ComparisonExchange
```

For the [readout estimate](03_FORMALIZATION/D0/Condensed/SectionResidual.lean),
build its dependencies with the [pinned Lean version](03_FORMALIZATION/lean-toolchain).

```sh
python3 -B tools/lean_task_build.py narrow D0.Condensed.SectionResidual
```

This proof bounds a full covector error when a row tail bounds it on every
unit variation. The lift can grow. The FLRW scale factor and sphere spectrum
are separate inputs. Their derivation from finite D0 observations remains
open. The [examples and limitations](03_FORMALIZATION/D0/GRClosure/README.md)
include counterexamples and full build instructions. Empirical comparisons
in Books 04, 08 and 09 and [experiments](05_EXPERIMENTS/README.md) have
separate evidence requirements.

## When the GR derivation is finished

**Under conditions A–D for a single family, a local derivation of the Einstein equations with two massless scalar fields is proposed.**
The [overview](02_REGISTRY/frontier/D0_RESEARCH_MONOGRAPH.md) traces the path from the prior answer to the full price and both limits, while the [archived closures](90_ARCHIVE/d0_closure_2026_12_22/README.md) and [causal-interval tests](05_EXPERIMENTS/CausalIntervals/README.md) show how to detect the extra solution missed by the reduced system.

The [assembly](02_REGISTRY/gr_assembly/VIEW.md) tracks 16 obligations
under [A–D](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md).
The [Lean theorem](02_REGISTRY/gr_assembly/GRFinish.lean) composes
`Limits`, `Admission` and `Work` for a single family. Each input needs
a physical or analytic justification. Until external acceptance is recorded,
`python3 -B tools/gr_assembly.py finish --require-closed` should fail.

The [current percentage](02_REGISTRY/gr_assembly/VIEW.md) counts mandatory GR
obligations with externally accepted applications. Each PR shows its change.
A GR research PR needs a strict increase with no losses at Ready. Use
`python3 -B tools/gr_assembly.py progress --base origin/main --require-increase`
to [check the same rule](02_REGISTRY/gr_assembly/README.md#gr-progress).

## Fourfold operational core, condensed descent, and genuine reductio

D0 is not bare M1 in isolation (`M1QuadraticReadout.trace_not_forced` proves that catalogue-independence alone admits arbitrary rational residuals). Its operational minimum couples **four requirements**:

1. **No external catalogue (M1):** no unverified outside dictionary or fixed background may decide a verdict.
2. **Two independent verifiers ($V_1, V_2$):** a single reader cannot separate verification from private invention (`PopperianBootstrap.no_killingTest_single_line`, `TwoVerifierReproducibilityDescent.single_verifier_indistinguishable_from_fiction`). On light profinite execution spaces $\pi : S \twoheadrightarrow T$, two-verifier agreement is exact condensed **`[EffectiveEpi]` descent**.
3. **Two independent measurements ($E_1, E_2$):** a single run cannot separate signal from noise or calibration drift (two-pass clock and `CondensedTwoVerifierGRMasterBridge.paired_frame_forces_zero`).
4. **Minimal four-role tuple ($\{A, B, C, D\}$):** preparation, transfer, objection/cut, and registration (`DirectedObjections.lean`, deriving $Q_8$ and Lorentzian signature $\operatorname{diag}(+1,-1,-1,-1)$).

From these four pillars, proof by contradiction (`¬X` breaks two-verifier descent, two-experiment reproducibility, or M1) drives the unified three-node GR closure anchored in [M1CondensedGRBridge.lean](03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean): (1) position-dependent curved coframe propinquity and crumpled-phase exclusion, (2) derivation of delivery-budget decay from two-verifier/two-experiment reproducibility, and (3) spectral/Palatini–Bianchi Einstein closure together with the exact dichotomy for the two scalars $\Phi_0, \Phi_{15}$.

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
`csv` for open experiments. See the [proof and limits](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#checking-for-extra-conditions).

## Where the argument stands

The [verification kernel](03_FORMALIZATION/D0/Foundation/VerificationCore.lean)
identifies distinctions that an admissible future test can recover. A
[transfer theorem](03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L32-L47)
transports finite procedures when a concrete interpretation preserves steps
and observations and distinguishes the outcomes. An application must supply
that interpretation.

The [nonlinear example with matter](02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md)
solves specified equations. The [one-family derivation](02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict)
starts earlier. An old answer must remain verifiable when the address first
returns. The receiver can also repeat the old test of its preparation.
The holders, deadlines, permitted gates, history weights and
[Book 03 action](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action)
specify this family. Deriving those choices from the process of verification remains open.

<a id="from-one-early-answer-to-the-full-cost"></a>

### One record, two tests

1. **When can the receiver distinguish the inputs?** At the first return
   one letter is still out of reach. A wrong answer inside the scale
   [can make two different old inputs indistinguishable](02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L2945-L3025).
   The second return restores both inputs and can hide the mistake.
2. **What did the same execution cost?** Two prices can give the same
   [late answer](90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#source-on-h).
   In [Book 03](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price)
   an early receipt bounds the absolute charge. A coherent repetition tests
   the relative weights. Both use the same work law.

[Book 07](01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#the-two-directions-of-the-limit)
keeps both signs of 74 independent changes. Solving 32 internal equations
leaves 42 equations for the common connection, coframe and two scalar fields.
Every admitted regular sequence with a limit in scope gives the local equations.
Every computable regular solution in scope has a recovery sequence. A
[curved vacuum](01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response)
also has exact finite solutions.

The [ledger](02_REGISTRY/RESEARCH_LEDGER.md#current-gravity-closure-map)
lists counterexamples to weaker tests. The argument does not establish
universal uniqueness of this apparatus, a global solution or the original
[RAW-216 result](02_REGISTRY/gr_assembly/VIEW.md). In
[ProspectiveExecution](03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean#L147-L157)
optimality remains an input. The general flag stays `GR_closed=false`.

[When the second output is needed](90_ARCHIVE/d0_m1_necessity_2026_12_23/issuance/README.md)
 · [Archived experiments and source versions](90_ARCHIVE/d0_consolidation_2026_12_23/README.md)
 · [Current evidence on #334](02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md)
 · [Accepted steps and open obligations](02_REGISTRY/gr_assembly/VIEW.md#obligations)
 · [Physical binding and field tests](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md)
 · [Order and field response](02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md)
 · [Six independent residuals](90_ARCHIVE/d0_paid_existence_2026_12_21/CLOSURE_RU.md#lapse)
 · [Conditional motion from repeated requests](90_ARCHIVE/d0_paid_existence_2026_12_21/SELECTION_RU.md#stop)

<a name="3-the-10-book-derivation-chain-from-admissibility-to-interferometry"></a>
## Books

For the shortest route to the local equations, read **00 → 01 → 02 → 03 → 07**.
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
python3 -B tools/gr_assembly.py finish
python3 -B tools/lean_task_build.py narrow D0.Foundation.ComparisonExchange
python3 -B tools/gr_assembly.py firewall
python3 -B tools/research_find.py --claim D0-ARCHIVE-NAIVE-WEIGHTED-CAR-DEGREE-LEAKAGE-NOGO-001
python3 -B tools/research_find.py --claim 'M1 predicate'
python3 -B tools/research_find.py '§07.53' --limit 1
python3 -B tools/research_find.py --claim '§07.31a' --limit 20
python3 -B tools/research_find.py Cost-Info --limit 3
python3 -B tools/gr_assembly.py why positive_gr
```

Use `§07.53` for the missing-equation energy test and `§07.0` for the two-pass clock.
`--claim` checks the registry first and displays unregistered sections separately.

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

After editing Lean sources, the books or the registry, use `python3 -B tools/validate_repo.py --refresh`
to update the affected indexes, Lean views and work summary. Review the diff.
[How to read a claim](02_REGISTRY/CLOSURE_CONTRACT.md) explains the source fields.
A compiled reference check follows the Lean build.

To check a missing energy term, [compare the readings](05_EXPERIMENTS/CausalIntervals/README.md)
against the [field equations](01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing).
The reduced tests miss an energy error of 15/16 at the reference time.

```sh
python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_interval.py
python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py
```

The [supplementary calculations](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md)
extend these checks to first receipts, delivered fields and clock readings.
They are a research draft. The conditional A–D proof does not depend on them.
Run them in a separate worktree to keep the version of the price calculation fixed.

```sh
git fetch --no-tags origin main
git worktree add --detach ../d0-readings 8b224f24bcc900be1c225366dca1ef5257d5f3db
(cd ../d0-readings && python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py --receipts)
```

[Book 06](01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral-which-site-weights-preserve-the-differential)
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

For [research replays](02_REGISTRY/CERTIFICATE_INVENTORY.md),
keep Git history available. Read the [Lean check](03_FORMALIZATION/README.md)
for the current definitions and the [certificate outcomes](02_REGISTRY/CERTIFICATE_INVENTORY.md)
for skipped data or open targets.

## Work and provenance

Use [open pull requests](https://github.com/gvakhrushev/d0_15/pulls) for
live assignments. The block below is generated from the branch manifest.

<!-- D0-WORK-STATUS:BEGIN -->
### Work Queue & Control Plane

- **Tracked Queue/Control Tasks**: CONTROL: 2, EXPENSIVE: 3, WORKER: 1 (Total: 6)
- **Runtime Execution**: see open GitHub pull requests; PR number = execution ID
- **WIP Utilization**: CONTROL: 1/2, EXPENSIVE: 0/3, WORKER: 0/10
- **Legacy Scaffolds Remaining**: 0
- **Detailed Status Report**: [00_WORK/STATUS.md](00_WORK/STATUS.md)
<!-- D0-WORK-STATUS:END -->

[Previous extended guide](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/README.md)
 · [Preserved branch snapshots](90_ARCHIVE/d0_branch_recovery_2026_12_04/README.md)
 · [Withdrawn comparisons](90_ARCHIVE/withdrawn_comparisons_2026_12_21/README.md)
 · [Contact](mailto:g.vakhrushev1993@gmail.com)
