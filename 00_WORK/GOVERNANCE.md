# D0 Repository Governance, GR Assembly & Execution Plane

This document holds the detailed task-queue, `gr_assembly`, PR `#334` firewall,
and checkpoint governance extracted from [AGENTS.md](../AGENTS.md) so that
`AGENTS.md` stays a compact cold-start contract.

## 1. D0 → GR Assembly & `#334` Firewall

**Finish one family.** Read the [decision rule](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#completion-criteria-for-gr-derivation)
and [A–D](../02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md).
Run `python3 -B tools/gr_assembly.py finish` and preflight a proposed physical
substitution with `finish --target NAME` before calculating. Use the existing
application. A pending substitution goes to independent review once. A closed
target ends this work. Keep RAW-216 and universal microscopic uniqueness separate.
For Lean changes run `python3 -B tools/gr_assembly.py finish --lean --base BASE`.
Trace the proof into [sameFamily](../02_REGISTRY/gr_assembly/GRFinish.lean).
Only `finish --require-closed` tests discharge of the declared GR assembly.
Public status still requires scientific review.

**Trace the actual verification.** The [operational argument](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#necessity-from-m1)
starts with the assertion and its negation. Assume the proposed relation
fails. Which contradiction can no longer be reached? Show why that step
is required by the process itself. For the conditional family read
[§7.7s.6](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict)
and the [two limits](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-and-both-derivation-directions).
Preserve both signs, all 74 coordinates, the actual gain and the two limits.
Lean checks a conditional implication. Do not use agent opinions as evidence
or record internal decisions as scientific acceptance. Each acceptance needs
an external reviewer.

**Measure the actual change.** Before a GR proof PR goes to Ready, run
`python3 -B tools/gr_assembly.py progress --base origin/main --require-increase`.
Each mandatory obligation counts once after independent acceptance. Record the
newly discharged IDs and pinned decisions. If the change is zero, keep the PR
in Draft for review. See the [metric and scope](../02_REGISTRY/gr_assembly/README.md#gr-progress).

The owner permits [verified draft material](../02_REGISTRY/gr_assembly/README.md#verified-draft-material)
on `main` after the declared family is complete. Use this separate delivery rule
only for an exact change already pinned on the base. Run the standard progress
comparison and `python3 -B tools/gr_drafts.py BATCH --base origin/main`.
Never change the accepted application, §7 or its evidence in a draft delivery.

**D0 → GR on #334.** Start with `python3 -B tools/gr_assembly.py firewall`
and [the full argument](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).
Use the [two physical questions and stop rule](../02_REGISTRY/RESEARCH_LEDGER.md#current-gravity-closure-map).
Take the first listed premise. If `remaining` is empty, read `assembly.discharged`,
the applications' retained assumptions and `next_check`. Edit the same proof and
replay. For a substitution, move the exact first assumption from the list into
the proof as a Markdown quote and derive it. Keep every remaining input in order.
Run `python3 -B tools/gr_assembly.py firewall --cached` before committing and
`python3 -B tools/gr_assembly.py firewall --line` before publishing. Use the
exact retained quote returned by `finish --target NAME`. The
[checkpoint rule](../02_REGISTRY/gr_assembly/README.md#one-family-and-the-stop-rule)
applies to the shared #334 proof and its two active research archives on any PR.

**Parallel D0 → GR pilot.** Before claiming a Directed or Open investigation, read the
[shared assignments and results](../02_REGISTRY/research/sources/d0_two_agent_pilot_2026-11-13/README.md)
and [agent instructions](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md).
From the pilot directory, `python3 -B pilot_status.py --find "search terms"`
reads the published `main` snapshot and links related results at one Git revision.

## 2. Source Composition & Required Topic Reading

**Source composition.** Read and apply
[source composition first: backward search and forward proof](../02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#source-composition-first-backward-search-and-forward-proof).
Start from the owned nonlinear GR solution; identify the one physical
operation, full-source term or transport that makes it applicable to an actual
admitted execution. New research must consume an existing result or remove a
named premise; no renewed geometry/certificate campaign without a changed
mathematical input.

**Required scientific reading by topic** ([GR instructions and source conventions](../02_REGISTRY/research/D0_GR_AGENT_REFERENCES.md)):
- Before proposing gravity research, dispatch or certificates, read the
  [primary positive GR case](../02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md)
  and the [TRIZ/φ handoff](../02_REGISTRY/research/D0_TRIZ_PHI_AGENT_HANDOFF_2026_10_20.md).
- Before selecting a native application use the
  [global composition](../02_REGISTRY/research/A4D_GLOBAL_RESULT_COMPOSITION_2026_10_20.md).
- For finite roots, temporal constraints, universality, scalar report reduction
  or new physical sources, apply the [topic checks](../02_REGISTRY/research/D0_GR_AGENT_REFERENCES.md#topic-checks).

## 3. Task IDs, Parallel Execution & Assembly Bindings

If the user gives a task ID (`EXP-...`, `WRK-...`, or `CTRL-...`), this
repository is the project unless another repo is explicitly named. Read:
1. `AGENTS.md` and `00_WORK/README.md`;
2. the [architectural objective](../02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#architectural-objective)
   and [prospective-minimality focus](../02_REGISTRY/research/MEMO_A4D_RESOLVED_AFFINE_PROGRAM.md#prospective-minimality-and-physical-execution);
3. `00_WORK/manifest.json` and the named task brief.

Use `python3 tools/task_dispatch.py TASK-ID` for live resolution. Use separate
branches/worktrees and disjoint write paths for independent executors.

Every queued gravity execution has one `Assembly: TASK-ID` line and a semantic
binding in `02_REGISTRY/gr_assembly/contract.json`, plus `Assembly-Slot: OBLIGATION-ID`
and `Assembly-Carrier: INTERFACE-ID`. A slot already accepted on the same carrier
is not dispatched again. A different carrier requires a typed `distinct-from` edge
in `carrier_distinctions`. At a result checkpoint, use
`python3 tools/gr_assembly.py template TASK-ID` and record the phase, precise
parent substitution, and remaining assumptions.

## 4. GitHub Execution Plane & Triage

Do not use chat as the primary notebook or task database. For queued `WORKER`
and `EXPENSIVE` tasks:
1. branch from current `main`;
2. run the lifecycle start command from the brief;
3. open a Draft PR before substantive work;
4. write the primary artifact directly into that PR;
5. keep derivations, exact witnesses, certificates, and memos in Git;
6. retire the task in the same PR before marking Ready;
7. merge is completion.

### Triage Rules
- **CONTROL** (direct execution): small bounded repairs, registry/README/process
  cleanup, simple CI fixes, or review corrections without meaningful research
  uncertainty. Inspect open governance PRs before touching shared workflow files.
- **WORKER**: bounded, independently reviewable artifact (exact certificate,
  Lean module/proof target, deterministic migration, reproducible finite computation).
- **EXPENSIVE**: genuine research uncertainty (classification, competing
  mathematical constructions, theorem/no-go discovery, pressure testing).

Only CONTROL registers new tasks. Executors do not mint child tasks from chat.

### Portable Dispatch Format
```text
Repository: gvakhrushev/d0_15
Task: TASK-ID
Read 00_WORK/tasks/TASK-ID.md on main and execute GitHub-first.
```

## 5. Validation Budget & Reviewed Checkpoints

Follow the [change-based matrix](README.md#validation-budget). During iteration
run the changed calculation, targeted tool test, or narrow Lean module.
Documentation/process edits do not call for a full mathematical replay. At Ready,
run the affected integration gates once on final inputs. Never rewrite expected
evidence, skip a failing premise, or weaken a scientific statement to get green CI.

Read [CONTROL_RESPONSE_MEMORY_CONSOLIDATION.md](../02_REGISTRY/research/CONTROL_RESPONSE_MEMORY_CONSOLIDATION.md)
before resuming the consolidation / response-memory program. On one fixed exact
metric source, `Xi(K1) = h^2 * tau = Xi(K2)`. A negative response terminal must
compare an admitted exact refining sequence with the designated comparator. A
local commit is not a publication: verify the remote head and artifact blob
before reporting a result as stored in GitHub.
