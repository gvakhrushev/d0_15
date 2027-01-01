# AGENTS.md — D0 cold-start execution contract

Repository: `gvakhrushev/d0_15`  
Canonical remote: `https://github.com/gvakhrushev/d0_15`  
Default base: `main`

This file is the cold-start contract for any new AI agent, researcher, worker, or
automation process entering the repository without prior chat context.

## Start a D0 proof from M1 and independent verification

For any claim of necessity, use the [common proof method](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#necessity-from-m1-and-independent-verification)
before searching for candidates. In the existing proof or brief, answer these questions.

1. Which missing premise `X` would change the parent proof? What admissible
   execution satisfies the starting conditions without assuming `X`?
2. What would refute `X`? How can another observer independently repeat the
   test from the preparation, permitted operations and retained evidence?
3. Assume `¬X`. For **every** alternative, which required comparison fails
   or which compulsory external choice enters it? Exclude internal sources
   and equivalent representations before invoking M1. Test our own choice
   of rule just as strictly. A reproducible formula can encode an assumption.
4. Does an admissible counterexample survive? One suffices to refute the
   implication even if other alternatives exist. If the exclusion is
   incomplete, name the gap. Stop local work when neither outcome changes
   the parent argument. Reopen it only with a changed input.

**Check for extra conditions before adding a premise and again at handoff.**
Freeze the original question and required observations. Drop or weaken one
proposed condition at a time. Carry a successful simplification through the
parent proof and repeat. To keep a condition as necessary, give an admissible
failure with the other conditions intact. A broken proof technique leaves
necessity open. A sufficient route may still use a stronger hypothesis.
Use [the finite check](README.md#checking-for-extra-conditions) when cases
are available. For `repeated_inputs` inspect whether the same proof and maps
can be reused. Keep all independent equations and physical obligations.

## Unified D0 → GR strategy: fourfold operational core, genuine reductio, and condensed descent

Do not restrict D0 proofs to **bare M1 alone**. As `M1QuadraticReadout.trace_not_forced` proves, catalogue-independence in isolation admits every rational residual `r ∈ ℚ` and leads to horizontal `↔`-rewritings of `Reading.bound`. The complete operational minimum of D0 has **four coupled pillars**:

1. **No external catalogue (M1):** no unverified exogenous constant, fixed background, or dictionary may determine a verdict (`M1ClassAdmissibility`).
2. **Two independent verifiers (`V₁, V₂`):** a single observer cannot distinguish fact from private fabrication (`PopperianBootstrap.no_killingTest_single_line`, `TwoVerifierReproducibilityDescent.single_verifier_indistinguishable_from_fiction`). In condensed mathematics (`LightProfinite`), two-verifier reproducibility across private histories `π : S ⟶ T` is **exact `[EffectiveEpi π]` descent** (`two_verifier_reproducibility_iff_descent`).
3. **Two independent measurements / passes (`E₁, E₂`):** a single readout cannot separate law from noise or calibration drift (two-pass clock, operational independence defect, `CondensedTwoVerifierGRMasterBridge.paired_frame_forces_zero`).
4. **Minimal four-role operational tuple (`{A, B, C, D}`):** preparation, transfer, cut/objection, and registration (`DirectedObjections.lean`, deriving `Q₈` and Lorentzian signature `diag(+1, -1, -1, -1)` without postulating a group or metric).

**Genuine proof by contradiction (reductio ad absurdum) vs. vacuous wrappers:**
- **Forbidden:** encoding the desired conclusion (e.g., `D = 4`, `Bool`-flag fields, hardcoded trace coefficients) inside an `Admissible` record and calling projection/unpacking a "reductio".
- **Required:** start strictly from the fourfold operational core above, assume `¬X`, and constructively exhibit a breakdown of `[EffectiveEpi]` two-verifier descent, two-experiment signal/noise reproducibility, or M1 catalogue-independence.

**Three-node GR closure roadmap on `main`** (anchored in `03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean`):
1. **Curved coframe propinquity & crumpled-phase reductio** (`CurvedCoframePropinquity.lean`): lift Latrémolière tunnels to position-dependent coframes `e_μ^a(x)` over `Q₈ / Cl(1,3)` and rule out crumpled/degenerate limits by contradiction with two-experiment Cauchy reproducibility and two-verifier descent.
2. **Delivery-budget decay from two verifiers + two experiments** (`TwoVerifierDeliveryBudgetReductio.lean`): derive `excluded_N / gain_N → 0` by contradiction from asymptotic two-verifier reproducibility rather than stipulating `Admission` or growing `GRCompatibility.lean`.
3. **Spectral / Palatini–Bianchi Einstein closure & fate of `Φ₀, Φ₁₅`** (`EinsteinSpectralClosureAndScalars.lean`): couple `O(1/N²)` spin-Dirac heat-trace superconvergence with `PalatiniLovelock4D`, `LeviCivitaGeodesicBianchi`, and `paired_frame_forces_zero`, and establish the exact algebraic-vs-dynamical dichotomy for the two exterior-mask scalars `Φ₀, Φ₁₅`.

## D0 → GR

**Finish one family.** Read the [decision rule](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md#когда-вывод-ото-закончен)
and [A–D](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md).
Run `python3 -B tools/gr_assembly.py finish` and preflight a proposed physical
substitution with `finish --target NAME` before calculating. Use the existing
application. A pending substitution goes to independent review once. A closed
target ends this work. Keep RAW-216 and universal microscopic uniqueness separate.
For Lean changes run `python3 -B tools/gr_assembly.py finish --lean --base BASE`.
Trace the proof into [sameFamily](02_REGISTRY/gr_assembly/GRFinish.lean).
Only `finish --require-closed` tests discharge of the declared GR assembly.
Public status still requires scientific review.

**Trace the actual verification.** The [operational argument](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md#следует-ли-вакуумное-уравнение-из-одного-m1)
starts with the assertion and its negation. Assume the proposed relation
fails. Which contradiction can no longer be reached? Show why that step
is required by the process itself. A device can test the implication.
Its clock, memory and permissible questions need their own derivation.
Trace all internal routes, including alternative memories and late returns,
and show which yield the same response. Any proposed alternative must
produce its history, its observers and the required comparison.
Apply the same test to the proposed proof. For the conditional family read
[§7.7с.6](02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале)
and the [two limits](02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#полная-цена-и-оба-направления-вывода).
Preserve both signs, all 74 coordinates, the actual gain and the two limits.
Lean checks a conditional implication. Do not use agent opinions as evidence
or record internal decisions as scientific acceptance. Refer directly to
the argument, controls and proofs. Each acceptance needs an external reviewer.

**Measure the actual change.** Before a GR proof PR goes to Ready, run
`python3 -B tools/gr_assembly.py progress --base origin/main --require-increase`.
Each mandatory obligation counts once after independent acceptance. Record the
newly discharged IDs and pinned decisions. If the change is zero, keep the PR
in Draft for review. A scoped exclusion can direct the next attempt within it.
Other PRs show the change without a growth requirement. See the
[metric and scope](02_REGISTRY/gr_assembly/README.md#gr-progress).

The owner permits [verified draft material](02_REGISTRY/gr_assembly/README.md#verified-draft-material)
on main after the declared family is complete. Use this separate delivery rule
only for an exact change already pinned on the base. Run the standard progress
comparison and `python3 -B tools/gr_drafts.py BATCH --base origin/main`.
The scientific status stays draft. All proof changes retain the strict growth
requirement. Never change the accepted application, §7 or its evidence in a
draft delivery.

For the shared D0 → GR results, start with the [current evidence index](02_REGISTRY/research/sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md) from [PR #334](https://github.com/gvakhrushev/d0_15/pull/334). The [replay and version index](90_ARCHIVE/d0_consolidation_2026_12_23/README.md) preserves the different source revisions. Check the current branch head and the indexed work before repeating a calculation. Publish new results and corrections in that same research line with a reproducible check and an explicit scientific status.

**D0 → GR on #334.** Start with `python3 -B tools/gr_assembly.py firewall`
and [the full argument](02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений).
Use the [two physical questions and stop rule](02_REGISTRY/RESEARCH_LEDGER.md#current-gravity-closure-map).
Take the first listed premise. If `remaining` is empty, read `assembly.discharged`,
the applications' retained assumptions and `next_check`. Check the current
research head against the pinned evidence before treating a gap as new.
In the existing brief or PR, name the changed input and which outcome would
alter the full response or the law of motion. If neither outcome changes the
parent argument, stop that calculation. Work forward from the books and M1
on the actual retained record. Try to falsify necessity with the same
preparation and allowed operations. Carry the result through the existing
calculation of the full price, all independent equations and both limits
before refining any component. A new example, rank table, extra local theorem or repeated check
does not justify a research checkpoint.

Edit the same proof and replay. For a substitution, move the exact first
assumption from the list into the proof as a Markdown quote and derive it.
Keep every remaining input in order. An independently reviewed change of
route uses the existing assembly evidence. Run
`python3 -B tools/gr_assembly.py firewall --cached` before committing and
`python3 -B tools/gr_assembly.py firewall --line` before publishing.
The PR guard checks each checkpoint. Its result is a proposed change only.
A reviewer must check that the proof does not assume the conclusion under
another name and that the physical inputs and gain still match.
Use the exact retained quote returned by `finish --target NAME`. Keep the
first authored quote too while it is present in §7.
The [checkpoint rule](02_REGISTRY/gr_assembly/README.md#one-family-and-the-stop-rule)
applies to the shared #334 proof and its two active research archives on any PR.
Separate pilots and release tasks retain their own contracts.

**Parallel D0 → GR pilot.** Before claiming a Directed or Open investigation, read the
[shared assignments and results](02_REGISTRY/research/sources/d0_two_agent_pilot_2026-11-13/README.md)
and [agent instructions](02_REGISTRY/research/sources/d0_two_agent_pilot_2026-11-13/AGENT_START_RU.md).
The pilot's shared reservations, partial results, negative results, and replayable
checks are maintained in `main`. From the pilot directory, `python3 -B pilot_status.py --find "search terms"`
reads the published `main` snapshot and links related results at one Git revision.

## Find the relevant result before starting

Start with the [research map](02_REGISTRY/research/D0_RESEARCH_MAP_RU.md).
It connects M1, the verification kernel, theory transfer, Book 03, the
[physical application](02_REGISTRY/research/D0_GR_PHYSICAL_DYNAMICS_RU.md)
and the [assembly](02_REGISTRY/gr_assembly/VIEW.md). Check
[condition C](02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md#c-что-именно-склеиваем)
on the specific family in the assembly. Its scope leaves
the public status `GR_closed=false` unchanged.

Use the relevant lookup from the repository root. Replace the example ID or
phrase. Follow the original evidence and corrections before reusing a result.

```sh
python3 -B tools/research_find.py IW34 --json
python3 -B tools/research_find.py '§7fu' --limit 1
python3 -B tools/research_find.py --graph D0-SCENE-001 --depth 2
python3 -B tools/research_find.py --imports D0.Foundation.VerificationCore --depth 2
python3 -B tools/gr_assembly.py why positive_gr
python3 -B tools/gr_assembly.py attempts source
```

The text search includes the books, selected source studies, GR notes and
primary evidence. Use `§07.53` to find a numbered section, `--claim` to check its
registered results, `--graph` for conceptual presuppositions and `--imports`
for Lean files and their importers.
Module imports alone do not establish use of a theorem.
Verify theorem hypotheses in the cited source and
check the assembly for accepted applications. Missing matches establish
nothing about the rest of the corpus.

**Source composition.** Read and apply
[source composition first: backward search and forward proof](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#source-composition-first-backward-search-and-forward-proof).
Start from the owned nonlinear GR solution; identify the one physical
operation, full-source term or transport that makes it applicable to an actual
admitted execution. Prove that step from D0, retaining the same preparation,
future tests, cut, clock/work and independent internal equations. Compare full
physical covectors after a proved common map, with actual gain and norm;
source equivalence or a controlled remainder can suffice without unique
microscopic actions. Reuse exact coupled equations, stationary reduction and
invariant classification at their stated scope. New research must consume an
existing result or remove a named premise; no renewed geometry/certificate
campaign without a changed mathematical input. Conditional parallel work and
the existing scientific owners remain available.

**Required scientific reading by topic.** The
[GR instructions and source conventions](02_REGISTRY/research/D0_GR_AGENT_REFERENCES.md)
remain part of this contract. Read the applicable sections before working
on the corresponding question.

- Before proposing gravity research, dispatch or certificates, read the
  [primary positive GR case](02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md).
  For physical selection, Book03 Cost−Info, residuals, prospective futures,
  φ/Beatty, references or full128 sources, then read the
  [TRIZ/φ handoff](02_REGISTRY/research/D0_TRIZ_PHI_AGENT_HANDOFF_2026_10_20.md).
- Before selecting a native application use the
  [global composition](02_REGISTRY/research/A4D_GLOBAL_RESULT_COMPOSITION_2026_10_20.md)
  and its existing consumer. Preserve every independent equation and the actual
  gain and norm. A minimum over implementations does not imply a field minimum.
- For finite roots, temporal constraints, universality, scalar report reduction
  or new physical sources, apply the [topic checks](02_REGISTRY/research/D0_GR_AGENT_REFERENCES.md#topic-checks).
  Keep the two collar and price conventions separate. Count the original
  0/10 reporter once. Do not reopen a scan without a changed mathematical input.

## 1. Never ask which project when a D0 task ID is provided

If the user gives a task ID such as `EXP-...`, `WRK-...`, or `CTRL-...`,
this repository is the project unless the user explicitly names another repo.

Start by reading:

1. `AGENTS.md`;
2. `00_WORK/README.md`;
3. the [architectural objective](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#architectural-objective), [prospective-minimality focus](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#prospective-minimality-and-physical-execution) and closure roadmap in the current scientific route;
4. `00_WORK/manifest.json`;
5. the task brief named by the manifest.

If the task is absent from `main`, check open GitHub PRs before creating
anything. It may already be executing. Do not create a duplicate execution.

Use `python3 tools/task_dispatch.py TASK-ID` for live resolution, including when
the task is absent locally. An offline printout is unverified planning, not
authorization to create a competing execution. Read only the task's inputs and
the relevant current route; do not begin every session by auditing the corpus.

## Scientific priority and parallel execution

D0's primary object is the verification kernel: distinction, retained record
and independent comparison without an obligatory external catalogue. The
programme constructs theory interpretations over that kernel and proves their
compatible transfer and composition within declared assumptions. General
relativity is the first specialization. The proposed family has its own native
source, joint dynamics and refinement. Applying it to another carrier requires
a proof of transport on the same physical data.

Read the [architectural objective](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#architectural-objective)
before selecting work; the [current GR route](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#current-route-to-general-relativity)
specifies that specialization. One integrator owns the complete argument,
kernel and theory interfaces, definitions, norms and source conventions.
Synthesize the existing argument before assigning new work. Delegate only a
named missing parent premise or the explicit map needed to use an existing
result; integrate each usable result as it arrives. Do not wait for every
research lane to finish before composing results.

At programme handoff, the integrator reads the full preserved strategy once;
the [strategy, 18 leads and original guidance](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#strategic-context-and-preserved-inputs)
are pinned there with their consumers and acceptance boundary. Bounded
executors read the inputs relevant to their assigned premise. Current work
continues through this contract, the current route and `00_WORK/README.md`.

Use separate branches/worktrees and disjoint write paths for independent
executors. Read-only assistants and bounded implementation subtasks within one
owned PR do not require new task rows. Register a separate scientific execution
through CONTROL when it owns an independent research/proof obligation. Existing
prerequisites and WIP limits still apply, including live PRs whose queue rows on
main remain PLANNED. A free slot alone does not establish mathematical inputs.

Each new or revised scientific brief records, in its existing text: its phase
in the argument (verification kernel, interpretation and generic transfer,
native realization or final composition); exact statement and remaining assumptions;
input refs; carrier/norm/source convention; write paths; exact parent premise
and intended substitution; the smallest decisive check. These phases describe
the argument; use the existing brief without new forms, lifecycle states or
status registries. The [gravity assembly](02_REGISTRY/gr_assembly/README.md)
records the missing composition information: exact obligations, interface
versions, applications and scoped prior attempts. For a named task, the normal
dispatch command prints its interface and consumer; for route selection use
`python3 tools/gr_assembly.py next`. Read only that result's relevant owners.
A certificate is useful when it resolves that step;
do not produce rank catalogues, audit memos or formalizations without a consumer.

Naming a consumer does not establish a substitution. A supporting result names
its intended parent premise and the remaining application or transport; it
does not discharge that premise until the application is proved and accepted.
Do not invent dependency edges to turn a useful result into a prerequisite.
Reuse owned proofs. Before repeating a proof or census, identify the changed
mathematical input that makes the existing result insufficient; verification
replay remains governed by its explicit mode and the validation budget.

When an interface does not type-check, the integrator resolves that mismatch
before dispatching dependent work. A scoped no-go must change the parent route,
not trigger an unbounded new census. Keep independent work moving.

Every queued gravity execution has one `Assembly: TASK-ID` line and a semantic
binding in `02_REGISTRY/gr_assembly/contract.json`. Its brief also names one
`Assembly-Slot: OBLIGATION-ID` and one `Assembly-Carrier: INTERFACE-ID`; the
obligation is the primary slot and the interface points to its full
carrier/action/source contract. The dispatcher rejects missing or mismatched
slot/carrier labels before a new branch starts. A slot already accepted on the
same carrier is not dispatched again. A different carrier requires a typed
`distinct-from` edge in `carrier_distinctions` and its edge ID in the binding
and brief; any transport still needs its own reviewed proof. CONTROL records
the exact statement, interface, work key, start prerequisites, retained
assumptions, consumer and completion premises. Different task names or
carrier/interfaces do not authorize the same scientific work: the duplicate gate uses the
scientific work key. A new key requires a genuinely different exact question and
named consumer; a changed carrier alone does not establish that difference.
Independent verification is an explicit mode. Logical dependencies constrain
acceptance; only `start_requires` constrain an otherwise independent conditional
lemma's start. Live WIP and existing executions still apply. Lifecycle start
and Ready checks enforce these boundaries.

At a result checkpoint, use `python3 tools/gr_assembly.py template TASK-ID` and
record the phase, precise parent substitution and remaining assumptions. If the
result is still supporting work, identify its missing application instead of
reporting a removed premise. An independent pinned acceptance binds
the result, target, all hypotheses, interface maps and proof method. A PASS,
historical graph status, scoped no-go or copied pointer cannot close a positive
existence premise. A scoped negative changes only its declared route; retained
physical assumptions remain open. Check `search`, `attempts` and `why` before
repeating a construction; use `impact --base REF` for changed inputs. Claims,
scientific evidence and the original raw terminal retain their existing scope.

## Shared scientific focus at every handoff

The programme starts from verification and its forced functional roles. Its
current physical bridge is to derive the native continuation law and complete
Cost-Info from the same admitted process, then consume existing theory results.
GR is the first full specialization. This intent is durable in the
[central programme and roadmap](02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#prospective-minimality-and-physical-execution);
do not ask the user to restate it or restart the foundation/geometry programme.

- Reuse the owned kernel, future-memory, Bellman/no-detour, conditional-current
  and geometric results at their exact hypotheses. When the parent argument
  needs an owned result, its missing application calls for composition or
  transport, not re-proving that result.
- Treat prospective minimality as a physical derivation target. In the pinned
  `ProspectiveExecution`, `optimal` is still an input premise. Derive the native
  requirements and full objective/continuation law, including why nontrivial
  continuation is required or favoured in the claimed regime;
  repeating a consequence of `optimal` does not supply that premise.
- Compare prospective alternatives at the same complete initial state and
  task/constraints. Their future clocks may differ unless duration is fixed by
  the task. A retained-history replacement must preserve its required readable
  distinctions. The retrospective Q8 2/8 gap does not refute prospective choice.
- Account for extra information: redundant encoding, generated history, or an
  independently sourced distinction. Keep generator description, record length,
  executed steps and full physical action separate until a theorem binds them.
- Prefer a structural certificate, invariant, variational identity or proved
  physical equivalence over another catalogue of paths. A lower-bound
  certificate still needs a native proof that actual execution attains it.
  A weighted law, its classical limit, stationarity and strict path minimization
  retain their distinct conclusions.
- Work on the exact missing parent substitution. State the owned input, the
  missing hypothesis/map and the intended structural method in the existing
  brief. Report the substituted premise, a scoped route change, or the remaining
  application. PASS counts alone are not progress in the composed argument.

This focus belongs to existing `constitutive`/`native_sector` and realization
owners. It adds no task class, form, status or start prerequisite. Deriving an
original native law does not authorize inserting a new selector into the
unchanged raw-response problem. Independent conditional work keeps moving.

## Validation budget

Follow the [change-based matrix](00_WORK/README.md#validation-budget).
Synthesize the available proof first, check the unresolved step with the
smallest decisive test, then replay the affected integration on final inputs.
During iteration run the changed calculation, targeted tool test or narrow Lean
module. Documentation/process edits do not call for a full mathematical replay.
At Ready, run the affected integration gates once on the final inputs; broaden
when transitive dependencies are uncertain. Re-run after a relevant input,
environment or execution-mode change, or a failure; do not repeat an unchanged
expensive run merely for a prose/lifecycle update. Preserve exact input provenance.

Draft CI runs structural guards and tooling tests. Heavy research/registered
certificate replay runs at Ready, on main and on explicit integration runs.
Independent research checks use isolated worktrees. Never rewrite expected
evidence, skip a failing premise or weaken a scientific statement to get green CI.

## 2. GitHub is the durable execution plane

Do not use chat as the primary notebook or task database.

For queued `WORKER` and `EXPENSIVE` tasks:

1. branch from current `main`;
2. run the lifecycle start command from the brief;
3. open a Draft PR before substantive work;
4. write the primary artifact directly into that PR;
5. keep derivations, exact witnesses, certificates, and research memos in Git;
6. retire the task in the same PR before marking Ready;
7. merge is completion.

Chat handoff is short by default: PR, exact conclusion and consuming parent step
(or route change), checks, and one blocker.

Commit/push at a durable mathematical or engineering checkpoint; local iterations
within the open PR do not need a remote commit for every calculation. Report the
consumed result or removed premise with its blocker, not a count of PASS labels.

If a task already exists in `00_WORK/tasks/`, do not paste or regenerate the
full task in chat. Use the Git brief.

## 3. Dispatch must be self-contained

Every executable task brief must state:

- repository slug;
- base ref;
- branch name;
- primary artifact;
- GitHub-first execution mode;
- why the task is delegated;
- short chat handoff contract.

A portable dispatch message must include both repository and task ID. Preferred:

```text
Repository: gvakhrushev/d0_15
Task: TASK-ID
Read 00_WORK/tasks/TASK-ID.md on main and execute GitHub-first.
```

Use `python3 tools/task_dispatch.py TASK-ID` to print the canonical launch text.

## 4. Triage before creating a task

Do not create a worker/research task merely because delegation is possible.

### CONTROL does it directly

Prefer direct CONTROL execution when the work is a small bounded repair, for
example:

- a few related file edits;
- a short deterministic calculation;
- registry/README/process cleanup;
- a simple CI fix;
- a review correction that does not benefit from independent execution.

If CONTROL can safely finish the change in the current PR without meaningful
research uncertainty or expensive build work, do it directly.

Before changing shared entry/workflow files (README, AGENTS, queue, dispatch or
CI), inspect open governance PRs and their changed paths once. Reuse the existing
owner/PR for an overlapping rewrite; other contributors supply disjoint content
or a pinned handoff. A different branch or task label does not make overlapping
process work independent.

### WORKER

Create a `WORKER` only when there is a bounded, independently reviewable
artifact such as:

- an exact certificate;
- a Lean module/proof target;
- a deterministic migration;
- a reproducible finite computation;
- a substantial implementation with meaningful validation.

### EXPENSIVE

Create an `EXPENSIVE` task only for real research uncertainty:

- classification;
- competing mathematical constructions;
- theorem/no-go discovery;
- pressure testing;
- large search where the correct result is not known in advance.

Only CONTROL registers new tasks. Executors do not mint child tasks from chat.

## 5. Research strategy: KILL-FIRST

Use the [M1 argument](#start-a-d0-proof-from-m1-and-independent-verification)
to identify what still needs a candidate. Prefer a proof covering the entire
class to a sequence of examples.

Use the following gates, stopping as soon as a candidate dies:

```text
TYPE
→ REPRESENTATION / Hom-space
→ SYMMETRY
→ MODULI DIMENSION
→ FLAT LIMIT
→ VARIATION
→ GAUGE / CONSTRAINT QUOTIENT
→ EXACT FINITE SPECTRUM
→ PHYSICAL INTERPRETATION
```

Prefer known mathematical classification results and invariant theory before
inventing new formulas. Reverse-engineering a target mathematical structure is
allowed; importing the desired physical equation as an axiom is not.

Track separately:

[
d_A=dim(	ext{action family}),qquad
d_E=dim(	ext{independent Euler--Lagrange family}),qquad
d_P=dim(	ext{physical operator family after quotient}).
]

Do not demand a selector at the action level before checking whether the
physical equations/operators actually differ.

## 6. Lean strategy: classify once, specialize late

Lean is a boundary checker, not the primary search engine.

Preferred order:

1. manual/representation-theoretic classification;
2. exact rational/Python certificate for finite rank/nullity/witnesses;
3. hostile negative controls;
4. one generic Lean theorem for the surviving family;
5. specialize named physical cases only as corollaries.

Do not formalize each candidate separately when a generic parameterized theorem
can classify the whole family.

Use `python3 tools/lean_task_build.py narrow ...` while iterating and one final
`python3 tools/lean_task_build.py final` only after narrow targets are green.

## 7. Scientific status discipline

Do not promote a research memo to a public/CORE claim merely because its
calculation passes.

Keep explicit distinctions among:

- owned/formalized theorem;
- exact finite certificate;
- research classification;
- conditional physical interpretation;
- missing selector/principle.

Do not call spatial stiffness a wave equation, a Role direction physical time,
or a Palatini-like density Einstein gravity until the required downstream
variation/constraint/dynamics theorems exist.

## 8. Reviewed checkpoints and response-memory scope

Read `02_REGISTRY/research/CONTROL_RESPONSE_MEMORY_CONSOLIDATION.md` before
resuming the consolidation / response-memory program. A CONTROL checkpoint may
integrate a reviewed artifact slice while its original EXPENSIVE parent remains
open. Do not change an executable task's class or retire it merely to bypass a
lifecycle gate. Keep the unresolved obligation and its original PR discoverable.

On one fixed exact metric source, Xi(K1)=h^2*tau=Xi(K2). A negative response
terminal must compare an admitted exact refining sequence with the designated
comparator; two exact roots of one source cannot have different Xi. A finite
stencil does not by itself prove finite-dimensional sufficient memory, and
undetermined current memory can be response-invisible. Do not revive these
rejected shortcuts from a chat summary.

A local commit is not a publication. Before reporting a result as stored in
GitHub, verify its remote head and artifact blob. Preserve the source SHA and
checker/ledger pair in checkpoint intake. The read-only history workflow exports
published branch/tag/PR histories; its artifact has finite retention and cannot
recover a commit that was never sent to a published ref.
