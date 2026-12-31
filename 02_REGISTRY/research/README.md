# Research results and scope

Use this directory for derivations, counterexamples and supporting calculations. For current applications check the [assembly](../gr_assembly/VIEW.md) and the [claim registry](../claims.csv).

For work on D0 → GR, open the [research map in Russian](D0_RESEARCH_MAP_RU.md)
and the [evidence index](sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md).
Search the local notes from the repository root with
`python3 -B tools/research_find.py IW34`. The [conditional application](D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале)
covers one family under A–D. [Book 03](../../01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price)
derives the charge. [Book 07](../../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#the-two-directions-of-the-limit)
follows it to the local equations and back. [The two studies and their checks](../../90_ARCHIVE/d0_closure_2026_12_22/README.md)
give independent tests of the energy equation.

The [December study of the premises](sources/d0_theory_closure_2026-12-25/DRAFT_B_RU.md)
tests each condition of the GR derivation against M1. It contains draft arguments,
counterexamples, withdrawn proposals and open tasks for two agents, in Russian.
It changes no registered status.

The [November index](RESEARCH_INDEX.md) and [review priorities](RESEARCH_PRIORITY_2026_11_26.md)
record an earlier snapshot. For the latest integrated chain start at
[§7](D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений).
The [December tests](../../90_ARCHIVE/d0_strategy_2026_12_21/README.md)
are available for independent review.

The [CMB heat-window control](sources/d0_cmb_heat_window_2026_11_26/RESULT_RU.md)
compares two positive times in the declared heat-weight family at fixed
`k²=20`. Its exact rational arithmetic is Lean-checked. The exponential
identification and general monotonicity are recorded as separate analytic
arguments, and the observable transfer and scale selection remain open.

The [weighted differential example](sources/d0_weighted_leakage_2026_11_27/RESULT_STRUCTURAL_RU.md)
checks level zero with unscaled differences. The [compiled theorem](../../03_FORMALIZATION/D0/Geometry/ArchiveWeightedExterior.lean)
now covers every archive level for strictly positive nonconstant weights.
Only the placement `sqrt(w) d` is ruled out as a nilpotent differential.

The [S3 action comparison](sources/d0_s3_action_comparison_2026_11_27/RESULT_RU.md)
gives a finite obstruction to inferring equivalence from group identity alone.
It leaves the concrete Spin(8) triality interface open.

The [joint-field minimum test](A4D_NATIVE_JOINT_FIELD_MINIMUM_EXCLUSION_2026_10_20.md)
exhibits same-boundary descent for the stated stopped price, even with its
source preserved. Implementation optimality holds on nearby non-Einstein
fields as well. The physical argument needs an actual reachable set and
price or a justified stationary or constraint law.

## How to reuse a result

1. Search the [ledger](../RESEARCH_LEDGER.md), the [assembly](../gr_assembly/VIEW.md)
   and the [source index](sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md). Check corrections.
2. Read the statement, hypotheses and domain of the original proof or calculation.
   Compare the preparation, permitted reader, clock, fields and source convention.
3. Identify the precise application. A change of carrier needs a map and bounds
   on its effect on the full equations. Record what the result still assumes.

The [former overview and gravity packet list](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/research/README.md)
preserves earlier research directions and dispositions. Live assignments are
in [00_WORK](../../00_WORK/README.md).

## Published research checkpoints reproduced for main

These replays preserve the source checkers and their declared finite scope.
The original proof owners remain the pilot and their respective PRs. These
earlier results alone left the price open. See the [two-return argument](D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале)
for its scope. The wider flag remains `GR_closed=false`.

| Source and scope | Local executable evidence |
|---|---|
| [Pilot A91, prepared cold return](https://github.com/gvakhrushev/d0_15/blob/56d097dbae19d5dd9798150f5dd1ba3715dd33f6/02_REGISTRY/research/sources/d0_two_agent_pilot_2026-11-13/direct/round91/clock/PREPARED_COLD_RU.md). Both determinant polarities recover the two H.1 fixture rows on the specified prepared cut. | [Checker](sources/d0_two_agent_pilot_2026-11-13/direct/round91/clock/check_prepared_cold.py) · [Published and reproduced JSON](sources/d0_two_agent_pilot_2026-11-13/direct/round91/clock/prepared_cold_result.json) |
| [PR #334, guarded dummy reading](https://github.com/gvakhrushev/d0_15/blob/fdb4565363c57cd23b0ee22e9bafdd7f5f3e973e/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-11-19/metric/GUARDED_DUMMY_CQ_READER_RU.md). The declared recorded CQ slope and coherent RAW parity are checked on their two specified cuts. | [Checker and its input directory](sources/d0_gr_2026-11-18/followups/2026-11-19/metric/check_guarded_dummy_cq_reader.py) · [Published JSON](sources/d0_gr_2026-11-18/followups/2026-11-19/metric/guarded_dummy_cq_reader_result.json) |
| [PR #402, fixed-support Parry comparison](https://github.com/gvakhrushev/d0_15/blob/e9a3a87dd0ce46e74e4a41fcfad26e98e7e0fe39/02_REGISTRY/research/sources/d0_validated_parry_price_2026-11-06/README.md). The symbolic check gives a constant scalar moment and a separate mean-price source on the three declared outcomes. | [Checker](sources/d0_validated_parry_price_2026-11-06/check.py) |
| [PR #202, corrected E2 transverse Euler check](https://github.com/gvakhrushev/d0_15/blob/cd3e3a3a43892f23b83c1bf7f1c6a4aae918e779/02_REGISTRY/research/MEMO_A4D_RESOLVED_CURVED_STATIONARY_CLOSURE.md#0a-corrective-full-euler-audit-2026-09-26). On the specified enlarged parabolic family the true complement derivatives force `j = gamma = delta = 0` at a full stationary point. The curved stationary search remains open. | [Checker](certificates/a4d_resolved_curved_stationary_e2_enlarged12_full_transverse_check.py) |

The first three replays used CPython 3.13.5, NumPy 2.5.5, mpmath 1.3.0, and
SymPy 1.14.0. Run each checker with `python -BO -W error`. The Parry check also
gave the same output in normal mode. A91 reproduced its JSON exactly. The
guarded dummy checker passed all built-in checks. Two `full_CQ_direct_difference` fields
differed from the archived output by `8.881784197e-16` in absolute value,
within the existing `2e-12` direct-CQ check. The archived output is preserved.
The E2 check ran in both modes with CPython 3.9.6 and SymPy 1.14.0 and matched the source SHA-256
`118bb147c929791a5c208f30bc6e829e0d596ad15deece9ecbe57e6aa336d432`.

## Material with limited scope

- [FUGU v5](A4D_FUGU_V5_OPERATOR_AUDIT.md) concerns a fixed-vector rank diagnostic. Use the moving-null transport result for a claim about joint response.
- [Operational cut and record](D0_OPERATIONAL_CUT_AND_RECORD_RESEARCH.md) describes a finite question. Check the current manifest and published work before taking it up.
