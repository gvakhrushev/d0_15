# BOOK 03 — Finite Action Operators and Scene Dynamics

[Shared notation](../02_REGISTRY/VOCABULARY.md#golden-constants-and-recurring-symbols) for $`p,L,A,W,\delta_0`$

A record may change while its feedback determinant stays fixed. In the [golden gate](#0326-golden-tick-gate) with $p=\varphi^{-1}$, rotate the retained projector $P$ and the tick $U$ by the same unitary conjugation. The loss $F=P U^\dagger(I-P)UP=p^2P$ rotates with them. Its eigenvalues stay fixed, while a comparison against a fixed reference can detect the new orientation.

Rank alone does not suffice. On two complex coordinates keep the golden tick fixed and move the retained line from $e_1$ to $e_1+i e_2$. The second line is invariant under $U$, so its loss vanishes.

**Which operation makes the distinction cost work?** This is the question connecting the finite model to gravity. The following three steps lead to [two local identities and an absolute comparison](#03271-what-the-price-at-one-starting-point-measures).

1. Specify the future comparison and the physical operations on one retained record ([§03.1.3](#0313-path-memory-and-a-wavefunction-model-the-412) and [§03.26.1](#03261-forward-only-order-comparison-with-an-internal-stage-register)).
2. Account for information and work on the [whole history](#0330a-work-and-information-along-a-history). To use [§03.25](#0325-cvft-master-bootstrap-action), identify the heat and feedback terms on that clock and justify stationarity. Check how the [six contributions](#033-action-as-a-finite-admissible-operator-stack) enter the same comparison.
3. Vary every independent field with its [boundary conditions](#038-finite-equations-of-motion). Test the physical source after transport and refinement in
  [the joint argument, §7](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).

On the [clock with two returns](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict), a holder who already knows the answer must pass it on. An [early receipt](#how-the-early-receipt-fixes-the-price) fixes a scale that could disappear from the final reading. [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#reading-the-field-test-directly-from-the-record) explains how much accuracy the equations require.

**Standard-language guide.** A scene is a finite complex, a tick a step of evolution and the archive the complement of the retained space. A projection,
a partial trace and a measurement give different maps. Specify the map at each
use. The [vocabulary](../02_REGISTRY/VOCABULARY.md) gives the conventions.

The book works at finite resolution. Claims about measured couplings, particle spectra, gravity or cosmology require their own comparisons.
## 03.0 Active action/variation layer

Fix a finite feedback matrix $F_N$ and a scalar $z$. Where $\det(I-zF_N)\ne0$, choose a local branch of the logarithm. A positive determinant allows the real logarithm. The determinant contribution is

```text
S_fb = -log det(I - z F_N)
```

With $z$ fixed, Jacobi's formula gives

```text
delta S_fb
= Tr[(I - z F_N)^(-1) z delta F_N]
```

With trace pairing $`\operatorname{Tr}(\Pi\,\delta F_N)`$, the covector is

```text
Pi_fb = z(I - z F_N)^(-1)
```

For a field $x$ insert $\delta F_N=D_xF_N[\delta x]$. If the allowed directions are commutators $[K,F_N]$, cyclicity gives $\operatorname{Tr}([F_N,\Pi_{\rm fb}]K)=0$ even for nonzero $\Pi_{\rm fb}$. If $z$ also varies, add $`\operatorname{Tr}((I-zF_N)^{-1}F_N)\,\delta z`$. Other terms contribute their own derivatives.

## 03.1 Standard reading of action and finite incidence/clique complex terminology

The incidence maps give boundary and coboundary operators. A variational functional assigns a number to each allowed configuration. One calibration fixes a dimensional scale once the remaining ratios and unit conventions are known.

[Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#carrier-invariants-and-honest-spectrum) gives the adjacency rank 3 and nullity 30 of $K(9,11,13)$ from its three part sums. These counts leave the following operator choices open.

### 03.1.1 The finite spectral triple `X_D0 = (A, H, D)` (DEF 15.2.1)

To use a finite spectral triple, specify the three data in the proposed construction.

1. Start with the path algebra over $\mathbb Q(\varphi)$, including reverse arrows so that reversal defines an involution. A cycle has powers of arbitrary length. Specify a finite-dimensional quotient by an involution-stable ideal or a finite matrix image respecting reversal. Check which orders survive.
2. Choose a faithful $*$-representation $\pi$ of that algebra on $H$ after extending scalars. For instance, sending each path from $u$ to $v$ to the matrix unit $E_{vu}$ on $\ell^2(V)$ makes all paths with those endpoints identical. Faithfulness here concerns the image algebra.
3. Choose a self-adjoint $D$ and compute its commutators. On the two-point diagonal algebra take $D$ to swap the coordinates. The commutator norm for $\operatorname{diag}(a,b)$ is $|a-b|$, so the two point states have distance one. Replacing $D$ by $\operatorname{diag}(1,-1)$ preserves its eigenvalues but makes that distance infinite.

For two states $x,y$ on $A$, the spectral distance is

```math
d(x,y)=\sup_{a=a^*\in A}\{\,|x(a)-y(a)|:\ \|[D,\pi(a)]\|\le1\,\}.
```

If a commuting element separates the states, scaling it gives infinite distance. The representation and the position of the eigenspaces matter. The separate solenoid test in Book 07 finds a finite wrap defect and checks a two-dimensional tensor projection. It supplies no map between these systems.

### 03.1.2 Spectral-action reading of mass and `α`; the zeta-residue route (THE 15.4.2)

One can choose $D^2=L_{\rm sym}$ or specify another Laplacian. Record the choice when comparing levels. For positive eigenvalues $\lambda_n$ of $D^2$, counted with multiplicity, omit the kernel.

```math
\zeta_D(s)=\operatorname{Tr}'|D|^{-s}=\sum_{\lambda_n>0}\lambda_n^{-s/2}=\sum_{\mu_n>0}\mu_n^{-s},\qquad \mu_n=\sqrt{\lambda_n}.
```

The finite sum is entire in $s$. The proposed dimension pole requires a separate limit and proof of continuation [^b03-1]. At zero this sum counts the rank. Assigning mass units to the levels or calibrating a trace pair as in [Book 08 §08.39](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0839-si-calibration) needs additional hypotheses.

The edge model uses $\zeta_E(s)=358(p^2)^{-s}+(p^2-p^5)^{-s}$. Thus $\zeta_E(0)=359$ and $\zeta_E(-1)=359p^2-p^5=\alpha_{\rm top}^{-1}$, by [the two integer moments](../03_FORMALIZATION/D0/Spectral/ZetaResidueAlpha.lean). The latter is a trace. The shift $p^5=\xi_5$ is already included. The difference $\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}$ is a separate question in Book 02. These traces depend on the multiset of weights. To test [path order in §03.1.3](#0313-path-memory-and-a-wavefunction-model-the-412) we need a record of composition.
<a name="0313-why-the-wavefunction-is-an-algebraic-sum-of-path-memory-classes-the-412"></a>
### 03.1.3 Path memory and a wavefunction model (THE 4.1.2)

Assign each path in an admitted finite family a class $\mathrm{Hol}(\gamma)=q(\gamma)\in\mathcal Q$. Concatenation must respect multiplication in the chosen memory quotient. The group algebra retains the histogram of classes ending at $x$.

```math
\begin{aligned}
\Psi(x)&=\sum_{\gamma:\,0\to x}[q(\gamma)]
\\&=\sum_{q\in\mathcal Q}\#\{\gamma:0\to x,\ q(\gamma)=q\}\,[q]\in\mathbb Q(\varphi)[\mathcal Q].
\end{aligned}
```

A total probability can lose which classes contributed.
The memory algebra must preserve every distinction a required future observer can test. For example, retaining only a total fails if two histories of equal weight give different answers to an allowed order test.

A labelled classical distribution can keep that distinction too. To show interference one must exhibit a coherent preparation, a transformation and a readout.

A scalar character sends $ij$ and $ji$ to the same complex number. In $Q_8$ these products are $k$ and $-k$. Every scalar character loses the order sign.

Left multiplication on quaternion coordinates gives eight distinct orthogonal matrices $L_q$, with $L_qL_r=L_{qr}$ and $L_{q^{-1}}=L_q^\top$. On columns $r$ acts first. Right multiplication by $i$ commutes with them and squares to $-I$. In complex coordinates $(x_0+ix_1,x_2-ix_3)$ it acts by the scalar $i$. This faithful complex representation has dimension two, minimal by the scalar obstruction.

**Group sums.** $L_1+L_{-1}=0$ loses a nonzero formal sum. For $R_q e_r=e_{qr}$, the identity column of $\sum c_qR_q$ recovers every coefficient. Send $e_q$ to the four coordinates of $q$ by $T$. Then $TR_q=L_qT$, $TT^\top=2I$ and $T^\top T/2=(I-R_{-1})/2$. This is [the projector](../03_FORMALIZATION/D0/Representation/OrderMemoryReadout.lean#L125-L149) $`E_4`$ in the terminal order $(1,i,j,k,-1,-i,-j,-k)$. It keeps the differences of opposite coefficients.

**Readout.** The product $iji^{-1}j^{-1}$ acts by $-I$. An isolated squared norm cannot see this sign. On the second arm of the [golden splitter](#0326-golden-tick-gate), insert either $+I$ or $-I$ and recombine with the inverse. For a unit input in the first arm, the amplitudes change from $(1,0)$ to $(p^3,-2p\sqrt p)$. Their squared weights obey $p^6+4p^3=1$. Erasing inter-arm coherence before recombination gives the same second-port weight $2p^3$ in both cases. Physical preparation, local access and calibration remain to be justified.

See [OrderMemoryReadout](../03_FORMALIZATION/D0/Representation/OrderMemoryReadout.lean#L31-L96), [GoldenOrderInterferometer](../03_FORMALIZATION/D0/Representation/GoldenOrderInterferometer.lean#L19-L63) and [the finite check](../04_CERTIFICATES/order_memory_verify.py). The response uses the quadratic Born assumptions. The [CKM application in Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0444-ckm-as-noncommutative-phason-holonomy) requires its own map.
## 03.2 Role and boundary of this book

Books 01 and 02 specify the support and response. Here
the question is what changes under an allowed variation.

| Quantity | Meaning | Use |
|---|---|---|
| $S(\gamma)$ | work less information along one history | [§03.3.0a](#0330a-work-and-information-along-a-history) |
| $\mathcal S_{\rm stack}$ | contributions included in a test | [§03.3](#033-action-as-a-finite-admissible-operator-stack) |
| $S_{\rm fb}$ | Log determinant evaluated on the leakage operator, with a chosen loop weight | [§03.0](#030-active-actionvariation-layer) |
| $H+J$ | Heat plus feedback for the specified pair of operators | [§03.25](#0325-cvft-master-bootstrap-action) |
| $\Lambda_{\rm act}$ | scale for dimensional comparisons | [§§03.6](#036-single-full-cycle-action-section), [03.16](#0316-how-a-change-of-scale-propagates) |

A list of terms leaves their coefficients and the identity between functionals to
be proved. A scale choice cannot resolve an ambiguity in the dimensionless action.

Book 04 compares particle coefficients. Books 07 and 08 ask which results transfer to fields and cosmology.
For gravity, each proposed identification must survive
differentiation on the actual independent variations.

## 03.3 Action as a finite admissible operator stack

For a fixed complex, the following expression lists the contributions to check.

```math
\mathcal S_{\rm stack}=J_{\rm scene}+S_{\rm coeff}+S_\Lambda+S_\partial+S_{\rm heat}+S_{\rm terminal}.
```

Identify the scene and coefficients, scale, boundary, heat depth and terminal readout. A common derivation must account for cross terms and show that no cost is counted twice. See the [comparison of the actions](#0329-comparing-the-proposed-actions).

A second measured scale can test the model. Using it to set a sector parameter changes the calibration contract. The single-scale convention requires

```math
\text{new sector scale}=\varnothing
\quad\text{after}\quad
\Lambda_{act}\ \text{has been chosen}.
```

The [score of a history in §03.3.0a](#0330a-work-and-information-along-a-history) $S=\sum\mathrm{Cost}-\sum\mathrm{Info}$ enters the [sum over histories in §03.3.0](#0330-weights-and-the-statistical-sum-over-histories) through one weight $p^S$ under the calibration below. Summing also counts how many histories contribute to each class.
<a name="0330-why-an-action-exists-at-all-the-statistical-sum-over-histories"></a>
### 03.3.0 Weights and the statistical sum over histories

At level $k$ fix a finite set $\Gamma_D(k)$ of admitted histories $\gamma=(v_0,e_1,v_1,\ldots,e_N,v_N)$ and a memory class $q(\gamma)$ for each. Multiplying the edge weights $p^{C_i}$ and the visit factors $p^{-I_i}$ of [§03.3.0a](#0330a-work-and-information-along-a-history) counts each visit once. For composition with memory see [§03.10(c)](#0310c-composition). The [stationarity test in §03.25](#0325-cvft-master-bootstrap-action) needs a separate link from the weights to its operators.
This gives $w(\gamma)=p^{S(\gamma)}$ with $S(\gamma)=\sum_{i=1}^N C_i-\sum_{i=0}^N I_i$ and $p=\varphi^{-1}$. For any weight $w$ form
```math
Z_D(k):=\sum_{\gamma\in\Gamma_D(k)} w(\gamma)\,[q(\gamma)],
```

Here $[q]$ is a basis vector in the class algebra. The same coefficient counts as in [§03.1.3](#0313-path-memory-and-a-wavefunction-model-the-412) apply with each path weighted by $w$. If a level allows arbitrarily many repetitions, bound the duration or supply a convergence theorem before using the sum.

**When is the weight exponential?** Assume weights depend only on an additive score and decrease with it.

1. Normalize $w(0)=1$ and impose $w(s+t)=w(s)w(t)>0$ on the entire score domain. Independent concatenation justifies this step only for scores one can actually combine.
2. On $\mathbb Z$ use induction and $w(-n)=1/w(n)$ to obtain $w(n)=w(1)^n$. On $\mathbb R$ positivity fixes the rational powers and monotonicity extends them by density.
3. For a strictly decreasing weight, $w(s)=e^{-cs}$ with $c=-\log w(1)>0$. Rescaling the score rescales $c$.
4. Set $w(1)=p$ when the unit is the golden branch with $p+p^2=1$. This additional calibration fixes $c=\log\varphi$.

Then $w(\gamma)=\varphi^{-S(\gamma)}$. Probabilities need normalization. Replacing $S$ by $iS$ gives a phase and changes the interpretation.

**Factorization.** For Cartesian histories with product weights and tensor-product classes, distributivity gives $Z=Z_1\otimes Z_2$. With $w=p^S$ the product rule for each pair is equivalent to additivity of the [Cost−Info score in §03.3.0a](#0330a-work-and-information-along-a-history). Shared preparation or a global constraint can couple disconnected paths. A minimum description length argument must specify the code and account for any shared part.
<a name="0330a-action-is-assembly-cost-not-an-imported-functional"></a>
### 03.3.0a Work and information along a history

The proposed physical score counts traversals and visits, including repetitions.

```math
S(\gamma):=\sum_{i=1}^{N} C_i-\sum_{i=0}^{N} I_i,\qquad C_i=\operatorname{Cost}(e_i),\quad I_i=\operatorname{Info}(v_i).
```

Use one clock for generation, retention, settings, failed attempts and comparison. A binary choice need not leave a readable bit. M1 allows comparison without a compulsory external catalogue. If $r$ flags the initial record, $3\mathbf1_{u\ne v}+r(v)-r(u)$ preserves every closed bill. Leaving costs 2 and returning at least 4 [even with two lines](../90_ARCHIVE/d0_strategy_2026_12_21/D0PaidReturn.lean#L95-L122). [Prepaid stock](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1711-L1734) allows bills $(3,1)$ for net purchases $(2,0)$ or $(3,-1)$.

**Count each join once.** If the two segments include the same visit to $v$, then $S(\gamma_2\circ\gamma_1)=S(\gamma_1)+S(\gamma_2)+\operatorname{Info}(v)$. The product rule in [§03.3.0](#0330-weights-and-the-statistical-sum-over-histories) therefore needs a boundary convention. With $k_i=2C_i-I_{i-1}-I_i$ we get $2S=\sum_i k_i-I_0-I_N$. For $\Delta a=a_{00}+a_{11}-a_{01}-a_{10}$ this gives $2\Delta S=\sum_i\Delta k_i-\Delta I_0-\Delta I_N$. In the [two-step return](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1841-L1861), the bills each contribute $-1$, the join information $-2$ and the endpoints zero to the mixed difference. Hence $\Delta S=0$, or [equal increments](../90_ARCHIVE/d0_strategy_2026_12_21/D0PaidReturn.lean#L429-L441) $S_{10}-S_{00}=S_{11}-S_{01}$. A common command charge remains invisible to this test.

With equal prior weights a most probable individual history minimizes $S$. A macrostate can win by multiplicity. With signed amplitudes, making a cost readable can destroy interference. In a [76-step test](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1666-L1709) keep all path amplitudes fixed and retain just the parity of $S$. On the specified prepared subspace the active fraction falls from about $0.8701$ to below $0.50037$. This rules out reusing the original response after that change. Actual selection and stationarity in all fields each need a separate argument. One can group histories by topology and external legs. A loop then denotes a closed path. A physical diagram expansion would require vertex weights, symmetry factors and control of repeated loops.

**Do small moves fix the optimum?** Start at `00000` and reach `11110` in two steps with zero visit credits. Each step flips one, two or five bits. For $d$ flipped bits the prices $4d$ and $\min(4d,6+d)$ agree on all one- and two-bit moves. The only possibilities are two disjoint pairs among the first four bits (six ordered choices) or all five bits and the last bit (two orders). The pairs cost 16 under either rule. The [full flip and correction](../02_REGISTRY/research/sources/d0_joint_price_calibration/Application.lean#L241-L246) cost 24 and 15 respectively. Every [minimizer](../02_REGISTRY/research/sources/d0_joint_price_calibration/Application.lean#L194-L206) avoids the full flip under the first rule and uses it under the second. The final record alone cannot tell which class occurred. Applying this test to a physical history requires its joint price and a reason for minimizing the score.

### 03.3.0b From a score to a smooth variational problem

Suppose a family of finite problems has a smooth limit on a specified time interval. To pass stationarity to the limit one needs control of variations as well as values.

The information-economy proposal splits the score rate in two.

- $V(x)$ charges for position. A proposed dependence on local cycle density needs a rule that computes a differentiable rate in the coordinates used for the variation.
- $T(v,m)$ credits predictable motion. Exact coasting alone cannot fix the dependence on speed. Assume $T=m|v|^2/2$ for constant $m>0$.

Under these assumptions the rate is

```math
L_{code}=\operatorname{Cost}_{pos}-\operatorname{Benefit}_{pred}=V-T,
```

Changing its sign preserves stationarity and exchanges minima with maxima. For fixed endpoints and a stationary smooth trajectory $x(t)$ with $v=\dot x$, write

```math
\delta\!\int (T-V)\,dt=0,
```

Integration by parts gives $`\int(-m\ddot x-\nabla V)\cdot\delta x\,dt=0`$ for arbitrary interior variations, hence $m\ddot x=-\nabla V$. Deriving this limit from the execution still requires the rates, the admitted variations and the selection or limiting law. A weight for one history cannot supply them. In particular, exclude any counterterm fitted only to cancel a discrepancy.

### 03.3.0c Refinement and the resolution residual

A residual $r_k$ computed from the projection $\pi_{k+1\to k}$ needs a bound in the stated norm (Book 05). For a field equation control the full derivative after transport and the actual gain. Small values of $r_k$ alone do not imply small derivatives.

### 03.3.1 A finite test of order dependence

In the [four-state example](../03_FORMALIZATION/D0/Evolution/JYNoncommutativeOrderObstruction.lean#L59-L101) a shift $J$ and an oblique projection $Y$ give

```math
[J,Y]e_1=JYe_1-YJe_1=0-e_3.
```

Indeed $Je_0=e_1$, $Je_1=e_2$, $Je_2=Je_3=0$. The map $Y$ sends $e_2,e_3$ to $e_3$ and kills $e_0,e_1$. Thus $J^3=0$ and $Y^2=Y$. The archive coordinate distinguishes the orders on this input.

The binary selector `orderRecoveryCost` assigns cost zero to ordered readout and one to commuting readout. Minimizing this cost selects ordered readout. To justify the assignment, identify a required comparison that fails when order is lost.

To use the example on a scene of histories $(\Gamma,\approx)$ with canonical representatives, establish the following correspondence.

- Shell closure $Y$ merges histories that differ only in the outer zone 13 and chooses representatives under the coarser relation.
- Localization $J$ marks a defect in zone 9 and chooses representatives under the old relation.

Show that the two orders give different accessible records for the same preparation [^b03-12]. Changing the relation can leave the selected representative unchanged. A physical interpretation of [the unit charge](../03_FORMALIZATION/D0/Evolution/JYNoncommutativeOrderObstruction.lean#L165-L204) also requires excluding recovery from another internal record. Even a detected difference can leave the complete work derivative zero.

### 03.3.2 The closed feedback action component

For a unitary step $U_N$, orthogonal projector $P_N$ and $Q_N=I-P_N$, put $L=Q_NU_NP_N$ and $F_N=L^\dagger L$. Since $`\|Lx\|\le\|P_Nx\|`$, we have $0\preceq F_N\preceq P_N$. A detector $D=L$ has this response. At fixed $z$ use [§03.0](#030-active-actionvariation-layer) with $S_{\rm fb}=-\log\det(I-zF_N)$,

```math
\Pi_{fb}=z(I-zF_N)^{-1},\qquad dS_{fb}=\operatorname{Tr}(\Pi_{fb}\,dF_N).
```

On the branch with $S_{\rm fb}(0)=0$ and $|z|\rho(F_N)<1$, expand each eigenvalue logarithm to get $S_{\rm fb}=\sum_{m\ge1}z^m\operatorname{Tr}(F_N^m)/m$. The inverse still exists wherever the determinant is nonzero. To recover a history sum, derive the cyclic trace weights and multiplicities. For pressure specify the ensemble and volume variable.

[Book 06 §06.8.S](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#068s-static-to-dynamics-closure) separates a delay index from elapsed time (`D0-STATIC-TO-DYNAMICS-OWNER-001`). For a complete unitary tick, inserting $P_N+Q_N=I$ into $Q_NU_NU_N^\dagger Q_N$ gives $LL^\dagger=Q_N-(Q_NU_NQ_N)(Q_NU_NQ_N)^\dagger$. See [the real matrix identity](../02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/D0GRExecution.lean#L679-L691). The nonzero eigenvalues of $LL^\dagger$ and $L^\dagger L$ are the same squared singular values with multiplicity. At fixed split the delayed block fixes the determinant even if the complete delivery is ambiguous. The heat term still needs its own calculation.

**Constrained Hamiltonian comparison.** [`D0-NONRECIPROCAL-ACTIVE-DYNAMICS-FORMALISM-BRIDGE-001`](../03_FORMALIZATION/D0/Bridge/ConstrainedHamiltonianEmbeddingPassport.lean#L49-L109) checks dimensions $3+3-3=3$, a mirror involution and $J_{\rm symp}^2=-I$. The auxiliary triple differs from the 30-dimensional archive. An embedding of the actual flow would also have to preserve the constraint.

## 03.4 From a scene to a finite test

Start with the scene and specify the test functional $S_{\rm test}$. Use [Book 02 §02.7](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#027-action-gate-and-scene-calculus) to distinguish the scene constraint from the feedback determinant. The arrows give an order of construction.

```math
K(9,11,13)
\to
S_{\rm test},\,S_{\rm fb}
\to
\mathcal G_{spec}
\to
\Lambda_{act}
\to
\text{quadratic readout}.
```

The spectral operator $\mathcal G_{\rm spec}$ needs a domain and a rule relating its levels to the readout. Which record persists, decays or reaches a terminal channel depends on the dynamics. A selector also requires a comparison rule and a proof that the chosen configuration meets it.

Graph degrees, projectors, spectra, Hessians and finite differences are available. A target table belongs to the comparison after the choice.

## 03.5 Internal action gauge

Let $V_i$ be the zone of size $i$ and $|\Omega_8|=8$ the alphabet size. Take the [depth proposal](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) at $\delta_0=(\sqrt5-2)/2$,

```math
D_L=|\Omega_8|\varphi^{|V_9||V_{11}|}\left(1+\frac{\delta_0}{|V_{13}|}\right)=8\varphi^{99}(1+\delta_0/13).
```

The normalized internal cell density is

```math
\rho_{cell}^{D0}=D_L^{-2}.
```

**Constraint penalty.** The internal gauge consistency block is

```math
S_{gauge}^{D0}(\lambda,\rho)=
(\lambda-1)^2+(\rho-D_L^{-2})^2+
(\lambda^2\rho-D_L^{-2})^2.
```

The three squares vanish together precisely at

```math
\lambda_*=1,
\qquad
\rho_*=D_L^{-2}.
```

For real, dimensionless variables the first two squares already fix the unique global minimum. The third vanishes there as well. This consistency check takes the depth as input.

## 03.6 Single full-cycle action section

**Calibration penalty.** Adopt the traversal rule of [§03.18](#0318-counting-the-terminal-cycle) and the electron calibration. For the [two lists of 19 charged visits](#0320-what-the-adjacent-counts-test), take

```math
S_\Lambda(\tau,\Lambda)=
(\Lambda\tau/h-1)^2+
\left(38\tau/(h/(m_ec^2))-1\right)^2.
```

Write $A=\Lambda\tau/h-1$, $B=38m_ec^2\tau/h-1$. The two stationarity equations are $\tau A=0$ and $\Lambda A+38m_ec^2 B=0$. For $\tau>0$ and $m_e>0$ they force both squares to vanish, giving the unique minimum

```math
\tau_0=\frac{h}{38m_ec^2},
\qquad
\ell_0=c\tau_0=\frac{h}{38m_ec},
\qquad
\Lambda_{act}=\frac{h}{\tau_0}=38m_ec^2.
```

The dimensional input is $m_ec^2$ with the unit conventions for $h,c$. Keep this calibration fixed in every sector. The count refers to charged visits, including the initial one. [§03.20](#0320-what-the-adjacent-counts-test) checks which endpoints coincide.

For a nonnegative dimensionless squared energy level $\lambda_a$, write $M_a$ in energy units ($m_ac^2$).

```math
M_a^2=(\Lambda_{act}^{SI})^2\lambda_a.
```

With $h,c$ and [all dimensionless factors](#0316-how-a-change-of-scale-propagates) fixed, including the depth and the response fractions, the exponents of the energy scale are

```text
mass, Q_beta, rate        : Lambda_act^(+1)
time, length, ellP        : Lambda_act^(-1)
G_N, cross-section area   : Lambda_act^(-2)
Born/entropy probabilities: Lambda_act^(0)
```

## 03.6a Gap labels do not create action sections

In [Book 02 §02.K](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02k-k-theory--gap-labeling-proof-spine) the normalized trace on a spectral projection labels a gap of a specified operator on the hull. This number has no energy unit. Multiplying the operator by any positive scale moves the gap edges by that factor and preserves the projection below the corresponding gap.

To compare sectors use

```text
single action section
-> frozen operator
-> spectral gap
-> K0 gap label
-> sector readout/passport
```

Dimensional analysis excludes the inference

```text
gap label -> new action scale.
```

## 03.7 Boundary curvature and interaction-information cell

Take $\Delta_\lambda$ as a fixed dimensionless parameter ($\sqrt{10}/20$ in [§03.19.2](#03192-solving-the-coupled-boundary-problem)). A vertex in $V_9$ has $11+13$ neighbours. Use this degree and the following dimensionless variables for the coupled boundary model,

```math
r=\frac{c_\partial^2}{\delta_0^6},
\qquad
r_0=\frac{13}{8}\frac{1+\delta_0^3/38}{1+\delta_0/9},
\qquad
d_9=\deg(v)=24\quad(v\in V_9).
```

**Constraint penalty.** The finite boundary residual penalty is

```math
S_\partial(r,I)=
\left(r-r_0\left(1+\frac{I}{d_9}\right)\right)^2+
\left(I-\Delta_\lambda^2\delta_0^3\right)^2.
```

Vary $r$ and $I$ independently. The $r$ derivative kills the first residual. The $I$ derivative then kills the second. This gives the unique minimum in $(r,I)$,

```math
I_*=\Delta_\lambda^2\delta_0^3,
\qquad
r_*=r_0\left(1+\frac{\Delta_\lambda^2\delta_0^3}{d_9}\right),
\qquad
c_\partial^2=\delta_0^6r_*.
```

The interaction-information cell used later is

```math
I_B=\frac{\Delta_\lambda^2\delta_0^3}{24}.
```

The first square imposes the coupling. Recovering $c_\partial$ from its square still leaves a sign choice. [Book 08 §08.9](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#089-a-proposed-scalar-amplitude) uses $I_B$ in an amplitude. The [neutron rate in Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) uses the separately specified $q_{\rm mass}$.

## 03.8 Finite equations of motion

For differentiable variables on a finite complex, let $\mathcal X_N$ be the smooth configuration space with its constraints and prescribed boundary data. Impose stationarity on its independent admissible directions. Passing from the [history weights of §03.3](#0330-weights-and-the-statistical-sum-over-histories) to a functional such as [§03.25](#0325-cvft-master-bootstrap-action) requires identifying both the heat and feedback terms.

```math
D\mathcal S_{\rm stack}(x)[v]=0\qquad (v\in T_x\mathcal X_N).
```

With free coordinates this gives one equation per coordinate. A discrete choice needs a finite comparison. Eliminate an internal variable only with its own equation or a justified constraint. For example, at the origin $S(x,y)=x^2+y$ is stationary on $y=0$ but has derivative one in the omitted direction.

**Readout after variation.** Let $Q\ne0$ denote a response operator here, distinct from the archive projector. For positive effects $\Pi_a$ summing to the identity on its input space, the trace rule gives

```math
\text{finite operator}\ Q
\quad\mapsto\quad
Q^\dagger Q
\quad\mapsto\quad
P(a)=\frac{\operatorname{Tr}(\Pi_a Q^\dagger Q)}{\operatorname{Tr}(Q^\dagger Q)}.
```

[Book 02 §02.6](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#026-condensed-admissibility-and-finite-response) proves positivity and normalization by cyclicity. This reads out the normalized effect $Q^\dagger Q/\operatorname{Tr}(Q^\dagger Q)$ on the input. For the outgoing state from one prepared column use [§03.10](#0310-vertex-registry-and-finite-scattering-discipline).

## 03.9 Runtime, forgetting and witness transport

A retained record is sufficient only if it still answers every required future test. Compare two histories with the same retained state. Check that they admit the same required continuations and give the same answers along them, using the same resources.

In the model the stages are

```math
\text{tick}\rightarrow\text{witness transport}\rightarrow\text{active/archive split}\rightarrow\text{quadratic readout}.
```

A differing answer witnesses lost information. Even two orthogonal pure states have equal entropy, so entropy alone cannot certify sufficiency. See [the dephasing example](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0210-runtime-entropy-and-finite-s-matrix) and [the coupling problem](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0624-forgetting-as-entropy-selected-coupling).

## 03.10 Vertex registry and finite scattering discipline

For fixed input and output channels consider a finite scattering operator with the quadratic rule

```math
\mathcal S_{finite}: \mathcal H_{in}\to\mathcal H_{out},
\qquad
P(i\to f)=|\langle f|\mathcal S_{finite}|i\rangle|^2
```

for normalized inputs, an isometry and a complete orthonormal output basis. With loss, include the omitted outcomes or use [the conditional distribution](#0317-scattering-and-decay-comparisons) on a detected subset of positive weight. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0417-photon-scattering-and-finite-resolution-comparisons) adds the kinematic comparison.
<a name="why-the-registry-is-finite-and-why-amplitudes-not-probabilities-populate-it"></a>
### Assumptions for a finite transition registry

Distinguish the finite test alphabet, the set of histories, the rule for composing transitions and the final response. Each needs a separate argument.

**(a) Finiteness.** Give each test a distinct code over a finite alphabet $C$, of length at most $L=\lfloor\kappa_k\rfloor$ with $\kappa_k=\varphi^k$. Give test $T$ a finite answer set $A_T$, including any recorded failure. If a state is identified by one answer per test, then

```math
|\mathcal T_k|\le\sum_{j=0}^L |C|^j,\qquad |V_k|\le\prod_{T\in\mathcal T_k}|A_T|<\infty.
```

This bounds the index set for the table. Even one test with unbounded output could invalidate the conclusion. Finite indices also leave the number of possible matrices and the length of histories open.

**(b) Arity.** A refinement is nontrivial when some class gains at least two children.
- One child preserves that class without distinguishing anything new.
- Three or more children can have an internal rule, for example equal weights $1/m$. M1 alone does not exclude them.
- Two is the least nontrivial arity. With child weights $p,p^2$ as in [Book 01 §01.6](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21), normalization gives $p=\varphi^{-1}$. To compare coherent paths, sum their amplitudes before taking squared norms. Conditioning on a recorded outcome uses the resulting weights, as in (c)–(d) below.

We use the binary model and this weight convention. Factoring a general transition through these vertices requires a construction.

<a name="0310c-composition"></a>**(c) Composition.** When a later comparison needs order, keep the relevant class of each path. Several paths may share a class. For signed or complex amplitudes specify the phases too. For positive weights with additive exponents $a_i$ and the join convention of [§03.3.0a](#0330a-work-and-information-along-a-history), use

```math
D_k(u\to v):=\sum_{\gamma\in\mathrm{Path}_k(u\to v)} W(\gamma)\,[\mathrm{Hol}(\gamma)],\qquad W(\gamma)=\prod_i\varphi^{-a_i}.
```

Bound the number of executed steps separately. A short program can generate a long walk. If a letter has squared weight $p^{k_i}$, its amplitude modulus is $p^{k_i/2}$. Verify the sign, product and endpoint conventions before identifying these coefficients with $S_{\rm finite}$.

**(d) Conditioning.** For a classical distribution and an observed event $A_i$ of positive probability, retaining relative weights inside the event gives

```math
\sigma_{new}(v)=\frac{\sigma_{old}(v)\,\mathbf 1[v\in A_i]}{\sum_{u\in A_i}\sigma_{old}(u)}.
```

The denominator is the unique normalizer under that ratio requirement. A physical instrument can also disturb the retained state. The conditional distribution alone gives no law for that disturbance.

**(e) Readout.** On a rational two-component channel assume $ax^2+bxy+cy^2$. Invariance under $(x,y)\mapsto(-y,x)$ forces $a=c$ and $b=0$ by the probes $(1,0),(1,1)$. Unit calibration fixes $a=1$. This is the [quadratic theorem](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean). Section 03.1.3 explains why a scalar phase loses the $Q_8$ order sign.

**(f) Geometry.** With a specified finite family of graphs and decorations, consider

```math
\mathcal Z_k:=\sum_{(G,J)}\varphi^{-A(G,J)},
```

where $A(G,J)$ scores assembly. A fixed graph can also have a short internal construction. Deriving a sum over graphs needs an ensemble. Its identification with $\operatorname{Tr}(e^{-\beta\Delta})/\det(I-zF)$ requires proof.
These hypotheses define one model for the comparisons in Book 04. A uniqueness
claim must exclude other implementations with the same future tests.
## 03.11 Electroweak and photon channels as action layers

The electroweak example combines three ingredients.

```math
\text{common scale},\quad \text{radial depth},\quad \text{weak transition rule}.
```

Use the same scale for both $W$ and $Z$. Treat their measured masses as comparisons. [Book 04 §04.7](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) separates the depth rule from the input ratio $T_W/T_Z$.

The photon model uses phase transport without a rest-return term. Check propagation in the same time and length units. Setting $\ell_0=c\tau_0$ alone gives no dispersion law.

## 03.12 Proton, neutron and beta/archive blocks as action mechanisms

[Book 04 §04.13](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) tests two proposals for transitions.

First specify how support produces the core level. Then apply the proposed loss in the terminal readout,

```math
\text{terminal destructive readout}:
\quad
\lambda_{B2}=3960\ \longrightarrow\ \lambda_{N\text{-core}}\ \longrightarrow\ \lambda_p^{D0}=\lambda_{N\text{-core}}-306.
```

The second uses the neutron shift and the positive beta window as inputs for a weak transition,

```math
\text{beta/archive unlock}:
\quad
\text{finite active support}\rightarrow\text{weak unlock}\rightarrow\text{archive leakage/rate}.
```

The [lifetime calculation](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py#L10-L43) specifies the exponents and uses $\tau_0$ to convert the rate. Both models need a physical transition map and a calibrated final detector.

## 03.13 Gravity and cosmology cross-reference

[Book 07 §07.53](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) tests the source on independent fields. A length scale and a scalar action value leave even the direction of the source undetermined.

[Book 08 §08.12](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0812-from-two-eigenvalues-to-a-bao-hypothesis) uses a different sequence for the proposed dark-energy term $S_{\rm DE}$.

```math
\text{coefficient}\to\text{spectrum}\to\text{finite window}\to\text{observable}.
```

The [BAO test](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations) compares distances after fitting a scale. It needs a map from the finite window to an expansion history.

## 03.14 Tests before using a prediction

1. Hold the calibration and dimensionless coefficients fixed before comparing with data.
2. Transport a support eigenvalue through the transition and final readout before assigning a mass.
3. For a continuum comparison, show which finite equations survive the quotient and how the error behaves.
4. For every transferred result, check its source assumptions on the proposed execution.

## 03.15 Claims covered or handed off

Check [claims](../02_REGISTRY/claims.csv) for current status. The [metrology row](../02_REGISTRY/claims.csv#L216) has a registered calibration check. The old precision tag `D0-RESOLUTION-EXACT`
and the other eight [historical labels](../02_REGISTRY/aliases.csv) have no independent release status.

| Label | Question to check |
|---|---|
| `D0-SCENE-002` | Historical `J_scene` check of supplied capacities (Book 01 [§01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph)) |
| `D0-MATH-001` | Can the finite test distinguish a change below the proposed $I_{12}$ cutoff? |
| `D0-ACTION-001` | Are the scene, gate and boundary cell consistent in one functional? |
| `D0-METRO-002` | Do the [nine scale powers](#0316-how-a-change-of-scale-propagates) agree with the [38-visit calibration](#03191-from-the-electron-slot-to-si-units)? |
| `D0-BOUND-001` | Does the [coupled boundary residual](#03192-solving-the-coupled-boundary-problem) solve both equations? |
| `D0-QM-001` | Is the [readout](#038-finite-equations-of-motion) positive and normalized on its domain? |
| `D0-VERTEX-001` | Which [input and output states](#0310-vertex-registry-and-finite-scattering-discipline) does the transition operator link? |
| `D0-GAUGE-001` | Does the [edge normalization](#0312-spectral-action-reading-of-mass-and-α-the-zeta-residue-route-the-1542) (historical “whitening”) enter the [photon benchmark](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0417-photon-scattering-and-finite-resolution-comparisons) with its stated threshold and omitted interference terms? |
| `D0-EW-001` | What fixes the [ratio](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) used to read the weak angle? |

## 03.16 How a change of scale propagates

Let the electron energy set the common scale of [§03.6](#036-single-full-cycle-action-section).

For the count $\gamma=10$ of [§03.18](#0318-counting-the-terminal-cycle) the dimensionless electron slot and the SI dictionary give

```math
C_e=\frac1{2(2\gamma-1)}=\frac1{38},
\qquad
\Lambda_{act}=38m_ec^2,
```

```math
\tau_0=\frac{h}{\Lambda_{act}},
\qquad
\ell_0=c\tau_0.
```

The construction depends on a choice at each step.

```text
verification algebra
  -> scene model and ranks
  -> gate and scene functional
  -> dimensionless spectral and boundary data
  -> cycle convention and electron calibration
  -> predictions in declared units
```

Rescale $\Lambda_{\rm act}$ by $s>0$ with $h,c$ and all dimensionless inputs fixed. In particular $\mu_a=\sqrt{\lambda_a}$, $\Gamma\tau_0$ and $D_L$ stay fixed. The last column gives the power of $s$.

| object | formula | scale power |
|---|---|---:|
| rest energy | $M_a=\Lambda_{\rm act}\mu_a$ | +1 |
| beta Q-value | $Q_\beta=\Lambda_{\rm act}\epsilon_\beta$ | +1 |
| decay rate | $\Gamma=(\Gamma\tau_0)/\tau_0$ | +1 |
| tick/time | $\tau_0=h/\Lambda_{\rm act}$ | -1 |
| line length | $\ell_0=c\tau_0$ | -1 |
| Planck length from depth | $\ell_P=\ell_0/D_L$ | -1 |
| Newton bridge | $G=\ell_P^2c^3/\hbar$ | -2 |
| cross-section area | $\sigma=\ell_0^2 f$ for dimensionless $f$ | -2 |
| trace probabilities and entropy weights | finite ratios | 0 |

The column has rank one. Doubling the energy halves the tick and divides the proposed $G$ by four. The Newton row, of dimension $[M]^{-1}[L]^3[T]^{-2}$, uses $\hbar=h/(2\pi)$ and the [depth proposal](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison). The reference measurement of $G$ plays no part in the rescaling test.

Here are three dimensionless combinations that must stay fixed.

```math
\frac{Q_\beta}{\Lambda_{\rm act}},
\qquad
\frac{\Gamma h}{\Lambda_{\rm act}},
\qquad
\frac{G\hbar\Lambda_{\rm act}^2}{c^5h^2}.
```

The last combination equals $D_L^{-2}$ by substituting the two length formulas.

```math
\frac{G\hbar}{c^3}
=\ell_P^2
=\frac{c^2h^2}{D_L^2\Lambda_{\rm act}^2}.
```

The **External Unit Convention Map** ([`SICalibrationClosure.lean`](../03_FORMALIZATION/D0/Bridge/SICalibrationClosure.lean#L6-L36))
records the external unit inputs. `derive_physical_observables` accepts
`DimensionlessCoreTraces` and `ExternalSICalibration`,
copies $H_0,G_N,\Lambda$ verbatim from the latter into
`SIMacroscopicPhysics`, and forms $c_0a_0+c_2a_2$.
These three values are external inputs. [Book 08 §08.39](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0839-si-calibration) keeps the two action contributions separate and the trace pair unchanged.

### 03.16.B Degrees of freedom left by units

Suppose the only adjustable dimensionful quantity is the energy $E$.
For mechanical dimensions $[M]^a[L]^b[T]^d$,
write the unit as $E^u c^v h^w$.
Matching exponents gives

```math
a=u+w,\qquad b=2u+v+2w,\qquad d=-2u-v-w.
```

Consequently

```math
u=a-b-d,\qquad v=b-2a,\qquad w=b+d.
```

For $G$ the exponents $(a,b,d)=(-1,3,-2)$ give $u=-2$. This agrees with $G\propto c^5h/E^2$ at fixed depth.

**A second energy.** A family with two independent energies $E,F$ can have
the same dimensions. Every output can then depend on the ratio $F/E$.
For example,
```math
M_1=E,\qquad M_2=F=E(F/E).
```

The two rows have identical dimensions. Varying $E$ and $F$ independently
gives two directions of change. Varying both together shows only one. The [calibration check](../04_CERTIFICATES/vp_calibration_dag_and_lambda_section_rigidity_20260522.py#L81-L100) illustrates this with a second scale affecting only the beta row.

To establish a one-scale prediction, justify every dimensionless ratio
entering the output, including $F/E$ if present. A fixed ratio can
come from a finite calculation or from an external calibration. Record
which one was used. Dimensional analysis cannot decide between them.

## 03.17 Scattering and decay comparisons

For an input column $a$ let $C$ be the accepted final channels with $\sum_{c\in C}|S_{ca}|^2>0$. Restrict $b$ to $C$.

The conditional probability is

```math
P(b\mid a,C)=\frac{|S_{ba}|^2}{\sum_{c\in C}|S_{ca}|^2}.
```

Rescaling the column by any nonzero factor leaves this ratio unchanged. Even $`C=\{b\}`$ gives probability one whenever $S_{ba}\ne0$, irrespective of how seldom the channel fires. An event count also needs the absolute flux, exposure and efficiency.

```text
prepared input -> transition operator -> quadratic weights -> cuts and detector comparison
```

Specify the cuts and channel names before the comparison. A measured collider normalization used as an input must remain visible.

## 03.18 Counting the terminal cycle

The coefficient 38 follows from the graph counts together with a particular traversal rule.

For the complete tripartite scene use [the adjacency rank](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#carrier-invariants-and-honest-spectrum),

```math
|V|=9+11+13=33,
\qquad \operatorname{rank}A=3,
\qquad \operatorname{nullity}A=|V|-\operatorname{rank}A=30.
```

Use the nullity per active mode as the length of one traversal.

```math
\gamma=\frac{\operatorname{nullity}A}{\operatorname{rank}A}=10.
```

Count the forward and return lists with the turning point shared. This counts visits. A list of 19 visits contains 18 transitions between consecutive entries.

```math
N_{unlock}=2\gamma-1=19.
```

Use two separately counted orientations.

```math
N_{act}=2N_{unlock}=2(2\gamma-1)=38.
```

Finally, assign one slot the electron rest energy.

```math
\Lambda_{act}=N_{act}m_ec^2=38m_ec^2.
```

The rank and nullity determine the quotient 10. They leave the traversal, the treatment of the turning point and the calibration open. Even with these choices, using 19 as the exponent of a [beta rate](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) needs a separate law.

## 03.19 Checking the calibration and the boundary equations

Each check has a numeric part and a separate question about the model that supplied it.

### 03.19.1 From the electron slot to SI units

Reproduce `D0-METRO-002` with the frozen input $`m_ec^2=0.5109989506917533\,{\rm MeV}`$. The extra digits serve the arithmetic replay. The [mass used in Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) converts to $`0.5109989506917531\,{\rm MeV}`$ to the displayed precision.

The conversion uses

```math
C_e=\frac{1}{2(2\gamma-1)}=\frac{1}{38},
\qquad
\Lambda_{act}=38m_ec^2.
```

Use one line length per tick as the internal velocity convention.

```math
\ell_0^{D0}=1,
\qquad
\tau_0^{D0}=1,
\qquad
c_{D0}=\ell_0^{D0}/\tau_0^{D0}=1.
```

With the [SI defining constants](https://www.bipm.org/en/measurement-units/si-defining-constants), $`1\,{\rm MeV}=1.602176634\times10^{-13}\,{\rm J}`$ and $`h=6.62607015\times10^{-34}\,{\rm J\,s}`$.

```math
\tau_0={h\over 38m_ec^2},
\qquad
\ell_0=c\tau_0={h\over 38m_ec},
\qquad
\Lambda_{act}={h\over\tau_0}=38m_ec^2.
```

Run `python3 -B 04_CERTIFICATES/vp_calibration_dag_and_lambda_section_rigidity_20260522.py` from the repository root. The [calculation](../04_CERTIFICATES/vp_calibration_dag_and_lambda_section_rigidity_20260522.py#L63-L100) gives the following values rounded to 15 significant digits.

```text
τ0 ≈ 2.12981573245961e-22 s,
ℓ0 ≈ 6.38502693521136e-14 m,
ℓ0/τ0 = 299792458 m/s,
Λ_act ≈ 19.4179601262866 MeV.
```

Holding the electron energy fixed tests the absolute conversion. Varying it tests the powers in [§03.16](#0316-how-a-change-of-scale-propagates). Neither test estimates the uncertainty of a physical prediction.

In particular, $\ell_0/\tau_0=c$ follows from how the length was defined.

### 03.19.2 Solving the coupled boundary problem

Write $a=r_0/d_9$ and $b=\Delta_\lambda^2\delta_0^3$. The residuals of [§03.7](#037-boundary-curvature-and-interaction-information-cell) are

```math
u=r-r_0-aI,
\qquad v=I-b.
```

Half of the gradient and half of the Hessian of $S_\partial=u^2+v^2$ are

```math
\frac12\nabla S_\partial=\binom{u}{-au+v},
\qquad
\frac12\nabla^2 S_\partial=
\begin{pmatrix}1&-a
\\-a&1+a^2\end{pmatrix}.
```

The leading minor and determinant are both one. The coupled problem is strictly convex and its unique critical point satisfies

```math
u=v=0,
\qquad I_*=b,\qquad
r_*=r_0+ab.
```

With $\Delta_\lambda=\sqrt{10}/20$ and $\delta_0=(\sqrt5-2)/2$,

```math
I_B=I_*/24=\delta_0^3/960,
\qquad
q_{\rm mass}=(1+\delta_0^3)^{-1}.
```

The $I$ equation gives $I_B$ after division by the degree. The [neutron calculation](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py#L20-L35) uses $q_{\rm mass}$ as a separate input. It would have to be derived independently to predict the rate.

If another action term depends on $r$ or $I$, add its gradient before eliminating either variable.

## 03.20 What the adjacent counts test

Label a single orientation by visits to the depth indices

```text
1 2 ... 9 10 9 ... 2 1
```

There are ten outbound visits and nine returns.
Suppose the second orientation has the same rule and
there is no identification between the two lists.
Every allowed total then satisfies

```math
N=2(\gamma+\gamma-1)=4\gamma-2.
```

| Total | Test with $\gamma=10$ |
|---:|---|
| 37 or 39 | Odd totals violate equal orientation counts. |
| 38 | Two lists of 19 meet both requirements. |
| 40 | Two lists of 20 count the turning point twice in each orientation. |

Changing the traversal convention changes the answer.
For example, identifying the final return with the initial visit in each list leaves 36 charged
visits. A physical count therefore needs to specify
whether it charges both ends of a completed cycle.

## 03.21 Finite spectral-action ladder

Let $L$ be a real symmetric matrix of size $n>0$ with entries bounded by $B$ in modulus. Choose $\rho_i\ge\rho_*>0$ and $W_{ii}=\rho_i^{-1/2}$ with $W$ diagonal.

For $A=WLW$ the entry $A_{ij}=L_{ij}/\sqrt{\rho_i\rho_j}$ gives the first trace. Pair $A_{ij}$ with $A_{ji}$ in the second. For $k\ge3$ bound every product in the trace by $(B/\rho_*)^k$. There are $n^k$ index tuples, so even the looser bound stated below follows.

```math
\operatorname{Tr} A=\sum_i L_{ii}/\rho_i,\qquad
\operatorname{Tr} A^2=\sum_i L_{ii}^2/\rho_i^2+2S_{\rm off},
\qquad
|\operatorname{Tr}A^k|\le n^{k+1}(B/\rho_*)^k.
```

The [factor of two](../03_FORMALIZATION/D0/Geometry/HeatTraceA2Decomposition.lean#L21-L47) counts both orientations of each undirected edge. For the two-point swap and unit weights the diagonal term is zero, $S_{\rm off}=1$ and the trace of the square is two.

```math
S_{\rm off}=\frac12
\sum_{i\ne j}\frac{L_{ij}^2}{\rho_i\rho_j}.
```

The [finite moments](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L22-L48) serve as proxies for volume and curvature. The [bound](../03_FORMALIZATION/D0/Geometry/HigherCurvatureSuppression.lean#L63-L77) can grow with $n$. A continuum limit and suppression of higher powers require additional estimates. The formal statements are

```text
D0.Geometry.HeatTraceA2Decomposition.heat_trace_sq_exact_decomposition
D0.Geometry.HeatTraceA2Decomposition.double_count_factor_guard
D0.Geometry.HigherCurvatureSuppression.higher_curvature_suppression_by_floor
D0.Geometry.SpectralActionLadder.a0_is_volume_proxy
D0.Geometry.SpectralActionLadder.a2_is_eh_proxy
D0.Geometry.SpectralActionLadder.higher_powers_floor_bounded
```

**Logarithmic trace.** The [polynomial in Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L1099-L1112) has coefficients $(0,1/3,12288/5)$ (`D0-DELTA-ALPHA-MOMENT-001`, `D0-ALPHA-MU2-FULL-LEDGER-001`). The last equals $2048\cdot6/5$ when all eleven bits switch independently and each subset is counted once at weight $6/5$. Realizing these coefficients as trace moments is a separate problem.
A summable sequence has bounded partial sums. With 2048 values per level through level $K$, division by $\log(1+2048(K+1))$ therefore gives [limit zero](../03_FORMALIZATION/D0/Spectral/AlphaProfiniteTowerNoGo.lean#L40-L88) (`D0-ALPHA-PROFINITE-TOWER-NOGO-001`). The [conditional residue theorem](../03_FORMALIZATION/D0/Bridge/DixmierTraceBridge.lean#L13-L26) takes both a candidate and recovery of the multiplicity as inputs (`D0-DIXMIER-RESIDUE-OWNER-001`, `ASSUMP-DIXMIER-TRACE`). The application `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001` remains open. See the [alpha frontier](../02_REGISTRY/frontier/alpha_dixmier_frontier.csv).

**Growth assumption.** Weight each entry at level $N$ by $\varphi^{-3N}$. If the multiplicity is at most $C\varphi^{aN}$, the level sum is bounded by $C(\varphi^{a-3})^N$. For natural $a\le2$ the [majorant is summable](../03_FORMALIZATION/D0/Spectral/AlphaPresentCoreMaximalityNoGo.lean#L30-L65). At $a=3$ its ratio equals one (`D0-ALPHA-PRESENT-CORE-MAXIMALITY-NOGO-001`). An upper bound alone at that exponent leaves convergence undecided.

[The critical example](../03_FORMALIZATION/D0/Spectral/PerronPhi3Carrier.lean#L36-L64), `D0-PERRON-PHI3-STRUCTURAL-CRITICALITY-001`, multiplies a real weight $\varphi^{3N}$ by $c\varphi^{-3N}$ with $c>0$. For $N>0$ the weight is irrational. Application to singular values needs an actual operator and integer multiplicities with controlled growth.
- Each level contributes $c$, hence the partial sums diverge.
- For $M_K=\sum_{N=0}^K\varphi^{3N}$ we have $\log(1+M_K)/(K+1)\to3\log\varphi$.
- The [logarithmic average](../03_FORMALIZATION/D0/Spectral/PerronPhi3Carrier.lean#L161-L192) $c(K+1)/\log(1+M_K)$ tends to $y$ exactly when $c=3y\log\varphi$ (`logCesaroPhi3_tendsto_iff`). This follows by uniqueness of the limit $c/(3\log\varphi)$.

At $c=1$ the coefficient is less than one since $\log\varphi\ge 1-1/\varphi>1/3$ (`D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001`). Setting $c=3\mu_2\log\varphi$ [calibrates the answer](../03_FORMALIZATION/D0/Spectral/PerronPhi3Carrier.lean#L195-L208) (`perron_phi3_calibration_is_normalized`). This is why the proposed derivation `D0-PERRON-PHI3-CARRIER-OWNER-001` was withdrawn. `D0-PERRON-PHI3-NORMALIZATION-ORIGIN-001` asks for an independent derivation of $c$.

**Withdrawn proposal (`D0-SOLID-PHI-CYCLOTOMIC-TRACE-001`, DEPRECATED).**
The [finite observations](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean) and [column-finite operators](../03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean) in [Book 01 §01.26](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#checking-a-detector-along-a-tower) have separate analytic hypotheses. The [Milnor shift](../03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean#L52-L68) is onto for surjective bonding maps. To recover a [real sequence](../03_FORMALIZATION/D0/Condensed/LightSolidLiquidBridge.lean) from finite truncations one also needs compatibility and a [uniform bound on sums of absolute powers](../03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean#L197-L225). The earlier [arithmetic check](../03_FORMALIZATION/D0/Condensed/SolidPhi.lean)
(`D0-ZPHI-ARITHMETIC-OWNER-001`) checks operations on integer pairs and the positive constant.
The legacy name [`solid_phi_cyclotomic_trace_owner`](../03_FORMALIZATION/D0/Condensed/SolidPhi.lean#L83-L117) refers to that calculation. The rational number $\mu_2$ is defined there.

A realization by the cyclotomic trace would require an actual map and
evaluation on the tower. This remains `D0-CYCLOTOMIC-MU2-REALIZATION-001`.

### AF martingale Dirac tower and scene comparison

In the approximately finite-dimensional (AF) model take the nested orthogonal projections $P_N$ onto successive levels, with $P_{-1}=0$. Then $\Delta_N=P_N-P_{N-1}$ projects onto the new directions. Define $D_{\rm AF}=\sum_N\lambda_N\Delta_N$ first on finite level vectors. [Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#af-tower-scene-anchor-and-refinement-boundaries) specifies the required comparisons. Consider the [Fibonacci tower](../02_REGISTRY/research/sources/d0_passport_inputs/README.md) in its tracial GNS representation. Left multiplication by a nonscalar projection in $A_0$ is self-adjoint and preserves each $A_N$. It therefore commutes with every $P_N$ and with $D_{\rm AF}$ on each finite level. Assigning a different eigenvalue to the unit changes this test.

Both $\varphi^N$ and $2^N$ increase strictly. [The filtration](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02154-afgns-tower-and-its-formal-boundary) leaves the scale underdetermined (`D0-VNEXT-MARTINGALE-DIRAC-OWNER-001`). To transfer the active/archive split one needs a compatible map $\Xi_N$ (`D0-VNEXT-FESHBACH-TOWER-COMPATIBILITY-OWNER-001`).

The specified Perron scale has step ratio $\varphi$ (`D0-PERRON-SCALE-FLOW-OWNER-001`). If nonzero Dirac scales inherit that ratio, induction gives $\lambda_N=\lambda_0\varphi^N$ and excludes $2^N$. See [the precise condition](../03_FORMALIZATION/D0/VNext/CanonicalMartingaleDiracScale.lean#L21-L55) and [the check](../04_CERTIFICATES/vp_vnext_canonical_dirac_scale_owner.py#L13-L37). `D0-VNEXT-MARTINGALE-DIRAC-CANONICAL-SCALE-OWNER-001` is a historical alias. The inheritance assumption needs independent justification.

[The proposed anchor](../03_FORMALIZATION/D0/VNext/AFD0SpectralInvariantComparison.lean#L23-L57) takes levels of dimensions $2,5,13,34$ and removes the trace line at the first. The remaining increments $1,3,8,21$ total 33. A scalar on each block gives at most four eigenvalues, while the scene Laplacian has five with multiplicities $1,12,10,8,2$ at $0,20,22,24,33$. Rescaling cannot remove this mismatch (`D0-VNEXT-JOINT-DIRAC-ANCHOR-NOGO-001`).

## 03.21a Gap labels do not create new action sections

A [gap label](#036a-gap-labels-do-not-create-action-sections) belongs to an already specified operator. Changing its overall scale to match the scene would still leave the multiplicity obstruction.

## 03.22 Action-to-selector closure rule

A physical claim requires the intermediate operation appropriate to its output.

```text
finite action support
→ response / score functional
→ strict selector certificate or normalized response theorem
→ observable transfer only after the internal object is fixed.
```

Scores need an extremum and a domain. [A selector centred at a supplied target](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04131-full-support-replacement-of-local-finite-variational-selector-windows) can certify a unique minimum while leaving the choice of target open. Probability ratios need a detector and normalization. Mass comparisons need an energy map.
## 03.23 K(9,11,13) Torus Shell Interpretation

The same three numbers appear in several constructions. Here
is how to compare them without assuming physical equivalence.

On the torus, use the integer matrix
```math
T=\begin{pmatrix}0&1\\1&-1\end{pmatrix},\qquad
\operatorname{spec}(T)=\{\varphi^{-1},-\varphi\}.
```

The characteristic polynomial is $x^2+x-1$. Starting at $t_0=2$ and $t_1=-1$, compute $t_{n+2}=t_n-t_{n+1}$ for $t_n=\operatorname{Tr}(T^n)$. See [the signed Lucas identity](../03_FORMALIZATION/D0/Dynamics/MasterEvolutionTheorem.lean#L94-L118).

| $n$ | $\operatorname{Tr}(T^n)$ | Proposed use of the magnitude |
|---:|---:|---|
| 2 | 3 | generation labels |
| 3 | −4 | ABCD roles |
| 5 | −11 | central zone |

The interpretation attaches three zone sizes to radii.

```text
9   inner interface    R − r
11  memory region      R
13  outer boundary     R + r
```

For the chosen outer-to-inner radius ratio, fix the length unit by $R-r=1$.
Then

```math
\frac{R+r}{R-r}=\varphi^5,\qquad
R=\frac{\varphi^5+1}{2},\qquad r=\frac{\varphi^5-1}{2}.
```

The integers are labels. [The Lean radius identities](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L11-L52) take a rational ratio $a>1$. Here $\varphi^5=5\varphi+3$ is irrational. The displayed formulas use real arithmetic and [the numerical test](../04_CERTIFICATES/vp_torus_core13_geometry_origin.py#L31-L49) evaluates them in floating point.
Reading 9 and 13 as lengths would instead give the ratio $13/9$. The ratio of major to minor radius is a different number, $R/r=(\varphi^5+1)/(\varphi^5-1)$.

### 03.23.1 Four roles and the ABCD label

A four-role model uses the
following assignments from Books 01 and 02.

| Role | Task |
|---|---|
| A | keep the scale convention |
| B | retain memory |
| C | register a defect or a change of order |
| D | implement closure |

If a single address must carry one role at a time
and the role must be recoverable from that address,
the decoder must hit four values.
Three addresses cannot suffice.
Four work by assigning one to each role.

This argument uses a surjection from addresses to roles.
It establishes the minimum within that coding rule.
It permits larger alphabets with redundancy.
For example, coding each role by a pair consisting of its name
and a check bit keeps the same decoder.

The magnitude of the third trace is also four.
To identify a trace mode with a role, give the decoder
and show how a step acts on the decoded role.

### 03.23.2 Storing a value and an access mode

A winding number records a value. If a read leaves $k$ unchanged and a
write ends at $k$, that value alone does not identify the last operation. For the
counters of [Book 01 §01.6.1c](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#L622-L639),
$RW$ and $WR$ have the same final value and length.

To store a value $k$ and an access bit $m$, one integer is enough with unrestricted coding.
```math
n=2k+m,\qquad m\in\{0,1\}.
```
Parity recovers $m$ and $(n-m)/2$ recovers $k$. The
[Lean proof](../03_FORMALIZATION/D0/Foundation/CascadeFloorOneLoop.lean#L85-L105) calls this `value_mode_injective`.

Two independent integer winding counts pose a different problem. An
additive map $\mathbb Z^2\to\mathbb Z$ sends $(x,y)$ to $ax+by$.
It kills $(b,-a)$, or every pair if both coefficients vanish. Hence
no such map is injective (`winding_pair_no_additive_embedding`).

### 03.23.3 The least genus with two independent cycles

Restrict to connected closed orientable surfaces.
The genus $g$ presentation has $2g$ generators and a single
relation given by the product of their commutators.
Abelianization makes that relation trivial. Thus by [Hatcher, Example 2A.2](https://pi.math.cornell.edu/~hatcher/AT/AT.pdf#page=177),

```math
H_1(\Sigma_g;\mathbb Z)\simeq\mathbb Z^{2g}.
```

Two independent homology classes require $g\ge1$.
The torus realizes the minimum.
A choice of which cycle writes and which reads
still needs a basis or an operational distinction.
Higher genus permits additional cycles.
Excluding those surfaces requires the least-genus condition.

### 03.23.4 Retaining order on a punctured torus

Suppose the record depends only on the based homotopy class
of a loop and a future test distinguishes $ab$ from $ba$.
On the closed torus,
```math
\pi_1(T^2)=\langle a,b\mid aba^{-1}b^{-1}=1\rangle.
```

The two classes coincide. Any function of that class alone fails the test.

Represent the torus by a square with opposite sides identified. Remove its centre and retract radially to the boundary, keeping the boundary fixed. After the identifications this gives a deformation retraction to the two generating circles joined at the basepoint.
The fundamental group is free on $a,b$.
Now the two words are different.
Assign $a,b$ to $i,j$ in $Q_8$ in written product order. Then $ab,ba$ map to $k,-k$. Reversing the convention exchanges the signs.
[§03.1.3](#0313-path-memory-and-a-wavefunction-model-the-412) gives a detector for the relative sign under a coherent comparison.

One puncture is therefore sufficient within this model.
The obstruction used only homotopy-class storage.
Other internal records can retain the order directly.

### 03.23.5 Closing the outer region and choosing a ratio

To model a surrounding boundary, assign role D to the outer zone.
This introduces an interface whose boundary condition must be specified.
An abstract surface with one puncture has no prescribed outer radius.

A possible scale rule assigns one unit to the shell
and the reciprocal scale to memory. If their sum must reproduce
the positive scale $s$, then

```math
s=1+\frac1s,\qquad
s^2-s-1=0,\qquad
s=\varphi.
```

The negative root violates positivity.
This calculation determines $s$ once the recursion is fixed.
Changing the recursion can give another internally computable number.

The proposed aspect uses five such steps. The integer 11 in [§03.23](#0323-k91113-torus-shell-interpretation) comes from the fifth trace.
Connecting five steps to the actual boundary still requires an operation
whose scale change obeys this recursion.

### 03.23.6 Orientation and the address step

The [signed Lucas formulas](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234-master-evolution-and-φ-quasicrystal-proof-spine) use
$\psi=-\varphi^{-1}$ and $L_n=\varphi^n+\psi^n$.
For the matrix $T$ above,

```math
\operatorname{Tr}(T^n)=(-1)^n L_n,\qquad
\det(T^n)=(-1)^n.
```

Define the error as the exact value minus the Lucas estimate. Its sign is opposite to the determinant.

```math
\varepsilon_n=\varphi^n-L_n
=-\psi^n
=(-1)^{n+1}\varphi^{-n}.
```

For example, $\varepsilon_5>0$ and $\varepsilon_6<0$.
For every $n$ the following two checks apply.

| Step | Determinant | Error sign |
|---|---|---|
| $+1$ | changes | changes |
| $+2$ | preserved | preserved |

All even steps preserve both signs.
Requiring the least positive preserving step selects two.
Using the sign as a central element of $Q_8$ still requires an action on records and a test of its two outcomes, as discussed in [Book 02 §02.34](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234-master-evolution-and-φ-quasicrystal-proof-spine).

With a start of five and four role addresses,
the proposed additive convention gives

```math
D_1=4+5=9,\qquad D_2=D_1+2=11,\qquad D_3=D_2+2=13.
```

The difference of the outer and inner labels is four.
The aspect ratio is a separate construction,
$\varphi^5=11+\varphi^{-5}$.
The [parity argument](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#orientation-and-the-smallest-positive-step) accounts for the step
under minimality. It leaves the initial addresses and the assignment to zones as inputs.

### 03.23.7 What nests in the three zones

The radial model orders the interfaces by

```math
R-r < R < R+r,\qquad r>0.
```

For sets of points at distance at most these values
from the specified centre, this gives inclusion.

The vertices of $K(9,11,13)$ have a different relation. Their partition classes satisfy

```math
V=V_9\sqcup V_{11}\sqcup V_{13}.
```

Disjoint graph zones cannot be substituted for nested sets without a map.

### 03.23.8 Embedding boundary

The [Core-13 diagnostic](../04_CERTIFICATES/vp_core13_shell_geometry_passport.py#L149-L190) maps selected masses from the [pinned PDG data](../05_EXPERIMENTS/PDG/pdg_dataset_manifest.json) to lattice coordinates. Slot 1 is assigned to a light node. The script fits three circles to overlapping groups of five, four and four nodes. The three radii are fitted here, independently of $R,r$ above.
It uses the fitted B radius to scale the other two comparisons. At the tabulated central masses the normalized ratios $R_A/(\varphi^2 R_B)$ and $R_C/(\varphi^4 R_B)$ are about 1.069452 and 0.973255, both within the specified interval $(0.5,1.5)$. This fit does not apply the [separate holdout split](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#05151-pdg-strict-passport-protocol).
Keep the scene, aspect and assignment fixed. An alternative assignment that fits the same
observations leaves the embedding underdetermined.

The [flavour application in Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04t-toruscore13-matter-integration-boundary) needs an independent rule for the assignment.
## 03.24 Anti-periodic counts from the time ladder

On $\mathbb R^2/\mathbb Z^2$ put $B=T^n+I$. The solutions of $T^nx=-x$ are $B^{-1}\mathbb Z^2/\mathbb Z^2$ when $\det B\ne0$. Multiplication by $B$ identifies this group with $\mathbb Z^2/B\mathbb Z^2$. Its index gives $N_{\rm Fermion}(n)=|\det B|$.
Compute $\det B=1+\operatorname{Tr}(T^n)+(-1)^n$ using [§03.23](#0323-k91113-torus-shell-interpretation).

```text
NFermion(3)=4
NFermion(4)=9
NFermion(5)=11
NFermion(3)+NFermion(4)=13
NFermion(6)=20
```

The two sets at $n=3,4$ both contain the origin. Thus 13 counts level-labelled solutions, with the common point counted at each level. A sector interpretation requires a rule combining
those two levels. These counts alone give no particle multiplicities.

## 03.25 CVFT master bootstrap action

With $\beta>0$, a self-adjoint $\Delta_N(V)$ on a nonempty finite space and the [logarithm convention](#030-active-actionvariation-layer), define the following functional of a parameter $V$. For a real variational problem take a positive determinant. See [what the feedback checks establish](#0329-comparing-the-proposed-actions) for `D0-CVFT-001A`.
```math
\mathcal B_N=H+J
=\beta^{-1}\log\operatorname{Tr}(e^{-\beta\Delta_N(V)})-\log\det(I-zF_N(V)).
```
* **Variation.** Here $\beta^{-1}$ multiplies only the heat term. Compare [Book 08 §08.6.2](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0862-logarithmic-derivative-of-a-loop). At fixed $\beta,z$ differentiate the exponential series under the trace. Cyclicity makes all insertions in each power equal.
* **Stationarity.** Assume the total is stationary in the sense of [§03.8](#038-finite-equations-of-motion). Every allowed smooth variation, including a noncommuting change, then satisfies $0=-\operatorname{Tr}(e^{-\beta\Delta_N}\delta\Delta_N)/\operatorname{Tr}(e^{-\beta\Delta_N})+\operatorname{Tr}(\Pi_{\rm fb}\delta F_N)$. A minimum over implementations at each fixed field does not impose this equation across fields.
* **Discrete volume.** For $V_N=\operatorname{rank}P_N$, use $(\mathcal B_{N+1}-\mathcal B_N)/(V_{N+1}-V_N)$ for a difference per unit rank when the denominator is nonzero. The loop increment for the [rank step](../04_CERTIFICATES/vp_master_bootstrap_and_volume_derivative.py#L140-L165) in `D0-MASTER-BOOTSTRAP-001` differs from both endpoint derivatives.
* **What is compared?** An ordinary derivative can vanish on all continuous paths of exact names while a [normalized finite comparison gives](../90_ARCHIVE/d0_paid_existence_2026_12_21/NECESSITY_RU.md#L28-L73) $`3/16`$. With common access to the settings $Y$, [equal prices on a matter wave](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#L1937-L1977) permit different responses. Check the cost at both ends of each signed comparison. For [the active loss test, (Sk86s)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#active-input-retention), multiply a uniform mean loss by the number of active inputs. The bound assumes contraction on the entire active space at the stated scale. A [change in relative prices](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#joint-limit) can alter the coupling of two matter fields even when their common gain is known.

## 03.26 Golden tick gate

Let $p=\varphi^{-1}$. On two equal ports let $P_N$ retain the first, $Q_N$ the second. Use the splitter

```math
U_\varphi=\begin{pmatrix}
\sqrt p\,I&-pI
\\pI&\sqrt p\,I\end{pmatrix}.
```

The [forward-only comparison in §03.26.1](#03261-forward-only-order-comparison-with-an-internal-stage-register) uses this block together with a stored program bit and a 16-stage clock. First compute the loss of a single split.

Since $p+p^2=1$, this block is unitary. For $U_{\rm eff}=P_N U_\varphi P_N$,

```math
F_N=p^2P_N=\varphi^{-2}P_N,
\qquad
U_{\rm eff}^\dagger U_{\rm eff}=pP_N=\varphi^{-1}P_N
```

The determinant is $(1-zp^2)^{\operatorname{rank}P_N}$. On the branch from $z=0$ within $|z|p^2<1$ this gives $J=-\operatorname{rank}(P_N)\log(1-zp^2)$. A rotation preserving the loss law and the rank gives $\delta J=0$ at fixed $z$. The heat term can still vary. Changing the splitter angle would require differentiating $J$ too. Keeping it fixed still allows a [relative sign in §03.26.1](#03261-forward-only-order-comparison-with-an-internal-stage-register) to change the result of recombination.

### 03.26.1 Forward-only order comparison with an internal stage register

Here $X=\operatorname{diag}(I,L_i)$ acts on one port and $Y=\operatorname{diag}(L_j,L_j)$ on both. These are spin operations, distinct from the operators of [§03.3.1](#0331-a-finite-test-of-order-dependence). Then $X^2=Z=\operatorname{diag}(I,-I)$, $X^4=Y^4=I$ and $ZU_\varphi Z=U_\varphi^{-1}$. Local access to $X$ implements the inverse with the forward sequence `X X Uφ X X`. For a unit vector $v$, $`U_\varphi^{-1}ZU_\varphi(v,0)=(p^3v,-2p\sqrt p\,v)`$ since $p-p^2=p^3$. The port weights $(p^6,4p^3)$ come from squaring after addition.

In chronological order, [`X X X X Y Y Y Y` and `X Y X X X Y Y Y`](../03_FORMALIZATION/D0/Representation/OrderMemoryControl.lean#L150-L173) give $I$ and $Z$. Both use four of each letter. Prepare $(v,0)$ with $v\ne0$, split, run a word and implement the inverse. These $1+8+5=14$ operations are followed by `(arm,r) ↦ (arm,r XOR arm)` on a blank record. The normalized weights are $(1,0)$ and $(p^6,4p^3)$. Equal letter counts ensure equal costs only under the corresponding accounting rule.

Store 16 stage labels, including a final idle slot, and advance by $W=\sum_c |c+1\rangle\langle c|\otimes U_c$ cyclically. A program bit selects the word. Program, stage, port, spin and record require $2\cdot16\cdot2\cdot4\cdot2=512$ real coordinates in this implementation. The result is read after 15 transitions, before wrap.

Every product of common port maps `diag(A,A)` and mixers `[[aI,−pI],[pI,aI]]` commutes with `[[0,−I],[I,0]]`. Since $Z$ fails this test, neither $Z$ nor its square root $X$ can be synthesized from [these operations](../03_FORMALIZATION/D0/Representation/OrderMemoryControl.lean#L91-L148). Replacing local $i$ by global $i$ throughout gives weight $4p^3$ on the second port for [both stored programs](../04_CERTIFICATES/order_memory_control_verify.py#L110-L165). The [clock](../03_FORMALIZATION/D0/Representation/FiniteProtocolClock.lean#L22-L82) assumes the preparation and commands.

**Which observation must survive?** For port weights alone, [`X Y X` and `Y X X`](../03_FORMALIZATION/D0/Representation/OrderMemoryControl.lean#L1039-L1064) give $Y$ and $ZY$. The common $Y$ commutes with the mixer and preserves both norms. Appending [`Y Y Y`](../03_FORMALIZATION/D0/Representation/OrderMemoryControl.lean#L1093-L1118) gives the full operators $I,Z$. [Six letters are minimal](../03_FORMALIZATION/D0/Representation/OrderMemoryControl.lean#L1319-L1375) for that pair with equal counts using only $X,Y$. These shorter programs change the history and clock. For a reversible reset with a fixed initial archive, suppose the final state outside the archive is the same for both programs. Then [the archive must distinguish them](../03_FORMALIZATION/D0/Representation/PreparationMemoryBound.lean#L9-L24) ([§03.26.2](#03262-ports-and-interaction-from-the-source-operators)).

### 03.26.2 Ports and interaction from the source operators

Use the three zone values $v=(v_0,v_1,v_2)$ and [the matrices](../03_FORMALIZATION/D0/Integration/V15/RawZone.lean#L50-L86) $D=\operatorname{diag}(24,22,20)$, $G=\operatorname{diag}(9,11,13)$ and $A$ with rows $(0,11,13),(9,0,13),(9,11,0)$. Set $K=[D,A]$, $P=-K^2/2840$, $E_{24}=(D-22I)(D-20I)/8$, $R=PE_{24}P/\operatorname{tr}(PE_{24}P)$ and $Q=P-R$. The denominator is $567/710$. Here $R,Q$ are the two rank-one $G$-orthogonal ports **within** $P$. The input port has $Qv=((11v_1+26v_2)/63)q$ for $q=(0,1,2)$.

The reflection $Z=I-2R$ preserves $G$ and the neutral sector, and $ZKZ=-K$. In an orthonormal frame on the plane, every reflection reverses the quarter-turn $J$, so $Z(aI+bJ)Z=aI-bJ$. The [degree 22 and 20 controls](../04_CERTIFICATES/order_memory_source_verify.py#L105-L122) also reverse the flow. The maximum-degree rule selects one frame.

On scene times spin, $H_{\rm int}=R\otimes L_i$ is metric-skew and $H_{\rm int}^2=-R\otimes I$. Thus $X=I+H_{\rm int}+H_{\rm int}^2=(I-R)\otimes I+R\otimes L_i$. The columns of $B=[q,Kq/\sqrt{2840}]$ satisfy $B^\top GB=63I$. In this frame $X$ restricts to the local gate of [§03.26.1](#03261-forward-only-order-comparison-with-an-internal-stage-register). A [realignment minor](../03_FORMALIZATION/D0/Representation/SourcePortPreparation.lean#L130-L149) is $5657/8946$, whereas such minors vanish for a product $M\otimes N$.

Retaining both branches gives $Q^\top GQ+(I-Q)^\top G(I-Q)=G$. Under injective complete dynamics a reset to one state must leave an injective archive record. Also, product dynamics with a fixed detector input leaves that detector independent of the system input. These facts require retention and interaction under the stated tasks. They leave the choice of interaction open.

See [SourcePortPreparation](../03_FORMALIZATION/D0/Representation/SourcePortPreparation.lean), [PortFrameCovariance](../03_FORMALIZATION/D0/Representation/PortFrameCovariance.lean), [PreparationMemoryBound](../03_FORMALIZATION/D0/Representation/PreparationMemoryBound.lean) and [the source calculation](../04_CERTIFICATES/order_memory_source_verify.py). Physical actuation remains an input.

### 03.26.3 Three-reference identification and whole-apparatus equivalence

For $B=xL_i+yL_j+zL_k$ with $x^2+y^2+z^2=1$, compare against $a=i,j,k$ in separate experiments. Set $(x_i,x_j,x_k)=(x,y,z)$. The inverse signs cancel in $C_a=L_a^{-1}B^{-1}L_aB=L_aBL_aB$. Using $L_aB+BL_a=-2x_aI$ gives $(C_a-I)^\top(C_a-I)=4(1-x_a^2)I$. The second-port weight is $w_a=4p^3(1-x_a^2)$, so $\sum_a w_a=8p^3=8\beta(1-\beta)$ with one-splitter weight $\beta=p^2$ (local notation). At fixed $p$, two readings determine the squared components. The third tests the sum. Relative signs remain hidden.

Restricting to $Q_8$ actions squaring to $-1$ gives the unordered profile $(0,4p^3,4p^3)$. The mixed axis $(3i+4k)/5$ belongs only to the larger class and gives $4p^3(16/25,1,9/25)$ in reference order.

The orthogonal map $T(a,b,c,d)=(a,d,-c,b)$ implements $i\mapsto k$, $j\mapsto-j$, $k\mapsto i$. Transporting the input, references and source together conjugates the words and leaves the mixer and readout unchanged. With fixed references, $i$ and $k$ give the same $j$ reading but different $i$ readings.

See [CouplingAxisReadout](../03_FORMALIZATION/D0/Representation/CouplingAxisReadout.lean#L44-L149) and [the circuit check](../04_CERTIFICATES/order_memory_axis_verify.py#L49-L100). The equivalence concerns this apparatus.

### 03.26.4 Golden transfer into retained correlations

With $\delta_0=(p-p^2)/2$, the golden identity gives $2\delta_0=p^3$. Consequently the coherent
order-sign detector weights are $(4\delta_0^2,8\delta_0)$. Independently, the squared-entry
kernel of the golden gate preserves total diagonal weight and multiplies its
difference by $2\delta_0$. Iteration requires diagonal inputs at every step. See
[`D0.Representation.GoldenRelativeChannel`](../03_FORMALIZATION/D0/Representation/GoldenRelativeChannel.lean#L15-L50).

Here $G$ is the two-port golden gate and $X,Y,Z$ denote Pauli matrices. Reversible recording of its output into a blank bit uses the orthogonal matrix
$`W=\mathrm{CNOT}\,(G\otimes I)`$. For an input density matrix $(I+xX+yY+zZ)/2$ with $x^2+y^2+z^2\le1$, set
$c=p-p^2=2\delta_0$ and $s=2p\sqrt p$. The local readout $Z\otimes I$ gives $z'=cz-sx$. The joint
readouts $X\otimes X$ and $Y\otimes X$ give $C_x=sz+cx$ and $C_y=y$. Since $c^2+s^2=1$,

$$ (z')^2+C_x^2+C_y^2=x^2+y^2+z^2, $$

with exact reconstruction $x=cC_x-sz'$, $z=sC_x+cz'$, $y=C_y$.
For diagonal input, the contributions to squared contrast are
$(z')^2=4\delta_0^2z^2$ and $C_x^2=8\delta_0z^2$. In that restricted family $z=z'/c$ is recoverable from an exact local reading.
For general inputs the origin and $(x,y,z)=(c,0,s)$ both give $z'=0$ but have $C_x=0$ and $1$ respectively. Each separate marginal is the same in these two cases.
These squares measure contrast. Identifying them with entropy or cosmological matter fractions would require a separate argument.

[GoldenCoherentMemory](../03_FORMALIZATION/D0/Representation/GoldenCoherentMemory.lean) proves orthogonality and the reconstruction identities.
[GoldenCoherentReadout](../03_FORMALIZATION/D0/Representation/GoldenCoherentReadout.lean#L53-L72) exhibits the two inputs with equal local readings.
[The matrix check](../04_CERTIFICATES/relational_coherent_verify.py) tests
the complex Pauli readouts, partial trace and five successive recordings.

For diagonal input the local contrast after $n$ recordings is $\varphi^{-3n}z_0$. Recovering $z_0$ from it amplifies absolute errors by $\varphi^{3n}$.
The two joint states from opposite basis inputs remain orthogonal.
Each step uses a fresh blank and retains earlier records.
The calculation assumes those resources and access to the joint test.


## 03.27 Applying the action to gravity

The [application to one family](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) uses two previous questions. A holder must recover an earlier letter on the first return of its address, before seeing the last new letter. The next holder must also be able to repeat the old answer about the preparation without receiving a copy of its number. These requirements are set before choosing fields.

**First return.** Let $W$ be the exchange of the old and new letters, $F$ the reversible forward computation and $C_*$ the controlled involution. With the rightmost factor acting first, $`V=WF^{-1}C_*FW`$ is the conjugate of $`C_*`$ by $FW$ since $W^{-1}=W$. Here $W$ names an exchange, distinct from the field functional $W_h$ below.
A second pass gives $V^2=I$ even on an erroneous input. A final check of this identity can miss a wrong first delivery. [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time) explains the information loss and [§03.27.4](#03274-which-old-address-would-fail-first) gives an address that detects it. A [different test](#can-the-first-return-be-left-unread) keeps the clock unchanged and asks which comparison can still be made at the end.

**Price.** A comparison after both passages can miss a common charge. Keep the earlier handover available on a separate repetition, with identical preparation, prices and connections. Its probability bounds the absolute scale. A coherent repetition tests the individual paths. [The calculation below](#how-the-early-receipt-fixes-the-price) gives unit transmission relative to the prescribed name weights at both ends of each variation.

**Variations.** At each free site keep 16 coframe entries, two scale readings and eight internal readings. Two connections have six coordinates each on each of four outgoing links. This gives $26+48=74$. Compare both signs on all 74 coordinates. Only after the 24 connection differences and eight internal shifts have been determined by [their own equations (Sk39–40)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#price-in-physical-variables) do 42 rows remain, for the common connection, coframe and two scalars. A controlled address is recomputed at both endpoints of a comparison. A genuinely free input needs its own equation.

The [price calculation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification) uses both questions on that connection. The [argument for both limits](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-and-both-derivation-directions) uses the same settings. The [Lean theorem `sameFamily`](../02_REGISTRY/gr_assembly/GRFinish.lean#L189-L206) assumes limits, admission and work for the same family. Its application depends on the declared access, common clock and work law. The derivation of the apparatus from the process of verification remains open. External scientific review remains pending (`GR_closed=false`).

A direct check on the record is possible before closing the square. [§03.27.5](#03275-read-the-field-equations-before-the-return) recovers the metric from the first two legs. It also gives two records with identical geometry and different link responses.

The [four homogeneous preparations](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#reading-the-field-test-directly-from-the-record) illustrate why a correct final verdict alone says too little.

### From changed answers to the norm of the price

On one clock with common preparation, gain and earlier issues, ask which names still admit the next two joint readings. Their count $`K_*`$ is the number of fixed inputs of the list shift $`\Pi`$ in (Sk25–26). For a one-step change of raw coordinate $`j`$ to side $`s`$, call the numbers gaining and losing this right $`P_{js},Q_{js}`$. Label the sets by the **same inputs** before the change. Then $`\Delta K_*=P_{js}-Q_{js}`$. In the [reference clock (Sk33b–34)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-of-one-round-trip) the heat is unchanged. The price changes by $-c\Delta K_*$ with $c=m_c j(1)(2l-4)$. Here $m_c=33$ counts scene vertices, $j(1)=-\log(1-2^{-20})$ is the unit delay charge and $2l-4$ counts transitions between joint cuts on the two legs of length $l$. The gain needs $l>2$. The clock with two applications of $V$ doubles the change and gain together.

For $a=P_{<k}$ current copies indexed by earlier names, take the [gain (Sk35)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#price-in-physical-variables) $\Gamma_h=32c qD_2(2T)^4/h^2$ per copy. Here $q$ counts equal fillings of an old address, including both polarities, and $D_2=11\cdot13\cdot(11+13)=3432$ counts path choices. Set $h=1/n$, $M=n^6$. The threshold denominator $T$ is $n^{12}$ in (Sk21–24) and $n^{12}\sqrt n$ for $n=4^j$ in the final limit of §7.7s.6. Divide each price difference by $a\Gamma_h$ and the signed step $s/M$. Since $Mh^2=h^4 n^8$, summing the larger absolute response at each coordinate gives

$$J_{\rm now}=\frac{h^4}{a}\sum_j\max_{s=\pm1}\frac{n^8 |P_{js}-Q_{js}|}{32qD_2(2T)^4}.$$

The index runs over every copy, site and independent coordinate. A common change of several copies is a different comparison.
The [Cost−Info definition (GOLDEN II.3.APPX8.3.A, `b03-18`)](../02_REGISTRY/LEGACY_CROSSWALK.md#L144) counts work and information along a history. Here $J_{\rm now}$ measures only the current response under the specified gain.

Earlier issues, variable heat and any charge for reading a new name enter separately under the [work rule of §03.3.0a](#0330a-work-and-information-along-a-history). Pairing equal totals after reading both lists does not explain how a match was available before disclosure.

### How the early receipt fixes the price

Here is the short proof for the literal code in [§7.7s.6](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification). The two old inputs are $`\xi_0=\sqrt p\,e+p b`$ and $`\xi_1=-p\,e+\sqrt p\,b`$, where $p=\varphi^{-1}$ and $p+p^2=1$. The answer on $e$ is already due. The branch $b$ still has to deliver. Write $w$ for its unnormalized output, including every occupied path to the last handover. Put $`Z=\|w\|^2`$.

In one repetition stop $e$ on receipt, before any later work on it, and let $b$ finish. The early fraction on input 0 must be reproducible by an effect $0\le E\le I$ on the old pair. An early answer from $b$ is impossible, so $Eb=0$ and $E\le |e\rangle\langle e|$. Include all refusals and divide by the total mass once. Comparing the fraction with $\langle\xi_0,E\xi_0\rangle$ gives

$$
 \frac{p}{p+p^2 Z}\le p,\qquad Z\ge1.
$$

For each completed name $x$ of conditional mass $\mu_x>0$, write $w_x=\sqrt{\mu_x}f_x$, where $\sum_x\mu_x=1$. On a literal transition $i\to y$ let $\nu_i=p^2\mu_i,\nu'_y=p^2\mu'_y$ be the masses including the B header. Here $c$ denotes the work of that transition. Delivery of the entire address and the two endpoint credit bounds give $p^c\le\nu'_y$, $p^{I_i}\ge\nu_i$, $p^{I'_y}\ge\nu'_y$. Thus

$$
 p^{c-(I_i+I'_y)/2}\le\sqrt{\nu'_y/\nu_i}.
$$

The right sides telescope from the header mass $p^2$ to $\sqrt{p^2\mu_x/p^2}=\sqrt{\mu_x}$ along the unique positive path. Now $0<f_x\le1$ and $1\le Z=\sum_x\mu_x f_x^2\le1$. All inequalities are equalities on every occupied path, starting at the first birth.

In a second repetition leave no record of the branch en route. Let $\gamma$ be the product of the actual subsequent factors on $e$. Put $`i_k=\sum_x\sqrt{\mu_x}\,|x\rangle`$ and decompose $w=q i_k+d$ with $d\perp i_k$. On input 0 the output is $`\sqrt p\,\gamma e+p w`$. Projecting onto the old input 1 with $b$ represented by $i_k$ gives wrong amplitude $p\sqrt p(q-\gamma)$. The part $p d$ is refused. Their total squared weight before normalization is $`p^3|q-\gamma|^2+p^2\|d\|^2`$, at least

```math
 p^3\left\|w-\gamma\sum_x\sqrt{\mu_x}\,|x\rangle\right\|^2.
```

With no error or refusal $w=\gamma i_k$, hence $\gamma=1$ by the literal path equalities. Between distinct time positions on $e$ the work is at least one and each credit at most one. Every factor is therefore at most one and the product forces each to equal one. Passive insertions contribute one. Omitting the early stop would allow a common attenuation of both branches in the late reading.

For another code, the [argument in (Sk86.3–4)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification) uses the coherent test **first** to force $f_x=\gamma$. With no second length signal the endpoints must be incompatible inside B at the common receipt, so $\sum_{i\to y}p^{c_{yi}}\le p^2$. At each step $t$ put $r_t=p^{c_{yi}}\mu_x/\nu'_y$, $s_t=p^{I_i}\mu_x/\nu_i$, $u_t=p^{I'_y}\mu_x/\nu'_y$ on a completed path $x$. Summing the continuations above $y$ gives $\nu'_y/p^2$, hence $\sum_x r_t(x)\le1$. The credit bounds give $s_t,u_t\ge\mu_x$. Telescoping yields $f_x^2=\prod_t r_t^2/(s_tu_t)$. Now $\sum_x\mu_x\log(r_t/\mu_x)\le\sum_x(r_t-\mu_x)\le0$. Since the factors are constant across completed names, $0\le\log Z=\sum_x\mu_x\log f_x^2\le0$. Equality forces $r_t=s_t=u_t=\mu_x$ throughout.

Both passes cost work. After the second, the exact product returns the borrowed names. The [complete clock calculation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-and-both-derivation-directions) preserves the heat trace by conjugation, keeping the archive cut at its actual locations. With prior releases held fixed, one change on one current copy has

$$
 |\Delta\mathcal B'|=2m_c j(1)(2l-4)|\Delta K_*|,\qquad
 \Xi'_k=2P_{<k}\Gamma_k.
$$

Here $P_{<k}$ is the number of old copies. Both the change and the gain have doubled. This is why the same normalized comparison applies. Using a polar normalization in just one of the two experiments would lose the bound on $Z$. For resolved histories the [balance of the whole delivery](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0643-which-payments-does-one-complete-delivery-determine) fixes the transition weights under the absolute bound. The binary lengths also require one codeword per transition. See [the deadline test](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#06431-the-deadline-and-the-weight-bound) for the role of the bound and the case of interfering paths.

#### How precisely must the two probabilities be known?

Consider the same two readings with a finite error allowance. Keep the prescribed projection onto the old input, the same positive path weights in both repetitions, and all refusals. An arbitrary decoder or a second normalization would change the experiment. This is a [test of the calibration](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md). To replay the historical test of 243 lists and the trial bounds, run `python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py --receipts` at [that revision](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_price.py#L161-L230). The current trial check is below. The reviewed proof above uses exact answers.

Give the list $F=(\gamma,(f_x)_x)$ the probabilities $\pi=(p,(p^2\mu_x)_x)$. Let $P$ be the early fraction at the stop and $\rho$ the total probability of a wrong answer **or refusal** on coherent input 0. The two quantities are

$$
 P=\frac{1}{1+pZ},\qquad
 \rho=1-\frac{(\mathbb E_\pi F)^2}{\mathbb E_\pi F^2}
      =\frac{\operatorname{Var}_\pi F}{\mathbb E_\pi F^2}.
$$

Indeed the correct amplitude is $p\gamma+p^2\sum_x\mu_x f_x$. Divide its square by the full weight $p\gamma^2+p^2 Z$. Every component orthogonal to the old input counts against it. The second reading measures relative spread. Scaling the entire list leaves it unchanged.

**A sharp finite test.** Only a gap around one matters. Fix $0<r<1$ and suppose

- every squared factor below one is at most $r$,
- if $\gamma^2>1$, then $\gamma^2\ge1/r$.

The $f_x^2$ above one need no separation. Keep the prefix work bound $\sum_x\mu_x\log f_x^2\le0$ from the same code. With $a=\min_i\pi_i=p^2\min_x\mu_x$, every factor is one if

$$
 \rho < \frac{a(1-a)(1-\sqrt r)^2}{1-a+ar},
 \qquad P<\frac{1}{1+pr}.
$$

The early test gives $Z>r$, so at least one $f_x$ is at least one. Suppose some entries of $F$ are below one. Split off these entries, of total mass $u\in[a,1-a]$. Replacing each group by its mean leaves the numerator $(\mathbb E_\pi F)^2$ unchanged and can only lower the second moment. Divide both means by the larger one. The other mean becomes $m\le\sqrt r$. Hence

$$
 \rho\ \ge\ \frac{u(1-u)(1-m)^2}{1-u+um^2}
 \ \ge\ \frac{a(1-a)(1-\sqrt r)^2}{1-a+ar}.
$$

Here $u(1-u)\ge a(1-a)$ and $1-u+um^2\le1-a+ar$. The contradiction excludes every entry below one. The logarithmic bound then forces all $f_x=1$. If $\gamma>1$, separate the $f_x$ from $\gamma$ and use the same inequality with $m=1/\gamma$. Thus $\gamma=1$. The transition equalities and the normalized price comparison follow under the same work assumptions at **both** settings.

The two thresholds are attained in this weight model. With at least two conditional names, put $\sqrt r$ at one least probable entry and one elsewhere. This gives equality for $\rho$ while $Z>r$. Putting $\sqrt r$ everywhere gives the stop boundary and $\rho=0$. Without the gap on $\gamma$ one can change it alone by an arbitrarily small amount. Without the lower gap on the $f_x^2$ one can move a single $f_x$ just below one.

**Which gap is available?**

1. For integer powers $F_i^2=p^{k_i}$, take $r=p$. Integral charges and credits with the word masses of (Sk27) suffice. For the full set of conditional golden words of length $j\ge1$, the least mass is $a=p^2(p^2)^j=p^{2j+2}$ from the header and the all-B word. The threshold on $\rho$ is about $0.000370$ at $j=4$ and $3.59\cdot10^{-9}$ at $j=16$. The trial counts below use this case.
2. If each squared factor is the probability of a nonempty event on $N\ge1$ independent golden letters, take $r=1-p^{2N}$. Missing one word costs at least the mass of the all-B word.
3. If each squared factor is a ratio of two positive event probabilities on at most $N$ such letters, take $r=1-p^{3N-1}$. Shorter words can be extended without changing their probabilities. This case allows overlapping events and passes the inverse test on $\gamma^2$ by interchanging the events.

These last two cases require the stated representation of the actual squared factors. Finite storage alone gives no gap.

**Why the exponent changes for ratios.** Let $U<V$ be event masses on $N$ letters. Write $d=p^{3N}$. In the proof of [Book 00 §00.3b](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003b-symmetrizing-the-golden-source-exact-price-and-parity-uniqueness), replace the signs by the difference of the two indicators. The coefficients can now vanish. The algebraic norm of $V-U$ is still a nonzero integer. Conjugation $p\mapsto-\varphi$ gives $|(V-U)'|\le1/d$. The upper bound is $(\varphi+\varphi^2)^N$. Attaining it requires every coefficient to be nonzero and all conjugated summands to have the same sign. Thus $V-U\ge d$, with equality only for complementary parity events. In that case $V=(1+d)/2\le p$.

Otherwise $y=(V-U)/d>1$ belongs to $\mathbb Z[p]$ and $|y'|\le1$. If $y<\varphi$, the integer $yy'$ has absolute value one. The integer trace $y+y'$ would then lie strictly between 2 and 3 or strictly between 0 and 1. Hence $y\ge\varphi$. In both cases

$$
 \frac{V-U}{V}\ \ge\ \varphi d=p^{3N-1}.
$$

The coefficient $\varphi$ works uniformly in $N$ and cannot be increased. Already at $N=1$ take $U=p^2,V=p$. To see why it is approached at large depths, use the auxiliary law $`P_*`$ with the two letter probabilities exchanged. Under conjugation, the mass of a word becomes $`(-1)^{\#A}P_*(w)/d`$. Start with the event B. On four independent blocks replace the event by “both first blocks pass or both last blocks pass”. Its probability changes by $g(t)=2t^2-t^4$. Under $P_*$ the probability stays $p$. Under the original law it starts at $p^2$ and tends to zero since $0<g(t)<t$ for $0<t<p$.

At depth $N=4^k$ include every word outside the resulting event in both selections. Inside, divide by parity. The signed difference has conjugate $p/d$ up to sign, hence absolute value $\varphi d$. Both masses tend to one. The [integer calculation](../04_CERTIFICATES/vp_golden_readout_symmetrization.py) counts all event masses with multiplicities through $N=6$ and checks this construction through $N=1024$.

**When the deadline counts work.** For the [cut](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-fresh-letters-reconstruct) at cost $`n`$, use $D=n+1$ and $n\ge2$. With $F_0=0,F_1=1$ and $F_{k+2}=F_{k+1}+F_k$, the first crossing of cost $n$ gives $F_{n+1}$ words at cost $n$ and $F_n$ overshoots at cost $n+1$. In place of the bound for $N$ letters there is a sharp value at each such deadline. Put

$$
 d_D=p^{2n},\qquad V_*=1-\min(F_{n-1}p^n,F_np^{n+1}).
$$

Then $V-U\ge d_D$ and $`(V-U)/V\ge d_D/V_*`$. Both are attained together, so ratios use $`r=1-d_D/V_*`$. For $D=2$ direct inspection of $0,p^2,p,1$ gives minimum gaps $p^3,p^2$, respectively.

Indeed $V-U=p^n(a+bp)$ with $|a|\le F_{n+1}$ and $|b|\le F_n$. Write $(a,b)=M u_n+L u_{n+1}$ in the integer basis $u_n=(F_{n-1},-F_n)$, $u_{n+1}=(F_n,-F_{n+1})$. The determinant alternates between 1 and $-1$ by the Fibonacci recurrence. The value of $u_n$ in the basis $1,p$ is $(-1)^n p^n$. Thus $|V-U|=d_D|M-pL|$. If $L\ne0$, the bound on $b$ forces $M$ and $L$ to be nonzero with opposite signs. Then $\lvert M-pL\rvert\ge1+p=\varphi$. If $L=0$, $0<\lvert M\rvert\le1$ by the same bound. Thus the gap is at least $\varphi d_D$ unless the difference vector is $\pm u_n$.

At the smallest gap, put $F_{n-1}$ words of cost $n$ in one event alone and $F_n$ of cost $n+1$ in the other alone. Include all remaining words in both. This maximizes $V$ at $`V_*`$. Since $`F_{n-1}p^n\le p^2`$ by induction, $`V_*\ge p`$ and the larger gaps cannot give a smaller ratio. The same [integer test](../04_CERTIFICATES/vp_golden_readout_symmetrization.py) compares every pair of adjacent masses through $D=12$.

**A fixed statistical test.** On one preselected setting use independent repetitions of each experiment with unchanged probabilities. Accept the calibration only if both of the following happen.

* At most 172 of 256 stopped trials give an early receipt. For $P\ge1/(1+p^2)$ the chance of this event is at most $0.03915$ by the binomial sum. At the boundary this lower tail is about $0.039145$, rising to $0.052047$ if one more receipt is allowed. The largest value occurs at the boundary because increasing $P$ can only add early receipts for the same uniform draws.
* No errors or refusals occur in $N$ coherent trials. For $\rho$ at least the threshold $g$ above, the chance is at most $(1-g)^N$. The least such count at level $0.05$ is $N=\lceil\log(0.05)/\log(1-g)\rceil$, giving $8{,}097$ at $j=4$ and $835{,}352{,}687$ at $j=16$.

If any factor differs from one in the specified grid model, at least one bound applies. Passing **both** is contained in passing that particular test. Hence the false acceptance probability is at most $0.05$ for this protocol. This is a sampling claim for a fixed setting. It supplies neither exact calibration nor uniform control over refinement. Repeating a single dependent record does not justify the binomial model.

**Can an adaptive choice save most of the trials?** Suppose each trial reports just the early bit or the coherent success bit. Allow at most $M$ independent trials, with either question chosen from the previous answers. Require at least $`95\%`$ acceptance of the all-one list and at most $`5\%`$ acceptance of every other grid list. For one least probable $f_x=\sqrt p$ with all other entries one, the probabilities of an early receipt and a coherent failure are $p'=p/(1-a(1-p))$ and $g$. Set $x=(p'-p)^2/[p(1-p)]$. Then its probability of acceptance is at least

```math
 (1-g)^M\left(0.95-\sqrt{0.95\cdot0.05\,((1+x)^M-1)}\right).
```

Prepare two independent streams of $M$ possible answers. With probability $(1-g)^M$ the entire coherent stream consists of successes. On this event the decision depends only on the early stream and any independent randomization. Under the all-one list its acceptance indicator has mean at least $0.95$ and variance at most $0.95\cdot0.05$. Changing the early probability from $p$ to $p'$ multiplies the probability of each stream by a likelihood ratio $L$. For one draw its second moment is $p'^2/p+(1-p')^2/(1-p)=1+x$. Thus $\operatorname{Var} L=(1+x)^M-1$. Bounding the covariance with the indicator by Cauchy–Schwarz proves the estimate.

While positive the lower bound decreases with $M$. It still exceeds $0.05$ at $M=7{,}725$ for $j=4$ and $M=820{,}979{,}828$ for $j=16$. Thus the respective budgets must reach at least $7{,}726$ and $820{,}979{,}829$. Crossing the bound does not prove sufficiency. For the second case, using $a=p^{34}$ and $r=p$ without rounding the inputs, [`python3 -B tools/check_book_trials.py`](../tools/check_book_trials.py) gives $g=3.58618858316757\cdot10^{-9}$ and bounds $0.05000000010562$ at $M$ and $0.04999999992630$ at $M+1$ (rounded). The fixed rule uses $835{,}352{,}943$ trials in all and accepts the all-one list with probability above $0.96$. The gap is under $`2\%`$ at this length. This comparison requires a model allowing the rare change. Reading a chosen address directly or measuring more than the two bits is a different experiment.

**Why the qualifications matter.** With continuous charges, a common factor just below one meets both strict probability thresholds. An actual finite sample still fluctuates. Even on the grid, changing only the rarest $f_x$ to $p^k$ makes $\rho\le a$ and $0\le P-p\le pa/(1-a)$ for every $k\ge0$. The mean extra charge on that branch of the code is $k\mu_x$ in work units. For example $k=\lceil p^{-4j}\rceil$ gives $k\mu_x\ge p^{-2j}$ while both deviations tend to zero. Neither an unqualified fixed tolerance nor mere convergence of the two probabilities justifies the price identity.

The work of producing a new label can be minimized [separately](#0328-least-work-to-draw-an-answer). It cannot replace the charge for the original history.

### From a changed address to the first variation

**What would fail without a common price?** In the [address comparison](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), let $P$ labels gain a confirmation and $Q$ lose one at a fixed billing location. A tariff attached to each label lies in $[j_-,j_+]$, with $0\le j_-\le j_+$. Keep this tariff fixed across versions. Common labels cancel. The greatest absolute change allowed by the interval is

$$
 \tfrac12(j_++j_-)|P-Q|+\tfrac12(j_+-j_-)(P+Q).
$$

Put one extreme rate on gains and the other on losses, then reverse them. The larger absolute difference gives the formula. If the confirmed sets are nested, $P+Q=|P-Q|$. Only then, for unequal endpoints, is the expression $j_+|P-Q|$ the worst case. With unequal rates and both gains and losses, the worst case exceeds it by $(j_+-j_-)\min(P,Q)$. For example the [four-position comparison](https://github.com/gvakhrushev/d0_15/blob/66386793c6d1aa5543ab3f562102f8082a2c9124/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L6601-L6671) has $(P,Q)=(96,128)$ at the inlet and $(0,32)$ at the prearranged rank. Both differences equal $-32$, yet $[j_-,j_+]=[1,2]$ gives worst cases $160$ and $64$ respectively. Access to the original names can distinguish payments that the ordered comparison cannot.

This example fixes the billing location before either answer. It illustrates the need to specify what the payer sees. The proof above uses the early receipt and a coherent repetition on the reviewed clock. If both outcomes are charged before the comparison, a common factor disappears on normalization. The weights $e^{-s},2e^{-s}$ keep the probabilities fixed while the log of their sum has derivative $-1$.

### 03.27.1 What the price at one starting point measures

[The scale and current calculation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) concerns the field term of [the actual loop formula (Sk35)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-of-one-round-trip). Write $W_h=\sum_x W_x$ before rounding. Each $W_x$ includes the factor $h^2/32$, both sectors and every oriented square starting at $x$. A square that visits $x$ but starts elsewhere belongs to that other point. Keep the price convention $\mathcal B=\mathcal B_0-\Gamma\widehat W_h$ with $\Gamma>0$. A growing clock also has earlier issues, heat and any change in the background or gain.

Fix the independent links $K$. At each interior node take $c_x>0$, with $c=1$ on the collar. Act on the coframe, both scales and both internal vectors by

$$
e_x\mapsto c_x e_x,\qquad
\ell_{ax}\mapsto \ell_{ax}/c_x,\qquad
y_{ax}\mapsto y_{ax}/c_x,\qquad a=0,15.
$$

On an edge from $x$ to $z$ the linear block $B_{xz}=(\ell_{az}/\ell_{ax})R_{xz}$ gains $c_x/c_z$. Its translation $sh(e_r(x)+B_{xz}e_r(z))/2$ gains $c_x$. With $A_x=\operatorname{diag}(c_x I_4,1)$ this gives $`G'_{xz}=A_x G_{xz} A_z^{-1}`$. The loop $H_w$ based at $x$ is conjugated by $A_x$. In (Sk23), stack $\eta=\operatorname{diag}(1,-1,-1,-1)$ above the row $y_{ax}^\mathsf{T}$ to form $Z_x=\binom{\eta}{y_{ax}^\mathsf{T}}e_x^{-\mathsf T}$. Then $Z_x'=c_x^{-2} A_x Z_x$. The four upper rows $V_w$ of $H_w Z_x$ scale by $1/c_x$. The cofactor in the determinant derivative scales by $c_x^3$. This gives the local identities

$$
 W_x'=c_x^2 W_x,\qquad
 e_x:\partial_{e_x}W_h-
 \sum_a(y_{ax}\cdot\partial_{y_{ax}}W_h+
                 \ell_{ax}\partial_{\ell_{ax}}W_h)=2W_x.
$$

Differentiate the **whole** sum with respect to $\log c_x$ at $c=1$, including loops passing through $x$ from other starts. The colon contracts all matrix entries. Homogeneity before rounding alone imposes no equation $W_x=0$. A change of units that preserved the readout would also preserve every signed threshold. On the flat input $e=I$, $K=y=0$, $\ell=1$, choosing $c_x=2$ changes $V_{00}$ at this start from $1$ to $1/2$. The threshold $3/4$ distinguishes them.

### 03.27.2 The relative scalar current

For one sector let $x=x_0,\ldots,x_4=x$ be a square, $P_0=I$, $P_{i+1}=P_iR_{x_i x_{i+1}}$ and $(r_i,s_i)$ its directed steps. [Multiplication of the affine blocks](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) gives the translation

$$
 \frac h2\sum_{i=0}^3 s_i
 \left[\frac{\ell_{x_i}}{\ell_x}P_i e_{r_i}(x_i)+
       \frac{\ell_{x_{i+1}}}{\ell_x}P_{i+1} e_{r_i}(x_{i+1})\right].
$$

In the linear block of the closed loop the ratios telescope to one. Hold $e,K,y$ fixed. Linearity in the translation gives the following decomposition with $L,A_{xz}$ independent of $\ell$

$$
 W^{(a)}=L+\sum_{x,z}F_{xz},\qquad
 F_{xz}=A_{xz}\ell_z/\ell_x,\qquad
 I_x^{(a)}=\partial_{\log\ell_x}W^{(a)}=\sum_z(F_{zx}-F_{xz}).
$$

These coefficients can have either sign. Summing over all nodes including the boundary gives zero even away from a solution. A cut is more informative. For an indicator $\chi$ and $m>0$, $m\ne1$,

$$
 \frac{W^{(a)}(\ell m^\chi)-W^{(a)}(\ell m^{-\chi})}{m-m^{-1}}
    =\sum_x\chi_x I_x^{(a)}.
$$

Indeed every exponent is $`\chi_z-\chi_x\in\{-1,0,1\}`$. Vary the two scales in opposite directions to measure $I^{(0)}-I^{(15)}$. In the [smooth limit](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) this difference divided by $3h^4$ gives the divergence of the relative current density. By (Sk40), $y_a=4e g^{-1}d\Phi_a$ with $\Phi_a=\log\ell_a$ and $g=e^\mathsf{T}\eta e$. Thus the candidate density is $\det(e)e^{-1}(y_0-y_{15})/4=\det(e)g^{-1}d(\Phi_0-\Phi_{15})$. A conserved message charge still needs equal values for inputs indistinguishable at the deadline and exact balance including memory and refusals. For a smooth compactly supported test each shared face carries a difference of adjacent test values bounded by $Ch$. Thus weak balance follows if $h$ times the sum of absolute errors in the integrated face fluxes vanishes. Global telescoping alone supplies no such local balance.

There is a direct way to test [the message interpretation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). For a finite table over the reals, group messages by the answers available in time. Let $B$ count output minus input of each type for every legal local move, including stored states. Let $A$ count the signed crossings of each test face by each type. Stack the preparations and both signs using **one** charge vector $z$ and one calibration. Write $F$ for the proposed fluxes. Then

$$
 \exists z:\ Bz=0,\ Az=F
 \quad\Longleftrightarrow\quad
 u^\mathsf T F=0\quad\text{whenever }A^\mathsf T u=B^\mathsf T v.
$$

Indeed the right side tests exactly the orthogonal complement of $A(\ker B)$. For $Bz=0$ we have $u^\mathsf T Az=v^\mathsf T Bz=0$. Thus any nonzero $u$ in such a pair gives $`\|Az-F\|_1\ge|u^\mathsf T F|/\|u\|_\infty`$ for every conserved assignment. For instance, exchanging the two scalar fields reverses the proposed flux. Identical visible counts in the two preparations, even modulo a combination of move balances, rule it out whenever it is nonzero. The test is specific to the proposed memory and faces.

### 03.27.3 Use the issued centre unchanged

Use $h=1/n$, $M=n^6$, $T\ge n^{12}$ and a regular compact set with a strict margin. Threshold rounding changes a component by at most $1/(2T)$. A bounded number of loops touch a given node. The error in the density $W_x/h^4$ is $O(h^{-2}/T)$. For a unit numerator change, division by the signed step $1/M$ or $-1/M$ amplifies this error by $M$. The smooth secant contributes $O(h^{-2}/M)$ by the bounded second derivatives of the loop coefficients. Thus each one-sided density differs from the smooth derivative on the same data by $O(h^{-2}(M/T+1/M))=O(h^4)$.

The [aligned test](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) uses numerators divisible by $n(n+1)$. There is also a test on an **already issued centre**. Take $m=1+h$ and change only the two proposed endpoints. Round each modified input to the nearest available numerator at denominator $M$. In the scale test at $x$ set $c_x=m,m^{-1}$ respectively. For the current test use $m,m^{-1}$ on $\ell_0,\ell_{15}$ respectively at $x$, then interchange the factors. Then

$$
\begin{aligned}
 \frac{\Delta_{\rm scale}\widehat W_h}{h^4(m^2-m^{-2})}
      &=W_x/h^4+O(h^3),\\
 \frac{\Delta_{\rm relative}\widehat W_h}{h^4(m-m^{-1})}
      &=(I_x^{(0)}-I_x^{(15)})/h^4+O(h^3).
\end{aligned}
$$

Each difference is the first setting minus the reciprocal setting. On the compact set a changed smooth loop costs at most $C h^2/M$ in rounding its inputs and $C h^2/T$ in rounding its output. Division by a quantity of order $h^5$ proves both estimates. Aligned inputs remove the first error and leave $O(h^9)$. The [joint replay](../05_EXPERIMENTS/CausalIntervals/check_price.py#L174-L238), `python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py`, uses the unaltered centre. It tests the proposed settings. The right to change several counters together, their actual common gain and the responses of all independent clock variables still require physical evidence.

[Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) retains the divergence in this density. [Dropping it before the local comparison](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) would incorrectly eliminate a whole family of solutions.

### 03.27.4 Which old address would fail first?

Fix the [paired order of §7.7g.5](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#first-unit-step-check) **before** the last letter is supplied. In the group $c=f=1$ keep all the other letters correct. The receiver must decide whether the integer reading went up by one before the return. With a start $u$, choose the old pair AB or BA, encoded by $m=0,1$. The second reading is $(u+m)\bmod L$. Compare the marks in the integers. Only $u=L-1$ gives the same answer for both choices, since the differences there are $0,1-L$.

Let $N_D$ count the square starts in the comparison window. Use $L=16T$, $G=576qD_2 L^3N_D$, $g=G/2$ with the multiplicities of (Sk43x). In each polarity let $A_s$ count the signatures that keep the old answer under version $s=0,1$. Pair equal responses first. The unmatched pairs occupy a suffix of length

$$
 H=|A_0-A_1|=|\Delta K_*|/32
$$

in a list of length $Lg$. Ranks start at zero. Ask for **one fixed address** $(u,r)=(L-2,g-1)$, with rank $(L-1)g-1$. It is in the suffix exactly when $H>g$. This is the last place where addition of one still means an increase. Let $S_s$ be the indicator of retention at this place under version $s$. Within the fixed comparison group, before disclosure store $b=m\oplus(1-S_0)$. The receiver gets $b'=m\oplus S_0\oplus S_s$. If $H>g$, then

| Old pair | Last version | Required answer | Early bit |
|---|---:|---:|---:|
| AB | 1 | 0 | 1 |
| BA | 0 | 1 | 1 |

The receiver with only that bit and data common to the two inputs must fail on at least one of them. A reader given the last version as well can invert the change in this example. If $H\le g$, every interior rank in this order succeeds. Hence the two required answers at this address already test $|\Delta K_*|\le16G$. The last mark absorbs up to $g$ mismatches. The number of interior marks reached by the suffix is $\max(0,\lceil H/g\rceil-1)$.

The comparison is exact for this schedule. Permitting a different order can move a disagreement away from this address. With unrestricted permutations one must instead use the count over all occupied names in §7.7g.5. The [integer test](../05_EXPERIMENTS/CausalIntervals/check_price.py#L55-L104) checks both the address and the permutation control. [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) explains when the temporal column at just one point matters. The [first-return proof](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#genuine-verification-of-prior-letter) supplies the schedule, deadline and available inputs for its stated family.

#### Reading the response from the first return

How much more can be recovered from the answers? Hold the question, copy, widths and gain fixed. Orient the two versions so that $Y^1-Y^0$ is the **positive** unit change even when comparing to the lower neighbour. Let $x$ be the signed density for $\widehat{\mathcal W}_h$, with the opposite sign to the price. For $k^s$ the fixed count **if** version $s$ were true, $k^1-k^0=32(A_1-A_0)$. On the actual wrong submission the other registers need not return. Dividing the count difference by $32qD_2(2T)^4/n^8$ gives $x$. With $n=4^j\ge16$, the one-polarity relations [(Sk43c, x, ch)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#first-unit-step-check) give

```math
 \begin{aligned}
 \Delta_n &=73728\,N_D n^8/T,\qquad
 x=\Delta_n\frac{A_1-A_0}{g},
\\ N_D&=(n/16)^4,\quad T=n^{12}\sqrt n
       \quad\Longrightarrow\quad \Delta_n=\frac{9}{8\sqrt n}.
 \end{aligned}
```

On a later issue, use the [two exchanges](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) with both switches initially AB, a correct format, the other old bits correct, and $c\ne a$. Here $a,c$ are the old and new letters. This $c$ is independent of the earlier group label $c=f=1$. Choose version 1. The first exchange leaves the address fixed. At the turn switch $1-B$ changes, with $B=m\oplus S_0\oplus S_1$. The return exchange moves the old letter $a$ exactly when that switch is $m$. Thus for an interior rank $i$,

$$
 \chi_i=[a'\ne a]=[S_0\ne S_1],\qquad
 S_1-S_0=\chi_i(2[b\ne m]-1).
$$

The failed letter supplies the magnitude of a mismatch. Its sign uses the **earlier** polarity $b$, since $[b\ne m]=1-S_0$. Exchanging the two lists preserves every $\chi_i$ and reverses the sign. Watching only the second return loses even the failures.

**Paired order.** Count backwards from the end of the interior with $p=1,2,\ldots,(L-1)g$. Rank $i=(L-1)g-p$ changes exactly when $p\le H-g$. Let $J$ count the affected interior marks. At the last rank of the $`k`$th interior block from the end, $p=(k-1)g+1$. The query asks whether $H>kg$.

* One negative answer at $k=1$ bounds $|x|$ by $\Delta_n$. Every gap up to one block gives the same unchanged letters there and throughout the interior.
* Otherwise double $k$ until the answer changes, using $L$ as a known upper bound. Bisect to find $J$. Then $J\Delta_n<|x|\le(J+1)\Delta_n$. One more bisection inside the boundary mark finds the exact number $F$ of changed interior ranks. Since $H=F+g$, a single recorded comparison $[b\ne m]$ at any changed rank now gives $x$ exactly.

**Any pairing.** Sum $S_1-S_0$ over the interior instead. At most $g$ terms of absolute value at most one remain hidden. Multiplying the sum by $\Delta_n/g$ therefore recovers $x$ to within $\Delta_n$. If even one interior rank goes untested, it and the last $g$ ranks can carry $g+1$ discrepancies of one sign, with all other pairs equal. Either sign gives the same observations on the tested ranks, so the worst-case error is then at least $(1+1/g)\Delta_n$. This sharp lower bound concerns unrestricted binary tables. The fast search uses the paired order.

These estimates apply separately to every sign, site, coordinate and copy. Replace each density in $J_{\rm now}$ by an estimate with error at most $\Delta_n$. For $N$ free sites per copy, the maximum of the two absolute values changes by at most the largest individual error. Summing with weight $h^4/a$ over $74Na$ coordinates gives

$$
 |\widehat J_{\rm now}-J_{\rm now}|\le 74Nh^4\Delta_n.
$$

This tends to zero on a fixed window with $Nh^4$ bounded. The same bound controls the current covector error when the signs are available. A further lift needs the bound multiplied by its norm to vanish. Previous issues and changes of work still need their own controls.

[Run the inverse check](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md). Use the [pinned reader](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/receipts.py#L20-L75) with the `--receipts` replay above. This is a diagnostic on reproducible ranked replies, including failed trials. It assumes access to the indicated preparations. It gives the early holder no extra wire. Counting retrospective queries says nothing about the physical cost of adding a new measurement.

#### Can the first return be left unread?

**A conditional alternative.** Keep both paid passes, the calibrated charge above and the two versions open at each address. The initial issue before there is an old letter retains the original comparison of marks. On later issues remove the right to recover the old letter in the middle. The question at the end is whether the two commands to exchange letters in the **first** pass agreed. The commands are distinguishable by their actions on AB even when the actual letters being exchanged happen to agree.

In the [switch circuit](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#genuine-verification-of-prior-letter) the first command tests whether a designated pair $h_m$ reads BA. At the turn the circuit reverses $h_{1-B}$ when the check succeeds. The second command tests $h_m$ again. Here $B$ is the delivered bit. Thus the flag $D(x)$ for different commands on a signed input $x$ is one precisely when the switch is enabled, the check succeeds and $B\ne m$. Each wrong interior answer has such an input. Choose both pairs AB, present the version in question and fill the other positions correctly. The first exchange is then idle, so it cannot change the address of the error. Conversely every flag identifies a wrong interior answer.

After the second pass all words have returned. On separate trials the output labels after the final permutation identify every $x$. On the coherent trial write $\Omega=\sum_x\sqrt{\mu_x}|x\rangle$ for the same delivery, with all $\mu_x>0$ and total mass one. The early receipt $e$ involves no exchange. Comparing the commands on the signed inputs specifies two rates

$$
 0,\qquad r=\sum_x\mu_x D(x).
$$

Now require that these rates can be reproduced on $e,\Omega$ **with the answer about the origin retained**. This is a physical assumption about one apparatus, with no extra tag identifying the preparation. [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-still-be-asked-after-an-exact-answer) shows that even the best instrument retaining the exact origin answer incurs an absolute error of at least $p^2r$ on one of the two rates. Consequently $r=0$. Positive weights force every interior answer to be right. This recovers $H\le g$ for both signs at every free coordinate. Conversely the paired order with $H\le g$ always gives equal commands. The old receiver and the constant answer “no difference” then suffice.

Let $\epsilon$ be the sum of origin error probabilities, counting refusals, and $\delta$ the maximum error in the two rates. The [imperfect bound](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_QUESTION_RU.md) $p^2r\le2(\epsilon+\delta)$ allows both errors to tend to zero with the old question fixed. The masses of all continuations of an old name sum to its original mass. At a finite issue where no order works each order has an offending name of mass at least $\min_x\mu_x>0$. In contrast, always asking about the **newest** issue can miss every error. Already $d$ fresh pairs required to be AB or BA have total probability $(2p^3)^d$, which tends to zero. A reader always denying a discrepancy then appears accurate on arbitrary fields.

[The archived calculation with both errors and the full price](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_QUESTION_RU.md) keeps the heat difference zero even away from a solution since $V^2=1$. It uses $N_D=(n/8)^4$, hence a bound $18/\sqrt n$ in place of $9/(8\sqrt n)$ for the smaller window above. It gives the same gain formula and [both directions of the field test](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#reading-the-field-test-directly-from-the-record). If the holder may choose either question on its own, $V^2=1$ lets both individual tests succeed on wrong fields as well. The alternative has no separate acceptance in the [assembly](../02_REGISTRY/gr_assembly/VIEW.md).

### 03.27.5 Read the field equations before the return

There are two ways to compare the field predictions on an issued grid. One changes a single raw coordinate at a time and evaluates both signs as above. The other reconstructs the continuum tensors from the **unchanged** displacements already present halfway through the squares of [(Sk21–22)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#four-holder-record-structure). It needs neither a sampling law for the events nor a fit of the price.

**Which numbers to retain.** Work first with one mark $a$. Take axes $i<j$. From the same start follow $d$ along $i$ and then $ds$ along $j$, where $`s,d\in\{-1,1\}`$. For the translation column $D$ of that delivery read

$$
 q_{ij,s,d}=h^{-2}D^\top\eta D,\qquad
 p_{ij}^s=(q_{ij,s,1}+q_{ij,s,-1})/2.
$$

The sign matters. A zero reading on a null direction is useful. The return could erase it. The tests on the two marks are separate.

For a regular lift with $e,\ell_a$ varying by $O(h)$, scales bounded away from zero and $K=O(h)$, both linear blocks are $I+O(h)$. The first shift plus the transported second shift gives $D=dh(e_i+s e_j)+O(h^2)$, with $e_i$ the column at the start. Hence $p_{ij}^s=g_{ii}+g_{jj}+2s g_{ij}+O(h)$. Keep the six plus readings and the four minus readings on $01,02,12,03$. Put $`b_{ij}=(p^+_{ij}+p^-_{ij})/2`$ on those four pairs. Then

$$
 \begin{aligned}
 \widehat g_{00}&=(b_{01}+b_{02}-b_{12})/2,&
 \widehat g_{ii}&=b_{0i}-\widehat g_{00}\quad(i>0),\\
 \widehat g_{ij}&=(p^+_{ij}-\widehat g_{ii}-\widehat g_{jj})/2\quad(i<j).
 \end{aligned}
$$

Here $b_{ij}$ estimates $g_{ii}+g_{jj}$. The formulas invert the leading measurements on **all** symmetric matrices. The reconstruction preserves the stated $O(h)$ error since it is a fixed linear map. Fewer than ten scalar linear measurements leave a kernel even near a Lorentz metric, since its signature is open. Each of these ten uses the two reflected words for accuracy.

**Take derivatives on the same record.** Retain these readings and the two positive $\ell_a$ at the centre, the eight axial neighbours and the 24 corners in coordinate planes. These are the 33 possible starts in the full node stencil of [(Sk91)](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#local-reconciliation-after-full-turn). A difference routine can skip terms at a start when they cancel. Read the two legs of the indicated words there, including the ones the routine skips. The number of starts is unrelated to the multiplicity in the heat trace.

Use centred first and second differences with spacing $\rho$. For a mixed derivative use the four corner signs $+,-,-,+$ divided by $4\rho^2$. Construct the Levi-Civita connection and curvature by substituting these derivatives in the coordinate formulas. Use $`\Gamma_{abc}=g_{ad}\Gamma^d{}_{bc}=(g_{ab,c}+g_{ac,b}-g_{bc,a})/2`$ and $`\operatorname{Ric}_{bd}=g^{ac}R_{abcd}`$ with

$$
 \begin{aligned}
 R_{abcd}&=\tfrac12(g_{ad,bc}+g_{bc,ad}-g_{ac,bd}-g_{bd,ac})\\
 &\quad+\Gamma_{mad}\Gamma^m{}_{bc}-\Gamma_{mac}\Gamma^m{}_{bd},\\
 \nabla^2\Phi_a&=\ell_a^{-1}\nabla^2\ell_a-d\Phi_a\otimes d\Phi_a,
 \qquad d\Phi_a=\ell_a^{-1}d\ell_a.
 \end{aligned}
$$

This gives the full curvature, $J=\sum_a d\Phi_a\otimes d\Phi_a$, the ten components of $`E=G-3(J-\tfrac12g\,\operatorname{tr}_g J)`$ and both waves $b_a=\Box_g\Phi_a$ by rational operations. Here $G=\operatorname{Ric}-\tfrac12 g\operatorname{tr}_g\operatorname{Ric}$ and $\Box_g$ takes the metric trace of the covariant Hessian. The construction uses no field equation.

**When adjacent starts suffice.** Suppose $e,\ell$ are $C^4$, uniformly regular, and the variable on each positively oriented link is $hA$ at the edge midpoint for a $C^3$ field $A$. Allow uniform $O(h^4)$ errors in these issued variables and the normalized squared readings. This includes rounding at $h^6$. In the smooth formula, reversing both steps replaces $h$ by $-h$ in $D/h$ up to the overall direction sign. Indeed the sample points reverse and the signed Cayley arguments reverse with them. The average cancels both odd orders. Taylor expansion gives

$$
 \widehat g(x)=g(x)+h^2 P(x)+O(h^4),\qquad P\in C^2.
$$

The denominators of the two linear maps stay away from zero. The same expansion holds if the link has an additional smooth cubic term in $h$ at the midpoint. At $\rho=h$, two differences of $h^2P$ are $O(h^2)$ after division by the squared spacing. The arbitrary remainder contributes at most $O(h^2)$ too. Thus the curvature and both matter equations have error $O(h^2)$ on this lift. This is a consistency result, without an assumption of stationarity.

**When to separate the starts.** If only uniform errors $\epsilon_h\to0$ in the metric and scales are known, sample the same 33 positions with an integer stride $r_h$ between starts, $\rho=r_h h$, such that $\rho\to0$ and $\epsilon_h/\rho^2\to0$. The two-leg words themselves still use step $h$. For $C^4$ limits the error is $O(\rho^2+\epsilon_h/\rho^2)$, by the same difference formulas and continuity of inversion away from degeneracy. With $C^2$ limits the truncation term is $o(1)$. Without a rate take the grid limit at fixed spacing first.

For a sharp test, start flat and change just $\ell_0(0)$ from $1$ to $1+h^2$. Its centred gradient is zero. The four diagonal second differences are $-2h^2/\rho^2$. Contracting with $\eta$ multiplies the common second difference by $1-3=-2$. The recovered inverse metric tends to $\eta$, so the wave tends to $4$ at $\rho=h$ and to zero at $\rho=\sqrt h$. Uniform convergence alone cannot justify the adjacent formula.

**Where the comparison stops.** After (Sk40) and the common connection equation, on the oriented section $\det e>0$, the predicted densities for $W$ are, in matrix notation,

```math
 -|\det e|\,E_{\rm frame}\eta e^{-\top},\qquad
 3|\det e|\,b_a/\ell_a,\qquad
 E_{\rm frame}=e^{-\top}E e^{-1}.
```

Use $`\delta g=\delta e^\top\eta e+e^\top\eta\,\delta e`$ in the metric pairing $-\tfrac12\lvert\det e\rvert (g^{-1}E g^{-1}):\delta g$. The two terms coincide. The scale variation uses $\delta\Phi_a=\delta\ell_a/\ell_a$. The coframe at the centre translates a tensor into the sixteen price coordinates. It enters after reconstruction. [The archived replay](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py) compares the 16 coframe and two scale predictions with both signs, keeping 48 link and eight internal vector responses separate. Run `python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_delivery.py` at the linked revision.

In fact $y_a$ occurs at the inlet and is absent from both leg maps. On the flat patch with $K=0$, $\ell=1$, replacing the first internal vector $0$ by $(1,0,0,0)$ throughout the patch preserves **every** reading above. At $n=64,256,1024,4096$ the [integer control](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_delivery.py#L95-L113) changes exactly three link rows, numbered 22, 29 and 36 from zero. Both signed readings of row 22 are $n/4$ at the tested widths. The 56 equations are essential to the use of this independent calculation. [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) explains which component to check after reduction.

## 03.28 Least work to draw an answer

[Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-fresh-letters-reconstruct) asks whether the required frequencies can be produced in time. Here we minimize the mean work of drawing one new answer (`D0-GOLDEN-READOUT-SYMMETRIZATION-COST-001`). We charge 1 for a completed A and 2 for a completed B. Draw letters independently with probabilities $p=\varphi^{-1}$ and $p^2$, so a terminal word of cost $k$ carries mass $p^k$. Given the letters, the [optimal rule](#a-direct-rule-for-any-number-of-answers) is deterministic. Count refusals among the answers. The cost of carrying memory, transmitting an answer or maintaining the original process is separate.

### Earliest finish and least mean work

Request probabilities $2p^2$ and $p^3$. By cost 2 the only nonconstant cut consists of A and B, with masses $p,p^2$. At the first possible deadline for the request, 3, the first answer uses B and AA. The other uses AB. The mean cost is $2+p^3=1+2p$. Waiting until cost 4 on some trials allows A and BB for the first answer and BA for the other. This lowers the mean to $5-5p$. The coefficient pairs below are in the basis $1,p$.

```sh
python3 -B 04_CERTIFICATES/vp_golden_readout_symmetrization.py --masses 2 -2 -1 2 --by 3
python3 -B 04_CERTIFICATES/vp_golden_readout_symmetrization.py --masses 2 -2 -1 2
```

**Theorem.** For any finite probability list attainable by cost $D\ge2$, a least-mean-work tree exists with last cost at most $2D-2$. This bound is sharp for every $D$, even with two answers. Removing the deadline altogether and allowing almost sure termination gives the same minimum. A constant answer needs no letter. For laws with no finite deadline, the [rule without a deadline](#optimal-choices-with-finite-memory) also specifies when a finite machine is possible.

**Three improvements.** Write $I_k$ for the number of nodes at cost $k$ that continue and $a_{ik}$ for the number of leaves giving answer $i$. There is one slot at cost zero and $I_0$ at cost one. At cost $k\ge2$ the available slots number $I_{k-1}+I_{k-2}$. Thus $I_k+\sum_i a_{ik}=I_{k-1}+I_{k-2}$ there. Each split sends one child to each of the next two levels. Any nonnegative integer allocation satisfying the counts and initial slots works. The children of an internal node need no further information about its name. Moving one internal node to a later cost strictly reduces mean work, since each contributes $(p+2p^2)p^k$.

1. When $I_k>0$, merge two leaves of the same answer at costs $k+1,k+2$ into one at $k$ if possible. This removes one internal node at $k$.
2. When $I_{j-1}>0$, replace two leaves of the same answer at cost $j$ by one at $j-1$ and one at $j+2$. This uses $2p=1+p^3$ and moves one internal node from $j-1$ to $j$.
3. Suppose $I_{j-1}=0$ and there are three leaves of one answer at $j$. Then $I_{j-2}>0$ and at least one leaf exists at $j-1$. Split any such leaf into its two children with its own label. Replace the three leaves at $j$ by two of the same answer at $j-2,j+2$, using $3p^2=1+p^4$. Together the changes move one internal node from $j-2$ to $j$.

In move 3 the number of leaves at $j-1$ falls by one, exactly matching the loss of one slot when $I_{j-2}$ falls by one. The net change to $I_{j-1}$ is zero. All other internal counts outside the indicated moves are unchanged. Reallocate the names at each cost after a move. The number of leaves never increases. For a given number of leaves there are only finitely many full binary trees with these labels, so the improvements terminate. In particular $a_{ik}\le2$ after reduction.

**Bounding the last cost.** The case $D=2$ only needs a single split. For $D\ge3$ suppose a reduced tree ends at $K\ge2D-1$. For one answer or a union of answers use its leaf counts $a_k$ to set

$$
 S_{-1}=0,\qquad S_k=a_k-pS_{k-1}.
$$

Expand any earlier leaves with labels unchanged until each branch first reaches cost $D-1$ or more. At this cost-$`D`$ cut let the same mass use $u\le F_D$ slots of cost $D-1$ and $v\le F_{D-1}$ of cost $D$. Moving a cut forward sends $(u,v)$ to $(u+v,u)$ and multiplies $v-pu$ by $-p$. At cost $K$, the contribution of a leaf at $k$ to this difference is $(-p)^{K-k}$, starting from the second slot of its own cut. Thus the combined difference equals $S_K$. Irrationality of $p$ fixes both integer counts at any common cut of equal masses. Consequently

$$
 |S_K|=p^{K-D}|v-pu|\le\max(F_{D-1}p^{D-1},F_Dp^D)\le 2p^3 .
$$

The last estimate starts at indices 2 and 3. Each next $F_jp^j$ is a weighted average with weights $p,p^2$.

For a single answer in the reduced tree, $0\le a_k\le2$ gives $-2<S_k<2+2p$ by induction. If it occurs at $m\ge3$, misses $m-1$ and occurs at most once at $m-3$, then

$$
 S_m\ge 1-p^3 S_{m-3}>1-p^3(1+2p)=2p^3.
$$

Take a last leaf. We have $I_{K-2}>0$ and $I_{K-1}=I_K=0$. Its answer cannot occur at $K-1$ by move 1. The estimate forces a double occurrence at $K-3$, hence $I_{K-4}=0$ by move 2. Since $I_{K-2}\le I_{K-3}+I_{K-4}$ and $I_{K-3}\le I_{K-4}+I_{K-5}$, both $I_{K-3}$ and $I_{K-5}$ are positive.

There are therefore at least two leaves at $K-1$, with distinct answers by move 2. Neither answer occurs at $K$ or $K-2$ by move 1, and each occurs at most once at $K-4$. Both have $S_{K-1}>2p^3$. Their union has $S_K<-4p^4<-2p^3$, contradicting the same cut bound. [Lean](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L585-L658) checks this implication for $D\ge3$ from the integer cut, slot counts and the three local restrictions (`GoldenAddress.deadline_bound`).

**An unbounded wait cannot improve the mean.** Let $W$ be the work of a rule with finite mean. Keep all decisions of cost below $k\ge D$. Both the target and the mass already allocated to an answer fit the cut at costs $k,k+1$. Their difference $r$ belongs to $\mathbb Z[p]$. Its conjugate under $p\mapsto-\varphi$ satisfies $|r'|\le2\varphi^{2k}$, since each of the two original conjugates has magnitude at most $\max(F_{k+1}\varphi^k,F_k\varphi^{k+1})\le\varphi^{2k}$. For $r>0$ the nonzero integer norm gives $r\ge p^{2k}/2$. Thus $r/p^{2k+2}$ exceeds one and its conjugate has magnitude below one. For $z=r/p^{2k+2}=a+bp$ this gives $b=(z-z')/\sqrt5>0$ and $a=(\varphi z+pz')/\sqrt5>0$. Both are integers since $p^{-1}=1+p$. Zero remainders take no slots.

Extend the undecided branches to the cut at costs $2k+2,2k+3$. The resulting counts match the remainders in total, so allocate them as in Book 01. Additional expected work is at most $(2k+3)\Pr(W\ge k)$, which tends to zero since $`k\Pr(W\ge k)\le\mathbb E[W\,\mathbf1_{W\ge k}]\to0`$. Every finite replacement can already be reduced to the stated bound. The finite minimum therefore applies even with no time limit.

**Why the bound is sharp.** First ignore the tree and expand each answer separately in powers of $p$. Combine adjacent exponents and replace equal ones by the pair in move 2. Each change strictly lowers the mean for that answer. The sorted list decreases lexicographically at fixed length, and merging shortens it. This gives the unique finite expansion with no repeated or consecutive exponents. Indeed the terms strictly beyond $j$ sum to less than $p^{j+1}/(1-p^2)=p^j$ by the finite geometric series, so the largest fitting mass must be taken first. Whenever the resulting leaves fit a tree they give the minimum.

Take the two cut masses $U_D=F_Dp^{D-1}$ and $V_D=F_{D-1}p^D$. For $D\ge3$ they cannot finish one unit earlier, since the inverse cut map sends $(F_D,0)$ to $(0,F_D)$ but $(0,F_{D-1})$ to $(F_{D-1},-F_{D-1})$. Start with $U_2=p,V_2=p^2$. At the next stage A gives the first answer, while B runs the previous rule with the answers interchanged. This realizes $U_D=p+p^2V_{D-1}$ and $V_D=p^2U_{D-1}$. For each answer the exponents are distinct and nonconsecutive. The last word is $D-1$ consecutive B's. Any finite optimum must keep its cost $2D-2$.

### A direct rule for two answers

For a nonconstant law let $D$ be its earliest feasible deadline, found by [advancing the two counts](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L246-L259) until both are nonnegative for every label. Reject a smaller deadline. Let $H$ be the smaller of the allowed deadline and $2D-2$, using $2D-2$ if no limit was set. At cost $k$ with $m=H-k\ge2$ units left, a leaf uses

$$
 f_m=(F_m,F_{m-1})
$$

slots of the final cut at costs $H-1,H$. Express all remaining masses in this same pair of units. For each answer separately take one leaf whenever its remaining pair covers $f_m$ coordinate by coordinate, then subtract the pair. At $H-1,H$ use exactly the remaining counts.

**Why this is optimal for one answer.** Ignore the other labels for now. Combining adjacent exponents and replacing duplicates at $k\le H-2$ as in move 2 strictly reduce the bill for the label while keeping the deadline. At a minimum there are no consecutive exponents and only the last two costs can have repetitions.

If there is no leaf at $k$, the later leaves cannot cover $f_m$. Indeed, when $H-1$ is unused the first count is a sum of nonconsecutive Fibonacci numbers from indices $2,\ldots,m-1$, at most $F_m-1$ by induction. If $H-1$ is used, neither $H-2$ nor $H$ is used. The second count is then at most $F_{m-1}-1$ by the same argument. This forces the rule at each step.

**Why two answers fit together.** There is no competition for two or more slots, and zero slots leave zero mass. With just one slot now, $I_{k-1}\le1$ so at most one more is already headed to the next level. Put $f_1=(1,0)$ for the penultimate level. The total remaining pair is at most $f_m+f_{m-1}$, strictly below $2f_m$ in at least one coordinate. Thus the two answers cannot both request that single slot. At the last two levels the cut totals agree. Computing all counts takes a single pass in $H$, before writing out the words.

**The whole tradeoff in the sharp example.** For $U_D,V_D$ the first deadline $D$ forces all leaves to the last two levels, since each answer has just one nonzero coordinate there. With $j$ extra units, stop on A during the first $j$ stages and carry the two interchanged answers forward on B. The direct rule takes each such A as soon as it fits. What remains is the first deadline for $D-j$. For $0\le j\le D-2$ the minimum at cost limit $D+j$ is therefore

```math
 W_{D,j}=(p+2p^2)\sum_{r=0}^{j-1}p^{2r}
 + p^{2j}(D-j-1+V_{D-j}).
```

**Three answers can conflict.** At limit 8 give two answers $p^3+p^5$ each and the third $p^3+p^5+p^8$. Individual optima require three leaves at cost 5 after taking all three leaves of cost 3. The full cost-3 cut has three cost-3 words and two cost-4 overshoots. After stopping at 3, only the latter two can send A children to cost 5. The third answer can instead use $p^3+2p^6$ since $1+p^3=2p$. The joint minimum is $21-28p$.

### A direct rule for any number of answers

The [program](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L261-L316) can resolve all conflicts in one pass over the levels. It needs only two integers per remaining answer and the counts of slots at the next two levels. We assume a nonconstant list. Use the same final cut $H$ as above. Write $v_k=f_{H-k}$ for $k\le H-2$, $v_{H-1}=(1,0)$ and $v_H=(0,1)$. A leaf of cost $k$ uses $v_k=v_{k+1}+v_{k+2}$ before the last two levels. A pair **covers** another if both its coordinates suffice.

At cost $k$ let $x$ slots be available now and $y$ already headed to $k+1$. Start with $(1,0)$.

1. Request as many copies of $v_k$ per answer as its remaining pair covers. If there is room, grant all requests.
2. In a conflict each request is for just one copy. For each candidate subtract $v_k$ provisionally and call the remainder $r$. **Defer** the excess requests with the largest $P_{k+1}(r)$, breaking ties arbitrarily.
3. Debit only the copies granted. If $s$ slots remain, split all of them. Continue with $(s+y,s)$. At $H-1,H$ the two remaining counts per answer specify the leaves exactly.

The following score compares pairs. Use $P_j(r)=0$ for $j\ge H-1$. Otherwise use

$$
 P_j(r)=
 \begin{cases}
  2^{H-j}-P_{j+1}(r-v_{j+2}) & r\text{ covers }v_{j+2},\\
  P_{j+2}(r) & \text{otherwise}.
 \end{cases}
$$

The power of two just implements an ordering. Induction gives $0\le P_j\le2^{H-j}$. Passing scores at least $2^{H-j-1}$ and failing at most $2^{H-j-2}$. When both pass, subtract and reverse the comparison. When both fail, skip a level. In the three-answer example at $k=5$, the remainders are $0,0,v_8$. Only the third passes at $j=6$. Deferring it lets two cost-6 words cover $p^5+p^8$. The optimum finishes at 6 even though 8 was allowed.

```sh
python3 -B 04_CERTIFICATES/vp_golden_readout_symmetrization.py --masses -4 7 -4 7 9 -14 --by 8 --counts
```

**Proof.** We compare continuations after the same fixed earlier decisions. A forest of $x$ current and $y$ incoming slots has total pair $xv_k+yv_{k+1}$. Nonnegative requests summing to that pair always fit by expanding to the final cut. One can also reserve a specified leaf and optimize on the remaining slots. The work still to pay is $\mu\sum I_j p^j$, where $\mu=p+2p^2$.

**Taking one unit out of later words.** Suppose words of a single answer at costs $s$ or later cover $v_s$ in total. Assume there are at most two of this answer at each cost strictly between $s$ and $H-1$. We can rewrite these words as one at $s$ and the remainder. Before repairing any negative internal counts, this costs at most one extra internal node, at some level strictly after $s$. If there was no word at $s$, it saves one internal node at $s$.

Here are the details. Set aside an existing word at $s$ if possible. Otherwise insert one and put $e_{s-1}=0,e_s=-1$ for the changes in internal counts. At each subsequent level $t$ we owe $d=-e_{t-1}-e_{t-2}$ words. If we remove $a$ words there, counting an addition as negative removal, the slot equation gives $e_t=a-d$.

* At $d=0$ the debt is clear. When at most $d$ words are present, remove them all and continue with $e_t\le0$.
* An excess before $H-1$ requires $d=1$ and two words. If $e_{t-1}=0$, remove just one and finish. Otherwise $e_{t-1}=-1$. Remove both, so $e_t=1$, keep level $t+1$ unchanged and add one word at $t+2$. Then $e_{t+1}=e_{t+2}=0$ and the bill is settled.
* On reaching the final cut, the remaining debts are exactly $-e_{H-2}-e_{H-3}$ and $-e_{H-2}$ in its two coordinates. Each withdrawal has subtracted the same pair from available words and outstanding debt. The assumed componentwise coverage therefore pays both. If $s$ itself is on the final cut, coverage already gives a word there.

Every rewrite preserves the answer's mass by the slot equation. After combining changes, repair negative internal counts from left to right. At a deficit of $b$ there are at least $b$ leaves. Split that many, keeping both children under the old label. This raises only the deficient count to zero and never passes $H$, since the last two internal counts are unchanged at zero.

**No affordable request is left beside a split.** In an optimum with $I_k>0$, at most two words of any one label occur at each cost $k<t\le H-2$. At $t=k+1$ use improvement 2 above. At later levels use 2 or 3. These changes leave the earlier fixed decisions intact. If another copy of $v_k$ were affordable from the remaining words of a label, take it out as just proved. Repair preserves the saving at $k$ and costs at most one later internal node. This strictly reduces work.

Consequently if $y=0$ the optimum satisfies every request, since the total pair is $xv_k$. In particular this happens immediately after a level with no splits. If $y>0$ in the original pass, a split at $k-1$ means no remaining label covers $v_{k-1}$. As $2v_k$ covers $v_{k-1}$ for $k\le H-2$, each request is for one copy at most. After a provisional debit its remainder cannot cover $v_{k+1}$ either, since $v_k+v_{k+1}=v_{k-1}$.

**Which label should get an extra unit?** At level $j$, take two base requests $r,t$ that each fail to cover $v_j$. Add a single $v_{j+1}$ to one of them. All other requests and all slots stay fixed. Giving the unit to the higher score $P_j$ permits at least as low a minimum. We prove this backwards, starting with the forced final counts. In the comparison below start with an optimum giving the unit to the other label.

* **Only $r$ covers $v_{j+2}$.** Neither $r$ nor $t+v_{j+1}$ can take a leaf at $j$. If $I_j=0$, the latter takes a leaf at $j+1$. Give it to $r$ instead. If $I_j>0$, take out a unit $v_{j+1}$ from the second label and $v_{j+2}$ from the first. The first has no leaf at $j+1$ since $r$ cannot cover $v_j$. Replace the two units by one leaf at $j$ for the first label. This saves one split at $j$ and costs at most one extra split per withdrawal. The possible charges after division by $\mu$ satisfy $p^{j+2}+p^{j+3}<p^j$. Repair as above.
* **Both cover $v_{j+2}$.** Only the recipient can take a leaf at $j$. If it does not, $I_j=0$ and its extra unit can be transferred at $j+1$. If it does, switch the leaf to the new recipient. The base requests at $j+1$ become $r-v_{j+2},t-v_{j+2}$, each missing $v_{j+1}$. The extra $v_{j+2}$ now goes to the other label. Hence the reversed comparison at $j+1$.
* **Neither covers $v_{j+2}$.** Both labels skip $j$. Transfer the extra unit directly if the recipient takes a leaf at $j+1$. Otherwise $I_{j+1}=0$ and the recipient must take a leaf at $j+2$. Reserve that slot for whichever label gets the unit. On the remaining slots the same bases $r,t$ compete for $v_{j+3}$ at level $j+2$. This is exactly the comparison two levels later. If $j+1$ was already on the final cut the direct transfer was forced.

Finally, a conflict at $k$ uses every current slot. There are no splits there, so no incoming slots beyond $k+1$ from this row. Each deferred request can cover $v_{k+1}$ and gets at least one leaf at $k+1$. Compare deferring either of two candidates. Reserve one such leaf for the deferred one. Their two provisional remainders now compete for $v_{k+2}$ at $j=k+1$. The comparison proves the stated order. Pairwise exchanges implement the entire row without raising the optimum. Induction over the rows proves optimality for any number of answers.

For $L$ labels this takes $O(LH(H+\log L))$ integer operations, including all comparisons. Each row evaluates at most $L$ scores in $O(H)$ operations each and orders the candidates in $O(L\log L)$ comparisons. The bit cost also depends on the sizes of the integers. The counts give a complete construction up to the assignment of names within each level. Listing the actual words can take exponentially more space. The option `--counts` returns the counts and exact mean without writing out the words.

### Optimal choices with finite memory

A fixed deadline and a finite number of states impose different limits. Use a deterministic initial state, independent letters as above and no outside source of randomness. For a finite list of answers the following statements hold.

* A bounded deadline suffices exactly for probabilities in $\mathbb Z[p]$ by [Book 01 §01.25](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-fresh-letters-reconstruct).
* A finite machine terminating almost surely suffices exactly for probabilities in $\mathbb Q(p)$. In this case **a finite machine attains the minimum mean work among all stopping rules**. Its work also lies in $\mathbb Q(p)$.
* With exact real comparisons the minimum exists for every probability list. This last assertion gives no algorithm for reading an unspecified real input.

The input bias is fixed here. For the distinct question of which output probabilities a single finite machine can produce as functions of an unknown input bias, see [Mossel and Peres](https://arxiv.org/abs/math/0304143).

**Rule.** Replace each final pair $v_j$ in the [exchange rule](#a-direct-rule-for-any-number-of-answers) by the scalar $p^j$. At cost $k$ divide the unpaid probabilities by $p^k$ to get $z_i$. Request $\lfloor z_i\rfloor$ slots for answer $i$. After granting $a_i$ update $z_i$ to $(z_i-a_i)/p$. Before allocation $\sum_i z_i=x+py$. The slot update is still $(x,y)\mapsto(s+y,s)$ where $s=x-\sum_i a_i$.

A conflict requires $y>0$. At the preceding split every unpaid balance was less than one unit, so $1\le z_i<1/p$ for each requester. To choose whom to defer, compare the two provisional remainders $w=(z_i-1)/p$ in $[0,1)$. The test is $w\ge p^2$. Passing beats failing. If both pass use $(w-p^2)/p$ and reverse the order. If both fail use $w/p^2$ and keep the order. Equal inputs tie. Unequal inputs separate in finite time because their distance increases by at least $1/p$ at every common test while both stay in $[0,1)$.

**Why it ends.** If a split is needed, each answer has less than one current unit left. Hence $I_k+p I_{k-1}<L$ at such a level and $I_k\le L-1$ always. The unresolved probability after level $k$, counting continuing nodes at $k$ and the B children still due from $k-1$, is $p^k(I_k+p I_{k-1})$. Its geometric bound proves termination with finite mean.

**Why it is optimal.** An optimum exists. Take trees approaching the infimum and select a subsequence stabilizing at every finite level, by successive extraction over the finite choices. The rule just constructed has finite mean. Bounded mean bills along the sequence imply that the probability still undecided beyond cost $k$ is uniformly $O(1/k)$. All label masses pass to the limit. Every partial bill is bounded by the limiting mean. Their supremum gives the optimum.

The exchange proof applies to this optimum with two details checked. First, if the withdrawal debt never clears, every later word of that label was removed. Each partial sum removed is at most $p^s$ by the outstanding nonnegative debt. Coverage forces equality in the limit. Repair negative counts as before. Even infinitely many repairs lose no mass. The resulting internal counts are bounded above by the original counts plus at most one increase per withdrawal. Thus $p^k I_k$ tends to zero by summability. Any finite set of repaired leaves has at most its label’s prescribed mass. Since no mass is left unresolved in the limit, the label totals still sum to one. Second, the comparison of two unequal remainders ends at the first different test, where the one-sided exchange applies. For equal remainders the two suffixes can exchange names. Hence every finite initial portion of the rule agrees with some optimum. This proves optimality of the whole rule.

**Why finite memory suffices.** For inputs in $\mathbb Q(p)$ write $z_i=(u_i+v_i p)/d$ with integer coefficients and a common positive denominator. Since $1/p=1+p$, granting $a_i$ maps $(u_i,v_i)$ to $(u_i-a_i d+v_i,u_i-a_i d)$ with the same denominator. Just after a level with splits, the updated $z_i<1/p$. In a conflict the previous level had a split, so an unserved request leaves $z_i<1/p^2$ at the next level. This bound therefore holds throughout and at most two copies of a label are granted per level. Under $p\mapsto-\varphi$ the update gives $|(z_i')_{\rm next}|\le p(|z_i'|+2)$. Both real values stay bounded, hence so do the integers $u_i,v_i$. The slot counts are bounded too. With a fixed tie order the rows end or repeat.

To execute the rows, remember the row and position of the current word. Assign stopping labels first in their listed order. Of the continuing slots, number the current one $i$ starting at zero. A moves to position $y+i$ in the next row. B moves to position $i$ two rows ahead. This puts earlier arrivals by B first. Take row numbers around the repeating block where needed. The [integer implementation](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L347-L415) stores $(x,y)$ and the unpaid balances to detect a repeated row. If repetition starts at $b$ with period $t$, its contribution to the mean is $\mu\sum_{j=b}^{b+t-1} I_jp^j/(1-p^t)$.

Conversely, for a finite machine remove unreachable states. Almost sure termination from the initial state gives a positive-probability path to an answer from every reachable state. Thus a fixed finite number of letters gives a common positive lower bound on the chance of termination. The transient matrix $T$ has $T^n\to0$. Solving with $I-T$ gives the absorption probabilities over $\mathbb Q(p)$.

**Three equally likely answers cost more than four.** In the table a centred dot separates labels. Each list gives the costs of its stopping words in one block. One word at the period restarts the rule.

| Answers | Costs per label | Period | Minimum mean |
|---:|---|---:|---:|
| 2 | 2 · 2 | 3 | $2+3p/2$ |
| 3 | 3, 6, 7 · 3, 5 · 3, 5 | 8 | $2+3p$ |
| 4 | 4, 5 · 3 · 3 · 3 | 6 | $2+11p/4$ |

For four labels $p^4+p^5=p^3$ and $4p^3+p^6=1$. Repetition gives $p^3/(1-p^6)=1/4$ per answer. The extra answer lowers the mean by $p/4$ even though the entropy rises. Here work pays only for the fresh letters.

```sh
python3 -B 04_CERTIFICATES/vp_golden_readout_symmetrization.py --repeat 1/3 0 1/3 0 1/3 0
```

**Independent lower check.** For each uniform law [the checker](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L589-L664) tries every feasible row, remembering only the cheapest bill for identical remaining tasks up to relabeling. In at most 5, 10 and 8 levels respectively each alternative either pays the proposed minimum $W$ already or returns to the initial task at cost level $j>0$ having paid at least $(1-p^j)W$. If the infimum were $V<W$, all these alternatives would cost at least $V+(1-p)(W-V)>V$, a contradiction. This check uses no priority comparisons.

### Minimum work with several words per answer

For a finite list of masses $p^k$ with nonnegative integer exponents and sum one, we can compute the minimum directly, without searching among trees.

**Example.** Four answers of mass $p^3$ and one of mass $p^6$ exhaust the unit mass. Only AAA, AB and BA have cost 3. Give the fourth answer the two words AAB and BBA, and the fifth BBB. This tree pays exactly $(p+2p^2)p^3$ more than the average of the requested exponents. The exact mean is $14-17p$. The following command returns these words and the two integer coefficients of the mean in the basis $1,p$.

```sh
python3 -B 04_CERTIFICATES/vp_golden_readout_symmetrization.py --costs 3 3 3 3 6
```

**Calculation.** Let $c_k$ answers request mass $p^k$. Define signed counts $b_k$ by

$$
 b_{-1}=0,\qquad b_0=1-c_0,\qquad b_k=b_{k-1}+b_{k-2}-c_k\quad(k\ge1).
$$

For a whole word per answer, $b_k$ is the number of internal nodes at cost $k$ after allocating the leaves. Such a tree exists exactly when every $b_k$ is nonnegative. The [prefix capacity calculation](../02_REGISTRY/research/A4D_JONES34_GOLDEN_PAID_PRECISION_AND_INPUT_SCREENING_2026_10_22.md#1-exact-golden-kraft--fano-34-chart-paid-capacity-theorem) calls these letters F and R. [Golin and Rote, §§I–II](https://cse.hkust.edu.hk/~golin/pubs/Huffman2.pdf#page=2) treat prefix codes with unequal letter costs and one codeword per symbol. We allow several terminal words per answer. Even a negative schedule has finite support, since $1-\sum c_k t^k$ vanishes at $p$ and is divisible over the integers by its primitive quadratic $1-t-t^2$.

Write $v_+=\max(v,0)$ and $\mu=p+2p^2$. The least expected work, allowing arbitrary groups of words, is

$$
 W_{\min}=\mu\sum_{k\ge0}(b_k)_+p^k
 =\sum_{k\ge0} k c_k p^k +\mu\sum_{k\ge0}(-b_k)_+p^k .
$$

An internal node of cost $k$ requires another letter with probability $p^k$. The second equality follows by differentiating $1-\sum c_k t^k=(1-t-t^2)\sum b_k t^k$ at $p$. To attain the minimum, visit costs in order. When a count is negative, replace exactly $-b_k$ requests of cost $k$ by two of costs $k+1,k+2$ carrying the same label. The earlier counts have already been repaired, so there are enough requests. Each replacement raises only $b_k$ by one. Allocate the resulting leaves in order. The constant law uses the empty word. Otherwise, if the largest requested exponent is $K$, the polynomial quotient has degree at most $K-2$. The tree also achieves the earliest possible deadline $K$, since a word for the smallest mass costs at least $K$.

**A quick check before allocating levels.** For $L$ positive answers we must have $K\le2(L-1)$. Here is an induction on $L$. A single answer has cost zero. For $L>1$ all exponents are positive. Until there is an adjacent pair, replace equal exponents $(k,k)$ by $(k-1,k+2)$, which preserves the sum and cannot reduce its largest exponent. The sorted list decreases lexicographically, so the process terminates. Distinct nonadjacent exponents would give a total at most $\sum_{j=0}^{L-1}p^{2j+1}<1$. Hence we can merge an adjacent pair $(k,k+1)$ into $k-1$, losing at most two from the largest exponent. Induction gives the bound. Repeatedly splitting the last word attains it.

**Why arbitrary regrouping cannot improve it.** For any normalized counts the undelivered mass at a cut is
$1-\sum_{j\le k}c_jp^j=p^k(b_k+p b_{k-1})\ge0$.
Thus no two levels in the set $`H=\{k:b_k<0\}`$ are consecutive. For each label $i$ of requested exponent $j$, take all the words assigned to it in a competing tree. Their costs are at least $j$. Subtract $j$ from them to obtain a normalized list. Form its signed counts as above, then shift them up by $j$, padding with zeros. Denote this sequence by $e_{ik}$. The competing tree has internal counts

$$
 I_k=b_k+\sum_i e_{ik}\ge0 .
$$

This follows by adding the shifted count identities for the labels. For an infinite stopping tree use the identities coefficient by coefficient, since only finitely many words can occur through each cost. For one label suppress $i$. Its $e_k$ satisfies the same cut inequality. Whenever $e_k<0$, integrality gives $e_{k-1}+e_k\ge1$. Outside the starting level $j$ each $e_k$ is at most the sum of the two preceding counts. At $j$ it is at most one.

Omit the levels in $H$ and put $S_k=\sum_{t\le k,\ t\notin H} e_t$. Inductively $S_k\ge0$ and $e_k\le S_k+1$, with zeros before the start.

* At a retained level any negative $e_k$ is paid for by $S_{k-1}\ge e_{k-1}-1\ge-e_k$. The new upper bound follows from $S_{k-1}\ge0$.
* At an omitted level the preceding level was retained. Hence $e_k\le e_{k-2}+e_{k-1}\le S_{k-2}+1+e_{k-1}=S_k+1$, with the starting bound used at $j$.

Summing over the labels gives $\sum_{k\le m} I_k\ge\sum_{k\le m}(b_k)_+$ for **every** $m$. On omitted levels only $I_k\ge0$ is needed. Summation by parts preserves the bound for any decreasing nonnegative weights, in particular $\mu p^k$. [Lean](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L199-L277) verifies the inequalities from the cut and count conditions (`split_masked_sum`, `address_prefix_minimum` and `address_weighted_minimum`). The [independent finite check](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L452-L501) generates trees from the root and label allocations separately through cost 8. It compares 127,807 feasible pairs of count lists, including all 695 requested lists.

### The work of choosing a question

Consider the [single final test in Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#can-three-messages-be-enough). Start from any of four bit pairs. Letter $a$ flips the first bit and $b$ the second. The holder asks whether both bits are set at the end. The writer sends one exact message before learning the word. Hold the input, test, moves and decoder access fixed. Vary the public promise about the word.

A word containing $i$ letters $a$ and $j$ letters $b$ singles out the initial pair $((1-i)\bmod 2,(1-j)\bmod 2)$. Take $k$ distinct such pairs over the allowed words. Each addressed pair has its own answer row. All unaddressed pairs have the same zero row. Thus the exact message count is $\min(4,k+1)$.

**Exact work.** Charge fixed positive amounts $\alpha,\beta$. Require total work **equal** to a known attainable $t$. Permit every word with this total. If $\alpha i+\beta j=t$ has one nonnegative integer solution, two messages suffice and are necessary. With two or more solutions the minimum is three.

Indeed any three solutions are collinear. Their determinant of differences vanishes modulo two. In the binary plane any three distinct points are noncollinear, so at most two parities occur. If two different solutions have the same parity, their midpoint is another integer solution. Repeat on a shorter segment until the endpoints differ modulo two. This proves the exact count even for real charges. With unit charges every positive fixed length gives three. At prices one and two, every integer work total from two on gives three.

**A deadline.** At prices one for $a$ and two for $b$, if all words of work at most two are possible, the empty word and the two single letters already require four messages. Even without the empty word, take the complete cut $aa,ab,b$ at deadline three from [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-fresh-letters-reconstruct). The three target pairs are distinct. At exact work three the words $aaa,ab,ba$ have only two targets.

More generally, take the leaves of any finite full binary tree with at least one split. Two siblings of maximal word length address distinct pairs of the same parity of bit sum. The parity of the bit sum equals the word length modulo two. If all leaf lengths have the same parity, there are just two targets and three messages suffice. Otherwise a third target occurs, forcing four. This test needs no probabilities.

**Least mean work to make four messages necessary.** Now generate the request by drawing independent letters with probabilities $p,p^2$ and letter costs one and two. Require exact success on every leaf. Count only the work of drawing the word. Let $\mu=p+2p^2$. The following two trees attain the lower bounds.

| Words | Last cost | Mean work |
|---|---:|---:|
| $aa,ab,b$ | 3 | $\mu(1+p)=\sqrt5$ |
| $a,ba,bb$ | 4 | $\mu(1+p^2)=5p^2$ |

The first split costs $\mu$ in expectation and leaves only two targets. At least one child must split again, costing another $\mu$ times its probability. At deadline three splitting $b$ would require $bb$ of cost four, so one must split $a$. At any later integer deadline splitting that less probable child attains the unrestricted minimum. [Lean](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L670-L677) verifies the count for arbitrary menus, [exact work](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L780-L812) and the [two attained bounds](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L893-L925) (`menu_minimum`, `exact_work`, `price_of_four`, `attained`). The four-state task uses independent letters to choose the question. Sending the message, retaining the old name and executing the requested physical moves may carry separate costs.

### How many readings identify the law?

In the [four readings of Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#can-a-single-record-identify-the-operations) each terminal question uses a fresh copy of the same preparation. The detector is fixed and initially uncalibrated. Assume only a group of at most eight transformations. Identify the group up to isomorphism. Require a test that never accepts a nonquaternion law and always accepts the reference moves $i,j$ with any detector that separates the signs of each role. Charge one for $a$ and two for $b$. Impose a deadline **per word**, and count one reading per word. Intermediate bits are unavailable here.

| Deadline | Fewest terminal readings for this test | Words |
|---:|---:|---|
| At most 3 | Impossible | None |
| 4 | 5 | empty, $aa,bb,ab,ba$ |
| 5 or more | 4 | $a,aaa,abb,bab$ |

At deadline four require $aa,bb$ each to change the initial bit and $ab,ba$ to differ. At deadline five require the four bits in the listed order to be $(s,1-s,1-s,s)$ for either value of $s$. Compare the first with the second and third to exclude $a^2=1$ and $b^2=1$. The third and fourth exclude commutation. Both schedules therefore meet the group criterion in Book 01. [The four-word theorem](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean#L260-L273) checks the second schedule directly. A constant detector cannot identify any law.

**Lower bound.** It suffices to keep the two specified commands and consider eight admissible group laws. Use two bits $i,j$ for the role and one bit $s$ for the sign. Add the roles modulo two. To the sum of the signs of two factors with roles $(i,j),(k,l)$ add

$$
 uik+vjl+w jk,\qquad (u,v,w)\in\mathbb F_2^3.
$$

Bilinearity gives associativity, the zero triple is the identity and the square of every element is central of order at most two. Take $a,b$ on the first and second axes with sign zero. Their square signs are $u,v$ and their order difference is $w$. With $(u,v,w)=(1,1,1)$ the two generators have the same nontrivial square and fail to commute, giving $Q_8$. The others commute or have an involution on one of these axes independent of the central sign.

Read the sign with an unknown offset on each final role. This permits all sixteen detectors separating every sign pair. For a fixed word the role depends only on the two parities. Its sign is linear in $(u,v,w)$. The first reading on any role can be matched by choosing its offset. Each later reading of that role supplies at most one independent equation. With $m$ readings on $r$ distinct roles there are at most $m-r$ independent equations for the three coefficients. Thus fewer than four readings leave a rival even if the observer chooses the next word adaptively. Match the replies on the observed branch, and the choices agree too.

Four readings must all land on one role. To see $v$ one needs two occurrences of $b$. At cost four the only such word is $bb$. Its role is zero. No word of cost at most four ending on that role contains both letters, so $w$ stays hidden. Below four even $v$ is invisible. The [finite check](../04_CERTIFICATES/vp_q8_dedekind_minimality.py#L145-L180) tests the two schedules on the reference law and its seven rivals. These costs do not apply to the uninterrupted record, where each command also leaves an intermediate reading.

## 03.29 Comparing the proposed actions

**How to tell the terms apart.** A variation of the step or projection
can change the leakage operator $F_N$. With the prescribed loop weights
the proposed functional is $S_{\rm fb}=-\log\det(I-zF_N)$, on the
[domain of §03.0](#030-active-actionvariation-layer). Unitarity gives the leakage identity in
[Book 00 §00.16](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0016-active-entry-contract). The logarithm and weights require their own argument.

The squares in [§§03.5](#035-internal-action-gauge)–[03.7](#037-boundary-curvature-and-interaction-information-cell) test the gauge constraints, calibration and
boundary data already supplied. For real residuals $r_i$, the first
variation of $\sum_i r_i^2$ is $2\sum_i r_i\delta r_i$. It vanishes
at every common zero. This test alone cannot select between such zeros
or determine the physical price away from them.

The polynomial $J_{\rm scene}$ tests the specified capacities (Book 01 [§01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph)).
To identify a sum of such penalties with a physical action one must derive the
coefficients, check cross terms and count each cost once. Test any
proposed identity on the same histories and all independent variations.

**Three checks on a proposed identification.** The
[finite calculations](../04_CERTIFICATES/vp_track3_endogenous_action_unification.py)
keep the inputs visible.

1. Set $p=\varphi^{-1}$ using the two weights and normalization in
   [Book 00 §00.3](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003-admissible-measurement-skeleton). [Repeat the test at doubled costs](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0019-independent-verification).
   On a finite complete cut of the resulting binary prefix tree, the weights
   $p^{\sum C_i}$ sum to one. This follows by splitting each parent into
   $p$ and $p^2$ times its weight. A factor
   $p^{\sum C_i-(I_N-I_0)}$ is one if every information increment equals
   the corresponding step cost. The [history score](#0330a-work-and-information-along-a-history) instead subtracts
   $\sum_{i=0}^N I_i$. Endpoint gain and that sum can differ. A one-step
   history with $I_0=1$ and $I_1=2$ gives 1 and 3. In the [actual two-step word AA](../04_CERTIFICATES/vp_track3_endogenous_action_unification.py#L187-L243), $C=(1,1)$ and $I=(0,1,2)$ give endpoint gain 2, total information 3 and $S=-1$. The tested exponential factor is 1, whereas $p^S=1/p$.
2. Split the first port as in [§03.26](#0326-golden-tick-gate), multiply the second component by $\sigma=\pm1$ and recombine with $U_\varphi^{-1}$. The first amplitude $p+\sigma p^2$ gives the two pairs of
   weights $(1,0)$ and $(p^6,4p^3)$. Retaining an orthogonal mark for each arm and tracing it out gives
   [$`(p^2+p^4,2p^3)`$ for either sign](../04_CERTIFICATES/vp_track3_endogenous_action_unification.py#L250-L287). The two diagonal input weights $p,p^2$ are independent of $\sigma$.
   Recombination then adds the two contributions to each output without a cross term.
3. Similarity $\Delta'=V\Delta V^{-1}$ preserves the traces of all
   finite powers. The determinant functional has variation
   $`\delta J=z\,\mathrm{Tr}((I-zF_N)^{-1}\delta F_N)`$ at fixed $z$,
   where $I-zF_N$ is invertible and the logarithm is defined. A
   similarity of $\Delta$ alone places no constraint on $\delta F_N$.
   A comparison of the full responses requires their common dependence
   on the physical data.

These checks leave the application of the complete cost and information
law to a given physical task to be justified.

**Evidence for [§03.25](#0325-cvft-master-bootstrap-action).** The [split](../03_FORMALIZATION/D0/Dynamics/InternalFeedbackResolvent.lean#L36-L45) gives a positive slot count. Lean also checks [list length](../03_FORMALIZATION/D0/Cosmology/FeedbackPartitionFunction.lean#L16-L31) and combines supplied conditions on the [source](../03_FORMALIZATION/D0/Cosmology/FeedbackPartitionFunction.lean#L38-L45) and [pressure](../03_FORMALIZATION/D0/Cosmology/FiniteFeedbackEquationOfState.lean#L17-L22). The [six finite tests](../04_CERTIFICATES/vp_closed_vacuum_feedback_full_wave.py) illustrate the feedback model. The variation itself uses the trace calculation in §03.25 and [Jacobi’s formula](#030-active-actionvariation-layer).

The [rank example](../04_CERTIFICATES/vp_master_bootstrap_and_volume_derivative.py#L142-L207) adds one leaking direction with $x=zp^2$ at $z=1/4$. Integrating $x/(1-tx)$ from $t=0$ to $1$ gives $-\log(1-x)$, strictly between $x$ and $x/(1-x)$. The interpolation concerns the feedback eigenvalue. An interpolation of the endpoint projectors by their average fails idempotence. A common multiplier $-\log(1-x)/x$ converts the left response to the exact increment for nested steps adding identical modes. The alternative rank-three endpoint reverses the loop increment and fails the golden compression test. See also [Book 08 §08.49](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0849-rank-heat-and-the-cmb-proxy).

The historical check `J_scene` (`D0-SCENE-002`) supplies no derivation of the loop weights in $S_{\rm fb}$.

## Apparatus — sources & open obligations

### Prospective `Cost - Info` Dynamics and Two-Tick Irreversibility (Wave 3)

In [ProspectiveCostInfoAndTwoTickArrow](../03_FORMALIZATION/D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean) (verified by [vp_wave3_prospective_dynamics_and_sm_ward.py](../04_CERTIFICATES/vp_wave3_prospective_dynamics_and_sm_ward.py)), the prospective `Cost - Info` functional is derived from KL prefix-code rigidity (`KLEarlyReceiptRigidity.lean`) and combined with a non-commutative two-tick continuation on $O(4, \mathbb{Q})$ that separates forward and reversed histories without adding extra axioms (`GR_closed=false`).

Historical manuscript provenance has been moved to [02_REGISTRY/LEGACY_CROSSWALK.md](../02_REGISTRY/LEGACY_CROSSWALK.md). The hypotheses and limits stated in the text govern their use.

[^b03-1]: Open question about a dimension pole on a limiting carrier.
[^b03-12]: Open application of the order test to a physical scene.
