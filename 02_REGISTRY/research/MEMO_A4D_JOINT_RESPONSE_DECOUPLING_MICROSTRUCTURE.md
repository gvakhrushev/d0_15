> **STATUS CORRECTION — supersedes the finite-defect interpretation at ea6e9d0.**
>
> A follow-up literal-pairing audit found that the mixed metric/connection Bloch phase in the ea6e9d0 response assembly did not follow the same test-variable placement convention as the connection block. The flat z=0 control did not detect this because the sign enters quadratically there. Therefore the exported z=1 TT defect at ea6e9d0 must **not** be used as an on-shell or physical response obstruction.
>
> A corrected exact checker is now integrated for the 10-component low-color response, all four Bloch axes, and the four-axis averaged `q12` values. It reproduces the supplied averages, but it does not yet check the 40-component phase-resolved metric Euler or the reported 20-component normal-curvature compatibility calculation. Those latter claims remain provisional.
>
> The corrected checker covers only the finite low-color averages. Treat per-site values, the `240`-entry count, and the normal-jet compatibility result in the supplied report as awaiting exact repository replay.
>
> Consequently the task terminal remains OPEN. The next gate is an owner-faithful phase-resolved 40-row mixed Euler and the exact curvature-to-center compatibility map. Only then can the nonlinear stationary branch and refinement-uniform remainder be attempted.

# A4D joint response decoupling — stationary-center quotient

Task: EXP-A4D-JOINT-RESPONSE-DECOUPLING-MICROSTRUCTURE
Execution: PR #310
Lifecycle: IN_PROGRESS; PR remains Draft
Action and scope: unchanged naked star action; no selector, torsion equation, spectral filter, or added action term.

## 0. Pinned inputs

These inputs were rechecked against the current main line on 2026-09-29. The listed merge commit is the exact integrated version consumed by this execution.

| Input | State | Merge commit |
|---|---|---|
| #216 smooth J2 resonance and comparator | MERGED | 5523d8f679c1ea02f9b73d757c81649740010d0a |
| #223 normal-coordinate locality | MERGED | 25de48600cbc7c06e233d7b8f886f89566bdd6a4 |
| #226 metric-response sensitivity | MERGED | 4b145afe33b2fb7381615199167608b71457d01d |
| #227 curved connection-stationary control | MERGED | 245095f941a047dec95877ef03996742f37cb429 |
| #232 exact curved nongauge Y joint vacuum | MERGED | caa1e65087ddf15cda35325189ebfcbf51a56592 |
| #237 post-no-go gravity synthesis | MERGED | 7d7ad1ba561dc1fb1d726ea54307679f09e0dd88 |
| #275 exact Y slow stationary lift | MERGED | ad61743e5be3de25ac987a912e497d26fd531271 |

## 1. Typed target and comparison convention

At fixed connection, the finite metric Euler response is the vector E_Q(Q,K) in the direct sum over sites of Sym²((R⁴)*), with ten symmetric Gram coordinates per site. The physical normalization is applied after evaluation: R_h(Q,K) = h^-2 E_Q(Q,K).

For refinement statements, the owner sum norm from #226 is the default: sum over sites and symmetric Gram components of the absolute value. Any continuum claim must name its testing topology and justify the reconstruction map into it.

The designated comparator is the #216 smooth branch evaluated on the same sampled smooth metric Q_h. The source convention must be stated with every result. Comparing two exact solutions of the identical prescribed metric-source equation makes their response difference zero by substitution; that is only a tautological control.

The task target remains the normalized response difference
D_h(K_h) = h^-2 [ E_Q(Q_h,K_h) - E_Q(Q_h,K_h^sm) ]
for the declared exact joint-critical class, including the curved nongauge microstructure in #232.

## 2. Why the stationary center is the right object

The exact #232 period-four Y family satisfies E_K(eta,K_Y(z)) = 0 and E_Q(eta,K_Y(z)) = 0. For nonzero z it has nonzero plaquette curvature and is nongauge. Thus a universal estimate forcing every zero-residual connection into one smooth/LC-like fiber cannot cover this family.

Separate the stationary center from transverse range directions. Normal rescue may still control the range. Along the center, the relevant question is whether the metric response is constant on the physical stationary fiber.

The decisive finite test is the slow Bloch metric symbol around a genuinely curved point of the Y branch, with a Lyapunov–Schmidt reduction at the singular zero-momentum connection Hessian. No inverse of that singular Hessian is used.

## 3. Corrected finite response at z = 1

The historical `a4d_y_curved_response_quotient_check.py` and its JSON retain the superseded one-axis phase assignment. The current checker is `a4d_y_curved_response_phase_corrected_check.py`; it reconstructs the 96 by 96 connection Hessian and uses the corrected mixed convention: connection RHS `B(lambda^-1)`, metric readout `B(lambda)`.

At z = 0, the reconstructed Hessian equals the owned #275 matrix `L2/2` entry by entry, has exact rank 80 and kernel dimension 16, and the low-color quadratic symbol matches one half of the Einstein symbol in all four axes. At z = 1, the Hessian has exact rank 94 and a two-dimensional center spanned by the right-log Y tangent and the phase-0/2 boost-dual direction. The checker solves the range and center equations exactly for each axis.

For the 10-component metric perturbation shared across the four phases, the corrected `q12` coefficient and its defect from the flat control are:

| Bloch axis | Curved `q12` coefficient | Defect vs flat | Defect rank |
|---|---:|---:|---:|
| `e0` | `-186451/236250` | `-34163/118125` | 6 |
| `e1` | `-2665927/85127280` | `-2665927/85127280` | 8 |
| `e2` | `-2665927/85127280` | `-2665927/85127280` | 8 |
| `e3` | `177811967/340509120` | `7557407/340509120` | 8 |

In this 10-component reduction the averaged first-order response vanishes in each axis. This is a finite low-color result. It is not the full local 40-component Euler readout, and the reported per-site coefficients are not asserted by this checker. The `e0,q12` averaged coefficient is a finite TT-sector entry, but its on-shell status still depends on phase-resolved and normal-jet compatibility.

## 4. Reproduction

Run:

    python3 02_REGISTRY/research/certificates/a4d_y_curved_response_phase_corrected_check.py

The script checks the flat owner match, exact ranks and center vectors, four-axis Fredholm compatibility, exact range solves, all-axis Einstein controls, the submitted averaged ledger, a direct rational Schur limit control, and a hostile swapped-phase control. The exact generated output is `a4d_y_curved_response_phase_corrected_results.json`; the submitted JSON is retained as `a4d_y_curved_response_corrected_report.json` (source SHA-256 `79e6db7d96a0863a6af56e94752d080d5505a7fc47a307b752269dd092c4e230`). Only its four-axis aggregate fields are cross-checked; per-site entries are explicitly outside this certificate.

The registered scope is `A4D-Y-CURVED-RESPONSE-PHASE-CORRECTED-FINITE-RESPONSE`, not an Einstein no-go terminal.

## 5. What this settles and what it does not

The corrected four-axis aggregate contains nonzero finite response differences at z = 1. It does not settle the response on the full phase-resolved physical quotient. The task requires the exact source-compatible normal-jet map and then an actual smooth-background joint-critical sequence before either finite mismatch can support a continuum conclusion.

The following distinctions remain binding:

- #232 is an exact curved nongauge joint vacuum at the flat metric and has zero metric response there.
- #227 is curved and connection-stationary with nonzero metric response, but is not a joint-critical metric counterexample.
- #275 supplies an exact slow off-shell coefficient, not an on-shell response residue.
- #317 and #315 are algebraic character and local Smith controls, not nonlinear stationary-response theorems.
- An identical-source comparison between two exact solutions is tautological.

## 6. Single remaining gate

The smallest missing repository result is the owner-faithful 40-row phase-resolved response plus the exact 20-component normal-curvature compatibility map. If that map leaves a nonzero compatible direction, continue it through a uniform nonlinear Lyapunov--Schmidt construction over a genuinely curved sampled metric and prove an `o(1)` remainder after `h^-2` normalization. The submitted report's claim of one surviving curvature component is not yet independently certified.

Until these gates are proved or refuted, keep PR #310 Draft and Lifecycle IN_PROGRESS. Do not promote the finite certificate to either task terminal:

- Positive: A4D-JOINT-PALATINI-RESPONSE-DECOUPLING-CLOSED.
- Negative: A4D-JOINT-MICROSTRUCTURE-METRIC-RESPONSE-NOGO.
