# A4D equivariant joint-background dressing: flat-orbit obstruction

**Canonical task:** `EXP-A4D-EQUIVARIANT-JOINT-BACKGROUND-DRESSING-GROUPOID`
**Start baseline:** `4527bd8` (`Open equivariant mixed-background research seam`)
**Research PR:** #136
**Terminal:** `EQUIVARIANT-JOINT-BACKGROUND-DRESSING-OBSTRUCTED`
**Checker:** `02_REGISTRY/research/certificates/a4d_equivariant_joint_dressing_check.py`

## 0. Verdict

No dressing of a joint background \((A,e)\) or \((A,e,\Xi)\) can satisfy all
three of the following at once:

1. flat identity, \(\mathfrak F(\mathrm{flat})=I\);
2. raw-solder frame covariance implemented by conjugation;
3. \(DW_0[e]=H(e)\) on every raw coframe direction.

The obstruction is already visible on the frame orbit of the flat solder, and
neither \(A\) nor \(\Xi\) is an argument of it.

Minimal missing datum:

\[
\boxed{
\sigma(\Lambda)
=
\mathfrak F(T_\Lambda\cdot\mathrm{flat}),
\qquad
\sigma(I)=I,
\qquad
D(W\circ\sigma)_I[K]=H(\eta K),
}
\]

a section of the dressing along the owned full-solder frame orbit whose
constitutive derivative matches \(H\). Conjugation of the identity forces
\(\sigma\equiv I\), and that section has derivative \(0\), not \(H(\eta K)\).

## 1. Owned action

The full raw-solder frame action (`rawFullSolderFrameAction`) holds \(\eta\)
fixed:

\[
T_\Lambda(e)=(\eta+e)\Lambda-\eta.
\]

The rational A/B boost of PR #130,

\[
\Lambda=\begin{pmatrix}5/3&4/3&0&0\\4/3&5/3&0&0\\0&0&1&0\\0&0&0&1\end{pmatrix},
\qquad
\Lambda^T\eta\Lambda=\eta,
\]

sends the flat perturbation to

\[
T_\Lambda(0)=\eta\Lambda-\eta
=
\begin{pmatrix}2/3&4/3&0&0\\-4/3&-2/3&0&0\\0&0&0&0\\0&0&0&0\end{pmatrix}
\neq 0.
\]

A nonzero constant coframe has Role period \(L\) times itself, so it is not
in \(\operatorname{im}d_f\). This is the PR #130 fact (51.5). The present
memo does not reprove it; it uses the orbit as the place where dressing
covariance and \(H\) collide.

The infinitesimal generator of that orbit is a boost \(K\) with
\(K^T\eta+\eta K=0\) and direction

\[
v=\eta K
=
\begin{pmatrix}0&1&0&0\\-1&0&0&0\\0&0&0&0\\0&0&0&0\end{pmatrix}.
\]

\(v\) is a nonzero constant, hence not exact on a periodic archive.

The perturbation-only action \(e\mapsto e\Lambda\) fixes \(0\). The no-go does
not apply to that weaker action. The brief asks for the owned full action.

## 2. Conjugation kills the derivative

Assume a representation \(\rho\) of frames on the operator carrier and

\[
\mathfrak F(T_\Lambda(A,e,\Xi))
=
\rho(\Lambda)\,\mathfrak F(A,e,\Xi)\,\rho(\Lambda)^{-1}.
\]

At the flat point \(\mathfrak F=I\), so

\[
\mathfrak F(T_\Lambda\cdot\mathrm{flat})
=
\rho(\Lambda)I\rho(\Lambda)^{-1}
=
I
\]

for every \(\Lambda\). Differentiating in the boost direction gives

\[
G(v)=0,
\qquad
DW_0[v]=-(G(v)+G(v)^T)=0.
\]

## 3. \(H(v)\neq 0\)

On this direction the only nonzero coframe entries are \(e_A{}^B=1\) and
\(e_B{}^A=-1\). The diagonal average in the owned formula (crossed-lift memo
(4.1)) sees only \(e_r{}^r\) and vanishes. The remainder is

\[
K(v)=U_AB_BE_{AB}-U_BB_AE_{BA},
\qquad
H(v)=-K(v)-K(v)^T.
\]

On the rational representation with two \(\mathbb Z/3\) cycles and a 2-level
Role block (dimension 18), this operator is not zero. The checker computes
it. Therefore

\[
DW_0[v]=0\neq H(v).
\]

## 4. Why \((A,\Xi)\) do not repair it

`rawFullSolderFrameAction` takes the coframe and the frame. It does not take
an affine connection or a resolution memory. \(H\) is a function of the
coframe alone. The identity being conjugated is the identity operator, for
any spectator labels \((A,\Xi)\) attached to the flat point.

So the same contradiction holds for every proposed source category in the
brief:

- \((A,e)\in\mathfrak A_{\rm stable}\);
- \((A,e,\Xi)\) with \(\Xi=((\Pi_y)_y,Q_o)\).

Changing how \(A\) or \(\Xi\) transforms under \(\Lambda\) does not change
\(T_\Lambda(0)\) or \(H(v)\). A row pull \(R\) of the kind in
`transportedSolderCenter_covariance` makes a solder *center* covariant. It
is not an argument of \(H\) and it does not change the identity operator.

## 5. What remains constructible, and what does not

On the exact pure-gauge chart the owned torsor law \(F_{\phi+c}=F_\phi R_c\)
still holds, and the horizontal letters and \(W^{\rm gr}\) still descend to
the coframe. That package is not a dressing of arbitrary \((A,e)\), and it
does not see the frame orbit of the flat solder.

Bare representatives off that chart still exist after a retraction, a
potential section and a skew assignment, by PR #134. None of those choices
is conjugation-equivariant under the full solder action, by PR #130 §52 and
by §2–§3 here.

## 6. Routes

| Route | Where it fails |
|---|---|
| Torsor-valued dressing with conjugation covariance | §2 forces \(\sigma=I\), §3 contradicts \(H\) |
| Action groupoid of potential sections | potential shifts preserve \(\operatorname{im}d_f\); the frame orbit leaves it |
| Resolved background \((A,e,\Xi)\) | \(\Xi\) is a spectator of \(T_\Lambda\) and of \(H\) |
| Path-ordered exponential | at flat identity the generator along \(v\) is \(0\), so every ordering stays \(I\) |
| Crossed product with background transport | a row pull repairs centers, not \(DW_0[v]\) |

## 7. Hostile controls

| Control | Result |
|---|---|
| Flat | \(F=I\), and conjugation keeps \(F=I\) on the whole frame orbit |
| Exact translation gauge | stays inside \(\operatorname{im}d_f\); the frame orbit of flat does not |
| L=3 rank / period | constant \(v\) has period \(3v\neq 0\), so it is not exact |
| L=2 | not used as a witness: \(U\neq U^{-1}\) is needed for the operator representation; the finite rational boost itself is \(L\)-independent |
| Nyquist / corner / harmonic | not deleted; the witness direction is a constant off-diagonal shear, which is one of the harmonic/raw modes the controls require to be kept |
| #130 rank jump | not the obstruction here; the obstruction is earlier, at the flat orbit |
| Labelled holonomy | does not enter \(H(v)\) |

## 8. Not claimed

No Hessian, stress, Einstein equation, continuum limit, physical time, or
golden refinement. This memo does not select a dressing and does not compute
the crossed \(T_\kappa\) action; that is a separate task.

## 9. Checker

`python3 02_REGISTRY/research/certificates/a4d_equivariant_joint_dressing_check.py`

Records the rational boost, the period obstruction, the negative control for
the perturbation-only action, and \(H(v)\neq 0\) on the 18-dimensional
representation.
