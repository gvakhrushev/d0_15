# Uniform C³ bound M₃ on the certified full42 collar — C²-gate continuum half CLOSED (candidate/DRAFT)

Date: 2026-12-07. Status: **candidate/DRAFT** (skeptic pass not yet run). Scope: certified
selected static scene price only. No GR-closure conclusion drawn from this alone.

## Claim (DEF-0.2.2 form)

For the certified selected full42 price S (certified_model.CQ, scientific owner
`d0_full42_interval_banach_2026-10-22/check_interval42.py`), a uniform bound

    sup_{z in box} | ∂³S / ∂z_i ∂z_j ∂z_k |  <  M₃ = 6·10¹³

holds for ALL i,j,k ∈ {1..42} on the entire complex polydisc box of radius R = 1e-4
around the certified center CENTER['z42'] (real and imaginary directions), i.e. on the
same box already interval-certified by the Banach certificate.

## Proof (one line + pointer)

Multivariate Cauchy on the polydisc torus: each third derivative at any point of the
box equals a torus integral of S over the distinguished boundary, hence
|∂³S| ≤ 3! · sup|S| / R³. The uniform price bound sup|S| < 10 on the WHOLE box is
re-certified in the run (same assert as check_interval42.py:87-93). So
M₃ = 6 · 10 / 1e-12 = 6·10¹³. Holomorphy of S on the box follows from the certificate:
S is a composition of polynomials, logs of certified-nonzero arguments and exps; the
existing certificate asserts the nonzero clicks / log arguments on this very box.

Certificate: `check_uniform_c3_collar.py` → `RESULT_uniform_c3.json`
(status PASS_UNIFORM_C3_BOUND_ON_CERTIFIED_COLLAR).

## Gate (8) budget

The C² source-identifiability gate
(`A4D_FULL42_GOLDEN_CODE_GRID_C2_SOURCE_IDENTIFIABILITY_GATE_2026_10_22`, eqs (7)-(8))
demands, for grid-stencil first-source transfer to the continuum Euler system:

    first-source mismatch  ≤  ε_h / h  +  (M₃ + M₃⁽⁰⁾) h² / 6.

With M₃⁽⁰⁾ = M₃ (the certified continuum model IS the selected model), the h²-term
drops below the certified first-source scale 2.001e-67 for every grid spacing

    h < h* = (6 · 2.001e-67 / 6e13)^{1/2} = 1.41456…·10⁻⁴⁰.

So for h < h* and ε_h = o(h), gate (8) closes — the continuum half of the C² gate is
now owned. The previously missing piece ("a UNIFORM third-derivative bound M₃ on the
real selected scene operator over the physical collar") is supplied, uniformly, with
an explicit constant and an explicit h*.

## Scope flags (honest)

- covers: certified selected static scene price (continuum side of gate).
- NOT covered: the moving P / Δ_N / Info processor (named-open), the genuine full
  42-covariant Book03 residual 𝓡 (genuine_compulsory_Book03_source_small = UNKNOWN
  untouched), grid-side ε_h = o(h) bound, and full physical GR closure.
- Killing hook: any point in the certified box where the interval price evaluation
  exceeds |S| ≥ 10 falsifies the certificate immediately (re-run the script).

## Pre-flight / non-duplication

No prior owned uniform C³ bound exists in the registry (grepped theory_status_map,
CLAIM_TO_LEAN_MAP, research memos on 2026-12-07). The open-collar memo owns a
Cauchy-style third-derivative estimate only in the 1e-24 existence ball
(5.78e-66 term) — a local, not a uniform-over-collar bound. Cross-referenced, not
duplicated.
