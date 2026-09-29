# A4D Y temporal Lorentz product-rigidity audit

Task: `EXP-A4D-JOINT-RESPONSE-DECOUPLING-MICROSTRUCTURE`  
PR: #310  
Status: exact scoped results; global terminal remains open.

## The submitted extra boost is not an independent direction

In the owned convention, `B=K1+K2+K3`. The proposed added generator was also
`W=K1+K2+K3`, so `C_B(-d) C_W(kappa)` stays in the same one-dimensional
subgroup. Exact Cayley composition gives

```text
C_B(-d) C_B(kappa) = C_B(t),
t = 4*(kappa-d)/(4-3*d*kappa).
```

The submitted coefficient is exactly `(3*t^2+4)/(3*t^2-4)`. Its negative
discriminant is correct, but it reparameterizes the already owned boost row.
A genuinely new boost direction must be specified as a different generator.

Owner: `a4d_y_boost_cayley_composition_check.py`.

## Arbitrary temporal boost direction is excluded on the `z=1` seed

Let `V=u1*K1+u2*K2+u3*K3`, `r2=u1^2+u2^2+u3^2`, and `s=u1+u2+u3`. For the
product-plane solder `S_f=I+(f-1)*P_perp` and temporal link `C_Y(1)*C_V`, the
literal role-0 boost Euler rows have an exact polynomial combination

```text
P1*E_K1 + P2*E_K2 + P3*E_K3
  = ((r2+4)*(s^2*r2+64)/(r2-4)) * (3*f0^2-f1^2-f2^2-f3^2).
```

On the real Cayley chart `r2 != 4`, the multiplier is nonzero because
`r2+4>0` and `s^2*r2+64>=64`. Stationarity therefore makes `f^2`
backward-harmonic; the finite maximum principle makes `f` constant on a
connected periodic spatial carrier. This covers all three real temporal
boost directions, including those transverse to `K1+K2+K3`.

Owner: `a4d_y_full_boost_product_rigidity_check.py`.

## Arbitrary temporal `SO(3)` spin with the owned boost-dual factor

Let `R=a*J12+b*J13+c*J23` and use `K0=C_Y(1)*C_B(-d)*C_R`. Three literal
role-0 boost rows have the exact combination

```text
C1*E_K1 + C2*E_K2 + C3*E_K3
  = -2*(3*d^2+4)/(3*d^2-4) * Mspin * (3*f0^2-f1^2-f2^2-f3^2),
Mspin = 3*d^4*(a-b+c+3)^2 + 4*(a-b+c-4)^2.
```

The multiplier vanishes over the reals only when `d=0` and `a-b+c=4`.
On that full exceptional plane, nine spatial-role rotation rows are linear
in `(f0,f1,f2,f3)`, have rank 3, and have kernel exactly
`span{(1,1,1,1)}`. The exceptional case therefore also forces a constant
product profile. The exact checker verifies both reciprocal phase-2
completion and the alternative `C_Y(1)^(-1)*C_R` phase-2 ordering.

Owner: `a4d_y_full_spin_product_rigidity_check.py`.

## Independent `J12` coordinate audit

The separate local certificate for `C_Y(1)*C_B(-d)*C_J12(rho)` writes the
boost-row multiplier as

```text
D = 3*d^4*(rho+3)^2 + 4*(rho-4)^2.
```

It confirms that `rho=4/3` at `d=0` is regular. At `(d,rho)=(0,4)` the role-0
boost block alone has the positive nonconstant witness
`(f0,f1,f2,f3)=(1,3/7,1,1)` with Laplacian `40/49`; three selected spatial
rows kill it on the homogeneous phase-link slice, allowing an independent
phase-2 `J12` parameter. This is a coordinate cross-check of the full-spin
result, not a classification with arbitrary sitewise link amplitudes.

Owner: `a4d_y_j12_product_plane_local_ideal_check.py`.

## Remaining temporal question: noncommuting boost and spin

The genuinely new six-parameter factor is
`K0=C_Y(1)*C_V*C_R`, with arbitrary `V` and `R`. The reported numerical
scout found a one-dimensional left-null combination of the three boost rows
that cancels all linear neighbour-`f` terms at its sampled parameter points;
the remaining quadratic coefficients had the Laplacian ratio `3:-1:-1:-1`.
That is diagnostic evidence only. No exact multiplier or complete real zero
locus has been established for the mixed six-parameter family.

The exact `J12` certificate above is the slice `V=d*(K1+K2+K3)` and
`R=rho*J12`; it is a regression control for the next elimination, not a
substitute for it.

## Global boundary

Even full temporal Lorentz product rigidity would not close PR #310. Arbitrary
transverse corrections on spatial links, an exact all-Bloch classification
of the full joint symbol, a refinement-uniform range estimate, and nonlinear
center/range control or an admissible joint-critical countersequence remain
open. The most negative eigenvalue of the connection Hessian is not a
uniform inverse certificate; the required linear object is a projected
smallest-singular-value bound or an exact Laurent-minor equivalent.

No task-level `CLOSED` or global `NOGO` is claimed.
