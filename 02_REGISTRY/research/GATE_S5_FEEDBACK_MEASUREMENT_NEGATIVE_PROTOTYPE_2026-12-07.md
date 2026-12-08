# Gate §5 steps 3–4 prototype: DJ_F measurement — negative result on the naive moving split

Date: 2026-12-07. Status: **candidate/DRAFT — negative prototype**. Scientific
scope flags: `naive_rank8_split_closes_gate6=false`; `golden_control_reproduced=true`;
`observer_pair_G(X)_construction=NOT_SUPPLIED`; `GR_closed=false`.

## What was measured

First numerical evaluation of the full-feedback first source `DJ_F` on all ten
metric tangents of the full16 carrier, against the exact gate-(6) target
`DJ_F[H01] = −128/9` (A4D_BOOTSTRAP_TRACEFREE_CANCELLATION_GATE_2026_10_21.md,
eq (5)–(8), (10); heat constants from A4D_NATIVE_SOLDERED_HEAT_SOURCE.md
eq (9): L=4, β=log2/32, flat Q=I, `pack(C)` = (−64/3, 128/9×7, 64/3×3)).

Objects consumed (owned, cross-referenced):
- Covariant moving-split feedback `F = P U†(I−P) U P`, `DJ_F = z·Tr(R dF)` —
  owned form from `d0_root_moving_cut_2026-10-28/check_root_moving_cut.py`.
- Golden fixed-compression control: owned theorem `DJ_2 ≡ 0` (gate eq (8)).

Certificate: `sources/d0_gate_s5_feedback_measurement_2026-12-07/check_gate_s5_feedback_measurement.py`,
results in `RESULT_gate_s5_steps34.json`.

## Findings

1. **Golden control reproduced**: DJ_F ≡ 0 (≤1e-17) on all ten tangents for the
   fixed-compression class — the owned eq-(8) vanishing holds on this carrier.
2. **Negative result**: the naive rank-8 moving split with a structural metric
   lift `W = H ⊗ I₄` yields DJ_F ∈ [−0.09, +0.88] — near-zero noise, six orders
   of magnitude from the required −128/9 ≈ −14.22 on H01. The gate target is
   NOT produced by generic projector deformation.
3. **Consequence (named scope)**: the −128/9 compensation is a structural
   requirement on the execution class, not an automatic consequence of
   "moving" the feedback. Both the fixed Golden class (zero by theorem) and
   the naive moving split (zero by measurement) fail to generate the required
   nontrivial source. The remaining construction space is executions where the
   moving adjoint d†_G = G⁻¹d*G enters F nontrivially — gate §5 step 2 in full
   form with the observer pairing G(X), which is exactly the object the
   soldered-heat memo lists as "no general moving-adjoint theorem" owned yet.

## Errors of record / honesty flags

- The (P, U) used is a structural prototype, not an owned admitted execution;
  the measurement bounds THIS class only, not all executions.
- No Δ_N ≅ Δ²_soldered identification is asserted; the gate (6) target is used
  as the owned comparator.
- No GR closure and no scientific acceptance is claimed anywhere here.

## Falsification / reopening hook

Any execution class that produces DJ_F[H01] within 1e-3 of −128/9 on this
carrier (same heat constants, same tangent convention) falsifies the scope
limitation above and reopens the gate directly.
