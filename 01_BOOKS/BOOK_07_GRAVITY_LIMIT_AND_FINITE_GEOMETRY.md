# BOOK 07 — Gravity Limit and Finite Geometry

**What follows on one admitted family?** [Two old answers](#two-old-answers-on-one-clock) lead to the local Einstein equations with two scalar fields. [The reverse direction](#the-two-directions-of-the-limit) lifts every computable regular solution in scope. [One energy comparison](#0753-which-equation-is-missing) detects a false shortcut in which all mixed fluxes and local scale checks agree.

**Standard-language guide.** A record stores information available to a later test. A projection selects degrees of freedom in a specified space. An operator on that space can have a
spectrum, a heat trace and a first variation. A physical source requires the last of these on the full space of allowed changes. See the [vocabulary](../02_REGISTRY/VOCABULARY.md).

## 07.0 From verification to the field equations

The [full proof](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале) specifies a task with its holders, connections, widths and deadlines. The [one-family composition proof](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md) uses that same family throughout. To test a step, use the [evidence index](../02_REGISTRY/research/sources/d0_gr_2026-11-18/FOLLOWUPS_RU.md) and [assembly](../02_REGISTRY/gr_assembly/VIEW.md#obligations). M1 does not select these devices for every observer.

### Two earlier results with specified sources

| Question | What the calculation gives | Boundary |
|---|---|---|
| Can all the equations hold on one curved finite example with unequal report costs? | An [interval certificate](../02_REGISTRY/research/sources/d0_original_unpadded42_2026-10-22/RESULT.json) for the original unpadded 0/10 code on a two-cell, three-node collar, with two nonparallel real matter sources. | One finite chart. [Local stability](../02_REGISTRY/research/A4D_ORIGINAL_UNPADDED_0_10_FULL42_SOURCE_ROBUSTNESS_2026_10_22.md) uses a bound on the complete added source in that chart. |
| Can exact curved examples persist under refinement? | The [nonlinear Brinkmann family](../02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md) with the configured Golden-`J2` source. All 16 coframe, 24 Lorentz-link and two matter equations hold at free interior sites on every valid mesh. | Recovery for a specified family and action. This result by itself leaves the origin of that source unspecified. |

The second example explains why it is worth solving the source problem. Take a local null coordinate $u$ and

$$
g=2\,du\,dv+H\,du^2-dx^2-dy^2,\qquad
H=-\lambda|\Psi'(u)|^2(x^2+y^2)+W(u,x,y).
$$

Here $\lambda$ is fixed by the configured source. Take $W$ transverse harmonic of degree two or three, or a sum of such terms with smooth $u$-dependent coefficients. The five-point transverse stencil is exact on polynomials through degree three. It kills $W$ and sends $x^2+y^2$ to four.

The [independent connection equations](../02_REGISTRY/gr_assembly/sources/d0_double_null_quadratic_cartan_2026-10-19/arbitrary_brinkmann_all40.md) fix the displaced readout. Give the matter record the increment $\Psi^h_{j+1}-\Psi^h_j=h\Psi'(u_j+h/2)$. The two sides of the remaining equation then sample the same midpoint,

$$
\Delta_h^\perp H_h(u_{j+1})=-4\lambda |D_u^+\Psi_j^h|^2.
$$

Thus one fixed nonlinear metric is sampled exactly, and the matter history converges at order $h^2$. The [smooth extension](../02_REGISTRY/research/A4D_EXACT_NONVACUUM_GR_MIDPOINT_C2_RECOVERY_2026_10_20.md) solves a Dirichlet problem and gives interior estimates. Keep the midpoint, regularity and boundary hypotheses when using it.

### Two old answers on one clock

Start with a ruling on a particular answer. After a loss, the second reader has three signatures, the old question c and one bit b for the answer. It must still be possible to distinguish “the answer was right” from “it was wrong.” Let d and f be the old and current names of the change of order. The unique transmitted bit is $b'=b\oplus[c=d]\oplus[c=f]$. When the names differ, exactly two of the nine questions require correction.

[Comparing the orders](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77а-сколько-старых-ответов-приходится-исправить) gives the determinant of four signed sums. This identity is [proved in Lean](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean). A different claim concerns the physical effect of the corrections. In a single occupied channel only matching addresses can proceed immediately. The correction changes how many records must wait.
**When can the old holder detect a mistake?** The old answer is due at the first actual return, after $V$. A second application restores the original letters even after a mistake. The [two-exchange argument](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#действительная-проверка-прежней-буквы) therefore constrains the first passage. The [count at the end of this book](#reading-the-field-test-directly-from-the-record) gives $|\Delta K_*|\le16G$ in both directions.

**How is the price fixed?** [Equal central prices](../02_REGISTRY/gr_assembly/reviews/central-bill-does-not-fix-matter-response.md) and even [equal completed transfers](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#source-on-h) can leave different matter weights. On the admitted clock the [early handover and coherent repetition](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price) fix the absolute and relative charges. Both passes cost work. The gain and price differences double together, leaving the same normalized response.

### The two directions of the limit

In [§§7.7е–ж](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77е-цена-в-физических-переменных), the 26 values at each site and 48 on links vary independently. Even the incoming links of a changed site enter the calculation.
First solve the equations for the 24 components of the connection difference and the eight components of the two internal vectors. The remaining 42 still include 24 equations for the common connection. At mesh $h=h_k$, let $\Gamma_k$ be the [gain per pass and copy](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#from-changed-answers-to-the-norm-of-the-price) in (Ск35). There are $P_{<k}$ old copies and two passes. Divide once by their total gain $\Xi'_k=2P_{<k}\Gamma_k$. The estimates are

$$
\begin{aligned}\ell_h&=(\Xi'_k)^{-1}d_{\rm cmp}\mathcal B_h,\qquad A_hR_h=I,\\
\|\ell_h-A_h^*\mathscr E_{42,h}\|_{\max,*}&\le Ch+\delta_h,\\
(1+\|R_h\|)(Ch+\delta_h)&\longrightarrow0 .\end{aligned}
$$

$R_h$ lifts variations. Its norm matters because an error small on one set of probes can become large on the physical ones. On sharp records $d_{\rm cmp}$ uses the two actual price differences for each input on each copy, divided by their signed steps. The gain is fixed on this comparison. With a field-dependent gain, differentiating the quotient would add a term involving the change of gain.

For the convergent regular centres of the [local contract](../02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md), the first-return bound forces the normalized residual to vanish. The 24 common connection equations determine the torsion-free connection. The result is

$$
D_\Omega e=0,\quad G_{\mu\nu}=\frac32\sum_{A\in\{0,15\}}
\big(2\partial_\mu\Phi_A\,\partial_\nu\Phi_A-g_{\mu\nu}|d\Phi_A|_g^2\big),
\qquad \Box_g\Phi_A=0,\qquad g=e^\top\eta e.
$$

Conversely, the [lift of a regular solution](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж-все-уравнения-необходимость-и-восстановление) encodes each computable solution in scope in a growing record. Earlier releases remain readable. The link errors are $O(h)$ and the other errors $O(h^2)$ for the regular rounding. Both eventually fit the first-return budget of order $\sqrt h$. This is recovery in the stated $\kappa$-topology. [Exact zeros at every sufficiently fine mesh](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response) are exhibited for a curved vacuum. The coefficient $3/2$ above is specific to the reduction of this source.

The [original 216-component response problem](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#5-исходный-raw-contract-остаётся-отдельным) is tracked separately. A selector introduced for a particular physical model cannot settle that original question.

### How to use the rest of this book

- §§07.1–07.12 define candidate distances, spectral diagnostics and scale conversions. Read §§07.13–07.17 for their limits.
- §§07.18–07.34 develop finite variations and weak-field tests. §§07.35–07.41 give a concrete transverse-traceless (TT) sector and conditions for a macroscopic action.
- The horizon and laboratory sections describe separate observable tests. Book 08 handles cosmological comparisons and Book 09 handles wave searches.

For example, a reflection model at $R/M=8/3$ gives $\tau_{\rm echo}/M=2/3+4\log(3/2)$ using the Schwarzschild tortoise coordinate (`D0-ECHO-DELAY-COMPACTNESS-OWNER-001`, `D0.Gravity.HorizonlessEchoDelay`). The location is assumed. `D0-HORIZONLESS-ECHO-PASSPORT-001` names the target and controls. Book 09 §09.09 lists the missing search inputs.

A different test uses $I_f=\log\varphi$ (`D0-HORIZON-HUM-TRANSFER-OBSERVABLE-OWNER-001`, `D0.Gravity.HorizonHumTransfer`). The algebra gives $0<I_f<1$ and $2I_f=\log(\varphi+1)$. `D0-HORIZON-HUM-EMPIRICAL-PASSPORT-001` requires a transfer-corrected residual. Neither target is a detection.

## 07.0a Core-to-GR Unification: From φ, Q_8, and K(9,11,13) to (1,3) Geometry and Field Equations

Book 01 ([§01.0a](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#010a-unified-self-verifying-cycle-protocol-from-m1-to-φ-q_8-and-k91113)) derives the constructive core $(\varphi, Q_8, K(9,11,13))$ from M1 by forcedness-by-contradiction, and Book 06 ([§§06.43.1–06.43.2](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06431-operational-derivation-of-no-amplification-from-m1-and-the-first-return-deadline)) closes the delivery-balance seam without external optimality postulates. This section states explicitly how that core connects to the $(1,3)$ Lorentzian signature, consolidates the mathematics of the one-family GR derivation, and isolates the exact mathematical obligations needed to lift the conditional closure (`GR_closed=false` in `GRFinish.lean`) to a core-carried theorem.

### 1. Unifying the three $(1,3)$ structures via registration-return asymmetry

Across Books 01, 06, and 07, three separate $(1,3)$ signatures appear: the assigned role signature $(+1,-1,-1,-1)$ on $(A,B,C,D)$ (§07.36), the inertia $(1,k-1,0)=(1,2,0)$ of the tripartite quotient of $K(9,11,13)$ (§07.51.3, [Book 06 §06.36.1](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06361-graph-rank-toral-evolution-and-metric-signature)), and the 4-frame $\eta=\operatorname{diag}(1,-1,-1,-1)$ in the field equations (§07.0). Inside the self-verifying cycle protocol, these are not three unrelated conventions; they reflect one structural asymmetry between *completed registration* and *spatial distinction*:

| Core object | Registration axis (sign $+1$) | Three distinction axes (signs $-1,-1,-1$) | Formalized owner |
|---|---|---|---|
| Terminal roles $(A,B,C,D)$ and $Q_8$ | Role $A$ ($1\in Q_8$): unit section $T_\varphi+T_\psi=I$, irreversible completed-registration index | Roles $B,C,D$ ($i,j,k\in Q_8$): three noncommutative order-memory axes ($ij=k$, $i^2=j^2=k^2=-1$) | `BOOK_01` §01.0a, `D0.Algebra.RoleSignature` |
| Scene carrier $K(9,11,13)$ | Perron-positive total degree direction ($\lambda_1\approx 21.8374>0$) | Rank-3 zone quotient ($V_9,V_{11},V_{13}$) carrying 3 spatial distinction classes and negative orthogonal modes | `D0.Combinatorics.MultipartiteLorentzian`, `TripartiteSignatureGeneral` |
| Coframe / metric $g=e^\top\eta e$ | Temporal column $e^0$ aligned with the first-return clock tick | Three spatial columns $e^1,e^2,e^3$ spanned by transverse displacements | §07.0, §07.36, §07.38 |

**What this unifies and what remains a dynamical obligation.** Identifying role $A$ ($1\in Q_8$) with the completed-registration index and roles $(B,C,D)$ ($i,j,k\in Q_8$) with the three spatial distinction classes aligns the algebraic $1+3$ split of $Q_8$ with the $3$-zone support of $K(9,11,13)$ and gives a canonical reason for signature $(1,3)$ rather than $(4,0)$ or $(2,2)$: only $(1,3)$ separates the positive-square identity section ($1^2=+1$) from the three negative-square order-memory generators ($i^2=j^2=k^2=-1$). In [Book 02 §02.15.6](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02156-m1-basefiber-refinement-exact-isometric-connes-metric-and-dynamical-light-cone) (`vp_track1_m1_base_fiber_refinement.py`), factoring the operational refinement into the 4-role golden base $(W_n^\varphi)^4$ carrying the fixed 33-dimensional local scene fiber $K(9,11,13)$ resolves the R3 Weyl-4 divergence, supplies an exact $\mathbb Q(\varphi)$-isometric finite Connes metric converging to the flat 4D chart $[0,1]^4$, and establishes a dynamical nearest-neighbor causal light cone ($c_{\rm D0}=1$). What remains an explicit curved-spacetime obligation (Track 2) is promoting this flat base–fiber chart to curved Lorentzian coframes $e$ with $Q_8$-carried gauge connections and closing the analytic right-inverse lift $A_h R_h=I$ globally.

### 2. Consolidated one-family GR derivation (pure mathematical spine)

On the admitted two-pass clock family ([one-family composition proof](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md), [paid-return analysis](../02_REGISTRY/gr_assembly/reviews/old-signal-and-paid-returns.md)), the passage from finite registration costs to the continuum field equations proceeds in five exact steps:

1. **Early-receipt and coherent calibration ($\gamma=1$).** Stopping on receipt at handover $e$ without discarding refusals gives $p/(p+p^2 Z)\le p\Rightarrow Z\ge 1$. Coherent recombination with zero error and zero refusal fixes the transfer weight $w=\gamma i_k$; combining this with the prefix-code work bound yields

$$
0\le \log Z=\sum_x \mu_x \log f_x^2 = \sum_{t,x}\mu_x\bigl(2\log(r_t/\mu_x)-\log(s_t/\mu_x)-\log(u_t/\mu_x)\bigr)\le 0,
$$

forcing $\gamma=1$ and unit transmission on every occupied transition ([Book 03 §03.27](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price), [Book 06 §06.43](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0643-which-payments-does-one-complete-delivery-determine)).
2. **Two-pass clock and heat-mode preservation.** Each working address executes two paid passes $V=WF^{-1}C_*FW$ with $V^2=I$, preserving the $425D'_{\le k}$ heat modes by conjugation. After the first $W$, delayed exits per pass on a working address $\beta$ equal $2(N^2-N)+(2l-4)(N-K_*)$ ($m_c=33$, $l>2$, $D_2=3432$). Counting both passes gives the total bill

$$
\mathcal B'_{\le k}=H'_{\le k}+J'_{0,\le k}-2\sum_{r\le k}\Gamma_r\sum_\alpha\widehat{\mathcal W}_{r,\alpha},
\qquad \Xi'_k=2P_{<k}\Gamma_k,
\qquad \Gamma_h=32h^{-2}m_c j(1)(2l-4)q D_2(2T)^4>0.
$$

3. **First-return deadline and $O(\sqrt h)$ threshold.** Because $V^2=I$ erases an error after the second pass, the old holder must verify its letter at the first actual return after $V$. The single-bit row-packing bound $|a_0-a_1|\le G$ forces $|\Delta K_*|\le 16G$ with $G=576qD_2(16T)^3N_D$, yielding the normalized residual threshold $73728\,N_D n^8/T$ (equal to $9/(8\sqrt n)$ for $N_D=(n/16)^4$, $M=n^6$, $T=\sqrt n\,M^2$). Earlier releases remain readable with total contamination decaying as $O(n_k^{-52})$.
4. **Exact $74\to 32+42$ variational reduction.** At each free site and incident link, 74 coordinates vary independently ($16$ coframe $e$, $2$ scales $\ell_a$ for $a\in\{0,15\}$, $8$ internal vectors $y_a$, and $2\times 24$ link connections $K_a$). Changing variables to the mean connection $\Omega$, half-difference $X$, $v_a=-ge^{-1}y_a/4$, and $w_a=d\log\ell_a$: the 32 internal equations force $X=0$ and $v_a=-w_a$. The remaining 42 equations decompose into 24 torsion-free connection equations $D_\Omega e=0$, 16 coframe equations (6 frame-rotation identities plus 10 symmetric metric equations, with $\delta e=\chi e/2$ closing the conformal trace $\lambda=0$), and 2 scalar wave equations $\Box_g\Phi_a=0$, giving

$$
D_\Omega e=0,\qquad G_{\mu\nu}=3\sum_{a\in\{0,15\}}\bigl(d\Phi_a\otimes d\Phi_a-\tfrac12 g\,|d\Phi_a|_g^2\bigr),\qquad \Box_g\Phi_a=0.
$$

5. **Both limit directions.** With a bounded right-inverse lift $A_h R_h=I$ ($\|R_h\|\le C$), the direct limit proves **soundness** (every convergent regular family of records obeying the first-return bound satisfies the 42 continuum equations), and the reverse limit proves **$\kappa$-recovery** (every computable regular solution in scope lifts to a sequence of rounded records passing all finite tests, with exact curved-vacuum zeros exhibited for $f=4xy$ at $n=4^j\ge 1024$).

### 3. Apparatus-invariance, M1-forced first-return, and general $m$-field reduction

Three structural barriers that previously confined `GRFinish.lean` (`Family.sameFamily`) to one fixed apparatus and two scalar masks $\{0,15\}$ are removed at the algebraic and operational-transport level (checked with negative controls in [vp_core_gr_family_transport.py](../04_CERTIFICATES/vp_core_gr_family_transport.py)):

1. **M1-forced first-return universality on involutive cycles ($V^2=I$).** Let any finite self-verifying cycle apparatus act on its register carrier by an involutive two-pass evolution $V$ ($V^2=I$: forward registration followed by carrier-restoring return). Any single-pass error $\delta$ commuting with $V$ and satisfying $\delta^2=I$ is strictly detected after pass 1 ($V$) yet completely erased after pass 2 ($V^2=I$), making the faulty and reference post-$V^2$ future profiles identical (`F.profile s_1 = F.profile s_0`). By `VerificationCore.representedRecord_eq_iff`, no later internal test can distinguish them without an external oracle, contradicting M1. Hence **every** involutive two-pass self-verifying apparatus is forced to verify its old distinction at the first return, and by `D0GRExecution.first_reading_iff` its finite single-bit pairing obeys $|L|\le |R|+|T|$ and $|R|\le |L|+|T|$ universally across all finite slot layouts. (Negative control: a non-involutive cycle $V^3=I$ retains discrepancies at pass 2; skipping the first return on $V^2=I$ renders nonzero pass-1 errors invisible.)
2. **Functorial apparatus transport (`FamilyMorphism`) beyond `Family.sameFamily`.** Generalize `D0.GRFinish.Family` to `CoreFamily(EqIdx, ProbeIdx)` with arbitrary equation and probe index types. Define an admissible operational transport $\Phi: F\to G$ (the GR-level analogue of `TheoryTransfer.Interpretation`) by a field equivalence $\psi: F.\mathrm{Field}\simeq G.\mathrm{Field}$ preserving `curved` and `solves`, a tape correspondence preserving `tends`, `issued`, `liftCandidate`, and first-return readings, and stage-level bounded linear intertwining maps satisfying:
   - positive gain scaling $g_G(t,n)=\lambda_{t,n}g_F(t,n)$ with $\lambda_{t,n}>0$ (independent of field variations at each comparison),
   - bounded lift-norm distortion $1+\|R_G(t,n)\|\le C_t(1+\|R_F(t,n)\|)$,
   - right-inverse compatibility $A_G R_G = I_{W_G}$ and equivalent source norms, and
   - asymptotically vanishing weighted transport discrepancy $(1+\|R_G(t,n)\|)\,\varepsilon_{\rm trans}(t,n)\to 0$.
   Then `Conclusion` (positive gain, soundness, off-shell non-stationarity, nonempty curved sector, and $\kappa$-recovery) transfers functorially from $F$ to $G$ without re-proving `sameFamily`. (Negative controls: if $\|R_G(n)\|$ grows at the same rate as $1/\text{error}$, the weighted residual stays bounded away from zero and soundness fails; if $\lambda_{t,n}$ depends on the field, differentiating the quotient adds a spurious covector shift $-\alpha B/g_F$.)
3. **General $m$-field matter-sector reduction ($m\ge 1$, arbitrary positive couplings $c_a>0$).** Replacing the two fixed scalar masks $\{0,15\}$ by $m\ge 1$ independent core-carried scalar records $\Phi_a=\log\ell_a$ with positive delivery weights $c_a>0$ (each normalized to $\gamma_a=1$ by [Book 06 §06.43.1](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06431-operational-derivation-of-no-amplification-from-m1-and-the-first-return-deadline)) gives $N_{\rm var}(m)=64+5m$ independent variations ($16$ coframe, $48$ connections $\Omega,X$, $m$ scales $\ell_a$, $4m$ internal vectors $y_a$). Eliminating the $N_{\rm int}(m)=24+4m$ internal equations ($X=0$, $v_a=-w_a$) leaves exactly $N_{\rm cont}(m)=40+m$ continuum equations ($D_\Omega e=0$, 16 coframe equations, and $m$ wave equations $\Box_g\Phi_a=0$), recovering $74=32+42$ at $m=2$. Writing $C_{\rm tot}=\sum_{a=1}^m c_a$, $R_*=4\lambda+\sum_{a=1}^m c_a b_a$, $\bar b=\frac{1}{C_{\rm tot}}\sum_{a=1}^m c_a b_a$, and $\tilde\Sigma=\frac{2}{C_{\rm tot}}\sum_{a=1}^m c_a\Phi_a$, contracted Bianchi yields the exact general-$m$ obstruction identity generalizing §07.53:

$$
d\bigl(e^{-2\tilde\Sigma}\lambda\bigr)
= -e^{-2\tilde\Sigma}\Bigl(\operatorname{div}_g S + \tfrac12 R_*\,d\tilde\Sigma + \sum_{a=1}^m c_a(b_a-\bar b)\,d\Phi_a\Bigr).
$$

   Consequently, for **every** $m\ge 1$, vanishing of the traceless tensor $S=0$, local scale identity $R_*=0$, and the $m-1$ relative currents $b_a=\bar b$ reduces the entire $40+m$ system to a single constant $C$ per connected component ($E=Ce^{2\tilde\Sigma}g$, $b_a=-\frac{4}{C_{\rm tot}}Ce^{2\tilde\Sigma}$), fixed to $C=0$ by one timelike energy reading $E(u,u)=0$ or one scalar counter.
4. **$Q_8\to\mathfrak{su}(2)$ non-Abelian gauge sector (Einstein–Scalar–Yang–Mills) and $D=4$ conformal tracelessness.** The three imaginary quaternion generators $(L_i, L_j, L_k)$ of $Q_8$ satisfy $[L_I, L_J]=2\varepsilon_{IJK}L_K$ and $\operatorname{Tr}(L_I^\top L_J)=4\delta_{IJ}$, carrying a $d_G=3$ non-Abelian $\mathfrak{su}(2)$ gauge sector (and more generally any compact gauge algebra of dimension $d_G\ge 0$). Adding $4d_G$ gauge potentials $A_\mu^I$ and $6d_G$ first-order auxiliary antisymmetric variables $P_{\mu\nu}^I$ gives exact variational counts

$$
N_{\rm var}(m,d_G)=64+5m+10d_G,\qquad
N_{\rm int}(m,d_G)=24+4m+6d_G,\qquad
N_{\rm cont}(m,d_G)=40+m+4d_G,
$$

   recovering $74=32+42$ at $(2,0)$ and yielding $104=50+54$ for $(m,d_G)=(2,3)$. First-order variation algebraically eliminates $P_{\mu\nu}^I=F_{\mu\nu}^I=\partial_\mu A_\nu^I-\partial_\nu A_\mu^I+2g_{\rm YM}(A_\mu\times A_\nu)^I$, leaving the $4d_G$ Yang–Mills equations $J^{\rm YM,\alpha}_I:=D_\mu F^{\mu\alpha}_I=0$. Crucially, the Yang–Mills stress-energy trace $g^{\mu\nu}T^{\rm YM}_{\mu\nu}=(1-D/4)\operatorname{Tr}(F_{\alpha\beta}F^{\alpha\beta})$ vanishes identically **if and only if $D=4$** (verified with nonzero $D=3,5$ negative controls in [vp_track2_gr_ym_global_closure.py](../04_CERTIFICATES/vp_track2_gr_ym_global_closure.py)). Hence in $D=4$ the local scale residual $R_*=4\lambda+\sum_{a=1}^m c_a b_a$ is unchanged by the gauge sector, and the exact non-Abelian Bianchi identity $D_{[\alpha}F_{\beta\gamma]}=0$ yields $\nabla^\mu T^{\rm YM}_{\mu\nu}=F_{\nu\alpha}^I J^{\rm YM,\alpha}_I$ and the generalized Einstein–Scalar–Yang–Mills contracted Bianchi identity:

$$
d\bigl(e^{-2\tilde\Sigma}\lambda\bigr)
= -e^{-2\tilde\Sigma}\Bigl(\operatorname{div}_g S + \tfrac12 R_*\,d\tilde\Sigma + \sum_{a=1}^m c_a(b_a-\bar b)\,d\Phi_a + c_{\rm YM} F_{\bullet\alpha}^I J^{\rm YM,\alpha}_I\Bigr).
$$

   Thus $S=0$, $R_*=0$, $b_a=\bar b$, and $J^{\rm YM}=0$ again collapse the entire $40+m+4d_G$ system to the single constant $C$ per connected component (negative control: nonzero $J^{\rm YM}$ injects a nonvanishing Lorentz-force term $F_{\bullet\alpha}^I J^{\rm YM,\alpha}_I$ that breaks constancy of $e^{-2\tilde\Sigma}\lambda$).
5. **Quasi-involutive clocks ($V_h^2=I+\varepsilon_h M_h$) and uniform block-Schur right-inverse lift ($A_h R_h=I$).** Relaxing exact involutivity to $V_h^2=I+\varepsilon_h M_h$ preserves $O(1)$ pass-1 error detection while bounding pass-2 erasure drift by $O(\varepsilon_h)$. On the reduced block-decomposed probe operator $A_h=[I+hB_1\mid hB_2]$ along $n=4^j$, the explicit block-Schur right inverse $R_h=[(I+hB_1)^{-1};0]$ satisfies $A_h R_h=I$ identically with uniform bound $\|R_h\|_\infty\le C_{\rm unif}$, so $(1+\|R_h\|_\infty)(Ch+\delta_h+\varepsilon_h)\to 0$ whenever $\varepsilon_h=o(1)$ (negative control: genuinely non-involutive clocks with $\varepsilon_h=\Theta(1)$ keep the weighted transport residual bounded away from zero and block `FamilyMorphism` transport).
6. **Global causal chart continuation (Čech-0 cocycle propagation).** On any connected atlas $\{U_\alpha\}$ of overlapping causal charts where reduced EYM stationarity yields $q_\alpha=e^{-2\tilde\Sigma_\alpha}\lambda_\alpha=C_\alpha$ and positive overlap transitions satisfy $C_\beta=\kappa_{\alpha\beta}C_\alpha$ ($\kappa_{\alpha\beta}>0$, $\kappa_{\alpha\beta}\kappa_{\beta\gamma}=\kappa_{\alpha\gamma}$), a single interior calibration $C_{\alpha_0}=0$ forces $C_\alpha=0$ path-independently across the entire connected atlas, with finite-diameter stability $O(\eta_0+\eta)$ under overlap discrepancies $\eta$. (Negative controls in [vp_track2_gr_ym_global_closure.py](../04_CERTIFICATES/vp_track2_gr_ym_global_closure.py): a disconnected two-component atlas leaves $C=15/16$ free on the uncalibrated component; a broken cocycle with loop holonomy $\ne 1$ rejects nonzero consistent propagation.)
7. **Nonlinear curved-mesh right-inverse lift, Newton–Kantorovich $\kappa$-recovery, forward-difference Bianchi control, and the exact RAW-216 scaling boundary.** Verified with exact rational algebra and negative controls in [vp_track5_nonlinear_curved_mesh_lift.py](../04_CERTIFICATES/vp_track5_nonlinear_curved_mesh_lift.py):
   - *Curved-mesh right-inverse $A'_h R'_h=I_{42}$:* On the full 74-to-42 physical coordinate map of [§7.7ж](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж-все-уравнения-необходимость-и-восстановление) (eqs. Ск39–41), the explicit lift $R'_h$ ($\delta y_a=0$, $\delta\ell_a=\ell_a\delta\Phi_a$, $\delta K_{ai}=h(\delta\Omega_i-\tfrac12\sum_b\delta(C_e(v_b))_i)$) satisfies $A'_h R'_h=I_{42}$ identically across $n\in\{16,64,256,1024\}$ on both the curved FRW Einstein–Two-Scalar background ($e=\operatorname{diag}(1,t^{1/3},t^{1/3},t^{1/3})$, $(\Phi_0,\Phi_{15})=(1,7)\log(t)/15$, exact balance $3(1^2+7^2)/15^2=2/3$, uniform $\|R'_h\|_\infty\le 1.208$) and the non-diagonal nonlinear Brinkmann pp-wave coframe (exact zero 5-point transverse stencil truncation on degree $\le 3$ harmonic $W$, uniform $\|R'_h\|_\infty\le 4/3$). Simultaneous $1/M$-rounding ($t=h^3$, $M=n^6$, $T=n^{12}$) yields $O(h^2)$ probe error and $O(h)$ total residual ($0.001953$ at $n=1024$). (Negative control: degenerate coframe $e_\epsilon=\operatorname{diag}(1,\epsilon,\epsilon,\epsilon)$ at $\epsilon=10^{-3}$ blows up $\|R'_h\|_\infty$ to $10689.55$, confirming compact nondegeneracy $|\det e|\ge c_0>0$ is essential.)
   - *Quantitative Newton–Kantorovich nonlinear $\kappa$-recovery:* On the coupled nonlinear discrete curved FRW Einstein–Scalar boundary-value system over $[1.0,1.5]$, the sampled smooth solution $U_0=\Pi_h U_{\rm sm}$ satisfies $\alpha_h=C_0^2 L_2\|\mathcal F_h(U_0)\|_\infty\approx 2.91\times 10^{-4}\ll 1/2$ at $N=64$ ($C_0=\|J_h^{-1}\|_\infty\approx 0.03422$, $\|\mathcal F_h(U_0)\|_\infty\approx 1.95\times 10^{-6}$), certifying a unique exact nonlinear discrete zero $U_h^*$ within $r_-\approx 6.67\times 10^{-8}$ (actual $\|U_h^*-U_0\|_\infty\approx 2.98\times 10^{-8}$, residual $5.04\times 10^{-12}$, $O(h^2)$ halving ratios $4.000, 3.998$). (Negative control: a rough $O(h)$ alternating perturbation $\delta_j=0.05h(-1)^j$ drives $\alpha_h\approx 3806.2\gg 1/2$ and breaks nonlinear recovery.)
   - *Discrete forward-difference $H^{-1}$ Bianchi control:* On periodic 4D grids $(\mathbb Z/n\mathbb Z)^4$ ($n\in\{4,6,8\}$), forward differences $D_\mu^+$ obey the exact Parseval identity $\|D^+ q\|_{-1,h}=\|q-\bar q\|_{2,h}$ ([Book 02 §02.42](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0242-which-difference-detects-a-missing-mode)) with **0** invisible non-constant modes, closing discrete Bianchi stability for $q=e^{-2\tilde\Sigma}\lambda$. (Negative control: centered differences $D_\mu^0$ annihilate all $2^4-1=15$ alternating checkerboard modes on every even $n$.)
   - *Exact RAW-216 scaling boundary theorem:* Over $h^{-4}$ sites, the unnormalized RAW-216 functional $h^{-2}\|\Xi_h-\Xi_{\rm sm}\|_{\rm raw,1}$ ([§5](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#5-исходный-raw-contract-остаётся-отдельным)) scales exactly as $c\,h^{p-6}$ for pointwise $O(h^p)$ error: $p=2$ passes the $\kappa$-topology $O(\sqrt h)$ first-return budget ($9.54\times 10^{-7}\ll 0.03516$ at $n=1024$) yet diverges as $n^4=1024^4$ in RAW-216; $p=6$ ($M=n^6$ rounding) remains identically constant $O(1)$; only strictly $o(h^6)$ ($p>6$) vanishes in RAW-216. This cleanly separates nonlinear curved-mesh $\kappa$-closure from the strictly stronger RAW-216 contract.
8. **Exact RAW-216 stencil/quantization no-go boundary and constructive $O(h^8)$ superconvergent curved-mesh lift.** Verified in exact rational (`Fraction`) and 50-digit (`Decimal`) arithmetic with three negative controls in [vp_track6_raw216_superconvergent_lift.py](../04_CERTIFICATES/vp_track6_raw216_superconvergent_lift.py):
   - *Exact minimal stencil radius $r_{\min}=4$ (9-point, $p=8$) and quantization thresholds:* Solving the exact Vandermonde systems for symmetric 1st- and 2nd-derivative stencils of radius $r\in\{1,2,3,4\}$ yields strictly nonzero leading truncation constants $(C^{(1)}_{2r},C^{(2)}_{2r})=(1/6,1/12)$, $(-1/30,-1/90)$, $(1/140,1/560)$, and $(-1/630,-1/3150)$. Hence on any generic smooth curved background, every symmetric stencil with $r\le 3$ yields unnormalized RAW-216 residual $\Omega(h^{2r-6})\ge\Omega(1)$ (diverging as $O(N^4), O(N^2)$ for $r=1,2$ and flooring at $\Theta(1)$ for $r=3$). Independently, jet-level quantization $M=n^q$ floors RAW-216 at $\Theta(n^{6-q})$ (requiring $q>6$, e.g. $M=n^8$), field-level quantization before $D^{(2)}_{8,h}$ floors RAW-216 at $\Theta(n^{8-q})$ (requiring $q>8$, e.g. $M=n^{10}$), and the realization threshold $T=n^s$ with $t_{\rm step}=h^3$ requires $s>9$ (e.g. $T=n^{16}$). Thus the original $r=1, M=n^6$ apparatus has a proved RAW-216 no-go obstruction on curved fields, whereas the upgraded $r=4$ ($c=[4/5,-1/5,4/105,-1/280]$, $d_0=-205/72$, $d=[8/5,-1/5,8/315,-1/560]$), $M_{\rm jet}=n^8$ ($M_{\rm fld}=n^{10}$), $T=n^{16}$ apparatus drives all RAW-216 contributions strictly to zero as $O(h^2)$ without changing the physical source, fitting $\tau$, or weakening the norm.
   - *50-digit nonlinear curved FRW $O(h^8)$ BVP and Newton–Kantorovich recovery:* On the fixed curved FRW Einstein–Two-Scalar domain $[1.125,1.375]$ with 4-point smooth collar, the $r=4$ stencil gives RAW-216 truncation decay $2.607\times 10^{-3}\to 6.441\times 10^{-4}\to 1.606\times 10^{-4}$ (halving ratios $4.048, 4.012$). Quantitative Newton–Kantorovich certification holds with $\alpha_{\rm NK}\in\{5.31\times 10^{-14}, 6.63\times 10^{-16}, 5.40\times 10^{-17}\}\ll 1/2$ across $N_{\rm dom}\in\{16,32,48\}$, yielding an exact nonlinear discrete zero $U_h^*$ (2 Newton steps, residual $\le 1.84\times 10^{-45}$) within $\|U_h^*-U_{\rm sm}\|_\infty\in\{2.54\times 10^{-17}, 8.81\times 10^{-20}, 3.31\times 10^{-21}\}$ (empirical convergence order $8.173, 8.098$) and vanishing RAW-216 solution defect $1.75\times 10^{-6}\to 3.88\times 10^{-7}\to 1.66\times 10^{-7}$.
   - *Negative controls:* (A) $r=1,2,3$ on the same curved FRW box yield $32\to 64$ RAW-216 growth factors $15.998, 3.999, 0.999$ (never vanishing); (B) $r=4$ paired with old $M_{\rm jet}=n^6$ (or field $M_{\rm fld}=n^8$) still floors RAW-216 at $\Theta(1)$ ($32.00$ and $1078.3$, respectively), proving stencil order and quantization exponent are independently necessary; (C) a $C^6$-only perturbation (discontinuous 7th derivative) drops $D^{(2)}_{8,h}$ below $O(h^6)$ and makes RAW-216 diverge as $\Omega(N)$ (growth factor $2.000$), confirming $C^{10}$ smoothness is necessary for $O(h^8)$ RAW-216 closure.
   - *Full 4D curved coframe/connection tensor-product verification:* Verified in 50-digit arithmetic in [vp_track7a_4d_raw216_coframe_lift.py](../04_CERTIFICATES/vp_track7a_4d_raw216_coframe_lift.py) on a genuinely 4D curved, local-$SO(2)$ Lorentz-twisted Brinkmann Einstein–Two-Scalar spacetime depending on all four coordinates $(u,v,x,y)$ (non-polynomial transverse harmonic profile $W(u,x,y)=0.1e^x\cos y\cos u$, exact coframe nondegeneracy $\|e^{-1}\|_\infty=\sqrt 2$). All 24 Cartan torsion equations, all 16 Cartan–Einstein equations, and both scalar wave equations vanish at $O(h^8)$ under the 4D tensor-product $r=4$ stencil, driving the 4D RAW-216 functional strictly to zero as $O(h^2)$ ($7.728\times 10^{-6}\to 1.933\times 10^{-6}\to 4.835\times 10^{-7}$, halving ratios $3.9971, 3.9993$). Negative controls confirm 4D $r=1,2,3$ growth factors $16.000, 4.000, 1.000$, $M_{\rm om}=n^7$ flooring at $\Theta(1)$ ($139.85$), and non-harmonic source perturbation $\delta H=0.05x^2$ diverging as $O(N^6)$ (growth $64.00$).

### 4. Remaining irreducible obligations for unconditional `GR_closed=true`

With the structural transport, $Q_8\to\mathfrak{su}(2)$ EYM Bianchi reduction, nonlinear curved-mesh right-inverse lift $A'_h R'_h=I_{42}$, Newton–Kantorovich $\kappa$-recovery, forward-difference $H^{-1}$ Bianchi control, global Čech-0 chart continuation, and both the 1D FRW BVP and full 4D curved coframe/connection RAW-216 $r=4$ ($O(h^8)$) closures in place, `GR_closed` remains `false` in the Lean assembly (`GRFinish.lean`) until the following concrete formal obligation (and apparatus-level upgrade choice) is discharged:

1. **RAW-216 analytic status (closed in 1D BVP and full 4D curved coframe/connection; apparatus upgrade required).** By §07.0a.3 item 8 (`vp_track6_raw216_superconvergent_lift.py`, `vp_track7a_4d_raw216_coframe_lift.py`), the separate 216-component raw contract ([§07.0](#the-two-directions-of-the-limit)) is **provably unattainable** on generic curved backgrounds within the original $r=1, M=n^6$ apparatus, and is **analytically closed** ($O(h^2)\to 0$ with fixed physical source and unweakened norm) on $C^{10}$ 4D curved coframe/connection backgrounds by upgrading the discrete lift to the 4D tensor-product $r=4$ ($O(h^8)$) 9-point stencil with $M_{\rm jet}=n^8$ ($M_{\rm om}\ge n^8$, $M_{\rm fld}=n^{10}$) and $T=n^{16}$.
2. **Continuum PDE instantiation of `GRFinish.realization` on smooth 4D Lorentzian manifolds.** The algebraic/structural core — `CoreFamily`, `FamilyMorphism`, the $Q_8\to\mathfrak{su}(2)$ EYM contracted Bianchi identity, global Čech-0 continuation, the RAW-216 $r\ge 4, q>6$ theorem, the unconditional 42-component sheared Brinkmann realization (`curved4D_realization`, [Curved4DRealization.lean](../03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean), [vp_track12_curved_4d_realization.py](../04_CERTIFICATES/vp_track12_curved_4d_realization.py)), the analytical Neumann right-inverse perturbation and compact curved-coframe uniform inf-sup bound with degeneracy blow-up negative control (`compact_coframe_uniform_rightInverse`, `compact_coframe_work_residual`, `brinkmann4D_degenerate_lift_blowup`, [CompactCoframeInfSup.lean](../03_FORMALIZATION/D0/GRClosure/CompactCoframeInfSup.lean), [vp_track13_compact_infsup_and_condensed.py](../04_CERTIFICATES/vp_track13_compact_infsup_and_condensed.py)), the full compact curved 4D `CoreFamily (Fin 42) (Fin 74)` realization (`compactCurved4D_realization`, `work_of_paid_error_bound`, [CompactCurvedFamily.lean](../03_FORMALIZATION/D0/GRClosure/CompactCurvedFamily.lean), [vp_track14_core_advancement.py](../04_CERTIFICATES/vp_track14_core_advancement.py)), the nonlinear curved 4D EYM Newton–Kantorovich + RAW-216 closure and multi-chart curved Lorentzian atlas gluing (`nonlinear_curved_4d_kantorovich_closure`, `global_lorentzian_metric_gluing`, `curved_lorentzian_atlas_gluing`, [NonlinearCurved4DGR.lean](../03_FORMALIZATION/D0/GRClosure/NonlinearCurved4DGR.lean), [vp_track15_core_closure.py](../04_CERTIFICATES/vp_track15_core_closure.py)), and the exact $\mathrm{Cl}(1,3)$ Dirac–Clifford algebra and $\mathrm{SL}(2,\mathbb{C})\xrightarrow{2:1}\mathrm{SO}^+(1,3)$ orthochronous spin double cover (`sl2c_double_cover_kernel`, `dirac_clifford_anticomm`, [CliffordSpinLorentz.lean](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean), [vp_track16_class_a_bridges.py](../04_CERTIFICATES/vp_track16_class_a_bridges.py)) — is compiled in Lean 4 across 14 modules in `03_FORMALIZATION/D0/GRClosure/` (0 `sorry`), and the projective $\lim^1=0$ covariance gluing and quantitative 4D torus propinquity layer (targeting `ASSUMP-SMOOTH-COVARIANCE` and `ASSUMP-RIEFFEL-GHP`) is compiled in [MittagLefflerCovariance.lean](../03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean), [LightLiquidFunctor.lean](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean), [CoframeCovarianceTower.lean](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean) (`coframeCovTower_lim1_vanishes`, `coframeCov_gluing`, `lorentzian_limit_det_le_neg_sq`), and [TorusSpectralPropinquity.lean](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean) (`torus4_grid_hausdorff_reach`, `lip_leibniz`, `torus4_propinquity_tendsto_zero`). Discharging `GR_closed=false` requires proving the global continuum PDE uniform inf-sup estimate on general smooth 4D Lorentzian manifolds and instantiating the remaining Class-A analytic bridges into `GRFinish.realization`.

## 07.1 Standard reading of finite gravity language

A *line covariance* summarizes variation of a line or edge probe. A *depth* counts applications of a specified refinement. An *archive boundary* depends on the retained subspace and its coupling to the complement. A partial trace additionally requires a subsystem decomposition.

## 07.2 What a finite graph can determine

A proposed path from edge costs to gravity is

$$
\text{edge costs}\longrightarrow\text{distance}
\longrightarrow\text{metric tensor}\longrightarrow
\text{geometric action}\longrightarrow\text{field equations}.
$$

The arrows have different hypotheses. The first is a finite computation on a weighted graph. The second needs regularity and a rule extracting a quadratic form. The
third must identify which action is realized. The last needs all independent variations. Multiplying a distance by a conversion factor cannot supply the missing steps.

A second direction starts from operators on finite algebras. For example, the Fibonacci
approximately finite-dimensional algebra has a candidate seminorm $a\mapsto\|[D_N,a]\|$ in a chosen
representation. `D0-VNEXT-QUANTUM-METRIC-EXTENSION-PASSPORT-001` asks for the hypotheses of a
quantum metric convergence theorem. A spectral comparison by itself leaves the physical source unspecified.

### Distinguish tolerance from equality

At resolution $k$ one may report two numbers as close when $|a_k-b_k|\le\varphi^{-k}$. This relation
is reflexive and symmetric. It fails transitivity even on sequences with entries in $\mathbb Q(\varphi)$. Take

$$
a_k=0,\qquad b_k=\varphi^{-k},\qquad c_k=2\varphi^{-k}.
$$

The first pair and the second pair meet the bound at every level. The outer pair fails at every level. Quotienting by the bound would therefore make equality depend on the chosen representatives.

For Cauchy sequences, agreement in the limit can instead be expressed by $|a_k-b_k|\to0$. The triangle inequality proves transitivity. A uniform
error estimate or a rate of convergence carries additional quantitative information. Keep it in the norm in which later comparisons are made.

### From an edge cost to a distance

On a finite connected undirected graph with positive edge costs $J_k(e)$ define
$$
d_k(u,v)=\min_{\gamma:u\to v}\sum_{e\in\gamma}J_k(e),\qquad
s_k^2(u,v)=d_k(u,v)^2 .
$$

Removing cycles cannot raise cost. There are finitely many simple paths. Reversal gives symmetry and concatenation gives the triangle inequality for $d_k$. Zero costs can identify distinct vertices and directed costs can break symmetry.

### When does a quadratic metric follow?

The square of a path metric need not be a quadratic form. On a square lattice with unit horizontal and vertical steps the path distance from the origin is $|x|+|y|$. For $u=(1,0)$ and $v=(0,1)$ the parallelogram identity would require

$$
d(0,u+v)^2+d(0,u-v)^2=2d(0,u)^2+2d(0,v)^2 .
$$

The sides are eight and four. Refining the same grid with scaled costs preserves this discrepancy at the indicated points. No external catalogue is needed to implement that
graph. A limit with an inner product requires additional structure such as a norm satisfying the parallelogram identity. Obtaining an indefinite spacetime form is a further step.

### How a reference enters a curvature statistic

For a nonempty finite family $\mathcal U_{k,m}$ of connected neighbourhoods on $m$ vertices, compare the lengths of their canonical descriptions.

$$
\mathcal F_{k,m}=\operatorname*{arg\,min}_{U\in\mathcal U_{k,m}}|D_{\min}(U)|.
$$

Finiteness gives at least one minimizer. Two different canonical strings can have the same length. A unique code for each object therefore allows several minimizers. For a reference based on
this prescription one must show either that the relevant value is the same on all minimizers or
that an admissible rule breaks ties. Stability under refinement is an additional assertion.

Given a reference density $\rho^{\rm ref}_{k,m}$, define the edge-density difference

$$
K_k(x)=\rho_k(U_k(x))-\rho^{\rm ref}_{k,m},\qquad
\rho_k(U)=|E(U)|/m.
$$

It measures the change in mean degree, divided by two. Its relation to heat data is precise at first order for an unweighted simple graph with combinatorial Laplacian $L$,

$$
\operatorname{tr}e^{-uL}
=m-2|E|u+\tfrac12\left(\sum_i d_i^2+2|E|\right)u^2+O(u^3).
$$

Indeed $\operatorname{tr}L=\sum_i d_i$ and $\operatorname{tr}L^2$ sums the squares of every matrix entry. The four-vertex path and the three-leaf
star both have three edges. Their values of $\operatorname{tr}L^2$ are 16 and 18. The linear coefficient agrees and the quadratic coefficient differs.

A density defect cannot recover the full heat trace on this class. Calling it curvature in the sense
of a continuum geometry requires a comparison theorem with a specified scaling, reference and norm.

### Which dimension is being measured?

Define a spectral diagnostic for a nonnegative generator by

$$
d_s(u)=-2u\frac{d}{du}\log\operatorname{tr}e^{-uL}.
$$

On a fixed finite connected graph it tends to zero at both ends of the positive $u$-axis. An effective dimension in a scaling window needs a specified
family of operators, a window and a stability estimate. A condition such as $D\ge6$ in a truncation estimate must be checked for the chosen meaning of $D$.

**Growth of histories.** For the full adjacency of $K(9,11,13)$ the constant-vector Rayleigh quotient gives $\rho(A)\ge718/33>\varphi^3$. `D0.Spectral.SceneNativeMultiscaleTower`
proves the numerical comparison (`D0-SCENE-NATIVE-MULTISCALE-TOWER-NOGO-001`). The lower bound need not survive restriction. One induced edge has spectral radius one.

For all walks and for walks without immediate backtracking each incoming edge has at least 20 and 19 possible
continuations respectively. Both exceed $\varphi^3$. At depth two their totals already differ, $15708$ versus $14990$
(`D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001`, `D0-POSTCORE-HISTORY-REFINEMENT-MAXIMALITY-NOGO-001`, `D0.Extensions.SceneHistoryRefinementExtension`). A different refinement needs its own analysis (`PRIM-SCENE-HISTORY-REFINEMENT-RULE`).

### What a pressure comparison predicts

Let $V$ be a declared smooth variable. One model uses $\mathsf P_{\rm fb}=\beta^{-1}\partial_V\log Z_N$ and
$\mathsf P_{\rm cap}=\partial_V E_\partial$. If $V$ is a discrete rank, specify the finite difference instead. These are proposed inputs to the update

$$
\theta_{\rm next}-\theta=\kappa(\mathsf P_{\rm fb}-\mathsf P_{\rm cap}),\qquad\kappa>0.
$$

`D0-LOCAL-PRESSURE-CAPACITY-DYNAMICS-001` proves sign and reversal statements for this rule. Balance preserves the current rate $\theta$. In
particular $\theta=1$ stays at one. Capacity excess reverses a positive rate in one step only when $\kappa(\mathsf P_{\rm cap}-\mathsf P_{\rm fb})>\theta$.

A common density ceiling also permits different densities at two sites. Saturating it everywhere would imply
homogeneity. Saturating only a boundary does not imply bulk saturation (`D0-PACKING-LIMIT-HOMOGENEITY-NOGO-001`).

**Local focusing.** `D0-LOCAL-RAYCHAUDHURI-REPRESENTATION-001` assumes three identifications. Map the scaled pressures to

$$
\kappa\mathsf P_{\rm cap}=\theta^2/3+\mathrm{shear}^2+\mathrm{activeMatter},
\qquad
\kappa\mathsf P_{\rm fb}=\mathrm{vorticity}^2+\mathrm{darkDrive},
$$

and identify the increment with the measured acceleration in these units.
Substitution gives defocusing minus focusing. The physical dictionary is an input.

One net response $d-f$ is invariant under $(d,f)\mapsto(d+g,f+g)$. It cannot determine the two contributions.
Given $f$ independently one recovers $d$ by addition (`D0-NET-RESPONSE-DARK-DECOMPOSITION-NOGO-001`).

**Boundary and cutoff.** For complementary orthogonal projections $P,Q$ and a step $U$, write $X=QUP$.
Then $F=X^\dagger X$ is positive semidefinite with $\ker F=\ker X$. Factoring $X$ through a boundary
space of dimension $b$ gives $\operatorname{rank}F\le b$. The reverse block satisfies the same
argument with $X$ replaced by $PUQ$. This does not specify a thermal spectrum or the entropy per channel.

For $a=|z|\rho(F)<1$ the Neumann series for $(I-zF)^{-1}$ converges. For a positive
semidefinite $F$ of rank $r$ the log determinant tail after order $M\ge0$ obeys

$$
|T_M|\le r\sum_{j>M}a^j/j\le\frac{r\,a^{M+1}}{(M+1)(1-a)} .
$$

Comparing the error with a prescribed tolerance such as $\delta_0^{12}$ is different from establishing convergence. If the upper bound is too large,
the test is inconclusive. A successful scalar bound still leaves the derivatives, constraints and refinement estimates of §07.0 to be justified.

## 07.3 Line covariance and the metric problem

Take real line probes $\ell_i$ on a finite probability space. Their covariance

$$
C_{ij}=\mathbb E[(\ell_i-\mathbb E\ell_i)(\ell_j-\mathbb E\ell_j)]
$$

is symmetric and positive semidefinite. Indeed $a^\top C a=\operatorname{Var}(\sum_i a_i\ell_i)\ge0$. It is positive definite exactly when no nonzero linear combination is constant on the support.

This sign test rules out a direct identification of an ordinary covariance with a Lorentzian metric. A real change of variables
$C\mapsto B^\top C B$ preserves nonnegativity. Even a convergent sequence of such forms on fixed test vectors remains nonnegative.

Covariances can define spatial lengths after treating the kernel. For spacetime we need extra structure, for example a coframe $e$ and a signed form $\eta$
giving $g=e^\top\eta e$. In [the admitted family](#two-old-answers-on-one-clock) the columns are comparisons of origins. [Two-step readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) recover the same signed form.

## 07.4 Causal section and metrological separation

The common causal section in Book 06 uses a single positive tick. In normalized units set

```math
\ell_0^{D0}=1,\qquad \tau_0^{D0}=1,\qquad c_{D0}=1.
```

Equality of the two readings implies the displayed ratio. A maximal
propagation speed would also require a locality bound on the dynamics,
saturation by allowed signals and control
of the ratios under refinement.
Choosing units alone cannot establish any of those properties.

### A clock made of closed paths

Suppose a graph path returns to its starting vertex using steps of maximal
allowed speed. For a path $P$ with $m$ equal step durations
$\Delta t$ the measured period is $\tau(P)=m\Delta t$. In the proposed convention of nine subdivisions per unit interval this gives $m/9$.

Three requirements are distinct.

- A closed walk may return to the same vertex with a different register state.
- Periodicity of the whole record is stable only against perturbations under which the specified return persists.
- A return need not be primitive. Repeating it $q$ times multiplies the period by $q$.

To count cycles one must specify what returns, the equivalences between walks and the class of perturbations. A line without a rest
cycle has no assigned period under this definition. Book 01 §01.9 separately discusses the vanishing defect of the chosen photon line.

### Closure frequency as a candidate matter observable

On a neighbourhood $U_k(x)$ of positive volume choose a finite family of cycles with positive periods and define

$$
\varrho_k(x)=\frac1{\operatorname{Vol}(U_k(x))}
     \sum_{P\in\operatorname{Cycles}(x)}\frac1{\tau(P)} .
$$

For the same count and volume, decreasing one period increases the readout. The units are frequency per volume. Converting into energy density via $h$ or mass density via $h/c^2$ would apply a stated physical dictionary.

**Why the counting rule matters.** If one primitive cycle of period $\tau$ is admitted with every positive repetition, the contribution through repetition $m$ is

$$
\frac1{\tau\operatorname{Vol}(U_k(x))}\sum_{j=1}^m\frac1j .
$$

This diverges as $m$ grows on a graph of fixed size. Counting only primitive returns, imposing a deadline or weighting
histories can change the result. These prescriptions need a reason tied to the actual detector and available time.

There is a further distinction between assigning an energy to a return and deriving inertial or gravitational response.
A response depends on which variables are varied. For example, at fixed cycle set, varying both the volume $V$ and periods gives

$$
d\varrho=-\varrho\,dV/V-V^{-1}\sum_P d\tau(P)/\tau(P)^2 .
$$

A rule for changes of the cycle set is needed at transitions. Section 07.12 compares matter readouts and §07.48 concerns a different, observational mass difference.

### What a neighbour count can test

Section 07.2 defines a computable contrast $K_k$ between two neighbourhoods. A hypothesis $K_k=f(\varrho_k)$ first needs to show
that equal $\varrho_k$ gives equal $K_k$ on the relevant class. Even
imposing $f(0)=0$ allows both $f(x)=a x$ and $f(x)=a x+b x^2$.

The scalar response also loses tensor information. The [Brinkmann examples](../02_REGISTRY/research/A4D_VSI_LOVELOVK_TWO_WITNESS_UNIVERSAL_GR_SYNTHESIS_2026_10_20.md) have vanishing polynomial scalar curvature
invariants even when curvature is nonzero. A scalar match could miss the wave entirely. Parallel
transport or an observable with explicit directions can retain information that scalar contraction removes.

An argument for the field equations must exhibit the physical source and its allowed variations.
The calibration of a scalar coefficient alone cannot restore the missing tensor components.

### SI export and the single-section discipline

For the proposed electron calibration, $h$ in this subsection denotes Planck's constant. Book 03 gives

```math
\tau_0=\frac{h}{38m_ec^2},\qquad
\ell_0=c\tau_0=\frac{h}{38m_ec}.
```

These equations use the external electron mass and the stipulated count 38. The identity
$\ell_0/\tau_0=c$ follows immediately. The
energy unit in the same convention is

```math
\Lambda_{act}=\frac{h}{\tau_0}=38m_ec^2,
```

In a separate **External Unit Convention Map** ([`SICalibrationClosure.lean`](../03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean), not a dynamical closure theorem),
the interface separates `DimensionlessCoreTraces` from `ExternalSICalibration`.
Its function `derive_physical_observables` copies
$H_0,G_N,\Lambda$ from the supplied calibration
and forms a weighted trace combination. Calling it cannot predict those three constants.

The numerical proposal in §07.7 does compute a value for $G_N$ from the electron calibration
and a proposed depth. It must be tested independently of the general interface.

## 07.5 Finite line covariance and spin-2 carrier

Let $\Pi_a\partial$ denote a specified finite difference read along line $a$. With a positive definite weight $G^{-1}$ the response

$$
C_{ab}=\langle\Pi_a\partial,\Pi_b\partial\rangle_{G^{-1}}
$$

is a Gram matrix. Its symmetry is useful for constructing perturbations. A transverse-traceless response would need a background pairing, a propagation covector and a map from fluctuations of $C$ to tensors obeying both constraints.

### Three sums that must be distinguished

The following constructions can coexist. An equality between them would require maps of states, weights and multiplicities.

**Diagram sum.** For a finite family of diagrams with dimensionless scores $A(\Gamma)$ take

$$
\mathcal Z_k=\sum_{\Gamma}\varphi^{-A(\Gamma)}.
$$

**Spectral expression.** A different object uses $Z_{\rm heat}=\operatorname{Tr}e^{-\beta\Delta}$ and $F=(QUP)^\dagger QUP$. The product $Z_{\rm heat}\det(I-zF)^{-1}$ has a log equal to
$\log Z_{\rm heat}-\log\det(I-zF)$. In Book 03 §03.25 the factor $\beta^{-1}$ multiplies only $\log Z_{\rm heat}$. To exponentiate that full action one needs $Z_{\rm heat}^{1/\beta}\det(I-zF)^{-1}$.

An internal loop in a diagram may be mapped to a cycle in a record. Such a correspondence has to preserve the weight and the work of carrying the record. Equality of a few final responses leaves the cost of performing a comparison undetermined.

**Geometry sum.** If refinement produces a finite set $\mathfrak G_k$ of weighted graphs, one can also form

$$
\mathcal Z_k^{\rm QG}=\sum_{(G,J)\in\mathfrak G_k}\varphi^{-A(G,J)} .
$$

Specify the treatment of relabellings before counting. A sum over graphs still depends on the generation rule and action. A derivation of a TT covariance or a gravitational source from this sum remains open.

### A finite TT mode

`D0.Geometry.finite_spin2_tt_carrier_closed` returns the symmetry, zero trace and transversality supplied by a `FiniteTTMode`. For the concrete choices and the dimension of the image see §§07.35–07.39.

## 07.6 Geometric heat trace and Einstein interface

For a fixed finite self-adjoint matrix $\Delta$ the heat trace is entire in $u$ and has value $\dim\Delta$ at $u=0$,
where the dimension refers to the space on which it acts. This immediately distinguishes it from the next formula.

For the positive scalar Laplacian on a smooth compact four-dimensional **Riemannian** manifold
without boundary the [heat kernel expansion, §4.1](https://arxiv.org/pdf/hep-th/0306138#page=35) gives

$$
\operatorname{Tr}e^{-u\Delta_g}\sim(4\pi u)^{-2}
\int_M \bigl(1+uR/6+O(u^2)\bigr)\,d\operatorname{vol}_g\quad (u\downarrow0).
$$

A different bundle, lower-order term or boundary condition can change the coefficients. The finite approximation needs a
controlled relation between mesh size and heat time. Taking $u\to0$ at one fixed matrix cannot produce the displayed pole.

The Lorentzian target, in units $c=1$, contains the term

$$
S_{\rm EH}=\frac1{16\pi G}\int_M R\sqrt{-\det g}\,d^4x .
$$

To infer it from the finite action one must justify the metric signature, coefficient, boundary terms and the limit of variations, including matter and the feedback term. Even a
converging sequence of scalar action values can have nonconvergent derivatives. For instance $h\sin(x/h)$ tends uniformly to zero while its derivative at zero is one for every $h>0$.

## 07.6a Heat traces on a tiling hull

A tiling hull supplies a family of configurations. To define a trace specify the representation, operator and measure, with a normalization such as trace per unit volume if needed. The weight identities of `D0.Claims.KTheoryGapModule` do not construct this operator or a smooth metric.

For a concrete finite calculation see §07.41. The question for §07.0 is whether the heat derivative there is the one paid for by the physical execution.

## 07.7 A depth proposal and its Newton comparison

*Status: Frozen empirical cross-reference (bridge calibration; `05_EXPERIMENTS/`).*

**BRIDGE-CALIBRATION.** The electron scale and proposed depth fix the length used here. This calculation gives no independent prediction of $G_N$. The offset is $-28.46$ reference standard uncertainties. No model uncertainty has been assigned.

Let $V_i$ denote a part size, and use $|\Omega_8|=8$ and $\delta_0=(\sqrt5-2)/2$. The depth proposal is

$$
D_L=|\Omega_8|\varphi^{V_9 V_{11}}\left(1+\frac{\delta_0}{V_{13}}\right)
    =8\varphi^{99}\left(1+\frac{\delta_0}{13}\right).
$$

The exponent counts ordered pairs from the specified parts. The
numerical rule additionally assumes that this count is a number of
successive scale factors and that the terminal part supplies the
correction. Choosing and justifying these operations matters (§07.22).

On the calibration of §07.4 set

$$
\ell_P^{\rm D0}=\ell_0/D_L,\qquad G_N^{\rm D0}=c^3(\ell_P^{\rm D0})^2/\hbar .
$$

**Numerical check.** Using the [2022 CODATA adjustment](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) for $m_e=9.1093837139\times10^{-31}$ kg and $\hbar=h/(2\pi)$ gives

| Quantity | Result |
|---|---|
| $D_L$ | $3.95177101285\times10^{21}$ |
| $\ell_0$ | $6.38502693521\times10^{-14}$ m |
| $\ell_P^{\rm D0}$ | $1.61573808666\times10^{-35}$ m |
| $G_N^{\rm D0}$ | $6.67003130983\times10^{-11}$ m³ kg⁻¹ s⁻² |
| Reference $G$ | $6.67430(15)\times10^{-11}$ m³ kg⁻¹ s⁻² |

The difference is $-0.063957\%$. It passes the original coarse $0.1\%$ check in
`vp_single_section_gravity_completion.py`. The difference is also $-28.46$ times the
quoted standard uncertainty of the reference. This ratio describes the discrepancy. A
statistical test of a model with uncertain inputs would require its own error budget.

The Planck length is calculated from $G$ in the reference system, so comparisons with the length and $G$ reuse
the same information. The calibration here makes the two proposed outputs algebraically dependent as well.

**Sensitivity.** Changing the exponent by $m$ multiplies $G_N^{\rm D0}$ by $\varphi^{-2m}$
at fixed calibration. Rescaling the adopted energy unit by a factor $s$ multiplies it by
$s^{-2}$. Fitting either after comparison would use the reference as an input. This test leaves
the source and the equations of §07.0 independent of the numerical agreement criterion.

## 07.8 A separate area normalization

A finite probe model introduces the coefficients

$$
\beta_{\rm area}=\frac{3}{640\pi^2|E|\varphi^4},\qquad
G_{\rm runtime}=\frac1{16\pi\kappa_B\beta_{\rm area}}.
$$

Here $|E|=359$ and $\kappa_B$ is a normalization in the model. Relating $G_{\rm runtime}$ to the SI
value in §07.7 would require a rule for lengths, action and the variation with respect to the same metric.

The entropy ansatz

$$
S_{\rm D0}(R)=\tfrac14\beta_{\rm area}R^2
$$

uses $R$ in the declared units. It gives $dS_{\rm D0}/dR=\beta_{\rm area}R/2$. To obtain
temperature one also needs an energy. For example, if $E(R)=aR$ and $T=dE/dS$ then

$$
T(R)=2a/(\beta_{\rm area}R).
$$

The inverse radius behaviour depends on the energy assumption. If energy were proportional
to $R^2$ instead, the same entropy formula would give a constant temperature.

## 07.9 Boundary, horizon and retained information

A finite detector can run out of available channels. Let $\sigma(R)$
denote fractional occupancy. The limit $\sigma\to1$ by itself imposes no
cost law. For example, for $0\le\sigma<1$ the costs $\sigma$ and
$\sigma/(1-\sigma)$ are both increasing. Only the second diverges at saturation.

To interpret a boundary as a halt, specify the task that still requires a new channel, the admissible alternative encodings and
why the actual cost must diverge. To identify a spacetime horizon one must also control causal access to future observations.

For a retained sector $\mathcal H_R$ and complement $\mathcal H_N$ the block

$$
Y:\mathcal H_R\longrightarrow\mathcal H_N
$$

can move amplitude outside the readout. The full system may still be reversible. As a simple test take a swap between
two equal spaces. A state supported on the first moves entirely to the second. The next swap restores it exactly.

Book 06 distinguishes the medium split from the observer window. Any statement about
loss must name the allowed later tests and the operations they can actually perform.

## 07.10 A proposed threshold for higher curvature

For $L>0$ compare a squared scale ratio
with the resolution used in the proposal,

$$
\eta_{\rm HC}(L)=\left(\frac{\ell_P^{\rm D0}}{L}\right)^2,
\qquad \mathcal I_{12}=\delta_0^{12}.
$$

For $\ell_P^{\rm D0},\delta_0>0$ monotonicity gives

$$
\eta_{\rm HC}(L)<\mathcal I_{12}
\quad\Longleftrightarrow\quad
L>L_{\rm cut}=\ell_P^{\rm D0}/\delta_0^6 .
$$

Equality at the boundary fails the strict inequality.
See §07.19.3 for the values in the units of §07.7.

Using this criterion for actual suppression requires a relation between
the operator error and the scale ratio, with coefficients and the
norm of the physical comparison specified. A large error in a direction
invisible to the detector can still affect a separate field equation.

### 07.10.1 Isotropy at second order

Let $\mu$ be an invariant probability measure on a configuration space $\mathcal X$. Suppose a group acts orthogonally on
$\mathbb R^3$ by $R_g$ and a measurable direction map $u:\mathcal X\to S^2$ satisfies $u(gx)=R_g u(x)$. Define

$$
\Sigma=\int_{\mathcal X}u(x)u(x)^\top\,d\mu(x).
$$

Invariance and equivariance give $R_g\Sigma R_g^\top=\Sigma$. Since $R_g$ is orthogonal, each eigenspace of the real
symmetric $\Sigma$ is invariant. **If the representation is irreducible**, there is only one eigenvalue. Its value follows from

$$
\operatorname{Tr}\Sigma=\int\|u(x)\|^2\,d\mu(x)=1,
\qquad \Sigma=I_3/3.
$$

Neither uniqueness of the measure nor ergodicity is needed for this
calculation. A sign symmetry can cancel odd moments while leaving
different variances along the three axes. To apply the result one needs
the physical directions, invariant law and irreducible action on them.

**A fourth-order test.** Assign mass $1/6$ to each signed coordinate axis. Signed permutations preserve this law, and
coordinate sign flips and permutations leave no proper nonzero invariant subspace. The second moment is $I_3/3$, yet

$$
\int (v^\top u)^4\,d\mu=\tfrac13\sum_{i=1}^3 v_i^4 .
$$

This gives $1/3$ on an axis and $1/9$ on the unit diagonal. The quadratic
conclusion thus leaves orientation dependence at fourth order.

`vp_d0_tiling_hull.py` checks finite windows of one rotation sequence. `vp_gap_labeling_d0_tiling_hull.py` and
`vp_galois_lorentz_signature.py` address other properties. None establishes the required physical group action.

### 07.10.2 Which coefficient is bounded?

For the complete tripartite graph with parts $9,11,13$, there are $33$ vertices and $9\cdot11+9\cdot13+11\cdot13=359$
edges. Squaring the size of the four-letter alphabet gives $16$. This explains the arithmetic of a proposed ceiling

$$
|c_4|\ \stackrel{?}{\le}\ \frac{16\cdot359}{33}\delta_0^{12}
\approx 1.273\times10^{-9}.
$$

To prove the inequality one would have to define the fourth-order term in the action and estimate it. Rescaling such a term changes its coefficient without changing the edge count or alphabet.

A different bound is available in `D0-GEOM-HIGHER-CURVATURE-FLOOR-BOUND-001`. If the entries of an
$N$-dimensional weighted Laplacian are bounded in magnitude by $B/m$ for density floor $m>0$, then

$$
\left|\operatorname{Tr} L_\rho^k\right|\le N^{k+1}(B/m)^k.
$$

`vp_spectral_action_eh_coefficient.py` checks powers three through five on a triangle. The bound
depends on size, entry scale and floor. Applying it along a refinement requires control of all three.

### 07.10.3 What a projection forgets

The proposed map $Y$ from twelve dimensions to four has been associated with six binary choices. These are two different counts.

For a surjective linear map $Y:\mathbb R^{12}\to\mathbb R^4$ rank–nullity gives

$$
\dim\ker Y=12-4=8.
$$

A fibre over each output is an affine space of that dimension. Its cardinality is
infinite. Over the binary field the analogous linear map has $2^8$ preimages per output.

A count of $2^6=64$ requires six independent binary choices with all patterns
realized and distinguished. This could follow from a specified code or a
quotient of the hidden states. For instance two independent binary constraints
on eight free bits would leave six. Such constraints would have to be derived.

Until the encoding, equivalence relation and allowed patterns are specified, the dimension change supplies no multiplier for gravity.

## 07.11 Finite phase and Newton calibration

Compare the cycle convention of Book 04 §04.6.π with the usual radian angle. In the convention

$$
\pi_0=\tfrac65\varphi^2
$$

the unwrapped phase difference after $N$ cycles is

$$
\Delta\Phi_N=2N(\pi_0-\pi).
$$

A readout modulo $2\pi$ would additionally identify phase differences separated by full turns.
A comparison of holonomies requires the same transport, orientation and angle convention.

The depth rule of §07.7 contains no additional phase correction.
Choosing an exponent of $\pi_0/\pi$ after looking at $G_N$ would change
the model and use the comparison as calibration. Any new proposal would
need a reason in the transport law and a fresh independent test.

## 07.12 From cycle frequency to a possible matter observable

### A density of closures

On a refinement level $k$, suppose we can identify a finite set of stable cycles of the fastest transitions through
$x$. Write $\tau(P)>0$ for a period measured in ticks and let $U_k$ have positive volume. The proposal is

$$
\varrho_k(x)=
\frac1{\operatorname{Vol}(U_k)}
\sum_{P\in\operatorname{Cycles}(x)}\frac1{\tau(P)} .
$$

A period-three cycle contributes $1/(3\operatorname{Vol}(U_k))$. The formula depends on whether cyclic shifts, reversed cycles and
repetitions are counted separately. For example, counting each of three starting points on the same triangle would triple this answer.

This is a rate per volume. A rest frequency on a single cycle, a spectral gap of an operator and a gravitational source have different
definitions. Their relation would require a choice of units, dynamics and coupling to the metric. In particular the dispersion relation

$$
E^2-|\mathbf p|^2=\omega_0^2
$$

in natural units uses angular frequency. For a cycle with ordinary frequency $1/\tau$ the corresponding angular
frequency is $2\pi/\tau$ in the radian convention. One must fix that convention before comparing energies.

The prohibition on an obligatory external catalogue alone cannot establish uniqueness. For instance a count per unit volume with each cycle
weighted by $\tau^{-2}$ also uses only internal data. The dependence of
the measured response on period must decide between such observables.

### A dimensionless factor

In the boundary calculation of Book 04 use

$$
q_{\rm mass}=(1+\delta_0^3)^{-1},\qquad q_{\rm exact}=q_{\rm mass}q_{\rm res}.
$$

At fixed $\delta_0$ the first factor is constant. Changing a set of cycles or a volume can change $\varrho_k$ while leaving
this factor fixed. An identification would have to supply a normalization and explain which quantities are held fixed.

For an application to §07.0 the needed object is the variation of the
matter price on the same execution. In particular, if a residual is
a function of the fields, its derivative also enters the source. The
scalar discrepancy in a comparison of $G$ gives no such derivative.

For the particle models see Book 04. The proposed identifications of mixing, meson and dark-energy
observables with gap labels remain open. The admissible uses of a finite certificate are summarized in Book 05.

## 07.13 Einstein limit

A model may assign one sign to a time direction and the opposite sign to three spatial directions.
This specifies a Lorentzian form. The geometric action sought in that interpretation includes

$$
S_{\rm D0}^{\rm geom}\ \longrightarrow\
\frac1{16\pi G_N}\int R\sqrt{-\det g}\,d^4x .
$$

The coefficient depends on units and curvature convention. An action limit also
requires a measure, the other surviving terms and treatment of the boundary.

The conditional result of §07.0 concerns normalized equations and recovery of solutions. Identifying the action itself, including terms with
vanishing bulk variation, is a different question. Exact solutions in a configured family give useful tests for any proposed physical identification.

## 07.14 Cosmology and the archive pressure

Let $\Pi_N$ be the orthogonal projector onto the sector of dimension
30 in the 33-dimensional model of Book 06. Consider the operator

$$
\mathsf P_{\rm archive}^{\rm D0}
=-\frac{\delta_0^8}{30}\Pi_N .
$$

Its two eigenvalues are zero on the three-dimensional complement
and $-\delta_0^8/30$ on the image of the projector. Hence

$$
\operatorname{Tr}\mathsf P_{\rm archive}^{\rm D0}=-\delta_0^8.
$$

The average over the image is smaller in magnitude by a
factor of 30. An average over the whole space would instead
divide the trace by 33. If the operator is used as an
observable, the choice between total and average matters.

The exponent and normalization are part of the definition. To
identify this with pressure one still needs a relation to work
under a volume change or the spatial components of the same stress
tensor. The sign of a trace alone cannot supply that relation.

Book 08 addresses the transfer to a cosmological prediction, a survey window and external
comparisons. These use additional assumptions about clocks, the background and the
measured quantities. Keep the proposed operator fixed when testing its predictions.
Choosing it from the observed residual would make that observation an input to the model.

## 07.15 Tests for a gravity derivation

Ask the following questions in order.

1. **Geometry.** Which operation determines the finite form, its signature and scale?
  A positive covariance and a signed form have different domains of application.
2. **Source.** For a fixed preparation and identical allowed future tests, does dropping an old
  address or changing a reference affect a required answer? If so, which physical operation pays for it?
3. **Price.** Is all work counted once on the same history? Does
  the variation include the response of each internal quantity?
4. **Equations.** Can every independent field change be tested or lifted? Which boundary data are held fixed?
5. **Refinement.** Do the gain, norms and errors give convergence and recovery
  for the claimed class? What happens to the finite detector threshold?
6. **Calibration.** Were the depth, phase, residual and conversion
  to SI fixed before looking at $G$ or at the survey data?

The first failed implication sets the scope of the result.
For example, a stable heat coefficient on a chosen graph can
still be reported as a spectral calculation when the physical
source is missing. It cannot settle the second question.

For a direct check on the accepted family, compare [the actual two-step displacements](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) with the price.
The [counterexample with a hidden internal vector](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py) shows why the comparison still needs the independent link equations.

## 07.16 Finding the evidence

Use the [claim registry](../02_REGISTRY/claims.csv) for the current release decisions. Three entries in the earlier gravity table are current identifiers.

| Claim | Evidence to read |
|---|---|
| `D0-METRO-002` | Book 03 and the calibration calculation for one action scale |
| `D0-GRAV-002` | The numerical comparison at a prescribed depth in §07.7 |
| `D0-COSMO-003` | The transfer model in Book 08 |

The [alias list](../02_REGISTRY/aliases.csv) also preserves the following historical references for searching older texts. They have no independent release status.

| Earlier topic | Search labels |
|---|---|
| Measurement and scales | `D0-FOUND-003`, `D0-MATH-001`, `D0-METRO-001` |
| Residual, entropy and phase | `D0-BOUND-001`, `D0-THERMO-001`, `D0-PI0-001` |
| Geometry | `D0-CARRIER-002`, `D0-GRAV-001`, `D0-GRAV-003` |
| Cosmology | `D0-COSMO-001`, `D0-COSMO-004`, `D0-COSMO-005` |

In particular `D0-RESOLUTION-EXACT` was a label for a kind of calculation. A reader needing a physical
application should check the hypotheses of the individual result and the application recorded in the assembly.

## 07.17 Where the inputs are defined

| Question | Book |
|---|---|
| Which finite scene and which return assumptions? | 01–02 |
| What are the action scale and price? | 03 |
| What are the proposed matter observables? | 04 |
| What conclusion does a check support? | 05 |
| What remains accessible after an update? | 06 |
| What geometry and equations follow? | 07 |
| How is a survey observable constructed? | 08 |

## 07.18 How to test a continuum interpretation

A finite heat trace, covariance or tensor can suggest a continuum
description. There are two distinct questions about that description.

**Which terms survive?** Suppose an effective action is
organized by the number of derivatives and a retained
comparison measures the difference from its leading term. In a fixed norm write the observable variation as

$$
F_L=F_L^{(2)}+E_L .
$$

One way to use the threshold in §07.10 would be to establish a bound of the form

$$
\|E_L\|\le C\left(\ell_P^{\rm D0}/L\right)^2
$$

in the chosen dimensionless units. Then $L>\sqrt C\,L_{\rm cut}$
suffices for $\|E_L\|<\mathcal I_{12}$ when $C>0$. The proposed
threshold itself corresponds to taking $C=1$. A different normalization
or a factor growing with refinement changes this conclusion.

A small value for one trace gives a bound on only one
functional. For example a diagonal perturbation with diagonal
$(1,-1)$ has zero trace and unit operator norm. Trace control
would need a separate argument to control the full source.

**Which equation remains?** Symmetry and a conservation identity constrain the form of a candidate tensor.
They leave choices. For a metric connection, adding $\Lambda g$ with constant $\Lambda$ to a symmetric
divergence-free tensor preserves both properties. Multiplication by a constant also preserves them. A
zero-background condition, derivative restrictions and a normalization can therefore carry essential information.

**Status: `INTERFACE-STUB` (excluded from `Proof Spine`).** [MacroEinsteinInterface](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean)
merely repackages fields of a caller-supplied witness. Its output field `higherCurvatureCut`
is set to `M.secondOrder`. The field `ttStressCoupling` is set to `M.finiteCutCompatible`.
The names in the output record do not provide an estimate on $E_L$ or a physical coupling.

The relevant test for the actual source is the equality of
covectors on all physical variations after the stated transport. A
term invisible on one solution can be visible on nearby probes.
This explains the need for the error and lift estimates in §07.0.

For a model where the error estimate fails, one can still use the finite operator directly.
Failure of the estimate gives no prediction of a new interaction and no value for its coupling.

## 07.19 Reproducing the scale calculations

### 07.19.1 Separating the inputs

The [numerical calculation](../04_CERTIFICATES/vp_single_section_gravity_completion.py) in §07.7 can be
reproduced in three steps. Keep the dimensionless
depth distinct from the dimension of a vector space.

1. Form the exponent $n=9\cdot11$ and set $D_L=8\varphi^n(1+\delta_0/13)$.
2. Use $\ell_0=h/(38m_ec)$ from the single scale
  convention in Book 03. Then $\ell_P^{\rm D0}=\ell_0/D_L$.
3. Use $\hbar=h/(2\pi)$ and compute $G_N^{\rm D0}=c^3(\ell_P^{\rm D0})^2/\hbar$.

Combining the equations gives an independent check of the units,

$$
G_N^{\rm D0}=\frac{2\pi h c}{38^2m_e^2D_L^2}.
$$

Here $h$ in the numerator denotes Planck's constant.
It is unrelated to the refinement spacing in §07.0.
Since $hc$ has units $\mathrm{kg\,m^3\,s^{-2}}$,
division by a squared mass gives the required SI unit.

A calculation that starts with the reference value of $G$ can invert the same equations,

$$
D_{\rm ref}=\frac{\sqrt{2\pi h c/G}}{38 m_e}.
$$

This is a useful diagnostic of the fractional change
needed to match the reference. It would be circular
to use $D_{\rm ref}$ to choose a formula for $D_L$ and
then claim the original $G$ as an independent check.

The depth proposal and the physical origin of the comparison operation are also
logically distinct. An exact match to the reference would still leave the
issue of the field variation in §07.0. Conversely a successful derivation of an
equation would need a separate calibration to test its dimensional coefficient.

### 07.19.2 Phase sensitivity

For an independently specified change in terminal transmission, replace $13$ in the correction factor by $r>0$. The ratio of the two Newton outputs would then be

$$
\frac{G(r)}{G(13)}
=\left(\frac{1+\delta_0/13}{1+\delta_0/r}\right)^2 .
$$

This expression isolates the proposed terminal correction. It varies even though the number of active
pairs stays fixed. Comparing nearby denominators cannot establish that only one transport law is possible.

The phase accumulated around a loop (§07.11) is a separate observable. Identifying that phase with a change of the length scale requires a transport equation.

### 07.19.3 Higher-curvature threshold in SI

For $\delta_0=(\sqrt5-2)/2$ and the same electron
calibration, the proposed criterion of §07.10 gives

| Quantity | Value |
|---|---|
| $\mathcal I_{12}$ | $7.31282200941\times10^{-12}$ |
| $L_{\rm cut}$ | $5.97487000645\times10^{-30}$ m |
| $\eta_{\rm HC}(L_{\rm cut})$ | $\mathcal I_{12}$ |

For a direct check, change the length by a factor
of two on either side of the boundary. Then

$$
\eta_{\rm HC}(L_{\rm cut}/2)=4\mathcal I_{12},\qquad
\eta_{\rm HC}(2L_{\rm cut})=\mathcal I_{12}/4.
$$

The script checks both inequalities and the equality to
numerical tolerance. In a program, compare the lengths directly
to implement the strict cutoff at the boundary. Two separately
rounded powers can otherwise disagree about equality.

This calculation uses a proposed length and a definition of resolution.
There is no independent experimental observation of the transition in this
calculation. To decide whether a particular higher-order term can be
ignored one still needs the bound in
the units of the observable (§07.18).

## 07.20 The line index and the depth

The line model uses two specified sets of labels, $V_9$ and $V_{11}$. A covariance table with one entry for each ordered pair has

$$
n_{\rm pair}=|V_9\times V_{11}|=99
$$

positions. A covariance matrix between two vector-valued variables of dimensions nine and eleven
also has this shape. It can have rank at most nine. Counting positions does not measure its rank.

The same table can be filled by a parallel update or by a sequence of scalar operations. A physical explanation
for $\varphi^{99}$ must show which operations are successive and which change scale. The table specifies neither.

Use $n_{\rm pair}$ for the count and $D_L$ for the full multiplier in §07.7. They have different numerical values and different roles.

## 07.21 Boundary counts and the proposed area law

Dividing $A_{\rm D0}$ oriented elementary units into independent groups of four gives $A_{\rm D0}/4$ groups. This assumes a partition, a unit of capacity per group
and divisibility by four. A four-letter alphabet can also encode two binary digits per letter. The alphabet by itself does not specify the entropy of a boundary state.

**Cut proposal.** Distinguish the capacity of one chosen cut, the minimum capacity
for given terminals and the entropy of a reduced state. On the four-vertex example in
`vp_finite_mincut_holographic_entropy.py`, the specified cut has capacity four. For the original
source and sink the minimum is zero. The graph differs from the scene $K(9,11,13)$. See §07.40.

**Colour proposal.** The three parts of the scene give a proper colouring
with three colours. Choosing a vertex from each part gives a triangle, which requires
three. Hence the exact chromatic number is three (`D0-SCENE-CHROMATIC-THREE-NOGO-001`).
An upper bound of four for a planar map cannot force a minimum of four on this scene.

**Conditional value.** The calculation in `vp_black_hole_capacity_a4_witness.py` uses the four-role normalization to obtain

$$
S_{\rm D0}^{\rm BH}=A_{\rm D0}/4 .
$$

The relation to horizon entropy requires a map from geometric area to independent states, the logarithm convention and a physical
account of the accessible sector. A comparison with alternative divisors tests the normalization after it has been supplied.

## 07.22 Which choice produces 99?

With $\dim\mathcal H_j=j$ the proposed line space is

$$
\mathcal H_{\rm line}=\mathcal H_9\otimes\mathcal H_{11}.
$$

A product basis gives exactly 99 vectors. The same construction for the other pairs gives 117 and 143. The
certificate `vp_phi99_depth_forcing.py` checks these three products and excludes 98 and 100 within this list.

If the terminal sector is specified to be $V_{13}$ and the other two sectors both enter exactly
once, the product is unique. The choice of sectors and of a tensor product carries that conclusion.

A further rule is needed to turn a basis size into the exponent of a scale transformation. For example a single application of $\varphi I$
on this space has operator norm $\varphi$ and determinant $\varphi^{99}$.
A measured length would have to depend on the appropriate quantity.

## 07.23 Return windows and residue counts

The finite unfolding in Book 01 keeps an ordered registration and a residue class. A change of generator of the
cyclic group of size $q$ is multiplication by a unit. The number of these changes is Euler's totient $\varphi_E(q)$.

For the terminal convention set

$$
q_T=4\cdot11=44,\qquad m_T=4+3=7.
$$

A vertex in the part of size 13 has degree $d_{13}=9+11=20$. The unit count agrees with this degree,

$$
|(\mathbb Z/44)^\times|
=44(1-1/2)(1-1/11)=20 .
$$

This is `D0-WINDOW44-TOTIENT-M1-001`, checked by `vp_window44_totient_m1.py`. For the group decomposition see
`D0-WINDOW44-GROUP-SPECTRUM-001`. The neighbouring moduli 43 and 45 have 42 and 24 units. The value 20 also occurs for 25.

The choice to read all units is consequential. The square units are an intrinsic
subset of size five, preserved by every automorphism of the unit group.
Selecting this subset would also require no external naming catalogue. A task that
requires *every* change of cyclic generator would distinguish the two rules.

For the electroweak convention define the pair

$$
q_{\rm EW}=2\cdot5(2\cdot33+5)=710,\qquad
m_{\rm EW}=5d_{13}+13=113 .
$$

The ratio is close to a full turn in radians. The two useful error measures differ,

$$
|710/113-2\pi|\simeq5.34\times10^{-7},\qquad
|710-113\cdot2\pi|\simeq6.03\times10^{-5}.
$$

**Least denominator.** A ratio $q/m$ with $m>0$ and error below $10^{-6}$ beats $377/60$, whose error exceeds $10^{-4}$. Any improvement on $377/60$ lies strictly between $333/53$ and $377/60$. Thus $a=53q-333m$ and $b=377m-60q$ are positive integers.
Since $53\cdot377-60\cdot333=1$, we have $m=60a+53b\ge113$ and $q=377a+333b$. Equality requires $a=b=1$ and gives $q=710$. See the [proof](../03_FORMALIZATION/D0/Geometry/PhaseReturnBranchCount.lean) and the [rational check](../04_CERTIFICATES/vp_ew_window_forcing.py) (`D0-EW-WINDOW-FORCING-001`).

The totient alone cannot choose this numerator. The alternatives $355$ and $568$ also have 280 units ([check](../04_CERTIFICATES/vp_v1143_forced_return_windows_capacity.py)). They omit the orientation factor or use four labels instead of five.
The physical choice of a phase and tolerance remains open. The irrational rotation in §07.25 uses a different phase.

## 07.24 When a branch count gives a depth

The two moduli give the following counts.

| Window | Factorization | Number of units |
|---|---|---|
| $44$ | $2^2\cdot11$ | $20$ |
| $710$ | $2\cdot5\cdot71$ | $280$ |

If the second set of units splits into eight equal sectors, each sector has $280/8=35$ members. The equal partition
is additional information. Divisibility supplies a possible
size but no distinguished partition of physical records.

In particular, if the proposed partition is into cosets, one needs a subgroup of
order 35 and a reason to use its cosets. Here the group of units is a product of
cyclic groups of orders four and seventy. Its elements of odd order form just such
a subgroup. This gives an intrinsic mathematical partition into eight classes.

The unresolved interpretation is why these eight classes correspond to the eight signed roles of the readout, and
why the count *within* a class measures successive radial
operations. Book 04 treats the particle readout separately.

## 07.25 Irrational rotation and finite return

In the rotation $x\mapsto x+\alpha\bmod1$ with $\alpha=\varphi^{-2}$, a positive period $m$ would imply
$m\alpha\in\mathbb Z$. This contradicts irrationality. At finite resolution, near returns are possible.

The residue $n\bmod q$ has a different property. It repeats after $q$ steps for *every* positive
integer $q$. Observing such repetition after imposing a quotient cannot select 44 or 710.

For the statements involving the rotation, return counts and the combined predicate see the following Lean modules.

- `D0.Geometry.HurwitzRigidPhaseGenerator`
- `D0.Geometry.PhaseReturnBranchCount`
- `D0.Geometry.PhaseUnfoldingQuasicrystal`

The finite rotation word used for the tiling test in §07.10.1
uses the complementary frequency $\varphi^{-1}=1-\alpha$.
Its prefix checks return windows. A proof about an infinite
symbolic readout would also have to specify its partition.

## 07.26 Graph distance, signature and the smooth limit

The four matrices in `D0-CARRIER-003` satisfy $\{\gamma^\mu,\gamma^\nu\}=2\eta^{\mu\nu}I$ with the chosen convention $\eta=\operatorname{diag}(1,-1,-1,-1)$. The role count alone leaves the choice of sign open. The following distance calculation is positive.

Give each unit edge $(i,j)$ a two-dimensional block with $D$ the endpoint swap and $f$ acting by $\operatorname{diag}(f_i,f_j)$. Taking their direct sums gives

$$
\|[D,f]\|=\max_{i\sim j}|f_i-f_j|.
$$

Telescoping along a shortest path bounds $|f_p-f_q|$ by the graph distance on this unit ball. The function $f_x=d(p,x)$ attains equality (`D0-CONNES-DISTANCE-GEODESIC-001`). On the path of three vertices, using vertex adjacency for $D$ instead gives norm $\sqrt2$ for $f=(0,1,2)$, versus one with edge blocks. No clock enters this calculation.

`D0-IM-003` supplies a semigroup identity. `D0-SMOOTH-001` assumes compatibility, nondegeneracy, heat convergence, a four-dimensional Weyl law and signature. The [flat heat limit](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral1-what-converges-under-fresh-sampling) covers the specified periodic differences. The smooth interpretation in `D0-SMOOTH-MANIFOLD-PASSPORT-001` also needs the following two steps.

- `D0-RIEFFEL-GHP-CONTINUUM-OWNER-001` requires a specified convergence claim (`ASSUMP-RIEFFEL-GHP`).
- `D0-CONNES-RECONSTRUCTION-OWNER-001` requires the hypotheses of reconstruction on the limit (`ASSUMP-CONNES-RECONSTRUCTION`).

`vp_smooth_manifold_passport.py` checks registration and wording under `D0-BRIDGE-COMPRESSION-001`. See §07.52 for the remaining gap.

## 07.27 Three different Laplacians

| Operator | Null mode | Use |
|---|---|---|
| Diagonal entries $x.\mathrm{val}$ | First basis vector | `D0-ARCHIVE-LAPLACIAN-001`, lift and positivity checks |
| Unit cycle $L_N$ for $N\ge3$ | Constant vector | Dirichlet energy and seam calculation |
| Product of four cycles with each factor scaled by $N^2$ | Constant vector | Approximation on a flat unit torus |

The diagonal operator sends the constant one to the vector of indices. A second distinction concerns distance. At displacement $(1/4,1/4,0,0)$, $\ell^1$ gives $1/2$ while $\ell^2$ gives $\sqrt{1/8}$ (`D0-ARCHIVE-HODGE-DIRAC-EUCLIDEAN-METRIC-MISMATCH-NOGO-001`). For scalar point multiplication, the [finite Hodge/CAR calculation](../02_REGISTRY/research/A4D_NATIVE_HODGE_CONNES_METRIC.md) gives the Euclidean product of circle distances. The distance theorem is analytic. Lean checks the operator identities.

## 07.28 Compatibility of quadratic forms

Let $Bf=(f_0,\ldots,f_{N-1},f_0)$ and use the simple cycle with $N=n+2$. For $N\ge3$ the extra edge has zero difference, so $B^\top L_{N+1}B=L_N$. At $N=2$ the triangle counts the original difference twice and gives $2L_2$. Replacing $L_N$ by $N^2 L_N$ multiplies each factor by $((N+1)/N)^2$ (`D0-ARCHIVE-METRIC-LAPLACIAN-SCALE-OWNER-001`).

`D0-ARCHIVE-LAPLACIAN-RG` proves both energy factors. The lift fails to intertwine the two operators at every level.

## 07.29 The seam in one and four dimensions

For $N\ge3$, the only nonzero rows of $C=L_{N+1}B-BL_N$ return $f_{N-1}-f_0$ and $f_1-f_0$. They are
independent. Hence $(\operatorname{rank}C,\|C\|_{\rm HS}^2,\langle C,B\rangle)=(2,4,-2)$. At $N=2$ only the middle
row survives, returning $f_1-f_0$. The triple is $(1,2,1)$. Independent relabellings preserve the norm
(`D0-ARCHIVE-SEAM-CANONICITY-001`). Starting at $n=0$,
the first $m+1$ squared norms therefore sum to $2+4m$.

In four dimensions, each term in the commutator replaces one factor of $B^{\otimes4}$ by
$C$. Write $b=\|B\|_{\rm HS}^2=N+1$. The four squares and twelve ordered cross terms give

$$
\|C^{(4)}\|_{\rm HS}^2=4\|C\|_{\rm HS}^2 b^3+12\langle C,B\rangle^2 b^2=\begin{cases}324&N=2,\\16(N+1)^2(N+4)&N\ge3.\end{cases}
$$

Counting the two-vertex edge twice gives 864 instead of 324 (`D0-ARCHIVE-SEAM-CURVATURE-SCOPE-001`). In a pullback the other three factors contribute
$B^\top B$ each. The diagonal ratios at the all-zero and all-one sites differ by $2^3$, ruling out any common scalar (`D0-ARCHIVE-1D-TO-4D-RG-LIFT-NOGO-001`).

**Which limit?** The flat and product maps from 81 sites to 16 have six and sixteen points above zero. [Book 06 §06.34](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0634-refinement-seam-as-archive-forgetting-boundary) separates their complete address histories (`D0-ARCHIVE-OPERATOR-IDENTITY-AUDIT-001`, `D0-ARCHIVE-TWO-LIMIT-SEPARATION-001`). Even under arbitrary bijections with Hodge sites, a [collapsed fibre](../02_REGISTRY/research/A4D_NATIVE_HODGE_ARCHIVE_METRIC_REFINEMENT.md#4-the-declared-physical-mesh-family-already-witnesses-the-obstruction) excludes uniform $O(1/L)$ distortion of the full point metric on doubling.

**Can the record recover the response?** Fix a nonempty class of admissible inputs at each level. Let $r_n(x)$ be the retained record and $F_n(x)$ the required response in a common metric at that level. A function of $r_n$ alone can approximate $F_n$ uniformly with vanishing error [exactly when](../03_FORMALIZATION/D0/Geometry/ArchiveTwoLimitSeparation.lean#L231-L251) all pairs having the same record give responses whose separation tends uniformly to zero.

Indeed, an error below $\epsilon/2$ bounds the separation by $\epsilon$ by the triangle inequality. Conversely choose one representative per occupied record and use its response. This proves existence. Physical admission still requires a realizable reader. For §07.0 compare the **full** covectors after transport, with actual gain and the factor $1+\|R_h\|$ in the bound.

A continuous choice of discrete records on a connected field family is constant at each level. Any pointwise limit of functions of those records alone into a Hausdorff space is constant too. This [obstruction](../03_FORMALIZATION/D0/Geometry/ArchiveTwoLimitSeparation.lean#L203-L226) allows discontinuous quantization or extra real data. Neither is assumed to be available.

For the metric model see `D0-ARCHIVE-ROLE-PHASE-PRODUCT-CARRIER-001`, `D0-ARCHIVE-PHASE-EDGE-METRIC-SCALE-001` and `D0-ARCHIVE-4D-METRIC-LAPLACIAN-001`. The flat target in `D0-ARCHIVE-4D-CURVATURE-PERTURBATION-BRIDGE-001` has zero curvature by convention. `D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001` remains open. `D0-A2-EINSTEIN-DIVERGENCE-OBSTRUCTION-NOGO-001` limits the inference from a trace square to a conserved tensor.

## 07.30 Variation of one seam and of the total action

Fix the lift $B$ and the finer Laplacian. Vary the coarse Laplacian by $\varepsilon D$. For the Frobenius
pairing $\langle X,Y\rangle=\operatorname{Tr}(X^\top Y)$ the seam changes from $C$ to $C-\varepsilon BD$. Thus

$$
\begin{aligned}
\|C-\varepsilon BD\|_{\rm HS}^2
&=\|C\|_{\rm HS}^2
  -2\varepsilon\langle C,BD\rangle
  +\varepsilon^2\|BD\|_{\rm HS}^2,\\
G&=-2B^\top C .
\end{aligned}
$$

The linear term is $\varepsilon\langle G,D\rangle$. This expansion is proved in
[ArchiveVariation](../03_FORMALIZATION/D0/Geometry/ArchiveVariation.lean). The zero row
sums of both Laplacians and $B\mathbf1=\mathbf1$ imply $C\mathbf1=0$ and $G\mathbf1=0$.

The distinction between a single step and the whole action matters. In a sum $\sum_n\|C_n\|^2$
with $C_n=L_{n+1}B_n-B_nL_n$, an interior $L_n$ occurs twice. With all lifts fixed its gradient is

$$
2C_{n-1}B_{n-1}^\top-2B_n^\top C_n .
$$

At the endpoints keep only the relevant term and respect the boundary conditions. If a lift also varies, differentiate both
occurrences of the lift. For an unknown internal variable there must
either be an equation or an explicit restriction on its variation.

For `D0-ARCHIVE-FIELD-EQ-001` the [single-step derivative](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDomains.lean#L39-L59) pairs $G=-2B_n^\top C_n$ with $D$. On
the full test space of §07.31, stationarity
means $HSH=0$. A symmetric conserved source
$T$ solves the variational equation exactly when $T=HSH$. This allows $T\ne G$.

### What would make the source physical?

The proposed scalar law for a curvature defect $K$ and closure density $\varrho$ is $K=a\varrho$. A
possible argument assumes that the observable depends only on the density, adds on separated systems and is
continuous as a function of density. Additivity for nonnegative real arguments then gives linearity, first for
rationals and then by continuity. This still leaves the
factor $a$ and the identification of the observables.

The seam is a matrix on a specified refinement. The density
in §07.12 counts weighted cycles per volume. An equality
between a matrix variation and a physical stress cannot follow
by replacing both with a scalar called curvature.

To test such an equality, construct the source independently of the seam gradient on
the same preparation. Compute its work against each admissible local perturbation.
Compare that work with the full derivative, including the other seam if the level is
internal. Check separately how the common clock and volume enter both expressions.

A source obtained by projecting $G$ will pass the pairing test by construction. It is a good check of the
projection code. It supplies no evidence that the projected tensor is the one carried by the matter state.

The scalar Poisson problem in §07.32 illustrates what information
a restricted test family leaves undetermined. A physical
reduction to that problem would have to specify the scalar variable,
source, boundary and linearization of the complete action.

### What the proposed clock identity assumes

One interpretation of the cycle weight in §07.12 identifies the inverse
period with a rest frequency. To compare clocks, take a unit
tick in a chosen frame. Suppose the external displacement $\Delta x$ and an
internal displacement $\Delta s$ satisfy the quadratic budget

$$
\|\Delta x\|^2+\|\Delta s\|^2=1 .
$$

With $v=\|\Delta x\|$ and internal time increment
$\Delta\tau=\|\Delta s\|$ this gives

$$
\Delta\tau=\sqrt{1-v^2},\qquad
\gamma=\frac{1}{\sqrt{1-v^2}}\quad(0\le v<1).
$$

At $v=1$ the increment vanishes and this formula gives
no finite $\gamma$. For a series of unit ticks add the
increments $\sqrt{1-v_j^2}$. Substitution of an average velocity
into the square root generally gives a different answer.

The formula uses orthogonality, the quadratic budget and the reading of the internal
displacement as time. Keeping the same two labels while imposing an additive budget
$\|\Delta x\|+\|\Delta s\|=1$ instead gives $1-v$. For instance at $v=3/5$ the two answers are
$4/5$ and $2/5$. Distinguishing the two clocks
requires more than the existence of separate labels.

Take a positive rest scale $\omega_0$, with frequency and action units fixed. The assignments

$$
E=\gamma\omega_0,\qquad \mathbf p=\gamma\omega_0\mathbf v
$$

give the identity

$$
E^2-\|\mathbf p\|^2
=\gamma^2(1-v^2)\omega_0^2=\omega_0^2.
$$

A relation among numbers in one frame does not specify how two
readers transform their observations. A proof of covariance would
also require a transformation law for the clock, periods, counting
of cycles and volume element appearing in the density.

For refinement one must specify how a coarse tick is represented by fine
ticks. Even when their total external displacement agrees, a pair of opposite
motions can have less accumulated internal time than a pair at rest. Applying
the same rule independently at each resolution does not prove compatibility.

For the field equation the required quantity is the variation of the full price with respect
to each physical degree of freedom. A dispersion
identity in one frame leaves that task open.

## 07.31 Which stress is visible to a variation?

Let the perturbation $D$ be symmetric with $D\mathbf1=0$. The skew part of any matrix $G$ has zero pairing
with $D$. Indeed transposition preserves the Frobenius pairing and changes the sign of a skew matrix. Hence

$$
\langle G,D\rangle=\langle S,D\rangle,\qquad S=(G+G^\top)/2.
$$

Two Lean records describe these same tests (`D0-ARCHIVE-VARIATION-DUAL-001`). One stores a proposition `local_support`
and the other proves a predicate defined as `True`. Neither
requires edge support. Both discard the skew part.

**Conservation.** Symmetrizing need not preserve zero row sums. For example,

$$
G=\begin{pmatrix}1&-1\\0&0\end{pmatrix}
\quad\Longrightarrow\quad
S\mathbf1=(1/2,-1/2)^\top .
$$

There is a simple orthogonal projection onto the whole symmetric zero-row-sum space. With $N$ vertices put

$$
H=I-\frac1N\mathbf1\mathbf1^\top,\qquad T=HSH .
$$

Then $T=T^\top$ and $T\mathbf1=0$. Since $HDH=D$, cyclicity of the trace gives

$$
\langle T,D\rangle=\langle S,HDH\rangle=\langle G,D\rangle .
$$

When $G\mathbf1=0$, the scalar $\mathbf1^\top S\mathbf1$ is
zero. Writing $v=S\mathbf1$, the same formula reduces to

$$
T=S-\frac1N(v\mathbf1^\top+\mathbf1v^\top).
$$

Only this shorter formula uses $G\mathbf1=0$. Uniqueness follows by
[testing two representatives against their difference](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDomains.lean#L61-L98). Its squared norm must vanish. See `D0-ARCHIVE-STRESS-REP-001` and `D0-ARCHIVE-STRESS-CONSERVATION-001`.

**Locality.** Changing conductance on $(i,j)$ gives $E_{ij}=(e_i-e_j)(e_i-e_j)^\top$
and measures $T_{ii}+T_{jj}-2T_{ij}$. On a four-cycle the conserved difference
$E_{02}-E_{13}$ pairs to zero on all four edges, yet to $4$ on $E_{02}$. The
[numerical check](../04_CERTIFICATES/vp_archive_variational_field_equation.py) also tests the full basis.

On the four-role product edge weights parametrize local tests (`D0-ARCHIVE-LOCAL-LAPLACIAN-VARIATION-ISOMORPHISM-001`). For symmetric sources [agreement on those tests amounts to agreement on scaled edge readings](../02_REGISTRY/research/certificates/a4d_native_edge_source.lean#L113-L135). `D0-ARCHIVE-STRESS-EDGE-READOUT-001` gives the scalar identities. On a cycle of length at least three [a multiple of the Laplacian fails](../02_REGISTRY/research/A4D_NATIVE_EDGE_SOURCE_QUOTIENT.md#L168-L198). It gives $(6\alpha,6\alpha)$ on edges $01,12$ against $(6,0)$.

### 07.31a What does the first variation leave free?

Even when the allowed tests fix the first response, they can leave the second response undetermined. In the [finite family](../03_FORMALIZATION/D0/Geometry/A4DConstitutiveKernelClassification.lean) $W_\alpha(t)=I+tH+\alpha t^2H^2$ every symmetric $H$ gives $W_\alpha(0)=I$ and $W_\alpha'(0)=H$. For $\alpha>1/4$ the polynomial $1+x+\alpha x^2$ stays positive. Yet $W_\alpha''(0)=2\alpha H^2$ distinguishes the choices whenever $H\ne0$.

Check the actual transport as well. For $Q(t)=I+tG+t^2K/2$ the [second derivative](../03_FORMALIZATION/D0/Geometry/A4DSecondOrderCartanCongruence.lean) of $Q^{-T}Q^{-1}$ at zero is $2(G^T)^2+2G^TG+2G^2-K^T-K$. [Endpoint changes](../03_FORMALIZATION/D0/Geometry/A4DHorizontalDressingSecondJetFreedom.lean) can preserve composition and reversal while leaving the second derivative of the frame free. Using $K=G^2$ assumes an exponential evolution through this order. A physical application must derive the needed variation or show that the remaining freedom disappears in the complete equations.

## 07.32 The missing mode in the Poisson equation

Let $L$ be the Laplacian of a connected cycle. The equation for a potential $\phi$ and a source $\rho$ is

$$
L\phi=\rho .
$$

The constant vector is in the kernel. Conversely, $\phi^\top L\phi$ is the sum of
squared edge differences, so any null vector is constant by connectivity. Since
$L$ is symmetric, its image is exactly the zero-sum space. Thus a solution exists
precisely when $\sum_i\rho_i=0$, and any two solutions differ by a constant.

The Lean statements `poisson_requires_neutral_source` and `poisson_solution_unique_mod_constant` give necessity and uniqueness
modulo constants (`D0-ARCHIVE-WEAK-FIELD-001`). The latter compares two solutions $\phi_1$ and $\phi_2$ for the **same** source.

**Stationarity.** In [ScalarPoissonReduction](../03_FORMALIZATION/D0/Interface/ScalarPoissonReduction.lean) the test is

$$
\langle L\phi-\rho,\eta\rangle=0
\quad\text{for every }\eta\text{ with }\mathbf1^\top\eta=0 .
$$

Testing with $e_i-e_j$ makes the residual constant. Summing it gives $-\sum_i\rho_i$. Consequently
`scalar_stationarity_implies_archive_poisson` requires the additional
hypothesis `NeutralSource ρ` (`D0-ARCHIVE-SCALAR-REDUCTION-001`).

To see the need for this hypothesis take $\rho=e_0$. Solving for the centred source $e_0-\mathbf1/N$
leaves residual $-\mathbf1/N$ in the original equation. This residual passes every zero-sum test.

For $\rho=e_0-e_j$ fix the gauge $\sum_i\phi_i=0$. The two paths of lengths $j$ and $N-j$ act in parallel, giving

$$
\phi^\top L\phi=\phi_0-\phi_j=\frac{j(N-j)}{N}.
$$

`vp_archive_weak_field_poisson.py` checks this value, the gauge, the
residual and the unbalanced control. Its point pair is supplied directly.

## 07.33 What can be combined?

The finite calculations answer several different questions. The following
references indicate which statements can
be used without another identification.

| Input | Consequence | Lean or book reference |
|---|---|---|
| Fixed lifts and one varying coarse operator | Exact quadratic expansion | `D0.seam_action_variation_quadratic_expansion`, §07.30 |
| Symmetric, zero-sum tests | A conserved representative gives the same pairing | §07.31 |
| Zero-sum source and scalar stationarity | Cycle Poisson equation | §07.32 |
| Matrix $M$ in the vector model | Nonnegativity of the trace of $M^\top M$ | `D0.Bridge.vector_operator_origin_closed_proof` |
| Capacity construction in the edge model | Symmetry of the corresponding core matrix | `D0.Bridge.edge_stiffness_origin_closed_proof` |
| Weak-field quotient and its proofs | Properties of its TT representative | `D0.Geometry.FiniteSpin2`, §07.35 |
| Symmetric matrix | Diagonal and off-diagonal terms of the trace square | `D0.Geometry.HeatTraceA2Decomposition.heat_trace_sq_exact_decomposition` |
| Entry bound and positive density floor | Absolute trace bounds | `D0.Geometry.HigherCurvatureSuppression.higher_curvature_suppression_by_floor` |

An application needs a map between the rows. In particular the scalar
potential, an edge conductance and a
metric perturbation have different
domains. Showing that they arise as
restrictions of one action requires a
comparison of their variations under
the same change of physical inputs.

The numerical coefficient of a heat expansion also depends on the
heat variable and scale. For example, replacing $L$ by $aL$ replaces
$\Theta(u)$ by $\Theta(au)$. A ratio measured on the spectrum in one
normalization has to be converted before comparison with another spectrum.

`DimensionlessCoreTraces` and `ExternalSICalibration`
separate finite ratios such as $a_0/a_2$ for
$a_2\ne0$ from a calibrated $c_0/c_2$. Giving such a
ratio does not determine $H_0$, $G_N$ or $\Lambda$.

Two historical proposals below illustrate why compatibility
across levels matters. Neither a classification of all possible
spatial topologies nor an independent resolution of a gauge theory
mass gap is needed to use the exact curved family in §07.0.

### 07.33.1 Finite inverse-system compatibility note (Poincaré analogy archived)

**Question.** The proposed D0-3-manifold consists of finite triangulated stages
$T_k$ with compatible bonding maps. A proposed test of simple connectivity
asks for certificates contracting every edge loop at sufficiently fine stages,
compatible with the projections. What follows about the limit?

First distinguish a three-dimensional complex from a
closed three-manifold. A complex can have singular
links. A triangulated three-ball is simply connected
but has a boundary. For a *closed, connected, simply
connected three-manifold*, the [Poincaré theorem](https://www.claymath.org/millennium/poincare-conjecture/)
gives a sphere. An application at each finite stage
requires the manifold and closedness hypotheses.

Even when every stage is the same triangulated $S^3$, the bonding
maps matter. Consider two towers with that common stage.

- **Identity maps.** A coherent sequence is constant, with its value
  freely chosen on $S^3$. The inverse limit is a copy of $S^3$.
- **Constant maps to a fixed vertex.** Every coordinate of a coherent
  sequence must be that vertex. The inverse limit is a point.

Both choices of maps are simplicial and have finite descriptions.
The second example is excluded if the contract requires
surjections. Its purpose is to identify the role of bonding
hypotheses. It does not dismiss a stronger contract containing them.

Information in higher-dimensional cycles also need not be visible to a loop test. For
example, a degree-two self-map of $S^3$ can be made by suspending the degree-two circle map
twice. The resulting map is onto and its action on top homology is multiplication by two.
Iterated compositions have degree $2^j$ after
$j$ steps. No stage has a noncontractible loop.

An argument based only on loops would assign the same reading to that
tower and the identity tower. The map on top homology records their
difference. Both bonding rules have short internal descriptions. The
absence of an external catalogue cannot by itself make them equivalent.

To use a proposed $\kappa$-stability criterion, specify
what the tests preserve, which bonding maps are allowed
and the comparison between stages. Prove the asserted
pro-homotopy equivalence or homeomorphism in the specified
category. A sufficient special case for a
homeomorphism is a tower of spheres whose bonding maps are
all homeomorphisms. The first coordinate then determines
a unique coherent lift, continuous in each coordinate.

The proposed conclusion for the wider class remains
open. It has no role in the physical source equation.

### 07.33.2 Finite plaquette lower bound (Yang–Mills mass-gap analogy archived)

**Proof target.** A finite set of positive cycle costs has a
positive minimum when nonempty. The open step is a lower bound on a
Hamiltonian spectrum, including a uniform comparison if the scene
is refined. A positive cost for one plaquette is insufficient.

The proposal uses a symmetry of outgoing labels invisible
to the local tests. A path has a group-valued transport
$q(\gamma)$. A loop with $q(\ell)\ne1$ can carry a detectable
excitation if the chosen tests distinguish that holonomy.

Take positive step weights $W_{\rm ext}=\varphi^{-1}$
and $W_{\rm int}=\varphi^{-2}$. For a nonempty cycle
charged additively, with no subtraction, the cost is at
least the smaller weight. Three further questions arise.

1. Is every physical excitation detected by such a loop?
  Test-invisible modes require a specified quotient.
2. Does the comparison with vacuum retain a positive difference?
  Two distinct cycles of equal cost can have different holonomies.
3. How does the action difference compare with the excitation energy of the actual Hamiltonian?

For the third step the proposed inequality is

$$
E_1-E_0\ \ge\ c\,\Delta S_{\min}>0 .
$$

Here $E_1$ must mean the lowest level above the full ground space. A bound uniform over a sequence of
systems requires fixed units and a positive lower bound
on $c\,\Delta S_{\min}$ independent of resolution.

The feedback and commutator calculation in Book 04 and the scope of
`GAUGE-BOUNDARY-LAW` in Book 05 concern loss, return or exclusion
of specified poles. Absence of a selected pole does not bound every
excitation energy. A comparison of the two operators is required.

A finite test of the logical implication is useful. Keep the step cost fixed and vary the size of
a simple cycle. Then the smallest nonzero eigenvalue
can decrease even while the local rule is unchanged.

For the unit cycle Laplacian multiplied by $w=\varphi^{-2}$, Fourier modes give

$$
\lambda_1(N)=4w\sin^2(\pi/N)>0,\qquad
\lambda_1(N)\longrightarrow0 .
$$

This is a test of the inference from positive local cost to a uniform spectral bound. A gauge Hamiltonian could have additional constraints. Deriving and using them is the unresolved step. The [continuum Yang–Mills problem](https://www.claymath.org/millennium/yang-mills-the-maths-gap/) also requires a construction of the quantum theory.

## 07.34 What Book 08 can use

The finite trace identities, bounds and controlled examples give checks for candidate cosmological operators. A comparison with data needs a background, a physical redshift law, an observation window, uncertainties and a specified likelihood. A trace or an uncalibrated ratio does not determine a survey amplitude or the present expansion rate.

## 07.35 The transverse-traceless sector

A transverse-traceless (TT) mode is a symmetric perturbation satisfying a specified transversality condition and zero trace in a specified metric. The words *specified* matter here.

[FiniteSpin2](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean) uses a rational symmetric matrix, ordinary diagonal trace and a supplied transversality predicate. The input `FiniteWeakFieldQuotient` contains representatives and proofs of reconstruction and of the two annihilation statements. The following theorems extract these properties.

- `finite_weak_field_quotient_yields_tt_representative`
- `finite_gauge_trace_quotient_closed`
- `finite_conserved_stress_spin2_coupling_closed`
- `finite_trace_mode_removed_from_spin2_carrier`

**An independent trace condition.** For the Lorentzian conventions of §07.38 take $T=\operatorname{diag}(0,0,1,1)$. It satisfies $T\eta k=0$, yet $\operatorname{Tr}(T\eta)=-2$. Transversality alone does not eliminate the trace. A scalar Poisson response gives neither the quotient nor the physical stress map.

## 07.36 What fixes the tick ratio?

[FiniteCausalTickSection](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean) assumes that the line tick and time tick are both equal to one positive section tick. Dividing them gives one, also after a common positive rescaling. This is `finite_causal_tick_section_cone_speed_eq_one`.

`D0.Bridge.FiniteLorentzTickGaugeClosure` combines this equality with `roleSignature = (1,3)`. Its export lemmas distinguish that ordered pair from $(4,0)$ and $(2,2)$. To turn a tick ratio into a signal speed, an evolution must carry a disturbance a specified distance per tick and constrain faster propagation.

## 07.37 What the dynamics theorem takes as input

**Status: `INTERFACE-STUB` (excluded from `Proof Spine`).** [FiniteSpin2Dynamics](../03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean) is a trivial interface bundling a caller-supplied map from TT modes to TT modes. It also requires proofs of the propagation equation, unique coupling, the two-polarization interpretation and exclusion of scalar and vector ghosts. `finite_spin2_dynamics_closed` collects the four supplied proofs. To apply it one must state those predicates for a physical evolution and discharge them.

An identity map and a zero map both preserve a linear TT subspace. They have quite different predictions for a second observation. The image condition cannot select a propagation equation.

## 07.38 The explicit four-role projector

In [FiniteSpin2WaveOperator](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean) use the four-coordinate conventions

$$
\eta=\operatorname{diag}(1,-1,-1,-1),\qquad k=(1,1,0,0)^\top,\qquad u=(1,0,0,0)^\top .
$$

The two polarizations vanish outside the last two coordinates. There their matrices are

$$
e_+=\begin{pmatrix}1&0\\0&-1\end{pmatrix},\qquad
e_\times=\begin{pmatrix}0&1\\1&0\end{pmatrix}.
$$

For $\langle A,B\rangle=\operatorname{Tr}(A\eta B\eta)$ the two are orthogonal with squared norm two. Hence

$$
\Pi h=\tfrac12\langle e_+,h\rangle e_+
       +\tfrac12\langle e_\times,h\rangle e_\times,\qquad
W_L(h)=\Pi L(\Pi h).
$$

`PiTT4` is idempotent and kills the trace direction $\eta$ and the gauge directions $k\xi^\top+\xi k^\top$. Its image is TT. For `WTT4`, vanishing on those inputs also uses $L(0)=0$. Nonnegative energy requires positivity of $L$ on the TT sector. Taking $L=-I$ gives energy $-2$ on $e_+$ while preserving that sector.

The exact test `vp_finite_spin2_wave_operator_concrete.py` checks all ten basis elements of symmetric four-by-four matrices. Its positive energy example uses $L=I$, so $W_I=\Pi$. It tests no spatial or temporal propagation.

## 07.39 Counting polarizations

The explicit projector has rank two and kernel dimension eight (`D0-SPIN2-001`). The two matrices above are linearly independent, and every output is a linear combination of them. The corresponding component arithmetic is $10-8=2$.

`D0.Geometry.FiniteSpin2DOF` evaluates the supplied massless count $d(d-3)/2$ at $d=4$. To interpret the eight removed dimensions as gauge and constraints in a particular dynamics one needs its equations and a proof of independence of the reductions. The four gauge generators and one trace generator alone span at most five dimensions.
<a name="0740-entropic-archive-to-macro-einstein-interface"></a>
## 07.40 Capacity, flux and a macroscopic interpretation

[EntropicArchiveInterface](../03_FORMALIZATION/D0/Gravity/EntropicArchiveInterface.lean) uses symmetric nonnegative edge weights. A region $S$ has cut capacity

$$
C(\partial S)=\frac14\sum_{i\in S,j\notin S}w_{ij}.
$$

Nonnegativity and symmetry of the graph Laplacian follow at the indicated scope. Zero net flux at each vertex implies zero total flux. The tension energy result uses the supplied sign hypotheses (`D0-GRAVITY-ENTROPIC-ARCHIVE-001`). The divisor four is in the definition.

In `D0-MINCUT-001` the only positive directed arcs are $0\to2$ and $1\to3$, each of capacity two. The cut from $\{0,1\}$ counts both, while the cut from $\{0,2\}$ to its complement costs zero and separates 0 from 3. The latter realizes the minimum.

`D0-FOURCOLOR-HORIZON-CAPACITY-001` and `vp_fourcolor_horizon_capacity.py` compare $K_4$ with the scene. Four pairwise adjacent vertices require four colours. The scene has a three-colouring (§07.21). These results do not select the entropy normalization.

`D0-GRAVITY-MACRO-EINSTEIN-INTERFACE-001` packages finite hypotheses (§07.18). The missing physical step is to derive the same action and source that enter the independent equations of §07.0.

## 07.41 From heat traces to a finite response

For a graph Laplacian $\Delta$ one possible local statistic is $I(S,u)=\sum_{i\in S}(\exp(-u\Delta))_{ii}$. The comparison $I(S,u)\ge C(\partial S)$ defines a saturation test. At $u=0$ the left side is $|S|$. Choosing the whole graph sets the right side to zero. The test can hold without any obstruction to causal access. It needs a physical choice of region, heat time and capacity units.

### Three tests of a four-dimensional grid

1. **Scaling.** `vp_archive_heat_trace_weyl_dimension.py` gives effective dimensions 4.081, 4.042, 4.018 and 4.010 at sides 48, 64, 96 and 128. Two axes give 2.005 at side 128 (`D0-ARCHIVE-HEATTRACE-001`). [Book 06 derives](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral1-what-converges-under-fresh-sampling) the fourth power from the supplied axes and shows why the coefficient $1/(16\pi^2)$ requires refinement before short time. Holding the side fixed gives zero for the same scaled limit.
2. **Fit.** In `vp_archive_heat_trace_expansion_fit.py` a fit of $u^2\Theta(u)$ to $a_0+a_1u+a_2u^2$ at side 128 gives relative RMSE $0.0009124$ and $a_1\simeq-0.00541$ (`D0-HEAT-TRACE-FIT-001`). Finite spacing and the time window matter even on a flat torus. Compare with the analytic assumptions in §07.6.
3. **Admissibility.** `D0-SPECTRAL-ACTION-ADMISS-001` assumes the heat trace, signature and cutoff conditions. `vp_spectral_action_expansion_stability.py` checks the finite model. An Einstein term would require control on curved inputs and their variations.

### The edge derivative and the conserved matrix

For symmetric edge data $h_{ij}$ with zero diagonal and positive vertex weights $\rho_i$, define

$$
S_{A2}=2\sum_{\{i,j\}}\frac{h_{ij}^2}{\rho_i\rho_j},\qquad
M_{ij}=\frac{h_{ij}}{\rho_i\rho_j},\quad
D_M=\operatorname{diag}(M\mathbf1),\quad L_M=D_M-M .
$$

The derivative for each **unordered** edge is $4M_{ij}$. Put these values in both off-diagonal positions of a symmetric matrix $G_{A2}$. Its pairing on unordered edges counts each entry once. The full Frobenius pairing would need a factor $1/2$. With divergence defined by row sums,

$$
G_{A2}=4D_M-4L_M=4D_M-2\,\mathrm{einsteinResponse}(L_M),
\qquad \mathrm{einsteinResponse}(L)=2L .
$$

The latter has zero row sums (`D0-SPECTRAL-EINSTEIN-001`). At unit edge and vertex weights the former has row sums $96,88,80$ on the three parts, totalling $2872$. This equals four times the total degree, so the vector cannot be the neutral scalar source in §07.32. Each entry is $16C(\partial\{j\})$ in the convention of §07.40.

The only diagonal subtraction cancelling those sums is $4D_M$. Even allowing any matrix $T$ with $T\mathbf1=0$ leaves a lower bound. On a degree-24 vertex the row sum of the difference is 96, so

$$
\|G_{A2}-T\|_{\max}\ge96/33=32/11 .
$$

This is `D0-A2-EINSTEIN-DIVERGENCE-OBSTRUCTION-NOGO-001` on this scene and with this divergence. For positive weights the more general identity is

$$
\sum_i h_{ij}(G_{A2})_{ij}=-2\rho_j\,\partial_{\rho_j}S_{A2}.
$$

It follows by differentiating each incident term. Removing the factor $h_{ij}$ is valid on Boolean edges. The [rational replay](../04_CERTIFICATES/einstein_field_eq_check.py) checks the identities and controls. Changing to a weighted Laplacian $\rho^{-1/2}L\rho^{-1/2}$ changes the null vector to $\sqrt\rho$ and hence the conservation test.

### Why the projection matters for the matter–gravity question

A symmetric matrix $E$ with zero diagonal has a unique diagonal completion with zero row sums, $E-\operatorname{diag}(E\mathbf1)$. The space of symmetric matrices annihilating $\mathbf1$ is the space of symmetric forms on $\mathbf1^\perp$. Removing one trace leaves dimension $32\cdot33/2-1=527$ on the scene.

For $G=2L$, $\operatorname{Tr}G=1436$. Removing trace **along $L$** gives zero by construction. For the Frobenius-orthogonal projection put $H=I-\mathbf1\mathbf1^\top/33$. On the zero-row-sum space $\langle H,T\rangle=\operatorname{Tr}T$. Thus

$$
G_0=G-\frac{\operatorname{Tr}G}{32}H,\qquad
\|G_0\|_{\rm HS}^2=4(15708+718)-1436^2/32=2527/2 .
$$

`vp_hodge_links_carrier_nogo.py` compares the two projections. The [A-GRAV review](../90_ARCHIVE/d0_registry_2026_12_21/RESEARCH_LEDGER.txt#L14) withdrew the projection-independent claim. The representation question in `D0-HODGE-LINKS-001` remains open. In particular a map to the two polarizations of §07.38 needs frame or symmetry data. A nonzero traceless matrix on vertices supplies no such map.

### Where 359 is reused

`D0-SCENE-001` gives $|E|=359$. Both $\operatorname{Tr}L=718$ and the count $15708-14990=718$ of two-step immediate returns use the same directed edges. The mean degree is $718/33$. Individual degree weights normalized by 718 are $12/359,11/359,10/359$, with multiplicities 9, 11 and 13.

`D0-EDGE-INVARIANT-CROSS-SECTOR-001` and `vp_edge_invariant_cross_sector.py` trace several uses of the edge count.

| Calculation | Entry |
|---|---|
| Squared off-diagonal entries, once per edge | `D0-SCENE-SPECTRAL-ACTION-001` |
| $359\varphi^{-2}-\varphi^{-5}$ in the proposed inverse coupling | `D0-EDGE-ALPHA-001` |
| Cubic $x^3-359x-2574$ and its simple roots | `D0-RANK3-CUBIC-SYMMETRIC-FUNCTIONS-001`, `D0-YUKAWA-COMMUTANT-SPECTRUM-001` |
| Product $359/160$ of the two nonzero normalized quotient eigenvalues | `D0-SCENE-ACTIVE-EIGENVALUES-001` |

The graph identities persist when the last part has 15 vertices and the edge count changes to 399. The coupling proposal is specific to the original scene. Shared input creates a correlation (compare `D0-XI5-CROSS-SECTOR-001`). It does not imply that the two operators describe the same dynamics. The nonzero resultant in `D0-SDE-CUBIC-SPECTRAL-DISJOINTNESS-001` excludes the indicated common root.

## 07.42 A model with an invisible archive coordinate

[ArchivePhasonDarkMatter](../03_FORMALIZATION/D0/Physics/ArchivePhasonDarkMatter.lean) defines the electromagnetic response of the archive coordinate to be zero. Given positive strain energy it constructs a metric response equal to that energy. These are the assumptions behind `archive_phason_strain_em_dark_metric_visible`.

In `vp_archive_phason_dark_matter.py` the values $(0,1/3,4/3,2)$ give differences $(1/3,1,2/3)$ and squared energy $14/9$. Adding this to $5/2$ gives $73/18$, while projection onto the active coordinate leaves its reading unchanged. A physical application requires independent derivations of both couplings and a comparison with other sources.

## 07.43 Where information crosses a measurement boundary

Let $P$ be an orthogonal projection onto the retained subspace of a finite Hilbert space, $Q=I-P$ and $U$ a unitary step. On the input side the support of $QUP$ is $(\ker QUP)^\perp$. It identifies directions that can transfer amplitude out of the retained subspace. For a unit vector $v$ in $P$ the lost squared norm is $\|QUPv\|^2$. A nonzero block need not affect every input or erase any particular message.

Set $A=PUP$. The two positive operators for outward and return transitions are

$$
F_P=(QUP)^\dagger QUP=P-A^\dagger A,\qquad
F_Q^{\rm emit}=(PUQ)^\dagger PUQ .
$$

Their traces agree. Indeed $PUQU^\dagger P=P-AA^\dagger$, so both traces equal $\operatorname{rank}P-\|A\|_F^2$. This rules out a net direction from a single unrestricted trace comparison. Individual states can still give different transfer probabilities.

## 07.44 From a fixed split to a history

To combine local boundaries, first specify the shared space, projections and overlap rules. Counting an overlapping support twice changes the apparent capacity. A choice of local cuts alone gives neither a common observer nor a physical horizon. In the proposed saturation model the occupied fraction approaches one and the cost of extension diverges. Each is a dynamical hypothesis.

A [two-time comparison and its limits](../02_REGISTRY/research/MEMO_D0_V16_SEAM_PURIFICATION_SECTION_MAP.md) illustrate what extra data can change. The selected history gives a normalized difference $1183/5475$ even though each full tick balances. For a remnant of mass $M_0$ and purification time $\tau_C$, the same analysis still needs two functions on the history $x$,

$$
M_0=(\Lambda_{\rm act}/c^2)\,\mu(x),\qquad
\tau_C=(h/\Lambda_{\rm act})\,b_{\rm Bondi}(x).
$$

`EXP-D0-V16-SEAM-PURIFICATION-SECTION-MAP` found that the stated inputs leave both functions undetermined. The external comparison $\tau_C\ge(4/\alpha)M_0^4/\hbar^{3/2}$ in the cited conventions can only be made afterwards. Solving it backwards would put the target into the calibration.

## 07.45 What the emission operator can measure

For a normalized incoming archive mode $\psi_{\ell,\omega}$, a transmission probability is $\langle\psi_{\ell,\omega},F_Q^{\rm emit}\psi_{\ell,\omega}\rangle$. It lies in $[0,1]$ because $PUQ$ is a contraction. For an input projector $\Pi$ within $Q$, $\operatorname{Tr}(\Pi F_Q^{\rm emit})=\|PUQ\Pi\|_F^2$ sums this quantity over an orthonormal basis of that subspace. To measure output along an axis one would instead insert the axis projection on the output side. A jet model still needs an axis, occupations, transport, energy and time calibration.

### Gauge generators at the same boundary

With Hermitian $g$, $[P,g]=PgQ-QgP$. These off-diagonal blocks are orthogonal in the Frobenius inner product and adjoint to each other before the minus sign. Consequently

$$
\|[P,g]\|_F^2=2\|QgP\|_F^2.
$$

The algebraic decomposition in `D0.VNext2.GaugeBoundaryCommutator` and the finite checks `vp_gauge_boundary_commutator_obstruction.py` and `vp_gauge_boundary_commutator_theorem.py` support `D0-CVFT-F6`. In a basis adapted to the $20+13$ split, one crossing entry of magnitude at least one gives a lower bound of two. Rescaling $g$ by a small positive real removes any uniform floor without that normalization. The continuum mass gap remains a separate question.

## 07.46 A laboratory comparison

The [dusty-plasma experiment](https://doi.org/10.1063/5.0310772) discussed in Book 06 offers a way to distinguish attraction near the beam periphery from clearing in the core. Testing an analogous rule here requires a map from the local force balance to a specified transition probability. The analogy alone predicts neither a jet nor its power.

## 07.47 Three different order tests

1. In the four-dimensional example of Book 02 §02.9A and Book 06, $[J,Y]e_1=-e_3$. A record that separates the outputs detects the order. Which order preserves a required history depends on the later tests.
2. If a fold is instead $Y:V_{12}\to V_4$, the comparison is $J_4Y-YJ_{12}$. Both localizations must be defined. A six-bit address has 64 possibilities, which supplies neither of those maps. Claims of a unique admissible order or time arrow need independent evidence.
3. The cyclic shift and phase in `D0-SOLENOID-001` have a rank-one boundary defect for the specified irrational winding. The numerical comparison in Book 02 §02.36 (`D0-SOLENOID-GRAVITY-001`) finds no eigenvalue one of $D^2$ within $10^{-10}$, whereas the projector of §07.38 fixes a plane. An identification at this scale would need an explicit map carrying the operator and source.

## 07.48 Merger mass loss in a fixed catalog

*Status: Frozen empirical cross-reference (`05_EXPERIMENTS/GWOSC/`, `D0-PASSPORT-LIGO-CATALOG-001`).*

Write $m=m_1+m_2$, $\eta=m_1m_2/m^2$ and $\chi=\chi_{\rm eff}$. The catalog comparison uses the same source-frame mass units throughout. The estimated loss fraction is $y=1-m_f/m$. The proposed predictor is

$$
\xi=\eta\left[\frac38+\varphi^{-1}(4\eta-1)+\frac{\chi}{8}+\frac{\chi^2}{3}\right],
\qquad \widehat y=1-\sqrt{1-\xi},\qquad 0\le\xi<1 .
$$

The [GWOSC snapshot of 18 December 2026](https://zenodo.org/records/25386521) contains 492 events in `GWTC/GWTC.json`. Require three reported masses, spin and at least one of the search fields `p_astro` and `far`. This leaves 324 records. The existing binary black hole proxy also requires both components at least three solar masses and a nonnegative catalog loss. These last two cuts remove seven and two records respectively.

| Predictor on the same 315 events | Root mean square error in loss fraction |
|---|---:|
| Displayed coefficients | 0.007446 |
| Set the coefficient of $4\eta-1$ to zero | 0.009421 |
| Constant sample mean | 0.009504 |

The formula beats both controls on the restricted sample. On all 324 complete records it **fails** the domain check for GW190814, GW191219_163120 and GW200210_092254. The [summary](../05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_summary.json) also reports the older convention that filled absent spins with zero and omitted the search-field requirement. None of the coefficients were adjusted here.

`D0-PASSPORT-LIGO-CATALOG-001` remains open for physical validation. The inputs and final mass are related catalog estimates. The comparison ignores their joint uncertainty and provides no independent measurement of emitted energy. See the [data and replay instructions](../05_EXPERIMENTS/GWOSC/README.md).

## 07.49 Critical collapse and discrete self-similarity

The [large-dimensional Einstein–massless-scalar analysis](https://arxiv.org/abs/2601.14358) constructs solutions periodic in logarithmic scale and studies restrictions on the profiles. A recurrence of readouts could be compared with such a period only after identifying a scale coordinate and a map to the readout. A null surface in the solution has no assigned D0 capacity.

**Status: `INTERFACE-STUB` (excluded from `Proof Spine`).** `D0-CRITICAL-COLLAPSE-001` checks a citation only. [CriticalCollapseDSS](../03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean) is a placeholder stub constructing a record with period one and truth-valued fields set to `True`. It imposes no scalar field equation. The historical labels `D0-GRAV-DSS-001`, `D0-GRAV-DSS-002`, `D0-GRAV-DSS-003`, `D0-GRAV-DSS-004` and `D0-GRAV-DSS-NOGO-001` name the recurrence, horizon, filter, periodic interpretation and monotonicity questions. They do not establish a universal birth mechanism for black holes.

## 07.50 Capacity, rank and unitarity

**Boundary normalization.** Give each group of four cells one capacity unit. For $N=A/a_0$ cells, the resulting quantity is $N/4$ (`D0-BH-CAPACITY-A4-001`). At five cells that is $5/4$, whereas there is only one complete group. A four-letter alphabet would also permit $4^N$ independent strings and maximum Shannon entropy $N\log4$. A choice of normalization and an area calibration precede a physical area law.

**Rank.** Let $H=H_A\oplus H_E$, $\dim H=D>0$, $\dim H_A=a$. An off-diagonal map has rank at most

$$
r(a)=\min(a,D-a)=D/2-|a-D/2|.
$$

The largest normalized value is $\lfloor D/2\rfloor/D$. For $D=33$ it is $16/33$ at both 16 and 17. This elementary profile is sometimes called a finite Page curve here. [Page's entropy calculation](https://arxiv.org/abs/gr-qc/9305007) uses a tensor product and a distribution of pure states. No subsystem entropy follows from the direct-sum dimensions.

- `D0-PAGE-CURVE-FINITE-RANK-OWNER-001`, `D0.Gravity.PageCurveFiniteRankOwner` and `vp_page_curve_finite_rank_owner.py` give the dimension bounds.
- `D0-PAGE-TURNING-POINT-RANK-THEOREM-001`, `D0.Gravity.PageTurningPointRank` and `vp_page_turning_point_rank.py` deal with the maximum.

**Reversibility.** The Lean statement `information_unitarity_owner` uses $D=a+e$ as a hypothesis. On a fixed space a permutation, a dilation and a many-to-one projection can all leave the ambient dimension unchanged. Only the first of these three examples preserves inner products (`D0-BLACK-HOLE-INFORMATION-UNITARITY-OWNER-001`, `vp_black_hole_information_unitarity_owner.py`). Loss to an inaccessible sector is compatible with a globally unitary operator when that operator is supplied. The label `D0-BH-CAP-NOGO-001` carries no separate proof.

**Coupling.** In `vp_horizon_feshbach_radiation_owner.py` the example $3\times30$ block has a minor $13/120$ and rank three. The third column and the Frobenius norm bound its squared operator norm between $10/9$ and $5269/3600$. Hence this example cannot serve unchanged as $PUQ$ in §07.45 (`D0-HORIZON-FESHBACH-RADIATION-OWNER-001`). A coupling in a generator and a subblock of a unitary step have different constraints. The physical spectrum still needs `ASSUMP-HAWKING-SPECTRUM`.

## 07.51 Initial compactness and a possible reflector

### 07.51.1 Which radius?

[Jampolski and Rezzolla](https://arxiv.org/abs/2509.15302v2) study a fine-tuned formation model with a de Sitter core. The $3/8$ restriction concerns **initial** stellar compactness (`ASSUMP-GRAVASTAR-GR-EXTERNAL`). At a Schwarzschild horizon $M/(2M)=1/2$ is constant. The ratio $M/R_{\rm initial}$ varies with the initial radius, and so does its reciprocal. These facts are the scope of `D0-COMPACTNESS-DEF-FORCING-001`.

For a static example compare $f_{\rm in}=1-(R/L)^2$ and $f_{\rm out}=1-2M/R$. The adopted shell sign requires $0<f_{\rm out}<f_{\rm in}$. At $M=1$, $R=8/3$, $L=4$ the values are $1/4<5/9$. At $L=3$ both remain positive but their ordering reverses. At $R=3$, $L=4$ the sign requirement holds at a different compactness. These tests in `vp_gravastar_os_arrest.py` (`D0-GRAVASTAR-FORMATION-BRIDGE-001`) leave the collapse history unspecified.

### 07.51.2 Conditional algebra

If $2C=\sin^2\theta$ and $\cos\theta=4C-1$, then

$$
2C=1-(4C-1)^2,\qquad 2C(8C-3)=0.
$$

The nonzero root is $3/8$ (`D0-COMPACTNESS-LIMIT-001`, `vp_gravastar_compactness.py` and [CompactnessLimit](../03_FORMALIZATION/D0/Gravity/CompactnessLimit.lean)). The arithmetic $3/2^3=3/8$ supplies neither angle relation. The echo delay in §07.0 and Book 09 assumes a **final** reflecting surface at $R/M=8/3$. That is a separate physical proposal.

### 07.51.3 Which quadratic form?

The quotient on zone constants has $B_{ij}=n_j$ for $i\ne j$ and zero diagonal, where $n=(9,11,13)$. For $W=\operatorname{diag}(n)$, $WB=B^\top W$. Thus $W^{1/2}BW^{-1/2}$ is symmetric with real spectrum. Its characteristic polynomial is

$$
x^3-\sum_{i<j}n_i n_j\,x-2n_1n_2n_3=x^3-359x-2574 .
$$

The discriminant is $6\,185\,264$. Each of $-12.0791,-9.7583,21.8374$ lies within $0.00005$ of a root. The [proof](../03_FORMALIZATION/D0/Combinatorics/TripartiteSignatureGeneral.lean) evaluates the determinant and checks a change of sign across each rounding interval. The intervals are disjoint, so they account for the entire cubic (`D0-RANK3-CUBIC-SYMMETRIC-FUNCTIONS-001`, `vp_rank3_cubic_symmetric_functions.py`, `D0-RANK3-METRIC-TRANSPORT-001`, `vp_rank3_metric_transport.py`). At equal sizes $n_i=s$ the polynomial factors as $(x-2s)(x+s)^2$. The signs also follow from the quadratic form in Book 06 §06.36.1.

The form $t^2-x^2-y^2-z^2$ instead has four arguments. `D0-RANK3-CAUSAL-CONE-001` and `D0-RANK3-CAUSAL-CONE-FORCING-001` evaluate a specified Minkowski form (`D0.Synthesis.RankCausalConeForcing`, `vp_rank3_causal_cone_forcing.py`). A contracting eigenvalue and three distinct real roots do not identify physical axes, rule out a Euclidean form or set a speed. The edge distance of §07.26 (`vp_connes_distance_geodesic.py`) is also independent of a clock.

## 07.52 Which limit would finish the argument?

For any pseudometric space assume $d(x_k,x_{k+1})\le C\delta_0^k$ with $C\ge0$ and $\delta_0=1/(2\varphi^3)=\varphi-3/2$. Since $1/10<\delta_0<3/25$, the triangle inequality gives, for $m>k$,

$$
d(x_k,x_m)\le C\delta_0^k\frac{1-\delta_0^{m-k}}{1-\delta_0}
\le\frac{C\delta_0^k}{1-\delta_0}.
$$

This gives the Cauchy property and, in a complete space, the same tail bound to the limit (`D0-GHP-GOLDEN-CAUCHY-BOUND-001`, `D0-GHP-GOLDEN-CAUCHY-SEQUENCE-001`, `D0-GOLDEN-PSEUDOMETRIC-CAUCHY-OWNER-001`). `D0-GROMOV-HAUSDORFF-DEQUARANTINE-001` is withdrawn. `D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001` requires actual stage algebras, Lip-norms, admissible comparisons and a distance bound (`ASSUMP-RIEFFEL-GHP`).

**Spectral windows.** Even $D=\mathrm{diag}(-1,1)$ and $D+aI$ have spectra at most $a$ apart for $0<a\le1$, yet clipping to $[-1,1]$ leaves $\{-1,1\}$ and $\{-1+a\}$ at distance $2-a$. The [Lean estimate and counterexample](../03_FORMALIZATION/D0/Continuum/SpectralPropinquityContinuityBridge.lean) explain the extra hypothesis in `D0-SPECTRAL-PROPINQUITY-CONTINUITY-BRIDGE-001`. A bound on the distance between the two nonempty windows by $C$ times the stage distance must itself be proved.

[Connes reconstruction](https://arxiv.org/abs/0810.2088) requires structure on a commutative spectral triple beyond a list of eigenvalues. The [conditional Lean statement](../03_FORMALIZATION/D0/Bridge/ConnesReconstructionBridge.lean) simply joins supplied witnesses (`ASSUMP-CONNES-RECONSTRUCTION`). [Jacobson's thermodynamic argument](https://arxiv.org/abs/gr-qc/9504004) uses the Clausius relation, local causal horizons and a specified entropy density. Counting cells in §07.50 alone supplies none of those conditions.

### Reading the field test directly from the record

Convergence of the metric alone leaves the matter source undetermined. Even two correct receipts can coexist with a failed equation. On [one exact record](../02_REGISTRY/gr_assembly/reviews/sharp-receipts-do-not-select-fields.md) every continuous path through the discrete names has zero derivative, yet row 66 has response $3/16$. Change one old order, update every occurrence and keep the other controls, past and preparation fixed.

* **Price.** Count the change $\Delta K_*$ in [immediate returns](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77в-одна-действительная-поправка-на-все-заявленные-версии). Per pass, the two entries contribute $2(N^2-N)$ independently of the field. For $l>2$ the $b=2l-4$ adjacent pairs of contacts each contribute $N-K_*$ exits. With both passes paid, the change on one copy is $-2m_c j(1)b\Delta K_*$.
* **One early bit.** At a mark $u$ on a scale of length $L$ the old reading is $y=(u+m)\bmod L$, with $m=0,1$. Did the reading increase by one without wrapping? For $u<L-1$ the answer is $m$. Submit either last letter after committing the input bit. If both submissions must give that same answer through a single bit, whether it changed is fixed at this mark. At $u=L-1$ both answers are no, so only the last mark of a row can carry a discrepancy.

In [§7.7ж.5](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж5-первая-проверка-единичного-шага), take the one group with $c=f=1$ and $d=\pm1$. Its two yes counts differ by $\Delta K_*/16$. There are $G=576qD_2(16T)^3 N_D$ rows for $N_D$ starting sites, $q$ copies and $D_2=3432$ paths. Pair equal answers and place any unmatched answers at distinct last marks. [Lean checks both directions](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L2874-L3025). At $h=1/n$, $M=n^6$ the exact test is

$$
|\Delta K_*|\le16G \quad\Longleftrightarrow\quad r=\frac{n^8|\Delta K_*|}{32qD_2(2T)^4}\le73728\,N_D\,n^8/T .
$$

At fixed entrance charge, $r$ is the absolute price change divided by the gain on one copy, $h^4$ and the step $1/M$. Use $K=h\omega$ on links. With $n=4^j$, $T=n^{12}\sqrt n$ and a fixed interior box, the bound is $O(\sqrt h)$.

* **Recovery.** The 74 densities of a lifted computable regular solution are $O(h)$ or smaller in both directions. Use the literal code with $\gamma=1$. Rounding eventually fits the bound.
* **Necessity.** At every free site and link keep **both** signs on every copy. When summed against bounded tests with quadrature weight $h^4$ and averaged over copies, the bound tends to zero since $74 N_D h^4=O(1)$. The [one-family composition proof](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md) also accounts for heat, old responses and the norm of the right inverse. Only then eliminate 32 of the 74 rows.

[Replay](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L4087-L4135) both signs at $n=64,256$ with $N_D=(n/16)^4$. The respective bounds are $9/64$ and $9/128$. The two-field wave passes. Removing matter while keeping the metric fails rows 1 and 5. The affine counterexample fails row 66. With $T=n^{12}$ the bound would be $9/8$, missing that counterexample. Indices start at zero.

**Why the first return matters.** In the [exchange test](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с5-одна-прежняя-буква-вместо-нового-измерения), the transformation $AB\mapsto BA$ can hide the old letter when $BB$ stays $BB$. The first holder sees $B$ in both cases. [Lean](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L3393-L3455) checks the implication on a complete permutation, with the diagonal condition. The [previous delay](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L6356-L6482) also detects the error on the continued input. In the [admitted connection](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#действительная-проверка-прежней-буквы), the old holder first regains its socket after $V$. Giving it both letters or waiting for $V^2$ removes this test.

**What would change the result?** In another apparatus the [total deficit](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с3-что-достаточно-сохранить-на-активных-входах) bounds the archive error if $PT^\dagger TP\le aP$ and $za<1$. A [single bill](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#один-общий-счёт-работы) can bound that deficit. The [alternative test using a change of address](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с4-оба-поля-при-неизвестной-оплате-ожидания) relies on limited access to controlling letters. With unrestricted access in that alternative, opposite changes $\pm\delta$ of the two matter weights can leave a $00$ residual of magnitude $7\delta/75$. The early handover in the two-pass proof detects the common charge without this access restriction.

### Can the same record be used on every finer grid?

Keep separate two statements about the reverse limit. A regular solution may admit a sequence of rounded records even if some **other** sequence approaching that solution fails the finite tests. The [alternative at final delivery](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread) makes the same distinction.

On a box with $N_D=(n/8)^4$, set $M=n^6$, $T=M^2 s_k$, $1\le s_k\le\sqrt n$ with the required divisibilities. The tolerance above is $18/s_k$. Under the [regularity and collar conditions of (Ск67)](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77н-как-получить-поле-из-конечных-показаний), the two signed densities converge uniformly over copies to their continuous equations with error $O(h^{1/3})$. Suppose a single old copy has feasible tables at arbitrarily fine levels for **every** site, row and sign on that copy. If $s_k\to\infty$, a nonzero limiting equation is impossible. It would be bounded away from zero on an interior neighbourhood reached by each sufficiently fine grid. Thus all the equations vanish. With the further bound $s_k=o(n^{1/3})$, the error now fits the tolerance for *all* copies on every sufficiently fine level. One rule pairing equal answers suffices on the original data.

For $s_k=\sqrt n$ the last inference can fail. In the [flat-limit example](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_RETURN_RU.md#когда-подходит-та-же-запись), put $n=4^k$ and $b=2^{\lfloor2k/3\rfloor}$ on selected levels. Before rounding, one coframe entry at site $j$ is $1+A h^2(j/b)/(1+(j/b)^2)$, with fixed $A>0$. Take the flat data on all other levels. Both sides of row 29 on the selected grids have absolute density

$$
 \frac{Ab}{2(1+b^2)}+O(h^4).
$$

It tends to zero, yet its ratio to $18/\sqrt n$ grows without bound. A regular solution still has the $O(h)$ **constructed** recovery above. An admissible slower choice such as $s_k=2^{\lfloor k/2\rfloor}$ gives the stronger conclusion on the same data once the corresponding widths, price and gain are used throughout.

## 07.53 Which equation is missing?

**A conditional reduction.** The [closure study, §§3–12](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#7-остаётся-одна-константа) identifies a precise way in which local field tests can miss a solution of the wrong equations. The missing number can be checked at one point of a smooth connected region. [§07.54](#0754-what-one-causal-interval-can-measure) gives a second way to measure it. Neither calculation makes a probe compulsory.

Use signature $(+---)$, $\det e>0$, $g=e^\mathsf T\eta e$ and a [connected smooth patch](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#2-какую-задачу-здесь-решаем). Keep **all 74** independent coordinates through the variation. Solve the 24 equations for the difference of the two connections and eight for $y_a$. Use the 24 common connection equations to obtain Levi-Civita transport. Only then pass from the 16 coframe components to a symmetric metric response, with the six frame rotations accounted for. Set

$$
\begin{aligned}
 \Phi_a&=\log\ell_a,\quad a=0,15,\qquad
 \Sigma=\Phi_0+\Phi_{15},\quad D=\Phi_0-\Phi_{15},\\
 b_a&=\Box_g\Phi_a,\qquad b_\pm=b_0\pm b_{15},\qquad
 J=\sum_a d\Phi_a\otimes d\Phi_a,\\
 E&=G-3(J-\tfrac12g\,\operatorname{tr}_gJ),\qquad
 \lambda=\tfrac14\operatorname{tr}_g E,\qquad S=E-\lambda g .
\end{aligned}
$$

The target is $E=0$ and both $b_a=0$. For compactly supported variations the sign of $W$ in [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03271-what-the-price-at-one-starting-point-measures) gives

$$
 \delta W=\int\det(e)\big[-\tfrac12 E^{\mu\nu}\delta g_{\mu\nu}
                              +3\sum_a b_a\delta\Phi_a\big]\,d^4x.
$$

Take the regular limits of (Ск35–40) at the same points. The local scale identity and the relative current give

$$
 w=\lim\frac{W_x}{h^4\det e_x},\qquad
 -2w=R_*=\operatorname{tr}_g E+3b_+,\qquad
 b_-=\lim\frac{I_x^{(0)}-I_x^{(15)}}{3h^4\det e_x}.
$$

The term $-3\Box_g\Sigma/2$ survives in $w$ even when a boundary integral drops out of the variation. Group by the actual start of the square. A subdevice cut out of the clock can have a different background and charge.

### Nine mixed readings

For the [four sections](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#6-четыре-сечения-и-девять-чисел) choose an orthonormal frame $(u_0,u_1,u_2,u_3)$. Take $E_{0i}$ and $E_{ij}$ for $i=1,2,3$ and $1\le i<j\le3$, respectively, giving six components in all. The normal $v=u_0+u_1+u_2+u_3$ has squared norm $-2$. It is orthogonal to each $z_i=u_0+u_i$. Subtract the known off-diagonal terms from $E(v,z_i)$ to obtain $d_i=E_{00}+E_{ii}$. Multiply the reading by $\sqrt2$ if a unit normal was used. Then

$$
 S_{00}=\tfrac14\sum_i d_i,\qquad
 S_{ii}=d_i-S_{00},\qquad S_{ij}=E_{ij}\quad(i\ne j).
$$

The four sections give rank nine. Adding the trace gives determinant of absolute value four. For a realizable timelike section with unit spacelike normal $n$, tangent $z$ and $K(U,V)=g(\nabla_U n,V)$, contracted Codazzi gives $\mathrm{Ric}(n,z)=(\operatorname{div}K-d\,\operatorname{tr}K)(z)$. Subtract $3J(n,z)$ to obtain the mixed reading. All sections must use the same point and fields.

### One number on each connected component

Contracted Bianchi and symmetry of each scalar Hessian imply

$$
 \nabla^\mu E_{\mu\nu}=-3\sum_a b_a\partial_\nu\Phi_a,\qquad
 d(e^{-2\Sigma}\lambda)=-e^{-2\Sigma}
       \left(\operatorname{div}_g S+\tfrac12 R_*\,d\Sigma+
                         \tfrac32 b_-\,dD\right).
$$

The second identity follows by writing $3b_+=R_*-4\lambda$. Consequently

$$
 S=0,\quad w=0,\quad b_-=0
 \quad\Longleftrightarrow\quad
 E=C e^{2\Sigma}g,\qquad b_0=b_{15}=-\tfrac23 C e^{2\Sigma}
$$

for a constant $C$ on the component. The forward implication uses connectedness. Substitution proves the converse. No division by a field gradient occurs.

[The missing direction](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#11-что-оставили-неподвижным) changes $\mu=\det(e)e^{2\Sigma}=\sqrt{\det(\ell_0 e)\det(\ell_{15} e)}$. Nine trace-free metric variations, opposite scalar shifts and the common scaling of §03.27.1 span the 11 directions preserving this density among the 12 field coordinates. On this family $\delta W=-C\,\delta\int\mu\,d^4x$. Counting the same number of words, or conserving their Golden mass, does not establish conservation of $\mu$.

**A decisive test.** At any one interior point take a unit timelike $u$. An independent reading $E(u,u)=0$ sets $C=0$. On an initial spacelike slice this can be evaluated using [the Gauss constraint](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#9-откуда-получить-последнее-число) before any future acceleration is known. Equivalently use one scalar counter on the same record. Its limiting signed density for $W$ is

$$
 \frac{3\det(e)}{\ell_0} b_0=-\frac{2\det(e)}{\ell_0}C e^{2\Sigma}.
$$

At fixed gain the price has the opposite sign. Either one-sided unit change whose normalized response tends to zero suffices here. This is where an actual right to a single interior comparison would matter **after** the other conditions have been established. [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) exhibits $C=15/16$ and a failure of a single calibration when the relative equation is dropped.

A zero total flux of $\nabla\Sigma$ through **all** sides of a compact subregion of positive volume also fixes $C$. Integrate $b_+=-4Ce^{2\Sigma}/3$ and apply the divergence theorem. [A chain of overlapping patches](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#19-как-интерпретировать-лишнюю-ветвь) passes a zero calibration along if the same value of $e^{-2\Sigma}\lambda$ can be evaluated on each overlap. Appending a word to a clock does not guarantee either boundary condition.

If the whole metric equation is already known there is a shorter argument. For $E=0$, either $b_-=0$ or $w=0$ suffices. In the first case $b_+d\Sigma=0$. On the open set where $b_+\ne0$, $\Sigma$ would be locally constant, contradicting $b_+=\Box_g\Sigma$. In the second case $b_+=0$ and the same argument applies to $b_-dD=0$. The [circle example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) shows what the metric alone misses. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0426-two-wave-equations-from-the-shape-of-a-curve) classifies the possible error and measures it on a regular field curve.

### What survives small errors

For a [stability estimate](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#12-как-контролировать-малые-ошибки) let $U$ be a fixed coordinate cube, with uniform bounds on $g,g^{-1},\Phi_a$ and their first derivatives. Use positive component $L^2(d^4x)$ norms. Choose bounded unit timelike $u$ and fixed $\rho\ge0$ of integral one in $L^2(U)$. With $A=\int\rho E(u,u)$,

$$
 \|E\|_2+\|b_0\|_2+\|b_{15}\|_2
 \le C_U\big(\|S\|_2+\|R_*\|_2+\|b_-\|_2+|A|\big).
$$

Indeed the identity for $q=e^{-2\Sigma}\lambda$ bounds $\|dq\|_{H^{-1}}$ by the first three errors, moving the derivative of $S$ onto the test function. For $f=q-\bar q$, take $V\in H^1_0$ with $\operatorname{div}V=f$ and $\|V\|_{H^1}\le C\|f\|_2$ by [Durán, Theorem 3.2](https://arxiv.org/pdf/1103.3718). Then $\|f\|_2^2=-\langle dq,V\rangle$. The coefficient of $\bar q$ in $A$ is $\int\rho e^{2\Sigma}$, bounded away from zero. This controls the mean, then $\lambda$ and both scalar errors. A single point cannot replace the fixed average in this norm.

The estimate concerns smooth interpolants. Weak convergence of derivatives alone can leave an additional stress. For example $k^{-1}\sin(kx)$ vanishes uniformly while the square of its derivative has weak limit $1/2$. Control the quadratic terms of both the fields and the connection. [Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0242-which-difference-detects-a-missing-mode) explains the lattice obstruction. For the [original clock](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж-все-уравнения-необходимость-и-восстановление) one must still bound the gain, the full lift, every earlier issue and all independent responses. In particular, varying $K=h\omega$ costs a factor $1/h$ relative to a variation in $\omega$. The continuum reduction cannot supply this rate.

## 07.54 What one causal interval can measure

The [event study](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#6-как-выбрать-события-d0) uses [pair counts to recover the metric response](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#7-как-получить-тензор-из-долей-пар) from ten directions and uses three more to test it. Combining its pair statistic with triples gives another option. Within **one** small interval we can test the timelike component $E(u,u)$, the trace, and both scalar equations. This directly measures the missing number in §07.53 under the hypotheses there. The reduction below uses no field value at the centre or at either tip.

### What a sample must represent

Take a convex normal neighbourhood of a common physical centre. The tips lie on a timelike geodesic at proper times $\pm\tau/2$, with unit tangent $u$ at the centre. Use only the $N$ interior events with equal sampling weights for physical volume. For each event $i$ let $p_i,q_i$ count all strict predecessors and successors. Then

$$
 C_2=\sum_i p_i=\sum_i q_i,\quad C_3=\sum_i p_iq_i,\quad
 f_k=C_k/(N)_k,\qquad (N)_k=N(N-1)\cdots(N-k+1).
$$

Use the [order and measure tests in Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) first. In particular, the order of whole packets in a single path fails the flat test. The three-chain measurement requires at least one triple. In [one order on 225 vertices](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0642-a-test-using-only-the-event-order) both flat means hold exactly even though the width is only 25. Count the four-chains before interpreting either of the Ricci estimates.

For volume sampling the flat fractions are $1/20$ and $1/2100$. Apply [Roy, Sinha and Surya, equations (9), (31)–(32), (53)](https://arxiv.org/pdf/1212.0631) to the expected counts. Divide the $k$-chain expression by the $k$th power of the volume factor. In dimension four their coefficients are $\alpha_k=-4k/[12(4k+2)(4k+6)]$ and $\beta_k=4k/[12(4k+6)]$. Subtract $k$ times the first-order volume coefficients and reverse the scalar curvature sign for $(+---)$. For independent uniform points conditioned on $N$ the same ratio is the probability that a specified ordered tuple forms the chain. This gives the leading equations

$$
\begin{aligned}
 d_2&=(1-20f_2)/\tau^2=(2R+6R_{uu})/315+o(1),\\
 d_3&=(1-2100f_3)/\tau^2=(4R+14R_{uu})/315+o(1),\\
 R&=(2205d_2-945d_3)/2+o(1),\qquad
 R_{uu}=-315d_2+315d_3/2+o(1).
\end{aligned}
$$

The observed fractions must differ from their volume values by $o(\tau^2)$. A formula for the mean alone supplies no such guarantee. The large coefficients in the inverse matter for errors.

### Three averages of the same two fields

Write $\Phi=(\Phi_0,\Phi_{15})$. Normalize each of the following weights by its own sum. Call the resulting two-component means $m_j$ and the mean squared deviations from these means $v_j\tau^2$. The square sums both field components. The last two columns are moments of unit-duration flat normal coordinates in the rest frame of $u$.

| Index | Event weight | Interpretation | Time square $a_j$ | One spatial square $c_j$ |
|---|---|---|---:|---:|
| 1 | $1$ | Event | $1/60$ | $1/30$ |
| 2 | $p_i+q_i$ | Uniform choice of an endpoint of a strict pair | $17/420$ | $2/105$ |
| 3 | $p_iq_i$ | Middle of a strict triple | $1/84$ | $1/63$ |

For the table, put $X=(t,\mathbf x)$, $r=\|\mathbf x\|<1/2-|t|$ and $F_\pm=((1/2\mp t)^2-r^2)^2$. These are the volume fractions of the two subintervals at $X$. Average against $1,(F_++F_-)/2,F_+F_-$ with the flat volume element. Their normalizers are $1,1/20,1/2100$. For each moment integrate $t^2$ or $r^2/3$ with radial element $4\pi r^2\,dr\,dt$ and divide by the weighted volume. [The exact calculation](../05_EXPERIMENTS/CausalIntervals/check_interval.py) also tests the signs on nonconstant volume densities.

In scaled normal coordinates assume the three sampling laws have first moments $o(\tau)$ and second moments equal to the table up to $o(1)$, with mixed entries $o(1)$. For a smooth small physical diamond, the metric in those coordinates differs from its central value by $O(\tau^2)$. The volume factors differ by that order and the coordinate light speeds lie between $1-C\tau^2$ and $1+C\tau^2$. The two flat cones bound the local future sets by integration along a causal curve and by the straight segment in the narrower cone. The volume of the difference on a bounded scaled box is $O(\tau^2)$. Apply the same estimate to each of the finitely many relations in a pair or triple. Thus the integrals differ from the symmetric flat ones by $O(\tau^2)$ for bounded integrands. A dependent record has to meet the moment and count bounds separately.

Let $H_a=\nabla^2\Phi_a$. Taylor expansion at the physical centre $o$ gives

$$
 \begin{aligned}
 (m_j)_a &=\Phi_a(o)+\tfrac12\tau^2
      [(a_j+c_j)H_a(u,u)-c_j b_a]+o(\tau^2),\\
 v_j &=(a_j+c_j)J(u,u)-c_j\operatorname{tr}_gJ+o(1).
 \end{aligned}
$$

The variance uses its own mean since the squared mean displacement is $O(\tau^4)$. Eliminate the unknown centre and the longitudinal Hessian in the first line. Solve the second line using $j=1,2$. This yields

$$
 \begin{aligned}
 (b_0,b_{15})&=\frac{-1050m_1+735m_2+315m_3}{8\tau^2}+o(1),\\
 J_{uu}&=(-240v_1+420v_2)/13+o(1),\\
 \operatorname{tr}_g J&=(-750v_1+630v_2)/13+o(1).
 \end{aligned}
$$

A constant shift of either field cancels exactly. The interval itself must still have the stated geometric meaning. Using the field at a coordinate midpoint in the earlier mean-minus-centre test can give a spurious $2\sqrt2/3$ on the [straight history](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#9-одна-метрика-разные-уравнения).

### One absolute comparison

Now form $\lambda=(-R+3\operatorname{tr}_gJ)/4$ and $E_{uu}=R_{uu}-R/2-3(J_{uu}-\operatorname{tr}_g J/2)$. An alternative uses pairs alone,

$$
 B=\tfrac{315}2 d_2+(4410v_1-5670v_2)/13
     =3S(u,u)-7\lambda+o(1).
$$

For an independent algebraic check use $L=\sum_{i\prec j}(\Phi_j-\Phi_i)/(N(N-1))$. In the flat ordered pair the three future-directed increments from tip to tip are exchangeable. Permuting the increments preserves their sum, the cone constraints and the integration measure. Their mean is $u/3$ at unit duration. Multiplying by the pair fraction gives $L/\tau=\partial_u\Phi/60+o(1)$ under the corresponding first moment bound. Hence another expression for the same limit is $315d_2/2+90v_1-48600\,|L|^2/\tau^2$.

On the family of §07.53 this test has limit $-7Ce^{2\Sigma}$. A **single shrinking family** at one point with $B\to0$ then fixes $C=0$ throughout the component. A finite sample cannot establish this limit. Without the nine projections a zero of $B$ alone permits cancellation between $S$ and $\lambda$. [The tests](../05_EXPERIMENTS/CausalIntervals/README.md) recover $-105/16$ on the extra expanding solution. In the admitted family, the [first-return test](#reading-the-field-test-directly-from-the-record) makes the normalized response vanish. A measurement on another apparatus tests that conclusion on its own data.

### Compare a pair count directly to the price

Use the rest frame at one point, in coordinates with $e=I$ there. Let $d$ be the signed limiting density of the $e^0{}_0$ variation of $W$, before the sign reversal in the bill. Then $d=-E_{00}$. Let $I$ be the limit of $(I^{(0)}_x-I^{(15)}_x)/h^4$. Combining the **pair** expression for $B$ with [the independent clock readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) gives

$$
 \begin{aligned}
 S_{00}&=(B-7d)/10,\qquad \lambda=(-B-3d)/10,\\
 b_0&=(-2w-4\lambda+I)/6,\qquad
 b_{15}=(-2w-4\lambda-I)/6 .
 \end{aligned}
$$

Indeed $B=3E_{00}-10\lambda$ and $I=3b_-$. Neither the triple count nor either individual scalar variation enters these formulas. They can therefore be used as checks. On the reduced family of §07.53 the three determinations must satisfy

$$
 B=7d=\tfrac72\ell_0\,\partial_{\ell_0}W\big|_{\rm density}
   =-7C e^{2\Sigma}.
$$

For $C\ne0$, $|d|$ stays separated from zero. With $n=4^j$, $T=n^{12}\sqrt n$ and $N_D=(n/16)^4$ the [old address](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first) tolerates only $9/(8\sqrt n)$. Thus if both old readings must succeed at the **same** physical point along this sequence, even for one chosen side of the temporal comparison, $C=0$. This last step uses the stated order, a regular lift, the same gain on both settings and negligible other price changes at the normalized scale. It presupposes all three reduced conditions throughout the component. If $S$ is unknown this single address cannot replace the other field equations.

The [joint test](../05_EXPERIMENTS/CausalIntervals/check_price.py) compares the two procedures on four smooth backgrounds with matching derivatives through order two. To use the result on an actual record, the event distribution and the price must refer to that same record with an independently fixed clock and scale.

### Which readings fail on the same mesh?

At $n=1024$ the bound for [the first return](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#reading-the-response-from-the-first-return) is $9/256$. Use both signs of all 74 changes in the [five preparations](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#пять-полей-для-численной-регрессии). The four homogeneous centres have $e=I$. The transverse test uses its actual diagonal coframe at $(x,y)=(1/5,-1/7)$. The table records how many interior marks are reached for **each** sign. All other rows are within the bound.

| Preparation | Temporal column | Each spatial diagonal | $\ell_0$ | $\ell_{15}$ |
|---|---:|---:|---:|---:|
| Straight field trajectory | 0 | 0 | 0 | 0 |
| Two transverse gradients | 0 | 0 | 0 | 0 |
| Circular field trajectory | 0 | 0 | 18 | 22 |
| $a=\sqrt t$ without fields | 21 | 7 | 0 | 0 |
| $a=t^{3/4}$ with $C=15/16$ | 26 | 26 | 53 | 53 |

For the last row the temporal magnitude is between $26\cdot9/256$ and $27\cdot9/256$. Each scalar magnitude is between $53\cdot9/256$ and $54\cdot9/256$. These intervals come from the returned letters alone on the specified inputs. The [two independent integer calculations](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md#что-видно-при-первом-возврате) agree, including the signs obtained using the earlier polarity. Both signs of six coordinates fail even though the relative current vanishes and the scale response has magnitude below $6\cdot10^{-8}$.

The first two rows give bounds at this mesh. Exact zeros cannot be inferred from an unchanged letter. The circular trajectory shows why testing only the metric would miss a failed field equation. The fourth row shows why testing only the two fields would miss a metric error.

### Nine directions and four checks

With a common frame use the six boosts $(5/4,\pm 3\mathbf e_i/4)$ and the three $(9/7,4(\mathbf e_i+\mathbf e_j)/7)$ for $1\le i<j\le3$. Write $d_{\pm i},d_{ij}$ for their $E_{uu}$ estimates and take one independent trace $4\lambda$ from the first boost using triples. In the limit,

$$
 \begin{aligned}
 E_{00}&=(36\lambda+8\sum_i(d_{+i}+d_{-i}))/84,\\
 E_{0i}&=4(d_{+i}-d_{-i})/15,\qquad
 E_{ii}=(8(d_{+i}+d_{-i})-25E_{00})/9,\\
 32E_{ij}&=49d_{ij}-81E_{00}-72(E_{0i}+E_{0j})-16(E_{ii}+E_{jj}).
 \end{aligned}
$$

These equalities follow by contracting the same symmetric tensor with each velocity. The trace is a tenth scalar datum. With the [original thirteen directions](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#10-десять-направлений-и-три-контроля), the rest direction and the final three are now independent checks of the fit. Compare the trace and both wave readings across all directions as well. Shared events induce correlations, so these checks need not be statistically independent. If triples are too noisy, the original ten-direction estimate and its three checks remain available.

## 07.55 Testing the field equations on the same events

Choose the test from the available observations. The field equations in §07.53 refer to one frame, one pair of fields and the same centre. A synthetic interval or a clock computed from a fitted metric can check an identity. A physical test needs its own observations and calibration.

### The event test comes first

The [order test in Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0642-a-test-using-only-the-event-order) checks whether a sampling model is plausible before estimating curvature. It has a further use on a curved background. Set $d_4=(1-705600 f_4)/\tau^2$ with the same proper duration as in §07.54. Substitution of $k=4$ in the [small-diamond expansion](https://arxiv.org/pdf/1212.0631#page=9) gives

$$
 d_4=(28R+108R_{uu})/1485+o(1),\qquad 70d_2-84d_3+33d_4=o(1).
$$

The second equation eliminates **both** curvatures. To check it, form the three deficits before division. Their weighted sum must be $o(\tau^2)$ under the sampling assumptions of §07.54. On the 225-event example that sum is $-191180/8251$. A single noisy interval cannot establish the limiting rate.

An [independent integration](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_interval.py) fixes the second event $X$ in a four-chain. The first event lies in its past interval, the last two form an ordered pair in its future interval. The weight is $F_-F_+^2/20$ with $F_+$ the future volume fraction. In a unit flat diamond the cross moments of the earlier and later endpoints of an ordered pair are $-3/140$ for time and $1/105$ for one spatial coordinate. These follow by averaging each coordinate of the earlier point times the corresponding conditional midpoint of the later point. Retaining these terms in the product of four volume densities gives the displayed coefficients for a general quadratic conformal density.

### Ten fitted directions and three independent checks

For the original [ten-direction construction](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#10-десять-направлений-и-три-контроля), use the rest direction and the nine boosts of §07.54. Keep the last three directions outside the fit. With separately measured geodesic centres use these normalized readings

$$
 P=315d_2/2,\qquad D=\langle|\Phi-\Phi_c|^2\rangle/\tau^2,\qquad
 A_a=\langle\Phi_a-\Phi_{a,c}\rangle/\tau^2 .
$$

Here $D$ denotes the quadratic reading, distinct from the field difference in §07.53. At leading order these are evaluations of symmetric tensors. [The flat second moments](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#8-две-проверки-на-тех-же-событиях) give $D=J/20-g\operatorname{tr}_gJ/30$ and $A_a=\nabla^2\Phi_a/40-g b_a/60$. Moreover $P=3\operatorname{Ric}+g R$. Write $M$ for the inverse of the ten-row matrix with columns $2u^i u^j$ for $i<j$ and $(u^i)^2$ on the diagonal. Write $e$ for the column of the components of $\eta$ in that order. The trace row is

$$
 L=e^\top M=(28/3,-8/9,-8/9,-8/9,-8/9,-8/9,-8/9,0,0,0).
$$

To [test the field equations directly](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#13-прямая-проверка-полевых-уравнений), apply the following matrices to the ten measured values before estimating the error,

$$
 E=(M/3-5eL/42)P+(-60M+6eL)D,\qquad b_a=-24L A_a
$$

in the limit. The trace of $P$ is $7R$ and that of $D$ is $-\operatorname{tr}_g J/12$, which proves both coefficients in the metric formula. The following are the absolute row sums of the [composed maps](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_interval.py).

| Entry of $E$ | Error multiplier for $P$ | Error multiplier for $D$ |
|---|---:|---:|
| $00$ | $89/63$ | $36$ |
| $0i$ | $8/45$ | $32$ |
| $ii$ | $187/189$ | $228$ |
| $ij$, $0<i<j$ | $188/135$ | $752/3$ |

For independent componentwise error bounds, multiply the two entries by their respective bounds and add. Each row is sharp for that error model by choosing the input signs to match the coefficients. The wave multiplier is $352$. Include sampling and centring errors before applying the table. With coordinate endpoints $\pm T u/2$, the geodesic equation gives the coordinate midpoint shift $T^2\Gamma(u,u)/8+o(T^2)$. Dropping it changes a limiting wave by a finite amount, as in [the straight-field test](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#9-одна-метрика-разные-уравнения).

### Check the same energy with a spatial boundary

Form a small spatial ball by exponentiating the plane orthogonal to $u$ at the event. Let $r$ be the radius of a Euclidean ball of **the same volume**. For the area difference $\delta A$ from that ball, [Jacobson, Eqs. (5)–(7)](https://arxiv.org/pdf/1505.04753#page=2) gives $G_{uu}=-15\delta A/(4\pi r^4)+o(1)$. Consequently

$$
 \frac{\delta A}{\pi r^4}+21(5d_3-11d_2)=o(1),\qquad
 E_{uu}=-\frac{15\delta A}{4\pi r^4}-\frac{405v_1+315v_2}{13}+o(1).
$$

The first identity uses $G_{uu}=315(5d_3-11d_2)/4+o(1)$. The second follows from the two field variances in §07.54. Fix the area unit independently of the metric equation. This is a geometric check. A [balance law](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#12-почему-равновесие-требует-основания) between energy and entropy would need separate physical evidence.

For a spatially flat expanding metric with $a(1)=1$ and $H=\dot a(1)$, a radial spacelike geodesic of length $s$ has $t''(0)=-H$ and $a(t)^2 x'=1$. Thus the areal radius $a(t)x=s-H^2s^3/6+O(s^5)$ and integration gives $r=s-H^2s^3/15+O(s^5)$. The equal-volume comparison returns $3H^2$. Using the geodesic radius $s$ directly returns $5H^2$, while an intrinsic ball on the flat constant-time slice gives zero. These are different surfaces and comparisons.

### Two clock readings per event

There is a shorter test when clocks supply more than the order in §07.54. It uses the same physical volume and fields. For each event record the **squared geodesic proper times** $a$ from the past tip and $b$ to the future tip in a common unit. A route with waiting time measures something else.

Take a volume average $\langle\cdot\rangle$ in the diamond. For calibrated cells use their positive volumes. Set

$$
 \begin{aligned}
 s&=(a+b)/2,& \mu&=\langle s\rangle,& L^2&=6\mu,\\
 x&=1-\frac{5\langle a^2+b^2\rangle}{18\mu^2},&
 y&=\frac{5\langle ab\rangle}{3\mu^2}-1 .
 \end{aligned}
$$

Use weights $1$ and $s$ in turn. Let $m_0,m_1$ be the two vector means of $\Phi$ and $V_0,V_1$ the corresponding mean squared deviations, summed over both fields. Divide each weighted sum by its own mass. Keep the variances in their original units.

**One pass suffices.** For duration $\tau\to0$ and a smooth common centre,

$$
 \begin{aligned}
 E(u,u)&=\frac{60}{L^2}(15x-3y-V_1)+o(1),\\
 \lambda&=\frac{90}{L^2}(3x-2y+V_1-V_0)+o(1),\\
 (\Box_g\Phi_0,\Box_g\Phi_{15})&=\frac{240}{L^2}(m_1-m_0)+o(1).
 \end{aligned}
$$

These formulas do not use the event graph, the field at the centre or an independently supplied tip separation. On the reduced family of §07.53, $60(15x-3y-V_1)/L^2$ tends to $C e^{2\Sigma}$. Its negative is the limiting temporal density $d$ in §07.54. The zero test concerns this **ratio**. The numerator alone tends to zero even on the extra branch. A fixed common change of squared time unit rescales the three estimates together. Different units on the two arms spoil the test.

### Where the constants come from

Use the same $(+---)$ convention as in §07.54. Work in normal coordinates at the past tip, rescaled by $\tau$. The future tip is $(1,0)$ and $X=(t,\mathbf z)$, $r=|\mathbf z|$. Put $A=t^2-r^2$, $B=(1-t)^2-r^2$ and $U=\operatorname{Ric}(u,u)$. For orientation see the [small diamond expansion](https://arxiv.org/pdf/hep-th/0703098#page=3) and [the coordinate expansion of the world function, §III](https://arxiv.org/pdf/1204.0794#page=7). The following moments weight individual events.

With the curvature at the past tip we have

$$
 \begin{aligned}
 a/\tau^2&=A,&
 b/\tau^2&=B-\tfrac{\tau^2}{3}R_{i0j0}z^iz^j+O(\tau^3),\\
 dV/\tau^4&=\left(1-\tfrac{\tau^2}{6}\operatorname{Ric}(X,X)+O(\tau^3)\right)d^4X .
 \end{aligned}
$$

The radial geodesic from the past tip is straight. For the other segment insert the normal metric expansion on the straight line to the future tip. The quadratic curvature term is constant there by antisymmetry. Deflecting the segment by $O(\tau^2)$ in the rescaled coordinates changes its energy only at higher order. In an angular average $R_{i0j0}z^iz^j$ gives $-Ur^2/3$.

For a flat average $[\,\cdot\,]$ over $r<\min(t,1-t)$ use $96r^2\,dr\,dt$. In the table $T=[ft^2]/[f]$, $D=[fr^2]/(3[f])$. The last column is the additional coefficient of $U\tau^2$ in the integral divided by $[f]$.

| Flat weight $f$ | $[f]$ | $T$ | $D$ | Boundary or clock |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $4/15$ | $1/30$ | $1/12$ |
| $A$ | $1/6$ | $3/8$ | $1/40$ | $1/10$ |
| $A^2$ | $1/20$ | $16/35$ | $2/105$ | $1/9$ |
| $AB$ | $1/60$ | $37/140$ | $3/140$ | $1/12$ |

For $f=A^k$, the future cone moves radially by $\tau^2 U(1-t)/18$ on average. Its contribution is

$$
 \frac{16}{3[f]}\int_{1/2}^{1}(1-t)^3(2t-1)^k\,dt .
$$

Moving the intersection of the two cones gives no first variation because the two radii agree there. For $AB$ the integrand vanishes on the cone. The change inside gives $[Ar^2]/(9[AB])$ instead. The volume element adds $(DR-(T+D)U)/6$ in each row. Divide by the volume, subtracting $R/180+U/30$ from the relative coefficient. Reversing the two tips gives the same second-order coefficients. Transporting the curvature to the centre costs $O(\tau^3)$ in these equations.

$$
 \begin{aligned}
 6\mu/\tau^2 &=1-\tau^2 R/720+O(\tau^3),\\
 10\langle a^2+b^2\rangle/\tau^4 &=1-\tau^2(R/420+U/630)+O(\tau^3),\\
 60\langle ab\rangle/\tau^4 &=1+\tau^2(-R/504+U/420)+O(\tau^3).
 \end{aligned}
$$

Thus $2520x/L^2\to4U-R$ and $1260y/L^2\to R+3U$. At the midpoint, the flat time and single spatial second moments are $(1/60,1/30)$ for the ordinary average and $(1/40,1/40)$ for the $s$ average. In midpoint normal coordinates the metric, cone and dimensionless weights first change at order $\tau^2$. Normalization cancels the constant field and reflection kills the flat linear term. Subtracting the two Taylor means leaves $\tau^2\Box_g\Phi/240+O(\tau^3)$. For $J=\sum_a d\Phi_a\otimes d\Phi_a$,

$$
 L^2J_{uu}=80V_1-60V_0+O(\tau^3),\qquad
 L^2\operatorname{tr}_g J=120(V_1-V_0)+O(\tau^3).
$$

In particular the matter energy uses only $V_1$. Substitution into $E=G-3(J-g\,\operatorname{tr}_gJ/2)$ proves all three formulas. The nine directions of §07.54 still recover the tensor.

### Comparing one issued record with its price

If the actual durations are unavailable, the regular lift itself gives a **geometric prediction**. This comparison checks whether the price and the indicated metric give the same source. It cannot establish how physical influences travel between events.

Use the four [issued columns and both scales](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77б-что-именно-записано-у-четырёх-предъявителей) on the same mesh as the price. Form $g_h=e_h^t\eta e_h$, $\Phi_{a,h}=\log\ell_{a,h}$ and give each cell weight $h^4|\det e_h|$. Equivalently, if the four displacements of (Ск21) are available, division by $h$ gives the columns up to $O(h)$ since the bounded linear transports differ from identity by $O(h)$. Do not assign one cell to every encoding of a name.

Suppose the fields converge uniformly to a regular $C^3$ centre with error $O(h)$ on a fixed interior patch. Around the price reading $c$ choose tips $c\pm\rho u/2$ in a time-oriented chart with timelike time covector. Here $u$ is unit timelike at $c$. The geodesic midpoint differs from $c$ by $O(\rho^2)$ and $\tau/\rho\to1$. For a segment from $z$ to $z+d$ let $m=z+d/2$ and $A=\Gamma_c(d,d)$, with the Levi-Civita coefficients of the smooth metric. For $|d|=O(\rho)$ use the signed squared interval

$$
 \mathcal S(z,z+d)=
  \tfrac16(g_z+4g_m+g_{z+d})(d,d)-\tfrac1{12}g_c(A,A).
$$

To see the correction, parametrize the straight segment by $m+td$, $|t|\le1/2$. Simpson integration of its metric energy has error $O(\rho^5)$. The geodesic equation with fixed endpoints adds $\delta(t)=A(1/4-t^2)/2+O(\rho^3)$ in $C^1$. Integrating by parts, the first change in energy is $-2\int g_c(A,\delta)=-g_c(A,A)/6+O(\rho^5)$. The velocity square adds $g_c(A,A)/12+O(\rho^5)$. The sum gives the stated formula even close to a null direction.

Take the nearest available metric values and estimate the first derivatives at $c$ by centred differences over distance $\rho$. The error in $\Gamma_c$ is $O(\rho^2+h/\rho)$. The resulting squared intervals have absolute errors $O(\rho^5+h\rho^2)$. In a box containing the diamond, keep the cells between the tip times with both squared intervals positive.

After rescaling by $\rho$ the uncertain part of a cone has relative volume $O(\rho^3+h)$. Indeed at fixed time the squared interval has radial derivative of order $r$ near the cone, while the volume factor is $r^2$. Equivalently one can integrate a strip of width $O(\rho^3+h)$ in $r^2$ in normal coordinates at its tip. Grid cells straddling the boundary contribute $O(h/\rho)$ more. The same bound controls ordinary quadrature of the smooth scaled moments. Their limiting denominators are nonzero. After division by $L^2$ the total error in the three estimates is

$$
                  O(\rho+h/\rho^3).
$$

For example $\rho=h^{1/4}$ suffices. This reasoning uses no field equation. On the regular stationary internal section, [§03.27](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity) independently gives the signed temporal density $-E(u,u)$ in the aligned frame and the scalar densities $3\Box_g\Phi_a/\ell_a$ per unit volume. Compare each sign before averaging and include the measured gain. On the extra branch the clock estimate stays away from zero while the old tolerance $9/(8\sqrt n)$ vanishes. An error tending to zero suffices to exclude any fixed nonzero limit. Certifying acceptance at a particular finite resolution would need a quantitative error smaller than the available margin.

In [the joint calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_clocks.py) the homogeneous profiles allow radial integration. One route reads interpolated columns and fields on the issued grid. In this test the values are rounded to $h^6$, so even a centred difference over one mesh step suffices. The other solves the geodesic boundary problem in conformal time. At $\rho=1/256$ on the extra branch, the two energy readings are $0.93750259$ and $0.93750161$. The signed temporal price gives $0.93750000$ after changing sign. Omitting the bending term gives $-2.64844$. Dropping the metric volume in the proper time chart gives $-17.62502$. The [code and data format](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md) distinguish the two clock readings from the order measurement.

## 07.56 Five geodesics for energy, seven for curvature

For the issued record use [the two legs already present in each square](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return). Here is a different experiment for an observer with access to elapsed times. It dispenses with event counting and volume calibration. It requires control of **which geodesics** the clocks follow.

In a convex normal neighbourhood of a point $o$, take a rest frame for $g_o=\eta$ and the future unit tangents

$$
 v_0=(1,0,0,0),\qquad v_1,\ldots,v_4=(2,x,y,xy),\quad x,y\in\{1,-1\}.
$$

Use the order $(+,+),(+,-),(-,+),(-,-)$. For $i<j$ let $D_{ij}(t)$ be the **squared** proper time on the geodesic from $\exp_o(-t v_i)$ to $\exp_o(t v_j)$. The path through $o$ would take exactly $2t$ and lose the signal. Use the same rays at $t=r$ and $t=r/2$. For context see [Brewin, §9](https://arxiv.org/pdf/0903.2087#page=11) for the length expansion and [Puetzfeld, Obukhov and Lämmerzahl](https://arxiv.org/pdf/1805.10673) for a clock experiment using a reference frame.

**Cancel the relative velocity.** In the convention of §07.55 put $K_{ij}=R(v_i,v_j,v_i,v_j)$. In normal coordinates the straight segment has displacement $t(v_i+v_j)$. The quadratic metric correction along it is constant after contraction, by antisymmetry. Bending first changes its energy at order $t^6$ since the displacement of the curve is $O(t^3)$ and the flat segment is stationary. Thus

$$
 \begin{aligned}
 D_{ij}(t)&=2t^2(1+g(v_i,v_j))-\tfrac13 t^4 K_{ij}+O(t^5),\\
 K_{ij}&=\frac{4}{r^4}\big[4D_{ij}(r/2)-D_{ij}(r)\big]+O(r),\\
 g(v_i,v_j)&=\frac{16D_{ij}(r/2)-D_{ij}(r)}{6r^2}-1+O(r^3).
 \end{aligned}
$$

The third line checks the directions. In a smooth metric averaging the two assignments of the past and future rays cancels the fifth-order term by reflection. Each squared time needs absolute error $o(r^4)$ for the curvature limit. [A coherent error can escape both controls](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#when-no-volume-sample-is-available).

**Contract before solving for components.** With $w_0=5$ and $w_i=-1/4$ for $1\le i\le4$,

$$
 \sum_{i=0}^4 w_i v_i v_i^\top=\eta^{-1}.
$$

The four sign vectors sum to zero and their outer products sum to $4I_3$. Consequently $U=\operatorname{Ric}(v_0,v_0)=\sum_{j=1}^4 w_jK_{0j}$ and $R=2\sum_{i<j\le4} w_iw_j K_{ij}$. For the two-component field $F_i(t)=\Phi(\exp_o(t v_i))$ use

$$
 q_i=\frac{F_i(r)-F_i(-r)}{2r},\qquad
 H_i=\frac{4[F_i(r)+F_i(-r)-F_i(r/2)-F_i(-r/2)]}{3r^2}.
$$

Then $q_i\to d\Phi(v_i)$ and $H_i\to\nabla^2\Phi(v_i,v_i)$ by Taylor expansion. Field errors $o(r^2)$ suffice. Let $j=\sum_{i=0}^4 w_i |q_i|^2$. With $U,R$ estimated from the chord data,

$$
 \begin{aligned}
 E_{00}&=U-R/2-3(|q_0|^2-j/2)+o(1),\\
 \lambda&=(3j-R)/4+o(1),\qquad
 \Box_g\Phi=\sum_{i=0}^4 w_iH_i+o(1).
 \end{aligned}
$$

Thus twenty squared chord times and twenty pairs of field values suffice for the three tests at each radius. With the hypotheses of §07.53 this fixes the same remaining constant. No central field value is needed.

**Why five?** For unrestricted scalar fields, even in flat space a quadratic form can vanish on all sampled rays and have nonzero metric trace unless their outer products span the inverse metric in linear combination. With four rays such a combination of full rank would require an invertible matrix $V$ of tangents and $\eta^{-1}=V\operatorname{diag}(w)V^\top$. Inverting forces the four directions to be mutually orthogonal. Two timelike directions cannot be orthogonal. This lower bound applies to field values confined to the chosen geodesics.

**Noise at a fixed boost.** Suppose every unit future direction satisfies $v^0\le2$, and each directional Hessian has independent absolute error at most $\epsilon$. The five weights give trace error at most $6\epsilon$. No choice of such directions improves this worst case for arbitrary symmetric Hessians. Indeed $H=\operatorname{diag}(1,-5/3,-5/3,-5/3)$ has $H(v,v)=1-2|\mathbf v|^2/3\in[-1,1]$ but metric trace six. The inputs $\pm\epsilon H$ can both yield an all-zero observed list. The bound concerns directional Hessian errors after differentiation. Raw clock and field errors still require the separate estimates above.

**The full tensor.** Add $v_5=(3,2,2,0)$ and $v_6=(3,0,2,2)$. Form the six coordinates $z=v_i\wedge v_j$ in lexicographic order $01,02,03,12,13,23$. Each reading gives $z^\top\mathcal R z=K_{ij}$ for the symmetric curvature matrix on bivectors. Take the twenty pairs except $56$ and append

$$
 R_{0123}-R_{0213}+R_{0312}=0 .
$$

On the lexicographic upper triangle use $z_a^2$ on the diagonal and $2z_a z_b$ off it. The [exact determinant](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py) has magnitude $2^{54}3^5 11^3$. The omitted chord now tests the result. Six rays give at most fifteen such sectional coefficients for twenty independent components. Seven are minimal for this recovery from the leading pair coefficients.

Contract $\mathcal R$ for Ricci. Each field differential is the limit of $\sum_{i=0}^4 w_i(\eta v_i) q_i^\top$ in columns. This gives all of $E$ and retains the curvature invisible to it. See [the wave with vanishing price response](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response).

### Predicting the times from a grid

For a mathematical comparison one can also compute these times on the issued metric. At the centre $c$ take the coordinate velocity $v=e(c)^{-1}v_i$. Write $A=\Gamma_c(v,v)$. Differentiating the geodesic equation gives the endpoint to cubic order,

$$
 c+tv-t^2 A/2+\tfrac{t^3}{6}
 \big[2\Gamma_c(v,A)-(\partial_v\Gamma)_c(v,v)\big]+O(t^4).
$$

For a $C^4$ lift with uniform error $O(h)$ take centred differences at spacing $r$ to compute $\Gamma,\partial\Gamma$. For $h=o(r^3)$ their errors are $O(r^2+h/r)$ and $O(r^2+h/r^2)$. Hence the endpoint error is $O(r^4+rh)$. Using [the segment formula](#comparing-one-issued-record-with-its-price) gives error $O(r^5+hr^2)$ in the squared time. Thus $r=h^{1/4}$ suffices. The [replay](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md#пять-или-семь-геодезических) uses the issued integers and compares each sign before any averaging of the price. Times predicted this way test the computation. A physical comparison needs independently observed times.

## 07.57 A worked test of the gravity claim

The [study of the missing equation](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#1-d0-и-недостающее-уравнение) poses a concrete question. Suppose a history passes every comparison of mixed fluxes, every local scale test and the relative scalar equation. Is that enough to derive gravity with the two specified scalar fields? **No.** There is a smooth expanding history with exactly those properties. At unit time its energy error is $15/16$. Its two scalar errors are both $-5/8$.

There is a precise repair on smooth connected regions, once the independent link and internal equations hold. The [calculation in Book 07](#0753-which-equation-is-missing) leaves one constant. One absolute energy comparison fixes it. This example shows why the allowed operations have to be specified before concluding that a solution passes.

| Step | What would decide the issue? |
|---|---|
| [Identify the operation](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#1-как-проверить-вывод-ото-из-d0) | [Which holder can distinguish the histories before the deadline?](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time) A final answer can arrive too late. |
| Compare full prices | [Change the scales on the issued data](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) and keep both sides of every independent field variation. |
| Identify the events | [Exclude packet order and uncontrolled registration density](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) before interpreting a graph as a spacetime sample. |
| Check the result | With the issued record use [the two legs before a return](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return). With physical volume use [order](#0754-what-one-causal-interval-can-measure) or [clock moments](#two-clock-readings-per-event). With calibrated [geodesics](#0756-five-geodesics-for-energy-seven-for-curvature) the volume is unnecessary. |
| Try to refute it | [Change the relative payment](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term), [bend a scalar trajectory](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace) and [test a null source](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0910-a-scalar-wave-and-a-change-in-the-metric-source). |

[Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0530-four-ways-to-reject-a-gravity-interpretation) gives the controls. In the [accepted family](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале) the receiver must give the old answer on the first return. The full price tests both signs of all 74 variations, including the temporal one that rules out this expanding solution. A different apparatus would need its own derivation.

**What if the first return is inaccessible?** [Compare the two commands at the end](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread). A reader can tell which preparation was sent. A reader can also tell whether the commands differed on any given signed word. On wrong fields these two tests can succeed in separate trials. [The exact loss in Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-still-be-asked-after-an-exact-answer) tests whether the second question is still answerable once the first has been answered. Specifying the records that must survive a reading is part of the physics.

## Sources for the historical notation

All historical manuscript provenance notes (`GOLDEN`, `v17`, `CVFT.v5`) have been moved to [02_REGISTRY/LEGACY_CROSSWALK.md](../02_REGISTRY/LEGACY_CROSSWALK.md).
