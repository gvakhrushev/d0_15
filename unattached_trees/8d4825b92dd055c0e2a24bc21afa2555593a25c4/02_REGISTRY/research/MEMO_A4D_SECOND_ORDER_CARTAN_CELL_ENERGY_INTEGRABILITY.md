# A4D Second-Order Cartan Cell-Energy Integrability

Conditional algebraic note, 2026-09-24. This is not the terminal deliverable for `EXP-A4D-SECOND-ORDER-CARTAN-CELL-ENERGY-INTEGRABILITY`: the active flux-energy worker reports its required package incomplete, and its accepted kernel/source memo is not available in the inspected current state. The formulas below are conditional on the stated quadratic-kernel family. This note does not change task lifecycle state or promote a finite physical symmetry.

## Conditional algebraic verdict

```text
FINITE-CARTAN-SECOND-JET-PRIMITIVE-REQUIRED
```

The owned first Cartan jet does not select the constant cell-energy coefficient `c`. Exact second-order covariance fixes the symmetric part of the matter transformation's second jet in terms of `c`; the scalar delta witness makes that dependence explicit. The usual additive one-parameter completion fixes the second jet to `G²` and fails for every `c` in the current constant-`c` family. A different, independently specified second jet is therefore required before this covariance equation can select an energy law.

This is not a no-go for every possible bounded-local finite Cartan action. No such action or its composition law is selected by the cited owners. In particular, the affine path-group owner supplies path composition and affine gauge algebra, but no theorem identifying its linear part with the energy transformation `Q(t)` or fixing `Q''(0)` for this kernel.

## Exact two-jet identity

Let the real finite-dimensional quadratic kernel and matter transformation have jets

\[
W(e(t))=I+tH(h)+\frac{t^2}{2}\bigl(H(a)+B(h,h)\bigr)+O(t^3),
\qquad
Q(t)=I+tG+\frac{t^2}{2}K+O(t^3),
\]

where `e'(0)=h`, `e''(0)=a`, `DW_0[h]=H(h)`, and `B=D²W_0`. Multiplication gives

\[
Q(t)^{-1}=I-tG+t^2\left(G^2-\frac K2\right)+O(t^3).
\]

Thus

\[
Q(t)^{-T}Q(t)^{-1}
=I-t(G^T+G)
+t^2\left((G^T)^2+G^TG+G^2-\frac{K^T+K}{2}\right)+O(t^3).
\]

Equating this with `W(e(t))` under `W(e(t))=Q(t)^{-T}W(0)Q(t)^{-1}` and `W(0)=I` proves

\[
\boxed{H(a)+B(h,h)=2(G^T)^2+2G^TG+2G^2-(K^T+K).}
\]

For a symmetric kernel, this equation constrains `K` only through `K+Kᵀ`. For any supplied `a`, `B`, and `G`, put

\[
S=2(G^T)^2+2G^TG+2G^2-H(a)-B(h,h).
\]

Then all algebraically compatible second jets are exactly

\[
K=\frac12 S+A,\qquad A^T=-A.
\]

There is no selection of `B` unless a rule independent of `B` fixes the symmetric part of `K`.

The background chain rule itself is

\[
e(t)=th+\frac{t^2}{2}a+O(t^3)
\quad\Longrightarrow\quad
W(e(t))=W(0)+tDW_0[h]+\frac{t^2}{2}\bigl(DW_0[a]+D^2W_0[h,h]\bigr)+O(t^3).
\]

When `DW_0[v]=H(v)` and `D²W_0[h,h]=B(h,h)`, its algebraic second coefficient is `H(a)+B(h,h)`, as used above.

## Five-cycle delta witness

Take `L=5` (the same proof works for every `L≥3`), sites in `ZMod L`, and

\[
(Uf)(x)=f(x+1),\quad D=\frac L2(U-U^{-1}),\quad \Delta=L(U-I),\quad
\xi=\delta_0,\quad h=\Delta\xi,\quad G=M_\xi D.
\]

Then `h(0)=-L`, `h(-1)=L`, and `h` is zero elsewhere. The coframe response

\[
H_0(v)=\tfrac12(M_vU+U^{-1}M_v)
\]

satisfies `H₀(h)=-(G+Gᵀ)`. Since `G` has only row 0 nonzero and that row is supported at columns `+1,-1`, while `Gᵀ` has only column 0 nonzero, `G²=(Gᵀ)²=0`. The nonzero block of `GᵀG` on indices `(+1,-1)` is

\[
\frac{L^2}{4}\begin{pmatrix}1&-1\\-1&1\end{pmatrix}.
\]

For any acceleration `a`, `H₀(a)` has zero diagonal: both shift terms move every site when `L≥3`. For the current Hessian family `B_c(h,h)=2cM_{h^2}`, the diagonal of the covariance identity therefore forces

\[
K_{+1,+1}=\frac{L^2}{4},\qquad
K_{0,0}=-cL^2,\qquad
K_{-1,-1}=L^2\left(\frac14-c\right).
\]

At `L=5` these are `25/4`, `-25c`, and `25(1/4-c)`. At `L=3` they are `9/4`, `-9c`, and `9(1/4-c)`. The proof uses only the distinctness of `0,+1,-1`, so covers every `L≥3`.

Consequences:

- The arbitrary background acceleration `a` cannot repair the diagonal mismatch.
- Both `K=0` and the exponential value `K=G²=0` fail at the `+1,+1` entry, where the left side is zero and the right side is `L²/2`. This rejects the exponential completion for every real `c`, including `c=1` and `c=2`.
- For a general `K`, the full matrix equation fixes `K+Kᵀ`; its skew part remains invisible. The delta witness's three diagonal conditions are necessary, not a proof that a local transformation realizing them exists.
- The same formula `K+Kᵀ=S` applies without change to non-delta `ξ`; it does not rely on a delta-specific covariance law. For example, on `L=5`, `ξ=δ₀+δ₁` gives `h(1)=-5`, `h(4)=5`, and zero elsewhere, and its compatible symmetric second jet is obtained from the displayed full-matrix `S` formula.

## What composition does and does not supply

If the finite transformation is required to be an additive one-parameter group, `Q(t+s)=Q(t)Q(s)`, differentiating the group law twice at zero gives `Q'(0)=G` and `Q''(0)=G²`. Hence this group law supplies the exponential second jet and the delta witness rejects it for the whole constant-`c` family.

The affine Cartan path algebra currently owned in `ArchiveAffineCartanConnection` is a genuine finite affine composition law for link transports. Its path/gauge theorems do not identify that law's linear component with this `Q(t)` on the matter quadratic form. It therefore does not supply a competing `K` for the identity above. No stronger bounded-local action no-go follows: such a claim would need a declared class of admissible transformations and a proof that its composition laws cannot realize the required symmetric jet.

## Scope boundary and Lean handoff

The algebraic seam is classified conditionally, without a physical interpretation:

- No value of `c` is selected because `K` is not fixed independently.
- The result is not a finite diffeomorphism theorem, Lorentz-stress claim, Einstein equation, or BOOK `F_N` result.
- Moving-differential parent Ward, reverse-star selection, and an energy-volume identity are not consequences of this kernel calculation. The affine path owner supplies no replacement for those bridges.
- This memo does not accept or import a located-star owner. The located primal/dual star remains a separate gate.

The Lean handoff is purely finite algebra: define a matrix two-jet, prove the inverse coefficient and congruence coefficient, state the Hessian chain rule for `e(t)`, instantiate the `L=5` cyclic shift/delta witness, prove `H₀(a)` has zero diagonal for arbitrary `a`, and derive the three diagonal constraints and the `K=0` / `K=G²` contradictions. State the general compatible-`K` result as an equation for `K+Kᵀ`, retaining its free skew part. Do not add a finite-action interface with theorem fields standing in for a missing action or composition law.

```text
FINITE-CARTAN-SECOND-JET-PRIMITIVE-REQUIRED
```
