# OPEN FAMILY of certified all42 roots along the PF-weight direction (t, -t)

Date: 2026-12-07. Status: **candidate / DRAFT** (not yet minted; skeptic pass pending).
Extends: `A4D_EXACT_UNPADDED_NATIVE_GOLDEN_ALL42_NONFLAT_ROOT_2026-10-22.md` (the certified
unpadded all42 nonflat root, radius-1e-24 ball, contraction < 2.45e-5).

## Claim (DEF-0.2.2 form)

For the certified full42 N1 CQ model with PF weights rho=(1+t, 1-t), t in the probe list
{1e-6, 3e-6, 1e-5}, there exists a unique root z*(t) of all 42 unpadded Euler equations in an
inf-norm ball of radius 1e-24 around the Newton center `center_family_t<t>.json`, certified by
the SAME rigorous interval-Banach pipeline as the parent certificate:
`check_family_t.py --t <t>` (parameterized copy of `check_interval42.py`).

All three probes PASS: status `PASS_RIGOROUS_INTERVAL_BANACH_FULL42_N1`,
contraction_inf < 2.45e-5 (identical to parent), center drift from the previous center
~ 1.9e-3 * t (t=1e-6: 2.22e-9; t=3e-6: 6.7e-9 approx; t=1e-5: 1.56e-8), consistent with the
computed sensitivity dS/dkappa ~ 6.5e-5 and preconditioner norm < 40.

## What is new

The parent certificate owns ONE root at weights (1,1). This work certifies a one-parameter
family of roots along the PF weight direction, each with the full interval-Banach certificate
(exact rational preconditioner, interval Hessian/residual bounds, ball radius 1e-24). This is a
direct computational step toward task (2) "native PF / scale-uniform refinement": the open family
is no longer a single point but a certified smooth branch (smoothness follows from holomorphic
dependence of the price on t and the uniform contraction, IFT argument — analytical statement
still DRAFT).

## Method

1. `newton_family_centers.py`: high-precision Newton on grad S = 0 (complex-step derivative,
   df=1e-45, Hessian by central differences dj=1e-30, Decimal 200 / mpmath 150 dps), seeded
   from the previous center (cascade). Gradient reaches |g|_inf < 1e-90.
2. `check_family_t.py`: parameterized copy of the certified checker — weights=(1+t,1-t), center
   loaded from the JSON file as exact decimal strings (NOT via mp at default dps — that bug
   silently truncated the center to 15 digits and was caught by the fmax=9e-16 vs 6e-72
   discrepancy; the fix stores strings and converts at load time, like the parent checker).

## Named risks (pre-registered attack surface)

1. **Smoothness claim is IFT-level, not interval-certified over a continuum**: certificates are
   pointwise at three t values. A skeptic may demand an interval certificate uniform over an
   interval of t (parameter version of the Banach argument). Scope: the certificates are
   pointwise; continuity/smoothness is stated as DRAFT.
2. **Center-precision trap**: any future re-run MUST load centers as decimal strings; loading
   through float/mp default precision reproduces the caught bug (silent 1e-13 residual floor).
3. **Cascade seeding**: each Newton step's basin is the certified ball of the previous step; a
   jump far along t may land outside. Budget: drift ~1.9e-3*t vs ball 1e-4 — safe for
   |t| up to ~0.05 per step, untested.
4. **The second PF entry** (rho in clicks normalization) is inside the SAME model; the probe
   holds the click normalization fixed — weights enter only where the parent certificate has
   them. Cross-check: parent `check_interval42.py` still passes untouched.

## Files

- `newton_family_centers.py` — Newton driver
- `center_family_t{t}.json` (t = 1e-6, 3e-6, 1e-5) — exact decimal centers + drift
- `check_family_t.py` — parameterized certified checker (--t, --json)
- `RESULT_family_t{...}.json` — PASS certificates

## Disposition requested

Candidate for registry entry as: certified pointwise family of all42 roots along PF direction
(t up to 1e-5 tested), full Banach certificates at each probe; smooth branch DRAFT.
