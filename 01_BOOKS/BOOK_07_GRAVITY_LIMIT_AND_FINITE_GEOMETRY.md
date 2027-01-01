# BOOK 07 — Gravity Limit and Finite Geometry

**What follows on one admitted family?** For a specified experiment with the action of [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity), [two old answers](#two-old-answers-on-one-clock) constrain the full price. On convergent regular records this leads to the local Einstein equations with two scalar fields. [The reverse direction](#the-two-directions-of-the-limit) lifts every computable regular solution in scope. [One energy comparison](#0753-which-equation-is-missing) detects a false shortcut in which all mixed fluxes and local scale checks agree.

**Standard-language guide.** A record stores information available to a later test. A projection selects degrees of freedom in a specified space. An operator on that space can have a spectrum, a heat trace and a first variation. A physical source requires the last of these on the full space of allowed changes. See the [vocabulary](../02_REGISTRY/VOCABULARY.md).

## 07.0 From verification to the field equations

The [full proof](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) specifies a task with its holders, connections, widths and deadlines. The [joint construction](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-history-for-all-applications) uses that same family throughout. To test a step, use the [evidence index](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md) and [assembly](../02_REGISTRY/gr_assembly/VIEW.md#obligations).

The [A–D contract](../02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md) asks for both directions on one local family. The [price calculation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification) uses specific access rights and the work law of Book 03. Deriving these from the process of verification remains open. [External review](../02_REGISTRY/STATUS_BOARD.md) remains outstanding (`GR_closed=false`). [The supporting examples](#0758-what-the-supporting-examples-test) show which parts of this comparison require additional data.

### Unified D0 → GR closure architecture (three mathematical nodes)

The two-pass finite-clock line of §07.0 and the condensed noncommutative spin-Dirac line (`NoncommutativeDiracPropinquity`, `ContinuumSpinDiracSpectralLimit`, `PalatiniLovelock4D`, `QuadraticMetricNullCone`, `LeviCivitaGeodesicBianchi`, `NonlinearGRSolutionsODE`) are unified in [`M1CondensedGRBridge.lean`](../03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean). Using the complete **fourfold operational core of D0** (M1 + two independent verifiers + two independent measurements + four-role tuple) together with genuine proof by contradiction and condensed `[EffectiveEpi]` descent, theoretical closure of GR reduces to three explicit mathematical nodes:

1. **Curved coframe propinquity and exclusion of the crumpled phase ([`CurvedCoframePropinquity.lean`](../03_FORMALIZATION/D0/Condensed/CurvedCoframePropinquity.lean)):** lifts noncommutative Latrémolière tunnels to genuinely position-dependent curved 4D coframes $e_\mu^a(x)$ over `DirectedObjections.Point.form` ($\det g_e = -(\det e)^2$, non-translation-invariant witness $\Psi_1(u) = u + \frac{\sin(2\pi u)}{4\pi}$, $\Lambda^{\mathrm{NC}} \le c_{\max}/N \to 0$) and proves by contradiction that determinant/scale collapse and sawtooth/parity wrinkling violate two-experiment Cauchy reproducibility and two-verifier `[EffectiveEpi]` descent.
2. **Operational derivation of delivery-budget decay ([`TwoVerifierDeliveryBudgetReductio.lean`](../03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean)):** proves that the constructive two-verifier disagreement diameter on identical verified records equals exactly $2\,\mathrm{excluded}/\mathrm{gain}$, deriving $\mathrm{excluded}_N / \mathrm{gain}_N \to 0$ by contradiction from asymptotic two-verifier / two-experiment reproducibility and discharging `hdecay` directly without `Admission`.
3. **Spectral / Palatini–Bianchi Einstein closure and fate of $\Phi_0, \Phi_{15}$ ([`EinsteinSpectralClosureAndScalars.lean`](../03_FORMALIZATION/D0/Condensed/EinsteinSpectralClosureAndScalars.lean)):** classifies the exactly two role-invariant masks $\{0, 15\}$ of $\Lambda^\bullet \mathbb{R}^4$, proves the exact scalar dichotomy (unlocked §7 local mask scales yield stiff-fluid $w=+1$ coupling $3/2$ with witness $a(t)=t^{1/3}$; single-scale spin-Dirac heat-trace invariance forces $d\Phi_0 = d\Phi_{15} = 0$ by contradiction via `mismatched_fiber_mass_heat_trace_gap`, reducing to pure 4D Einstein equations), and unifies Nodes 1–2, $O(1/N^2)$ heat-trace superconvergence, `paired_frame_forces_zero` ($C=0$), and 4D Palatini–Levi-Civita–Bianchi–Lovelock rigidity.

### Two earlier results with specified sources

| Question | What the calculation gives | Boundary |
|---|---|---|
| Can all the equations hold on one curved finite example with unequal report costs? | The [interval certificate](../02_REGISTRY/research/sources/d0_original_unpadded42_2026-10-22/RESULT.json) locates a unique root in a cube of radius $10^{-24}$ on a two-cell, three-node collar. The original unpadded 0/10 code costs 1 and 2 respectively. The two real matter gradients are independent. | In this chart the [stability test](../02_REGISTRY/research/sources/d0_original_unpadded42_2026-10-22/check_unpadded42_full_source_robustness.py) uses the frozen result. For a continuous added 42-component source of sup norm at most $10^{-22}$ on the larger cube of radius $10^{-20}$ there is a root there. [The proof](../02_REGISTRY/research/A4D_ORIGINAL_UNPADDED_0_10_FULL42_SOURCE_ROBUSTNESS_2026_10_22.md) still needs this bound for an actual extra payment. Count the original report once. |
| Can exact curved examples persist under refinement? | The [nonlinear Brinkmann family](../02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md) with the configured Golden-`J2` source. All 16 coframe, 24 Lorentz-link and two matter equations hold at free interior sites on every valid mesh. | Recovery for a specified family and action. This result by itself leaves the origin of that source unspecified. |

For the second example take a local, unwrapped null interval and a smooth real two-component $\Psi$ small enough for the specified preparation. In the [null-frame convention](../02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md#L705-L715) let

```math
g=2\,du\,dv+H\,du^2-dx^2-dy^2,\qquad
H=-\lambda|\Psi'(u)|^2(x^2+y^2)+W(u,x,y).
```

Here $\lambda=\lambda_-(2^{-20})<0$ is fixed by this source. The continuum equation in [this example](../02_REGISTRY/research/A4D_EXACT_NONVACUUM_GR_MIDPOINT_C2_RECOVERY_2026_10_20.md#L324-L363) is $`G=-2\lambda\|\Psi'(u)\|^2\,du\otimes du`$. Its coupling belongs to that choice of action and sign. Take $W$ transverse harmonic of degree two or three, or a sum of such terms with smooth $u$-dependent coefficients. The five-point transverse stencil is exact on polynomials through degree three. It kills $W$ and sends $x^2+y^2$ to four.

The [independent connection equations](../02_REGISTRY/gr_assembly/sources/d0_double_null_quadratic_cartan_2026-10-19/arbitrary_brinkmann_all40.md) fix the staggering. Write $u_j=jh$. Use the [site reading](../02_REGISTRY/research/A4D_EXACT_NONVACUUM_GR_MIDPOINT_C2_RECOVERY_2026_10_20.md#L364-L416) $H_h(u_j,x,y)=H(u_j-h/2,x,y)$ and start with $\Psi_0^h=\Psi(u_0)$. Give the matter record the increment $\Psi^h_{j+1}-\Psi^h_j=h\Psi'(u_j+h/2)$. Its forward difference $D_u^+\Psi_j^h$ and the next site's coframe then sample the same midpoint,

$$
\Delta_h^\perp H_h(u_{j+1})=-4\lambda |D_u^+\Psi_j^h|^2.
$$

Thus one fixed nonlinear metric is sampled exactly. Summing the $O(h^3)$ local midpoint errors on a bounded interval gives $O(h^2)$ in the matter record. Each finite preparation must still fit its chart. In the [coarse mesh control](../02_REGISTRY/research/sources/d0_midpoint_brinkmann_c2_2026-10-20/check_midpoint_brinkmann_c2.py) the signal $0.01\sin(40\pi u)$ has derivative $-0.4\pi$ at every midpoint for $h=1/20$. Its twenty increments sum to $-0.4\pi$ despite the small continuum amplitude.

The [smooth extension](../02_REGISTRY/research/A4D_EXACT_NONVACUUM_GR_MIDPOINT_C2_RECOVERY_2026_10_20.md#9-arbitrary-smooth-dirichlet-recovery-from-the-actual-finite-records) solves a transverse Dirichlet problem. Assume an integer $r\ge2$, complete stencils, $W\in C^{r+5}$ and $\Psi\in C^{r+3}$ with bounded derivatives on the indicated outer rectangle and time interval. The estimates give order two in $C^r$ for the reconstructed metric and matter and $C^{r-2}$ for curvature on compact interiors. The exact sampling argument above uses the polynomial stencil identity.

### Two old answers on one clock

Start with a ruling on a particular answer. After losing one of four signatures the second reader has the other three, the old question $c$ and one bit $b$. For the [two orders](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) the names agree or differ by the central sign in $Q_8$. Record agreement by $0$, a change by the first name. Thus $c$ ranges over $`\{0\}\cup Q_8`$. Write $d,f$ for the old and current names of the change. On the same decoder we must have $(b=[c=d])\Leftrightarrow(b'=[c=f])$ for either proposed $b$, including a wrong answer. Hence $b'=b\oplus[c=d]\oplus[c=f]$. When $d\ne f$, exactly $c=d,f$ require correction. A reader with separate access to $d$ would face a different task.

For a missing corner $B$ the alternatives are $C\bar A D$ and $D\bar A C$ for signed names $A,C,D\in Q_8$. Put $f=0$ when they coincide and take the first otherwise. The [signed match](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) $[B=f]-[-B=f]$ equals half of $\operatorname{Re}(\bar B(C\bar A D-D\bar A C))$. In real coordinates ordered as $1,\mathsf i,\mathsf j,\mathsf k$ this is $\det[A,C,D,B]$. [Multilinearity](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L1179-L1230) and [`price_determinant`](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L1276-L1305) give the determinant of the four signed sums when the four address indices range independently. Reusing one index four times need not give that sum.

The physical effect uses a separate [joint reading rule](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-real-correction-across-declared-versions). With only one answer available to either list, only matching addresses can proceed immediately in the common labelling. The correction changes how many records must wait.

**When can the old holder detect a mistake?** In [Book 03 §03.27](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity), a pass is $`V=WF^{-1}C_*FW`$ with two exchanges $`W`$, reversible computation $`F`$ and controlled involution $`C_*`$. The old holder gets the socket back at the second $W$ while the other letter remains unavailable. Waiting for $V^2=I$ would conceal the error. The [first-return comparison](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#genuine-verification-of-prior-letter) covers every occupied name. The [count in §07.52](#reading-the-field-test-directly-from-the-record) gives $`|\Delta K_*|\le16G`$, where $`K_*`$ counts immediate returns and $G$ counts available final marks. Here $G$ is a count, distinct from the Einstein tensor below.

**How is the price fixed?** [Equal central prices](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#L1937-L1977) and even [equal completed transfers](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#source-on-h) can leave different matter weights. On the admitted clock the [early handover and coherent repetition](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price) fix the absolute and relative charges. These are separate repetitions with the same preparation. During coherent transfer there is no intervening path record. Both passes cost work. Closure after $V^2$ conjugates the whole evolution for the heat trace. The physical reading cut $P$ stays fixed. Its [outward block](#0743-where-information-crosses-a-measurement-boundary) satisfies [`D0-CVFT-F7`](../03_FORMALIZATION/D0/CVFT/BoundaryRankLocalization.lean#L46-L77), a rank bound. The actual price difference needs the occupied addresses and their charges as well.

### The two directions of the limit

**Full comparison.** Use a compact local region with an oriented nonsingular coframe $e$, bounded inverses, interior probes and a fixed boundary collar. Uniform bounds through six derivatives suffice for the smooth centres in [§7.7f](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#price-in-physical-variables). The [two individually testable invariant exterior addresses](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) are the empty and full masks. All sixteen starting labels still enter the sign checks. For each $`a\in\{0,15\}`$ set $\Phi_a=\log\ell_a$ with $\ell_a>0$. At each site keep 16 coframe entries, two scales and two four-component vectors $y_a$. On each of four positive links there are six components of each $K_a=h\omega_a$ in the Lorentz algebra. Thus $26+48=74$ directions give **148 one-sided comparisons per site and copy**. The signs use different occupied positions. Recompute every dependent input at both ends, including incoming links and refusals. The old answers and deadlines determine admission before any field equation is imposed.
Let $h=h_k=1/n$, $n=4^j$, $M=n^6$ and $T=n^{12}\sqrt n$. For a change at one site on one current copy the [two-pass price](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) changes by $-2m_c j(1)(2l-4)\Delta K_*$. In the [notation of Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#from-changed-answers-to-the-norm-of-the-price), $m_c=33$, $j(1)=-\log(1-2^{-20})$, $l>2$ is the leg length, $q$ a multiplicity and $D_2=3432$ the path count. The [gain (Sk35)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) per pass and copy and the total gain on $P_{<k}$ current copies indexed by earlier addresses are

$$
 \Gamma_k=32 h^{-2}m_c j(1)(2l-4)qD_2(2T)^4,\qquad
 \Xi'_k=2P_{<k}\Gamma_k>0.
$$

Hold the gain fixed. If it varied with the field, a quotient derivative would also involve its variation. Form $d_{\rm cmp}\mathcal B'_{\le k}$ from the **actual** price differences of the growing record, divided by their signed steps $\pm1/M$. Divide once by $\Xi'_k$. The [probe norm](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) takes the maximum over addresses and readings of the sum of absolute changes of occupied signs in units of $1/M$ for that reading. In the dual norm a density is summed with weight $h^4$. For $N_D$ free starts in a fixed interior box, $N_D h^4$ stays bounded above and away from zero. After averaging over copies, [§07.52](#reading-the-field-test-directly-from-the-record) bounds the current contribution by $74N_Dh^4$ times $73728N_D n^8/T=O(\sqrt h)$. The [older contribution](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) is $O(n^{-52})$.

Before any reduction the projection to all 74 variations averages signed sums over current copies, reverses the price sign, divides link changes by $h$ and sends earlier directions to zero. Its right inverse repeats the oriented test on each current copy and multiplies the link part by $h$. The [full comparison estimate](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) has error $O(h)+O(h^{-2}(M^{-1}+M/T))$ plus the old term. A simultaneous test at step $h^3$ can be [rounded on the actual record](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).

**Which equations are eliminated?** With $\eta=\operatorname{diag}(1,-1,-1,-1)$, let $g=e^\top\eta e$, $v_a=-g e^{-1}y_a/4$ and $\widehat\omega_a=\omega_a+C_e(v_a)$ using the [linear connection shift](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). Take the mean $\Omega$ and half-difference $X$ of the two shifted connections. The [polarization identity](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) puts the density, up to a divergence, in the form

$$
 \det(e)\left[\tfrac12 R(e,\Omega)+Q_e(X)
   +\tfrac32\sum_a\left(|v_a+d\Phi_a|_g^2-|d\Phi_a|_g^2\right)\right].
$$

The [two quadratic forms](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) are nondegenerate. Thus vanishing of the 24 relative connection rows and eight vector rows gives $X=0$ and $v_a=-d\Phi_a$ in the limit. Neither the common connection nor the scales have been fixed in this step. On this section the [reduced projection and lift (Sk41)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) satisfy

```math
\begin{aligned}\ell_h&=(\Xi'_k)^{-1}d_{\rm cmp}\mathcal B'_{\le k},\qquad A_hR_h=I,
\\\|\ell_h-A_h^*\mathscr E_{42,h}\|_{\max,*}&\le Ch+\delta_h,
\\(1+\|R_h\|)(Ch+\delta_h)&\longrightarrow0 .\end{aligned}
```

Here $\delta_h$ covers counting errors and the earlier issues. The reduced projection includes the change of $C_e(v_a)$ on both ends of a link. Its lift cancels that term in the mean by a common link change. Since $`\lambda=(A_h^*\lambda)\circ R_h`$, any residual covector satisfies $`\|\lambda\|\le\|R_h\|\,\|A_h^*\lambda\|`$. The lift here is uniformly bounded. To see why its norm enters, take scalar $A_h=h,R_h=1/h,\lambda=1$ and zero measured response. The discrepancy on the input is $h$, but the missed residual stays one ([control](https://github.com/gvakhrushev/d0_15/blob/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29/inputs/controls.py#L90-L96)).

**Forward direction.** For [admitted sequences with convergent regular centres](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), the estimates force the limiting covector to vanish on interior probes. Convergence of arbitrary discrete evolutions is a separate question. Of the remaining 42 equations, 24 determine the torsion-free common connection. The 16 coframe rows give ten metric equations with six frame identities. Indeed every symmetric variation $V$ lifts by $\delta e=e g^{-1}V/2$, and the kernel consists of $\delta e=Ze$ with $Z^\top\eta+\eta Z=0$. The reduced term $`-\tfrac32\det(e)\sum_a|d\Phi_a|_g^2`$ gives the [stress and scalar variations](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). In particular the [divergence of the stress](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) is $`3\sum_a(\Box_g\Phi_a)d\Phi_a`$, which for parallel gradients cannot test both scalar equations. Vary each scalar independently. With $`|d\Phi|_g^2=g^{\mu\nu}\partial_\mu\Phi\,\partial_\nu\Phi`$ this gives

```math
D_\Omega e=0,\quad G_{\mu\nu}=\frac32\sum_{A\in\{0,15\}}
\big(2\partial_\mu\Phi_A\,\partial_\nu\Phi_A-g_{\mu\nu}|d\Phi_A|_g^2\big),
\qquad \Box_g\Phi_A=0,\qquad g=e^\top\eta e.
```

**Reverse direction.** For [each computable regular solution in the same local class](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#all-equations-necessity-and-recovery) take $\omega_a=\Omega+C_e(d\Phi_a)$ and $y_a=4eg^{-1}d\Phi_a$. Approximate $e,\exp\Phi_a,y_a,h\omega_a$ at the specified sites, midpoints and collar to within $2/M$. [The construction](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) keeps earlier releases readable. Normalized row errors are $O(h)$ on links and $O(h^2)$ elsewhere for this rounding. Both signs eventually fit the first-return budget of order $\sqrt h$. This gives recovery in the stated $\kappa$-topology, including for two scalar fields. In the [curved vacuum example](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) with $f=4xy$, all 148 **individual** price differences vanish exactly on the shifted grids for $n=4^j\ge1024$. Extending these exact zeros to arbitrary simultaneous replacements or to every matter solution would require a further argument. See [§09.11](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response).

[`Family.sameFamily`](../02_REGISTRY/gr_assembly/GRFinish.lean#L167-L206) composes [`Limits`, `Admission` and `Work`](../02_REGISTRY/gr_assembly/GRFinish.lean#L98-L153). These include the analytic limits, both implications for allocating the old answers and a bound for the entire normalized covector. The proof in Lean is conditional on these inputs. [The proposed application](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) identifies them on the same history.

The [initial constraints and, for fixed endpoints, both ordered products](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#constraint-preservation-under-two-couplings) remain part of the physical comparison. The [original 216-component response problem](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#raw-contract-boundary) is tracked separately. A selector introduced for a particular physical model cannot settle that original question.

### How to use the rest of this book

- [§§07.1–07.12](#071-standard-reading-of-finite-gravity-language) define candidate distances, spectral diagnostics and scale conversions. Read [§§07.13–07.17](#0713-einstein-limit) for their limits.
- [§§07.18–07.34](#0718-how-to-test-a-continuum-interpretation) develop finite variations and weak-field tests. [§§07.35–07.41](#0735-the-transverse-traceless-sector) give a transverse-traceless (TT) sector and conditions for a macroscopic action.
- [§§07.42–07.51](#0742-a-model-with-an-invisible-archive-coordinate) discuss boundary signals, laboratory comparisons and horizons. [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#080-reading-order) handles cosmological comparisons and [Book 09](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0900-three-kinds-of-evidence) handles wave searches.
- [§§07.52–07.56](#0752-which-limit-would-finish-the-argument) test a record, an event sample and timed geodesics. [§07.57](#0757-a-worked-test-of-the-gravity-claim) follows one missing equation back to its measurement. [§07.58](#0758-what-the-supporting-examples-test) compares the assumptions of the examples.

For example, assume a Schwarzschild exterior in units $G=c=1$, a reflector at $R/M=8/3$ and a turning point at $3M$. The [round trip](../03_FORMALIZATION/D0/Gravity/HorizonlessEchoDelay.lean#L25-L68) gives $\tau_{\rm echo}/M=2/3+4\log(3/2)$ (`D0-ECHO-DELAY-COMPACTNESS-OWNER-001`, `D0.Gravity.HorizonlessEchoDelay`). [`D0-HORIZONLESS-ECHO-PASSPORT-001`](../05_EXPERIMENTS/GWOSC_LIGO/protocols/ECHO_PRE_REGISTRATION.json) names the target. [§09.09](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0909-a-conditional-echo-delay) lists the controls and missing search inputs.

A different test uses [the entropy per step](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0903-an-entropy-per-step) $`I_f=\log\varphi`$ (`D0-HORIZON-HUM-TRANSFER-OBSERVABLE-OWNER-001`, `D0.Gravity.HorizonHumTransfer`). The [algebra](../03_FORMALIZATION/D0/Gravity/HorizonHumTransfer.lean#L45-L70) gives $0<I_f<1$ and $2I_f=\log(\varphi+1)$. [`D0-HORIZON-HUM-EMPIRICAL-PASSPORT-001`](../05_EXPERIMENTS/GWOSC_LIGO/protocols/HORIZON_HUM_PRE_REGISTRATION.json) requires a transfer-corrected residual. Neither target is a detection.

## 07.1 Standard reading of finite gravity language

A *line covariance* summarizes variation of a line or edge probe. A *depth* counts applications of a specified refinement. An *archive boundary* depends on the retained subspace and its coupling to the complement. [§06.44](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0644-checking-the-comparison-across-scales) distinguishes four uses of the archive. A partial trace additionally requires a subsystem decomposition.

## 07.2 What a finite graph can determine

A proposed path from edge costs to gravity is

$$
\text{edge costs}\longrightarrow\text{distance}
\longrightarrow\text{metric tensor}\longrightarrow
\text{geometric action}\longrightarrow\text{field equations}.
$$

The arrows have different hypotheses. The first is a finite computation on a weighted graph. The second needs regularity and a rule extracting a quadratic form. The third must identify which action is realized. The last needs all independent variations. Multiplying a distance by a conversion factor cannot supply the missing steps.

A second direction starts from operators on finite algebras. For example, the Fibonacci approximately finite-dimensional algebra has a candidate seminorm $`a\mapsto\|[D_N,a]\|`$ in a chosen representation. [`D0-VNEXT-QUANTUM-METRIC-EXTENSION-PASSPORT-001`](../04_CERTIFICATES/vp_vnext_quantum_metric_extension_passport.py#L13-L28) asks for the hypotheses of a
quantum metric convergence theorem. The script sets four flags to `True`, including `D_AF`, and checks two scope examples. It reads no operator and supplies no estimate between stages. The [initial projection in Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#af-martingale-dirac-tower-and-scene-comparison) shows why the choice matters. For example, if a nonscalar self-adjoint element commutes with $D_N$, two states that differ on it have infinite distance under the supremum over the seminorm unit ball. Arbitrary multiples still have seminorm zero. See [§07.52](#0752-which-limit-would-finish-the-argument) for the additional estimates. A spectral comparison alone leaves the physical source unspecified.

### Distinguish tolerance from equality

At resolution $k$ one may report two numbers as close when $|a_k-b_k|\le\varphi^{-k}$. This relation is reflexive and symmetric. It fails transitivity even on sequences with entries in $\mathbb Q(\varphi)$. Take

$$
a_k=0,\qquad b_k=\varphi^{-k},\qquad c_k=2\varphi^{-k}.
$$

The first pair and the second pair meet the bound at every level. The outer pair fails at every level. Quotienting by the bound would therefore make equality depend on the chosen representatives.

For Cauchy sequences, agreement in the limit can instead be expressed by $|a_k-b_k|\to0$. The triangle inequality proves transitivity. A uniform error estimate or a rate of convergence carries additional quantitative information. Keep it in the norm in which later comparisons are made.

### From an edge cost to a distance

On a finite connected undirected graph with positive edge costs $J_k(e)$ define
```math
d_k(u,v)=\min_{\gamma:u\to v}\sum_{e\in\gamma}J_k(e),\qquad
s_k^2(u,v)=d_k(u,v)^2.
```

The empty path costs zero. For distinct vertices, cycle removal leaves a simple path with positive cost. The minimum exists because there are only finitely many such paths. Reversal gives symmetry and concatenation gives the triangle inequality for $d_k$. A zero-cost edge can identify distinct vertices, while two directed edges with costs 1 and 2 can break symmetry. The square $s_k^2$ need not be a metric. On a path of two unit edges, $4>1+1$.

### When does a quadratic metric follow?

The square of a path metric need not be a quadratic form. On a square lattice with unit horizontal and vertical steps the path distance from the origin is $|x|+|y|$. For $u=(1,0)$ and $v=(0,1)$ the parallelogram identity would require

$$
d(0,u+v)^2+d(0,u-v)^2=2d(0,u)^2+2d(0,v)^2.
$$

The sides are eight and four. Refining with mesh $1/n$ and cost $1/n$ per edge keeps these four distances fixed. Take a box containing the indicated points and shortest paths with no periodic shortcuts. No external catalogue is needed to implement that
graph. To obtain a norm from an inner product one needs the parallelogram identity. In that case the real pairing is recovered as $`(\|x+y\|^2-\|x-y\|^2)/4`$. Obtaining an indefinite spacetime form is a further step.

### How a reference enters a curvature statistic

For a nonempty finite family $\mathcal U_{k,m}$ of connected neighbourhoods on $m\ge1$ vertices, compare the lengths of their [canonical descriptions](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-massenergy-is-allowed-to-mean-before-calibration). Use one fixed format, with length measured in symbols and $D_{\min}$ a shortest representative chosen by a fixed tie rule.

```math
\mathcal F_{k,m}=\operatorname*{arg\,min}_{U\in\mathcal U_{k,m}}|D_{\min}(U)|.
```

Finiteness gives at least one minimizer. Two different canonical strings can have the same length. A unique code for each object therefore allows several minimizers. For a reference based on
this prescription one must show either that the relevant value is the same on all minimizers or
that an admissible rule breaks ties. Stability under refinement is an additional assertion.

Given a reference $\rho^{\rm ref}_{k,m}$ for the same size, define the edge count per vertex and its difference from the reference for an $m$-vertex neighbourhood $U_k(x)$,

$$
K_k(x)=\rho_k(U_k(x))-\rho^{\rm ref}_{k,m},\qquad
\rho_k(U)=|E(U)|/m.
$$

Here $\rho_k$ counts edges per vertex, without dividing by the number of possible edges. For a reference measured the same way, $K_k$ is half the change in mean degree. For an unweighted simple graph with combinatorial Laplacian $L$ the short-time expansion at fixed size is

$$
\operatorname{tr}e^{-uL}
=m-2|E|u+\tfrac12\left(\sum_i d_i^2+2|E|\right)u^2+O(u^3).
$$

Indeed $\operatorname{tr}L=\sum_i d_i$ and $\operatorname{tr}L^2$ sums the squares of every matrix entry. The four-vertex path and the three-leaf star both have three edges and $\rho_k=3/4$. Their degree lists are $(1,2,2,1)$ and $(3,1,1,1)$. Hence $\operatorname{tr}L^2$ is 16 and 18 respectively. The linear coefficient agrees and the quadratic coefficient differs.

A density defect cannot recover the full heat trace on this class. Calling it curvature in the sense of a continuum geometry requires a comparison theorem with a specified scaling, reference and norm.

### Which dimension is being measured?

For a fixed nonnegative self-adjoint generator $L$ on a nonzero finite space, define the [spectral diagnostic](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0612-information-time-and-the-arrow-as-heat-trace-monotonicity)

$$
d_s(u)=-2u\frac{d}{du}\log\operatorname{tr}e^{-uL}.
$$

For eigenvalues $\lambda_i$ with multiplicity this is $2u\sum_i\lambda_i e^{-u\lambda_i}/\sum_i e^{-u\lambda_i}$. At $u\downarrow0$ the weighted mean stays bounded. For the combinatorial Laplacian of a finite connected graph the denominator tends to one at $u\to\infty$ and each positive mode decays exponentially, so $d_s$ tends to zero again. The zero mode matters. For $L=I$ one gets $d_s=2u$.

An effective dimension in a scaling window needs a specified family of operators, a window and control of derivatives. Compare the [order of limits](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral1-what-converges-under-fresh-sampling). A condition such as $D\ge6$ in a truncation estimate must be checked for the chosen meaning of $D$.

**Growth of histories.** For the full unweighted adjacency of $K(9,11,13)$ the all-ones vector gives $\rho(A)\ge\mathbf 1^\top A\mathbf 1/33=718/33>\varphi^3$ by the Rayleigh quotient. [`D0.Spectral.SceneNativeMultiscaleTower`](../03_FORMALIZATION/D0/Spectral/SceneNativeMultiscaleTower.lean#L33-L52)
proves the numerical comparison (`D0-SCENE-NATIVE-MULTISCALE-TOWER-NOGO-001`). The lower bound need not survive restriction. One induced edge has spectral radius one.

For all walks and for walks without immediate backtracking each incoming edge has at least 20 and 19 possible continuations respectively. Both exceed $\varphi^3$. At depth two the [middle-vertex count](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#060-active-timeevolution-sector-law) gives $15708$, decreasing to $14990$ when the 718 immediate returns are excluded
([`D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001`](../03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean#L26-L40), [`D0-POSTCORE-HISTORY-REFINEMENT-MAXIMALITY-NOGO-001`](../03_FORMALIZATION/D0/Extensions/SceneHistoryRefinementExtension.lean#L23-L44), `D0.Extensions.SceneHistoryRefinementExtension`). A different refinement needs its own analysis (`PRIM-SCENE-HISTORY-REFINEMENT-RULE`).

### What a pressure comparison predicts

Let $V$ be a declared smooth variable. For a positive differentiable partition function $Z_N(V)$, differentiable boundary energy $E_\partial(V)$ and fixed $\beta>0$, one model uses $\mathsf P_{\rm fb}=\beta^{-1}\partial_V\log Z_N$ and
$\mathsf P_{\rm cap}=\partial_V E_\partial$. For discrete rank, give the two levels and divide by a nonzero rank difference as in [§03.25](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action). These are proposed inputs to the unit-step update

$$
\theta_{\rm next}-\theta=\kappa(\mathsf P_{\rm fb}-\mathsf P_{\rm cap}),\qquad\kappa>0.
$$

[`D0-LOCAL-PRESSURE-CAPACITY-DYNAMICS-001`](../03_FORMALIZATION/D0/Gravity/LocalPressureCapacityDynamics.lean#L28-L73) proves sign and reversal statements for this rule. Balance preserves the current rate $\theta$. In
particular $\theta=1$ stays at one. Capacity excess reverses a positive rate in one step exactly when $\kappa(\mathsf P_{\rm cap}-\mathsf P_{\rm fb})>\theta$. Equality brings it to zero.

A common density ceiling of one permits density one at the boundary and zero inside. [Saturating it everywhere](../03_FORMALIZATION/D0/Gravity/LocalPressureCapacityDynamics.lean#L107-L138) implies homogeneity (`D0-PACKING-LIMIT-HOMOGENEITY-NOGO-001`). Compare the [two-site example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08514-local-pressure-capacity-and-density).

**Local focusing.** [`D0-LOCAL-RAYCHAUDHURI-REPRESENTATION-001`](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L76-L115) assumes three identifications. Map the scaled pressures to

$$
\kappa\mathsf P_{\rm cap}=\theta^2/3+\mathrm{shear}^2+\mathrm{activeMatter},
\qquad
\kappa\mathsf P_{\rm fb}=\mathrm{vorticity}^2+\mathrm{darkDrive},
$$

and identify the increment with the measured acceleration in these units. Substitution gives defocusing minus focusing. The physical dictionary is an input.

One net response $d-f$ is [invariant](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L183-L235) under $(d,f)\mapsto(d+g,f+g)$. For example, the pairs $(2,1)$ and $(3,2)$ yield the same reading. It cannot determine the two contributions.
Given $f$ independently one [recovers](../03_FORMALIZATION/D0/Bridge/LocalRaychaudhuriRepresentation.lean#L238-L251) $`d`$ by addition (`D0-NET-RESPONSE-DARK-DECOMPOSITION-NOGO-001`). [§08.51.5](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08515-what-a-second-measurement-adds) applies this distinction to observational residuals.

**Boundary and cutoff.** For complementary orthogonal projections $P,Q$ and a linear step $U$ on a finite Hilbert space, write $X=QUP$. Then $F=X^\dagger X$ is positive semidefinite with $\ker F=\ker X$ since $`\langle v,Fv\rangle=\|Xv\|^2`$. Factoring $X$ through a boundary
space of dimension $b$ gives [the rank bound](../03_FORMALIZATION/D0/CVFT/BoundaryRankLocalization.lean#L46-L66) $\operatorname{rank}F=\operatorname{rank}X\le\min(b,\operatorname{rank}P)$. The reverse block satisfies the same argument with $X$ replaced by $PUQ$ and its own factorization. This does not specify a thermal spectrum or the entropy per channel.

For $a=|z|\rho(F)<1$ the Neumann series for $(I-zF)^{-1}$ converges. Use the [logarithm branch from zero](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#030-active-actionvariation-layer). Let $T_M$ be the tail of $-\log\det(I-zF)$ after integer order $M\ge0$. Expanding each nonzero eigenvalue contribution gives $T_M=\sum_{j>M}z^j\operatorname{tr}(F^j)/j$. For $r=\operatorname{rank}F$ we have $0\le\operatorname{tr}(F^j)\le r\rho(F)^j$, hence

```math
|T_M|\le r\sum_{j>M}a^j/j\le\frac{r\,a^{M+1}}{(M+1)(1-a)}.
```

The [numerical check](../04_CERTIFICATES/vp_cvft_refined_logdet_rank_bound_REFORGED.py#L140-L166) uses a margin of $10^{-12}$ below one and a numerical rank cutoff. For the mathematical tail, comparing the bound with a prescribed tolerance such as $\delta_0^{12}$ is different from establishing convergence. If the upper bound is too large,
the test is inconclusive. A successful scalar bound still leaves the derivatives, constraints and refinement estimates of [§07.0](#070-from-verification-to-the-field-equations) to be justified.

## 07.3 Line covariance and the metric problem

Take real line probes $\ell_i$ on a finite probability space. Their covariance

$$
C_{ij}=\mathbb E[(\ell_i-\mathbb E\ell_i)(\ell_j-\mathbb E\ell_j)]
$$

is symmetric and positive semidefinite. Indeed $a^\top C a=\operatorname{Var}(\sum_i a_i\ell_i)\ge0$. It is positive definite exactly when no nonzero linear combination is constant on the support.

This sign test rules out a direct identification of an ordinary covariance with a Lorentzian metric. A real change of variables $C\mapsto B^\top C B$ preserves nonnegativity. Even a convergent sequence of such forms on fixed test vectors remains nonnegative.

On the quotient by $\ker C$, the covariance induces a positive definite pairing. A Lorentzian metric requires a different input. For an invertible real coframe $e$ and a fixed Lorentzian form $\eta$,
$g=e^\top\eta e$ has the signature of $\eta$. In [the admitted family](#two-old-answers-on-one-clock) the columns compare origins. The [two-step readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) use $\eta$ to form signed squares. On each mark they recover $g$ up to $O(h)$ on a regular lift with $O(h)$ changes of the frame and scale, scale bounded away from zero and link increment $K=O(h)$.

**Which signs live on the edges?** On $K_{9,11,13}$, the unsigned endpoint sum $B_+$ and the oriented incidence $B_-$ have [kernel dimensions 326 and 327](../03_FORMALIZATION/D0/Geometry/SignlessSignedCommonCarrier.lean#L233-L270) over the rationals (`D0-C1-COMMON-CARRIER-RESEARCH-001`). The [Euclidean isometry](../03_FORMALIZATION/D0/Geometry/SignlessSignedCommonCarrier.lean#L562-L716) identifies $\ker B_+$ with [the part](../03_FORMALIZATION/D0/Geometry/SignlessSignedCommonCarrier.lean#L730-L770) of $`\ker B_-`$ orthogonal to $`\omega_{\rm scene}`$. It preserves positivity. The [reduced calculation](../04_CERTIFICATES/vp_c1_common_carrier_reduced.py) tests identities on smaller blocks.

For edge weights $a,b,c$ on the $`9`$–$`11`$, $`9`$–$`13`$, $`11`$–$`13`$ blocks, respectively, the [opposite cuts](../03_FORMALIZATION/D0/Gravity/SceneOppositeCutIdentification.lean#L117-L160) give factors $143(a-b),117(a-c),99(b-c)$ on the three zero-sum vertex spaces (`D0-SCENE-OPPOSITE-CUT-RIESZ-001`). Each nonzero factor contributes the dimension of its own space, respectively $8,10,12$, since the outputs have disjoint supports. This counts only these sectors. On the [Role summand of zone 13](../03_FORMALIZATION/D0/Geometry/TypedRoleOppositeCut.lean#L51-L69) the last factor vanishes for $(a,b,c)=(1,0,0)$. Vanishing on [all three typed probes](../03_FORMALIZATION/D0/Geometry/TypedTowerResidualClosure.lean#L261-L287) requires equal weights (`D0-TYPED-ROLE-OPPOSITE-CUT-WELD-001`). This tests a choice of weights and leaves the spacetime pairing to be specified.

## 07.4 Causal section and metrological separation

The common causal section in [§06.7](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#067-time-as-invariant-registration-and-the-causal-section) uses a single positive tick. In normalized units set

```math
\ell_0^{\rm D0}=1,\qquad \tau_0^{\rm D0}=1,\qquad c_{\rm D0}=\ell_0^{\rm D0}/\tau_0^{\rm D0}=1.
```

[Equality of the two readings](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L42-L71) fixes the ratio. A maximal propagation speed would also require a locality bound on the dynamics, saturation by allowed signals and control of the ratios under refinement. Choosing units alone cannot establish any of those properties.

### A clock made of closed paths

Take a closed walk on the graph. Suppose each step saturates a given speed bound. For a walk $P$ with $m>0$ equal step durations $\Delta t$ the measured period is $\tau(P)=m\Delta t$. In the proposed convention of nine subdivisions per unit interval this gives $m/9$.

Three requirements are distinct.

- A return to the same vertex can leave a different register state. Specify the state to be recovered.
- Stability requires that this return persist under a specified class of perturbations.
- A return need not be primitive. Repeating it $q$ times multiplies the period by $q$.

To count cycles one must also decide which walks are equivalent. A line without a rest cycle has no assigned period under this definition. [§01.9](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#019-internal-causality-and-the-single-linetick-section) separately discusses the vanishing defect of the chosen photon line.

### Closure frequency as a candidate matter observable

On a neighbourhood $U_k(x)$ of positive volume choose a finite family of cycles with positive periods and define

$$
\varrho_k(x)=\frac1{\operatorname{Vol}(U_k(x))}
     \sum_{P\in\operatorname{Cycles}(x)}\frac1{\tau(P)}.
$$

At fixed volume, shortening one period while holding the others fixed increases the readout. A fixed count alone is insufficient. Changing $(2,2)$ to $(3/2,8)$ lowers the sum from $1$ to $19/24$. The units are frequency per volume. Conversion into energy density via Planck's constant $h$ or mass density via $h/c^2$ would require a physical assignment to each cycle.

**Why the counting rule matters.** If one primitive cycle of period $\tau$ is admitted with every positive repetition, the contribution through repetition $m$ is

$$
\frac1{\tau\operatorname{Vol}(U_k(x))}\sum_{j=1}^m\frac1j.
$$

This diverges as $m$ grows on a graph of fixed size. Counting primitive walks alone removes these repetitions, but distinct primitive walks can still have unbounded length. For instance two simple cycles $A,B$ sharing only a base vertex give the primitive words $A^j B$ for all $j\ge1$. A finite deadline with a positive minimum step time bounds the length. Weighting
histories can change the result. These prescriptions need a reason tied to the actual detector and available time.

There is a further distinction between assigning an energy to a return and deriving inertial or gravitational response. A response depends on which variables are varied. For example, at fixed cycle set, varying both the volume $V$ and periods gives

```math
d\varrho=-\varrho\,dV/V-V^{-1}\sum_P d\tau(P)/\tau(P)^2.
```

A rule for changes of the cycle set is needed at transitions. [§07.12](#0712-from-cycle-frequency-to-a-possible-matter-observable) compares matter readouts and [§07.48](#0748-merger-mass-loss-in-a-fixed-catalog) concerns a different, observational mass difference.

### What a neighbour count can test

[§07.2](#how-a-reference-enters-a-curvature-statistic) defines a contrast $K_k$ between an edge count per vertex $\rho_k$ and its reference. The closure rate $\varrho_k$ uses periods instead. A hypothesis $K_k=f(\varrho_k)$ first needs to show that equal $\varrho_k$ gives equal $K_k$ on the relevant class. Even imposing $f(0)=0$ allows both $f(x)=a x$ and $f(x)=a x+b x^2$.

The scalar response also loses tensor information. The [Brinkmann examples](../02_REGISTRY/research/A4D_VSI_LOVELOVK_TWO_WITNESS_UNIVERSAL_GR_SYNTHESIS_2026_10_20.md#L90-L126) have vanishing polynomial scalar curvature
invariants even when curvature is nonzero. Every nonzero term in the covariant curvature tensors and their derivatives carries a lower $u$ and no lower $v$. Raising that $u$ for a complete metric contraction would require a $v$ partner. The [integer tests](../02_REGISTRY/research/sources/d0_vsi_lovelock_two_witness_2026-10-20/check_vsi_lovelock_calibration.mjs) check three contractions on finite examples. The index argument covers all derivative orders. Parallel
transport or an observable with explicit directions can retain information that scalar contraction removes.

An argument for the field equations must exhibit the physical source and its allowed variations. The calibration of a scalar coefficient alone cannot restore the missing tensor components.

### SI export and the single-section discipline

For the proposed electron calibration, $h$ denotes Planck's constant. [§03.19.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) gives

```math
\tau_0=\frac{h}{38m_ec^2},\qquad
\ell_0=c\tau_0=\frac{h}{38m_ec}.
```

These equations use the external electron mass and the stipulated count 38. The identity $\ell_0/\tau_0=c$ follows immediately. The energy unit in the same convention is

```math
\Lambda_{\rm act}=\frac{h}{\tau_0}=38m_ec^2.
```

For the conversion to SI units, [`SICalibrationClosure.lean`](../03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean#L6-L36) separates `DimensionlessCoreTraces` from `ExternalSICalibration`. Its function `derive_physical_observables` copies $H_0,G_N,\Lambda$ from the supplied calibration
and forms $c_0 a_0+c_2 a_2$. The two coefficients also come from the calibration. In the [original interface](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean#L48-L79), `CoreProducesSIConstants` is defined as false. Its negation follows from that definition.

The numerical proposal in [§07.7](#077-a-depth-proposal-and-its-newton-comparison) does compute a value for $G_N$ from the electron calibration and a proposed depth. It must be tested independently of the general interface.

## 07.5 Finite line covariance and spin-2 carrier

Let $\Pi_a\partial$ denote a specified real finite difference vector read along line $a$. With a symmetric positive definite weight $G^{-1}$ the response

$$
C_{ab}=\langle\Pi_a\partial,\Pi_b\partial\rangle_{G^{-1}}
$$

is a Gram matrix. It is positive semidefinite by the squared norm of $\sum_a v_a\Pi_a\partial$. For a nonzero matrix its ordinary trace is positive. Thus even a symmetric response of this kind cannot itself be a nonzero mode of ordinary trace zero. A transverse-traceless (TT) response would need a background pairing, a propagation covector and a map from fluctuations of $C$ to tensors obeying both constraints.

### Three sums that must be distinguished

The following constructions can coexist. An equality between them would require maps of states, weights and multiplicities.

**Diagram sum.** For a finite family of diagrams with dimensionless scores $A(\Gamma)$ take

$$
\mathcal Z_k=\sum_{\Gamma}\varphi^{-A(\Gamma)}.
$$

**Spectral expression.** Take $\beta>0$, a self-adjoint $\Delta$ on a nonempty finite space, $Z_{\rm heat}=\operatorname{Tr}e^{-\beta\Delta}$ and $F=(QUP)^\dagger QUP$. For $\det(I-zF)>0$, the real logarithm of $Z_{\rm heat}\det(I-zF)^{-1}$ is
$\log Z_{\rm heat}-\log\det(I-zF)$. In [Book 03 §03.25](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action) the factor $\beta^{-1}$ multiplies only $\log Z_{\rm heat}$. Exponentiating that full action gives $Z_{\rm heat}^{1/\beta}\det(I-zF)^{-1}$.

An internal loop in a diagram may be mapped to a cycle in a record. Such a correspondence has to preserve the weight and the work of carrying the record. Equality of a few final responses leaves the cost of performing a comparison undetermined.

**Geometry sum.** If refinement produces a finite set $\mathfrak G_k$ of weighted graphs, one can also form

$$
\mathcal Z_k^{\rm QG}=\sum_{(G,J)\in\mathfrak G_k}\varphi^{-A(G,J)}.
$$

Specify the treatment of relabellings before counting. A sum over graphs still depends on the generation rule and action. A derivation of a TT covariance or a gravitational source from this sum remains open.

### A finite TT mode

[`D0.Geometry.finite_spin2_tt_carrier_closed`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L12-L52) returns the symmetry, zero ordinary trace and transversality supplied by a `FiniteTTMode`. The last property is a predicate with its proof. For the quotient, the choice of a signed trace and the dimension of the projected image see [§§07.35–07.39](#0735-the-transverse-traceless-sector).

## 07.6 Geometric heat trace and Einstein interface

For a fixed self-adjoint $n\times n$ matrix $\Delta$ the heat trace is the sum of $n$ exponentials $e^{-u\lambda_i}$. It is entire in $u$ with
constant term $n$, linear term $-u\operatorname{Tr}\Delta$ and quadratic term $u^2\operatorname{Tr}(\Delta^2)/2$.

**Where the factor of two enters.** Set $\Delta=W L W$ with $W_{ii}=\rho_i^{-1/2}$ diagonal, $\rho_i>0$ and $L$ real symmetric. The [finite trace powers](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L16-L41) are called volume and Einstein proxies in that module (`D0-GEOM-SPECTRAL-ACTION-LADDER-001`). The first is $\sum_i L_{ii}/\rho_i$. Multiplying entries gives

$$
 \operatorname{Tr}(\Delta^2)=\sum_i L_{ii}^2/\rho_i^2+2\sum_{i<j}L_{ij}^2/(\rho_i\rho_j).
$$

[`D0.Geometry.discreteEHActionProxy`](../03_FORMALIZATION/D0/Geometry/HeatTraceEHProxy.lean#L12-L13) counts both orders (`D0-GEOM-HEAT-TRACE-EH-PROXY-001`). [`HeatTraceA2Decomposition.discreteEHActionProxy`](../03_FORMALIZATION/D0/Geometry/HeatTraceA2Decomposition.lean#L15-L30) counts each pair once (`D0-GEOM-HEAT-TRACE-A2-DECOMP-001`). The [three-vertex check](../04_CERTIFICATES/vp_spectral_action_eh_coefficient.py#L64-L108) gives $4$ and $2$ respectively. Neither quantity is yet the coefficient of a pole.

For the nonnegative scalar Laplacian on a smooth compact four-dimensional **Riemannian** manifold
without boundary the [heat kernel coefficients (4.26)–(4.27)](https://arxiv.org/pdf/hep-th/0306138#page=40) with unit smearing and no potential give

```math
\operatorname{Tr}e^{-u\Delta_g}\sim(4\pi u)^{-2}
\int_M \bigl(1+uR/6+O(u^2)\bigr)\,d\operatorname{vol}_g\quad (u\downarrow0).
```

A different bundle, lower-order term or boundary condition can change the coefficients. The finite approximation needs a
controlled relation between mesh size and heat time. Taking $u\to0$ at one fixed matrix cannot produce the displayed pole. For comparison, the [sphere series and radial models](../00_CORE_PAPER/D0_CORE_PAPER.md#6-geometry-and-heat-coefficients-with-prescribed-inputs) use supplied eigenvalues and curvature formulas. Matching a heat coefficient or a charged profile still leaves the physical source and its first variation to be identified. At a [zero of the radial profile](../00_CORE_PAPER/D0_CORE_PAPER.md#what-can-be-evaluated-at-a-zero-of-the-radial-profile), the derivative remains meaningful even though the reciprocal used for the radial component is singular. For the [charged entropy calculation](../00_CORE_PAPER/D0_CORE_PAPER.md#where-do-the-charge-derivatives-apply), the two parameter derivatives additionally require distinct roots.

**What a limit theorem assumes.** Write $F_N(u)=a_{0,N}/u^2+a_{2,N}/u+R_N(u)$ and use the same expansion without $N$ for $F$. The [coefficient estimate](../03_FORMALIZATION/D0/Continuum/HeatA2LimitInterchange.lean#L55-L83) for both remainders bounded by $C$ gives

$$
 |a_{2,N}-a_2|\le u|F_N(u)-F(u)|+|a_{0,N}-a_0|/u+2Cu.
$$

With a common bound on $0<u\le u_0$, convergence at each fixed $u$ and $a_{0,N}\to a_0$, choose $u$ small first and then $N$ large. This [proves convergence](../03_FORMALIZATION/D0/Continuum/HeatA2LimitInterchange.lean#L90-L154) of $`a_{2,N}`$ (`D0-HEAT-A2-LIMIT-INTERCHANGE-001`). For a raw finite matrix trace those hypotheses force both pole coefficients to vanish at each fixed $N$, as seen by multiplying by $u^2$ and then by $u$ and passing to zero. A fit on the [finite grid window](#three-tests-of-a-four-dimensional-grid) calls for its own error estimate.

The Lorentzian target, in units $c=1$, contains the term

```math
S_{\rm EH}=\frac1{16\pi G}\int_M R\sqrt{-\det g}\,d^4x.
```

To infer it from the finite action one must justify the metric signature, coefficient, boundary terms and the limit of variations, including matter and the feedback term. Even a
converging sequence of scalar action values can have nonconvergent derivatives. For $h>0$ the function $h\sin(x/h)$ tends uniformly to zero. Its derivative at zero stays equal to one, unlike the derivative of the limit. At $x=1$ and $h=1/(j\pi)$ the derivatives alternate between $-1$ and $1$. See [§07.52](#0752-which-limit-would-finish-the-argument) for the additional variation tests.

## 07.6a Heat traces on a tiling hull

A tiling hull supplies a family of configurations. To define a trace specify the representation, operator and measure, with a normalization such as trace per unit volume if needed. [`D0.Claims.ktheory_gap_module`](../03_FORMALIZATION/D0/Claims/KTheoryGapModule.lean#L23-L49) gives $\varphi^{-1}+\varphi^{-2}=1$, $\varphi^{-2}=1-\varphi^{-1}$ and $0<\varphi^{-1}<1$. These weight identities supply neither a heat operator nor a smooth metric.

For a concrete finite calculation see [§07.41](#three-tests-of-a-four-dimensional-grid). The question for [§07.0](#two-old-answers-on-one-clock) is whether the heat derivative there is the one paid for by the physical execution.

## 07.7 A depth proposal and its Newton comparison

**BRIDGE-CALIBRATION** (`D0-GRAV-002`). The electron calibration and proposed depth give a value of $G_N$ conditional on both choices. Its offset is $-28.46$ reference standard uncertainties. No model uncertainty has been assigned.

Let $V_i$ be the zone of size $i$, and use $|\Omega_8|=8$ and $\delta_0=(\sqrt5-2)/2$. The depth proposal is

$$
D_L=|\Omega_8|\varphi^{|V_9\times V_{11}|}\left(1+\frac{\delta_0}{|V_{13}|}\right)
    =8\varphi^{99}\left(1+\frac{\delta_0}{13}\right).
$$

The exponent [counts ordered pairs](../04_CERTIFICATES/vp_phi99_depth_forcing.py#L5-L18) from the specified parts (`D0-PHI99-DEPTH-FORCING-001`). The
numerical rule additionally assumes that this count is a number of successive scale factors and that the terminal part supplies the
correction. See [§07.20](#0720-the-line-index-and-the-depth) for the rank of the table and [§07.22](#0722-which-choice-produces-99) for the choice of zones.

With the [electron scale](#si-export-and-the-single-section-discipline) of §07.4 set

$$
\ell_P^{\rm D0}=\ell_0/D_L,\qquad G_N^{\rm D0}=c^3(\ell_P^{\rm D0})^2/\hbar.
$$

**Numerical check.** Use the [2022 CODATA adjustment](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) with $m_e=9.1093837139(28)\times10^{-31}$ kg. The [two-edition comparison](../05_EXPERIMENTS/calibration_references/README.md) holds the depth fixed. The exact SI inputs are $h=6.62607015\times10^{-34}$ J s and $c=299792458$ m/s. Set $\hbar=h/(2\pi)$.

| Quantity | Result |
|---|---|
| $D_L$ | $3.95177101285\times10^{21}$ |
| $\ell_0$ | $6.38502693521\times10^{-14}$ m |
| $\ell_P^{\rm D0}$ | $1.61573808666\times10^{-35}$ m |
| $G_N^{\rm D0}$ | $6.67003130983\times10^{-11}$ m³ kg⁻¹ s⁻² |
| Reference $G$ | $6.67430(15)\times10^{-11}$ m³ kg⁻¹ s⁻² |

The difference is $`-0.063957\%`$. It passes the original coarse $`0.1\%`$ check in
[`vp_single_section_gravity_completion.py`](../04_CERTIFICATES/vp_single_section_gravity_completion.py#L31-L47). The difference is also $-28.46$ times the
quoted standard uncertainty of the reference. This ratio describes the discrepancy. A
statistical test of a model with uncertain inputs would require its own error budget.

To isolate the electron mass input, hold $D_L$ fixed. The [combined formula](#07191-separating-the-inputs) gives $`d\log G_N^{\rm D0}=-2\,d\log m_e`$. The first-order relative contribution from $u(m_e)$ is $2u(m_e)/m_e\simeq6.15\times10^{-10}$. Varying only this input by one standard uncertainty changes the offset by about $2.73\times10^{-5}$ in units of the reference uncertainty.

The Planck length is calculated from $G$ in the reference system, so comparisons with the length and $G$ reuse
the same information. The calibration here makes the two proposed outputs algebraically dependent as well.

**Sensitivity.** Changing the exponent by $m$ multiplies $G_N^{\rm D0}$ by $\varphi^{-2m}$
at fixed calibration. [Rescaling the adopted energy unit](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0316-how-a-change-of-scale-propagates) by a factor $s>0$ multiplies it by
$s^{-2}$. Fitting either after comparison would use the reference as an input. This test leaves
the source and the equations of [§07.0](#070-from-verification-to-the-field-equations) independent of the numerical agreement criterion.

## 07.8 A separate area normalization

The [earlier finite probe model](https://github.com/gvakhrushev/d0_15/blob/4f99c2c46e646d21ae5b9b0491da17bd1b094da0/01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#L246-L272) proposes

$$
\beta_{\rm area}=\frac{3}{640\pi^2|E|\varphi^4},\qquad
G_{\rm runtime}=\frac1{16\pi\kappa_B\beta_{\rm area}}.
$$

Here $|E|=359$ counts graph edges and $\kappa_B\ne0$ is a normalization in the model. At fixed graph, doubling $\kappa_B$ halves $G_{\rm runtime}$. Relating this quantity to the SI
value in [§07.7](#077-a-depth-proposal-and-its-newton-comparison) would require a rule for lengths, action and the variation with respect to the same metric.

The entropy ansatz

$$
S_{\rm D0}(R)=\tfrac14\beta_{\rm area}R^2
$$

uses $R>0$ in the declared units. It gives $dS_{\rm D0}/dR=\beta_{\rm area}R/2$. To obtain
temperature at fixed other parameters one also needs an energy. For example, if $\mathcal E(R)=aR$ with $a>0$ and $T=d\mathcal E/dS$ then

$$
T(R)=2a/(\beta_{\rm area}R).
$$

The inverse radius behaviour depends on the energy assumption. If $\mathcal E(R)=bR^2$ with $b>0$,
the same entropy formula gives $T=4b/\beta_{\rm area}$. For the extra assumptions behind a count of boundary cells see [§07.21](#0721-boundary-counts-and-the-proposed-area-law).

## 07.9 Boundary, horizon and retained information

A finite detector can run out of available channels. Let $\sigma(R)$ denote fractional occupancy. The limit $\sigma\to1$ by itself imposes no cost law. For example, for $0\le\sigma<1$ the costs $\sigma$ and
$\sigma/(1-\sigma)$ are both increasing. Only the second diverges at saturation.

To interpret a boundary as a halt, specify the task that still requires a new channel, the admissible alternative encodings and
why the actual cost must diverge. To identify a causal horizon one must also specify the observer or destination and control which future paths can reach it.

For an orthogonal split into a retained sector $\mathcal H_R$ and complement $\mathcal H_N$, let $P$ project onto $\mathcal H_R$. For a unitary step $U$ the [outgoing block](#0743-where-information-crosses-a-measurement-boundary)

$$
Y=(I-P)U|_{\mathcal H_R}:\mathcal H_R\longrightarrow\mathcal H_N
$$

can move amplitude outside the readout. For a unit input $v\in\mathcal H_R$ the retained probability is $`1-\|Yv\|^2`$. The full system remains reversible. As a simple test take a swap between
two equal spaces. A state supported on the first moves entirely to the second. The next swap restores it exactly.

[Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06v16-two-split-rule--medium-archive-and-observer-purification) distinguishes the medium split from the observer window. Any statement about
loss must name the allowed later tests and the operations they can actually perform.

## 07.10 A proposed threshold for higher curvature

For $L>0$ compare a squared scale ratio with the resolution used in the proposal,

$$
\eta_{\rm HC}(L)=\left(\frac{\ell_P^{\rm D0}}{L}\right)^2,
\qquad \mathcal I_{12}=\delta_0^{12}.
$$

For $\ell_P^{\rm D0},\delta_0>0$ monotonicity gives

$$
\eta_{\rm HC}(L)<\mathcal I_{12}
\quad\Longleftrightarrow\quad
L>L_{\rm cut}=\ell_P^{\rm D0}/\delta_0^6.
$$

Equality at the boundary fails the strict inequality.
See [§07.19.3](#07193-higher-curvature-threshold-in-si) for the values in the units of [§07.7](#077-a-depth-proposal-and-its-newton-comparison). The Lean predicate [`HigherCurvatureCutoff`](../03_FORMALIZATION/D0/Geometry/SpectralActionAdmissibility.lean#L17-L32) states positivity and the definition of the resolution.

Using this criterion for actual suppression requires a relation between
the operator error and the scale ratio. For a correction $`b\,\eta_{\rm HC}`$, its magnitude is strictly below $\mathcal I_{12}$ exactly when $`L>\sqrt{|b|}\,L_{\rm cut}`$. See [§07.18](#0718-how-to-test-a-continuum-interpretation) for the role of the
norm of the physical comparison. A large error in a direction invisible to the detector can still affect a separate field equation.

### 07.10.1 Isotropy at second order

Let $\mu$ be an invariant probability measure on a configuration space $\mathcal X$. Suppose a group acts orthogonally on
$\mathbb R^3$ by $R_g$ and a measurable direction map $u:\mathcal X\to S^2$ satisfies $u(gx)=R_g u(x)$. Define

```math
\Sigma=\int_{\mathcal X}u(x)u(x)^\top\,d\mu(x).
```

Invariance and equivariance give $R_g\Sigma R_g^\top=\Sigma$. Since $R_g$ is orthogonal, each eigenspace of the real
symmetric $\Sigma$ is invariant. **If the representation is irreducible**, there is only one eigenvalue. Its value follows from

```math
\operatorname{Tr}\Sigma=\int\|u(x)\|^2\,d\mu(x)=1,
\qquad \Sigma=I_3/3.
```

Neither uniqueness of the measure nor ergodicity is needed for this calculation. The symmetry $u\mapsto-u$ cancels odd moments while allowing
different variances along the three axes. To apply the result one needs the physical directions, invariant law and irreducible action on them.

**A fourth-order test.** Assign mass $1/6$ to each of $\pm e_1,\pm e_2,\pm e_3$. Signed permutations preserve this law. In a nonzero invariant subspace take a vector with $`i`$th component nonzero. Subtracting its reflection in the $`i`$th coordinate gives a nonzero multiple of $e_i$.
Permutations now give all three axes, proving irreducibility. The second moment is $I_3/3$, yet

```math
\int (v^\top u)^4\,d\mu=\tfrac13\sum_{i=1}^3 v_i^4.
```

This gives $1/3$ at $v=e_1$ and $1/9$ at $v=(1,1,1)/\sqrt3$. The quadratic conclusion thus leaves orientation dependence at fourth order.

**What the finite tests measure.** [One prefix of length 100](../04_CERTIFICATES/vp_d0_tiling_hull.py#L22-L44) has six distinct length-five patches. For the 72 starts with a full search window, each patch returns within 24 shifts. The [ring calculation](../04_CERTIFICATES/vp_gap_labeling_d0_tiling_hull.py#L43-L61) checks 25 spacings at size 987 against [stored labels](../02_REGISTRY/gap_labels.json). The [signature calculation](../04_CERTIFICATES/vp_galois_lorentz_signature.py#L47-L67) counts assigned signs. None of these tests supplies the physical group action.

**A different residual.** On functions constant within each zone, the [adjacency cubic](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#carrier-invariants-and-honest-spectrum) is $x^3-359x-2574$. [`isotropization_residual`](../03_FORMALIZATION/D0/Foundation/IsotropizationResidual.lean#L21-L29) proves the two integer coefficients. The [root intervals](../03_FORMALIZATION/D0/Combinatorics/TripartiteSignatureGeneral.lean#L47-L63) put the positive difference between the two negative roots in $(2.3207,2.3209)$. Dividing by the absolute value of their mean gives [about 0.2126](../04_CERTIFICATES/vp_isotropization_residual.py#L19-L32). For equal part sizes 11 the polynomial factors as $(x-22)(x+11)^2$. The gap then vanishes. Converting the splitting to an observed anisotropy remains open (`D0-ISOTROPIZATION-MECH-001`, `PROOF-TARGET`).

### 07.10.2 Which coefficient is bounded?

For the complete tripartite graph with parts $9,11,13$, there are $33$ vertices and $9\cdot11+9\cdot13+11\cdot13=359$
edges. Squaring the size of the four-letter alphabet gives $16$. This explains the arithmetic of a proposed ceiling

$$
|c_4|\ \stackrel{?}{\le}\ \frac{16\cdot359}{33}\delta_0^{12}
\approx 1.273\times10^{-9}.
$$

To prove the inequality one would have to define the fourth-order term in the action and estimate it. Rescaling such a term changes its coefficient without changing the edge count or alphabet.

A different bound is available in [`D0-GEOM-HIGHER-CURVATURE-FLOOR-BOUND-001`](../03_FORMALIZATION/D0/Geometry/HigherCurvatureSuppression.lean#L56-L77). Take an $N\times N$ real matrix $L$ with $N\ge1$, $|L_{ij}|\le B$ and densities $\rho_i\ge m>0$. Then
$`(L_\rho)_{ij}=L_{ij}/\sqrt{\rho_i\rho_j}`$ is bounded in magnitude by $B/m$. For every integer $k\ge0$,

$$
\left|\operatorname{Tr} L_\rho^k\right|\le N^{k+1}(B/m)^k.
$$

This follows by [bounding each entry of the power](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L77-L115) by $N^k(B/m)^k$ and summing the $N$ diagonal entries. The [numerical check](../04_CERTIFICATES/vp_spectral_action_eh_coefficient.py#L97-L109) uses powers three through five on a triangle. The bound
depends on size, entry scale and floor. Applying it along a refinement requires control of all three.

### 07.10.3 What a projection forgets

The proposed projection $Y$ from twelve dimensions to four has been associated with six binary choices. Here $Y$ denotes a linear readout, distinct from the outgoing block of [§07.9](#079-boundary-horizon-and-retained-information).

For a surjective linear map $Y:\mathbb R^{12}\to\mathbb R^4$ rank–nullity gives

$$
\dim\ker Y=12-4=8.
$$

A fibre over each output is an affine space of that dimension. Its cardinality is
infinite. Over the binary field the analogous linear map has $2^8$ preimages per output.

To justify $2^6=64$ by counting binary choices, one needs six free bits with all patterns
realized and distinguished. A specific code could provide those bits. For
instance let the output be the first four bits of a 12-bit word. Each of the 16 outputs has 256 preimages. Fixing the fifth and sixth bits to zero
leaves 64 per output. A physical use requires a reason for both restrictions.

Until the encoding, equivalence relation and allowed patterns are specified, the dimension change supplies no multiplier for gravity.

## 07.11 Finite phase and Newton calibration

The [balance in §04.6.π](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#046π-the-structural-angle-and-its-normalization) sets the angular step to $\delta_0$ and uses a weight $3/5$. It gives

$$
\pi_0=\tfrac65\varphi^2
$$

If a cycle adds $2\pi_0$ instead of $2\pi$ in the same radian units, the unwrapped phase difference after $N$ cycles is

$$
\Delta\Phi_N=2N(\pi_0-\pi).
$$

Each cycle contributes about $9.6266\times10^{-5}$ radians. A readout modulo $2\pi$ identifies differences separated by full turns.
A comparison of holonomies requires the same transport, orientation and angle convention. Merely changing the unit used to describe a full turn would produce no physical difference.

The [depth rule of §07.7](#077-a-depth-proposal-and-its-newton-comparison) contains no additional phase correction.
Choosing an exponent of $\pi_0/\pi$ after looking at $G_N$ would change the model and use the comparison as calibration. Any new proposal would need a reason in the transport law and a fresh independent test.

## 07.12 From cycle frequency to a possible matter observable

### A density of closures

Apply the [closure rate of §07.4](#closure-frequency-as-a-candidate-matter-observable) at level $k$ to a finite set of stable cycles of the fastest transitions through $x$.
Measure their positive periods $\tau(P)$ in ticks and use a neighbourhood $U_k$ of positive volume. Count a single oriented triangle of three one-tick steps, identifying cyclic shifts. Its contribution is

$$
\varrho_k^{\rm triangle}(x)=\frac1{3\operatorname{Vol}(U_k)}.
$$

Counting each starting point as a separate marked cycle triples this value. If both orientations are admitted and
distinguished, there are then six marked cycles. A detector that must start at $x$ has a different set of allowed marks.

This is a rate per volume. A rest frequency on a single cycle, a spectral gap of an operator and a gravitational source have different
definitions. Their relation would require a choice of units, dynamics and coupling to the metric. In particular the [relativistic assignment](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#046π-the-structural-angle-and-its-normalization) with $c=\hbar=1$ gives

$$
E^2-|\mathbf p|^2=\omega_0^2
$$

for angular rest frequency $\omega_0$. For a cycle with ordinary frequency $1/\tau$ the corresponding angular
frequency is $2\pi/\tau$ in the radian convention. One must fix that convention before comparing energies.

The prohibition on an obligatory external catalogue alone cannot establish uniqueness. Even with the same units, a detector with an internal tick of duration $`\tau_*`$ could weight each cycle
by $`\tau_*/\tau(P)^2`$. Doubling the period quarters that weight and halves the original one. The dependence of
the measured response on period must decide between such observables.

### A dimensionless factor

The [earlier boundary notation](https://github.com/gvakhrushev/d0_15/blob/4f99c2c46e646d21ae5b9b0491da17bd1b094da0/01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#L342-L354) was

$$
q_{\rm mass}=(1+\delta_0^3)^{-1},\qquad q_{\rm exact}=q_{\rm mass}q_{\rm res}.
$$

[§03.19.2](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03192-solving-the-coupled-boundary-problem) gives the mass prescription. The [neutron rate in §04.13](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) uses $q_{\rm mass}^{14}$. In $q_{\rm exact}$, the extra factor was [supplied in a previous calculation](https://github.com/gvakhrushev/d0_15/blob/4f99c2c46e646d21ae5b9b0491da17bd1b094da0/01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L829-L857) as $q_{\rm res}=1.0000043305576405$. [§06.12](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0612-runtime-coefficient-readout-sequence) distinguishes that calculation from the current additive seam correction.

At fixed $\delta_0$, changing the cycles or volume can change $\varrho_k$ while leaving $q_{\rm mass}$ fixed. A physical identification
would have to supply a normalization and explain which inputs are held fixed.

For an application to [§07.0](#the-two-directions-of-the-limit) the needed object is the variation of the
matter price on the same execution. In particular, if a residual is a function of the fields, its derivative also enters the source. The scalar discrepancy in a comparison of $G$ gives no such derivative.

For the particle models see [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#044-matter-as-defects-and-gap-labeled-spectra-over-the-φ-quasicrystalline-hull). The proposed identifications of mixing, meson and dark-energy
observables with gap labels remain open. The admissible uses of a finite certificate are summarized in [Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0510a-gap-label-certificate-discipline).

## 07.13 Einstein limit

In a real basis of dimension four, give one diagonal entry the sign opposite to the other three, with all off-diagonal entries zero.
This specifies a Lorentzian form. With $c=1$ the geometric action sought in that interpretation includes

```math
S_{\rm D0}^{\rm geom}\ \longrightarrow
\ \frac1{16\pi G_N}\int R\sqrt{-\det g}\,d^4x.
```

The coefficient depends on units and curvature convention. An action limit also requires a measure, the other surviving terms and treatment of the boundary.

The [conditional result of §07.0](#the-two-directions-of-the-limit) concerns normalized equations and recovery of solutions. Identifying the action itself, including terms with
vanishing bulk variation, is a different question. For example, adding a field-independent constant changes the action value without changing any first variation. Even agreement on exact solutions leaves the [off-shell variation](#0752-which-limit-would-finish-the-argument) to check.

## 07.14 Cosmology and the archive pressure

Let $\Pi_N$ project orthogonally onto the [kernel of the adjacency matrix](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#carrier-invariants-and-honest-spectrum), a sector of dimension
30 in the 33-dimensional scene. Use the [active and archive split](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#064-activearchive-decomposition) with this [scene archive](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#081-what-an-archive-denotes). A different observer window would require its own projection. Consider the operator

$$
\mathsf P_{\rm archive}^{\rm D0}
=-\frac{\delta_0^8}{30}\Pi_N.
$$

Its two eigenvalues are zero on the three-dimensional complement and $-\delta_0^8/30$ on the image of the projector. Hence

$$
\operatorname{Tr}\mathsf P_{\rm archive}^{\rm D0}=-\delta_0^8.
$$

The average over the image is smaller in magnitude by a factor of 30. An average over the whole space would instead divide the trace by 33. If the operator is used as an
observable, the choice between total and average matters. On the complementary rank-three projector, keeping the coefficient fixed would give trace $-\delta_0^8/10$ as in [§08.6](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#086-three-different-pressure-quantities).

The exponent and normalization are part of the definition. To identify this with pressure one still needs a relation to work under a volume change or the spatial components of the same stress
tensor. The sign of a trace alone cannot supply that relation. An expectation in a normalized state supported on the image equals $-\delta_0^8/30$, so the [centering used for a fluctuation model](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02222-theorem-finite-entropycoupling-macro-bridge-source) requires more input.

[Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#083-finite-response-and-survey-comparison) addresses the transfer to a cosmological prediction, a survey window and external
comparisons. These use additional assumptions about clocks, the background and the
measured quantities. Keep the proposed operator fixed when testing its predictions.
Choosing it from the observed residual would make that observation an input to the model.

## 07.15 Tests for a gravity derivation

Ask the following questions in order.

1. **Geometry.** Which operation determines the finite form, its signature and scale?
   Compare the [covariance test](#073-line-covariance-and-the-metric-problem) with the signed reading of a displacement.
2. **Source.** For a fixed preparation and identical allowed future tests, does dropping an old
   address or changing a reference affect a required answer? If so, which physical operation pays for it?
3. **Price.** Is all work counted once on the same history? Does
   the variation include the response of each internal quantity?
4. **Equations.** Can every independent field change be tested or lifted? Which boundary data are held fixed?
5. **Refinement.** Do the gain, norms and errors give convergence and recovery
   for the claimed class? What happens to the finite detector threshold?
6. **Calibration.** Were the depth, phase, residual and conversion
   to SI fixed before looking at $G$ or at the survey data?

The first failed implication sets the scope of the result. For example, a stable heat coefficient on a chosen graph can
still be reported as a spectral calculation when the physical source is missing. It cannot settle the second question.

For a direct check on the family of §07.0, compare [the actual two-step displacements](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) with the price.
The [counterexample with a hidden internal vector](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py#L82-L112) leaves both sets of readings unchanged. Changing entry 66 from zero to $n^6$ on that flat record changes three signed response pairs, at indices 22, 29 and 36 (zero-based). Both entries at index 22 become $n/4$. The independent link equations detect a change invisible to those displacements.

## 07.16 Finding the evidence

Use the [claim registry](../02_REGISTRY/claims.csv) for the current release decisions. Three identifiers from the [earlier gravity table](https://github.com/gvakhrushev/d0_15/blob/4f99c2c46e646d21ae5b9b0491da17bd1b094da0/01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#L440-L458) are still current.

| Claim | Evidence to read |
|---|---|
| `D0-METRO-002` | [§03.19.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) and the [scale check](../04_CERTIFICATES/vp_calibration_dag_and_lambda_section_rigidity_20260522.py) with a supplied electron energy |
| `D0-GRAV-002` | [§07.7](#077-a-depth-proposal-and-its-newton-comparison) and the [comparison](../04_CERTIFICATES/vp_single_section_gravity_completion.py) at a prescribed depth |
| `D0-COSMO-003` | [§08.7.1](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0871-a-conditional-attenuation-kernel) and the [attenuation test](../04_CERTIFICATES/vp_boundary_dark_survey_driver_kernel.py) with an input scale and a unit window |

The [alias list](../02_REGISTRY/aliases.csv) also preserves the following historical references for searching older texts. They have no independent release status.

| Earlier topic | Search labels |
|---|---|
| Measurement and scales | `D0-FOUND-003`, `D0-MATH-001`, `D0-METRO-001` |
| Residual, entropy and phase | `D0-BOUND-001`, `D0-THERMO-001`, `D0-PI0-001` |
| Geometry | `D0-CARRIER-002`, `D0-GRAV-001`, `D0-GRAV-003` |
| Cosmology | `D0-COSMO-001`, `D0-COSMO-004`, `D0-COSMO-005` |

In particular `D0-RESOLUTION-EXACT` was a label for a kind of calculation. A reader needing a physical
application should check the hypotheses of the individual result and the [application recorded in the assembly](../02_REGISTRY/gr_assembly/VIEW.md#obligations).

## 07.17 Where the inputs are defined

| Question | Book |
|---|---|
| What can the observer measure? | [00 · Admissibility](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003-admissible-measurement-skeleton) |
| Which finite scene and which return assumptions? | [01 · Graph](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#carrier-invariants-and-honest-spectrum) and [02 · Joint returns](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0233-forced-return-windows-and-non-post-hoc-phase-unfolding) |
| What are the action scale and price? | [03 · Calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0319-checking-the-calibration-and-the-boundary-equations) and [variation](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action) |
| What are the proposed matter observables? | [04 · Terminal modes](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#045-terminal-matter-triad) |
| What conclusion does a check support? | [05 · Reusing a result](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#058u-reusing-an-earlier-result) |
| What remains accessible after an update? | [06 · Observer window](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06v16-two-split-rule--medium-archive-and-observer-purification) |
| What geometry and equations follow? | [07 · Both directions](#the-two-directions-of-the-limit) |
| How is a survey observable constructed? | [08 · Survey comparison](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#083-finite-response-and-survey-comparison) |
| Can curvature survive zero price response? | [09 · Wave test](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response) |

## 07.18 How to test a continuum interpretation

A finite heat trace, covariance or tensor can suggest a continuum description. There are two distinct questions about that description.

**Which terms survive?** Suppose an effective action is organized by the number of derivatives and a retained
comparison measures the difference from its leading term. In a fixed norm write the observable variation as

$$
F_L=F_L^{(2)}+E_L.
$$

One way to use the threshold in [§07.10](#0710-a-proposed-threshold-for-higher-curvature) would be to establish a bound of the form

```math
\|E_L\|\le C\left(\ell_P^{\rm D0}/L\right)^2
```

in the chosen dimensionless units with $C\ge0$ uniform over the stated family and scales. Then $`L>\sqrt C\,L_{\rm cut}`$
suffices for $`\|E_L\|<\mathcal I_{12}`$. If $C=0$ the remainder vanishes. The proposed threshold itself corresponds to taking $C=1$. A different normalization or a factor growing with refinement changes this conclusion.

A small value for one trace gives a bound on only one functional. For example a diagonal perturbation with diagonal
$(1,-1)$ has zero trace and unit operator norm. Trace control would need a separate argument to control the full source.

**Which equation remains?** Symmetry and a conservation identity constrain the form of a candidate tensor.
They leave choices. For a metric connection, adding $\Lambda g$ with constant $\Lambda$ to a symmetric
divergence-free tensor preserves both properties. Multiplication by a constant also preserves them. A
zero-background condition, derivative restrictions and a normalization can therefore carry essential information. In particular $\nabla g=0$ leaves the added constant multiple invisible to the divergence test.

The formal result [MacroEinsteinInterface](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean#L14-L39)
derives the [finite trace identity](#076-geometric-heat-trace-and-einstein-interface) from the positive weights and symmetric matrix of its witness. In the [finite construction](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean#L41-L71) conservation is a zero sum of net fluxes. The [output field](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean#L101-L114) `higherCurvatureCut`
is set to `M.secondOrder`, here the [resolution predicate](../03_FORMALIZATION/D0/Geometry/SpectralActionAdmissibility.lean#L17-L18). The field `ttStressCoupling` is set to `M.finiteCutCompatible`, here the TT property of a projected probe.
The names in the output record do not provide an estimate on $E_L$ or a physical coupling.

For exact identification, compare the full source
covectors on all physical variations after the stated transport. For a limit, a controlled remainder can suffice. A
term invisible on one solution can be visible on nearby probes.
This explains the need for error and lift estimates with the actual gain in [§07.0](#the-two-directions-of-the-limit).

For a model where the error estimate fails, one can still use the finite operator directly.
Failure of the estimate gives no prediction of a new interaction and no value for its coupling.

## 07.19 Reproducing the scale calculations

### 07.19.1 Separating the inputs

The [numerical calculation](../04_CERTIFICATES/vp_single_section_gravity_completion.py#L13-L45) in [§07.7](#077-a-depth-proposal-and-its-newton-comparison) can be
reproduced in three steps. Keep the dimensionless
depth distinct from the dimension of a vector space. From the repository root run `python3 -B 04_CERTIFICATES/vp_single_section_gravity_completion.py`.

1. Form the exponent $n=9\cdot11$ and set $D_L=8\varphi^n(1+\delta_0/13)$.
2. Use $\ell_0=h/(38m_ec)$ from the single scale
   convention in [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units). Then $\ell_P^{\rm D0}=\ell_0/D_L$.
3. Use $\hbar=h/(2\pi)$ and compute $G_N^{\rm D0}=c^3(\ell_P^{\rm D0})^2/\hbar$.

Combining the equations gives an independent check of the units,

$$
G_N^{\rm D0}=\frac{2\pi h c}{38^2m_e^2D_L^2}.
$$

Here $h$ in the numerator denotes Planck's constant. It is unrelated to the refinement spacing in [§07.0](#070-from-verification-to-the-field-equations). Since $hc$ has units $`\mathrm{kg\,m^3\,s^{-2}}`$, division by a squared mass gives the required SI unit.

A calculation that starts with the reference value of $G$ can invert the same equations,

$$
D_{\rm ref}=\frac{\sqrt{2\pi h c/G}}{38 m_e}.
$$

For the reference in [§07.7](#077-a-depth-proposal-and-its-newton-comparison), $D_{\rm ref}/D_L-1=\sqrt{G_N^{\rm D0}/G}-1\simeq-0.000319837$. This is the fractional change
needed to match the reference. It would be circular to use $D_{\rm ref}$ to choose a formula for $D_L$ and then claim the original $G$ as an independent check.

The depth proposal and the physical origin of the comparison operation are also logically distinct. An exact match to the reference would still leave the
issue of the field variation in [§07.0](#070-from-verification-to-the-field-equations). Conversely a successful derivation of an equation would need a separate calibration to test its dimensional coefficient.

### 07.19.2 Phase sensitivity

For an independently specified change in terminal transmission, replace $13$ in the correction factor by $r>0$. The ratio of the two Newton outputs would then be

$$
\frac{G(r)}{G(13)}
=\left(\frac{1+\delta_0/13}{1+\delta_0/r}\right)^2.
$$

Keeping the same pair count and electron calibration gives $G(12)/G(13)\simeq0.9985020$ and $G(14)/G(13)\simeq1.0012866$. Here $r$ changes only the denominator in the proposed correction,
leaving the graph itself fixed. Comparing nearby denominators cannot establish that only one transport law is possible.

The [phase accumulated around a loop](#0711-finite-phase-and-newton-calibration) is a separate observable. Identifying that phase with a change of the length scale requires a transport equation.

### 07.19.3 Higher-curvature threshold in SI

For $\delta_0=(\sqrt5-2)/2$ and the same electron calibration, the proposed criterion of [§07.10](#0710-a-proposed-threshold-for-higher-curvature) gives

| Quantity | Value |
|---|---|
| $\mathcal I_{12}$ | $7.31282200941\times10^{-12}$ |
| $L_{\rm cut}$ | $5.97487000645\times10^{-30}$ m |
| $\eta_{\rm HC}(L_{\rm cut})$ | $\mathcal I_{12}$ |

For a direct check, change the length by a factor of two on either side of the boundary. Then

$$
\eta_{\rm HC}(L_{\rm cut}/2)=4\mathcal I_{12},\qquad
\eta_{\rm HC}(2L_{\rm cut})=\mathcal I_{12}/4.
$$

The [script](../04_CERTIFICATES/vp_single_section_gravity_completion.py#L46-L55) checks both strict inequalities and tests the equality with a relative
tolerance of $10^{-14}$. In a program, compare the lengths directly to implement the strict cutoff at the boundary. Two separately rounded powers can otherwise disagree about equality.

This calculation uses a proposed length and a definition of resolution. There is no independent experimental observation of the transition in this
calculation. To decide whether a particular higher-order term can be ignored one still needs the bound in the units of the observable ([§07.18](#0718-how-to-test-a-continuum-interpretation)).

## 07.20 The line index and the depth

The line model uses two specified sets of labels, $V_9$ and $V_{11}$. A covariance table with one entry for each ordered pair has

$$
n_{\rm pair}=|V_9\times V_{11}|=99
$$

positions. A cross-covariance matrix between random vectors of dimensions nine and eleven
also has this shape. Its rank is at most nine. For example, let $X$ have covariance $I_9$ and form $Y$ by appending two zero coordinates. Then $`\operatorname{Cov}(X,Y)=[I_9\;0]`$ has rank nine. An independent $Y$ with the same distribution gives rank zero.

The same table can be filled by a parallel update or by a sequence of scalar operations. A physical explanation
for $\varphi^{99}$ must show which operations are successive and which change scale. The table specifies neither.

Use $n_{\rm pair}$ for the count and $D_L$ for the full multiplier in [§07.7](#077-a-depth-proposal-and-its-newton-comparison). A tensor product uses the count differently in [§07.22](#0722-which-choice-produces-99).

## 07.21 Boundary counts and the proposed area law

Dividing $A_{\rm D0}$ oriented elementary units into independent groups of four gives $A_{\rm D0}/4$ groups. This assumes a partition, a unit of capacity per group
and divisibility by four. A four-letter alphabet can also encode two binary digits per letter. The alphabet by itself does not specify the entropy of a boundary state.

**Cut proposal.** Distinguish the capacity of one chosen cut, the minimum capacity
for given terminals and the entropy of a reduced state. In the [four-vertex example](../04_CERTIFICATES/vp_finite_mincut_holographic_entropy.py#L65-L115) the only arcs of positive capacity are $0\to2$ and $1\to3$, each with capacity two.
Both leave $`\{0,1\}`$, so that cut has capacity four. Neither leaves $`\{0,2\}`$, which still separates source 0 from sink 3. Since capacities are nonnegative, the minimum is zero. The certificate divides the fixed capacity by four to get one. Computing an entropy would require a state and a choice of subsystem.
The graph differs from the scene $K(9,11,13)$. See [§07.40](#0740-capacity-flux-and-a-macroscopic-interpretation).

**Colour proposal.** The three parts of the scene give a proper colouring with three colours. Choosing a vertex from each part gives a triangle, which requires
three. Hence the exact chromatic number is three ([`D0-SCENE-CHROMATIC-THREE-NOGO-001`](../03_FORMALIZATION/D0/Combinatorics/SceneChromaticThree.lean#L94-L105)).
An upper bound of four for a planar map cannot force a minimum of four on this scene.

**Conditional value.** The [capacity calculation](../04_CERTIFICATES/vp_black_hole_capacity_a4_witness.py#L5-L23) uses the four-role normalization to obtain

$$
S_{\rm D0}^{\rm BH}=A_{\rm D0}/4.
$$

The [rational identity](../03_FORMALIZATION/D0/Gravity/BlackHoleCapacityA4.lean#L15-L21) holds even at five cells, with capacity $5/4$ but only one complete group of four. The relation to horizon entropy requires a map from geometric area to independent states, the logarithm convention and a physical
account of the accessible sector. For example, a product state and an entangled pair on the same two qubits can give [reduced entropies](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06v16-two-split-rule--medium-archive-and-observer-purification) of zero and $`\log 2`$. Comparing divisors tests the normalization after it has been supplied.

## 07.22 Which choice produces 99?

With $\dim\mathcal H_j=j$ the proposed line space is

$$
\mathcal H_{\rm line}=\mathcal H_9\otimes\mathcal H_{11}.
$$

A product basis gives exactly 99 vectors. The same construction for the other pairs gives 117 and 143. The
[certificate](../04_CERTIFICATES/vp_phi99_depth_forcing.py#L8-L19) checks these three products and excludes 98 and 100 within this list.

If the terminal sector is specified to be $V_{13}$ and the other two sectors both enter exactly
once, the product is unique. The choice of sectors and of a tensor product carries that conclusion.

A further rule is needed to turn a basis size into the exponent of a scale transformation. For example a single application of $\varphi I$
on this space has operator norm $\varphi$ and determinant $\varphi^{99}$. A measured length would have to depend on the appropriate quantity.

## 07.23 Return windows and residue counts

The finite unfolding in [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0122-candidate-return-windows-from-terminal-capacity) keeps an ordered registration and a residue class. A change of generator of the
cyclic group of size $q$ is multiplication by a unit. Indeed, the additive order of a residue $a$ is $q/\gcd(a,q)$. The number of these changes is Euler's totient $\varphi_E(q)$.

For the terminal convention set

$$
q_T=4\cdot11=44,\qquad m_T=4+3=7.
$$

A vertex in the part of size 13 has degree $d_{13}=9+11=20$. The unit count agrees with this degree,

$$
|(\mathbb Z/44)^\times|
=44(1-1/2)(1-1/11)=20.
$$

This is [`D0-WINDOW44-TOTIENT-M1-001`](../03_FORMALIZATION/D0/VNext2/Window44Totient.lean#L37-L46), checked by [enumeration](../04_CERTIFICATES/vp_window44_totient_m1.py#L19-L31). For the group decomposition see [§04.5.5](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0455-the-units-modulo-44-and-the-cabibbo-comparison) and the [counts](../03_FORMALIZATION/D0/Claims/Window44GroupSpectrum.lean#L28-L80) in
`D0-WINDOW44-GROUP-SPECTRUM-001`. The neighbouring moduli 43 and 45 have 42 and 24 units. The value 20 also occurs for 25.

The choice to read all units is consequential. Their squares form an intrinsic
subset $`\{1,5,9,25,37\}`$, preserved by every automorphism since $\sigma(a^2)=\sigma(a)^2$.
Selecting this subset would also require no external naming catalogue. A task that
requires *every* change of cyclic generator would distinguish the two rules.

For the [electroweak convention](../04_CERTIFICATES/vp_v1143_forced_return_windows_capacity.py#L18-L35) define the pair

$$
q_{\rm EW}=2\cdot5(2\cdot33+5)=710,\qquad
m_{\rm EW}=5d_{13}+13=113.
$$

The ratio is close to a full turn in radians. The two useful error measures differ,

$$
|710/113-2\pi|\simeq5.34\times10^{-7},\qquad
|710-113\cdot2\pi|\simeq6.03\times10^{-5}.
$$

**Least denominator.** Let $q,m$ be positive integers. A ratio $q/m$ with error below $10^{-6}$ beats $377/60$, whose error exceeds $10^{-4}$. The [bounds](../04_CERTIFICATES/vp_ew_window_forcing.py#L12-L37) on $`\pi`$ give $333/53<4\pi-377/60$. Any improvement on $377/60$ therefore lies strictly between $333/53$ and $377/60$. Thus $a=53q-333m$ and $b=377m-60q$ are positive integers.
Since $53\cdot377-60\cdot333=1$, we have $m=60a+53b\ge113$ and $q=377a+333b$. Equality requires $a=b=1$ and gives $q=710$. See the [proof](../03_FORMALIZATION/D0/Geometry/PhaseReturnBranchCount.lean#L52-L90) and the [rational check](../04_CERTIFICATES/vp_ew_window_forcing.py) (`D0-EW-WINDOW-FORCING-001`).

The totient alone cannot choose this numerator. The alternatives $355$ and $568$ also have 280 units ([check](../04_CERTIFICATES/vp_v1143_forced_return_windows_capacity.py)). They omit the orientation factor or use four labels instead of five.
The physical choice of a phase and tolerance remains open. The [irrational rotation](#0725-irrational-rotation-and-finite-return) in §07.25 uses a different phase.

## 07.24 When a branch count gives a depth

The two moduli give the following counts.

| Window | Factorization | Number of units |
|---|---|---|
| $44$ | $2^2\cdot11$ | $20$ |
| $710$ | $2\cdot5\cdot71$ | $280$ |

If the second set of units splits into eight equal sectors, each sector has $280/8=35$ members. The equal partition
is additional information. Divisibility supplies a possible size but no distinguished partition of physical records.

For a partition into cosets one needs a subgroup of order 35 and a reason to use its cosets. By the Chinese remainder theorem the units modulo 710 form the product of the unit groups modulo 2, 5 and 71, hence
$C_1\times C_4\times C_{70}$. The elements of odd order are trivial in $C_4$ and form the subgroup of order 35 in $C_{70}$. Equivalently, select units satisfying $a^{35}=1$ modulo 710.
The subgroup has index eight. Its cosets have equal size, and every group automorphism permutes the cosets.
Thus the partition can be defined without choosing a generator.

The unresolved interpretation is why these eight classes correspond to the eight signed roles of the readout, and
why the count *within* a class measures successive radial
operations. [§04.7](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) treats the particle readout separately.

## 07.25 Irrational rotation and finite return

In the rotation $x\mapsto x+\alpha\bmod1$ with $\alpha=\varphi^{-2}$, a positive period $m$ would imply
$m\alpha\in\mathbb Z$. This contradicts irrationality. At resolution $1/M$ for a positive integer $M$, put the first $M+1$ orbit points in $M$ equal half-open arcs. Two share an arc. Their index difference gives a positive return within $1/M$ of the start in circle distance.

The residue $n\bmod q$ has a different property. It repeats after $q$ steps for *every* positive
integer $q$. Observing such repetition after imposing a quotient cannot select 44 or 710.

For the statements involving the rotation, return counts and the combined predicate see the following Lean modules.

- [`HurwitzRigidPhaseGenerator`](../03_FORMALIZATION/D0/Geometry/HurwitzRigidPhaseGenerator.lean#L33-L59) proves irrationality. Its extremal score compares the period-one class.
- [`PhaseReturnBranchCount`](../03_FORMALIZATION/D0/Geometry/PhaseReturnBranchCount.lean#L14-L31) collects the arithmetic of the specified windows.
- [`PhaseUnfoldingQuasicrystal`](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean#L17-L56) proves density for integer iterates and excludes a positive exact period. It conjoins the rotation and count statements. The counts require their own input.

The [finite rotation word](../04_CERTIFICATES/vp_d0_tiling_hull.py#L12-L19) used for the tiling test in [§07.10.1](#07101-isotropy-at-second-order)
uses the complementary frequency $\varphi^{-1}=1-\alpha$. Its prefix checks return windows. A proof about an infinite symbolic readout would also have to specify its partition.


## 07.26 Graph distance, signature and the smooth limit

The four [matrices](../03_FORMALIZATION/D0/Algebra/GammaMatrices.lean#L25-L80) in `D0-CARRIER-003` satisfy the [Clifford relation](../03_FORMALIZATION/D0/Algebra/Clifford.lean#L5-L8) $`\{\gamma^\mu,\gamma^\nu\}=2\eta^{\mu\nu}I`$ with the chosen convention $\eta=\operatorname{diag}(1,-1,-1,-1)$. The role count alone leaves the choice of sign open. The [Lorentz bridge](../03_FORMALIZATION/D0/Bridge/LorentzBridge.lean#L7-L21) takes a macroscopic limit and integration of the spin cover as hypotheses. The next distance calculation is positive.

On a finite connected graph with at least one edge, give each unit edge $(i,j)$ a two-dimensional block with $D$ the endpoint swap and a real $f$ acting by $\operatorname{diag}(f_i,f_j)$. Each commutator block is $f_j-f_i$ times the matrix with rows $(0,1),(-1,0)$. Taking direct sums gives

```math
\|[D,f]\|=\max_{i\sim j}|f_i-f_j|.
```

On the ball $`\|[D,f]\|\le1`$, telescoping along a shortest path gives $|f_p-f_q|\le d(p,q)$. The function $f_x=d(p,x)$ attains equality by the triangle inequality ([`D0-CONNES-DISTANCE-GEODESIC-001`](../04_CERTIFICATES/vp_connes_distance_geodesic.py#L36-L72)). On the path of three vertices, using vertex adjacency for $D$ instead gives norm $\sqrt2$ for $f=(0,1,2)$, since the commutator has squared singular values $2,2,0$. The edge blocks give one. Compare [the finite test on a path and a cycle](../04_CERTIFICATES/vp_connes_graph_distance_owner.py) (`D0-CONNES-GRAPH-DISTANCE-OWNER-001`). No clock enters this calculation.

**Which isometries?** For $K(9,11,13)$ the [size test](../03_FORMALIZATION/D0/Foundation/GraphSpaceNoIsometry.lean#L26-L51) proves that every size-preserving permutation of the zones is the identity (`D0-GRAPH-SPACE-NO-ISOMETRY-001`). Their indicator vectors have distinct squared norms. Yet dividing each by the square root of its size gives an orthonormal basis of the zone-constant space. Mapping that basis to three orthogonal unit axes is a linear isometry. The existence of this map neither permutes zones of unequal sizes nor privileges one physical assignment of axes.

[`D0-IM-003`](../03_FORMALIZATION/D0/IM/ContinuumFromFractalTick.lean#L56-L80) gives $A(s+t)=A(s)A(t)/A_0$ for $A(t)=A_0\varphi^{-t}$ and $A_0\ne0$. [`D0-SMOOTH-001`](../03_FORMALIZATION/D0/Bridge/SmoothMetricBridge.lean#L6-L21) takes compatibility, nondegeneracy, heat convergence, a four-dimensional Weyl law and signature as inputs. The [flat heat limit](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral1-what-converges-under-fresh-sampling) covers the specified periodic differences. The smooth interpretation in `D0-SMOOTH-MANIFOLD-PASSPORT-001` also needs the following two steps.

- [`D0-RIEFFEL-GHP-CONTINUUM-OWNER-001`](../03_FORMALIZATION/D0/Bridge/RieffelGHPBridge.lean#L13-L26) requires an actual metric, a proof of convergence in it and identification of the limit ([`ASSUMP-RIEFFEL-GHP`](../02_REGISTRY/assumptions.csv#L19)).
- [`D0-CONNES-RECONSTRUCTION-OWNER-001`](../03_FORMALIZATION/D0/Bridge/ConnesReconstructionBridge.lean#L13-L26) requires the algebraic and analytic hypotheses of reconstruction on the limit triple ([`ASSUMP-CONNES-RECONSTRUCTION`](../02_REGISTRY/assumptions.csv#L11)). Eigenvalues alone are insufficient.

[`vp_smooth_manifold_passport.py`](../04_CERTIFICATES/vp_smooth_manifold_passport.py#L36-L60) checks registration and wording under `D0-BRIDGE-COMPRESSION-001`. The [assumption check](../04_CERTIFICATES/vp_smooth_manifold_formalism_passport.py#L22-L44) requires named inputs and failure modes (`D0-SMOOTH-MANIFOLD-FORMALISM-PASSPORT-001`). The [algebra-compatible example](../04_CERTIFICATES/vp_inductive_spectral_triple_tower.py#L32-L59) retains a projection of zero seminorm separating two states (`D0-SMOOTH-QUANTUM-METRIC-PASSPORT-001`). Its arbitrary multiples force infinite distance, as in [Book 02 §02.15.2](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg). See [§07.52](#0752-which-limit-would-finish-the-argument) for the remaining gap.

## 07.27 Three different Laplacians

| Operator | Null mode | Use |
|---|---|---|
| Diagonal entries $x.\mathrm{val}$ | First basis vector | [`D0-ARCHIVE-LAPLACIAN-001`](../03_FORMALIZATION/D0/Geometry/ArchiveLaplacianProperties.lean#L14-L50), positivity and kernel |
| Simple unit cycle $L_N$ for $N\ge3$ | Constant vector | [Nearest neighbours with off-diagonal weight](../03_FORMALIZATION/D0/Geometry/ArchiveLaplacianPhaseNaturality.lean#L24-L87) $`-1`$ (`D0-ARCHIVE-LAPLACIAN-PHASE-NATURALITY`), Dirichlet energy and seam |
| Sum of four simple cycle Laplacians on separate axes, scaled by $N^2$ | Constant vector | [Flat product model](../03_FORMALIZATION/D0/Geometry/ArchiveRoleProductLaplacian.lean#L117-L127) with periods normalized to one |

The [four roles](../03_FORMALIZATION/D0/Geometry/ArchiveRoleEquivalence.lean#L46-L57) are assigned signs in a separate definition (`D0-ARCHIVE-ROLE-SIGNATURE-SEPARATION-001`). The [rational Hodge decomposition on the scene](../03_FORMALIZATION/D0/Geometry/SceneHodgeDecomposition.lean#L151-L163) uses the tripartite incidence maps (`D0-HODGE-001`). Neither choice turns the four-axis sum into a wave operator.

The diagonal operator sends the constant one to the vector of indices. For $N=2$, a simple edge and a forward periodic difference give different Laplacians. The former has degree one, the latter counts both arcs and has degree two. Their four-axis sums have unscaled diagonal entries 4 and 8. They agree for $N\ge3$. See the [two-site test](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral1-what-converges-under-fresh-sampling).

**Which point distance?** At displacement $(1/4,1/4,0,0)$, $\ell^1$ gives $1/2$ and $\ell^2$ gives $\sqrt{1/8}$. [`D0-ARCHIVE-HODGE-DIRAC-EUCLIDEAN-METRIC-MISMATCH-NOGO-001`](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeDiracMetricMismatchNoGo.lean#L62-L67) proves the arithmetic discrepancy. Its proposition contains no operator.

For the [Hodge/CAR operator](../02_REGISTRY/research/A4D_NATIVE_HODGE_CONNES_METRIC.md#1-fix-the-actual-triple-and-its-readout) at $N\ge2$, use real scalar multiplication at every site on all sixteen occupation states. If $\ell_r$ is the shortest coordinate separation in steps, the distance is $\sqrt{\sum_r\ell_r^2}/N$. To see the [upper bound](../02_REGISTRY/research/A4D_NATIVE_HODGE_CONNES_METRIC.md#2-upper-bound-from-every-actual-fock-column), test every commutator column. The possible occupations recover all corner gradients of the multilinear interpolant. Their convex combinations bound the gradient on a cube. Column bounds alone need not control the operator norm. For the [lower bound](../02_REGISTRY/research/A4D_NATIVE_HODGE_CONNES_METRIC.md#3-sharp-lower-bound-from-existing-scalar-fields) use the sum of coordinate distances from the start, weighted by $`\ell_r/(N\|\ell\|_2)`$ for distinct endpoints. Anticommutation cancels the cross terms in the squared norm. This function attains the bound.

The distance proof is analytic. The [formal calculation](../02_REGISTRY/research/certificates/a4d_native_hodge_connes_metric.lean) verifies operator identities. The [numerical and exact checks](../02_REGISTRY/research/certificates/a4d_native_hodge_connes_metric_check.py) include a counterexample to replacing the operator norm by the largest column norm. Use the [original inputs and replay command](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#maintenance-and-empirical-verification-notes). The stored test also checks the historical Book 03 file.

## 07.28 Compatibility of quadratic forms

Let $Bf=(f_0,\ldots,f_{N-1},f_0)$ and use the simple cycle with $N=n+2$, $n\ge0$. For $N\ge3$, the closing edge is replaced by an edge of the same difference and a zero difference. Thus $B^\top L_{N+1}B=L_N$. At $N=2$ the triangle counts the original difference twice and gives $2L_2$. Replacing each $L_j$ by $j^2 L_j$ multiplies the pullback factor by $((N+1)/N)^2$ ([scale comparison](../03_FORMALIZATION/D0/Geometry/ArchiveMetricLaplacianScaleNoGo.lean#L81-L89), `D0-ARCHIVE-METRIC-LAPLACIAN-SCALE-OWNER-001`).

`D0-ARCHIVE-LAPLACIAN-RG` gives [both energy factors](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCanonicity.lean#L301-L359) by pullback. The lift [fails to intertwine](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCanonicity.lean#L241-L254) the two unscaled operators at every level. Preserving the quadratic form on lifted inputs does not prescribe the full output vector.

## 07.29 The seam in one and four dimensions

For $N\ge3$, the only nonzero rows of the [unscaled difference](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCanonicity.lean#L139-L164) $C=L_{N+1}B-BL_N$ are rows 0 and $N$, returning $f_{N-1}-f_0$ and $f_1-f_0$. They are
independent. Hence $`(\operatorname{rank}C,\|C\|_{\rm HS}^2,\langle C,B\rangle)=(2,4,-2)`$ in the Frobenius pairing. At $N=2$ only the middle
row survives, returning $f_1-f_0$. The [triple](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCanonicity.lean#L175-L194) is $(1,2,1)$. Independent permutations of input and output labels preserve the sum of squares
([`D0-ARCHIVE-SEAM-CANONICITY-001`](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCanonicity.lean#L381-L400)). Starting at $n=0$,
the first $m+1$ squared norms therefore sum to $2+4m$. A [single squared norm](../03_FORMALIZATION/D0/Geometry/ArchiveCurvatureDensity.lean#L21-L54) vanishes exactly when the two operators intertwine (`D0-ARCHIVE-SEAM-CURVATURE-001`).

**Three comparisons.** For the [record kernel](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L102-L104), [entrywise equality](../03_FORMALIZATION/D0/Geometry/ArchiveCurvatureObstruction.lean#L5-L20) holds by the recursive definition (`D0-GEOM-OBSTRUCT-001`). For the cycle Laplacian and $n>1$, the fine vertices $n+2,1$ are nonadjacent but project to the neighbours $0,1$. This [entrywise defect](../03_FORMALIZATION/D0/Geometry/ArchivePhaseCurvatureObstruction.lean#L102-L160) (`D0-ARCHIVE-PHASE-CURVATURE`) tests individual entries. The intertwining test above instead compares the full actions on lifted vectors.

In four dimensions take the sum of the four single-axis operators acting on separate factors. In the [difference of the two transports](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCurvatureScope.lean#L148-L171) each summand replaces one factor of $B^{\otimes4}$ by
$C$. Write $`b=\|B\|_{\rm HS}^2=N+1`$. The four squares and twelve ordered cross terms give

```math
\|C^{(4)}\|_{\rm HS}^2=4\|C\|_{\rm HS}^2 b^3+12\langle C,B\rangle^2 b^2=\begin{cases}324&N=2,\\16(N+1)^2(N+4)&N\ge3.\end{cases}
```

For a doubled two-vertex edge the two outer rows of $C$ both return $f_1-f_0$, with zero middle row. The triple becomes $(1,4,-2)$, giving $864$ instead of $324$ (`D0-ARCHIVE-SEAM-CURVATURE-SCOPE-001`).

**Why the energy factor does not transfer.** When pulling back a single-axis term, each of the other three axes contributes
$B^\top B=\operatorname{diag}(2,1,\ldots,1)$. The two [diagonal ratios](../03_FORMALIZATION/D0/Geometry/ArchiveSeamCurvatureScope.lean#L124-L145) at the all-zero and all-one sites differ by a factor $2^3$, ruling out a common scalar (`D0-ARCHIVE-1D-TO-4D-RG-LIFT-NOGO-001`).

**Which limit?** The flat and product maps from 81 sites to 16 have six and sixteen points above zero. [Book 06 §06.34](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0634-refinement-seam-as-archive-forgetting-boundary) separates their complete address histories (`D0-ARCHIVE-TWO-LIMIT-SEPARATION-001`). The [operator comparison](../03_FORMALIZATION/D0/Geometry/ArchiveOperatorIdentityAudit.lean#L96-L109) distinguishes the pulled-back record kernel from the index diagonal (`D0-ARCHIVE-OPERATOR-IDENTITY-AUDIT-001`).

For the flat map from side $2L$ down to $L$, compose the successive reductions modulo $t^4$. The labels $0$ and $t^4$ for $L\le t<2L$ all project to zero. Under arbitrary bijections with the Hodge sites, if the distortion in the full point distance is $\eta$, these $L+1$ points fit in a ball of radius $\eta$ about any one of them. Each coordinate has at most $4L\eta+1$ possible values. Thus

$$
 \eta\ge\frac{(L+1)^{1/4}-1}{4L}.
$$

This [packing bound](../02_REGISTRY/research/A4D_NATIVE_HODGE_ARCHIVE_METRIC_REFINEMENT.md#4-the-declared-physical-mesh-family-already-witnesses-the-obstruction) excludes uniform $O(1/L)$ distortion on doubling, even if $L$ stays a multiple of four. It allows slower convergence to zero. Other correspondences between the grids are a separate question.

**Can the record recover the response?** Fix a nonempty class of admissible inputs at each level. Let $r_n(x)$ be the retained record and $F_n(x)$ the required response in a common pseudometric at that level. A function of $r_n$ alone can approximate $F_n$ uniformly with vanishing error [exactly when](../03_FORMALIZATION/D0/Geometry/ArchiveTwoLimitSeparation.lean#L231-L251) all pairs having the same record give responses whose separation tends uniformly to zero.

Indeed, an error below $\epsilon/2$ bounds the separation by $\epsilon$ by the triangle inequality. Conversely choose one representative per occupied record and use its response. For unoccupied records use the response of any input at that level. This proves existence. Physical admission still requires a realizable reader. For [§07.0](#the-two-directions-of-the-limit) compare the **full** covectors after transport, with actual gain and the factor $`1+\|R_h\|`$ in the bound.

A continuous encoding of a connected field family into a discrete or totally disconnected space is constant at each level because its image is connected. Any pointwise limit of functions of those records alone into a Hausdorff space is constant too. This [obstruction](../03_FORMALIZATION/D0/Geometry/ArchiveTwoLimitSeparation.lean#L203-L226) leaves discontinuous quantization and additional real data as possibilities. Their physical availability needs justification.

For the metric model see [`D0-ARCHIVE-ROLE-PHASE-PRODUCT-CARRIER-001`](../03_FORMALIZATION/D0/Geometry/ArchiveRolePhaseCarrier.lean#L26-L51), [`D0-ARCHIVE-PHASE-EDGE-METRIC-SCALE-001`](../03_FORMALIZATION/D0/Geometry/ArchivePhaseEdgeMetricScale.lean#L33-L64) and [`D0-ARCHIVE-4D-METRIC-LAPLACIAN-001`](../03_FORMALIZATION/D0/Geometry/ArchiveRoleProductLaplacian.lean#L117-L127). The flat target in [`D0-ARCHIVE-4D-CURVATURE-PERTURBATION-BRIDGE-001`](../03_FORMALIZATION/D0/Geometry/Archive4DCurvaturePerturbationBridge.lean#L14-L20) has zero curvature by convention. [`D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001`](../03_FORMALIZATION/D0/Geometry/ArchiveConcreteSpectralPropinquity.lean#L26-L44) adds two assumed bounds via a common limit. Proving the stage estimates remains open. [`D0-A2-EINSTEIN-DIVERGENCE-OBSTRUCTION-NOGO-001`](#the-edge-derivative-and-the-conserved-matrix) limits the inference from a trace square to a conserved tensor.

## 07.30 Variation of one seam and of the total action

Work with the real, unscaled cycle Laplacians of [§07.29](#0729-the-seam-in-one-and-four-dimensions). Fix the lift $B$ and the finer Laplacian. Vary the coarse Laplacian by $\varepsilon D$. For the Frobenius
pairing $\langle X,Y\rangle=\operatorname{Tr}(X^\top Y)$ the seam changes from $C$ to $C-\varepsilon BD$. Thus

```math
\begin{aligned}
\|C-\varepsilon BD\|_{\rm HS}^2
&=\|C\|_{\rm HS}^2
  -2\varepsilon\langle C,BD\rangle
  +\varepsilon^2\|BD\|_{\rm HS}^2,
\\G&=-2B^\top C.
\end{aligned}
```

The linear term is $\varepsilon\langle G,D\rangle$. The [quadratic expansion](../03_FORMALIZATION/D0/Geometry/ArchiveVariation.lean#L54-L86) uses only the fixed lift and the specified line.
For the canonical seam the [row sums](../03_FORMALIZATION/D0/Geometry/ArchiveBianchiIdentity.lean#L7-L79) of both Laplacians vanish.
Since $B\mathbf1=\mathbf1$, this gives $C\mathbf1=0$ and $G\mathbf1=0$. It says nothing yet about $G^\top\mathbf1$.

In the [finite action](../03_FORMALIZATION/D0/Geometry/ArchiveActionFunctional.lean#L8-L36) $`\sum_{j=0}^{m-1}\|C_j\|_{\rm HS}^2`$ with $`C_j=L_{j+1}B_j-B_jL_j`$, the sum vanishes exactly when every included step intertwines (`D0-ARCHIVE-ACTION-001`). An interior $L_n$ occurs twice.
For $0<n<m$ its variation adds $\varepsilon DB_{n-1}$ to $C_{n-1}$ and subtracts $\varepsilon B_nD$ from $C_n$. Expanding both squares gives the unrestricted gradient

$$
2C_{n-1}B_{n-1}^\top-2B_n^\top C_n.
$$

The second derivative along this line is $`2(\|DB_{n-1}\|_{\rm HS}^2+\|B_nD\|_{\rm HS}^2)`$. At a free endpoint use only the incident term. At a fixed endpoint there is no test.
A varying lift contributes $L_{j+1}\delta B_j-\delta B_j L_j$ to $\delta C_j$. For each internal variable specify its equation
or the restriction on its variation.

**What the formal equation tests.** For `D0-ARCHIVE-FIELD-EQ-001` the [single-step derivative](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDomains.lean#L39-L59) pairs $G=-2B_n^\top C_n$ with $D$. For $N$ coarse vertices set $H=I-\mathbf1\mathbf1^\top/N$ and $S=(G+G^\top)/2$.
The [two sourced equations](../03_FORMALIZATION/D0/Geometry/ArchiveFieldEquation.lean#L25-L47) ask respectively for $G=T$ and for equality of the pairings with every symmetric $D$ with zero row sums.
On this full space [the projection criterion](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDomains.lean#L88-L107) gives stationarity exactly when $HSH=0$.
A symmetric conserved $T$ solves the variational equation exactly when $T=HSH$. The example in [§07.31](#0731-which-stress-is-visible-to-a-variation) explains how $T\ne G$ is possible. Applying the argument to an interior level requires projecting the **sum** of the two gradient terms.

### What would make the source physical?

Suppose a [curvature contrast](#what-a-neighbour-count-can-test) depends only on the [closure density](#closure-frequency-as-a-candidate-matter-observable), so that $K=f(\varrho)$. Does additivity on separated systems give $K=a\varrho$? Pool two volumes $V_1,V_2>0$ with unchanged lists and periods and no new cycles. The pooled rate per volume is
$(V_1\varrho_1+V_2\varrho_2)/(V_1+V_2)$. Even two identical copies retain the original density.

At **fixed** volume, superposing disjoint cycle lists adds their rates if the periods stay fixed and no cross terms enter. Additivity of the contrast under this operation is a separate assumption.
If it gives $f(x+y)=f(x)+f(y)$ for all nonnegative real densities in fixed units, then $f(0)=0$ and $q f(p/q)=p f(1)$ for integers $p\ge0$, $q>0$.
Continuity extends the identity from rational arguments to all nonnegative reals. For a restricted set of realizable densities one must justify the extension. Even the full argument leaves the
factor $a$ and the identification of the observables.

The seam is a matrix on a specified refinement. The density
in [§07.12](#0712-from-cycle-frequency-to-a-possible-matter-observable) counts weighted cycles per volume. An equality
between a matrix variation and a physical stress cannot follow by replacing both with a scalar called curvature.

To test such an equality, construct the source independently of the seam gradient on
the same preparation. Compute its work against each admissible local perturbation.
Compare that work with the full derivative, including the other seam if the level is
internal. Check separately how the common clock and volume enter both expressions.

A source obtained by projecting $G$ will pass the pairing test by construction. It is a good check of the
projection code. It supplies no evidence that the projected tensor is the one carried by the matter state.

The scalar Poisson problem in [§07.32](#0732-the-missing-mode-in-the-poisson-equation) illustrates what information
a restricted test family leaves undetermined. A physical reduction to that problem would have to specify the scalar variable, source, boundary and linearization of the complete action.

### What the proposed clock identity assumes

Suppose a period $\tau$ in the rest frame measures one complete cycle, as in [§07.12](#0712-from-cycle-frequency-to-a-possible-matter-observable). Its ordinary rest frequency is $1/\tau$,
its angular frequency $\omega_0=2\pi/\tau$ in radians per unit time. Use $c=\hbar=1$. Take a unit
tick in a chosen frame. Suppose the external displacement $\Delta x$ and an internal displacement $\Delta s$ satisfy the quadratic budget

```math
\|\Delta x\|^2+\|\Delta s\|^2=1.
```

With $`v=\|\Delta x\|`$ and internal time increment $`\Delta\tau=\|\Delta s\|`$ this gives

$$
\Delta\tau=\sqrt{1-v^2},\qquad
\gamma=\frac{1}{\sqrt{1-v^2}}\quad(0\le v<1).
$$

At $v=1$ the increment vanishes and this formula gives no finite $\gamma$. For a series of unit ticks add the
increments $\sqrt{1-v_j^2}$. For instance, two velocities $3/5$ and $-3/5$ on a line give $8/5$ in total,
while two ticks at their mean velocity give $2$. More generally the vectors $`(\mathbf v_j,\sqrt{1-\|\mathbf v_j\|^2})`$ have unit length. Their mean has length strictly below one if two velocities differ. Its last component is therefore smaller than the value computed at the mean velocity.

The formula uses orthogonality, the quadratic budget and the reading of the internal
displacement as time. Keeping the same two labels while imposing an additive budget
$`\|\Delta x\|+\|\Delta s\|=1`$ instead gives $1-v$. For instance at $v=3/5$ the two answers are $4/5$ and $2/5$. Distinguishing the two clocks requires more than the existence of separate labels.

With $`\|\mathbf v\|=v`$, the assignments

$$
E=\gamma\omega_0,\qquad \mathbf p=\gamma\omega_0\mathbf v
$$

give the identity

```math
E^2-\|\mathbf p\|^2
=\gamma^2(1-v^2)\omega_0^2=\omega_0^2.
```

A relation among numbers in one frame does not specify how two readers transform their observations. A proof of covariance would
also require a transformation law for the clock, periods, counting of cycles and volume element appearing in the density.

For refinement one must specify how a coarse tick is represented by fine ticks. Even when total external displacement and duration agree, the opposite
motions above give less internal time than the stationary pair. Applying the same rule independently at each resolution does not prove compatibility.

For the field equation the required quantity is the variation of the full price with respect to each physical degree of freedom. A dispersion identity in one frame leaves that task open.

## 07.31 Which stress is visible to a variation?

Let the perturbation $D$ be symmetric with $D\mathbf1=0$. The skew part of any matrix $G$ has zero pairing
with $D$. Indeed transposition preserves the Frobenius pairing and changes the sign of a skew matrix. Hence

$$
\langle G,D\rangle=\langle S,D\rangle,\qquad S=(G+G^\top)/2.
$$

Two Lean records describe these same tests (`D0-ARCHIVE-VARIATION-DUAL-001`). One stores a [proposition](../03_FORMALIZATION/D0/Geometry/ArchiveVariation.lean#L54-L58) `local_support` without a proof.
The other proves [`PhaseLocalSupport`](../03_FORMALIZATION/D0/Geometry/ArchiveVariationSpace.lean#L14-L21), defined as `True`. The [conversions](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDomains.lean#L22-L37) keep the same matrix.
Neither requires edge support. Both [discard the skew part](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDual.lean#L16-L52).

**Conservation.** The [row-sum law](../03_FORMALIZATION/D0/Geometry/ArchiveBianchiIdentity.lean#L55-L89) forces a source equal to the seam gradient to have zero row sums (`D0-ARCHIVE-BIANCHI-001`). The [canonical representative](../03_FORMALIZATION/D0/Geometry/ArchiveStressRepresentative.lean#L12-L62) is $S$. The counterexample there allows arbitrary input. Even imposing $G\mathbf1=0$ does not ensure $S\mathbf1=0$. For example,

```math
G=\begin{pmatrix}1&-1\\0&0\end{pmatrix}
\quad\Longrightarrow\quad
S\mathbf1=(1/2,-1/2)^\top.
```

Here $G$ and $S$ give the same work as the centred projection $`\frac12\left(\begin{smallmatrix}1&-1\\-1&1\end{smallmatrix}\right)`$, distinct from both. In general, for $N\ge1$ vertices put

$$
H=I-\frac1N\mathbf1\mathbf1^\top,\qquad T=HSH.
$$

Then $T=T^\top$ and $T\mathbf1=0$. Since $HDH=D$, cyclicity of the trace gives

$$
\langle T,D\rangle=\langle S,HDH\rangle=\langle G,D\rangle.
$$

When $G\mathbf1=0$, the scalar $\mathbf1^\top S\mathbf1$ is zero. Writing $v=S\mathbf1$, the same formula reduces to

$$
T=S-\frac1N(v\mathbf1^\top+\mathbf1v^\top).
$$

The [implemented formula](../03_FORMALIZATION/D0/Frozen/ConservedStressProjection.lean#L9-L15) uses this shorter expression. Its [conservation proof](../03_FORMALIZATION/D0/Frozen/ConservedStressProjection.lean#L126-L147) uses $G\mathbf1=0$. For arbitrary $G$, double centring retains an additional $\mathbf1\mathbf1^\top(\mathbf1^\top S\mathbf1)/N^2$. Uniqueness on the full space follows by
[testing two representatives against their difference](../03_FORMALIZATION/D0/Geometry/ArchiveVariationDomains.lean#L61-L98). Its squared norm must vanish. See `D0-ARCHIVE-STRESS-REP-001` and `D0-ARCHIVE-STRESS-CONSERVATION-001`.

**Locality.** For $i\ne j$ put $E_{ij}=(e_i-e_j)(e_i-e_j)^\top$. The tests for all $i<j$ form a basis since $D=\sum_{i<j}(-D_{ij})E_{ij}$ by symmetry and the row sums. Varying one unscaled edge conductance gives just $E_{ij}$
and measures $T_{ii}+T_{jj}-2T_{ij}$ for symmetric $T$. A constant matrix is invisible. A shift by $cI$ contributes $2c$ on this test. The [trace restriction](../03_FORMALIZATION/D0/Gravity/VariationalCarrierAudit.lean#L67-L89) needed to remove such shifts is extra (`D0-GRAVITY-VARIATIONAL-CARRIER-AUDIT-001`).

On a four-cycle the conserved difference
$E_{02}-E_{13}$ pairs to zero on all four edges, yet to $4$ on $E_{02}$. Indeed $\langle E_{ij},E_{kl}\rangle$ is the squared dot product of the two endpoint differences. The
[numerical check](../04_CERTIFICATES/vp_archive_variational_field_equation.py) also tests the full basis.

**Which graph?** On the four-role product, edge weights [parametrize local tests](../03_FORMALIZATION/D0/Geometry/ArchiveLocalLaplacianVariation.lean#L375-L433) (`D0-ARCHIVE-LOCAL-LAPLACIAN-VARIATION-ISOMORPHISM-001`). With $N=n+2$ sites per axis the [scale](../03_FORMALIZATION/D0/Geometry/ArchivePhaseEdgeMetricScale.lean#L31-L39) multiplying $E_{ij}$ is $N^2$. For symmetric sources [agreement on those tests amounts to agreement on scaled edge readings](../02_REGISTRY/research/certificates/a4d_native_edge_source.lean#L113-L137). The [scalar identities](../03_FORMALIZATION/D0/Geometry/ArchiveStressEdgeReadout.lean#L27-L43) in `D0-ARCHIVE-STRESS-EDGE-READOUT-001` cover diagonal and constant sources.

Return to **one unscaled cycle** with $N\ge3$. The [matter prescription](../03_FORMALIZATION/D0/Matter/ArchiveStressCoupling.lean#L8-L45) uses $T=\alpha L$ with the anomaly sum as $\alpha$. This is symmetric and conserved for any $\alpha$ and vanishes when the anomaly cancels (`D0-MATTER-STRESS-COUPLING-001`). In the canonical seam, only row zero of $G$ survives, with $4$ on the diagonal and $-2$ at both neighbours. Thus on edges $01,12$ the readings of $G$ are $(6,0)$ and those of $T$ are $(6\alpha,6\alpha)$. The [squared discrepancy](../02_REGISTRY/research/A4D_NATIVE_EDGE_SOURCE_QUOTIENT.md#L168-L214) is $18+72(\alpha-1/2)^2$. This rules out this source even for two local tests. The bound refers to this normalization and source class.

A separate [compensator identity](../03_FORMALIZATION/D0/Gravity/A2CompensatorNoether.lean#L216-L243) uses the unsigned endpoint sum $B_+$. It gives $R_{\rm diag}+B_+R_{\rm edge}=0$ (`D0-A2-COMPENSATOR-NOETHER-RESEARCH-001`). To conclude $B_+R_{\rm edge}=0$ one still needs the diagonal equation, as in the [normal-equation hypothesis](../03_FORMALIZATION/D0/Gravity/A2CompensatorNoether.lean#L373-L410). See [§07.41](#the-edge-derivative-and-the-conserved-matrix) for the uncorrected response.

### 07.31a What does the first variation leave free?

Let $H$ now denote a real symmetric perturbation. The [family](../03_FORMALIZATION/D0/Geometry/A4DConstitutiveKernelClassification.lean#L31-L45) $W_\alpha(t)=I+tH+\alpha t^2H^2$ has $W_\alpha(0)=I$ and $W_\alpha'(0)=H$. On each eigenspace set $x=t\lambda$. For $\alpha>1/4$,

$$
1+x+\alpha x^2=\alpha(x+1/(2\alpha))^2+1-1/(4\alpha)>0.
$$

At $\alpha=1/4$ the factor can vanish at $x=-2$. The [positive quadratic form](../03_FORMALIZATION/D0/Geometry/A4DConstitutiveKernelClassification.lean#L94-L189) uses the counting inner product. It does not select $\alpha$. Since $H^2=H^\top H$, the derivative $W_\alpha''(0)=2\alpha H^2$ separates the choices whenever $H\ne0$ (`D0-CONSTITUTIVE-KERNEL-FAMILY-001`).

**Transport.** Even [preserving a given form](../03_FORMALIZATION/D0/Geometry/A4DConstitutiveHolonomyStabilizer.lean#L28-L61) leaves room for different transports. For instance the identity and a quarter turn both preserve the Euclidean form (`D0-CONSTITUTIVE-HOLONOMY-COMPATIBILITY-001`). For a moving frame write $Q(t)=I+tG+t^2K/2$, where $G$ is now a generator. Multiplying out gives $Q(t)^{-1}=I-tG+t^2(2G^2-K)/2+O(t^3)$ near zero. Hence

$$
\left.\frac{d^2}{dt^2}\left(Q(t)^{-\top}Q(t)^{-1}\right)\right|_{t=0}
=2(G^\top)^2+2G^\top G+2G^2-K^\top-K.
$$

The [rational coefficient calculation](../03_FORMALIZATION/D0/Geometry/A4DSecondOrderCartanCongruence.lean#L78-L113) also treats $Q^{-\top}B_0Q^{-1}$, with the middle weight $B_0$ retained in every product (`D0-A4D-SECOND-ORDER-ENERGY-COVARIANCE-001`). Choosing $K=G^2$ uses exponential evolution through this order. If the generator on the moved background is $`G+t\,Dg`$, the mixed $st$ term in the composition instead requires $K=G^2+Dg$. The [formal implication](../03_FORMALIZATION/D0/Geometry/A4DActionGroupoidSecondJet.lean#L53-L99) assumes exact equality of the displayed polynomials for all rational $s,t$. It supplies no $Dg$.

For example, $T_{xy}\mapsto P_xT_{xy}P_y^{-1}$ preserves [identity, composition and reversal](../03_FORMALIZATION/D0/Geometry/A4DHorizontalDressingSecondJetFreedom.lean#L23-L84) by cancellation at the shared endpoint. Take $P_x=P_y=\operatorname{diag}(1+a t^2,1)$, $a\ge0$. Conjugating the identity does nothing. For the [swap](../03_FORMALIZATION/D0/Geometry/A4DHorizontalDressingSecondJetFreedom.lean#L222-L270) the upper right entry becomes $1+a t^2$. Its centred second difference at zero with step $1/2$ is $a/2$ before division by the squared step. The constant and linear terms agree for $a=1,2$ (`D0-A4D-HORIZONTAL-DRESSING-SECOND-JET-001`).

**A test on a cycle.** On $N\ge3$ sites set $`(U\psi)_j=\psi_{j+1}`$, $D=N(U-U^{-1})/2$, $G=M_\xi D$ with $M_\xi$ pointwise multiplication, and $h=N(U-I)\xi$. The [commutator](../03_FORMALIZATION/D0/Geometry/A4DScalarBackgroundWordMixing.lean#L92-L118) $GU-UG=-M_h(U^2-I)/2$ already mixes two shifts with an on-site term (`D0-A4D-SCALAR-BACKGROUND-WORD-MIXING-001`). A related [four-role flux](../03_FORMALIZATION/D0/Geometry/A4DStaggeredFirstJetPathExpansion.lean#L23-L54) contains the average of $U_s$ and $U_sU_r^{-1}$ (`D0-A4D-STAGGERED-FIRST-JET-PATH-EXPANSION-001`). Concatenating paths alone would not determine the two weights.

Take $\xi=e_0$. Then $G^2=0$ and $h_1=0$. At site $+1$ the exponential formula gives $`2(G^\top G)_{11}=N^2/2`$. The [proposed cell expression](../03_FORMALIZATION/D0/Geometry/A4DScalarDeltaSecondJet.lean#L640-L668) $`(M_bU+U^{-1}M_b)/2+2cM_{h^2}`$ has zero there for every $b,c$ (`D0-A4D-DELTA-CARTAN-EXPONENTIAL-NOGO-001`). Also, delta generators at neighbouring sites [do not commute](../03_FORMALIZATION/D0/Geometry/A4DAffineMatterLiftObstruction.lean#L56-L92), blocking a background-independent additive representation of both.

For the [rule using the value of $`\xi`$ at the output site](../03_FORMALIZATION/D0/Geometry/A4DScalarAdvectiveGroupoidObstruction.lean#L126-L177) the prescribed background derivative gives $K=M_{\xi^2}D^2$ (`D0-A4D-SCALAR-ADVECTIVE-GROUPOID-001`). For $\xi=e_0$ only row zero of $K$ can contribute. At $(+1,-1)$ the Hessian formula leaves $2G_{0,1}G_{0,-1}=-N^2/2$. For $N\ge5$ [no single elementary cell contains both sites](../03_FORMALIZATION/D0/Geometry/A4DScalarAdvectiveGroupoidObstruction.lean#L222-L270). This excludes direct support on those cells for that Hessian (`D0-A4D-OUTPUT-SITE-LOCAL-CELL-NOGO-001`). Larger patches and elimination of auxiliary fields require separate tests.

A physical application must derive the variations or show their cancellation in the complete equations. In particular, when a differential moves, [its product-rule terms](../03_FORMALIZATION/D0/Geometry/A4DMovingDifferentialSecondJet.lean#L43-L53) enter too. A [vanishing parent variation](../03_FORMALIZATION/D0/Geometry/A4DPathWordParentWard.lean#L331-L336) can leave two independent Euler contributions with zero sum (`D0-MOVING-D-PARENT-WARD-001`).

## 07.32 The missing mode in the Poisson equation

Use the [unscaled simple cycle](../04_CERTIFICATES/vp_archive_seam_curvature_action.py#L33-L41) with $N=n+2$ vertices and unit conductances. At $N=2$ this means a single undirected edge. The equation for a real potential $\phi$ and a prescribed scalar source $\rho$ is

$$
L\phi=\rho.
$$

The constant vector is in the kernel. Conversely, $\phi^\top L\phi$ is the sum of
squared edge differences, so any null vector is constant by connectivity. Since
$L$ is symmetric, its image is exactly the zero-sum space. Thus a solution exists precisely when $\sum_i\rho_i=0$, and any two solutions differ by a constant.

The Lean statements [`poisson_requires_neutral_source`](../03_FORMALIZATION/D0/Geometry/ArchivePoissonEquation.lean#L12-L35) and [`poisson_solution_unique_mod_constant`](../03_FORMALIZATION/D0/Geometry/ArchivePoissonEquation.lean#L108-L145) give necessity and uniqueness
modulo constants (`D0-ARCHIVE-WEAK-FIELD-001`). The latter takes neutrality and two solutions for the **same** source as inputs. Existence above follows from $\operatorname{im}L=(\ker L^\top)^\perp$.

**Stationarity.** Differentiating $\frac12\phi^\top L\phi-\rho^\top\phi$ on the fixed-mean hyperplane gives the [scalar test](../03_FORMALIZATION/D0/Interface/ScalarPoissonReduction.lean#L7-L58)

$$
\langle L\phi-\rho,\eta\rangle=0
\quad\text{for every }\eta\text{ with }\mathbf1^\top\eta=0.
$$

Testing with $e_i-e_j$ makes the residual constant. Summing it gives $-\sum_i\rho_i$. Thus stationarity alone solves the equation with $\rho$ replaced by $\rho-\mathbf1(\sum_i\rho_i)/N$. For the original equation
[`scalar_stationarity_implies_archive_poisson`](../03_FORMALIZATION/D0/Interface/ScalarPoissonReduction.lean#L82-L114) requires the additional
hypothesis `NeutralSource ρ` (`D0-ARCHIVE-SCALAR-REDUCTION-001`).

To see the need for this hypothesis take $\rho=e_0$. Solving for the centred source $e_0-\mathbf1/N$
leaves residual $-\mathbf1/N$ in the original equation. This residual passes every zero-sum test.

**A test with two point sources.** For $\rho=e_0-e_j$, $1\le j<N$, fix $\sum_i\phi_i=0$. At $N\ge3$ the two paths from $0$ to $j$ have lengths $j$ and $N-j$. The interior equation makes the potential drop constant per edge along each path. If the total drop is $d$, the equation at zero gives $d/j+d/(N-j)=1$. Hence

$$
\phi^\top L\phi=\phi_0-\phi_j=\frac{j(N-j)}{N}.
$$

At $N=2$ the single edge instead gives $d=1$. Counting two parallel edges would give $1/2$. This distinction also affects the [first nonzero eigenvalue](#07332-minimal-plaquette-and-the-gauge-mass-gap).

The [Poisson check](../04_CERTIFICATES/vp_archive_weak_field_poisson.py#L38-L81) uses $j=\lfloor N/2\rfloor$ at [levels](../04_CERTIFICATES/vp_archive_weak_field_poisson.py#L206-L237) $n=2,3,5,8,13,21$. The added matrix $\mathbf1\mathbf1^\top/N$ acts as the identity on constants and as zero on centred vectors. It fixes the gauge after the neutrality check.
The [unbalanced control](../04_CERTIFICATES/vp_archive_weak_field_poisson.py#L111-L131) measures the residual against the original source. A physical reduction would still have to produce the point pair and the scalar action.

## 07.33 What can be combined?

To apply a result, start with the space of perturbations and check its inputs. In the last two rows use the
[weighted operator](../03_FORMALIZATION/D0/Geometry/ConformalLaplacianTrace.lean#L14-L19) $\Delta=W L W$ with $W_{ii}=1/\sqrt{\rho_i}$ and zero off-diagonal entries. Here $\rho_i$ are **positive weights**.
They cannot be a neutral Poisson source on a nonempty graph.

| Input | Consequence | Lean or book reference |
|---|---|---|
| One varying coarse operator at fixed lift and finer operator | Exact quadratic expansion | [`D0.seam_action_variation_quadratic_expansion`](../03_FORMALIZATION/D0/Geometry/ArchiveVariation.lean#L74-L86), [§07.30](#0730-variation-of-one-seam-and-of-the-total-action) |
| All symmetric tests with zero row sums | Unique symmetric conserved representative with the same work | [§07.31](#0731-which-stress-is-visible-to-a-variation) |
| Neutral source and scalar stationarity | Cycle Poisson equation | [§07.32](#0732-the-missing-mode-in-the-poisson-equation) |
| Real square matrix $M$ | $\operatorname{Tr}(M^\top M)\ge0$ | [`D0.Bridge.vector_operator_origin_closed_proof`](../03_FORMALIZATION/D0/Bridge/OperatorOriginIndex.lean#L13-L17) and [its statement](../03_FORMALIZATION/D0/Matter/VectorOperatorOrigin.lean#L58-L66) |
| Real square matrix $B$ | Symmetry of the core $BB^\top$ | [`D0.Bridge.edge_stiffness_origin_closed_proof`](../03_FORMALIZATION/D0/Bridge/OperatorOriginIndex.lean#L19-L23) and [the symmetry statement](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/03_FORMALIZATION/D0/Geometry/EdgeStiffnessOrigin.lean#L86-L93). For the energy see [§08.32](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0832-choosing-a-laplacian). |
| Weak-field quotient with a TT representative | Symmetry, zero trace and the supplied transversality property | [`FiniteSpin2.lean`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L64-L82), [§07.35](#0735-the-transverse-traceless-sector) |
| Symmetric $L$ and positive weights | Diagonal terms and twice the unordered off-diagonal sum in $\operatorname{Tr}(\Delta^2)$ | [`heat_trace_sq_exact_decomposition`](../03_FORMALIZATION/D0/Geometry/HeatTraceA2Decomposition.lean#L15-L30), [§07.6](#076-geometric-heat-trace-and-einstein-interface) |
| Nonempty finite space, entry bound on $L$ and positive density floor | Absolute bound on $\operatorname{Tr}(\Delta^k)$ for integer $k\ge0$ | [`higher_curvature_suppression_by_floor`](../03_FORMALIZATION/D0/Geometry/HigherCurvatureSuppression.lean#L63-L77) |

An application needs a map between the rows. In particular the scalar potential, an edge conductance and a metric perturbation have different domains. Showing that they arise as restrictions of one action requires a
comparison of their variations under the same change of physical inputs.

The numerical coefficient of a heat expansion also depends on the heat variable and scale. For example, replacing $L$ by $aL$ at fixed weights, $a>0$, replaces
$\Theta(u)$ by $\Theta(au)$. The coefficient of $u^k$ is then multiplied by $a^k$. A ratio measured on the spectrum in one
normalization has to be converted before comparison with another spectrum.

[`DimensionlessCoreTraces` and `ExternalSICalibration`](../03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean#L6-L36) store separate inputs. The calibrated action is $c_0 a_0+c_2 a_2$.
One may form $a_0/a_2$ for $a_2\ne0$ and $c_0/c_2$ for $c_2\ne0$.
The function `derive_physical_observables` copies $H_0$, $G_N$ and $\Lambda$ from the calibration record. Neither ratio fixes those fields. [Book 08 §08.39](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0839-si-calibration) holds both coefficients and the core fixed while varying the three outputs.

Two historical proposals below illustrate why compatibility across levels matters. Neither a classification of all possible spatial topologies nor an independent resolution of a gauge theory
mass gap is needed to use the [curved family in §07.0](#070-from-verification-to-the-field-equations).

### 07.33.1 Does an inverse system have a spherical limit?

**Question.** The proposed D0-3-manifold consists of finite triangulated stages
$T_k$ with continuous bonding maps $p_k:T_{k+1}\to T_k$. Here $T_k$ means the geometric realization with its topology. Its inverse limit consists of sequences with $p_k(x_{k+1})=x_k$, with the subspace topology from the product. A proposed test of simple connectivity
asks for certificates contracting every edge loop at sufficiently fine stages, compatible with the projections. What follows about the limit?

**Which limit?** The [archive projection](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L65-L82) reduces an index modulo the number of modes (`D0-ARCHIVE-TOWER-001`). With surjective maps and nonempty stages, [choosing preimages](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L141-L168) produces a coherent sequence. If the stages are finite discrete sets, two distinct sequences are separated by a coordinate cylinder that is both open and closed. A nontrivial connected sphere cannot result in that topology. The [internal bound](../04_CERTIFICATES/vp_smooth_manifold_internal_limit.py) on a geometric series does not identify a smooth limit either. See [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#what-survives-repeated-refinement) for the record being retained.

For geometric realizations, distinguish a three-dimensional complex from a
closed three-manifold. A complex can have singular links. A triangulated three-ball is simply connected but has a boundary. For a *closed, connected, simply
connected three-manifold*, the [Poincaré theorem](https://www.claymath.org/millennium/poincare-conjecture/)
gives a space homeomorphic to $S^3$. Here [closed](https://www.claymath.org/wp-content/uploads/2022/06/poincare.pdf#page=1) means compact without boundary. An application at each finite stage
requires the manifold and closedness hypotheses.

Even when every stage is the same triangulated $S^3$, the bonding maps matter. Consider two towers with that common stage.

- **Identity maps.** A coherent sequence is constant, with its value
  freely chosen on $S^3$. The inverse limit is a copy of $S^3$.
- **Constant maps to a fixed vertex.** Every coordinate of a coherent
  sequence must be that vertex. The inverse limit is a point.

Both choices of maps are simplicial and have finite descriptions. The second example is excluded if the contract requires surjections. Its purpose is to identify the role of bonding
hypotheses. It does not dismiss a stronger contract containing them.

**What if the maps are onto?** Consider continuous bonding maps. Write a point on $S^3$ as $(z,y)\in\mathbb C\times\mathbb R^2$ with $`|z|^2+\|y\|^2=1`$. Keep $y$ fixed and send $z$ to $z^2/|z|$ for $z\ne0$ and $0$ to $0$.
The modulus stays fixed, giving continuity at $z=0$. At positive modulus this map doubles the angle.
Every such target has two preimages with positive local orientation, so the map is onto and has degree two.
The induced map on top homology multiplies by two. Iterated compositions have degree $2^j$ after $j$ steps. No stage has a noncontractible loop.

The inverse limit in this example fails even local connectedness away from $z=0$. Restrict $y$ to an open disk inside the unit disk and the initial angle to a short open arc.
Each successive angle has two continuous inverse branches over each previous choice. Thus this open set of sequences is a product of the disk, the arc and an infinite binary sequence space. Fixing any finite list of choices gives an open cylinder. Every connected subset has a single binary sequence, but no such fibre contains a neighbourhood.
Both towers have simply connected stages. This comparison tests stagewise loop data and surjectivity only.
It does not assert compatible choices of all the proposed contractions or a simplicial self-map on one fixed triangulation.

To use a proposed $\kappa$-stability criterion, specify what the tests preserve, which bonding maps are allowed and the comparison between stages. Prove the asserted
pro-homotopy equivalence or homeomorphism in the specified category. A sufficient special case for a homeomorphism is a tower of spheres whose bonding maps are
all homeomorphisms. The first coordinate then determines a unique coherent lift, continuous in each coordinate.

The proposed conclusion for the wider class remains open. In [§07.52](#0752-which-limit-would-finish-the-argument) the distance bound is an input. For $C=1$ the [numerical control](../04_CERTIFICATES/vp_smooth_manifold_internal_limit.py#L103-L119) uses the larger ratio $3/25$ and checks $(3/25)^{40}/(1-3/25)<10^{-30}$ (`D0-SMOOTH-MANIFOLD-INTERNAL-LIMIT-001`). A geometric series supplies neither a metric on this tower nor a physical source equation.

### 07.33.2 Minimal plaquette and the gauge mass gap

**Proof target.** A finite set of positive cycle costs has a positive minimum when nonempty. The open step is a lower bound on a Hamiltonian spectrum, including a uniform comparison if the scene is refined. A positive cost for one plaquette is insufficient.

**What a plaquette measures.** The [six assignments of the nonzero roles](../03_FORMALIZATION/D0/Geometry/SpatialCrossRoleFluxCanonicity.lean#L144-L150) give the same Boolean flux $i\ne j$ on spatial axes (`D0-ARCHIVE-CROSS-ROLE-CURVATURE-ORIGIN-001`). This [forces the readout](../03_FORMALIZATION/D0/Geometry/SpatialCrossRoleFluxCanonicity.lean#L123-L137) within that class of relabellings (`D0-SPATIAL-CROSS-ROLE-FLUX-CANONICITY-001`). It leaves the transport and its energy to be specified.

The proposal uses a symmetry of outgoing labels invisible to the local tests. For a group-valued transport $q(\gamma)$, a loop with $q(\ell)\ne1$ can carry a detectable excitation if the chosen tests distinguish that holonomy. A change of basis conjugates the loop at its base. A gauge-invariant test must therefore agree on conjugate elements.

In the [link convention](../03_FORMALIZATION/D0/Geometry/ArchiveChainConnection.lean#L25-L37), $U_r(x)$ maps the fibre at $x+r$ to the fibre at $x$ ([`D0-FINITE-CHAIN-LINK-TRANSPORT-001`](../03_FORMALIZATION/D0/Geometry/ArchiveChainConnection.lean#L55-L76)). The two [path products](../03_FORMALIZATION/D0/Geometry/ArchiveChainCurvature.lean#L22-L39) $A=U_r(x)U_s(x+r)$ and $B=U_s(x)U_r(x+s)$ both start at $x+r+s$. The difference $F=A-B$ changes endpoints, while $P=AB^{-1}$ acts at $x$. This gives $F=(P-I)B$ by [composition](../03_FORMALIZATION/D0/Geometry/ArchiveChainCurvature.lean#L84-L113) (`D0-FINITE-CHAIN-CURVATURE-001`). For the constant [shear links](../03_FORMALIZATION/D0/Geometry/ArchiveChainCurvature.lean#L148-L158), $F=\operatorname{diag}(1,-1)$ and $`P=\left(\begin{smallmatrix}3&-1\\1&0\end{smallmatrix}\right)`$. A nonidentity $P$ can still [preserve a given bilinear form](../03_FORMALIZATION/D0/Geometry/A4DPathCovariantHodge.lean#L86-L123) (`D0-PATH-HODGE-STABILIZER-001`).

**What is lost in the linear part?** Write an affine map as $(U,a)$ acting by $z\mapsto Uz+a$. The [product](../03_FORMALIZATION/D0/Geometry/ArchiveAffineCartanConnection.lean#L65-L69) with $(V,b)$ on its right is $(UV,a+Ub)$. Thus if the two paths above have shifts $a,b$, the loop has shift $a-Pb=(a-b)+(I-P)b$. Using only the open difference $a-b$ would drop the [endpoint term](../03_FORMALIZATION/D0/Geometry/ArchiveAffineCartanConnection.lean#L603-L611) (`D0-AFFINE-CARTAN-PATH-CLOSURE-001`).

With the link fibre separate from the exterior algebra, [the square of the covariant differential](../03_FORMALIZATION/D0/Geometry/ArchiveCovariantCubicalDifferential.lean#L421-L459) contains the transport commutators (`D0-COEFFICIENT-COVARIANT-DIFFERENTIAL-001`). In particular $[d\iota+\iota d,d]=\iota d^2-d^2\iota$ by expansion. Dropping the right side needs a justification. The [centred generator on five sites](../03_FORMALIZATION/D0/Geometry/ArchiveCartanLinkNoGo.lean#L41-L62) gives $5/2$ at entry $(0,2)$, where a one-link tangent vanishes (`D0-CARTAN-LINK-SCOPED-NOGO-001`).

For the scalar [shift variation](../03_FORMALIZATION/D0/Geometry/A4DCrossedDerivationIntegrability.lean#L256-L270) at period at least three, preserving the cycle relation requires zero sums around each cycle. Preserving commuting shifts also requires [equal mixed increments](../03_FORMALIZATION/D0/Geometry/A4DCrossedDerivationIntegrability.lean#L331-L353). These are necessary tests for this first variation (`D0-A4D-CROSSED-DERIVATION-INTEGRABILITY-001`).

For period $L\ge4$ the [radius-one symbol test](../03_FORMALIZATION/D0/Geometry/A4DStaggeredHodgeSelector.lean#L652-L674) identifies exactly the flat curls within its rational ansatz (`D0-RADIUS-ONE-WARD-KERNEL-001`). The [path calculation](../03_FORMALIZATION/D0/Geometry/A4DCrossedPathAlgebraBoundary.lean#L19-L47) at these periods exhibits a commutator outside the one-letter sector and a first variation represented by a sum with maximum word length two. The two specified even quadratic factors agree at zero and have different second differences (`D0-A4D-CROSSED-PATH-ALGEBRA-BOUNDARY-001`). The tests leave the physical energy open.

**From cost to energy.** Take positive step weights $W_{\rm ext}=\varphi^{-1}$ and $W_{\rm int}=\varphi^{-2}$. For a nonempty cycle charged additively, with no subtraction, the cost is at
least the [smaller weight](../03_FORMALIZATION/D0/Gauge/MassGapCostQuantum.lean#L24-L45). In the [two commutator tests](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#finite-arithmetic-and-physical-identification), the value $2$ is a squared norm at fixed generators. [Lean](../03_FORMALIZATION/D0/Claims/NonabelianSeamGap.lean#L18-L41) compares the identity and a quarter-turn (`D0-NONABELIAN-SEAM-001`). In [one calculation](../04_CERTIFICATES/vp_nonabelian_seam_gap.py#L35-L50) the commutator is $\operatorname{diag}(-1,1)$. The reported `gap_proxy` is a fallback $0.1$ for a zero off-diagonal entry. It gives no bound on an eigenvalue. The [rescaling test](../04_CERTIFICATES/vp_gauge_mass_gap_plaquette.py#L26-L40) gives $1/50$ when one generator is divided by ten (`D0-GAUGE-MASS-GAP-PLAQUETTE-001`). Three questions remain.

1. Is every physical excitation detected by such a loop? Test-invisible modes require a specified quotient.
2. Does the comparison with vacuum retain a positive difference? Two distinct cycles of equal cost can have different holonomies.
3. How does the action difference compare with the excitation energy of the actual Hamiltonian?

For the third step define $\Delta S_{\min}$ as a lower bound on the excess action of all allowed excitations over the vacuum. Identifying it with the cost of one step requires a separate argument. The proposed inequality for $c>0$ is

```math
E_1-E_0\ \ge\ c\,\Delta S_{\min}>0.
```

In a finite spectrum $E_0$ is the ground energy and $E_1$ the lowest level strictly above the full ground space, when such a level exists. A bound uniform over a sequence of systems requires fixed units and a positive lower bound on $`c\,\Delta S_{\min}`$ independent of resolution.

The [commutator and leakage calculation in Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04cvftgauge-boundary-commutator-obstruction) and the [two resolvents in Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0527-cvft-operator-admissibility) concern loss, return and the location of specified poles. Absence of a selected pole does not bound every excitation energy. A comparison of the two operators is required.

**A size test.** Keep the step cost fixed and vary the size of a simple cycle. Then the smallest nonzero eigenvalue can decrease even while the local rule is unchanged.

On a simple cycle with $N\ge3$ let $L$ be the unit Laplacian. Acting with $wL$, $w=\varphi^{-2}$, on $e^{2\pi i k j/N}$ at site $j$ gives the multiplier $w(2-2\cos(2\pi k/N))$. The lowest nonconstant modes have $k=\pm1$ modulo $N$. Thus

$$
\lambda_1(N)=4w\sin^2(\pi/N)>0,\qquad
\lambda_1(N)\longrightarrow0.
$$

At $N=2$ a single edge gives $2w$ instead of $4w$. Even for large $N$, changing the operator to $N^2 w L$ changes the limit of the gap to $4\pi^2 w$. A comparison must specify which length and energy scales stay fixed.

This tests the inference from a local cost to a uniform bound. Deriving the additional constraints for a gauge Hamiltonian remains open here. The [continuum Yang–Mills problem](https://www.claymath.org/millennium/yang-mills-the-maths-gap/) requires a nontrivial quantum theory on $\mathbb R^4$ for each compact simple gauge group. The [spectral condition](https://www.claymath.org/wp-content/uploads/2022/06/yangmills.pdf#page=6) excludes spectrum in some interval $(0,\Delta)$ above the vacuum after setting $E_0=0$. It does not require an eigenvalue at the upper endpoint.

## 07.34 What Book 08 can use

The [finite traces](#076-geometric-heat-trace-and-einstein-interface) constrain candidate cosmological operators. To compare with a survey, [Book 08 §08.3](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#083-finite-response-and-survey-comparison) needs a background, a physical redshift law, an observation window, uncertainties and a specified likelihood. For example, a table of ratios $H(z)/H_0$ is unchanged when all rates are multiplied by the same positive constant. Recovering $H_0$ in physical units needs a [calibration](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#088-calibration).

## 07.35 The transverse-traceless sector

A transverse-traceless (TT) mode is a symmetric perturbation satisfying a transversality condition and zero trace. Which trace and which direction does the test use?

The [abstract mode of §07.5](#a-finite-tt-mode) uses a rational symmetric matrix, ordinary trace and a supplied transversality predicate. [`FiniteWeakFieldQuotient`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L64-L74) stores representatives and three propositions together with proofs. Check their meaning on the chosen fields before applying the following results.

- [`finite_weak_field_quotient_yields_tt_representative`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L77-L82) reads the three properties of the supplied TT representative.
- [`finite_gauge_trace_quotient_closed`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L85-L91) returns the reconstruction and two annihilation statements.
- [`finite_conserved_stress_spin2_coupling_closed`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L94-L102) combines both annihilations with the TT properties.
- [`finite_trace_mode_removed_from_spin2_carrier`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L105-L108) gives its zero ordinary trace.

**Two independent restrictions.** For the [signed convention of §07.38](#0738-the-explicit-four-role-projector) take $T=\operatorname{diag}(0,0,1,1)$. It satisfies $T\eta k=T\eta u=0$, yet $\operatorname{Tr}(T\eta)=-2$. Conversely $kk^\top$ is transverse with zero signed trace because $k^\top\eta k=0$, yet $kk^\top\eta u=k$. Its ordinary trace is two. Neither the time condition nor the trace condition can be dropped from this concrete definition. A scalar Poisson response supplies no physical map to this space.

## 07.36 What fixes the tick ratio?

[`FiniteCausalTickSection`](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L43-L71) equates both the line tick and the time tick to the same positive rational section tick. Their ratio is one (`finite_causal_tick_section_cone_speed_eq_one`), also after a [common positive rescaling](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L77-L94). Rescaling only the line tick by two would change the ratio to two and violate one of the inputs.

[`FiniteLorentzTickGaugeClosure`](../03_FORMALIZATION/D0/Bridge/TickGaugeLorentz.lean#L14-L52) combines this equality with `roleSignature = (1,3)`. The [sign assignment](../03_FORMALIZATION/D0/Algebra/RoleSignature.lean#L10-L26) gives $+1$ to A and $-1$ to B, C and D. Counting the signs [excludes the pairs](../03_FORMALIZATION/D0/Algebra/LorentzNoGo.lean#L5-L20) $(4,0)$ and $(2,2)$ under this assignment. To turn a tick ratio into a signal speed, an evolution must carry a disturbance a specified distance per tick and constrain faster propagation.

## 07.37 What the dynamics theorem takes as input

[`FiniteSpin2Dynamics`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean#L7-L24) includes a function from TT modes to TT modes. It requires propositions and proofs for the propagation equation, unique coupling, the two-polarization interpretation and exclusion of scalar and vector ghosts. [`finite_spin2_dynamics_closed`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean#L49-L54) collects those four proofs. The types alone allow all four propositions to be `True`. A physical application must state them for the actual evolution and discharge them.

An identity map and a zero map both preserve a linear TT subspace. They have quite different predictions for a second observation. The image condition cannot select a propagation equation.

## 07.38 The explicit four-role projector

In [`FiniteSpin2WaveOperator`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L12-L33) the coordinates are ordered as time, $x,y,z$. Use

$$
\eta=\operatorname{diag}(1,-1,-1,-1),\qquad k=(1,1,0,0)^\top,\qquad u=(1,0,0,0)^\top.
$$

For a symmetric $h$, the [three conditions](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L62-L84) are $\operatorname{Tr}(h\eta)=0$, $h\eta k=0$ and $h\eta u=0$. The last condition kills column zero. The middle one equates columns zero and one. Symmetry removes the corresponding rows. The remaining $y,z$ block must have ordinary trace zero, so it is a linear combination of

```math
e_+=\begin{pmatrix}1&0\\0&-1\end{pmatrix},\qquad
e_\times=\begin{pmatrix}0&1\\1&0\end{pmatrix}.
```

For $\langle A,B\rangle=\operatorname{Tr}(A\eta B\eta)$ these matrices are [orthogonal with squared norm two](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L116-L146). This pairing is positive on their span but indefinite on all symmetric matrices. The symmetric matrix with just two unit entries at $(0,1),(1,0)$ has self-pairing $-2$. Given any map $L$ on symmetric matrices, define

$$
\Pi h=\tfrac12\langle e_+,h\rangle e_+
       +\tfrac12\langle e_\times,h\rangle e_\times,\qquad
W_L(h)=\Pi L(\Pi h).
$$

The coefficients are $(h_{22}-h_{33})/2$ and $h_{23}$. Thus [`PiTT4`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L160-L198) is idempotent with precisely the TT image described above. The coefficients vanish on [the trace direction and the gauge directions](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L201-L230) $\eta$ and $k\xi^\top+\xi k^\top$.

On every such input $W_L$ returns $\Pi L(0)$. The [Lean lemmas for `WTT4`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L239-L263) assume $L(0)=0$. The exact condition for vanishing is $\Pi L(0)=0$. A constant map with value $\eta$ satisfies this condition and one with value $e_+$ fails it.

By [self-adjointness of the projector](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L265-L282), $\langle h,W_L(h)\rangle=\langle\Pi h,L(\Pi h)\rangle$. Nonnegativity therefore requires a separate sign condition on the TT sector. Taking $L=-I$ gives $-2$ on $e_+$ while preserving that sector. The [coupling identity](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L299-L315) for stress uses an input already of the form $a e_++b e_\times$.

The [exact test](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py#L123-L163) checks the projector on all ten basis elements of symmetric four-by-four matrices. Its positive energy example uses $L=I$, so $W_I=\Pi$. For [Book 09 §09.02](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0902-a-traceless-stretch), applying the coefficients above to the spatial diagonal $(2,-1,-1)$ gives zero, while $(-1,2,-1)$ gives $3e_+/2$. The [two orientations](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py#L175-L189) test sensitivity to direction. Neither evolves a signal.

## 07.39 Counting polarizations

The [statement for `D0-SPIN2-001`](../03_FORMALIZATION/D0/Claims/Spin2TT.lean#L28-L54) tests the displayed matrices, distinguishes them up to sign and checks $10-8=2$. Linear independence follows from the two independent entries $h_{22}$ and $h_{23}$ in the TT block. Thus the projector has rank two and kernel dimension eight. Equivalently, fixing column zero gives four constraints, column one adds three after symmetry, and the transverse trace adds one.

[`FiniteSpin2DOF`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2DOF.lean#L7-L23) evaluates the supplied massless count $d(d-3)/2$ at $d=4$. The four gauge generators and one trace generator span just five dimensions here. Indeed in $k\xi^\top+\xi k^\top+c\eta=0$, entry $(2,2)$ gives $c=0$, entry $(0,0)$ gives $\xi_0=0$, and row zero then gives $\xi=0$. Interpreting the full reduction dynamically requires the equations and independence of the physical constraints.

<a name="0740-entropic-archive-to-macro-einstein-interface"></a>
## 07.40 Capacity, flux and a macroscopic interpretation

[`EntropicArchiveInterface`](../03_FORMALIZATION/D0/Gravity/EntropicArchiveInterface.lean#L12-L32) uses symmetric nonnegative rational edge weights. A region $S$ has cut capacity

$$
C(\partial S)=\frac14\sum_{i\in S,j\notin S}w_{ij}.
$$

The divisor four is in the definition. The [formal statements](../03_FORMALIZATION/D0/Gravity/EntropicArchiveInterface.lean#L45-L69) include nonnegativity of the capacity and symmetry of the matrix $L$. Under this definition $L_{ii}=\sum_j w_{ij}$ and $L_{ij}=-w_{ij}$ off the diagonal. Pairing the two orientations gives

$$
x^\top Lx=\sum_{i<j}w_{ij}(x_i-x_j)^2+\sum_i w_{ii}x_i^2\ge0.
$$

Thus $L$ is positive semidefinite, though an off-diagonal entry can be negative. The row sum at $i$ is $w_{ii}$. To use a constant zero mode as in [§07.32](#0732-the-missing-mode-in-the-poisson-equation), set the diagonal weights to zero. A one-vertex graph with $w_{00}=1$ has capacity zero and $L=(1)$.

For an [antisymmetric flux](../03_FORMALIZATION/D0/Gravity/EntropicArchiveInterface.lean#L78-L97) the total over all ordered pairs vanishes already by cancellation. Local conservation is stronger. A unit transfer from one vertex to another gives net fluxes $1,-1$. A unit circulation around the [four-cycle](../04_CERTIFICATES/vp_entropic_archive_gravity.py#L55-L86) gives zero at each vertex. The cut around two consecutive vertices has weight two and capacity $1/2$. The [tension energy](../03_FORMALIZATION/D0/Gravity/EntropicArchiveInterface.lean#L100-L119) is capacity times a supplied nonnegative pressure (`D0-GRAVITY-ENTROPIC-ARCHIVE-001`).

The [directed cut of §07.21](#0721-boundary-counts-and-the-proposed-area-law) (`D0-MINCUT-001`) uses raw capacities. The vertex sets $`\{0,1\}`$ and $`\{0,2\}`$ there give four and zero. Those arc weights are asymmetric, so one cannot substitute them into this graph record.

For `D0-FOURCOLOR-HORIZON-CAPACITY-001` the [colouring check](../04_CERTIFICATES/vp_fourcolor_horizon_capacity.py#L12-L24) rules out all $3^4$ assignments of three colours on $K_4$. The scene admits three colours and contains the triangle $(0,9,20)$. Neither chromatic number fixes the capacity per edge.

The [entropic gravity assumption](../03_FORMALIZATION/D0/Bridge/VerlindeEntropicBridge.lean#L13-L25) supplies both the archive entropy proposition and its joint physical reading (`D0-ENTROPIC-DARK-GRAVITY-001`).

In [`D0-TRACE-HEAT-CAPACITY-GRAVITY-001`](../03_FORMALIZATION/D0/Dynamics/TraceHeatCapacityGravity.lean#L40-L77), `RequiresBoundaryEncoding` is defined as saturation. The [last implication](../03_FORMALIZATION/D0/Dynamics/TraceHeatCapacityGravity.lean#L84-L103) uses the supplied gravity witness `W`. Its proof never uses `_hsat`. Thus a measurement of saturation alone cannot establish the gravity properties. `D0-GRAVITY-MACRO-EINSTEIN-INTERFACE-001` packages the finite hypotheses of [§07.18](#0718-how-to-test-a-continuum-interpretation). Applying the construction of [§07.0](#070-from-verification-to-the-field-equations) to such a graph would require a map preserving the physical source, action variation and independent equations.

## 07.41 From heat traces to a finite response

For the combinatorial Laplacian $\Delta$ and $u\ge0$ consider $I(S,u)=\sum_{i\in S}(\exp(-u\Delta))_{ii}$. The [region record](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/03_FORMALIZATION/D0/Dynamics/TraceHeatCapacityGravity.lean#L8-L43) accepts a nonnegative rational heat content $q$ as input. It tests $q\ge C(\partial S)$ for saturation and equality for `HorizonRegion`. Here $C$ is [cut weight divided by four](#0740-capacity-flux-and-a-macroscopic-interpretation). Keeping the region and scale fixed, [choose](https://github.com/gvakhrushev/d0_15/blob/bd83e142ca3928c913b78b53a0de05d2f6215c72/02_REGISTRY/audit_2026_12_29/inputs/InterfaceControl.lean#L40-L50) $q=\max(C(\partial S),0)+1$. This gives strict saturation. Identifying $q$ with the heat trace requires a separate calculation, including rationality for this record.

**What the scene gives.** In $K(9,11,13)$ a zone of size $n$ has degree $d=33-n$. Set $x=e^{-u}$. The space splits orthogonally into constants, zone constants of global sum zero, and zero-sum fluctuations within each zone. The Laplacian has eigenvalues $0,33,d$ there respectively. Indeed the neighbours of a vertex are precisely those outside its zone. The [three projectors](../03_FORMALIZATION/D0/Synthesis/SceneHeatKernel.lean#L78-L127) have diagonal $1/33,1/n-1/33,1-1/n$ at that vertex. Multiplying by $n$ gives the [zone sum](../03_FORMALIZATION/D0/Synthesis/SceneHeatKernel.lean#L130-L149) (`D0-SCENE-HEAT-KERNEL-001`)

$$
I_z=\frac n{33}+\left(1-\frac n{33}\right)x^{33}+(n-1)x^d.
$$

For $0\le x\le1$ this is at most $n$. The [zone capacities](../03_FORMALIZATION/D0/Synthesis/SceneTraceHeatCapacity.lean#L136-L154) $54,121/2,65$ all exceed their respective zone sizes. These Lean statements use rational $x$ (`D0-SCENE-TRACE-HEAT-CAPACITY-001`). The same polynomial bound holds over the real interval by the displayed nonnegative coefficients.

At $u=0$ removing vertex 32 leaves [heat content 32 and capacity 5](../03_FORMALIZATION/D0/Synthesis/SceneTraceHeatCapacity.lean#L234-L277). The [whole graph](../03_FORMALIZATION/D0/Synthesis/SceneTraceHeatCapacity.lean#L171-L203) has heat content at least one from the constant mode and zero capacity. Thus saturation can hold strictly without an obstruction to causal access. At $x=1$ subtracting a [supplied Lucas moment of three](../03_FORMALIZATION/D0/Synthesis/SceneTraceHeatCapacity.lean#L282-L305) gives $33-3=30$. Agreement with the scene archive dimension still needs a map of observables.

**Which space carries the response?** The [inventory](../03_FORMALIZATION/D0/Geometry/PhysicalCarrierInventory.lean#L79-L92) (`D0-CARRIER-CENSUS-001`) checks arithmetic on named dimensions. The [incidence maps](../03_FORMALIZATION/D0/Geometry/SceneCochainComplex.lean#L57-L99) give 33 vertices, 359 edges, 1287 triangles and boundary ranks 32 and 327. These counts do not establish a unique smallest common space for gravity and matter.

### Three tests of a four-dimensional grid

1. **Scaling.** [`vp_archive_heat_trace_weyl_dimension.py`](../04_CERTIFICATES/vp_archive_heat_trace_weyl_dimension.py#L40-L75) sums $\exp[-4uL^2\sin^2(\pi k/L)]$ over $0\le k<L$, raises the sum to the number of axes and fits $\log\Theta$ against $\log u$. At $u=0.001\cdot2^j$, $j=0,\ldots,4$, minus twice the fitted slope gives $4.081,4.042,4.018,4.010$ on four axes at sides $L=48,64,96,128$. Two axes give $2.005$ at side 128 (`D0-ARCHIVE-HEATTRACE-001`). [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06spectral1-what-converges-under-fresh-sampling) derives the product and the coefficient $1/(16\pi^2)$ for refinement before short time. Reversing the limits gives zero. The [older enumeration](../03_FORMALIZATION/D0/Geometry/ArchiveHeatTrace.lean#L9-L19) assigns eigenvalue `x.val` and [preserves it under a lift](../03_FORMALIZATION/D0/Geometry/ArchiveHeatTrace.lean#L37-L48). For the grid spectrum use the [product theorem](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L233-L254).
2. **Fit.** [`vp_archive_heat_trace_expansion_fit.py`](../04_CERTIFICATES/vp_archive_heat_trace_expansion_fit.py#L31-L75) uses a different window, $u=0.002\cdot2^j$ with the same five indices. At side 128 least squares for $u^2\Theta(u)\approx a_0+a_1u+a_2u^2$ gives $a_1\simeq-0.005409$ (`D0-HEAT-TRACE-FIT-001`). The root mean squared error divided by the mean absolute response is $0.0009124$. Repeating the quadratic fit on the **first** window gives $a_1\simeq-0.018974$. These are regression coefficients on a flat periodic grid. See [§07.6](#076-geometric-heat-trace-and-einstein-interface) for the geometric expansion.
3. **Admissibility.** [`D0-SPECTRAL-ACTION-ADMISS-001`](../03_FORMALIZATION/D0/Geometry/SpectralActionAdmissibility.lean#L8-L51) takes predicates for the heat trace, signature and cutoff. In [`HasWeylDimension`](../03_FORMALIZATION/D0/Geometry/ArchiveSpectralCounting.lean#L10-L15) the counting, scaling and pollution fields have type `Prop`. [They can all be `False`](../03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean#L30-L40) while `dimensionValue` proves $4=4$. For an actual limit use the [convergence proof](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L349-L362). [`vp_spectral_action_expansion_stability.py`](../04_CERTIFICATES/vp_spectral_action_expansion_stability.py#L28-L45) assigns the relative fit error to the normalized remainder and multiplies it by the prescribed suppression factor. The resulting $6.05\times10^{-15}$ tests that prescription. An Einstein term would require control on curved inputs and their variations.

### The edge derivative and the conserved matrix

For symmetric edge data $h_{ij}$ with zero diagonal and positive vertex weights $\rho_i$, sum over unordered pairs, taking $h_{ij}=0$ on missing edges. With the two-order convention of [§07.6](#076-geometric-heat-trace-and-einstein-interface), define

```math
S_{A2}=2\sum_{\{i,j\}}\frac{h_{ij}^2}{\rho_i\rho_j},\qquad
M_{ij}=\frac{h_{ij}}{\rho_i\rho_j},\quad
D_M=\operatorname{diag}(M\mathbf1),\quad L_M=D_M-M.
```

At fixed $\rho$ the derivative for each **unordered** edge is $4M_{ij}$. Put these values in both off-diagonal positions of a symmetric matrix $G_{A2}$ with zero diagonal. Its pairing on unordered edges counts each entry once. The full Frobenius pairing would need a factor $1/2$. Since $M=D_M-L_M$,

```math
G_{A2}=4D_M-4L_M=4D_M-2\,\mathrm{einsteinResponse}(L_M),
\qquad \mathrm{einsteinResponse}(L)=2L.
```

For the different functional $\operatorname{Tr}(L^2)$ the derivative along $D$ is $2\operatorname{Tr}(LD)$, so at symmetric $L$ the Frobenius gradient is $2L$. The [formal statement](../03_FORMALIZATION/D0/VNext2/SpectralEinsteinResponse.lean#L37-L70) for `D0-SPECTRAL-EINSTEIN-001` gives the response and its zero row sums for a symmetric input annihilating constants.

On the scene with unit edge and vertex weights the **edge** response $G_{A2}$ has row sums $96,88,80$ on the three parts, totalling $2872$. This equals four times the total degree, so the vector cannot be the neutral scalar source in [§07.32](#0732-the-missing-mode-in-the-poisson-equation). Each row sum is $`16C(\partial\{j\})`$ for vertex $j$.

The only diagonal subtraction cancelling those sums is $4D_M$. Even allowing any matrix $T$ with $T\mathbf1=0$ leaves a lower bound. On a degree-24 vertex the row sum of the difference is 96, so

```math
\|G_{A2}-T\|_{\max}\ge96/33=32/11.
```

This is [`D0-A2-EINSTEIN-DIVERGENCE-OBSTRUCTION-NOGO-001`](../04_CERTIFICATES/einstein_field_eq_check.py#L501-L542) on this scene and with this divergence. For arbitrary real $h$ and positive $\rho$ the more general identity is

```math
\sum_i h_{ij}(G_{A2})_{ij}=-2\rho_j\,\partial_{\rho_j}S_{A2}.
```

It follows by differentiating each incident term. Dropping $h_{ij}$ from the left works for Boolean edges. For one fixed $\rho$ the converse fails. On a [four-cycle](../04_CERTIFICATES/einstein_field_eq_check.py#L358-L373) with weights alternating $3/5,6/5$ and $\rho=1$, the two values of $h(1-h)$ are $6/25,-6/25$, cancelling at each vertex. The other edges retain unit weight. [Doubling](../04_CERTIFICATES/einstein_field_eq_check.py#L395-L409) $`\rho_9`$ breaks the cancellation at vertex zero. Requiring the shortened identity at **all** positive $\rho$ forces every coefficient in $\sum_i h_{ij}(1-h_{ij})/\rho_i=0$ to vanish, since one can vary each reciprocal separately.

The [rational replay](../04_CERTIFICATES/einstein_field_eq_check.py) includes these controls. If $L\mathbf1=0$ and $R=\operatorname{diag}(\rho)$, the weighted matrix $R^{-1/2}LR^{-1/2}$ annihilates $\sqrt{\rho}$. Its conservation test must use the corresponding vector.

### Why the projection matters for the matter–gravity question

A symmetric matrix $E$ with zero diagonal has a unique diagonal completion with zero row sums, $E-\operatorname{diag}(E\mathbf1)$. The space of symmetric matrices annihilating $\mathbf1$ is the space of symmetric forms on $\mathbf1^\perp$. Removing one trace leaves dimension $32\cdot33/2-1=527$ on the scene.

For $G=2L$ on the unit scene, $\operatorname{Tr}G=1436$. Subtracting $(\operatorname{Tr}G/\operatorname{Tr}L)L$ gives zero by construction. For the Frobenius-orthogonal projection put $H=I-\mathbf1\mathbf1^\top/33$. On the zero-row-sum space $\langle H,T\rangle=\operatorname{Tr}T$. Since $H^2=H$ and $\operatorname{Tr}H=32$, the projection and its norm are

```math
G_0=G-\frac{\operatorname{Tr}G}{32}H,\qquad
\|G_0\|_{\rm HS}^2=4(15708+718)-1436^2/32=2527/2.
```

[`vp_hodge_links_carrier_nogo.py`](../04_CERTIFICATES/vp_hodge_links_carrier_nogo.py#L33-L58) compares these choices. Thus the vanishing of the projected tensor depends on the chosen projection. The representation question in `D0-HODGE-LINKS-001` remains open. A map to the two polarizations of [§07.38](#0738-the-explicit-four-role-projector) needs frame or symmetry data. A nonzero traceless matrix on vertices supplies no such map.

### Where 359 is reused

[`D0-SCENE-001`](../03_FORMALIZATION/D0/Combinatorics/Tripartite.lean#L6-L14) gives $|E|=9\cdot11+9\cdot13+11\cdot13=359$. For adjacency $A$ and $L=\operatorname{diag}(d)-A$,

$$
\operatorname{Tr}L=\sum_i d_i=718,\qquad
\operatorname{Tr}(L^2)=\sum_i d_i^2+\operatorname{Tr}(A^2)=15708+718.
$$

Counting two-step walks by their middle vertex gives $\sum_i d_i^2=15708$. Excluding immediate returns leaves $\sum_i d_i(d_i-1)=14990$. Each directed edge accounts for one return. The mean degree is $718/33$. Individual degree weights normalized by 718 are $12/359,11/359,10/359$, with multiplicities 9, 11 and 13.

[`vp_edge_invariant_cross_sector.py`](../04_CERTIFICATES/vp_edge_invariant_cross_sector.py) follows the reuse of this count in `D0-EDGE-INVARIANT-CROSS-SECTOR-001`.

| Calculation | Entry |
|---|---|
| Squared off-diagonal entries of $L$, once per edge, give $359$ | [`D0-SCENE-SPECTRAL-ACTION-001`](../03_FORMALIZATION/D0/Synthesis/SceneSpectralAction.lean#L185-L222) |
| $359\varphi^{-2}-\varphi^{-5}$ in the proposed inverse coupling | [`D0-EDGE-ALPHA-001`](../03_FORMALIZATION/D0/Spectral/ZetaResidueAlpha.lean#L48-L59) |
| Cubic $x^3-359x-2574$ with positive discriminant $6185264$ and no rational root | [`D0-RANK3-CUBIC-SYMMETRIC-FUNCTIONS-001`](../03_FORMALIZATION/D0/VNext2/Rank3CubicSymmetricFunctions.lean#L38-L49), [`D0-YUKAWA-COMMUTANT-SPECTRUM-001`](../03_FORMALIZATION/D0/Synthesis/YukawaCommutantSpectrum.lean#L19-L23) |
| Product $359/160$ of the two nonzero normalized quotient Laplacian eigenvalues | [`D0-SCENE-ACTIVE-EIGENVALUES-001`](../03_FORMALIZATION/D0/Geometry/SceneActiveEigenvalues.lean#L18-L37) |

For $K(9,11,15)$ the same graph calculations give $399$ edges, cubic $x^3-399x-2970$ and product $931/416$. To repeat the comparison, form $A_{ij}=n_j$ for $i\ne j$, $A_{ii}=0$ on the **three zones** of sizes $n_j$ and set $D_{ii}=\sum_j A_{ij}$. Compare the characteristic polynomials of $A$ and $I-D^{-1}A$. The coupling proposal is specific to the original scene. Another shared input is $\xi_5=\varphi^5-11$ (`D0-XI5-CROSS-SECTOR-001`). Distinguish the [signed return](../03_FORMALIZATION/D0/Claims/Xi5TorusDefect.lean#L14-L20) from the [real identity](../03_FORMALIZATION/D0/Synthesis/ToralCompositionSeventeen.lean#L71-L78).

For the original scene, [Book 08 §08.12.4](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08124-why-the-unnormalized-cubic-cannot-supply-the-same-operator) expresses $39590739579959$ as a polynomial combination of $160x^2-480x+359$ and the cubic. Their nonzero resultant excludes common roots. [`D0-SDE-CUBIC-SPECTRAL-DISJOINTNESS-001`](../03_FORMALIZATION/D0/Synthesis/SDECubicSpectralDisjointness.lean#L197-L230) rules out nonzero rational intertwiners of the specified operators. The [normalized comparison](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08125-exact-normalized-conjugacy) changes the operator.

## 07.42 A model with an invisible archive coordinate

[ArchivePhasonDarkMatter](../03_FORMALIZATION/D0/Physics/ArchivePhasonDarkMatter.lean#L10-L27) assigns zero electromagnetic response to an archive displacement and sets the metric response equal to its strain energy. The [conclusion](../03_FORMALIZATION/D0/Physics/ArchivePhasonDarkMatter.lean#L39-L45) requires strictly positive energy. A constant field would have zero energy with the difference rule below.

In [`vp_archive_phason_dark_matter.py`](../04_CERTIFICATES/vp_archive_phason_dark_matter.py) the values $(0,1/3,4/3,2)$ give differences $(1/3,1,2/3)$ and energy (sum of squared differences) $14/9$. Adding this to $5/2$ gives $73/18$, while projection onto the active coordinate leaves its reading unchanged. A physical application requires independent derivations of both couplings and a comparison with other sources.

## 07.43 Where information crosses a measurement boundary

Let $P$ be an orthogonal projection onto the retained subspace of a finite Hilbert space, $Q=I-P$ and $U$ a unitary step. On the input side the support of $QUP$ is $(\ker QUP)^\perp$. It identifies directions that can transfer amplitude out of the retained subspace. For a unit vector $v$ with $Pv=v$ the lost squared norm is $`\|QUPv\|^2`$. A nonzero block need not affect every input or erase any particular message.

Set $A=PUP$. The two positive operators for outward and return transitions are

$$
F_P=(QUP)^\dagger QUP=P-A^\dagger A,\qquad
F_Q^{\rm emit}=(PUQ)^\dagger PUQ.
$$

Their traces agree. Indeed $PUQU^\dagger P=P-AA^\dagger$, so both traces equal $`\operatorname{rank}P-\|A\|_F^2`$. This rules out a net direction from a single unrestricted trace comparison. The [one-step test](../02_REGISTRY/research/certificates/d0_v16_one_tick_balance_two_split_check.py) includes unequal ranks and a nonunitary control. For example, a nonunitary matrix with sole nonzero entry $`U_{21}=1`$ on a two-dimensional space with $P$ projecting onto the first coordinate gives traces one and zero.

In [the two rotations](../04_CERTIFICATES/vp_measurement_horizon_equivalence.py#L4-L17) each retained axis mixes with its own archive axis by $\pi/4$. Thus $QUP$ has rank two and $F_P=P/2$. Its top eigenvalue is $1/2$ and its trace is one. [`D0-GRAV-004`](../03_FORMALIZATION/D0/Gravity/MeasurementHorizonEquivalence.lean#L24-L55) proves the scalar identities for $s=\sqrt2/2$. Neither this eigenvalue nor the cut capacity in [§07.41](#0741-from-heat-traces-to-a-finite-response) identifies a causal horizon.

## 07.44 From a fixed split to a history

To combine local boundaries, first specify the shared space, projections and overlap rules. Counting an overlapping support twice changes the apparent capacity. [A choice of local cuts](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06v16-two-split-rule--medium-archive-and-observer-purification) alone gives neither a common observer nor a physical horizon. In the proposed saturation model the occupied fraction approaches one and the cost of extension diverges. Each is a dynamical hypothesis.

The [two-time test](../02_REGISTRY/research/D0_V16_MOVING_SPLIT_CHANNEL_SIGN.md#2-frozen-carrier-and-windows) keeps two rank-two windows. Only the first rotation changes. Its squared sine goes from $9/25$ to $16/25$, while the second contributes $25/169$ at both times. Compare the earlier outward trace $a=2146/4225$ with the later return trace $b=3329/4225$. Then $(b-a)/(a+b)=1183/5475$ although each full step balances. Dividing both traces by two leaves this ratio unchanged. At $a=b=0$ the [code](../02_REGISTRY/research/certificates/d0_v16_moving_split_channel_sign_check.py#L72-L118) returns zero by convention. See [Book 09](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#09v16-windowed-channel-sign) for the reversed comparison.

**Which mass and which clock?** Let $x$ collect the dimensionless history and window data. With one energy scale $\Lambda_{\rm act}$ the [mass and time factors](../02_REGISTRY/research/MEMO_D0_V16_SEAM_PURIFICATION_SECTION_MAP.md#5-rank-one-factorization-lemma) take the form

```math
M_0=(\Lambda_{\rm act}/c^2)\,\mu(x),\qquad
\tau_C=(h/\Lambda_{\rm act})\,b_{\rm Bondi}(x).
```

Multiplying either dimensionless function by $\varphi$ preserves the units and positivity. `EXP-D0-V16-SEAM-PURIFICATION-SECTION-MAP` [leaves both choices open](../02_REGISTRY/research/certificates/d0_v16_seam_purification_section_nogo_check.py). [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08v16-remnant-lifetime-guardrail) gives an internal time. Comparing it with the purification duration $\tau_C$ requires a map to retarded time at future null infinity.

In [Bianchi et al., pp. 4–5, (15)–(21)](https://arxiv.org/pdf/2605.03922#page=4), $M_0$ is the **initial black hole mass**. The mass and radiation entropy at the start of purification are $M_C$ and $S_C$. For spherical evaporation in their conformal vacuum family, assume $G=c=1$, $M_C>0$ and vanishing final Bondi mass and radiation entropy. Then the redshift exponent $k(u)$ satisfies $`\int_0^{\tau_C}k^2\,du=M_C/(\alpha\hbar)`$ and $`\int_0^{\tau_C}k\,du=-S_C/(4\pi\alpha)`$, with $\alpha>0$ set by the radiation fields. Cauchy–Schwarz gives

$$
\tau_C\ge\frac{\hbar S_C^2}{16\pi^2\alpha M_C}.
$$

With the paper's Planck mass and leading thermal entropy $M_C=\sqrt{\hbar}$ and $S_C=8\pi M_0^2/\hbar$ this gives $\tau_C\ge 4M_0^4/(\alpha\hbar^{3/2})$. Using the bound to set either calibration would make the comparison circular.

## 07.45 What the emission operator can measure

For a unit input $\psi_{\ell,\omega}$ in the archive, $\langle\psi_{\ell,\omega},F_Q^{\rm emit}\psi_{\ell,\omega}\rangle$ is a transmission probability in $[0,1]$ since $PUQ$ is a contraction. For [`D0-GRAV-006`](../03_FORMALIZATION/D0/Gravity/HorizonJetAndBaryonPole.lean#L23-L38) the real Gram matrix is positive semidefinite for **any** $U$ and orthogonal projector $P$. Dropping unitarity and taking twice the swap of one retained and one archive axis gives a value of four on that archive axis. Positivity alone does not give the upper bound.

For an orthogonal projector $\Pi$ within $Q$, $`\operatorname{Tr}(\Pi F_Q^{\rm emit})=\|PUQ\Pi\|_F^2`$ sums transmission over any orthonormal basis of this **input** subspace. The following two choices specify how the incident channels are weighted.

- In [the rotation example](../04_CERTIFICATES/vp_optical_jet_backreaction.py#L4-L21) the two rank-one readings are $\sin^2(0.7)$ and $\sin^2(0.2)$. [`D0-GRAV-005`](../03_FORMALIZATION/D0/Gravity/OpticalJetBackreaction.lean#L29-L39) uses the ordering of nonnegative sines. Interchanging the angles reverses the inequality.
- [`D0-HORIZON-JET-001`](../03_FORMALIZATION/D0/Gravity/HorizonJetAndBaryonPole.lean#L40-L53) gives orthogonal masks for coordinates three and four. For the [QR example](../04_CERTIFICATES/vp_horizon_jet_axis_observable.py#L30-L68), the last two orthonormal columns are, up to signs, $(3,-4,-1,2)/\sqrt{30}$ and $(0,1,-2,1)/\sqrt6$. Squaring their first two components and summing gives $5/6$ and $1/6$. The capacity mask does not enter either sum.

To measure output along an axis insert its projector **after** $PUQ$. The [unit swap](../04_CERTIFICATES/vp_horizon_emission_conjugate_feedback.py#L10-L19) gives certain return for one input. `D0-CVFT-F2` remains open. A physical jet still needs an axis, occupations, transport, energy and time calibration.

### Gauge generators at the same boundary

With Hermitian $g$, $[P,g]=PgQ-QgP$. These off-diagonal blocks are orthogonal in the Frobenius inner product and adjoint to each other before the minus sign. Consequently

```math
\|[P,g]\|_F^2=2\|QgP\|_F^2.
```

The [block identity](../03_FORMALIZATION/D0/VNext2/GaugeBoundaryCommutator.lean#L35-L56) follows by expansion over a commutative ring. The norm calculation above uses orthogonal $P$ and Hermitian $g$. For `D0-CVFT-F6` see [`vp_gauge_boundary_commutator_obstruction.py`](../04_CERTIFICATES/vp_gauge_boundary_commutator_obstruction.py) and [`vp_gauge_boundary_commutator_theorem.py`](../04_CERTIFICATES/vp_gauge_boundary_commutator_theorem.py). In an orthonormal basis adapted to the $20+13$ split, one crossing entry of magnitude at least one gives a lower bound of two. Rescaling $g$ by $\epsilon>0$ scales the squared norm by $\epsilon^2$, so a uniform floor needs a normalization. The continuum mass gap remains a separate question.

## 07.46 A laboratory comparison

The [published abstract](https://api.crossref.org/works/10.1063/5.0310772) of the dusty-plasma experiment (DOI `10.1063/5.0310772`) discussed in [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#an-experimental-analogy) offers a way to distinguish attraction near the beam periphery from clearing in the core. Testing an analogous rule here requires a map from the local force balance to a specified transition probability. The analogy alone predicts neither a jet nor its power.

## 07.47 Three different order tests

1. In the four-dimensional example of [Book 02 §02.9A](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#029a-the-holographic-commutator-jy-and-the-symplectic-origin-of-ħ) and [Book 06 §06.8.S](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#068s-static-to-dynamics-closure), $[J,Y]e_1=-e_3$. A record that separates the outputs detects the order. Which order preserves a required history depends on the later tests.
2. If a fold is instead $Y:V_{12}\to V_4$, the comparison is $J_4Y-YJ_{12}$. Both endomorphisms $J_d:V_d\to V_d$ must be specified for $d=4,12$. A six-bit address has 64 possibilities, which supplies neither of those maps. Claims of a unique admissible order or time arrow need independent evidence.
3. [Book 02 §02.34](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234-master-evolution-and-φ-quasicrystal-proof-spine) locates the defect of the cyclic shift and phase (`D0-SOLENOID-001`) at the wrap, with entry $1-q^{16}$ for $q=\exp(2\pi i/\varphi)$. The same section [tests](../04_CERTIFICATES/vp_noncommutative_solenoid_gravity.py#L43-L62) $`D^2`$ for $`D=U+U^*+V+V^*`$ for `D0-SOLENOID-GRAVITY-001`. The nearest eigenvalue to one is about $0.94918$ away. The projector of [§07.38](#0738-the-explicit-four-role-projector) fixes a plane, so an injective intertwiner on it would need two independent eigenvectors at one. This numerical test concerns the specified normalization.

## 07.48 Merger mass loss in a fixed catalog

Write $m=m_1+m_2$, $\eta=m_1m_2/m^2$ and $\chi=\chi_{\rm eff}$. Here $m_1,m_2$ and $m_f$ are the two component masses and the final mass, all source-frame estimates in solar masses. The catalog loss fraction is estimated by $y_A=1-m_f/m$. The proposed predictor uses $k=1/\varphi$ in

$$
\xi=\eta\left[\frac38+k(4\eta-1)+\frac{\chi}{8}+\frac{\chi^2}{3}\right],
\qquad \widehat y=1-\sqrt{1-\xi},\qquad 0\le\xi<1.
$$

**Domain.** For $0<\eta\le1/4$ and $|\chi|\le1$ the upper bound $\xi\le5/24$ follows by dropping the nonpositive $k$ term. Completing the square gives

$$
\frac38+\frac\chi8+\frac{\chi^2}3=\frac{93}{256}+\frac13\left(\chi+\frac3{16}\right)^2.
$$

Thus for $k=1/\varphi$, nonnegative $\xi$ for **every** allowed spin is equivalent to $\eta\ge(1-93\varphi/256)/4$. At spin zero the threshold is $(1-3\varphi/8)/4$. For example, masses 30 and 3 with zero spin give $\eta=10/121$ and $\xi\simeq-0.00320043$. Even a nonnegative observed loss cannot put this prediction in the domain.

**Selection.** The [GWOSC snapshot of 18 December 2026](https://zenodo.org/records/25386521) has 492 events in [the specified GWTC table](../05_EXPERIMENTS/GWOSC/gwosc_manifest.json). In [test order](../04_CERTIFICATES/vp_ligo_merger_mass_defect_current_catalog.py#L85-L126), 145 lack a mass, another 13 lack spin and a further 10 have neither `p_astro` nor `far`. Zero counts as a reported search statistic. Of the 324 complete records the binary black hole proxy excludes seven with a component below three solar masses and two more with $y_A<0$. This last cut uses the response itself.

On these [315 rows](../05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_results.csv) the fixed formula beats both original controls under $y_A$, namely $k=0$ and the sample mean. With all 324 complete records $\xi<0$ for GW190814_211039-v3, GW191219_163120-v1 and GW200210_092254-v1. All three are among the [seven low-mass exclusions](../05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_anomalies.csv). The [summary](../05_EXPERIMENTS/GWOSC/ligo_current_mass_defect_summary.json) separately reports 338 rows under the older convention of filling absent spins with zero and omitting the search-field requirement.

**Sensitivity to the mass estimate.** Keep the 315 event IDs, $\eta$, spin and predictions fixed. Change only the loss estimate to $y_B=1-m_f/M$, using `total_mass_source` for $M$. This changes the response on 248 rows. The following [independent recalculation](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/gw_sensitivity.py#L16-L52) adds $1/2$ as a control after inspecting the data. Each column gives $\sqrt{\sum_i(\widehat y_i-y_i)^2/315}$ for the indicated response.

| Predictor on the same 315 events | RMSE with $y_A$ | RMSE with $y_B$ |
|---|---:|---:|
| $k=1/\varphi$ | 0.00744592 | 0.00437048 |
| $k=1/2$ | 0.00757238 | 0.00379452 |
| $k=0$ | 0.00942130 | 0.00421144 |
| Mean of that column’s response ($0.0420149$, $0.0448091$) | 0.00950438 | 0.00616063 |

With $y_B$, $1/2$ has the lower error of the first two in [each of the five releases](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/gw_sensitivity.json#L729-L819). If the selection is also repeated with $y_B$, both excluded negative values become positive, giving 317 events. For GW200308_173609-v1, $m=84$, $m_f=88$ and $M=92$, so the sign changes. Distinct summaries of the same underlying parameters can differ. Even the median of a sum need not equal the sum of the medians.

How many individual changes from $y_A$ to $y_B$ reverse the first two rows? Write $p,q$ for their predictions. For each event the difference of squared errors is $(p-q)(p+q-2y)$. Sort the increases of that difference, largest first, and compare their sum with the absolute gap in total squared errors. The four largest together fall short of the original gap by more than $7.47\times10^{-5}$. Five suffice to reverse the total. The [interval check](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/gw_switch.py#L63-L125) and [witnesses](https://github.com/gvakhrushev/d0_15/blob/7d529b70bf5b4827c243f81144e829e5815d850c/02_REGISTRY/audit_2026_12_29/inputs/gw-switch.json) use the catalog decimals as exact inputs. This measures sensitivity to the convention without assigning uncertainties to the masses.

**Replay.** Follow the [data instructions](../05_EXPERIMENTS/GWOSC/README.md). The default command probes availability. The [offline sensitivity check](../05_EXPERIMENTS/GWOSC/sensitivity/README.md#smallest-number-of-changes-on-the-common-315) distinguishes changing the response on five events from removing paired rows, which takes eleven for the same reversal starting at $y_A$. Use `--mode clean_BBH_run --fetch --check` to compare both tables and the summary. With the verified input present, `--mode all_catalog_run` exits with code 1 for the domain failures above. `D0-PASSPORT-LIGO-CATALOG-001` remains open. A physical comparison needs joint uncertainties, a selection and loss rule fixed in advance and independent evidence of radiated energy.

**Ringdown is a separate test.** [Book 09 §09.06](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0906-replaying-the-score-table) replays six events on a grid of scores. The catalog and that grid supply neither a preregistered overtone model nor a table of extracted quasinormal modes for `D0-GRAV-QNM-001`. The [Lean implication](../03_FORMALIZATION/D0/Gravity/BoundaryRelaxationSpectrum.lean#L28-L41) extracts these requirements from a conjunction. Its [mode list](../03_FORMALIZATION/D0/Gravity/BoundaryRelaxationSpectrum.lean#L14-L18) reads diagonal entries. A swap matrix has zero diagonal and eigenvalues $\pm1$. Read the verdict printed by the [current check](../04_CERTIFICATES/vp_qnm_delta0_overtone_ladder.py). At [`d15ed26ba`](https://github.com/gvakhrushev/d0_15/blob/d15ed26bae6149be234ee481d89d58bc29e25a5f/04_CERTIFICATES/vp_qnm_delta0_overtone_ladder.py#L170-L206), the two missing inputs gave [`NO_GO` with exit code zero](https://github.com/gvakhrushev/d0_15/blob/d15ed26bae6149be234ee481d89d58bc29e25a5f/04_CERTIFICATES/vp_qnm_delta0_overtone_ladder.py#L59-L71). The comparison and negative controls were absent even on the branch for valid inputs. At that revision the [JSON schema](https://github.com/gvakhrushev/d0_15/blob/d15ed26bae6149be234ee481d89d58bc29e25a5f/04_CERTIFICATES/schemas/qnm_delta0_model.schema.json#L1-L23) allowed only `delta0` and `ladder_spacing` in `forbidden_fit_parameters`. [Python](https://github.com/gvakhrushev/d0_15/blob/d15ed26bae6149be234ee481d89d58bc29e25a5f/04_CERTIFICATES/vp_qnm_delta0_overtone_ladder.py#L50-L96) also required `generation_count`, so no array satisfied both rules.

## 07.49 Critical collapse and discrete self-similarity

The [large-dimensional Einstein–massless-scalar analysis](https://arxiv.org/abs/2601.14358) constructs solutions periodic in logarithmic scale and studies restrictions on the profiles. A recurrence of readouts could be compared with such a period only after identifying a scale coordinate and a map to the readout. A null surface in the solution has no assigned D0 capacity.

[`D0-CRITICAL-COLLAPSE-001`](../04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py) checks a local [manifest](../05_EXPERIMENTS/CriticalCollapseDSS/dss_prl2026_manifest.json). At [`d15ed26ba`](https://github.com/gvakhrushev/d0_15/blob/d15ed26bae6149be234ee481d89d58bc29e25a5f/04_CERTIFICATES/vp_critical_collapse_dss_echo_lattice.py#L51-L61), with Python assertions enabled, the test looked for the arXiv identifier anywhere in the file. This citation check does not reproduce the external calculation. [CriticalCollapseDSS](../03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean#L33-L59) constructs a record with period one and truth-valued fields set to `True`. It imposes no scalar field equation. The historical labels `D0-GRAV-DSS-001`, `D0-GRAV-DSS-002`, `D0-GRAV-DSS-003`, `D0-GRAV-DSS-004` and `D0-GRAV-DSS-NOGO-001` name the recurrence, horizon, filter, periodic interpretation and monotonicity questions. They do not establish a universal birth mechanism for black holes.

**Exponent and compactness.** The [numerical study in continuous dimension](https://arxiv.org/abs/2602.10185) gives critical exponents $0.373961$ and $0.41322$ in dimensions four and five. [`D0-PACKING-LIMIT-001`](../04_CERTIFICATES/vp_packing_limit_probe.py#L43-L72) checks that these values straddle $3/8$. The two values alone do not establish monotonicity or a large-dimension limit. For instance, continuing the second by $3/8+(0.41322-3/8)/(D-4)$ for $D\ge5$ would have limit $3/8$. This illustrates the logical gap without proposing a collapse solution. The [initial compactness bound](#0751-initial-compactness-and-a-possible-reflector) concerns a different quantity.

## 07.50 Capacity, rank and unitarity

**Boundary normalization.** Give each group of four cells one capacity unit. For $N=A/a_0$ cells, the resulting quantity is $N/4$ ([`D0-BH-CAPACITY-A4-001`](../03_FORMALIZATION/D0/Gravity/BlackHoleCapacityA4.lean#L16-L20), [`vp_black_hole_capacity_a4_witness.py`](../04_CERTIFICATES/vp_black_hole_capacity_a4_witness.py)). At five cells that is $5/4$, whereas there is only one complete group. A four-letter alphabet would also permit $4^N$ independent strings and maximum Shannon entropy $N\log4$. A choice of normalization and an area calibration precede a physical area law.

**Rank.** Let $H=H_A\oplus H_E$, $\dim H=D>0$, $\dim H_A=a$. A **single** block $B:H_E\to H_A$ has image dimension at most the dimension of either space. Mapping the first $\min(a,D-a)$ basis vectors to distinct basis vectors and the rest to zero attains the bound. A matrix with both off-diagonal blocks can have higher rank, as the swap on two lines shows. For one block the maximum is

$$
r(a)=\min(a,D-a)=D/2-|a-D/2|.
$$

The largest normalized value is $\lfloor D/2\rfloor/D$. For $D=33$ it is $16/33$ at both 16 and 17. This elementary profile is sometimes called a finite Page curve here. [Page's entropy calculation](https://arxiv.org/abs/gr-qc/9305007) uses a tensor product and a distribution of pure states. No subsystem entropy follows from the direct-sum dimensions.

- [`D0-PAGE-CURVE-FINITE-RANK-OWNER-001`](../03_FORMALIZATION/D0/Gravity/PageCurveFiniteRankOwner.lean#L26-L39) and [`vp_page_curve_finite_rank_owner.py`](../04_CERTIFICATES/vp_page_curve_finite_rank_owner.py) bound the minimum by both dimensions.
- [`D0-PAGE-TURNING-POINT-RANK-THEOREM-001`](../03_FORMALIZATION/D0/Gravity/PageTurningPointRank.lean#L70-L78) gives the maximum at integer division by two. Reflection $a\mapsto D-a$ gives the second optimizer for odd $D$. See [`vp_page_turning_point_rank.py`](../04_CERTIFICATES/vp_page_turning_point_rank.py).

**Reversibility.** The Lean statement [`information_unitarity_owner`](../03_FORMALIZATION/D0/Gravity/PageCurveFiniteRankOwner.lean#L71-L76) uses $D=a+e$ as a hypothesis with $e=\dim H_E$. In [`vp_black_hole_information_unitarity_owner.py`](../04_CERTIFICATES/vp_black_hole_information_unitarity_owner.py) a cyclic shift, $2I$ and a map fixing all basis vectors except the second, which it sends to the first, all act on the same eight-dimensional space. Only the shift preserves inner products (`D0-BLACK-HOLE-INFORMATION-UNITARITY-OWNER-001`). Loss to an inaccessible sector is compatible with a globally unitary operator when that operator is supplied. The label `D0-BH-CAP-NOGO-001` carries no separate proof.

**Coupling.** In [`vp_horizon_feshbach_radiation_owner.py`](../04_CERTIFICATES/vp_horizon_feshbach_radiation_owner.py) the example $3\times30$ block has a minor $13/120$ and rank three. The third column and the Frobenius norm bound its squared operator norm between $10/9$ and $5269/3600$. Hence this example cannot serve unchanged as $PUQ$ in [§07.45](#0745-what-the-emission-operator-can-measure) (`D0-HORIZON-FESHBACH-RADIATION-OWNER-001`). A coupling in a generator and a subblock of a unitary step have different constraints. [Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#geometry-time-and-external-observables) uses `ASSUMP-HAWKING-SPECTRUM` as a label for the missing physical spectrum. It has no entry in the [assumption ledger](../02_REGISTRY/assumptions.csv).

## 07.51 Initial compactness and a possible reflector

### 07.51.1 Which radius?

In units $G=c=1$, [Jampolski and Rezzolla](https://arxiv.org/abs/2509.15302v2) model the collapse of a uniform dust sphere with a growing de Sitter core. Their [equation (10)](https://arxiv.org/pdf/2509.15302v2#page=4) constrains the **initial** compactness $C=M/\bar R_2$. They tune the [final radii in (8)–(9)](https://arxiv.org/pdf/2509.15302v2#page=2) to $2M$ and $2M+\epsilon$. Here `ASSUMP-GRAVASTAR-GR-EXTERNAL` labels the external model locally. There is no row with this name in the [assumption ledger](../02_REGISTRY/assumptions.csv).

At a Schwarzschild horizon $M/(2M)=1/2$ is constant for positive mass. [`D0-COMPACTNESS-DEF-FORCING-001`](../03_FORMALIZATION/D0/Gravity/CompactnessLimit.lean#L61-L68) checks this ratio, $1/(8/3)=3/8$ and the strict inequality $3/8<1/2$ over the rationals. The [radius test](../04_CERTIFICATES/vp_compactness_def_forcing.py#L12-L24) checks that $M/\bar R_2$ and its reciprocal distinguish the same four initial radii for fixed $M$.

For a separate static example with $M,R,L>0$, compare $f_{\rm in}=1-(R/L)^2$ and $f_{\rm out}=1-2M/R$. The adopted sign $0<f_{\rm out}<f_{\rm in}$ is equivalent to $2M<R$ and $R^3<2ML^2$. At $M=1$, $R=8/3$, $L=4$ the values are $1/4<5/9$. At $L=3$ the inner value drops to $17/81<1/4$. At $R=3$, $L=4$ we have $1/3<7/16$. These tests in [`vp_gravastar_os_arrest.py`](../04_CERTIFICATES/vp_gravastar_os_arrest.py) (`D0-GRAVASTAR-FORMATION-BRIDGE-001`) leave the collapse history unspecified.

### 07.51.2 Conditional algebra

**Why the two angles meet.** Take $0<C<1/2$ and use the paper's dust coordinate $`\theta=\sqrt{k_{\rm II}}\,\eta`$. At the initial instant the scale factor has zero derivative, so (6) gives $k_{\rm II}\rho_2^2=2C$. The radial light ray from the centre reaches the surface at $\theta_\gamma=\arcsin\sqrt{2C}$. The surface radius is $\bar R_2(1+\cos\theta)/2$, so it reaches $2M$ at $\theta_H=\arccos(4C-1)$. Here the comparison uses the Schwarzschild radius, the $\epsilon\to0$ limit of [(12)](https://arxiv.org/pdf/2509.15302v2#page=6).

The causal requirement is $\theta_\gamma\le\theta_H$. The first increases with $C$ and the second decreases. At equality their common angle satisfies $2C=\sin^2\theta$ and $\cos\theta=4C-1$, giving

$$
2C=1-(4C-1)^2,\qquad 2C(8C-3)=0.
$$

The positive root $3/8$ gives $\theta=\pi/3$ on both branches, hence $C\le3/8$. The root zero of the polynomial would give two different angles. [`D0-COMPACTNESS-LIMIT-001`](../03_FORMALIZATION/D0/Gravity/CompactnessLimit.lean#L23-L59) and [`vp_gravastar_compactness.py`](../04_CERTIFICATES/vp_gravastar_compactness.py) check the rational algebra. The arithmetic $3/2^3=3/8$ supplies neither angle relation.

**Use in [Book 09 §09.09](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0909-a-conditional-echo-delay).** Even if one separately imposed $M/R\le3/8$ on a final reflector inside or at $3M$, this would give an interval $8/3\le R/M\le3$. The round trip in [§07.0](#070-from-verification-to-the-field-equations) uses the lower endpoint. The other endpoint gives zero delay.

### 07.51.3 Which quadratic form?

The adjacency quotient on zone constants from [§07.41](#where-359-is-reused) has $B_{ij}=n_j$ for $i\ne j$ and zero diagonal, where $n=(9,11,13)$. For $W=\operatorname{diag}(n)$, $WB=B^\top W$. Thus $W^{1/2}BW^{-1/2}$ is symmetric with real spectrum. Its characteristic polynomial is

```math
x^3-\sum_{i<j}n_i n_j\,x-2n_1n_2n_3=x^3-359x-2574.
```

The [discriminant](../03_FORMALIZATION/D0/VNext2/Rank3MetricSignature.lean#L63-L66) is $`6\,185\,264`$. Each of $-12.0791,-9.7583,21.8374$ lies within $0.00005$ of a root. The [proof](../03_FORMALIZATION/D0/Combinatorics/TripartiteSignatureGeneral.lean#L22-L63) evaluates the determinant and checks a change of sign across each rounding interval. The intervals are disjoint, so they account for the entire cubic (`D0-RANK3-CUBIC-SYMMETRIC-FUNCTIONS-001`, [`vp_rank3_cubic_symmetric_functions.py`](../04_CERTIFICATES/vp_rank3_cubic_symmetric_functions.py), `D0-RANK3-METRIC-TRANSPORT-001`, [`vp_rank3_metric_transport.py`](../04_CERTIFICATES/vp_rank3_metric_transport.py)).

At equal sizes $n_i=s$ the polynomial factors as $(x-2s)(x+s)^2$. Conversely, a repeated root requires zero discriminant. For positive sizes the [equality case](../03_FORMALIZATION/D0/Combinatorics/TripartiteSignatureGeneral.lean#L111-L140) of the arithmetic–geometric mean inequality for $n_1n_2,n_2n_3,n_3n_1$ then forces all sizes equal. In either case the sum of the real eigenvalues is zero and the product positive, so one is positive and two are negative. See [Book 06 §06.36.1](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06361-graph-rank-toral-evolution-and-metric-signature) for the argument by quadratic forms.

The form $Q=t^2-x^2-y^2-z^2$ has four arguments. [`D0-RANK3-CAUSAL-CONE-001`](../03_FORMALIZATION/D0/Synthesis/RankCausalCone.lean#L28-L49) and [`D0-RANK3-CAUSAL-CONE-FORCING-001`](../03_FORMALIZATION/D0/Synthesis/RankCausalConeForcing.lean#L61-L68) evaluate this specified form. The same distinguished coordinate and three others admit [the positive form](../04_CERTIFICATES/vp_rank3_causal_cone_forcing.py#L31-L41) $2t^2+x^2+y^2+z^2$. Even within $Q$, both $(1,0,0,0)$ and $(5,3,0,0)$ span timelike lines. A contracting eigenvalue and three distinct real roots leave the physical axes and speed undetermined. The [edge distance of §07.26](#0726-graph-distance-signature-and-the-smooth-limit) ([`vp_connes_distance_geodesic.py`](../04_CERTIFICATES/vp_connes_distance_geodesic.py)) is also independent of a clock.

## 07.52 Which limit would finish the argument?

For a sequence in a pseudometric space assume $d(x_k,x_{k+1})\le C\delta_0^k$ with $C\ge0$ and $\delta_0=1/(2\varphi^3)=\varphi-3/2$. The bounds $11/5<\sqrt5<56/25$ give $1/10<\delta_0<3/25$. Summing consecutive distances gives, for $m>k$,

$$
d(x_k,x_m)\le C\delta_0^k\frac{1-\delta_0^{m-k}}{1-\delta_0}
\le\frac{C\delta_0^k}{1-\delta_0}.
$$

[`D0-GHP-GOLDEN-CAUCHY-BOUND-001`](../03_FORMALIZATION/D0/Geometry/GHPGoldenCauchyBound.lean#L43-L74) gives summability and [`D0-GOLDEN-PSEUDOMETRIC-CAUCHY-OWNER-001`](../03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean#L39-L63) gives the Cauchy property. In a complete space [`D0-GHP-GOLDEN-CAUCHY-SEQUENCE-001`](../03_FORMALIZATION/D0/Geometry/GHPGoldenCauchySequence.lean#L32-L61) gives existence of a limit with the same tail bound. The sequence $x_k=\delta_0^k$ in $(0,1]$ meets the estimate with $C=1-\delta_0$ and has no limit in that space. In a pseudometric the limit is unique up to zero distance. For the numerical grid distance below, a common bound $c_{\max}\le M$ with $M>0$ gives the [step estimate](../03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean#L416-L455) with $C=2\pi M$. For this formula, a [uniform Cauchy estimate](../03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean#L470-L491) also implies a common upper bound on $c_{\max}$.

**What must be supplied at each level?** `D0-GROMOV-HAUSDORFF-DEQUARANTINE-001` is [withdrawn](../02_REGISTRY/claims.csv#L750). For [`D0-LATREMOLIERE-QUANTUM-PROPINQUITY-TARGET-001`](../03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean#L65-L95), the fields `isRieffelLipNorm` and `isActualQuantumPropinquity` accept propositions without proofs. Even the identically zero comparison satisfies the numerical step estimate. An application of [completeness for the dual propinquity](https://arxiv.org/abs/1311.0104) requires genuine Leibniz quantum compact metric spaces, their distance and the stage estimate ([`ASSUMP-RIEFFEL-GHP`](../02_REGISTRY/assumptions.csv#L19)). In the [grid example](../00_CORE_PAPER/D0_CORE_PAPER.md#what-converges-in-the-sequence-and-grid-models) the sum of two grid error bounds already gives a Cauchy estimate. Its interpretation as a bound for the intended quantum metric spaces requires a separate proof. For [metric perturbations](../00_CORE_PAPER/D0_CORE_PAPER.md#when-do-local-metric-readings-give-one-continuous-field) also specify which coordinate is fixed as the approximation index tends to infinity and where the uniform determinant gap comes from. In the ten-component $\ell^p$ model with $0<p\le 1$ and symmetric background $g_0$, the [limit at a fixed coordinate](../03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean#L152-L199) $n$ preserves a common bound $\det(g_0+u_m(n))\le -c^2$ with $c>0$ along a Cauchy sequence. A single perturbation meeting that bound [at every coordinate](../03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean#L201-L234) exists exactly when $\det g_0\le -c^2$. When comparing [wave profiles](../00_CORE_PAPER/D0_CORE_PAPER.md#which-waves-have-a-domain-of-dependence), match both displacement and velocity on the initial interval. Vanishing displacement alone allows a growing harmonic mode. The [slice constraint](../00_CORE_PAPER/D0_CORE_PAPER.md#what-does-the-constraint-on-a-slice-determine) admits exponents that fail the proposed evolution. The [expansion bound](../00_CORE_PAPER/D0_CORE_PAPER.md#how-long-can-a-negative-expansion-stay-finite) concerns the scalar solution on its interval of existence. The [radial flux](../00_CORE_PAPER/D0_CORE_PAPER.md#what-does-the-radial-flux-determine) has a limit for either sign of the mass. Interpreting [real roots](../00_CORE_PAPER/D0_CORE_PAPER.md#when-do-the-radius-formulas-give-real-roots) as horizons requires the causal geometry.

- [`D0-ARCHIVE-RESOLVENT-001`](../03_FORMALIZATION/D0/Geometry/ArchiveResolventCompactness.lean#L5-L38) gives finite stages, surjective projections and nondecreasing mode counts. A count does not control high modes of the limiting operator. For example, take the zero operator on functions on $`\{1,\ldots,n\}`$, $n\ge1$. Map site $i$ at the next level to $\min(i,n)$. The projections are onto and the mode counts are $n$. On $\ell^2$ the zero operator has $(I+0)^{-1}=I$, which sends the orthonormal sequence to itself and is not compact.
- [`D0-A4D-GOLDEN-RG-DEFECT-INTERFACE-001`](../03_FORMALIZATION/D0/Geometry/A4DGoldenRolePhaseRGDefect.lean#L30-L57) commutes with role relabelling and evaluates a scale ratio at $\varphi$ independently of depth. Its [two criteria](../03_FORMALIZATION/D0/Geometry/A4DGoldenRolePhaseRGDefect.lean#L113-L123) must be tested separately.

For example, let $B$ lift a function by repeating its first value on the simple cycle of [§07.28](#0728-compatibility-of-quadratic-forms) with $N\ge3$. The [entrywise test](../03_FORMALIZATION/D0/Geometry/ArchiveLaplacianRG.lean#L36-L69) asks for $L_{N+1}=cBL_NB^\top$. At entry $(0,N)$ the two values are $-1$ and $2c$. In the energy test $B^\top L_{N+1}B=L_N$, so a nonconstant function requires $c=1$. At $c=\varphi$ both tests fail for this lift. The unscaled intertwining $L_{N+1}B=BL_N$ is a third question.

**Spectral windows.** Let $D=\mathrm{diag}(-1,1)$ and shift it by $aI$ for $0<a\le1$. The spectra have Hausdorff distance at most $a$, yet clipping to $[-1,1]$ leaves $`\{-1,1\}`$ and $`\{-1+a\}`$ at distance $\max(a,2-a)=2-a$. The [Lean counterexample](../03_FORMALIZATION/D0/Continuum/SpectralPropinquityContinuityBridge.lean#L56-L99) proves the upper bound before clipping and the lower bound after. [`D0-SPECTRAL-PROPINQUITY-CONTINUITY-BRIDGE-001`](../03_FORMALIZATION/D0/Continuum/SpectralPropinquityContinuityBridge.lean#L23-L54) assumes a bound on the clipped distance by a fixed positive multiple of the stage distance.

Here is one sufficient condition for retaining a Hausdorff estimate. Suppose nonempty compact spectra $S,T\subset\mathbb R$ are at distance $r$, $S$ meets $[-K,K]$ for $K>0$ and every point of $S$ is farther than $r$ from both endpoints. For any point of either spectrum a nearest point in the other is within $r$. Such a pair cannot straddle an endpoint, so both clipped sets are nonempty and their distance is at most $r$. Applying this observation still requires a spectral estimate before clipping.

[Connes reconstruction](https://arxiv.org/abs/0810.2088) needs the commutative algebra, its representation and the analytic and algebraic conditions on the spectral triple. The reconstructed metric is Riemannian. The [conditional Lean statement](../03_FORMALIZATION/D0/Bridge/ConnesReconstructionBridge.lean#L14-L26) joins supplied witnesses ([`ASSUMP-CONNES-RECONSTRUCTION`](../02_REGISTRY/assumptions.csv#L11)). [Jacobson's thermodynamic argument](https://arxiv.org/abs/gr-qc/9504004) uses $`\delta Q=T\,dS`$ on all local Rindler horizons, an area entropy density and the accelerated observer's temperature. [Counting cells](#0750-capacity-rank-and-unitarity) alone supplies none of those conditions.

### Reading the field test directly from the record

A convergent metric leaves the matter source undetermined. Even two correct receipts can coexist with a failed equation. On [one exact record](../90_ARCHIVE/d0_paid_existence_2026_12_21/NECESSITY_RU.md#L28-L73) a continuous path of permutations of the finite names is locally constant. Yet for $e=I$, $K=y=0$, $\ell_0=1+x^0/4$, $\ell_{15}=1$, either signed change of $y_0^0$ at the origin gives $3/16$ after division by the signed step and the positive price scale. This is row 66, counting from zero. The [rational calculation](../90_ARCHIVE/d0_paid_existence_2026_12_21/NECESSITY_RU.md#L46-L71) uses $M=n^6$ and $T=n^{12}$. It assumes the price identity.

**How can the record detect that error?** Change one old order, update every occurrence and keep the other controls, past and preparation fixed. Use the [two-pass clock](#two-old-answers-on-one-clock).

* **Price.** Let $`K_*`$ count [immediate returns](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-real-correction-across-declared-versions) among $`N`$ addresses. Per pass the two entries give $`2(N^2-N)`$ exits independently of the field. For $`l>2`$ the $`2l-4`$ adjacent pairs of contacts each give $`N-K_*`$ exits. With both passes paid the change on one current copy is $-2m_c j(1)(2l-4)\Delta K_*$. The [heat trace](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) agrees at the two ends of the probe. The cut stays fixed.
* **One early bit.** At a mark $0\le u<L=16T$ the old reading is $y=(u+m)\bmod L$, with $m=0,1$. Did the reading increase by one without wrapping? For $u<L-1$ the answer is $m$. Fix the other letters correctly and commit a bit $b$ before either last letter is submitted. An exact reader of the one returned bit $b'$ needs distinct outputs for the two values of $m$. Hence each value must give the same $b'$ under both submissions. The indicator $[b'=b]$ is then fixed as well. At $u=L-1$ both answers about an increase are no.

In the [single group](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#first-unit-step-check) with $`c=f=1`$, $`d=\pm1`$, let $a_0,a_1$ count **preserved bits** for the two submissions. Their absolute difference is $|\Delta K_*|/16$. For $N_D$ starting sites, multiplicity $q$ and $D_2=3432$ paths, $G=576qD_2(16T)^3 N_D$ counts last marks including both polarities. These are the only places where the indicators can differ. Conversely pair the common preservations, then the common changes. Put the remaining $|a_0-a_1|$ disagreements at distinct last marks when there is room. The two polarities use identical permutations. At each earlier mark invert $m$ before submission exactly when both lists call for a change, so $b'=m$. [Lean checks the capacity equivalence](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L2874-L3021). For $h=1/n$, $M=n^6$ this gives

```math
|\Delta K_*|\le16G \quad\Longleftrightarrow\quad r=\frac{n^8|\Delta K_*|}{32qD_2(2T)^4}\le73728\,N_D\,n^8/T.
```

For one copy [divide the absolute price change](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) by $2\Gamma_k h^4/M$ to get $r$. The two passes cancel between numerator and denominator. For the full record the gain is $`\Xi'_k=2P_{<k}\Gamma_k`$. With $n=4^j$, $T=n^{12}\sqrt n$ and a fixed interior box, $N_D h^4$ stays bounded above and away from zero. The tolerance is then of order $\sqrt h$.

* **Recovery.** Lift a computable regular solution as in [§07.0](#the-two-directions-of-the-limit) and round the readings with the literal code and $\gamma=1$. The signed densities on the constructed record are $O(h)$ or smaller. For sufficiently fine grids the pairing therefore works on every copy.
* **Necessity.** Test **both** signs for all 26 node and 48 link coordinates at every free position on every copy. In the dual norm the current part is bounded by $74 N_D h^4$ times the tolerance after averaging over copies. The [full estimate](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) controls earlier issues and lifts the independent variations with bounded norm, using $`\delta K=h\,\delta\omega`$ on links. The vanishing response then gives every interior equation before eliminating the 32 internal rows.

[Replay](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L4087-L4186) both signs at $n=64,256$ with $N_D=(n/16)^4$. The respective bounds are $9/64$ and $9/128$. The two-field wave passes at the tested centre. Removing its matter while keeping the metric fails rows 1 and 5. The affine example fails row 66. Its excess relative to the tolerance is $1/3$ and $5/3$ respectively. With $T=n^{12}$ the bound would be $9/8$, missing that example.

**Why the first return matters.** The bit test describes the first issue. On later issues the holder must recover an old letter. In the [exchange test](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#prior-letter-instead-of-new-measurement), $AB\mapsto BA$ can hide that letter when $BB$ stays $BB$. The first holder sees $B$ in both cases. [Lean](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L3393-L3455) allows extra visible data on a complete permutation. The diagonal condition requires that equal output letters reproduce the old first letter. Each visible output has such a diagonal completion, so correct decoding without the second letter requires the first to be unchanged.

In [§7.7s.6](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#genuine-verification-of-prior-letter), the old holder first regains the socket after the second exchange $W$ of $V$. If $b'\ne m$ at an interior mark, take both borrowed pairs equal to AB, the remaining check bits zero and the two letters different. The first letter changes, contradicting the required reading. The same bound on $|\Delta K_*|$ follows. Giving the holder both letters or waiting for $V^2=I$ removes this test. The [earlier delay experiment](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L6356-L6482) detects an error on the continued input too, but requires its own detector.

**What would change the result?** In [§7.7s.3](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#active-input-retention) write $T_{\rm act}$ for the actual transfer, $U$ for the unitary reference and $P$ for the active projection. Assume the same output spaces as in (Sk86p), so $(U(I-P))^\dagger T_{\rm act}P=0$. If $PT_{\rm act}^\dagger T_{\rm act}P\le aP$ with fixed $a>0$ and $0<za<1$, the archive loss relative to the reference scaled by $\sqrt a$ is at most

```math
\frac{33z}{1-za}\sum_{i\in P}(a-\|T_{\rm act}e_i\|^2).
```

This uses the **total** deficit on the active basis. Testing column lengths alone cannot verify the operator inequality. A [single bill](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#shared-work-accounting) can bound the sum under (Sk86z.4).

The [alternative using a change of address](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#both-fields-under-unknown-waiting-payment) relies on limited access to controlling letters. With unrestricted access the two rates $J=j(p^4)$ and $K_{\rm rate}=j(p^6)$ can give the same mean but opposite shifts $\pm\delta$ of the matter weights, where $\delta=(J-K_{\rm rate})/(J+K_{\rm rate})$. The [example](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) leaves a $00$ residual of magnitude $7\delta/75$. The [two-pass proof](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification) fixes the charge by the early receipt and a coherent repetition on the same preparation.

### Can the same record be used on every finer grid?

A [constructed recovery](#the-two-directions-of-the-limit) supplies one sequence for each regular solution. Reusing given records with the same limit asks whether **their own** tables can be paired. See also [the alternative at final delivery](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread).

For this [question about the same records](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_RETURN_RU.md#L127-L147), take $n=4^k$, $N_D=(n/8)^4$, $M=n^6$ and $T=M^2 s_k$ with admissible integer widths $1\le s_k\le\sqrt n$. The tolerance above becomes $\tau_k=18/s_k$.

**From finite readings to a common field.** In [§7.7n](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#field-recovery-from-finite-readouts), compare $Y_h=(e,\ell_a,y_a,K_a/h)$ on an extended collar, using each component's own grid and the midpoints for links. Keep uniform margins for the inverses, positive scales and both signs. Bound the values and all divided forward differences through order three, including mixed ones, by $B$. Require agreement to $Bh^2$ between copies on one level and between successive levels at the old positions, using multilinear interpolation on the finer grids.

On smaller interior boxes the [local quadratic reconstructions](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) then have a common limit $Y$ with Lipschitz second derivatives. Value errors are $O(h^2)$ by summing the successive bounds. On a ball of radius $h^{2/3}$ the cubic remainder is also $O(h^2)$. Dividing differences of these quadratic approximations by the radius or its square gives first and second derivative errors $O(h^{4/3})$ and $O(h^{2/3})$.

**Where the factor $h$ enters.** Use the sign of $\widehat{\mathcal W}$ for the one-sided densities, reversing the price sign. The link equation uses only first derivatives after integration by parts. A change in $K$ changes $\omega$ by $1/h$ times as much. Thus [before imposing any equation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), at the respective node and midpoint, uniformly over copies and both signs $\sigma$,

$$
 E_{h,\rm node}^\sigma=\mathcal E_{\rm node}(Y)+O(h^{2/3}),\qquad
 E_{h,K}^\sigma=h^{-1}\mathcal E_\omega(Y)+O(h^{1/3}).
$$

At arbitrarily fine levels suppose at least one old copy at each such level has feasible tables for **every** free position, row and sign on it. The copy may vary with the level. For $s_k\to\infty$, the node densities and $h E_{h,K}^\sigma$ on those copies tend to zero. A nonzero continuous equation would stay away from zero on an interior neighbourhood met by every sufficiently fine grid. Hence all 74 limiting equations vanish.

Conversely, once the equations vanish the raw link densities are $O(h^{1/3})$. If also $s_k=o(n^{1/3})$, then $s_k h^{1/3}\to0$ and the errors fit $18/s_k$ for **all** copies on every sufficiently fine level. Pairing equal answers first gives one rule on these data. This proves feasibility. A particular implementation can still choose the wrong permutations.

For $s_k=\sqrt n$ the last inference can fail. In the [flat-limit example](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_RETURN_RU.md#L148-L157), take every third level, set $b=2^{\lfloor 2k/3\rfloor}$ and round $a_j=1+A h^2(j/b)/(1+(j/b)^2)$ to the nearest $1/M$ at site $j$ along the first axis, with fixed $A>0$. Use $e=\operatorname{diag}(1,a_j,1,1)$, both $\ell_a=1$ and $K=y=0$ on every copy. Take $a_j=1$ on all other levels. The value change is $O(Ah^2)$ and the third divided difference is $O(An/b^3)+O(h^3)$, uniformly bounded. By [(Sk68)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) both sides of row 29 at the origin on the selected levels have absolute density

$$
 \frac{|a_1-a_{-1}|}{4h^2}=\frac{\operatorname{round}(A n^4 b/(1+b^2))}{2n^4}=\frac{Ab}{2(1+b^2)}+O(h^4).
$$

It tends to zero, yet its ratio to $18/\sqrt n$ grows without bound. For $A=1$ the [integer replay](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/check_access.py#L339-L370) gives ratios $0.889,1.778,3.556,7.111$ to three decimals at $k=15,18,21,24$ and zero at $k=19$. With $s_k=2^{\lfloor k/2\rfloor}$ each ratio is below $0.004$. Changing the width requires [recomputing the price and gain](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_RETURN_RU.md#L127-L147) throughout. The original $\sqrt n$ schedule still allows the **constructed** recovery, whose raw link error is $O(h)$.

## 07.53 Which equation is missing?

**A conditional reduction.** The [closure study of 22 December 2026](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) asks how much of [the full test](#the-two-directions-of-the-limit) could be missed by testing only mixed fluxes, a common scale and a relative current. Under the hypotheses below a single number remains on each connected region. One exact measurement can fix it. [§07.54](#0754-what-one-causal-interval-can-measure) offers a second way of obtaining that measurement. Whether a probe is compulsory depends on the experiment.

Use signature $(+---)$, $\det e>0$, $g=e^\mathsf T\eta e$ and a [connected smooth patch](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). Keep all 74 independent coordinates through the variation. Assume the [32 internal equations and 24 common connection equations](#the-two-directions-of-the-limit) hold. They fix the connection difference, the two vectors $y_a$ and the Levi-Civita transport. With six frame rotations accounted for, the 16 coframe components test ten symmetric metric components. Two scalar equations remain independent. Set

```math
\begin{aligned}
 \Phi_a&=\log\ell_a,\quad a=0,15,\qquad
 \Sigma=\Phi_0+\Phi_{15},\quad D=\Phi_0-\Phi_{15},
\\ b_a&=\Box_g\Phi_a,\qquad b_\pm=b_0\pm b_{15},\qquad
 J=\sum_a d\Phi_a\otimes d\Phi_a,
\\ E&=G-3(J-\tfrac12g\,\operatorname{tr}_gJ),\qquad
 \lambda=\tfrac14\operatorname{tr}_g E,\qquad S=E-\lambda g .
\end{aligned}
```

The target is $E=0$ and both $b_a=0$. For compactly supported variations, the [reduced action](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) with the sign of $W$ in [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03271-what-the-price-at-one-starting-point-measures) gives

```math
 \delta W=\int\det(e)\big[-\tfrac12 E^{\mu\nu}\delta g_{\mu\nu}
                              +3\sum_a b_a\delta\Phi_a\big]\,d^4x.
```

Write $W_x$ for the field term grouped by the **start** of a square, with its constant background removed. Before rounding, [local scaling](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03271-what-the-price-at-one-starting-point-measures) sends $e\mapsto ce$, $(\ell_a,y_a)\mapsto(\ell_a,y_a)/c$ at $x$ and holds $K$ fixed. It multiplies $W_x$ by $c^2$ and preserves the terms at other starts. Differentiate the whole sum with respect to $\log c$ at $c=1$. In the regular limit the metric response to $2g$ gives $`-\operatorname{tr}_g E`$, the two scalar shifts give $`-3b_+`$ and the vector equations remove the $y_a$ term. With [the currents](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03272-the-relative-scalar-current) $I_x^{(a)}=\partial_{\log\ell_{ax}}W_h^{(a)}$ at the same point this gives

$$
 w=\lim\frac{W_x}{h^4\det e_x},\qquad
 -2w=R_*=\operatorname{tr}_g E+3b_+,\qquad
 b_-=\lim\frac{I_x^{(0)}-I_x^{(15)}}{3h^4\det e_x}.
$$

Since $\operatorname{tr}_g G=-R$, the [origin density](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) is $(R-3\operatorname{tr}_gJ-3\Box_g\Sigma)/2$. The divergence drops out of the integrated variation with compact support but survives at a single start. [Rounding at fixed inputs](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) has a controlled error. A subdevice cut out of the clock may have a different background and charge.

### Nine mixed readings

For the [four sections](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) choose an orthonormal frame $(u_0,u_1,u_2,u_3)$. Normals $u_i$ for $i=1,2,3$ give the six off-diagonal entries $E_{0i}$ and $E_{ij}$ with $1\le i<j\le3$. The fourth normal $v=u_0+u_1+u_2+u_3$ has squared norm $-2$ and is orthogonal to each $z_i=u_0+u_i$. Multiply a reading with normal $v/\sqrt 2$ by $\sqrt 2$. Since $E$ is symmetric, subtracting the known entries gives

$$
 d_i=E(v,z_i)-2E_{0i}-\sum_{1\le j\le3,\ j\ne i}(E_{0j}+E_{ij})=E_{00}+E_{ii}.
$$

As $\sum_i d_i=4E_{00}-\operatorname{tr}_g E$, the trace-free tensor is

$$
 S_{00}=\tfrac14\sum_i d_i,\qquad
 S_{ii}=d_i-S_{00},\qquad S_{ij}=E_{ij}\quad(i\ne j).
$$

The [rank calculation](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py#L263-L285) gives six for the first three sections and nine for all four. The kernel is spanned by $g$. Adding the trace in these unnormalised coordinates gives determinant of absolute value four. For example, at $t=1$ the [constant-field example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace) has $E=\operatorname{diag}(3,1,1,1)/4$. All six axial readings vanish, yet $d_i=1$ for every $i$.

For a realizable timelike section with unit spacelike normal $n$, tangent $z$ and $K(U,V)=g(\nabla_U n,V)$, [contracted Codazzi](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) gives $`\mathrm{Ric}(n,z)=(\operatorname{div}K-d\,\operatorname{tr}K)(z)`$ with the section metric. This $K$ is the second fundamental form. Subtract $3J(n,z)$ to obtain $E(n,z)$ since $g(n,z)=0$. All sections must use the same point and fields.

### One number on each connected component

Contracted Bianchi and symmetry of each scalar Hessian imply

```math
 \nabla^\mu E_{\mu\nu}=-3\sum_a b_a\partial_\nu\Phi_a,\qquad
 d(e^{-2\Sigma}\lambda)=-e^{-2\Sigma}
       \left(\operatorname{div}_g S+\tfrac12 R_*\,d\Sigma+
                         \tfrac32 b_-\,dD\right).
```

Indeed $`\sum_a b_a\,d\Phi_a=(b_+\,d\Sigma+b_-\,dD)/2`$. Insert $E=S+\lambda g$ and $3b_+=R_*-4\lambda$ into the first identity. The term $`2\lambda\,d\Sigma`$ moves to the left and gives the integrating factor $e^{-2\Sigma}$. Consequently

$$
 S=0,\quad w=0,\quad b_-=0
 \quad\Longleftrightarrow\quad
 E=C e^{2\Sigma}g,\qquad b_0=b_{15}=-\tfrac23 C e^{2\Sigma}
$$

for a constant $C$ on the component. The forward implication uses connectedness. Substitution proves the converse. No division by a field gradient occurs.

What do these three local checks preserve? For the [density](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) $\mu=\det(e)e^{2\Sigma}=\sqrt{\det(\ell_0 e)\det(\ell_{15} e)}$,

$$
 \delta\log\mu=\tfrac12\operatorname{tr}(g^{-1}\delta g)+2\delta\Sigma .
$$

Nine trace-free metric variations, opposite scalar shifts and the common scaling of [§03.27.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03271-what-the-price-at-one-starting-point-measures) span the 11 directions preserving this density among the 12 field coordinates. For the last variation $\delta g=2g$ and $\delta\Sigma=-2$. Substituting the residuals above gives $`\delta W=-C\,\delta\int\mu\,d^4x`$ for **any** compactly supported variation at this field. If $\Sigma$ varies, this extra density also changes the scalar equations. Counting words or conserving their Golden mass does not establish conservation of $\mu$.

**A decisive test.** At any interior point take a unit timelike $u$. Then $C=e^{-2\Sigma}E(u,u)$, so an independent reading $E(u,u)=0$ fixes $C=0$. On an initial spacelike slice with normal $u$, positive spatial metric $\gamma$ and second fundamental form $K$, the [Gauss constraint reading](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) is

$$
 E(u,u)=\tfrac12\left(R_\gamma+(\operatorname{tr}_\gamma K)^2-|K|_\gamma^2\right)
 -\tfrac32\sum_a\left(u(\Phi_a)^2+|\nabla_\gamma\Phi_a|_\gamma^2\right).
$$

It uses no future acceleration. Equivalently, vary $\ell_0$ alone on the same record. Since $\delta\Phi_0=\delta\ell_0/\ell_0$, its limiting signed density for $W$ is

$$
 \frac{3\det(e)}{\ell_0} b_0=-\frac{2\det(e)}{\ell_0}C e^{2\Sigma}.
$$

At fixed gain the price has the opposite sign. After the three conditions have been established, either one-sided unit change whose normalized response tends to zero suffices here. In [Book 08 §08.52](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) the extra branch gives $C=15/16$. At $t=1$ its two sides in the Gauss comparison are $27/16$ and $12/16$, and the scalar density for $W$ is $-15/8$. [The integer check](../05_EXPERIMENTS/CausalIntervals/check_price.py) tests both signs. [Dropping the relative current](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#why-the-relative-current-matters) leaves a function free and one calibration can fail.

A zero total flux of $\nabla\Sigma$ through **all** sides of a compact subregion of positive volume with piecewise smooth boundary also fixes $C$. Integrate $b_+=-4Ce^{2\Sigma}/3$ and apply the divergence theorem. [A chain of overlapping patches](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) passes a zero calibration along if the same value of $e^{-2\Sigma}\lambda$ can be evaluated on each overlap. Appending a word to a clock does not guarantee either boundary condition.

If the whole metric equation is already known there is a shorter argument. For $E=0$, either $b_-=0$ or $w=0$ suffices. In the first case $b_+d\Sigma=0$. On the open set where $b_+\ne0$, $\Sigma$ would be locally constant, contradicting $b_+=\Box_g\Sigma$. In the second case $b_+=0$ and the same argument applies to $b_-dD=0$. The [circle example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) shows what the metric alone misses. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0426-two-wave-equations-from-the-shape-of-a-curve) classifies the possible error and measures it on a regular field curve.

### What survives small errors

For the [stability estimate](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) use smooth fields on a fixed coordinate cube $U$ with uniform bounds on $g,g^{-1},\Phi_a$ and their first derivatives. Use positive component $L^2(d^4x)$ norms, a bounded unit timelike field $u$ and fixed $\rho\in L^2(U)$ with $\rho\ge0$ and integral one. For $`A=\int_U\rho E(u,u)\,d^4x`$, a constant depending only on the cube, the stated bounds and the weight gives

```math
 \|E\|_2+\|b_0\|_2+\|b_{15}\|_2
 \le C_U\big(\|S\|_2+\|R_*\|_2+\|b_-\|_2+|A|\big).
```

To see this, set $q=e^{-2\Sigma}\lambda$, $`\bar q=|U|^{-1}\int_U q\,d^4x`$ and $`\epsilon=\|S\|_2+\|R_*\|_2+\|b_-\|_2`$. The identity for $`dq`$ bounds $`\|dq\|_{H^{-1}}`$ by $C\epsilon$ after moving the derivative of $S$ onto the test function and bounded coefficients. The cube is star-shaped with respect to an interior ball. For $f=q-\bar q$ of zero mean, the [divergence inverse](https://arxiv.org/pdf/1103.3718#page=2) gives $V\in H^1_0(U;\mathbb R^4)$ with coordinate divergence $f$. [Durán, Theorem 3.2](https://arxiv.org/pdf/1103.3718#page=9) and Poincaré's inequality give $`\|V\|_{H^1}\le C\|f\|_2`$. Thus

```math
 \|f\|_2^2=-\langle dq,V\rangle\le C\epsilon\|f\|_2,\qquad
 A=\bar q\int_U\rho e^{2\Sigma}\,d^4x+\int_U\rho\left(S(u,u)+f e^{2\Sigma}\right)d^4x.
```

The second integral is $O(\epsilon)$ by Cauchy–Schwarz. The coefficient of $\bar q$ is at least $`\exp(-2\|\Sigma\|_\infty)`$. This controls the mean and hence $`\lambda`$. Recover $`3b_+=R_*-4\lambda`$ and $2b_a=b_+\pm b_-$ for $a=0,15$ respectively. A point evaluation is not bounded in this norm. A smooth bump of height one supported in a ball of radius $r$ can have $L^2$ norm of order $r^2$.

The estimate concerns smooth interpolants. Weak convergence of derivatives alone can leave an additional stress. For example $k^{-1}\sin(kx)$ vanishes uniformly while the square of its derivative, $(1+\cos(2kx))/2$, has weak limit $1/2$. Control the quadratic terms of both the fields and the connection. [Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0242-which-difference-detects-a-missing-mode) explains the lattice obstruction. The [full test on the family of §07.0](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) separately controls the gain, the lift, every earlier issue and all independent responses. In particular, varying $K=h\omega$ costs a factor $1/h$ relative to a variation in $\omega$. The continuum reduction cannot supply this rate.

## 07.54 What one causal interval can measure

The [event study](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) uses [pair counts in ten directions](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) and three further directions for checks. Combining pairs with triples changes the question. At one centre and along one timelike direction a shrinking family of intervals can test $E(u,u)$, the trace of $E$ and both scalar equations. Under the hypotheses of [§07.53](#one-number-on-each-connected-component) this detects the missing component. The estimator uses no field values at the centre or tips. Each finite interval gives an estimate subject to geometry and sampling errors.

### What a sample must represent

Take a small causal diamond contained in a convex normal neighbourhood of a physical centre $o$. Let the tips lie on a timelike geodesic at proper times $\pm\tau/2$, with future unit tangent $u$ at $o$. Use $N\ge3$ interior events with equal sampling weights for physical volume. Exclude the tips. For each event $i$ count all strict predecessors $p_i$ and successors $q_i$ in the [transitive closure](../05_EXPERIMENTS/CausalIntervals/interval.py#L18-L48). Each triple has exactly one middle and every choice of predecessor and successor gives such a triple. With chains counted once in increasing order, define

$$
 C_2=\sum_i p_i=\sum_i q_i,\quad C_3=\sum_i p_iq_i,\quad
 f_k=C_k/(N)_k,\qquad (N)_k=N(N-1)\cdots(N-k+1).
$$

Use the [order and measure tests in Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) first. A single totally ordered path gives $f_2=1/2$, $f_3=1/6$. The middle measurement below requires $C_3>0$. In [one order on 225 events](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0642-a-test-using-only-the-event-order) of width 25 the pair and triple fractions equal both flat means, yet $f_4=6019/2495102400$ exceeds $1/705600$. A fourth count supplies a further check on the sampling model, subject to fluctuations.

For independent volume-uniform events in a flat four-dimensional diamond, [Roy, Sinha and Surya, (9)](https://arxiv.org/pdf/1212.0631#page=5) gives $\chi_k=6\cdot12^{k-1}/[k(2k-1)!(2k+1)!]$. Thus $\chi_2=1/20$, $\chi_3=1/2100$. In a curved diamond [their (31)–(32)](https://arxiv.org/pdf/1212.0631#page=9) expand Poisson mean counts with coefficients

$$
 \alpha_k=\frac{-4k}{12(4k+2)(4k+6)},\qquad
 \beta_k=\frac{4k}{12(4k+6)} .
$$

Divide the expected count by the $`k`$th power of the expected event count as in [the pair case (53)](https://arxiv.org/pdf/1212.0631#page=13). The intensity cancels, leaving the probability that a specified ordered tuple of independent volume-uniform points forms a chain. Conditioning on $N\ge k$ gives this same probability for $\mathbb E[f_k\mid N]$ because there are $(N)_k$ distinct ordered tuples. Subtract $k$ times the volume coefficients $\alpha_1,\beta_1$. Reversing the metric signature to $(+---)$ changes the sign of $R$ and keeps $\mathrm{Ric}$ with both indices down. Thus the coefficients in $(1-\mathbb E[f_k\mid N]/\chi_k)/\tau^2$ are $\alpha_k-k\alpha_1$ and $k\beta_1-\beta_k$. For observed fractions with errors $o(\tau^2)$ relative to the curved volume probabilities this gives

$$
\begin{aligned}
 d_2&=(1-20f_2)/\tau^2=(2R+6R_{uu})/315+o(1),\\
 d_3&=(1-2100f_3)/\tau^2=(4R+14R_{uu})/315+o(1),\\
 R&=(2205d_2-945d_3)/2+o(1),\qquad
 R_{uu}=-315d_2+315d_3/2+o(1).
\end{aligned}
$$

The coefficient matrix has determinant $4/315^2$. Bounds $\epsilon$ on the absolute errors of both $d_2$ and $d_3$ give bounds $1575\epsilon$ on the induced error in $R$ and $945\epsilon/2$ in $R_{uu}$ before geometric truncation error. A mean count alone gives no such accuracy. To transfer this finite calculation to the [physical family](#the-two-directions-of-the-limit), bound the errors of the actual event sample as the mesh and interval shrink. A match at one resolution gives no such rate. The [26 conformal tests](../05_EXPERIMENTS/CausalIntervals/check_interval.py#L125-L144) check the triple coefficients separately.

### Three averages of the same two fields

Write $\Phi=(\Phi_0,\Phi_{15})$ and let $w_{ji}$ be the weight in row $j$ for event $X_i$. Its sum $Z_j$ is respectively $N,2C_2,C_3$. Form

$$
 m_j=Z_j^{-1}\sum_i w_{ji}\Phi(X_i),\qquad
 v_j=\frac{1}{Z_j\tau^2}\sum_i w_{ji}|\Phi(X_i)-m_j|^2 .
$$

The square sums both field components. The last two columns are moments of unit-duration flat normal coordinates in the rest frame of $u$.

| Index | Event weight | Interpretation | Time square $a_j$ | One spatial square $c_j$ |
|---|---|---|---:|---:|
| 1 | $1$ | Event | $1/60$ | $1/30$ |
| 2 | $p_i+q_i$ | Uniform choice of an endpoint of a strict pair | $17/420$ | $2/105$ |
| 3 | $p_iq_i$ | Middle of a strict triple | $1/84$ | $1/63$ |

For the table put $X=(t,\mathbf x)$, $`r=\|\mathbf x\|<1/2-|t|`$ and $F_\pm=((1/2\mp t)^2-r^2)^2$. These are the future and past subinterval volumes divided by the full volume $\pi/24$. Average $1,(F_++F_-)/2,F_+F_-$ against **normalized** flat volume. Their means are $1,1/20,1/2100$. For each weighted moment integrate $t^2$ or $r^2/3$ with radial element $`4\pi r^2\,dr\,dt`$ and divide by the corresponding weighted volume. [The exact calculation](../05_EXPERIMENTS/CausalIntervals/check_interval.py#L85-L94) also gives the directed first moment below.

In normal coordinates divided by $\tau$, assume the three sampling laws have first moments $o(\tau)$ and second moments equal to the table up to $o(1)$, with mixed entries $o(1)$. For a smooth small physical diamond, the metric in those coordinates differs from its central value by $O(\tau^2)$. The volume factors differ by that order and the coordinate light speeds lie between $1-C\tau^2$ and $1+C\tau^2$. The two flat cones bound the local future sets by integration along a causal curve and by the straight segment in the narrower cone. The volume of the difference on a bounded scaled box is $O(\tau^2)$. Apply the same estimate to each of the finitely many relations in a pair or triple. Thus the integrals differ from the symmetric flat ones by $O(\tau^2)$ for bounded integrands. A dependent record has to meet the moment and count bounds separately.

Let $H_a=\nabla^2\Phi_a$. The first-order contribution to each mean is $`\tau\,o(\tau)`$. At the physical centre $o$ the spatial trace of $H_a$ in the rest frame is $H_a(u,u)-b_a$. Similarly the spatial sum of squared derivatives is $J_{uu}-\operatorname{tr}_g J$. Taylor expansion gives

$$
 \begin{aligned}
 (m_j)_a &=\Phi_a(o)+\tfrac12\tau^2
      [(a_j+c_j)H_a(u,u)-c_j b_a]+o(\tau^2),\\
 v_j &=(a_j+c_j)J(u,u)-c_j\operatorname{tr}_gJ+o(1).
 \end{aligned}
$$

Using each variance's own mean subtracts a squared displacement $O(\tau^4)$ before division by $\tau^2$. For the means, the coefficients $(-1050,735,315)$ sum to zero, annihilate $(a_j+c_j)_j$ and have dot product $16$ with $(-c_j)_j$. For the variances, the first two rows give the matrix with rows $(1/20,-1/30)$ and $(25/420,-8/420)$. Hence

$$
 \begin{aligned}
 (b_0,b_{15})&=\frac{-1050m_1+735m_2+315m_3}{8\tau^2}+o(1),\\
 J_{uu}&=(-240v_1+420v_2)/13+o(1),\\
 \operatorname{tr}_g J&=(-750v_1+630v_2)/13+o(1).
 \end{aligned}
$$

A constant shift of either field cancels exactly. A common absolute error bound $\epsilon$ on the three means can still contribute up to $525\epsilon/(2\tau^2)$ to each recovered wave component. The geometry of the interval also matters. The earlier mean-minus-centre test subtracts a field value. If the midpoint error is of order $\tau^2$ it can survive that division. On the [straight history](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), using the coordinate midpoint instead of the geodesic one gives [the spurious second component](../90_ARCHIVE/d0_closure_2026_12_22/d0_research_checks.py#L238-L284) $2\sqrt2/3$ in place of zero.

### One absolute comparison

Since $g(u,u)=1$, form $`\lambda=(-R+3\operatorname{tr}_gJ)/4`$ and $`E_{uu}=R_{uu}-R/2-3(J_{uu}-\operatorname{tr}_g J/2)`$. The combination $`3E_{uu}-10\lambda`$ uses curvature only through $R+3R_{uu}$ and matter through $-9J_{uu}-3\operatorname{tr}_gJ$. This yields a comparison using only events and pairs,

$$
 B=\tfrac{315}2 d_2+(4410v_1-5670v_2)/13
     =3S(u,u)-7\lambda+o(1).
$$

For a second algebraic check on the same data use

$$
 L=\frac{\sum_{i\prec j}(\Phi(X_j)-\Phi(X_i))}{N(N-1)}
   =\frac{\sum_i(p_i-q_i)\Phi(X_i)}{N(N-1)} .
$$

In the flat ordered pair the three future-directed increments from tip to tip are exchangeable. Permuting them preserves their sum, the cone constraints and the integration measure. Their mean is $u/3$ at unit duration. Multiplying by the pair fraction $1/20$ gives $L/\tau=\partial_u\Phi/60+o(1)$ under the corresponding first moment bound. Thus $`3600\,|L|^2/\tau^2`$ estimates $J_{uu}$, and another expression for the same limit is $`315d_2/2+90v_1-48600\,|L|^2/\tau^2`$.

On the family of [§07.53](#0753-which-equation-is-missing) the limit is $-7Ce^{2\Sigma}$. A **single shrinking family** at one point with $B\to0$ then fixes $C=0$ throughout the component. Without the nine projections a zero of $B$ alone permits cancellation between $S$ and $\lambda$. [The tests](../05_EXPERIMENTS/CausalIntervals/README.md) target $-105/16$ on the extra expanding solution. On the admitted family the [first-return test](#reading-the-field-test-directly-from-the-record) makes the normalized response vanish. A measurement on another apparatus tests that conclusion on its own data.

**Try the [five-event input](../05_EXPERIMENTS/CausalIntervals/README.md).** The program [`interval.py`](../05_EXPERIMENTS/CausalIntervals/interval.py#L61-L113) returns $f_2=9/20$, $f_3=7/60$. The two balance estimates are $-79310/13$ and $-179766$. Their different finite values illustrate the role of the sampling conditions. This example tests the input format. Even for the pair formulas the current program expects a triple because it computes all estimates together.

### Compare a pair count directly to the price

Use the rest frame at one point with $e=I$ there. Let $d$ be the signed limiting density of the $`e^0{}_0`$ variation of $`W`$, before the sign reversal in the price. A unit change of that component gives $`\delta g_{00}=2`$ and zero for the other components. Thus $d=-E_{00}$. Let $I$ be the limit of $(I^{(0)}_x-I^{(15)}_x)/h^4$ and now let $B$ denote the **limit** of the pair estimate. Combining it with [the independent clock readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) gives

$$
 \begin{aligned}
 S_{00}&=(B-7d)/10,\qquad \lambda=(-B-3d)/10,\\
 b_0&=(-2w-4\lambda+I)/6,\qquad
 b_{15}=(-2w-4\lambda-I)/6 .
 \end{aligned}
$$

Indeed $B=3S_{00}-7\lambda$, $d=-S_{00}-\lambda$ and $I=3b_-$. The determinant of the first two equations in $(S_{00},\lambda)$ is $-10$. Use $3b_+=-2w-4\lambda$ for the remaining pair. Neither the triple count nor either individual scalar variation enters these formulas, so they can serve as checks. On the reduced family of [§07.53](#0753-which-equation-is-missing) the three determinations must satisfy

```math
 B=7d=\tfrac72\ell_0\,\partial_{\ell_0}W\big|_{\rm density}
   =-7C e^{2\Sigma}.
```

For $C\ne0$, $|d|$ stays separated from zero at this point. With $n=4^j$, $T=n^{12}\sqrt n$ and $N_D=(n/16)^4$ the [specified order at the old address](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first) tolerates only $9/(8\sqrt n)$. If both old readings must succeed at the same physical point along this sequence, even for one chosen side of the temporal comparison, then $C=0$. This step uses a regular lift, the same gain on both settings and negligible other price changes at the normalized scale. It presupposes all three reduced conditions throughout the component. A free permutation could move the failure away from that address. If $S$ is unknown a single address cannot replace the other field equations.

The [joint test](../05_EXPERIMENTS/CausalIntervals/check_price.py) compares the two procedures on four smooth backgrounds. The interval integrals use quadratic profiles matching the volume density and fields through order two at the centre. For the extra branch the largest crossed error at $n=256$ is about $0.000130$. The separate [4,440 signed comparisons](../05_EXPERIMENTS/CausalIntervals/README.md) use five profiles, six levels and $T=n^{12}$. They check agreement of integer implementations at that width. On an actual record the events and the price must refer to the same preparation with an independently fixed clock and scale.

### Which readings fail on the same mesh?

For $n=1024$, $T=n^{12}\sqrt n$ and $N_D=(n/16)^4$ the tolerance for [the first return](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#reading-the-response-from-the-first-return) is $\Delta_n=9/256$. Use both signs of all 74 changes in the [five preparations](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). The four homogeneous centres have $e=I$. The transverse test uses its actual diagonal coframe at $(x,y)=(1/5,-1/7)$. The table records how many interior marks are reached for **each** sign in the paired order. All other rows are within the bound.

| Preparation | Temporal column | Each spatial diagonal | $\ell_0$ | $\ell_{15}$ |
|---|---:|---:|---:|---:|
| Straight field trajectory | 0 | 0 | 0 | 0 |
| Two transverse gradients | 0 | 0 | 0 | 0 |
| Circular field trajectory | 0 | 0 | 18 | 22 |
| $a=\sqrt t$ without fields | 21 | 7 | 0 | 0 |
| $a=t^{3/4}$ with $C=15/16$ | 26 | 26 | 53 | 53 |

If $J>0$ marks are reached, the response magnitude $|x|$ satisfies $J\Delta_n<|x|\le(J+1)\Delta_n$. Thus on the last row the temporal lower and upper bounds are $26\cdot9/256$ and $27\cdot9/256$. For each scalar they are $53\cdot9/256$ and $54\cdot9/256$. These bounds follow from the returned letters. Recovering the sign uses the earlier polarity. Both signs of six coordinates fail even though the relative current vanishes and the scale response has magnitude below $6\cdot10^{-8}$.

**Replay at the table's revision.** In a checkout of [`8b224f24b`](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md) run `python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py --receipts`. The [ordered search](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/receipts.py#L21-L75) and [integer counts](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_price.py#L416-L454) agree. In zero-based numbering the two scales move from study rows 16 and 17 to clock rows 64 and 65. Of $5\cdot74\cdot2=740$ responses, 24 exceed the tolerance. The other 716 have only a bound from the first return.

The first two rows give bounds at this mesh. Exact zeros cannot be inferred from an unchanged letter. The circular trajectory shows why testing only the metric would miss a failed field equation. The fourth row shows why testing only the two fields would miss a metric error.

### Nine directions and four checks

With a common frame use the six boosts $(5/4,\pm 3\mathbf e_i/4)$ and the three $(9/7,4(\mathbf e_i+\mathbf e_j)/7)$ for $1\le i<j\le3$. Their squared norms are $(25-9)/16$ and $(81-32)/49$. Write $d_{\pm i},d_{ij}$ for their $E_{uu}$ estimates and take a tenth scalar datum, the trace $4\lambda$ from the first boost using triples. In the limit,

$$
 \begin{aligned}
 E_{00}&=(36\lambda+8\sum_i(d_{+i}+d_{-i}))/84,\\
 E_{0i}&=4(d_{+i}-d_{-i})/15,\qquad
 E_{ii}=(8(d_{+i}+d_{-i})-25E_{00})/9,\\
 32E_{ij}&=49d_{ij}-81E_{00}-72(E_{0i}+E_{0j})-16(E_{ii}+E_{jj}).
 \end{aligned}
$$

For example, $8(d_{+i}+d_{-i})=25E_{00}+9E_{ii}$. Sum over $i$ and use $\sum_i E_{ii}=E_{00}-4\lambda$ to obtain the first line. The differences give $E_{0i}$, then the mixed boosts fix $E_{ij}$. [`interval.py --directions`](../05_EXPERIMENTS/CausalIntervals/interval.py#L120-L147) lists the nine boosts in fit order. Of the [original thirteen directions](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), indices 0, 10, 11 and 12 are held out of this fit. Compare the trace and both wave components across directions too. Events can be shared, so the checks need not be statistically independent. If triples are too noisy, the original ten-direction calculation using pairs and three further checks still needs the [central field readings](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) for its matter estimates.

## 07.55 Testing the field equations on the same events

Choose the test from the available observations. The [field equations in §07.53](#0753-which-equation-is-missing) refer to one frame, one pair of fields and the same centre. A synthetic interval or a clock computed from a fitted metric can check an identity. A physical test needs its own observations and calibration. For each comparison below, use the same fields and physical units as the price test.

| Available observations | What they test |
|---|---|
| Event order and a duration | [Four-chain consistency](#the-event-test-comes-first) before interpreting curvature |
| Pairs, fields and measured central field values in ten directions | [The metric and two scalar equations](#ten-fitted-directions-and-three-independent-checks) with three additional checks |
| Spatial volume and area | [The geometric part of the energy](#check-the-same-energy-with-a-spatial-boundary) |
| Two squared proper times per event, fields and volume weights | [Energy, trace and both waves](#two-clock-readings-per-event) in one direction |

### The event test comes first

Use the [order test in Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0642-a-test-using-only-the-event-order) before estimating curvature. For $N\ge4$ each strict four-chain has a unique central pair, so $C_4=\sum_{i\prec j}p_i q_j$. Put $f_4=C_4/(N)_4$ and $d_4=(1-705600 f_4)/\tau^2$. With [the same normalization](#what-a-sample-must-represent) and errors $o(\tau^2)$ on all three fractions, substituting $k=4$ in the [small-diamond expansion](https://arxiv.org/pdf/1212.0631#page=9) gives

$$
 d_4=(28R+108R_{uu})/1485+o(1),\qquad 70d_2-84d_3+33d_4=o(1).
$$

The second equation eliminates **both** curvatures. Test the combination before division, $70(1-20f_2)-84(1-2100f_3)+33(1-705600f_4)$. It must be $o(\tau^2)$ and its numerator can be computed even without a calibrated duration. On the 225-event example the first two terms vanish. The last gives $-191180/8251$. A single noisy interval cannot establish the limiting rate.

An [independent integration](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_interval.py#L181-L209) fixes the second event $X$ in a four-chain. The first lies in its past interval. The last two form an ordered pair in its future interval. With the [fractions](#three-averages-of-the-same-two-fields) $`F_\pm`$, the weight is $F_-F_+^2/20$. Its mean is $1/705600$. For an ordered pair in the unit flat diamond, the conditional mean of the second event given the first is halfway from the first to the future tip. Thus the cross moments are the averages of $20 F_+t(t+1/2)/2$ and $20 F_+r^2/6$, respectively $-3/140$ for time and $1/105$ for one spatial coordinate. These terms enter the product of four volume densities. For a quadratic conformal density rotational symmetry leaves only the temporal and spatial traces of the quadratic part and the two corresponding squares of the linear part. The test checks those four coefficients separately.

### Ten fitted directions and three independent checks

In the [ten-direction construction](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), start with the rest direction, then the [nine boosts](#nine-directions-and-four-checks). Keep the last three directions outside the fit. These checks are independent of the fitting equations but can share events with them. For each direction measure the field values $\Phi_c$ at the geodesic centre separately. Average over the interior events with the volume law of [§07.54](#0754-what-one-causal-interval-can-measure) to obtain

$$
 P=315d_2/2,\qquad D=\langle|\Phi-\Phi_c|^2\rangle/\tau^2,\qquad
 A_a=\langle\Phi_a-\Phi_{a,c}\rangle/\tau^2 .
$$

Here $D$ denotes the quadratic reading, distinct from the field difference in [§07.53](#0753-which-equation-is-missing). At leading order each value is a contraction with $u\otimes u$. The [flat second moments](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) give tensors $`D=J/20-g\operatorname{tr}_gJ/30`$ and $`A_a=\nabla^2\Phi_a/40-g b_a/60`$. The pair tensor is $`P=3\operatorname{Ric}+g R`$. Use the [ordered columns](../90_ARCHIVE/d0_closure_2026_12_22/d0_research_checks.py#L57-L87) $`01,02,03,12,13,23,00,11,22,33`$ in the matrix with entries $`2u^i u^j`$ for $`i<j`$ and $`(u^i)^2`$ on the diagonal. Its determinant is $`2460375/941192`$. Let $`M`$ be its inverse and $`e_\eta`$ the column of metric entries of $\eta$ in that order. The trace row is

$$
 L=e_\eta^\top M=(28/3,-8/9,-8/9,-8/9,-8/9,-8/9,-8/9,0,0,0).
$$

For the [direct field test](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), let bold symbols on the right denote columns of ten measured values. The column of independent components of $E$ and the scalar residuals are given in the limit by

$$
 \mathbf E=(M/3-5e_\eta L/42)\mathbf P+(-60M+6e_\eta L)\mathbf D,\qquad b_a=-24L\mathbf A_a .
$$

Indeed the traces of the three tensors $P,D,A_a$ are $7R$, $-\operatorname{tr}_g J/12$ and $-b_a/24$. Thus $G=P/3-5g\operatorname{tr}_g P/42$ and $3(J-g\operatorname{tr}_g J/2)=60D-6g\operatorname{tr}_g D$. Take the absolute row sums **after** [composing the maps](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_interval.py#L125-L156) to obtain

| Entry of $E$ | Error multiplier for $P$ | Error multiplier for $D$ |
|---|---:|---:|
| $00$ | $89/63$ | $36$ |
| $0i$ | $8/45$ | $32$ |
| $ii$ | $187/189$ | $228$ |
| $ij$, $0<i<j$ | $188/135$ | $752/3$ |

For independently variable componentwise errors bounded by $\epsilon_P,\epsilon_D$, multiply the two entries by the respective bounds and add. Each row is sharp in that model by choosing input signs to match its coefficients. The wave multiplier is $24(28/3+6\cdot8/9)=352$. Include sampling and centring errors in the normalized inputs. With coordinate endpoints $\pm Tu/2$, the geodesic equation gives the coordinate shift $T^2\Gamma(u,u)/8+o(T^2)$ of the true midpoint. A field error of that order survives division by $\tau^2$ when $\tau/T\to1$, as in the [straight-field test](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).

### Check the same energy with a spatial boundary

Form a small spatial ball by exponentiating the plane orthogonal to $u$ at the event. Let $r$ be the radius of a Euclidean ball of **the same volume** and $\delta A=A_{\rm physical}-4\pi r^2$. In four spacetime dimensions [Jacobson, (5)–(7)](https://arxiv.org/pdf/1505.04753#page=2) gives $G_{uu}=-15\delta A/(4\pi r^4)+o(1)$. As $r,\tau\to0$ at the same centre, with area error $o(r^4)$ and the accuracy of [§07.54](#0754-what-one-causal-interval-can-measure),

$$
 \frac{\delta A}{\pi r^4}+21(5d_3-11d_2)=o(1),\qquad
 E_{uu}=-\frac{15\delta A}{4\pi r^4}-\frac{405v_1+315v_2}{13}+o(1).
$$

The first identity uses $G_{uu}=R_{uu}-R/2=315(5d_3-11d_2)/4+o(1)$. The second uses $3(J_{uu}-\operatorname{tr}_g J/2)=(405v_1+315v_2)/13+o(1)$ from [the two field variances](#three-averages-of-the-same-two-fields). Fix the area and volume units independently of the field equation. A [balance law](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) between energy and entropy needs separate physical evidence.

**[Equal volume versus equal radius.](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_interval.py#L212-L231)** In a spatially flat expanding metric with $a(1)=1$ and $H=\dot a(1)$, a radial spacelike geodesic of length $s$ starts with $t'(0)=0$, $t''(0)=-H$ and has $a(t)^2 x'=1$. Then $a(t)=1-H^2s^2/2+O(s^4)$ and $x=s+H^2s^3/3+O(s^5)$. The areal radius is $a(t)x=s-H^2s^3/6+O(s^5)$. Integrating its squared value against $`4\pi\,ds`$ gives

$$
 \frac{4\pi r^3}{3}=4\pi\left(\frac{s^3}{3}-\frac{H^2s^5}{15}\right)+O(s^7),\qquad
 r=s-H^2s^3/15+O(s^5).
$$

This yields $\delta A=-4\pi H^2s^4/5+O(s^6)$ and recovers $3H^2$. Using $4\pi s^2$ as the reference area gives $5H^2$. An intrinsic ball on the flat constant-time slice has zero area deficit.

### Two clock readings per event

There is a shorter test when clocks supply more than the order in [§07.54](#0754-what-one-causal-interval-can-measure). It uses the same physical volume and fields. For each event record the **squared geodesic proper times** $a$ from the past tip and $b$ to the future tip in a common unit. A route with waiting time can give a different reading. See [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#sampling-two-clock-readings) for the accuracy needed to use a sample.

Take a volume average $\langle\cdot\rangle$ in the diamond. For calibrated cells weight each event by its positive volume. Require $\mu>0$. Here $L$ sets a time scale, separate from the trace row above. Set

$$
 \begin{aligned}
 s&=(a+b)/2,& \mu&=\langle s\rangle,& L^2&=6\mu,\\
 x&=1-\frac{5\langle a^2+b^2\rangle}{18\mu^2},&
 y&=\frac{5\langle ab\rangle}{3\mu^2}-1 .
 \end{aligned}
$$

Multiply the volume weights by $1$ and $s$ in turn. Let $m_0,m_1$ be the two vector means of $\Phi$ and $V_0,V_1$ the corresponding mean squared deviations, summed over both fields. Divide each weighted sum by its own mass. Keep these variances in their original units, before division by $L^2$.

**One pass suffices to compute the statistics.** [The implementation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/interval.py#L274-L314) accumulates the two masses, field sums and squares, and the volume-weighted sums of $a^2+b^2$ and $ab$. For a smooth centre and $\tau\to0$ the volume integrals give

$$
 \begin{aligned}
 E(u,u)&=\frac{60}{L^2}(15x-3y-V_1)+o(1),\\
 \lambda&=\frac{90}{L^2}(3x-2y+V_1-V_0)+o(1),\\
 (\Box_g\Phi_0,\Box_g\Phi_{15})&=\frac{240}{L^2}(m_1-m_0)+o(1).
 \end{aligned}
$$

These formulas need no event graph, field at the centre or separately supplied tip separation. For sampled data a sufficient accuracy is $o(\tau^2)$ in $x,y,V_0,V_1,m_1-m_0$ and $o(1)$ relative error in $L^2$ compared with their volume values. Individual finite samples need their own error bounds. On the [reduced family](#one-number-on-each-connected-component), $60(15x-3y-V_1)/L^2$ tends to $C e^{2\Sigma}$. Its negative is the limiting temporal density $d$ for $W$ in [§07.54](#0754-what-one-causal-interval-can-measure). The numerator alone tends to zero even on the extra branch. Multiplying both squared times by the same fixed $c>0$ multiplies $L^2$ by $c$ and divides each estimate by $c$. Two different factors can change $x$ and $y$ themselves.

### Where the constants come from

Use the same $(+---)$ convention as in [§07.54](#0754-what-one-causal-interval-can-measure). Work in normal coordinates at the past tip, rescaled by $\tau$. The future tip is $(1,\mathbf 0)$ and $X=(t,\mathbf z)$, $r=|\mathbf z|$. Put $A=t^2-r^2$, $B=(1-t)^2-r^2$ and $U=\operatorname{Ric}(u,u)$ with $u$ parallel along the central geodesic. Compare [Gibbons and Solodukhin, (5)–(8)](https://arxiv.org/pdf/hep-th/0703098#page=3), where a timelike tangent has negative norm squared. In our signature $a,b$ are positive for timelike separation and each is **twice** [Synge's world function](https://arxiv.org/pdf/1204.0794#page=7) computed with our metric. The following calculation weights individual events.

With the curvature at the past tip we have

$$
 \begin{aligned}
 a/\tau^2&=A,&
 b/\tau^2&=B-\tfrac{\tau^2}{3}R_{i0j0}z^iz^j+O(\tau^3),\\
 dV/\tau^4&=\left(1-\tfrac{\tau^2}{6}\operatorname{Ric}(X,X)+O(\tau^3)\right)d^4X .
 \end{aligned}
$$

The radial geodesic from the past tip is straight. For the other segment insert the normal metric expansion on the straight line to the future tip. The quadratic curvature term is constant there by antisymmetry. The first variation of the flat energy with fixed endpoints vanishes, so a deflection of order $\tau^2$ in the rescaled coordinates contributes only at higher order. In the angular average $z^iz^j$ becomes $r^2\delta^{ij}/3$. Since $\sum_i R_{i0i0}=-U$, the curvature correction to $B$ averages to $\tau^2Ur^2/9$.

For a flat average $`[\,\cdot\,]`$ over $0<t<1$, $0<r<\min(t,1-t)$ use $`96r^2\,dr\,dt`$ after angular averaging. In the table $T=[ft^2]/[f]$, $D=[fr^2]/(3[f])$. The last column is the additional coefficient of $U\tau^2$ in the integral divided by $[f]$.

| Flat weight $f$ | $[f]$ | $T$ | $D$ | Boundary or clock |
|---|---:|---:|---:|---:|
| $1$ | $1$ | $4/15$ | $1/30$ | $1/12$ |
| $A$ | $1/6$ | $3/8$ | $1/40$ | $1/10$ |
| $A^2$ | $1/20$ | $16/35$ | $2/105$ | $1/9$ |
| $AB$ | $1/60$ | $37/140$ | $3/140$ | $1/12$ |

For $f=A^k$ with $k=0,1,2$, the future cone $B=0$ has radial derivative $-2(1-t)$ for $t>1/2$. The mean displacement is therefore $\tau^2 U(1-t)/18$. Since $A=2t-1$ there, the coefficient in the last column is

```math
 \frac{16}{3[f]}\int_{1/2}^{1}(1-t)^3(2t-1)^k\,dt .
```

Moving the intersection of the cones gives no first variation because the two radii agree there. For $AB$ the integrand vanishes on the cone. The change inside gives $[Ar^2]/(9[AB])$. The volume element adds $(DR-(T+D)U)/6$ in each row. For example, at weight one the total is $R/180-U/20+U/12=R/180+U/30$. Divide by the actual volume, subtracting that coefficient. Reversing the two tips gives the same second-order coefficients. Transporting the curvature to the centre costs $O(\tau^3)$ in these equations. [Exact integration](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_clocks.py#L48-L75) gives

$$
 \begin{aligned}
 6\mu/\tau^2 &=1-\tau^2 R/720+O(\tau^3),\\
 10\langle a^2+b^2\rangle/\tau^4 &=1-\tau^2(R/420+U/630)+O(\tau^3),\\
 60\langle ab\rangle/\tau^4 &=1+\tau^2(-R/504+U/420)+O(\tau^3).
 \end{aligned}
$$

Expanding the denominators gives $2520x/L^2\to4U-R$ and $1260y/L^2\to R+3U$. Hence $U=(360x+180y)/L^2+o(1)$ and $R=(720y-1080x)/L^2+o(1)$. At the midpoint the flat time and single spatial second moments are $(1/60,1/30)$ for the ordinary average and $(1/40,1/40)$ for the $s$ average. The latter follows from $[s/\tau^2]=1/6$ and $[(s/\tau^2)(t-1/2)^2]=[(s/\tau^2)(z^1)^2]=1/240$ in flat space. In midpoint normal coordinates the metric, cone and dimensionless weights first change at order $\tau^2$. Normalization cancels the constant field and reflection kills the flat linear term. The coefficient of $H_a(u,u)$ is $1/40$ in both means. The wave coefficient changes from $-1/60$ to $-1/80$, leaving $m_1-m_0=\tau^2\Box_g\Phi/240+O(\tau^3)$. For $J=\sum_a d\Phi_a\otimes d\Phi_a$,

$$
 L^2J_{uu}=80V_1-60V_0+O(\tau^3),\qquad
 L^2\operatorname{tr}_g J=120(V_1-V_0)+O(\tau^3).
$$

In particular $3(J_{uu}-\operatorname{tr}_g J/2)=60V_1/L^2+o(1)$. Substitute into $`E=G-3(J-g\,\operatorname{tr}_gJ/2)`$ and use $\lambda=(-R+3\operatorname{tr}_gJ)/4$. The [nine directions plus one trace](#nine-directions-and-four-checks) still recover the tensor.

### Comparing one issued record with its price

If the actual durations are unavailable, the regular lift itself gives a **geometric prediction**. This comparison checks whether the price and the indicated metric give the same source. It cannot establish how physical influences travel between events.

Use the four [issued columns and both scales](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#four-holder-record-structure) on the same mesh as the price. Form $g_h=e_h^\top\eta e_h$, $\Phi_{a,h}=\log\ell_{a,h}$ and give each cell weight $h^4|\det e_h|$. If only the four forward displacements of (Sk21) are available, divide by $h$. The result averages a column and its transported neighbour, differing from the central column by $O(h)$ for a regular lift with bounded $\omega$ and smooth positive scales. Count each physical cell once, including when it has several encodings.

Suppose the fields approach a regular $C^3$ field with uniform error $O(h)$ on a fixed interior patch and with the inverse metric bounded. Around the price reading $c$ choose tips $c\pm\rho u/2$ in a time-oriented chart with timelike time covector. Here $u$ is unit timelike at $c$. The geodesic midpoint differs from $c$ by $O(\rho^2)$ and $\tau/\rho\to1$. For a segment within $O(\rho)$ of $c$ from $z$ to $z+d$ let $m=z+d/2$ and $A=\Gamma_c(d,d)$, using the Levi-Civita coefficients of the smooth metric. For $|d|=O(\rho)$ approximate the signed squared interval by

$$
 \mathcal S(z,z+d)=
  \tfrac16(g_z+4g_m+g_{z+d})(d,d)-\tfrac1{12}g_c(A,A).
$$

To see the correction, parametrize the straight segment by $m+td$, $|t|\le1/2$. Simpson integration of its metric energy has error $O(\rho^5)$. The geodesic equation with fixed endpoints adds $\delta(t)=A(1/4-t^2)/2+O(\rho^3)$ in $C^1$. Integrating by parts, the first change in energy is $-2\int g_c(A,\delta)=-g_c(A,A)/6+O(\rho^5)$. The velocity square adds $g_c(A,A)/12+O(\rho^5)$. The sum gives the stated formula even close to a null direction.

Estimate the first derivatives at $c$ by centred differences over distance $\rho$ using the nearest available metric values. Taylor truncation contributes $O(\rho^2)$ and the grid error contributes $O(h/\rho)$ to $\Gamma_c$. In the quadratic correction this latter error is multiplied by $O(\rho^4)$. The leading term has error $O(h\rho^2)$ from the metric. Thus the absolute errors in squared intervals are $O(\rho^5+h\rho^2)$ for $h/\rho\to0$. In a box containing the diamond, keep the cells between the tip times with both squared intervals positive.

After rescaling by $\rho$ the uncertain part of a cone has relative volume $O(\rho^3+h)$. Indeed at fixed time the squared interval has radial derivative of order $r$ near the cone, while the volume factor is $r^2$. Equivalently one can integrate a strip of width $O(\rho^3+h)$ in $r^2$ in normal coordinates at its tip. Grid cells straddling the boundary contribute $O(h/\rho)$ more. The same bound controls ordinary quadrature of the smooth scaled moments. Their limiting denominators are nonzero. After division by $L^2$ the total error in the three estimates is

$$
                  O(\rho+h/\rho^3).
$$

Require $\rho\to0$ and $h=o(\rho^3)$. For example $\rho=h^{1/4}$ makes both displayed terms of order $h^{1/4}$. This geometric estimate uses no field equation. Matching the price also requires [regularity of the issued derivatives](#can-the-same-record-be-used-on-every-finer-grid) and the stationary internal section. Then [§03.27](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity) gives the limiting temporal density $-E(u,u)$ for $W$ in the aligned frame and the scalar densities $3\Box_g\Phi_a/\ell_a$ per unit volume. Compare each sign before averaging and include the actual gain. On the extra branch the energy stays away from zero while the first-return tolerance $9/(8\sqrt n)$ vanishes. This rules out any fixed nonzero limiting response. Certifying acceptance at a given resolution needs a quantitative error smaller than the available margin.

In [the joint calculation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_clocks.py#L246-L292) the homogeneous profiles allow radial integration. Take $n=m^4$, $\rho=1/m$, $m=8,16,\ldots,256$ doubling each time. [One route](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_clocks.py#L189-L243) reads interpolated columns and fields on the issued grid. Here the values are rounded to $h^6$, so a centred difference over one mesh step suffices. [The other](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_clocks.py#L140-L186) solves the geodesic boundary problem in conformal time. The program compares all $4\cdot6\cdot74\cdot2=3552$ signed responses separately to each prediction.

At $\rho=1/256$ on the extra branch the two energy readings are $0.93750259$ and $0.93750161$. The temporal row for $W$ is negative. The program displays the negative of the two sides' mean, $+0.93750000$, in the price convention. Omitting the bending term gives $-2.64844$. Omitting the metric volume gives $-17.62502$ in cosmic time and $-27.18752$ in conformal time. The [data format](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md) distinguishes the two clock readings from the order measurement.

## 07.56 Five geodesics for energy, seven for curvature

For the issued record use [the two legs already present in each square](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return). Here is a different experiment for an observer with access to elapsed times. It dispenses with event counting and volume calibration. It requires control of **which geodesics** the clocks follow.

In a convex normal neighbourhood of a point $o$, take a rest frame for $g_o=\eta$ and the future unit tangents

```math
 v_0=(1,0,0,0),\qquad v_1,\ldots,v_4=(2,x,y,xy),\quad x,y\in\{1,-1\}.
```

Use the order $(+,+),(+,-),(-,+),(-,-)$. For $i<j$ let $D_{ij}(t)$ be the **squared** proper time on the direct timelike geodesic from $\exp_o(-t v_i)$ to $\exp_o(t v_j)$, for small positive $t$. The broken path through $o$ would take exactly $2t$ and lose the signal. Use the same rays at $t=r$ and $t=r/2$. See [Brewin, §9](https://arxiv.org/pdf/0903.2087#page=11) for the length expansion and [Puetzfeld, Obukhov and Lämmerzahl](https://arxiv.org/pdf/1805.10673) for a different clock experiment using a reference frame.

**Eliminate the quadratic term.** In the convention of [§07.55](#0755-testing-the-field-equations-on-the-same-events) put $K_{ij}=R(v_i,v_j,v_i,v_j)$. In normal coordinates the straight segment has displacement $t(v_i+v_j)$. The quadratic metric correction along it is constant after contraction, by antisymmetry. Bending first changes its energy at order $t^6$ since the displacement of the curve is $O(t^3)$ and the flat segment is stationary. Thus

$$
 \begin{aligned}
 D_{ij}(t)&=2t^2(1+g(v_i,v_j))-\tfrac13 t^4 K_{ij}+O(t^5),\\
 K_{ij}&=\frac{4}{r^4}\big[4D_{ij}(r/2)-D_{ij}(r)\big]+O(r),\\
 g(v_i,v_j)&=\frac{16D_{ij}(r/2)-D_{ij}(r)}{6r^2}-1+O(r^3).
 \end{aligned}
$$

The last two lines use different combinations of the same readings. A term $a_5 t^5$ in $D_{ij}$ contributes $-7a_5r/2$ to the estimate of $K_{ij}$ and $-a_5 r^3/12$ to the check of the Gram matrix. In a smooth metric averaging the two assignments of the past and future rays cancels this odd term by reflection. An absolute error at most $\delta$ in each squared time changes the curvature estimate by at most $20\delta/r^4$. Thus $\delta=o(r^4)$ suffices without assuming cancellations. [Coherent errors](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#when-no-volume-sample-is-available) can survive both the Gram check and the extra chord below.

**Contract before solving for components.** With $w_0=5$ and $w_i=-1/4$ for $1\le i\le4$,

$$
 \sum_{i=0}^4 w_i v_i v_i^\top=\eta^{-1}.
$$

The four spatial sign vectors sum to zero and their outer products sum to $4I_3$. Consequently $U=\operatorname{Ric}(v_0,v_0)=\sum_{j=1}^4 w_jK_{0j}$ and $R=2\sum_{i<j\le4} w_iw_j K_{ij}$. For the two-component field $F_i(t)=\Phi(\exp_o(t v_i))$ use

$$
 q_i=\frac{F_i(r)-F_i(-r)}{2r},\qquad
 H_i=\frac{4[F_i(r)+F_i(-r)-F_i(r/2)-F_i(-r/2)]}{3r^2}.
$$

Then $q_i\to d\Phi(v_i)$ and $H_i\to\nabla^2\Phi(v_i,v_i)$ since the central curve is geodesic. For smooth fields the leading Taylor errors are $r^2 F_i'''(0)/6$ and $5r^2 F_i^{(4)}(0)/48$. Field errors $o(r^2)$ suffice for both limits. Let $j=\sum_{i=0}^4 w_i |q_i|^2$. With $U,R$ estimated from the chord data,

$$
 \begin{aligned}
 E_{00}&=U-R/2-3(|q_0|^2-j/2)+o(1),\\
 \lambda&=(3j-R)/4+o(1),\qquad
 \Box_g\Phi=\sum_{i=0}^4 w_iH_i+o(1).
 \end{aligned}
$$

At each outer radius [the reader](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/geodesics.py#L64-L104) takes ten chords with squared times in order $(r,r/2)$ and five field histories with pairs in order $(-r,-r/2,r/2,r)$. These twenty squared times and twenty field pairs give the energy, trace and two wave estimates without a sample at $o$. Under [the reduced equations of §07.53](#one-number-on-each-connected-component) the limiting $E_{00}$ vanishes exactly when $C=0$. Its numerical conversion $C=e^{-2\Sigma(o)} E_{00}$ also needs the field normalization. Take the limit of the nearby field values in the chosen normalization. Additive offsets would cancel in $q_i,H_i$.

**Why five?** In flat space let the field be $x^\top H x/2$ with arbitrary symmetric $H$. The readings on a ray depend only on the pairing of $H$ with $v_i v_i^\top$. If their span misses $\eta^{-1}$, a linear functional vanishing on that span but nonzero on $\eta^{-1}$ supplies an $H$ indistinguishable from zero on all the rays with nonzero metric trace. With four rays, a full-rank combination $\eta^{-1}=V\operatorname{diag}(w)V^\top$ would require an invertible matrix $V$ of tangents. Inversion gives $V^\top\eta V=\operatorname{diag}(w)^{-1}$. Two timelike directions cannot be orthogonal. The lower bound applies to unrestricted scalar fields observed only on the chosen geodesics.

**Noise at a fixed boost.** Suppose every unit future direction satisfies $v^0\le2$, and each directional Hessian has a separately variable absolute error of at most $\epsilon$. The five weights give trace error at most $6\epsilon$. No choice of such directions improves this worst case for arbitrary symmetric Hessians. Indeed $H=\operatorname{diag}(1,-5/3,-5/3,-5/3)$ has $H(v,v)=1-2|\mathbf v|^2/3\in[-1,1]$ but metric trace six. The inputs $\pm\epsilon H$ can both yield an all-zero observed list. The bound concerns directional Hessian errors after differentiation. Raw clock and field errors still require the separate estimates above.

**The full tensor.** Add $v_5=(3,2,2,0)$ and $v_6=(3,0,2,2)$. Form the six coordinates $z=v_i\wedge v_j$ in lexicographic order $01,02,03,12,13,23$. Each reading gives $z^\top\mathcal R z=K_{ij}$ for the symmetric curvature matrix on bivectors. In [the reference implementation](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/geodesics.py#L14-L45) take the twenty pairs except $56$ in lexicographic order and append the first Bianchi identity

$$
 R_{0123}-R_{0213}+R_{0312}=0 .
$$

On the lexicographic upper triangle use $z_a^2$ on the diagonal and $2z_a z_b$ off it. The [exact determinant](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L16-L51) is $2^{54}3^5 11^3$. The omitted chord now tests the result. Six rays give at most fifteen sectional coefficients for twenty independent components. Seven are minimal for recovery from the leading pair coefficients alone.

[Contract](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/geodesics.py#L49-L61) using $`\operatorname{Ric}_{ij}=\sum_a\eta^{aa}R_{aiaj}`$, reversing the sign for each reversed index pair. The two field differentials are the limiting columns of $\sum_{i=0}^4 w_i(\eta v_i) q_i^\top$. This gives all of $E$ and retains the curvature invisible to it. See [the wave with vanishing price response](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response).

**Which chord to hold out?** Suppose the errors in the extracted $K_{ij}$ can vary separately within $[-\epsilon,\epsilon]$. For each choice $k$ of test chord, delete row $k$ from the matrix $S$ of all 21 sectional readings and append the Bianchi row. Take the first twenty columns $B_k$ of the resulting inverse. The maximum absolute row sum of $B_k$ bounds the amplification in the 21 upper-triangular entries. The absolute row sum of $S_{k,:}B_k$ gives the multiplier for the predicted chord. Both bounds are sharp by choosing the signs of the errors.

| Test chord | Tensor multiplier | Prediction multiplier |
|---|---:|---:|
| $56$ in the reference reader | $509/33$ | $1184/3$ |
| $01$ in the [alternative fit](https://github.com/gvakhrushev/d0_15/blob/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29/inputs/rays.py#L38-L60) | $3701/484$ | $824/363$ |

Add $\epsilon$ to the prediction bound for the error in the held-out measurement itself. Among [all 21 choices](https://github.com/gvakhrushev/d0_15/blob/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29/inputs/rays.json), $01$ uniquely minimizes both multipliers for this basis and error model. This comparison concerns fits with a single omitted chord. It gives no optimality for correlated clock errors or different rays. All these tests measure the same relation $cS=0$ up to scale, since $S$ has rank 20. For example [adding](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L53-L67) $t^4(g(v_i,v_j)^2-1)/3$ to every flat squared time leaves the Gram check and the extra chord exact but gives $E=-3\eta$ for constant fields. An isolated extra $r^4$ in the outer reading of the held-out chord changes its measured minus predicted value by $-4$.

### Predicting the times from a grid

For a mathematical comparison one can also compute these times on the issued metric. At the centre $c$ take the coordinate velocity $v=e(c)^{-1}v_i$. Write $A=\Gamma_c(v,v)$. Differentiating the geodesic equation gives the endpoint to cubic order,

$$
 c+tv-t^2 A/2+\tfrac{t^3}{6}
 \big[2\Gamma_c(v,A)-(\partial_v\Gamma)_c(v,v)\big]+O(t^4).
$$

For a $C^4$ lift with uniform error $O(h)$ take centred differences at spacing $r$ to compute $\Gamma,\partial\Gamma$. For $h=o(r^3)$ their errors are $O(r^2+h/r)$ and $O(r^2+h/r^2)$. Multiplying by $t^2$ and $t^3$ and allowing $O(h)$ in $v$ gives endpoint error $O(r^4+rh)$. The [segment formula](#comparing-one-issued-record-with-its-price) then gives error $O(r^5+hr^2)$ in the squared time. Thus $r=h^{1/4}$ suffices.

[The replay](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md) uses $m=256,1024,\ldots,262144$ increasing by factors of four. For [five grid profiles](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L219-L260) take $n=m^4$, $r=1/m$ and average the two time assignments. For [four wave profiles](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L159-L190) take $n=4m$, $r=2/n$ with [separately computed geodesics](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L70-L130). Compare [both signed price responses](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L133-L156) separately on each of 74 coordinates. Among these $9\cdot6\cdot148=7992$ comparisons the largest error at the last level is about $1.37\cdot10^{-7}$. In vacuum the price rows vanish exactly while the estimated $E_{00}$ is still about $1.18\cdot10^{-9}$. This tests the calculation. A physical comparison needs independently observed times.

## 07.57 A worked test of the gravity claim

The [test introduced in Book 00](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0018-a-worked-test-of-the-gravity-claim) asks whether the [restricted tests](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) could suffice. Suppose a history passes all nine mixed flux comparisons, the common scale test at every loop origin and the relative scalar equation. Do the metric and both scalar equations follow? **No.** In the [expanding example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) take $a=t^{3/4}$ and $\Phi_0=\Phi_{15}=-\tfrac12\log t$ for $t>0$. At $t=1$ the energy residual is $27/16-12/16=15/16$. The scalar residuals are both $-5/8$, so their difference and $4(15/16)+3(-5/8-5/8)$ vanish.

On a smooth connected region, once the 32 internal and 24 common connection equations hold, [§07.53](#one-number-on-each-connected-component) leaves one constant. One independent zero energy reading fixes $C=0$. The [pair test](#one-absolute-comparison) on the extra branch instead gives $-7C=-105/16$ at $t=1$. A zero for this one combination without the other tests would allow cancellation.

| Step | What would decide the issue? |
|---|---|
| [Identify the operation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) | [Which holder can distinguish the histories before the deadline?](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time) A final answer can arrive too late. |
| Compare full prices | [Change the scales on the issued data](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) and keep both sides of every independent field variation. |
| Identify the events | [Exclude packet order and uncontrolled registration density](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) before interpreting a graph as a spacetime sample. |
| Check the result | With the issued record use [the two legs before a return](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return). With a volume sample and fields use [order and duration](#0754-what-one-causal-interval-can-measure) or [clock moments](#two-clock-readings-per-event). With fields on calibrated [geodesics](#0756-five-geodesics-for-energy-seven-for-curvature) and chord times the volume is unnecessary. |
| Try to refute it | [Change the relative payment](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term), [bend a scalar trajectory](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace) and [test a null source](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0910-a-scalar-wave-and-a-change-in-the-metric-source). |

[Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0530-four-ways-to-reject-a-gravity-interpretation) gives the controls. In the [two-pass experiment](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) the receiver must give the old answer on the first return. The full price tests both signs of all 74 variations. To [repeat the comparison](../05_EXPERIMENTS/CausalIntervals/README.md) run `python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py` from the repository root. For $n=256$ the [fixed-address test](../05_EXPERIMENTS/CausalIntervals/check_price.py#L201-L237) uses a tolerance $9/128$. Both temporal readings in the sign convention of $W$ are approximately $-0.937501$. The two readings of the first scale are about $-1.875000$ because its limiting density here is $3b_0$. Both rows fail on both sides. A different apparatus would need its own derivation.

**What if the first return is inaccessible?** [Compare the two commands at the end](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread). On separate trials a reader can identify the preparation or check the command difference on each signed input, even for wrong fields. Let $r$ be the total weight of inputs with different commands. On one apparatus without an extra tag, retaining the exact origin answer forces [an error](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-still-be-asked-after-an-exact-answer) of at least $`p^2r`$ in one of the two target rates $0,r$, where $p=1/\varphi$. Requiring both rates exactly with that answer retained would force $r=0$. The joint requirement is an extra physical premise.

## 07.58 What the supporting examples test

The [Core Paper draft](../00_CORE_PAPER/D0_CORE_PAPER.md) collects
examples that probe individual steps of the argument. The
[proposed composition](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-history-for-all-applications) uses one history
throughout [§07.0](#070-from-verification-to-the-field-equations). A supporting example can enter this
argument only after its hypotheses have been established on that history.
[External scientific review](../02_REGISTRY/STATUS_BOARD.md) is open.
`GR_closed=false`.

### Three different uses of a sign

* The tripartite quotient acts on three zone constants. Its eigenvalues
  have one positive and two negative signs by [§07.51.3](#07513-which-quadratic-form).
* A rule assigning one role to registration and three to return labels
  gives four roles. To interpret the first as a physical time direction
  we need an observable that distinguishes it in the retained record.
* For the coframe we specify a four-dimensional form $\eta$ and compute
  $g=e^\top\eta e$. The [coframe module](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L32-L77)
  takes $(-+++)$ and proves $\det g=-(\det e)^2$. The [spin calculation](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean#L9-L26)
  uses $(+---)$ as in [§07.0](#070-from-verification-to-the-field-equations). A comparison has to transport the
  metric and the source with the same convention.

A proposed identification must say which physical variations correspond
to the roles and how they transform the price. The signs of the three
eigenvalues supply no such map.

### Which payment and which equations?

[Book 06 §06.43](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0643-which-payments-does-one-complete-delivery-determine)
uses the absolute bound $P_w\le R_w$ for every resolved history. A deadline alone
leaves the value of that bound open. For the admitted clock, consult
the [two paid returns](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification).
A change of clock or of the permitted observations requires testing the
new rule on the record left by the first return.

Keep both signs of all $26+48=74$ independent variations on every copy in [the full comparison](#the-two-directions-of-the-limit).
Solving $24+8=32$ internal equations leaves 16 coframe, 24 common
connection and two matter equations. For each comparison use the
actual gain and the norm of the lift. Check the forward implication
on converging histories. In the reverse direction construct a history
for each computable regular solution in scope.

In [GRFinish](../02_REGISTRY/gr_assembly/GRFinish.lean#L182-L206), `D0.GRFinish.Family.sameFamily` combines [the supplied limit, admission and work hypotheses](../02_REGISTRY/gr_assembly/GRFinish.lean#L134-L153).
The separate [abstract transport theorem](../03_FORMALIZATION/D0/GRClosure/CoreFamily.lean#L155-L241) uses inverse maps on histories and fields.
It assumes preservation of issuance, convergence, curvature, solutions and gain positivity, with two-sided bounds on the weighted normalized price. New matter needs its own equations and verified maps.

**How small must the error be?** Suppose the discrepancy between the gain-normalized price and the pulled-back source on every unit variation is bounded in magnitude by a [series tail](../00_CORE_PAPER/D0_CORE_PAPER.md#a-sufficient-estimate-for-a-finite-readout).
With coefficients tending to zero along each row and bounded by $d_n$ on its tail, and input sums of absolute $`p`$th powers bounded by $B_n$ for fixed $0<p\le1$, the [operator norm of the discrepancy](../03_FORMALIZATION/D0/Condensed/SectionResidual.lean#L21-L46) is at most $d_n B_n^{1/p}$.
For each history, $(1+\lVert L_n\rVert)d_n B_n^{1/p}\to0$ suffices for the residual estimate with lift $L_n$. The [application](../03_FORMALIZATION/D0/Condensed/SectionResidual.lean#L48-L71) still requires positive gain, the right inverse, admission and both limits.
In the [42-component example](../03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean#L165-L190)
the gain is one, the curvature is a label and each probe asks whether the same sequence tends to zero.
The [finite reading](../03_FORMALIZATION/D0/GRClosure/GRFinishWiring.lean#L221-L242) illustrates a different issue rule ([original version](https://github.com/gvakhrushev/d0_15/blob/07b1c2c96407bf8a826e9abf9913e10f6ae59421/03_FORMALIZATION/D0/GRClosure/GRFinishWiring.lean#L221-L242)). A unit spike at stage one followed by zeros converges, yet violates the prescribed bound $1/(1+1)=1/2$ there. Repeating a single norm test at all 74 indices still leaves the independent measurements to be justified. In the [four-coordinate model](../00_CORE_PAPER/D0_CORE_PAPER.md#what-can-two-reports-establish), different directions can give different answers. Both signs still repeat the same test. On lifted vectors the error vanishes at every stage, so the extra apparatus direction is essential to measure it.

### Two checks before changing the field theory

For the [quaternion calculation](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean#L17-L29)
the additive commutator $ij-ji$ is $2k$. For the [specified trace](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean#L49-L69)
$(1-D/4)F^2$, vanishing picks out dimension four only for $F^2\ne0$.
The [linear divergence calculation](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean#L79-L86) assumes both divergences vanish. To introduce
a gauge field on the same execution one must derive its independent
equations and its contribution to the full source.

For the [stencil calculation](../03_FORMALIZATION/D0/GRClosure/RAW216StencilThreshold.lean#L36-L87)
an $O(h^{2r})$ error amplified by $h^{-6}$ vanishes for fixed integer $r\ge4$ and $h\to0^+$. The Lean limit concerns the ratio $h^{2r}/h^6$. Applying it needs the stated bound for the actual error.
A constant upper bound at $r=3$ is compatible with both zero and
nonzero amplified error. A decision about the original RAW-216 problem requires
the actual response and its designated comparator on the admitted
refining sequence. See [§07.52](#0752-which-limit-would-finish-the-argument)
and [the worked energy test](#0757-a-worked-test-of-the-gravity-claim)
for two examples of evidence a limit can lose.

### What do 74 addresses determine?

The [42-coordinate test](../03_FORMALIZATION/D0/Condensed/CondensedGRFinish42Realization.lean)
extends the [four-coordinate test](../03_FORMALIZATION/D0/Condensed/CondensedGRFinishRealization.lean).
The first 42 addresses cover the coordinates. The remaining 32 repeat
earlier tests. Each sign compares the same absolute value to $1/(n+1)$.
All issued histories give the same readings. Setting every entry to
$1/(n+1)$ in one history and its negative in another changes the signed
source and the full paid functional. Their difference on the lifted
all-ones vector is $84/(n+1)$. The common leakage $2^{-n}u$ cancels.
The same bound holds in operator norm, so the discrepancy vanishes
even with the lift weight. The row estimate uses $p=1/2$ and unit gain.

For a fixed set of thresholds $R_n$ applied to every current coordinate,
the full record determines stationarity on all histories exactly when
for each $\varepsilon>0$ there is a $\delta>0$ such that every sufficiently
late $R_n$ meets $[\delta,\varepsilon)$. A missed interval allows
a fixed amplitude to replace a vanishing one at arbitrarily late stages.
The [delayed measurement](../00_CORE_PAPER/D0_CORE_PAPER.md#can-a-bit-stream-determine-stationarity)
uses growing internal memory and different tests. Neither construction
supplies a physical right to make these measurements.

The separate [variation, wave, slice, focusing, energy and horizon calculations](../00_CORE_PAPER/D0_CORE_PAPER.md#what-varies-in-the-density)
do not identify the free vector with the metric and matter residuals.
In particular the same Kottler scalar accompanies different vectors.
The [message count](../03_FORMALIZATION/D0/Condensed/ResourceClosedChannelBound.lean)
depends on the old data available at each address. The count and an
equality of boundary slopes alone determine no value of Newton's constant.

### Testing the scalar current with two unit changes

At one issued interior site fix the other data, including the links
and vectors. By the [square decomposition](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03272-the-relative-scalar-current)
the unrounded work divided by $h^4$ varies with a single scale
as $W(s)=L+As+B/s$. Include every start touching this site. For
$0<u=1/M<s$ orient the two differences towards increasing $s$.
The exact identity

$$
 sW'(s)=\frac{s-u}2\frac{W(s)-W(s-u)}u+
         \frac{s+u}2\frac{W(s+u)-W(s)}u
$$

needs no simultaneous changes of counters. It follows by cancellation
of the pole terms. The [old-letter bound](../00_CORE_PAPER/D0_CORE_PAPER.md#can-the-old-letter-test-the-missing-energy)
therefore gives $|sW'(s)|\le s(9/(8\sqrt n)+O(M/(Th^2)))$ on
that centre. The last error comes from threshold rounding. For the
extra branch at $t=1$ both scalar densities approach $-15/8$.
At $n=16$ their unrounded values are already below $-1.87$, while
the count allowance is $9/32$ and the measured threshold error is
below $8\cdot10^{-7}$.

For a compact interior test $\chi$, each ratio $\ell_z/\ell_x$ in
the translation gains a factor $\chi_z-\chi_x$ in the variation.
With the stated local bounds, the [signed loop sum](../03_FORMALIZATION/D0/GRClosure/README.md#which-current-is-actually-checked)
tends to $-3\int\det(e)g^{-1}(d\Phi_a,d\chi)$ on the regular lift.
The factor comes from six ordered pairs per axis, four signs,
the loop weight $1/32$ and $e^{-1}y_a=4g^{-1}d\Phi_a$ after the
independent internal equations. The count estimate forces the same
limit to vanish. This proves both weak scalar equations separately.
For continuous residuals they hold pointwise. With $S=R_*=0$ the
conclusion is $\lambda=0$ and $E=0$, without an input value of
$\lambda$, a balance along a curve or a separate relative equation.

For a rougher sequence, identify the limiting flux on the same data.
Separate weak limits of its factors do not in general identify it.
For example, alternating two neighbouring scale values can change
the flux even with the same average vector. This scalar argument
changes neither the remaining equations nor the admissible trials.

### How much of the coframe response can an error hide?

The [scalar calculation](../03_FORMALIZATION/D0/Condensed/MissingEnergyBianchiClosure.lean)
uses the contracted balance of [§07.53](#one-number-on-each-connected-component).
For $C=15/16$ at $t=1$, $b_0=b_{15}=-5/8$ and the pair reading
is $-105/16$. The pointwise stability estimate needs a separate
bound on $|\lambda|$. Descent along an effective epimorphism passes
a zero known on every preimage to the base.

For a separate test at one point hold the scalars fixed. Changing one entry of the
coframe changes the determinant linearly in that entry. In the work
convention the reduced density has response matrix
$F=-\lambda\operatorname{adj}(e)^T$, so
$\det F=\lambda^4\det(e)^3$. The price has the opposite sign.
The [old-letter argument](../00_CORE_PAPER/D0_CORE_PAPER.md#can-the-old-letter-test-the-missing-energy)
uses this identity on the supplied measurement map. Both directions
are oriented toward an increasing component before comparison.

At $e=I$ let $U$ be any singular real error matrix. Choose a nonzero
vector in its kernel. Reading a coordinate where this vector has
largest absolute value gives
$|\lambda|\le4\max_{ij}|(-\lambda I+U)_{ij}|$.
For $U=\lambda(I-\mathbf1\mathbf1^T/4)$ equality holds.
At $\Sigma=0$ the extra branch has $\lambda=15/16$.
At $n=64$ the accepted count tolerance is $9/64$, so an additional
entrywise error of at least $3/32$ is needed to conceal the signal.
The [Lean bound and equality example](../03_FORMALIZATION/D0/Condensed/CondensedTwoVerifierGRMasterBridge.lean)
use real matrices.

The [integer replay](../04_CERTIFICATES/vp_track36_missing_energy_and_master_bridge.py)
with `--paired-window` tests all 74 coordinates and both signs at
$n=16,64,256$. For the actual sixteen coframe entries at $n=64$ the
[minimum remaining maximum entry](../03_FORMALIZATION/D0/GRClosure/README.md#1-verification-realization-boundaries-and-conditional-transport)
after any singular correction is about $0.23437813$ on each side,
above the tolerance $0.140625$. At $n=16$ that protection fails.
This does not assert physical access to the cancelling correction.

For two unknown responses one must control the difference of their
errors. A sum of ranks below four suffices. Two rank-two terms can
already hide a coefficient difference by splitting the four columns
into complementary pairs. These tests require separate calibration
of the errors. They leave all other field and connection equations
and both limits of the admitted family in place.

### When the radial and chord clocks differ

The [interval and geodesic module](../03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean)
checks the limiting coefficient identities and the obstruction to
representing the metric trace by four timelike directions. For the
225-event example the value $-191180/8251$ belongs to the numerator
before division by $\tau^2$. Neither descent of an agreed sum nor a
finite chain count supplies the sampling law.

There is a distinct question about the clocks. Let the devices setting
the endpoints and measuring direct chords respectively report
$t+a t^3+o(t^3)$ and $t+b t^3+o(t^3)$. These two coefficients must be
common to all rays and scales. Write $g=\eta(v_i,v_j)$, $L=2+2g$.
Inverting the first device and squaring the second device's reading
gives a limiting sectional estimate
$Y=K+6(a-4b)L+24b(1-g^2)$. For the [21-chord relation](../02_REGISTRY/audit_2026_12_29/inputs/rays.py)
take prediction minus observation on chord 56. Its row $c$ satisfies
$cK=0$, $cL=124$ and $c(1-g^2)=0$. Hence $\alpha=a-4b=cY/744$.
For one shared clock $a=b=-\alpha/3$, and correcting the sections
restores the original curvature reconstruction. The last chord has
now been used for calibration.

For two clocks the remaining ambiguity is exactly
$(a,b,K)\mapsto(a+4z,b+z,K-24z(1-g^2))$ in this limiting system.
Choose the same pair of rays with labelled radii $r,r/2$, then
$r/2,r/4$. The [unequal-radius estimate](../03_FORMALIZATION/D0/GRClosure/README.md#key-counterexamples-and-scope-notes)
minus the equal-radius estimate is $(27/2+3g)\alpha+81b/2$.
This resolves both coefficients if the additional trials are allowed.
An unrestricted fourth-order error in squared duration can still
imitate curvature on every shape.

The [space-form example](../03_FORMALIZATION/D0/GRClosure/README.md#key-counterexamples-and-scope-notes)
realizes the ambiguity exactly on a small neighbourhood. In the
quadric of constant curvature $k>0$ use radial labels $x=S(t)$,
$y=S(s)$ and chord reading $2S(D/2)$ with $S(t)=\sin(\sqrt k t)/\sqrt k$.
The excess of the reported squared chord over $x^2+y^2+2gxy$ is
$(\sqrt{1-kx^2}-\sqrt{1-ky^2})^2/k$. It vanishes at all equal radii
and is strictly positive for distinct positive radii. These two
models can have identical constant fields. This is a limitation of
the chosen record. The curved example fails the full vacuum test.

### Which estimates use all the permitted readings?

For §§07.54–07.56 the [pair formula](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L72-L83) determines $3S_{uu}-7λ$.
When $S_{uu}=0$ the reading determines $λ$.
The [five weights](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L131-L168) recover the trace and their absolute values
sum to six. The [four-direction obstruction](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L260-L288) covers every choice
of four timelike directions. Suppose each directional Hessian reading
has separately variable absolute error at most $ε$ and $|v^0|≤2$ for unit rays.
The two signs of $ε$ times the [diagonal matrix](https://github.com/gvakhrushev/d0_15/blob/f39f86c8bf8ecc91dcb90a4dff55eb72314440ae/03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean#L200-L231) permit the same
all-zero report with traces $6ε$ and $-6ε$. Any reader must therefore
make an error of at least $6ε$ on one of the two inputs. This matches
the five-weight upper bound for this error model.

**Can the scalar comparison vanish on different grids?** The
[finite scalar construction](../03_FORMALIZATION/D0/Condensed/GenuineLatremolierePropinquity.lean)
uses a product algebra, exact lifts and a state transfer fixed before
the choice of test. Suppose $N>M$ and the error is below $r=1/(2N)$.
There are $N^4$ transferred probability vectors in $M^4$ coordinates.
Take a nontrivial dependence with coefficients $c_x$. The test taking
values $r$ and $-r$ according to the signs of $c_x$ is 1-Lipschitz.
Any common lift must pair with each transferred vector with the required
strict sign whenever $c_x$ is nonzero. The weighted sum of these pairings
is then positive, contradicting the dependence. The argument works in
either direction. On identical grids the covering radius vanishes, so
the error can be arbitrarily small. These conclusions concern the
[declared class](../03_FORMALIZATION/D0/GRClosure/README.md#what-track-38-checks).
The explicit comparison satisfies all three additional
seminorm conditions in `ProductLaws`. The lower bound holds over
the larger class. The explicit witness gives the same upper bound
within the smaller class. The triangle inequality
across grids, identification with the intended
quantum distance and the limit in that distance still require proof.

## Sources for the historical notation

The [crosswalk](../02_REGISTRY/LEGACY_CROSSWALK.md#book-07) lists
the manuscript references. The [evidence index](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md)
tracks the revisions of the argument used in [§07.0](#070-from-verification-to-the-field-equations).


### Waves 1, 2 & 6 Gravity Closure: 74-Row Schur & Kantorovich Closure, Non-Flat Spin-Dirac Lichnerowicz & Self-Adjointness, and Cassini PPN

Four dedicated Lean 4.30 formalizations connect the discrete compatibility lattice and the condensed Spin-Dirac spectral triple directly to four-dimensional curved gravity (`GR_closed=false` pending external review):

- **74-Row Schur Bridge & Cassini PPN Falsifier**: [Lattice74ToEinsteinCoreFamily](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean) ([vp_wave1_foundation_execution_and_74_bridge.py](../04_CERTIFICATES/vp_wave1_foundation_execution_and_74_bridge.py)) formalizes the exact $74 \to 32 + 42$ interior-elimination bridge into `CoreFamily` and certifies the weak-field Cassini bound $|\gamma_{\mathrm{PPN}} - 1| = 0 < 2.3 \times 10^{-5}$.
- **Full 74-Channel Both-Sign Series & 42D Newton–Kantorovich Root Closure**: [Full74RowSignAndKantorovichClosure](../03_FORMALIZATION/D0/GRClosure/Full74RowSignAndKantorovichClosure.lean) ([vp_wave6_multirow74_spindirac_s3_albert27.py](../04_CERTIFICATES/vp_wave6_multirow74_spindirac_s3_albert27.py)) proves sharp both-sign necessity across all 74 coordinates, coupled $32 \times 42$ Schur block lifts, a genuine 74-term `SectionOperator.RowReadout` (`budget = 74`), Sk43g $O(1/(n+1)^4)$ truncation decay, and quadratic Fréchet–Newton Kantorovich convergence on $\mathbb{R}^{42}$ to an exact nonlinear root $F_{\mathrm{nl}}(u^*) = 0$.
- **Irreducibly Curved 4D Spin-Dirac & Local $a_2(x)$**: [CurvedSpinDiracLichnerowiczSeeleyDeWitt](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean) ([vp_wave2_curved_spin_dirac_lichnerowicz.py](../04_CERTIFICATES/vp_wave2_curved_spin_dirac_lichnerowicz.py)) constructs a genuinely non-flat 4D coframe ($R \neq 0$), proves the exact 256-term Lichnerowicz–Weitzenböck Clifford contraction $D_e^2 = \nabla^*\nabla + \tfrac{1}{4}R$, and extracts the local Seeley–DeWitt coefficient $a_2(x) = -\tfrac{1}{3}R(x)$ feeding the Einstein–Hilbert action.
- **Curved Spin-Dirac Formal Self-Adjointness, $S^3(a)$ Bär Spectrum & Connes Distance**: [CurvedSpinDiracSelfAdjointAndS3Spectrum](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracSelfAdjointAndS3Spectrum.lean) ([vp_wave6_multirow74_spindirac_s3_albert27.py](../04_CERTIFICATES/vp_wave6_multirow74_spindirac_s3_albert27.py)) proves the 64-term spin-connection skew-adjoint contraction, equivalence between curved $L^2(|e|\,d^4x)$ formal self-adjointness and vanishing trace torsion, the round $S^3(a)$ Spin-Dirac spectrum with Lichnerowicz gap $|\lambda_\ell^\pm(a)| \ge 3/(2a) > 0$, and Connes spectral commutator geodesic distance recovery.
