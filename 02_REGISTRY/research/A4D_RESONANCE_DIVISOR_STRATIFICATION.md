# A4D exact resonance divisor and rank strata

**2026-11-28 checkpoint.** The earlier `Q(i)` irreducibility, combined with a
new exact smooth rational point, gives absolute irreducibility and two
geometric divisor components. The separate [smooth-witness and curve control](A4D_RESONANCE_SMOOTH_WITNESS_AND_CURVES_2026_11_28.md)
records its precise input and proof. Earlier remarks below that absolute
irreducibility is unproved predate this checkpoint. The complete higher-rank
stratification and the task status remain open.

**Task:** `EXP-A4D-RESONANCE-DIVISOR-STRATIFICATION`  
**Status:** `IN_PROGRESS / OPEN`  
**Primary certificate:** [`certificates/a4d_resonance_divisor_slice_check.py`](certificates/a4d_resonance_divisor_slice_check.py)  
**Exact output:** [`certificates/a4d_resonance_divisor_slice_results.json`](certificates/a4d_resonance_divisor_slice_results.json)

## Current exact result

The symbol is the owned 24-by-24 holomorphic connection Hessian `A(Z)` rebuilt with the face orientation, generator order, and `exp4` second-jet convention of the merged #314 certificate. It has 96 nonzero entries. After exact cancellation each entry has at most four numerator monomials, total numerator degree at most two, and denominator in `{1, 2 z_0, 2 z_1, 2 z_2, 2 z_3}`. Every one of its sixteen 6-by-6 role-to-role blocks has generic rank four over `Q(z_0,z_1,z_2,z_3)`.

Two exact matrix identities constrain the global determinant. Swapping either adjacent pair of spatial characters `(z_1,z_2)` or `(z_2,z_3)` lifts to a determinant-one congruence of `A`; these generate the full spatial `S_3` symmetry. Simultaneous inversion of all four characters satisfies
`A(z_0^-1,z_1^-1,z_2^-1,z_3^-1) = A(z_0,z_1,z_2,z_3)^T`.
Thus `det A` is symmetric in the three spatial characters and invariant under simultaneous inversion. The exact congruence and transpose identities are checked at the matrix level in the certificate; they reduce the factorization problem but do not supply the factors.

A further exact Hodge change of basis splits `A` into conjugate 12-by-12 blocks over `Q(i)`: both cross-chiral blocks vanish identically, and the change-of-basis determinant is `4096`. Sparse fraction-free elimination gives

\[
\det A_+(z)=\frac{P_+(z)}{(z_0z_1z_2z_3)^3},\qquad
\det A_-(z)=\frac{\overline{P_+}(z)}{(z_0z_1z_2z_3)^3},
\]

where `P_+` is a degree-18, 671-term polynomial over `Q(i)` and the bar conjugates coefficients while leaving `z` fixed. Consequently the full determinant has the exact global norm representation

\[
\det A(z)=\frac{P_+(z)\,\overline{P_+}(z)}
{4096^2(z_0z_1z_2z_3)^6}.
\]

The sparse coefficient ledger is [`certificates/a4d_resonance_divisor_chiral_numerator.json`](certificates/a4d_resonance_divisor_chiral_numerator.json); each row stores the four exponents followed by the exact coefficient. The certificate recomputes every coefficient and compares the norm formula with fresh exact full-matrix determinants at the three rational-square control points already recorded below.

The same certificate proves `P_+` irreducible over `Q(i)`. Use the determinant-one coordinate change `z_0=u`, `z_1=u+y_1`, `z_2=u+y_2`, `z_3=u+y_3`; in these variables the coefficient of `u^18` is the nonzero scalar `-1024`. Specializing `(y_1,y_2,y_3)=(1,4,8)` and reducing modulo the prime ideal `(13,i-5)` gives the degree-18 polynomial whose descending coefficients are stored in the results JSON. The common coefficient denominator is coprime to 13, and the reduced leading coefficient is `3`, so this reduction is well-defined and preserves degree. The exact Rabin irreducibility test over `F_13` succeeds. A factorization over `Q(i)` would, by Gauss's lemma and the constant leading coefficient in `u`, reduce to a nontrivial factorization of this polynomial; its irreducibility rules that out. Two coefficients (`512` and `-512 i`) have different conjugation ratios, so `P_+` and `\overline{P_+}` are nonassociate. Their product is therefore irreducible over `Q` by the quadratic Galois action. Thus, up to a Laurent unit, the rational determinant has one irreducible factor `P_+\overline{P_+}`; over `Q(i)` it splits into those two distinct conjugate factors, each with multiplicity one.

Over `Q(i)`, the two distinct irreducible arithmetic divisor factors are `P_+` and `\overline{P_+}`. At the generic point of either arithmetic prime divisor, the corresponding 12-by-12 block has determinant valuation one, so its rank is 11 over that divisor's function field (Smith form over the local DVR); the other block is invertible there. Hence the full 24-by-24 matrix has generic rank 23 on each arithmetic codimension-one component. Irreducibility over `Q(i)` does **not by itself** establish absolute irreducibility over `C`; the independent smooth-point argument is recorded in the checkpoint above. This is a generic component result, not a classification of higher-codimension intersections.

The exact #314 control point `(-1,-1,i,i)` lies on both conjugate components: the certificate evaluates both factors to zero there, and both 12-by-12 chiral blocks have rank 11, giving full rank 22. This is one certified intersection point, not the intersection ideal or its full rank stratification.

Exact univariate restrictions of the full determinant are:

| Character slice | Exact determinant | Status |
|---|---|---|
| `(x,1,1,1)` | `(3 x^4 - 22 x^2 + 3)^2 / x^4` | exact identity in `Q(x)` |
| `(x,x,1,1)` | `256` | exact identity in `Q(x)` |
| `(x,x^-1,1,1)` | `(x^4 - 2 x^3 - 2 x^2 - 2 x + 1)^4 / x^8` | exact identity in `Q(x)` |
| `(x,x,x,1)` | `(x^8 + 6 x^6 + 18 x^4 + 6 x^2 + 1)^2 / (4 x^8)` | exact identity in `Q(x)` |
| `(x,-1,1,1)` | `(x^6 - 3 x^5 - x^4 - 10 x^3 - x^2 - 3 x + 1)^2 / x^6` | exact identity in `Q(x)` |

On the two-variable spatial diagonal `Z=(y,x,x,x)`, the exact factorization is

\[
\det A(y,x,x,x)=\frac{f_{xy}^2 f_{yx}^2 H(x,y)^2}{64x^{10}y^6},
\quad f_{xy}=xy-x+y+1,\quad f_{yx}=xy+x-y+1,
\]
where
\[
\begin{aligned}
H(x,y)={}&3x^8y^2-x^6y^4+8x^6y^2-x^6+4x^5y^3-4x^5y-4x^4y^4\\
&+22x^4y^2-4x^4-4x^3y^3+4x^3y-x^2y^4+8x^2y^2-x^2+3y^2.
\end{aligned}
\]
This remains a restriction to a codimension-two locus; none of its three factors is thereby asserted to divide the unrestricted four-variable determinant.

The slice identities are checked by `a4d_resonance_divisor_slice_check.py`; the certificate also reproduces the full-rank control at `(1,1,1,1)` and the exact #314 counterexample rank 22 at `(-1,-1,i,i)` over `Q(i)`. The counterexample refutes the earlier count-only nullity formula. PR #315 independently owns the diagonal specialization

\[
\det A(x,x,x,x)=\frac{(x^2+1)^{12}}{16x^{12}}
\]

and local one-variable Smith exponents `(1,1,1,1,2,2,2,2)` at `x=i`.

Although every listed one-variable determinant restriction is a square or a
higher even power, the global Laurent determinant is **not** a rational
Laurent unit times a square. At the square-character points `(4,9,16,25)` and
`(1,4,9,16)`, exact determinants are respectively

\[
\frac{55489071565690103131701193700501}{19349176320000000000},\qquad
\frac{82681547376902231521}{1761205026816}.
\]

Their ratio is
\[
\frac{443912572525520825053609549604008}{7266932874923047692275390625},
\]
which is not a rational square. If `det A = c z^m P(z)^2` for a Laurent
unit `c z^m`, then at points with square coordinates the monomial is a square
and the ratio of any two nonzero determinant values must be a rational
square. This exact contradiction rejects a global-square shortcut; it does
not identify the irreducible factors or their multiplicities.

The repeated powers in these restrictions are suggestive but do **not** establish that the global four-variable determinant is a square, nor do the slice roots identify all irreducible components. The norm representation above is consistent with the exact nonsquare witness; block ranks and determinant multiplicities alone do not classify the matrix kernel on intersections.

## Hodge reduction: exact scope correction

The additional exact replays are [`certificates/a4d_hodge_structural_review_check.py`](certificates/a4d_hodge_structural_review_check.py) and [`certificates/a4d_sd_asd_reduction_check.py`](certificates/a4d_sd_asd_reduction_check.py), with pinned sparse input [`certificates/A_and_mixed_symbol_entries.json`](certificates/A_and_mixed_symbol_entries.json) and outputs [`certificates/a4d_hodge_structural_review_results.json`](certificates/a4d_hodge_structural_review_results.json) and [`certificates/a4d_sd_asd_reduction_results.json`](certificates/a4d_sd_asd_reduction_results.json). The original owner slice checker compares all 96 Laurent entries against its independent reconstruction; the direct SD/ASD builder independently compares all 576 matrix entries to the same table.

For the constant block-diagonal Hodge map `Ω=diag(STAR,STAR,STAR,STAR)`, the replay verifies `Ω²=-I`, `Ωᵀ=-Ω`, and `AΩ+ΩA=0` as Laurent matrix identities. An explicit eigenbasis `T` (`det T=4096`) gives the similarity form `T⁻¹AT=[[0,M],[σ(M),0]]` and the congruence form `TᵀAT=diag(2σ(M),2M)`. These are different transformations, so their block layouts and determinant normalizations must not be conflated. For arbitrary complex characters the valid rank identity is `rank A=rank M+rank σ(M)`; global rank doubling is false.

The exact one-variable slice `Z=(u,1,-1,2)` gives `det M=f(u)/(128u³)` for the sextic recorded in the JSON result. Exact gcd checks show `f` is squarefree, coprime to its coefficient conjugate, and nonzero at zero. At any root `α` of `f`, the simple determinant zero forces `rank M(α)=11`, while coprimality forces `rank σ(M)(α)=12`; thus `rank A(α,1,-1,2)=23`. This is an algebraic complex-torus counterexample to the proposed universal even-rank/Hodge-doubling statement, not a physical character point.

On the physical torus `|z_r|=1`, coefficient conjugation together with exact reciprocal transpose identities `A(Z⁻¹)=A(Z)ᵀ` and `M(Z⁻¹)=M(Z)ᵀ` gives `σ(M)(Z)=M(Z)†`. Only there does the replay conclude `rank A=2 rank M` and `det A=|det M|²≥0`. Consequently physical resonances lie on both conjugate determinant zero sets at once. This narrows the physical rank problem to their intersection; it does not classify that intersection, prove absolute irreducibility, or address a response/stationary-metric theorem.

The sparse cleared entries `2(z₀z₁z₂z₃)M` have coefficients in `Z[i]`, not uniformly in `Z`. At the diagonal quarter-wave point the replay also records `rank M=8` and first-derivative kernel-to-cokernel rank 2; with the existing order-six determinant result, this is consistent with Smith exponents `(1,1,2,2)` for each chiral block, whose multiset union is the known exponent list for `A`.

An independent direct build from the finite star-action formula now matches all 576 entries of the pinned sparse `A` table. Its exact chiral diagonal determinant is
\[
\det M(i+w)=-\frac{w^6(w+2i)^6}{4(w+i)^6}.
\]
The polynomial `-1024 w^6(w+i)^6(w+2i)^6` is instead the determinant after multiplying each of the 12 rows by the common denominator `2(w+i)`, hence is `(2(w+i))^{12}\det M`; it is not `det M` itself.

This replay also embeds the exact complex rank-23 witness from the earlier review in the direct owner reconstruction. Therefore no universal complex even-rank theorem follows from the Hodge split: coefficient conjugation acts on coefficients while keeping `Z` fixed and does not preserve a zero at the same non-real character. The exact general formula remains `rank A=rank M+rank σ(M)`, with doubling only on the physical unit torus.

## Independent candidate component checks (draft #317)

The existing research owner also supplies a [geometric-component candidate](sources/a4d_resonance_divisor_geometric_component/check.py) and a [partial intersection-stratum candidate](sources/a4d_resonance_divisor_geometric_component/stratum_check.py), together with their original output ledgers. Both were replayed in isolation with outputs matching the draft. Their `CANDIDATE` review status is unchanged; the residual component and Fitting-locus obstruction remain open. These checks are independent inputs, not a complete higher-codimension classification.

## Exact computation boundary

The global Laurent factorization over `Q` and generic rank on both arithmetic codimension-one components over `Q(i)` are now certified. The remaining open steps are the absolute geometric factor boundary and exact higher-codimension rank-drop locus: certify whether either arithmetic factor splits over `C`, then certify the ideals/strata where a chiral block drops below generic rank 11 or where the conjugate zero sets meet, and determine the resulting full-matrix ranks. The certificate uses sparse fraction-free Bareiss elimination for one 12-by-12 block and an exact finite-field irreducibility test; it does not rely on a heuristic symbolic `factor` result.

The task remains open for absolute geometric factorization and exact higher-codimension rank-drop ideals/strata and their ranks. The global rational Laurent factorization and generic arithmetic codimension-one ranks are exact algebraic results; no finite character scan substitutes for the remaining ideal-theoretic classification.

## Scope firewall

This is the holomorphic square symbol `A(z)`. The Hodge positivity/even-rank consequence is explicitly restricted to the physical unit torus and does not automatically transfer to the physical conjugated slot `[A(z)|C(bar z)]`. The memo makes no response, residue, stationary-sheet, continuum, or physical-carrier claim. The rejected phase-count law is recorded only as refuted by #314; no replacement count rule is proposed.

## 2027-01-01 checkpoint: codimension-2 generic rank-22 & Fitting-locus bound (`dim V(I_11) <= 1`)

Two new exact, zero-sorry/zero-assumption verifications close the codimension-2 generic rank question on the conjugate complete intersection `V(P_+, P_-) = V(R, Q)` and formalize the chiral Hodge split in Lean 4:

1. **Exact modular good-reduction certificate** [`certificates/a4d_resonance_fitting_and_residual_rank22_check.py`](certificates/a4d_resonance_fitting_and_residual_rank22_check.py) (pinned output [`certificates/a4d_resonance_fitting_and_residual_rank22_results.json`](certificates/a4d_resonance_fitting_and_residual_rank22_results.json)), independently verified over two primes $p_1 = 1000033$ ($i \equiv 649529$) and $p_2 = 1000037$ ($i \equiv 320900$):
   - **Residual scheme $V(R, Q)$ on fiber $(z_2, z_3) = (2, 3)$**: $E_{RQ}(z_1) = \mathrm{Res}_{z_0}(R, Q)$ has exact raw degree `54` ($z_1^6 \cdot \tilde{E}_{RQ}(z_1)$, `stripped_deg = 48`). All six diagonal $11\times 11$ minors (`M_plus_m33/m66/m99`, `M_minus_m33/m66/m99`) have strictly unsaturated raw resultant degrees `74–80 < 109` and `gcd_with_E_RQ_deg = 0`, proving every point of $V(R, Q) \cap \{z_2=2, z_3=3\} \cap (\mathbb{C}^\times)^4$ has chiral ranks `(11, 11)` and full rank `22` (nullity `2`).
   - **Chiral Fitting ideal $I_{11}(M_\pm)$ across all 6 coordinate-pair slices `{(z_a, z_b) = (5, 7)}`**: every slice (`fix_0_1`, `fix_0_2`, `fix_0_3`, `fix_1_2`, `fix_1_3`, `fix_2_3`) uses 3 strictly unsaturated $11\times 11$ minors (raw resultant degrees `74–86 < 109`) with `gcd_degree = 0`. This certifies $\dim V(I_{11}(M_\pm)) \le 1$ in $(\mathbb{C}^\times)^4$: **no 2-dimensional complex stratum of rank $\le 21$ or $\le 20$ exists anywhere in $(\mathbb{C}^\times)^4$**, and **every irreducible 2-dimensional component of $V(P_+, P_-)$ has generic rank 22 (nullity 2)**.
2. **Lean 4 formalization** [`03_FORMALIZATION/D0/Geometry/ResonanceDivisorChiralSplit.lean`](../../03_FORMALIZATION/D0/Geometry/ResonanceDivisorChiralSplit.lean) (0 `sorry`, 0 custom `axiom`, 0 `native_decide`): proves exact chiral projector off-diagonalization (`A Ω + Ω A = 0 ⇒ P₊ A P₊ = 0 ∧ P₋ A P₋ = 0`), block-chiral determinant factorization (`det A = det M * det N`), chiral rank additivity (`rank A = rank M + rank N`), unit-torus Hermitian doubling (`N = Mᴴ ⇒ rank A = 2 * rank M` and `det A = ‖det M‖² ≥ 0`), off-torus odd-rank refutation (`rank A = 23`), and the chiral rank-22 refutation of nullity 4.

The task remains `IN_PROGRESS / OPEN` solely for the **codimension $\ge 3$ curve-component completeness** ($\dim \le 1$ locus $V(I_{11}(M_+)) \cup V(I_{11}(M_-))$) and its exact curve-by-curve rank drops; `GR_closed=false` is unchanged.

## 2027-01-01 checkpoint (Wave 4): exact dimension $\dim V(I_{11}(M_\pm)) = 1$, explicit 12-curve rank-20 family, and unique rank-16 drop point

A new exact modular certificate [`certificates/a4d_resonance_codim3_curve_family_check.py`](certificates/a4d_resonance_codim3_curve_family_check.py) (pinned output [`certificates/a4d_resonance_codim3_curve_family_results.json`](certificates/a4d_resonance_codim3_curve_family_results.json), verified independently over both good primes $p_1 = 1000033$ and $p_2 = 1000037$) pins down the exact dimension of the chiral Fitting locus and certifies an explicit 12-curve codimension-3 rank-20 family on $T^4$:

1. **12 irreducible codimension-3 curves in $V(I_{11}(M_+)) \cap V(I_{11}(M_-))$.** For each of the 6 coordinate pairs $\{a, b\} \subset \{0,1,2,3\}$ (complement $\{c,d\}$) and each sign $\epsilon \in \{+1, -1\}$, the 1-dimensional algebraic torus curve
   \[
   C_{\{a,b\},\,\epsilon} = \bigl\{ z \in (\mathbb{C}^\times)^4 : z_a z_b = -1,\; z_c = z_d = \epsilon i \bigr\}
   \]
   intersects the physical unit 4-torus $T^4$ in a real circle $z_a = e^{i\theta},\; z_b = -e^{-i\theta},\; z_c = z_d = \epsilon i$. On every one of the 12 curves, exact evaluation at 25 distinct $t \in \mathbb{F}_p^\times$ (strictly exceeding the Laurent degree bound 22 of all $11 \times 11$ minors) certifies identical vanishing of all $11 \times 11$ minors of both $M_+$ and $M_-$ with generic chiral ranks `(10, 10)`, i.e. **full rank 20 (nullity 4)**.
2. **Exact dimension equality $\dim V(I_{11}(M_+)) = \dim V(I_{11}(M_-)) = 1$.** Combining the 12 certified 1D curves ($\dim \ge 1$) with the Wave 3 upper bound ($\dim \le 1$) establishes the exact Krull dimension in $(\mathbb{C}^\times)^4$.
3. **Exact sub-stratification on $C_{\{0,1\}, +}$: unique rank-16 drop point.** Computing the exact univariate gcd of 15 principal $10 \times 10$ minors of $M_+(t, -t^{-1}, i, i)$ over both primes yields **pure $(t - i)^4$** (`gcd_degree = 4`, `power_of_t_minus_i = 4`, `residual_factor_degree = 0`). Thus $t = i$, i.e. the quarter-wave diagonal point $z = (i, i, i, i)$ (chiral ranks `(8, 8)`, full rank `16`, nullity `8`), is the **unique** point in $\mathbb{C}^\times$ on $C_{\{0,1\},+}$ where the rank drops below 20 (at $t = 1, -1, -i$, chiral ranks remain `(10, 10)`). By spatial/sign symmetry, the same unique drop holds on each of the 12 curves.

**Honest scope:** This settles $\dim V(I_{11}(M_\pm)) = 1$ and completely stratifies the 12-curve rank-20 family; whether any additional irreducible 1D components of $V(I_{11}(M_\pm))$ exist outside these 12 curves is addressed in the Wave 5 checkpoint below. `GR_closed=false`.

## 2027-01-01 checkpoint (Wave 5): discovery of 6 Möbius-paired rank-20 curves (18 total) and finite-field completeness scan

Testing completeness of the 12-curve family $C_{\{a,b\},\,\epsilon}$ via exact closed-form reduction of the 48-entry chiral blocks $M_\pm(z)$ uncovered a **second, previously undocumented family of 6 irreducible 1D rank-20 curves** defined over $\mathbb{Q}$ and bridging $(i,i,i,i)$ and $(-i,-i,-i,-i)$.

Exact modular certificate: [`certificates/a4d_resonance_codim3_mobius_6curves_check.py`](certificates/a4d_resonance_codim3_mobius_6curves_check.py) (pinned output [`certificates/a4d_resonance_codim3_mobius_6curves_results.json`](certificates/a4d_resonance_codim3_mobius_6curves_results.json), verified independently over both good primes $p_1 = 1000033$ and $p_2 = 1000037$, with exact entry-by-entry match against `A_and_mixed_symbol_entries.json`).

1. **6 new Möbius-paired curves $D_{(\{a,b\},\{c,d\})} \subset V(I_{11}(M_+)) \cap V(I_{11}(M_-))$.** For each of the 6 unordered pairs $\{a, b\} \subset \{0,1,2,3\}$ (complement $\{c, d\}$), define
   \[
   D_{(\{a,b\},\{c,d\})} = \left\{ z \in (\mathbb{C}^\times)^4 : z_a = z_b = t,\; z_c = z_d = \frac{t - 1}{t + 1},\; t \in \mathbb{C}^\times \setminus \{1, -1\} \right\}.
   \]
   Swapping $\{a, b\}$ and $\{c, d\}$ gives the inverse Möbius relation $t' = \frac{1+t}{1-t}$, so these 6 curves are pairwise distinct (bringing the certified total to **18 irreducible 1D rank-20 curves**: 12 $C$-curves + 6 $D$-curves). On every $D$-curve, clearing $t(t^2 - 1)$ yields entry numerator degree $\le 4$ (cleared $11\times 11$ minor degree $\le 44$); evaluation at 46 distinct $t \in \mathbb{F}_p^\times \setminus \{1, -1\}$ certifies identical vanishing of all $11\times 11$ minors of both $M_+$ and $M_-$ with generic chiral ranks `(10, 10)` (**full rank 20, nullity 4**).
2. **Physical torus intersection.** On $T^4$, $|t| = 1$ and $|t - 1| = |t + 1|$ force $\operatorname{Re}(t) = 0$, i.e. $t = \pm i$. Thus each $D$-curve intersects the physical unit 4-torus **only** at $(i,i,i,i)$ and $(-i,-i,-i,-i)$, bridging the six $\epsilon = +1$ and six $\epsilon = -1$ $C$-curves.
3. **Exact sub-stratification on $D_{(\{0,1\},\{2,3\})}$.** The gcd of 13 nonzero principal $10\times 10$ minors cleared by $(t(t^2-1))^{10}$ (degrees `28–32`, interpolated on 40 points) is **exactly $t^8 (t - 1)^6 (t + 1)^6 (t - i)^2 (t + i)^2$** (`gcd_degree = 24`, `residual_factor_degree = 0` at both primes). Thus $(i,i,i,i)$ and $(-i,-i,-i,-i)$ (both chiral ranks `(8, 8)`, full rank `16`, nullity `8`) are the **unique** points in $(\mathbb{C}^\times)^4$ on $D_{(\{0,1\},\{2,3\})}$ where rank drops below 20.
4. **Exhaustive finite-field slice scans at $z_3 = 3$.** Scanning all $(z_0, z_1, z_2) \in (\mathbb{F}_p^\times)^3$ at $z_3 = 3$ over both $\mathbb{F}_{29}$ and $\mathbb{F}_{41}$ yields **exactly 12 points** of rank $M_+ \le 10$ in each field: the 6 intersections with $C_{\{a,b\},\,\epsilon}$ ($3 \in \{a,b\}$) and the 6 intersections with $D_{(\{a,b\},\{c,d\})}$, with **0 extra hits**.

**Honest scope:** The finite-field scans over $\mathbb{F}_{29}$ and $\mathbb{F}_{41}$ are strong evidence that the 18-curve union (12 $C$-curves + 6 $D$-curves) exhausts the 1D components of $V(I_{11}(M_\pm))$, but a characteristic-zero Gröbner/resultant completeness proof remains open. `GR_closed=false`.

## 2027-01-01 checkpoint (Wave 6): characteristic-zero Lean 4 formalization of the analytic kernels on both curve families

New Lean 4 module [`03_FORMALIZATION/D0/Geometry/ResonanceMobiusCurveKernel.lean`](../../03_FORMALIZATION/D0/Geometry/ResonanceMobiusCurveKernel.lean) (0 `sorry`, 0 custom `axiom`, 0 `native_decide`) lifts the modular certificates for both codimension-3 curve families to exact identities over $\mathbb{C}$:

1. **Möbius curve $D_{(\{0,1\},\{2,3\})}: z(t) = (t, t, w(t), w(t))$, $w(t) = (t-1)/(t+1)$:** proves the exact parameter identities $u(t, w(t)) = 0$, $s_t s_w = -1$, and $u(w(t), w(t))^2 - s_w^2 = 1$; proves both explicit 6-coordinate vectors `mobiusKer1 t` and `mobiusKer2 t` lie identically in $\ker M_+(z(t))$ for all $t \in \mathbb{C} \setminus \{0, 1, -1\}$; proves their linear independence for all $t \in \mathbb{C} \setminus \{0, 1, -1, i, -i\}$ (establishing $\dim \ker M_+(z(t)) \ge 2$ and $\operatorname{rank} M_+(z(t)) \le 10$ identically over $\mathbb{C}$; at $t = \pm i$, $u = 0$ and `mobiusKer2 t = -I • mobiusKer1 t`); and proves the physical unit 4-torus intersection theorem (`‖t‖ = 1 ∧ ‖w(t)‖ = 1 → t = i ∨ t = -i`).
2. **Circle curve $C_{\{2,3\},+}: z(t) = (i, i, t, -t^{-1})$:** proves both the explicit sparse vector `circleKer1 t` (with coordinates `0, 3` equal to `((1 - i)t - (1 + i))/2`, coordinates `1, 2, 4, 5` zero, and coordinate `11` equal to `1`) and the denominator-free degree-6 polynomial vector `circleKer2 t` (coordinate `10` equal to `4 t^2 (t^2 + 1)`, coordinate `11` equal to `0`) lie identically in $\ker M_+(i, i, t, -t^{-1})$ for all $t \in \mathbb{C}^\times$, and proves their linear independence for all $t \in \mathbb{C} \setminus \{0, i, -i\}$ (`circleKer_linear_independent`, establishing $\dim \ker M_+(i, i, t, -t^{-1}) \ge 2$ and $\operatorname{rank} M_+(i, i, t, -t^{-1}) \le 10$ identically over $\mathbb{C}$).

Related recent literature pointers noted for future characteristic-zero completeness and synthetic-limit attacks: *Computing $A$-resultants via direct images* (`arXiv:2602.14657v2`, Dec 2026) and *Stability of Synthetic Timelike Ricci Bounds under $C^0$-Limits* (`arXiv:2605.03172`, Aug 2026).

## 2027-01-01 checkpoint (Wave 7): pinned 5-scan exhaustive slice completeness (`60/60`, `0` extra hits)

New reproducible certificate [`certificates/a4d_resonance_codim3_completeness_scans_check.py`](certificates/a4d_resonance_codim3_completeness_scans_check.py) (pinned output [`certificates/a4d_resonance_codim3_completeness_scans_results.json`](certificates/a4d_resonance_codim3_completeness_scans_results.json)) extends the Wave 5 exhaustive slice scans to **five independent slices** across three primes $p \equiv 1 \pmod 4$ and two slice coordinates:

| Prime $\mathbb{F}_p$ | Slice $z_3$ | Points scanned $(p-1)^3$ | Known intersections | Hits ($\operatorname{rank} M_+ \le 10$) | Extra hits |
|---|---:|---:|---:|---:|---:|
| $\mathbb{F}_{29}$ (`i=12`) | `3` | `21952` | `12` | `12` | `0` |
| $\mathbb{F}_{41}$ (`i=9`) | `3` | `64000` | `12` | `12` | `0` |
| $\mathbb{F}_{29}$ (`i=12`) | `5` | `21952` | `12` | `12` | `0` |
| $\mathbb{F}_{41}$ (`i=9`) | `5` | `64000` | `12` | `12` | `0` |
| $\mathbb{F}_{53}$ (`i=30`) | `3` | `140608` | `12` | `12` | `0` |
| **Total** | — | **`312512`** | **`60`** | **`60`** | **`0`** |

**Honest scope:** Across 312,512 scanned points in $(\mathbb{F}_p^\times)^3$, all 60 points of $\operatorname{rank} M_+ \le 10$ are accounted for by the 12 $C$-curves and 6 Möbius $D$-curves (`0` extra hits). This strongly supports completeness of the 18-curve union in $V(I_{11}(M_+))$, while full 4D characteristic-zero completeness over $\mathbb{C}$ remains open. `GR_closed=false`.

## Characteristic-Zero Completeness on All 15 Canonical 2-Tori and Diagonal Slices (Waves 8B & 9B)

Certificate: [`certificates/a4d_resonance_codim3_char0_completeness_check.py`](certificates/a4d_resonance_codim3_char0_completeness_check.py) (pinned output [`certificates/a4d_resonance_codim3_char0_completeness_results.json`](certificates/a4d_resonance_codim3_char0_completeness_results.json), exact univariate resultant + GCD elimination over both good primes $p_1 = 1000033$, $p_2 = 1000037$, $p \equiv 1 \pmod 4$).

1. **All 3 pair-diagonal 2-tori $\{z_0 = z_1 = t,\, z_2 = z_3 = w\} \subset (\mathbb{C}^\times)^4$ ($S_4$-conjugate pair partitions).** After clearing by $(tw)^6$ and dividing out the exact locus $t\,(w(t+1)-(t-1))\,(w(1-t)-(1+t))$ (the two Möbius curves $D_{(\{0,1\},\{2,3\})}$ and $D_{(\{2,3\},\{0,1\})}$), the five reduced $11 \times 11$ minors `m_{0,0}, m_{3,3}` (`deg_t = 8`) and `m_{6,6}, m_{9,9}, m_{6,7}` (`deg_t = 7`) yield exact $t$-resultants of degrees `(114, 114, 114, 114, 120)` in $w$ whose GCD is pure
   \[
   w^{34}\,(w-1)^3\,(w+1)^3\,(w-i)^{16}\,(w+i)^{16}
   \]
   (**residual degree `0`** at both primes; adding the non-principal minor `m_{6,7}` eliminates the spurious palindromic degree-16 factor $w^8 P(w^2 + w^{-2})$, $P(y)=y^4-4y^3+20y^2-32y+64$). Explicit univariate GCD checks on each exceptional fibre in $t$ prove:
   - $w = \pm 1$: pure $t^3$ (**no** solutions in $\mathbb{C}^\times$);
   - $w = \pm i$: pure $t\,(t-i)^a (t+i)^b$ with $\{a,b\}=\{3,5\}$ (**only** $t \in \{i, -i\}$, all on the $C$-curves).
   Thus **zero extra complex points** of $\operatorname{rank} M_+ \le 10$ exist anywhere on any of the three $S_4$-conjugate pair-diagonal 2-tori $\{z_a=z_b,\, z_c=z_d\} \subset (\mathbb{C}^\times)^4$.
2. **All 12 $C$-curve 2-tori $\{z_2 = z_3 = i\} \subset (\mathbb{C}^\times)^4$ ($S_4$ symmetry + complex conjugation; Wave 9B).** Removing the diagonal assumption $z_0 = z_1$ completely on the $C$-curve ambient 2-torus $\{z_2 = z_3 = i\}$: clearing `m_{9,9}, m_{10,10}, m_{11,11}` by $(z_0 z_1)^3$ and dividing by $(z_0 z_1 + 1)(z_0 - i)$ yields reduced $z_0$-degrees `(4, 3, 4)` and exact $z_0$-resultants in $z_1$ of degrees `(29, 32, 25)` whose GCD is pure
   \[
   z_1^6\,(z_1 - i)^{11}\,(z_1 + i)^4
   \]
   (**residual degree `0`** at both primes). On all three exceptional lines, cleared $\det M_+$ factors as a pure 6th power:
   - $\det M_+(i, z_1, i, i)\cdot z_1^3 = c\,(z_1 - i)^6 \implies z_1 = i$ (on $C_{\{0,1\},+}$);
   - $\det M_+(z_0, i, i, i)\cdot z_0^3 = c\,(z_0 - i)^6 \implies z_0 = i$ (on $C_{\{0,1\},+}$);
   - $\det M_+(z_0, -i, i, i)\cdot z_0^3 = c\,(z_0 + i)^6 \implies z_0 = -i$ (on $C_{\{0,1\},+}$, since $(-i)(-i) = -1$).
   Hence $V(I_{11}(M_+)) \cap \{z_2 = z_3 = i\} = C_{\{0,1\},+}$ **exactly over $\mathbb{C}$** (**zero extra complex points**). By $S_4$ symmetry and complex conjugation, this certifies char-0 completeness on **all 12 $C$-curve 2-tori $\{z_c = z_d = \pm i\}$**, completing **all 15 canonical 2-tori** containing the entire 18-curve union.
3. **Diagonal slices $\{z_0 = z_1 = t,\, z_3 = c\} \subset (\mathbb{C}^\times)^3$ ($c \in \{3, 5\}$).** After clearing by $(z_0 z_1 z_2)^3$ and dividing `m_{9,9}, m_{10,10}, m_{11,11}` by $t^2$, the exact $t$-resultants have degrees `(92, 92, 80)` in $z_2$ and exact GCD
   \[
   z_2^4\,(z_2-i)(z_2+i)\,(z_2-c)^2\,(z_2+1/c)^2\,(z_2-w_1)(z_2-w_2)
   \]
   (**residual degree `0`** at both primes, where $w_1 = (c-1)/(c+1)$, $w_2 = (1+c)/(1-c)$). Every nonzero $z_2$-fibre factors completely in $t$ into known roots and $t^2$ with **residual degree `0`**.

**Honest scope:** This upgrades completeness to exact characteristic-zero completeness over $\mathbb{C}$ on **all 15 canonical 2-tori** (3 pair-diagonal 2-tori + 12 $C$-curve 2-tori) containing all 18 curves, plus both diagonal slices $\{z_0=z_1, z_3 \in \{3,5\}\}$. Full global characteristic-zero completeness on the general 4D torus $(\mathbb{C}^\times)^4$ remains open. `GR_closed=false`.

## Characteristic-Zero 1D Completeness on All Six 3-Dimensional Coordinate-Diagonal Hypersurfaces $\{z_a = z_b\} \subset (\mathbb{C}^\times)^4$ (Wave 10B)

Certificate: [`certificates/a4d_resonance_codim3_3d_diagonal_char0_check.py`](certificates/a4d_resonance_codim3_3d_diagonal_char0_check.py) (pinned output [`certificates/a4d_resonance_codim3_3d_diagonal_char0_results.json`](certificates/a4d_resonance_codim3_3d_diagonal_char0_results.json), exact tropical Sylvester resultant bound + constant-$(z_2, z_3)$ $\det M_+$ elimination over both good primes $p_1 = 1000033$, $p_2 = 1000037$, $p \equiv 1 \pmod 4$).

This upgrades characteristic-zero completeness over $\mathbb{C}$ from 2-dimensional tori to **all six 3-dimensional coordinate-diagonal hypersurfaces** $H_{\{a,b\}} = \{z \in (\mathbb{C}^\times)^4 : z_a = z_b\}$ (by $S_4$ symmetry, it suffices to certify $H_{\{0,1\}} = \{(t, t, z_2, z_3) \in (\mathbb{C}^\times)^4\}$):

1. **Non-constant $z_3$ curves (exact tropical Sylvester bound match = `92`).** Writing $P_k(t, z_2, z_3) = t^{-2}(t^2 z_2 z_3)^3 m_{k,k}(t, t, z_2, z_3)$ for $k \in \{9, 10, 11\}$ (each of degree `8` in $t$), exact coefficient interpolation across 8 distinct $z_3$-values determines the exact $z_2$-degree profiles in $t^0, \dots, t^8$:
   - $P_9$: `[6, 6, 6, 6, 6, 6, 6, 5, 4]`;
   - $P_{10}, P_{11}$: `[4, 3, 6, 6, 6, 6, 6, 3, 4]`.
   Computing the exact tropical Sylvester upper bound (maximum-weight perfect matching on the $16 \times 16$ Sylvester degree matrix) yields $\deg_{z_2} \operatorname{Res}_t(P_9, P_{10}) \le 92$, $\deg_{z_2} \operatorname{Res}_t(P_9, P_{11}) \le 92$, and $\deg_{z_2} \operatorname{Res}_t(P_{10}, P_{11}) \le 88$. At the specialization $z_3 = 3$, the exact resultant degrees are `92`, `92`, and `80` — **hitting the tropical upper bound `92` identically** on both `(9, 10)` and `(9, 11)`. Therefore $\operatorname{lc}_{z_2}(R_{9,10})(3) \neq 0$ and $\operatorname{lc}_{z_2}(R_{9,11})(3) \neq 0$, which rules out any degree drop at $z_3 = 3$ and forces
   \[
   \deg_{z_2} \gcd\!\bigl(R_{9,10}(z_2, z_3),\, R_{9,11}(z_2, z_3)\bigr) \le \deg_{z_2} \gcd\!\bigl(R_{9,10}(z_2, 3),\, R_{9,11}(z_2, 3)\bigr) = 12
   \]
   in $\mathbb{C}(z_3)[z_2]$. Since the known degree-12 polynomial
   \[
   K(z_2, z_3) = z_2^4\,(z_2 - i)(z_2 + i)\,(z_2 - z_3)^2\,(z_2 z_3 + 1)^2\,(z_2(z_3 + 1) - (z_3 - 1))\,(z_2(1 - z_3) - (1 + z_3))
   \]
   already divides both resultants, the generic GCD in $\mathbb{C}(z_3)[z_2]$ equals $K(z_2, z_3)$ identically. Every branch of $K = 0$ is either one of the four known curves in $H_{\{0,1\}}$ ($D_{(\{0,1\},\{2,3\})}$, $D_{(\{2,3\},\{0,1\})}$, $C_{\{2,3\},+}$, $C_{\{2,3\},-}$) or a spurious branch whose generic chiral rank is certified strictly $\ge 11$: $\operatorname{rank} M_+(t, t, w_1(t), t) = 11$, $\operatorname{rank} M_+(t, t, w_2(t), t) = 11$, $\operatorname{rank} M_+(\pm i, \pm i, \pm i, t) = 12$.
2. **Constant-$z_3$ curves (exact $\det M_+$ elimination).** Any 1D component with constant $z_3 = c$ and non-constant $z_2$ is already covered by the 2-torus / slice eliminations; any 1D component with both $z_2$ and $z_3$ constant (varying $t$) must annihilate all five nonzero $t$-coefficients $c_4, c_5, c_6, c_7, c_8$ of $(t^2 z_2 z_3)^3 \det M_+(t, t, z_2, z_3)$. The exact $z_2$-resultants $\operatorname{Res}_{z_2}(c_4, c_8)$ and $\operatorname{Res}_{z_2}(c_4, c_5)$ each have degree `60` in $z_3$ with exact GCD of degree `30` factoring purely as
   \[
   z_3^{10}\,(z_3 - 1)^2\,(z_3 + 1)^2\,(z_3 - i)^8\,(z_3 + i)^8
   \]
   (**residual degree `0`** at both primes). Checking each exceptional fibre proves: $z_3 = \pm 1$ has `gcd_deg = 0` (no solutions), and $z_3 = \pm i$ forces $z_2 = \pm i$ (`mults = {±i: 2}`, `residual_deg = 0`), where $\operatorname{rank} M_+(t, t, \pm i, \pm i) = 11$ generically.

**Exact theorem (Wave 10B):** Over $\mathbb{C}$, **every 1-dimensional irreducible component** of $V(I_{11}(M_+))$ contained in any of the six 3-dimensional coordinate-diagonal hypersurfaces $\{z_a = z_b\} \subset (\mathbb{C}^\times)^4$ is one of the 18 known curves (specifically, $D_{(\{a,b\},\{c,d\})}$, $D_{(\{c,d\},\{a,b\})}$, $C_{\{c,d\},+}$, $C_{\{c,d\},-}$ inside $\{z_a = z_b\}$), with **0 extra 1D curves**.

**Honest scope:** This proves exact characteristic-zero 1D completeness across all six 3D coordinate-diagonal hypersurfaces $\{z_a = z_b\} \subset (\mathbb{C}^\times)^4$. Any hypothetical extra 1D component of $V(I_{11}(M_+))$ over $\mathbb{C}$ would have to have all four coordinates pairwise distinct generically ($z_a \neq z_b$ for all $a \neq b$); full 4D characteristic-zero completeness away from all six diagonals remains open. `GR_closed=false`.

## Characteristic-Zero 1D Completeness on All Six 3-Dimensional Coordinate-Anti-Diagonal Hypersurfaces $\{z_a z_b = -1\} \subset (\mathbb{C}^\times)^4$ (Wave 11B)

Certificate: [`certificates/a4d_resonance_codim3_3d_antidiagonal_char0_check.py`](certificates/a4d_resonance_codim3_3d_antidiagonal_char0_check.py) (pinned output [`certificates/a4d_resonance_codim3_3d_antidiagonal_char0_results.json`](certificates/a4d_resonance_codim3_3d_antidiagonal_char0_results.json), exact tropical Sylvester resultant bound + constant-$(z_2, z_3)$ $\det M_+$ elimination over both good primes $p_1 = 1000033$, $p_2 = 1000037$, $p \equiv 1 \pmod 4$).

Together with Wave 10B, this extends exact characteristic-zero 1D completeness over $\mathbb{C}$ to **all 12 canonical 3-dimensional hypersurfaces** — all six diagonals $\{z_a = z_b\}$ AND all six anti-diagonals $H^-_{\{a,b\}} = \{z \in (\mathbb{C}^\times)^4 : z_a z_b = -1\}$. By $S_4$ role-permutation symmetry, it suffices to certify $H^-_{\{0,1\}} = \{(t, -t^{-1}, z_2, z_3) \in (\mathbb{C}^\times)^4\}$:

1. **Non-constant $z_3$ curves (exact tropical Sylvester bound match = `105`).** Writing $P_k(t, z_2, z_3) = t^{-\mathrm{min\_td}_k} t^6 (z_2 z_3)^3 m_{k,k}(t, -t^{-1}, z_2, z_3)$ for $k \in \{9, 10, 11\}$ (with $\mathrm{min\_td} = (2, 1, 1)$ and $t$-degrees $(8, 10, 10)$), exact coefficient interpolation across 8 distinct $z_3$-values verifies invariant $(t, z_2)$ Newton degree profiles:
   - $P_9$: `[5, 6, 6, 6, 6, 6, 6, 6, 5]`;
   - $P_{10}$: `[4, 5, 5, 6, 6, 6, 6, 6, 6, 5, 5]`;
   - $P_{11}$: `[5, 5, 6, 6, 6, 6, 6, 6, 5, 5, 4]`.
   The exact tropical Sylvester upper bounds are $\deg_{z_2} \operatorname{Res}_t(P_9, P_{10}) \le 105$, $\deg_{z_2} \operatorname{Res}_t(P_9, P_{11}) \le 105$, and $\deg_{z_2} \operatorname{Res}_t(P_{10}, P_{11}) \le 114$. At the specialization $z_3 = 3$:
   - the leading $t$-coefficients of $P_9, P_{10}, P_{11}$ have GCD equal to pure $z_2$ (**zero** nonzero roots on $\mathbb{C}^\times$);
   - the exact resultant degrees are `(105, 103, 110)` — **hitting the exact tropical upper bound `105` identically** on `(9, 10)`, proving $\operatorname{lc}_{z_2}(R_{9,10})(3) \neq 0$ (zero degree drop);
   - the exact GCD of the three resultants has degree `7` and factors completely with **residual degree `0`** as $z_2^3\,(z_2 - i)(z_2 + i)(z_2 + 1/3)^2$;
   - checking each nonzero $z_2$-fibre in $t$ yields `rem_deg = 0` everywhere: $z_2 = -1/3$ gives $t(t - i)(t + i)$ (rank `10`, exclusively $C_{\{2,3\},+}$ and $C_{\{2,3\},-}$), while $z_2 = \pm i$ gives $t(t \mp i)$ where $(i, i, i, 3)$ and $(-i, -i, -i, 3)$ have chiral rank `12` (not in $V(I_{11}(M_+))$).
2. **Constant-$z_3$ curves (exact $\det M_+$ elimination).** By $z_2 \leftrightarrow z_3$ symmetry on $H^-_{\{0,1\}}$, any 1D component with constant $z_3$ and non-constant $z_2$ is already covered by Part 1. For constant $(z_2, z_3)$ (varying $t$), expanding $t^6 (z_2 z_3)^3 \det M_+(t, -t^{-1}, z_2, z_3) = \sum_{j=0}^{12} c_j(z_2, z_3) t^j$ yields exact $z_2$-resultants $\operatorname{Res}_{z_2}(c_0, c_6)$, $\operatorname{Res}_{z_2}(c_0, c_5)$, $\operatorname{Res}_{z_2}(c_1, c_6)$ of degrees `(40, 40, 50)` in $z_3$ whose exact GCD has degree `26` and factors completely with **residual degree `0`** as
   \[
   z_3^{18}\,(z_3 - i)^4\,(z_3 + i)^4.
   \]
   On the only two nonzero exceptional fibres $z_3 = \pm i$, the exact $z_2$-GCD of all 13 coefficients $c_0, \dots, c_{12}$ factors with **residual degree `0`** as $(z_2 - i)^2$ (at $z_3 = i$, generic rank `10` at $t = 5$, i.e. $C_{\{0,1\},+}$) and $(z_2 + i)^2$ (at $z_3 = -i$, generic rank `10` at $t = 5$, i.e. $C_{\{0,1\},-}$).

**Exact theorem (Wave 11B):** Over $\mathbb{C}$, **every 1-dimensional irreducible component** of $V(I_{11}(M_+))$ contained in any of the six 3-dimensional coordinate-anti-diagonal hypersurfaces $\{z_a z_b = -1\} \subset (\mathbb{C}^\times)^4$ is one of the 18 known curves (specifically, the four curves $C_{\{a,b\},+}$, $C_{\{a,b\},-}$, $C_{\{c,d\},+}$, $C_{\{c,d\},-}$ inside $\{z_a z_b = -1\}$), with **0 extra 1D curves**.

**Honest scope:** Combining Waves 10B and 11B proves exact characteristic-zero 1D completeness across **all 12 canonical 3D hypersurfaces** ($\{z_a = z_b\}$ and $\{z_a z_b = -1\}$ in $(\mathbb{C}^\times)^4$). Any hypothetical extra 1D component of $V(I_{11}(M_+))$ over $\mathbb{C}$ would have to satisfy both $z_a \neq z_b$ and $z_a z_b \neq -1$ generically for all $a \neq b$; full 4D characteristic-zero completeness away from all 12 hypersurfaces remains open. `GR_closed=false`.

## Reproduction

The broader theoretical continuation is specified in [`A4D_THEORY_CLOSURE_HANDOFF.md`](A4D_THEORY_CLOSURE_HANDOFF.md). It connects the open resonance geometry to exact stationary existence, response uniformity, and the designated nonlinear Einstein limit; it does not change this task's algebraic terminal or certify those downstream steps.

```bash
python3 02_REGISTRY/research/certificates/a4d_resonance_divisor_slice_check.py
python3 02_REGISTRY/research/certificates/a4d_hodge_structural_review_check.py
python3 02_REGISTRY/research/certificates/a4d_sd_asd_reduction_check.py
python3 02_REGISTRY/research/certificates/a4d_resonance_fitting_and_residual_rank22_check.py --check
python3 02_REGISTRY/research/certificates/a4d_resonance_codim3_curve_family_check.py --check
python3 02_REGISTRY/research/certificates/a4d_resonance_codim3_mobius_6curves_check.py --check
python3 02_REGISTRY/research/certificates/a4d_resonance_codim3_completeness_scans_check.py --check
python3 02_REGISTRY/research/certificates/a4d_resonance_codim3_char0_completeness_check.py --check
python3 02_REGISTRY/research/certificates/a4d_resonance_codim3_3d_diagonal_char0_check.py --check
python3 02_REGISTRY/research/certificates/a4d_resonance_codim3_3d_antidiagonal_char0_check.py --check
```
