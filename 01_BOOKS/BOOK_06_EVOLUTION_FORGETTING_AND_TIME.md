# BOOK 06 — Evolution, Forgetting, and Time

[Shared notation](../02_REGISTRY/VOCABULARY.md#golden-constants-and-recurring-symbols) for $`p,L,A,W,\delta_0`$

How much of the past must survive for the next comparison? The answer depends on the
tests allowed between two observations. We will see two procedures with the same
final channel that can be distinguished by a single [intermediate operation](#066b-finite-depth-and-the-observers-stopping-rule). It matters for the [price of a history](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0330a-work-and-information-along-a-history) and for [selecting causal events](#0641-which-clock-events-can-count-as-points).

**Standard-language guide.** A state space carries the data. An effect assigns an outcome probability to each state. A
record stores an outcome. A channel describes a change of state. A conditional update gives the new state given a particular outcome.

Three orders enter the discussion.

- A history orders completed registrations. Recovering that order requires a suitable record.
- An operator product specifies which transformation acts first. Noncommutation can make the order observable.
- A scalar diagnostic, such as a heat trace, may be monotone along a specified evolution. Interpreting its parameter as a physical clock requires a map.

The [vocabulary](../02_REGISTRY/VOCABULARY.md) distinguishes a complement, a discarded subsystem
and a quotient. The same distinctions apply to the term *archive* throughout this book.


## 06.0 Active time/evolution sector law

**Why two experiments / two passes are operationally necessary.** A single measurement cannot distinguish physical law from noise or uncalibrated drift, just as a single verifier cannot distinguish fact from private fabrication. Across Book 06 and Book 07, paired/two-pass comparisons (`E₁, E₂`)—separating calibration from signal, first return from second return ($V^2=I$), and coarse resolution $N$ from refined resolution $M$—act alongside two-verifier `[EffectiveEpi]` descent as the operational mechanism that converts forgetting and refinement into quantitative stability bounds.

In finite dimension take a density matrix $\rho$ and an outcome represented by a completely positive trace-nonincreasing linear map $\Phi_N$.
Its probability in state $\rho$ is $q=\operatorname{Tr}\Phi_N(\rho)$. For $q>0$ the conditioned state is

$$
\widehat\Phi_N(\rho)=\Phi_N(\rho)/q.
$$

This update can be nonlinear in $\rho$. For a mixture the posterior mixing weights are proportional to the original weights times the respective outcome probabilities. In a complete instrument the sum of the **unnormalized** outcome maps is a trace-preserving
channel. A normalized outcome can lower entropy. Measuring a
maximally mixed qubit in an orthonormal basis and retaining one outcome gives a pure state.
Even a trace-preserving reset to a pure state lowers the entropy of the maximally mixed input. [Section 06.43](#0643-which-payments-does-one-complete-delivery-determine) tests completeness before conditioning on delivery.

**Choice of history.** At one level the scene $K(9,11,13)$ has automorphism group $S_9\times S_{11}\times S_{13}$. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#what-remains-free) counts 12 orbits of ordered pairs, giving a 12-dimensional vertex commutant.
The [Lean result](../03_FORMALIZATION/D0/SelfReading/RawHistoryCategory.lean#L17-L35) (`D0-RAW-HISTORY-CATEGORY-001`) checks distinct sizes, a count and the identity relation on a base record. A rule for extending a history
across levels is extra data (`PRIM-SCENE-HISTORY-REFINEMENT-RULE`).

Count walks of two edges by their middle vertex $v$. With degrees $d_v=24,22,20$ in the three parts, $\sum_v d_v^2=15708$. Excluding one reversal per incoming edge removes $\sum_v d_v=718$ walks, leaving 14990. The [enumeration](../04_CERTIFICATES/scene_history.py#L52-L63) supplies the counts compared in [Lean](../03_FORMALIZATION/D0/Extensions/SceneHistoryRefinementConstruction.lean#L18-L21) (`D0-SCENE-HISTORY-REFINEMENT-RULE-OWNER-001`).
[Book 02 §02.34a](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234a-operator-recognition-without-a-preselected-tripartite-class) runs the implication backwards. The same full comparisons can identify the graph even if the record omits an unknown subset of immediate returns. The probability of returning in two steps still depends on the actual rule.
[Book 02 §02.15.5](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02155-what-an-endpoint-forgets) distinguishes endpoint tests, whole-path
counts and Perron weights. The D0-X5 extension [chooses all walks](../03_FORMALIZATION/D0/Extensions/X5/History.lean#L18-L46) (`D0-X5-HISTORY-CONTRACT-001`). Its use in cosmology needs physical justification.

With a common positive section for the line and time ticks, their ratio $c_{\rm D0}$ is one
([`D0.Bridge.finite_causal_tick_section_cone_speed_eq_one`](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L43-L71)). [Section 06.7](#067-time-as-invariant-registration-and-the-causal-section) describes the calibration.

## 06.1 Standard reading of evolution and forgetting

Here *forgetting* means keeping only the information available to a specified family of tests. A restriction to a subalgebra, a partial trace over a tensor factor and a map between scales are
different operations. Identify the map before asking what it preserves.

### 06.1.1 Heat-trace operator and the u↔t bridge

For a fixed positive semidefinite self-adjoint operator $L$ in finite dimension, let $\lambda_i$ be its eigenvalues counted with multiplicities. Write

$$
H(u)=\operatorname{Tr}(e^{-uL})=\sum_i e^{-u\lambda_i},\qquad u\ge0.
$$

On the scene graph take the symmetric normalized Laplacian unless stated otherwise. For the next formula $L$ indexes the side length. On a Cartesian product of four
identical cycles with the sum of the four one-dimensional operators, tensor products of eigenvectors give an eigenbasis. Eigenvalues add and the trace factors as
$\Theta_L(u)=(\sum_k e^{-u\lambda_{\rm 1d}(k)})^4$.
See [the proof and order of limits](#06spectral1-what-converges-under-fresh-sampling). The [sixteen copies in the Hodge heat trace](#which-operator-has-sixteen-copies) count fibre labels.

**Units.** Each $u\lambda_i$ must be dimensionless. In normalized units both $u=t$ and
$u=t^2$ satisfy that requirement for dimensionless $t$. If elapsed durations compose by
addition in both parameters, $u(s+t)=u(s)+u(t)$. Since $u(t)\ge0$ for $t\ge0$, we have $u(t)-u(s)=u(t-s)\ge0$ for $t\ge s\ge0$. This monotonicity gives $u(t)=u(1)t$ by
first evaluating the function on nonnegative rationals and then taking rational bounds.

The internal convention

$$
\varepsilon=\varphi^{-8},\qquad u=\varepsilon^2 t
$$

fixes the value at one tick. Dimensional analysis leaves that value free. The SI calibration $\tau_{\rm SI}=h/(38m_ec^2)$
in [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) refers to a physical duration. Using it here would require a justified correspondence between the processes.

### 06.1.2 Information time and the arrow as heat-trace monotonicity

For a graph with $N>0$ vertices define

$$
P_{\rm return}(u)=H(u)/N,\qquad I(u)=-\log P_{\rm return}(u).
$$

For an undirected graph with symmetric nonnegative edge weights $A$ and positive degrees $D_{ii}=\sum_j A_{ij}$, put $L_{\rm rw}=I-D^{-1}A$, where $D$ is diagonal. The kernel $e^{-uL_{\rm rw}}$ is a Poisson mixture of powers of $D^{-1}A$. Its mean diagonal entry is the return probability from a uniformly chosen vertex.
The symmetric normalized Laplacian $D^{1/2}L_{\rm rw}D^{-1/2}$ has the same heat trace.
For column functions the evolution is $\partial_u f=-L_{\rm rw}f$. A probability row evolves by right multiplication by the kernel.

**Monotonicity.** Direct differentiation gives

$$
H'(u)=-\sum_i\lambda_i e^{-u\lambda_i}\le0,\qquad
I'(u)=\frac{\sum_i\lambda_i e^{-u\lambda_i}}{H(u)}\ge0.
$$

If some eigenvalue is positive, both inequalities are strict at finite $u$. Differentiating the weighted mean once more gives $I''(u)=-\operatorname{Var}_u(\lambda)$ with weights $e^{-u\lambda_i}/H(u)$. This requires a **fixed** spectrum. For one variable level $\lambda(u)=(1+u)^{-2}$ the exponent $u\lambda(u)$ decreases for $u>1$ and the trace increases.

On the connected graph above, a function equal to its neighbour average is constant by propagation of a maximum. Hence the zero eigenvalue is simple. We have $H(0)=N$ and
$H(u)\to1$ as $u\to\infty$. Thus $I$ goes from zero to $\log N$. This concerns diffusion in the chosen direction of $u$.

In a scaling regime where the ratio $P_{\rm return}/(C u^{-d_s/2})$ tends to one with $C>0$,

$$
I(u)=\tfrac{d_s}{2}\log u-\log C+o(1).
$$

The sign follows from the negative logarithm. A positive-dimensional power law cannot continue to $u=0$ or to $u=\infty$ on the fixed
connected graph. For a local diagnostic use $d_s(u)=2uI'(u)$. Convergence of this derivative-based diagnostic needs control of derivatives beyond an $o(1)$ bound on the logarithm. A relation to a renormalization flow needs an explicit scale map.

### 06.1.3 Spectral asymmetry of gluing and the closure defect

[Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#consistency-seam-the-gluing-anomaly-δα) computes the [signed difference](../03_FORMALIZATION/D0/Spectral/DeltaAlphaExact.lean#L49-L71)
$\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}$ with
$\alpha_{\rm top}^{-1}=359/\varphi^2-\varphi^{-5}$.
Its value is negative, so it cannot itself be a failure probability. An interpretation of a function of this difference by failed returns needs a separate path ensemble.

Choose nonnegative weights with total $Z_{\rm all}>0$. Write $Z_{\rm closed}$ for the weight of
paths returning to the original class under a specified projection $\pi$. The failure probability is

$$
P_{\rm asym}=1-\frac{Z_{\rm closed}}{Z_{\rm all}}\in[0,1].
$$

**What would force a quadratic response?** Vary a signed mismatch $x$ in the ensemble and write $P(x)$ for the resulting $P_{\rm asym}$. If $P$ is even and twice differentiable near zero, $P'(0)=0$. For $P(0)=0$ and $P''(0)>0$ this gives

$$
P(x)=\tfrac12P''(0)x^2+o(x^2).
$$

Symmetry alone also permits $x^4$ and $|x|$ near zero. Neither satisfies a two-sided quadratic bound there. The fixed value
$\Delta_\alpha$ supplies no family of path weights or curvature. A return law has to specify those data before substituting $x=\Delta_\alpha$.

[Book 04 §04.9](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#049-neutrino-leakage-sector) considers a prescribed squared amplitude and a mass comparison. Identifying that
amplitude with a failed-return probability and calibrating a mass would each require its own argument.

## 06.2 Role of this book

This book studies ordered records and maps that transport or
erase their content. Books 01–02 give the finite supports and
operators. Book 03 assigns an action. Book 04 tests particular
readouts. Book 05 describes the scope of their evidence.

One question links them all.

> If we exchange two operations, can an independent comparison on the retained record distinguish the histories?

Order, distinguishability and entropy production impose
different requirements. A history can have an order even if its
final record loses it. Conversely a reversible device can record
order without increasing the entropy of the joint state.

For a conditional outcome use [§06.0](#060-active-timeevolution-sector-law) and check that its probability is positive.
For a dephased record specify the basis and the map. An entropy inequality requires a proof for that map.

**Which state is used next?** Let $\Phi_{N,j}$ be the unnormalized output map for outcome $j$. Suppose a controller applies a channel $C_j$ after seeing $j$. If we discard the outcome label after that operation, the next state is

```math
\rho'=\sum_j C_j(\Phi_{N,j}(\rho)).
```

For $q_j=\operatorname{Tr}\Phi_{N,j}(\rho)>0$ the state on branch $j$ alone is
$C_j(\Phi_{N,j}(\rho))/q_j$. A zero-probability branch contributes zero to the sum.
Test entropy monotonicity for the state
actually used in the subsequent comparison.

We use the order of completed registrations as a discrete index. To
obtain elapsed duration, specify which operations count as ticks
and which alternatives share a clock. Conditioning on a fixed history
and comparing possible continuations are different questions.

### Why memory needs a distinguishable return

Let $\gamma$ be a repeatable procedure of length $m$. A frame returns to its initial class, but the full state $c$ may include a
register outside that frame. Write $\mathrm{Hol}_\gamma$ for the resulting map on full states and $c_n$ for the state at the start of the run. For an allowed family of tests put $\Delta(c,c')=1$ when at least one test gives different outcome laws, and zero otherwise. Put

$$
h_\gamma(n)=\Delta(c_n,\mathrm{Hol}_\gamma(c_n)).
$$

**THE 06.2.A.** If $h_\gamma(n)=0$ for every admissible preparation, the tests cannot tell a run of $\gamma$ from the reference that leaves that state unchanged. This follows immediately from the definition
of $\Delta$. A task that requires that distinction rules out this situation. If every allowed test depends only on the frame class, a return in that quotient gives $h=0$. A test of a separate register may still see a change when the frame alone returns.

**COR 06.2.A.1.** To remember order using the final state alone, some preparation must give distinguishable outputs for $\mathrm{Hol}_1\mathrm{Hol}_2$ and
$\mathrm{Hol}_2\mathrm{Hol}_1$. Thus the two maps on the full retained state cannot commute on that input. A nonzero commutator on unobserved coordinates is insufficient.

A bit flipped on each run already detects a single return if it is readable and its initial value is known. Two runs restore it. Selecting a torus, its shells or a puncture needs further structure.

For gravity check the [actual deadline](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03274-which-old-address-would-fail-first) and the [old input at the first return](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#genuine-verification-of-prior-letter).
These checks concern one family. Another process would have to supply its own comparison or an equivalent full source with a proved transfer ([Book 05 §05.13](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0513-current-inherited-priority-gates)).

## 06.3 Evolution cannot precede registration

Here “evolution” means a sequence of **registered** updates. The protocol leaves any intervening unrecorded motion unspecified. For the [detector in §01.5](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#015-finite-hilbert-stage-response-and-halt) the sequence is

```math
\text{support}\longrightarrow\text{amplitude operator }D\longrightarrow
R=D^\dagger D\longrightarrow\text{halted record}\longrightarrow\text{ordered update}.
```

$R$ is a positive response. A readout and a stopping rule are needed to produce a record. The order is inherited from the history. For two retained event **occurrences** (even with equal labels) one writes

```math
r_i\prec r_j
\quad\Longleftrightarrow\quad
r_i\text{is registered before}\ r_j\text{inside the finite detector history}.
```

A continuum description requires a stable clock convention and a limit of the ordered maps.

## 06.4 Active/archive decomposition

An orthogonal projector $P$ with active range and complementary projector $I-P$ gives

```math
\mathcal H_{total}=\mathcal H_{active}\oplus\mathcal H_{archive}.
```

The active part carries the next readout. The complement can include unresolved addresses or phases. In the [two-list calculation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-of-one-round-trip), a joint contact accepts matching addresses. A change must reach the second holder at the turnaround, before the inverse pass erases it. Both lists are independently accessible there. With $l\ge2$ steps each way, each pass has $l-1$ joint cuts and hence $l-2$ transitions between them. Together they give $2l-4$. At $l=2$ the final record still returns, yet this part of the response vanishes. Changing the order of four encounters requires $l\ge4$.

With $K(u)=e^{-uL}$ a projected vector takes the form

```math
\psi_{\rm active}(P,u)=P K(u)\psi_{\rm support},
```

where $P$ is the active projector. The trace $H(u)$ from [§06.1](#061-standard-reading-of-evolution-and-forgetting) is a scalar. The operator $K(u)$ acts on vectors. Neither the heat step nor the projection need preserve their norm.

The two projections satisfy

```math
\Pi_{active}+\Pi_{archive}=I,
\qquad
\Pi_{active}\Pi_{archive}=0.
```

## 06.5 Forgetting maps as typed quotients

A forgetting map restricts the information available to the next test. For instance, let $`\{P_j\}`$ be mutually orthogonal projections summing to the identity. The dephasing map is

```math
\Delta(\rho_N)=\sum_j P_j\rho_N P_j .
```

This map preserves the trace and the probabilities $\operatorname{Tr}(P_j\rho_N)$, by cyclicity and orthogonality. Here $\Delta$ acts on matrices, unlike the test in [§06.2](#062-role-of-this-book). A single compression $P\rho P$ can lose trace. A partial trace over $B$ acts on $\mathcal H_A\otimes\mathcal H_B$ and preserves trace. The direct sum of [§06.4](#064-activearchive-decomposition) supplies no tensor decomposition by itself.

**Which map was formalized?** For $n>0$, [`D0-FORGETTING-CHANNEL-PTP-001`](../03_FORMALIZATION/D0/Probability/ForgettingChannelPTP.lean#L28-L72) proves linearity, positivity and trace preservation for $M\mapsto(\operatorname{Tr}M/n)I$ on real matrices. [`D0-FORGETTING-CHANNEL-CP-001`](../03_FORMALIZATION/D0/Probability/ForgettingChannelCP.lean#L28-L48) uses complete positivity of complex matrix $\ast$-homomorphisms and instantiates the identity. To apply that argument one would need multiplicativity. For example, dephasing a qubit in the standard basis sends the swap $X$ to zero and $X^2$ to $I$. Complete positivity of the displayed dephasing map follows directly by replacing each $P_j$ with $I_k\otimes P_j$ at any amplification level $k$.

Let $\rho_A^{\rm fw}$ be the normalized dephased state of the finite window on subsystem $A$, acting on $K$. With $0\log 0=0$, its entropy is

```math
S_A^{D0}=-\operatorname{Tr}_{K}\!\left(\rho_A^{\rm fw}\log\rho_A^{\rm fw}\right).
```

Stationarity of one state leaves the observable algebra undetermined. The identity channel fixes every state on a qubit while the Pauli matrices $X$ and $Z$ obey $XZ=-ZX$.

Complete dephasing in a fixed basis does give a commutative
range. Indeed the images are diagonal in that basis. For block
dephasing the range can retain a full matrix algebra on each block. The difference matters for a claim of classicality.

## 06.6 Two contractions and their indices

Let $p$ be the positive solution of $p+p^2=1$, so $p=\varphi^{-1}$.
Repeating a step with continuation weight $p$ gives

$$
Q_N=Q_0 p^N=Q_0\varphi^{-N}.
$$

[Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) also defines the asymmetry

$$
\delta_0=\frac{1}{2\varphi^3}=\frac{\sqrt5-2}{2}.
$$

Suppose nonnegative error bounds obey the first inequality below at every step.
Induction gives the second.

$$
e_{k+1}\le\delta_0 e_k,\qquad e_k\le\delta_0^k e_0.
$$

The ratios $p$ and $\delta_0$ are different. The first counts repeated
continuation. The second bounds a chosen refinement. To use both for a physical procedure, show which operation advances each
index. The geometric estimate needs the step inequality
throughout the sequence. A slower decay such as $e_k=1/(k+1)$
also tends to zero and does not satisfy that inequality.

### 06.6.A Step weights and the golden split

**Two ways to specify the split.** Take $W_{\rm ext}=x$, $W_{\rm int}=1-x$, $1/2\le x<1$. If the weight of a write is the product of two identical step weights $x$, then $1-x=x^2$ and the [unique positive root](../03_FORMALIZATION/D0/Phi.lean#L7-L18) is $p=\varphi^{-1}$. Below we leave the return length free.

In the [tick model](../03_FORMALIZATION/D0/IM/FractalTick.lean#L25-L66) (`D0-IM-002`), $A_{n+1}=p A_n$ and $B_{n+1}=B_n+p^2 A_n$. The sum stays constant and $A_0>0$ implies $A_n>0$ at every finite step. The [matrix example](../04_CERTIFICATES/vp_fractal_tick_informational_mechanics.py#L4-L32) tests one orthogonal block and ten steps. The messages about the order of time and an external observer are printed labels with no corresponding test there.

**What must survive a prefix?** Keep signed differences between finite sums of the two masses. They form $G_x=\mathbb Zx+\mathbb Z(1-x)=\mathbb Z+\mathbb Zx$. Repeat the split independently after the outcome of weight $x$ (use the designated first outcome in a tie). The two new masses $x^2,x(1-x)$ generate $xG_x$. Allow the same comparisons in both directions, with the original unit. This means $xG_x=G_x$. Comparing masses by subtraction does not create a negative probability.

**Two finite checks.** Both groups contain $x$. To translate the other generator each way, exhibit four integers satisfying

$$
x^2=a+bx,\qquad 1=x(c+dx).
$$

Given those counts, another observer can check the two equalities and translate every signed sum. For example, $m+nx$ goes to $na+(m+nb)x$ on multiplication by $x$. A real rescaling or a rational change of unit would change the test.

**Why it works.** The first equality makes $x$ irrational. Otherwise choose the least positive integer $k$ with $kx=m$ integral. Then $0<m<k$ and $mx=ka+bm$ is integral. Substitution into the second equality now gives $ad=1$ and $c+bd=0$. If $a=-1$ then $2<b=x+1/x\le5/2$, impossible. Thus $a=1$ and $-3/2\le b=x-1/x<0$, so $b=-1$. Conversely $p$ works with $(a,b,c,d)=(1,-1,1,1)$. Even the other branch preserves the group since $p^2G_p=pG_p=G_p$. The ordered pair is $(p,p^2)$ and the first share gives $Q_N$ above.

**Error tolerance.** If the integer map with columns $(0,1),(a,b)$ has an integer inverse then its determinant $-a$ is a unit. Put $e=|x^2-a-bx|$. For $e<(1-x)^2$ only $(1,-1)$ is possible, with $|x-p|=e/(1+x+p)$. Indeed set $r=x^2-a-bx$. For $(a,b)=(1,-2)$ and $(-1,2)$ we have $r\ge(1-x)^2$. For $(1,0)$ and $(-1,3)$ we have $r\le-(1-x)^2$. These follow from $1/2\le x<1$. Monotonicity in $b$ excludes all more distant integers. The pair $(-1,2)$ attains the threshold. An approximate fit alone cannot certify the integer inverse.

The Lean proofs cover the [generator test](../03_FORMALIZATION/D0/Phi.lean#L22-L66), [error and equivalence](../03_FORMALIZATION/D0/Phi.lean#L69-L133) and [products over a specified finite set](../03_FORMALIZATION/D0/Phi.lean#L177-L185). [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) tests each hypothesis. An equal split remains internally describable. M1 alone leaves open whether the device requires exact translation of these signed sums, which share represents transport and how many physical ports exist (`D0-PORT-GOLDEN-SPLIT-BRIDGE-001`).

### 06.6.B Finite depth and the observer's stopping rule

Fix a resolution threshold for a particular test. On the inward ladder the successive levels are

```math
\delta_{-n}=\delta_0^{\,n+1},\qquad n\ge0,\qquad
\frac{\delta_{-(n+1)}}{\delta_{-n}}=\delta_0.
```

Their geometric decay ensures that the level falls below every positive threshold in finitely many steps. This does not require a level to equal the threshold.

**DEF 54.2.** For the chosen internal threshold take

```math
\varepsilon^2=\varphi^{-16}\approx 4.531038537848\times10^{-4},
\qquad \kappa=\min\{n\ge0:\delta_0^{\,n+1}\le\varepsilon^2\}.
```

Here $\delta_0^3\approx0.00164445$ and $\delta_0^4\approx0.00019410$, so $\kappa=3$. Equivalently, multiplying the two comparisons by $\varphi^{16}$ gives $\varphi^7/8>1$ and $\varphi^4/16<1$.

This is a stopping rule on the specified ladder. Applied directly to $Q_N/Q_0=\varphi^{-N}$ for $Q_0>0$, the same threshold gives $N=16$. A universal ultraviolet cutoff or a bound on the history length would require further identifications.

**Endpoint storage versus process storage.** A step of [§03.26.4](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03264-golden-transfer-into-retained-correlations) applies $`G=\left(\begin{smallmatrix}\sqrt p&-p\\p&\sqrt p\end{smallmatrix}\right)`$ to a qubit and copies the output basis label coherently into a fresh blank bit. If the record is inaccessible, the local channel $\Phi$ keeps just the diagonal of $G\rho G^\dagger$. Put $Z=\operatorname{diag}(1,-1)$, $M=G^\dagger ZG$ and $c=p-p^2=p^3$. After $n\ge1$ steps with no interventions,

$$
\Phi^n(\rho)=\tfrac12\big(\operatorname{Tr}(\rho)I+c^{n-1}\operatorname{Tr}(M\rho)Z\big).
$$

The first step gives the diagonal contrast $\operatorname{Tr}(M\rho)$. On a diagonal input each subsequent step multiplies the contrast by $c$.

Use the unnormalized Choi matrix $J(\Lambda)=\sum_{ij}E_{ij}\otimes\Lambda(E_{ij})$ with matrix units $E_{ij}$. Then $J(\Phi^n)=(I\otimes I+c^{n-1}M^{\mathsf T}\otimes Z)/2$. Since $M^{\mathsf T}$ and $Z$ each have eigenvalues $1,-1$, the endpoint eigenvalues are $(1\pm c^{n-1})/2$, each twice. The rank is 2 at $n=1$ and 4 thereafter.

With every input and output accessible to interventions, feed one half of a fresh maximally entangled pair into each slot and retain the outputs. For independent uses the unnormalized process matrix is $J(\Phi)^{\otimes n}$, up to permutation of factors. The one-step $J(\Phi)$ is a rank-two projector, so the process matrix has rank $2^n$ and trace $2^n$.

A closed implementation from a pure preparation with no discarded records needs final purifying dimension at least $2^n$ by Schmidt rank. Retaining one fresh bit per step attains it. For the trace distance $`\epsilon=\tfrac12\|\omega-\widetilde\omega\|_1`$ between the target and simulated **normalized** process matrices,
a purifying dimension $D$ gives $\operatorname{rank}\widetilde\omega\le D$, hence $\epsilon\ge\max(0,1-D/2^n)$. Indeed the support projector of $\widetilde\omega$ accepts it with probability one and accepts $\omega$ with probability at most $D/2^n$. Measuring it gives the bound. This concerns
retained purifications with the full intervention interface. A device allowed to reset its registers has different storage requirements.

**A separating experiment.** In chronological order use $(\Phi,\mathrm{id},\Phi)$ or $(\mathrm{id},\Phi,\Phi)$. Both use three slots and give $\Phi^2$ at the endpoint. After slot one swap the system with a register prepared in the zero basis state.
The first schedule then applies one copy of $\Phi$ to that state, the second applies two. Their probabilities of a final zero differ by $(c-c^2)/2=(5\sqrt5-11)/2\simeq0.09017$. The auxiliary register retains the prior state. [GoldenProcessContext.lean](../03_FORMALIZATION/D0/Representation/GoldenProcessContext.lean#L13-L63) proves the distinction in Bloch coordinates.
[The exact calculation](../04_CERTIFICATES/process_memory_verify.py#L20-L90) checks the circuit and endpoint polynomial. It uses a 16-dimensional space for the system, two record bits and the auxiliary bit.

These are different tests of memory. The bound for general $n$ uses the product form of the process and purification. A physical application has to establish that the interventions and record retention are required on the device. It also has to relate $n$ to any refinement depth.

### 06.6.C From steps to continuous and symbolic descriptions

**Continuous envelope.** For $A_0>0$, a positive continuous $A$ on $\mathbb R$ with $A(1)=A_0/\varphi$ and $A(s+t)=A(s)A(t)/A_0$ has $\log(A/A_0)$ continuous and additive. Its value at one fixes $A(s)=A_0e^{-s\log\varphi}$
([`env_unique`, `env_cocycle` and `env_restricts_to_ladder`](../03_FORMALIZATION/D0/IM/ContinuumFromFractalTick.lean#L61-L107) in `D0.IM.ContinuumFromFractalTick`, `D0-PHI-LADDER-SEMIGROUP-001`). The [finite check](../04_CERTIFICATES/vp_phi_ladder_semigroup.py) tests the recurrence through 16 ticks. Multiplication by $e^{\sin(2\pi s)}$ preserves all integer samples but changes $A(1/4)^2/(A_0 A(1/2))$ from $1$ to $e^2$. A [smooth limit](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0726-graph-distance-signature-and-the-smooth-limit) requires separate evidence (`D0-SMOOTH-MANIFOLD-PASSPORT-001`).

**What is unique?** Put $`S=\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)`$. For $\pi=(x,y)$ with $x+y=1$, the equation $\pi S=\varphi\pi$ gives $1=\varphi x$ and hence $\pi=(p,p^2)$ (`D0-PHI-CYLINDER-TRACE-UNIQUE-001`, [`vp_phi_cylinder_trace_unique.py`](../04_CERTIFICATES/vp_phi_cylinder_trace_unique.py)). Two different symbolic spaces use this matrix.

1. As an adjacency matrix $S$ forbids `bb`. The shift preserves the point mass at the constant word `a` and the uniform measure on the period-two orbit `ab`. Mix them with weights $1-2p^2$ and $2p^2$. The mixture has letter frequencies $(p,p^2)$ and gives `aaa` mass $1-2p^2>0$.
2. As an incidence matrix $S$ counts letters of $\sigma(a)=ab$, $\sigma(b)=a$. The Fibonacci word contains neither `bb` nor `aaa`. Each `b` is the end of `ab`,
  and `aaa` would require at least the first two letters to be single-letter images of consecutive `b`s. Here letter counts transform by $S$, whose dominant eigenvalue is $\varphi$ and other eigenvalue is $-p$. Dividing by word length gives limiting frequencies $(p,p^2)$.

For the **two-sided Fibonacci substitution hull** $X_\varphi$, the positivity of all entries of $S^2$ gives primitivity. [Damanik, Theorem 2.21](https://arxiv.org/pdf/math/0509197#page=9) gives minimality and unique ergodicity. The irrational limiting letter frequencies exclude a finite orbit as the whole hull. Minimality then excludes every periodic orbit. The
shift is a minimal homeomorphism on an infinite compact metric space. [Phillips, Tracial states and invariant measures](https://pages.uoregon.edu/ncp/Courses/SeoulCrossedProducts/Lecture3/Lecture3_Print.pdf#page=16) identifies tracial states of the crossed product with invariant probability measures by restriction. Thus there is a
unique **tracial state** on $C(X_\varphi)\rtimes\mathbb Z$. This is the external step in `D0-PHI-CSTAR-PASSPORT-001`. [The program](../04_CERTIFICATES/vp_phi_cstar_passport.py#L37-L61) checks registry entries and wording. The larger shift in item 1 has multiple invariant measures.

**Which codings agree?** For $w_n=\sigma^n(a)$ we have $w_0=a$, $w_1=ab$, $w_{n+1}=w_nw_{n-1}$ for $n\ge1$ since $\sigma^n(b)=\sigma^{n-1}(a)$. Thus substitution
and concatenation give the same nested prefixes at every depth (`D0-PHI-STURMIAN-PROFINITE-CODE-CONJUGACY-001`, [`vp_phi_sturmian_profinite_code_conjugacy.py`](../04_CERTIFICATES/vp_phi_sturmian_profinite_code_conjugacy.py)).
The independent integer-floor comparison in `D0-PHI-STURMIAN-CYLINDER-CONJUGACY-001` ([`vp_phi_sturmian_cylinder_conjugacy.py`](../04_CERTIFICATES/vp_phi_sturmian_cylinder_conjugacy.py)) checks 4181 letters
and $L+1$ distinct factors for $1\le L\le11$. The [geometric Markov partition](#0630a1-toral-markov-coding-and-its-boundary) concerns a different system. The [formal statement](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean#L18-L30) for `D0-ADLER-WEISS-PARTITION-OWNER-001` takes both the entropy and coding witnesses as inputs.

**Matching the archive.** [`D0-STURMIAN-REFINEMENT`](../03_FORMALIZATION/D0/Integration/V15/Refinement.lean#L78-L84) gives a determinant and a trace. It still needs a map between the substitution levels and the archive refinements (`PRIM-STURMIAN-REFINEMENT-OWNER`). The following checks narrow the possible identifications (`D0-STURMIAN-REFINEMENT-DISCHARGE-NOGO-001`, [`vp_sturmian_refinement_discharge_nogo.py`](../04_CERTIFICATES/vp_sturmian_refinement_discharge_nogo.py)).

- The normalized scene roots of $160x^2-480x+359$ are $3/2\pm\sqrt{10}/40$ (historical label `D0-WINDOW-SCALE-DISCRIMINANT-FORCED-001`). Neither belongs to $\mathbb Q(\sqrt5)$. Indeed $\sqrt{10}=a+b\sqrt5$
  with rational $a,b$ would give $ab=0$ and either $a^2=10$ or $b^2=2$. Yet the roots have rational product $359/160$ and are realized by $`\left(\begin{smallmatrix}0&-359/160\\1&3\end{smallmatrix}\right)`$. The product lies strictly between $\varphi$ and $\varphi^2$, excluding every integer power of $\varphi$.
- The [matrix](#068-normalized-discrete-evolution-step-operator) $`T`$ has trace $-1$ and $S$ has trace $+1$, so they are not similar. Both reverse orientation and $S=T^{-1}$. For every positive $m$, $S^m$ and $T^m$ fix the same points on the torus.

These obstructions exclude the proposed scalar match and forward similarity. They leave other maps open.

## 06.7 Time as invariant registration and the causal section

Choose internal units with

$$
\ell_0^{\rm D0}=1,\qquad \tau_0^{\rm D0}=1,\qquad c_{\rm D0}=\ell_0^{\rm D0}/\tau_0^{\rm D0}=1.
$$

[Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) assigns a laboratory duration $\tau_{\rm SI}=h/(38m_ec^2)$ using its cycle count and mass calibration. [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) considers the gravitational application. Neither unit convention selects an order.

### What can select an arrow?

Consider three proposed mechanisms.

1. **Noncommutation.** With column vectors $JY$ applies $Y$ first. The two orders differ on a specified input ([§06.8.S](#068s-static-to-dynamics-closure)). Both products are deterministic. A test that accepts only one must be justified on the actual record.
2. **Fusion.** Under [the Fibonacci rule](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0161b-quadratic-response-and-fibonacci-fusion) $\tau\otimes\tau=1\oplus\tau$, the positive dimension satisfies $d^2=1+d$ and hence $d=\varphi>1$. An invertible simple object has dimension one, so $\tau$ has no tensor inverse in the Fibonacci
  category. Its incidence matrix $S$ still has an integral inverse. To infer an irreversible state update specify a channel and what information is discarded.
3. **Hyperbolicity.** The toral map $T$ expands in one direction and contracts in another. Its inverse exchanges the roles of the stable and unstable lines. A stable line alone cannot select the time orientation.

The [review of proposed routes](../02_REGISTRY/forcing_routes.json) concerns these inferences. For a direction supplied by coarse-graining one has to specify the test algebra, initial conditions, admissible operations and entropy inequality.

## 06.8 Normalized discrete evolution step operator

Define the integer toral automorphism $x\mapsto Tx\bmod\mathbb Z^2$ on $\mathbb R^2/\mathbb Z^2$ by

```math
T=\begin{pmatrix}0&1\\1&-1\end{pmatrix},\qquad
\chi_T(\lambda)=\lambda^2+\lambda-1,\qquad
\operatorname{spec}(T)=\{\varphi^{-1},-\varphi\}.
```

Its determinant has absolute value one, so it preserves Haar probability. The signed trace is $\operatorname{Tr}(T^n)=(-1)^n L_n$ with $L_0=2$, $L_1=1$ and $L_{n+2}=L_{n+1}+L_n$. See [`toral_volume_conservation_square`](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L23-L40) and [`trace_T_pow_eq_signed_lucas`](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L88-L110) (`D0-TORAL-AUTOMORPHISM-GALOIS-BALANCE-001`).

### 06.8.W Determinant and orientation

By Vieta's formula the product of the eigenvalues is $-1$, equal to [the scalar](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#017-four-roles-of-the-terminal-operators) $`\varphi\psi`$ with $\psi=-1/\varphi$. Thus $\det(T^n)=(-1)^n$. The least positive orientation-preserving power is $T^2$ with eigenvalues $\varphi^{-2},\varphi^2$.

**What returns after two ticks?** For integer bilinear forms, $T^{\mathsf T}BT=B$ implies $B=0$. The [two-tick equation](../03_FORMALIZATION/D0/Dynamics/TwoTickSymplectic.lean#L93-L135) gives

```math
 (T^2)^{\mathsf T}BT^2=B\quad\Longleftrightarrow\quad
 B=\begin{pmatrix}-a&a-b\\ b&a\end{pmatrix},\qquad a,b\in\mathbb Z.
```

For $(a,b)=(0,-1)$ this gives the standard alternating form. For $(2,1)$ it gives a symmetric form of determinant $-5$. [One tick negates both](../03_FORMALIZATION/D0/Dynamics/TwoTickSymplectic.lean#L11-L48). In [rational coordinates](../03_FORMALIZATION/D0/Dynamics/TwoTickSymplectic.lean#L137-L164) the two-tick map is $(q,r)\mapsto(q-r,-q+2r)$, giving $q_{j+2}=3q_{j+1}-q_j$ when $j$ counts pairs of ticks (`D0-TWO-TICK-SYMPLECTIC-GENERATOR-001`). Interpreting these as physical position and momentum requires a separate identification.

### 06.8.M Toral time and the external modular-flow bridge (Tomita-Takesaki)

[Pillet, Theorem 6 and Definition 7](https://pillet.univ-tln.fr/data/pdf/Tomita-Takesaki_theory.pdf#page=2) gives the modular automorphism group for a von Neumann algebra with a faithful normal state. For a full matrix algebra with invertible density
$\rho$, one convention gives $\sigma_s(O)=\rho^{is}O\rho^{-is}$. The maximally mixed state yields the identity flow. A projection or a subsystem split alone guarantees neither a faithful state nor nontrivial modular motion.

In a basis diagonalizing $\rho$, each matrix unit $E_{ij}$ acquires the factor $(\rho_i/\rho_j)^{is}$ of modulus one. Hence for real $s$, $\sigma_s$ preserves the Hilbert–Schmidt norm. It cannot act on a finite invariant linear subspace with
an eigenvalue of modulus $\varphi$. The [Lean implication](../03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean#L13-L25) takes the identification with time as input. Applying it to $T^n$ needs a representation, state, clock and comparison map. See [§06.30a](#field-degree-state-space-and-signature) for the distinction from a discrete modular group.

### 06.8.K Entropy of the memory-torus automorphism

For normalized Haar measure, [Example 4.2](https://ems.press/content/book-chapter-files/27393#page=8) sums $\log|\lambda|$ over the expanding eigenvalues, with multiplicity. Thus $h_{\rm KS}(T)=\log\varphi$ nats per iteration. The same holds for $T^{-1}$. The [proposed spacing](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0905-which-quantity-would-be-tested) $`I_f`$ needs a transfer to an observed frequency statistic.

<a name="068f-phenomenological-time-as-the-feshbach-schur-archive-circulation-delay"></a>
### 06.8.F The Feshbach–Schur archive-circulation delay

Take complementary orthogonal projections $P_N,Q_N$ of ranks 3 and 30 on the stated finite space. The direct block is $P_N U_N P_N$. In the equation $U_N(x+y)=x+y$ take $x=P_N x$, $y=Q_N y$. The second row gives $(I-Q_NU_NQ_N)y=Q_NU_NP_Nx$. If the left operator is invertible on the complement, substitution in the first row gives $\mathcal W_{\rm eff}x=x$, where

```math
\mathcal W_{\mathrm{eff}}
= P_N U_N P_N
+ P_N U_N Q_N\,(I - Q_N U_N Q_N)^{-1}\,Q_N U_N P_N.
```

For $\rho(Q_N U_N Q_N)<1$ the finite-dimensional Neumann series converges and gives

```math
\mathcal W_{\mathrm{eff}}
= P_N U_N P_N
+ \sum_{k=0}^{\infty} (P_N U_N Q_N)\,(Q_N U_N Q_N)^{k}\,(Q_N U_N P_N).
```

The exponent $k$ counts internal factors $Q_N U_N Q_N$. Including entrance and exit, each summand in the series contains $k+2$ applications of $U_N$. At $k=0$ it is $P_NU_NQ_NU_NP_N$. The direct block stands outside the sum. For $U_N=-I$ the inverse on the archive is $I/2$ but the archive series alternates. The coupling blocks vanish in that example, so the series **after compression** is still defined.

For a nonzero excursion let $U_N$ exchange one active basis vector with one archive vector and act as $I$ on the remaining active vectors and $-I$ on the remaining archive. The exchanged component returns on the second application. Its contribution is entirely in $k=0$. The other archive modes keep the full archive spectral radius at one. [Five exact permutation tests](../04_CERTIFICATES/vp_feshbach_schur_time_delay_owner.py) check the direct and return terms separately.

For a density $\rho_N$ on the active subspace, the one-step probability of entering the complement is

```math
\Delta B_N(\rho_N) = \operatorname{Tr}(F_N\,\rho_N),
```

with $F_N=(Q_N U_N P_N)^\dagger (Q_N U_N P_N)$ for unitary $U_N$. Indeed [§05.27](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0527-cvft-operator-admissibility) gives $0\le F_N\le P_N$. This outgoing weight does not subtract possible returns. Accumulating it as a history requires a record of each event.

### Finite graph dynamics and the normalized step

For symmetric nonnegative adjacency $A$ and strictly positive degrees, write $D=\operatorname{diag}(A\mathbf1)$. The normalized operator is

$$
M=D^{-1/2}AD^{-1/2},\qquad \rho(M)=1.
$$

Indeed $M$ is similar to the stochastic matrix $D^{-1}A$, which fixes the constant vector and has infinity norm one. Symmetry gives $`\|M\|_2=1`$. The [archived paid return](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1356-L1408) denotes the actual weighted step by $T$, a different operator from the torus matrix above. Transferring the normalization would require proving spectral radius one on the same clock. Rescaling first can erase the very cost factor under investigation.

For a route $\gamma$ and an isometry

```math
\mathcal U_\gamma: \mathcal H_{active}(a)\longrightarrow\mathcal H_{active}(b),
```

with $R_a\ge0$, $\operatorname{Tr}R_a>0$ and an effect $0\le\Pi_b\le I$, the probability is

```math
P(b|a,\gamma)= \frac{\operatorname{Tr}(\Pi_b\,\mathcal U_\gamma R_a\mathcal U_\gamma^\dagger)}
{\operatorname{Tr}(R_a)}.
```

The numerator lies between zero and $\operatorname{Tr}R_a$ by the effect bounds, cyclicity and $\mathcal U_\gamma^\dagger\mathcal U_\gamma=I$. For a sum of probabilities equal to one, use a complete family of effects on the same output state.

## 06.8.S Static-to-dynamics closure

[StaticToDynamicsOwner.lean](../03_FORMALIZATION/D0/Evolution/StaticToDynamicsOwner.lean#L43-L58) combines three finite statements (`D0-STATIC-TO-DYNAMICS-OWNER-001`, [`vp_static_to_dynamics_owner.py`](../04_CERTIFICATES/vp_static_to_dynamics_owner.py)). Applying them to one physical evolution requires identifying the state, update, readout and clock.

**I. Order.** With column convention $Je_0=e_1$, $Je_1=e_2$, $Je_2=Je_3=0$, and $Ye_2=Ye_3=e_3$, $Ye_0=Ye_1=0$, we get $J^3=0$, $Y^2=Y$ and $[J,Y]e_1=-e_3$.
Thus measuring the last coordinate separates the orders on this input ([`D0-JY-NONCOMMUTATIVE-ORDER-OBSTRUCTION-001`](../03_FORMALIZATION/D0/Evolution/JYNoncommutativeOrderObstruction.lean#L62-L78), [`vp_jy_noncommutative_order_obstruction.py`](../04_CERTIFICATES/vp_jy_noncommutative_order_obstruction.py)). The projection $Y$ is oblique. It sends two different basis vectors to the same vector.

An [independent binary selector](../03_FORMALIZATION/D0/Evolution/JYNoncommutativeOrderObstruction.lean#L169-L178) assigns costs 0 and 1 to the ordered and commuting policies. It selects the first at those costs (`D0-TIME-ARROW-ORDERED-SELF-READOUT-001`). Deriving this cost or a universal obstruction on other carriers remains open (`JY-UNIVERSAL-COMMUTING-READOUT-OBSTRUCTION`).

**II. Delay.** The [Lean structure `ArchivePathTerm`](../03_FORMALIZATION/D0/Evolution/FeshbachSchurTimeDelayOwner.lean#L69-L95) stores $k$. Both `archiveCirculations` and `tickIndex` read that field (`D0-FESHBACH-SCHUR-TIME-DELAY-OWNER-001`, `D0-ARCHIVE-NEUMANN-TICK-OWNER-001`). For the full archive Neumann series in [§06.8.F](#068f-the-feshbachschur-archive-circulation-delay) require $\rho(QUQ|_{\operatorname{ran}Q})<1$. Each excursion uses $U$ exactly $k+2$ times. The formal identity on indices alone supplies no convergence estimate or physical duration.

**III. Weight.** If the split $p_k+p_k^2=1$ governs each step $A_{k+1}=p_k A_k$ with $0<p_k<1$, then $A_k=A_0\varphi^{-k}$ ([`repeated_split`](../03_FORMALIZATION/D0/Evolution/PhiFractalTickDynamics.lean#L16-L37), `D0-PHI-FRACTAL-TICK-DYNAMICS-OWNER-001`). [Section 06.6.C](#066c-from-steps-to-continuous-and-symbolic-descriptions) specifies the assumptions determining its continuous envelope (`D0-CONTINUOUS-TIME-SEMIGROUP-ENVELOPE-001`, `D0-IM-003`). `D0-DYNAMICS-NOT-PRIMITIVE-CERT-CLOSED-001` extracts the commutator inequality and the recurrence for `ladderAmount` from the conjunction. Applying the split to every actual return remains open.

**Hamiltonian comparison.** [Shi, Moessner, Alert and Bukov](https://www.nature.com/articles/s41567-026-03317-0) give an embedding for specified nonreciprocal interactions using auxiliary variables and a constraint. See also [the preprint](https://arxiv.org/abs/2505.05246). The [formal comparisons](../03_FORMALIZATION/D0/Bridge/ConstrainedHamiltonianEmbeddingPassport.lean#L82-L107) give $3+3-3=3$ and record that the archive has **not** been identified with the auxiliary variables (`D0-FESHBACH-CONSTRAINT-SUBMANIFOLD-BRIDGE-001`). The statement used for `D0-FLOQUET-NONRECIPROCAL-DYNAMICS-BRIDGE-001` is $J_{\rm symp}^2=-I$. The [integration check](../04_CERTIFICATES/vp_static_dynamics_hamiltonian_bridge_integration.py#L30-L53) compares registry entries and source text (`D0-STATIC-DYNAMICS-HAMILTONIAN-BRIDGE-INTEGRATION-001`).

**Which motion preserves the constraint?** In a canonical pair $(q,r)$, the swap fixes $r=q$ and squares to the identity. Yet the symplectic flow $(q,r)\mapsto(q+tr,r)$ of $H=r^2/2$ moves $(1,1)$ off the diagonal at $t\ne0$. Even requiring preservation leaves the motion open. In three pairs set $H(q,r)=(r-q)\cdot V(q)$ for a smooth vector field $V$. Hamilton's equations give

$$
 \dot q=V(q),\qquad \frac{d}{dt}(r-q)=-DV(q)^{\mathsf T}(r-q).
$$

Thus $r=q$ persists on the interval of existence both for $V(q)=q$ and for $V(q)=-q$. The standard symplectic form vanishes on pairs of tangent vectors $(u,u),(v,v)$. [These controls](https://github.com/gvakhrushev/d0_15/blob/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29/inputs/formal_passports.py#L67-L84) test the finite implications. A particular driven system needs its own Hamiltonian, preparation and map to the measured step.

**Heat observable.** The mean spectral value $E(u)=-\partial_u\log H(u)$ depends on which modes enter $H$ ([`D0-REHEATING-ENERGY-BUDGET-OWNER-001`](../03_FORMALIZATION/D0/Cosmology/ReheatingEnergyBudgetOwner.lean#L58-L66)).

[Book 08 §08.49](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0849-rank-heat-and-the-cmb-proxy) uses the combinatorial scene Laplacian. With all modes and heat weights, $E(0)=718/33$ and $E(u)\to0$ as $u\to\infty$. For the proposed covariance the constant mode is removed before normalization. Its mean is $718/32$ at zero and tends to 20 under those weights. The [finite bound](../03_FORMALIZATION/D0/Cosmology/PhasonInitialCovariance.lean#L67-L76) uses positive weights on the nonzero levels and gives $[20,33]$ (`D0-REHEATING-PHASON-INITIAL-DATA-OWNER-001`).

## 06.9 Phase transport and quantum emergence

On the [finite Hilbert space of §01.5](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#015-finite-hilbert-stage-response-and-halt) take a positive matrix $\rho_N$ of trace one. A unitary $U_N$ induces the channel

```math
\rho_N\mapsto U_N\rho_NU_N^\dagger.
```

The eigenvectors rotate by $U_N$ with unchanged eigenvalues. This preserves positivity, trace and von Neumann entropy. An output effect $0\le E\le I$ has probability $\operatorname{Tr}(\rho_N U_N^\dagger E U_N)$ by cyclicity. Two successive steps $U_1,U_2$ give conjugation by $U_2U_1$. To derive this model from registration one must justify the complex amplitudes, inner product and reversible law.

Write the proposed interpretation as

```math
\mathcal F_Q:D0\to QM,
```

and give the state map, compiled operations and effects. Check that each allowed step commutes with translation and that the translated tests recover the specified answers. An injective encoding of outcomes then preserves and reflects equality of the tested profiles. [Book 02 §02.3](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#023-proof-ownership-rule) shows what can go wrong with additional target tests. A continuum completion further requires compatible finite windows and convergence estimates.

## 06.9a Tiling-hull ordered finite evolution

A separate model translates a tiling and reads a finite window around the origin. Moving the window by a tile on a transversal can induce a symbolic shift. Distinguish that discrete return map from real translations of the full hull.

The data required at each step are the tiling space and topology, the translation
or return map, the window and the measured quantity. For a limit of window
averages, supply the invariant measure and convergence theorem. A gap label also
needs a fixed operator and a persistent spectral gap on that hull ([§05.10a](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0510a-gap-label-certificate-discipline)).

In the [Fibonacci example](#066c-from-steps-to-continuous-and-symbolic-descriptions) the same sequence of symbols
can be realized with different tile lengths. Doubling all lengths preserves
symbolic adjacency and doubles the translation distances. A symbolic
match alone cannot fix elapsed time or a propagation velocity.

## 06.10 Uncertainty as a finite-window protocol

A finite-window protocol may postulate the dimensionless budget

```math
\Delta_J\Delta_\partial\ge 1.
```

Here $J$ labels action resolution and $\partial$ labels boundary resolution. Neither denotes the order operators of [§06.8.S](#068s-static-to-dynamics-closure). Specify the two widths, their normalization and the operation enforcing the budget. For standard deviations of Hermitian matrices, noncommutation alone gives no such lower bound. Take the bit flip $X$ and $Z=\operatorname{diag}(1,-1)$. Then $XZ=-ZX$, yet in the zero basis state the widths are $1$ and $0$ respectively.

## 06.11 Evolution of scales

A change of scale may alter the retained variables
and the effective operator. Track each coefficient
through this change. Reuse the action scale $\Lambda_{\rm act}$
of [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) where the same process supplies it.

Three questions test a proposed scale relation.

1. What map carries the input state and
  action to the next scale? Specify the
  fields that are averaged or eliminated and the boundary data that remain.
2. Which coefficient transforms under this map, and with what units?
  Match a dimensionless ratio before applying a laboratory calibration.
3. Does the relation hold on every required input or only at one
  chosen window? For a limit, track the error after any rescaling.

[Follow the units through the transfer](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0316-how-a-change-of-scale-propagates). A scale or threshold fitted to the data belongs to the
comparison. Report it even when its numerical value is later held fixed.

## 06.12 Runtime coefficient readout sequence

Start from the [five proposed transfers](https://github.com/gvakhrushev/d0_15/blob/4f99c2c46e646d21ae5b9b0491da17bd1b094da0/01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#L294-L317)
and follow the inputs used in the current calculations.
Write $a=359/\varphi^2-\varphi^{-5}$ for the leading inverse coupling,
$q_{\rm mass}=(1+\delta_0^3)^{-1}$ for the mass factor and
$\pi_0=6\varphi^2/5$. The last column gives the
identification still needed in each case.

| Input | Target | Additional step |
|---|---|---|
| Electron length $\ell_0$ and depth $D_L=8\varphi^{99}(1+\delta_0/13)$ | $G_N^{\rm D0}=c^3(\ell_0/D_L)^2/\hbar$ | [§07.7](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) requires a length law and a physical gravitational normalization. The earlier reference to $\pi_0$ and holonomy supplies neither. |
| $a$ and the seam correction | $\alpha_{\rm D0}$ | Identify the [proposed inverse coupling](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law), scale and observable. |
| $T_W/T_Z=0.7767227212877189$ | $\sin^2\theta_W=1-T_W/T_Z$ in the mass convention | This is a [squared mass ratio](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector). Specify pole and radiative conventions before comparing it with the [carrier angle](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02133-hypercharge-and-carrier-weak-angle). |
| Two-way colour factor $2\cdot8$, degree $d_9=24$ on $V_9$ and adjacency rank $r=3$ | $\alpha_s^{\rm D0}(M_Z)=16\alpha_{\rm D0}q_{\rm mass}^{-6}(\pi_0/\pi)^{142/3}$ | Justify the [exponent](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02135-qcd-runtime-and-archive-scale) $`2d_9-2/r`$ and the renormalization scheme at $M_Z$. |
| $\Lambda_{\rm act}\varphi^5q_{\rm mass}^{-(d_9+2r)}$ | $\Lambda_{\rm QCD}^{\rm D0}\simeq226.229640$ MeV | The exponent uses $d_9+2r=30$. Derive its role and threshold matching given the [mass prescription](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03192-solving-the-coupled-boundary-problem). |

**Which electromagnetic input?** The [earlier calculation](https://github.com/gvakhrushev/d0_15/blob/4f99c2c46e646d21ae5b9b0491da17bd1b094da0/01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L829-L893)
supplied $q_{\rm res}=1.0000043305576405$ and used $a q_{\rm res}^{5/8+\delta_0/384}\simeq137.035999177578$.
The [count behind the exponent](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02136-analytic-proof-cell-for-the-electromagnetic-residual-exponent) leaves the factor itself open.
The seam prescription uses $a+\varphi^{-17}(1+\log(\varphi)\sin(12/5))\simeq137.035999150979$.
Taking the reciprocals separately gives $0.11799994384$ and $0.11799994386$ in the strong coupling row.
The archive scale in the last row uses neither correction.

Count the electron calibration once even when several rows use it.
Record any further input at its first use.

## 06.13 Tick-to-scattering comparison protocol

Use [§03.17](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0317-scattering-and-decay-comparisons) to specify the transfer from a finite transition probability to scattering data. A normalized adjacency $M$ need not be unitary. Give the law for the operation $\mathcal U_\gamma$ separately.

```math
\text{finite support}\to M\to\mathcal U_\gamma\to P(b\mid a,\gamma)\to\sigma_{\rm exp}.
```

The proposed calibration is

```math
\sigma_{D0\to exp}=\ell_0^2\,\mathcal J_{exp}\,P_{D0},\qquad
\ell_0=\frac{h}{38m_ec}.
```

Fix the channel, normalization and cuts defining $P_{\rm D0}$ before the comparison. With only one accepted channel its conditional probability is one even if the accepted events are arbitrarily rare. For a total cross section in area units, $\mathcal J_{\rm exp}$ must be dimensionless. Supply the flux, final-state measure, acceptance and the derivation of this conversion.

## 06.14 Archive pressure and the retained operator

Use the [direct sum of §06.4](#064-activearchive-decomposition) with $\mathcal H_A$ active and $\mathcal H_N$ the archive.
An example of a dimensionless detector threshold is

$$
\mathcal C_{\rm det}=\delta_0^8 I.
$$

This scalar operator has no information about the directions in which
the system responds to changes in the boundary. To define pressure one
needs a variable, a functional and a rule for what is held fixed. For example,
take the feedback contribution to $\log Z$ in [§05.27](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0527-cvft-operator-admissibility), for fixed $z$ and a differentiable finite matrix $F(V)$. Then

```math
\partial_V[-\log\det(I-zF(V))]
=z\,\operatorname{Tr}[(I-zF)^{-1}\partial_V F].
```

[Jacobi's formula](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#finite-deformation-and-pressure) gives this identity
where the inverse exists and a local logarithm
is defined. If $F$ is independent of $V$, this term vanishes even when $F\ne0$. If other terms depend on $V$, their derivatives must be included. For a discrete change use a finite
difference and specify its normalization.

A comparison with a survey requires more information. [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#086-three-different-pressure-quantities)
must specify the background, the observed quantity, the
redshift map and the relation between the derivative and physical
pressure. Fix these data before evaluating a survey residual.

## 06.15 Saturation, horizons and the gravity cross-reference

A detector can approach saturation when a normalized occupancy
$\sigma(R)\in[0,1]$ tends to one. State what capacity was counted, what
the readout uses and which limit increases $R$. The saturation
condition alone supplies no surface, causal cone or equation of state.

[Book 07 §07.9](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#079-boundary-horizon-and-retained-information) considers the additional horizon assumptions. An area
law needs a map from finite capacity to area, including its
normalization and the regime where it applies. A heat trace can test
that map only if it is computed for the same states and boundary.

## 06.16 Falsification rules for evolution claims

To challenge an evolution claim, keep the preparation and the allowed operations fixed.

1. Change the history while preserving the claimed sufficient state. If a permitted
  future test separates the histories, the state lost required information.
2. Exchange the order of two transformations. If all declared tests
  agree, their formal noncommutation has not established observable order.
3. Compute the probability and the entropy before and after an update.
  Test the actual normalization and choice of retained algebra.
4. Compare the time and scale assignments across
  sectors. A new calibration can change more than one prediction.
5. Repeat the external comparison with the frozen operator and declared input
  data. Changing a selection after the comparison invalidates an independent test.

Record the first failed implication and its consequence for the
next calculation. [Book 05 §05.9](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#059-what-a-negative-control-tests) gives the general evidence rules.

## 06.17 Claims inherited from the theorem database

Of the nineteen names below, three have their own entries in the
[registry](../02_REGISTRY/claims.csv). The other sixteen are
[historical labels](../02_REGISTRY/aliases.csv). Follow the corresponding argument
for its hypotheses. The three registered calculations are summarized below.

| Question | References | Where to check |
|---|---|---|
| Which distinctions can be addressed? | `D0-FOUND-002`, `D0-FOUND-003` | [Address and test](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0112-the-distinguishability-tuple-σ-def-111) |
| What selects the scene and the action? | `D0-SCENE-002`, `D0-ACTION-001` | [Finite action](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#033-action-as-a-finite-admissible-operator-stack) |
| How are a tick, a scale and a cycle defined? | `D0-METRO-001`, `D0-METRO-002`, `D0-PI0-001` | [Cycle and calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) |
| What is read out, transported or forgotten? | `D0-QM-001`, `D0-THERMO-001`, `D0-DYN-001` | [Retained tests](#065-forgetting-maps-as-typed-quotients) |
| What enters a scattering comparison? | `D0-VERTEX-001`, `D0-COLLIDER-001` | [Probability and area](#0613-tick-to-scattering-comparison-protocol) |
| Which matter inputs are used? | `D0-LEPTON-002`, `D0-PHOTON-001`, `D0-NEUTRINO-001`, `D0-COEFF-003` | [Lucas proposal](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#muon-ratio-from-the-lucas-proposal) and [couplings](#0612-runtime-coefficient-readout-sequence) |
| What physical maps are needed downstream? | `D0-GRAV-001`, `D0-COSMO-001`, `D0-COSMO-003` | [Gravitational depth](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) and [attenuation](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0871-a-conditional-attenuation-kernel) |

* `D0-METRO-002` counts 38 visits for the stipulated traversal and uses the supplied electron energy ([`vp_calibration_dag_and_lambda_section_rigidity_20260522.py`](../04_CERTIFICATES/vp_calibration_dag_and_lambda_section_rigidity_20260522.py)).
* `D0-LEPTON-002` gives $L_{11}+L_4=206$. The separate proposal $209-\sqrt5$ falls short of $206.7682830$ by between $0.00434$ and $0.00436$ ([`vp_charged_lepton_transfer_certificate.py`](../04_CERTIFICATES/vp_charged_lepton_transfer_certificate.py)).
* `D0-COSMO-003` maps the supplied scale $0.012763468417239953$ to $0.012648624753253252$ ([`vp_boundary_dark_survey_driver_kernel.py`](../04_CERTIFICATES/vp_boundary_dark_survey_driver_kernel.py)). A survey comparison still needs the physical window.

## 06.18 Cross-book boundary summary

Books 01–02 supply the finite operators and the definitions
of $p$ and $\delta_0$. Book 03 specifies the action
and its scale convention. Book 04 gives the matter readouts,
and Book 05 states how their evidence can be reused.

This book distinguishes three data that the physical arguments will need. The first is an order of registrations. The second is a description of what
can still be tested after each operation. The third is a cost and clock for implementing the sequence. Knowing the first two leaves the third open.

In [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations) this means identifying the actual history and
source before passing to field equations. In [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0840-the-observing-protocol) it means
specifying the discarded sector, the response operation and
the map to observations before using an empirical likelihood. [Book 09](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0907-a-residual-requires-a-sensitivity-test) asks whether the resulting test can distinguish two laws.

## 06.19 Integrated causal-information invariants

Fix a cut in the history and specify which interventions are still possible. In [§06.6.B](#066b-finite-depth-and-the-observers-stopping-rule) the two schedules have identical uninterrupted endpoint channels. The distinguishing swap occurs **after the first slot**, while their remaining operations differ. Once the final reduced states agree, any further common test acting solely on those states gives identical outcome laws.

**Different answers or different legal commands?** A state bit starts at zero. The first command
sets it to one and consumes the last unit. Further copies leave it at one and cost zero.
Every word is still legal. A test of the bit sees a change even though the [set of executable words](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidFutures.lean#L165-L208) is unchanged.

For a deterministic partial command law, suppose $w$ is executable and $w^n$ fails for some finite $n$. Take the least such $n$. Then
$w^{n-1}$ is legal initially and fails after the first $w$, since successful concatenation would execute
$w^n$. A [strict decrease of a natural stock](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidFutures.lean#L29-L59) on each successful repetition allows at most as many repetitions as the initial stock. The stopping point by itself leaves the size of each debit open.

For the finite measurement model specify how to address and register the states, how to read a quadratic response, what fixes causal order and which parts remain active.

For addresses $a_i$ and their recorded responses $R_{a_i}$ retain the equivalence class of the ordered record

```math
\mathfrak h_N=\big[(a_0,R_{a_0}), (a_1,R_{a_1}),\ldots,(a_k,R_{a_k})\big]_{\sim_{\rm D0}}.
```

As in [§01.8.3](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0183-typed-memory-from-future-continuations-and-atomicity-boundary), require the same legal continuations and equal answers to every required test on them. To see what a reduced state can omit, implement the dephasing of [§06.5](#065-forgetting-maps-as-typed-quotients) with orthonormal record states $|a\rangle$,

```math
V\psi=\sum_a P_a\psi\otimes|a\rangle,\qquad V^\dagger V=\sum_a P_a^2=I.
```

Tracing out the record in $V\rho_N V^\dagger$ gives $\Delta(\rho_N)$. Before tracing, the isometry retains the input and the off-diagonal blocks can enter joint tests ([§03.26.4](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03264-golden-transfer-into-retained-correlations) and [§06.24](#0624-forgetting-as-entropy-selected-coupling)).

## 06.20 Wilsonian RG as a typed forgetting map

A finite forgetting map describes which tests remain available. A Wilsonian comparison specifies an effective description at a lower scale. To connect the two, match the observables that must agree across scales.

Write the finite state update as

```math
\Delta_N:\rho_N \longmapsto \Delta_N(\rho_N),
```

and define the retained address, phase or depth observables. At the field-theory level fix the modes to be integrated out and a scheme $\mathsf S$. The proposed correspondence is

```math
\Delta_N
\quad\leadsto\quad
\mathcal R_{\mathrm{SM}}^{\mathsf S}(\mu \leftarrow \Lambda_{\mathrm{act}}),
```

where the right-hand side transports an effective description from the proposed matching scale to $\mu$. This use of $\Lambda_{\rm act}$ needs justification. For example, $M_Z$ lies **above** the [electron-based scale of about $`19.4`$ MeV](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units). Coarse graining from that scale to lower energies cannot by itself supply the $M_Z$ comparison of [§06.12](#0612-runtime-coefficient-readout-sequence).

For an observable this means

```math
O_{\mathrm{D0}}^{\mathrm{bare}}
\longrightarrow
O_{\mathrm{SM}}^{\mathsf S}(\Lambda_{\mathrm{act}})
\longrightarrow
O_{\mathrm{SM}}^{\mathsf S}(\mu),
```

where the first arrow is the dressing or matching prescription and the second runs the effective theory in the stated scheme.

A different field content or running law changes the comparison. Identify these choices before computing the residual.

### What would establish the correspondence?

**A diagram and a path**. Grouping finite histories by their loop count and vertices gives combinatorial data. A field-theory loop also has a measure,
propagators, momentum constraints, symmetries and signs. Derive those weights before identifying the two sums. A cycle count alone determines neither mass nor charge.

**A cutoff and a limit**. A fixed finite sum of finite terms converges. Uniform estimates are a different matter. Even $\sum_{j=1}^N 1/j$ grows without bound as $N$ increases.
At fixed size also exclude a singular inverse before using a resolvent. A finite resolution
$\kappa_k$ regulates only the quantities for which a bound at that resolution has been shown.

**Scale dependence**. A fine-to-coarse projection $\pi_{k+1\to k}$ may assign unresolved cycles to parameters at the lower level. Define
the effective parameters by requiring agreement on the retained observables and check that this prescription is consistent across successive steps.

For example, consider

$$
g(k)=\pi_{k+1\to k}(g(k+1))+r_k.
$$

The bound $`\|r_k\|\le b_k`$ alone need not determine the coupling. For an observable with Lipschitz constant $C_k$, omitting this remainder at fixed input changes
the output by at most $C_k b_k$. Now use the same fine input $g(m)=\widetilde g(m)$
and omit every remainder in $\widetilde g$. Suppose $\pi_{k+1\to k}$ has Lipschitz constant $L_k$ on the required inputs in the stated norms. Then

```math
e_k=\|g(k)-\widetilde g(k)\|\le b_k+L_ke_{k+1},\qquad
e_0\le\sum_{j=0}^{m-1} b_j\prod_{i=0}^{j-1}L_i.
```

Substitute backwards from $e_m=0$, using one for the empty product. Carry $C_0e_0$ into the final observable comparison. For instance, two errors bounded by $b$ give $e_0\le(1+L_0)b$ even with perfect initial agreement.

The actual projection, the law for these remainders and the link to a specified beta function are substantive inputs. M1 alone supplies no numerical recurrence for $g$. For a [specified affine law](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean#L98-L156), put $a_i(t)=a_i(0)+b_i t/(2\pi)$ with $b=(41/10,-19/6,-7)$. The combination $(b_2-b_3)a_1+(b_3-b_1)a_2+(b_1-b_2)a_3$ is constant for arbitrary initial values. For a common initial value and $t\ne0$, $(a_1-a_2)/(a_2-a_3)=218/115$. The [test with initial values](../04_CERTIFICATES/vp_track25_kottler_sm_rg.py#L137-L173) $(59,29,9)$ keeps the combination constant and gives a different ratio at the tested steps.

## 06.21 Claim-level RG bridge guardrail

When the preceding maps have been specified, write the result as

```math
O_{\rm SM}^{\mathsf S}(\mu)
=\mathfrak D_{\rm SM}^{\rm D0}(\mathsf S,\mu,\Lambda_{\rm act})[O_{\rm D0}^{\rm bare}].
```

The map $\mathfrak D$ includes both matching and running. State the field content, beta functions and thresholds. An extra free coefficient changes the inputs. Check whether the predicted observable varies with it. A coefficient in a direction invisible to all retained tests cannot be inferred from them.

## 06.22 Comparing a quotient with a prediction

Let $\Delta$ map a fine state to its retained description. If a proposed observable $f$ depends only on this description, it factors through the quotient,

$$
f=\bar f\circ\Delta.
$$

The criterion is equality of $f$ on every fibre of $\Delta$. Necessity follows by substitution. For sufficiency define $\bar f$ on the image by choosing any
preimage. Constancy makes the definition independent of the choice. Two fine states with the same retained output and different values of $f$ disprove factorization.

For approximate transfer, the spread of $f$ in each fibre measures an unavoidable error. If points in the same fibre give
values distance $d$ apart, at least one incurs error at least $d/2$ from any common prediction, by the triangle inequality.

For example, take the golden gate of [§03.26.4](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03264-golden-transfer-into-retained-correlations) with $c=p-p^2$, $s=2p\sqrt p$. The Bloch vectors $(0,0,0)$ and $(c,0,s)$ agree on the reduced output $z'=cz-sx=0$ but give joint correlations $C_x=sz+cx$ of $0$ and $1$. Predicting this correlation from the reduced output incurs absolute error at least $1/2$ on one input.

Use this test for a proposed infrared observable. A renormalization prescription can require additional information beyond the retained record. When it does, list that information among the inputs.

## 06.23 Scheme-specific RG/PDG comparison protocol closure

Before calculating a residual, specify the following fields. If the matching scale differs from $\Lambda_{\rm act}$, record the actual scale and the map between them.

```text
bare_d0_object
renormalization_scheme
scale_mu
matching_scale_Lambda_act
field_content
beta_functions
threshold_conventions
observable
external_table
forbidden_parameters
falsification_hook
```

Then evaluate the frozen prescription. Follow [§05.11](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0511-external-data-and-scheme-discipline) and the [PDG comparison rules](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#05151-pdg-strict-passport-protocol) for the data edition, uncertainties, common inputs and decision rule. A completed template alone gives no outcome.

## 06.24 Forgetting as entropy-selected coupling

Fix finite alphabets, an input law $\mu$ and retained response constraints. Take $K_N(y\mid x)\ge0$ with $\sum_y K_N(y\mid x)=1$ for each $x$. If the output law $\nu$ is prescribed, require $\sum_x\mu(x)K_N(y\mid x)=\nu(y)$. Over the feasible kernels choose

```math
K_N^* \in \arg\max_{K_N}\ H(Y_N\mid X_N),
```

where $H(Y\mid X)=\sum_x\mu(x)H(K(\cdot\mid x))$ with $0\log0=0$. With linear equalities and closed linear inequalities the feasible set is compact and convex. If nonempty it admits a maximizer by continuity. Two maximizers differing on a positive-mass row would have a midpoint with strictly greater entropy. At a zero-mass input only the constraints restrict the row.

The model must identify

```text
retained response tests;
forgotten coordinates;
loss quotient;
entropy/gauge representative;
flow scheme.
```

The entropy maximizer is a particular representative. Realization by the physical process requires an independent argument for the objective and its attainment.

For the [`convex-response` construction](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02201-finite-response-coupling), check the convex test inequalities as well. On each positive-mass row, the `coupling kernel` must recover the prescribed response as a conditional mean, either exactly or after the declared loss map. Agreement in the loss quotient can leave the original responses different.

**Complete information accounting.** Let $v(s)$
and $a(s)$ be the visible output and archive of
a complete update. The map $s\mapsto(v(s),a(s))$
is injective exactly when $a$ distinguishes all
pairs in each fibre of $v$. An injective archive restriction on each finite fibre
requires $|v^{-1}(y)|\le |A|$ for every $y$, hence $|A|\ge\max_y|v^{-1}(y)|$ for a nonempty finite domain. See
[ArchiveFiberConservation.lean](../03_FORMALIZATION/D0/Representation/ArchiveFiberConservation.lean#L13-L46).

A conditional distribution for the visible output supplies no archive map. To establish
information preservation for a quantum realization, exhibit the complete isometry and account for any purifying systems or discarded registers. Even if
neither marginal distinguishes two inputs, joint
correlations may do so. For instance, the two
Bell states $(|00\rangle\pm|11\rangle)/\sqrt2$
have identical marginals but are orthogonal.

A partial trace preserves the trace of a state and can still erase a
distinction from the tests left available. Even an apparatus without
an external output requires a proof of joint injectivity. The golden
recording example of [§06.6.B](#066b-finite-depth-and-the-observers-stopping-rule) gives a concrete comparison of the tests.

## 06.25 RG/forgetting as an executed finite entropy bridge

Let $y_1,\ldots,y_m$ be a finite real grid with at least two distinct values. Maximize Shannon entropy over probability vectors on the **indices** with mean $r$, counting repeated values with their multiplicity. For $\min y_j<r<\max y_j$ the solution of this [single-row problem](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0221-maximum-entropy-on-a-finite-response-grid) is

```math
K^*(j\mid r)=\frac{\exp(\theta(r)y_j)}{\sum_k\exp(\theta(r)y_k)}.
```

The derivative of $\log\sum_j\exp(\theta y_j)$ is the mean, and the second derivative is the strictly positive variance. As $\theta$ goes from $-\infty$ to $+\infty$, the mean increases continuously between the extreme values. Thus $\theta(r)$ exists and is unique. For any feasible row $P$, $`\log K^*(j\mid r)`$ is affine in $`y_j`$, so its averages under $`P`$ and $`K^*`$ agree. With natural logs this gives $`H(K^*)-H(P)=D(P\Vert K^*)\ge0`$, with equality only for $P=K^*$.

An endpoint mean forces support on its extremizers, with uniform weights there at maximum entropy. No finite $\theta$ attains it. A mean outside the interval is infeasible. When rows share an output constraint as in [§06.24](#0624-forgetting-as-entropy-selected-coupling), check that their joint marginal is correct before using independent row solutions. Applying this calculation to BAO or RG requires an appropriate retained response.

The [integer step law](../03_FORMALIZATION/D0/Bridge/PhiDiscreteRG.lean#L6-L21) in `D0-RG-001` takes $\Lambda\varphi^{-k}$ to $\Lambda\varphi^{-(k+1)}$. Smooth interpolation is an assumption. For an affine $f(t)=a+bt$, every nonzero step in **that variable** gives quotient $b$. Affinity in log scale need not imply affinity in energy.

## 06.26 Fluctuations of a finite archive source

Assume a centered real readout $|\mathsf A_k|\le a=\delta_0^8/30$. Set $Z_k=\mathsf A_k/a$. For $z\in[-1,1]$ the chord bound $e^{tz}\le\cosh t+z\sinh t$ gives $\mathbb E e^{tZ_k}\le\cosh t\le e^{t^2/2}$. [Lean](../03_FORMALIZATION/D0/Probability/SubgaussianArchive.lean#L55-L105) proves the projection estimate for a centered finite law and a supplied positive bound. The scale $a$ is an input.

For $N^{-1/2}\sum_{k=1}^N Z_k$ with $N\ge1$, independence or conditional centering given the past lets us iterate the bound at $t/\sqrt N$. The conditional factor is at most $e^{t^2/(2N)}$ at each step. Marginal centering alone fails. If every $Z_k$ repeats the same fair sign, the variance of the sum after rescaling is $N$.

**Exact Gaussian comparison for one law.** In `D0-HST-ARCHIVE-001` the [same eight atoms](../03_FORMALIZATION/D0/Probability/FiniteArchiveMeasure.lean#L21-L52) $x_i=\pm e_j/5$, $1\le j\le4$, carry mass $1/8$ at every stage. Let $G$ be standard Gaussian in four dimensions. Independently choose a uniform axis $J$ and put $X=e_J\operatorname{sign}(G_J)/5$. For $c=\sqrt{\pi/2}/5<1$,

$$
\mathbb E[cG\mid X]=X,\qquad \mathbb E f(X)\le\mathbb E f(cG).
$$

The first identity uses $\mathbb E|G_j|=\sqrt{2/\pi}$ and independence. Conditional Jensen gives the second for each integrable convex test. Ordinary domination by $G$ follows too, since $`\mathbb E f(cG)\le c\,\mathbb E f(G)+(1-c)f(0)\le\mathbb E f(G)`$ for integrable convex $f$. The Gaussian has a density and finite first moments. Thus [Hua, Song and Tudose, Proposition 3.3](https://arxiv.org/pdf/2605.10908v2#page=7) applies with slack $1-c$. Their densities $f_i$ give posterior probabilities $q_i=f_i/8$. In Lean the [contracted comparison](../03_FORMALIZATION/D0/Probability/HSTExternalInterface.lean#L29-L42) and [external theorem](../03_FORMALIZATION/D0/Bridge/Assumptions/ExternalHST.lean#L5-L13) are explicit inputs to existence. The projection bound alone does not check these hypotheses.

**A direct solution for these atoms.** In a new coupling, set $q_i(y)=\Pr(X=x_i\mid G=y)\propto\exp(\beta x_i\cdot y)$ with $\sum_i q_i(y)=1$. Here the Gaussian is **unscaled**. Symmetry under signed permutations gives $\mathbb E q_i(G)=1/8$ and $\mathbb E[G q_i(G)]=b x_i$ for a common $b$. The [martingale constraint](../03_FORMALIZATION/D0/Probability/HSTExternalInterface.lean#L44-L60) is $b=1/8$. Since every squared radius is $1/25$, this is equivalent to

```math
\mathbb E\sum_i q_i(G)\, x_i\cdot G=1/25.
```

The left side starts at zero. Its derivative is the expected conditional variance of $x_i\cdot G$, strictly positive at every finite $\beta$. Its limit is $\mathbb E\max_j |G_j|/5\ge\sqrt{2/\pi}/5>1/25$. Gaussian first and second moments justify the limit and differentiation. Thus one positive $\beta$ works.

For any competing posterior $p$ with the same masses and moments, $\mathbb E[H(q)-H(p)]=\mathbb E D_{\rm KL}(p\Vert q)\ge0$. Indeed $\log q_i$ is affine in $y$ up to a common normalizer, which cancels by the row sums. [Lean](../03_FORMALIZATION/D0/Probability/EntropyCouplingKernel.lean#L101-L127) assumes a feasible positive kernel of this form and integrable entropies. It proves the bound and that equality implies agreement almost everywhere (`D0-ARCHIVE-ENTROPY-001`). The converse follows by integration. The [quadrature check](../04_CERTIFICATES/vp_archive_entropy_softmax_coupling.py#L43-L84) gives $\beta\simeq1.01010268$ at orders 7 and 11 and rejects $0.9\beta$.

**From the model to an instrument.** The map from the archive operator to the eight-point law remains open. For a given posterior, the [factorization test](../03_FORMALIZATION/D0/Probability/ArchiveClassicalGaussianChannel.lean#L22-L31) of [§06.22](#0622-comparing-a-quotient-with-a-prediction) applies to the detector's signature **bound**. The bound must agree for every pair of states with the same posterior. Almost-everywhere uniqueness leaves exceptional inputs to the protocol (`D0-ARCHIVE-GAUSSIAN-CHANNEL-001`).

In `D0-DM-CLASSICALITY-001` the [assumed bound](../03_FORMALIZATION/D0/Detector/WeakCouplingClassicalization.lean#L14-L44) is $\eta B/\sqrt m$ for $m>1$ averaged modes, raw bound $B\ge0$ and coupling $\eta\ge0$. For $m=4$, $\eta=1$ and noise 1, two states with the same archive input zero but $B=0,1$ give
bounds $0,1/2$, both below noise. This [counterexample](../03_FORMALIZATION/D0/Probability/ArchiveClassicalGaussianChannel.lean#L33-L46) excludes a deduction of factorization from noise suppression alone. Correlated modes can also invalidate the assumed averaging law.

## 06.27 Lepton magnetic moment as RG/forgetting bridge

The lepton anomalous magnetic moment $a_\ell=(g_\ell-2)/2$ is an observable. Intermediate parameters, matching and truncation can depend on scheme $\mathsf S$ and scale $\mu$. Write the proposed total as

$$
a_\ell^{\rm D0,\mathsf S}(\mu)=a_\ell^{\mathsf S,\rm baseline}(\mu)+K_{g-2}^{\rm D0}(\mu)\mathcal R_{\rm residual}^{\rm D0,\mathsf S}.
$$

The [comparison protocol](../05_EXPERIMENTS/LEPTON_GM2_PASSPORT/D0_LEPTON_GM2_ANOMALOUS_ROTATION_PASSPORT.md#executed-bridge-kernel) specifies $K=\alpha\delta_0^4\log(\mu/\Lambda_{\rm act})/(60\pi)$. The muon comparison runs **up** in energy. Take $\mu=105.6583755$ MeV and the protocol's rounded $\Lambda_{\rm act}=19.4179601$ MeV. Using [CODATA 2018](https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt), $1/\alpha=137.035999084$, reproduces $K\simeq1.272943645057606\times10^{-8}$. These digits identify a reproducible input choice. The protocol does not specify the edition of $\alpha$.

The [2025 Standard Model comparison, version 3](https://arxiv.org/abs/2505.21476v3) uses a lattice average for the leading hadronic vacuum polarization and reports $a_\mu^{\rm exp}-a_\mu^{\rm SM}=38(63)\times10^{-11}$. The difference is within one quoted standard uncertainty. To compare the additional term, derive $\mathcal R_{\rm residual}$ from the [specified finite trace](../05_EXPERIMENTS/LEPTON_GM2_PASSPORT/D0_LEPTON_GM2_ANOMALOUS_ROTATION_PASSPORT.md#proof-cell-obligations) and exclude contributions already included in the baseline. Neither $K$ alone nor a residual fitted to that difference tests a new field.

## 06.28 Tick-to-space unfolding

For an ordered registration index $n\in\mathbb N$ and an integer modulus $q>0$, the map $n\mapsto(n,n\bmod q)$ is injective by its first coordinate. Keeping only the second identifies $r+kq$ for fixed $0\le r<q$ and all $k\ge0$. A near return motivates a particular modulus only after a phase, tolerance and selection rule have been specified. Distances and a physical spatial interpretation need further structure.

## 06.29 Phase unfolding and return windows

[Book 01 §01.19](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0119-phase-unfolding-master-chain) describes the residue classes. [Section 06.8](#068-normalized-discrete-evolution-step-operator) supplies a matrix with traces $(-1)^n L_n$. The rotation of [§01.21](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0121-hurwitz-rigid-phase-generator-and-non-resonant-spatial-unfolding) adds $\alpha_{\rm phase}=\varphi^{-2}$ modulo one. The Lean name `alphaD0` here denotes a phase step, distinct from the coupling in [§06.12](#0612-runtime-coefficient-readout-sequence). The toral automorphism has periodic points, including the origin.

The conventions of [§01.22](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0122-candidate-return-windows-from-terminal-capacity) and [§07.23](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0723-return-windows-and-residue-counts) give the pairs $(q,m)=(44,7)$ and $(710,113)$. In [`D0-PHASE-UNFOLD-002`](../03_FORMALIZATION/D0/Phase.lean#L16-L27) the totients $\varphi_E(44)=20=d_{13}$
and $\varphi_E(710)=280=8\cdot35$ count coprime residue classes. [The alternatives](../04_CERTIFICATES/vp_v1143_forced_return_windows_capacity.py#L20-L50) 355 and 568 also give 280.

Which turns are being counted? For one radian per step, $q/(2\pi)$ is about $7.00282$ or $113.00001$. For $\alpha_{\rm phase}$ **turns** per step the corresponding counts are about $16.80650$ and $271.19587$. These are different tests.

## 06.30 Irrational rotation and the choice of phase

[Book 01 §01.21](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0121-hurwitz-rigid-phase-generator-and-non-resonant-spatial-unfolding) distinguishes a Diophantine class from the choice of a representative. For the selected irrational $\varphi^{-2}$, a period $n>0$ would make $n\varphi^{-2}$ integral, which is impossible.

[PhaseUnfoldingQuasicrystal.lean](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean#L17-L64) proves density for integer multiples on the unit circle and assembles the traces $3,-4,-11$ with separate return data in `toral_runtime_supplies_quasicrystal_order`. Its `quasicrystal_order_not_periodic_lattice` uses the irrational phase to exclude the specified periodic lock. An observer retaining just $n\bmod q$ sees an exact period $q$. Applying the circle result to a tiling still requires a map from the finite registration sequence to that tiling.

## 06.30a Time evolution over the φ-quasicrystalline hull

[Section 06.6.C](#066c-from-steps-to-continuous-and-symbolic-descriptions) identifies the Fibonacci substitution hull. Assigning positive lengths to its tiles permits translations by a real distance. A discrete symbol shift, a translation through that distance, a phase on a circle and a heat parameter are four different operations.

### Which scale is used?

In the heat calculation we choose $u=\varepsilon^2 t=\varphi^{-16}t$ as in [§06.1.1](#0611-heat-trace-operator-and-the-ut-bridge). A diffusion can naturally involve the square of a length step, but multiplying its generator by a positive constant changes the clock rate without changing the eigenvectors. This choice therefore needs a normalization rule. The [threshold calculation](#heat-trace-time-and-direction-of-diffusion) below tests two such choices.

### Connectivity defect and the fiber factorization (heat-trace building blocks)

For the $N>0$ nonnegative eigenvalues $\widehat\lambda_i$ of a finite self-adjoint scene generator, counted with multiplicities, define

$$
\mathrm{HeatTrace}(u)=\sum_i e^{-u\widehat\lambda_i},
\qquad
D(u)=1-\frac{1}{N}\sum_i e^{-u\widehat\lambda_i}.
$$

For a Markov diffusion this is a mean return deficit, averaging the starting vertex uniformly. The symmetric normalized graph Laplacian gives the same diagonal heat entries as the random-walk Laplacian by diagonal similarity when degrees are positive. With $r$ zero modes the deficit tends to $1-r/N$ as $u\to\infty$. For a connected graph with the usual Laplacian, $r=1$ even though every vertex is reachable.

To combine independent finite spatial and scene diffusions use a **tensor product** with commuting lifted generators,

$$
G_{\rm fib}=G_{\rm space}\otimes I+I\otimes(\varepsilon^2 G_{\rm scene}),
\qquad u=\varepsilon^2 t,
$$

so the exponential factors into a tensor product. Write $P(t)$ for the heat trace divided by dimension and $`d(t)=-2t\,\partial_t\log P(t)`$. Normalized traces multiply and logarithmic derivatives add by the chain rule,

$$
P_{\mathrm{fib}}(t)=P_{\mathrm{space}}(t)\cdot P_{\mathrm{scene}}(\varepsilon^2 t),
\qquad
d_{\mathrm{fib}}(t)=d_{\mathrm{space}}(t)+d_{\mathrm{scene}}(\varepsilon^2 t).
$$

A direct sum of generators on two separate spaces would give a sum of unnormalized traces. For example, two zero generators in dimensions two and three give traces 5 on the direct sum and 6 on the tensor product.

### Heat-trace time and direction of diffusion

With $I=-\log P$ this gives

$$
I_{\mathrm{fib}}(t)=I_{\mathrm{space}}(t)+I_{\mathrm{scene}}(\varepsilon^2 t).
$$

Both summands are nondecreasing for nonnegative times. This supplies a monotone diagnostic once the direction of diffusion is specified. Matching that direction to the order of retained records is a further step.

For one generator with argument $t$ and eigenvalues $\widehat\lambda_i$, differentiate the finite sum directly,

```math
d_S(t)=2t\frac{\sum_i \widehat\lambda_i\,e^{-t\widehat\lambda_i}}{\sum_i e^{-t\widehat\lambda_i}}.
```

For a fixed finite spectrum $d_S(t)\to0$ as $t\downarrow0$. Indeed $0\le d_S(t)\le 2t\max_i\widehat\lambda_i$. A four-dimensional Weyl law needs an [actual family and limit](#06spectral1-what-converges-under-fresh-sampling). [The old interface](../03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean#L19-L50) accepts every tower because its fields store propositions, even `False`, without proofs (`D0-ARCHIVE-WEYL-DIMENSION-VACUITY-NOGO-001`, formerly `D0-ARCHIVE-WEYL-INTERFACE-VACUITY-NOGO-001`).

**Reproducing the four thresholds**. Take $L_{\rm norm}$ on $K(9,11,13)$ with eigenvalues $0$, $1$ repeated 30 times and $3/2\pm\sqrt{10}/40$. See the [reduction to three zones](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-spectral-operator-the-matter-book-reads-from) and the [two polynomial roots](../03_FORMALIZATION/D0/Geometry/SceneActiveEigenvalues.lean#L17-L37) (`D0-SCENE-ACTIVE-EIGENVALUES-001`). For each generator below $D(\varepsilon^2 t)$ increases strictly from zero towards $32/33$. All four levels $\kappa$ lie inside this range, so bisection selects a unique time. The last column recovers the [historical table](https://github.com/gvakhrushev/d0_15/blob/4f12d7d340234f388c719a9c7b42dd9ba3c51bdf/02_REGISTRY/research/sources/d0_editorial_book_inputs_2026-11-25/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#L1041-L1048).

| Threshold $\kappa$ | $G_{\rm scene}=L_{\rm norm}$ | $G_{\rm scene}=\varphi^{-1}L_{\rm norm}$ |
|---|---:|---:|
| $\varepsilon^2$ | 1.0002 | 1.6184 |
| $\varepsilon$ | 47.5094 | 76.8719 |
| $\xi_5=\varphi^{-5}$ | 209.0166 | 338.1960 |
| $\delta_0$ | 278.0226 | 449.8500 |

[Replay both columns](../04_CERTIFICATES/vp_scene_active_eigenvalues_exact.py#L32-L60). Multiplying the generator by $\varphi^{-1}$ replaces $t$ by $t/\varphi$ in the exponent and multiplies each required time by $\varphi$. This reconstructs a convention compatible with the published numbers. The scene-only equation has no dependence on a spatial side length such as 129. Assigning the rows to cosmological epochs requires an independent time map.

### Field degree, state space and signature

The polynomial $x^2-x-1$ has nonsquare discriminant 5, since $2^2<5<3^2$. Its roots satisfy $\varphi>1$ and $-1<\psi<0$. [Time2DPisot.lean](../03_FORMALIZATION/D0/Claims/Time2DPisot.lean#L71-L106) checks the root identities, brackets, coefficient count and a bounded square test (`D0-TIME-2D-PISOT-001`). The root $\psi=-p$ belongs to this polynomial. The contracting eigenvalue of $T$ is $p=|\psi|$ and solves $x^2+x-1=0$.

In the basis $(1,\varphi)$ of $\mathbb Z[\varphi]$, multiplication by $\varphi$ has columns $(0,1)$ and $(1,1)$. Its determinant is $-1$, so it preserves the lattice bijectively. A choice of coordinates, lattice and quotient is needed to realize that model. Field degree alone specifies neither the physical space nor the regularity of a Markov partition.

Three counts often enter a proposed signature argument.

- The scene adjacency has rank three.
- The toral operator has two eigenvalues, with one contracting direction and one expanding direction.
- A one-parameter modular group has a single real parameter.

These facts concern different spaces. The inverse toral map also has one contracting direction. A real graph spectrum is compatible with both reversible and dissipative evolution. To extract a causal form one must specify the dynamics and how these spaces enter the form.

**Causal form.** `D0-RANK3-CAUSAL-CONE-FORCING-001` evaluates the supplied $Q(t,x,y,z)=t^2-x^2-y^2-z^2$ on the four coordinate vectors and $(1,1,0,0)$. [The theorem](../03_FORMALIZATION/D0/Synthesis/RankCausalConeForcing.lean#L61-L68) also gives $|\psi|<1$ and $6185264>0$. A distinguished coordinate and three others also admit the positive form $2t^2+x^2+y^2+z^2$. Even for $Q$, both $(1,0,0,0)$ and $(5,3,0,0)$ are timelike. The physical identification of the modes and the proposed compactness ratio $3/8$ need further work in [Book 07 §07.51.3](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#07513-which-quadratic-form).

**Modular flow.** The structure in [TomitaTakesakiBridge.lean](../03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean#L12-L25) takes `timeEqualsModularFlow` and its witness as inputs. `D0-TIME-MODULAR-FLOW-OWNER-001` is conditional on `ASSUMP-TOMITA-TAKESAKI`. The application to a particular physical state is the issue in [§06.8.M](#068m-toral-time-and-the-external-modular-flow-bridge-tomita-takesaki).

**Modular group.** This term also refers to a discrete matrix group. The square $T^2$ has determinant one. Reducing modulo five gives $`\left(\begin{smallmatrix}1&4\\4&2\end{smallmatrix}\right)`$. Its class generates five elements among sixty in $\mathrm{PSL}(2,5)$ (`D0-MODULAR-TIME-FLAVOR-001`, [`vp_modular_time_flavor.py`](../04_CERTIFICATES/vp_modular_time_flavor.py)). The check counts matrices modulo sign. For the [level-five identification](https://arxiv.org/pdf/1812.02158#page=3) with $`A_5`$, additional structure is needed beyond equal cardinalities. No representation on physical flavours is selected by this order.

[Book 02 §02.13.h](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law) imports $\log\varphi$ as a stretch per turn (`D0-SEAM-HOLONOMY-001`). The [solar proposal](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0455-the-units-modulo-44-and-the-cabibbo-comparison) $\sin^2\theta_{12}=1/3-2\delta_0^2=0.305469\ldots$ uses the separate sign rule `D0-PMNS-SEAM-TOPOLOGY-001`. The script compares three formulas against a fixed central value $0.307$. See the [PMNS comparisons](../05_EXPERIMENTS/passport_pmns.md#comparisons-at-fixed-normal-ordering) for the separate data selections.

**Two rotations.** For complex unitaries $VU^{\mathsf T}=I$ requires $V=(U^{\mathsf T})^{-1}=\overline U$. This can differ from $U$, as with $U=\operatorname{diag}(i,1)$. In the real two-angle example $R(13.04^\circ)R(33.60^\circ)^{\mathsf T}=R(-20.56^\circ)$. The sum $46.64^\circ$ differs from $45^\circ$ by $1.64^\circ$. This numerical comparison (`D0-CKM-PMNS-COMPLEMENTARITY-001`, [`vp_ckm_pmns_orthogonality.py`](../04_CERTIFICATES/vp_ckm_pmns_orthogonality.py)) supplies no identity between full mixing matrices.

### 06.30a.1 Toral Markov coding and its boundary

The period-three orbit of nonzero half-lattice points in [§01.14](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0114-integrated-theorem-φ-rigidity-and-dimension-graded-detector-quantum) is invariant under $T$. An equivariant choice of one point would have to be fixed by $T$, which is [impossible](../03_FORMALIZATION/D0/Geometry/ToralLucasPeriodicSeed.lean#L151-L155). A construction of rectangles from the whole orbit remains open (`D0-TORAL-CANONICAL-MARKOV-PARTITION-NOGO-001`).

**Trace data.** [`D0-LUCAS-VORONOI-MARKOV-PARTITION-001`](../03_FORMALIZATION/D0/Geometry/LucasVoronoiMarkovPartition.lean#L58-L64) gives the traces $3,-4,-11$, the general signed Lucas identity, the squared determinant and the bound $|\psi|<1$. The unsigned values are $L_2=3,L_3=4,L_5=11$ ([`vp_lucas_voronoi_markov_partition.py`](../04_CERTIFICATES/vp_lucas_voronoi_markov_partition.py)). These checks do not construct the cells. The older suggestion of a future homeomorphism with the raw shift conflicts with the obstruction below.

**Matrix identity.** Use $`S=\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)`$ as in [§06.6.C](#066c-from-steps-to-continuous-and-symbolic-descriptions). For $`U=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)`$ direct multiplication gives $UTU^{-1}=-S$ ([`vp_adler_weiss_symbolic_owner.py`](../04_CERTIFICATES/vp_adler_weiss_symbolic_owner.py)). The [integer identities](../03_FORMALIZATION/D0/VNext2/AdlerWeissInternalMarkov.lean#L27-L63) in `D0-ADLER-WEISS-INTERNAL-CONSTRUCTION-001` concern these matrices. Negative entries cannot serve as transition counts.

**Interval model.** For $x\in[0,1)$ let $B(x)=\varphi x-\lfloor\varphi x\rfloor$. It sends $R_0=[0,p)$ onto $[0,1)$ and $R_1=[p,1)$ onto $[0,p)$, since $\varphi-1=p$. This gives transition matrix $S$. Here $B(0)=B(p)=0$, so the interval map is many-to-one while $T$ is invertible.

For the corresponding two-sided shift of finite type the Parry distribution is proportional to the coordinatewise product of left and right Perron vectors. Since $S$ is symmetric with Perron vector $(\varphi,1)$, this gives $(\varphi^2,1)/(\varphi^2+1)$, distinct from the substitution letter weights of [§06.6.C](#066c-from-steps-to-continuous-and-symbolic-descriptions). [`vp_adler_weiss_internal_markov.py`](../04_CERTIFICATES/vp_adler_weiss_internal_markov.py) checks interval endpoints, matrix identities and numerical values for the chosen $\varphi$. The passage from the natural extension to a geometric toral partition remains separate.

**Integer invariants.** $-T$ and $S$ have characteristic polynomial $X^2-X-1$. Both $I+T$ and $I-S$ have determinant $-1$, so their cokernels vanish ([`D0-WILLIAMS-SHIFT-EQUIVALENCE-OWNER-001`](../03_FORMALIZATION/D0/Dynamics/ToralShiftEquivalence.lean#L157-L173), [`vp_toral_shift_equivalence.py`](../04_CERTIFICATES/vp_toral_shift_equivalence.py)). The characteristic polynomial of $T$ is $X^2+X-1$.

**Symbolic equivalence.** Put $`N_\tau=\left(\begin{smallmatrix}0&1\\1&1\end{smallmatrix}\right)`$, $`R=\left(\begin{smallmatrix}1&0\\1&1\end{smallmatrix}\right)`$ and $V=R^\top$. Then $A=N_\tau^2=RV$, $B=S^2=VR$, $AR=RB$ and $VA=BV$. Here $B$ denotes a matrix. The two factorizations give an elementary strong shift equivalence of the two nonnegative matrices $A,B$. Separately, $`U'=\left(\begin{smallmatrix}-1&0\\1&1\end{smallmatrix}\right)`$ satisfies $U'T^2=BU'$ ([`vp_toral_shift_equivalence_supplied.py`](../04_CERTIFICATES/vp_toral_shift_equivalence_supplied.py)). These operations on matrices supply no geometric partition.

**Fixed points.** Since $T=S^{-1}$, the toral automorphisms have the same fixed points at each power $n\ge1$. Their count is $|\det(I-S^n)|=|1-L_n+(-1)^n|$, the index of $(I-S^n)\mathbb Z^2$ in $\mathbb Z^2$. The golden shift has $\operatorname{Tr}(S^n)=L_n$ fixed sequences under the $`n`$th shift by counting closed walks with a marked start. At $n=2$ the counts are one and three.

Independently, the connected torus cannot be homeomorphic to a totally disconnected shift with more than one point. [Lean](../03_FORMALIZATION/D0/Dynamics/ToralSFTConjugacyNoGo.lean#L78-L102) rules out the homeomorphism (`D0-TORAL-TIME-MARKOV-CONJUGACY-001`), using the relabelled matrix $N_\tau$.

**What a coding still needs.** For a symbolic model of the torus, give a continuous surjection $\pi$ from the two-sided shift with $\pi\circ\sigma=T\circ\pi$ for the declared direction of $\sigma$. Describe which sequences represent the same boundary point. The three periodic seed points alone supply no such construction. [The conditional theorem](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean#L18-L30) combines two supplied witnesses (`D0-ADLER-WEISS-PARTITION-OWNER-001`). The [two passport entries](../02_REGISTRY/frontier/external_passports.csv#L4-L5) record those inputs. The [checker](../04_CERTIFICATES/vp_final_external_passports.py) verifies their registry links (`D0-ADLER-WEISS-WILLIAMS-PASSPORT-001`). See [the partition questions](../02_REGISTRY/frontier/toral_markov_frontier.csv) and [the clock and coding calculation](#0644-checking-the-comparison-across-scales) for the direction of the shift.

**Labels.** `D0.Geometry.ToralSeedMarkovMaximalityNoGo` compares $S$, its relabelling $N_\tau$ and $`A_3=\left(\begin{smallmatrix}1&1&0\\1&0&0\\0&1&0\end{smallmatrix}\right)`$. Let $R$ be its first two columns and $Q=(I_2\ 0)$. Then [one elementary step](../03_FORMALIZATION/D0/Geometry/ToralSeedMarkovMaximalityNoGo.lean) gives $A_3=RQ$ and $S=QR$. With transitions from rows to columns, column three vanishes. The third symbol has no predecessor and cannot appear in a two-sided sequence. Both zeta denominators are $1-z-z^2$. These presentations provide no evidence for a third rectangle (`D0-TORAL-SEED-MARKOV-MAXIMALITY-NOGO-001`).

## 06.31 φ-discrete RG as a typed forgetting step

Choose a reference scale $\Lambda_{\rm act}>0$. On the descending [ladder of §06.25](#0625-rgforgetting-as-an-executed-finite-entropy-bridge) with $k\in\mathbb N$ set $\mu_k=\Lambda_{\rm act}\varphi^{-k}$.

Write $g_k$ for the coupling at $\mu_k$. The slope between adjacent samples in $\log(\mu_k/\Lambda_{\rm act})$ is $\beta_\varphi(g_k)=\frac{g_{k+1}-g_k}{-\log \varphi}$.

For $g_k=g_0+ck$ the slope is $-c/\log\varphi$. The [smooth curves](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean#L67-L113) $g_A(s)=g_0+cs+A\sin(2\pi s)$ give the same samples for every $A$. At the sample points their slopes with respect to log scale differ from the affine slope by $-2\pi A/\log\varphi$.

[GoldenRGFlow](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean#L132-L178) also gives a uniqueness test for the scale itself. A continuous positive $G$ on $\mathbb R$ satisfying $G(s+t)G(0)=G(s)G(t)$ and $G(1)=G(0)/\varphi$ must equal $G(0)\varphi^{-s}$, since $\log(G(s)/G(0))$ is continuous and additive. To compare couplings one still has to fix an interpolation law, field content, scheme and thresholds.

## 06.31a Gap-labeled RG bands

A spectral gap belongs to an operator on a specified hull. For $p=1/\varphi$, [`D0.Claims.KTheoryGapModule`](../03_FORMALIZATION/D0/Claims/KTheoryGapModule.lean#L23-L49) proves $p^2=1-p$ and $0<p<1$ (`D0-KTHEORY-GAP-MODULE-001`). Thus products reduce to the same form $n+mp$ with integers $n,m$ and $\mathbb Z+\mathbb Zp$ is a countable ring.

[On a ring of 987 Fibonacci sites](../04_CERTIFICATES/vp_gap_labeling_d0_tiling_hull.py#L13-L62), use unit hopping to both neighbours and put the coupling on the diagonal at each `b`. Rank adjacent eigenvalue spacings numerically (`D0-KTHEORY-001`). For the 25 widest at coupling 1 the number $k$ below the spacing satisfies

$$
k\equiv610m\pmod{987},\qquad |k-987(n+mp)|<2,\qquad n=-\lfloor mp\rfloor
$$

for the same $|m|\le34$ in both tests. Here 610 counts `a`. The [strict tolerance](../04_CERTIFICATES/vp_ktheory_gap_labels_finite.py#L20-L29) is checked exactly after ranking. [The stored labels](../02_REGISTRY/gap_labels.json) use this ordering by $k$.

The [joint test](../04_CERTIFICATES/vp_fibonacci_gap_labeling_owner_edge.py#L31-L54) also passes at coupling 4. Drop the congruence for **both** slopes to compare distance alone. Then $p$ fits all 25 spacings at each coupling and $1-1/\sqrt2$ fits 9 and 7 respectively. On a 577-site silver ring ($a\mapsto aab$, $b\mapsto a$) at coupling 1 the silver slope fits all 15 widest spacings and $p$ fits eight (`D0-GAP-LABELING-OWNER-EDGE-001`). This leaves open which gaps persist. Identifying the integrated density of states with a $K_0$ trace requires the [gap-labeling hypotheses](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02k-k-theory--gap-labeling-proof-spine) before the [proposed particle applications](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04u-matter-as-defects-and-gap-labeled-spectra-of-the-φ-quasicrystal-hull).

## 06.32 Canonical cyclic phase distance and forgetting geometry

On an $N$-cycle with $N>0$, use representatives $0,\ldots,N-1$ and divide edge distance by $N$. This gives $d_{\rm phase}(i,j)=\frac{\min((i-j)\bmod N,(j-i)\bmod N)}{N}$.

[`D0.Geometry.ArchivePhaseDistance`](../03_FORMALIZATION/D0/Geometry/ArchivePhaseDistance.lean#L8-L90) gives nonnegativity, symmetry and separation for the [archive sizes](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L12-L16) $`N=n+2`$ (`D0-ARCHIVE-PHASE-DISTANCE`). For arbitrary $N>0$ the same minimum is zero exactly for equal residues. The triangle inequality follows by concatenating shortest paths. With the order $0,1,2,3$ the distance from 0 to 1 is $1/4$. In the order $0,2,1,3$ it is $1/2$.

## 06.32.1 Boundary status for Hurwitz, Bianchi and gauge transformations

**Dimensions.** [`D0.Algebra.D0InternalDimensionSelector`](../03_FORMALIZATION/D0/Algebra/D0InternalDimensionSelector.lean#L124-L189) ranges over all iterated integer Cayley–Dickson doubles, including the starting level. Multiplicativity of the squared norm selects ranks $1,2,4,8$. It descends from rank eight and fails from rank sixteen onwards because [a pair of nonzero factors with zero product](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02183-the-dimension-8-forcing-network-synthesis) persists. Cyclic distance uses no classification of real division algebras.

**Which curvature?** For real skew matrices the [tensor product](../03_FORMALIZATION/D0/Gauge/FlatTensorNoGo.lean#L8-L26) satisfies $(A\otimes B)^\top=(-A)\otimes(-B)=A\otimes B$ (`D0-NO-GO-FLAT-TENSOR-NONABELIAN-001`). For skew matrices of the same size $[A,B]^\top=-[A,B]$, where $[A,B]=AB-BA$. In particular the ungraded [single-matrix expression](../03_FORMALIZATION/D0/Gauge/NonAbelianDiscreteCurvature.lean#L52-L81) is $K=[D,A]+\tfrac12[A,A]=[D,A]$ (`D0-GAUGE-NONABELIAN-DISCRETE-CURVATURE-001`). The [boundary theorem](../03_FORMALIZATION/D0/Bridge/OperatorOriginIndex.lean#L25-L29) here states precisely that [a matrix commutes with itself](../03_FORMALIZATION/D0/Matter/GaugeCurvatureOrigin.lean#L51-L56) (`D0-NO-GO-BARE-ARCHIVE-NONABELIAN-001`). A commutator of [distinct quaternionic generators](../03_FORMALIZATION/D0/Geometry/QuaternionMixedCurvature.lean#L126-L147) can be nonzero.

**Two Bianchi tests.** The [ungraded residual](../03_FORMALIZATION/D0/Gauge/BianchiResidual.lean#L14-L24) expands to $[D,K]+[A,K]$ (`D0-GAUGE-BIANCHI-RESIDUAL-BOUNDARY-001`). In the [two-dimensional counterexample](../03_FORMALIZATION/D0/Gauge/GradedBianchiIdentity.lean#L23-L45) take $`D=\left(\begin{smallmatrix}0&1\\-1&0\end{smallmatrix}\right)`$ and $A=\operatorname{diag}(1,0)$. Then

```math
[D,K]=\operatorname{diag}(-2,2),\qquad [D,K]+[A,K]=\begin{pmatrix}-2&-1\\1&2\end{pmatrix}.
```

The cited theorem tests the double commutator on the left (`D0-NO-GO-UNGRADED-BIANCHI-RESIDUAL-001`). Here $D$ is skew and $A$ is symmetric. For two skew inputs [Lean proves skew symmetry of the residual](../03_FORMALIZATION/D0/Gauge/BianchiResidual.lean#L29-L38). For a direct check use [the three-dimensional matrices](../03_FORMALIZATION/D0/Gauge/WilsonLinkGaugeCovariance.lean#L52-L61) $D=E_{01}-E_{10}$ and $A=E_{12}-E_{21}$ with matrix units $E_{ij}$. Then $K=E_{02}-E_{20}$, $[D,K]=-A$ and $[A,K]=D$, so the residual $D-A$ is skew and nonzero.

On a [graded complex](../03_FORMALIZATION/D0/Topology/GradedIncidenceComplex.lean#L10-L70), successive incidence matrices compose to zero by hypothesis. Multiplying by the vertex data gives $d_1 d_0 f=0$. The [higher identity](../03_FORMALIZATION/D0/Topology/GradedIncidenceComplex.lean#L72-L84) uses the next boundary relation. [Both conclusions](../03_FORMALIZATION/D0/Gauge/GradedBianchiIdentity.lean#L13-L21) use the given complex (`D0-GRADED-BIANCHI-EXACT-001`). The [deprecated statement](../03_FORMALIZATION/D0/Gauge/MatrixRepGaugeTransform.lean#L101-L111) only preserves skew symmetry of a matrix commutator (`D0-GAUGE-BIANCHI-GRADED-DEPRECATED-001`).

**Action and transformations.** For a [skew commutator](../03_FORMALIZATION/D0/Algebra/ArchiveCommutatorOperators.lean#L18-L41) $K$, $-\operatorname{Tr}(K^2)=\operatorname{Tr}(K^\top K)\ge0$. Thus the [action](../03_FORMALIZATION/D0/Matter/GaugeCurvatureOrigin.lean#L27-L35) with coefficient $c>0$ is nonnegative (`D0-OPERATOR-GAUGE-CURVATURE-ORIGIN-001`). With a general [Killing form](../03_FORMALIZATION/D0/Gauge/YangMillsKillingPositivity.lean#L9-L26) the nonpositive diagonal is a premise. Summing its negatives then gives a nonnegative action (`D0-GAUGE-YANG-MILLS-KILLING-POSITIVITY-001`). [Matrix conjugation](../03_FORMALIZATION/D0/Gauge/MatrixRepGaugeTransform.lean#L48-L86) by an orthogonal $`U`$ preserves skew symmetry (`D0-GAUGE-MATRIX-REP-TRANSFORM-001`). In fact the transpose calculation for $UAU^\top$ works for any real square $U$. The [older name](../03_FORMALIZATION/D0/Gauge/MatrixRepGaugeTransform.lean#L92-L99) refers to this matrix result (`D0-NO-GO-ABSTRACT-LIERING-FINITE-TRANSFORM-001`). The theorem makes no assertion about all possible actions of an abstract Lie ring.

For a link $i\to j$ in a group, replacing $U_{ij}$ by $g_i^{-1}U_{ij}g_j$ cancels the internal factors on a [triangular loop](../03_FORMALIZATION/D0/Gauge/WilsonLinkGaugeCovariance.lean#L28-L42). The result is conjugation at the starting vertex (`D0-GAUGE-WILSON-LINK-COVARIANCE-001`). A [different matrix rule](../03_FORMALIZATION/D0/Gauge/WilsonLinkGaugeCovariance.lean#L44-L72), $A\mapsto UAU+[D,U]$, can change zero curvature to nonzero curvature (`D0-NO-GO-NAIVE-LOCAL-GAUGE-COVARIANCE-001`). Its displayed $U$ has a zero first row, so this example cannot refute the group identity. Using octonions for links would require specifying an associative group action, for instance through automorphisms.

## 06.33 Renormalized archive Laplacian as finite forgetting

Let $L_N$ be the unweighted graph Laplacian on the simple $N$-cycle, $N\ge3$. For the phase projection $j\mapsto j\bmod N$ from $N+1$ sites to $N$, lift real vertex data by duplicating $x_0$. Then $B x=(x_0,\ldots,x_{N-1},x_0)$ and
$(Bx)^\top L_{N+1}(Bx)=\sum_{j=0}^{N-1}(x_{j+1\bmod N}-x_j)^2$.

The last two edges give $x_0-x_{N-1}$ and $x_0-x_0=0$. Thus the pullback preserves this energy. [Sampling fixed frequencies](#06spectral1-what-converges-under-fresh-sampling) uses a different comparison between levels.

By polarization $B^\top L_{N+1}B=L_N$. The [counting Gram matrix](../02_REGISTRY/research/certificates/a4d_native_cochain_refinement.lean#L14-L49) is $B^\top B=I+e_0 e_0^\top$, so the lift is not an isometry. The [four-role operator](../03_FORMALIZATION/D0/Geometry/ArchiveProductLaplacian.lean#L18-L53) sums four directional Laplacians. It is [symmetric and kills constants](../03_FORMALIZATION/D0/Geometry/ArchiveProductLaplacian.lean#L145-L153) (`D0-ARCHIVE-PRODUCT-LAPLACIAN-OWNER-001`). Pullback contributes a factor of $B^\top B$ in each of the other three directions ([§07.29](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0729-the-seam-in-one-and-four-dimensions)).

## 06.34 Refinement seam as archive forgetting boundary

**Which projection?** Write $L=n+2$ with $n\ge0$. The [flat map](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L65-L72) reduces labels $0,\ldots,(L+1)^4-1$ modulo $L^4$. Each fibre has at most six points since $(1+1/L)^4\le(3/2)^4<6$. Coordinate reduction modulo $L$ on four roles sends all $2^4$ choices of $0,L$ to zero. At $L=2$ the flat fibre over zero has labels $0,16,\ldots,80$, giving [six versus sixteen](../03_FORMALIZATION/D0/Geometry/A4DGoldenCarrierWeldBoundary.lean#L57-L75). The flat record and role address sets each have $L^4$ elements at level $n$, but the complete histories below have different cardinalities. At any $L\ge2$ a commuting injection would put sixteen distinct labels in one fibre of size at most six. This [rules out injection](../03_FORMALIZATION/D0/Geometry/ArchiveFlatProductBondingNoGo.lean#L82-L113) even with arbitrary coarse labels (`D0-ARCHIVE-FLAT-PRODUCT-BONDING-NOGO-001`).

**Complete histories.** A positive coordinate has only one lift. A zero coordinate can stay at zero or leave it once. Thus all four coordinates eventually stabilize and the final four integers determine every earlier label by projection. This gives [countably many compatible addresses](../03_FORMALIZATION/D0/Geometry/ArchiveTwoLimitSeparation.lean#L69-L82).

For the flat record start with label zero through $n=2$. Given $0\le x<(n+2)^4$ at level $n$, put $j=(n+2)^2+1$ and keep $x$ through $j$. At $j+1$ choose $x$ or $x+(j+2)^4$. Both fit because $(j+3)^4-(j+2)^4\ge(n+2)^4$. Each projects back to $x$. Restart at $n=j+1$ with the chosen label. Reading the upper or lower choice at each prescribed level recovers every bit. Thus flat histories are [uncountable](../03_FORMALIZATION/D0/Geometry/ArchiveTwoLimitSeparation.lean#L158-L199). The [original proof](../02_REGISTRY/research/A4D_NATIVE_ARCHIVE_RECORD_BRIDGE.md#2-explicit-quotient-and-section-of-the-actual-archive-tower) separates site addresses from fields on sites.

### What survives repeated refinement?

For $N\ge3$ the only nonzero rows of $C_N=L_{N+1}B-BL_N$ are $0$ and $N$, giving $x_{N-1}-x_0$ and $x_1-x_0$. These independent rows give rank two. At $N=2$ the simple graph energy doubles and only the middle row survives, giving $x_1-x_0$. Constants lie in the kernel ([`vp_archive_seam_curvature_action.py`](../04_CERTIFICATES/vp_archive_seam_curvature_action.py) and [§07.29](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0729-the-seam-in-one-and-four-dimensions)).

On a cycle of length $L\ge2$ copy the first vertex at the end ($B_0$) and append a zero edge ($B_1$). The oriented difference $\partial_L f(i)=f(i+1\bmod L)-f(i)$ satisfies [the incidence identity](../02_REGISTRY/research/certificates/a4d_native_cochain_refinement.lean#L27-L59) $\partial_{L+1}B_0=B_1\partial_L$. At $L=2$ it counts both orientations. The earlier [trace comparison](../03_FORMALIZATION/D0/Geometry/Archive1DCochainRefinement.lean#L24-L44) in `D0-ARCHIVE-1D-COCHAIN-REFINEMENT-001` gives 3 and 2 at that size.

In a sector $S$ with $k$ occupied roles, let $B_S$ act by $B_1$ on those roles and $B_0$ elsewhere. The differential in [§06.spectral](#06spectral-which-site-weights-preserve-the-differential) includes $L$. Each creation raises $k$ by one. With $c=(L+1)/L$ the identity $(L+1)c^k=Lc^{k+1}$ gives $\widehat B_S=c^k B_S,\qquad d_{L+1}\widehat B=\widehat B d_L$.

[Lean](../03_FORMALIZATION/D0/Geometry/ArchiveCochainRefinement.lean#L110-L128) proves the identity on all sixteen sectors and [its iteration](../03_FORMALIZATION/D0/Geometry/ArchiveCochainRefinement.lean#L278-L320) (`D0-ARCHIVE-GRADED-REFINEMENT-CHAIN-MAP-001`). This uses adjacent lifts. For example from length four down to two, index 3 maps to 0 via length three, whereas direct reduction modulo two gives 1.

**Check the component.** Compare a constant unit one-form in direction $r$ with fresh samples on the same unit torus. After one lift its component is $1+1/L$ on the old edges and zero on the added edge. The mean absolute error is $(L\cdot(1/L)+1)/(L+1)=2/(L+1)$ and the mean squared error is $1/L$. Now compose $L$ lifts. The scale factors telescope to $2L/L=2$. At each site $x$ the transported component is 2 if $x_r<L$
and zero otherwise. The [absolute error is **one at every site**](../03_FORMALIZATION/D0/Geometry/ArchiveCochainRefinement.lean#L322-L333), for every $L$. Even the normalized pairing of the signed error with $\sin(2\pi x_r/(2L))$ equals $\cot(\pi/(2L))/L\to2/\pi$, by summing the sines on the two halves. This rules out [this component comparison](../02_REGISTRY/research/A4D_NATIVE_COCHAIN_REFINEMENT.md#5-one-step-estimates-and-composed-fixed-torus-failure). Other physical readouts need their own transfer estimates.

**Which trace?** For the lift $a^kB_S$ with $a>0$, the counting Gram trace is $a^{2k}L^k(L+1)^{4-k}$ per sector, since each occupied direction copies $L$ edges and each other direction copies $L+1$ vertices. Weighting this trace by $b^k$ and summing all sectors gives $(L+1+ba^2 L)^4$ by the binomial theorem. At $L=2$ the choices $(a,b)=(1,1),(1,1/L),(c,1)$ give **625**, **256** and **50625/16** respectively ([`D0-ARCHIVE-REFINEMENT-HODGE-WEIGHTS-001`](../03_FORMALIZATION/D0/Geometry/ArchiveCochainRefinement.lean#L201-L239), [`vp_archive_hodge_weight_owner.py`](../04_CERTIFICATES/vp_archive_hodge_weight_owner.py)).

Locally $m_r(x)=2$ at $x_r=0$ and 1 elsewhere. With $\mu(x)=\prod_r m_r(x)$ the [diagonal Gram weight](../03_FORMALIZATION/D0/Geometry/ArchiveCochainRefinement.lean#L241-L272) is $a^{2k}\prod_{r\notin S}m_r=\mu^{1-k}\prod_{r\in S}(a^2\mu/m_r)$. For $k=0,1$ this recovers [mass and conductance](../03_FORMALIZATION/D0/Geometry/ArchiveMetricMeasureHodgeLift.lean#L55-L60) respectively (`D0-ARCHIVE-METRIC-MEASURE-HODGE-LIFT-001`). It does not select a physical law.

### 06.34a Four finite calculations for a proposed dynamics

`D0-GENERATIVE-DYNAMICS-001` groups four calculations with different inputs. To apply them together one must identify those inputs on the same history. For example the [two role-phase types](../03_FORMALIZATION/D0/Geometry/A4DGoldenCarrierWeldBoundary.lean#L58-L78) agree by definition. A [supplied scalar comparison](../03_FORMALIZATION/D0/Geometry/A4DGoldenCarrierWeldBoundary.lean#L38-L55) keeps the period and the Bratteli depth independent. Using $\varphi$ as the probe provides no map of towers (`D0-A4D-GOLDEN-CARRIER-WELD-BOUNDARY-001`). Similarly, the commutator in [§06.8.S](#068s-static-to-dynamics-closure) has no specified spatial links. The [dimension check](../03_FORMALIZATION/D0/Geometry/ArchiveJYToPlaquetteBoundary.lean#L18-L32) evaluates two constants, 4 and 2 (`D0-ARCHIVE-JY-TO-PLAQUETTE-TYPE-BOUNDARY-001`). To infer a plaquette holonomy one still needs a map to links and a transport law.

**Eliminating a block.** Let $`M=\left(\begin{smallmatrix}A&B\\C&D\end{smallmatrix}\right)`$ and take $z$ outside the spectrum of $D$. Eliminating the second component gives

$$
W_{\rm eff}(z)=A-B(D-zI)^{-1}C,\qquad
\det(M-zI)=\det(D-zI)\det(W_{\rm eff}(z)-zI).
$$

On this domain the eigenvalues of $M$ are the zeros of the reduced determinant. At $z\in\sigma(D)$ one must check the full matrix. In [`vp_feshbach_schur_dynamics.py`](../04_CERTIFICATES/vp_feshbach_schur_dynamics.py#L11-L47), $`(W_{\rm eff})_{01}=1/(z-1)^2`$ while $`\det(M-I)=11`$. With zero couplings an eigenvalue of $`D`$ can instead survive without appearing in $`W_{\rm eff}`$.

For $|z|>\rho(D)$, $W_{\rm eff}(z)=A+\sum_{k\ge0} z^{-k-1}BD^k C$.

The $k=0$ term already includes entry and exit as in [§06.8.F](#068f-the-feshbachschur-archive-circulation-delay). The example has dimensions $3+2$. After 40 terms at $z=10$ the exact tail $B(D/10)^{40}(10I-D)^{-1}C$ has maximum absolute entry about $4.679\times10^{-40}$. For the adjacency operator of $K(9,11,13)$ the
image and kernel have dimensions $3+30$. In that operator's own spectral splitting the off-diagonal blocks vanish. A nonzero coupling requires specifying which other operator acts.

**A different lift.** On the three-vertex path take the combinatorial Laplacian $L$ and $`B=\left(\begin{smallmatrix}1&0\\1&1\\0&1\end{smallmatrix}\right)`$. Then

```math
B^\top L B=I_2,\qquad LB-BI_2=
\begin{pmatrix}-1&-1\\0&0\\-1&-1\end{pmatrix}.
```

[`D0.Claims.GluingAnomalyTime`](../03_FORMALIZATION/D0/Claims/GluingAnomalyTime.lean#L42-L60) proves the restriction identity and nonvanishing via entry $(0,0)$. [`vp_gluing_anomaly_time.py`](../04_CERTIFICATES/vp_gluing_anomaly_time.py) also checks the entries. The restricted operator sends the constant vector to itself, so it differs from a graph Laplacian. The defect here has rank one, compared with rank two for the simple cycles of [§06.34](#0634-refinement-seam-as-archive-forgetting-boundary) with $N\ge3$. Neither rank supplies a clock.

**Resolution.** Given weights $w_k=\varphi^{-2k}$ and threshold $\varepsilon^2=\varphi^{-16}=(2207-987\sqrt5)/2$, equality holds at $k=8$. The first term strictly below the threshold is $w_9$. Discarding $w_9$ and every following term removes

$$
\sum_{k\ge9}w_k=\frac{\varphi^{-18}}{1-\varphi^{-2}}=\varphi^{-17}>0.
$$

[`vp_loop_floor_epsilon.py`](../04_CERTIFICATES/vp_loop_floor_epsilon.py) also verifies $0<|\Delta_\alpha|<\varepsilon^2$. The threshold is a resolution policy. The nonzero scalar tail alone cannot bound a matrix series or a continuum ultraviolet limit.

Identifying the [signed difference](../03_FORMALIZATION/D0/Spectral/DeltaAlphaExact.lean#L64-L71) $\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}$ in `D0-DELTA-ALPHA-EXACT-001` with a statistic of $C_N$ would require a map, units and sign convention. Inferring a time direction from M1 requires a separate argument.

**Forgetting.** Suppose $g_k=\pi(g_{k+1})+r_k$. For the identity on coupling values and the affine samples of [§06.31](#0631-φ-discrete-rg-as-a-typed-forgetting-step), $r_k=-c$ and the slope is $r_k/\log\varphi$. [`vp_rg_forgetting.py`](../04_CERTIFICATES/vp_rg_forgetting.py)
tests both signs. For example $c=1/5$ gives $|r_k|=1/5>(\sqrt5-2)/2$. The branching identity $p+p^2=1$ holds in all tests, so it supplies no such universal bound on $r_k$.

**Physical use.** A scattering interpretation needs specified states and observables, an evolution law, a scattering map and a controlled limit. For
gravity, first identify which order and return data later tests must recover on the physical execution. [Book 03 §03.27](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity) then asks what that execution costs.

## 06.35 Internal cone speed and the role of time

If one step only connects vertices at graph distance at most one, a product of $k$ steps can have a nonzero entry only along a walk of at most $k$ edges, allowing stays. Hence propagation is bounded by $k$ layers.
Check this support condition on the **step operator**. For example, if $A$ is path adjacency on three vertices, $(A^2)_{13}=1$ in one-based indexing. A single evaluation of $I+A+A^2$ can therefore reach two layers away.

**Units.** Under the common tick convention $\ell_0=\tau_0>0$ for dimensionless tick sizes, the internal ratio $c_{\rm D0}=\ell_0/\tau_0$ equals one. The theorem
[`internal_cone_speed_eq_one`](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L11-L26) takes this equality as input. In the [raw exponentials](../03_FORMALIZATION/D0/Geometry/ArchiveTickGaugeFixing.lean#L7-L16), equality of $e^{\eta G(x)_i}$ and $e^{H(x)_i}$ for all $x,i$ is equivalent to $H=\eta G$ by real injectivity (`D0-COSMO-TICK-GAUGE-EQUIV-001`). [Book 08 §08.37](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0837-results-available-for-a-transfer) describes the common additive ambiguity of the scores after normalization. The SI value $`299\,792\,458\ \mathrm{m/s}`$ is a [metrological definition](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units).

**Connectivity.** For the combinatorial Laplacian of $K(9,11,13)$, vectors supported in one part with zero sum have eigenvalue $33-n_i$ for part size $n_i$. These give eigenvalues $24,22,20$ with
multiplicities $8,10,12$. For a vector with value $a_i$ on each part and total $s=\sum_i n_i a_i$, the Laplacian returns $33a_i-s$. This gives one constant zero mode and a two-dimensional total-zero space of eigenvalue $33$. The 33 dimensions are exhausted. The gap is $20$ and the trace is $24\cdot8+22\cdot10+20\cdot12+33\cdot2=718$.

[`D0.Cosmology.CLightconePercolationOwner`](../03_FORMALIZATION/D0/Cosmology/CLightconePercolationOwner.lean#L189-L202) checks eigenvectors for $0,20$, the trace and bounds on a specified list. The decomposition above explains why the list is complete. The gap concerns connectivity. It supplies no bound on how quickly an arbitrary generator sends a signal.

See `D0-CONNECTIVITY-SPECTRAL-GAP-SPEED-001` and `D0-C-LIGHTCONE-PERCOLATION-OWNER-001`, with [`vp_connectivity_spectral_gap_speed.py`](../04_CERTIFICATES/vp_connectivity_spectral_gap_speed.py) and [`vp_c_lightcone_percolation_owner.py`](../04_CERTIFICATES/vp_c_lightcone_percolation_owner.py).

## 06.36 Finite discrete evolution step-gauge closure

A finite causal section compares a line reading and a time reading in a common unit.

[`FiniteCausalTickSection`](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L43-L71) requires both readings to equal the same positive rational number $s$. Thus

$$
\ell_0=s,\quad\tau_0=s\quad\Longrightarrow\quad\ell_0/\tau_0=1.
$$

The [rescaling and exclusion proofs](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L77-L107) for `D0.Bridge.FiniteCausalTickSection` multiply all three readings by the same positive rational factor or use the two equalities to rule out an unequal pair. The four declarations are

```text
D0.Bridge.finite_causal_tick_section_forces_same_tick
D0.Bridge.finite_causal_tick_section_cone_speed_eq_one
D0.Bridge.common_tick_rescaling_preserves_internal_cone_speed
D0.Bridge.asymmetric_ticks_not_internal_gauge
```

For a physical experiment one still has to identify the readings that share $s$. If one line unit represents $a$ metres and one time unit represents $b$ seconds, $a,b>0$, the calibrated speed is $`(a/b)\,\mathrm{m/s}`$. The internal ratio stays one.

**Adding the role signs.** [`D0.Bridge.FiniteLorentzTickGaugeClosure`](../03_FORMALIZATION/D0/Bridge/TickGaugeLorentz.lean#L14-L40) pairs a tick section with a statement about a [fixed sign assignment](../03_FORMALIZATION/D0/Algebra/RoleSignature.lean#L7-L29) in `D0.Algebra.RoleSignature`.

| Role | A | B | C | D |
|---|---|---|---|---|
| Assigned sign | $+1$ | $-1$ | $-1$ | $-1$ |

[Counting those signs](../03_FORMALIZATION/D0/Algebra/LorentzNoGo.lean#L5-L20) gives $(1,3)$ and excludes $(4,0)$ and $(2,2)$ for that assignment.

```text
D0.Bridge.finite_lorentz_tick_gauge_signature_closed
D0.Bridge.finite_lorentz_tick_gauge_no_euclidean_export
D0.Bridge.finite_lorentz_tick_gauge_no_split_export
```

These three proofs use the table alone. The clock enters the separate speed calculation. Applying the signs to spacetime requires a physical interpretation of the four roles.

### 06.36.1 Graph rank, toral evolution and metric signature

There are three distinct calculations behind the proposed $3+1$ interpretation.

1. The adjacency of $K(9,11,13)$ factors through three part indicators. Its three-vertex triangle minor has determinant two. For $k\ge2$ positive part sizes $n_i$ set $v_i=\sqrt{n_i}$. In the basis of part indicators divided by $v_i$, the restriction to part-constant vectors has entries $v_i v_j$ off the diagonal and zero on it. The symmetric quotient $S_{\rm part}=vv^\top-\operatorname{diag}(n)$ satisfies $x^\top S_{\rm part}x=(v^\top x)^2-\sum_i n_i x_i^2$ ([proof](../03_FORMALIZATION/D0/Combinatorics/MultipartiteLorentzian.lean#L69-L108), `D0-MULTIPARTITE-LORENTZIAN-001`).
   The form is negative on each nonzero vector perpendicular to $v$. Taking $x_i=1/v_i$ gives $k(k-1)>0$. These subspaces account for all $k$ dimensions, giving inertia $(1,k-1,0)$ in positive, negative, zero order. Vectors with zero sum on every part contribute $\sum_i n_i-k$ additional zeros to the full adjacency, hence 30 here. [Book 07 §07.51.3](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#07513-which-quadratic-form) checks the [three-part cubic](../03_FORMALIZATION/D0/Combinatorics/TripartiteSignatureGeneral.lean#L22-L63) (`D0-TRIPARTITE-SIGNATURE-GENERAL-001`). Recovering complete multipartite structure after removing isolated vertices from a graph with one positive adjacency eigenvalue uses a [separate assumption](../03_FORMALIZATION/D0/Bridge/Assumptions/SmithOnePositive.lean#L5-L16) (`ASSUMP-SMITH-ONE-POSITIVE`).
2. The toral automorphism $T$ has trace and determinant $-1$ and obeys $T^2+T=I$. Its roots are $p=\varphi^{-1}$ and
   $-\varphi$. In forward iteration the first contracts. Inverting the map exchanges expanding and contracting directions.
3. The assigned role signs in [§06.36](#0636-finite-discrete-evolution-step-gauge-closure) determine the inertia of a diagonal form on a real four-dimensional space.

In module `D0.Claims.Signature31Split`, [`D0.Claims.signature_31_split`](../03_FORMALIZATION/D0/Claims/Signature31Split.lean#L138-L148) (`D0-SIGNATURE-31-SPLIT-001`) proves the rank, matrix identities and integer sign changes for $f(x)=x^2+x-1$. The signs at $-2,-1,0,1$ are $+,-,-,+$.
The positive root $p$ belongs to $T$. The Galois conjugate of $\varphi$ is $\psi=-p$. Confusing these numbers reverses signs at odd powers. The [Pisot calculation](../03_FORMALIZATION/D0/Dynamics/PisotContraction.lean#L29-L47) (`D0-PISOT-CONTRACTION-TIME-ARROW-001`) establishes $\varphi>1$ and $|\psi|<1$.

[`D0.Physics.GaloisLorentzSignature`](../03_FORMALIZATION/D0/Physics/GaloisLorentzSignature.lean#L37-L53) (`D0-QUASI006-GALOIS-LORENTZ-SIGNATURE-001`) combines the traces $3,-4,-11$ at
powers $2,3,5$, the identity $\det(T^n)^2=1$ and the role count.
Changing the role signs leaves those traces unchanged. A choice of which direction
of the invertible dynamics records a retained history is still required.

**Application.** The finite spin-two example in [Book 07 §07.38](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0738-the-explicit-four-role-projector) uses a [rational form, null propagation covector and time covector](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L15-L27).

```text
eta4 = diag(1,-1,-1,-1)
k4   = (1,1,0,0)
u4   = (1,0,0,0)
```

Since $\eta_4^{-1}=\eta_4$, the dual form gives $\eta_4^{-1}(k_4,k_4)=0$ and $\eta_4^{-1}(u_4,u_4)=1$. [Book 09 §09.02](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0902-a-traceless-stretch) examines the transverse stretch.
The calculation is dimensionless and independent of $G_N$. For the separate roles of the graph quotient, sign assignment and coframe see [Book 07 §07.58](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0758-what-the-supporting-examples-test).

### 06.36A Lorentz factor under a quadratic budget

Take a unit coordinate interval $dt=1$. Suppose a process resolves into an external displacement $dx$ and an internal phase advance $ds$. Impose the two relations

$$
|dx|^2+|ds|^2=1,\qquad d\tau=|ds|.
$$

A lightlike step $v=|dx|=1$ leaves $d\tau=0$, so the ratio defining $\gamma$ is undefined there. For $0\le v<1$,

$$
d\tau=\sqrt{1-v^2},\qquad \gamma=\frac{dt}{d\tau}=\frac1{\sqrt{1-v^2}}.
$$

**Area conservation.** In dimension two let

```math
J=\begin{pmatrix}0&1\\-1&0\end{pmatrix},\qquad F=\begin{pmatrix}1&1\\0&1\end{pmatrix}.
```

Then $F^\top J F=J$, while $F^\top F\ne I$. The coordinate unit vectors become $(1,0)$ and $(1,1)$. This shear
preserves area and changes both the angle and the length of the second vector. The example is included in [`vp_signature_31_split.py`](../04_CERTIFICATES/vp_signature_31_split.py).

One would therefore have to justify a quadratic norm, a unit budget and a clock reading proportional to the residual length on the actual process. The formula for $\gamma$ is conditional on that choice.

**Cross-checks for gravity.** Book 07 uses the tick convention and the selected $\eta_4$ in separate constructions.

- Discrete self-similarity in critical collapse ([§07.49](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0749-critical-collapse-and-discrete-self-similarity)) would require a scaling transformation
  and a solution with that recurrence. Repetition in a finite sequence alone is insufficient.
- A fixed budget can run out even at a finite price. For a halt caused by an infinite price ([§07.9](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#079-boundary-horizon-and-retained-information)), show that the least cost of completing the required operation diverges
  over all admissible implementations as the boundary is approached. The [rank bound in §07.50](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0750-capacity-rank-and-unitarity) and inaccessibility after
  projection alone does not imply an infinite price.

The heat coordinate in [§06.1](#061-standard-reading-of-evolution-and-forgetting) refers to a different evolution. A common physical clock needs an
explicit map of intervals and work, including the treatment of operations that cross the chosen cut.

## 06.37 A torus with address $\varphi^5$

In a dimensionless ring torus let $R>r>0$ be the major and tube radii. Measure the nearest and farthest distances from the axis of revolution in units of the nearest one. Choose the farthest to be $a=\varphi^5$.

$$
R-r=1,\qquad R+r=a.
$$

Solving for the two radii gives

$$
R=\tfrac12(a+1),\qquad r=\tfrac12(a-1).
$$

$$
\frac{R+r}{R-r}=a,\qquad \frac Rr=\frac{1+\xi_5}{1-\xi_5}.
$$

Here $\xi_5=a^{-1}$. Choosing the fifth power is a model input. The following identities
explain its relation to the integer $11$. They require no choice of SI length or mass.

### 06.37.1 The fractional part of the address

For positive odd $n$, the Lucas number $L_n=\varphi^n+(-\varphi^{-1})^n$ is the integer part of
$\varphi^n$ because $0<\varphi^{-n}<1$. For positive even $n$ the sign reverses and $\lfloor\varphi^n\rfloor=L_n-1$. At the fifth
power this gives the following exact equality.

```text
phi^5 = 11 + phi^-5         (L_5 = 11)
xi5  := phi^-5 = phi^5 - 11 = phi^5 - L_5
```

This same integer occurs as a part size of the graph and the magnitude of the signed trace at the fifth iterate. The equality of the numbers is independent of how we interpret the graph or torus.

[Book 02 §02.13.4](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02134-electromagnetic-runtime-normalization) uses this difference in the proposed topological inverse coupling.

```text
alpha_top^-1 = 359/phi^2 - (phi^5 - 11) = 359/phi^2 - xi5
```

The graph gives the count $359$. Assigning it the weight $\varphi^{-2}$ and subtracting the fractional part specifies the expression. Whether this is the physical inverse coupling requires independent evidence.

**Two differences.** The value $137.035628095\ldots$ lies about $0.000371$ below the 2018 reference $137.035999084$ used in Book 02. The signed internal difference $\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}$ is about $-0.000415216862356$. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#a-neutral-leakage-scale) uses the latter in the tentative mass conversion $\Delta_\alpha^2 m_e$. For the subsequent correction to $\alpha_{\rm top}^{-1}$ see [§06.12](#0612-runtime-coefficient-readout-sequence).

### 06.37.2 An integer check

Work in $\mathbb Z[\varphi]$ with basis $(1,\varphi)$. The relation $\varphi^2=\varphi+1$ gives

$$
\varphi^5=3+5\varphi,\qquad \varphi^{-5}=-8+5\varphi.
$$

Subtracting leaves the pair $(11,0)$. Conjugating the first expression gives $8-5\varphi=-\varphi^{-5}$, so its field trace is $11$.

On the matrix side $T^2=I-T$ gives $T^5=5T-3I$. Thus $\operatorname{tr}(T^5)=5(-1)-6=-11$.

[`D0-XI5-TORUS-DEFECT-001`](../03_FORMALIZATION/D0/Claims/Xi5TorusDefect.lean#L14-L19) proves $L_5=11$ and the signed matrix trace. [`golden_return_defect` and its fifth case](../03_FORMALIZATION/D0/Synthesis/ToralCompositionSeventeen.lean#L37-L79) supply the identity over the reals. The integer calculations in
[`vp_xi5_torus_defect.py`](../04_CERTIFICATES/vp_xi5_torus_defect.py) check both representations. No empirical value enters either calculation.

### 06.37.3 Trace-heat time ladder

Since the eigenvalues of $T$ are $-\varphi$ and $\varphi^{-1}$, its powers have the following traces.

```text
T = [[0,1],[1,-1]]          chi_T = x^2 + x - 1
Tr(T^n) = (-1)^n L_n
Delta_T = T^2
Tr((Delta_T)^m) = Tr(T^(2m)) = L_(2m)
```

Both eigenvalues of $\Delta_T=T^2$ are positive. The even traces are power moments. The unnormalized heat trace is $\operatorname{tr}e^{-u\Delta_T}=e^{-u\varphi^2}+e^{-u\varphi^{-2}}$. Its $m$-th derivative at zero is $(-1)^mL_{2m}$, including the dimension $L_0=2$ for $m=0$.

This identifies exactly where the Lucas sequence enters the heat calculation. The odd trace at the fifth iterate enters the address calculation in [§06.37.1](#06371-the-fractional-part-of-the-address).

## 06.38 What does a trace determine?

The ladder of [§06.37.3](#06373-trace-heat-time-ladder) records traces. For a two-dimensional operator $A$, the first two power traces give $\det A=((\operatorname{tr}A)^2-\operatorname{tr}(A^2))/2$, hence the characteristic polynomial. A change of basis preserves every trace. Identifying a particular labelled rewrite in [§06.39](#0639-phason-flips-and-finite-rewrite-inertia) still requires the words and the allowed moves.

The word *archive* also depends on the observation. In [§06.4](#064-activearchive-decomposition) it names a complementary sector. In [§06.24](#0624-forgetting-as-entropy-selected-coupling) a kernel describes what survives forgetting. In [§06.40](#0640-time-as-completed-trace-production) the scalar $B_t$ counts accumulated transfers. A total alone cannot specify the kernel or recover a lost label.

## 06.39 Phason flips and finite rewrite inertia

In [`D0.Physics.PhasonFlipInertia`](../03_FORMALIZATION/D0/Physics/PhasonFlipInertia.lean#L12-L47) a moving defect carries an optional
tick $k$. The predicate `NonzeroAcceleration` means that this tick
exists. Without a tick the count stays zero. With a tick it first becomes one
at $k+1$ and stays there. This model defines cost as that count. Thus existence of a tick implies eventual positive cost.

```text
PhasonFlipCount
InertialCost
phason_flip_drag_positive_cost
```

[`vp_phason_flip_inertia.py`](../04_CERTIFICATES/vp_phason_flip_inertia.py#L14-L49) uses a different count. It compares membership in $`\{0,\ldots,19\}`$ for each of the 43 adjacent pairs of 44 residues modulo 44, leaving the path open.
Starting at zero, the unit step gives one change. Switching to step eight immediately after recording position 11 gives twelve.
The script prices the excess over the uniform path as $\max(0,12-1)=11$. Switching to step zero at the same point keeps every sample inside the window and gives zero changes.
A change of step can therefore leave membership unchanged. Deriving a flip from a physical acceleration and relating either count to physical work remain separate questions.

## 06.40 Time as completed trace production

For this clock count one completed $\Omega_8\to V_9$ comparison as a tick. [Book 01 §01.20](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9) adds a stationary witness to eight oriented labels. Counting labels leaves the duration open. Let $A_t$ be the active amount and $B_t$ the cumulative transfer to the archive. Suppose the same split with $p=\varphi^{-1}$ is applied after each tick.

$$ A_{t+1}=pA_t, \qquad
B_{t+1}=B_t+p^2A_t.
$$

Since $p+p^2=1$, the sum $A_t+B_t$ is conserved. Without replenishment the first two transfers total $(1+p)p^2A_0=pA_0$. Charging $p^2A_0$ twice would keep the input fixed. For $B_0=0$, iteration gives

$$
A_t=p^tA_0,
\qquad
B_t=(1-p^t)A_0.
$$

For $A_0>0$, the active amount stays positive and $t=\log(A_0/A_t)/\log\varphi$. To interpolate as in [§06.6.C](#066c-from-steps-to-continuous-and-symbolic-descriptions),
use the generator $G$ on columns $(A,B)^\top$. The coordinates $A$ and $A+B$ evolve by decay and conservation, respectively. Thus

```math
G=(\log\varphi)\begin{pmatrix}-1&0\\1&0\end{pmatrix},\qquad
e^{tG}=\begin{pmatrix}p^t&0\\1-p^t&1\end{pmatrix}.
```

[`transfer_exp` and `transfer_tick`](../03_FORMALIZATION/D0/IM/ContinuumFromFractalTick.lean#L110-L145) give the matrix for real $t$ and at one tick.
The inverse at $t=-1$ takes $(1,0)^\top$ to $(\varphi,1-\varphi)^\top$, outside the nonnegative cone.

### What fixes the fraction

In the detector model of [Book 01 §01.6](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) the condition $p+p^2=1$ has the unique positive solution $\varphi^{-1}$.
Applying this fraction at every tick requires [the split at each step](../03_FORMALIZATION/D0/Evolution/PhiFractalTickDynamics.lean#L16-L36). An initial split by itself does not impose the later updates.

In particular, for an arbitrary sequence $p_j\in[0,1]$ one can transfer $(1-p_j)A_j$ while conserving the same total. Then $A_t=A_0\prod_{j<t}p_j$.
If $A_0>0$ and $A_t=p^tA_0$ at every tick, division by $A_j$ gives $p_j=p$. A single endpoint leaves the factors free. For instance $(p,p)$ and $(1,p^2)$ give the same $A_2$ and different $A_1$.

The [orthogonal block calculation](../03_FORMALIZATION/D0/IM/SelfSubstrateTrace.lean#L57-L64) (`D0-IM-001`) also conserves a total, $5=5c^2+5s^2$ when $c^2+s^2=1$.
At $c=\varphi/2$ the trace fraction $s^2=(5-\sqrt5)/8$ differs from $p^2$. Conservation alone cannot select this clock.

### Relative archive ratio and archive acceleration

For $A_0>0$, $B_0=0$ and forward differences $\Delta R_t=R_{t+1}-R_t$, the ratio at tick $t$ satisfies

$$
R_t=B_t/A_t=\varphi^t-1,\qquad \Delta^2 R_t=(\varphi-1)^2\varphi^t>0.
$$

For the exponential interpolation in a real tick coordinate $s$,

$$
R''(s)=(\log\varphi)^2e^{s\log\varphi}>0.
$$

Here the denominator shrinks. The amount $B_t$ itself has decreasing increments $\Delta B_t=A_0p^{t+2}$. [`D0-IM-PRED-001`](../03_FORMALIZATION/D0/IM/FractalContinuumPredictions.lean#L23-L63) uses $A_0=1$.
For any fixed retention $0<q<1$, the increments $A_0(1-q)q^t$ still decrease and $R_t=q^{-t}-1$ remains strictly convex. Even with $q=p$, choosing the increasing time coordinate $u=\varphi^s-1$ makes $R=u$ linear. A cosmological application must supply both a scale factor and the map to proper time.

### Elimination of the shared refinement depth

Let $e\le o$ be the registered nonnegative integer depths of
emission and observation of the same record.
Define the [internal depth comparison](../03_FORMALIZATION/D0/Cosmology/SelfUnfoldingObservableRelations.lean#L42-L58) (`D0-SELF-UNFOLDING-OBSERVABLE-RELATIONS-001`) by

$$
1+z_{D0}(o,e)=\varphi^{o-e}.
$$

Splitting $o-e=(o-i)+(i-e)$ gives
[multiplicativity](../03_FORMALIZATION/D0/Cosmology/SelfUnfoldingObservableRelations.lean#L87-L104) through each
intermediate depth $e\le i\le o$. Holding $e$ fixed and advancing $o$ by one gives

$$
1+z'_{D0}=\varphi(1+z_{D0}),
\qquad
\Delta z_{D0}=(\varphi-1)(1+z_{D0}).
$$

The [ratio of the new comparison to the old one](../03_FORMALIZATION/D0/Cosmology/SelfUnfoldingObservableRelations.lean#L119-L154)
is $\varphi$, since $1+z_{D0}>0$. This
determines the multiplier within the chosen law. At zero emission depth we obtain

$$
z_{D0}(n,0)=R_n=\varphi^n-1.
$$

Thus the drift and the increase of the archive ratio coincide for this origin.
Here one unit of depth counts one transfer tick, so
$A_{n+1}/A_n=\varphi^{-1}$. These statements eliminate the depth variable from the selected expressions.

Choosing only a monotone coordinate gives less information. For instance the strictly increasing
coordinate $1+n$ also starts at one, yet its next value is two. It does not obey the same multiplication law.

To transfer the result to an astronomical comparison we need an operational definition of emission, observation,
light propagation and frequency measurement. A comparison
of two positive numbers alone leaves the multiplier free.
See the [observational protocol in Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#a-detector-protocol).

**Fractions of the conserved amount.** Divide by $A_0$ and eliminate
the same depth ([`D0-DYNAMIC-ARCHIVE-MEASURE-REDSHIFT-RELATION-001`](../03_FORMALIZATION/D0/Cosmology/SelfUnfoldingObservableRelations.lean#L180-L218)).

$$
f_{\rm vis}(n)=\varphi^{-n},
\qquad
f_{\rm arch}(n)=1-\varphi^{-n}
                  =\frac{z_{D0}(n,0)}{1+z_{D0}(n,0)}.
$$

At the first tick $f_{\rm arch}(1)=\varphi^{-2}=2-\varphi$.
The counting fraction of the [adjacency kernel](#06361-graph-rank-toral-evolution-and-metric-signature) is $30/33=10/11$. One is
irrational and the other rational. Identifying either fraction with
a measured dark component would require a physical response law.

### What two detections constrain

The two cases are a [prescribed protocol](../03_FORMALIZATION/D0/Cosmology/PhysicalRedshiftDetectionPassport.lean#L78-L123) (`D0-PHYSICAL-REDSHIFT-DETECTION-PASSPORT-001`)
and [two positive readings](../03_FORMALIZATION/D0/Cosmology/PhysicalRedshiftDetectionPassport.lean#L239-L268) (`D0-RAW-DOUBLE-DETECTION-REDSHIFT-NOGO-001`).

Fix the rule before measuring. Assume a detector gives positive readings
$\nu_n$ and that $\nu_{n+1}=p\nu_n$
with the same $p$ at every step. Impose the detector self-return condition

$$
0<p<1,\qquad p+p^2=1.
$$

Then $p=\varphi^{-1}$ and $\nu_n=\nu_0\varphi^{-n}$. The common
calibration $\nu_0$ cancels between emission and observation.

$$
1+z_{\rm phys}=\frac{\nu_e}{\nu_o}=\varphi^{o-e}=1+z_{D0}.
$$

Consequently $\Delta z_{\rm phys}=(\varphi-1)(1+z_{\rm phys})$
when the same emission is observed one tick later.

To see exactly where the hypothesis enters, give an
arbitrary positive detector its relative calibration

$$
C_n=\frac{\nu(n)}{\varphi^{-n}}.
$$

The [factorization](../03_FORMALIZATION/D0/Cosmology/PhysicalRedshiftDetectionPassport.lean#L204-L236) of the measured ratio gives

```math
\frac{\nu_e}{\nu_o}=\frac{C_e}{C_o}\,\varphi^{o-e}.
```

Hence $C_e=C_o$ is necessary and sufficient for this pair to
yield the internal comparison. A different ratio requires a
relative calibration difference. For instance at depths zero and one the readings $(r,1)$ realize any prescribed $r>0$.
Agreement for a single pair leaves $C_n$ free at every other depth.

The [representation theorem](../03_FORMALIZATION/D0/Bridge/PhysicalRedshiftDetection.lean#L16-L37)
takes the protocol as an input (`ASSUMP-PREREGISTERED-SELF-RETURN-FREQUENCY-REPRESENTATION`). A
physical apparatus must realize the same comparison on the same light
signal, with the contraction law checked independently of its measured
redshift. A fitted relative calibration would remove the test.

### A finite cycle counter with a chosen window

[`D0-FINITE-PHASE-CYCLE-FREQUENCY-REALIZATION-001`](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L39-L78) gives a model of the protocol.
On a [rational phase plane](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean#L12-L19) take the quarter
turn $J(x,y)=(-y,x)$. It satisfies

$$
J^4(v)=v,
$$

for every vector. On $(1,0)$ none of the first three powers
returns the vector. The intermediate values are $(0,1),(-1,0),(0,-1)$. Each block of four turns completes one cycle.

Fix a positive integer $N$ of completed
cycles and a positive base duration $W$.
Give the detector at depth $n$ the following transported window and reading.

$$
\Delta t_n=W\varphi^n,
\qquad
\nu_n=\frac{N}{\Delta t_n}.
$$

The ratio $\nu_{n+1}/\nu_n=\varphi^{-1}$
follows from this window law with fixed
count. The four-turn identity justifies the cycle. The window supplies the scale.

Allowing positive integer counts $N_e,N_o$ and positive durations $W_e,W_o$ to vary gives the exact
factorization in [`D0-RAW-CYCLE-WINDOW-REDSHIFT-NOGO-001`](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L197-L232).

```math
\frac{\nu_e}{\nu_o}
=\frac{N_e}{N_o}\,
 \frac{\bar W_o}{\bar W_e}\,
 \varphi^{o-e},
\qquad
\bar W_n=\frac{W_n}{\varphi^n}.
```

Equal counts and equal normalized windows suffice. More generally their two
ratios can compensate. For example, doubling both $N_o$ and $\bar W_o$ leaves the product unchanged.
A different frequency ratio requires at least one
changed input. Conversely, at depths zero and one, counts
of one and windows $1,r$ realize [every positive ratio](../03_FORMALIZATION/D0/Cosmology/PhaseCycleFrequencyRealization.lean#L234-L253) $r$.
[`vp_phase_cycle_frequency_realization.py`](../04_CERTIFICATES/vp_phase_cycle_frequency_realization.py) checks 88 numerator-denominator pairs.
Its `FAIL_` messages mark rejected alternatives.

### Calibrating the tick in seconds

For any positive rate $\rho$ in ticks per second one can choose a duration $1/\rho$ seconds per tick.
Rescaling the duration by $\lambda>0$ divides the rate by $\lambda$ and preserves all depth ratios ([`D0-REDSHIFT-SI-TICK-CALIBRATION-NOGO-001`](../03_FORMALIZATION/D0/Bridge/RedshiftSITickCalibrationNoGo.lean#L39-L87)).

[Book 03 §03.19.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units)
gives an electron time $\tau_e$ (called $\tau_0$ there) under an external action calibration,

$$
\tau_e=\frac{h}{38m_ec^2}\simeq2.1298\times10^{-22}\ {\rm s}.
$$

With $365.25\times86400$ seconds per year this corresponds to $1.4817\times10^{29}$ ticks per year. The [direct D0-RD-01 test](../05_EXPERIMENTS/REDSHIFT_DRIFT/D0_RD_01_PROTOCOL.md#leg-b--minimal-continuous-si-bridge) assumes $1+z(t)=(1+z_0)\varphi^{\rho t}$ with $t$ in years and $\rho\ge0$ in ticks per year.
The [one-sided 99.9% upper limit](../04_CERTIFICATES/vp_d0_redshift_drift_direct.py#L165-L181) is $6.27417\times10^{-9}$ tick per year. No positive drift was detected.
For $\rho>0$, divide the electron rate by that limit to obtain the corresponding lower bound in
the [D0-RDEC-01 comparison](../04_CERTIFICATES/vp_redshift_drift_expansion_coupled.py#L174-L189),

$$
\tau_{\rm cosmological}/\tau_e>2.36\times10^{37}.
$$

The bound applies to that interpolation and data selection. It leaves the physical duration undetermined.
[Book 08 §08.51.2](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08512-repeated-observations) distinguishes this test from the one-step jump.

### Eliminating the SI rate against expansion

For a common observer time and $1+z>0$, combine the drift equations $\dot z=(1+z)H_0-H(z)$ in FLRW and
$`\dot z=\rho\log\varphi\,(1+z)`$ in the constant-rate interpolation.
Express $H_0,H(z)$ and $\rho$ in the same inverse time unit. Then

$$
\frac{H(z)}{1+z}=H_0-\rho\log\varphi=\text{constant}.
$$

[`D0-REDSHIFT-DRIFT-EXPANSION-COUPLING-001`](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean#L43-L70) assumes both representations (`ASSUMP-CONSTANT-RATE-FLRW-REDSHIFT-DRIFT`).
Lean assumes the drift equality for all real $z$ and needs $1+z\ne0$ for division. A change of $H(z)/(1+z)$
across the comparison domain [forces a change of rate](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean#L115-L135) if both relations are retained.
Imposing $H(0)=H_0$ as well at $z=0$ forces $\rho=0$. This normalization is absent from the Lean structure.

**Test.** For a fixed sound horizon $r_d>0$ and positive expansion rate,
$D_H=c/H(z)$ gives $D_H/r_d=C/(1+z)$, with $C=c/[r_d(H_0-\rho\log\varphi)]$ in consistent units. The
[retrospective D0-RDEC-01 comparison](../05_EXPERIMENTS/reports/redshift_drift_expansion_coupled.md)
with six radial [DESI DR2](https://journals.aps.org/prd/abstract/10.1103/tr6y-kpc6)
measurements fits only $C=31.78441\pm0.19922$ using the [radial covariance submatrix](../04_CERTIFICATES/vp_redshift_drift_expansion_coupled.py#L43-L70).
It gives $\chi^2=132.0132$ for five degrees of freedom ($p=8.90\times10^{-27}$). The
five galaxy measurements alone give $p=0.179$. Rejection at $0.001$ depends on the Lyman-$`\alpha`$ point at $z=2.33$.

The full sample rejects the coupled constant-rate model. Its fitted shape contains no $\varphi$. The internal identity for integer depths is independent of that fit. Substituting $1-z/(1+z)$ for $1/(1+z)$ leaves the same shape.
Equating $z/(1+z)$ to a measured dark response still needs an [independent representation](../03_FORMALIZATION/D0/Bridge/RedshiftExpansionArchiveCoupling.lean#L76-L113) (`D0-EXPANSION-DARK-RESPONSE-COUPLING-001`). See [Book 08 §08.51.3](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08513-drift-and-expansion-together).

### What the quadratic unit determines

The minimal polynomial of $p$ over the rationals is $X^2+X-1$. Indeed $\pm1$ are the only possible rational roots and both
fail. The field has degree two. In the basis $(1,p)$ multiplication by $p$ sends the coordinates $(a,b)$ to $(b,a-b)$, giving

```math
T=\begin{pmatrix}0&1\\1&-1\end{pmatrix},\qquad
\operatorname{spec}(T)=\{\varphi^{-1},-\varphi\},\qquad \det T=-1.
```

Since $\det T=-1$, the inverse is integral.
This constructs an automorphism of the lattice $\mathbb Z[p]$ in coefficient coordinates. Passing to the
quotient $\mathbb R^2/\mathbb Z^2$ of that coordinate plane gives a toral
realization. A scalar positive sequence $A_n=p^n A_0$ uses exactly the
same number without introducing that coordinate plane as a physical dimension.
In the real line itself $\mathbb Z[p]$ contains every $p^n$ and is therefore not discrete.

The degree therefore fixes the dimension of this rational multiplication representation.
It leaves the interpretation of a physical clock open. In particular,

- The stable eigendirection contracts forward and expands backward. The inverse map is also a valid lattice automorphism.
- A coding must account for the [boundary of a geometric partition](#0630a1-toral-markov-coding-and-its-boundary). Hyperbolicity
  alone provides no one-to-one identification with raw symbolic sequences.
- No assertion about the last invariant torus of a perturbed mechanical system is needed to construct the
  clock. That question would require a Hamiltonian, a perturbation family and a criterion of persistence.

For the gravitational application the useful test is whether two admitted histories with different clock work remain
distinguishable on the retained output, including future operations. The field degree gives no answer to that test.
See [§07.53](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing).

### Quantities indexed by toral iterates

The [signed trace](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L97-L110) and [determinant](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L23-L40)
follow for every $n\ge0$ from the two eigenvalues ([§06.37.3](#06373-trace-heat-time-ladder), `D0-TORAL-AUTOMORPHISM-GALOIS-BALANCE-001`).

$$
\operatorname{tr}(T^n)=(-1)^n L_n,\qquad
\det(T^n)=(-1)^n,\qquad \det(T^n)^2=1.
$$

Thus $n=2$ is the least positive exponent preserving orientation. The two eigenvalues of $T^2$ are $\varphi^{\pm2}$.

For normalized Haar measure the entropy formula used in
[§06.8.K](#068k-entropy-of-the-memory-torus-automorphism) gives $h_{\rm KS}(T)=\log\varphi$ per
iterate and $h_{\rm KS}(T^2)=2\log\varphi$ per double step. One must specify which step is being counted.

[Book 09 §09.05](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0905-which-quantity-would-be-tested)
defines a proposed log-frequency spacing $I_f=\log\varphi$ for a gravitational-wave test. Connecting
the entropy per iterate to a measured frequency pattern requires a map from iterates to the signal.

### Can finite resolution explain a running coupling?

The scene has 359 undirected edges. Coarse observation can merge distinguishable edge labels. To predict an effective
coupling, specify the observation map and the function of the projected graph that the experiment measures.

For example, a bound

$$
|g(k)-g_0|\le C\varphi^{-k}
$$

would follow if a chosen response were $C$-Lipschitz and its input differed from
its limit by at most $\varphi^{-k}$ in the corresponding norm. A count of edges
alone gives neither hypothesis. The exact energy descent in [§06.33](#0633-renormalized-archive-laplacian-as-finite-forgetting)
even has zero residual on the indicated quadratic form, despite the nonzero operator defect.

To compare this proposal with running in a field theory,
one would need to recover the appropriate scale and scheme, including dependence
on matter content and thresholds.
The example in [§06.31](#0631-φ-discrete-rg-as-a-typed-forgetting-step) gives a discrete slope for specified samples. It cannot predict those samples.

### An experimental analogy

The [abstract](https://api.crossref.org/works/10.1063/5.0310772) of Vasiliev and Vasilieva's dusty-plasma
experiment (DOI `10.1063/5.0310772`) describes how the response of particles to an electron beam depends on
the operating regime. The proposed comparison treats the beam as a probe
and dust as a part of the medium that changes the probe's environment.

`D0-DUSTY-PLASMA-001` is open. [The script](../04_CERTIFICATES/vp_dusty_plasma_d0_mapping.py#L28-L88) assigns the experimental
descriptions truth values and checks a dictionary without reading measurements. Testing a mass fraction $\varphi^{-2}$ or a
spacing $\log\varphi$ would require measured values, a fixed extraction procedure, uncertainties and an independent control.

### Which information is required by gravity?

The [one-family argument](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict)
takes the holders' rights and available connections as given. It distinguishes three moments of comparison.

1. The old holder first sees the address again after one pass $V$. It can check its letter then, without access to the final new letter. After $V^2=I$ even a wrong first answer can leave no trace on the returned input.
2. In the [stopped experiment](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price), one branch ends at handover. All outcomes, including refusals, enter a single normalization. Charging work performed after the handover to that earlier reading would erase the calibration.
3. In the coherent repetition the holder checks the original input at the final recombination. Recording a branch in transit would change this experiment. [Both repetitions](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification) use the same connections and prices.

A [transfer of a quarter unit](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#shared-work-accounting) from the price of $BB$ to that of $BA$ can decrease a column norm while overloading a row. The row power becomes $p+p^2/\sqrt p>p+p^2=1$.
[Changing when receipts are collected](../90_ARCHIVE/d0_paid_existence_2026_12_21/SELECTION_RU.md#switches) can also change the result. Both examples explain why the time of a test belongs to its specification.

Refinement must preserve earlier handovers. [The joint argument](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#all-equations-necessity-and-recovery) retains the internal equations and the boundary terms.
Equality on one cyclic projection could hide a different full response.

For physical time [the displacement before the return](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) matters.
The count of administrative steps does not supply that duration.

The observer may change which tests are available while the medium continues to evolve. The distinction between the medium split and the observer split in
[§06.V16](#06v16-two-split-rule--medium-archive-and-observer-purification) is essential when using either a monotone archive amount or a purified readout.

## 06.V16-TWO-SPLIT-RULE — medium archive and observer purification

In the medium split of [§06.40](#0640-time-as-completed-trace-production), $B_0=0$ and $B_n=A_0(1-\varphi^{-n})$ give $B_{n+1}-B_n=p^2 A_n\ge0$ for $A_0\ge0$. An observer gaining access to more degrees of freedom may see entropy fall while $B_n$ grows. For example, a single qubit of the pure pair $(|00\rangle+|11\rangle)/\sqrt2$ has density $I/2$ and entropy $\log 2$. Access to the entire pair gives entropy zero. This example changes the accessible subsystem. No equality between that entropy and $B_n$ has been assumed.

**What changes for the observer?** In finite dimension let $\Pi,P$ be orthogonal projections with $\Pi P=P\Pi=\Pi$. For the same step $U$ set $F(P)=PU^\dagger(I-P)UP$ as in [Book 00 §00.17](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0017-self-substrate-trace-and-informational-mechanics). The [difference](../03_FORMALIZATION/D0/Metrology/PSDPurification.lean#L21-L33) $P-\Pi$ is an orthogonal projection (`D0-QUANT-MET-002`). With $V=(P-\Pi)U\Pi$,

$$
F(\Pi)-\Pi F(P)\Pi=V^\dagger V\succeq0.
$$

Compare the two leakages on the **same input space**. Their trace difference is $\sum_{ij}|V_{ij}|^2$, zero exactly when $V=0$ ([proof](../03_FORMALIZATION/D0/Metrology/QuantumLimits.lean#L21-L51), `D0-QUANT-MET-001`). This identity holds for every matrix $U$. In the [three permutation tests](../04_CERTIFICATES/vp_quantum_metrology_limits.py#L66-L88), $\Pi$ and $P$ retain the first 3 and 15 coordinates, respectively. Swapping coordinate 0 with coordinate 3 raises the leakage on shrinking the window by one. Swapping 0 with 15 sends it outside both windows and leaves their compressed traces equal to one. The identity step gives zero for both.
For real $\lambda$ with $F(P)-\lambda P\succeq0$, [compression](../03_FORMALIZATION/D0/Metrology/Phi2Flux.lean#L24-L38) gives $\operatorname{Tr}(\Pi F(P)\Pi)\ge\lambda\operatorname{Tr}\Pi$. With $U=I$ and $P\ne0$ no positive $\lambda$ meets the premise. A sector bound at $p^2$ needs independent calibration (`D0-QUANT-MET-003`).

Changing the observer also requires a map preserving histories and tests. An old bit and an independent fresh flag of the same frequency $k$ [disagree with probability](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1194-L1198) $k(1-k)+(1-k)k=2k(1-k)$. The old event must remain readable across its continuations.

A [Page curve for a specified subsystem](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0750-capacity-rank-and-unitarity) needs a state, an evolution and a sequence of observer windows. [Comparing windows at different times](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#09v16-windowed-channel-sign) requires a transport. Nesting at one time gives no sign for such a change.

## 06.spectral. Which site weights preserve the differential?

**Sites and labels.** At depth $N\ge0$ let $L=N+2$. The [number of sites](../03_FORMALIZATION/D0/Geometry/ArchiveModeExponent.lean#L13-L38) is $L^4$ because this model uses a product over four roles (`D0-ARCHIVE-MODE-EXPONENT-001`, `D0-ARCHIVE-ROLE-PHASE-GROUP-001`). The dimension count alone does not choose a spacetime metric.

For the [four cyclic coordinates](../03_FORMALIZATION/D0/Geometry/ArchiveRolePhaseGroup.lean#L33-L56) on $(\mathbb Z/L)^4$ write $(U_r f)(x)=f(x+e_r)$, with $e_r$ a unit step in role $r$. Let $c_r^\dagger$ create that role in the [16-component exterior fibre](../03_FORMALIZATION/D0/Geometry/ArchiveCARFockCarrier.lean#L16-L32). The [forward operator](../03_FORMALIZATION/D0/Geometry/ArchiveCubicalDifferential.lean#L340-L378)
$d=L\sum_r c_r^\dagger(U_r-I)$ [raises degree by one](../03_FORMALIZATION/D0/Geometry/ArchiveCubicalDifferential.lean#L433-L456). Its [square vanishes](../03_FORMALIZATION/D0/Geometry/ArchiveCubicalDifferential.lean#L497-L524) because the shifts commute and the creation operators anticommute (`D0-ARCHIVE-CUBICAL-COBOUNDARY-001`).

Each label specifies a subset of the four roles. The counts by degree are $1,4,6,4,1$ (`D0-ARCHIVE-CAR-FOCK-CARRIER-001`). The [identification with cubical cell types](../03_FORMALIZATION/D0/Geometry/ArchiveCubicalCochainCarrier.lean#L34-L60) (`D0-ARCHIVE-CUBICAL-COCHAIN-CARRIER-001`) uses the same four Boolean coordinates. Its five Betti numbers are supplied as constants. The kernel calculation below uses the operator.

Suppose $w(x)>0$ everywhere and let $s$ multiply every degree by $\sqrt{w(x)}$ at the output site. Put $`d_w=s\,d`$. **Then $d_w^2=0$ exactly for constant $w$.** A constant factor commutes with $d$. Otherwise some edge $x\to x+e_a$ changes $s$, since the role steps generate the carrier. Choose $b\ne a$ and put a unit scalar at $x+e_a$, zero elsewhere. The [two orders of creation](../03_FORMALIZATION/D0/Geometry/ArchiveWeightedExterior.lean#L103-L127) give the following coefficient at $x$.

```math
(d_w^2\psi)_{\{a,b\}}(x)
 = \varepsilon_{ab} L^2 s(x)\,[s(x)-s(x+e_a)]\ne0,\qquad
 \varepsilon_{ab}\in\{-1,1\}.
```

The sign is positive when $a$ precedes $b$ in the chosen role order and negative otherwise. In the [two-site-per-role control](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), $a=A$, $b=B$, $s(0)=1$ and $s(e_A)=2$. The differences there omit $L$, so the value $-1$ corresponds to $-4$ here. The [all-level proof](../03_FORMALIZATION/D0/Geometry/ArchiveWeightedExterior.lean#L131-L162) uses the full operator with the canonical anticommutation relations (CAR) (`D0-ARCHIVE-NAIVE-WEIGHTED-CAR-DEGREE-LEAKAGE-NOGO-001`). The test concerns this placement of a variable factor. Changing the inner product while holding $d$ fixed preserves nilpotency.

### Which operator has sixteen copies?

Fix counting measure on the same cycle product. For the [Hodge operator](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDirac.lean#L49-L66) $D_H=d+d^\ast$, where the forward difference includes $L$, the [square](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracSquare.lean#L570-L586) is

$$
D_H^2=\Delta_{\rm or}\otimes I_{16},\qquad
\Delta_{\rm or}=L^2\sum_r(2I-U_r-U_r^{-1}).
$$

The cross terms cancel by the [anticommutation relations](../03_FORMALIZATION/D0/Geometry/ArchiveCARRelations.lean#L274-L291) (`D0-ARCHIVE-CAR-RELATIONS-001`). The sixteen occupancy labels give independent copies **for the square**. Indeed $`\|D_H\psi\|_2^2=L^2\sum_r\|(U_r-I)\psi\|_2^2`$. On a zero mode each difference must vanish, and the role steps generate every site. Hence the [kernel](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracKernel.lean#L319-L368) consists of constant sections with one amplitude per label. Its dimension is 16 at every level.

Exponentiation commutes with the map $M\mapsto M\otimes I_{16}$. Taking the [matrix trace](../03_FORMALIZATION/D0/Geometry/ArchiveLatremoliereTorusInstantiation.lean#L37-L94) gives

$$
\operatorname{Tr} e^{-uD_H^2}=16\operatorname{Tr} e^{-u\Delta_{\rm or}}.
$$

Divide by the fibre dimension to recover the **unnormalized scalar** trace of [§06.1.1](#0611-heat-trace-operator-and-the-ut-bridge), using the same oriented Laplacian and units. Dividing by $16L^4$ instead gives its per-site average. Lean uses three [integer anticommutators](../03_FORMALIZATION/D0/Geometry/ArchiveCARRelations.lean#L136-L150) checked by `native_decide`. The [matrix check](../04_CERTIFICATES/vp_archive_car_dirac_square.py) independently constructs every entry at $L=2,3,4$ and changes one creation sign together with its adjoint.

Two conventions can change the result.

* **Edges.** At $L=2$ the two neighbours coincide. The oriented difference counts both directions. Its Laplacian is twice the simple graph Laplacian with the same edge weight $L^2$. The [earlier cycle definition](../03_FORMALIZATION/D0/Geometry/ArchiveNaturalTwistedDirac.lean#L64-L84) assigns diagonal 1 per unscaled axis at $L=2$, while $(U-I)^\ast(U-I)=2(I-U)$ has diagonal 2. `D0-ARCHIVE-NATURAL-TWISTED-DIRAC-OWNER-001` proves the adjoint sign for the differences. For $L\ge3$ there are two distinct neighbours in each direction pair.
* **Hopping.** The [hopping matrix](../03_FORMALIZATION/D0/Geometry/ArchiveCARDirac.lean#L74-L127) couples each distinct neighbour with coefficient $L/2$ and Clifford generator $\Gamma_r$. At $L=2$ it is $\sum_r U_r\otimes\Gamma_r$. The shifts commute and square to $I$, so the Clifford relations give $D_{\rm hop}^2=4I$. Its kernel is zero. This rules out transferring the preceding square, kernel or heat identity to both operators.

At $L=2$ this comparison can be made on all $16\cdot16=256$ basis states. On a character $x\mapsto(-1)^{k\cdot x}$ each nonzero bit of $k$ contributes $8(1-(-1))=16$ to $\Delta_{\rm or}$. Thus $D_H^2$ has eigenvalues $16j$ with multiplicities $16\binom4j$ for $0\le j\le4$. Its heat trace is $16(1+e^{-16u})^4$, while the hopping square gives $256e^{-4u}$. The first tends to 16 as $u\to\infty$ and the second to zero.

**Scope of the declarations.** [Symmetry of hopping](../03_FORMALIZATION/D0/Geometry/ArchiveCARDirac.lean#L460-L466) and [symmetry of Hodge](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDirac.lean#L275-L283) apply to the respective matrices (`D0-ARCHIVE-CAR-DIRAC-OWNER-001`). The [declared numbers](../03_FORMALIZATION/D0/Geometry/ArchiveCARDirac.lean#L468-L495) alone cannot identify a kernel. The [trace convention](../03_FORMALIZATION/D0/Geometry/ArchiveLatremoliereTorusInstantiation.lean#L95-L105) (`D0-ARCHIVE-SPECTRAL-TRACE-MULTIPLICITY-GUARD-001`) distinguishes normalized and full fibres. Keep the broader questions `D0-ARCHIVE-CAR-DIRAC-SQUARE-001`, `D0-ARCHIVE-CAR-ZERO-MODE-OWNER-001` and `D0-ARCHIVE-DIRAC-HEATTRACE-MULTIPLICITY-001` at `PROOF-TARGET`.

On fields constant along role $A$, the first sine and cosine on the three remaining axes span a [subspace](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracShell.lean#L388-L407) for $`D_H^2`$ of eigenvalue $(2L\sin(\pi/L))^2$. Its real dimension is $`6\cdot16=96`$ [for sizes](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracShell.lean#L607-L616) $L\ge3$ and [48](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracShell.lean#L685-L691) at $`L=2`$ where the sine terms vanish. Only three of the four one-bit characters above are constant along $`A`$. The [frequency](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeCARDiracShell.lean#L48-L96) tends to $`2\pi`$. For $`L\ge3`$ the [restriction to this shell](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeSpatialShellOperator.lean#L222-L228) is scalar. Permutations [fixing role](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeSpatialShellOperator.lean#L290-L318) $`A`$ preserve the subspace (`D0-SPATIAL-HODGE-SHELL-OPERATOR-001`). Swapping $A$ with $B$ sends a wave depending on $B$ alone to one varying along $A$. This one shell leaves open a decomposition of the first-order operator into four continuum spinor copies (`D0-ARCHIVE-CAR-SPECTRUM-AMPLIFICATION-001`).

For convergence of the whole geometry one would need a common comparison, the corresponding distance and an estimate for this sequence. The [dimension and kernel checks](../03_FORMALIZATION/D0/Geometry/ArchiveLatremoliereTorusInstantiation.lean#L23-L27) (`D0-ARCHIVE-LATREMOLIERE-TORUS-INSTANTIATION-001`) supply only part of that input. If the distances of stages $L,M$ to the same limit are bounded by $C/L,C/M$ for $C\ge0$, the [triangle inequality](../03_FORMALIZATION/D0/Geometry/ArchiveConcreteSpectralPropinquity.lean#L26-L37) gives $C(1/L+1/M)$ between them. Obtaining the stage bounds remains open (`D0-ARCHIVE-CONCRETE-SPECTRAL-PROPINQUITY-001`). See [Book 07 §07.52](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0752-which-limit-would-finish-the-argument) for the extra condition on spectral windows.

### Which weight or projection is being used?

With the products $B_S$ of [§06.34](#0634-refinement-seam-as-archive-forgetting-boundary), let $m_r=2$ at $x_r=0$ and $1$ elsewhere. The scalar and one-form Gram diagonals give $\mu=\prod_r m_r$ and $c_r=\mu/m_r$ (here $c_r$ denotes conductance). Thus $g_{rr}=\mu/c_r=m_r$ is [unchanged by every transverse shift](../03_FORMALIZATION/D0/Geometry/ArchiveTensorSeamCrossRoleNoGo.lean#L26-L66) (`D0-ARCHIVE-TENSOR-RG-METRIC-MEASURE-001`, `D0-ARCHIVE-TENSOR-SEAM-CROSS-ROLE-CURVATURE-NOGO-001`). This excludes cross-coordinate variation of that component for these products.

**Changing the pairing.** Given an invertible real linear map $W$ on all cochains, keep $d$ fixed and put $\delta_W=W^{-1}d^\ast W$. Then $\delta_W^2=W^{-1}(d^\ast)^2 W=0$ and $(d+\delta_W)^2=d\delta_W+\delta_Wd$. For the pairing $\langle u,v\rangle_W=\langle u,Wv\rangle$, [adjointness and the square](../02_REGISTRY/research/certificates/a4d_native_weighted_dirac_boundary.lean#L174-L221) need invertibility. If $W$ is symmetric, [the sum is symmetric](../02_REGISTRY/research/certificates/a4d_native_weighted_dirac_boundary.lean#L223-L261) for this pairing. Positive definiteness of $W$ gives an inner product. If $W$ also preserves each degree, then $\delta_W$ lowers degree by one and the square preserves degree.

The earlier [`D0-ARCHIVE-WEIGHTED-HODGE-DIRAC-001` declaration](../03_FORMALIZATION/D0/Geometry/ArchiveWeightedHodgeDirac.lean#L30-L48) counts degrees and sectors and checks a Boolean set to true. The [direct Lorentzian example](../02_REGISTRY/research/A4D_NATIVE_WEIGHTED_DIRAC_BOUNDARY.md#4-direct-flat-lorentz-binding-on-the-owned-carrier) has nonconstant null modes. Its indefinite pairing gives no positive Hilbert norm.

**Changing the comparison.** Normalize the copied vertex by $1/\sqrt2$ at **both** copies. Keep the zero-extension of edges. The map $J$ is isometric in counting measure. With symmetric fine operator $D$ and $T=(I-JJ^\top)DJ$, the complementary projection is idempotent, so

$$
J^\top D^2J-(J^\top DJ)^2=T^\top T.
$$

This measures the part of $DJ$ outside the retained space ([`D0-REFINEMENT-EXTRINSIC-CURVATURE-001`](../03_FORMALIZATION/D0/Geometry/ArchiveExtrinsicRGCurvature.lean#L18-L53)). On the unscaled oriented cycle take $D=\partial+\partial^\top$ on vertices and edges. The new last edge sees equal endpoint values. For coarse edge amplitudes $e$, the copies of vertex zero at positions $0,L$ receive $-e_0,e_{L-1}$, respectively. Projecting onto the unit vector from the first copy to the last gives $(e_0+e_{L-1})/\sqrt2$. Thus $T^\top T$ is the projector on the corresponding unit row for $L\ge2$.

Its rank and trace are one. For a sum of four such terms, each tensored with three identities of size $2L$, the trace is $4(2L)^3$ and the mean diagonal is $2/L$. [Lean](../03_FORMALIZATION/D0/Geometry/ArchiveExtrinsicRGCurvature.lean#L55-L103) starts this calculation with the specified endpoint row. [Exact cycle checks](../04_CERTIFICATES/vp_archive_graded_rg_extrinsic_curvature.py#L93-L132) use $B(B^\top B)^{-1}B^\top=JJ^\top$ for the raw copy $B$ and construct the projector at $L=2,3,4,5,10$ (`D0-ARCHIVE-1D-RG-EXTRINSIC-CURVATURE-001`). The changed column is a vertex column whose discarded part vanishes. Identifying the four-term sum with a physical curvature still needs a derivation.

### Which operators act on the 16 labels?

[Permuting roles](../03_FORMALIZATION/D0/Geometry/RoleFockPermutation.lean#L967-L991) acts on the four occupation bits with the sign of the induced permutation of occupied roles. Exchanging two occupied roles reverses the order of their creation. The [unsigned transposition](../04_CERTIFICATES/vp_archive_car_permutation_canonicity.py#L38-L46) misses that minus sign (`D0-ARCHIVE-CAR-PERMUTATION-CANONICITY-001`). Parity assigns $(-1)^j$ to a label with $j$ occupied roles, giving eight of each sign. Since each hop flips one bit, parity carries a [hopping eigenvector](../03_FORMALIZATION/D0/Geometry/ArchiveCARDirac.lean#L422-L452) at $\lambda$ to one at $-\lambda$ (`D0-ARCHIVE-CAR-PARITY-SPECTRUM-001`).

For $D_H$ permute the site coordinates and the signed labels **together**. This maps the shift and creator of each role to those of its image. The sum of products in $d=L\sum_r c_r^\dagger(U_r-I)$ is unchanged, where $c_r^\dagger$ creates role $r$. The [joint action](../03_FORMALIZATION/D0/Geometry/ArchiveDiagonalRoleTransport.lean#L491-L503) commutes with $D_H$. Acting [only on the labels](../03_FORMALIZATION/D0/Geometry/ArchiveDiagonalRoleTransport.lean#L760-L777) can fail already at $L=3$ (`D0-DIAGONAL-ROLE-HODGE-SYMMETRY-001`).

Let $N_{\rm deg}$ multiply a label of degree $j$ by $j$. Since $d$ raises and $d^\ast$ lowers degree, [the commutator](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeGradingSymmetry.lean#L197-L238) is $[N_{\rm deg},D_H]=d-d^\ast$, nonzero on a scalar supported at one site. Parity anticommutes with $D_H$. Parity and $N_{\rm deg}$ [commute with its square](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeGradingSymmetry.lean#L258-L283) (`D0-HODGE-GRADING-SYMMETRY-001`).

If the **full** matrix algebra on the labels acts unitally on a finite-dimensional space over a field of characteristic zero, the dimension is a multiple of 16. Indeed the [diagonal matrix units](../03_FORMALIZATION/D0/Geometry/ArchiveCARAssociativeEnvelope.lean#L231-L254) act by projections of equal trace since $\operatorname{Tr}(E_{ij}E_{ji})=\operatorname{Tr}(E_{ji}E_{ij})$. Their sum is the identity (`D0-ARCHIVE-CAR-CLASS-MINIMALITY-001`). This argument does not settle minimality for the four Clifford generators alone.

Keeping only vertices and oriented edges changes the answer. Put $m=L^4$. The [incidence map](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeDiracZeroModePollutionNoGo.lean#L44-L61) $B$ from $m$ vertices to $4m$ edges kills exactly the constants, so $B$ and $B^\top$ have rank $m-1$. The [truncated operator](../03_FORMALIZATION/D0/Geometry/ArchiveHodgeDiracZeroModePollutionNoGo.lean#L79-L108) sends $(u,v)$ to $(B^\top v,Bu)$. Its nullity is $5m-2(m-1)=3m+2$, already 50 at $L=2$ (`D0-ARCHIVE-TRUNCATED-01-HODGE-ZERO-MODE-POLLUTION-NOGO-001`).

### Moving the differential and changing a return

**A change of basis.** For an invertible map $Q_j$ on each degree use $`d'_j=Q_{j+1}d_jQ_j^{-1}`$. The middle maps cancel, giving [the exact product](../03_FORMALIZATION/D0/Geometry/ArchiveMovingDifferential.lean#L44-L62) $`d'_{j+1}d'_j=Q_{j+2}(d_{j+1}d_j)Q_j^{-1}`$ (`D0-MOVING-GRADED-DIFFERENTIAL-001`). This preserves a zero square and cannot erase a nonzero one. Weighting only the output, as in [the site test](#06spectral-which-site-weights-preserve-the-differential), lacks that cancellation. For instance $d_0=(1,1)^\top$ and $d_1=(1,-1)$ satisfy $d_1d_0=0$. With $Q_1=\operatorname{diag}(2,1)$, $d_1Q_1d_0=1$, whereas $(d_1Q_1^{-1})(Q_1d_0)=0$. In coordinates with the dot pairing, preserving $(Qx)^\top y'=x^\top y$ for all $x$ forces [the dual action](../03_FORMALIZATION/D0/Geometry/ArchivePrimalDualMovingAction.lean#L169-L179) $y'=Q^{-\top}y$. Transporting an existing pairing leaves its physical choice open (`D0-PRIMAL-DUAL-MOVING-ACTION-001`).

**A change of cell.** Send $(x,S)$ to the [dual cell](../03_FORMALIZATION/D0/Geometry/A4DLocatedPrimalDualCell.lean#L142-L168) $(x-\mathbf1_{S^c},S^c)$. On the way back add the indicator of the dual label, then complement that label (`D0-LOCATED-PRIMAL-DUAL-CELL-001`). The site returns exactly, even for $L=2$. Exchanging blocks of sizes $j$ and $4-j$ requires $j(4-j)$ swaps. Thus composing the [signed stars](../03_FORMALIZATION/D0/Geometry/A4DLocatedTopologicalStar.lean#L893-L920) in degree $j$ gives $(-1)^{j(4-j)}I$. An [odd role permutation](../03_FORMALIZATION/D0/Geometry/A4DLocatedTopologicalStar.lean#L948-L955) reverses the sign of the intertwining relation (`D0-LOCATED-PRIMAL-DUAL-STAR-001`). Such duality does not choose a metric.

**A change of boundary condition.** On complex cochains let each shift $U_r$ multiply by a fixed phase $h_r$ when crossing its seam. Then $U_r^L=h_r I$ [on every cycle](../03_FORMALIZATION/D0/Geometry/ArchiveTwistedRoleDifference.lean#L245-L258). The shifts still commute. For $|h_r|=1$ the [twisted operator](../03_FORMALIZATION/D0/Geometry/ArchiveTwistedHodgeDirac.lean#L883-L890) is self-adjoint and its [square](../03_FORMALIZATION/D0/Geometry/ArchiveTwistedHodgeDirac.lean#L716-L724) acts on each label separately (`D0-HODGE-GENERIC-TWISTED-HOLONOMY-001`). As before, a zero mode must be fixed by every shift. If even one $h_r\ne1$, going around that cycle gives $\psi=h_r\psi$, so [the kernel vanishes](../03_FORMALIZATION/D0/Spectrum/TwistedHodgeZeroModeLifting.lean#L363-L373). With all $h_r=1$ the [real operator](../03_FORMALIZATION/D0/Geometry/ArchiveTwistedHodgeDirac.lean#L1154-L1161) has a [16-dimensional real kernel](../03_FORMALIZATION/D0/Spectrum/TwistedHodgeZeroModeLifting.lean#L375-L378). Real and imaginary parts solve the same equation independently, giving sixteen complex amplitudes (`D0-HODGE-TWISTED-ZEROMODE-LIFTING-001`).

The [companion blocks in Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0453-the-companion-blocks) have a different return requirement. If the fourth and third powers must be identities, their [common rational multiplier](../03_FORMALIZATION/D0/Edge/EdgeHolonomySelectorRevision.lean#L58-L88) must be one (`D0-EDGE-HOLONOMY-SELECTOR-REVISION-001`). No condition on the four archive phases follows without a map relating the two returns.

### How close is the corrected multiplier?

Use the full real $D=D_H$ with counting measure. Let $P$ [average each label](../03_FORMALIZATION/D0/Geometry/ArchiveCanonicalZeroModeProjector.lean#L24-L47) over the sites. It is the [orthogonal projection onto the kernel](../03_FORMALIZATION/D0/Geometry/ArchiveCanonicalZeroModeProjector.lean#L80-L92) (`D0-ARCHIVE-CANONICAL-ZERO-MODE-PROJECTOR-001`). On constants $D+P$ is the identity. On their orthogonal complement it equals the invertible restriction of $D$. Hence the [pseudoinverse](../03_FORMALIZATION/D0/Geometry/ArchiveDiracPseudoinverse.lean#L42-L79) $D^+=(D+P)^{-1}-P$ satisfies $D^+D=DD^+=I-P$ (`D0-ARCHIVE-DIRAC-PSEUDOINVERSE-OWNER-001`).

Write $\pi(f)$ for multiplication by a real site function. In [one row](../03_FORMALIZATION/D0/Geometry/ArchivePseudoinverseTwist.lean#L18-L70) of $[D,\pi(f)]u$ each role contributes a signed $L(f(y)-f(x))u(y,t)$, where $t$ flips that occupation. The neighbour is $y=x+e_r$ for an occupied output role and $x-e_r$ otherwise. Define $G(f)u$ by evaluating $u(x,t)$ instead. The [remainder](../03_FORMALIZATION/D0/Geometry/ArchivePseudoinverseTwist.lean#L87-L113) $E=[D,\pi(f)]-G(f)$ then vanishes on constants. Thus $EP=0$, and the [algebraic identity](../03_FORMALIZATION/D0/Geometry/PseudoinverseTwistAlgebra.lean#L28-L56) (`D0-ARCHIVE-PSEUDOINVERSE-TWIST-ALGEBRA-001`) gives

$$
\rho(f)=\pi(f)+ED^+,\qquad D\pi(f)-\rho(f)D=G(f)+EP=G(f).
$$

Let $K$ bound $L|f(y)-f(x)|$ on every edge. Cauchy–Schwarz on the four terms per row and the energy identity for $D^2$ give [the estimate](../03_FORMALIZATION/D0/Geometry/ArchivePseudoinverseTwist.lean#L172-L218) $`L^2\|Eu\|_2^2\le 4K^2\|Du\|_2^2`$. Substitute $D^+u$ and use $`\|(I-P)u\|_2\le\|u\|_2`$ to get $`\|\rho(f)-\pi(f)\|_{2\to2}\le 2K/L`$. This [tends to zero](../03_FORMALIZATION/D0/Geometry/ArchivePseudoinverseTwist.lean#L243-L266) for uniformly bounded $K$.

The identity does **not** imply multiplicativity. For $`f=1_{\{x_A=0\}}`$, [integer matrix products](../04_CERTIFICATES/vp_archive_pseudoinverse_twist.py#L67-L87) give $\rho(f)^2\ne\rho(f)$ at $L=2,3$, although $f^2=f$. Across levels this indicator has least bound $K=L$, so the uniform estimate does not imply decay for this sequence. See `D0-ARCHIVE-PSEUDOINVERSE-TWIST-OWNER-001` and `D0-ARCHIVE-TWIST-DISPLACEMENT-BOUND-001` for the two positive results.

### 06.spectral.1 What converges under fresh sampling?

Keep the same oriented difference $\Delta_{\rm or}$ and put $\Theta_L(u)=\operatorname{Tr} e^{-u\Delta_{\rm or}}$. On each new grid sample the same integer frequency $k\in\mathbb Z^4$ by [reduction modulo](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L115-L129) $`L`$. This choice differs from copying the first vertex in [§06.34](#0634-refinement-seam-as-archive-forgetting-boundary). The [Fourier calculation](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L61-L96) gives

$$
\lambda_L(k)=4L^2\sum_r\sin^2(\pi k_r/L),\qquad
0\le4\pi^2\sum_r k_r^2-\lambda_L(k)\le
\frac{4\pi^4}{3L^2}\sum_r k_r^4.
$$

For $x\ge0$, $|\sin x|\le x$ and $1-\cos x\le x^2/2$ give $0\le x-\sin x\le x^3/6$ by integration. Multiply by $0\le x+\sin x\le 2x$ to obtain $0\le x^2-\sin^2 x\le x^4/3$, valid also for negative $x$ by symmetry. The bound grows with $k$, so convergence for fixed $k$ alone cannot justify summation.

[Fourier inversion](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L233-L255) gives every mode with its multiplicity. The scalar trace factors as

```math
\Theta_L(u)=\left(\sum_{j=0}^{L-1} e^{-4uL^2\sin^2(\pi j/L)}\right)^4
\ \longrightarrow
\ \left(\sum_{m\in\mathbb Z}e^{-4\pi^2 u m^2}\right)^4=:\Theta(u)
\qquad(u>0).
```

Choose the representatives $-L/2<m\le L/2$, counting the even endpoint once. The chord bound $\sin y\ge2y/\pi$ on $[0,\pi/2]$ gives $4L^2\sin^2(\pi m/L)\ge16m^2$. Extend each summand by zero outside this interval. The summable bound $e^{-16u m^2}$ permits the [fixed-time limit](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L349-L379). The full Hodge square carries sixteen copies at every level and in this limit.

**The order matters.** [Poisson summation](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L364-L402) gives

$$
u^2\Theta(u)=\frac{1}{16\pi^2}\left(\sum_{m\in\mathbb Z} e^{-m^2/(4u)}\right)^4
\ \longrightarrow\ \frac{1}{16\pi^2}
\qquad(u\downarrow0).
$$

Only the zero term survives in the last sum. For fixed $`L`$, the [finite trace](../03_FORMALIZATION/D0/Geometry/ArchiveProductSpectrumConvergence.lean#L405-L418) tends to $L^4$ and $u^2\Theta_L(u)\to0$. The two iterated limits differ (`D0-ARCHIVE-PRODUCT-SPECTRUM-CONVERGENCE-001`).

**Taking both limits together.** For $u=u_L\downarrow0$ and $L\to\infty$, write $c_L=u_LL^2$. A [separate calculation](https://github.com/gvakhrushev/d0_15/blob/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29/sectors.md#L156-L168) distinguishes three scales for the scalar trace.

1. If $c_L\to0$, then $0\le u_L^2\Theta_L(u_L)\le c_L^2\to0$.
2. If $c_L\to c$ with $0<c<\infty$, divide the one-dimensional sum by $L$. Its summands converge uniformly as functions of $j/L$ on $[0,1]$. The Riemann sum gives $`u_L^2\Theta_L(u_L)\to c^2(\int_0^1 e^{-4c\sin^2(\pi x)}\,dx)^4`$.
3. If $c_L\to\infty$, use $x=m\sqrt{u_L}$ in the centred representatives above. The mesh $h=\sqrt{u_L}$ tends to zero and the half-width $\sqrt{c_L}/2$ diverges. The exponent $-4c_L\sin^2(\pi x/\sqrt{c_L})$ tends uniformly on compact intervals to $-4\pi^2x^2$. For $R>h$, the chord bound controls the two tails of the sum multiplied by $h$ by $`2\int_{R-h}^\infty e^{-16x^2}\,dx`$. The scaled sum thus tends to $`\int_{\mathbb R}e^{-4\pi^2x^2}\,dx=1/(2\sqrt\pi)`$. Its fourth power gives $1/(16\pi^2)$.

At $u=1/L^2$ the second case gives about $0.009058735$, compared with $0.006332574$ in the third. [Finite checks](https://github.com/gvakhrushev/d0_15/blob/06571e4068a61c5a9a53fd63dd07d11090b6a9c6/02_REGISTRY/audit_2026_12_29/inputs/spectrum.py#L34-L53) sample these scalings. The Lean limits cited above fix one parameter at a time.

**Which spectrum?** [Assigning eigenvalues by list position](../03_FORMALIZATION/D0/Geometry/ArchiveEnumerationSpectrumWeyl4NoGo.lean#L25-L61) gives $K+1$ values at or below each integer $0\le K<L^4$ (`D0-ARCHIVE-ENUMERATION-SPECTRUM-WEYL4-NOGO-001`). At $L=2$ that list ends at 15, below the first positive oriented eigenvalue 16. The [scene inventory](../03_FORMALIZATION/D0/Continuum/PhysicalSceneSpectralTowerInventory.lean#L43-L86) unfolds the pullback of an equality kernel and compares two lists of multiplicities of lengths four and five (`D0-PHYSICAL-SCENE-SPECTRAL-TOWER-INVENTORY-001`). It supplies no identification of the physical tower. The flat heat limit establishes no curved response, signature or compatibility of the transported record with the sampled modes. See [Book 07 §07.41](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0741-from-heat-traces-to-a-finite-response).

## 06.41 Which clock events can count as points?

A clock step, a record entry and an event capable of affecting another event have different tests. The [event study, §§4–7](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) gives a way to reject a proposed identification before inferring a metric.

1. Unroll the clock in time. Give the forward and return uses of a gate separate labels. Track each whole packet to its next use.
2. Within each operation, change one allowed input while holding the other inputs fixed. Record which outputs can change. A path through this graph can disappear under composition. For instance, two controlled flips with the same control bit cancel.
3. For a physical influence claim, exhibit compatible interventions within one execution, including the time and holder of each reading. Retain the order induced by these influences. Contracting a bookkeeping refinement must preserve this interpretation.

For two comparable endpoints let $N\ge3$ count only the interior events. Count strict pairs and three-element chains once in chronological order. Divide by $N(N-1)$ and $N(N-1)(N-2)$ respectively to get $f_2,f_3$. If the order is reachability along one packet's unique successor, all events in the interval lie on one path, even if some moments are hidden. Every two are comparable. Ten chains with disjoint interiors, no cross relations and the same two exterior endpoints expose a different failure.

| Candidate interior | Pair fraction | Triple fraction |
|---|---:|---:|
| One chain with at least three events | $1/2$ | $1/6$ |
| Ten equal chains as their length grows | $1/20$ | $1/600$ |
| Independent volume-uniform sample in a flat four-dimensional diamond, in expectation | $1/20$ | $1/2100$ |

For length $m$ per chain the counts are $10\binom m2$ and $10\binom m3$. A match of the pairs alone would accept the wrong order. These exclusions apply only to the indicated choices of event.

**Two wires on the four-position clock.** Restrict the [two permutations](../90_ARCHIVE/d0_closure_2026_12_22/d0_research_checks.py#L193-L224) to packets with each pair AB or BA. Gates 0 and 1 invert the control. Gates 2 and 3 conditionally invert the target. Starting with the control at site 0, end with the target one turn later. Form the interval by individual gate dependence. Both wires carry their own differences. Each conditional gate also passes a control difference to the target. Changing the initial control toggles each of the two contributions to the final target, so its net effect is zero. The target itself can flip once if the control changes between gates 2 and 3.

| Order around the clock | Interior vertices | $f_2,f_3$ | After inserting a vertex on each interior edge |
|---|---:|---|---|
| 0, 1, 2, 3 | 4 | $5/12,1/12$ | $17/42,19/210$ |
| 0, 2, 1, 3 | 5 | $3/10,1/30$ | $5/18,5/126$ |

Restriction to the old vertices restores exactly the original order. In the [two-wire test](https://github.com/gvakhrushev/d0_15/blob/66386793c6d1aa5543ab3f562102f8082a2c9124/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L5978-L6035) the original width is two for any positive number of turns. The wires cover the interior by two chains. Just before the last gate both vertices belong to the interior, since gate 2 has already transmitted to the target and gate 3 will transmit from the control. They are incomparable at the same layer. Compare the [test for one, two and four turns](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_order.py#L19-L53). Even counting only chains on each wire gives limiting lower bounds $1/4,1/24$ by balancing their lengths. This rules out using those coordinates directly as a volume sample. [The next test](#0642-a-test-using-only-the-event-order) also handles interacting chains.

**The measure must come from an [independent registration rule](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).** For a positive conformal factor $\Omega$ in four spacetime dimensions, on one coordinate region $\Omega^2\eta$ at constant intensity $\rho$ per physical volume and $\eta$ at intensity $\rho\Omega^4$ produce the same Poisson law in coordinates. Conformal rescaling preserves causal order. No count of chains can distinguish the resulting data. Separate the number of names, their Golden mass and the calibrated volume. Changing an encoding must not create new physical volume without a measured reason.

**Sampling error.** Fix the tips at proper time separation $\tau>0$. For independent volume-uniform points in a flat four-dimensional diamond, $f_2$ is the average over unordered pairs of half the indicator of comparability. This kernel has mean $1/20$ and variance $9/400$. Its conditional mean given one point is $(F_-+F_+)/2$ for the two subinterval volume fractions in [§07.54](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#three-averages-of-the-same-two-fields).

In units $\tau=1$, let $t$ be time from the midpoint and $r$ the spatial radius. Set $u=1/2+t-r$, $v=1/2-t-r$. Integration of the angles and the change of variables give density $12(1-u-v)^2$ on $u,v\ge0$, $u+v\le1$. Thus $`\langle u^i v^j\rangle=24\,i!j!/(i+j+4)!`$. With $A=u(1-v)$ and $B=v(1-u)$ the two fractions are $A^2,B^2$. Expansion gives

$$
 \langle A^2\rangle=1/20,\qquad\langle A^4\rangle=1/105,\qquad
 \langle A^2B^2\rangle=1/2100.
$$

By symmetry the conditional mean has variance $(1/105+1/2100)/2-1/400=1/400$. This is also the covariance of two kernels sharing one point, by conditional independence. There are $3\binom N3$ unordered pairs of such pairs. Disjoint pairs have zero covariance. Hence

```math
 \operatorname{Var}(f_2)=\frac{4(N-2)+18}{400N(N-1)},\qquad
 \operatorname{sd}\!\left(\frac{315(1-20f_2)}{2\tau^2}\right)
 \sim \frac{315}{\tau^2\sqrt N}.
```

For $\tau=1/4$, a million points still give a standard deviation near $5.04$. Fixed-order chain statistics with bounded kernels have variance $O(1/N)$ under independent sampling because disjoint tuples are independent. As $\tau\to0$, $N\tau^4\to\infty$ therefore suffices for both $f_2$ and $f_3$ to differ from their expectations by $o_P(\tau^2)$. This controls sampling error in the curvature estimates of [§07.54](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0754-what-one-causal-interval-can-measure). For the scalar means the common constant cancels and the field range is $O(\tau)$ on a smooth patch. The normalized weights have denominators converging to positive limits. A dependent sequence of D0 records needs its own error bounds and an actual rule for the physical endpoints.

### Sampling two clock readings

The [clock test in §07.55](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#two-clock-readings-per-event) needs volume averages of individual events. Suppose $N$ points are sampled independently and uniformly in physical volume. For bounded smooth fields and exact times, $N\tau^4\to\infty$ suffices for convergence in probability. Indeed the squared proper times $a,b$ from the past tip and to the future tip, scaled as $A=a/\tau^2$ and $B=b/\tau^2$, are bounded. Their half-sum has mean tending to $1/6$. The estimated moments fluctuate by $O_P(N^{-1/2})$ before division by $\tau^2$. The same argument permits known bounded weights with nonvanishing mean if they correct the sampling measure.

The constant matters. On a flat diamond with constant fields put $\bar s=\langle(A+B)/2\rangle$. In the notation of [§07.55](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0755-testing-the-field-equations-on-the-same-events), the estimated energy times $\tau^2$ is $(900x-180y)/(6\bar s)$ with $x=1-5\langle A^2+B^2\rangle/(18\bar s^2)$ and $y=5\langle AB\rangle/(3\bar s^2)-1$. At the flat means $\bar s=1/6$, $\langle A^2+B^2\rangle=1/10$ and $\langle AB\rangle=1/60$, both $x,y$ vanish. Differentiating with respect to the three averages gives the centred contribution of one point

$$
 \psi=-9000(A^2+B^2)-10800AB+6480(A+B)-1080 .
$$

The [flat integrals](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_clocks.py#L48-L75) give $\langle\psi^2\rangle=712800/7$. The linearized standard deviation of the energy estimate is about $319.1/(\tau^2\sqrt N)$. A single pass saves work. It still takes many points to resolve a small signal.

For a deterministic comparison the errors in dimensionless moments must be $o(\tau^2)$. Uniform absolute errors $o(\tau^4)$ in both squared durations and $o(\tau^2)$ in the fields suffice with the correct measure and sample. A fixed positive change of time unit rescales both arms and $\tau$ together, preserving the zero test. A bias varying with the event need not. [Metric cell volumes and the cone boundary](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#comparing-one-issued-record-with-its-price) give an alternative on a regular grid.

### When no volume sample is available

[Five or seven geodesics](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0756-five-geodesics-for-energy-seven-for-curvature) avoid the choice of weights. The two radii must refer to the same launch directions. A change of order $r^2$ in their scalar products can contribute a finite false curvature after the two measurements are subtracted.

There is a sharper limitation even with fixed directions. In flat space let $g_{ij}=g(v_i,v_j)$. Add $`c\,t^4(g_{ij}^2-1)/3`$ to every squared chord time at $t=r$ and $t=r/2$. In [§07.56](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0756-five-geodesics-for-energy-seven-for-curvature) the added terms cancel in $16D_{ij}(r/2)-D_{ij}(r)$, leaving the scalar products unchanged. In $4[4D_{ij}(r/2)-D_{ij}(r)]/r^4$ they survive. The inferred sectional data become $c(1-g_{ij}^2)$, precisely those of $R_{abcd}=c(g_{ac}g_{bd}-g_{ad}g_{bc})$. The Bianchi identity and the unused chord still agree. Constant fields now give the false result $E=-3cg$. Even the same-ray times are unaltered.

The [exact control](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_geodesics.py#L50-L67) uses $c=1$. It explains the fourth-order accuracy requirement on the squared times. A common change of unit acts on the radii as well. It cannot turn zero curvature into this signal.

## 06.42 A test using only the event order

**Pairs and triples can both be right on the wrong order.** Here is a finite example. Take 25 chains of nine vertices each. Choose 202 different ordered pairs of chains. Add one arrow per pair, from the last of the bottom $a$ vertices of the first chain to the first of the top $b$ vertices of the second. Use $(a,b)=(2,4)$ on 200 pairs, $(4,4)$ on one and $(2,2)$ on one. Take the transitive closure.

The central vertices form an antichain of size 25. The original chains cover all vertices, so the width is exactly 25. No chain can cross twice since all arrivals lie strictly above all possible departures on that chain. Each added arrow contributes $\sum_{j=1}^{k-1}\binom aj\binom b{k-j}$ chains of size $k$, in particular $ab$ pairs and $ab(a+b-2)/2$ triples. Add $25\binom9k$ within chains. If $C_k$ counts strict chains in increasing order and $f_k=C_k/(N)_k$ uses the falling factorial, the [225 events](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_order.py#L91-L143) give

$$
 C_2=2520,\quad C_3=5352,\quad C_4=6019,\qquad
 f_2=1/20,\quad f_3=1/2100,\quad f_4=6019/2495102400 .
$$

Count $C_4=\sum_{i\prec j}p_i q_j$ by its middle comparable pair, using the strict past size of $i$ and strict future size of $j$. The flat reference mean of $f_4$ is $1/705600$. Substituting the first two fractions alone into [§07.54](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#what-a-sample-must-represent) would return zero Ricci readings.

### What a narrow order rules out

The width is the maximum size of an antichain. It equals the least number of chains partitioning the events by [Dilworth's theorem, Theorem 6.17](https://www.appliedcombinatorics.org/book/s_posets_dilworth.html). If width is at most $w\le N$, use $w$ chains, allowing empty parts. For $N=wq+s$, $0\le s<w$, define

$$
 M_k=(w-s)\binom qk+s\binom{q+1}k,\qquad W=w(w-1).
$$

This is the minimum from within-chain counts, by balancing lengths. The measured pair count makes the bound stronger. For $k\ge3$ and integer $0\le r\le(q-1)/2$,

$$
 C_k\ge M_k+W(k-1)\binom{r+1}k+
 \binom r{k-2}\left(C_2-M_2-W\binom{r+1}2\right).
$$

**Proof.** For a cross pair $x<y$, let $i$ count predecessors of $x$ in its own chain and $j$ successors of $y$ in its chain. Extending on these two sides gives $\binom{i+j}{k-2}$ chains with exactly one crossing. Each has a unique crossing pair. Charge $\beta=\binom r{k-2}$ per cross pair. For each ordered pair of chains, at most $d+1$ pairs have $i+j=d$. The entire possible shortfall below this charge is at most

$$
 \sum_{d<r}(d+1)\left(\beta-\binom d{k-2}\right)
 =\beta\binom{r+1}2-(k-1)\binom{r+1}k.
$$

It remains to balance $F(x)=\binom xk-\beta\binom x2$ on the lengths. The line through $F(q),F(q+1)$ lies below $F$ at every nonnegative integer. Indeed the second differences for the first binomial are $\binom j{k-2}$. To the right of $q+1$ these are at least $\beta$. For $x<q$, the excess of the first binomial over its line, divided by $\binom{q+1-x}2$, is the weighted mean of $\binom j{k-2}$ on $x\le j<q$ with weights $j+1-x$. The minimum occurs at $x=0$, since increasing $x$ shifts relative weight to the right. Summing at zero gives $(2/k)\binom{q-1}{k-2}$. For $d=k-2$ and $q-1\ge d$, each factor in $\binom rd/\binom{q-1}d$ is at most $1/2$ when $r\ge d$. Thus the ratio is at most $2^{-d}\le2/k$. When $r<d$ the charge is zero. The same quotient for $\binom x2$ is one. Summing the supporting line proves the inequality.

### The sharp threshold for pairs and triples

Suppose $N$ grows and $f_2\to1/20$. On any subsequence with width at most a fixed $w$, divide the bound by $(N)_k$ and let $r/N\to u<1/(2w)$. The leading terms give

```math
 \liminf f_k\ \ge\ \frac1{k!\,w^{k-1}}+\frac{u^{k-2}}{(k-2)!}
 \left(\frac1{20}-\frac1{2w}-\frac{w(w-1)(k-2)}{2k}u^2\right).
```

For $w=24$, $r=\lfloor N/100\rfloor$ and $k=3$ the right side is $26407/54000000>1/2100$. Thus $f_3\to1/2100$ requires at least **25 chains** eventually. For $w=35$, $r=\lfloor3N/400\rfloor$ and $k=4$ it is $31729469/21073920000000>1/705600$. The pair and fourth limits require at least 36 chains. Sharpness below concerns only the first threshold.

To attain the first threshold, put equal meshes on 25 chains of length $1/25$ in units of total mass. Join two different chains in the stated order when the distances $x$ from the bottom of the first and $y$ from the top of the second obey $x/a+y/b<1$. Use $(a,b)=(1/100,1/100)$ on 100 ordered pairs and $(7/500,1/140)$ on the other 500. Both distances are less than half a chain, so no two crossings compose. Each triangle adds area $ab/2$ to $f_2$ and integral $ab(a+b)/6$ of $x+y$ to $f_3$ in the limit. Adding the within-chain terms $1/50$ and $1/3750$ gives exactly $1/20$ and $1/2100$. Even the within-chain fourth fraction tends to $1/375000$, above the reference.

### How unlikely is a small width?

Fix the interval and condition on $N$ independent volume-uniform points in a flat four-dimensional diamond. In the Poisson calculation of [Roy, Sinha and Surya, Eq. (9)](https://arxiv.org/pdf/1212.0631#page=5) the mean chain count is the flat integral $\chi_k$ times the $`k`$th factorial moment of the count. At fixed $N$, the same ordered integral applies to each of the $(N)_k$ distinct labelled tuples. For $1\le k\le N$ this gives $\mathbb E f_k=\chi_k=6\cdot12^{k-1}/[k(2k-1)!(2k+1)!]$. An unordered group of $k$ labels is a chain with probability $k!\chi_k$. Disjoint groups are independent. Counting partitions into $w$ nonempty chains therefore gives

$$
 \Pr(\mathrm{width}\le w\mid N)
 \le\frac{N!}{w!}\binom{N-1}{w-1}\chi_q^{w-s}\chi_{q+1}^s .
$$

Indeed one can split a smaller cover to size $w$. For each ordered composition of $N$ the expected number of labelled partitions is $N!\prod_i\chi_{n_i}$. The ratios $\chi_{k+1}/\chi_k=3/[(k+1)^2(2k+1)(2k+3)]$ decrease, so balancing maximizes the product. Divide by $w!$ and bound the probability of at least one partition by its expected count.

For $N=225$ and $w=25$ this is below $3.15\cdot10^{-140}$. The program rounds up to the looser bound $2^{-463}$. The bound is for a fixed sampling model and a fixed test. Selection after searching intervals, correlations or a different measure require their own analysis. The [order command](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md) needs no clock to test this specific sampling model at a prespecified significance level. A compatible order alone supplies neither volume nor a dynamical law.

From a checkout containing the [pinned program](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/interval.py) in Git history, use the [project Python 3.11](../README.md#reproduce-a-result) and run the following example. The program uses `int.bit_count()`.

```sh
sample=$(mktemp -d)
rev=8b224f24bcc900be1c225366dca1ef5257d5f3db
git show "$rev:05_EXPERIMENTS/CausalIntervals/interval.py" > "$sample/interval.py"
printf '%s\n' '{"N":5,"edges":[[0,1],[0,2],[1,3],[2,3],[3,4]]}' > "$sample/order.json"
python3 -B "$sample/interval.py" --order "$sample/order.json"
```

The counts are $C_2=9,C_3=7,C_4=2$. The two chains `(0,1,3,4)` and `(2)` cover all events. The incomparable pair `(1,2)` proves that one chain cannot suffice.

## 06.43 Which payments does one complete delivery determine?

Could an apparatus lose an old name on the way to a correct final report? Consider a finite trial that delivers *resolved histories*, including refusals, at their absolute probabilities $P_w$. A history $w$ consists of a starting name and one transition per stage. The distribution $P$ sums to one. At each stage let $q_e$ be the marginal probability of transition $e:i\to k$ and $\mu_i,\mu'_k$ the input and output marginals. Each paid transition identifies both endpoints, even when several transitions share them. The prefix fixes the current input. Initially allow branching, merging and dependence on the whole past.

Use the [work and information rule](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price) on the very same transitions. In the [resolved-history calculation](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/FLOW_RU.md#L11-L68), $p=\varphi^{-1}$, $r_e=p^{c_e}$ weights the gross work and $s_i=p^{I_i},u_k=p^{I'_k}$ weight the two credits. Require $\sum_e r_e\le1$ at each stage. One sufficient construction is a single prefix code for **all** transitions at that stage, including refusals, with letter costs 1 and 2 and gross cost at least the codeword cost. The cylinders are disjoint and the two child weights sum to the parent's since $p+p^2=1$. Separate codes per input need not meet the common bound. Even two prefix-free letters both billed at cost one would give $2p>1$.

Require $s_i\ge\mu_i$, $u_k\ge\mu'_k$ and nonnegative launch weights $\nu_i$ with $\sum_i\nu_i\le1$. Assume that the complete trial has no additional amplification, in the precise sense

$$
 P_w\le R_w=\nu_{i_0}\prod_{e:i\to k\ {\rm in}\ w}\frac{r_e^2}{s_i u_k}.
$$

This inequality concerns unconditioned outcomes. Write $H$ for the prefix entering a stage, $i$ for its current input, $E$ for the transition and $k$ for its new name. Below $I(E;H\mid i)$ denotes conditional mutual information and $H(E\mid k)$ conditional entropy. Use natural logarithms. For probability $a$ and subprobability $b$ set $D(a\Vert b)=\sum_{j:a_j>0}a_j\log(a_j/b_j)$. Write $\mu_0$ for the launch distribution. On the occupied support,

$$
\begin{aligned}
 \mathbb E_P\log(P_w/R_w)
  &=D(\mu_0\Vert\nu)+\sum_{\rm stages}
    \bigg[I(E;H\mid i)+2D(q\Vert r)+H(E\mid k)\\
  &\hspace{38mm}+\mathbb E_P\log\frac{s_i u_k}{\mu_i\mu'_k}\bigg].
\end{aligned}
$$

To verify the identity, factor $P_w$ into the initial probability and the conditional probabilities of the successive transitions. At one stage the ratio inside the logarithm factors as

$$
 \frac{P(E=e\mid H)}{q_e/\mu_i}
 \left(\frac{q_e}{r_e}\right)^2
 \frac{\mu'_k}{q_e}\frac{s_i u_k}{\mu_i\mu'_k}.
$$

The first factor contributes the conditional mutual information since $q_e/\mu_i=P(E=e\mid i)$. The third is the reciprocal of $P(E=e\mid k)$. For $B=\sum b_j>0$, Gibbs' inequality gives $D(a\Vert b)=D(a\Vert b/B)-\log B\ge0$ with equality only at $b=a$. The absolute bound ensures positive denominators on the support. Every term on the right of the balance is nonnegative, while each log ratio on the left is nonpositive. Thus $P_w=R_w$ for every occupied history and $\nu=\mu_0$. The transition law depends only on $i$. Zero conditional entropy makes $k$ determine the incoming transition, hence its input and by backward induction the whole prefix. On each occupied transition

$$
 r_e=q_e=\mu'_k=u_k,\qquad s_i=\mu_i,\qquad
 r_e^2/(s_i u_k)=\mu'_k/\mu_i .
$$

A stage with no increase in the number of occupied names therefore induces a [bijection with unit transmission](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/WorkFlow.lean#L14-L29). Each input must lead somewhere, and outputs cannot be shared. On the same name set this is a permutation.

For a [binary split](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/FLOW_RU.md#L112-L120) of mass $p^m$ with integer $m$, assume one codeword of integer cost per transition. Since $r=q$ exhausts the code budget there can be no surcharge. For costs $a\le b$ we have $p^a+p^b=p^m$. Both costs exceed $m$, and $2p^{m+2}<p^m$ forces $a=m+1$, hence $b=m+2$. Start at $m=0$ for a single root of mass one. The order of the two letters remains free. Grouping the four two-letter words into packets $`\{AA,BB\}`$ and $`\{AB,BA\}`$ instead gives masses $p^2+p^4,2p^3$.

Under the weaker bound $zP_w\le R_w$ for $0<z<1$ the sum of losses is at most $-\log z$. The [history proof](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/HistoryFlow.lean#L68-L125) uses `issued 1` for exact recovery. For example, multiplying every success amplitude by $1/2$ divides its probability by four and leaves the distribution conditional on success unchanged. A report that omits the refusals cannot detect this loss. Interference presents a different issue, discussed [below](#06432-which-outcome-did-the-instrument-resolve).

### 06.43.1 The deadline and the weight bound

On the [two-pass clock](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time)
the second pass can restore the input. Reading the record after the
first pass can expose a discrepancy that would be invisible after
the second. The deadline tells us when to compare. We must also
justify the absolute weight against which the reading is tested.

Take one transition with $P_w=q_e=\mu_i=\mu'_k=\nu_i=s_i=u_k=1$.
Give it a single codeword of cost one, so $r_e=p<1$. The prefix
and credit inequalities hold. Yet $R_w=p^2<1=P_w$. Even a reader
who sees the full transition in time can report this discrepancy.
This tests the numerical inequalities alone. To derive the bound
from M1 one must explain why such a billing rule cannot occur on an
admitted execution. The conclusions of [§06.43](#0643-which-payments-does-one-complete-delivery-determine) use the bound as a
hypothesis.

### 06.43.2 Which outcome did the instrument resolve?

For an instrument with one operator $K_x$ per outcome and input
state $\rho$, the condition $\sum_x K_x^\dagger K_x\le I$ bounds
the total reported probability by one. Equality for every input requires the operator sum to be the identity. A missing outcome can carry the positive remainder via its square root. This [completeness test](#060-active-timeevolution-sector-law) leaves the individual
credits unspecified. For instance, the single operator $K=I$
reports probability one for any normalized input, including when a
proposed absolute bound is $p^2$.

If the apparatus resolves a history $w$, compare
$\operatorname{Tr}(K_w\rho K_w^\dagger)$ directly with its proposed
$R_w$, including refusals in the record. If distinct paths interfere
at one output, the terminal probability alone supplies no such
path distribution. In the [balance with a common output](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/FLOW_RU.md#L70-L110) suppose $`m_y=\|\sum_{w\to y}v_w\|^2`$ with $\sum_y m_y=1$ and $`\|v_w\|\le c_w=\sqrt{R_w}`$. On a positive output set $L_y=\sum_{w\to y}c_w$ and assign **auxiliary** shares $P_w=m_y c_w/L_y$. The triangle inequality gives $m_y\le L_y^2$, hence $P_w^2\le m_yR_w$. This differs from the bound on a resolved history.

For example, two parallel contributions $v_1=v_2=1/2$ with $c_1=c_2=1/2$ yield $m_y=1$, $P_w=1/2$ and $R_w=1/4$. To recover the credited names by the test in the linked calculation, the total output mass compatible with each name must fit its credit weight. Recovering a transition from two names also requires that its endpoints identify it. The [early receipt and recombination tests](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price)
specify their own observables and calibration.

## 06.44 Checking the comparison across scales

**Which archive?** Check the object in the first two columns before carrying a result between sections.

| Sense | Mathematical object | Where to look | What requires more evidence |
|---|---|---|---|
| 1. Complementary subspace | $\mathcal H_{\rm archive}=\mathcal H_{\rm active}^\perp$ ($\Pi_{\rm active}+\Pi_{\rm archive}=I$) | [§06.4](#064-activearchive-decomposition), [§01.0](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#010-active-supportfoundation-layer) | A tensor-product factorization or partial-trace entropy |
| 2. Forgetting / coupling kernel | Dephasing map $\Delta(\rho_N)$ or max-entropy kernel $K_N^*$ | [§06.5](#065-forgetting-maps-as-typed-quotients), [§06.24](#0624-forgetting-as-entropy-selected-coupling) | Recovery of erased labels without a joint isometry |
| 3. Accumulated scalar transfer | $B_t=(1-p^t)A_0$ for $B_0=0$ and repeated split $A_{t+1}=pA_t$ | [§06.40](#0640-time-as-completed-trace-production) | Microscopic operator structure or physical dark-sector identification |
| 4. Scene adjacency kernel | 30-dimensional $\ker A$ of $K(9,11,13)$ ($\operatorname{rank}A=3$) | [Rank calculation](#06361-graph-rank-toral-evolution-and-metric-signature), [block coupling](#0634a-four-finite-calculations-for-a-proposed-dynamics), [unitary tick](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#010-active-supportfoundation-layer) | Nonzero active–archive coupling without a separate step operator $U_N$ |

**Which clock does the code use?** The map
$`N_\tau(x,y)=(y,x+y)`$ ([definition](../03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean#L21-L30))
uses the swapped coordinates of [$`S`$ in §06.30a.1](#0630a1-toral-markov-coding-and-its-boundary). For $J(x,y)=(y,x)$ we have
$N_\tau=JSJ$ and $T=JN_\tau^{-1}J$. Thus the
[two-sided code](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean#L224-L241)
$C$ satisfies $`N_\tau C=C\,\mathrm{shift}`$ on the quotient, with $`(\mathrm{shift}\,w)_j=w_{j+1}`$. In the
coordinates of this book, $`T(JC)=(JC)\,\mathrm{shift}^{-1}`$. This
distinguishes the direction of time from the sign in $UTU^{-1}=-S$.

The [surjectivity proof](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean#L589-L611)
gives a preimage for every torus point. In
[the measure calculation](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean#L90-L139)
a countable union of specified affine lines has planar measure zero.
For representatives in the open unit square, equal torus points have
equal planar coordinates. This test compares representatives.
The [two words of §01.21.2](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01212-from-a-word-to-a-dynamical-system) rule out a global inverse on the torus.
Almost-everywhere uniqueness would need a separate check of the expansions. The [unique normalized stationary pair](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean#L155-L186) for the
rule with rows $(p,p^2),(1,0)$ has ratio $\varphi^2:1$. Identifying the measure
pushed forward by the code with Haar measure remains a separate step.

**A test on a tower.** The
[section construction](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean#L246-L259)
starts from compatible truncations with a bound. For
[coframe covariances](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L293-L317)
compare two different hypotheses. If the symmetric matrices converge
entrywise and $\det g_n\le -c^2$ with $c>0$, the bound passes to the
limit. In a compatible tower a uniform bound on all
partial sums of a fixed positive power of each absolute coordinate forces the new entries at each test point to tend to zero.
At even one point where these entries realize the coframe metrics as in
[`coframeCov_no_uniform_floor`](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L333-L347), this rules out a uniform positive
lower bound on $\lvert\det e_n\rvert$. Check the norm and the
identification of the entries before using the limit estimate.

For the commutative four-dimensional torus,
[the grid calculation](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean#L159-L180)
bounds the Hausdorff distance in the ambient sup norm by $\pi/L$
for $L>0$. Every grid lies on the torus. Using the opposite grid to approximate points in each direction gives the two-grid bound $\max(\pi/L,\pi/M)$ for positive $L,M$. For a function of
Lipschitz constant $K$ the [error at a grid point chosen for each torus point](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean#L250-L261) is at most
$K\pi/L$. A spectral comparison would also need to control the
operators on the chosen spaces.

## Sources and earlier formulations

The [crosswalk](../02_REGISTRY/LEGACY_CROSSWALK.md#book-06) gives the
earlier manuscript references. See the [shared vocabulary](../02_REGISTRY/VOCABULARY.md)
and the [claims registry](../02_REGISTRY/claims.csv) for the current terms.
