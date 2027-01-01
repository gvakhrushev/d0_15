# Verifying a D0 result

Use the [claim contract](../CLOSURE_CONTRACT.md) to judge the conclusion.
This procedure covers `WORKER` and `EXPENSIVE` proof, certificate and
comparison tasks. The [00_WORK/manifest.json](../../00_WORK/manifest.json)
and [00_WORK/README.md](../../00_WORK/README.md) govern active work and
`CONTROL` changes. A process edit can have no affected claims.

## Phase 0 — identify owner and exact blocker

Read the brief and find the original result, corrections and consumer.
Resolve a task with `python3 -B tools/task_dispatch.py TASK-ID` from the
repository root. Check live work before starting a new execution. For the
shared gravity argument start with `python3 -B tools/gr_assembly.py firewall`
and [the single-execution spine](../research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).
Use existing results whenever their hypotheses hold.

## Phase 1 — grounded verification scout

**MANDATORY.** No high-load proof-target may receive Lean code before a grounded verification scout
checks the route. Compute the decisive quantity or identify the theorem that
reduces the question. Test whether the same admissible input permits another
observable answer. Check for hidden continuum assumptions, imported
theorems, fitted parameters, unproved uniqueness and conclusions encoded in
the definitions. A finite heat trace has a regular expansion at zero.
An infinite-tower residue requires a separate limit.

## Phase 2 — honest scope decision

| Local assessment | Next step |
|---|---|
| `CERT-CLOSABLE` | Implement the precise positive result. |
| `NO-GO-CLOSABLE` | Name the excluded class and how the obstruction changes the route. |
| `PARTIAL-CLOSABLE` | Identify the useful part, its consumer and the remaining input. |
| `NOT-CLOSABLE` | Record the first missing hypothesis. Preserve the original target. |
| `DUPLICATE-ALREADY-OWNED` | Cite the result and check its application. |

These assessments guide work. Keep the registry vocabulary and the original
completion conditions of the task.

## Phase 3 — Lean / cert implementation

Use the smallest calculation that can decide the statement. In Lean, inspect
the full type, dependencies and `#print axioms`. Show how an asserted
constant, compatibility flag or supplied count is verified. For a numerical
comparison, record versions, units, selection, controls, covariance and
any fitted parameters. A cloud draft is a candidate until checked against
the pinned environment and accepted through the normal lifecycle.

### Lean integration recurring fixes

Use a module-specific sub-namespace. For definitions involving real division
check whether `noncomputable` is needed. Supply the sign hypothesis for
`div_lt_iff₀`. Check whether `simp` has closed the goal before adding another
tactic. Preserve the Lake and Mathlib caches. During iteration use
`python3 -B tools/lean_task_build.py narrow MODULE`.

## Phase 4 — negative controls

Keep `STRUCTURE_FIXED_BEFORE_NUMBER` in new certificates. Mutate an actual
input so the same check must reject the changed result. Report the exercised
failure as `FAIL_*`. For example, exchange a declared certificate with another
valid file and verify that the correspondence fails. Avoid a Boolean
initialized to the answer. A phrase check must be negation-aware, accepting
“does not claim DESI confirms D0”. Its reach is limited to the specified wording.

## Phase 5 — book / registry integration

Link the statement to its evidence in [claims.csv](../claims.csv). Use a
backticked certificate filename in the books. Match the release scope to
the consumed result and the Lean status to the actual proof. CP1 does not normalize
these two fields into a single status. Preserve IDs, scope and any failed
comparison. Run `python3 -B tools/validate_repo.py --refresh` to update the affected views. Follow the
[work instructions](../../00_WORK/README.md) for active task updates.

## Phase 6 — full gate and final report

Apply the [validation budget](../../00_WORK/README.md#validation-budget) to
the final inputs. These commands check the metadata and generated views.

```sh
python3 -B tools/validate_repo.py
python3 -B tools/validate_work.py --self-test
python3 -B tools/validate_work.py
```

The first command checks the Lean and work views. To isolate a mismatch,
run the corresponding renderer in read-only mode.

```sh
python3 -B tools/generate_lean_views.py --check
python3 -B tools/render_work_status.py --check
```

For an affected Lean build, run `python3 -B tools/lean_task_build.py final` once
after narrow checks succeed. In `03_FORMALIZATION` check the compiled names
with `lake env lean tools/CheckClaimReferences.lean`. For full registered
certificate integration use the [CI commands](../../.github/workflows/guards.yml).

```sh
python3 -B tools/run_registered_certs.py --workers 6 --timeout 90
```

This includes [vp_scene_bartholdi_typed.py](../../04_CERTIFICATES/vp_scene_bartholdi_typed.py).
Its full edge determinants use the same runner and appear in the same CSV.
Report skipped inputs and open targets separately. A failed replay needs
diagnosis. The [working contract](../../AGENTS.md) governs publication
and independent acceptance.

### Closure report template

- Commit, verified remote head, task, affected claims and files.
- Exact result, assumptions, consumer and what remains to be applied.
- Modules, certificates, controls, commands, results and skipped checks.
- First remaining blocker or precise excluded route.

The [prior version](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/frontier/verification_protocol.md)
retains older examples and handoff details.
