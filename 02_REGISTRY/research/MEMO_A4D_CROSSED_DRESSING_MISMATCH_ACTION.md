# A4D crossed dressing and mismatch: what the matter letter sees

**Canonical task:** `EXP-A4D-CROSSED-DRESSING-MISMATCH-MATTER-ACTION`
**Start baseline:** `bd745be4e913e77665ba5c9e5ba08b4c968398d4`
**Research PR:** #137
**Terminal:** `DRESSING-MODULI-MATTER-VISIBILITY-CLASSIFIED`
**Checker:** `02_REGISTRY/research/certificates/a4d_crossed_dressing_mismatch_check.py`

This memo does not select a dressing. It classifies which already-known
moduli change the crossed letter \(F T_\kappa F^{-1}\).

## 0. Verdict

On the owned 16-state carrier, with \(T_b=I+N_b\) and \(N_b=C^\dagger(b)P_0\),

\[
\boxed{
F T_b F^{-1}=F' T_c F'^{-1}
\quad\Longleftrightarrow\quad
T_b=\operatorname{Ad}_{F^{-1}F'}T_c.
}
\tag{0.1}
\]

That is the iff. It splits the known moduli as follows.

| Modulus | After the crossed law |
|---|---|
| Distinct \(\kappa\), same \(F\) | Visible. \(F T_b F^{-1}=F T_c F^{-1}\) iff \(b=c\), because \(F\) is invertible and \(T\) is injective |
| Transverse skew with \([S,N_b]\neq 0\) | Visible. Same \(W\), same flat identity, different crossed letter already at order \(\varepsilon\) |
| Constant-potential spatial factor, site-independent \(b\) | Not visible. It commutes with \(N_b\), so it is isotropy of the crossed letter |
| A skew that commutes with \(N_b\) | Not visible. It is exactly the residual commutant in (0.1) |
| Resolution memory \(\Xi\) that changes the selected \(\kappa\) | Visible, by the first row. \(\Xi\) that does not change \(\kappa\) is invisible to this letter |

The adjoint action of a transverse orthogonal dressing does **not** stay inside
the family \(\{T_c\}\). It is not a relabeling of \(\kappa\).

## 1. Owned algebra used, and nothing else

From `A4DNilpotentAffineMatterLift.lean`:

- \(N_b N_c=0\);
- \(T_b T_c=T_{b+c}\), so \(T_b=T_c\) iff \(b=c\);
- \(\rho(L) T_b \rho(L)^{-1}=T_{Lb}\).

\(N_b\) sends the vacuum to \(\sum_i b_i\lvert\{i\}\rangle\) and kills every
other basis vector. The checker uses that matrix and no other convention.

No identification is made between \(T_b\) and a graded dressing, and none
between \(W_{\rm flux}\) and \(W^{\rm gr}\).

## 2. Same shadow, different crossed letter

Let \(F\) be the orthogonal matrix that rotates the vacuum and the
Role-\(A\) one-particle state by the rational angle \(3/5,4/5\):

\[
F=\begin{pmatrix}3/5&-4/5\\4/5&3/5\end{pmatrix}
\oplus I_{\text{rest}}.
\]

Then \(F^T F=I\), so

\[
W(F)=F^{-T}F^{-1}=I=W(I).
\]

Both dressings are the identity at first order on the exact pure-gauge
chart if this \(F\) is used only as a transverse increment (its generator
is skew, so it does not change \(H\)). The crossed letters differ:

\[
F T_{e_A} F^{-1}\neq T_{e_A}.
\]

The infinitesimal form is the same fact. For

\[
S=\lvert 0\rangle\langle A\rvert-\lvert A\rangle\langle 0\rvert,
\qquad S^T=-S,
\]

the checker computes \([S,N_{e_A}]\neq 0\). Therefore

\[
(I+\varepsilon S)T_b(I+\varepsilon S)^{-1}
=
T_b+\varepsilon[S,N_b]+O(\varepsilon^2)
\]

and the two first derivatives in the dressing direction disagree. Same
\(W\), same \(DW_0\), different matter letter.

## 3. The adjoint leaves the translation family

\(T_c-I=N_c\) has vanishing vacuum row: \(N_c\) never returns a state to
the vacuum. For the \(F\) of §2,

\[
F T_{e_A} F^{-1}-I
\]

has a nonzero vacuum row. Hence it equals \(T_c\) for no \(c\), including
\(c=0\). A transverse dressing produces a matter operator outside the
nilpotent translation family. Quotienting that difference as "the same
\(\kappa\) up to frame" is false: the owned frame law \(\rho(L)\) stays
inside the family, and this \(F\) does not.

## 4. What does descend

Let \(R\) be the forward cycle on an auxiliary \(\mathbb Z/3\), acting on a
spatial factor, and let \(N_b\) act on the Fock factor with \(b\)
site-independent. Then

\[
(R\otimes I)(I\otimes N_b)=(I\otimes N_b)(R\otimes I),
\]

so

\[
(F R) T_b (F R)^{-1}=F T_b F^{-1}
\]

whenever \(R\) commutes with \(T_b\). The constant-potential isotropy of the
pure-gauge dressing is this kind of spatial factor on the scalar block. For
site-independent \(b\) it is invisible to the crossed letter. The checker
records the commutation. It does not extend the claim to a site-dependent
\(b\): that case is not computed here, and the torsor identity in the
dressing memo is spatial.

A skew generator that commutes with \(N_b\) is likewise invisible. The
visibility statement is exactly the failure of that commutation, not a claim
that every skew is visible. The witness of §2 shows the visible set is
nonempty, so transverse skew cannot be quotiented as a whole.

## 5. Resolution memory

PR #130 already shows that distinct selected clusters give distinct
\(T_\kappa\), and that one invertible \(F\) cannot identify them. Section 2's
computation is the same fact at the level of the crossed letter: for any
invertible \(F\),

\[
F T_b F^{-1}=F T_c F^{-1}\iff b=c.
\]

So a resolution memory \(\Xi\) is visible to the crossed action precisely
when the two memories select different \(\kappa\). If they select the same
\(\kappa\), (0.1) says the crossed letters agree for the same \(F\). No
finer invariant of \(\Xi\) is claimed.

## 6. Composition

The finite product of two crossed letters at the same dressing is

\[
(F T_b F^{-1})(F T_c F^{-1})
=
F T_b T_c F^{-1}
=
F T_{b+c} F^{-1}.
\]

Nilpotence is what makes this a homomorphism in \(\kappa\). It is not a
semidirect product with the dressing: the dressing is outer, and §3 shows
the conjugate need not be a translation. The semidirect law that *is* owned
is the frame one, \(\rho(L) T_b \rho(L)^{-1}=T_{Lb}\), and it is a different
action from the transverse orthogonal witness.

Pull order is the Lean order: operators compose on the right of the state.
No other convention is used.

## 7. Hostile controls

| Control | Result |
|---|---|
| Flat, \(b=0\) | \(T_0=I\), and every dressing conjugates it to \(I\). The modulus is invisible when there is no mismatch |
| Pure shift / translation gauge | site-independent \(b\) commutes with the spatial cycle, so the torsor descends; the letter still depends on \(b\) |
| Two \(\kappa\) | \(T_b\neq T_c\) and \(F T_b F^{-1}\neq F T_c F^{-1}\) |
| Equal \(W\), distinct skew | §2 witness, rational \(3/5,4/5\) |
| L=2 / L=3 / Nyquist / corner / harmonic | not inputs of \(T_b\). They are not deleted; they do not appear in this letter, so they cannot be used to cancel the commutator |
| #130 rank jump | inherited: a jump in the selected \(\kappa\) is a jump in \(T_\kappa\), and §5 says the dressing does not hide it |
| Nontrivial holonomy | not an argument of \(N_b\). No claim that holonomy descends |

## 8. Not claimed

No preferred dressing, no Hessian, no stress, no Einstein equation, no
continuum limit, no physical time, no golden refinement. The commutant of
\(N_b\) inside all invertible operators is not computed beyond the two
witnesses: one visible skew, and the spatial factor that commutes.

## 9. Checker

`python3 02_REGISTRY/research/certificates/a4d_crossed_dressing_mismatch_check.py`

## 10. Correction of the fused joint letter

A proposed single product

\[
\ell^{+}=F\,T_{R}\,\rho(L)\,U\,F^{-1}
\]

does not specialize to the owned pure-gauge letter.

The owned letter on the exact chart is \(F U F^{-1}\). There is no
\(\rho(L)\) in it. Take the rigid point \(T_R=I\) and \(F=I\), and let
\(\rho\) swap Role \(A\) with Role \(B\) on the Fock factor. This
\(\rho\) commutes with a spatial cycle \(U\) because the two factors are
different, and \(\rho\neq I\). The fused product collapses to
\(\rho U\), while the owned letter collapses to \(U\). They differ.
The checker records this as `fused_formula_fails_rigid_limit`.

The frame law that is actually owned is the separate identity
\(\rho(L) T_b \rho(L)^{-1}=T_{Lb}\). It changes the translation vector.
It is not a third factor standing between \(T_R\) and \(U\).

The product that does survive the rigid limit is

\[
\boxed{
\ell(F,\kappa)=F\,T_{\kappa}\,U\,F^{-1}.
}
\tag{10.1}
\]

At \(\kappa=0\), \(T_0=I\), so \(\ell(F,0)=F U F^{-1}\). That is the
owned letter, including its right constant-potential isotropy: if \(R\)
commutes with both \(T_0\) and \(U\), the class \([c]\) cancels.

Two readings that this formula does not support:

- \(F=W\). An orthogonal dressing has \(W(F)=I\) and \(F\neq I\). The
  collapsed sector \(c=0\), \(\Xi\) trivial, \(\kappa=0\) still shows
  the pair \((FUF^{-1},\,W)\), not one object called both \(F\) and \(W\).
- \(\rho(L)\) inside the same conjugate. Removed by the witness above.

\(\Xi\) enters (10.1) only by choosing \(\kappa\). It is not given a
new transport law here. Site-dependent \(\kappa\) may fail to commute
with \(U\); (10.1) fixes the order \(T\) then \(U\) and does not claim
the opposite order is equal.

The order in (10.1) is the composition \((F T_\kappa F^{-1})(F U F^{-1})\).
It is not optional when \(\kappa\) varies by site. On a \(\mathbb Z/3\)
cycle, a site-independent \(N_b\) commutes with the cycle, so the two
orders agree. A bump \(b=e_A\) on one site and \(0\) on the others does
not: \(T U\neq U T\). The checker records this as
`sitewise_kappa_order_is_visible`. Reversing the product is a different
letter, not a rewriting of (10.1).
