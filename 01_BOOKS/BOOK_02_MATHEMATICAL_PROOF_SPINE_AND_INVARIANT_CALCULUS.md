# BOOK 02 — Mathematical Proof Spine and Invariant Calculus

**What can one infer from a finite cut?** Specify two orthogonal
complementary projections `P, Q` and a tick `U`. The map `QUP` sends a
retained input into the complementary subspace. Its squared norm defines
a positive operator. A spectral bound controls a loop expansion. In the gravity problem, [the difference operator matters](#0242-which-difference-detects-a-missing-mode) for detecting a residual.

**Standard-language guide.** The archive here is the range of `Q`. Tracing
out an environment, projecting a state and forgetting part of a record
are different operations. A physical comparison must specify which operation
implements the cut. See [the vocabulary](../02_REGISTRY/VOCABULARY.md).

**Reading path**

- For the finite calculation start at §02.0 and use §02.CVFT.v5 for errors.
- For the graph spectrum start at §02.18.4. Check the normalization before transferring a mode.
- For action and gravity carry the measured operation into [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md). The missing physical
  identification is specified in [§7 of the GR contract](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений).


## 02.0 Active mathematical spine

Use the finite support of [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md). In this calculation `U_N` is unitary, `P_N` is an orthogonal projector and `Q_N = I − P_N`. The readout `D_N` can be a different map.

### Feedback construction

```text
F_N = (Q_N U_N P_N)^dagger (Q_N U_N P_N)
F_N = P_N U_N^dagger Q_N U_N P_N
F_N = P_N - (P_N U_N P_N)^dagger(P_N U_N P_N)
F_N >= 0
0 <= F_N <= P_N
R_N = D_N^dagger D_N
```

For any $T$ subtract $P_N(I-T^\dagger T)P_N$ from the right-hand side of the third identity after replacing $U_N$ by $T$. A contraction can lose norm without sending that loss to the archive. The two products $L^\dagger L$ and $LL^\dagger$ for $L=Q_NTP_N$ have the same nonzero spectrum. The [price estimate](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с3-что-достаточно-сохранить-на-активных-входах) uses the latter on the output space. Two results for finite effects with positive total response are

```text
D0.finite_effect_born_readout_unique
D0.finite_effect_born_no_hidden_response
```

### Resolvent

```text
G_N(z) = (I - z F_N)^(-1)
det(I - z F_N) != 0
```

The expansion

```text
(I - z F_N)^(-1) = sum_{m>=0} z^m F_N^m
```

converges in operator norm exactly when

```text
|z| rho(F_N) < 1
```

### Log-det and refined bounds

```text
-log det(I - z F_N)
= sum_{m>=1} z^m/m Tr(F_N^m)
```

Choose the logarithm continued from zero. With `a = |z| rho(F_N) < 1` and `T_M` the tail after order `M`,

```text
|-log det(I - z F_N)| <= rank(F_N)[-log(1-a)]
|T_M(z,F_N)| <= rank(F_N)/(M+1) * a^(M+1)/(1-a)
```

### Finite deformation and pressure

Fix `β > 0`. Use a derivative along a specified smooth finite matrix family, or label a finite difference explicitly. For a positive real partition function set

```text
Z_N = Tr exp(-beta Delta_N(V)) det(I - z F_N(V))^(-1)
mathsf P_fb = beta^(-1) partial_V log Z_N
```

For the Entropic archive gravity interface, Finite spin-2 wave operator, Higher-curvature finite cut, Spectral A2 / EH bridge and Macro Einstein interface see [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md). Each requires a physical identification.

Book 04 uses §02.36.3b and `D0.Matter.book04_operator_boundaries_closed`. Its checks are `nucleon_line_cannot_promote_full_baryon_multiplet`, `lower_hodge_400_cannot_promote_meson_masses` and `missing_scalar_projector_cannot_promote_higgs_yukawa_core`.

**Residue boundary.** Since $\varphi>3/2$, $\log\varphi\ge1-1/\varphi>1/3$. Thus $1/(3\log\varphi)<1<12288/5$ [for the unit coefficient](../03_FORMALIZATION/D0/Spectral/AlphaLogCesaroMeasurability.lean) (`D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001`).
Excluding $1/\log\varphi$ from the whole field $\mathbb Q(\varphi)$ uses `ASSUMP-LINDEMANN-LNPHI` (`D0-CVFT-F1`). A physical trace still needs a realization
(`D0-EXTERNAL-DIXMIER-WODZICKI-PASSPORT-001`, `D0-POSTCORE-DIXMIER-WODZICKI-PASSPORT-001`). See `D0-RAW-ALPHA-ANALYTIC-RESIDUE-BOUNDARY-001` and
`D0-X5-ALPHA-BOUNDARY-001` for the limits of `D0-X5`. Keep `L_archive`, `QUQ`, the Feshbach map and `S_DE` distinct until an intertwiner has been proved.
## 02.1 Standard proof-language convention

We record the inputs that another reader would need to reproduce an operator calculation.

```text
support -> operator or instrument -> response -> quotient or coupling -> invariant -> check
```

**Description length [^b02-1].** Fix a coding language, data and prediction
task. A shorter joint code may favour one model. A list of constants may
itself be compressible, and a short model may fit the data poorly. No
comparison of code lengths here establishes M1 or selects a physical theory.

**Verification (20.1.1) [^b02-2].** A reader must distinguish hypotheses, rules and conclusions. A theorem with a supplied
parameter is checkable when its dependence is stated. For instance, `F ≥ 0` below holds for any linear `U`. Its upper bound
needs control of `U`. The [verification contract](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean) asks
whether a verdict survives changes of an irrelevant catalogue.
Parameters defining the task must be kept fixed in that test.

**Refinement (20.1.2) [^b02-3].** Compute each response at a finite stage. A family
of compatible stages can be studied by its inverse limit (§01.4). Convergence
of a response and interchange of a limit with a variation require separate estimates.
This operational convention leaves foundational questions about infinity open.
## 02.2 Role of this book

This book collects finite identities used by the sector books. Each application supplies its own choice of operator, measurement and physical interpretation.

## 02.3 Proof ownership rule

For each application identify the finite support, the permitted probe and the operator it implements.

State how the quadratic response is measured. If the result is defined on a quotient, show that changing representatives preserves it.

Finally give the map to the observable and a test that can distinguish the proposal from a specified alternative.

For a uniqueness claim also give the comparison class, its equivalences and the argument excluding alternatives. A numerical test can disprove a prediction within its declared precision.

**Example.** To turn a trace into a normalized readout, check each input in order.

| Input | Required check |
|---|---|
| Finite support and projector | Specify what the instrument can prepare and retain. |
| $S_{\rm gate}$ or $J_{\rm scene}$ | Exhibit the operation on that support. |
| $\mathcal G_{\rm spec}$ | Identify the spectral space and multiplicities used by the operation. |
| $W_A$ | Derive the weight or declare it as a model choice. |
| $\operatorname{Tr}_K$ | State the traced space and show that the normalization is finite and nonzero. |

A normalized reading can conceal a common scale. Keep the original total if it enters the comparison.

In the feedback calculation, specifying the split and tick fixes the Gram operator. Selecting a response law is a different question. `BornAreaPreservationNoGo` excludes an argument based on symplectic area alone. In the stated class of phase quadratics the relevant symmetry is invariance under a quarter turn.

**Definition.** Let `P_N` and `Q_N` be the complementary orthogonal projections of §02.0. Define the feedback operator by

```math
F_N = (Q_N U_N P_N)^\dagger (Q_N U_N P_N) \in B(P_N\mathcal H).
```

For a retained unit vector `x`, its expectation is `‖Q_N U_N x‖²`, the weight entering the complement in one tick. A physical return on a later tick would need an evolution from that subspace [^b02-4].

**Proof.** Write `P, Q, U` for the three maps. For every `x`,

- `⟨x,Fx⟩ = ‖QUPx‖² ≥ 0` and `PFP = F`.
- A contraction `U` gives `‖QUPx‖ ≤ ‖Px‖`, hence `F ≤ P`.
- For an isometry on `im P`, Pythagoras gives `‖QUPx‖² + ‖PUPx‖² = ‖Px‖²`.

The last identity yields the difference formula below. The log determinant is a choice of generating function for its spectral moments [^b02-5].
## 02.3a Active v15 proof spine

For a gap-label application one needs these additional constructions.

```text
finite detector support
-> φ-rigid phase return
-> condensed tiling hull
-> frozen finite operator
-> positive quadratic response or heat trace
-> quotient/window
-> K-theory / K0 Gap Label or finite spectrum certificate
-> typed observable-transfer bridge
-> falsification hook
```

## Finite cochain complex and Hodge Laplacian

On a finite cochain complex use the chosen inner products to define the adjoints. The Hodge Laplacian
`Δ_k = d_k* d_k + d_{k−1} d_{k−1}*` is positive by the same norm argument. The paired model uses `Δ_N` in the heat trace and `F_N` in the determinant.

[FeedbackPartitionFunction](../03_FORMALIZATION/D0/Cosmology/FeedbackPartitionFunction.lean) records checks on supplied Boolean premises in
`feedback_determinant_return_cycles` and `feedback_variation_universal_source`. For the matrix
arguments use this section and §02.CVFT.v5. Keep the readout `R_N=D_N^dagger D_N` separate.

Under the isometry hypothesis,

```math
\begin{aligned}
F_N&=(Q_NU_NP_N)^\dagger(Q_NU_NP_N)\\
&=P_N-(P_NU_NP_N)^\dagger(P_NU_NP_N)\ge0,\\
F_N&=0\Longleftrightarrow Q_NU_NP_N=0.\end{aligned}
```

For example, `U=I` gives zero feedback even with a nonzero complement.

At `z=0` the resolvent is the identity. Elsewhere it exists exactly when `1/z` is outside the spectrum. For `|z|ρ(F_N)<1` expand `−log(1−zλ)` for each eigenvalue and sum.

```math
-\log\det(I-zF_N)=\sum_{m\ge1}{z^m\over m}\operatorname{Tr}(F_N^m).
```

For a smooth family, fixed `z` and invertible `I−zF`, Jacobi's formula gives `∂_V[−log det(I−zF)] = z Tr((I−zF)⁻¹ ∂_V F)` locally. For a finite step use the actual difference of logarithms.

## 02.CVFT.v5 Refined feedback bounds and compressed pole discipline

Write `B=QUP`. Since `ker(B*B)=ker B`, `rank(F)=rank(B)`. If `im B` lies in a boundary space, its dimension bounds the rank. An edge count works only with a proved channel bound.

Let `a=|z|rho(F)<1`. With the analytic logarithm branch connected to `z=0`,

```math
\left|-\log\det(I-zF)\right|\le \operatorname{rank}(F)[-\log(1-a)]\le \operatorname{rank}(F){a\over 1-a}.
```

The first bound follows from `|Tr F^m| ≤ rank(F) ρ(F)^m`. The second replaces `1/m` by one. For the tail

```math
T_M(z,F)=\sum_{m>M}{z^m\over m}\operatorname{Tr}(F^m),
```

use `1/m ≤ 1/(M+1)` and sum the geometric series to get

```math
|T_M(z,F)|\le {\operatorname{rank}(F)\over M+1}{a^{M+1}\over 1-a},
```

The weaker `rank(P)` suffices in either bound. The poles of the positive Gram resolvent are positive real reciprocals. Complex poles require another operator, for instance the possibly nonnormal compression `PUP`.

A spectral pole acquires physical meaning only after specifying a probe and its coupling to the corresponding eigenspace.

## 02.K K-theory / Gap Labeling proof spine

A gap label refers to an operator on a hull with a chosen trace. `ASSUMP-BELLISSARD-GAP-LABEL` concerns the allowed values. For the specific [Fibonacci Hamiltonian, Theorem 1.3](https://arxiv.org/pdf/1403.7823#page=7), every allowed gap opens for every positive coupling. To transfer that stronger statement one must identify the operator.

The [25 recorded levels](../02_REGISTRY/gap_labels.json) each admit the listed $n+m/\varphi$ within $2\cdot10^{-5}$. The [bounded check](../04_CERTIFICATES/vp_gap_label_genericity_nogo.py) finds one such pair per level for $|m|\le60$. Yet $8/\varphi-4$ is another allowed value outside all 25 intervals. Agreement with the module alone cannot identify the operator (`D0-GAP-LABEL-GENERICITY-NOGO-001`). The proposed transfer has the following steps.

```text
tiling hull
-> frozen finite approximants
-> spectral gap of the frozen operator
-> K0 gap label
-> readout sector index
-> optional external passport
```

Check each input independently.

| cell | obligation |
|---|---|
| hull owner | the support is the φ-quasicrystalline tiling hull or a declared finite approximant |
| frozen operator | the operator is fixed before comparison |
| gap label | the label records a spectral gap of that operator |
| negative control | retuning the operator after comparison is forbidden |
| bridge boundary | external masses, CKM entries or survey values require a separate passport |

## 02.4 Uniqueness obligations for high-sensitivity formulas

The following candidate formulas need selection arguments before any comparison with data.

### 02.4.1 Electroweak radial depth

```math
A_{depth}^{EW}=\varphi^{35}\left(1+{\delta_0\over\varphi}-\varphi^2\delta_0^3\right).
```

Derive both the exponent and the corrections from one finite variational functional. Test alternatives under the same constraints.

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

A derivation must select these powers and boundary factors independently of the lepton data.

### 02.4.3 Survey scalar amplitude

```math
A_s^{D0}={(1+\delta_0/4)I_B\over2|V||V_{13}|}.
```

The proposed denominator counts terminal readouts in a full cycle. Dropping it changes the scale by `2|V||V₁₃|`. Derive the count and its relation to the survey observable separately.

### 02.4.4 Stiffness uniqueness protocol

> **[UNPROVED ANSATZ / WORKING HYPOTHESIS]:** The exponent table below records candidate combinatorial counts (`STIFFNESS-PROOF-CELL-MISSING`) whose operator derivations remain open; see the unified ledger in [Book 05 §05.32](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0532-unified-stiffness-and-selector-open-problems-ledger).

For sensitive powers of `φ` and `δ₀`, derive the exponent from the operator. One possible decomposition is

```math
N=N_{support}+N_{orientation}+N_{return}-N_{quotient},
```

Other possible sources include a trace, rank or cycle length. Explain why the operator counts ordered endpoint pairs or a local dimension, and why it adds or multiplies the counts.

These are the proposed counts to check against the relevant operator.

| quantity | active exponent/source |
|---|---:|
| gravity length-depth | `99=\|V_9\|\|V_{11}\|` |
| weak-unlock depth | `19=2γ-1`, `γ=(\|V\|-Rank)/Rank=10` |
| action section | `38=2(2γ-1)` |
| electroweak radial depth | `35=\|V\|+Rank-1=33+3-1` |
| EM residual exponent | `5/8+δ_0/384`; `5/8=(ABCD+1)/Ω_8`; `384=Ω_8·ABCD·dim(g_light)` |

A missing derivation leaves an open selection problem (`STIFFNESS-PROOF-CELL-MISSING`; tracked in [Book 05 §05.32](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0532-unified-stiffness-and-selector-open-problems-ledger)).
<a name="025-the-theorem-chain-inherited-from-book-01"></a>
## 02.5 The theorem chain inherited from BOOK_01

The binary construction in §01.6 uses `𝔮=1` and the positive root. Then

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

**Normalized return.** If a one-step weight `p` and a two-step weight `p²` exhaust the alternatives, `p+p²=1` gives `p=φ⁻¹`.

**Exact self-similarity.** Assume a positive additive size and require the ratio of successive sizes to remain constant.

**Lemma 2.5.0.S1 [^b02-6].** Form `P=S⊕T`, then `Q=T⊕P`. Set

```math
r:=\frac{F(T)}{F(S)},
\qquad
\Phi(r):=1+\frac1r .
```

The next ratio is `F(P)/F(T)=Φ(r)`. A fixed update rule can change a ratio without consulting a catalogue. For example, equal initial sizes give successive ratios `1, 2, 3/2`. Exact self-similarity adds the requirement

```math
r=\Phi(r).
```

This is a restriction on the chosen solution, stronger than using the same recurrence at every stage.

**Calculation [^b02-7].** For additive `F`,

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

Substituting `p=1/r` gives the normalized-return equation. Agreement of the roots is an algebraic consistency check.

**Conclusion 2.5.0.3 [^b02-8].** The positive stationary ratio of the additive recurrence is `φ`. To apply this to a detector, identify its sizes and show that its operation realizes this recurrence and the stationary ratio.

### 02.5.1 The `φ`-ABCD operator-cycle theorem

Let `T_φ,T_ψ` be two endomorphisms on the same finite comparison space. Define

```math
A_\Sigma(T)=T_\varphi+T_\psi,
\qquad
B_N(T)=T_\varphi T_\psi,
\qquad
C_+(T)=T_φ^2-T_φ,
\qquad
D_-(T)=T_ψ^2-T_ψ.
```

Suppose the branch maps have sum `I` and product `−I`. Substitution of `T_ψ=I−T_φ` also yields both recurrences, so

```math
A_Σ=I,
\qquad
B_N=-I,
\qquad
C_+=I,
\qquad
D_-=I.
```

On scalar representatives,
$$
\varphi+\psi=1,\qquad\varphi\psi=-1,\qquad
\varphi^2=\varphi+1,\qquad\psi^2=\psi+1.
$$

The map $x\mapsto1-x$ exchanges the roots and
sends $1$ to $0$. Field conjugation fixes $1$.
[Lean](../03_FORMALIZATION/D0/Algebra/GaloisPhiNontrivial.lean) proves that $\mathbb Q(\varphi)$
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

Over `ℚ(√5)` the conjugation exchanging `φ` and `ψ` fixes their sum and product and exchanges the two recurrences (`D0-VIETA-GALOIS-ABCD-001`).

One two-port encoding assigns the four roles to ordered pairs

```math
(A,B,C,D)=((3,3),(4,4),(3,4),(4,3)),
```

followed by the sign/phase extension

```math
ABCD\times\{+,-\}=\Omega_8.
```

The four pairs give eight signed labels. Cardinality alone leaves the multiplication law open.

**Group choice 2.5.1.Q8 [^b02-9].** If the labels must form a nonabelian group of order eight with every subgroup normal, the quaternion group `Q₈` is the only choice. The other nonabelian group of this order has a nonnormal reflection subgroup. In `Q₈` the commutator subgroup, centre and Frattini subgroup all equal `{±1}`. The normality and noncommutativity requirements need a physical justification.

#### 02.5.1.1 Condensed descent form of the ABCD cycle

At each finite quotient `S_N` take the branch maps on `ℋ_N`. For descent require the following squares to commute.

$$
\begin{array}{ccc}
\mathcal H_{N+1} & \xrightarrow{T_{\bullet,N+1}} & \mathcal H_{N+1} \\
\downarrow P_{N+1,N} && \downarrow P_{N+1,N} \\
\mathcal H_N & \xrightarrow{T_{\bullet,N}} & \mathcal H_N
\end{array}
$$

Here `•` denotes either branch. Polynomials in these compatible maps commute with the projections as well. Thus the following identities, when valid at each stage, descend to the limit.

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

For example, apply `P_{N+1,N} T_{φ,N+1} = T_{φ,N} P_{N+1,N}` twice to handle `T_φ²`. This proof of compatibility works for many recurrences. It does not impose the constant ratio of §02.5.0.

Denote the labelling of roles by

$$
\rho_{2}:\mathsf C_{\varphi}^{D0}\longrightarrow\mathsf R_2,
$$

where the four input roles map bijectively onto

$$
\operatorname{Ob}(\mathsf R_2)=\{(3,3),(4,4),(3,4),(4,3)\}.
$$

Extending labels by a sign gives

$$
\operatorname{Ob}(\mathsf R_2)\times\{+,-\}=\Omega_8.
$$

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

**Normalized branches [^b02-10].** Given `x+y=1` and `x/y=φ`, division by `1+φ=φ²` gives a unique pair. The ratio comes from §02.5.0 under its stated assumptions. Other ratios such as `φ²` can also be written without a new constant.

From the normalized branches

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

The factor of two [^b02-11] follows by subtraction. It depends on the definition of `δ₀` as half the difference.

If each increase of dimension multiplies the gap by `φ`, iteration gives

```math
Q(D)=2\delta_0\varphi^{D-1}=\varphi^{D-4}.
```

Since `φ>1`, this expression equals one exactly at `D=4`. This locates a normalization point on the assumed ladder. The separate recurrence `δ_{−(n+1)}=δ₀δ_{−n}` gives `δ_{−n}=δ₀^{n+1}` for `n≥0` [^b02-12].

See §§02.13 and 02.18 for the seam correction and the scene spectrum. Their physical interpretations require further choices.
## 02.6 Condensed admissibility and finite response

Restrict the ambient mapping space to maps that implement an admissible measurement,

```math
\mathcal M^{D0}(S_{D0}^{\varphi})\subset \mathcal M(S_{D0}^{\varphi}).
```

Require finite-stage factorization, a detector channel, positive response, a stopping quotient and stability of the required record under a second measurement.

At a finite stage take

```math
\mathcal H_N=\mathbb C^{S_N},
\qquad
\mathcal D_N:\mathcal H_N\to\mathcal K_N,
\qquad
R_N=\mathcal D_N^\dagger\mathcal D_N\ge0.
```

For positive effects `Π_a` with sum `I` and `Tr R_N>0` define the probability

```math
P_N(a)={\operatorname{Tr}(\Pi_a R_N)\over\operatorname{Tr}(R_N)}.
```

Each numerator is nonnegative by cyclicity and positivity of `R_N^{1/2}Π_a R_N^{1/2}`. Summing gives one. Here `P_N(a)` denotes a probability. Elsewhere `P_N` denotes a projection.

## 02.7 Action, gate and scene calculus

For a finite action family distinguish the gate, scene constraint, spectral operator and weight

```math
S_{gate},\qquad J_{scene},\qquad \mathcal G_{spec},\qquad W_A.
```

Book 01 specifies the assumptions selecting `K(9,11,13)`. The eight signed labels alone fix neither the three zone sizes nor their adjacency.

[Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) gives the operator action $S_{\rm fb}$ and its variation. (The former sum-of-squares consistency polynomial `J_scene` / `D0-SCENE-002` is `DEPRECATED` in Book 01 §01.8 and excluded from active derivation.)

### 02.7A The Holographic Self-Reading Principle as single root

The proposed common interpretation [^b02-13] is that a system generates its dynamics from its boundary record. To test it, distinguish what each calculation actually takes as input.

**02.7A.1 Quadratic response.** Within real phase quadratics, `QuarterTurnInvariant` forces equal diagonal coefficients and a zero mixed term. An area-preserving shear changes `x²+y²` from 2 to 5 at `(1,1)` (`BornAreaPreservationNoGo`, `D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001`). The argument presupposes a quadratic class and a specific symmetry [^b02-14].

**02.7A.2 Fibonacci fusion.** The rule `τ⊗τ = 𝟙 ⊕ τ` yields `d_τ²=1+d_τ` for positive dimension. The normalized weights of §02.5 give the same number by inversion,

```math
\varphi=\frac{1+\sqrt5}{2},\qquad p+p^{2}=1\ \Rightarrow\ p=\varphi^{-1}.
```

The `n=5` Jones index equals `φ²` (Book 01 §01.21.3). The coincidence requires a chosen fusion rule or index slot. Realizing the detector as that system is a separate question [^b02-15].

**02.7A.3 Loop weights.** Choosing `Tr(F_N^m)/m` for loops of length `m` gives `−log det(I−zF_N)` by the expansion above [^b02-16]. Additivity on direct sums also holds for `Tr(F_N²)`, so additivity alone leaves the loop weights undetermined.

**02.7A.4 Action count.** The adjacency matrix of `K(9,11,13)` has rank three and nullity thirty. Under the unlocking and doubling conventions of §02.19.2, the action count is

```math
N_{act}=2\,N_{unlock}=2(2\gamma-1)=38,\qquad \gamma=\frac{|V|-\operatorname{Rank}}{\operatorname{Rank}}=10.
```

The ratio `γ` is a rank calculation. The rule `N_unlock=2γ−1` and the count of two passes are additional steps. Book 03 uses the resulting `Λ_act=38` [^b02-17].

To derive all four conclusions from a single operation, one would need to recover each of these inputs from that operation.

## 02.8 Universal quadratic readout

The readout class used here starts with

```math
R=\mathcal D^\dagger\mathcal D.
```

A normalized trace, determinant and Schur complement answer different questions. Specify the probe, quotient and response functional before comparing any output.

For positive outcomes use the following sequence.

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

is strictly increasing on `(0,1)`, with `f(0)=-1` and `f(1)=1`. Hence the admissible branch weight is unique:

```math
p=\frac{\sqrt5-1}{2}=\varphi^{-1}.
```

**What changes under another rule?**

- `p+p=1` gives two one-step branches.
- `p+p^k=1` with integer `k>2` delays the stop.
- Nonintegral powers need a construction other than a fixed number of identical multiplications.
- Free weights `p+q=1` determine a family of solutions.

Positivity alone permits all these normalized pairs. The uniqueness statement concerns the specified two-use return. See Book 01 §01.6 for the construction and `δ₀=(√5−2)/2=1/(2φ³)`.

## 02.9A The holographic commutator [J,Y] and the symplectic origin of ħ

The following finite example isolates a question needed for dynamics. Can the same preparation distinguish two orders of operations?

**Operators.** On four basis vectors let `J` send `e₀↦e₁↦e₂↦0` and `e₃↦0`. Let `Y` kill `e₀,e₁` and send both `e₂,e₃` to `e₃`. Thus `J³=0` and `Y²=Y`. This is an oblique projection.

**Theorem 2.9A [^b02-19] [^b02-18].** For this pair,

```math
(JY-YJ)e_1=-e_3,\qquad [J,Y]\neq 0,
```

since `YJe₁=e₃` and `JYe₁=0`. See [the exact matrices and proof](../03_FORMALIZATION/D0/Evolution/JYNoncommutativeOrderObstruction.lean). Replacing `Y` by the projection onto `e₃` that kills all three other coordinates makes both products zero. Block dimensions alone cannot decide the question.

**Physical proposal.** The proposed identification with a symplectic capacity is

```math
\hbar \stackrel{?}{=} c_{\mathrm{symp}}\big([J,Y]\big).
```

One would need to construct a symplectic domain, relate it to these operators and set the scale in units of action. The physical uncertainty inequality

```math
\Delta x\,\Delta p \ge \frac{\hbar}{2}
```

involves position and momentum observables with their own hypotheses. Neither operator above is supplied as such an observable.

**MECH-LIMIT.** `D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001` remains open. `vp_hbar_symplectic_capacity_status.py` checks the reporting boundary. When converting `G` using `ℓ_P²c³/ħ`, the dimensionful `ħ` is external.

Book 06 uses the order witness with a specified policy cost. For Book 03, show that an allowed preparation and retained test detect the order and that the full physical variation responds to it.
## 02.10 Runtime, entropy and finite S-matrix

For evolution and scattering, BOOK_02 fixes the algebraic forms; Books 06--08 own the sector interpretations.

For example, compare a density operator before and after a specified dephasing channel using its von Neumann entropy, with `0 log 0 = 0`,

```math
\rho_N\longmapsto\Delta(\rho_N),
\qquad
S_N=-\operatorname{Tr}(\rho_N\log\rho_N).
```

For a nonzero column of transition amplitudes set

```math
P_{i\to f}={|S_{fi}|^2\over\sum_j |S_{ji}|^2}.
```

A scattering formula is admissible only when it names its finite support, vertex class, response and bridge to an external cross-section or detector record.

### 02.10.0 Test-extensionality: identity is what the checking procedure cannot tell apart

Fix the available tests. Operational equivalence means agreement on all of them.

**Extensionality by test.** For ordinary sets, equality of the membership functions on a common domain implies equality of sets.

Restricted tests may identify distinct underlying states [^b02-20]. A readout descends to this quotient precisely when it is constant on each equivalence class. For a dynamical replacement, check the required future tests too. Agreement on the present outcome alone may be insufficient.

### 02.10.1 Proof cell: finite φ-runtime and terminal quotient ideal

**Scope.** This readout uses a finite observation window.

**Support.**  The support is the finite admissible detector ladder after the φ halt quotient.

**Runtime/window.**  A finite runtime readout is read over the four-step active window

```math
u_{k+1}=\delta_0u_k,\qquad k=0,1,2,3,
```

with response functional

```math
\mathcal R(P,u_0)=
\sum_{k=0}^{3}(1-\delta_0)\delta_0^k
\operatorname{Tr}(PG^+H_k).
```

**Stop ideal.** The chosen `I_12` threshold declares smaller terms unresolved. A bound on their accumulated contribution is needed if the tail is omitted from an approximation.

**Positivity.** The scalar weights are positive. Check separately that `Tr(PG⁺H_k)` is real and nonnegative for the chosen matrices. Positivity of three individual factors alone does not guarantee this.

**Test.** A claimed measurement must be distinguishable at the declared resolution and reproducible in this window.
<a name="02102-the-continuum-as-a-forced-inverse-limit-φ-ultrametric-uniqueness"></a>
### 02.10.2 What the inverse limit of the archive represents

At level $n$ use $M_n=(n+2)^4$ labels. Project one step by reducing modulo $M_n$. A complete record is a sequence $x_n$ with $0\le x_n<M_n$ and $x_{n+1}\bmod M_n=x_n$. To forget several steps apply **each** reduction in order. For example $81\bmod81\bmod16=0$ while $81\bmod16=1$.

**First difference.** Give two distinct sequences distance $\varphi^{-k}$ at their first disagreement $k$, and identical sequences distance zero. Common prefixes give the strong triangle inequality. A Cauchy sequence stabilizes at every level, so the stabilized entries give its unique limit [^b02-21]. Any base greater than one gives the same topology.

**Two descriptions.** [The archive homeomorphism](../03_FORMALIZATION/D0/Foundation/ContinuumAsInverseLimit.lean) identifies these threads with the categorical limit `archiveLightProfinite`. The map uses the actual projections. Adjacent compatibility implies compatibility for every composite. The continuous bijection has compact domain and Hausdorff target. Every finite label occurs in a complete thread (`D0-CONTINUUM-INVLIM-001`).

**Operational meaning.** A measurement still needs a test and an error bound [^b02-22]. The [four-coordinate address limit](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0634-refinement-seam-as-archive-forgetting-boundary) has the same level sizes and different histories. See [§07.29](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0729-the-seam-in-one-and-four-dimensions) for the condition on responses when a record loses information.

### 02.10.3 Runtime as navigation, not search: the global potential complexity cell

A finite predicate permits checking an answer. Additional information is needed to find one efficiently.

**What is proved.** In [HeatTraceLyapunov](../03_FORMALIZATION/D0/Complexity/HeatTraceLyapunov.lean), `LyapunovNavigable` supplies a finite score, a solution and strict selection of that solution (`D0-PVSNP-LYAPUNOV-M1-001`, `ASSUMP-GLOBAL-LYAPUNOV-POTENTIAL`) [^b02-23].

The solution is then unique for this score. Each other state fails the same selection criterion.

This statement quantifies over competitors for one supplied selector. It gives no lower bound for algorithms that lack that selector [^b02-24].

**Check of the proposed heat limit.** Extend accept/reject labels to a vector `b`. For the symmetric graph Laplacian the proposed expression is

```math
V:=\lim_{u\to\infty}e^{-uL}\,b,
```

With no boundary conditions, diagonalizing `L` shows that this is the orthogonal projection onto `ker L` [^b02-25]. On a connected graph it is the constant mean. In particular it cannot strictly separate two vertices.

For example, start with labels `(1,0)` on a single edge. The difference vector has eigenvalue two. Its coefficient decays as `exp(−2u)` while the mean is unchanged.

A harmonic extension with clamped boundary values solves a different problem. Even then one must prove that the resulting score selects the desired state [^b02-26].

**Cost.** A tolerance alone gives no iteration bound without a convergence estimate. The cost of one step also depends on the representation of the graph [^b02-27].

Bounds at a fixed finite level can depend on the entire level size. Relating that size to the length of an encoded instance is an additional obligation [^b02-28].

The proposed regularized complexity inclusion remains unproved [^b02-29]. A bound on a spectral gap alone does not supply a uniform solver or address the classical P versus NP question.

No dimension threshold separating easy and hard instances follows from the selector theorem [^b02-30].

The reusable result here is uniqueness conditional on strict selection.
## 02.11 Matter, baryon, meson and hadron proof blocks

Distinguish three types of matter calculation, detailed in [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md).

- **Support.** The baryon gap and lower-Hodge meson seed describe finite sectors.
- **Readout.** The Schur reduction gives a nucleon candidate. The proton
  uses a terminal correction. The neutron uses a proposed beta/archive split.
- **Physical comparison.** Masses and lifetimes require a scale and a measurement model. Transferring
  a single line to the full `N, Δ, Λ, Ω` multiplet
  requires an additional spin and flavour operator.

Check the units at the transition from the second step to the third.

### 02.11.1 Proof cell: Schur-complement nucleon core

**Claim.** The proposed nucleon readout uses a Schur complement of the baryon support operator.

**Support.**  The baryon support is the weighted 2-simplex Hodge sector of `K(9,11,13)` with positive support gap

```math
\lambda_{B2}=3960.
```

**Probe.** The stipulated charge-squared combination is

```math
Q^2={4\over9}+{1\over9}+{1\over9}={2\over3},
```

so the first active nucleon block is

```math
\lambda_0=Q^2\lambda_{B2}=2640.
```

**Finite operator.**  The degenerate gap space has dimension

```math
(V_{11}-1)(V_{13}-1)=120,
```

and the witness projector satisfies

```math
P_{gap}P_wP_{gap}={1\over9}I_{gap}.
```

With witness weight `eta_w=1/8`, the first shift is

```math
\Delta_1={1\over72}.
```

The quoted second correction from the complementary block is

```math
\Delta_2={1\over1710720}.
```

The bulk gate shift is

```math
\Delta_{bulk}={2\over3}+\delta_0.
```

**Readout.** Adding the displayed inputs gives

```math
\lambda_{N\text{-core}}=2640+\Delta_1+\Delta_2+\Delta_{bulk}\simeq2640.79859012885.
```

**Precision.** The proton check compares this sum with the archived `2640.7985901288725`. They agree within `2×10⁻¹¹`. The exact rational check of the terminal subtraction below does not derive these corrections or the mass scale.

### 02.11.2 Terminal-destructive readout and the 306 action-cost theorem

Two counts give the same scalar `306` on the specified scene.

Start with the specified 2-simplex gap

```math
\lambda_{B2}=3960.
```

Let the terminal shell, active terminal degree and transport layer be

```math
V_{13}=13,
\qquad
 d_{13}=V_9+V_{11}=9+11=20,
\qquad
V_{11}=11,
```

and let the active rank removed by the stop/gauge directions be

```math
\operatorname{Rank}=3.
```

Compare the following two constructions.

First, the terminal-shell trace plus the transport checksum is

```math
\Delta_p^{terminal}
=
{\lambda_{B2}\over V_{13}}
+
{\lambda_{B2}\over V_{13}d_{13}V_{11}}
=
{3960\over13}
\left(1+{1\over20\cdot11}\right)
=306.
```

Second, the destructive readout space is

```math
\mathcal H_{dest}
=
\mathcal H_{addr}^{\pm}\otimes\mathcal H_{tr}^{red},
```

with

```math
\dim\mathcal H_{addr}^{\pm}=2V_9=18,
\qquad
\dim\mathcal H_{tr}^{red}=d_{13}-\operatorname{Rank}=17.
```

For the canonical identity-cell operator

```math
M_{dest}=I_{18}\otimes I_{17},
```

the Hilbert--Schmidt action cost is

```math
\boxed{
\Delta_{readout}^{306}
=
\operatorname{Tr}(M_{dest}^{\dagger}M_{dest})
=18\cdot17
=306.
}
```

How restrictive is equality? Take sizes $n,n+2,n+4$ with $n>0$, set $d=2n+2$ and supply the rule
$\lambda_{B2}=2nd(n+2)$. Let $r$ be the number of removed directions. The two expressions become

$$
\frac{2n\,[d(n+2)+1]}{n+4},\qquad 2n(d-r).
$$

Cancelling $2n$ and clearing the last denominator gives

$$
(4-r)(n+4)=13.
$$

Since $n+4\ge5$ and 13 is prime, [the only integral solution](../03_FORMALIZATION/D0/Matter/ProtonReadout306.lean) is $n=9,r=3$. Indeed $20\cdot11+1=221=17\cdot13$ and $\lambda_{B2}=3960$.

This tests the agreement of two formulas. Its inputs include the progression, gap rule and required equality.
Deriving a proton subtraction of 306 still requires a physical readout. A neutron lifetime requires separate dynamics.

## 02.12 Gauge, electroweak, lepton and CKM proof obligations

Book 04 treats hypercharge, electromagnetic normalization, the QCD scale and lepton generations. Each application needs a specified representation, probe and scale.

For CKM, fix the mass basis, ordering and return map before comparing matrix entries.

## 02.13 Gauge and coefficient proof cells

### 02.13.1 Unique light gauge carrier

Consider a compact light gauge algebra with the following proposed counts

```math
|\Omega_8|=8,\qquad \operatorname{Rank}=3,\qquad 1\text{ section anchor}.
```

If the counts give generator dimensions and one imposes rank four, the targets are

```math
\dim\mathfrak g=8+3+1=12,
\qquad
rank\,\mathfrak g=4=ABCD.
```

A compatible compact Lie algebra is

```math
\mathfrak g=\mathfrak{su}(3)\oplus\mathfrak{su}(2)\oplus\mathfrak u(1),
```

Dimension and rank alone also allow four copies of `su(2)`. Uniqueness requires further constraints on the action or factors. The global group also needs a choice of central quotient.

### 02.13.2 Lorentz and Einstein--Hilbert carrier

Assume that one time coordinate and three comparison coordinates enter the real quadratic form with opposite signs. Then its signature is

```math
(1,3).
```

For a scalar Laplace operator on a smooth closed four-dimensional Riemannian geometry the proposed curvature term is read from the small-time expansion

```math
\operatorname{Tr}e^{-s\Delta}\sim(4\pi s)^{-2}\int\sqrt g\,(a_0+a_1sR+O(s^2)).
```

The curvature coefficient depends on the operator. This elliptic calculation requires separate arguments for the Lorentzian interpretation, physical variation including matter, and a controlled limit. See Book 07.

### 02.13.3 Hypercharge and carrier weak angle

Adopt the normalization

```math
k_Y={ABCD+1\over Rank}={5\over3}.
```

If `g₁=g₂=g_U` at the comparison scale, then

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

Comparing this with measurements at other scales requires an explicit evolution and radiative corrections.

### 02.13.4 Electromagnetic runtime normalization

The proposed topological value is

```math
\alpha_{top}^{-1}={359\over\varphi^2}-\varphi^{-5}\simeq137.035628095.
```

##### 02.13.h Seam closure holonomy (the Closure-Holonomy Law)

The proposed correction to the inverse coupling is

```math
\alpha_{D0}^{-1}=\alpha_{top}^{-1}+\varphi^{-17}\bigl(1+h_{KS}\,\sin\theta_{seam}\bigr)\simeq137.035999151.
```

**Which crossings count?** Under $m/n=12/5$ and $m+n=17$ the only integer address is $(12,5)$ (`D0-SEAM-RETURN-ADDRESS-RIGIDITY-001`). The second equation already supplies the total. Here is a test that avoids using it.

- **Depth.** Suppose a recorded traversal uses twelve crossings once each and multiplies their weights. For each crossing test both translations of [Book 06 §06.6.A](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split) on its larger branch. Then [`heavy_branch_product`](../03_FORMALIZATION/D0/Phi.lean) gives $p^{12}$ without assuming equal weights. With the fifth return this gives $p^{17}$, consistent with $\varphi^{-5}=\varphi^5-11$, $\varphi^{-12}=322-\varphi^{12}$ and $L_{17}=L_{12}L_5+L_7$ (`D0-TORAL-COMPOSITION-SEVENTEEN-001`). An actual traversal, product law and both translations still need evidence.
- **Rate.** The rotation preserves norms (`D0-SEAM-HOLONOMY-001`). `D0.Spectral.SeamRateImport` uses `h_KS=log φ` from the toral model. `D0-IF-KS-FORMULA-FIX-001` supplies the radius. Book 01 §01.21.4 states the entropy assumptions.
- **Angle.** With `π₀=(6/5)φ²` the product `2π₀(2−φ)` equals `12/5` (`D0-PI0-DISCRETE-ANGLE-001`, `D0.Geometry.Pi0DiscreteAngle`).
- **Channel.** For $U(\theta)=\cos\theta\,I+\sin\theta\,G$, a linear detector $L$ reads $\sin\theta$ for all angles exactly when $L(I)=0$ and $L(G)=1$. Evaluate at $0,\pi/2$ for necessity. The entries $(1,0)$ and $(0,1)$ have opposite signs ([sine_detector](../03_FORMALIZATION/D0/Spectral/SeamHolonomy.lean), `D0-Q8-SIN-CHANNEL-001`). The measurement must fix the orientation and scale.
- **Linear response.** For `N=[[0,1],[0,0]]` we have `N²=0` and `(I+sN)(I+tN)=I+(s+t)N`. The row sum is `1+s` (`D0-ALPHA-HOLONOMY-LINEAR-FORM-001`, `D0.Spectral.SeamTransportLinear`). Truncating a three-cycle to one crossing is extra input. Its [additive response](../03_FORMALIZATION/D0/Matter/TickS3BaryonAsymmetry.lean) is $3\delta_0$ exactly when the weights sum to three (`D0-BARYON-ASYMMETRY-DELTA0-001`). Unit weights and the normalized sizes $(9,11,13)/11$ give the same total.

**Selection.** The product alone permits eleven weights $w=2/3$ and a twelfth $u=p(p/w)^{11}$ with $0<u<p<w<1$. This [exact control](../04_CERTIFICATES/vp_alpha_seam_form_forced.py) realizes the freedom in `D0-SEAM-CROSSING-WEIGHT-001`. The seven other formulas tested there miss the rounded value. Neither that comparison nor the toral rate (`D0-FIBONACCI-IF-FORCING-001`) establishes physical uniqueness. `D0-ALPHA-SEAM-FORM-FORCED-001` stays open. The PMNS proposal in Book 04 uses different powers of $\delta_0$.

**Comparison.** `vp_seam_holonomy_alpha.py` gives `137.035999150979` (`D0-ALPHA-HOLONOMY-002`). The four tested changes of channel, response or depth each miss both references by more than `10⁻⁵`. They leave selection among other admissible rules open.

| Reference for α⁻¹ | Recommended value | Formula minus reference | Difference divided by reference uncertainty |
|---|---:|---:|---:|
| [CODATA 2018](https://physics.nist.gov/cuu/Constants/ArchiveASCII/allascii_2018.txt) | 137.035999084(21) | +6.698 × 10⁻⁸ | +3.19 |
| [CODATA 2022](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) | 137.035999177(21) | −2.602 × 10⁻⁸ | −1.24 |

Both editions give a standard uncertainty of `2.1×10⁻⁸`. The last column uses that uncertainty alone. The difference between editions is `9.3×10⁻⁸`. Any value strictly between them is automatically closer to each than this difference. `D0-ALPHA-MEASUREMENT-LIMIT-001` proposes a separate test for a future edition, an absolute distance strictly below `9.3×10⁻⁸` from the published rounded centre `137.035999151`. The historical bracket supplies neither that future result nor an error budget for D0.

#### Consistency seam: the gluing anomaly `Δα` [^b02-31]

Compare the topological expression with a second algebraic expression

```math
\alpha_{alg}^{-1}={2^{11}\pi_0\over\varphi^8}+{2\delta_0\over3}.
```

Use the signed difference of [DeltaAlphaExact](../03_FORMALIZATION/D0/Spectral/DeltaAlphaExact.lean),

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
$$
\alpha_{top}^{-1}=726-364\varphi,\qquad
\alpha_{alg}^{-1}=\tfrac{159739}{5}-\tfrac{294902}{15}\varphi,\qquad
\Delta_\alpha=-\tfrac{156109}{5}+\tfrac{289442}{15}\varphi .
$$

The nonzero coefficient of $\varphi$ excludes equality. `vp_delta_alpha_exact.py` checks the sign and the bound using $\varphi^{-16}=1597-987\varphi$. With $u=\varphi^{-3}=2\delta_0$ the [polynomial](../03_FORMALIZATION/D0/Spectral/DeltaAlphaMoment.lean) is
$$
\alpha_{alg}^{-1}=\mu_2u^2+\mu_1u,\qquad \mu_2=2^{11}\pi_0/\varphi^2=12288/5,\qquad \mu_1=1/3,\qquad \mu_0=0.
$$

**What is counted?** A rank-one return in dimension three has normalized trace $1/3$. The whole block gives one (`D0-ALPHA-MU1-RANKTRACE-001`, `vp_alpha_mu1_rank_trace.py`). Starting at the empty record, the ability to toggle each of eleven bits independently reaches every subset.
Counting each once at weight $6/5$ gives $\mu_2$. Permutations alone also preserve the even subsets, whose trace is $6144/5$ (`D0-ALPHA-MU2-FULL-LEDGER-001`, `vp_alpha_mu2_full_ledger.py`, `vp_cvft_clifford_fock_capacity.py`). The physical preparation, trace and weight require justification.

**Can these be successive moments?** On vertices the adjacency kills the within-zone differences and the degree operator preserves them. Both commute with the zone projector, so their algebra has zero mixed blocks (`D0-ALPHA-SEAM-LOCATION-001`). On another carrier the expansion $A+\sum_{k\ge0} z^{-k-1}BD^kC$ gives the powers (`D0-GENERATIVE-DYNAMICS-001`). For $B=C^*$ and $D=D^*$ the first traces are $\|C\|_F^2,\langle C,DC\rangle_F,\|DC\|_F^2$. If the third vanishes then $DC=0$ and the second vanishes too.

Even without truncation, $|M_2|\le\|D\|M_1$. On the line graph a row for edge $ij$ has sum $d_i+d_j-2\le44$. Symmetry bounds the operator norm and every orthogonal compression by 44. The required ratio $\mu_2/\mu_1=36864/5$ is impossible with one common trace scale (`D0-ALPHA-SEAM-REALIZATION-NOGO-001`, `vp_alpha_edge_moment_witness.py`). A directed operator or different normalizations would need their own calculation.

`D0-DELTA-ALPHA-MOMENT-001` and `vp_delta_alpha_pi0_moment.py` verify the polynomial. For a [trace theorem](https://arxiv.org/abs/1210.3423) supply the operator, its summability class and the residue normalization (`D0-DIXMIER-RESIDUE-OWNER-001`, `ASSUMP-DIXMIER-TRACE`).

**Checks [^b02-32].** `D0-ALPHA-ALG-CLOSED-001` and `vp_alpha_alg_closed.py` evaluate the second expression. `D0-DELTA-ALPHA-EXACT-001`, `D0-DELTA-ALPHA-SEAM-CLOSED-001` and `vp_delta_alpha_seam_closed.py` concern the algebraic difference. Its square can enter a sterile-sector hypothesis. A mass needs an additional scale.

**Two residuals.** The identity $\xi_5=\varphi^5-11=\varphi^{-5}=5\varphi-8$ is exact (`D0-XI5-TORUS-DEFECT-001`). The distance from $\alpha_{top}^{-1}$ to the 2018 benchmark is about $3.71\times10^{-4}$. The algebraic gap is about $4.15\times10^{-4}$. The `D0-CVFT-F1` obstruction to a residue proportional to $1/\log\varphi$ uses `ASSUMP-LINDEMANN-LNPHI` (`D0.Spectral.delta_alpha_residue_route_blocked`).

### 02.13.5 QCD runtime and archive scale

Consider the following proposed strong coupling at the electroweak scale.

```math
\alpha_s^{D0}(M_Z)=
2\Omega_8\alpha_{D0}q_{mass}^{-6}
\left({\pi_0\over\pi}\right)^{2d_9-2/Rank}.
```

With

```math
\Omega_8=8,\qquad Rank=3,\qquad d_9=24,
```

```math
q_{mass}=(1+\delta_0^3)^{-1}=0.9983582475962778,
\qquad
\pi_0={6\over5}\varphi^2=3.1416407864998739,
```

using the corrected inverse coupling of §02.13.h and `g₃²=4πα_s` gives

```math
\alpha_s^{D0}(M_Z)\simeq0.11799994386,
\qquad
g_3^{D0}\simeq1.2177154951.
```

Using `Λ_act≈19.4179601263 MeV` gives the separate model scale

```math
\Lambda_{QCD}^{D0}=\Lambda_{act}\varphi^5q_{mass}^{-(d_9+2Rank)}\simeq226.229640\,\mathrm{MeV}.
```

A colour singlet must have zero triality. The necessary count is

```math
(n_q-n_{\bar q})\bmod3=0.
```

#### Why `π_0` and not `π` in the runtime: the counter-term ban [^b02-33]

`π₀` is algebraic. `π` enters the comparison with the conventional angular normalization. Their ratio is dimensionless and differs from one. Replacing either by the other changes the proposal.

**Reproducibility [^b02-34].** Suppose a correction uses

```math
F_k^{new}=F_k+\sum_{n=1}^{N(k)}c_n\,G_{n,k},
```

If a reader must look up fitted `c_n` to reproduce the result, list them as inputs. A correction computed by a specified rule can be tested across levels. Exact compatibility `F_{k−1}∘π_{k→k−1}=F_k` and convergence with error are distinct requirements.

**Error accounting [^b02-35].** Suppose

```math
A_k=B+C_k+r_k,
```

where `B` is fixed, `C_k` is specified by the model and `|r_k|≤Kκ_k` with `κ_k→0`. Then `A_k−C_k→B`. For `A_k→B` one also needs `C_k→0`.

**Uniqueness [^b02-36].** A convergent sequence of real values has one limit. To identify a continuum observable [^b02-37] one must supply the sequence and show that admissible refinements agree. The two fixed numbers `π₀` and `π` are insufficient for that step.

### 02.13.6 Analytic proof cell for the electromagnetic residual exponent

The following decomposition describes the count used in the proposed electromagnetic exponent.

The leading rational part is

```math
{5\over 8}={ABCD+1\over \Omega_8}={4+1\over 8}.
```

The numerator `ABCD+1` is the four terminal readout roles plus the unit section.  The denominator `Ω_8` is the signed terminal octet.

The finite-cell correction is

```math
{1\over384}={1\over \Omega_8\,ABCD\,\dim\mathfrak g_{light}}
={1\over 8\cdot4\cdot12},
```

where

```math
\dim\mathfrak g_{light}=\dim\mathfrak{su}(3)+\dim\mathfrak{su}(2)+\dim\mathfrak u(1)=8+3+1=12.
```

Thus the exponent used in BOOK_04 is

```math
\eta_{EM}={5\over8}+{\delta_0\over384}.
```

The arithmetic is exact. To derive the exponent, show why the transfer uses these counts in this combination and why a competing combination fails.

### 02.13.7 Laboratory isolation operator lemma

The following two statements have different hypotheses.

**Clock-Sector Hypothesis 2.13A.** In this sector assume `F_N=φ⁻²P_N`. A lower bound by the same scalar multiple of `P_N` would already suffice for the estimate below.

The underlying projection inequality holds for any common tick.

[LEM] Laboratory Projector Bound 2.19 [^b02-38].  Let `Π_lab≤P_N` be the laboratory projector and split the environment as

```math
Q_{env}=I-\Pi_{lab}=Q_N+(P_N-\Pi_{lab}).
```

For the laboratory feedback-return operator

```math
F_{lab}=\Pi_{lab}U^\dagger Q_{env}U\Pi_{lab}
```

one has the operator inequality

```math
F_{lab}\succeq\Pi_{lab}F_N\Pi_{lab}.
```

*Proof.* Since `P_N Π_lab=Π_lab`, subtracting the compressed operator cancels the `Q_N` term. The remaining difference is

```math
\Pi_{lab}U^\dagger(P_N-\Pi_{lab})U\Pi_{lab}=K^\dagger K\succeq0,
```

where `K=(P_N−Π_lab)UΠ_lab` and `P_N−Π_lab` is itself an orthogonal projector.

Consequently Hypothesis 2.13A gives `F_lab ≥ φ⁻²Π_lab`. The general estimate allows zero, for example for the identity tick.

**Finite moment versus residue.** [AlphaFeshbachDixmierOwner](../03_FORMALIZATION/D0/Spectral/AlphaFeshbachDixmierOwner.lean) defines `feshbachFiniteResidue` as the polynomial of §02.13.4 (`D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001`, `D0-DELTA-ALPHA-MOMENT-001`, `vp_alpha_feshbach_residue_finite_sum.py`). For meromorphic finite `W`, the normalized contour integral of `Tr(W⁻¹W′)` counts zeros minus poles of `det W` when the contour avoids both. That integer cannot equal this irrational polynomial value.

**Normalization.** Subtracting the same polynomial from different reference values gives different gaps (`D0-ALPHA-RESIDUE-DELTA-NORMALIZATION-NOGO-001`, `D0.Spectral.DeltaAlphaNormalizationNoGo`, `vp_alpha_residue_delta_normalization_nogo.py`). The trace realization is open (`D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`, `D0-DIXMIER-RESIDUE-OWNER-001`). Squaring `Δ_α` is exact (`D0-NEUTRINO-DELTA-ALPHA-NORM-SQUARE-001`, `vp_neutrino_delta_alpha_norm_square.py`). Its interpretation as a probability is a further hypothesis.

**Finite heat trace.** For any finite spectrum, [the sum of exponentials](../03_FORMALIZATION/D0/Spectral/DixmierFeshbachFiniteHeatTrace.lean) is entire. With thirty levels $\Theta(0)=30$ and $s\Theta(s)\to0$. For $s>0$ the infinite sum $\sum_{k\ge1}e^{-sk}=1/(e^s-1)$ instead gives a limit of one after multiplication by $s$. This comparison supplies no residue for the physical archive (`D0-DIXMIER-FESHBACH-FINITE-HEATTRACE-001`, `D0.Spectral.DixmierFeshbachFiniteHeatTrace`, `vp_dixmier_feshbach_finite_heattrace.py`).

**Delay.** When `ρ(QUQ)<1` the Neumann series converges at unit parameter. Book 06 also uses the formal index `k` of `(QUQ)^k` as an excursion count (`D0-FESHBACH-SCHUR-TIME-DELAY-OWNER-001`, `D0-STATIC-TO-DYNAMICS-OWNER-001`).

## 02.14 Carrier, coefficient and gravity proof blocks

The gauge algebra, Lorentzian frame, Einstein–Hilbert term and F-theory interpretation each need a map from the detector model to the proposed physical carrier.

Adopt units with

```math
c_{D0}=1,
\qquad
\ell_0/\tau_0=c_{D0}.
```

The ratio fixes a relative scale. A dimensional prediction must specify the absolute calibration. Report any use of particle masses, `G_N`, `H₀` or other data as external input.

## 02.15 Archive pressure and spectral transfer

A survey test probes a whole chain. Fix its coefficient, operator, spectrum and window before comparison.

$$
C_{\rm static}^{D0}\to L_D\to\operatorname{Spec}(L_D)\to S_{\rm DE}(u)\to\mathcal T_{\mathcal O}^{D0}\to\mathcal O_{\rm obs}.
$$

**What a cover preserves.** For finite nonempty sets and $p:H\to V$, the ratio of pushed uniform mass to uniform mass at $v$ is $|p^{-1}(v)||V|/|H|$. Its mean is one. Thus any constant ratio equals one, as for a regular cover. The spectral product $359/160$ [cannot be this ratio](../03_FORMALIZATION/D0/Integration/V15/Refinement.lean) (`D0-ARCHIVE-REGULAR-REFINEMENT-NOGO-001`). To determine regularity or contraction one needs the actual bonding map and the quantity it transports.

### 02.15.1 Finite Feshbach and the profinite tower

The Schur complement $A-B(D-zI)^{-1}C$ requires $z$ outside the spectrum of $D$ (`D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001`). The finite heat trace has no pole at zero (`D0-DIXMIER-FESHBACH-FINITE-HEATTRACE-001`). On the proposed tower, $2^{11}\sum_{N\ge0}\varphi^{-3N}=1024\varphi^2$ since $1-\varphi^{-3}=2\varphi^{-2}$ (`D0-ALPHA-PROFINITE-SPECTRAL-TOWER-OWNER-001`). Dividing the bounded partial sums by $\log(1+2^{11}(M+1))$ gives limit zero (`D0-ALPHA-PROFINITE-TOWER-NOGO-001`).

### 02.15.2 Bratteli refinement and the finite Dirac-compatible leg

For words forbidding `11` the continuation matrix is `[[1,1],[1,0]]`. Its positive eigenpair with coordinates summing to one is $\varphi,(\varphi^{-1},\varphi^{-2})$ (`D0-BRATTELI-FIBONACCI-REFINEMENT-OWNER-001`, `D0-PERRON-SCALE-FLOW-OWNER-001`). Using this eigenvalue as a spectral scale is a further choice (`D0-CANONICAL-RENORMALIZATION-SPECTRAL-TOWER-001`).

**A compatible tower on words.** Split the words of length $N+1$ by their last digit. The block sizes start at $(a,b)=(1,1)$ and grow to $(a+b,a)$. On $H_N=\mathbb C^a\oplus\mathbb C^b$ let $A_N=M_a(\mathbb C)\oplus M_b(\mathbb C)$ act blockwise. Appending 0 to every word fills the next first block. Only words ending in 0 can append 1. Choose

$$
\iota_N(A,B)=(\operatorname{diag}(A,B), A),\qquad J_N x=(x,0),\qquad D_0=0,\qquad D_{N+1}=D_N\oplus (N+1)I_a .
$$

The inclusion preserves multiplication, adjoint and identity. Block multiplication gives $J_N^*J_N=I$, $\iota_N(T)J_N=J_NT$ and $D_{N+1}J_N=J_ND_N$. At every step the previous spectrum is retained and the new eigenvalue has multiplicity $a$. The dimensions $2,3,5,8,13$ belong to the **word spaces**. The algebra and faithful finite trace GNS dimensions are $2,5,13,34,89$.

On the completed union the diagonal operator with domain $\sum_k k^2\|x_k\|^2<\infty$ in grade coordinates is self-adjoint. Its resolvent at $i$ is compact by truncation since each grade is finite and $|k-i|^{-1}\to0$. For $T\in A_N$ the next commutator is $[D_N,T]\oplus0$. Thus every element of the algebraic union preserves the domain and has a bounded commutator. The representations are faithful at each stage and preserve the operator norm.

**Metric obstruction.** Take $p=(1,0)\in A_0$. It commutes with $D_0$, hence with $D$ under all inclusions. The two initial coordinate states evaluate $tp$ at $t$ and $0$. Since $\|[D,tp]\|=0$ for every real $t$, their distance defined by the commutator unit ball is infinite. Changing just the scalar eigenvalue of each new block leaves this obstruction intact. See [Antonescu and Christensen](https://arxiv.org/abs/math/0309044) for a different AF construction with metric hypotheses.

**Scope of `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001`.** The [embedding](../04_CERTIFICATES/vp_inductive_spectral_triple_isometric_leg.py) and [representation](../04_CERTIFICATES/vp_inductive_spectral_triple_tower.py) checks replay the first four transitions. The proof above concerns the auxiliary word spaces. Relating them to the downward maps of `D0-ARCHIVE-LIGHTPROFINITE-001` and obtaining a physical metric remain open. `ASSUMP-CONNES-RECONSTRUCTION` supplies no such identification.

### 02.15.3 Scene-matched owners and spectral obstructions

The relevant distinctions are visible in the following finite checks (`vp_vnext_scene_matched_owners_derived_nogo.py` and the individual certificates).

**Within the scene.** Eliminate the zone of size 13. Its diagonal block is $20I_{13}$ and the cross block has every entry $-1$. Thus $W(z)=L_{bb}-13\mathbf1\mathbf1^\top/(20-z)$. Its constant eigenvalue is $-13z/(20-z)$. All other modes are orthogonal to $\mathbf1$ and remain fixed. At $z=0$ the eigenvalues $0,22,24,33$ have multiplicities $1,10,8,1$ (`D0-VNEXT-AF-D0-FESHBACH-COMPRESSION-OWNER-001`, `vp_vnext_scene_feshbach_compression_owner.py`).

**Between carriers.** For the unamplified 33-dimensional Laplacian, compare isometric compressions with the ordered target `0,cφ²,cφ²,cφ²,cφ⁴,…`. At dimension five or larger interlacing requires `20/φ² ≤ c ≤ 33/φ⁴`, impossible since `20φ²>33`. Initial dimensions through four pass the test (`vp_vnext2_scene_spectral_lift_interlacing_nogo.py`). The argument concerns a single isometry into this space. A general completely positive map may use an enlarged space.

**Spectrum.** On each zone the zero-sum vectors have Laplacian eigenvalue `33−n_i`. The constant vector gives zero and the two independent zero-sum zone-constant directions give 33. Thus the bands are `0¹,20¹²,22¹⁰,24⁸,33²` (`D0-SCENE-LAPLACIAN-SPECTRUM-FORCED-001`, `D0.VNext2.SceneLaplacianSpectrumForced`, `vp_scene_laplacian_spectrum_forced.py`).

**Dimension.** Start the two blocks at $(1,1)$. At level $n$ the sum of their squared sizes is $F_{2n+3}$. Subtracting one leaves $\sum_{j=1}^{n+1}F_{2j}$ by telescoping. [Strict growth](../03_FORMALIZATION/D0/VNext2/SceneDimEvenFibonacci.lean) gives 33 only at $n=3$ (`D0-SCENE-DIM-EVEN-FIBONACCI-FORCING-001`, `vp_scene_dim_even_fibonacci_forcing.py`). The increments $1,3,8,21$ differ from the five Laplacian multiplicities. For the assumptions see [the routes](../02_REGISTRY/forcing_routes.json) and Book 01 §01.19a.4.

**Scale.** Given the scale ratio `φ`, iteration gives `λ_N=λ₀φ^N` (`D0.VNext2.CanonicalDiracCovariance`, `vp_vnext2_canonical_dirac_covariance_owner.py`). The choice of a history carrier and a map intertwining its operators remains open (`D0-VNEXT2-SCENE-DIRAC-COVARIANCE-OWNER-001`, `D0-VNEXT-ISOMETRIC-DIRAC-TOWER-OWNER-001`).

### 02.15.4 AF/GNS tower and its formal boundary

**Finite trace.** [FibonacciAFTower](../03_FORMALIZATION/D0/Algebra/FibonacciAFTower.lean) records the initial algebra dimensions `2,5,13,34,89`, two scalar identities and the square of the incidence matrix (`D0-FIBONACCI-AF-TOWER-OWNER-001`). For a map preserving multiplication, adjoint and trace, the induced trace form is preserved (`gns_refinement_isometry` and `D0.VNext.PerronGNSTower.perron_gns_tower_owner`, `D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001`).

**Limit.** A tower needs compatible inclusions and traces. For block weights $(\varphi^{a-3})^n$ with natural $a$, [the series](../03_FORMALIZATION/D0/Spectral/SubcriticalTraceClass.lean) converges exactly for $a\le2$. Applying this to an operator requires its multiplicities and singular values. Residue normalization (`D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`), scale choice (`D0-VNEXT-MARTINGALE-DIRAC-OWNER-001`) and dimension matching (`D0-VNEXT-DIRAC-LAPLACIAN-COMPATIBILITY-OWNER-001`) remain separate checks.

**The 34-to-33 proposal.** For $M_5\oplus M_3$, keeping the two traceless blocks and one central line leaves $24,8,1$ dimensions. The line alone [excludes every permutation](../03_FORMALIZATION/D0/VNext/AFOneDimensionalReductionClassification.lean) of $9,11,13$ (`D0-VNEXT-AF-ONE-DIMENSIONAL-REDUCTION-CLASSIFICATION-001`). The spectral multiplicities also differ (`D0-VNEXT-AF-D0-SPECTRAL-COMPRESSION-OWNER-001`). This excludes an identification preserving these parts (`D0-VNEXT-33-SCENE-ANCHOR-NOGO-001`).

### 02.15.5 What an endpoint forgets

**Which paths?** On the 33 vertices, admitting every edge and closing under concatenation gives all walks (W). The same rule follows if only the endpoint matters and singletons have the graph's outgoing edges. Excluding immediate returns (NB) needs the previous vertex. The 718 directed edges account for the Laplacian trace and the difference $15708-14990$ at depth two (`D0-VNEXT2-SCENE-FINGERPRINT-OWNER-001`, `D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001`).

**Which mass?** For W let $\rho>20$ solve $\rho^3=359\rho+2574$. A path of length $n$ ending at $v$ in a part of size $s$ gets mass $\rho^{-n}r_v$, where $r_v=1/(\rho+s)$. The cubic gives $\sum_v r_v=1$ and the sum over neighbors is $1-sr_v=\rho r_v$. Thus the children split the parent's mass exactly. This construction assumes the Perron rule.

**How many modes?** Summing those weights over all $N_n$ paths gives one. Hence $(\rho+9)\rho^n\le N_n\le(\rho+13)\rho^n$. Since $\varphi^4=3\varphi+2<20$, [the ratio](../03_FORMALIZATION/D0/Continuum/SceneHistoryWeyl4Compatibility.lean) $N_n/(\varphi^n)^4$ diverges. Assigning a mode to every path at this scale violates the four-dimensional count. A different scale or a reduction needs its own justification.

**Which tests?** On [directed edges](../04_CERTIFICATES/scene_history.py) set $Jg(u,v)=g(v)$ and average incoming edges uniformly by $C$. Let $P$ average vertex neighbors and $U$ average allowed successors $(v,w)$ under W or NB. Each neighbor survives $d_v-1$ of $d_v$ incoming edges under NB. Thus $CUJ=P$ for both. Only W has $UJ=JP$. Inserting $I=JC+(I-JC)$ gives $CU^2J-P^2=CU(I-JC)UJ$.

At a vertex in the part of size 9, [two uniform steps](../04_CERTIFICATES/vp_vnext2_scene_spectral_intertwining.py) return with probability $(11/22+13/20)/24=23/480$. Uniform whole paths give $24/502=12/251$. NB gives zero, a [memory correction](../04_CERTIFICATES/vp_vnext2_scene_native_feshbach_lift.py) of $-23/480$ to the two-step diagonal. A full reduced resolvent still requires a transfer (`D0-VNEXT2-SCENE-FESHBACH-LIFT-OWNER-001`).

Even here [conditioning](../04_CERTIFICATES/vp_vnext2_endpoint_conditional_expectation.py) matters. An incoming neighbor has degree 22 with probability $11/24$ under uniform edges and $(11/22)/(11/22+13/20)=10/23$ under uniform origins followed by a uniform step. Under NB the next degree-22 probability changes from $11/24$ to $(11-10/23)/23=243/529$ (`D0-VNEXT2-SCENE-XI-INTERTWINER-OWNER-001`). These tests leave the physical clock and measure open.

### 02.15.6 M1 Base–Fiber Refinement, Exact Isometric Connes Metric, and Dynamical Light Cone

Sections 02.15.2 and 02.15.5 isolate two structural obstructions: (i) raw vertex walks on $K(9,11,13)$ grow as $\rho^n$ ($\rho\approx 21.8374 > \varphi^4$) and split into non-unique completions (`W` vs `NB`, $15708\ne 14990$), and (ii) the diagonal word-tower Dirac operator $D_{N+1}=D_N\oplus(N+1)I_a$ commutes with $p_0=(1,0)$, making its Connes spectral distance infinite. Both obstructions share one cause: treating the 30-dimensional unobservable within-zone kernel $A_{30}=\ker A_K$ as spacetime branching while omitting nearest-neighbor coupling along the golden tiling.

**Base–Fiber Factorization from M1 (`vp_track1_m1_base_fiber_refinement.py`).** By the future-profile quotient (`VerificationCore.representedRecord_eq_iff`) and the rank-3 zone decomposition $\mathbb Q^{33}=A_{30}\oplus S_1\oplus D_2$ (§02.34c), vertices inside a single zone ($V_9,V_{11},V_{13}$) are indistinguishable under a single adjacency tick. Operational refinement therefore splits only the **four distinguishable M1 role channels**—the registration channel $A$ ($1\in Q_8$) and the three spatial zone-orbit channels $B,C,D$ ($i,j,k\in Q_8\leftrightarrow V_9,V_{11},V_{13}$)—each governed by the unique golden halt language $W_n^\varphi$ (length-$n$ words forbidding `11`, $|W_n^\varphi|=F_{n+2}$), while $K(9,11,13)$ remains the **fixed 33-dimensional local scene fiber** at every base address:

$$
\mathcal B_n := (W_n^\varphi)^4 \otimes \mathbb Q^{33},
\qquad
\dim_{\rm base}(n) = F_{n+2}^4 \sim \frac{\varphi^8}{25}\,(\varphi^n)^4,
\qquad
\dim\mathcal B_n = 33\,F_{n+2}^4.
$$

Four exact properties hold (verified in exact $\mathbb Q(\varphi)$ and integer arithmetic in [vp_track1_m1_base_fiber_refinement.py](../04_CERTIFICATES/vp_track1_m1_base_fiber_refinement.py)):

1. **Exact $\mathbb Q(\varphi)$ isometric refinement.** Assign each word $w\in W_n^\varphi$ its Perron–Frobenius cylinder measure $\mu_n(w)=\varphi^{-n}$ if $w$ ends in `0` and $\varphi^{-(n+1)}$ if $w$ ends in `1`, with cumulative position $x_n(w_j)=\sum_{i<j}\mu_n(w_i)\in[0,1]$. Then $\sum_{w\in W_n^\varphi}\mu_n(w)=1$ identically in $\mathbb Q(\varphi)$, the canonical M1 refinement $\iota_n:w\mapsto w0$ has zero `W`-vs-`NB` ambiguity and preserves exact left-endpoint positions $x_{n+1}(w0)=x_n(w)$, the diameter is $1-\varphi^{-2\lceil n/2\rceil}\to 1$, and the Gromov–Hausdorff distance to $[0,1]^4$ is bounded by $\varphi^{-n}\to 0$.
2. **Exact 4D Weyl scaling.** Unlike raw vertex walks ($N_{\rm raw}(n)/\varphi^{4n}\to\infty$), the base count obeys $F_{n+2}^4/\varphi^{4n}\to\varphi^8/25\approx 1.87915$, and the periodic 4D discrete Laplacian eigenvalue count $N(R)/(R^4/(32\pi^2))$ converges cleanly to $1$ ($1.1231$ at $n=7$, $1.0476$ at $n=8$).
3. **Finite isometric Connes metric.** Replacing the diagonal word-tower operator $D_{\rm diag}$ by the Perron-weighted nearest-neighbor Fibonacci Dirac $D_n^{(1)}=\begin{pmatrix}0&B_n^\top\\B_n&0\end{pmatrix}$ with $(B_n f)_j=(f_{j+1}-f_j)/\mu_n(w_j)$ and left-endpoint edge representation $\pi(f)=\operatorname{diag}(f_V)\oplus\operatorname{diag}(f_{V,\rm left})$ yields $\|[D_n^{(1)},\pi(p_0)]\|=\varphi^n>0$ (removing the §02.15.2 obstruction) and exact unit Lipschitz norm $\|[D_n^{(1)},\pi(x_n)]\|=1$, hence exact Connes distance $d_n(w_a,w_b)=|x_n(w_a)-x_n(w_b)|$ with exact isometric refinement $d_{n+1}(u0,v0)=d_n(u,v)$. On the internal $K(9,11,13)$ fiber, the unit-edge Dirac gives finite internal Connes distance $1$ between distinct zones and $2$ within the same zone.
4. **Dynamical causal light cone ($c_{\rm D0}=1$).** Coupled with the $Q_8$ quaternion generators ($i^2=j^2=k^2=-I$, $ij=-ji=k$), the nearest-neighbor unitary split-step walk on the refinement lattice satisfies exact unitarity and strictly zero amplitude outside $|x-x_0|\le t$ (saturating $|x-x_0|=t$ for all $t$, with 2-step hopping rejected as a negative control), upgrading `InternalConeSpeed` ($c_{\rm D0}=1$) from a unit convention to a dynamical locality theorem on the flat base chart $[0,1]^4$ entering [Book 07 §07.0a](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070a-core-to-gr-unification-from-φ-q_8-and-k91113-to-13-geometry-and-field-equations).

### 02.15.7 Root Operator Frontier (R1, R2, R4, R5) under the Canonical $(D,A)$ and $Q_8$ Algebra

With R3 resolved by the Base–Fiber refinement above (§02.15.6), the remaining four entries of the [root operator frontier](../02_REGISTRY/frontier/root_operator_frontier.csv) (`D0-ROOT-OPERATOR-COMPLETION-PROGRAM-001`) are tested directly against the canonical $K(9,11,13)$ degree–adjacency algebra and its $Q_8\to\mathfrak{su}(2)$ coupling in exact rational and integer arithmetic in [vp_track4_root_frontier_q8_resolution.py](../04_CERTIFICATES/vp_track4_root_frontier_q8_resolution.py):

1. **R1 (`D0-REPRESENTATION-RECONSTRUCTION-MAXIMALITY-NOGO-001`) — Commutant collapse and $Q_8$ cyclic orientation lock.** On the 3-dimensional trivial isotype of $K(9,11,13)$, the canonical degree matrix $D=\operatorname{diag}(24,22,20)$ and zone-quotient adjacency $B$ (§02.18.4) do not commute ($[D,B]\ne 0$). Inside $M_3(\mathbb Q)$ ($\dim 9$), $\dim Z(D)=3$ and $\dim Z(B)=3$, but their joint commutant collapses to $\dim(Z(D)\cap Z(B))=1$ ($\mathbb Q\cdot I_3$), eliminating continuous $GL(3)/O(3)$ basis ambiguity on the trivial isotype. Coupling $(V_9,V_{11},V_{13})\leftrightarrow(L_i,L_j,L_k)$ locks cyclic orientation to $A_3\subset S_3$ (the 3 even permutations preserve $[L_I,L_J]=+2\varepsilon_{IJK}L_K$, while the 3 odd transpositions reverse the sign). *Negative control:* equal-zone $K(11,11,11)$ has scalar $D_{\rm eq}=22I$ and leaves $\dim(Z(D_{\rm eq})\cap Z(B_{\rm eq}))=5>1$. *Boundary:* within-zone $S_9\times S_{11}\times S_{13}$ relabelling on $A_{30}$ remains gauge, and physical Weyl/fermion chirality still requires an explicit Dirac grading.
2. **R4 (`D0-LEPTON-BRANCH-SELECTOR-MAXIMALITY-NOGO-001`) — Exact basis-independent $S_3$ branch separation.** On $S_3$ acting on the three zones, the trace invariant $I_3(\sigma):=\operatorname{Tr}(D^2\sigma D\sigma^{-1})$ is invariant under arbitrary similarity $U\in GL_3(\mathbb Q)$ (verified exactly with $\det U=7$) and takes **6 pairwise distinct integer values**: $31768, 31936, 31952, 32288, 32304, 32472$. In particular, it separates the two conjugate 3-cycles $\sigma_+,\sigma_-$ by the exact Vandermonde chiral gap $(24-22)(22-20)(24-20)=16$ ($31952-31936=16$). *Negative control:* $K(11,11,11)$ collapses all 6 elements to a single value ($3\cdot 22^3=31944$). *Boundary:* this resolves algebraic branch selection without external labels, but does not derive physical lepton mass ratios (frozen in [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md)).
3. **R2 (`D0-ARCHIVE-CONTRACTION-NOGO-001`) — M1 probability-normalized contraction.** The unnormalized Laplacian obstruction $\rho(L)\ge 24>1$ reflects raw edge counting; under M1 probability normalization $P_{\rm RW}=D^{-1}A$, the constant mode has Perron eigenvalue $1$, the 30-dimensional within-zone kernel $A_{30}$ has eigenvalue $0$, and the 3-dimensional zone block has $\operatorname{tr}(P_{\rm RW})=0$, $\det(P_{\rm RW})=39/160$, and characteristic factor $q(x)=x^2+x+39/160$ with exact sign changes $q(-4/5)>0$, $q(-1/2)<0$, $q(0)>0$. Both non-Perron eigenvalues therefore lie strictly inside $(-4/5,0)$, proving strict contraction $\rho(P_{\rm RW}|_{\mathbf 1^\perp})<4/5<1$. *Boundary:* assigning this contraction to a cosmological pressure or energy equation of state remains frozen in [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md).
4. **R5 (`D0-ALPHA-LOG-CESARO-MEASURABILITY-NOGO-001`) — Exact base-$e$ transcendence no-go vs. intrinsic golden Clifford–Fock $\Lambda^*(V_{11})$ dichotomy.** Verified in exact $\mathbb Q(\varphi)$ and 50-digit arithmetic in [vp_track7b_r5_clifford_fock_dichotomy.py](../04_CERTIFICATES/vp_track7b_r5_clifford_fock_dichotomy.py):
   - *Universal base-$e$ no-go:* On a $\varphi^{-3N}$ spectral tower, the base-$e$ log-Cesàro limit of any fiber of weight $w$ is $w/(3\ln\varphi)$, yielding $0.6927$ (unit), $182.8716$ (maximal fixed core fiber $d_{\rm fiber}=33\cdot 8=264$), $1418.6407$ ($\Lambda^*(V_{11})$ with unit weight $2^{11}=2048$), and $1702.3688$ (even at weight $w=\mu_2=12288/5$). Reaching $\mu_2=2457.6$ in base $e$ would require level weight $3\mu_2\ln\varphi\approx 3547.8785$, which is transcendental over $\mathbb Q(\varphi)$ under `ASSUMP-LINDEMANN-LNPHI`. Thus **no** $\mathbb Q(\varphi)$-weighted base-$e$ Dixmier trace on a $\varphi^{-3N}$ tower can ever output $\mu_2$.
   - *Intrinsic golden base-$\varphi^3$ Clifford–Fock resolution:* Replacing the exogenous base-$e$ logarithm by the intrinsic tower scale $\log_{\varphi^3}(1+\varphi^{3M})=M+O(\varphi^{-3M})$ cancels the $3\ln\varphi$ base-conversion factor identically. On the non-fixed-fiber exterior algebra $\Lambda^*(V_{11})$ over the middle zone $V_{11}$ ($\dim=2^{11}=2048$, even/odd split $1024+1024$) with canonical weight $6/5=\pi_0/\varphi^2$, the intrinsic golden Cesàro trace converges exponentially to $\mu_2=12288/5=2457.6$ (error $3.55\times 10^{-24}$ at $M=40$), yielding the exact $\mathbb Q(\varphi)$ geometric sum $2^{11}/(1-\varphi^{-3})=1024\varphi^2$ and exact gluing anomaly $\Delta_\alpha=-\frac{156109}{5}+\frac{289442}{15}\varphi$ ($|\Delta_\alpha|\approx 4.152\times 10^{-4}<\varphi^{-16}$).
   - *Remaining physical selection boundary (open):* Negative controls confirm that alternative zones $\Lambda^*(V_9)$ ($614.4$, ratio $1/4$) and $\Lambda^*(V_{13})$ ($9830.4$, ratio $4$), even-parity restriction $\Lambda^{\rm even}(V_{11})$ ($1228.8$, ratio $1/2$), and unit weight ($2048$, ratio $5/6$) all miss $\mu_2$. Deriving from M1 alone why the electromagnetic channel selects the full exterior algebra over $V_{11}$ and the weight $6/5$ remains an open physical selection boundary (frozen in [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md)).

## 02.16 Archive/cosmology proof cells

### 02.16.1 Static archive-pressure coefficient closure

After fixing a static coefficient and boundary operator, supply the comparison coordinates

```math
(H_0^{D0},\Omega_m^{D0},\Omega_\Lambda^{D0},r_d^{D0})
```

for a survey transfer. The model must explain any claimed prediction of these coordinates independently of the survey used to test the transfer.

### 02.16.2 S_DE finite-window archive-transfer shape

For a fixed reference expansion history consider the model

```math
H_{D0}(z)=H_{\Lambda CDM}(z)\exp\Theta_{D0}(z),
```

with

```math
\Theta_{D0}(z)=A_cG_{log}(z;z_c,\sigma_c)-A_rG_{log}(z;z_r,\sigma_r)-\theta_0e^{-(z/\xi_5)^2}.
```

The logarithmic window is

```math
G_{log}(z;z_0,\sigma)=\exp\left[-{1\over2}\left({\log(1+z)-\log(1+z_0)\over\sigma}\right)^2\right].
```

The proposed parameter rules are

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

The eigenvalues are derived in §02.18.4. The Gaussian shapes and the rules assigning widths and amplitudes are additional modelling choices. Specify `θ₀` and `ξ₅` as well. See Book 08 for the comparison protocol.

## 02.17 Claims owned or cross-owned by this book

| [Reference](../02_REGISTRY/claims.csv) | Scope ([legacy labels](../02_REGISTRY/aliases.csv) carry no status) | What to check |
|---|---|---|
| `D0-FOUND-001` | primitive positive response | Normalize the positive one-step and two-step weights. |
| `D0-FOUND-002` | Legacy · Minimal addressable record split | Use the half-gap, δ₀=φ⁻³/2. |
| `D0-FOUND-003` | Legacy · Minimal continuum-measurement skeleton | State the allowed divisions and tests. |
| `D0-SCENE-001` | K(9,11,13) counts | Check 33 vertices, 359 edges and 1287 triangles for the given sizes. |
| `D0-SCENE-002` | `DEPRECATED` · former `J_scene` polynomial (removed from active derivation) | Use the structural carrier bounds in Book 01 §§01.8.1–01.8.2 and §01.20 instead. |
| `D0-MATH-001` | Legacy · Terminal quotient (formerly `D0-RESOLUTION-EXACT`) | Specify what the terminal threshold forgets. |
| `D0-ACTION-001` | Legacy · S_gate backbone (`J_scene` deprecated) | Separate operator action $S_{\rm fb}$ from quadratic constraint penalties (Book 03 §03.3). |
| `D0-METRO-001` | Legacy · Single causal line/tick invariant | Specify the line and clock units. |
| `D0-METRO-002` | calibration DAG and Lambda action-section rigidity | Trace every scale back to the stated calibration. |
| `D0-BOUND-001` | Legacy · Boundary Residual Eigenvalue r_∂ and boundary curvature residual | Bound omitted residual terms. |
| `D0-QM-001` | Legacy · Born/Hilbert finite trace ratio | Check positivity and the nonzero denominator. |
| `D0-THERMO-001` | Legacy · Finite-window entropy from archive forgetting | Distinguish dephasing from arbitrary forgetting. |
| `D0-DYN-001` | Legacy · Normalized tick and witness transport | Check normalization of the tick. |
| `D0-VERTEX-001` | Legacy · Finite S-matrix registry | Supply a nonzero amplitude column and a measurement model. |
| `D0-GAUGE-001` | Legacy · U(1) topological normalization and photon benchmark | Separate a photon benchmark from interference and event counts. |
| `D0-EW-001` | Legacy · W/Z runtime ratio and on-shell angle | Derive the kernels and state the comparison scale. |
| `D0-EW-002` | Higgs anchor projector (39-dim) | Identify the projector before interpreting its rank. |
| `D0-LEPTON-001` | Legacy · Charged-lepton operator selector | Prove selection in the admitted class. |
| `D0-LEPTON-002` | frozen charged-lepton transfer table | Test the fixed table without adjusting entries. |
| `D0-CKM-001` | Legacy · PNO cyclic orientation CKM seed | Specify the physical order of the basis. |
| `D0-CKM-002` | Legacy · CKM mass-basis terminal-return closure | Check normalization and record permutations. |
| `D0-BARYON-001` | Legacy · Exact baryon Hodge spectrum | State the cochain weights giving the support gap. |
| `D0-BARYON-002` | Legacy · Charge-squared PDF minimality | Justify the charge combination separately. |
| `D0-HADRON-001` | Legacy · Hadron Schur-complement nucleon core | Control the Schur reduction. |
| `D0-PROTON-001` | proton terminal-destructive readout | Separate the exact subtraction from mass calibration. |
| `D0-NEUTRON-001` | Legacy · Neutron beta/archive mass split | Derive the sign of the proposed split. |
| `D0-NEUTRON-002` | neutron lifetime beta/archive unlock-rate closure | Check the time normalization independently of the proton subtraction. |
| `D0-PHOTON-001` | Legacy · Photon massless carrier | Test the line carrier against the proposed defect. |
| `D0-NEUTRINO-001` | Legacy · Neutrino neutral leakage mass-square pattern | Separate an oscillation ratio from a mass scale. |
| `D0-CARRIER-001` | Legacy · Unique light gauge carrier | Test competing compact algebras of the same rank and dimension. |
| `D0-CARRIER-002` | Legacy · Lorentz and Einstein-Hilbert carrier | Show how the Lorentzian equations arise from the physical variation. |
| `D0-FTHEORY-001` | Lin-Weigand 2016 F-theory D0 vacuum filter | Check the specified candidate against each filter. |
| `D0-COEFF-001` | Legacy · Hypercharge normalization and carrier weak angle | Distinguish the high-scale ratio from a measured angle. |
| `D0-COEFF-002` | Legacy · Electromagnetic runtime normalization | Derive the channel and exponent. |
| `D0-COEFF-003` | Legacy · QCD runtime and archive/confinement scale | State the scale and triality constraint. |
| `D0-MATTER-001` | Legacy · Matter/Yukawa/CKM operator closure | Require one basis fixed across comparisons. |
| `D0-GRAV-001` | Legacy · Length-depth theorem and Planck/Newton shadow | Derive the depth and state the length convention. |
| `D0-GRAV-002` | single-section gravity completion (G_N) | Trace the numerical value of G to the supplied inputs. |
| `D0-GRAV-003` | Legacy · Higher-curvature finite cut rule | Control neglected terms in the equations. |
| `D0-COSMO-001` | Legacy · Archive-pressure operator | Vary the entire partition function. |
| `D0-COSMO-002` | survey likelihood + baryon form-factor closure | Include the survey normalization and measurement model. |
| `D0-COSMO-004` | Legacy · Cosmological archive-pressure coefficient closure | Hold the static comparison coordinates fixed. |
| `D0-COSMO-005` | Legacy · S_DE finite-window BAO archive-transfer shape | Hold the window fixed during comparison. |
| `D0-COLLIDER-001` | Legacy · Collider runtime typed bridge | Supply the event model for each amplitude. |
| `D0-PI0-001` | Legacy · pi0 finite-cycle versus pi continuum generator | Distinguish π₀ and π. |
| `D0-MESON-001` | Legacy · Meson lower-Hodge support seed | Separate the lower-Hodge seed from a meson mass. |

## 02.18 Sensitivity and uniqueness

Local sensitivity measures how a formula reacts when a parameter varies.

For a positive differentiable dimensionless readout `Y` define

```math
\kappa_Y=\left.\frac{d\log Y}{d\log \varphi}\right|_{\varphi=\varphi_0}.
```

State which quantities vary with `φ` and which are held fixed. Examples of the dependencies are

| readout | factor to vary |
|---|---:|
| gravity depth / $G_N$ | large negative exponent from $D_L\sim\varphi^{99}$, hence $G_N\sim\varphi^{-198}$ |
| electroweak radial readout | high positive radial exponent |
| charged-lepton ratios | generation powers and boundary factors |
| survey scalar amplitude | archive and window factors |
| neutron lifetime | terminal weak factor and powers of `δ₀` |

For example, if `Y=Cφ⁻¹⁹⁸` with constant `C`, then `κ_Y=−198`. A large derivative describes the propagation of error. It says nothing about the availability of a second admissible model.

For each sensitive expression give one of the following

1. A uniqueness argument in a specified class.
2. A proof that allowed deformations preserve the result.
3. An explicit comparison protocol with the unproved selection step identified.

These are distinct claims about the same formula.

### 02.18.1 When does the signed octet give `Q_8`?

Book 01 §01.20 gives eight labels. To select a group law one can impose the following conditions.

**Conditional classification [^b02-39].**

1. Require normality of cyclic subgroups. This is an additional symmetry assumption.
2. Require a pair of noncommuting elements to retain their order.

[Book 01 §01.7.1A](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0171a-the-quaternion-representation-of-the-signed-roles) proves that the pair has a common nontrivial square and supplies eight distinct words with the quaternion product. The [Lean proof](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean) identifies all 64 products in the signed-unit table (`D0-Q8-DEDEKIND-MINIMALITY-001`).

**Check.** Each pair of distinct quaternion generators anticommutes and their squares equal `−1`. The three maximal cyclic subgroups intersect in `{±1}`. Hence
```math
[Q_8,Q_8]=Z(Q_8)=\Phi(Q_8)=\{\pm 1\}\cong\mathbb{Z}_2,
```
This identifies three subgroups of the specified group. Interpreting the central sign as a record of irreversibility requires a map to a physical process.

### 02.18.2 The exact-arithmetic carrier: `Q_8 < 2T < 2I -> E_8`

The icosian construction and the finite Gram calculation use different inputs. Keep their conclusions separate.

**External construction [^b02-40].** See [Wilson, §3.6](https://webspace.maths.qmul.ac.uk/r.a.wilson/pubs_files/E8notes2.pdf#page=10).

1. The binary icosahedral group `2I` consists of 120 unit quaternions with coordinates in `ℚ(√5)`.
2. It contains the binary tetrahedral group `2T` and hence `Q₈`. Its quotient by `{±1}` is `A₅`.
3. The icosian ring has rank eight over the integers. The quadratic field supplies two rational coordinates for each quaternion coordinate.
4. An appropriate rational quadratic form and normalization identify its lattice with `E₈`. A proof via lattice classification must establish positive definiteness, evenness, rank eight and unimodularity.

None of the inclusions specifies which group or lattice describes the detector.

**Finite calculation.** Start directly from the `E₈` Cartan matrix. The check therefore concerns the target matrix. To certify an icosian basis one would also have to construct the basis and compute its Gram matrix.

`D0-ICOSIAN-E8-GRAM-001` uses `vp_icosian_e8_gram_finite.py` and [IcosianE8GramFinite](../03_FORMALIZATION/D0/Claims/IcosianE8GramFinite.lean). Symmetry and even diagonal give an even form. Determinant one gives full rank and unimodularity. The `A₈` matrix also has diagonal two but determinant nine.

**External comparison [^b02-41].** [Wilson's construction of the Leech lattice](https://www.sciencedirect.com/science/article/pii/S0021869309001458) uses integral octonions. The two constructions can be displayed separately,
```math
\text{icosians}\longrightarrow E_8,\qquad \text{integral octonions and additional constraints}\longrightarrow\Lambda_{24}.
```
The second construction requires extra structure beyond the quaternion subgroup inclusions.

### 02.18.3 The dimension-8 forcing network [synthesis]

The number eight plays several roles. Each occurrence answers a different question.

| Object | Quantity equal to eight |
|---|---|
| Signed roles and $Q_8$ | The cardinality of each set. The group law requires the hypotheses of §02.18.1. |
| $E_8$ lattice | Rank over the integers |
| Vector representation of $\mathrm{Spin}(8)$ | Dimension of the representation |

- **Integer doubles.** Begin with $\mathbb Z$ and double by the product of Book 04 §04.8. The rank
  after $k$ steps is $2^k$. Define $q$ by squaring at level zero and adding the two squares at each double.
  The [integer theorem](../03_FORMALIZATION/D0/Algebra/D0InternalDimensionSelector.lean) proves $q(xy)=q(x)q(y)$ for all octonion coordinates by polynomial expansion. It holds at earlier stages by $x\mapsto(x,0)$.
  Since $q(x)>0$ away from zero, no such stage has zero divisors. At rank 16 the nonzero factors $e_1+e_{10}$ and $e_4-e_{15}$ multiply to zero. The same inclusion preserves that pair at every later stage.
  Thus norm composition and absence of zero divisors both select precisely ranks $1,2,4,8$ **in this tower**. At
  rank eight, $(e_1e_2)e_4\ne e_1(e_2e_4)$ rules out a faithful multiplicative map into any associative matrix algebra.
- **Real algebras.** The [global classification](../03_FORMALIZATION/D0/Algebra/HurwitzLocalBoundary.lean) for arbitrary unital bilinear products preserving the
  Euclidean norm is external. The [phase comparison](../03_FORMALIZATION/D0/NumberTheory/EXTERNAL_BACKGROUND_HURWITZ_MINIMAX.md) in §02.32 concerns continued fractions.
- **Periodicity.** Real Clifford algebras are eight-periodic up to matrix factors. Real K-theory has period eight and complex K-theory period two.
- **Quaternion subgroups.** The orders in §02.18.2 are 8, 24 and 120.
- **Lattices.** Classification of positive definite even unimodular lattices of rank eight is used externally (`ASSUMP-MORDELL-E8`).
- **Triality.** Permuting the three outer nodes of the `D₄` diagram exchanges the vector and two half-spin representations of `Spin(8)`.

The finite checks in `D0-DIM8-NETWORK-001`
([DimensionEightNetwork](../03_FORMALIZATION/D0/Synthesis/DimensionEightNetwork.lean), `vp_dim8_network.py`) include `8=2·4`, the tower
indices `3,5,15`, the `E₈` Gram test, the three
legs of a given `D₄` diagram and `3!=6`. These
checks use the displayed numbers. They do not
prove periodicity, classification or triality.

**Limits of the comparison**

1. Three representations count representation types. Relating
  these to fermion generations requires an explicit physical map.
2. The proposed ratio `C_max=3/8` uses rank and signed-label count
  (`D0-COMPACTNESS-DEF-FORCING-001`). It has a separate physical interpretation.
3. The Leech lattice has rank 24. It cannot be identified by dimension with a 30-dimensional kernel.

The icosian construction uses the field `ℚ(√5)`. It illustrates how a degree-two
field and four quaternion coordinates give eight rational coordinates.

### 02.18.4 The zone matrix `M` and its active spectrum

**Before normalization.** Let $C$ lift zone values to vertex functions, $n=(9,11,13)$ and $D_W=\operatorname{diag}(24,22,20)$.
Adjacency and degree satisfy $AC=CQ$, $DC=CD_W$. In zone order,
$$
Q=A_W=\mathbf1n^\top-\operatorname{diag}n=
\begin{pmatrix}0&11&13\\9&0&13\\9&11&0\end{pmatrix},\qquad
M=D_W^{-1}Q=\begin{pmatrix}0&11/24&13/24\\9/22&0&13/22\\9/20&11/20&0\end{pmatrix}.
$$
For $Q$ the cubic $x^3-359x-2574$ has no root modulo 5. Monicity excludes rational roots.
Each real root gives a nonzero eigenvector with entries $1/(n_i+x)$ (`D0-TRANSPORT-CLOSED-FORM-001`).
A single root generates a degree-three field, which cannot contain $\varphi$ (`D0-TRANSPORT-FIELD-NO-GOLDEN-001`).

**How many parameters survive?** Permutations within each zone leave a free $3\times3$ block on the zone constants
and a scalar on each of the three zero-sum spaces (`D0-EQUIVARIANT-MATRIX-STRUCTURE-001`).
Commuting with adjacency also requires the first block to commute with $Q$.
Since $e_0,Qe_0,Q^2e_0$ span, this block is uniquely $aI+bQ+cQ^2$. The dimension drops from 12 to 6
([Lean](../03_FORMALIZATION/D0/Spectral/JointCommutant.lean), `D0-SCENE-JOINT-COMMUTANT-SIX-001`).

**After normalization.** $M$ has unit row sums and polynomial $(x-1)(x^2+x+39/160)$. The eigenvalues are
$1,-1/2\pm\sqrt{10}/40$ (`D0-LAPLACIAN-SPECTRUM-FIX-001`, `vp_laplacian_3x3_correct.py`).
For $I-M$ the nonzero roots satisfy $(40x-60)^2=10$ (`D0-SYMMETRIC-FUNCTION-ACTIVE-SPECTRUM-001`).
The degrees recover the zones. The stationary weights $\pi=(216,242,260)$ satisfy $\pi_iM_{ij}=n_i n_j$
for $i\ne j$, and $(I-D^{-1}A)C=C(I-M)$ (`D0-SCENE-NORMALIZED-QUOTIENT-DESCENT-001`).

**Two active modes.** Set

$$
T_2=\begin{pmatrix}3/2&1/16\\1/10&3/2\end{pmatrix},
\qquad X=\begin{pmatrix}-132&55\\-24&-120\\132&66\end{pmatrix}.
$$

With $Y$ from [activeRetraction](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean), direct multiplication gives

$$
\begin{aligned}
(I-M)X&=XT_2,& YX&=I_2,& XT_2Y&=I-M,\\
XY&=P_{\mathrm{act}}=I-\frac{\mathbf1\pi}{718}
=I-\frac{160M^2+160M+39I}{359}.
\end{aligned}
$$

Hence $\operatorname{im}X=\ker\pi$ and $Y(I-M)X=T_2$. This is conjugacy on the degree-weighted subspace
(`D0-PHASON-ACTIVE-SCENE-CONJUGACY-001`). Replacing $X,Y$ by $2X,Y/2$ preserves
all five identities. Book 08 still needs dynamics for pressure and redshift.

**Keeping the previous vertex.** There are $m=359$ edges and $n=33$ vertices.
On the $2m$ directed edges let $J$ reverse each orientation, and let $S,T$ sum
over tails and heads. Then $SJ=T$, $ST^\top=A$ and $TT^\top=D$. Give a reversal
weight $t$ and every other permitted continuation weight one. With $h=1-t$, put

$$
B_t=T^\top S-hJ,\qquad
\Phi=\begin{pmatrix}S\\ T\end{pmatrix},\qquad
H_t=\begin{pmatrix}A&-hI\\D-hI&0\end{pmatrix}.
$$

Multiplying the two rows gives $\Phi B_t=H_t\Phi$. A calculation on the whole space gives

$$
\det(I-uB_t)=(1-h^2u^2)^{m-n}
 \det\!\left(I-uA+h u^2(D-hI)\right).
$$

**Proof.** Put $r=hu$ and $f=1-r^2$. The second factor on the left has determinant
$\det(I-uB_t)$ by eliminating its bottom right identity block. Multiply as shown.

$$
\begin{pmatrix}I&0\\-S(I-rJ)&fI\end{pmatrix}
\begin{pmatrix}I+rJ&uT^\top\\ S&I\end{pmatrix}
=\begin{pmatrix}I+rJ&uT^\top\\0&fI-u(A-rD)\end{pmatrix}.
$$

Each reversal pair contributes $f$ to $\det(I+rJ)$. Cancel $f^n$ in the polynomial identity before evaluation, so the result
includes $r=\pm1$. See [bartholdi](../03_FORMALIZATION/D0/Integration/V15/Feshbach.lean) (`D0-SCENE-BARTHOLDI-TYPED-001`).

**Why the kernel has one extra dimension.** The two restrictions of $\Phi$ to the
$J=\pm1$ subspaces reduce to unsigned and signed incidence. In the unsigned case a left
null vector must change sign across each edge, so a triangle forces zero throughout
the connected graph. In the signed case only constants remain. The ranks are $33,32$.

Consequently $\ker\Phi$ splits into $326$ symmetric and $327$ antisymmetric dimensions. There $B_t=-hJ$. The kernel
determinant is $f^{326}(1-hu)$. The missing line in the vertex pair is tested by $(\mathbf1^\top,-\mathbf1^\top)$,
a left eigenvector of $H_t$ with eigenvalue $h$. It contributes exactly the same extra factor. The
[endpoint check](../04_CERTIFICATES/vp_xi_operator_family.py) verifies both counts (`D0-XI-OPERATOR-FAMILY-001`).

**What the weight changes.** At $t=0$ immediate return is forbidden. At $t=1$ the
determinant reduces to $\det(I-uA)$. At $t=\varphi^{-1}$ one has $h=t^2$. The
[finite check](../04_CERTIFICATES/vp_scene_bartholdi_typed.py) compares all coefficients of the six
edge types with the three-zone determinant for free $t$. This identity cannot choose the weight.

## 02.19 What the proposed exponents count

These counts are exact under the stated rules. Each physical use needs a reason why the rule applies to the measured operation.

### 02.19.1 Electroweak depth `35`

For a full support plus a rank-three term sharing one unit direction, the combined dimension is

$$
35=|V|+\operatorname{Rank}-1=33+3-1.
$$

The calculation assumes a one-dimensional overlap. Compare three different counts.

- `33` counts the support alone.
- `36=33+3` counts the dimensions before removing the overlap.
- `30=33−3` is the nullity of the adjacency operator.

To use `35` as a radial exponent one must exhibit that overlap in the gate.

### 02.19.2 Weak-unlock depth `19` and action section `38`

Let

$$
\gamma={|V|-\operatorname{Rank}\over \operatorname{Rank}}={33-3\over 3}=10.
$$

The proposed one-way rule counts two passes per unit of `γ` and removes one stop,

$$
N_{unlock}=2\gamma-1=19.
$$

Doubling for the complete forward and return cycle gives

$$
N_{act}=2N_{unlock}=38.
$$

The coefficient `38` is dimensionless. Converting to MeV with the electron mass introduces a calibration.

### 02.19.3 Gravity line-depth `99`

The number of ordered pairs from the first zone to the second is

$$
D_L=V_9V_{11}=9\cdot 11=99.
$$

Compare related quantities.

- `9+11` counts available endpoints.
- `33` counts all vertices.
- Rank and nullity measure the image and kernel of the adjacency map.

Book 07 must supply the relation between this pair count and the exponent of a length scale.

### 02.19.4 Electromagnetic residual exponent

The residual exponent in the electromagnetic normalization is

$$
{5\over 8}+{\delta_0\over384},
\qquad
{5\over8}={|ABCD|+1\over |\Omega_8|},
\qquad
{1\over384}={1\over |\Omega_8|\,|ABCD|\,\dim\mathfrak g_{light}}.
$$

Here `|ABCD|=4`, `|Ω8|=8`, and

$$
\dim\mathfrak g_{light}=\dim SU(3)+\dim SU(2)+\dim U(1)=8+3+1=12.
$$

These counts reproduce §02.13.6. The 12 parameters in §02.18.4 have a different decomposition, $9+1+1+1$, and adjacency reduces that number to six. Neither count specifies a duration or price per crossing (`D0-TRANSPORT-FORK-ENDGAME-001`).

### 02.19B Topological stratification of forces (the 0-1-2 skeleton)

The clique complex of `K(9,11,13)` has vertices, edges and triangles [^b02-43]. It has no four-clique because two of any four vertices belong to the same zone.

**Proposal 02.19B [^b02-44] [^b02-42].** To define three traces, first supply a graded operator or a separate map from each cochain space to the space on which the feedback operator acts.

1. The 33-dimensional vertex space can support a scalar density. Its trace alone gives no law relating the density to `G_N`.
2. The 359-dimensional edge space supports transport. A phase assignment and its coupling to a probe require extra data.
3. The 1287-dimensional face space supports fluxes. The four-state commutator in §02.9A has no built-in face index.

Orthogonality of degrees in a direct sum is compatible with nonzero maps between them. For example, the boundary of an oriented edge is the difference of its endpoints. The rank three and nullity thirty above describe adjacency. The boundary from edges to vertices has rank 32 for this connected graph.

To obtain a force law one must vary the actual action. Counts and traces on the three chain spaces alone leave that problem open.

### 02.19C Electroweak from quaternions and gravity from Hurwitz archive pressure

Consider the following proposed interpretations of the finite labels and counts [^b02-45].

**Electroweak candidates [^b02-46].** Two familiar groups arise under explicit assumptions.

- The group of all unit quaternions is `Sp(1)≅SU(2)`. The purely imaginary unit quaternions form a sphere and fail closure since `i²=−1`. The finite subgroup `Q₈` does not select a continuous action.
- Unit complex phases form `U(1)`. A finite edge count alone specifies neither phases nor their holonomy.

If these actions commute and are independent, their direct product has Lie algebra of dimension four. The colour algebra `su(3)` adds eight. Shared central elements can matter to the global group.

Classifying division algebras requires a division law, a norm and the appropriate associativity hypotheses. A finite detector has not yet been shown to carry those structures or the required representations.

**Gravity proposal [^b02-47].** The 24 Hurwitz units form a finite set. Its permutation group is finite, so counting those units cannot produce a fourteen-dimensional continuous automorphism group. The equality `38=24+14` supplies no variation of archive pressure. Derive that variation from the same operation as the price in Book 03.

Keep this proposal separate from the conditional counts in §02.19.2.
## 02.20 Convex-response coupling theorem

### 02.20.1 Finite response coupling

Give `X_N` and `Y_N` finite laws and a common test space. Seek a stochastic kernel `K_N(y|x)` taking the first law to the second. Require the specified order

```math
X_N \preceq_{D0,cx} Y_N,
```

meaning

```math
\mathbb E\,\Phi_N(X_N) \le \mathbb E\,\Phi_N(Y_N)
\quad
\forall\Phi_N\in Test_{D0}(N),
```

and require one of the following conditional identities on positive-mass inputs,

```math
\mathbb E_{K_N}[\mathcal R_N(Y_N)\mid X_N]
=
\mathcal R_N(X_N)
```

or

```math
\mathbb E_{K_N}[\mathcal R_N(Y_N)\mid X_N]
=
\pi_{loss}\mathcal R_N(X_N).
```

If maximum conditional entropy is part of the protocol, take

```math
K_N^*\in\arg\max_{K_N} H(Y_N\mid X_N).
```

With fixed marginals, fixed response and fixed loss map, the feasible set is a closed convex subset of a finite product of simplices. If nonempty it is compact. Continuity gives existence, and strict concavity on rows of positive input mass gives uniqueness there.

### 02.20.2 Proof-cell role

A restricted family of tests need not imply existence of the required coupling. Exhibit one or prove feasibility separately. Additional gauge identifications must preserve the stated responses.

For an application give the kernel, the response tests it preserves and its domain of validity.

## 02.21 Maximum entropy on a finite response grid

Consider one row of a coupling on a finite scalar grid `{y_j}`. With a prescribed mean `r` and no additional marginal constraint maximize

```math
H(q)=-\sum_j q_j\log q_j
```

subject to

```math
q_j\ge 0,\qquad \sum_jq_j=1,\qquad \sum_jq_jy_j=r.
```

For `min y_j < r < max y_j` the Lagrange multiplier equations give

```math
q_j^*(r)=\frac{\exp(\theta(r)y_j)}{\sum_k\exp(\theta(r)y_k)},
```

The mean is the derivative of the log partition sum. Its derivative is the strictly positive variance, and its limits as `θ→±∞` are the two endpoints. Thus one value of `θ` realizes any interior mean. Strict concavity gives uniqueness.

At an endpoint use the uniform distribution over the indices attaining it. Outside the interval the problem is infeasible. If a target marginal is prescribed across rows, those rows must be solved jointly.

## 02.22 Applications to finite measurements

### 02.22.1 Theorem: finite positive-frame representation

A positive normalized linear functional on the full finite matrix algebra has a unique positive trace-one representative `W_N` by trace duality. In that setting

```math
B_N(E)=\operatorname{Tr}(E W_N).
```

A restricted set of effects may leave matrix entries undetermined. For example, diagonal projectors cannot see coherences. For a specified detector response with positive trace choose

```math
W_N=R_N/\operatorname{Tr}(R_N),\qquad R_N=D_N^\dagger D_N.
```

The resulting probabilities are

```math
P_N(a)=B_N(\Pi_a)=\frac{\operatorname{Tr}(\Pi_a R_N)}{\operatorname{Tr}(R_N)}.
```

[BornFinite](../03_FORMALIZATION/D0/Core/BornFinite.lean) addresses the normalization step. Fix a finite family $r_i\ge0$ with positive total $R$ and require response recovery

```math
p_iR=r_i,\qquad R=\sum_i r_i.
```

Dividing by $R$ and summing give $p_i=r_i/R$, $p_i\ge0$ and $\sum_i p_i=1$. The last equality is redundant as an input. This is the scope of `D0-QM-BORN-001` and `D0-QM-BORN-002`. For a record which already stores probabilities, the corresponding fields of `TwoOutcomeBorn` are assumptions.

Two positive-total families give the same probabilities exactly when $s_i=c r_i$ throughout, with $c=\sum_i s_i/R$. A single calibrated event $E$ with $r(E)>0$ recovers $R=r(E)/p(E)$. Its
unnormalized weight must be known on [this very history](../90_ARCHIVE/d0_strategy_2026_12_21/D0-prefix-2026-12-21.md#L1284-L1319). Rescaling the reference along with the signal defeats the test.

```text
D0.finite_born_readout_unique_on_finite_outcomes
D0.finite_born_no_alternative_readout
D0.finite_response_equal_weights_iff
```

[BornFiniteEffects](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean) applies the same argument to frames, coarse-grained outcomes and product responses. If two unequal positive responses are reported in
the ratio $(r_i/r_j)^e$ for a natural exponent $e$, recovery forces $e=1$. Equal channels cannot test this. Each conclusion assumes a response rule. A derivation of the physical response must come earlier.

### 02.22.2 Theorem: finite entropy/coupling macro bridge source

Start with the random variable assigned to the proposed operator

```math
\mathsf P_{archive}^{D0}=-\frac{\delta_0^8}{30}\Pi_N,
```

The coefficient alone cannot ensure centering. The law in `vp_archive_subgaussian_hst_admissibility.py` is uniform on the eight points $\pm e_i/5$ in four dimensions. Its covariance is $I/100$. [Book 06 §06.26](../01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0626-fluctuations-of-a-finite-archive-source) proves comparison with a contracted Gaussian and constructs the entropy maximizer. The physical map from the operator to this fixed law remains open.

### 02.22.3 Theorem: finite CHSH support

For Pauli matrices `X,Z` the usual optimal choice gives `B=√2(X⊗X+Z⊗Z)`. The triangle inequality bounds its norm by `2√2` and the state `(|00⟩+|11⟩)/√2` attains the bound. A physical comparison needs a preparation, measurement settings and separation protocol.

## 02.23 Testing a proposed count

A numerical check of a sensitive expression should identify

```text
operation -> count -> independent inputs -> controls -> consequence of failure.
```

For instance `306`, `38` and `99` count different objects (§§02.11 and 02.19). Changing the integer tests the sensitivity of the formula. To investigate uniqueness, vary the allowed construction that produced the count.

## 02.24 Atlas extension: electroweak depth 35

For the proposed one-dimensional overlap in §02.19.1,
$$
D_{EW}=|V|+\operatorname{rank}(A)-1=33+3-1=35.
$$
Defining `res(n)=n−D_EW` gives
$$
\mathrm{res}(34)=-1,
\qquad
\mathrm{res}(36)=+1.
$$
These residuals simply measure distance from the chosen count. The substantive question is whether an admissible operation could have a different overlap.

---

## 02.25 Scope of the numerical tests

The same distinction applies to the unlock count, the electromagnetic exponent, the two relaxation modes and the meson and baryon transfers. The strongest check varies the physical premise while keeping the preparation and permitted measurements fixed.

## 02.26 External sources

When using an external theorem give its hypotheses and show where the finite model satisfies them. Section 02.28 illustrates the distinction for measurement theory.

## 02.27 Finite cochain Ward/anomaly closure

Let `C_k` denote oriented chains of the clique complex of `K(9,11,13)`. Then

```math
C_0\xleftarrow{\partial_1}C_1\xleftarrow{\partial_2}C_2,
\qquad \partial_1\partial_2=0.
```

In `D0-GAUGE-MATTER-001` the generic pair stores compatibility. For the [tripartite boundary matrices](../03_FORMALIZATION/D0/Topology/GenericTripartiteFirstHomologyRing.lean), `boundary1R_boundary2R_zero` proves it over any commutative ring. An edge current of the form $\partial_2 f$ therefore has zero boundary. A physical Ward identity requires a derivation of this form for the actual current.

For a specified left-handed Weyl inventory check

```math
A_{33Y}=0,
A_{22Y}=0,
A_{YYY}=0,
A_{grav^2Y}=0.
```

In `D0-GAUGE-MATTER-002` the four sums vanish for the charges and multiplicities stated in Book 04. Omitting the charge $+1$ singlet changes the cubic and gravitational sums.

### Conditions for the gauge interpretation

Four different operations are involved.

**Scale change [^b02-48].** For a family of graph observables at consecutive levels write

```math
g(k):=\pi_{k+1\to k}\big(g(k+1)\big)+r_k,
```

Derive or bound the error `r_k` and give the projection and starting data. Without those inputs the equation can define a residual for arbitrary couplings.

**Local symmetry [^b02-49].** Permutations preserving every test form a subgroup of `S_N` on the `N` outgoing edges. Full symmetry requires invariance under every permutation. Passage to a continuous gauge action needs an explicit representation.

**Ward identity [^b02-50].** Reindexing a sum over paths by a bijection preserves it for arbitrary weights. Deriving a conserved current requires additional structure, such as invariance of an action under a differentiable family of local variations, with its boundary terms specified.

**Complex representation [^b02-51].** In a group algebra of reversible paths write

```math
\Big(\textstyle\sum a_\gamma\,\gamma\Big)^{\dagger}:=\sum a_\gamma^{*}\,\gamma^{-1},
```

Let the scalar involution be compatible with complex conjugation under the chosen embedding, and let `ρ` be a unitary character. The induced map `Π_ρ` then preserves multiplication and adjoints. For real coefficients in `ℚ(φ)` the compatible scalar involution is identity. The Galois exchange of `φ` and `ψ` does not implement complex conjugation. Setting `ψ=Π_ρ(A)` gives

```math
|\psi|^2=\Pi_\rho\big(AA^{\dagger}\big),
```

This is an identity in the chosen representation. Using it for probabilities still requires a response law and normalization.

### 02.27.1 Bounds at fixed resolution [^b02-52]

[LatticeHydroNoBlowup](../03_FORMALIZATION/D0/Dynamics/LatticeHydroNoBlowup.lean) proves the following bound for a finite matrix with entries bounded in magnitude by `B` and density at least `ρ_min>0` (`D0-HYDRO-NO-BLOWUP-KAPPA-001`).

$$
|\mathrm{spectralTracePower}(L,\rho,k)|
 \le |N|^{k+1}(B/\rho_{\min})^k,\qquad k\ge3.
$$

The second conclusion is nonemptiness of the inverse limit of the specified archive system. Neither conclusion provides a
velocity trajectory satisfying fluid equations. The bound can grow with the number of lattice sites and the inverse density floor.

Finite dimension alone permits finite-time divergence, as in `x′=x²` with `x(0)=1`. A fluid regularity argument needs evolution estimates that persist under refinement. No continuum regularity claim follows here.
## 02.28 Born/EPR assumption split

Finite normalization (§02.22.1) needs nonnegative responses with positive sum and the recovery equation $p_i\sum_j r_j=r_i$. Using a trace requires specified effects
and a detector representation. A single basis need not identify the state. The two states $(|0\rangle\pm|1\rangle)/\sqrt 2$ give the same probabilities in that basis.

[Busch](https://arxiv.org/abs/quant-ph/9909073) uses probability measures on effects, including the qubit case. [Masanes, Galley and Müller](https://arxiv.org/abs/1811.11060) use additional operational assumptions for the measurement postulates.

**Which real model?** [Renou et al.](https://arxiv.org/abs/2101.10873) test a real theory with specified composition and independent sources. [Barrios Hita et al.](https://arxiv.org/abs/2503.17307) change the composition rule. For two qubits put
$S(x)=(\Re x,\Im x)$, $T(A)=\begin{pmatrix}\Re A&-\Im A\\\Im A&\Re A\end{pmatrix}$. Embed the real and imaginary flags as $(|00\rangle-|11\rangle)/\sqrt2$ and $(|01\rangle+|10\rangle)/\sqrt2$, leaving the two base indices alone. Call this isometry $E$. Then

$$ (T(A)\otimes T(B))E=E T(A\otimes B),\qquad S(x)^T T(C) S(y)=\Re(x^\dagger C y). $$

The [finite check](../04_CERTIFICATES/vp_d0_composition_real_quotient.py) uses all 64 pairs of real basis elements of $M_2(\mathbb C)$ and the full real state basis
(`D0-COMPOSITION-REAL-QUOTIENT-EQUIVALENCE-001`). The shared subspace has real dimension eight. In $Q_8$, $i^2=-1$ is central while $i$ is not. This relation alone does not prescribe the physical composition map.

**Commutation and independence.** On $(|00\rangle+|11\rangle)/\sqrt2$, the two local $Z$ observables commute. Both means are zero and the mean of the product is one. A Bell comparison must specify the preparation, source assumptions and local measurements.

### A second example of a conditional result

The proposed finite analogue (D0-Hodge-class) uses compatible rational cohomology data. Its proposed realization uses rational combinations of subcomplexes respecting refinement [^b02-53].

The [formal statement](../03_FORMALIZATION/D0/Topology/HodgeAlgebraicRealization.lean) has a smaller domain. It supplies a selector on two labels,

1. `algebraic`
2. `nonAlgebraicIndex`

The field `algebraic_forced` supplies strict selection of the first label (`ASSUMP-HODGE-ALGEBRAIC-FORCING`). The uniqueness in `D0-HODGE-M1-REDUCTIO-001` follows from that field.
The model does not construct cycles or show that a given cohomology class admits such a representative.

In particular, stability under conjugation does not by itself determine Hodge type. A sum of conjugate classes of two different types can be fixed by conjugation.

The classical conjecture lies outside this two-label selector [^b02-54]. The lesson for the detector
calculation is the same. Identify which part of the result is already specified by the input.
## 02.29 Phase-unfolding and residue-branch theorem

For a tick `n↦n+1` and phase circumference `τ`, write `n=a+tq`. Relative to `a` the phase is `t(q−mτ)` modulo `τ`. Near a return this gives a slowly drifting branch for each residue class.

With the additional filter `gcd(a,q)=1` the number of visible branches is Euler's totient of `q`.

In particular

```math
d_{13}=φ_{Euler}(44)=20,
```

and, for the classical large-scale return `710≈113·2π`,

```math
φ_{Euler}(710)=280=|Ω_8|\cdot35.
```

The quotient `280/8=35` is an average. Interpreting it as a common count per signed sector requires a partition into equal fibres.

### Reflection in a spectral parameter

A finite spectrum permits several encodings. One has to specify which, if any, has the proposed reflection symmetry.

For example, on the nonzero spectrum of a finite self-adjoint `D` write `ζ_D(s)=Tr |D|^(−s)=Σ λ_n^(−s/2)` with `λ_n` the positive eigenvalues of `D²`.

**Reflection [^b02-55].** The equation $\sigma=1-\sigma$ has the unique solution $\sigma=1/2$. This is the content of
[CriticalAxisM1](../03_FORMALIZATION/D0/Spectral/CriticalAxisM1.lean) (`D0-RIEMANN-AXIS-M1-001`). The
application of the reflection to a spectrum is an additional premise (`ASSUMP-PACKAGING-REFLECTION-SYMMETRY`).

A spectral sum need not have this symmetry. For `D=[2]` the values at zero and one are 1 and 1/2. Even
a reflection-symmetric function can have distinct
zeros interchanged by reflection, as `s(1−s)` does.

Consequently the fixed point of the chosen reflection establishes neither a functional equation
nor the location of any zeros. The Riemann hypothesis is outside the finite calculation.
## 02.30 Phase-unfolding master chain

For comparison across scales write the registration and phase as

$$
U_\tau(n)=(n,n\bmod \tau)
$$

The phase difference after `q` ticks is small if `|q−mτ|` is small. To observe coherence for `t` returns one must control the accumulated drift `t|q−mτ|` at the stated resolution.

The terminal counts give the candidate

$$
q_T=|ABCD|\,|V_{11}|=4\cdot11=44,
\qquad
m_T=|ABCD|+\operatorname{rank}(A_K)=4+3=7
$$

with coprime branch count

$$
\varphi_E(44)=20=d_{13}.
$$

The count agrees with the terminal shell degree. First return requires a specified tolerance and a check of shorter times.

A second candidate is

$$
\begin{aligned} q_{EW}&=2(|ABCD|+1)(2|V|+|ABCD|+1)=710,\\
m_{EW}&=(|ABCD|+1)d_{13}+|V_{13}|=113.
\end{aligned}
$$

Since $710/113$ is a near-return for the Euclidean phase circumference, and

$$
\varphi_E(710)=280=|\Omega_8|\cdot 35,
$$

the same arithmetic gives the candidate electroweak depth under an equal-sector partition,

$$
D_{EW}=35.
$$

Each use needs a return criterion, a visibility filter and the map from residues to the measured sectors.

### Master-chain anchor: one $\kappa$-invariant, two passports

The general question is whether two readouts of a finite object measure the same invariant. A shared input is insufficient. An adjacency matrix, for example, has both a nullity and a trace.

The historical analogy [^b02-56] concerns two proposed records of rank. The finite result actually available here concerns the adjacency matrix of the scene.

[BSDRankNullityPassport](../03_FORMALIZATION/D0/Synthesis/BSDRankNullityPassport.lean) reuses the scene calculation
(`D0-BSD-RANK-PASSPORT-001`, `D0-KERNEL-ZONE-SPLIT-001`). The theorem records the vertex and
edge counts, three row patterns and a list of thirty within-zone differences in the kernel.

The dimension count is transparent. In a zone of size `n`, choose one base vertex. Subtract its basis vector from
each of the other `n−1` basis vectors. These differences are independent, and the three disjoint supports give

$$
(9-1)+(11-1)+(13-1)=30.
$$

The three constant-zone directions carry `A_W` of §02.18.4. Its determinant is `2·9·11·13`, so this block is invertible. Thus the scene adjacency has nullity thirty and rank three.

The analogy with analytic rank [^b02-57] supplies no identification of the two measurements. No conclusion
concerning the Birch–Swinnerton-Dyer conjecture or its further arithmetic factors [^b02-58] enters the derivation.

For the phase calculation, the useful quantities remain the specified counts and the drift accumulated during the observation window.
## 02.31 Φ as primitive positive-response capacity

To apply §02.9 to an evolution, identify the one-use weight `p` and the two-use weight `p²` and show that these are the complete outcomes at the first stop. Normalization gives

$$
p+p^2=1.
$$

Monotonicity for positive `p` gives

$$
p=\varphi^{-1},
\qquad
p^2=\varphi^{-2}.
$$

The distinguishability half-gap is

$$
\delta_0=\frac{p-p^2}{2}=\frac{1}{2\varphi^3}.
$$

An amplitude, its squared norm and a probability of two successive passes are different quantities. The model must specify which is being multiplied.

## 02.32 Hurwitz-rigid phase generator and non-resonant spatial unfolding

Book 01 §01.21 treats the irrational turn fraction `p²=φ⁻²`. Irrationality rules out exact periodic locking. Finite observation windows can still display near returns. A smoothing or averaging claim needs a bound for the chosen observable.

## 02.33 Forced return windows and non-post-hoc phase unfolding

For the assigned capacities of Book 01 §01.22, `lcm(4,11)=44` and `2·5·71=710`. The corresponding candidates `44/7` and `710/113` are close to `2π`. The Euclidean circumference and the irrational turn fraction in §02.32 are different inputs. Compare the same phase, units and tolerance when testing a proposed return.


## 02.34 Master Evolution and φ-quasicrystal proof spine

**Evolution.** [MasterEvolutionTheorem](../03_FORMALIZATION/D0/Dynamics/MasterEvolutionTheorem.lean)
combines the finite identities of `D0-MASTER-EVOLUTION-001`. For `T=[[0,1],[1,−1]]` they include

$$
T^2+T-I=0,\qquad
\operatorname{tr} T^n=(-1)^nL_n,\qquad
(\det T^n)^2=1.
$$

The heat moment `lucas_heat_moment_bridge` gives `L_{2m}` for the specified time-energy
operator. The detector result assumes a fixed detector and equal evolved states. In the
[phase model](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean) the quasicrystal
predicate combines nonperiodicity with finite return
arithmetic. `D0-QUASI-001` is a historical label.

**Hull and gaps.** The formal result linked to `D0-HULL-001` is
[KTheoryGapModule](../03_FORMALIZATION/D0/Claims/KTheoryGapModule.lean). It includes the frequency identity
`φ⁻¹+φ⁻²=1`. The finite spectrum test for `D0-KTHEORY-001` uses a Fibonacci approximant. A
hull, persistent gaps and the corresponding infinite system must be justified separately.

**Solenoid comparison.** [The finite test](../04_CERTIFICATES/vp_noncommutative_solenoid_gravity.py)
for `D0-SOLENOID-001` uses a cyclic shift `U` and a phase matrix `V` of size 16. Let `θ=φ⁻¹`
and `q=exp(2πiθ)`. The difference `UV−qVU` vanishes except at the wrap from the last row to the
first column, where it is `1−q¹⁶`. An exact finite
relation would require `q¹⁶=1` by determinants.

The matrix `D=U+U*+V+V*` gives a positive heat trace
for `D²`. For `D0-SOLENOID-GRAVITY-001` compare the
concrete transverse-traceless (TT) projector of §02.36
with this example. The test detects no eigenvalue one
of `D²` at the stated tolerance, whereas the projector
fixes a two-dimensional image. This numerical check
concerns unit normalization and the identity middle
operator only. A physical intertwiner remains open.

### Seven uses of a sign

The same two-valued arithmetic occurs in different constructions. To compare them, state the objects on which the signs act and the map that transports the action.

**Elementary data [^b02-59].** Some signs record the parity of a step. Others label a central subgroup or the two embeddings of a field. An isomorphism of abstract groups of order two is unique. It does not automatically identify their actions on states.

1. Field conjugation exchanges `φ` and `ψ`. It fixes their sum and product.
2. The error `ε_n=φⁿ−L_n=−ψⁿ` has sign `(−1)^{n+1}` [^b02-60].
3. The centre, commutator and Frattini subgroups of `Q₈` all equal `{±1}`.
4. A spin double cover has a two-element kernel. A physical use requires specifying rotations and their lift.
5. `Ω₈` includes a sign in its definition.
6. The toral matrix `T` has determinant `−1`.
7. The two real embeddings of `ℚ(√5)` account for a factor of two in the rational dimension
  of the quaternion construction.

**Identities joining these counts.** For the given matrix the comparison between the
signed Lucas trace, the determinant and the norm of the golden unit is explicit,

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

The [formal synthesis](../03_FORMALIZATION/D0/Synthesis/Z2SpinorCover.lean) also checks that a specified quaternion sign squares to one, a Boolean label has cardinality two and `8=2·4`. These checks leave the spin representation and physical orientation map to be supplied.

For example, to use the sign as an observable of a scene, exhibit an action on the relevant records and a test distinguishing its two outcomes. The top-homology calculation below shows why a natural candidate can fail.

**Top homology.** On the determinant line of `H₂(K(9,11,13),ℤ)`, the three permutation signs appear to powers `120,96,80`. All are
even. Thus every automorphism acts
by `+1` despite the top homology
having rank 960 (`D0-SCENE-TOP-HOMOLOGY-ORIENTATION-TRIVIAL-001`).

For `K(2,2,2)` a swap in one part acts by `−1`. This control shows that the trivial determinant depends on the sizes of the parts.

**Recovering the scene.** For a positive
complete tripartite graph `K(a,b,c)` take the
dimension, kernel dimension and second spectral moment of the top Hodge Laplacian,

$$
\begin{aligned}D&=\dim C_2=abc,\\
H&=\dim\ker\Delta_2=(a-1)(b-1)(c-1),\\
M_2&=\sum_\lambda\operatorname{mult}(\lambda)\lambda^2=D(a+b+c+6).
\end{aligned}
$$

Hence the spectral triple $(D,H,M_2)$ recovers

$$
T=D,\qquad V=M_2/D-6,\qquad E=T+V-1-H,
$$

and therefore the unordered roots of $x^3-Vx^2+Ex-T$.
At $(D,H,M_2)=(1287,960,50193)$ this polynomial is

$$
x^3-33x^2+359x-1287=(x-9)(x-11)(x-13).
$$

**One moment at the stated value.** Put $a\le b\le c$ temporarily and $d=a+b+c+6$.
From $abcd=50193$, all four numbers are odd. If $a=1$ then $bc(b+c)\equiv3\pmod 7$.
But $(b+c)^3-b^3-c^3$ would be $2$ modulo 7 and each of its three terms is $\pm1$.
Hence $a\ge3$.

If $d\le38$, then $a\le10$ and $4abc\le a(32-a)^2\le4854$, too small.
If $d\ge99$, then $abc\le507$, so $c\le56$. Now $a+b+c\ge93$ gives $b\ge19$,
contradicting $abc\le507$. The sole divisor of $50193$ in $[39,98]$ is $39$.
This gives $V=33$ and $T=1287$, which fix the unordered sizes by §01.8.
[Lean](../03_FORMALIZATION/D0/Synthesis/TopHodgeSpectralSceneReconstruction.lean) proves this
without a search bound as input (`D0-TOP-HODGE-SPECTRAL-SCENE-RECONSTRUCTION-001`).

**Generic inverse.** Equality of $(D,H,M_2)$ implies equality of the root multisets by the
[common cubic argument](../03_FORMALIZATION/D0/Combinatorics/TripartiteVieta.lean), including repeated roots
(`D0-TOP-HODGE-INVERSE-SPECTRAL-RIGIDITY-001`).
Dropping $H$ fails for $(2,6,6)$ and $(3,3,8)$, dropping $M_2$ for $(2,15,15)$ and $(3,3,50)$,
and dropping $D$ for $(3,17,22)$ and $(4,8,33)$.
Each pair agrees on the remaining coordinates.
No spectral coordinate singles out a labelling.

**From top Hodge data to normalized
transfer.** For the row-normalized quotient
`M` the characteristic polynomial computed from the three-zone matrix is

$$
\det(xI-(I-M))
 =x\left(x^2-3x+\frac{2VE}{VE-T}\right),
\qquad
VE-T=(a+b)(a+c)(b+c)>0.
$$

The active product $2VE/(VE-T)$ is $359/160$ here, equal to $\det T_2$ in §02.18.4
(`D0-TOP-HODGE-NORMALIZED-QUOTIENT-SPECTRUM-001`). The squared separation of the roots is
$(VE-9T)/(VE-T)$. The numerator $\sum_{\rm cyc}a(b-c)^2$ vanishes exactly at $a=b=c$.

On $(b-d,b,b+d)$ the numerator is $6bd^2$. Changing $(9,11,13)$ to $(10,11,12)$
quarters it. The squared separation changes
from $1/40$ to $1/161$ because the degree
product changes as well. Choosing the embedding $X$ still needs coordinates.

For this scene the distinct degree fibres define
an indicator map `C` and averaging map `R` with
`RC=I`. The product `CR` averages within each
zone. The full random-walk Laplacian satisfies

$$
L_{\rm full}=(I-CR)+C\,L_{\rm quot}\,R.
$$

The stationary and active subspaces of the
quotient give the block decomposition

$$
\mathbb Q^{33}=A_{30}\oplus S_1\oplus D_2,\qquad
L_{\rm full}\simeq I_{30}\oplus0\oplus T_{S_{DE}},
$$

with projector traces `30,1,2`. See
`D0-INTRINSIC-QUOTIENT-RECONSTRUCTION-001`
and `D0-AUTOMORPHISM-HODGE-SDE-DECOMPOSITION-001`.
This is a finite rational decomposition. Generation
labels and continuum dynamics
require additional input.

**Products.** Write `d_a=b+c, d_b=a+c, d_c=a+b`
and `S=ad_a+bd_b+cd_c=2E`. With
`δ=e₂(I−M)` the high part of the product
of positive top Hodge eigenvalues is

$$
K_{\rm high}
 =(a+b+c)d_a^{a-1}d_b^{b-1}d_c^{c-1}
 =\delta\,\frac{d_a^a d_b^b d_c^c}{S}.
$$

The remaining factor is `K_low=a^((b−1)(c−1)) b^((a−1)(c−1)) c^((a−1)(b−1))`. Thus

$$
\operatorname{pdet}^{+}(\Delta_2)
 =K_{\rm low}\,\delta\,\frac{d_a^a d_b^b d_c^c}{S}
$$

by `D0-TOP-HODGE-KIRCHHOFF-STATIONARY-BRIDGE-001`. The identity

$$
e_2(L)=((\operatorname{tr}L)^2-\operatorname{tr}(L^2))/2
$$

shows the basis independence of `δ`. The
[cofactor calculation](../03_FORMALIZATION/D0/Synthesis/CompleteTripartiteMatrixTreeBridge.lean) gives `det L̂=K_high`
for the reduced graph Laplacian (`D0-COMPLETE-TRIPARTITE-LAPLACIAN-COFACTOR-BRIDGE-001`).
Counting spanning trees requires the separate matrix-tree theorem.
## 02.34a Operator recognition without a preselected tripartite class

Which readings determine the graph in [Book 01 §01.20](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#orbital-rigidity-for-a-fixed-partition)? Fix a finite simple undirected graph. Write $n,E,T$ for its numbers of vertices, edges and unordered triangles. A two-step walk records an **ordered** triple of sites. Put

$$
D=2E,\qquad W=\sum_v d_v^2,\qquad U=W-D,\qquad C=6T.
$$

There are $D$ immediate returns. Thus $U$ counts walks without them. The readings below belong to a single graph. Repeating a walk adds no evidence to a lower bound on the number of distinct walks.
Computing the counts on a graph already built with the target sizes checks consistency only.

### What can the holder distinguish?

First suppose two sites are joined exactly when their rows of permitted answers differ. In the [verification kernel](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean), `representedComparison_iff` gives this rule for a verified comparison on the complete future profiles. [VerifiedScene](../03_FORMALIZATION/D0/Synthesis/VerifiedScene.lean) applies it to the sampled sites. It derives all three part sizes, $n=33$ and $E=359$ from **exactly 1287 triangles** and either reading below.

| Independently established reading | Sufficient range | Closest alternatives on the left and right |
|---|---|---|
| Edges | $330\le E\le362$ | 329 and 363 |
| Two-step walks, every nonreturn counted once, any subset of returns included | $14719\le R\le16565$ | 14718 and 16566 |

In the second row one only needs $W\ge14719$ and $U\le16565$. Since $U\le R\le W$, either return convention in [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#060-active-timeevolution-sector-law) works. These intervals isolate the only possible graph. An exact count of 330 edges would contradict the assumptions, since the conclusion also fixes the exact count at 359.

**Proof.** Sort the positive row multiplicities. Adding a new class of size $k$ sends $(n,E,T)$ to $(n+k,E+nk,T+Ek)$, since each new triangle uses an old edge. For a next size at least $a$, two more classes would cost at least $a(2E+na)$ triangles. If this exceeds the remaining budget only the last size needs checking. The first size satisfies $a^3\le1287$. Lean proves that the finite test covers every sorted list. Running out of search depth makes the test fail.
The [independent enumeration](../04_CERTIFICATES/vp_spectral_scene_rigidity.py) gives 20 lists. The two closest alternatives to $(9,11,13)$ are $(3,5,6,19)$ and $(3,3,7,24)$ at the indicated endpoints. The first allows 14718 walks including all returns. The second already has 16566 without any. For the scene itself $14990\le R\le15708$. This test identifies the graph while leaving the actual rule for returns open.

### What if the observed edges are arbitrary?

[WalkSceneRecognition](../03_FORMALIZATION/D0/Synthesis/WalkSceneRecognition.lean) proves a different reading of `D0-DENSE-OPERATOR-SCENE-RIGIDITY-001`. No profile, partition or rank bound is assumed. On the original graph, the following one-sided bounds force $K(9,11,13)$ up to relabelling.

$$
n\le33,\qquad T\le1287,\qquad (W\ge15691\ \text{or}\ U\ge14973).
$$

**Count the failures.** Let $B$ count unordered triples spanning exactly one edge. For each edge $xy$ there are $n-d_x-d_y+|N(x)\cap N(y)|$ sites meeting neither endpoint. Hence

$$
 B=nE-W+3T.
$$

A full comparison has $B=0$, so $W=nE+3T$. In the general case we first show $E\le359$.

1. At each vertex put $r=d_v$, $s=n-r$, and let $a_v$ count missing edges across its neighbourhood cut. Each bad triple contributes at its two adjacent sites, so $\sum a_v=2B$. If $E\ge360$, summing $2(r-22)^2+(r-22)+a_v$ gives $(n-87)2E+946n+6T\le60$. All terms are nonnegative and $n<33$ would give a negative sum. Some vertex has cost at most one. Thus $r=21,a_v=0$ or $r=22,a_v\le1$.
2. Write $a=a_v$ and $b$ for the internal edge count on the $s$ side. Internal edges on the two sides produce at least $s(E-rs+a-b)+rb-a(r-1+b)$ triangles with one vertex across. Indeed each missing crossing spoils at most $r-1$ internal edges on one side and at most $b$ on the other. In the first case this gives at least 1296 triangles. The second gives at least 1288. Both contradict the bound.
3. With $E\le359$, the identity for $B\ge0$ and either walk bound give $n=33,E=359,W\le15708,B\le17$. For example $U=(n-2)E+3T-B$. A drop to 358 edges allows at most 14959 nonreturns.
4. In a set of $m$ sites connected by **missing** edges, any original edge forces at least $m-2$ bad triples. Start with the first three sites of a shortest missing-edge path between adjacent sites. Grow along missing edges. A new site missing every old site gives a triple with an old edge. Otherwise, somewhere along a missing-edge path its adjacency changes, giving a new bad triple there.
5. Each component of the complement that contains no original edge has size at most 13. Indeed $\sum_v(d_v-21)(d_v-22)\le80$, whereas 14 such sites would each contribute at least six. With just one component step 4 exceeds the budget. With two, either both contain edges and cost at least 29 triples, or the larger has size at least 20 and costs at least 18. Thus there are at least three components.
6. Group whole components into three nonempty sets. All crossings are present. A set of size $k\le8$ contributes at least $k(12-k)(11-k)>80$ to the same sum. Also $\sum_v(d_v-20)(d_v-21)\le130$ excludes two sets of sizes 9 and 9 or 9 and 10. All parts therefore have sizes between 9 and 13. Among such triples summing to 33, the crossings alone need at least 359 edges, with equality only at $(9,11,13)$. No internal edge remains.

**Sharp loss.** At most 17 missing ordered walks are harmless under either convention. Removing one edge between the two small parts of $K(10,10,13)$ gives $E=359,T=1287,W=15690,U=14972$. One further loss admits this rival. Appending an isolated vertex to the scene tests the size bound. The balanced graph $K(11,11,11)$ tests the triangle bound.

### When rank is available

For a symmetric zero-one matrix $A$ over $\mathbb Q$ with zero diagonal, [DenseOperatorSceneRigidity](../03_FORMALIZATION/D0/Synthesis/DenseOperatorSceneRigidity.lean) uses $n=33$, $\operatorname{rank}A\le3$ and $\operatorname{tr}(A^2)=718$. The 359 edges force a triangle. Its three columns determine every active row. Binary entries and zero diagonal force each active vertex to miss exactly one anchor. A support of at most 32 sites could have at most 341 edges. The three fibres therefore cover all sites, and the vertex and edge counts determine their sizes.
The rank step is a special case of [Akbari, Cameron and Khosrovshahi, Corollary 8](https://webspace.maths.qmul.ac.uk/p.j.cameron/preprints/ranksign.pdf). The Lean proof also gives the graph isomorphism and $\operatorname{tr}(A^3)=7722$. It uses no `ASSUMP-SMITH-ONE-POSITIVE`. The replay checks all 33,867 simple graphs on one to six labelled vertices. Deleting one edge between the 12-parts of $K(12,12,9)$ preserves both traces while giving rank five.

**Reproduction.** Run the following in the repository. The second command reads a square binary adjacency matrix in JSON. On rejection of a profile interpretation, `witness` gives the endpoints of an edge and a third site adjacent to neither, indexed from zero.

```sh
python3 -B 04_CERTIFICATES/vp_spectral_scene_rigidity.py --walks 14719 16565
python3 -B 04_CERTIFICATES/vp_spectral_scene_rigidity.py --matrix graph.json
```

## 02.34b Scene selection from comparison statistics without rank bounds

**Capacity.** Let $N$ vary over sums of positive integer sizes. Require $P_2=\sum(n_i/N)^2=371/1089$. Since this fraction is reduced, $33^2\mid N^2$, so $33\mid N$. At 33 the 17 possible partitions have the following unique minimum up to order (`D0-SCENE-FREE-PARTITION-SELECTOR-001`, Book 01 §01.8.2).
$$
\min_{\sum n_i=33, \sum n_i^2=371} \sum_{i} n_i^3 = 4257\quad\Longrightarrow\quad (n_1, n_2, n_3) = (9, 11, 13).
$$
The next cube sum is 4617 for $(1,8,9,15)$, or 4797 if each part is at least two. Joining different labels gives $K(9,11,13)$. Uniform replication preserves all label probabilities. Even a primitive partition at 231 can lower $P_3$ (`D0-NATIVE-SIZE-COMPOSITIONAL-LIMIT-NOGO-001`).

**Global comparison.** Set $r=P_3/P_2^2\ge1$ by Cauchy. For the pair estimator in Book 01, $\rho_L=[2(718/371)+4(L-2)(r-1)]/[L(L-1)]$ (`D0-COMPOSITIONAL-U-STATISTICS-VARIANCE-001`). For $L\ge3$ this is increasing in $r$. The triple gives $r=140481/137641$ and $0\le\rho_L\le\rho_3=90686/137641<1$, since $\rho_L=(510036/L+11360)/(137641(L-1))$ decreases for $L>1$. Thus $\log 33+\lambda\log(1+\rho_L)<\log66$ for $0<\lambda\le1$. Every larger eligible $N$ costs at least $\log66$. For $L=2$ all 17 tie. [`finite_cost_selector`](../03_FORMALIZATION/D0/Synthesis/ZoneCountCompleteness.lean) proves the strict comparison for real $L\ge3$ by the bound $\rho_L<1$ (`D0-FINITE-COST-COMPOSITIONAL-SELECTOR-001`). Deriving this criterion from a physical history remains open.

## 02.34c Covariant active-archive channels, memory dimension 31 and degree preservation

Let $P$ project onto the three zone constants and $Q=I-P$. Every operator commuting with $G=S_9\times S_{11}\times S_{13}$ preserves $PH$ and, by the adjoint argument, $QH$. The three distinct degrees distinguish the zone lines in $PH$.

**Memory.** One forward channel and full copies of all three archive sectors require $1+8+10+12=31$ dimensions (`D0-COVARIANT-ARCHIVE-CHANNEL-CLASSIFICATION-001`). This count assumes participation of every sector. Exact comparison needs orthogonal record supports (`D0-VERIFIABLE-REGISTRATION-ORTHOGONALITY-001`). The count alone gives no projective measurement.

**Trace on the scene tower.** In Book 01 §01.8.4, $\mathcal A_k=\operatorname{End}_G(H^{\otimes k})$ has dimension $a_k=|G|^{-1}\sum_g f(g)^{2k}$, where $f$ counts fixed vertices and $a_0=1$ (`D0-COMPOSITIONAL-SCENE-ALGEBRA-TOWER-001`). Embed $X\mapsto X\otimes I$. For an irreducible character $\chi$ at level $n>k$, inserting its central projector gives the normalized block trace of $X$ as $\sum_g\overline{\chi(g)}\operatorname{Tr}(XU_k(g)) f(g)^{n-k}/\sum_g\overline{\chi(g)} f(g)^n$, where $U_k$ is the tensor action.

Only the identity fixes 33 vertices. Every other element fixes at most 31. The ratios therefore tend uniformly over the finitely many blocks to $\operatorname{Tr}(X)/33^k$. Every trace restricts to a convex combination of block traces. The compatible normalized traces thus give the unique tracial state.

**Choice of scale.** In the Hilbert completion for this trace, give $\mathcal A_k\ominus\mathcal A_{k-1}$ eigenvalue $b^k$ for $b>1$ and the constants eigenvalue zero. Each finite-level left multiplication preserves all later differences, so its commutator is supported on a finite level. Multiplicities $a_k-a_{k-1}$ give compact resolvent and, with $x=b^{-s}$, the reduced zeta function $|G|^{-1}\sum_g (f(g)^2-1)x/(1-f(g)^2 x)$. Summing first for $33^2|x|<1$ gives meromorphic continuation. The unique leading term puts the convergence boundary at $2\log(33)/\log b$. The choice of $b$ is additional input.

## 02.34d Centred-triple calculus: the excess-collision identity and the toral reading of $P_2$

For any centred triple $(m-\Delta, m, m+\Delta)$ with $N = 3m$ the elementary symmetric data are exact polynomials in $(m,\Delta)$:

$$
\begin{aligned}\sum_i n_i^2 &= 3m^2 + 2\Delta^2,\\
\sum_i n_i^2 - \frac{N^2}{3} &= 2\Delta^2,\\
m^3-\prod_i n_i&=m\Delta^2,\\
P_2&=\frac13+\frac{2\Delta^2}{9m^2}.\end{aligned}
$$

With `(m,Δ)=(11,2)`, the excess is `2Δ²=8=|Ω₈|` and the product defect is `mΔ²=44=q_T` (`D0-EXCESS-COLLISION-EQUALS-OMEGA8-001`). Thus

$$
P_2 = \frac13 + \frac{|\Omega_8|}{N^2} = \frac{371}{1089},\qquad
\operatorname{tr}A^2 = N^2 - \sum_i n_i^2 = 718,\qquad
\operatorname{tr}A^3 = 6\prod_i n_i = 7722 .
$$

**Inputs.** For `T=[[0,1],[1,−1]]` the group `Fix(T³)` has four elements and exponent two. The first return count above eight is `#Fix(T⁵)=11`, giving `q_T=4·11=44` (`D0-TORAL-ORIGIN-OF-QT-NONCIRCULAR-001`, `D0-TORAL-ORIGIN-OF-P2-001`). The capacity rule adds a distinct stop witness (`D0-M1-MINIMALITY-THRESHOLD-FORCING-001`). The two integral fixed-point conditions used in `D0-GLOBAL-RETURN-STERILITY-GOLDEN-FORCING-001` are stronger than transitivity modulo two. For `[[0,1],[1,t]]`, both `t=1` and `t=3` act transitively modulo two, yet the toral counts for powers one and two are `(1,1)` and `(3,9)` (`D0-TRANSITIVE-DEFECT-AND-COLLISION-UNIQUENESS-001`). Book 01 §01.22a compares this construction with the specified binary register (`D0-TWO-CHANNEL-SCENE-WELD-001`, `D0-STEP-TWO-AND-LINE-COUNT-NOGO-001`). The representation and orbit choices have their own hypotheses (`D0-M1-REPRESENTATION-UNIQUENESS-001`, `D0-THREE-ZONES-SEED-ORBIT-IDENTIFICATION-001`).

## 02.35 Theorem-spine owners: Born 2.0, Torus-Core13, and Galois balance

Read the following declarations with their
hypotheses. The finite evolution, tiling hull, gap
labels and proposed solenoid interpretation
have separate scopes, as explained in §02.34.

- [Finite Born 2.0 uniqueness](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean)
  assumes response recovery and positive total weight.
  - `D0.finite_effect_born_readout_unique`
  - `D0.finite_effect_born_no_hidden_response`
  - `D0.finite_tensor_born_readout_unique`
  - `D0.finite_power_readout_no_alternative`

- [Torus-Core13 Geometry Origin](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean) uses the specified shell radii. For the
  noncommuting operators used in the selector see
  [GenerationSelectorOrigin](../03_FORMALIZATION/D0/Matter/GenerationSelectorOrigin.lean).
  - `torus_geometry_forces_generation_selector_noncommute`
  - [CKMNontrivialFlavourAlgebra](../03_FORMALIZATION/D0/Matter/CKMNontrivialFlavourAlgebra.lean)
  - [MesonDefectTransferOrigin](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean)
  - [BornQuadraticOrigin](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean)

- [Toral automorphism and Galois balance](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean)
  uses the specified matrix. The last cancellation applies to even windows.
  - `trace_evolution_unfolds_d0_geometry`
  - `toral_volume_conservation_square`
  - `dark_sector_even_window_readout_zero`

## 02.36 Theorem spine for the matter, gauge, gravity and cosmology sectors

> **Excluded from Proof Spine (`TARGET-FIT-ONLY` / `ENCODING-STUB`):** The four Book 04 selector-encoding modules (`Book04ConcreteSelectors`, `Book04FullSupportSelectors`, `Book04CoefficientOrigin`, `CKMBasisOrigin`) are removed from active `Theorem Owners` and `Proof Spine`. They certify only that a pre-supplied score or hardcoded rational table attains its minimum at its designated target; deriving those physical scores and coefficients remains an open problem (tracked in [Book 05 §05.32](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0532-unified-stiffness-and-selector-open-problems-ledger)).

- **`TARGET-FIT-ONLY` — Concrete selector encodings.** [Book04ConcreteSelectors](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean) packages `chargedLeptonElectronTerminalClaim`, `electroweakDepth35Claim`, `protonReadout306Claim`, `neutronArchiveSiblingClaim` and `betaUnlockDepth19Claim` against hand-supplied scores. Not a theorem owner for physical selection.

- **`TARGET-FIT-ONLY` — CKM finite basis encoding.** [CKMBasisOrigin](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean) fixes two bases and scores `(0,1,2)` / `(1,0,2)` before testing uniqueness (`ckm_origin_candidate_matrix_unique`, `ckm_no_free_matrix_at_fixed_basis_origin`, `ckm_no_free_matrix_at_fixed_bases`, `D0.Matter.StrictSelectorCertificate`, `D0.Matter.book04_selector_claim_no_free_alternative`). Not a theorem owner for physical CKM mixing.

- **`TARGET-FIT-ONLY` — 02.36.3a Charged-lepton coefficient table.** [Book04CoefficientOrigin](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean) assigns scores `0,1,2` to three rows and fixes the external rational table in `ChargedLeptonCoefficientOrigin` (`charged_lepton_coefficient_table_forced`). Not a theorem owner for deriving the lepton coefficients.

- **02.36.3b Book 04 operator-boundary closure.**
  [Book04OperatorBoundary](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean) records limits on three proposed transfers.
  - `D0.Matter.book04_operator_boundaries_closed`
  - `nucleon_line_cannot_promote_full_baryon_multiplet`
  - `lower_hodge_400_cannot_promote_meson_masses`
  - `missing_scalar_projector_cannot_promote_higgs_yukawa_core`

- **02.36.6 SM-facing gauge decomposition.**
  [SMGaugeDecomposition](../03_FORMALIZATION/D0/Gauge/SMGaugeDecomposition.lean) checks a fixed factor and representation ledger.
  [AlbertSMProjection](../03_FORMALIZATION/D0/Gauge/AlbertSMProjection.lean) checks `12<52` and matches
  hypercharges (`D0-ALBERT-SM-GAUGE-DIMENSION-ALIGNMENT-001`).
  A subgroup embedding needs a map respecting the Lie bracket.

- [Finite weak-field quotient](../03_FORMALIZATION/D0/Geometry/FiniteSpin2.lean) uses a supplied
  transverse predicate in `FiniteWeakFieldQuotient`.
  Check the concrete four-role operator separately.
  - `finite_weak_field_quotient_yields_tt_representative`
  - `finite_conserved_stress_spin2_coupling_closed`
  - [FiniteSpin2WaveOperator](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean)
  projects before and after an input map `Lsym`.
  - `PiTT4_idempotent`
  - `WTT4_preserves_tt`
  - Supplying a projector or a Poisson response leaves the physical evolution map to be derived.
  - `D0.Geometry.finite_spin2_tt_carrier_closed`

- **02.37 Cosmology reproducibility split.**
  [SurveyReproducibilitySplit](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean) separates the following objects.
  - `InternalArchiveCosmologyObject`
  - `SurveyLikelihoodPassport`
  - A survey likelihood tests a specified model.

- **02.38 Tick-gauge and Lorentz-compatible cone invariant.** See
  [InternalConeSpeed](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean) and [TickGaugeLorentz](../03_FORMALIZATION/D0/Bridge/TickGaugeLorentz.lean).
  - `finite_causal_tick_section_cone_speed_eq_one`
  - `finite_lorentz_tick_gauge_no_euclidean_export`
  - `finite_lorentz_tick_rescaling_preserves_closure`

- **`TARGET-FIT-ONLY` — 02.39 Book 04 full-support selector encodings.** [Book04FullSupportSelectors](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean)
  minimizes the indicator function $1_{d \ne d_*}$ (zero at the supplied target, one elsewhere). Excluded from `Proof Spine` / `Theorem Owners` because the target itself is an external input.

- [Higgs scalar projector](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean) uses the designated gauge matrices.
  - `commutes_XZ_forces_scalar_matrix`
  - `nonzero_gauge_idempotent_eq_identity`
  - `rank1_scalar_projector_breaks_su2_gauge_compatibility`
  - `rank2_scalar_projector_exists`
  - `minimal_positive_scalar_projector_rank_two`
  - `minimal_positive_scalar_projector_unique`
  - `higgs_yukawa_core_promotion_valid`

- [Baryon symmetry](../03_FORMALIZATION/D0/Matter/PhasonStrainGenerations.lean)
  gives a symmetric tensor sector for the
  specified triplet (`D0-QUASI-002A`).
  - `phason_strain_generations_baryon_closure`

- The quasicrystal application (`D0-QUASI-002`) depends
  on the chosen inflation, strain and charge windows.
  - `quasi_generation_inflation_orbit`
  - `archive_phason_strain_em_dark_metric_visible`
  - `fractional_charge_window_weights`

- **Gravity.** [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md) distinguishes the pressure
  model, spin-2 projector, curvature truncation,
  spectral-action coefficient and Einstein equation. For
  the common execution and the
  remaining physical assumptions see
  [the closure contract, §7](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#7-одно-исполнение-от-первого-различия-до-уравнений).


## 02.40 Master bootstrap and discrete volume derivative

Define volume at stage `N` by the rank of the retained orthogonal projection,
$$
V_N := \operatorname{rank}(P_N)=\operatorname{Tr}(P_N).
$$
If the specified extension increases this rank by one, use the finite difference
$$
\partial_V A_N := A_{N+1}-A_N.
$$
To take a difference of operator-valued quantities also specify their identification on a common space.

Book 03 §03.25 proposes the stationarity condition
$$
\delta\left[
\beta^{-1}\log\operatorname{Tr}(e^{-\beta\Delta_N(V)})
-
\log\det(I-zP_NU_N^\dagger Q_NU_NP_N)
\right]=0.
$$
This functional places `β⁻¹` on the heat term alone. In §02.0, `β⁻¹ log Z_N` multiplies both terms by `β⁻¹`. A comparison must account for this relative weight and for all other work on the same clock.

## 02.41 Self-substrate trace identity and fractal tick

For $\psi\in P_N\mathcal H_N$, unitarity and orthogonality give

$$
\|\psi\|^2=\|P_NU_NP_N\psi\|^2+\|Q_NU_NP_N\psi\|^2.
$$

The feedback-return operator satisfies

$$
F_N=(Q_NU_NP_N)^\dagger(Q_NU_NP_N),
\qquad
\langle\psi,F_N\psi\rangle=\|Q_NU_NP_N\psi\|^2.
$$

### Fractal Tick Fixed Point

Set `p=φ⁻¹`. Suppose `Π_τ≤P_N` selects a clock subspace with the first compression below. The norm identity then gives the second, with `U_eff=P_NU_NP_N`,

$$
\Pi_\tau F_N\Pi_\tau=p^2\Pi_\tau,
\qquad
\Pi_\tau U_{\rm eff}^\dagger U_{\rm eff}\Pi_\tau=p\Pi_\tau.
$$

This uses `1−p²=p`. The first compression is an extra clock-sector assumption.

### Continuum from Fractal Tick

For positive amplitude samples with `A_{n+1}=A_n/φ`, the log difference is

$$
\Delta\log A=-\log\varphi
$$

Choosing an exponential interpolation and constant total `A+B` gives

$$
\frac{dA}{ds}=-(\log\varphi)A,
\qquad
\frac{dB}{ds}=(\log\varphi)A.
$$

Discrete samples alone do not determine the interpolation. Multiplying the exponential by any positive period-one function equal to one at zero leaves the samples unchanged.

**Uniqueness under a semigroup law.** Assume continuity on `s≥0`, `A(0)=A₀>0`, `A(1)=A₀/φ` and

$$
A(s+t) = \frac{A(s) A(t)}{A_0},
$$

Then `log(A(s)/A₀)` is continuous and additive. Its value on the rationals is `−s log φ` and continuity extends this to all `s≥0`. Hence `A(s)=A₀φ^{−s}`. This is a uniqueness statement about the interpolation.

### Quadratic Peel Theorem

The leakage weight of §02.3 is quadratic by construction,

$$
F_N=(Q_NU_NP_N)^\dagger(Q_NU_NP_N).
$$
To use the weight as a probability, specify the remaining outcomes and apply the normalization in §02.22.1.

## 02.42 Which difference detects a missing mode?

The [one-constant estimate](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#what-survives-small-errors) controls the nonconstant part of $q=e^{-2\Sigma}\lambda$ through a derivative. On a periodic $n^4$ grid put $h=1/n$ and use the unitary Fourier transform. Define a positive auxiliary norm by

$$
 \sigma(k)=4h^{-2}\sum_{\mu=0}^3\sin^2(\pi k_\mu/n),\qquad
 \|F\|_{-1,h}^2=\sum_{k\ne0}|\widehat F(k)|^2/\sigma(k).
$$

For the forward difference $D_\mu^+$ the symbol is $(e^{2\pi i k_\mu/n}-1)/h$. The sum of squared moduli is exactly $\sigma(k)$. Parseval therefore gives

$$
 \|D^+q\|_{-1,h}=\|q-\bar q\|_2 .
$$

For the centred difference the symbol is $i\sin(2\pi k_\mu/n)/h$. When $n$ is even, all choices with every component either $0$ or $n/2$ vanish. Removing the mean leaves [fifteen invisible modes](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#17-как-не-потерять-чередующуюся-ошибку). In particular $(-1)^{j_0+j_1+j_2+j_3}$ has zero mean and unit magnitude at every site. The [periodic calculation](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py) checks this failure at $n=4,8,16$.

An interior patch with a collar needs a boundary estimate or controlled smooth interpolants. To transfer the argument to actual records, compute the error in the discrete contracted Bianchi identity from the independent rows before using this norm. A geometrically small distance between records alone gives no bound on that error.

The [two-leg calculation](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return) uses centred differences for a different purpose. It estimates derivatives of smooth interpolants with a controlled error. No inverse inequality over arbitrary grid data is used. In particular the pure second difference has symbol $-4\sin^2(\pi k_\mu/n)/h^2$. Squaring the centred first difference instead would lose the alternating mode even on a single axis.

The [accepted proof for one family](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md) starts with the original signed comparisons. The volume-normalized sum of their bounds tends to zero on smooth probes. This step does not need a discrete Poincaré inequality for centred gradients.

## Apparatus — sources & open obligations

The GOLDEN references below identify the original formulations. Use the hypotheses in the revised sections and the [current evidence register](../02_REGISTRY/claims.csv) when citing a result.

[^b02-1]: forcing: GOLDEN DEF 15.1.1 / REM 15.1.2, BOOK-II-MECHANISM
[^b02-2]: forcing: GOLDEN THE 20.1.1, BOOK-V-MATHEMATICS; ⊥-proof
[^b02-3]: forcing: GOLDEN COR 20.1.2, BOOK-V-MATHEMATICS
[^b02-4]: forcing: GOLDEN DEF 2.1, Finite Holographic Self-Reading Principle
[^b02-5]: forcing: GOLDEN DEF 2.1
[^b02-6]: self-similarity of refinement; forcing: GOLDEN LEM 2.3.2.S1
[^b02-7]: algebraic closure of S1; forcing: GOLDEN §2.3.2
[^b02-8]: φ from additivity + homogeneity; forcing: GOLDEN THE 2.3.3
[^b02-9]: Q8 hamiltonian minimality; forcing: D0-Q8-DEDEKIND-MINIMALITY-001, Dedekind 1897
[^b02-10]: canonical unit split; forcing: GOLDEN THE 3.3.A
[^b02-11]: necessity of the factor 2; forcing: GOLDEN THE 80.1
[^b02-12]: forcing: D0-DIM-LADDER-COMPACT-001
[^b02-13]: forcing: GOLDEN §02.7A, "Holographic Self-Reading Principle"
[^b02-14]: forcing: GOLDEN §02.7A, item 1
[^b02-15]: forcing: GOLDEN §02.7A, item 2
[^b02-16]: forcing: GOLDEN §02.7A, item 3
[^b02-17]: forcing: GOLDEN §02.7A, item 4
[^b02-18]: The finite order witness is explicit. The physical capacity map remains open.
[^b02-19]: forcing: GOLDEN THE 2.9A, BOOK-02-MATHEMATICAL-PROOF-SPINE-AND-INVARIANT-CALCULUS; ⊥-proof
[^b02-20]: forcing: GOLDEN THE 10.1.8 / BOOK-IV; GOLDEN LEM 21.1.2 / BOOK-V
[^b02-21]: forcing: GOLDEN REM 21.3.3.Baire / BOOK-V; uniqueness theorem GOLDEN THE 21.3.4
[^b02-22]: forcing: GOLDEN THE 22.2.1 / BOOK-V
[^b02-23]: forcing: GOLDEN DEF 24.1.1 / BOOK-V
[^b02-24]: forcing: GOLDEN LEM 24.1.2 / BOOK-V
[^b02-25]: forcing: GOLDEN LEM 24.1.3 / BOOK-V
[^b02-26]: forcing: GOLDEN THE 24.2.1 / BOOK-V
[^b02-27]: forcing: GOLDEN THE 24.2.2 / BOOK-V
[^b02-28]: forcing: GOLDEN THE 24.3.1 / BOOK-V
[^b02-29]: forcing: GOLDEN COR 24.3.2 / BOOK-V
[^b02-30]: forcing: GOLDEN LEM 24.3.2 / BOOK-V
[^b02-31]: forcing: GOLDEN §16.3, COR 16.3.5
[^b02-32]: forcing: GOLDEN COR 16.3.5.
[^b02-33]: forcing: GOLDEN LEM 21.4.2, THE 21.4.5
[^b02-34]: forcing: GOLDEN LEM 21.4.2
[^b02-35]: forcing: GOLDEN THE 21.4.5
[^b02-36]: forcing: GOLDEN THE 21.3.4
[^b02-37]: forcing: GOLDEN THE 21.4.3
[^b02-38]: forcing: BOOK_02 §02.13
[^b02-39]: claim_id: `D0-Q8-DEDEKIND-MINIMALITY-001`; forcing: GOLDEN THE I.3 / D0-THEORY-DOSSIER §I.3
[^b02-40]: claim_id: `D0-ICOSIAN-E8-CARRIER-001`; forcing: GOLDEN THE II.1 / D0-THEORY-DOSSIER §II.1, cross-checked D0-CKM-INTERFACE-ITERATION-REPORT §28
[^b02-41]: claim_id: `D0-ICOSIAN-LEECH-BRIDGE-001`; forcing: GOLDEN II.2
[^b02-42]: The three physical identifications require separate maps from the cochain spaces.
[^b02-43]: forcing: GOLDEN THE 02.19B, `D0-CORE-HOMOLOGICAL-FORCES-001`
[^b02-44]: forcing: GOLDEN THE 02.19B, D0.Core; ⊥-proof
[^b02-45]: forcing: GOLDEN THE 02.19C, `D0-CORE-ELECTROWEAK-QUATERNION-001`
[^b02-46]: forcing: GOLDEN THE 02.19C, D0.Core; ⊥-proof
[^b02-47]: forcing: GOLDEN THE 02.19C, gravity branch
[^b02-48]: forcing: GOLDEN CHK II.3.APPX8.5.2A
[^b02-49]: forcing: GOLDEN DEF II.3.APPX8.6.A
[^b02-50]: forcing: GOLDEN THE II.3.APPX8.7.2
[^b02-51]: forcing: GOLDEN THE II.3.APPX8.C3 + CHK II.CPLX
[^b02-52]: forcing: GOLDEN THE 27.1.1
[^b02-53]: forcing: GOLDEN THE 28.1.1, DEF 28.0.1–28.0.3, BOOK V Mathematics.
[^b02-54]: forcing: GOLDEN THE 28.1.1, BOOK V Mathematics.
[^b02-55]: GOLDEN THE 29.1.1. The formal conclusion is uniqueness for the supplied reflection.
[^b02-56]: forcing: GOLDEN DEF 30.0.2, DEF 30.0.3
[^b02-57]: forcing: GOLDEN THE 30.1.1
[^b02-58]: forcing: GOLDEN BRIDGE 30.B
[^b02-59]: GOLDEN `D0-ZETA8-REGISTRY-001` and THE 3.11.B motivate the comparison of two $\mathbb Z_2$ actions. The current finite calculation is in `vp_z2_spinor_cover.py` and `D0.Synthesis.Z2SpinorCover.z2_spinor_cover` (`D0-Z2-SPINOR-COVER-001`).
[^b02-60]: forcing: GOLDEN THE 3.11.B

## 02.V16-CHANNEL-BALANCE — fixed-tick finite budget

For a fixed orthogonal split and a unitary tick write

$$
U=\begin{pmatrix}A&B\\C&D\end{pmatrix},\qquad
F_N=C^\dagger C,\qquad F_Q^{\rm emit}=B^\dagger B.
$$

The retained blocks of `U*U=I` and `UU*=I` give `A*A+C*C=I_P` and `AA*+BB*=I_P`. Taking traces yields

$$
\operatorname{Tr}F_N=\operatorname{Tr}F_Q^{\rm emit}
=\operatorname{rank}P-\|A\|_{HS}^2.
$$

The global difference vanishes. A normalized difference is zero when its denominator is positive, and undefined when both channels vanish. A nonzero signal requires a different comparison, such as a restricted window or a history. See [the two-split calculation](../02_REGISTRY/research/D0_V16_ONE_TICK_BALANCE_TWO_SPLIT_OWNER.md) (`WRK-D0-V16-ONE-TICK-BALANCE-TWO-SPLIT-OWNER`).
