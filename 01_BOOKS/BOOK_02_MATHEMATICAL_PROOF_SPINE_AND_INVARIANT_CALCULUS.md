# BOOK 02 — Mathematical Proof Spine and Invariant Calculus

**What can one infer from a finite cut?** Specify two orthogonal
complementary projections `P, Q` and a tick `U`. The map `QUP` sends a
retained input into the complementary subspace. The quadratic form
$`x\mapsto\|QUPx\|^2`$ determines a positive operator. Its spectrum controls the loop expansion. For a gravity residual, [the choice of difference operator matters](#0242-which-difference-detects-a-missing-mode).

**Standard-language guide.** The archive here is the range of `Q`. Tracing
out an environment, projecting a state and forgetting part of a record
are different operations. A physical comparison must specify which operation
implements the cut. See [the vocabulary](../02_REGISTRY/VOCABULARY.md).

**Reading path**

- For the finite calculation start at [§02.0](#020-active-mathematical-spine) and use [§02.CVFT.v5](#02cvftv5-refined-feedback-bounds-and-compressed-pole-discipline) to bound the truncation error.
- For the graph spectrum start at [§02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum). Check the basis and normalization before transferring a mode.
- For action and gravity follow the measured operation into [Book 03 §03.27](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity) and [Book 07 §07.0](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations).
  The [price calculation](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#как-прежний-приёмник-проверяет-оплату) and [both limits](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77ж-все-уравнения-необходимость-и-восстановление) use the same [physical preparation](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале). Another carrier needs its own physical transport. The public status remains `GR_closed=false`.


## 02.0 Active mathematical spine

On a finite support as in [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md), choose a finite-dimensional complex Hilbert space $\mathcal H_N$, a unitary tick $U_N$ and complementary orthogonal projections $P_N,Q_N=I-P_N$. Write $K=P_N\mathcal H_N$ for the retained space. A linear readout $D_N$ on $K$ may have a different output space.

### Feedback construction

```text
L_N     = Q_N U_N | K           (output in the complement)
U_eff   = P_N U_N | K           (output in K)
F_N     = L_N^dagger L_N = I_K - U_eff^dagger U_eff
R_N     = D_N^dagger D_N
0 <= F_N <= I_K,   R_N >= 0
F_N extended by zero on K^perp = P_N U_N^dagger Q_N U_N P_N
```

For a general tick $T$, subtract $P_N(I-T^\dagger T)P_N$ from $P_N-(P_NTP_N)^\dagger(P_NTP_N)$ to get the extended Gram operator. At $T=0$ all input norm is lost and none reaches the complement. For $L=Q_NTP_N$, singular value decomposition gives the same nonzero eigenvalues for $L^\dagger L$ and $LL^\dagger$. The [price estimate (Ск86п–р)](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с3-что-достаточно-сохранить-на-активных-входах) uses $LL^\dagger$ on outputs and proves $TP_N=U_NP_NV$ on active inputs. Spectral agreement alone supplies no such factorization.

For a [finite effect frame](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L17-L73) with nonnegative rational effects and detector weights, let $r_i$ be their paired sums. If $r=\sum_i r_i>0$, the readout condition $r q_i=r_i$ forces $q_i=r_i/r$.

These are the hypotheses of `D0.finite_effect_born_readout_unique` and
`D0.finite_effect_born_no_hidden_response`. They leave the physical choice of effects open.

### Resolvent

```text
G_N(z) = (I - z F_N)^(-1)   exists iff   det(I - z F_N) != 0.
At z = 0 it is I. For z != 0 the excluded values satisfy 1/z in spec(F_N).
```

Invertibility alone says little about the power series. For instance, $F_N=I_K$ on nonzero $K$ and $z=-1$ give $G_N=I_K/2$ while the terms alternate. The expansion

```text
(I - z F_N)^(-1) = sum_{m>=0} z^m F_N^m
```

converges in operator norm exactly under the following condition. Indeed for $m\ge1$ the norm of its $`m`$th term is $(|z|\rho(F_N))^m$ by self-adjointness. These norms either sum geometrically or fail to tend to zero.

```text
|z| rho(F_N) < 1
```

### Log-det and refined bounds

```text
-log det(I - z F_N)
= sum_{m>=1} z^m/m Tr(F_N^m)
```

In the same disk take the analytic branch with value zero at $z=0$. Set `a = |z| rho(F_N) < 1` and let `T_M` be the tail after integer order $M\ge0$. For $F_N=0$ the logarithm vanishes for every $z$. In general,

```text
|-log det(I - z F_N)| <= rank(F_N)[-log(1-a)]
|T_M(z,F_N)| <= rank(F_N)/(M+1) * a^(M+1)/(1-a)
```

### Finite deformation and pressure

Fix $\beta>0$ and real $z$. Vary a continuous parameter $V$ along differentiable matrices of fixed sizes with $\Delta_N$ self-adjoint on a nonzero space and $\det(I-zF_N)>0$ (for example in the disk above). Write primes for $V$ derivatives and $H=\exp(-\beta\Delta_N)$.

```math
Z_N=\frac{\operatorname{Tr} H}{\det(I-zF_N)},\quad
\mathsf P_{\rm fb}=\frac{1}{\beta}\partial_V\log Z_N
=-\frac{\operatorname{Tr}(H\Delta_N')}{\operatorname{Tr} H}+\frac{z}{\beta}\operatorname{Tr}(G_N F_N').
```
Cyclicity makes the differentiated terms of each trace power equal, giving the heat term even when $\Delta_N$ and $\Delta_N'$ do not commute. Jacobi's formula gives the second term. Only that term comes from the determinant. For discrete volumes use a labelled finite difference of $\log Z_N$. For a geometric interpretation see [Book 07 §07.6](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#076-geometric-heat-trace-and-einstein-interface), [§07.10](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0710-a-proposed-threshold-for-higher-curvature) and [§07.13](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0713-einstein-limit).

[Book 04 §04.13](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) uses [§02.36.3b](#02363b-book-04-operator-boundary). In [`D0.Matter.book04_operator_boundaries_closed`](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L142-L155), `nucleon_line_cannot_promote_full_baryon_multiplet`, `lower_hodge_400_cannot_promote_meson_masses` and `missing_scalar_projector_cannot_promote_higgs_yukawa_core` record three limits on what a restricted operator can establish.

**Residue boundary.** Since $\varphi>3/2$, $\log\varphi\ge1-1/\varphi>1/3$. Thus $1/(3\log\varphi)<1<12288/5$ [for the unit coefficient](../03_FORMALIZATION/D0/Spectral/AlphaLogCesaroMeasurability.lean#L20-L44) (`D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001`).
Excluding $1/\log\varphi$ from the [whole field](../03_FORMALIZATION/D0/Spectral/DeltaAlphaResidueBlocked.lean#L55-L69) $\mathbb Q(\varphi)$ uses `ASSUMP-LINDEMANN-LNPHI` (`D0-CVFT-F1`). The [conditional trace bridge](../03_FORMALIZATION/D0/Bridge/DixmierTraceBridge.lean#L14-L26) takes the multiplicity identity as input.
`D0-EXTERNAL-DIXMIER-WODZICKI-PASSPORT-001`, `D0-POSTCORE-DIXMIER-WODZICKI-PASSPORT-001`, `D0-RAW-ALPHA-ANALYTIC-RESIDUE-BOUNDARY-001` and [`D0-X5-ALPHA-BOUNDARY-001`](../03_FORMALIZATION/D0/Extensions/X5/AlphaBoundary.lean#L15-L20) give no physical trace realization. The unit comparison uses no `D0-X5` premise. Keep `L_archive`, `QUQ`, the Feshbach map and `S_DE` distinct until an intertwiner has been proved.

## 02.1 Standard proof-language convention

We record the inputs that another reader would need to reproduce an operator calculation.

```text
support -> operator or instrument -> response -> quotient or coupling -> invariant -> check
```

**Description length.** Fix a coding language, data and prediction
task. A shorter joint code may favour one model. A list of constants may
itself be compressible, and a short model may fit the data poorly. No
comparison of code lengths here establishes M1 or selects a physical theory.

**Verification (20.1.1).** A reader must distinguish hypotheses, rules and conclusions. A theorem with a supplied
parameter is checkable when its dependence is stated. For instance, `F ≥ 0` below holds for any linear `U`. Its upper bound
needs control of `U`. The [verification contract](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean) asks
whether a verdict survives changes of an irrelevant catalogue.
Parameters defining the task must be kept fixed in that test.

**Refinement (20.1.2).** Compute each response at a finite stage. A family
of compatible stages can be studied by its inverse limit ([§01.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#014-condensedprofinite-support)). Convergence
of a response and interchange of a limit with a variation require separate estimates.
This operational convention leaves foundational questions about infinity open.
## 02.2 Role of this book

This book collects finite identities used by the sector books. Each application supplies its operator, measured response and comparison class. To pass from one instrument to another, begin with the [admitted future questions](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time). A profile lists the answer after every finite action word, including the empty word, for each permitted final test. Equal profiles define the empirical quotient.

## 02.3 Proof ownership rule

**Transferring an invariant.** For systems $A,B$ give a [state map, compiler, test map and outcome encoding](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L33-L83). Send $s$ to $i(s)$, each action $a$ to a finite native word $c(a)$, each test $t$ to $j(t)$ and each outcome to its injective encoding $e$. Check the two equations
```math
i(A_a s)=\operatorname{run}_B(c(a),i(s)),\qquad \operatorname{read}_B(i(s),j(t))=e(\operatorname{read}_A(s,t)).
```
Concatenate the compiled words. Induction gives the first identity for any word and the second then identifies all translated answers. Two source profiles agree **if and only if** the profiles of their images agree on these experiments. The reverse implication uses injectivity of $e$. Thus $[s]\mapsto[i(s)]$ is an [equivalence onto the empirical image](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L136-L274). Check that the invariant is constant on source classes and [prove each translated premise](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L352-L375). To use a native quantity, also identify it with the transported one.

**A test that breaks the converse for unrestricted experiments.** Let the step fix both bits and the source read only the first. States `(0,0)` and `(0,1)` always agree there. A [native second-bit test](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L446-L500) separates them immediately. Full native agreement implies source agreement. For the other direction it [suffices](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L379-L418) to reproduce each native experiment on represented inputs by a source experiment and fixed postprocessing. See the [proof and composition rule](../02_REGISTRY/research/D0_FOUNDATION_THEORY_TRANSFER_COMPOSITION_2026_10_20.md#4-from-primitive-interpretation-to-all-finite-executions).

**Example.** To turn a trace into a normalized reading, fix the following data before comparing models. To claim uniqueness, specify the alternatives, allowed equivalences and the proof excluding all other classes.

| Input | Required check |
|---|---|
| Finite support and projector | Specify what the instrument can prepare and retain. |
| $S_{\rm gate}$ or $J_{\rm scene}$ | Specify the admissibility test. The [scene penalty](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) checks proposed capacities. State separately which operator acts on them. |
| $\mathcal G_{\rm spec}$ | Identify the spectral space, inner product and multiplicities as in the [finite test](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#034-from-a-scene-to-a-finite-test). |
| $W_A$ | Derive the weight of sector $A$ or declare it as a model choice. |
| $\operatorname{Tr}_K$ | Specify the space $K$ and the effects. Check finiteness, nonnegativity of each response and strict positivity of their sum. |

For $r_i=\operatorname{Tr}_K(E_iR)$ one may use $\operatorname{Tr}_K R$ as the sum if $\sum_i E_i=I_K$. Multiplying every $r_i$ by the same positive constant leaves $r_i/\sum_j r_j$ unchanged. Keep the original total whenever the comparison includes that scale.

The cut and tick fix the Gram operator. The choice of a response law needs its own hypotheses. The [determinant-one shear](../03_FORMALIZATION/D0/Core/BornAreaPreservationNoGo.lean#L14-L58) sends $(1,1)$ to $(2,1)$, changing squared length from 2 to 5 while preserving area. [Quarter-turn invariance](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01171a-quarter-turn-invariance-within-the-quadratic-class) selects squared length up to scale **within phase quadratics**.

**Definition on the retained space.** Let $K=P_N\mathcal H_N$ as in [§02.0](#020-active-mathematical-spine) and write $F_N$ also for its zero extension. With the restriction explicit,

```math
F_N|_K = \left.(Q_N U_N P_N)^\dagger (Q_N U_N P_N)\right|_K \in B(K).
```

For a retained unit vector `x`, its expectation is `‖Q_N U_N x‖²`, the weight entering the complement in one tick. A physical return on a later tick would need an evolution from that subspace.

**Proof.** Write `P, Q, U` for the three maps. Check the forms below for every `x`, then use polarization to recover the self-adjoint operators.

- `⟨x,Fx⟩ = ‖QUPx‖² ≥ 0` and `PFP = F`.
- A contraction `U` gives `‖QUPx‖ ≤ ‖Px‖`, hence `F ≤ P`.
- For an isometry on `im P`, Pythagoras gives `‖QUPx‖² + ‖PUPx‖² = ‖Px‖²`.

The last identity yields the difference formula below. The log determinant is a choice of generating function for its spectral moments.
## 02.3a Active v15 proof spine

The two routes share a choice of support and operator. A finite spectrum can be checked on one matrix. Passing to a gap label on an infinite hull needs further inputs [in §02.K](#02k-k-theory--gap-labeling-proof-spine).

```text
finite detector support and declared phase return
-> specify the hull and how finite samples represent it
-> freeze the operator, boundary conditions and measurement
-> compute the finite response, heat trace or spectral window

finite route   -> certify the spectrum of this matrix
hull route     -> prove a persistent gap and identify the trace of its projection

either route   -> map to the measured quantity and give a falsifying test
```

## Finite cochain complex and Hodge Laplacian

For $d_k:C^k\to C^{k+1}$ with $d_kd_{k-1}=0$ take adjoints in the chosen finite inner products. The Hodge Laplacian $`\Delta_k=d_k^*d_k+d_{k-1}d_{k-1}^*`$ satisfies $`\langle x,\Delta_kx\rangle=\|d_kx\|^2+\|d_{k-1}^*x\|^2`$.
Its kernel is $`\ker d_k\cap\ker d_{k-1}^*`$. In the paired model the chosen $`\Delta_N`$ enters the heat trace and $F_N$ enters the determinant.

[FeedbackPartitionFunction](../03_FORMALIZATION/D0/Cosmology/FeedbackPartitionFunction.lean#L24-L45) **assumes** the cycle expansion and the source conditions in
`feedback_determinant_return_cycles` and `feedback_variation_universal_source`. Similarly, [InternalFeedbackResolvent](../03_FORMALIZATION/D0/Dynamics/InternalFeedbackResolvent.lean#L28-L45) counts possible slots and combines supplied flags.
The matrix arguments follow here and in [§02.CVFT.v5](#02cvftv5-refined-feedback-bounds-and-compressed-pole-discipline). An identification with the readout $R_N=D_N^\dagger D_N$ needs a measurement law.

For a tick isometric on the retained space, the last identity of [§02.3](#023-proof-ownership-rule) gives the difference formula. On $K$ the squared singular values of $U_{\rm eff}$ are the eigenvalues of $U_{\rm eff}^\dagger U_{\rm eff}$. Thus, with multiplicities,

```math
\begin{aligned}
F_N&=P_N-(P_NU_NP_N)^\dagger(P_NU_NP_N),
\\\operatorname{spec}(F_N|_K)&=\{1-\sigma_j(U_{\rm eff})^2:1\le j\le\dim K\},
\\F_N&=0\Longleftrightarrow Q_NU_NP_N=0.\end{aligned}
```

For example, `U=I` gives zero feedback even with a nonzero complement. A positive slot count alone allows this case.

**Loop expansion.** Inside $|z|\rho(F_N)<1$ expand $-\log(1-z\lambda)$ about zero for each eigenvalue. The series converge absolutely. Sum over the finite spectrum, counting multiplicities, and use $\sum_j\lambda_j^m=\operatorname{Tr}(F_N^m)$ to obtain

```math
-\log\det(I-zF_N)=\sum_{m\ge1}{z^m\over m}\operatorname{Tr}(F_N^m).
```

For a smooth family, fixed `z` and invertible `I−zF`, Jacobi's formula gives `∂_V[−log det(I−zF)] = z Tr((I−zF)⁻¹ ∂_V F)` locally. For a finite step use the actual difference of logarithms.

## 02.CVFT.v5 Refined feedback bounds and compressed pole discipline

Write `B=QUP`. Since `ker(B*B)=ker B`, `rank(F)=rank(B) ≤ min(rank P, rank Q)`. If the output lies in a smaller boundary space, its dimension suffices. An edge count requires a proved bound on channels per edge.

Let `a=|z|rho(F)<1`. With the analytic logarithm branch connected to `z=0`,

```math
\left|-\log\det(I-zF)\right|\le \operatorname{rank}(F)[-\log(1-a)]\le \operatorname{rank}(F){a\over 1-a}.
```

The first bound follows from `|Tr F^m| ≤ rank(F) ρ(F)^m`. The second replaces `1/m` by one. For integer $M\ge0$ define the tail

```math
T_M(z,F)=\sum_{m>M}{z^m\over m}\operatorname{Tr}(F^m).
```

Use `1/m ≤ 1/(M+1)` and sum the geometric series to get

```math
|T_M(z,F)|\le {\operatorname{rank}(F)\over M+1}{a^{M+1}\over 1-a}.
```

The weaker `rank(P)` suffices in either bound. The two tests in `D0-CVFT-F4` use finite matrices. For example, a common rank bound and $a\le a_*<1$ suffice for the displayed tails to vanish uniformly. The [finite tail check](../04_CERTIFICATES/vp_cvft_uv_feedback_tail_bound_refined_REFORGED.py) also tests a proposed noise floor $\delta_0^{12}$. A series may converge while its tail at a specified order exceeds that floor.

**Which poles?** A nonzero eigenvalue $\lambda$ gives a pole at $z=1/\lambda$ for $(I-zF)^{-1}$, hence only positive real poles. For $U_{\rm eff}$ the same reciprocal rule uses its eigenvalues, which may be nonreal. The [compressed test](../04_CERTIFICATES/vp_cvft_ueff_pole_discipline_REFORGED.py) quotes the eigenvalue itself in the variable of $(wI-U_{\rm eff})^{-1}$. To see why singular values cannot replace eigenvalues, cycle $e_1\to e_2\to e_3\to e_1$ and retain the first two. The compression squares to zero, yet $`F|_K=\operatorname{diag}(0,1)`$. Thus $`(I-zF)^{-1}`$ has a pole at 1 while $`(I-zU_{\rm eff})^{-1}=I+zU_{\rm eff}`$ is a polynomial. A physical resonance also needs a probe coupled to that mode.

## 02.K K-theory / Gap Labeling proof spine

For an energy in a gap, the integrated density of states (IDS) is obtained from the normalized trace of the spectral projection below that energy. [`ASSUMP-BELLISSARD-GAP-LABEL`](../03_FORMALIZATION/D0/Bridge/Assumptions/BellissardGapLabel.lean#L5-L16) restricts its possible values on the chosen hull. For the specific [Fibonacci Hamiltonian, Theorem 1.3](https://arxiv.org/pdf/1403.7823#page=7), every allowed gap opens for every positive coupling. To transfer that stronger statement one must identify the operator.

For example, [row 0](../02_REGISTRY/gap_labels.json#L2-L12) gives IDS $0.090172$ and trace $0.09017$, both within $2\cdot10^{-5}$ of $5/\varphi-3$. The [bounded check](../04_CERTIFICATES/vp_gap_label_genericity_nogo.py#L29-L71) finds exactly one pair $n,m$ for each of 25 IDS entries at strict error below that tolerance and $|m|\le60$. The module also contains $8/\varphi-4$ outside all 25 **IDS** tolerance intervals. This test neither computes gap energies nor identifies the operator (`D0-GAP-LABEL-GENERICITY-NOGO-001`).

```text
hull and covariant operator with a specified trace
-> prove a spectral gap for that operator
-> form the spectral projection below the gap
-> take the trace on its K0 class
-> derive the proposed readout from that value
-> state any external comparison separately
```

Check each input independently.

| cell | obligation |
|---|---|
| hull owner | identify the φ-quasicrystalline tiling hull and the relation of any finite approximant to it |
| frozen operator | the operator is fixed before comparison |
| gap label | prove the asserted gap in the required regime before assigning a label |
| negative control | retuning the operator after comparison is forbidden |
| bridge boundary | external masses, CKM entries or survey values require a separate passport |

## 02.4 Uniqueness obligations for high-sensitivity formulas

*Empirical comparison (Book 04 / Book 08).* The following candidate formulas need selection arguments before any comparison with data and are not prerequisites of the mathematical core. Test the operator, directions and quotient as in [Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0532-open-choices-of-exponents-and-selectors). See [the word refinement](#0243-a-word-refinement-with-a-fixed-graph-fiber) and [the five root tests](#0244-what-the-five-operator-tests-leave-open).

### 02.4.1 Electroweak radial depth

```math
A_{depth}^{EW}=\varphi^{35}\left(1+{\delta_0\over\varphi}-\varphi^2\delta_0^3\right).
```

This is the bare $\lambda_Z^{D0}$ of [Book 04 §04.7](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector), about $2.20495826\times10^7$ for the half-gap in [§02.5](#025-the-theorem-chain-inherited-from-book_01). A score centred on 35 selects the centre by construction. Derive the overlap counted in [§02.19](#0219-what-the-proposed-exponents-count) and the corrections from one functional, testing alternatives under the same constraints.

### 02.4.2 Charged-lepton generation action

```math
R_g^{D0}=r_gA_{EW}^{p_g}B_g,
\qquad
p_e=0,
\quad
p_\mu={1\over4},
\quad
p_\tau={1\over3}.
```

For positive scale $A_{EW}$, coefficients $r_g$ and boundary factors $B_g$, [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-operator-origin-coefficient-row) minimizes squared log residuals for ratios to the electron. Set $A_{EW}=A_{\rm depth}^{EW}$ above. The [operator row](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L55-L84) gives $R_\mu\simeq265.976$ with $B_\mu=1$. The [archived generation action](https://github.com/gvakhrushev/d0_15/tree/4f12d7d340234f388c719a9c7b42dd9ba3c51bdf/90_ARCHIVE/d0_branch_recovery_2026_12_04/snapshots/archive-d0v15-main/05_CERTS) (`ported_legacy_primary/D0-LEPTON-002`, file dated 20260522, lines 4–18) uses $B_\mu=0.7767227212877189(1+\delta_0^3/(2-\delta_0))$ and gives the [benchmark](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0531-benchmark-inputs-and-comparisons) $206.7699871$. The factors and [exponents](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#what-the-shell-resolvent-determines) still need independent selection.

### 02.4.3 Survey scalar amplitude

```math
A_s^{D0}={(1+\delta_0/4)I_B\over2|V||V_{13}|}.
```

[Book 08 §08.9](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#089-a-proposed-scalar-amplitude) takes $I_B=(\sqrt{10}/20)^2\delta_0^3/24=\delta_0^3/960$. With $|V|=33$ and $|V_{13}|=13$ the proposed count of terminal readouts per cycle divides the numerator by 858, giving $2.05538\times10^{-9}$. Derive both the count and the map to a survey observable.

### 02.4.4 Stiffness uniqueness protocol

For sensitive powers of `φ` and `δ₀`, derive the exponent from the operator. One possible decomposition is

```math
N=N_{support}+N_{orientation}+N_{return}-N_{quotient}.
```

Other possible sources include a trace, rank or cycle length. Explain why the operator counts ordered endpoint pairs or a local dimension, and why it adds or multiplies the counts.

Check each count against the [operator](#0219-what-the-proposed-exponents-count). Here `Rank` is the adjacency rank, and the zones have 9, 11 and 13 vertices.

| quantity | proposed exponent or count |
|---|---:|
| gravity length-depth | `99=\|V_9\|\|V_{11}\|` |
| weak-unlock depth | `19=2γ-1`, `γ=(\|V\|-Rank)/Rank=10` |
| action section | `38=2(2γ-1)` |
| electroweak radial depth | `35=\|V\|+Rank-1=33+3-1` |
| EM residual exponent | $5/8+\delta_0/384$ with $5/8=(4+1)/8$ and $384=8\cdot4\cdot12$ for eight signed labels, four roles and twelve light generators |

A missing derivation leaves an open selection problem (`STIFFNESS-PROOF-CELL-MISSING`; tracked in [Book 05 §05.32](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0532-open-choices-of-exponents-and-selectors)).
<a name="025-the-theorem-chain-inherited-from-book-01"></a>
## 02.5 The theorem chain inherited from BOOK_01

The [binary construction](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) sets $\mathfrak q=1$. Divide the [two-branch equation](#029-minimal-positive-response-theorem-for-the-base-equation) by $p^2$ and put $x=1/p>0$. Then

```math
x^2=x+\mathfrak q,
\qquad
x=\varphi,
\qquad
p=\varphi^{-1},
\qquad
p+p^2=1,
\qquad
\delta_0={\sqrt5-2\over2}={1\over2\varphi^3}.
```

The identities fix the constants once the construction has been chosen. Each occurrence of a power in an operator still needs its own derivation.

### 02.5.0 Two constructions of `φ`

Two calculations lead to the same positive root. Each has a distinct input.

**Normalized return.** If a one-step weight `p` and a two-step weight `p²` exhaust the alternatives, `p+p²=1` gives `p=φ⁻¹`. This fixes a weight. A phase advance of $p^2$ turns is an additional convention.

**Exact self-similarity.** Assume a positive additive size and require the ratio of successive sizes to remain constant.

**Lemma 2.5.0.S1.** Form `P=S⊕T`, then `Q=T⊕P`. Set

```math
r:=\frac{F(T)}{F(S)},
\qquad
\Phi(r):=1+\frac1r.
```

The next ratio is `F(P)/F(T)=Φ(r)`. A fixed update rule can change a ratio without consulting a catalogue. For example, equal initial sizes give successive ratios `1, 2, 3/2`. Exact self-similarity adds the requirement

```math
r=\Phi(r).
```

This is a restriction on the chosen solution, stronger than using the same recurrence at every stage.

**Calculation.** For additive `F`,

```math
\frac{F(P)}{F(S)}=1+\frac{F(T)}{F(S)}=1+r,
\qquad
\frac{F(Q)}{F(T)}=1+\Bigl(1+\frac1r\Bigr)=\frac{2r+1}{r}.
```

Under exact self-similarity these two ratios coincide,

```math
1+r=\frac{2r+1}{r}
\;\Longrightarrow\;
r(1+r)=2r+1
\;\Longrightarrow\;
r^2-r-1=0,
```

whose unique positive root (a scale is `>0`) is

```math
\varphi=\frac{1+\sqrt5}{2}.
```

Substituting $p=1/r$ gives the normalized-return equation. This algebraic agreement leaves the physical identification of an additive size with an inverse weight open.

**Conclusion 2.5.0.3.** The positive stationary ratio of the additive recurrence is `φ`. To apply this to a detector, identify its sizes and show that its operation realizes this recurrence and the stationary ratio.

### 02.5.1 The `φ`-ABCD operator-cycle theorem

Let $T_\varphi,T_\psi$ be endomorphisms of the same finite-dimensional complex space. The subscripts label branches, without assuming that either map is scalar. Define

```math
A_\Sigma(T)=T_\varphi+T_\psi,
\qquad
B_N(T)=T_\varphi T_\psi,
\qquad
C_+(T)=T_\varphi^2-T_\varphi,
\qquad
D_-(T)=T_\psi^2-T_\psi.
```

Suppose the branch maps have sum $I$ and product $-I$. The identity $T_\psi=I-T_\varphi$ gives commutation and $T_\varphi-T_\varphi^2=T_\psi-T_\psi^2=-I$. Hence

```math
A_\Sigma=I,
\qquad
B_N=-I,
\qquad
C_+=I,
\qquad
D_-=I.
```

On scalar representatives take $\psi=(1-\sqrt5)/2=-p$. This root is negative, whereas both normalized branch weights are positive.
```math
\varphi+\psi=1,\qquad\varphi\psi=-1,\qquad
\varphi^2=\varphi+1,\qquad\psi^2=\psi+1.
```

The map $x\mapsto1-x$ exchanges the roots and
sends $1$ to $0$. Field conjugation fixes $1$.
[Lean](../03_FORMALIZATION/D0/Algebra/GaloisPhiNontrivial.lean#L49-L99) proves that $\mathbb Q(\varphi)$
has degree two and exactly two automorphisms over $\mathbb Q$. The nonidentity automorphism
takes $\varphi$ to $\psi$ (`D0-GALOIS-PHI-IRRATIONAL-001`).

The four expressions have the following proposed operational roles.

```text
A_Σ : additive normalization / unit-section operator
B_N : multiplicative coupling / norm-orientation operator
C_+ : forward branch recurrence operator
D_- : return branch recurrence operator
```

Two identities already imply the other two. A minimality claim about operations requires an additional argument showing why an implementation must expose all four roles separately.

Over $\mathbb Q(\sqrt5)$, conjugation $a+b\varphi\mapsto a+b\psi$ for rational $a,b$ fixes the sum and product and exchanges the two [scalar recurrences](../03_FORMALIZATION/D0/Claims/VietaGaloisAbcd.lean#L41-L82) (`D0-VIETA-GALOIS-ABCD-001`).

Use the [two-port encoding](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0171-terminal-two-port-realization-of-abcd) with ports 3 and 4 represented by bits 0 and 1, respectively,

```math
(A,B,C,D)=((3,3),(4,4),(3,4),(4,3)),
```

followed by the sign/phase extension

```math
ABCD\times\{+,-\}=\Omega_8.
```

The four pairs give eight signed labels. Cardinality alone leaves the multiplication law open. For the conditional group argument see [§02.18.1](#02181-when-does-the-signed-octet-give-q_8).

**Group choice 2.5.1.Q8 [^b02-9].** If the labels must form a nonabelian group of order eight with every subgroup normal, the quaternion group `Q₈` is the only choice. The other nonabelian group of this order has a nonnormal reflection subgroup. In `Q₈` the commutator subgroup, centre and Frattini subgroup all equal `{±1}`. The normality and noncommutativity requirements need a physical justification.

#### 02.5.1.1 Condensed descent form of the ABCD cycle

At each finite quotient $S_N$ take branch maps on $\mathcal H_N$. Write $P_{N+1,N}$ for the linear transition to the preceding stage, distinct from the orthogonal cut $P_N$. Require the following squares to commute.

$$
\begin{array}{ccc}
\mathcal H_{N+1} & \xrightarrow{T_{\bullet,N+1}} & \mathcal H_{N+1} \\
\downarrow P_{N+1,N} && \downarrow P_{N+1,N} \\
\mathcal H_N & \xrightarrow{T_{\bullet,N}} & \mathcal H_N
\end{array}
$$

Here `•` denotes either branch. A compatible thread $x=(x_N)$ is sent to the thread $(T_{\bullet,N}x_N)_N$. Sums and compositions act coordinatewise. Thus the following identities, when valid at each stage, hold on the algebraic inverse limit.

$$
A_{\Sigma,N} = T_{\varphi,N}+T_{\psi,N}= I_N,
\qquad
B_N=T_{\varphi,N}T_{\psi,N}= -I_N,
$$

$$
C_{+,N}=T_{\varphi,N}^2-T_{\varphi,N}=I_N,
\qquad
D_{-,N}=T_{\psi,N}^2-T_{\psi,N}=I_N.
$$

Apply $P_{N+1,N}T_{\varphi,N+1}=T_{\varphi,N}P_{N+1,N}$ twice for $T_\varphi^2$. The argument works for many recurrences. It implies neither the stationary ratio of [§02.5.0](#0250-two-constructions-of-φ) nor a uniform operator bound for a Hilbert completion.

Denote the four formal roles by the objects of $\mathsf C_\varphi^{D0}$ and the terminal pairs by those of $\mathsf R_2$. The labelling acts first on objects,

$$
\rho_{2}:\operatorname{Ob}(\mathsf C_{\varphi}^{D0})\longrightarrow\operatorname{Ob}(\mathsf R_2),
$$

where the four input roles map bijectively onto

```math
\operatorname{Ob}(\mathsf R_2)=\{(3,3),(4,4),(3,4),(4,3)\}.
```

Extending labels by a sign gives

```math
\operatorname{Ob}(\mathsf R_2)\times\{+,-\}=\Omega_8.
```

The identification has three requirements.

1. **Finite stages.** Check that restriction to a smaller stage preserves the specified data.
2. **Operators.** Check the four branch identities on that same family.
3. **Readout.** Implement the terminal roles on two ports and specify the recorded outcome.

A labelling alone says how to name objects.
For a functor also give its action on morphisms.
Check that the image of each identity acts as the identity
and that the image of a composite agrees with
the composite of its images.

### 02.5.2 Centered half-gap and dimension ladder

**Normalized branches.** Given `x+y=1` and `x/y=φ`, division by `1+φ=φ²` gives a unique pair. The ratio comes from [§02.5.0](#0250-two-constructions-of-φ) under its stated assumptions. Other ratios such as `φ²` can also be written without a new constant.

Solving gives $x=\varphi/(1+\varphi)$ and $y=1/(1+\varphi)$. Write these weights as

```math
p_+=\varphi^{-1},
\qquad
p_-=\varphi^{-2},
\qquad
p_++p_-=1,
```

D0 defines the distinguishability quantum as the centered half-gap

```math
\delta_0={p_+-p_-\over2}={1\over2\varphi^3}={\sqrt5-2\over2}.
```

Hence

```math
p_+=\frac12+\delta_0,
\qquad
p_-=\frac12-\delta_0,
```

and the full gap is twice the half-gap,

```math
Q(1)=p_+-p_-=2\delta_0.
```

The factor of two follows by subtraction. It depends on the definition of `δ₀` as half the difference.

If each increase of dimension multiplies the gap by $\varphi$, [iteration](../03_FORMALIZATION/D0/Claims/DimLadderCompact.lean#L35-L81) gives

```math
Q(D)=2\delta_0\varphi^{D-1}=\varphi^{D-4}.
```

Since `φ>1`, this expression equals one exactly at $D=4$. This locates a normalization point on the assumed ladder. The separate recurrence `δ_{−(n+1)}=δ₀δ_{−n}` gives `δ_{−n}=δ₀^{n+1}` for `n≥0` [^b02-12].

For the phase correction see [§02.13.h](#0213h-seam-closure-holonomy-the-closure-holonomy-law). For the scene spectrum see [§02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum). Each application must justify its use of this gap.
## 02.6 Condensed admissibility and finite response

For the record space $S_{D0}^{\varphi}$ let $\mathcal M$ denote candidate observation maps to a fixed output space. Impose the following admissibility conditions to obtain a subclass,

```math
\mathcal M^{D0}(S_{D0}^{\varphi})\subset \mathcal M(S_{D0}^{\varphi}).
```

The output must factor through a finite stage $S_N$. Specify a detector channel with positive total response, the quotient at which the measurement stops and which record must remain stable under repetition. Factorization alone gives no such stability.

Generalize [Book 01 §01.5](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#015-finite-hilbert-stage-response-and-halt) by allowing a separate finite detector space $\mathcal K_N$. Here the domain is the whole stage. In a cut as in [§02.0](#020-active-mathematical-spine), restrict $\mathcal D_N$ to the retained inputs first.

```math
\mathcal H_N=\mathbb C^{S_N},
\qquad
\mathcal D_N:\mathcal H_N\to\mathcal K_N,
\qquad
R_N=\mathcal D_N^\dagger\mathcal D_N\ge0.
```

For a finite family of positive effects $\Pi_a$ on the input space with $\sum_a\Pi_a=I$ and $\operatorname{Tr}R_N>0$, define

```math
P_N(a)={\operatorname{Tr}(\Pi_a R_N)\over\operatorname{Tr}(R_N)}.
```

Each numerator is nonnegative by cyclicity and positivity of $R_N^{1/2}\Pi_a R_N^{1/2}$. Summing gives one. If the effects are projections this agrees with Book 01. A general effect need not square to itself. Here `P_N(a)` denotes probability and `P_N` without an outcome denotes the cut.

## 02.7 Action, gate and scene calculus

For a finite action family distinguish the gate, scene constraint, spectral operator and weight

```math
S_{gate},\qquad J_{scene},\qquad \mathcal G_{spec},\qquad W_A.
```

[Book 01 §01.20](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9) specifies the assumptions selecting `K(9,11,13)`. The eight signed labels alone fix neither the three zone sizes nor their adjacency.

[Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0329-comparing-the-proposed-actions) compares $S_{\rm fb}$ and its variation with the finite checks. The historical label `D0-SCENE-002` identifies the consistency polynomial `J_scene` in Book 01 [§01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph). The proposed capacities enter its definition.

### 02.7A The Holographic Self-Reading Principle as single root

The proposed common interpretation is that a system generates its dynamics from its boundary record. To test it, distinguish what each calculation actually takes as input.

<a name="027a1-quadratic-response"></a>**02.7A.1 Quadratic response.** Within real phase quadratics, `QuarterTurnInvariant` forces equal diagonal coefficients and a zero mixed term. An area-preserving shear changes `x²+y²` from 2 to 5 at `(1,1)` (`BornAreaPreservationNoGo`, `D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001`). The argument presupposes a quadratic class and a specific symmetry.

**02.7A.2 Fibonacci fusion.** Suppose dimension adds on direct sums, multiplies on tensor products and takes value 1 on the unit. The rule $\tau\otimes\tau=\mathbf 1\oplus\tau$ then yields $d_\tau^2=1+d_\tau$. Its positive solution and the index calculation of [Book 01 §01.21.3](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01213-the-index-calculation) use the same number as the return model,

```math
\varphi=\frac{1+\sqrt5}{2},\qquad p+p^{2}=1\ \Rightarrow\ p=\varphi^{-1}.
```

The `n=5` Jones index equals `φ²` (Book 01 [§01.21.3](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01213-the-index-calculation)). The coincidence requires a chosen fusion rule or index slot. Realizing the detector as that system is a separate question.

**02.7A.3 Loop weights.** Choosing `Tr(F_N^m)/m` for loops of length `m` gives `−log det(I−zF_N)` by the expansion above. Additivity on direct sums also holds for `Tr(F_N²)`, so additivity alone leaves the loop weights undetermined.

**02.7A.4 Action count.** The [adjacency calculation](#02184-the-zone-matrix-m-and-its-active-spectrum) gives rank three and nullity thirty. Under the [unlocking and doubling conventions](#02192-weak-unlock-depth-19-and-action-section-38) the count is

```math
N_{act}=2\,N_{unlock}=2(2\gamma-1)=38,\qquad \gamma=\frac{|V|-\operatorname{Rank}}{\operatorname{Rank}}=10.
```

The ratio `γ` is a rank calculation. The rule `N_unlock=2γ−1` and the count of two passes are additional steps. Book 03 uses the resulting `Λ_act=38`.

Here `Λ_act=38` is shorthand in electron rest-energy units. With units restored, [Book 03 §03.6](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#036-single-full-cycle-action-section) uses $\Lambda_{\rm act}=N_{\rm act}m_ec^2=38m_ec^2$. Deriving all four conclusions from one operation would require recovering the stated inputs as well.

## 02.8 Universal quadratic readout

The [rational calculation](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean#L26-L93) in [§02.7A.1](#027a1-quadratic-response) uses the same coefficient comparison as the real one in [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01171a-quarter-turn-invariance-within-the-quadratic-class). For a homogeneous quadratic, invariance under $(x,y)\mapsto(-y,x)$ equates the two diagonal coefficients and kills the mixed term. Unit response at $(1,0)$ fixes the common coefficient to one (`D0-FOUND-004`). Even with this calibration and symmetry, $(x^2+y^2)^2$ also works outside the quadratic class. Here we choose a linear amplitude map and its quadratic response

```math
R=\mathcal D^\dagger\mathcal D.
```

A normalized trace, determinant and Schur complement answer different questions. Specify the probe, quotient and response functional before comparing any output.

For positive outcomes follow the [finite trace rule](#026-condensed-admissibility-and-finite-response) and check that it descends to the quotient as in [§02.3](#023-proof-ownership-rule).

```math
\text{support}\rightarrow\text{operator}\rightarrow\text{positive response}\rightarrow\text{finite quotient}\rightarrow\text{comparison protocol}.
```

## 02.9 Minimal positive-response theorem for the base equation

In the primitive two-branch model, the weight equation follows from how the channel composes and stops.

**Definition.** Take a direct branch `L` of weight `p∈(0,1)` and a return branch `R`. Require `R` to consist of two uses of the same channel with multiplicative weights. Thus

```math
w(R)=p\cdot p=p^2.
```

Assume the two outcomes are exhaustive under one stopping rule,

```math
w(L)+w(R)=1.
```

Therefore

```math
p+p^2=1.
```

**Uniqueness.** The function

```math
f(p)=p^2+p-1
```

is continuous and strictly increasing on $[0,1]$, with $f(0)=-1$ and $f(1)=1$. Its unique admissible zero is

```math
p=\frac{\sqrt5-1}{2}=\varphi^{-1}.
```

**What changes under another rule?**

- With two one-step branches, $p+p=1$ gives $p=1/2$.
- Delaying the return to integer $k>2$ gives $p+p^k=1$. Its left side at $\varphi^{-1}$ is below 1, so its unique positive root is larger.
- Nonintegral powers need a construction other than a fixed number of identical multiplications.
- Free weights `p+q=1` determine a family of solutions.

Positivity alone permits all these normalized pairs. Uniqueness here concerns the specified two-use return. See [Book 01 §01.6](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) for the construction and $\delta_0=(\sqrt5-2)/2=1/(2\varphi^3)$.

## 02.9A The holographic commutator [J,Y] and the symplectic origin of ħ

The following finite example isolates a question needed for dynamics. Can the same preparation distinguish two orders of operations?

**Operators.** On four basis vectors let `J` send `e₀↦e₁↦e₂↦0` and `e₃↦0`. Let `Y` kill `e₀,e₁` and send both `e₂,e₃` to `e₃`. Thus `J³=0` and `Y²=Y`. This is an oblique projection.

**Theorem 2.9A [^b02-18].** For this pair,

```math
(JY-YJ)e_1=-e_3,\qquad [J,Y]\neq 0,
```

since $YJe_1=e_3$ and $JYe_1=0$ with column vectors. See [the exact matrices and proof](../03_FORMALIZATION/D0/Evolution/JYNoncommutativeOrderObstruction.lean#L61-L101). Replacing $Y$ by the orthogonal projection onto $e_3$ makes both products zero. Block dimensions alone cannot decide the question.

**Physical proposal.** The proposed identification with a symplectic capacity is

```math
\hbar \stackrel{?}{=} c_{\mathrm{symp}}\big([J,Y]\big).
```

One would need to construct a symplectic domain, relate it to these operators and set the scale in units of action. The physical uncertainty inequality

```math
\Delta x\,\Delta p \ge \frac{\hbar}{2}
```

requires an additional physical identification. In finite dimension $\operatorname{Tr}[J,Y]=0$ by cyclicity, so on a nonzero space this pair cannot obey the canonical identity $[J,Y]=i\hbar I$ for nonzero $\hbar$. The finite order test supplies neither position nor momentum.

**MECH-LIMIT.** `D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001` remains open. [The status check](../04_CERTIFICATES/vp_hbar_symplectic_capacity_status.py) tests the reporting boundary. When converting $G$ using $\ell_P^2c^3/\hbar$, the dimensionful $\hbar$ is external.

[Book 06 §06.8.S](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#068s-static-to-dynamics-closure) uses this witness with a specified policy cost. [Book 03 §03.3.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0331-a-finite-test-of-order-dependence) asks whether an allowed preparation and retained test detect the order and whether the full physical variation responds to it.
## 02.10 Runtime, entropy and finite S-matrix

For evolution and scattering, specify both the matrix operation and the observable. For example, [Book 03 §03.10](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0310-vertex-registry-and-finite-scattering-discipline) requires a specified vertex class.

Compare a density matrix before and after dephasing in a fixed orthonormal basis. Use $0\log0=0$ and compute the entropy on **each** matrix,

```math
\Delta(\rho_N)=\sum_j\Pi_j\rho_N\Pi_j,\qquad \Pi_j=|e_j\rangle\langle e_j|,
\qquad
S(\sigma)=-\operatorname{Tr}(\sigma\log\sigma).
```

An equal pure superposition of two basis vectors has entropy zero and its dephasing has entropy $\log 2$. A separate normalization applies to a nonzero column $i$ of a finite transition matrix $S$,

```math
P_{i\to f}={|S_{fi}|^2\over\sum_j |S_{ji}|^2}.
```

The denominator is one for a unitary matrix with all final channels included. Conditioning on fewer channels discards the missing weight. A cross-section still requires a map to flux and detector records.

### 02.10.0 Test-extensionality: identity is what the checking procedure cannot tell apart

Fix the available tests. Agreement on all of them gives operational equivalence. For the additional question of changing test families see the second-bit example in [§02.3](#023-proof-ownership-rule).

**Extensionality by test.** For ordinary sets, equality of the membership functions on a common domain implies equality of sets.

Restricted tests may identify distinct underlying states. A readout descends to this quotient precisely when it is constant on each equivalence class. For a dynamical replacement, check the required future tests too. Agreement on the present outcome alone may be insufficient.

### 02.10.1 Proof cell: finite φ-runtime and terminal quotient ideal

**Scope.** Distinguish a readout defined on a four-step window from a truncation of a longer sum.

**Support.** Use a finite detector stage after the halt quotient. Specify a probe $P$, a matrix $G$ with Moore–Penrose inverse $G^+$ and compatible operators $H_k$ on the same finite space.

**Runtime/window.** For an initial value $u_0$, fix the four-step rule

```math
u_{k+1}=\delta_0u_k,\qquad k=0,1,2,3,
```

and specify any dependence of $H_k$ on $u_k$. If all matrices are fixed independently of $u_0$, the following functional is constant in that argument.

```math
\mathcal R(P,u_0)=
\sum_{k=0}^{3}(1-\delta_0)\delta_0^k
\operatorname{Tr}(PG^+H_k).
```

**Stop ideal.** The weights sum to $1-\delta_0^4$. If all later trace terms have modulus at most $C$, the discarded sum has modulus at most $C\delta_0^4$ by geometric summation. Compare that bound with the chosen resolution $I_{12}$. For instance, constant unit traces leave $\delta_0^4$, larger than the proposed $\delta_0^{12}$ in [Book 07 §07.10](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0710-a-proposed-threshold-for-higher-curvature).

**Positivity.** Check separately that each trace is real and nonnegative. For orthogonal line projectors $P,G,H$ onto $(1,0),(1,1),(1,-2)$ respectively, $G^+=G$ and $\operatorname{Tr}(PGH)=(1)(-1)(1)/(1\cdot2\cdot5)=-1/10$. Three positive factors alone do not suffice.

**Test.** A claimed measurement must be distinguishable at the declared resolution and reproducible in this window. A numerical threshold by itself defines no algebraic ideal. Specify the equivalence and check its stability under the required operations.
<a name="02102-the-continuum-as-a-forced-inverse-limit-φ-ultrametric-uniqueness"></a>
### 02.10.2 What the inverse limit of the archive represents

At level $n\ge0$ use $M_n=(n+2)^4$ labels. [Project one step](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L58-L82) by reducing modulo $M_n$. A complete record is a sequence $x_n$ with $0\le x_n<M_n$ and $x_{n+1}\bmod M_n=x_n$. To forget several steps apply **each** reduction in order. From level 2 to level 0, $(81\bmod81)\bmod16=0$ while $81\bmod16=1$.

**First difference.** Give two distinct sequences distance $\varphi^{-k}$ at their first disagreement $k$, and identical sequences distance zero. Common prefixes give the strong triangle inequality. A Cauchy sequence stabilizes at every level, so the stabilized entries give its unique limit. Any base greater than one gives the same topology.

**Two descriptions.** [The archive homeomorphism](../03_FORMALIZATION/D0/Foundation/ContinuumAsInverseLimit.lean#L35-L115) sends the [categorical limit](../03_FORMALIZATION/D0/Geometry/ArchiveLightProfinite.lean#L30-L62) to these threads by its coordinate projections. Adjacent compatibility gives compatibility for every composite, and the continuous bijection from a compact space to a Hausdorff space has a continuous inverse. To extend any finite label, retain its integer value at higher levels and use the successive projections at lower ones (`D0-CONTINUUM-INVLIM-001`). Thus a finite observation can always be realized. It need not identify a unique history. The [four-coordinate address limit](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0634-refinement-seam-as-archive-forgetting-boundary) has the same level sizes and different histories.

**What can a second observer recover?** Read an [A/B sequence](../03_FORMALIZATION/D0/Condensed/RecordArchive.lean#L57-L87) $s$ from the archive. With public integer budget $h\ge2$, [stop](../03_FORMALIZATION/D0/Condensed/RecordCut.lean#L30-L46) when costs $1,2$ first total at least $h$. A [program](../03_FORMALIZATION/D0/Condensed/RecordPrograms.lean#L31-L59) of length $j$ asks for letter $`j`$ (from zero) or reports that the cut has ended. Assume each deletion [preserves the required suffix](../03_FORMALIZATION/D0/Condensed/RecordAction.lean#L44-L84). For $r=1/\varphi$ use [the coordinate](../03_FORMALIZATION/D0/Condensed/RecordCoordinate.lean#L81-L128) $z$ in $[0,1]$ given by $z(As)=rz(s)$, $z(Bs)=r+r^2z(s)$. One exact bit chosen before the error and one reading $|y-z(s)|\le\varepsilon$ with $\varepsilon\ge0$ can recover every program answer [exactly when](../03_FORMALIZATION/D0/Condensed/RecordTransfer.lean#L64-L109) $2\varepsilon<r^{h+1}$. At equality for $h=2$, [three cuts](../03_FORMALIZATION/D0/Condensed/RecordNoise.lean#L67-L107) $AA,AB,B$ allow $y=1/2$. Two bit values cannot distinguish all three. See [§07.29](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0729-the-seam-in-one-and-four-dimensions) for the condition on responses when a record loses information.

### 02.10.3 Runtime as navigation, not search: the global potential complexity cell

A finite predicate permits checking an answer. Additional information is needed to find one efficiently.

**What is proved.** In [HeatTraceLyapunov](../03_FORMALIZATION/D0/Complexity/HeatTraceLyapunov.lean), `LyapunovNavigable` supplies a finite score, a solution and strict selection of that solution (`D0-PVSNP-LYAPUNOV-M1-001`, `ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL`).

[The three declarations](../03_FORMALIZATION/D0/Complexity/HeatTraceLyapunov.lean#L30-L53) give uniqueness under the supplied score. Here [`RequiresExternalCatalogue`](../03_FORMALIZATION/D0/Foundation/M1Predicate.lean#L44-L50) means that a competitor fails **this** strict selection predicate.

This statement quantifies over competitors for one supplied selector. It gives no lower bound for algorithms that lack that selector.

**Check of the proposed heat limit.** Take a finite undirected graph with adjacency $A$, degree matrix $D$ and combinatorial Laplacian $L=D-A$. Extend accept/reject labels to a vector $b$. The proposed limit is

```math
V:=\lim_{u\to\infty}e^{-uL}\,b.
```

With no boundary conditions, diagonalizing `L` shows that this is the orthogonal projection onto `ker L`. On a connected graph it is the constant mean. In particular it cannot strictly separate two vertices.

For a single edge start with $(1,0)$. The result at time $u$ is $\tfrac12(1,1)+\tfrac12e^{-2u}(1,-1)$. The constant vector has eigenvalue zero and the difference vector has eigenvalue two.

A harmonic extension with clamped boundary values solves a different problem. Even then one must prove that the resulting score selects the desired state.

**Cost.** A tolerance alone gives no iteration bound without a convergence estimate. The cost of one step also depends on the representation of the graph.

Bounds at a fixed finite level can depend on the entire level size. Relating that size to the length of an encoded instance is an additional obligation.

The proposed regularized complexity inclusion remains unproved. A bound on a spectral gap alone does not supply a uniform solver or address the classical P versus NP question.

No dimension threshold separating easy and hard instances follows from the selector theorem.

The reusable result here is uniqueness conditional on strict selection. The [historical analogies](https://github.com/gvakhrushev/d0_15/blob/6b2d25c380c63af41820360780553ad2f27f54de/90_ARCHIVE/millennium_legacy/README.md) also appear in the proposed reorganization. Each finite estimate retains the hypotheses of this book.
## 02.11 Matter, baryon, meson and hadron proof blocks

*Empirical comparison (Book 04).* Distinguish three types of matter calculation, detailed in [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md).

- **Support.** The weighted baryon gap and lower-Hodge meson seed specify separate finite sectors.
- **Readout.** The proposed Schur reduction concerns one nucleon line. The proton
  uses a terminal correction. The neutron uses a proposed beta/archive split.
- **Physical comparison.** [Masses and lifetimes](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) require a scale and a measurement model. Transferring
  a single line to the full `N, Δ, Λ, Ω` multiplet
  requires [spin and flavour resolution, a decuplet carrier and a transfer window](../03_FORMALIZATION/D0/Matter/BaryonMultipletBoundary.lean#L12-L49).

Check the units at the transition from the second step to the third.

### 02.11.1 Proof cell: Schur-complement nucleon core

**Question.** Which inputs would realize the proposed nucleon number by a Schur complement? Write a self-adjoint support operator in blocks $A,B,B^\dagger,D$. For $\lambda$ outside the spectrum of $D$, eliminating the complementary component gives the effective block $A+B(\lambda I-D)^{-1}B^\dagger$. Its eigenvalue equation still involves $\lambda$.

**Support.** On triangles of $K(9,11,13)$ the [unweighted operator](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L259-L282) $\partial_2^\top\partial_2$ has [positive gap 9](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L346-L381). The [baryon rule](../04_CERTIFICATES/vp_proton_terminal_destructive_readout.py#L8-L19) takes a weighted value

```math
\lambda_{B2}=2\cdot9(9+11)\cdot11=3960=440\cdot9.
```

**Probe.** The count fixes a scale. To interpret it spectrally, specify the weights and show that the corresponding operator retains the required gap subspace. The stipulated charge-squared combination is

```math
Q^2={4\over9}+{1\over9}+{1\over9}={2\over3},
```

so the first active nucleon block is

```math
\lambda_0=Q^2\lambda_{B2}=2640.
```

**Gap subspace.** In the unweighted tensor basis the mode of eigenvalue 9 is constant in the nine-point factor and has zero mean in each other factor. The dimension is

```math
(|V_{11}|-1)(|V_{13}|-1)=10\cdot12=120.
```

To check the proposed normalization, let $P=P_{\rm gap}$ project orthogonally onto this space. One realization of $P_w$ selects a single vertex in the first factor and acts by identity on the others. The squared coordinate of the normalized constant vector then gives

```math
PP_wP=\tfrac19 P.
```

For this witness with stipulated weight $\eta_w=1/8$, the first shift is

```math
\Delta_1=\eta_w/9={1\over72}.
```

**Second shift.** For coupling $B=\eta_w PP_w(I-P)$, the projector identity $P_w^2=P_w$ gives $BB^\dagger=\eta_w^2(1/9-1/81)P=P/648$. Substituting $I/2640$ for the complementary resolvent then gives the quoted scalar

```math
\Delta_2={1\over648\cdot2640}={1\over1710720}.
```

To justify this substitution one needs the complementary block, the evaluation point and control of any remainder. The [numerical check](../04_CERTIFICATES/vp_proton_terminal_destructive_readout.py#L14-L31) takes both shifts as inputs. It also adds the proposed bulk shift

```math
\Delta_{bulk}={2\over3}+\delta_0.
```

**Readout.** The resulting dimensionless sum is

```math
\lambda_{N\text{-core}}=2640+\Delta_1+\Delta_2+\Delta_{bulk}\simeq2640.79859012885.
```

**Precision.** The sum differs from the archived $2640.7985901288725$ by about $1.79\times10^{-11}$, inside the check's $2\times10^{-11}$ tolerance. This tests the addition. It leaves the Schur realization, physical subtraction and energy calibration open.

### 02.11.2 Terminal-destructive readout and the 306 action-cost theorem

Two counts give 306 on the specified scene. To use cardinalities consistently, write $v_j=|V_j|$ for the sizes of its three zones.

Take the same gap rule as in [§02.11.1](#02111-proof-cell-schur-complement-nucleon-core),

```math
\lambda_{B2}=2v_9(v_9+v_{11})v_{11}.
```

Let the terminal shell, active terminal degree and transport layer be

```math
v_{13}=13,
\qquad
d_{13}=v_9+v_{11}=9+11=20,
\qquad
v_{11}=11,
```

and assume that the stop and gauge directions remove as many dimensions as the adjacency rank,

```math
\operatorname{Rank}=3.
```

Compare the following two constructions.

First, the proposed terminal share plus the transport correction is

```math
\Delta_p^{terminal}
=
{\lambda_{B2}\over v_{13}}
+
{\lambda_{B2}\over v_{13}d_{13}v_{11}}
=
{3960\over13}
\left(1+{1\over20\cdot11}\right)
=306.
```

Second, use both signs of each address and the remaining transport directions. The proposed readout space is

```math
\mathcal H_{dest}
=
\mathcal H_{addr}^{\pm}\otimes\mathcal H_{tr}^{red},
```

with

```math
\dim\mathcal H_{addr}^{\pm}=2v_9=18,
\qquad
\dim\mathcal H_{tr}^{red}=d_{13}-\operatorname{Rank}=17.
```

For the chosen identity operator

```math
M_{dest}=I_{18}\otimes I_{17},
```

the **squared** Hilbert–Schmidt norm gives the proposed cost

```math
\boxed{
\Delta_{readout}^{306}
=
\operatorname{Tr}(M_{dest}^{\dagger}M_{dest})
=18\cdot17
=306.
}
```

How restrictive is equality? Take integral sizes $n,n+2,n+4$ with $n>0$, set $d=2n+2$ and supply the rule
$\lambda_{B2}=2nd(n+2)$. Let $r$ be an integer between 0 and $d$, the number of removed directions. The two expressions become

```math
\frac{2n\,[d(n+2)+1]}{n+4},\qquad 2n(d-r).
```

Cancelling $2n$ and clearing the denominator gives $d(n+2)+1+r(n+4)=d(n+4)$. With $2d-1=4n+3$ this becomes

$$
(4-r)(n+4)=13.
$$

Since $n+4\ge5$ and 13 is prime, [the only integral solution](../03_FORMALIZATION/D0/Matter/ProtonReadout306.lean#L13-L35) is $n=9,r=3$. Conversely $20\cdot11+1=221=17\cdot13$. Replacing the terminal divisor 13 by 12 at fixed gap and degree gives $331.5$ instead of 306.

The progression, gap rule and required equality are inputs. [Book 04 §04.13](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) adopts $\lambda_p=\lambda_{N\text{-core}}-306$ and $m_p/m_e=38\sqrt{\lambda_p}$.
A physical derivation still needs a measurement that subtracts this cost and a calibration of the scale. A neutron lifetime also needs dynamics.

## 02.12 Gauge, electroweak, lepton and CKM proof obligations

*Empirical comparison (Book 04).* Book 04 treats hypercharge, electromagnetic normalization, the QCD scale and lepton generations. Each application needs a specified representation, probe and scale.

For the [charge equations](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-fixed-representation-and-the-charge-equations) specify the representations of the fields. For [CKM](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0410-ckm-basis-selection-and-mixing) fix the mass basis, ordering, phase convention and return map before comparing entries.

## 02.13 Gauge and coefficient proof cells

### 02.13.1 Unique light gauge carrier

**Test of uniqueness.** The counts are the number of signed labels, the rank of the scene adjacency and one proposed section anchor,

```math
|\Omega_8|=8,\qquad \operatorname{Rank}=3,\qquad 1\text{ section anchor}.
```

Interpreting these counts as generator dimensions and imposing Lie rank four (one per role) gives the targets

```math
\dim\mathfrak g=8+3+1=12,
\qquad
\operatorname{rank}\mathfrak g=4=|ABCD|.
```

A compatible compact Lie algebra of factor ranks $2,1,1$ is

```math
\mathfrak g=\mathfrak{su}(3)\oplus\mathfrak{su}(2)\oplus\mathfrak u(1).
```

The same **total** dimension and rank also allow $\mathfrak{su}(2)^{\oplus4}$ with four factors of dimension three. Its centre is zero, while the displayed example has a one-dimensional centre. Thus the two counts leave inequivalent possibilities. Specify the factor or action requirements and, for the global group, the central quotient.

### 02.13.2 Lorentz and Einstein--Hilbert carrier

Suppose the real quadratic form has one positive time direction and three negative comparison directions in a diagonal basis. In the convention (positive, negative) its signature is

```math
(1,3).
```

A separate calculation uses the nonnegative scalar Laplace–Beltrami operator on a smooth closed **Riemannian** four-manifold. With scalar curvature $R$ in the [heat-kernel convention of §4.1](https://arxiv.org/pdf/hep-th/0306138#page=35), the small-time expansion is

```math
\operatorname{Tr} e^{-s\Delta_g}\sim(4\pi s)^{-2}\int_M(1+sR/6+O(s^2))\,d\operatorname{vol}_g\quad(s\downarrow0).
```

Lower-order terms can change the coefficient. At fixed finite dimension the heat trace instead tends to the dimension. [Book 07 §07.6](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#076-geometric-heat-trace-and-einstein-interface) separates the mesh and heat limits, Lorentzian interpretation and physical variation with matter.

### 02.13.3 Hypercharge and carrier weak angle

Use the four roles and adjacency rank three to **define** the coupling normalization $g_1^2=k_Y g_Y^2$ by

```math
k_Y={|ABCD|+1\over\operatorname{rank}(A)}={5\over3}.
```

If $g_1=g_2=g_U\ne0$ at the comparison scale, then

```math
g_1^2={5\over3}g_Y^2,
\qquad
g_Y^2={3\over5}g_U^2,
```

and the carrier weak angle is

```math
\sin^2\theta_W^{carrier}
={g_Y^2\over g_2^2+g_Y^2}
={{3/5}\over 1+3/5}={3\over8}.
```

This is $1/(1+k_Y)$. For $g_Y^2,g_2^2>0$, the value $3/8$ [forces](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean#L62-L96) $g_2^2=(5/3)g_Y^2$. The argument `g1sq` of `sin2ThetaW` is $g_Y^2$. In the [running law](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean#L98-L111), $\alpha_1=g_1^2/(4\pi)$ uses the rescaled coupling. The charge equations alone do not supply the common coupling. The [bare mass-ratio convention](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) uses $1-T_W/T_Z$. Comparison across scales needs explicit evolution and radiative corrections.

### 02.13.4 Electromagnetic runtime normalization

*Empirical comparison (Book 04).* The proposed topological value is

```math
\alpha_{top}^{-1}={359\over\varphi^2}-\varphi^{-5}\simeq137.035628095.
```

##### 02.13.h Seam closure holonomy (the Closure-Holonomy Law)

Here $\alpha_{D0}$ denotes a proposed coupling. [Book 01 §01.4a](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#014a-condensed-φ-quasicrystalline-support) uses that symbol for a fraction of a turn. Take 359 from the edge count $9\cdot11+11\cdot13+13\cdot9$. With the following additional choices the inverse coupling becomes

```math
\alpha_{D0}^{-1}=\alpha_{top}^{-1}+\varphi^{-17}\bigl(1+h_{KS}\,\sin\theta_{seam}\bigr)\simeq137.035999151.
```

**Which crossings count?** The constraints $m/n=12/5$ and $m+n=17$ [fix the address](../03_FORMALIZATION/D0/Synthesis/SeamReturnAddressRigidity.lean#L36-L56) $(12,5)$ (`D0-SEAM-RETURN-ADDRESS-RIGIDITY-001`). Without the total, all positive multiples work. A separate route to the exponent starts with a specified traversal.

- **Depth.** Assume twelve crossings used once each, multiplicative composition and the fifth-return factor $p^5$. For each larger weight $1/2\le x<1$ require $x(\mathbb Z+x\mathbb Z)=\mathbb Z+x\mathbb Z$ by both translations in [Book 06 §06.6.A](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split). Then [`heavy_branch_product`](../03_FORMALIZATION/D0/Phi.lean#L179-L185) gives $p^{12}$, hence $p^{17}$. [The toral identities](../03_FORMALIZATION/D0/Synthesis/ToralCompositionSeventeen.lean#L73-L121) give $p^5=\varphi^5-11$, $p^{12}=322-\varphi^{12}$. In the [signed trace convention](../03_FORMALIZATION/D0/Synthesis/ToralCompositionSeventeen.lean#L151-L173), $L_{17}=L_{12}L_5+L_7=3571$ but $\operatorname{Tr}(T^{17})=-3571$ (`D0-TORAL-COMPOSITION-SEVENTEEN-001`).
- **Rate.** [All powers of the rotation](../03_FORMALIZATION/D0/Spectral/SeamRateImport.lean#L43-L58) preserve norms (`D0-SEAM-HOLONOMY-001`). The rate $h_{KS}=\log\varphi$ is imported from the toral model. `D0-IF-KS-FORMULA-FIX-001` checks the absolute value of the expanding root. See [Book 01 §01.21.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01214-growth-rate-and-symbolic-coding) for the entropy assumptions.
- **Angle.** The [assumed balance](../03_FORMALIZATION/D0/Geometry/Pi0DiscreteAngle.lean#L25-L46) $\delta_0=3/(5\pi_0\varphi)$ gives $\pi_0=(6/5)\varphi^2$. Using a step $2-\varphi$ gives $\theta_{\rm seam}=2\pi_0(2-\varphi)=12/5$ in radians (`D0-PI0-DISCRETE-ANGLE-001`). Both the step and the normalization need justification.
- **Channel.** Let $Ge_0=e_1$, $Ge_1=-e_0$ and $`U(\theta)=\cos\theta\,I+\sin\theta\,G`$. A linear detector $L$ reads $\sin\theta$ for all angles exactly when $L(I)=0$ and $L(G)=1$. Evaluate at $0,\pi/2$ for necessity. The entries $(1,0)$ and $(0,1)$ have opposite signs ([sine_detector](../03_FORMALIZATION/D0/Spectral/SeamHolonomy.lean), `D0-Q8-SIN-CHANNEL-001`). The measurement must fix the orientation and scale.
- **Linear response.** For $Ne_0=0$ and $Ne_1=e_0$, $N^2=0$ gives $(I+sN)(I+tN)=I+(s+t)N$. The [first row sum](../03_FORMALIZATION/D0/Spectral/SeamTransportLinear.lean#L55-L78) is $1+s$ with $s=h_{KS}\sin\theta_{\rm seam}$ (`D0-ALPHA-HOLONOMY-LINEAR-FORM-001`). Restricting a three-cycle to one crossing is additional input. The [three-term response](../03_FORMALIZATION/D0/Matter/TickS3BaryonAsymmetry.lean#L18-L52) equals $3\delta_0$ exactly when the weights sum to three (`D0-BARYON-ASYMMETRY-DELTA0-001`). Both unit weights and $(9,11,13)/11$ work.

**Selection.** [Equivariance](../03_FORMALIZATION/D0/Synthesis/SeamCrossingWeightForced.lean#L143-L178) can equalize eleven weights. The same product $p^{12}$ still allows eleven copies of $w=2/3$ and $u=p(p/w)^{11}$ with $0<u<p<w<1$ (`D0-SEAM-CROSSING-WEIGHT-001`). This control drops the individual translation tests. Run [`vp_alpha_seam_form_forced.py`](../04_CERTIFICATES/vp_alpha_seam_form_forced.py#L66-L110) to obtain `HONEST-OPEN` (exit 2). With `--grant-ks-rate` it distinguishes the fixed formula from seven listed alternatives at tolerance $10^{-6}$. The toral input (`D0-FIBONACCI-IF-FORCING-001`) leaves the physical choice open (`D0-ALPHA-SEAM-FORM-FORCED-001`). [PMNS](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0446-ckmpmns-hierarchy-inversion-from-rank-nullity) requires a separate assignment.

**Comparison.** [`vp_seam_holonomy_alpha.py`](../04_CERTIFICATES/vp_seam_holonomy_alpha.py#L23-L46) gives `137.035999150979` (`D0-ALPHA-HOLONOMY-002`). Its acceptance tests use absolute error below $10^{-7}$ and relative correction error below $10^{-3}$. Substituting cosine, exponentiating the response or changing the depth to 16 or 18 each misses both reference values by more than $10^{-5}$.

| Reference for α⁻¹ | Recommended value | Formula minus reference | Difference divided by reference uncertainty |
|---|---:|---:|---:|
| [CODATA 2018](https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt) | 137.035999084(21) | +6.698 × 10⁻⁸ | +3.19 |
| [CODATA 2022](https://physics.nist.gov/cuu/pdf/JPCRD2022CODATA.pdf#page=44) | 137.035999177(21) | −2.602 × 10⁻⁸ | −1.24 |

Both editions give a standard uncertainty of $2.1\times10^{-8}$. The last column uses that uncertainty alone. Any value strictly between the two recommendations differs from each by less than $9.3\times10^{-8}$. The [proposed future test](../04_CERTIFICATES/vp_alpha_measurement_limit.py#L6-L32) (`D0-ALPHA-MEASUREMENT-LIMIT-001`) fixes $|x-137.035999151|<9.3\times10^{-8}$. With this rounded centre, the [open interval](../05_EXPERIMENTS/calibration_references/README.md#различающий-тест-для-следующей-редакции) runs from 137.035999058 to 137.035999244. Both historical values lie inside. The two interval endpoints fail. The inter-edition shift supplies no uncertainty model for D0.

#### Consistency seam: the gluing anomaly `Δα`

Compare the topological expression with a second algebraic expression

```math
\alpha_{alg}^{-1}={2^{11}\pi_0\over\varphi^8}+{2\delta_0\over3}.
```

Use the signed difference of [DeltaAlphaExact](../03_FORMALIZATION/D0/Spectral/DeltaAlphaExact.lean#L49-L71),

```math
\Delta_\alpha:=\alpha_{top}^{-1}-\alpha_{alg}^{-1}.
```

This number is negative. Its magnitude satisfies

```math
|\Delta_\alpha|\approx 4.1521686\cdot10^{-4}
\;<\;
\varepsilon^2=\varphi^{-16}\approx 4.53104\cdot10^{-4}.
```

In the basis $(1,\varphi)$ one has
```math
\alpha_{top}^{-1}=726-364\varphi,\qquad
\alpha_{alg}^{-1}=\tfrac{159739}{5}-\tfrac{294902}{15}\varphi,\qquad
\Delta_\alpha=-\tfrac{156109}{5}+\tfrac{289442}{15}\varphi.
```

Irrationality of $\varphi$ and its nonzero coefficient exclude equality. With $\varphi=(1+\sqrt5)/2$, the [strict bounds](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L68-L90) follow by squaring the positive sides of $614107<274637\sqrt5$ and $144721\sqrt5<323606$. [`vp_delta_alpha_exact.py`](../04_CERTIFICATES/vp_delta_alpha_exact.py#L9-L21) checks sign and bound with $\varphi^{-16}=1597-987\varphi$. For $u=\varphi^{-3}=2\delta_0$ the [polynomial](../03_FORMALIZATION/D0/Spectral/DeltaAlphaMoment.lean#L34-L72) is
```math
\alpha_{alg}^{-1}=\mu_2u^2+\mu_1u,\qquad \mu_2=2^{11}\pi_0/\varphi^2=12288/5,\qquad \mu_1=1/3,\qquad \mu_0=0.
```

**What is counted?** The [normalized trace](../04_CERTIFICATES/vp_alpha_mu1_rank_trace.py) of a rank-one projector in dimension three is $1/3$. The identity gives one (`D0-ALPHA-MU1-RANKTRACE-001`). From the empty record, the ability to toggle each of eleven bits independently reaches every subset.
Counting each once at weight $6/5$ gives $\mu_2$. [Permutations](../04_CERTIFICATES/vp_alpha_mu2_full_ledger.py) also preserve the even subsets, whose trace is $6144/5$ (`D0-ALPHA-MU2-FULL-LEDGER-001`, [`vp_cvft_clifford_fock_capacity.py`](../04_CERTIFICATES/vp_cvft_clifford_fock_capacity.py)). The physical preparation, trace and weight require justification.

**Can these be successive moments?** On vertices, adjacency and degree commute with the zone projector, so [both mixed blocks vanish](../04_CERTIFICATES/vp_alpha_seam_location.py) (`D0-ALPHA-SEAM-LOCATION-001`). [`D0-EQUIVARIANT-SEAM-NOGO-001`](../03_FORMALIZATION/D0/Synthesis/EquivariantSeamNoGo.lean#L167-L177) extends this to rational matrices invariant under all within-zone swaps. On another carrier, for $`|z|>\|D\|`$, expand $A+B(zI-D)^{-1}C=A+\sum_{k\ge0}z^{-k-1}BD^kC$ as in [§02.15.1](#02151-finite-feshbach-and-the-profinite-tower) (`D0-GENERATIVE-DYNAMICS-001`). With $`B=C^*`$ and $`D=D^*`$, the traces of the first three correction coefficients are $`M_1=\|C\|_F^2`$, $M_2=\langle C,DC\rangle_F$, $`M_3=\|DC\|_F^2`$. If $M_3=0$, then $DC=0$ and $M_2=0$.

Even without truncation, Cauchy–Schwarz gives $`|M_2|\le\|D\|M_1`$. On the line graph of the 359 edges a row for edge $ij$ sums to $d_i+d_j-2\le44$. Symmetry and nonnegative entries bound the operator norm and every orthogonal compression by 44. Thus $\mu_2/\mu_1=36864/5$ is impossible with one common trace scale (`D0-ALPHA-SEAM-REALIZATION-NOGO-001`, [`vp_alpha_edge_moment_witness.py`](../04_CERTIFICATES/vp_alpha_edge_moment_witness.py#L33-L70)). Directed operators or different normalizations need separate checks.

`D0-DELTA-ALPHA-MOMENT-001` and [`vp_delta_alpha_pi0_moment.py`](../04_CERTIFICATES/vp_delta_alpha_pi0_moment.py) verify the polynomial. For example, [trace theorem 1](https://arxiv.org/pdf/1210.3423#page=3) concerns compactly based pseudodifferential operators of order $-d$ on $\mathbb R^d$. The [conditional bridge](../03_FORMALIZATION/D0/Bridge/DixmierTraceBridge.lean#L14-L26) still requires the physical operator and the normalized multiplicity identity (`D0-DIXMIER-RESIDUE-OWNER-001`, `ASSUMP-DIXMIER-TRACE`).

**Checks.** `D0-ALPHA-ALG-CLOSED-001` and `vp_alpha_alg_closed.py` evaluate the second expression. `D0-DELTA-ALPHA-EXACT-001`, `D0-DELTA-ALPHA-SEAM-CLOSED-001` and `vp_delta_alpha_seam_closed.py` concern the algebraic difference. Its square can enter a sterile-sector hypothesis. A mass needs an additional scale.

**Two residuals.** The identity $\xi_5=\varphi^5-11=\varphi^{-5}=5\varphi-8$ is exact (`D0-XI5-TORUS-DEFECT-001`). The distance from $\alpha_{top}^{-1}$ to the 2018 benchmark is about $3.71\times10^{-4}$. The algebraic gap is about $4.15\times10^{-4}$. Under `ASSUMP-LINDEMANN-LNPHI`, [`D0.Spectral.delta_alpha_residue_route_blocked`](../03_FORMALIZATION/D0/Spectral/DeltaAlphaResidueBlocked.lean#L55-L69) excludes $1/\log\varphi$ from $\mathbb Q(\varphi)$ (`D0-CVFT-F1`). The same exclusion holds after multiplication by a **nonzero algebraic** coefficient. An unrestricted multiplier could cancel the logarithm.

### 02.13.5 QCD runtime and archive scale

Take the following model for the dimensionless strong coupling at $M_Z$. Write $r$ for the adjacency rank and $d_9$ for the degree of a vertex in $V_9$.

```math
\alpha_s^{D0}(M_Z)=
2|\Omega_8|\alpha_{D0}q_{\rm mass}^{-6}
\left({\pi_0\over\pi}\right)^{2d_9-2/r}.
```

The counts and factors are

```math
|\Omega_8|=8,\qquad r=3,\qquad d_9=11+13=24,
```

```math
q_{\rm mass}=(1+\delta_0^3)^{-1}\simeq0.9983582475962778,
\qquad
\pi_0={6\over5}\varphi^2\simeq3.1416407864998738.
```

Using the reciprocal of the corrected value in [§02.13.h](#0213h-seam-closure-holonomy-the-closure-holonomy-law), exponent $142/3$ and $g_3=\sqrt{4\pi\alpha_s}$ gives

```math
\alpha_s^{D0}(M_Z)\simeq0.11799994386,
\qquad
g_3^{D0}\simeq1.2177154951.
```

The [energy calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) $\Lambda_{\rm act}\simeq19.4179601263$ MeV and the [additional mass factor](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03192-solving-the-coupled-boundary-problem) give a separate model scale

```math
\Lambda_{QCD}^{D0}=\Lambda_{\rm act}\varphi^5q_{\rm mass}^{-(d_9+2r)}\simeq226.229640\,\mathrm{MeV}.
```

Identifying this with a measured QCD scale needs a renormalization scheme and matching prescription. For a separate [colour test](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0412-qcd-runtime-and-confinement-grammar), take fundamental quarks and conjugate antiquarks. The centre element $\exp(2\pi i/3)I$ acts by opposite phases on them. A singlet must be invariant, hence

```math
(n_q-n_{\bar q})\bmod3=0.
```

#### Why `π_0` and not `π` in the runtime: the counter-term ban

The algebraic $\pi_0$ comes from the proposed balance in [§02.13.h](#0213h-seam-closure-holonomy-the-closure-holonomy-law). Ordinary $\pi$ enters the conventional angular normalization. Replacing $\pi_0$ by $\pi$ sets the entire angular factor to one. This changes the formula, without proving that the original choice is necessary.

**Reproducibility.** Suppose a correction uses

```math
F_k^{new}=F_k+\sum_{n=1}^{N(k)}c_n\,G_{n,k}.
```

List fitted $c_n$ as inputs. For compatible domains and a common target, $F_{k-1}\circ\pi_{k\to k-1}=F_k$ is exact factorization. On any compatible thread all values must agree. Values $1/(k+1)$ on a single thread converge to zero without satisfying this identity.

**Error accounting.** Suppose

```math
A_k=B+C_k+r_k,
```

where $B$ is fixed, $C_k$ is specified by the model and $|r_k|\le K\kappa_k$ for fixed $K\ge0$ and $\kappa_k\to0$. Thus $A_k-C_k\to B$, and $A_k\to B$ holds exactly when $C_k\to0$.

**Uniqueness.** A convergent sequence of real values has one limit. To identify a continuum observable one must supply the sequence and show that admissible refinements agree. The two fixed numbers `π₀` and `π` are insufficient for that step.

### 02.13.6 Analytic proof cell for the electromagnetic residual exponent

Count the four roles and eight signed labels by their cardinalities as in [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0171-terminal-two-port-realization-of-abcd).

The leading rational part is

```math
{5\over 8}={|ABCD|+1\over |\Omega_8|}={4+1\over 8}.
```

The numerator counts the four terminal readout roles plus a unit section. The denominator counts the signed terminal labels.

The finite-cell correction is

```math
{1\over384}={1\over |\Omega_8|\,|ABCD|\,\dim\mathfrak g_{light}}
={1\over 8\cdot4\cdot12},
```

where

```math
\dim\mathfrak g_{light}=\dim\mathfrak{su}(3)+\dim\mathfrak{su}(2)+\dim\mathfrak u(1)=8+3+1=12.
```

Weighting this reciprocal count by the half-gap gives the proposed residual exponent of [§02.19.4](#02194-electromagnetic-residual-exponent),

```math
\eta_{EM}={5\over8}+{\delta_0\over384}.
```

This gives $\eta_{EM}\simeq0.62530738$. It is separate from the depth 17 of [§02.13.h](#0213h-seam-closure-holonomy-the-closure-holonomy-law). An operator derivation must justify the combination of counts and test competing choices.

### 02.13.7 Laboratory isolation operator lemma

<a name="lemma-219-laboratory-projector-bound"></a>Lemma 2.19 in §02.13.7 compares nested orthogonal projections on one space with the same evolution. The larger active space may include inputs inaccessible to the laboratory.

**Clock-Sector Hypothesis 2.13A.** In this sector assume $F_N=\varphi^{-2}P_N$. The estimate below only needs the corresponding lower bound on laboratory inputs.

The underlying projection inequality holds for any common tick.

[LEM] Laboratory Projector Bound 2.19 [^b02-38].  Let `Π_lab≤P_N` be the laboratory projector and split the environment as

```math
Q_{env}=I-\Pi_{lab}=Q_N+(P_N-\Pi_{lab}).
```

Define the laboratory feedback operator

```math
F_{lab}=\Pi_{lab}U^\dagger Q_{env}U\Pi_{lab}
```

and use the zero extension of [§02.0](#020-active-mathematical-spine). Then

```math
F_{lab}\succeq\Pi_{lab}F_N\Pi_{lab}.
```

*Proof.* Since `P_N Π_lab=Π_lab`, subtracting the compressed operator cancels the `Q_N` term. The remaining difference is

```math
\Pi_{lab}U^\dagger(P_N-\Pi_{lab})U\Pi_{lab}=K^\dagger K\succeq0,
```

where `K=(P_N−Π_lab)UΠ_lab` and `P_N−Π_lab` is itself an orthogonal projector.

In particular, $\Pi_{\rm lab}F_N\Pi_{\rm lab}\succeq\varphi^{-2}\Pi_{\rm lab}$ suffices for $F_{\rm lab}\succeq\varphi^{-2}\Pi_{\rm lab}$. Equality in the projection bound holds exactly when $K=0$. With no lower-bound hypothesis the identity tick gives zero.

**Finite moments.** [`D0-ALPHA-ZETA-RESIDUE-001`](../03_FORMALIZATION/D0/Spectral/ZetaResidueAlpha.lean#L31-L59) takes 358 edge levels $p^2$ and one $p^2-p^5$. At 0 the zeta sum counts 359 and at $-1$ it gives $\alpha_{\rm top}^{-1}$. In contrast, [`feshbachFiniteResidue`](../03_FORMALIZATION/D0/Spectral/AlphaFeshbachDixmierOwner.lean#L41-L86) is defined as the polynomial for $\alpha_{\rm alg}^{-1}$ (`D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001`, `D0-DELTA-ALPHA-MOMENT-001`, [check](../04_CERTIFICATES/vp_alpha_feshbach_residue_finite_sum.py)). This definition supplies no contour. For a finite meromorphic matrix $W$ regular and invertible on a positively oriented simple closed contour, Jacobi's formula and the argument principle give $`(2\pi i)^{-1}\oint\operatorname{Tr}(W^{-1}W')\,dz`$ equal to zeros minus poles of $\det W$ inside, counted with multiplicity. An integer cannot equal this irrational polynomial value.

**Normalization.** Subtracting a fixed polynomial from two references preserves their difference ([`D0-ALPHA-RESIDUE-DELTA-NORMALIZATION-NOGO-001`](../03_FORMALIZATION/D0/Spectral/DeltaAlphaNormalizationNoGo.lean#L100-L135), `D0.Spectral.DeltaAlphaNormalizationNoGo`, `vp_alpha_residue_delta_normalization_nogo.py`). The [unit coefficient test](../03_FORMALIZATION/D0/Spectral/AlphaAnalyticFormalismBoundary.lean#L4-L17) gives $1/(3\log\varphi)\ne12288/5$ (`D0-ALPHA-ANALYTIC-FORMALISM-BOUNDARY-001`, [§02.0](#020-active-mathematical-spine)). The trace realization is open (`D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`, `D0-DIXMIER-RESIDUE-OWNER-001`). [Squaring](../04_CERTIFICATES/vp_neutrino_delta_alpha_norm_square.py) $\Delta_\alpha$ is exact (`D0-NEUTRINO-DELTA-ALPHA-NORM-SQUARE-001`). Its interpretation as a probability is a further hypothesis.

**Finite heat trace.** For any finite spectrum, [the sum of exponentials](../03_FORMALIZATION/D0/Spectral/DixmierFeshbachFiniteHeatTrace.lean#L15-L46) is entire. With thirty levels $\Theta(0)=30$ and $s\Theta(s)\to0$. For $s>0$ the infinite sum $\sum_{k\ge1}e^{-sk}=1/(e^s-1)$ instead gives a limit of one after multiplication by $s$. This comparison supplies no residue for the physical archive (`D0-DIXMIER-FESHBACH-FINITE-HEATTRACE-001`, `D0.Spectral.DixmierFeshbachFiniteHeatTrace`, `vp_dixmier_feshbach_finite_heattrace.py`).

**Delay.** For $\rho(QUQ)<1$ the Neumann series converges at unit parameter. [Book 06 §06.8.F](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#068f-the-feshbachschur-archive-circulation-delay) separates the direct term $PUP$ from $PUQ(QUQ)^kQUP$. The [formal index](../03_FORMALIZATION/D0/Evolution/FeshbachSchurTimeDelayOwner.lean#L74-L95) counts $k$ internal factors, hence $k+2$ ticks including entry and exit (`D0-FESHBACH-SCHUR-TIME-DELAY-OWNER-001`, `D0-STATIC-TO-DYNAMICS-OWNER-001`).

## 02.14 Carrier, coefficient and gravity proof blocks

Map each construction to its proposed carrier separately. For the gauge and Lorentzian inputs see [§02.13](#0213-gauge-and-coefficient-proof-cells), for the Einstein–Hilbert term [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#076-geometric-heat-trace-and-einstein-interface) and for the F-theory proposal [Book 00](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0012-bridge-austerity).

Adopt units with

```math
c_{D0}=1,
\qquad
\ell_0/\tau_0=c_{D0}.
```

The ratio fixes only a relative scale. In [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units), $\tau_0=h/\Lambda_{\rm act}$ and $\ell_0=c\tau_0$ use the external electron rest energy in $\Lambda_{\rm act}$. Report any use of particle masses, $G_N$, $H_0$ or other data as inputs.

## 02.15 Archive pressure and spectral transfer

Fix the static coefficient, the operator $L_D$, the window defining the shape $S_{\rm DE}$ and the transfer $\mathcal T$ from that shape to the measured quantity. [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0810-coefficients-and-observables) asks which normalizations survive that transfer.
For example, the [golden language](#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg) excludes `11`. Its incidence matrix `[[1,1],[1,0]]` fixes a positive profile but leaves the choice of operator in this chain open.
```math
C_{\rm static}^{D0}\to L_D\to\operatorname{Spec}(L_D)\to S_{\rm DE}(u)\to\mathcal T_{\mathcal O}^{D0}\to\mathcal O_{\rm obs}.
```

**What a cover preserves.** For finite nonempty sets and $p:H\to V$, the ratio of pushed uniform mass to uniform mass at $v$ is $|p^{-1}(v)||V|/|H|$. Summing fibre sizes gives $|H|$, so the mean ratio is one even without surjectivity. A constant ratio must therefore be one. The spectral product $(3/2-\sqrt{10}/40)(3/2+\sqrt{10}/40)=359/160$ [cannot be this constant](../03_FORMALIZATION/D0/Integration/V15/Refinement.lean#L21-L76) (`D0-ARCHIVE-REGULAR-REFINEMENT-NOGO-001`). Regularity and contraction need the actual maps.

### 02.15.1 Finite Feshbach and the profinite tower

For a matrix $M$ with block rows $(A,B)$ and $(C,D)$ and $z$ outside the spectrum of $D$, block elimination gives $\det(M-zI)=\det(D-zI)\det(A-zI-B(D-zI)^{-1}C)$. In the [five-dimensional example](../04_CERTIFICATES/vp_feshbach_schur_dynamics.py#L11-L36) the effective block has a double pole at 1, yet $\det(M-I)=11$. [`D0-FESHBACH-SCHUR-FACTORIZATION-V15`](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean#L148-L155) checks a separate four-dimensional case. [Restriction can hold without intertwining](../03_FORMALIZATION/D0/Claims/GluingAnomalyTime.lean#L41-L60) (`D0-GENERATIVE-DYNAMICS-001`). None of these identities realizes the residue in [§02.13.7](#02137-laboratory-isolation-operator-lemma).
On the [proposed tower](../03_FORMALIZATION/D0/Spectral/AlphaProfiniteSpectralTower.lean#L64-L98), $2^{11}\sum_{N\ge0}\varphi^{-3N}=1024\varphi^2$ since $1-\varphi^{-3}=2\varphi^{-2}$ (`D0-ALPHA-PROFINITE-SPECTRAL-TOWER-OWNER-001`). The partial sums through $M$ are bounded and $\log(1+2^{11}(M+1))\to\infty$, giving [limit zero](../03_FORMALIZATION/D0/Spectral/AlphaProfiniteTowerNoGo.lean#L58-L88) for their ratio (`D0-ALPHA-PROFINITE-TOWER-NOGO-001`).
### 02.15.2 Bratteli refinement and the finite Dirac-compatible leg

For binary words forbidding `11` the continuation matrix is `[[1,1],[1,0]]`. Its [positive normalized profile](../03_FORMALIZATION/D0/Algebra/FibonacciPerronTraceCanonicity.lean#L46-L55) solves $x+y=rx$, $x=ry$, $x+y=1$. Thus $r^2=r+1$ and [uniquely](../03_FORMALIZATION/D0/Algebra/FibonacciPerronTraceCanonicity.lean#L105-L130) (`D0-FIBONACCI-PERRON-PROFILE-CANONICITY-001`) $r=\varphi$, $(x,y)=(p,p^2)$ with $p=\varphi^{-1}$ (`D0-BRATTELI-FIBONACCI-REFINEMENT-OWNER-001`, `D0-PERRON-SCALE-FLOW-OWNER-001`). Using this eigenvalue as a spectral scale is a further choice (`D0-CANONICAL-RENORMALIZATION-SPECTRAL-TOWER-001`).

**A compatible tower on words.** Split the words of length $N+1$ by their last digit. The block sizes start at $(a,b)=(1,1)$ and grow to $(a+b,a)$. On $H_N=\mathbb C^a\oplus\mathbb C^b$ let $A_N=M_a(\mathbb C)\oplus M_b(\mathbb C)$ act blockwise. Appending 0 to every word fills the next first block. Only words ending in 0 can append 1. Choose

$$
\iota_N(A,B)=(\operatorname{diag}(A,B), A),\qquad J_N x=(x,0),\qquad D_0=0,\qquad D_{N+1}=D_N\oplus (N+1)I_a.
$$

The inclusion preserves multiplication, adjoint and identity. Block multiplication gives $J_N^*J_N=I$, $\iota_N(T)J_N=J_NT$ and $D_{N+1}J_N=J_ND_N$. At every step the previous spectrum is retained and the new eigenvalue has multiplicity $a$. The dimensions $2,3,5,8,13$ belong to the **word spaces**. The algebra and faithful finite trace GNS dimensions are $2,5,13,34,89$. The [first four levels](../03_FORMALIZATION/D0/VNext/AFD0LaplacianComparisonNoGo.lean#L27-L33) skip 33 (`D0-VNEXT-ISOMETRIC-DIRAC-TOWER-NOGO-001`). The all-level argument follows in [§02.15.3](#02153-scene-matched-owners-and-spectral-obstructions).

On the completion of the union along $J_N$ the diagonal operator with domain $`\sum_k k^2\|x_k\|^2<\infty`$ in grade coordinates is self-adjoint. Its resolvent at $i$ is compact by truncation since each grade is finite and $|k-i|^{-1}\to0$. For $T\in A_N$ the next commutator is $[D_N,T]\oplus0$. Thus every element of the algebraic union preserves the domain and has a bounded commutator. The representations are faithful at each stage and preserve the operator norm.

**Metric obstruction.** Take $p=(1,0)\in A_0$. It commutes with $D_0$, hence with $D$ under all inclusions. The vector states of the two embedded initial basis vectors evaluate $tp$ at $t$ and $0$. Since $`\|[D,tp]\|=0`$ for every real $t$, their distance defined by the commutator unit ball is infinite. Changing just the scalar eigenvalue of each new block leaves this obstruction intact. [Antonescu and Christensen, Theorem 2.1](https://arxiv.org/pdf/math/0309044#page=5), use a cyclic separating vector and a choice of eigenvalues for a different AF construction.

**Scope of `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001`.** The [embedding](../04_CERTIFICATES/vp_inductive_spectral_triple_isometric_leg.py) and [representation](../04_CERTIFICATES/vp_inductive_spectral_triple_tower.py) checks replay the first four transitions. The argument above applies to the auxiliary word spaces. Relating them to the downward maps of `D0-ARCHIVE-LIGHTPROFINITE-001` and obtaining a physical metric remain open. `ASSUMP-CONNES-RECONSTRUCTION` supplies no such identification.

### 02.15.3 Scene-matched owners and spectral obstructions

Compare three operations separately. We can eliminate a zone of the graph, compress its Laplacian by an isometry, or identify spaces by counting dimensions. The tests below give the scope of the obstructions summarized by [`vp_vnext_scene_matched_owners_derived_nogo.py`](../04_CERTIFICATES/vp_vnext_scene_matched_owners_derived_nogo.py#L124-L150).

**Within the scene.** In the combinatorial Laplacian $L=D-A$ eliminate the zone of size 13. Its diagonal block is $20I_{13}$ and the cross block has every entry $-1$. For $z\ne20$ the effective operator on the other 20 vertices is $W(z)=L_{bb}-13\mathbf1\mathbf1^\top/(20-z)$. Since $L_{bb}\mathbf1=13\mathbf1$, the eigenvalue **on the constant vector** varies as $-13z/(20-z)$. Orthogonal modes are unchanged. At $z=0$ the eigenvalues $0,22,24,33$ have multiplicities $1,10,8,1$ (`D0-VNEXT-AF-D0-FESHBACH-COMPRESSION-OWNER-001`, [finite check](../04_CERTIFICATES/vp_vnext_scene_feshbach_compression_owner.py)).

**Between carriers.** Order the 33 eigenvalues $d_i$ of $L$ increasingly. For a single isometry $V$ into this space take the proposed spectrum $\mu$ of $V^*LV$ to be the first $k$ entries of $0,c\varphi^2,c\varphi^2,c\varphi^2,c\varphi^4,\ldots$ with $c>0$. Interlacing requires $d_i\le\mu_i\le d_{i+33-k}$. For $k\ge5$ the second and fifth entries require $20/\varphi^2\le c\le33/\varphi^4$, impossible since $20\varphi^2>33$. For $k\le4$ choose the zero mode and up to three modes at 20, so $c=20/\varphi^2$ works. [This check](../04_CERTIFICATES/vp_vnext2_scene_spectral_lift_interlacing_nogo.py#L30-L78) leaves open a completely positive map using a larger space.

**Spectrum.** For a zero-sum vector supported in zone $i$, the adjacency term vanishes and $L$ acts by $33-n_i$. For a vector constant within each zone, $(Lx)_v=33x_v-\sum_w x_w$. Thus the constant line gives zero and the two remaining zone-constant modes give 33. The [five bands](../03_FORMALIZATION/D0/VNext2/SceneLaplacianSpectrumForced.lean#L41-L64) are `0¹,20¹²,22¹⁰,24⁸,33²` (`D0-SCENE-LAPLACIAN-SPECTRUM-FORCED-001`, `D0.VNext2.SceneLaplacianSpectrumForced`, [`vp_scene_laplacian_spectrum_forced.py`](../04_CERTIFICATES/vp_scene_laplacian_spectrum_forced.py)).
- An [anchor comparison](../03_FORMALIZATION/D0/VNext/AFSceneAnchorDimensionAudit.lean#L41-L47) confronts 33 vertices with $5^2+3^2=34$ matrix coordinates (`D0-VNEXT-33-SCENE-ANCHOR-OWNER-001`). Subtracting one only matches total dimensions.
- **Dimension.** In [§02.15.2](#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg) the algebra $M_a\oplus M_b$ at level $n$ has dimension $a^2+b^2=F_{n+2}^2+F_{n+1}^2=F_{2n+3}$, [never 33](../03_FORMALIZATION/D0/VNext/AFD0LaplacianComparisonNoGo.lean#L69-L89). Subtracting one gives $\sum_{j=1}^{n+1}F_{2j}$ by telescoping. [Strict growth](../03_FORMALIZATION/D0/VNext2/SceneDimEvenFibonacci.lean#L22-L45) gives 33 only at $n=3$ (`D0-SCENE-DIM-EVEN-FIBONACCI-FORCING-001`, `vp_scene_dim_even_fibonacci_forcing.py`). The increments $1,3,8,21$ differ from the five Laplacian multiplicities. For the assumptions see [the routes](../02_REGISTRY/forcing_routes.json) and [Book 01 §01.19a.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0119a4-what-the-carrier-checks-establish).
- An affine change of the four spectral values for these increments yields at most four distinct values. No scale matches the five scene bands [under this identification](../04_CERTIFICATES/vp_vnext_joint_dirac_scale_selection.py) (`D0-VNEXT-JOINT-DIRAC-SCALE-SELECTION-OWNER-001`).
- **Scale.** [`D0.VNext2.CanonicalDiracCovariance`](../03_FORMALIZATION/D0/VNext2/CanonicalDiracCovariance.lean#L16-L43) assumes the step ratio $\varphi$. Iteration gives $\lambda_N=\lambda_0\varphi^N$, leaving $\lambda_0$ free. For $\lambda_0\ne0$ the ratio is independent of the base value (`vp_vnext2_canonical_dirac_covariance_owner.py`). Counting paths gives [ratios](../04_CERTIFICATES/vp_vnext2_scene_native_scale_cocycles.py) $7854/359$ or $7495/359$ from one edge to two, depending on the rule in [§02.15.5](#02155-what-an-endpoint-forgets) (`D0-VNEXT2-DIRAC-COVARIANCE-MAXIMALITY-NOGO-001`). They measure growth of counts only. The choice of a history carrier and a map intertwining its operators remains open (`D0-VNEXT2-SCENE-DIRAC-COVARIANCE-OWNER-001`, `D0-VNEXT-ISOMETRIC-DIRAC-TOWER-OWNER-001`).

### 02.15.4 AF/GNS tower and its formal boundary

* **Finite trace.** [FibonacciAFTower](../03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean#L37-L57) records the initial algebra dimensions `2,5,13,34,89`, two scalar identities and the square of the incidence matrix (`D0-FIBONACCI-AF-TOWER-OWNER-001`). For [§02.15.2](#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg) use ordinary matrix traces and set $\tau_N(A,B)=\varphi^{-N}(p\operatorname{Tr}A+p^2\operatorname{Tr}B)$. Since $p+p^2=1$ and $p=\varphi^{-1}$, substitution gives $\tau_{N+1}(\operatorname{diag}(A,B),A)=\tau_N(A,B)$. Normalization follows from $\tau_0(1,1)=1$. Both weights are positive, so $\tau_N(T^*T)$ is a squared norm. The inclusion preserves it by multiplication, adjoint and trace preservation. [`gns_refinement_isometry`](../03_FORMALIZATION/D0/VNext/PerronGNSTower.lean#L20-L28) and `D0.VNext.PerronGNSTower.perron_gns_tower_owner` state the trace-form identity for real-valued functions with the indicated hypotheses (`D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001`).

* **Limit.** A tower needs compatible inclusions and traces. For block weights $(\varphi^{a-3})^n$ with natural $a$, [the series](../03_FORMALIZATION/D0/Spectral/SubcriticalTraceClass.lean#L40-L70) converges exactly for $a\le2$. At $a=3$ every term is one (`D0-SUBCRITICAL-TRACE-CLASS-001`). Applying this to an operator requires its multiplicities and singular values. Residue normalization (`D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`), scale choice (`D0-VNEXT-MARTINGALE-DIRAC-OWNER-001`) and dimension matching (`D0-VNEXT-DIRAC-LAPLACIAN-COMPATIBILITY-OWNER-001`) remain separate checks.

* **The 34-to-33 proposal.** The [two-block equation](../03_FORMALIZATION/D0/VNext/AFReductionExhaustion.lean#L44-L69) $a^2+b^2=34$ with integers $a\ge b\ge1$ gives $(5,3)$. Keeping the two traceless blocks and one central line leaves $24,8,1$ dimensions. More generally none of $9,11,13$ equals 1 or $d^2-1$ for integral $d$, [excluding every reduction of this form](../03_FORMALIZATION/D0/VNext/AFReductionExhaustion.lean#L98-L126) (`D0-AF-REDUCTION-EXHAUSTION-001`). The line alone [excludes every permutation](../03_FORMALIZATION/D0/VNext/AFOneDimensionalReductionClassification.lean) of $9,11,13$ (`D0-VNEXT-AF-ONE-DIMENSIONAL-REDUCTION-CLASSIFICATION-001`, `D0-VNEXT-CANONICAL-XI-ANCHOR-OWNER-001`). Separately the [spectral lists](../03_FORMALIZATION/D0/VNext/AFD0SpectralInvariantComparison.lean#L31-L57) have four and five bands (`D0-VNEXT-AF-D0-SPECTRAL-COMPRESSION-OWNER-001`). These tests exclude identifications preserving the respective decompositions (`D0-VNEXT-33-SCENE-ANCHOR-NOGO-001`).
* The directed-edge checks labelled §02.15.4 in [the finite tests](../04_CERTIFICATES/vp_vnext2_scene_native_maximality.py) use the walks and measures of [§02.15.5](#02155-what-an-endpoint-forgets).
### 02.15.5 What an endpoint forgets

**Which paths?** A family of valid walks on the 33 vertices that contains all singletons and edges and is closed under concatenation gives [all walks](../03_FORMALIZATION/D0/VNext2/ScenePathHistoryCanonicity.lean#L135-L157) (W). For extension decisions [endpoint locality and agreement with adjacency on singletons](../03_FORMALIZATION/D0/Extensions/SceneEndpointLocalRefinement.lean#L54-L96) suffice. Excluding immediate returns (NB) needs the previous vertex. Counting by the middle vertex gives [depth-two totals](../03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean#L17-L34) $\sum_v d_v^2=15708$ and $\sum_v d_v(d_v-1)=14990$. The difference counts all 718 directed edges, also $\operatorname{Tr}L$ (`D0-VNEXT2-SCENE-FINGERPRINT-OWNER-001`, `D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001`).

**Which mass?** For W choose the [positive Perron profile](../03_FORMALIZATION/D0/VNext2/ScenePerronTraceCanonicity.lean#L353-L364). For $\rho>0$ the equation $\rho^2=359+2574/\rho$ compares a strictly increasing function with a strictly decreasing one. They cross once, above 20. Give a walk of length $n$ ending at $v$ in a part of size $s$ mass $\rho^{-n}r_v$, where $r_v=1/(\rho+s)$. Clearing denominators in $\sum_{s=9,11,13}s/(\rho+s)=1$ recovers $\rho^3=359\rho+2574$. The sum over neighbors is $1-sr_v=\rho r_v$, so the children split the parent's mass exactly.

**How many modes?** Summing those weights over all $N_n$ paths gives one. Hence $(\rho+9)\rho^n\le N_n\le(\rho+13)\rho^n$. Since $\varphi^4=3\varphi+2<20$, [the ratio](../03_FORMALIZATION/D0/Continuum/SceneHistoryWeyl4Compatibility.lean#L100-L129) $N_n/(\varphi^n)^4$ diverges. Assigning a mode to every path at this scale violates the four-dimensional count. A different scale or a reduction needs its own justification.

**Which tests?** On [directed edges](../04_CERTIFICATES/scene_history.py) set $Jg(u,v)=g(v)$ and let $C$ average incoming edges uniformly. [Then $`CJ=I`$ for the endpoint lift](../03_FORMALIZATION/D0/VNext2/SceneEndpointReynoldsExpectation.lean#L79-L110). Let $P$ average vertex neighbors and $U$ average allowed successors $(v,w)$ under W or NB. Under NB each neighbor survives $d_v-1$ of $d_v$ incoming edges and receives weight $1/(d_v-1)$ when allowed. Thus $CUJ=P$ for both. Only W has $UJ=JP$. At $(u,v)$ take $g$ to indicate $u$. NB gives 0 instead of $1/d_v$. Inserting $I=JC+(I-JC)$ gives $CU^2J-P^2=CU(I-JC)UJ$.

Start at a vertex in the part of size 9. Under W [two uniform steps](../04_CERTIFICATES/vp_vnext2_scene_spectral_intertwining.py) return with probability $(11/22+13/20)/24=23/480$. Counting [whole walks uniformly](../03_FORMALIZATION/D0/VNext2/SceneHistoryPerronTrace.lean#L65-L104) gives $24/(11\cdot22+13\cdot20)=12/251$. NB gives zero, a [memory correction](../04_CERTIFICATES/vp_vnext2_scene_native_feshbach_lift.py) of $-23/480$ to the two-step diagonal. With this preparation the identity after one step fails to extend to all words, a limitation of the kind tested in [§02.3](#023-proof-ownership-rule). A full reduced resolvent still requires a transfer (`D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001`).

**Which average?** [Support, symmetry within each fibre and normalization](../03_FORMALIZATION/D0/VNext2/GenericEndpointExpectationCanonicity.lean#L44-L91) force each rational weight on a fibre of size $m$ to equal $1/m$ for a finite surjection. Without full fibre symmetry, [condition on the same endpoint](../04_CERTIFICATES/vp_vnext2_endpoint_conditional_expectation.py). Given an endpoint in the part of size nine, the preceding vertex has degree 22 with probability $11/24$ under uniform edges and $(11/22)/(11/22+13/20)=10/23$ under uniform origins followed by a uniform step. Under NB the next degree-22 probability changes from $11/24$ to $(11-10/23)/23=243/529$ (`D0-VNEXT2-SCENE-XI-INTERTWINER-OWNER-001`). These tests leave the physical clock and measure open.

| Input varied or kept fixed | Evidence and its limit |
|---|---|
| Closure under joining versus extension based on the endpoint | [`D0-SCENE-PATH-COMPOSITION-CANONICITY-001`](../03_FORMALIZATION/D0/VNext2/ScenePathHistoryCanonicity.lean#L138-L157) uses the joining rule. [`D0-SCENE-ENDPOINT-LOCAL-REFINEMENT-001`](../03_FORMALIZATION/D0/Extensions/SceneEndpointLocalRefinement.lean#L66-L96) uses locality. Either argument admits the return $0\to9\to0$. |
| Symmetry under relabelling within each part | W and NB respect [the same generators](../04_CERTIFICATES/vp_vnext2_scene_native_refinement_category.py) (`D0-VNEXT2-SCENE-NATIVE-REFINEMENT-OWNER-001`). Their [counts differ](../03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean#L28-L40) (`D0-VNEXT2-TRIPARTITE-PATH-TOWER-OWNER-001`). |
| Per-vertex mass versus path count | [`D0-SCENE-PERRON-TRACE-CANONICITY-001`](../03_FORMALIZATION/D0/VNext2/ScenePerronTraceCanonicity.lean#L329-L364) normalizes the positive profile. [`D0-SCENE-HISTORY-WEYL4-COMPATIBILITY-001`](../03_FORMALIZATION/D0/Continuum/SceneHistoryWeyl4Compatibility.lean#L100-L129) tests growth at the specified scale. |
| One uniform average | [`D0-SCENE-ONE-STEP-HISTORY-TRANSPORT-001`](../03_FORMALIZATION/D0/VNext2/SceneEndpointReynoldsExpectation.lean#L71-L129) recovers a vertex reading. [`D0-ENDPOINT-REYNOLDS-EXPECTATION-CANONICITY-001`](../03_FORMALIZATION/D0/VNext2/GenericEndpointExpectationCanonicity.lean#L142-L154) specifies the symmetry selecting this average. |
| Same compressed step, different histories | [`D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001`](../04_CERTIFICATES/vp_vnext2_scene_spectral_intertwining.py) tests intertwining. [`D0-SCENE-HISTORY-PERRON-TRACE-001`](../03_FORMALIZATION/D0/VNext2/SceneHistoryPerronTrace.lean#L56-L104) separates sampling walks from sampling steps. The finite counts here use `native_decide`. |
| Same endpoint, different prior weights | [`D0-VNEXT2-ENDPOINT-CONDITIONAL-EXPECTATION-OWNER-001`](../04_CERTIFICATES/vp_vnext2_endpoint_conditional_expectation.py) compares incoming laws. [`D0-VNEXT2-XI-MAXIMALITY-NOGO-001`](../04_CERTIFICATES/vp_vnext2_tripartite_scene_xi_intertwiner.py) checks their effect on the next step. |
| Physical interpretation | [`D0-VNEXT2-SCENE-NATIVE-MAXIMALITY-OWNER-001`](../04_CERTIFICATES/vp_vnext2_scene_native_maximality.py) tests two-step memory and prior weights. The [text check](../04_CERTIFICATES/vp_vnext2_no_false_physical_promotion.py) for `D0-VNEXT2-SCENE-NATIVE-CLOSURE-BOUNDARY-001` only flags listed phrases. A physical transfer still requires a derivation. |

## 02.16 Archive/cosmology proof cells

### 02.16.1 Static archive-pressure coefficient closure

A [static coefficient](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0810-coefficients-and-observables) fixes a number once the operator and its inputs have been chosen. It supplies no expansion history by itself. For the proposed boundary operator and survey transfer, specify

```math
(H_0^{D0},\Omega_m^{D0},\Omega_\Lambda^{D0},r_d^{D0})
```

and their units. The model must justify any claimed prediction of these coordinates independently of the survey used to test the transfer.

### 02.16.2 S_DE finite-window archive-transfer shape

For a fixed reference expansion history consider the model

```math
H_{D0}(z)=H_{\Lambda CDM}(z)\exp\Theta_{D0}(z),
```

with

```math
\Theta_{D0}(z)=A_cG_{log}(z;z_c,\sigma_c)-A_rG_{log}(z;z_r,\sigma_r)-\theta_0e^{-(z/\xi_5)^2}.
```

The logarithmic window for $z,z_0>-1$ and $\sigma>0$ is

```math
G_{log}(z;z_0,\sigma)=\exp\left[-{1\over2}\left({\log(1+z)-\log(1+z_0)\over\sigma}\right)^2\right].
```

For the [comparison in Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08121-a-log-gaussian-comparison) set $\xi_5=\varphi^{-5}$ and $\theta_0=A_cG_{log}(0;z_c,\sigma_c)-A_rG_{log}(0;z_r,\sigma_r)$. Thus $\Theta_{D0}(0)=0$ and both histories have the same $H(0)$. Use

```math
z_c=\varphi(\lambda_c-1),\qquad z_r=\varphi(\lambda_r-1),
```

```math
\lambda_c=\frac32-\frac{\sqrt{10}}{40}\simeq1.42094306,
\qquad
\lambda_r=\frac32+\frac{\sqrt{10}}{40}\simeq1.57905694,
```

```math
\sigma_c=\Delta D_{SDE}+\epsilon^2=\delta_0,
\qquad
\sigma_r={\sigma_c\over\sqrt\varphi},
```

```math
A_c={\sigma_c\over\sqrt5},
\qquad
A_r=A_c(\lambda_r-1).
```

The roots of the normalized zone operator come from [§02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum). The windows, widths and amplitudes are modelling choices. Only the sum $\Delta D_{SDE}+\epsilon^2$ enters. The [implemented shape](../04_CERTIFICATES/vp_desi_bao_sde_real_data.py#L36-L49) has $\theta_0\simeq3.28814\times10^{-6}$ and $\Theta_{D0}(0.7)\simeq0.0411764$. [Book 08 §08.48](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations) compares 13 distances retrospectively, fitting one scale per fixed shape.

## 02.17 Claims owned or cross-owned by this book

| Selected [references](../02_REGISTRY/claims.csv) | Scope ([legacy labels](../02_REGISTRY/aliases.csv) carry no status) | Where to check the inputs and conclusion |
|---|---|---|
| `D0-FOUND-001` | primitive positive response | [Normalize the two weights](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) by $p+p^2=1$ and require $0<p<1$. |
| `D0-FOUND-002` | Legacy · Minimal addressable record split | Use the half-gap, δ₀=φ⁻³/2. |
| `D0-FOUND-003` | Legacy · Minimal continuum-measurement skeleton | State the allowed divisions and tests. |
| `D0-SCENE-001` | K(9,11,13) counts | Check 33 vertices, 359 edges and 1287 triangles for the given sizes. |
| `D0-SCENE-002` | Historical consistency polynomial | Check the proposed increments independently in Book 01 [§§01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) and [01.20](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9). |
| `D0-MATH-001` | Legacy · Terminal quotient (formerly `D0-RESOLUTION-EXACT`) | Specify what the terminal threshold forgets. |
| `D0-ACTION-001` | Legacy · S_gate and the historical polynomial `J_scene` | Separate operator action $S_{\rm fb}$ from quadratic constraint penalties (Book 03 [§03.3](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#033-action-as-a-finite-admissible-operator-stack)). |
| `D0-METRO-001` | Legacy · Single causal line/tick invariant | Specify the line and clock units. |
| `D0-METRO-002` | calibration and action section | [Trace the scale](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) from 38 visits and the electron rest energy. |
| `D0-BOUND-001` | Legacy · Boundary Residual Eigenvalue r_∂ and boundary curvature residual | Bound omitted residual terms. |
| `D0-QM-001` | Legacy · Born/Hilbert finite trace ratio | Check positivity and the nonzero denominator. |
| `D0-THERMO-001` | Legacy · Finite-window entropy from archive forgetting | Distinguish dephasing from arbitrary forgetting. |
| `D0-DYN-001` | Legacy · Normalized tick and witness transport | Check normalization of the tick. |
| `D0-VERTEX-001` | Legacy · Finite S-matrix registry | Supply a nonzero amplitude column and a measurement model. |
| `D0-GAUGE-001` | Legacy · U(1) topological normalization and photon benchmark | Separate a photon benchmark from interference and event counts. |
| `D0-EW-001` | Legacy · W/Z runtime ratio and on-shell angle | Derive the kernels and state the comparison scale. |
| `D0-EW-002` | normalization of a constant vector | The [norm test](../04_CERTIFICATES/vp_higgs_anchor_projector.py) works in every positive dimension. [The choice 39](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04151-higgs-scalar-projector-closure) needs a separate argument. |
| `D0-LEPTON-001` | Legacy · Charged-lepton operator selector | Prove selection in the admitted class. |
| `D0-LEPTON-002` | frozen charged-lepton transfer table | [Check the assigned exponents](../04_CERTIFICATES/vp_charged_lepton_transfer_certificate.py). The Lucas proposal $209-\sqrt5$ falls about 0.004351 below the fixed reference, independently of [§02.4.2](#0242-charged-lepton-generation-action). |
| `D0-CKM-001` | Legacy · PNO cyclic orientation CKM seed | Specify the physical order of the basis. |
| `D0-CKM-002` | Legacy · CKM mass-basis terminal-return closure | Check normalization and record permutations. |
| `D0-BARYON-001` | Legacy · Exact baryon Hodge spectrum | Distinguish the [unweighted gap 9](#02111-proof-cell-schur-complement-nucleon-core) and the proposed weighted value 3960. |
| `D0-BARYON-002` | Legacy · Charge-squared PDF minimality | Justify the charge combination separately. |
| `D0-HADRON-001` | Legacy · Hadron Schur-complement nucleon core | Supply the complementary resolvent behind the second shift in [§02.11.1](#02111-proof-cell-schur-complement-nucleon-core). |
| `D0-PROTON-001` | proton terminal-destructive readout | [Equality of the two counts](#02112-terminal-destructive-readout-and-the-306-action-cost-theorem) leaves subtraction and calibration to Book 04. |
| `D0-NEUTRON-001` | Legacy · Neutron beta/archive mass split | Derive the sign of the proposed split. |
| `D0-NEUTRON-002` | neutron lifetime with a prescribed rate | [Compare 877.87 s with 878.4 s](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py#L15-L35) using the stated exponents and the calibrated tick. |
| `D0-PHOTON-001` | Legacy · Photon massless carrier | Test the line carrier against the proposed defect. |
| `D0-NEUTRINO-001` | Legacy · Neutrino neutral leakage mass-square pattern | Separate an oscillation ratio from a mass scale. |
| `D0-CARRIER-001` | Legacy · Unique light gauge carrier | Test competing compact algebras of the same rank and dimension. |
| `D0-CARRIER-002` | Legacy · Lorentz and Einstein-Hilbert carrier | Show how the Lorentzian equations arise from the physical variation. |
| `D0-FTHEORY-001` | filter of supplied Lin–Weigand data | The [published example in the test](../04_CERTIFICATES/vp_ftheory_lw2016_d0_filter.py#L147-L221) fails rank and exotic-content checks. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0418-external-carrier-and-stringf-theory-comparison) distinguishes the other inputs. |
| `D0-COEFF-001` | Legacy · Hypercharge normalization and carrier weak angle | Distinguish the high-scale ratio from a measured angle. |
| `D0-COEFF-002` | Legacy · Electromagnetic runtime normalization | Derive the channel and exponent. |
| `D0-COEFF-003` | Legacy · QCD runtime and archive/confinement scale | State the scale and triality constraint. |
| `D0-MATTER-001` | Legacy · Matter/Yukawa/CKM operator closure | Require one basis fixed across comparisons. |
| `D0-GRAV-001` | Legacy · Length-depth theorem and Planck/Newton shadow | Derive the depth and state the length convention. |
| `D0-GRAV-002` | numerical Newton comparison | [Hold the electron scale fixed](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) and state how the depth was chosen. |
| `D0-GRAV-003` | Legacy · Higher-curvature finite cut rule | Control neglected terms in the equations. |
| `D0-COSMO-001` | Legacy · Archive-pressure operator | Vary the entire partition function. |
| `D0-COSMO-002` | sample ordering and amplitude at normalization 858 | [The check](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#089-a-proposed-scalar-amplitude) uses six supplied values. A survey likelihood and measured baryon form factor remain separate. |
| `D0-COSMO-004` | Legacy · Cosmological archive-pressure coefficient closure | Hold the static comparison coordinates fixed. |
| `D0-COSMO-005` | Legacy · S_DE finite-window BAO archive-transfer shape | Hold the window fixed during comparison. |
| `D0-COLLIDER-001` | Legacy · Collider runtime typed bridge | Supply the event model for each amplitude. |
| `D0-PI0-001` | Legacy · pi0 finite-cycle versus pi continuum generator | Distinguish π₀ and π. |
| `D0-MESON-001` | Legacy · Meson lower-Hodge support seed | Separate the lower-Hodge seed from a meson mass. |

## 02.18 Sensitivity and uniqueness

Local sensitivity measures how a formula reacts when a parameter varies. The root $\varphi$ itself is fixed by the equation in [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21). For a sensitivity test extend the formula to a positive variable near $\varphi_0=(1+\sqrt5)/2$. Identities at this point need not hold throughout the extension.

For a positive differentiable dimensionless readout `Y` define

```math
\kappa_Y=\left.\frac{d\log Y}{d\log \varphi}\right|_{\varphi=\varphi_0}.
```

State which quantities vary with `φ` and which are held fixed. Examples of the dependencies are

| readout | factor to vary |
|---|---:|
| gravity depth / $G_N$ | $D_L\propto\varphi^{99}$ and $G_N\propto\varphi^{-198}$ if the boundary correction and calibration are fixed |
| electroweak radial readout | high positive radial exponent |
| charged-lepton ratios | generation powers and boundary factors |
| survey scalar amplitude | archive and window factors |
| neutron lifetime | terminal weak factor and powers of `δ₀` |

For $Y=C\varphi^{-198}$ with constant $C>0$, $\kappa_Y=-198$. In [§07.7](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison), allowing $\delta_0=\tfrac12\varphi^{-3}$ to vary in $D_L=8\varphi^{99}(1+\delta_0/13)$ gives $\kappa_Y=-198+6\delta_0/(13+\delta_0)$ for $Y\propto D_L^{-2}$ in fixed reference units. A large derivative describes error propagation under the chosen extension. It gives no second admissible model.

For each sensitive expression give one of the following

1. A uniqueness argument in a specified class.
2. A proof that allowed deformations preserve the result.
3. An explicit comparison protocol with the unproved selection step identified.

These are distinct claims about the same formula.

### 02.18.1 When does the signed octet give `Q_8`?

[Book 01 §01.20](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9) gives eight labels. Suppose the transformations already form a group of order at most eight. Which additional properties suffice to identify the abstract group?

**Conditional classification.**

1. Assume every cyclic subgroup is normal. In the argument it suffices to require this of the two subgroups used below.
2. Require two elements $x,y$ with $xy\ne yx$.

[Book 01 §01.7.1A](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0171a-the-quaternion-representation-of-the-signed-roles) shows that $xyx^{-1}y^{-1}=x^2=y^2\ne1$ and the eight words $x^i,yx^i$ for $0\le i<4$ exhaust the group. The [group argument](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean#L214-L242) and the [table identification](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean#L325-L341) give different checks (`D0-Q8-DEDEKIND-MINIMALITY-001`). Neither picks a physical labelling of the generators.

**Check.** In $Q_8$ each pair of distinct axes anticommutes, giving commutator $-1$. The quotient by the signs is abelian and every noncentral element anticommutes with some axis. The [three maximal cyclic subgroups](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0171b-which-operations-leave-the-same-two-signs) intersect in $`\{\pm1\}`$. Hence
```math
[Q_8,Q_8]=Z(Q_8)=\Phi(Q_8)=\{\pm 1\}\cong\mathbb{Z}_2,
```
This identifies three subgroups of the specified group. Interpreting the central sign as a record of irreversibility requires a map to a physical process.

### 02.18.2 The exact-arithmetic carrier: `Q_8 < 2T < 2I -> E_8`

The icosian construction and the finite Gram calculation use different inputs. Keep their conclusions separate.

**External construction (`D0-ICOSIAN-E8-CARRIER-001`).** See [Wilson, §3.6, indexed notes](https://webspace.maths.qmul.ac.uk/r.a.wilson/pubs_files/E8notes2.pdf#page=10) and [Baez, pp. 4–5](https://arxiv.org/pdf/1712.06436#page=4).

1. The binary icosahedral group `2I` consists of [120 unit quaternions](https://arxiv.org/pdf/1712.06436#page=4) with coordinates in $\mathbb Q(\sqrt5)$.
2. The double cover gives `2I/{±1} ≅ A₅`. The inverse image of a point stabilizer $A_4\subset A_5$ is a binary tetrahedral subgroup `2T` containing `Q₈`. Indeed the three half-turns of the Klein four subgroup have mutually perpendicular axes. In a frame along those axes the lifts are $\pm i,\pm j,\pm k$, together with $\pm1$ above the identity. Compare [Wilson, p. 7](https://webspace.maths.qmul.ac.uk/r.a.wilson/pubs_files/E8notes2.pdf#page=7).
3. The [four generators in equation (7)](https://arxiv.org/pdf/0709.1341#page=4) form a matrix of determinant $1/4$ over $\mathbb Q(\sqrt5)$. Their span over $\mathbb Z[\varphi]$ therefore has rank eight over $\mathbb Z$ with two basis elements $b,\varphi b$ per generator $b$.
4. In Wilson's convention put $\sigma=\varphi^{-1}$ and $N(a+b\sigma)=a$ for rational $a,b$. In the [coordinates of Baez](https://arxiv.org/pdf/1712.06436#page=5) this reads $N(x+y\sqrt5)=x+y$ since $\sqrt5=1+2\sigma$. For $q$ with coordinates $a_i+b_i\sigma$, $\sigma^2=1-\sigma$ gives $N(q\bar q)=\sum_i(a_i^2+b_i^2)$. The 120 units above and their multiples by $\sigma$ have value one. Double this quadratic form for squared root length two. A proof via lattice classification must still verify evenness and unimodularity in an integral basis.

None of the inclusions specifies which group or lattice describes the detector.

**Finite calculation.** To check the preceding normalization, write $b,\varphi b$ in the eight rational coordinates just defined and stack these rows in $R$. Then $\lvert\det R\rvert=1/16$ and $2RR^\top$ is integral with diagonal $2,4,2,4,2,4,2,4$ and determinant one. This uses the basis from (7). The following registered check starts directly with a different matrix, the $E_8$ Cartan matrix. It supplies no change of basis.

`D0-ICOSIAN-E8-GRAM-001` uses [`vp_icosian_e8_gram_finite.py`](../04_CERTIFICATES/vp_icosian_e8_gram_finite.py#L31-L82) and [IcosianE8GramFinite](../03_FORMALIZATION/D0/Claims/IcosianE8GramFinite.lean#L61-L87). Symmetry and even diagonal give an even integral form. Determinant one gives full rank and unimodularity. For a separate positivity check, applying `det_exact` to successive leading principal blocks of `E8` gives $2,4,6,5,4,3,2,1$, all positive. The `A₈` matrix also has diagonal two but determinant nine.

**External comparison (`D0-ICOSIAN-LEECH-BRIDGE-001`).** [Wilson's construction of the Leech lattice](https://www.sciencedirect.com/science/article/pii/S0021869309001458) uses integral octonions. The two constructions can be displayed separately,
```math
\text{icosians}\longrightarrow E_8,\qquad \text{integral octonions and additional constraints}\longrightarrow\Lambda_{24}.
```
In [§3 of the same article](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/wilsonleech.pdf#page=2) each component of the triple belongs to a copy of $E_8$. Membership conditions also constrain the three pairwise sums and the total. The quaternion subgroup inclusions provide none of these gluing conditions.

### 02.18.3 The dimension-8 forcing network [synthesis]

The number eight plays several roles. Each occurrence answers a different question.

| Object | Quantity equal to eight |
|---|---|
| Signed roles and $Q_8$ | The cardinality of each set. The group law requires the hypotheses of [§02.18.1](#02181-when-does-the-signed-octet-give-q_8). |
| $E_8$ lattice | Rank over the integers |
| Vector representation of $\mathrm{Spin}(8)$ | Dimension of the representation |

- **Integer doubles.** Begin with $\mathbb Z$ and double by the [product of Book 04 §04.8](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#048-charged-leptons-as-a-concrete-finite-variational-selector-family). The rank
  after $k$ steps is $2^k$. Define $q$ by squaring at level zero and adding the two squares at each double.
  The [integer theorem](../03_FORMALIZATION/D0/Algebra/D0InternalDimensionSelector.lean#L71-L120) (`D0-HURWITZ-INTERNAL-DIMENSION-SELECTOR-001`) proves $q(xy)=q(x)q(y)$ for all octonion coordinates by polynomial expansion. It holds at earlier stages by $x\mapsto(x,0)$.
  Since $q(x)>0$ away from zero, no such stage has zero divisors. At rank 16 the [nonzero factors](../03_FORMALIZATION/D0/Algebra/SedenionTower.lean#L81-L101) $e_1+e_{10}$ and $e_4-e_{15}$ multiply to zero. The same inclusion preserves that pair at every later stage.
  Thus norm composition and absence of zero divisors [both select](../03_FORMALIZATION/D0/Algebra/D0InternalDimensionSelector.lean#L124-L151) precisely ranks $1,2,4,8$ **in this tower** ([regularity](../03_FORMALIZATION/D0/Algebra/HurwitzLocalBoundary.lean#L32-L55), `D0-HURWITZ-LOCAL-BOUNDARY-001`). At
  rank eight, $(e_1e_2)e_4\ne e_1(e_2e_4)$ rules out a [faithful multiplicative map](../03_FORMALIZATION/D0/Algebra/D0InternalDimensionSelector.lean#L197-L203) into any associative matrix algebra.
- **Real algebras.** [HurwitzLocalBoundary](../03_FORMALIZATION/D0/Algebra/HurwitzLocalBoundary.lean#L58-L71) formulates the dimension question for arbitrary real unital bilinear products preserving the
  Euclidean norm. The [classification](https://arxiv.org/pdf/math/0105155#page=5) is external (`D0-EXTERNAL-BACKGROUND-HURWITZ-GLOBAL-CLASSIFICATION-001`). The other [Hurwitz theorem](../03_FORMALIZATION/D0/NumberTheory/EXTERNAL_BACKGROUND_HURWITZ_MINIMAX.md) in [§02.32](#0232-hurwitz-rigid-phase-generator-and-non-resonant-spatial-unfolding) concerns continued fractions.
- **Periodicity.** [Real Clifford algebras](https://arxiv.org/pdf/math/0105155#page=12) repeat after eight generators up to a matrix factor. For compact spaces, [Bott periodicity](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/husemoller.pdf#page=162) gives period eight for real K-theory and two for complex K-theory.
- **Quaternion subgroups.** The orders in [§02.18.2](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L1513-L1524) are 8, 24 and 120.
- **Lattices.** Classification of positive definite even unimodular lattices of rank eight is used externally (`ASSUMP-MORDELL-E8`).
- **Triality.** The [outer automorphisms](https://arxiv.org/pdf/math/0105155#page=16) permuting the three outer nodes of the `D₄` diagram exchange the vector and two half-spin representations of `Spin(8)`.

The finite checks in `D0-DIM8-NETWORK-001` ([DimensionEightNetwork](../03_FORMALIZATION/D0/Synthesis/DimensionEightNetwork.lean#L41-L103), [`vp_dim8_network.py`](../04_CERTIFICATES/vp_dim8_network.py)) include `8=2·4`, the tower indices `3,5,15`, the `E₈` Gram test, the three legs of a given `D₄` diagram and $3!=6$. These checks use the displayed numbers. They do not prove periodicity, classification or triality.

**Limits of the comparison**

1. Three representations count representation types. Relating
   these to fermion generations requires an explicit physical map.
2. The ratio of adjacency rank to signed-label count is $3/8$. [Compactness](../03_FORMALIZATION/D0/Gravity/CompactnessLimit.lean#L61-L68) gives $m/R=3/8$ at $R=8m/3$ and $1/2$ at $R=2m$ for $m>0$
   (`D0-COMPACTNESS-DEF-FORCING-001`). Identifying the first radius with a physical threshold needs [additional assumptions](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#07511-which-radius). The rank calculation supplies no radius.
3. The Leech lattice has rank 24. It cannot be identified by dimension with a 30-dimensional kernel.

Four quaternion coordinates over $\mathbb Q(\sqrt5)$ give eight rational coordinates. To obtain a lattice one also needs an integral module and a form, as in [§02.18.2](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L1513-L1528).

### 02.18.4 The zone matrix `M` and its active spectrum

**Before normalization.** On $K(9,11,13)$ let $C_{vi}$ be 1 if vertex $v$ belongs to zone $i$ and 0 otherwise. Put $n=(9,11,13)^\top$ and $D_W=\operatorname{diag}(24,22,20)$.
For adjacency $A$ and degree $D$ [counting neighbors](../03_FORMALIZATION/D0/Synthesis/SceneNormalizedQuotientDescent.lean#L100-L111) gives $AC=CQ$, $DC=CD_W$. In zone order,
```math
Q=A_W=\mathbf1n^\top-\operatorname{diag}n=
\begin{pmatrix}0&11&13\\9&0&13\\9&11&0\end{pmatrix},\qquad
M=D_W^{-1}Q=\begin{pmatrix}0&11/24&13/24\\9/22&0&13/22\\9/20&11/20&0\end{pmatrix}.
```
For $Q$ the cubic $x^3-359x-2574$ takes residues $1,3,1,1,4$ at $0,1,2,3,4$ modulo 5. Monicity excludes rational roots. As [self-adjointness](../03_FORMALIZATION/D0/Spectral/TransportSelfAdjoint.lean#L16-L28) with weights $`n_i`$ shows, the three roots are real.
For each root $x$, [clearing denominators](../03_FORMALIZATION/D0/Spectral/TransportClosedForm.lean#L36-L70) gives $\sum_i n_i/(n_i+x)=1$. None of $-9,-11,-13$ is a root. Hence the entries $1/(n_i+x)$ give a nonzero eigenvector (`D0-TRANSPORT-CLOSED-FORM-001`).
[One root](../03_FORMALIZATION/D0/Synthesis/TransportFieldNoGolden.lean#L46-L88) generates a field of degree three over $\mathbb Q$. A quadratic subfield would require two to divide three (`D0-TRANSPORT-FIELD-NO-GOLDEN-001`). Conversely the cubic root [cannot lie](../03_FORMALIZATION/D0/Spectral/TransportNotGolden.lean#L79-L97) in $`\mathbb Q(\sqrt5)`$, since three would have to divide two (`D0-TRANSPORT-NOT-GOLDEN-001`).

**What can be recovered from the cubic?** For $K(a,b,c)$ put $V=a+b+c$, $E=ab+bc+ca$, $T=abc$. Expanding the determinant gives $x^3-Ex-2T$. The [pairs](../03_FORMALIZATION/D0/Synthesis/TransportSpectrumBlindness.lean#L51-L75) $(3,10,20)$ and $(4,5,30)$ share $(E,T)=(290,600)$ with $V=33,39$ (`D0-TRANSPORT-SPECTRUM-BLINDNESS-NOGO-001`). At $(359,1287)$ the [ordered positive integer triple](../03_FORMALIZATION/D0/Synthesis/SceneInvariantOverdetermination.lean#L68-L98) is unique.
The [generic identities](../03_FORMALIZATION/D0/Synthesis/GenericSceneCalculus.lean#L50-L77) give $V-E+T=1+(a-1)(b-1)(c-1)$, a difference of $2E$ between the two walk counts of [§02.15.5](#02155-what-an-endpoint-forgets), and moments $T,3T,T(V+6)$ of orders zero to two for the [unweighted top Hodge operator](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L259-L282) (`D0-GENERIC-SCENE-CALCULUS-001`). Thus this last moment separates the example pair.

**Three roots together.** Irreducibility and the action on the roots give [degree three or six](../03_FORMALIZATION/D0/Synthesis/TransportCubicGalois.lean#L111-L119) (`D0-TRANSPORT-CUBIC-GALOIS-CONFINEMENT-001`). The [discriminant](../03_FORMALIZATION/D0/Synthesis/TransportSplittingFieldObstruction.lean#L120-L125) $\Delta=6185264=2^4\cdot193\cdot2003$ is nonsquare (`D0-TRANSPORT-SPLITTING-FIELD-NOGO-001`). The Vandermonde product squares to $\Delta$ and changes sign under odd permutations. Its quadratic field forces the degree to be even. The [splitting field](../03_FORMALIZATION/D0/Synthesis/TransportCubicGaloisS3.lean#L280-L294) therefore has degree six and Galois group $S_3$.
Its only quadratic subfield is fixed by the unique subgroup of order three, so it is $\mathbb Q(\sqrt\Delta)$. For $d=5,10$ both $d$ and $d\Delta$ are nonsquares. The [sign argument](../03_FORMALIZATION/D0/Synthesis/TransportCubicGaloisS3.lean#L337-L472) excludes $\sqrt d$ even from the splitting field (`D0-TRANSPORT-CUBIC-GALOIS-S3-001`).

**Comparing sectors.** The square classes of $5,10,386579$ are independent. Odd valuation at 193 excludes products involving the last factor. Parity at 2 and then 5 excludes the others. The [separate sign changes](../03_FORMALIZATION/D0/Synthesis/SectorFieldIndependence.lean#L632-L671) (`D0-SECTOR-FIELD-INDEPENDENCE-001`) give [all eight rational automorphisms](../03_FORMALIZATION/D0/Synthesis/SectorGaloisClosure.lean#L151-L158) of the field generated by their square roots (`D0-SECTOR-GALOIS-CLOSURE-001`).
In this order the [assigned rows](../03_FORMALIZATION/D0/Synthesis/FiveSectorFieldLedger.lean#L65-L98) for electromagnetism, dark energy and geometry are the three unit vectors. Gravity has zero row and mass repeats geometry. The [kernel](../03_FORMALIZATION/D0/Synthesis/FiveSectorFieldLedger.lean#L216-L239) of the map from five rational weights is spanned by the gravity vector and the difference of geometry and mass (`D0-FIVE-SECTOR-FIELD-LEDGER-001`). This computation uses those assignments and supplies no physical coupling.

**How many parameters survive?** Work over $\mathbb Q$. Within-zone permutations preserve the constant vectors in each zone and their zero-sum complements. Commuting with all these permutations allows an arbitrary $3\times3$ block on the zone constants
and a scalar on each zero-sum space (`D0-EQUIVARIANT-MATRIX-STRUCTURE-001`). Indeed, off-diagonal zone blocks are constant and each diagonal block has constant diagonal and constant off-diagonal entries.
Commuting with adjacency also requires the first block to commute with $Q$. Such a map is determined by its value on $e_0$ because the columns $e_0,Qe_0,Q^2e_0$ have determinant $-162$. A unique $aI+bQ+cQ^2$ has this same value and commutes with $Q$. The dimension drops from $9+3=12$ to $3+3=6$ ([Lean](../03_FORMALIZATION/D0/Spectral/JointCommutant.lean#L255-L279), `D0-SCENE-JOINT-COMMUTANT-SIX-001`).

**After normalization.** $M$ has unit row sums. Its trace is zero and determinant $39/160$, giving [characteristic polynomial](../03_FORMALIZATION/D0/Spectral/ZoneMatrixSpectrum.lean#L67-L85) $(x-1)(x^2+x+39/160)$. The eigenvalues are
$1,-1/2\pm\sqrt{10}/40$ (`D0-LAPLACIAN-SPECTRUM-FIX-001`, [`vp_laplacian_3x3_correct.py`](../04_CERTIFICATES/vp_laplacian_3x3_correct.py)). Row normalization changes the operator and its field of eigenvalues.
For $I-M$ the nonzero roots satisfy $(40x-60)^2=10$ (`D0-SYMMETRIC-FUNCTION-ACTIVE-SPECTRUM-001`). Their sum is 3 and their product $359/160$, used in [§02.15](#0215-archive-pressure-and-spectral-transfer).
The [degrees recover the zones](../03_FORMALIZATION/D0/Synthesis/SceneNormalizedQuotientDescent.lean#L138-L154). The stationary weights $\pi=(216,242,260)$ satisfy $\pi_iM_{ij}=n_i n_j$
for $i\ne j$. The normalized Laplacian satisfies [the intertwining identity](../03_FORMALIZATION/D0/Synthesis/SceneNormalizedQuotientDescent.lean#L221-L236) $`(I-D^{-1}A)C=C(I-M)`$ (`D0-SCENE-NORMALIZED-QUOTIENT-DESCENT-001`).

**Two active modes.** Set

```math
T_2=\begin{pmatrix}3/2&1/16\\1/10&3/2\end{pmatrix},
\qquad X=\begin{pmatrix}-132&55\\-24&-120\\132&66\end{pmatrix}.
```

Set $`Y=\tfrac1{47388}\begin{pmatrix}-186&11&175\\156&-264&108\end{pmatrix}`$ as in [activeRetraction](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L38-L58). Direct multiplication gives

$$
\begin{aligned}
(I-M)X&=XT_2,& YX&=I_2,& XT_2Y&=I-M,\\
XY&=P_{\mathrm{act}}=I-\frac{\mathbf1\pi}{718}
=I-\frac{160M^2+160M+39I}{359}.
\end{aligned}
$$

Hence $\operatorname{im}X=\ker\pi$ and $Y(I-M)X=T_2$. The [conjugacy](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L267-L276) is on the degree-weighted subspace. Uniform summation instead gives $\mathbf1^\top X=(-24,1)$
(`D0-PHASON-ACTIVE-SCENE-CONJUGACY-001`). Replacing $X,Y$ by $2X,Y/2$ preserves all five identities. For $Q$ in place of $I-M$ [every rational intertwiner vanishes](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L319-L333).
[Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0812-from-two-eigenvalues-to-a-bao-hypothesis) still needs dynamics for pressure and redshift.

**Keeping the previous vertex.** Work over the reals with $m=359$ edges and $n=33$ vertices. Here $n$ is a count. On the $2m$ directed edges let $J$ reverse each orientation, and let $S,T$ sum over tails and heads. Then $SJ=T$, $ST^\top=A$ and $TT^\top=D$. Give a reversal weight $t$ and every other permitted continuation weight one. With $h=1-t$, put

```math
B_t=T^\top S-hJ,\qquad
\Phi=\begin{pmatrix}S\\ T\end{pmatrix},\qquad
H_t=\begin{pmatrix}A&-hI\\D-hI&0\end{pmatrix}.
```

Multiplication gives [the two rows](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean#L127-L136) of $\Phi B_t=H_t\Phi$. For the full determinant one obtains

```math
\det(I-uB_t)=(1-h^2u^2)^{m-n}
 \det\!\left(I-uA+h u^2(D-hI)\right).
```

**Proof.** Put $r=hu$ and $f=1-r^2$. The second factor on the left has determinant $\det(I-uB_t)$ by eliminating its bottom right identity block. Multiply as shown.

```math
\begin{pmatrix}I&0\\-S(I-rJ)&fI\end{pmatrix}
\begin{pmatrix}I+rJ&uT^\top\\ S&I\end{pmatrix}
=\begin{pmatrix}I+rJ&uT^\top\\0&fI-u(A-rD)\end{pmatrix}.
```

Each reversal pair contributes $f$ to $\det(I+rJ)$. Cancel $f^n$ in the polynomial identity before evaluation, so the result
includes $r=\pm1$. The [polynomial proof](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean#L86-L124) of `bartholdi` needs paired orientations, $SJ=T$ and $m\ge n$ over an integral domain (`D0-SCENE-BARTHOLDI-TYPED-001`).

**Why the kernel has one extra dimension.** The two restrictions of $\Phi$ to the $J=\pm1$ subspaces reduce to unsigned and signed incidence. In the unsigned case a left null vector must change sign across each edge, so a triangle forces zero throughout the connected graph. In the signed case only constants remain. The ranks are $33,32$.

The images of the two restrictions lie in disjoint subspaces $(x,x)$ and $(x,-x)$. Thus $\operatorname{rank}\Phi=65$ and $\ker\Phi$ splits into $326$ symmetric and $327$ antisymmetric dimensions. There $B_t=-hJ$. The kernel
determinant is $f^{326}(1-hu)$. The missing line in the vertex pair is tested by $(\mathbf1^\top,-\mathbf1^\top)$, a left eigenvector of $H_t$ with eigenvalue $h$. It contributes exactly the same extra factor. The [endpoint check](../04_CERTIFICATES/vp_xi_operator_family.py) verifies both counts (`D0-XI-OPERATOR-FAMILY-001`).

**What the weight changes.** At $t=0$ immediate return is forbidden. At $t=1$ the determinant reduces to $\det(I-uA)$. At $t=\varphi^{-1}$ one has $h=t^2$. The [finite check](../04_CERTIFICATES/vp_scene_bartholdi_typed.py#L72-L101) compares the coefficients of the six
edge types with the three-zone determinant for free $t$. The [full matrix tests](../04_CERTIFICATES/vp_scene_bartholdi_typed.py#L115-L161) use selected evaluations modulo primes. This identity cannot choose the weight.

## 02.19 What the proposed exponents count

These counts are exact under the stated rules. Each physical use needs a reason why the rule applies to the measured operation.

### 02.19.1 Electroweak depth `35`

Suppose two subspaces in a common ambient space have dimensions $|V|$ and $\operatorname{rank}A$ and intersect in a line. The dimension of their sum is

$$
35=|V|+\operatorname{rank}A-1=33+3-1.
$$

If the second subspace is simply $\operatorname{im}A$ inside the original vertex space, their intersection has dimension three and the sum still has dimension 33. Compare the counts.

- `33` counts the support alone.
- `36=33+3` counts the dimensions before removing the overlap.
- `30=33−3` is the nullity of the adjacency operator.

To use 35 as a radial exponent one must exhibit the overlap in the gate. [Book 04 §04.7](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) also obtains 35 from [Euler's totient of 710 divided by eight](../03_FORMALIZATION/D0/Combinatorics/PhaseUnfolding.lean#L8-L18). Agreement of the two integers supplies no identification of the two operations.

### 02.19.2 Weak-unlock depth `19` and action section `38`

For the adjacency operator take the nullity per active mode,

$$
\gamma={|V|-\operatorname{rank} A\over \operatorname{rank} A}={33-3\over 3}=10.
$$

In [Book 03 §03.18](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0318-counting-the-terminal-cycle), count two lists of length $\gamma$ in one orientation, outward and back. The turning point belongs to both lists and is counted once,

$$
N_{unlock}=2\gamma-1=19.
$$

Counting both orientations separately gives

$$
N_{act}=2N_{unlock}=38.
$$

The coefficient 38 is dimensionless. [One electron rest energy per visit](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) sets $\Lambda_{\rm act}=38m_ec^2$. The neutron comparison in [§04.13](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) additionally uses 19 as an exponent in its rate law.

### 02.19.3 Gravity line-depth `99`

The number of ordered pairs from the first zone to the second is

$$
n_{\rm pair}=|V_9\times V_{11}|=9\cdot11=99.
$$

Compare related quantities.

- `9+11` counts available endpoints.
- `33` counts all vertices.
- Rank and nullity measure the image and kernel of the adjacency map.

[Book 07 §07.20](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0720-the-line-index-and-the-depth) distinguishes this count from the multiplier $D_L=8\varphi^{n_{\rm pair}}(1+\delta_0/13)$. To obtain $\varphi^{99}$ one needs a scale rule. For example, on the [99-dimensional pair space](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0722-which-choice-produces-99) the operator $\varphi I$ has determinant $\varphi^{99}$ and norm $\varphi$.

### 02.19.4 Electromagnetic residual exponent

[§02.13.6](#02136-analytic-proof-cell-for-the-electromagnetic-residual-exponent) gives the leading fraction and the correction. To check the choice of 12 in its denominator, compare the dimensions of the gauge algebra and the space of equivariant matrices from [§02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum).

```math
\begin{aligned}
\dim\mathfrak g_{\rm light}&=8+3+1=12,
\\\dim\operatorname{End}_{\rm equiv}(V)&=9+1+1+1=12,
\\\dim\{T\in\operatorname{End}_{\rm equiv}(V):TA=AT\}&=3+1+1+1=6.
\end{aligned}
```

Here $V$ denotes the rational vertex space. In the second line the $3\times3$ block has a scalar centre and each of the three scalar blocks contributes another central direction. Hence the centre has dimension four. The proposed gauge algebra has centre of dimension one. Substitution of the third count in the correction would give

$$
\frac{\delta_0}{8\cdot4\cdot6}=2\frac{\delta_0}{384}.
$$

The [dimension comparison](../03_FORMALIZATION/D0/Synthesis/TransportForkEndgame.lean#L31-L52) in `D0-TRANSPORT-FORK-ENDGAME-001` distinguishes the roles of these numbers. A duration or price per crossing still requires a rule.

### 02.19B Topological stratification of forces (the 0-1-2 skeleton)

The clique complex of `K(9,11,13)` has vertices, edges and triangles (`D0-CORE-HOMOLOGICAL-FORCES-001`). It has no four-clique because two of any four vertices belong to the same zone.

**Proposal 02.19B [^b02-42].** To define three traces, first supply a graded operator or a separate map from each cochain space to the space on which the feedback operator acts.

1. The 33-dimensional vertex space can support a scalar density. Its trace alone gives no law relating the density to `G_N`.
2. The 359-dimensional edge space supports transport. A phase assignment and its coupling to a probe require extra data.
3. The 1287-dimensional face space supports fluxes. The four-state commutator in [§02.9A](#029a-the-holographic-commutator-jy-and-the-symplectic-origin-of-ħ) has no built-in face index.

Orthogonality of degrees in a direct sum allows nonzero maps between them. The boundary of an oriented edge is the difference of its endpoints. For part sizes $p+1,q+1,r+1$ take $(p,q,r)=(8,10,12)$. The [rational boundary ranks](../03_FORMALIZATION/D0/Topology/GenericTripartiteHomology.lean#L883-L904) are 32 and 327. The corresponding nullities are $359-32=327$ and $1287-327=960$. The ranks three and thirty for image and kernel above concern adjacency.

To obtain a force law one must vary the actual action. Counts and traces on the three chain spaces alone leave that problem open.

### 02.19C Electroweak from quaternions and gravity from Hurwitz archive pressure

Consider the following proposed interpretations of the finite labels and counts (`D0-CORE-ELECTROWEAK-QUATERNION-001`).

**Electroweak candidates.** Two familiar groups arise under explicit assumptions.

- For $q=z+w j$ with $z,w\in\mathbb C$ and $jz=\bar z j$, the matrix $`\begin{pmatrix}z&w\\-\bar w&\bar z\end{pmatrix}`$ preserves quaternion multiplication and has determinant $|z|^2+|w|^2$. Unit quaternions give exactly $SU(2)$. The purely imaginary units alone fail closure since $i^2=-1$. The subgroup $Q_8$ does not select the continuous action.
- Unit complex phases form `U(1)`. A finite edge count alone specifies neither phases nor their holonomy.

If the actions commute, they define an action of $SU(2)\times U(1)$. With discrete kernel its image has Lie algebra of dimension four. The colour algebra $\mathfrak{su}(3)$ adds eight in a direct sum. For a nontrivial central kernel see the [six multiplets](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-fixed-representation-and-the-charge-equations).

For the associative real classification check finite dimension, a unit and division. For the [normed classification](#02183-the-dimension-8-forcing-network-synthesis) check a multiplicative norm. A finite detector still needs a construction of the algebra and its representation.

**Gravity proposal.** The 24 Hurwitz units form a finite set. Its permutation group is finite, so counting those units cannot produce a fourteen-dimensional continuous automorphism group. The equality `38=24+14` supplies no variation of archive pressure. Derive that variation from the same operation as the price in Book 03.

In [§02.19.2](#02192-weak-unlock-depth-19-and-action-section-38) the count 38 uses a traversal rule. Its [consumption in the action](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#036-single-full-cycle-action-section) requires a separate calibration.
## 02.20 Convex-response coupling theorem

### 02.20.1 Finite response coupling

Let $X_N,Y_N$ have finite laws $\mu,\nu$ on a common test space. Seek nonnegative rows $K_N(y\mid x)$ summing to one with $\sum_x\mu(x)K_N(y\mid x)=\nu(y)$. Fix a family of convex tests and require

```math
X_N \preceq_{D0,cx} Y_N,
```

meaning

```math
\mathbb E\,\Phi_N(X_N) \le \mathbb E\,\Phi_N(Y_N)
\quad
\forall\Phi_N\in\mathrm{Test}_{D0}(N),
```

and fix a vector-valued response $\mathcal R_N$. On every input $x$ of positive mass the conditional mean is $\sum_y K_N(y\mid x)\mathcal R_N(y)$. Require either exact recovery,

```math
\mathbb E_{K_N}[\mathcal R_N(Y_N)\mid X_N]
=
\mathcal R_N(X_N)
```

or recovery after a specified loss map,

```math
\mathbb E_{K_N}[\mathcal R_N(Y_N)\mid X_N]
=
\pi_{loss}\mathcal R_N(X_N).
```

If maximum conditional entropy is part of the protocol, use $H(Y_N\mid X_N)=\sum_x\mu(x) H(K_N(\cdot\mid x))$ and take

```math
K_N^*\in\arg\max_{K_N} H(Y_N\mid X_N).
```

With fixed marginals, response and loss map, these row and column constraints are affine in $K_N$. The test inequalities depend only on the marginals. If the feasible set is nonempty it is compact and convex. Continuity gives existence and strict concavity of entropy on positive-mass rows gives uniqueness there. Rows with $\mu(x)=0$ never affect this objective.

### 02.20.2 Proof-cell role

**Feasibility check.** With identity response and exact recovery, conditional Jensen gives the order for every convex test. A restricted family need not suffice. Take $X_N$ uniform on $`\{-1,1\}`$ and $Y_N=0$. All affine tests agree, yet the only output has conditional mean zero in both rows. The convex test $x^2$ detects the failure.

With $\pi_{\rm loss}=0$ the same example satisfies the second identity and passes the affine tests. Jensen then compares the **lost** response $\pi_{\rm loss}\mathcal R_N(X_N)$ with $\mathcal R_N(Y_N)$. Specify separately what survives any further identification.

## 02.21 Maximum entropy on a finite response grid

Consider one row of a coupling on a nonempty finite scalar grid $`\{y_j\}`$. Keep the indices distinct even if some values coincide. With prescribed mean $r$, no further marginal constraint and $0\log0=0$, maximize

```math
H(q)=-\sum_j q_j\log q_j
```

subject to

```math
q_j\ge 0,\qquad \sum_jq_j=1,\qquad \sum_jq_jy_j=r.
```

For $\min_j y_j<r<\max_j y_j$ the strictly positive candidate from the multiplier equations is

```math
q_j^*(r)=\frac{\exp(\theta(r)y_j)}{\sum_k\exp(\theta(r)y_k)},
```

Write $Z(\theta)=\sum_j e^{\theta y_j}$. The mean $(\log Z)'$ tends to the endpoints as $\theta\to\pm\infty$ and has derivative $`\operatorname{Var}_\theta(y)>0`$. Thus exactly one $`\theta`$ realizes the mean. For any feasible $`q`$, $`\sum_j q_j\log q^*_j=\theta r-\log Z`$ is fixed. Hence $`H(q^*)-H(q)=\sum_{q_j>0}q_j\log(q_j/q_j^*)\ge0`$ by $`\log t\le t-1`$, with equality only at $`q=q^*`$.

At an endpoint the mean forces support on the extremizing indices. Uniform weights there maximize entropy. This also covers a constant grid. Outside the interval the problem is infeasible. With a prescribed output marginal the row optima may be incompatible. For example, on $(-1,0,1)$ a single row with mean zero has uniform optimum, but the marginal concentrated at zero forces the middle index. See [Book 06 §06.25](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0625-rgforgetting-as-an-executed-finite-entropy-bridge) for the use of the row formula.

## 02.22 Applications to finite measurements

### 02.22.1 Theorem: finite positive-frame representation

Let $B_N$ be a positive complex-linear functional on the full finite matrix algebra with $B_N(I)=1$. On matrix units set $`(W_N)_{ji}=B_N(E_{ij})`$. This fixes every entry, $\operatorname{Tr}W_N=1$ and $v^\dagger W_Nv=B_N(vv^\dagger)\ge0$. Expansion in matrix units gives

```math
B_N(E)=\operatorname{Tr}(E W_N).
```

Restricted effects may leave entries undetermined. In [§02.28](#0228-bornepr-assumption-split) diagonal projectors cannot see coherences. To model a particular detector one may instead start from a nonzero matrix $D_N$ and define the functional using

```math
W_N=R_N/\operatorname{Tr}(R_N),\qquad R_N=D_N^\dagger D_N.
```

Since $\operatorname{Tr}R_N=\sum_{i,j}|(D_N)_{ij}|^2>0$, a family of positive effects $\Pi_a$ summing to $I$ then gives nonnegative probabilities of total one,

```math
P_N(a)=B_N(\Pi_a)=\frac{\operatorname{Tr}(\Pi_a R_N)}{\operatorname{Tr}(R_N)}.
```

[BornFinite](../03_FORMALIZATION/D0/Core/BornFinite.lean#L98-L115) formalizes **scalar normalization** over $\mathbb Q$. Fix a finite family $r_i\ge0$ with positive total $R$ and require response recovery

```math
p_iR=r_i,\qquad R=\sum_i r_i.
```

[Division and summation](../03_FORMALIZATION/D0/Core/BornFinite.lean#L140-L156) give $p_i=r_i/R$, $p_i\ge0$ and $\sum_i p_i=1$. Normalization is redundant as an input here. [`D0-QM-BORN-001` and `D0-QM-BORN-002`](../03_FORMALIZATION/D0/Born.lean#L8-L36) also cover records such as `TwoOutcomeBorn` where nonnegativity and normalization are supplied.

Two positive-total families yield [identical probabilities](../03_FORMALIZATION/D0/Core/BornFinite.lean#L157-L178) exactly when $s_i=c r_i$ for all $i$, with $c=(\sum_i s_i)/R$. One calibrated event $E$ with $r(E)>0$ recovers $R=r(E)/p(E)$. Its
unnormalized weight must be known on [this very history](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1284-L1319). Rescaling the reference along with the signal defeats the test.

```text
D0.finite_born_readout_unique_on_finite_outcomes
D0.finite_born_no_alternative_readout
D0.finite_response_equal_weights_iff
```

[BornFiniteEffects](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L17-L34) uses nonnegative rational arrays $r_i=\sum_s e_{is}d_s$. It treats sums over fibres and [assumes factorization](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L155-L165) for a product response. For two unequal positive responses,
if the reported ratio is $(r_i/r_j)^e$ with $e\in\mathbb N$, recovery [forces](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L129-L142) $`e=1`$. Equal channels cannot test this. Supplying the actual detector response remains a physical obligation.

### 02.22.2 Theorem: finite entropy/coupling macro bridge source

Specify a projector $\Pi_N$ and a random readout of the proposed operator

```math
\mathsf P_{archive}^{D0}=-\frac{\delta_0^8}{30}\Pi_N,
```

A nonzero projector can give a constant nonzero expectation in a state on its image. Centering thus needs a separate assumption. The [finite check](../04_CERTIFICATES/vp_archive_subgaussian_hst_admissibility.py#L13-L48) uses the uniform law on the eight points $\pm e_i/5$ in four dimensions. Each component has variance $2/(8\cdot25)=1/100$ and distinct components have zero covariance. [Book 06 §06.26](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0626-fluctuations-of-a-finite-archive-source) proves convex comparison with a contracted Gaussian and constructs the entropy maximizer. The map from the operator to these atoms remains open.

### 02.22.3 Theorem: finite CHSH support

For Pauli matrices $X,Z$, set $A_0=X$, $A_1=Z$, $B_0=(X+Z)/\sqrt2$, $B_1=(X-Z)/\sqrt2$. The $B_j$ square to $I$ by anticommutation. Then $A_0\otimes(B_0+B_1)+A_1\otimes(B_0-B_1)=\sqrt2(X\otimes X+Z\otimes Z)$. Its norm is at most $2\sqrt2$ by the triangle inequality. Both tensor products fix $(|00\rangle+|11\rangle)/\sqrt2$, which attains the bound. This evaluates one operator. A physical comparison needs a preparation, measurement settings and separation protocol.

## 02.23 Testing a proposed count

A numerical check of a sensitive expression should identify

```text
operation -> count -> independent inputs -> controls -> consequence of failure.
```

For instance, 306 compares two readout costs, 38 counts visits and 99 counts pairs. In [the lifetime calculation](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py) replacing 19 by 18 tests the sensitivity to the exponent. To test uniqueness, vary the allowed construction of the traversal in [§02.19.2](#02192-weak-unlock-depth-19-and-action-section-38).

## 02.24 Atlas extension: electroweak depth 35

For the overlap rule of [§02.19.1](#02191-electroweak-depth-35), let $k$ be the intersection dimension. Then
```math
D(k)=33+3-k,\qquad 0\le k\le3,\qquad D_{EW}=D(1)=35.
```
Define $\mathrm{res}(n)=n-D_{EW}$. The [two controls](../04_CERTIFICATES/vp_v1132_gauge_matter_ward_anomaly.py#L57-L96) now have explicit interpretations,
```math
\mathrm{res}(D(2))=\mathrm{res}(34)=-1,
\qquad
\mathrm{res}(D(0))=\mathrm{res}(36)=+1.
```
All four dimensions can occur for abstract subspaces. Take the first 33 coordinate axes in dimension 36. Form a second space using $k$ of those axes and $3-k$ of the last three. An admissible gate may restrict $k$. The residuals alone cannot select it.

---

## 02.25 Scope of the numerical tests

The same distinction applies to the unlock count, the electromagnetic exponent, the two relaxation modes and the meson and baryon transfers. The strongest check varies the physical premise while keeping the preparation and permitted measurements fixed.

## 02.26 External sources

For an external theorem identify the hypotheses and check them on the actual model. For example, compare the [full effect domain in §02.28](#0228-bornepr-assumption-split) with [a supplied finite response in §02.22.1](#02221-theorem-finite-positive-frame-representation).

## 02.27 Finite cochain Ward/anomaly closure

Let $C_k$ denote oriented chains of the clique complex of $K(9,11,13)$ over a commutative ring. Dualizing the boundary maps gives the cochain complex with arrows reversed. For chains,

```math
C_0\xleftarrow{\partial_1}C_1\xleftarrow{\partial_2}C_2,
\qquad \partial_1\partial_2=0.
```

In `D0-GAUGE-MATTER-001` the [abstract pair](../03_FORMALIZATION/D0/Topology/BoundaryBoundary.lean#L5-L7) stores compatibility. For the tripartite boundary matrices, [`boundary1R_boundary2R_zero`](../03_FORMALIZATION/D0/Topology/GenericTripartiteFirstHomologyRing.lean#L346-L377) proves it. Moreover [`boundary_exact_R`](../03_FORMALIZATION/D0/Topology/GenericTripartiteFirstHomologyRing.lean#L399-L407) gives $\partial_1 j=0$ **if and only if** $j=\partial_2 f$ for some face chain $f$. A physical Ward identity requires a reason why the actual current satisfies either condition.

For the [left-handed Weyl inventory](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-fixed-representation-and-the-charge-equations) with charges $(1/6,-2/3,1/3,-1/2,1,0)$ and multiplicities $(6,3,3,2,1,1)$ in the order $(q_L,u^c,d^c,\ell_L,e^c,\nu^c)$, check

```math
\begin{aligned} A_{33Y}&=2Y_q+Y_{u^c}+Y_{d^c}=0,&
A_{22Y}&=3Y_q+Y_\ell=0,
\\A_{YYY}&=\sum_i m_iY_i^3=0,&
A_{grav^2Y}&=\sum_i m_iY_i=0.\end{aligned}
```

The common nonzero group index has been divided out of each mixed sum. [`D0-GAUGE-MATTER-002`](../03_FORMALIZATION/D0/Gauge/AnomalySums.lean#L6-L28) checks exactly these four cancellations. [Omitting the charge $`+1`$ singlet](../04_CERTIFICATES/vp_v1132_gauge_matter_ward_anomaly.py#L76-L96) makes the last two sums $-1$ and leaves the first two zero.

### Conditions for the gauge interpretation

Keep four operations separate. Here path sums are finite and multiplication of reversible paths is taken in a group, for example loops at one base point modulo cancellation of immediate reversals. Open paths between different points need an explicit composition rule.

**Scale change.** For a family of graph observables at consecutive levels write

```math
g(k)=\pi_{k+1\to k}\big(g(k+1)\big)+r_k.
```

Derive or bound the error `r_k` and give the projection and starting data. Without those inputs the equation can define a residual for arbitrary couplings.

**Local symmetry.** Permutations preserving every test form a subgroup of `S_N` on the `N` outgoing edges. Full symmetry requires invariance under every permutation. Passage to a continuous gauge action needs an explicit representation.

**Ward identity.** Reindexing a sum over paths by a bijection preserves it for arbitrary weights. Deriving a conserved current requires additional structure, such as invariance of an action under a differentiable family of local variations, with its boundary terms specified.

**Complex representation.** In a group algebra of reversible paths write

```math
\Big(\textstyle\sum_\gamma a_\gamma\,\gamma\Big)^{\dagger}:=\sum_\gamma a_\gamma^{*}\,\gamma^{-1},\qquad \Pi_\rho(A)=\sum_\gamma \iota(a_\gamma)\rho(\gamma).
```

Here $A=\sum_\gamma a_\gamma\gamma$. Choose a scalar embedding $\iota$ with $\iota(a^*)=\overline{\iota(a)}$ and a **one-dimensional** unitary character $\rho$. Then $\rho(\gamma^{-1})=\overline{\rho(\gamma)}$ and multiplicativity gives a star homomorphism. For the real embedding of $\mathbb Q(\varphi)$ the involution is the identity. Exchanging $\varphi$ with its conjugate root fails the condition. For the complex amplitude $\psi=\Pi_\rho(A)$,

```math
|\psi|^2=\Pi_\rho\big(AA^{\dagger}\big).
```

This identity still needs a response law and normalization to give probabilities. For a different representation, [`D0-QUATERNION-MIXED-CURVATURE-001`](../03_FORMALIZATION/D0/Geometry/QuaternionMixedCurvature.lean#L33-L52) gives $G(u)G(v)+G(v)G(u)=-2(u\cdot v)I$ and $[G(u),G(v)]=2G(u\times v)$ on real four-vectors. A scalar character kills commutators in the group algebra and cannot retain such noncommuting matrix data.

### 02.27.1 Bounds at fixed resolution

On a nonempty finite index set $N$ take a real matrix $L$ with entries bounded in magnitude by $B$ and $\rho_i\ge\rho_{\min}>0$. Set $W=\operatorname{diag}(\rho_i^{-1/2})$. The [trace power](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L16-L21) is $\operatorname{Tr}((WLW)^k)$ by the [weight convention](../03_FORMALIZATION/D0/Geometry/ConformalLaplacianTrace.lean#L14-L19). [LatticeHydroNoBlowup](../03_FORMALIZATION/D0/Dynamics/LatticeHydroNoBlowup.lean#L34-L66) states the following estimate (`D0-HYDRO-NO-BLOWUP-KAPPA-001`).

$$
|\mathrm{spectralTracePower}(L,\rho,k)|
 \le |N|^{k+1}(B/\rho_{\min})^k,\qquad k\ge3.
$$

Each entry of $WLW$ has magnitude at most $B/\rho_{\min}$. [Bounding entries of successive powers and summing the diagonal](../03_FORMALIZATION/D0/Geometry/SpectralActionLadder.lean#L117-L150) gives the estimate. The wrapper selects $k\ge3$ while the matrix bound holds for every natural $k$. The other conclusion is [existence of a compatible thread](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L176-L186) in the archive.
Neither conclusion provides a velocity trajectory satisfying fluid equations. The bound can grow with the number of sites and the inverse density floor.

Finite dimension allows $x'=x^2$, $x(0)=1$, with $x(t)=1/(1-t)$ diverging at $t=1$. A fluid regularity argument needs evolution estimates that persist under refinement.
## 02.28 Born/EPR assumption split

[Finite normalization](#02221-theorem-finite-positive-frame-representation) uses a nonnegative response with positive sum and the recovery equation $p_i\sum_j r_j=r_i$. Using a trace requires specified effects
and a detector representation. The states $(|0\rangle\pm|1\rangle)/\sqrt 2$ both give $(1/2,1/2)$ in the original basis. The projector onto the plus state instead returns 1 and 0.

[Busch's theorem on effects](https://arxiv.org/pdf/quant-ph/9909073v3#page=1) assumes probabilities on **all** effects, normalization at $I$ and countable additivity for sums bounded by $I$. This includes qubits. [Corollary 19 of Masanes, Galley and Müller](https://arxiv.org/pdf/1811.11060v2#page=14) uses the possibility of state estimation and closure under system composition for families of outcome probability functions. A finite response table supplies neither set of hypotheses.

**Which real model?** [Figure 2 of Renou et al.](https://arxiv.org/pdf/2101.10873v2#page=4) uses two independent sources, three observers and the usual tensor product in the real model. [Barrios Hita et al.](https://arxiv.org/pdf/2503.17307v2#page=12) use a quotient in composing systems. To illustrate the difference for two qubits put
$S(x)=(\Re x,\Im x)$, $`T(A)=\begin{pmatrix}\Re A&-\Im A\\\Im A&\Re A\end{pmatrix}`$. Send the real and imaginary flags to $(|00\rangle-|11\rangle)/\sqrt2$ and $(|01\rangle+|10\rangle)/\sqrt2$ respectively, leaving the two base indices alone. These flag vectors are orthonormal. For the resulting isometry $E:\mathbb R^8\to\mathbb R^{16}$,

$$ (T(A)\otimes T(B))E=E T(A\otimes B),\qquad S(x)^T T(C) S(y)=\Re(x^\dagger C y). $$

The [finite check](../04_CERTIFICATES/vp_d0_composition_real_quotient.py#L50-L72) uses $e=\sqrt2 E$ and verifies $e^\top e=2I$. It tests all 64 pairs from a real basis of $M_2(\mathbb C)$ and the full real state basis. Multilinearity extends the identities to all inputs
(`D0-COMPOSITION-REAL-QUOTIENT-EQUIVALENCE-001`). On the shared eight-dimensional subspace the two local actions of $i$ agree. They differ on the full product. In $Q_8$, $i^2=-1$ is central while $i$ is not. This relation alone cannot prescribe the composition map or guarantee that independent preparations remain independent.

**Commutation and independence.** On $(|00\rangle+|11\rangle)/\sqrt2$, the local observables $Z\otimes I,I\otimes Z$ commute. Both means vanish while [the mean of the product](../04_CERTIFICATES/vp_d0_composition_real_quotient.py#L73-L79) equals one. The [CHSH calculation](#02223-theorem-finite-chsh-support) therefore still needs a preparation, source assumptions and local measurements.

### A second example of a conditional result

The proposed finite analogue (D0-Hodge-class) uses compatible rational cohomology data. Its proposed realization uses rational combinations of subcomplexes respecting refinement.

The [formal statement](../03_FORMALIZATION/D0/Topology/HodgeAlgebraicRealization.lean#L23-L44) takes a selector on two labels,

1. `algebraic`
2. `nonAlgebraicIndex`

The field `algebraic_forced` assumes strict selection of the first label (`ASSUMP-HODGE-ALGEBRAIC-FORCING`). [Uniqueness](../03_FORMALIZATION/D0/Topology/HodgeAlgebraicRealization.lean#L50-L60) in `D0-HODGE-M1-REDUCTIO-001` follows from that field. Here [`RequiresExternalCatalogue`](../03_FORMALIZATION/D0/Foundation/M1Predicate.lean#L50) means failure of the supplied predicate on the second label.
The model does not construct cycles or show that a given cohomology class admits such a representative.

Stability under conjugation alone cannot determine Hodge type. If a nonzero class has type $(p,q)$ with $p\ne q$, adding its conjugate gives a fixed class with two components, of types $(p,q)$ and $(q,p)$. This tests the symmetry alone and does not assert rationality of that sum.

The classical conjecture lies outside this two-label selector. The lesson for the detector
calculation is the same. Identify which part of the result is already specified by the input.
## 02.29 Phase-unfolding and residue-branch theorem

Take unit ticks on a circle of circumference $\tau>0$. For integers $q\ge1$ and $m$, write $n=a+tq$ with $0\le a<q$. Relative to $a$, the phase is $t(q-m\tau)$ modulo $\tau$. If $q$ nearly spans $m$ turns, each residue labels a slowly drifting branch.

Keep the residues with $\gcd(a,q)=1$. There are $\varphi_E(q)$ such labels by definition of Euler's totient. Observing that many branches requires resolving their labels.

The [scene counts](../03_FORMALIZATION/D0/Combinatorics/PhaseUnfolding.lean#L5-L24) give

```math
d_{13}=33-13=20=\varphi_E(44)=44(1-1/2)(1-1/11),
```

and, for the classical large-scale return `710≈113·2π`,

```math
\varphi_E(710)=710(1-1/2)(1-1/5)(1-1/71)=280=|\Omega_8|\cdot35.
```

The quotient $280/8=35$ is an average. Sorting the coprime representatives and assigning consecutive blocks of 35 would give equal fibres. Reduction modulo 8 does not descend to residues modulo 710, since changing a representative by 710 changes its remainder by 6.

### Reflection in a spectral parameter

A finite spectrum permits several encodings. One has to specify which, if any, has the proposed reflection symmetry.

For example, restrict a finite self-adjoint $D$ to the orthogonal complement of its kernel. For the positive eigenvalues $\lambda_j$ of $D^2$, counted with multiplicity, $\zeta_D(s)=\operatorname{tr}|D|^{-s}=\sum_j\lambda_j^{-s/2}$.

**Reflection.** The equation $\sigma=1-\sigma$ has the unique solution $\sigma=1/2$. This is the content of
[CriticalAxisM1](../03_FORMALIZATION/D0/Spectral/CriticalAxisM1.lean) (`D0-RIEMANN-AXIS-M1-001`). The
application of the reflection to a spectrum is an additional premise (`ASSUMP-PACKAGING-REFLECTION-SYMMETRY`).

A spectral sum need not have this symmetry. For `D=[2]` the values at zero and one are 1 and 1/2. Even
a reflection-symmetric function can have distinct
zeros interchanged by reflection, as `s(1−s)` does.

Consequently the fixed point establishes neither a functional equation nor the location of zeros. The Riemann hypothesis is outside the finite calculation.

## 02.30 Phase-unfolding master chain

How long can a branch be followed at a given resolution? Keep the registration as well as the phase,

$$
U_\tau(n)=(n,n\bmod \tau).
$$

After $t$ returns the circular distance from the starting phase is at most $`|t|\,|q-m\tau|`$. Equality holds up to half a circumference. Further winding can bring one endpoint close again even if the intermediate phases left the tolerance interval.

For the [terminal capacities](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0122-candidate-return-windows-from-terminal-capacity) and $\tau=2\pi$ the proposed counts are

```math
q_T=|\mathrm{Role}|\,|V_{11}|=4\cdot11=44,
\qquad
m_T=|\mathrm{Role}|+\operatorname{rank}(A_K)=4+3=7.
```

At a displacement tolerance of $0.02$ the first positive return occurs at 44 ticks. Indeed

$$
|44-14\pi|\simeq0.017703,\qquad \min_{1\le m\le6}\operatorname{dist}(2\pi m,\mathbb Z)=8\pi-25>0.13.
$$

The nearest integers for those six turns are $6,13,19,25,31,38$. Zero turns cannot fit a positive tick, and seven turns cannot fit any earlier tick at this tolerance. At 88 ticks the displacement already exceeds $0.035$.

For the [second candidate](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0119-phase-unfolding-master-chain) the counts are

$$
\begin{aligned} q_{EW}&=2(4+1)(2\cdot33+4+1)=710,\\
m_{EW}&=(4+1)d_{13}+|V_{13}|=113.
\end{aligned}
$$

Fix the units before testing it. The [ratio test](../03_FORMALIZATION/D0/Geometry/PhaseReturnBranchCount.lean#L54-L90) and the phase test give

$$
|710/113-2\pi|\simeq 5.3353\cdot10^{-7},\qquad |710-113\cdot2\pi|\simeq6.0289\cdot10^{-5}.
$$

Thus a tolerance of $10^{-6}$ accepts only the ratio. At a **phase** tolerance of $10^{-4}$, any hit with $1\le q\le710$ has $1\le m\le113$ and

$$
|q/m-2\pi|\le10^{-4}/m\le10^{-4}<377/60-2\pi.
$$

Hence `ew_best_before` forces $(q,m)=(710,113)$. Neither tolerance follows from the capacities. The candidate electroweak depth $D_{EW}=35$ also requires the [visibility filter and an equal partition](#0229-phase-unfolding-and-residue-branch-theorem) into the measured sectors.

### Master-chain anchor: one $\kappa$-invariant, two passports

The general question is whether two readouts of a finite object measure the same invariant. A shared input is insufficient. An adjacency matrix, for example, has both a nullity and a trace.

The historical analogy concerns two proposed records of rank. The finite result actually available here concerns the adjacency matrix of the scene.

[BSDRankNullityPassport](../03_FORMALIZATION/D0/Synthesis/BSDRankNullityPassport.lean#L27-L34) reuses the scene calculation
(`D0-BSD-RANK-PASSPORT-001`, `D0-KERNEL-ZONE-SPLIT-001`). The theorem records the vertex and
edge counts, three row patterns and a list of thirty within-zone differences in the kernel.

For the dimension over $\mathbb Q$, choose a base vertex in each zone. Subtract its basis vector from
the other basis vectors there. Each difference has its own nonbase coordinate. The three supports are disjoint across zones and the total number of independent kernel vectors is

$$
(9-1)+(11-1)+(13-1)=30.
$$

The complementary space of zone-constant vectors carries [$`A_W`$ of §02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum). Its determinant is $2\cdot9\cdot11\cdot13\ne0$. Hence the adjacency has nullity thirty and rank three.

The analogy with analytic rank supplies no identification of the two measurements. No conclusion
concerning the Birch–Swinnerton-Dyer conjecture or its further arithmetic factors enters the derivation.


## 02.31 Φ as primitive positive-response capacity

To apply [§02.9](#029-minimal-positive-response-theorem-for-the-base-equation) at a first stop, measure the direct weight $p$ and the two-use return weight $w_R$. Exhaustion alone gives

$$
p+w_R=1.
$$

With $w_R=pr$, the effective second factor $r$ has to equal $p$ to reproduce the same multiplicative rule. For instance,

$$
r=1/2\Longrightarrow p=2/3,\quad w_R=1/3,
\qquad
r=p\Longrightarrow p=\varphi^{-1},\quad w_R=\varphi^{-2}.
$$

Only the latter rule gives the half-gap used in [§02.5](#025-the-theorem-chain-inherited-from-book_01),

$$
\delta_0=\frac{p-p^2}{2}=\frac{p(1-p)}2=\frac{1}{2\varphi^3}.
$$

In a probability calculation check the second conditional weight. For an amplitude check whether the observed weight is its squared norm. Using the same letter for both changes the normalization.

## 02.32 Hurwitz-rigid phase generator and non-resonant spatial unfolding

[Book 01 §01.21](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0121-hurwitz-rigid-phase-generator-and-non-resonant-spatial-unfolding) uses the irrational turn fraction $p^2=\varphi^{-2}$. The [period-one comparison](../03_FORMALIZATION/D0/NumberTheory/EXTERNAL_BACKGROUND_HURWITZ_MINIMAX.md#which-phase-maximizes-the-period-one-expression) maximizes $1/\sqrt{a^2+4}$ over integers $a\ge1$. Irrationality rules out exact periodic locking. A bound for the chosen observable is still needed for finite-time averaging.

## 02.33 Forced return windows and non-post-hoc phase unfolding

[Book 01 §01.22](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0122-candidate-return-windows-from-terminal-capacity) assigns the periods. For a joint return the [divisibility test](../03_FORMALIZATION/D0/Combinatorics/PhaseTowerMinimality.lean#L26-L62) gives $\operatorname{lcm}(4,11)=44$ and $\operatorname{lcm}(10,71)=710$. This fixes the tick counts only under those assignments. A unit tick on the circle of [§02.30](#0230-phase-unfolding-master-chain) advances by $1/(2\pi)$ turns. Replacing that by $p^2$ changes the test.


## 02.34 Master Evolution and φ-quasicrystal proof spine

**Evolution.** [MasterEvolutionTheorem](../03_FORMALIZATION/D0/Dynamics/MasterEvolutionTheorem.lean#L94-L118)
combines the identities of `D0-MASTER-EVOLUTION-001`. For $`T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)`$ and Lucas numbers $L_0=2,L_1=1,L_{n+2}=L_{n+1}+L_n$ they include

$$
T^2+T-I=0,\qquad
\operatorname{tr} T^n=(-1)^nL_n,\qquad
(\det T^n)^2=1.
$$

The [time-energy operator](../03_FORMALIZATION/D0/Dynamics/TraceHeatLucasCore.lean#L7-L46) is $T^2$, with moments $\operatorname{tr}((T^2)^m)=L_{2m}$. For the other readout $|\det(I+T^n)|=|1+(-1)^n(1+L_n)|$ gives $4,9,11,20$ at $n=3,4,5,6$, including $4+9=13$ as a separate sum.
The [alternating sign](../03_FORMALIZATION/D0/Dynamics/DarkSectorCoarseGrain.lean#L9-L54) sums to zero on $2N$ steps. A fixed detector gives equal readings on equal evolved states.

The [phase model](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean#L17-L38) proves density of the integer orbit of $p^2$ and excludes a positive exact return. Its quasicrystal predicate combines nonperiodicity with the counts $44,20,710,35$.
`D0-QUASI-001` is a historical label.

**Hull and gaps.** The formal result linked to `D0-HULL-001` is
[KTheoryGapModule](../03_FORMALIZATION/D0/Claims/KTheoryGapModule.lean#L24-L49). It gives $0<p<1$ and $p^2=1-p$.
The [finite test](../04_CERTIFICATES/vp_gap_labeling_d0_tiling_hull.py#L34-L62) for `D0-KTHEORY-001` uses the 25 widest spacings of a 987-site Fibonacci ring. At each count $k$ it checks $k\equiv610m\pmod{987}$ and proximity of $k/987$ to $n+mp$ for the same $m$.
[Book 06 §06.31a](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0631a-gap-labeled-rg-bands) distinguishes these labels from a trace on a hull. Persistence of a gap needs a limiting argument.

**Solenoid comparison.** [The finite test](../04_CERTIFICATES/vp_noncommutative_solenoid_gravity.py)
for `D0-SOLENOID-001` uses $U_{ij}=\mathbf1_{j=i+1\bmod16}$ and diagonal $V$ with $V_{jj}=q^j$ for $0\le j<16$. Here $\theta=\varphi^{-1}$
and `q=exp(2πiθ)`. The difference `UV−qVU` vanishes except at the wrap from the last row to the
first column, where it is `1−q¹⁶`. An exact finite
relation would require $q^{16}=1$ by determinants. The defect has rank one here and vanishes at the control $\theta=9/16$.

With $`D=U+U^*+V+V^*`$ the numerical heat trace $\operatorname{tr}\exp(-0.1D^2)$ is about $11.1101433$.
For `D0-SOLENOID-GRAVITY-001` take the concrete transverse-traceless (TT) projector $\Pi$ of [§02.36](#0236-theorem-spine-for-the-matter-gauge-gravity-and-cosmology-sectors)
with identity middle operator, so $W_{\rm TT}=\Pi^2$ fixes the plane $\operatorname{im}\Pi$.
An **injective** $J$ with $D^2J=JW_{\rm TT}$ on this plane would require at least two independent eigenvectors of $D^2$ at one.
The [numerical check](../04_CERTIFICATES/vp_noncommutative_solenoid_gravity.py#L43-L62) requires fewer than two eigenvalues within $10^{-10}$ of one.
In this example the closest lies about $0.94918$ away. The test concerns the chosen unit normalization.
A physical intertwiner for other choices remains open.


### Seven uses of a sign

The same two-valued arithmetic occurs in different constructions. To compare them, state the objects on which the signs act and the map that transports the action.

**Elementary data (`D0-Z2-SPINOR-COVER-001`, `D0-ZETA8-REGISTRY-001`, `vp_z2_spinor_cover.py`, `D0.Synthesis.Z2SpinorCover.z2_spinor_cover`).** Some signs record the parity of a step. Others label a central subgroup or the two embeddings of a field. An isomorphism of abstract groups of order two is unique. It does not automatically identify their actions on states.

1. Field conjugation exchanges `φ` and `ψ`. It fixes their sum and product.
2. The error `ε_n=φⁿ−L_n=−ψⁿ` has sign `(−1)^{n+1}`.
3. The centre, commutator and Frattini subgroups of `Q₈` all equal `{±1}`.
4. A spin double cover has a two-element kernel. A physical use requires specifying rotations and their lift.
5. `Ω₈` includes a sign in its definition.
6. The toral matrix `T` has determinant `−1`.
7. Restricting scalars from the quadratic field $\mathbb Q(\sqrt5)$ to $\mathbb Q$ doubles the dimension of the four-dimensional quaternion algebra. The field has two real embeddings.

For item 3, $ij=-ji$ gives the commutator $-1$, the quotient by the centre is abelian and the three maximal subgroups meet in $`\{\pm1\}`$.

**Identities joining these counts.** For the toral matrix the signed Lucas trace, determinant and norm of the golden unit satisfy

$$
\operatorname{tr}(T^n)=\det(T^n)L_n,\qquad
\det T=\varphi\psi=-1.
$$

In particular,

$$
\det(T^{n+2})=\det(T^n),\qquad
\det(T^{n+1})=-\det(T^n).
$$

The sign of the approximation error in item 2 is opposite to `det(Tⁿ)`. It has the same period. Requiring a step to preserve the determinant excludes odd steps. Selecting the smallest positive such step gives two. Parity alone allows every positive even step.

The [formal synthesis](../03_FORMALIZATION/D0/Synthesis/Z2SpinorCover.lean#L49-L125) also checks that a specified quaternion sign squares to one, a Boolean label has cardinality two and $8=2\cdot4$. The formula $1-\varphi=\psi$ gives conjugation on the generator. On a field element $a+b\varphi$ with $a,b\in\mathbb Q$ use $a+b\psi$, since the affine map $x\mapsto1-x$ would exchange zero and one. The spin representation and physical orientation map need separate constructions.

For example, to use the sign as an observable of a scene, exhibit an action on the relevant records and a test distinguishing its two outcomes. The top-homology calculation below shows why a natural candidate can fail.

**Top homology.** Fill all triangles of $K(9,11,13)$ to form its clique complex. The distinct degrees force every graph automorphism to preserve each part.
Its action on integral $H_2$ is a [tensor product](../03_FORMALIZATION/D0/Topology/SceneTopHomologyOrientation.lean#L214-L255) of the three reduced permutation actions, of ranks $8,10,12$. Their determinants are units in $\mathbb Z$.
The Kronecker determinant formula raises these units to the powers $10\cdot12,8\cdot12,8\cdot10$. All are even. The action on the determinant line is therefore $+1$ even though the action on the lattice of rank $960$ can change a vector
(`D0-SCENE-TOP-HOMOLOGY-ORIENTATION-TRIVIAL-001`).

For $K(2,2,2)$ the exponents equal one. A [swap in one part](../03_FORMALIZATION/D0/Topology/SceneTopHomologyOrientation.lean#L268-L293) acts by $-1$.

**Recovering the scene.** Take the clique complex of $K(a,b,c)$ with positive integer part sizes. In its oriented simplex basis use the [unweighted operator](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L259-L282) $\Delta_2=\partial_2^{\mathsf T}\partial_2$.
A tensor mode takes a contribution $a$ from a constant first factor and zero from a zero-sum one, and likewise for $b,c$. The contributions add.
This gives the [three readings](../03_FORMALIZATION/D0/Synthesis/TopHodgeSpectralSceneReconstruction.lean#L95-L118)

$$
\begin{aligned}D&=\dim C_2=abc,\\
H&=\dim\ker\Delta_2=(a-1)(b-1)(c-1),\\
M_2&=\sum_\lambda\operatorname{mult}(\lambda)\lambda^2=D(a+b+c+6).
\end{aligned}
$$

To check the last equality, each squared row norm is $3^2+(a-1)+(b-1)+(c-1)$ by counting other triangles with a shared edge. Thus $(D,H,M_2)$ recovers triangle, vertex and edge counts

$$
T=D,\qquad V=M_2/D-6,\qquad E=T+V-1-H,
$$

by expanding $H$. The elementary symmetric functions are $V,E,T$ in that order. The sizes are the roots of $x^3-Vx^2+Ex-T$, with multiplicity.
At $(D,H,M_2)=(1287,960,50193)$ this polynomial is

$$
x^3-33x^2+359x-1287=(x-9)(x-11)(x-13).
$$

**One moment at the stated value.** Put $a\le b\le c$ temporarily and $d=a+b+c+6$.
From $abcd=50193$, all four numbers are odd. If $a=1$ then $bc(b+c)\equiv3\pmod 7$.
Thus $b,c,b+c$ are nonzero modulo 7. Their cubes are $\pm1$, so $(b+c)^3-b^3-c^3$ can only be $\pm1$ or $\pm3$, yet $3bc(b+c)\equiv2$.
Hence $a\ge3$.

If $d\le38$, then $a\le10$ and $4abc\le a(32-a)^2\le4840$ since the bound increases up to $32/3$. Thus $abcd\le1210\cdot38<50193$.
If $d\ge99$, then $abc\le507$, so $c\le56$. Now $a+b+c\ge93$ gives $b\ge19$,
contradicting $abc\le507$. Factoring $50193=3^3\cdot11\cdot13^2$ leaves just $d=39$ in $[39,98]$.
This gives $V=33$ and $T=1287$. In the [ordered test](../03_FORMALIZATION/D0/Synthesis/SceneInvariantOverdetermination.lean#L54-L65), substitute $c=33-a-b$ and check $a\le b\le c$.
[Lean](../03_FORMALIZATION/D0/Synthesis/TopHodgeSpectralSceneReconstruction.lean#L229-L306) recovers $`\{9,11,13\}`$
without an external search bound (`D0-TOP-HODGE-SPECTRAL-SCENE-RECONSTRUCTION-001`). See [Book 01 §01.8.1](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0181-homology-reads-the-quotient-scene-not-a-preferred-label) for a five-part example with the same moment.

**Generic inverse.** Equality of $(D,H,M_2)$ implies equality of the root multisets by the
[common cubic argument](../03_FORMALIZATION/D0/Combinatorics/TripartiteVieta.lean), including repeated roots
(`D0-TOP-HODGE-INVERSE-SPECTRAL-RIGIDITY-001`).
[Check the three omissions](../03_FORMALIZATION/D0/Synthesis/TopHodgeInverseSpectralRigidity.lean#L133-L217) by substituting the part sizes above. Dropping $H$ permits $(2,6,6)$ and $(3,3,8)$ at $(D,M_2)=(72,1440)$.
Dropping $M_2$ permits $(2,15,15)$ and $(3,3,50)$ at $(D,H)=(450,196)$.
Dropping $D$ permits $(3,17,22)$ and $(4,8,33)$ at $(H,M_2)=(672,53856)$.
No spectral coordinate singles out a labelling.

**From top Hodge data to normalized transfer.** In the [row-normalized quotient](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L75-L85) $M$ the first row is $(0,b,c)/(b+c)$.
For $I-M$ the rows sum to zero and the trace is three. Summing the three principal minors of order two gives the linear coefficient of its
[characteristic polynomial](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L272-L314),

$$
\det(xI-(I-M))
 =x\left(x^2-3x+\frac{2VE}{VE-T}\right),
\qquad
VE-T=(a+b)(a+c)(b+c)>0.
$$

The active product $2VE/(VE-T)$ is $359/160$ here, equal to $\det T_2$ in [§02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum)
(`D0-TOP-HODGE-NORMALIZED-QUOTIENT-SPECTRUM-001`). The squared separation of the roots is
$(VE-9T)/(VE-T)$. The numerator $\sum_{\rm cyc}a(b-c)^2$ vanishes exactly at $a=b=c$.

On $(b-d,b,b+d)$ the numerator is $6bd^2$. Changing $(9,11,13)$ to $(10,11,12)$
quarters it. The squared separation changes
from $1/40$ to $1/161$ because the degree
product changes as well. The active polynomial leaves the choice of coordinates for $X$ in [§02.18.4](#02184-the-zone-matrix-m-and-its-active-spectrum) open.

Here the three [degree fibres](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L129-L162) of degrees $24,22,20$ define
the lift $C$ of zone values and the restriction $R$ by uniform averaging in each zone,
with $RC=I_3$. Since the [full walk](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L408-L422) is $CMR$, its
Laplacian satisfies

```math
L_{\rm full}=(I-CR)+C\,L_{\rm quot}\,R.
```

The archive $\ker R$, the constant line and the lift of $\ker(216,242,260)$
give the [block decomposition](../03_FORMALIZATION/D0/Synthesis/AutomorphismHodgeSDEDecomposition.lean#L457-L501)

$$
\mathbb Q^{33}=A_{30}\oplus S_1\oplus D_2,\qquad
L_{\rm full}\simeq I_{30}\oplus0\oplus T_{S_{DE}},
$$

with [projector traces](../03_FORMALIZATION/D0/Synthesis/AutomorphismHodgeSDEDecomposition.lean#L299-L329) $30,1,2$. Here $T_{S_{DE}}=T_2$. See
`D0-INTRINSIC-QUOTIENT-RECONSTRUCTION-001`
and `D0-AUTOMORPHISM-HODGE-SDE-DECOMPOSITION-001`.
The [maps in Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08125-exact-normalized-conjugacy) check the intertwining.
Generation labels and a continuum law
require additional input.

**Products.** Write $d_a=b+c$, $d_b=a+c$, $d_c=a+b$
and $S=ad_a+bd_b+cd_c=2E$. Let $\delta=e_2(I-M)=2VE/(VE-T)$.
In the [tensor spectrum](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L307-L343) the all-constant mode contributes $V$, and varying just the first factor contributes $d_a$ with multiplicity $a-1$.
Include the two cyclic choices to obtain

```math
K_{\rm high}
 =(a+b+c)d_a^{a-1}d_b^{b-1}d_c^{c-1}
 =\delta\,\frac{d_a^a d_b^b d_c^c}{S}.
```

The modes with exactly one constant factor give $K_{\rm low}=a^{(b-1)(c-1)}b^{(a-1)(c-1)}c^{(a-1)(b-1)}$. Modes with no constant factor have eigenvalue zero and are omitted. Thus

```math
\operatorname{pdet}^{+}(\Delta_2)
 =K_{\rm low}\,\delta\,\frac{d_a^a d_b^b d_c^c}{S}
```

by the [product identity](../03_FORMALIZATION/D0/Synthesis/TopHodgeKirchhoffStationaryBridge.lean#L253-L288) (`D0-TOP-HODGE-KIRCHHOFF-STATIONARY-BRIDGE-001`). For $L=I-M$ the identity

$$
e_2(L)=((\operatorname{tr}L)^2-\operatorname{tr}(L^2))/2
$$

shows the basis independence of $\delta$. Now delete the first vertex of part $a$ from the **integer** graph Laplacian $\operatorname{diag}(d_v)-A$, keeping the original degrees. The
[cofactor calculation](../03_FORMALIZATION/D0/Synthesis/CompleteTripartiteMatrixTreeBridge.lean#L439-L463) gives $\det\widehat L=K_{\rm high}$
(`D0-COMPLETE-TRIPARTITE-LAPLACIAN-COFACTOR-BRIDGE-001`). Counting spanning trees requires the separate matrix-tree theorem.

## 02.34a Operator recognition without a preselected tripartite class

Which readings determine the graph in [Book 01 §01.20](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#orbital-rigidity-for-a-fixed-partition)? Fix a finite simple undirected graph with adjacency $A$. Write $n,E,T$ for its numbers of vertices, edges and unordered triangles. In this section $D$ counts directed edges and $C$ counts closed three-step walks, with three starting points and two directions per triangle.

$$
D=\operatorname{tr}A^2=2E,\qquad W=\sum_v d_v^2,\qquad U=W-D,\qquad C=\operatorname{tr}A^3=6T.
$$

Each middle site $v$ gives $d_v^2$ ordered two-step walks. Exactly $d_v$ return to their starting point. Thus $U$ counts the nonreturns. A repeated walk adds no evidence to a lower bound on distinct walks.
Computing the counts on a graph already built with the target sizes checks consistency only.

### What can the holder distinguish?

First join sites exactly when their complete future profiles differ. The [verification kernel](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L182-L191) proves this comparison rule on represented records. [VerifiedScene](../03_FORMALIZATION/D0/Synthesis/VerifiedScene.lean#L248-L266) assumes the edge binding for all pairs on one sample, with a fixed line and catalogue. Given $C=7722$ (**1287 unordered triangles**) and either bound below, the classes of equal profiles have sizes $9,11,13$ up to order, so $n=33$ and $E=359$.

| Independently established reading | Sufficient range | Closest alternatives on the left and right |
|---|---|---|
| Edges | $330\le E\le362$ | 329 and 363 |
| Two-step walks, every nonreturn counted once, any subset of returns included | $14719\le R\le16565$ | 14718 and 16566 |

In the second row one only needs $W\ge14719$ and $U\le16565$. Since $U\le R\le W$, either return convention in [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#060-active-timeevolution-sector-law) works. These intervals isolate the only possible graph. An exact count of 330 edges would contradict the assumptions, since the conclusion also fixes the exact count at 359.

**Proof.** Sort the positive row multiplicities. Adding a new class of size $k$ sends $(n,E,T)$ to $(n+k,E+nk,T+Ek)$, since each new triangle uses an old edge. For a next size at least $a$, two more classes would cost at least $a(2E+na)$ triangles. If this exceeds the remaining budget only the last size needs checking. The first size satisfies $a^3\le1287$. Lean proves that the finite test covers every sorted list. Running out of search depth makes the test fail.
The [independent enumeration](../04_CERTIFICATES/vp_spectral_scene_rigidity.py) gives 20 lists. The two closest alternatives to $(9,11,13)$ are $(3,5,6,19)$ and $(3,3,7,24)$ at the indicated endpoints. The first allows 14718 walks including all returns. The second already has 16566 without any. For the scene itself $14990\le R\le15708$. This test identifies the graph while leaving the actual rule for returns open.

### What if the observed edges are arbitrary?

[WalkSceneRecognition](../03_FORMALIZATION/D0/Synthesis/WalkSceneRecognition.lean#L683-L719) proves a different reading of `D0-DENSE-OPERATOR-SCENE-RIGIDITY-001`. With no profile, partition or rank bound assumed, the following one-sided bounds **on one graph** force $K(9,11,13)$ up to relabelling.

$$
n\le33,\qquad T\le1287,\qquad (W\ge15691\ \text{or}\ U\ge14973).
$$

**Count the failures.** Let $B$ count unordered triples spanning exactly one edge. For each edge $xy$ there are $n-d_x-d_y+|N(x)\cap N(y)|$ sites meeting neither endpoint. Hence

$$
 B=nE-W+3T.
$$

A full comparison has $B=0$. Conversely, if $B=0$, nonadjacent vertices have identical neighbourhoods, since any difference would give one edge on three sites. For arbitrary edges first [bound](../03_FORMALIZATION/D0/Synthesis/WalkSceneRecognition.lean#L202-L270) $`E`$.

1. At each vertex put $r=d_v$, $s=n-r$, and let $a_v$ count missing edges across its neighbourhood cut. Each bad triple contributes at its two adjacent sites, so $\sum a_v=2B$. If $E\ge360$, summing $2(r-22)^2+(r-22)+a_v$ gives $(n-87)2E+946n+6T\le60$. All terms are nonnegative and $n<33$ would give a negative sum. Some vertex has cost at most one. Thus $r=21,a_v=0$ or $r=22,a_v\le1$.
2. Write $a=a_v$ and $b$ for the internal edge count on the $s$ side. The $r$ side has $E-rs+a-b$ internal edges. Their triangles with one site across, together with those from the $s$ side, number at least $s(E-rs+a-b)+rb-a(r-1+b)$. Each missing crossing spoils at most $r-1$ choices on the first side and $b$ on the other. The two cases give at least $1296+9b$ and $1298-10a+(11-a)b\ge1288$ triangles respectively. Both exceed 1287.
3. With $E\le359$, the identity for $B\ge0$ and either walk bound give $n=33,E=359,W\le15708,B\le17$. For example $U=(n-2)E+3T-B$. A drop to 358 edges allows at most 14959 nonreturns.
4. In a set of $m$ sites [connected by missing edges](../03_FORMALIZATION/D0/Synthesis/WalkSceneRecognition.lean#L378-L435), any original edge forces at least $m-2$ bad triples. A shortest missing-edge path between its endpoints starts with three sites forming one such triple, since a missing chord would shorten the path. Grow along missing edges. A new site missing every old site gives a triple with an old edge. Otherwise its adjacency changes along some old missing-edge path, giving a new bad triple.
5. Each component of the complement that contains no original edge has size at most 13. Indeed $\sum_v(d_v-21)(d_v-22)\le80$, whereas 14 such sites would each contribute at least six. With just one component step 4 exceeds the budget. With two, either both contain edges and cost at least 29 triples, or the larger has size at least 20 and costs at least 18. Thus there are at least three components.
6. Group whole components into three nonempty sets. All crossings are present. A set of size $k\le8$ contributes at least $k(12-k)(11-k)>80$ to the same sum. Also $\sum_v(d_v-20)(d_v-21)\le130$ excludes two sets of sizes 9 and 9 or 9 and 10, since each 9 contributes at least 108 and each 10 at least 60. This gives [sizes between 9 and 13](../03_FORMALIZATION/D0/Synthesis/WalkSceneRecognition.lean#L518-L623). With sum 33 their sum of squares is at most 371, attained only at $(9,11,13)$ up to order. Crossings already require $(33^2-371)/2=359$ edges. No internal edge remains.

**Sharp loss.** At most 17 missing ordered walks are harmless under either convention. Removing one edge between the two small parts of $K(10,10,13)$ gives $E=359,T=1287,W=15690,U=14972$. One further loss admits this rival. Appending an isolated vertex to the scene tests the size bound. The balanced graph $K(11,11,11)$ tests the triangle bound.

### When rank is available

For symmetric binary $A$ over $\mathbb Q$ with zero diagonal, [DenseOperatorSceneRigidity](../03_FORMALIZATION/D0/Synthesis/DenseOperatorSceneRigidity.lean#L101-L136) uses $n=33$, $\operatorname{rank}A\le3$ and $\operatorname{tr}(A^2)=718$. The 359 edges exceed $33^2/4$, forcing a triangle. Its invertible block $B=J-I$ has $B^{-1}=J/2-I$ for the all-ones matrix $J$. Rank three gives $A_{ij}=v_i^\top B^{-1}v_j$ for the three anchor entries $v_i$. The diagonal condition reads $s_i^2/2-s_i=0$ with $s_i=\sum_k(v_i)_k$. Each nonisolated site misses one anchor. The formula joins precisely sites missing different anchors.
This is the equality case of [Akbari, Cameron and Khosrovshahi, Corollary 8, p. 11, indexed preprint](https://maths.qmul.ac.uk/~pjc/preprints/ranksign.pdf#page=11), allowing isolates. Alternatively, take all edges positive in [Fan, Du and Dong, Theorem 2.4, p. 3](https://arxiv.org/pdf/1207.6765#page=3). Equality of the neighbourhoods within each part is then automatic. The argument above works directly from the matrix. With at most 32 active sites the three parts give at most $\lfloor32^2/3\rfloor=341$ edges. Thus all 33 sites participate and [the two counts](../03_FORMALIZATION/D0/Synthesis/SceneInvariantOverdetermination.lean#L47-L51) fix the sizes. Lean gives the isomorphism and $\operatorname{tr}(A^3)=7722$ without `ASSUMP-SMITH-ONE-POSITIVE`. [Deleting one edge](../04_CERTIFICATES/vp_spectral_scene_rigidity.py#L255-L285) between the 12-parts of $K(12,12,9)$ preserves both traces at rank five.

**Reproduction.** Run [the script](../04_CERTIFICATES/vp_spectral_scene_rigidity.py) without arguments for all 33,867 labelled graphs on one to six sites and the controls. The first query below returns only $9,11,13$. The second reads a simple adjacency in JSON (replace `-` by a file path for another input). The zero-based `witness` is `[0,1,2]`, an edge and a site adjacent to neither endpoint. Such a triple rules out the profile interpretation.

```sh
python3 -B 04_CERTIFICATES/vp_spectral_scene_rigidity.py --walks 14719 16565
printf '%s\n' '[[0,1,0],[1,0,0],[0,0,0]]' | python3 -B 04_CERTIFICATES/vp_spectral_scene_rigidity.py --matrix -
```

## 02.34b Scene selection from comparison statistics without rank bounds

**Capacity.** Take positive integer sizes with total $N$ and put $P_j=\sum_i(n_i/N)^j$. Require $P_2=371/1089$. Since this fraction is reduced, $33^2\mid N^2$, so $33\mid N$. At 33 the [17 eligible partitions](../04_CERTIFICATES/vp_scene_free_class_selection.py#L11-L27) have a unique minimizer up to order (`D0-SCENE-FREE-PARTITION-SELECTOR-001`),
```math
\sum_i n_i^3\ge4257,\qquad \sum_i n_i^3=4257\iff (n_i)=(9,11,13)\quad\text{in increasing order}.
```
The next sum is 4617 for $(1,8,9,15)$, or 4797 for $(3,4,11,15)$ if each part is at least two. Joining different labels gives $K(9,11,13)$ at the minimum. Replication preserves the probabilities. Even the primitive triple $(61,83,87)$ at 231 lowers $P_3$ at this $P_2$ (`D0-NATIVE-SIZE-COMPOSITIONAL-LIMIT-NOGO-001`).

**Global comparison.** Put $r=P_3/P_2^2\ge1$ by Cauchy. For the [pair estimator with replacement](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0182-scene-free-class-selection-by-comparison-statistics) the relative variance $\rho_L=[2(718/371)+4(L-2)(r-1)]/[L(L-1)]$ increases strictly in $r$ for $L\ge3$. At $L=2$ all 17 tie (`D0-COMPOSITIONAL-U-STATISTICS-VARIANCE-001`). For $(9,11,13)$, $r=140481/137641$ and $\rho_L=(510036/L+11360)/(137641(L-1))$ decreases for $L>1$. Thus $\rho_L\le\rho_3=90686/137641<1$ for $L\ge3$.
For $0<\lambda\le1$ the cost $\log 33+\lambda\log(1+\rho_L)$ is then below $\log66$, a lower bound for any larger eligible capacity. [`finite_cost_selector`](../03_FORMALIZATION/D0/Synthesis/ZoneCountCompleteness.lean#L341-L380) allows real $L\ge3$ in this inequality (`D0-FINITE-COST-COMPOSITIONAL-SELECTOR-001`). Sampling uses integer $L$. Deriving the price and its attainment by the physical process remains open.
## 02.34c Covariant active-archive channels, memory dimension 31 and degree preservation

On $H=\mathbb C^{33}$ let $P$ average over $G=S_9\times S_{11}\times S_{13}$ and $Q=I-P$. Every linear operator commuting with $G$ commutes with $P$, so preserves both the zone constants $PH$ and the archive $QH$. The degrees $24,22,20$ single out the three zone lines in $PH$. Commutation with $G$ alone allows mixing those lines.

**Memory.** A [pure memory allocation](../04_CERTIFICATES/vp_covariant_archive_dynamics.py#L48-L70) with one forward line and a full copy of each archive sector has dimension $1+8+10+12=31$ (`D0-COVARIANT-ARCHIVE-CHANNEL-CLASSIFICATION-001`). The script checks the sum. Participation of all sectors needs a reason. [Error-free comparison](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003a-exact-verification-forces-orthogonal-registration-supports) needs orthogonal record supports (`D0-VERIFIABLE-REGISTRATION-ORTHOGONALITY-001`). For a forward weight $p$ preserving the input zone and a return of weight $1-p>0$ into its matching archive, the expected degree on a pure zone input is $p d_a+(1-p)e_a$. Preservation forces the archive value $e_a=d_a$ in this model. The dimension alone supplies neither this routing nor a projective readout.

**Trace.** On the tower of [Book 01 §01.8.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0184-compositional-multi-register-algebra-af-tower-and-reference-frame-threshold), $\mathcal A_k=\operatorname{End}_G(H^{\otimes k})$ has dimension $a_k=|G|^{-1}\sum_g f(g)^{2k}$ by orbit counting, where $f$ counts fixed vertices and $a_0=1$ (`D0-COMPOSITIONAL-SCENE-ALGEBRA-TOWER-001`).
Embed $X\mapsto X\otimes I$. For an irreducible character $\chi$ occurring at level $n>k$, inserting its central projector gives the normalized block trace of $X$ as $\sum_g\overline{\chi(g)}\operatorname{Tr}(XU_k(g)) f(g)^{n-k}/\sum_g\overline{\chi(g)} f(g)^n$, where $U_k$ is the tensor action.
Only the identity fixes 33 vertices. Every other element fixes at most 31. Dividing both sums by $\chi(1)33^n$ gives the limit $\operatorname{Tr}(X)/33^k$ uniformly over the finitely many characters. Every tracial state restricts to a convex combination of block traces. Hence the compatible normalized traces give the unique tracial state on the completion.

**Choice of scale.** In the Hilbert completion for this trace, give $\mathcal A_k\ominus\mathcal A_{k-1}$ eigenvalue $b^k$ for $k\ge1$, $b>1$, and the constants eigenvalue zero. Left multiplication by a finite-level element and by its adjoint preserves all later levels. Hence their differences are invariant and the commutator is supported on a finite level. Each multiplicity $a_k-a_{k-1}$ is finite, giving compact resolvent.
With $x=b^{-s}$ the reduced zeta function is $|G|^{-1}\sum_g(f(g)^2-1)x/(1-f(g)^2 x)$ by geometric summation for $33^2|x|<1$, then meromorphic continuation. The [multiplicity estimate](../02_REGISTRY/research/A4D_NATIVE_SCENE_AF_METRIC_REFINEMENT.md#L211-L253) puts the convergence boundary at $\Re s=2\log(33)/\log b$. This depends on the choice of $b$.
## 02.34d Centred-triple calculus: the excess-collision identity and the toral reading of $P_2$

For the integer sizes $(m-\Delta,m,m+\Delta)$ with $m>\Delta\ge0$ and $N=3m$, expand the square sum and product, then divide the square sum by $N^2$ for the collision probability.

$$
\begin{aligned}\sum_i n_i^2 &= 3m^2 + 2\Delta^2,\\
\sum_i n_i^2 - \frac{N^2}{3} &= 2\Delta^2,\\
m^3-\prod_i n_i&=m\Delta^2,\\
P_2&=\frac13+\frac{2\Delta^2}{9m^2}.\end{aligned}
$$

With $(m,\Delta)=(11,2)$ the excess is $2\Delta^2=8=|\Omega_8|$ and the product defect is $m\Delta^2=44=q_T$ (`D0-EXCESS-COLLISION-EQUALS-OMEGA8-001`). For adjacency $A$ joining all pairs from different parts and none within, this gives

$$
P_2 = \frac13 + \frac{|\Omega_8|}{N^2} = \frac{371}{1089},\qquad
\operatorname{tr}A^2 = N^2 - \sum_i n_i^2 = 718,\qquad
\operatorname{tr}A^3 = 6\prod_i n_i = 7722.
$$

**Inputs.** For $T$ of [§02.34](#0234-master-evolution-and-φ-quasicrystal-proof-spine) use $|\det(T^n-I)|$. The [third fixed group](../04_CERTIFICATES/vp_toral_return_group_origin_of_scene.py#L57-L104) has order four and exponent two. Doubling for a sign gives eight. The [first larger count](../03_FORMALIZATION/D0/Geometry/ToralLucasPeriodicSeed.lean#L22-L39) is eleven at $n=5$, giving $q_T=4\cdot11=44$ (`D0-TORAL-ORIGIN-OF-QT-NONCIRCULAR-001`, `D0-TORAL-ORIGIN-OF-P2-001`). Every integer threshold from 5 to 10 works. A separate stop address is an assumption (`D0-M1-MINIMALITY-THRESHOLD-FORCING-001`).
For integer unimodular matrices, [unit counts at powers one and two](../03_FORMALIZATION/D0/Synthesis/LefschetzZoneExclusion.lean#L108-L123) force determinant $-1$ and trace $\pm1$ (`D0-GLOBAL-RETURN-STERILITY-GOLDEN-FORCING-001`). In $`\left(\begin{smallmatrix}0&1\\1&t\end{smallmatrix}\right)`$ both $t=1,3$ cycle the three nonzero binary vectors, yet their toral counts are $(1,1)$ and $(3,9)$ (`D0-TRANSITIVE-DEFECT-AND-COLLISION-UNIQUENESS-001`). Compare [Book 01 §01.22a](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0122a-two-channel-origin-of-the-scene-toral-return-groups-and-typed-preparation) on the choices of register (`D0-TWO-CHANNEL-SCENE-WELD-001`, `D0-STEP-TWO-AND-LINE-COUNT-NOGO-001`), representation and orbit (`D0-M1-REPRESENTATION-UNIQUENESS-001`, `D0-THREE-ZONES-SEED-ORBIT-IDENTIFICATION-001`).
## 02.35 Theorem-spine owners: Born 2.0, Torus-Core13, and Galois balance

Use the following declarations to check the applications in Books 01 and 04. The evolution, tiling hull, gap labels and proposed solenoid interpretation have [separate hypotheses](#0234-master-evolution-and-φ-quasicrystal-proof-spine).

- [Quadratic origin](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean#L35-L50) begins with quadratic coefficients. Quarter-turn invariance and unit calibration give $x^2+y^2$ within that class.
  For a finite detector the [recovery condition](../03_FORMALIZATION/D0/Core/BornFinite.lean#L104-L119) is $q_i\sum_j r_j=r_i$ with nonnegative responses and positive total.

- [Finite Born 2.0 uniqueness](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L17-L73) takes $r_i=\sum_s E_{is}d_s$ for a fixed nonnegative rational effect table and detector.
  Dividing by the total gives the unique probabilities.
  - `D0.finite_effect_born_readout_unique`
  - `D0.finite_effect_born_no_hidden_response`
  - [`D0.finite_tensor_born_readout_unique`](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L155-L171) takes the product response as input.
  - [`D0.finite_power_readout_no_alternative`](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L119-L149) uses the same recovery test. To fix a natural exponent at one the ratio test needs two unequal positive channels.

- [Torus-Core13 Geometry Origin](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L8-L30) takes $1,(a+1)/2,a$ with **rational** $a>1$. Substituting $\varphi^5=5\varphi+3$ exactly would require a scalar extension.
  The hopping–drift commutator has [entry](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L85-L99) $`(0,1)`$ equal to $`(a-1)/2`$. Its nonvanishing is the input to
  [GenerationSelectorOrigin](../03_FORMALIZATION/D0/Matter/GenerationSelectorOrigin.lean#L55-L71).
  - `torus_geometry_forces_generation_selector_noncommute`
  - [CKMNontrivialFlavourAlgebra](../03_FORMALIZATION/D0/Matter/CKMNontrivialFlavourAlgebra.lean#L9-L20) defines the torus source by this noncommutation. A [nonpermutation overlap](../03_FORMALIZATION/D0/Matter/CKMNontrivialFlavourAlgebra.lean#L45-L59) still needs proof for the actual matrix of [§04.10](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0410-ckm-basis-selection-and-mixing).
  - [MesonDefectTransferOrigin](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean#L106-L141) assumes $L\succeq0$ for the compressed sum with three Gram terms. For a generation-independent mask, diagonal channel separation requires a retained edge and two unequal diagonal entries of the generation term.
    See [§04.15](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0415-mesons-and-the-chiral-transfer) for the additional mass interpretation.

- [Toral automorphism and Galois balance](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L15-L40) uses $T$ from [§02.34](#0234-master-evolution-and-φ-quasicrystal-proof-spine).
  The trace, volume and cancellation statements concern different observables.
  - [`trace_evolution_unfolds_d0_geometry`](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L132-L136) gives the traces $3,-4,-11$ at powers $2,3,5$.
  - `toral_volume_conservation_square` gives $(\det T^n)^2=1$.
  - [`dark_sector_even_window_readout_zero`](../03_FORMALIZATION/D0/Dynamics/DarkSectorCoarseGrain.lean#L52-L54) sums the alternating signs on an even window.

## 02.36 Theorem spine for the matter, gauge, gravity and cosmology sectors

The [concrete selectors](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean#L14-L44) compare three candidates apiece. `chargedLeptonElectronTerminalClaim` assigns the electron score zero and its two rivals one.
[`electroweakDepth35Claim` and `protonReadout306Claim`](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean#L53-L115) put zero at the centre of $34,35,36$ and $305,306,307$.
[`neutronArchiveSiblingClaim` and `betaUnlockDepth19Claim`](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean#L125-L187) select the archive sibling and the middle depth of $18,19,20$.

A [`D0.Matter.StrictSelectorCertificate`](../03_FORMALIZATION/D0/Matter/FiniteSelector.lean#L57-L69) includes strict selection. [`D0.Matter.book04_selector_claim_no_free_alternative`](../03_FORMALIZATION/D0/Matter/Book04Selectors.lean#L37-L44) excludes another strict winner **at the same score**. A physical application must explain that score.

- [CKM finite basis origin](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean#L31-L65) takes strict selections for both sectors.
  A candidate must report the down-sector coordinates of each up-sector vector,
  $M_{ij}=\mathrm{coord}_{\rm down}(u_i)_j$.
  - [`ckm_origin_candidate_matrix_unique`](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean#L102-L124) fixes both selected labels, then all entries.
  - `ckm_no_free_matrix_at_fixed_basis_origin` excludes a different matrix at this origin.
  - [`ckm_no_free_matrix_at_fixed_bases`](../03_FORMALIZATION/D0/Matter/CKMBasisMismatch.lean#L70-L84) starts directly from the two bases.
    Their [type](../03_FORMALIZATION/D0/Matter/CKMBasisMismatch.lean#L11-L31) gives a list and a rational coordinate function. Unitarity and measured mixing angles require additional structure.
    The [worked finite choice](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean#L176-L231) pairs the canonical and cyclic orders.

- **02.36.3a Charged-lepton coefficients.** [Book04CoefficientOrigin](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L22-L48)
  assigns scores $0,1,2$ to the operator, depth-only and free-fit rows respectively. [`ChargedLeptonCoefficientOrigin`](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L90-L98)
  requires all coefficients, exponents and bridge factors to equal those of the selected row.
  - [`charged_lepton_coefficient_table_forced`](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L123-L133) substitutes the strict winner.
  - This excludes retuning. The [benchmark comparison](#0242-charged-lepton-generation-action) uses different bridge factors.

- <a name="02363b-book-04-operator-boundary"></a>**02.36.3b Book 04 operator-boundary closure.**
  [Book04OperatorBoundary](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L142-L155) collects three tests in
  `D0.Matter.book04_operator_boundaries_closed`.
  - [`nucleon_line_cannot_promote_full_baryon_multiplet`](../03_FORMALIZATION/D0/Matter/BaryonMultipletBoundary.lean#L24-L49) uses the absence of a decuplet carrier from the nucleon record.
  - [`lower_hodge_400_cannot_promote_meson_masses`](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L32-L59) tests the lift of $400 I_6$. Its equal generation diagonals fail the separation test even if a window is supplied.
  - [`missing_scalar_projector_cannot_promote_higgs_yukawa_core`](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L68-L105) excludes the zero projector. The stated linear test also requires a zero extra leg and a transfer convention.

- **02.36.6 SM-facing gauge decomposition.**
  [SMGaugeDecomposition](../03_FORMALIZATION/D0/Gauge/SMGaugeDecomposition.lean#L13-L64) fixes the three factors and a one-generation Weyl table.
  [AlbertSMProjection](../03_FORMALIZATION/D0/Gauge/AlbertSMProjection.lean#L48-L75) checks $8+3+1=12<52$, six matching hypercharges
  and four zero anomaly sums (`D0-ALBERT-SM-GAUGE-DIMENSION-ALIGNMENT-001`).
  An embedding at Lie-algebra level still needs an injective bracket-preserving map. A group claim also needs the global form.

- [Finite weak-field quotient](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L64-L102) takes a representative, its transverse predicate,
  reconstruction and the two stress-annihilation statements with their proofs as fields of `FiniteWeakFieldQuotient`.
  The following extract the supplied properties.
  - `finite_weak_field_quotient_yields_tt_representative`
  - `finite_conserved_stress_spin2_coupling_closed`
  - [FiniteSpin2WaveOperator](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L14-L27) separately fixes $\eta=\operatorname{diag}(1,-1,-1,-1)$, $k=(1,1,0,0)$ and $u=(1,0,0,0)$.
    Its [two polarizations](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L83-L98) live on the 2–3 block.
  - [`PiTT4_idempotent`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L159-L176) uses half the pairing against each polarization.
  - [`WTT4_preserves_tt`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L238-L246) holds for $W=\Pi L_{\rm sym}\Pi$ with **any** map `Lsym` on symmetric perturbations.
    Taking the zero map also passes. A projected output alone supplies no law of propagation.
  - [`D0.Geometry.finite_spin2_tt_carrier_closed`](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean#L43-L52) is the general statement for a supplied TT mode.

- **02.37 Cosmology reproducibility split.**
  [SurveyReproducibilitySplit](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean#L12-L53) keeps a fixed three-component shape distinct from the comparison.
  - `InternalArchiveCosmologyObject` holds the shape. Its evaluator ignores the empirical argument.
  - `SurveyLikelihoodPassport` requires a reported likelihood computed after redshift calibration and amplitude normalization on external data.
  - The [manifest predicate](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean#L55-L67) tests only a nonempty list. For [§08.48](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations), check the actual inputs, covariance and profiled scale separately.

- **02.38 Tick-gauge and Lorentz-compatible cone invariant.** See
  [InternalConeSpeed](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L43-L71) and [TickGaugeLorentz](../03_FORMALIZATION/D0/Bridge/TickGaugeLorentz.lean#L14-L52).
  - `finite_causal_tick_section_cone_speed_eq_one` uses a common positive section for length and time. The ratio is internal.
  - `finite_lorentz_tick_gauge_no_euclidean_export` excludes $(4,0)$ for the given role signature $(1,3)$.
  - `finite_lorentz_tick_rescaling_preserves_closure` rescales both ticks by one positive rational. See [§07.4](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#074-causal-section-and-metrological-separation) for metrology.

- **02.39 Book 04 full-support selectors.** [Book04FullSupportSelectors](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean#L10-L35)
  assigns zero exactly at the target and one elsewhere. The three domains are the integers $0$ through $70$, [through 612](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean#L62-L82) and [through 38](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean#L91-L111).
  Even on these enlarged domains the targets $35,306,19$ are inputs.

- [Higgs scalar projector](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean#L28-L78) uses rational $2\times2$ matrices. Commutation with $Z$ kills the off-diagonals and commutation with $X$ equates the diagonals.
  - `commutes_XZ_forces_scalar_matrix`
  - `nonzero_gauge_idempotent_eq_identity` uses $a^2=a$ and $a\ne0$.
  - [`rank1_scalar_projector_breaks_su2_gauge_compatibility`](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean#L80-L90) tests $\operatorname{diag}(1,0)$.
  - `rank2_scalar_projector_exists`
  - `minimal_positive_scalar_projector_rank_two`
  - `minimal_positive_scalar_projector_unique`
  - [`higgs_yukawa_core_promotion_valid`](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean#L119-L124) concludes $P=I$, $\operatorname{tr}P=2$ and $P^2=P$. A Yukawa value is outside that conclusion. See [§04.15.1](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04151-higgs-scalar-projector-closure).

- [Baryon symmetry](../03_FORMALIZATION/D0/Matter/PhasonStrainGenerations.lean#L44-L61) uses triples of three prescribed modes.
  There are $3^3=27$ ordered triples and $\binom53=10$ sorted representatives under $S_3$
  (`D0-QUASI-002A`). The [same theorem](../03_FORMALIZATION/D0/Matter/PhasonStrainGenerations.lean#L117-L128) retains the boundary on the nucleon line.
  - `phason_strain_generations_baryon_closure`

- The historical label `D0-QUASI-002` covers three separate model choices.
  The identities below test their consequences.
  - [`quasi_generation_inflation_orbit`](../03_FORMALIZATION/D0/Physics/QuasiGenerationsInflation.lean#L13-L30) uses $0\to1\to2\to2$ and one defect type. The [count and trace](../03_FORMALIZATION/D0/Physics/QuasiGenerationsInflation.lean#L57-L66) both equal three.
  - [`archive_phason_strain_em_dark_metric_visible`](../03_FORMALIZATION/D0/Physics/ArchivePhasonDarkMatter.lean#L10-L45) sets the electromagnetic coupling to zero and uses the assumed positive energy as the metric response.
  - [`fractional_charge_window_weights`](../03_FORMALIZATION/D0/Physics/WindowFractionalCharge.lean#L24-L70) divides the selected sector count by three. A sign is a separate input.

- **Gravity.** [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations) distinguishes the pressure
  model, spin-2 projector, curvature truncation,
  spectral-action coefficient and Einstein equation. Follow
  [the two exchanges](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале) on the same record into
  [the two signs and actual gain](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#полная-цена-и-оба-направления-вывода) before using the limits of
  [§7](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений). A different carrier requires an application of [§02.3](#023-proof-ownership-rule).


## 02.40 Master bootstrap and discrete volume derivative

On a finite space define volume at stage $N$ by the rank of the retained orthogonal projection,
```math
V_N := \operatorname{rank}(P_N)=\operatorname{Tr}(P_N).
```
For a specified extension with $V_{N+1}-V_N=1$, the change per unit rank is
```math
\partial_V A_N := A_{N+1}-A_N.
```
For a jump of $k>0$ ranks divide the change by $k$. If the rank is unchanged, the comparison has no such quotient. For operator-valued $A_N$ specify the common space and embeddings as well.

[Book 03 §03.25](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0325-cvft-master-bootstrap-action) proposes, for a smooth variation of fixed size with $\beta>0$, real $z$ fixed and the [positive determinant of §02.0](#finite-deformation-and-pressure),
```math
\delta\left[
\beta^{-1}\log\operatorname{Tr}(e^{-\beta\Delta_N(V)})
-
\log\det(I-zP_NU_N^\dagger Q_NU_NP_N)
\right]=0.
```
Here the determinant contributes $z\operatorname{Tr}(G_N\delta F_N)$ at fixed $\beta,z$. In $\beta^{-1}\log Z_N$ its contribution is divided by $\beta$. The two tests agree at $\beta=1$. At $\beta=2$ the [one-mode example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0862-logarithmic-derivative-of-a-loop) has opposite signs. The [rank example](../04_CERTIFICATES/vp_master_bootstrap_and_volume_derivative.py#L139-L207) also distinguishes a finite step from either endpoint response. Neither supplies the remaining work or the finite signed comparisons of a physical history.

## 02.41 Self-substrate trace identity and fractal tick

With the complementary pair of [§02.0](#020-active-mathematical-spine) and $\psi\in P_N\mathcal H_N$, unitarity gives

```math
\|\psi\|^2=\|P_NU_NP_N\psi\|^2+\|Q_NU_NP_N\psi\|^2.
```

Write $F_N$ for the extension by zero to the full space. Then

```math
F_N=(Q_NU_NP_N)^\dagger(Q_NU_NP_N),
\qquad
\langle\psi,F_N\psi\rangle=\|Q_NU_NP_N\psi\|^2.
```

### Fractal Tick Fixed Point

Set $p=\varphi^{-1}$. Suppose $\Pi_\tau\le P_N$ is an orthogonal clock projector with the prescribed compression $\Pi_\tau F_N\Pi_\tau=p^2\Pi_\tau$. Compress $F_N=P_N-U_{\rm eff}^\dagger U_{\rm eff}$ with $U_{\rm eff}=P_NU_NP_N$ to obtain the second,

$$
\Pi_\tau F_N\Pi_\tau=p^2\Pi_\tau,
\qquad
\Pi_\tau U_{\rm eff}^\dagger U_{\rm eff}\Pi_\tau=p\Pi_\tau.
$$

This uses $1-p^2=p$. [Book 03 §03.26](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0326-golden-tick-gate) realizes the first compression by a chosen splitter. Taking $U_N=I$ violates it on any nonzero clock subspace. Preservation of the [step sign](#seven-uses-of-a-sign) in `D0-Z2-SPINOR-COVER-001` does not select a splitter either.

### Continuum from Fractal Tick

For positive amplitude samples with $A_{n+1}=A_n/\varphi$, the log difference per sample is

$$
\Delta\log A=-\log\varphi
$$

Choosing exponential interpolation in the sample index $s$ and keeping $A+B$ constant gives

$$
\frac{dA}{ds}=-(\log\varphi)A,
\qquad
\frac{dB}{ds}=(\log\varphi)A.
$$

The samples alone leave the interpolation undetermined. For example $A_0\varphi^{-s}(1+\varepsilon\sin(2\pi s))$ has the same samples for $0<\varepsilon<1$ and a different derivative at zero.

**Uniqueness under a semigroup law.** Assume continuity on $s\ge0$, $A(0)=A_0>0$, $A(1)=A_0/\varphi$ and, for $s,t\ge0$,

$$
A(s+t) = \frac{A(s) A(t)}{A_0}.
$$

For fixed $s$ choose $n$ large enough that $A(s/n)>0$ by continuity at zero. Iteration gives $A(s)/A_0=(A(s/n)/A_0)^n>0$. Thus $\log(A(s)/A_0)$ is continuous and additive, equals $-s\log\varphi$ on nonnegative rationals and hence everywhere on the half-line. This determines the interpolation $A_0\varphi^{-s}$ under the additional law.

### Quadratic Peel Theorem

For a normalized retained input $\psi$, use the [quadratic weight of §02.3](#023-proof-ownership-rule). Under the unitary tick the leakage and retention effects add to $I_K$ on $K=P_N\mathcal H_N$,

```math
0\le F_N|_K\le I_K,\qquad (I_K-F_N|_K)=U_{\rm eff}^\dagger U_{\rm eff}|_K.
```
Using $W_N=\psi\psi^\dagger$ in [§02.22.1](#02221-theorem-finite-positive-frame-representation) gives probabilities $`\|Q_NU_N\psi\|^2`$ and $`\|P_NU_N\psi\|^2`$ for this two-outcome instrument. The first weight alone does not specify a subsequent physical return.

## 02.42 Which difference detects a missing mode?

The [one-constant estimate](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#what-survives-small-errors) controls the nonconstant part of $q=e^{-2\Sigma}\lambda$ through a derivative. On a periodic $n^4$ grid put $h=1/n$ and use the unitary Fourier transform. Define the auxiliary norm **on mean-zero data** (a seminorm on unrestricted data) by

```math
 \sigma(k)=4h^{-2}\sum_{\mu=0}^3\sin^2(\pi k_\mu/n),\qquad
 \|F\|_{-1,h}^2=\sum_{k\ne0}|\widehat F(k)|^2/\sigma(k).
```

For vector data sum the squared norms over components. The forward difference $D_\mu^+$ has symbol $(e^{2\pi i k_\mu/n}-1)/h$. The sum of squared moduli is exactly $\sigma(k)$, so Parseval gives

```math
 \|D^+q\|_{-1,h}=\|q-\bar q\|_2 .
```

For the centred difference the symbol is $i\sin(2\pi k_\mu/n)/h$. When $n$ is even, all choices with each component either $0$ or $n/2$ vanish. Removing the mean leaves [fifteen invisible modes](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#17-как-не-потерять-чередующуюся-ошибку). In particular $(-1)^{j_0+j_1+j_2+j_3}$ has zero mean and unit magnitude at every site. Run the [periodic check](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py#L373-L391) for this example at $n=4,8,16$ with `python3 -B -c "import runpy; runpy.run_path('90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py')['discrete_pressure']()"`.

An interior patch with a collar needs a boundary estimate or controlled smooth interpolants. To transfer the argument to actual records, compute the error in the discrete contracted Bianchi identity from the independent rows before using this norm. A geometrically small distance between records alone gives no bound on that error.

The [two-leg calculation](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) uses centred differences for a different purpose. It estimates derivatives of smooth interpolants with a controlled error. No inverse inequality over arbitrary grid data is used. In particular the pure second difference has symbol $-4\sin^2(\pi k_\mu/n)/h^2$. Squaring the centred first difference instead would lose the alternating mode even on a single axis.

The [calculation for one family](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#L3384-L3396) starts with the original signed comparisons. Its volume-weighted estimate contains $74 N_D h^4 O(\sqrt h)$, which vanishes for $N_D=O(h^{-4})$. The earlier contribution requires a separate bound. This argument on smooth probes does not invert the centred gradient.

## 02.43 A word refinement with a fixed graph fiber

A raw vertex walk and a word refinement count different objects. In
[§02.15.5](#02155-what-an-endpoint-forgets) allowing or forbidding immediate returns gives 15,708 or 14,990 walks of length two.
For the following test keep the 33 graph vertices as labels at every
level and choose four copies of the binary language with no adjacent
ones as a base. This choice of base and multiplicity is an input.
The [finite calculation](../04_CERTIFICATES/vp_track1_m1_base_fiber_refinement.py)
can be checked one step at a time.

* Let $W_n$ be the set of allowed words of length $n$. Splitting by the
  final bit gives $|W_n|=F_{n+2}$ for $F_0=0,F_1=1$. A vector space with
  basis $W_n^4\times V$ has dimension $33F_{n+2}^4$ when $|V|=33$.
  The ratio $F_{n+2}^4/\varphi^{4n}$ tends to $\varphi^8/25$ by the
  Fibonacci formula. The spectral counts for two periodic grids in the
  script are finite comparisons. Inferring a Weyl law would require a
  spectral limit and an error estimate.
* Give a nonempty word ending in 0 mass $\varphi^{-n}$ and a word ending
  in 1 mass $\varphi^{-(n+1)}$. At a 0 the two children split the mass
  in the ratio $\varphi^{-1}$ to $\varphi^{-2}$ by the
  [partition identity](../03_FORMALIZATION/D0/GRClosure/M1InvolutiveReturn.lean#L21-L29).
  At a 1 the only child ends in 0 and retains the mass. In lexicographic
  order the left endpoint of a cylinder therefore agrees with that of
  its 0-child. Track 1 checks levels 1 through 9 in the golden field.
* On the [weighted path](../04_CERTIFICATES/vp_track1_m1_base_fiber_refinement.py#L186-L213), bound the absolute value of each successive difference by the
  corresponding cylinder mass. Summing the bounds gives the distance
  between left endpoints, attained by the endpoint coordinate itself.
  This calculation uses the weighted difference operator. The diagonal
  operator of [§02.15.2](#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg) still commutes with its initial projection.
* A nearest-neighbor walk can move at most one edge per step. Track 1
  checks the [integer walk and a two-edge control](../04_CERTIFICATES/vp_track1_m1_base_fiber_refinement.py#L246-L277) through step 7 and step 1 respectively. In the draft Lean ratio
  [`m1_dynamical_light_cone_unity`](../03_FORMALIZATION/D0/GRClosure/M1InvolutiveReturn.lean#L31-L36) the same positive scale appears in
  numerator and denominator. Physical units of length and duration
  require an independent comparison.

## 02.44 What the five operator tests leave open

Use the [registered questions](../02_REGISTRY/frontier/root_operator_frontier.csv)
and [finite examples](../04_CERTIFICATES/vp_track4_root_frontier_q8_resolution.py)
together. Each row starts with the obstruction in `D0-ROOT-OPERATOR-COMPLETION-PROGRAM-001`.
The additional examples change the operators, data or normalizations. Their conclusions apply to the changed inputs.

| Question | Registered test and comparison | Remaining application |
|---|---|---|
| R1 · `D0-REPRESENTATION-RECONSTRUCTION-MAXIMALITY-NOGO-001` | [Three trivial copies](../03_FORMALIZATION/D0/Representation/FinitePathRepresentation.lean#L24-L57) leave a nine-dimensional matrix block. On these three coordinates the joint commutant of the chosen degree and adjacency matrices has dimension one. The equal-size control gives five. | Specify the representation and permitted tests on the full carrier. |
| R2 · `D0-ARCHIVE-CONTRACTION-NOGO-001` | The [archive Laplacian](../03_FORMALIZATION/D0/Cosmology/ArchiveContractionCriterion.lean#L20-L66) has radius 24. For the row-normalized adjacency the two nonconstant quotient eigenvalues lie in $(-4/5,0)$. | Derive the normalization, norm and controlled sector for the physical transfer. |
| R3 · `D0-SCENE-NATIVE-MULTISCALE-TOWER-NOGO-001` | On the full graph the constant vector gives the [Rayleigh quotient](../03_FORMALIZATION/D0/Spectral/SceneNativeMultiscaleTower.lean#L23-L52) $718/33>\varphi^3$. The [word refinement](#0243-a-word-refinement-with-a-fixed-graph-fiber) counts a different set of histories. | Identify the physically realized refinement and its spectral comparison. |
| R4 · `D0-LEPTON-BRANCH-SELECTOR-MAXIMALITY-NOGO-001` | On seven points [two labelled permutations](../04_CERTIFICATES/vp_root_r4_lepton_branch.py) have the same cycle type $(4,3)$. On three zone coordinates the score $\operatorname{Tr}(D^2PDP^{-1})$ with $D=\operatorname{diag}(24,22,20)$ distinguishes six permutation matrices $P$. | Justify the readout and relate the two sets of labels before assigning generations. |
| R5 · `D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001` | The [unit limit](../03_FORMALIZATION/D0/Spectral/AlphaLogCesaroMeasurability.lean#L19-L44) is $1/(3\log\varphi)<1<12288/5$. In the [draft multiplicity calculation](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L165-L200) the target gives $`c\,2^d=128/5`$. At $c=1/5$ the internal dimension is seven. Every $d\ge0$ admits a rational $c$. | Justify the weight independently of the target. The [stronger exclusion](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L60-L114) for nonzero rational weights assumes $\log\varphi\notin\mathbb Q(\varphi)$. |


**What the selector tests establish.** Freeze the input before running
the score. A score that already names the desired candidate can establish
uniqueness within that table. Its use as a physical selector requires a
derivation of the table. In [§02.36](#0236-theorem-spine-for-the-matter-gauge-gravity-and-cosmology-sectors) inspect the chosen
candidate, bases or coefficients first.

## Apparatus — sources & open obligations

Historical manuscript provenance has been moved to [02_REGISTRY/LEGACY_CROSSWALK.md](../02_REGISTRY/LEGACY_CROSSWALK.md). Use the hypotheses in the revised sections and the [current evidence register](../02_REGISTRY/claims.csv) when citing a result.

[^b02-9]: For `D0-Q8-DEDEKIND-MINIMALITY-001` compare the [argument at order at most eight](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0171a-the-quaternion-representation-of-the-signed-roles) and the [table calculations](../03_FORMALIZATION/D0/Claims/Q8DedekindMinimality.lean#L129-L211). The [earlier note](https://github.com/gvakhrushev/d0_15/blob/4f12d7d340234f388c719a9c7b42dd9ba3c51bdf/01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#L2707) attributes the historical result to Dedekind.
[^b02-12]: [`D0-DIM-LADDER-COMPACT-001`](../03_FORMALIZATION/D0/Claims/DimLadderCompact.lean#L46-L80) uses a prescribed step ratio. The value at `D=4` is a normalization test.
[^b02-18]: The finite order witness is explicit. The physical capacity map remains open.
[^b02-38]: [§02.13.7](#02137-laboratory-isolation-operator-lemma) proves the projection inequality directly. The numerical lower bound requires the additional clock-sector hypothesis or its restriction to the laboratory.
[^b02-42]: The three physical identifications require separate maps from the cochain spaces.

## 02.V16-CHANNEL-BALANCE — fixed-tick finite budget

For a fixed finite orthogonal split $\operatorname{im}P\oplus\operatorname{im}Q$ write a unitary tick in blocks, so $C$ maps retained inputs into the archive and $B$ maps archive inputs back,

```math
U=\begin{pmatrix}A&B\\C&D\end{pmatrix},\qquad
F_N=C^\dagger C,\qquad F_Q^{\rm emit}=B^\dagger B.
```

In the retained block, $U^\dagger U=I$ gives $A^\dagger A+C^\dagger C=I_P$ and $UU^\dagger=I$ gives $AA^\dagger+BB^\dagger=I_P$. Taking traces and using $\operatorname{Tr}_P(BB^\dagger)=\operatorname{Tr}_Q(B^\dagger B)$ even for unequal ranks yields

```math
\operatorname{Tr}F_N=\operatorname{Tr}F_Q^{\rm emit}
=\operatorname{rank}P-\|A\|_{HS}^2.
```

The difference divided by the sum is zero for a positive sum. At $B=C=0$ the quotient is undefined and the [two-split calculation](../02_REGISTRY/research/D0_V16_ONE_TICK_BALANCE_TWO_SPLIT_OWNER.md#1-theorem) assigns zero by convention (`WRK-D0-V16-ONE-TICK-BALANCE-TWO-SPLIT-OWNER`). The [exact check](../02_REGISTRY/research/certificates/d0_v16_one_tick_balance_two_split_check.py) gives $6304/4225$ on both sides at ranks 2 and 3. A [selected history](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0744-from-a-fixed-split-to-a-history) compares different inputs.
