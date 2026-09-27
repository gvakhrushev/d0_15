# A4D diagonal microstructure slow-background response

**Task:** `WRK-A4D-DIAGONAL-MICROSTRUCTURE-SLOW-BACKGROUND-RESPONSE`
**Class:** `WORKER`
**Research lane:** `EXP-A4D-JOINT-PALATINI-LOCAL-UNIQUENESS`
**Parent:** `CTRL-A4D-RESOLVED-AFFINE-PROGRAM-WAVE`
**Inputs read:** merged PR #232 (`MEMO_A4D_JOINT_PALATINI_LOCAL_UNIQUENESS.md`, exact certificate `a4d_joint_palatini_exact_diagonal_vacuum_check.py`); `A4D_J2_METRIC_RESPONSE_SENSITIVITY.md` for the raw metric partial and the single factor `h^{-2}`.
**Certificate:** `02_REGISTRY/research/certificates/a4d_diagonal_microstructure_slow_background_response_check.py`

## 0. Terminal

\[
\boxed{\texttt{DIAGONAL-MICROSTRUCTURE-SLOW-BACKGROUND-RESPONSE-ORDER-H-NOGO}}
\]

On the constant slow Gram below, the pointwise difference is exactly linear in the mesh amplitude \(h\):

\[
\boxed{
\Delta E_Q[v]
=
\sigma(p)\,
\frac{h z}{4+3z^2}.
}
\]

The coefficient of \(h\) is nonzero for every \(z\neq 0\). There is no \(h^2\) term on this path. In particular \(\Delta E_Q\) is not \(o(h^2)\), and it is not of the form \(c h^2+o(h^2)\).

The owned normalization multiplies this partial once, after the derivative:

\[
h^{-2}\Delta E_Q[v]
=
\sigma(p)\,
\frac{z}{h(4+3z^2)}.
\]

For each fixed \(z\neq 0\) this diverges as \(h\to 0\). The smooth identity connection on the same Gram has metric partial \(0\). A finite normalized Einstein value cannot agree with this pointwise response.

## 1. Objects

The connection is the period-4 family of #232. With \(Y=J_{12}-J_{13}+J_{23}\) and \(U(z)\) its Cayley image,

\[
p(x)=x_0+x_1+x_2+x_3\pmod 4,
\qquad
(W_0,W_1,W_2,W_3)=(U,I,U^{-1},I),
\]

\[
L_0(x)=W_{p(x)},\qquad L_s(x)=I.
\]

The three curved plaquettes based at a site of phase \(p\) have curvature \(\sigma(p)\,c(z)\,Y\), where

\[
c(z)=\frac{4z}{4+3z^2},
\qquad
\sigma=(+1,+1,-1,-1).
\]

Spatial plaquettes are flat. #232 already gives \(E_Q(\eta,K(z))=0\). This note does not reopen that identity; the \(h=0\) evaluation below reproduces it on the tested direction.

\(K_{\mathrm{sm}}\) is the identity-link connection. Every plaquette curvature is zero, so the naked-star metric partial is zero for every Gram. A constant metric also has vanishing continuum Einstein curvature. This note does not run a discrete Levi-Civita solver; the computed comparison is the identity connection.

The Gram path is constant on the lattice. In the symmetric section \(\Theta=I+S\eta/2\),

\[
q=E_{12}+E_{21},
\qquad
Q(h)=\eta+h q+h^2\frac{q\eta q}{4}.
\]

The tested metric direction is \(v=E_{01}+E_{10}\). Both matrices are symmetric, and \(\det Q(0)=-1\).

A slow amplitude envelope \(z+h\zeta\) is tested only as a jet of the curvature coefficient. It does not move the links off the period-4 pattern.

## 2. Exact directional response

The metric partial in the direction \(v\) is the \(t\)-derivative, at \(t=0\), of the site star density on the section of \(Q(h)+t v\). The certificate evaluates it from the plaquette curvature, not from a truncated series. The result is exactly \(\sigma(p)\,h z/(4+3z^2)\) for every phase, every real \(z\) in the Cayley chart \(4+3z^2\neq 0\), and every \(h\). The powers \(h^0\) and \(h^2\) are absent.

Thus the first nonzero mixed term is order \(h\), with coefficient

\[
\sigma(p)\,\frac{z}{4+3z^2}.
\]

At \(z=1\) and \(h=1/n\) the normalized value has absolute value \(n/7\).

The same derivative on the pure spatial trace \(\mathrm{diag}(0,1,1,1)\) is identically zero. The nonzero witness is special to \(q\), not a feature of every symmetric background.

Replacing \(z\) by \(z+h\zeta\) changes the coefficient of \(h\) by nothing. The first correction is

\[
\sigma(p)\,h^2\zeta\frac{4-3z^2}{(4+3z^2)^2}.
\]

An envelope of the microstructure amplitude does not remove the order-\(h\) term.

## 3. What is not claimed

The four phase values sum to zero. On the \(4^4\) period cell the curvature sign also has total mass zero and vanishing first moments. A cell average of this constant-background partial is zero. That average is a different object from \(E_Q\) and from the owned sum norm \(\|F\|_1=\sum_x\|F(x)\|\). Under the sum norm the alternating field is order \(h\) per site.

No positive response-decoupling theorem is obtained. No continuum Einstein equation is identified. No new action channel, Holst term, \(\varphi\), torsion constraint, or selector is introduced. Other microstructure families, site-dependent solder, and a pre-averaged effective action remain outside this terminal.

## 4. Validation

```bash
python3 02_REGISTRY/research/certificates/a4d_diagonal_microstructure_slow_background_response_check.py
```
