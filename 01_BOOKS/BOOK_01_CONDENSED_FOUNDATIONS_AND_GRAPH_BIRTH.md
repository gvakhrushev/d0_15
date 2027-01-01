# BOOK 01 — Condensed Foundations, Finite Registration, and Construction of the Finite Incidence Graph

**How does a record become a graph?** Start with a question that two readers can check. Specify a code for its
answers and the order in which records are made. Then choose the finite comparisons that the graph must implement.

Three results do different work here.

1. Correct comparison requires distinguishable records ([§01.1](#011-standard-language-reading-of-the-foundation)). [What can the reader actually distinguish by the deadline?](#0125-who-can-distinguish-two-histories-in-time)
2. A binary tower with specified direct and return weights has a unique positive
   normalized root ([§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21)). This calculation uses the composition and stopping rules.
3. The number of zones depends on how comparisons are identified. Determining their sizes requires further data ([§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) and [§01.22a](#0122a-two-channel-origin-of-the-scene-toral-return-groups-and-typed-preparation)).

**Standard-language guide.** A scene is a finite graph with its clique complex. The archive is the complementary
subspace at a chosen readout in the operator model. In a coding problem the archive is an ordered record. A tick counts an operation under a specified clock rule. See [the vocabulary](../02_REGISTRY/VOCABULARY.md).

[Entry conditions](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md) ·
[Invariants](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md)
· [Action](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md)

## 01.0 Active support/foundation layer

Use this book to identify the carrier, the allowed tests and the extra hypotheses needed for a particular representation.

```text
profinite words -> finite comparisons -> graph -> split and step -> one-step loss
```

At a finite stage $N$, choose an orthogonal decomposition.

```text
H_N = H_N^ret direct_sum H_N^tr,
P_N + Q_N = I,
P_N Q_N = 0.
```

Take the orthogonal projections $P_N$ onto the retained part and $Q_N$ onto its complement. For a unitary tick $U_N$, the [loss identity in Book 00](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0016-active-entry-contract) gives the following positive operator used in [Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md).

```text
F_N = P_N U_N^dagger Q_N U_N P_N.
```

A finite word determines a cylinder of the inverse limit. There is no prescribed spatial lattice in this construction.

In a [finite effect frame](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L17-L73), set $r_i=\sum_s E_i(s)d(s)$ for nonnegative rational effects and detector weights. With $R=\sum_i r_i>0$, requiring $q_i R=r_i$ fixes $q_i=r_i/R$ even for a zero channel. This uniqueness concerns the readout for a given frame. The [recovery requirement](../03_FORMALIZATION/D0/Core/BornFinite.lean#L112-L153) is essential to the following results.

```text
D0.finite_effect_born_readout_unique
D0.finite_effect_born_no_hidden_response
```

## 01.1 Standard-language reading of the foundation

In the condensed formulation (`LightProfinite`), finite verification histories are not approximated by an externally postulated manifold: a continuum observable is represented by its coherent continuous families on light profinite test spaces $T$, and forgetting private implementation details along a surjection $\pi : S \twoheadrightarrow T$ (`[EffectiveEpi π]`) turns **two-verifier agreement** ($\pi(s_1)=\pi(s_2)\Rightarrow \delta(s_1)=\delta(s_2)$) into **unique continuous descent** onto $T$ ([`TwoVerifierReproducibilityDescent.lean`](../03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean)). Combined with the four-role objection algebra ([`DirectedObjections.lean`](../03_FORMALIZATION/D0/Foundation/DirectedObjections.lean)), which derives $Q_8$ and the 4D Lorentzian polarity form $\operatorname{diag}(+1,-1,-1,-1)$ directly from three binary questions, this provides the pre-geometric bridge to 4D noncommutative and condensed geometry ([`M1CondensedGRBridge.lean`](../03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean)).

In the binary model we use a profinite support, represented on profinite test spaces $T$ by its continuous families. A change of parameters $T'\to T$ acts by precomposition.

```math
S_{D0}=\varprojlim_N S_N,\qquad
\underline S_{D0}(T)=\operatorname{Hom}_{\mathrm{cont}}(T,S_{D0}).
```

For a physical application specify the admissible readouts. At the level of individual records write

```math
\operatorname{Obs}^{D0}(S_{D0})\subset \operatorname{Obs}(S_{D0}),
```

Require finite-stage factorization, projection compatibility, positive response and a halt quotient in this model. To call the family a subfunctor one must check that restriction preserves these conditions ([§01.4.1](#0141-the-d0-condensed-site-and-admissible-subfunctor)). The four roles and their eight signed versions require additional choices.

### 01.1.0 Σ as the realizability gate, not invented physics

A theory using the [verification contract](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean) needs distinguishable states, records and an independently checkable verdict. We first describe one way of representing these functions.

**Encoding.** Suppose the reader has only the proposed codes. Here is what the reader needs to check. Another format can suffice if it supplies the same information. In this example use a well-founded **total** order. A well-founded partial order could give two incomparable minimal codes.

| Object | Type | One representation in `C*` | What must be recoverable |
|---|---|---|---|
| inference rule | DEF/AX | derivation template | how to check this step |
| axiom | AX | axiom code `c_AX` | which premise was granted |
| theorem | THE | theorem code `c_THE` and derivation | how the conclusion follows |
| experiment | OBS | result code `c_OBS` in frame `L_n` | what to compare on repetition |
| theory | SYS | rules generating the assertions, when finitely presentable | which rules and assertions are in force |

With the total order above, choose `Can(s) := min_⪯ [s]_≡`. An effective choice additionally needs a way to find the minimum.

### 01.1.1 Σ is not a tautology (per-component bottom-reduction)

Consider a comparison that can be repeated after its original input disappears. Include every register still available to the reader. To test the need for a function, try removing it from this complete implementation.

- **Retention.** If two required answers become one record, the same prediction cannot be checked correctly against both.
- **Compatibility.** Different encodings need a common comparison procedure or an explicit translation.
- **Test.** Without access to a verdict the reader cannot perform the specified check.

These arguments motivate the functions. Each implementation still has to supply its code and access procedures.
<a name="0112-the-distinguishability-structure"></a>
### 01.1.2 The distinguishability tuple Σ (DEF 1.1.1)

The distinguishability structure is the tuple

```math
\Sigma = (C,\; C^*,\; D_{\min},\; \Delta,\; R,\; O),
```

in the following coded model.

1. `C` — fixed **finite** alphabet of elementary symbols.
2. `C*` — space of all finite strings over `C` (the code universe).
3. `D_min(X) := Can(Enc(X))` selects the least valid code decoding to $X$. The [presentation](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L243-L257) requires this property for length-first lexicographic order.
4. `Δ : C* × C* → {0,1}` tests distinguishability. It gives 0 on equal canonical forms and 1 otherwise. Thus `Δ(s,s)=0`. On valid codes the comparison must agree with the specified equivalence.
5. `R : ℕ → 𝒫(C*)` — history (order memory); maps time step `n` to a frame `L_n`, the set of codes of objects fixed so far.
6. `O := (Gr(R), Query_O)` gives access to the history. Specify a computable query and the distinctions it can read.

Here “order memory” requires position tags in the frame or an ordered archive. With untagged codes, $aba$ and $abb$ give the same successive sets and different final letters. No query on that graph alone can recover the last entry. [VerificationCore](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L354-L409) uses an **ordered list** of state and line codes with a computable lookup. The [coded theorem](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L487-L498) takes `SigmaWitness` as input. For finite state and line types `finiteSigmaWitness` uses noncomputable enumeration. Its code operations are computable, while an effective encoder for arbitrary raw states still needs to be supplied.

### 01.1.3 The binary-fork proof method (the reusable forcing template)

To test a necessity claim, try to disprove it while holding the verification task fixed.

- **Without the function**, exhibit the required verdict that can no longer be recovered, or the extra compulsory choice.
- **With the function**, give an admissible implementation and check it on the same task.
- **With a replacement**, test the alternative against the same observations, operations and initial data.

A successful replacement refutes uniqueness of the implementation. It may preserve the underlying function. A single failed replacement cannot exclude an entire class.

### 01.1.4 A common comparison space (LEM 1.1.5.2)

Comparing codes from two different alphabets requires a typed procedure. For instance, first tag each word by its source.

- A computable translation into one format gives a common code space.
- A direct test on the two tagged formats may suffice without a bijection between them.

The requirement is a reproducible verdict. Over a finite ordered alphabet the length-first lexicographic order gives each nonempty class a least word.

### 01.1.5 CORE Δ is a bit, not a probability (LEM 1.1.7.2)

The predicate `Δ` returns one bit because it answers one yes/no question. A probability distribution over many possible recorded values can coexist with a definite verdict about two completed records.

For example, a detector with three outcomes can compare each recorded label with a predicted label. Each equality test has two answers. An inference from many repetitions needs a declared statistical rule.

### 01.1.6 No hidden parameters (THE 1.1.11.B)

For a state $s$ use its [whole future profile](../03_FORMALIZATION/D0/Foundation/FutureExecution.lean#L36-L86), the answers after every finite allowed word followed by every permitted test. Compare two choices of the proposed parameter `Y` at fixed remaining inputs.

1. If all answers agree, the states define the same empirical class for this protocol. Storage or execution costs may still differ.
2. If any answer changes, the code must retain the distinction. In the [two-bit example](../03_FORMALIZATION/D0/Foundation/FutureExecution.lean#L176-L238) the empty word reads the first bit and `[true]` exposes the second. Four memory states are necessary. An [uncoupled bit](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L214-L226) leaves all these comparisons unchanged when no step or test can access it.

An idle bit can become visible after a later operation. Even a data type can matter if a later query distinguishes `1` from `1.0`. The test applies relative to the specified operations.

### 01.1.7 Summary of the forced foundation

For this coded implementation check the following.

1. A comparison operation on the permitted formats.
2. A definite verdict for each completed comparison.
3. A retained history sufficient for every required future query.
4. Access to the history at the time of comparison.

We next specify the binary support. Its use for an actual verification task still requires a code and a proof that the required tests can be performed.
## 01.2 Role of this book

[Book 00 §00.3e](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) states the contract. Here we introduce finite words and a weighted model.

A finite registration is a readable record of an outcome. In the binary model, successive refinements supply longer prefixes.

The construction has three stages. Each introduces assumptions that need checking in a physical application.

| Stage | Construction | What to check |
|---|---|---|
| Verification | Specify the allowed readouts $\mathcal M^{D0}(S_{D0}^{\varphi})$ on the weighted support. | Which differences can both readers test? |
| Response | Choose $(\mathcal H_N,D_N,R_N)$ and impose the balance law. | For $x=1/p$ the positive solution of $x^2=x+1$ fixes the [half-gap](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003-admissible-measurement-skeleton) $`\delta_0`$. Why this law? |
| Scene | Add signs to four roles, then extend the resulting eight labels to a part of size nine. | What fixes the witness, the two further sizes and the incidences? |

With the choices in [§§01.7](#017-four-roles-of-the-terminal-operators), [01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) and [01.22a](#0122a-two-channel-origin-of-the-scene-toral-return-groups-and-typed-preparation) the carriers are

```math
\{A,B,C,D\}\times\{\pm\}\simeq\Omega_8
\hookrightarrow V_9\hookrightarrow V(K(9,11,13)).
```

The positive response operator is $R_N=D_N^\dagger D_N$.
A second operator measures how much of an input enters the complement in one tick.

```text
F_N = P_N U_N^dagger Q_N U_N P_N
```

The terminal labels describe the instrument. `F_N` measures the squared norm transferred to the complement. A return at a later time depends on the intervening operations.

### What "mass/energy" is allowed to mean before calibration

One magnitude available before calibration is the length of the canonical code in a fixed format.

Definition (F_0, owned here). For a state X with minimal code `D_min(X)`,

$$
F_0(X) := |D_{\min}(X)|.
$$

This is a size in symbols. It can depend on the encoding even for identical records. A physical mass interpretation needs a separate invariant and calibration.

Assume length-first minimization and a valid composite code consisting of a self-delimiting length field followed by the two canonical codes. Read that field, take exactly the specified number of symbols for $X$ and the remainder for $Y$. This candidate gives

$$
F_0(X\oplus Y)\le F_0(X)+F_0(Y)+|\mathrm{EncLen}(F_0(X))|,
$$

where `EncLen` is the length code. For a logarithmic prefix this bounds the overhead of this particular code. A joint description can be much shorter if the parts share information. The inequality alone gives no binding energy.

In particular, a short program may generate a long history.

### Binary composition and linearity

Consider a law describing a link between two given states.

In the binary model a mediator `P(S,T)` describes the link. To call it minimal, fix the equivalence of descriptions and the order used in DEF 2.2.1 here.

Which inputs are used?

1. To distinguish some changes of the pair, `P` must be nonconstant.
2. To detect an independent change at either endpoint, `P` must depend on both. This is a requirement on the task.
3. If `P` also uses `U`, hold `S,T` fixed and vary `U`. A readable internal register may supply it. A compulsory choice that affects the result, lies outside the verification protocol and is unavailable internally would violate [M1](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#def-022--forcing-by-contradiction-via-exogenous-parameterization).

This fixes the inputs of the binary model. It leaves the operations on those inputs open.

For example, consider an extra term.

$$
P(S,T)=S\oplus T\oplus G(S,T).
$$

On integer records let $\oplus$ denote addition and $G(S,T)=ST$. The rule is symmetric and $P(1,0)=1$. But $P(1,1)=3$ whereas $P(1,0)+P(0,1)=2$. Additivity on pairs excludes it. In the scalar linear model one writes

$$
P(S,T)=aS\oplus bT.
$$

Symmetry on all pairs gives `a=b` by evaluating at `(1,0)` and `(0,1)`. Unit normalization `P(1,0)=1` fixes the common value. These hypotheses specify the linear model used here.

The direct and return weights in [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21) additionally use a multiplicative composition rule.

### Construction proper

The following construction specifies address, comparison and halt before assigning an operator.
## 01.3 No-monopoly verification and the measurement dyad

The [no-monopoly task](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) requires two separately addressable checking lines. Two labels alone cannot ensure independent access to the evidence.

D0 writes this as a detector/object exchange:

$$
D\otimes O\longrightarrow O\oplus\mathfrak q.
$$

Here `D` denotes the detector role, `O` the object and `𝔮` a finite record available after comparison. The symbols for combining roles are schematic. A Hilbert-space channel would require actual input and output spaces and a map between them.

For the subset of interactions designated as successful registrations we require

$$
\text{interaction}\Rightarrow\text{information},\qquad
\text{information}\Rightarrow\text{detector/register}.
$$

An available string by itself carries no physical interpretation.

$$
\text{information line}\not\Rightarrow\text{physics}.
$$

To apply this model one must connect the string to an actual finite register and specify a positive detector response.

## 01.4 Condensed/profinite support

The first detector uses the [binary tower](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean#L48-L85) with truncation as its bonding map. Write

```math
S_n=\{A,B\}^n,
```

with projection maps that erase the final letter,

$$
\pi_{n+1,n}:S_{n+1}\to S_n.
$$

The profinite support is

```math
S_{D0}=\varprojlim_n S_n=\{A,B\}^{\mathbb N}.
```

For the weighted support introduced below, select a class of allowed readouts

$$
\mathcal M^{D0}(S_{D0}^{\varphi})\subset \mathcal M(S_{D0}).
$$

Here $\mathcal M$ denotes the ambient mapping space. The model requires finite access, a halt quotient, positive quadratic response, direct/return asymmetry and a single calibration. These restrictions go beyond specifying the tower.

The weighted detector path object is

$$
\boxed{ S_{D0}^{\varphi}=(S_{D0},\mu_{\varphi}) }
$$

where cylinder weights are

$$
\mu_{\varphi}([w])=\prod_{i=1}^{|w|}\mu(w_i),\qquad
\mu(A)=p,
\qquad
\mu(B)=p^2,
\qquad
p+p^2=1.
$$

In [`cylWeight`](../03_FORMALIZATION/D0/CondensedAnchor/DetectorSupportGoldenWeight.lean#L27-L56) the letters $A,B$ are `true,false` respectively. Summing over the two extensions multiplies the parent weight by $p+p^2=1$. The trial weights $1/2,1/4$ fail this test. The product law is an input (`D0-CONDENSED-GOLDEN-WEIGHT-ANCHOR-001`). It differs from the [variable-length code](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) $A\mapsto0,B\mapsto10$ for the same letters.

### 01.4.0 No hidden points: the inverse limit *is* the support (forced)

The projections separate points of this inverse limit. Keep the [archive tower](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L12-L22) distinct. Its stage $n$ has $(n+2)^4$ points and uses [successive remainders](../03_FORMALIZATION/D0/Geometry/ArchiveRefinementTower.lean#L65-L82), while the binary stage has $2^n$ points and deletes letters. A transfer needs an explicit map of readings.

**THE 01.4.0.** If `π_k(x) = π_k(y)` for every finite depth `k`, then `x = y` in `S_D0`.

This is an identity of coherent threads.

**Proof.** Compare the prefixes of length `j`. They agree by hypothesis, so their last letters agree. This holds for every `j ≥ 1`. The words are therefore equal. Every test factoring through any prefix takes the same value on them.

Two qualifications matter in applications.

1. Separation by all projections does not give a detector access to them. The family of questions “what is letter $j$?” separates all words. No fixed prefix answers the entire family. With fewer tests compare [only the required profiles](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).
2. For convergent numerical sequences whose discrepancy is bounded by `φ⁻ᵏ` at every depth `k`, the two limits agree. An estimate at a single depth only bounds the discrepancy at that depth.

The proof uses all finite projections [^b01-21]. Finitely many replay examples cannot replace that quantifier.

### 01.4.1 The D0 condensed site and admissible subfunctor

Use profinite spaces and continuous maps with finite jointly surjective covers. The [light version in Lean](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean#L33-L85) uses countably based probes. It packages both the archive and the binary limit as sheaves, separately. The ambient functor here is

$$
\underline S_{D0}:\mathsf{ProfFin}^{op}\to\mathsf{Set},
\qquad
T\mapsto\operatorname{Hom}_{\mathrm{cont}}(T,S_{D0}).
$$

At stage $N$, require a factorization in the record variable,

$$
T\times S_{D0}\longrightarrow T\times S_N\longrightarrow V_N,
$$

with finite discrete or finite-dimensional output $V_N$. For a continuous **discrete** reading each point has a product neighbourhood of constancy with a prefix cylinder in the record coordinate. Compactness gives a finite subcover. The largest prefix length works everywhere. See also [finite factorization](../03_FORMALIZATION/D0/CondensedAnchor/DetectorSupportGoldenWeight.lean#L129-L135) through a discrete quotient. This reasoning does not apply to an arbitrary real output.

Denote the proposed family by

$$
\underline{\mathrm{Obs}}^{D0}(S_{D0}^{\varphi})(T)
\subset
\underline{\mathrm{Obs}}(S_{D0})(T)
$$

For the archive, [`refineBy_eval`](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean#L104-L151) preserves an already specified finite reading under repeated refinement. [Descent along a surjection](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean#L158-L187) gives a unique **function** when the reading agrees on fibres. If the reading is continuous, continuity downstairs follows because the continuous surjection of compact Hausdorff spaces is a quotient map. The physical model also imposes the following conditions.

1. **Finite quotient.** Locally on $T$ the section factors through some $S_N$.
2. **Operator lift.** Supply a linear detector map $D_N$ on inputs from $\mathcal H_N=\mathbb C^{S_N}$, with inner products fixed.
3. **Positive response.** Use $R_N=D_N^\dagger D_N$.
4. **Projection compatibility.** Reading at $N+1$ must reproduce the reading at $N$ composed with the projection $S_{N+1}\to S_N$ for the observable being refined.
5. **Halt quotient.** The comparison ends with a finite answer.
6. **Single section.** All dimensionful representatives use the same declared calibration.

When applying this definition, check that changes of the test object preserve the conditions. An arbitrary continuous map need not be an admitted measurement. See [the detector test](#checking-a-detector-along-a-tower) and [the cycle of comparisons](#0126-what-a-verification-cycle-must-supply).

## 01.4a Condensed φ-quasicrystalline support

The phase model adds a rotation to the ordered ticks. It identifies the turn per tick with the return weight in [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21). Here $\alpha_{D0}$ is a fraction of a turn. Book 02 [§02.13.h](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law) uses the same symbol for a coupling.

Use the angle

```math
\alpha_{D0}=\varphi^{-2},
\qquad
\Delta\theta=\frac{2\pi}{\varphi^2}.
```

A period of $q\ge1$ ticks would require $q\alpha_{D0}\in\mathbb Z$, contradicting [irrationality](../03_FORMALIZATION/D0/Geometry/HurwitzRigidPhaseGenerator.lean#L21-L41). A bound on near returns is a separate approximation statement.

Given an integer modulus $q\ge1$, label ticks by their residue classes. A return to a class need not be an exact return of the phase. For the proposed geometry see [§01.19a](#0119a-cut-and-project-origin-of-visible-branches).

```text
ordered ticks
-> irrational φ phase
-> finite return modulus
-> residue branches
-> visible spatial arms
-> tiling-hull patches
```

The last two arrows require a representation. In `D0-HULL-001`, [Lean](../03_FORMALIZATION/D0/Claims/KTheoryGapModule.lean#L26-L49) checks weight identities. The [window test](../04_CERTIFICATES/vp_d0_tiling_hull.py) codes $`\{jp\}<p`$ for $0\le j<100$. This uses $p\equiv-\alpha_{D0}\pmod 1$, so reversing orientation also requires reflecting the partition with its endpoints. The prefix excludes periods 1–19 and has six length-five patches. All 72 starts with 24 further offsets available have a repeat in that window. A continuum metric further needs a refinement theorem.
### 01.4.2 four terminal roles A,B,C,D as a natural operator cycle over the condensed support

Let $T_{\varphi,N}$ and $T_{\psi,N}$ represent the two branches on the spaces of [§01.5](#015-finite-hilbert-stage-response-and-halt). Require the following identity for each branch.

$$
P_{N+1,N}T_{\bullet,N+1}=T_{\bullet,N}P_{N+1,N},
$$

For example, use the linear map $P_{N+1,N}:\mathcal H_{N+1}\to\mathcal H_N$ taking each word basis vector $e_{wa}$ to $e_w$. Pullback of functions goes the other way. Suppressing the stage on the right, define

$$
A_\Sigma=T_\varphi+T_\psi,
\quad
B_N=T_\varphi T_\psi,
\quad
C_+=T_\varphi^2-T_\varphi,
\quad
D_-=T_\psi^2-T_\psi
$$

At the two stages each expression obeys the same intertwining identity. For the product, move $P_{N+1,N}$ through the first factor and then through the second. The factors need not commute. Identifying these operations with physically necessary ones requires a test for each.

## 01.5 Finite Hilbert stage, response and halt

At finite stage `N` the detector has the finite support

```math
S_N=\{A,B\}^N
```

and finite-dimensional state space

$$
\mathcal H_N=\mathbb C^{S_N}.
$$

A detector amplitude map is a finite operator

$$
\mathcal D_N:\mathcal H_N\to \mathcal H_N,
$$

with positive semidefinite response

$$
R_N=\mathcal D_N^\dagger\mathcal D_N.
$$

For a nonzero detector and mutually orthogonal event projections $\Pi_a$ summing to $I$, normalize the response by its trace. Here $P_N(a)$ denotes a probability. The operators $P_N$ in [§01.0](#010-active-supportfoundation-layer) and $P_{N+1,N}$ in [§01.4.2](#0142-four-terminal-roles-abcd-as-a-natural-operator-cycle-over-the-condensed-support) act on vectors.

$$
P_N(a)=\frac{\operatorname{Tr}(\Pi_aR_N)}{\operatorname{Tr}(R_N)}.
$$

The numerator equals $\operatorname{Tr}((\mathcal D_N\Pi_a)^\dagger\mathcal D_N\Pi_a)\ge0$. The sum is $\operatorname{Tr}(R_N)>0$. Separately, take an amplitude vector with squared moduli equal to the cylinder weights and dephase in the word basis.

$$
\rho_N=|\psi_N\rangle\langle\psi_N|,
$$

$$
\Delta(\rho_N)=\operatorname{diag}(\mu_\varphi([w])).
$$
For comparison take $\mathcal D_N=I$ and $\Pi_w=|e_w\rangle\langle e_w|$. Then
$$
P_N(w)=2^{-N},\qquad P_1(A)=1/2\ne\mu_\varphi([A])=p.
$$

Here `Δ` denotes dephasing. It is distinct from the comparison bit in [§01.1](#011-standard-language-reading-of-the-foundation). A halt quotient specifies when further admissible refinement leaves a completed event unchanged.

## 01.6 Minimal positive-response closure and the equation `p+p^2=1`

The golden root is determined by the following detector model. Identify the composition rule and the stopping condition before using the root.

The time automorphism `T = [[0,1],[1,-1]]` has characteristic polynomial $x^2+x-1$. Its eigenvalues $p$ and $-\varphi$ enter integer traces of powers. Only the positive root is a response weight. The second weight below is a product.

**Finite stage.** A registration must factor through some finite quotient `S_N` of the profinite support.

**Two branches.** The model includes a direct exposure and a return that checks it.

**Composition.** Weights multiply under repetition of the same registered operation.

**Positive response.** A completed readout is a positive response

```math
R_N=\mathcal D_N^\dagger\mathcal D_N.
```

**Return.** Set the direct weight to `p`. Assume that a first return consists of exactly two such operations with unchanged weight. Its weight is

```math
p\cdot p=p^2.
```

**Single halt.** Count exactly the direct and first-return alternatives as disjoint terminal events. A length-one word and its own extension would give nested cylinders. The model needs a distinction between stopping and continuing. Using a longer word as the return changes this assumption.

**Normalization.** Since the two alternatives exhaust the unit mass,

```math
p+p^2=1.
```

Since $f(0)=-1$ and $f(1)=1$, continuity gives a root between them. For uniqueness use

```math
f(p)=p^2+p-1,
\qquad
f'(p)=2p+1>0\quad (0<p<1).
```

Hence there is [exactly one root](../03_FORMALIZATION/D0/Core/Phi.lean#L51-L69) in $(0,1)$, namely

```math
p=\frac{\sqrt5-1}{2}=\varphi^{-1}.
```

The negative root of $p^2+p-1=0$ is $-\varphi$. For the reciprocal variable $y=1/p$, satisfying $y^2-y-1=0$, the conjugate of $\varphi$ is

```math
\psi=1-\varphi=\frac{1-\sqrt5}{2}.
```

The two weights are $p_+=\varphi^{-1}$ and $p_-=\varphi^{-2}$, with $p_++p_-=1$.

**Can the length assumption be dropped?** Name an outcome of maximal mass A. With $1/2\le x=\Pr(A)<1$, the signed sums of the two masses form $G_x=\mathbb Z+\mathbb Zx$. If repeated trials have the same independent split, the two names AA, AB generate $xG_x$. [Book 06 §06.6.A](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split) proves that $xG_x=G_x$ selects $p$. The requirement is exact reuse of both integer comparisons. A common rational span would miss a lost factor of two.

- At $x=2-\sqrt2$, $x^2=4x-2$ gives $xG_x\subsetneq G_x$. The constant term of every element of $xG_x$ is even. The old total 1 cannot be recovered.
- At $x=1/\sqrt2$, $2x^2=1$ gives $G_x\subsetneq xG_x$. The new mass $1/2$ has no integer representation in $G_x$. Even so the forward error can tend to zero. Write $(1-\sqrt2)^n=A_n+B_n\sqrt2$. Then $A_n$ is odd and $x^2-[(1-A_n)/2-B_nx]=(1-\sqrt2)^n/2$.
- Dropping the choice of the larger branch admits $x=\sqrt2-1$, since $x^2=1-2x$ and $1=x(2+x)$.

The number of available generators matters. For $r+r^3=1$ in $(0,1)$ the larger share $r$ preserves $\mathbb Z+\mathbb Zr+\mathbb Zr^2$ because $1/r=1+r^2$. The cubic has no rational root. For algebraic $r\in(0,1)$, [Akin, Dougherty, Mauldin and Yingst, Theorem 6.8](https://www.impan.pl/shop/en/publication/transaction/download/product/87525#page=47) relate refinability of the Bernoulli measure to invertibility of **both** weights in $\mathbb Z[r]$. Here we test one branch on the original two generators.

The detector asymmetry quantum is the centered half-gap

```math
\delta_0=\frac{p_+-p_-}{2}=\frac{\sqrt5-2}{2}=\frac1{2\varphi^3}.
```

The full gap is $\varphi^{-3}$, twice $\delta_0$. Both identities follow by substitution. To test the return inside A, keep $x^2\in G_x$ and ask for a deterministic yes/no test on finitely many fresh letters with conditional success probability $u$ such that $xu=1-x$. Starting at 0 and 1, the recursion $xv+(1-x)w$ stays in $G_x$ by the first condition. Thus $1=x(1+u)$ provides the inverse. Conversely at $p$ a single fresh A works ([`finite_split_iff_golden`](../03_FORMALIZATION/D0/Phi.lean#L136-L176)). The cubic example passes the event test with two fresh A's, but fails $x^2\in G_x$.

### 01.6.0 Which assumptions give superposition?

In the detector model we add the weights of disjoint alternatives and multiply weights along the specified return. Neither operation entails linearity of the scalar mediator in [§01.2](#012-role-of-this-book).

The binary mediator uses two inputs. Its arity does not determine whether it is linear.

To test linearity, write an additional term.

```math
P(S,T)=S\oplus T\oplus G(S,T).
```

With $\oplus$ denoting addition, $G(S,T)=ST$ passes symmetry and unit calibration but fails the sum test of [§01.2](#012-role-of-this-book). To exclude it using linearity, write

```math
P(S,T)=aS+bT,\qquad P(1,0)=a,\quad P(0,1)=b.
```

Exchanging the two inputs equates the last two values.

Normalization then fixes the scale. With `P(1,0)=1` one obtains `a=b=1`.

These observations concern the scalar mediator. A claim of physical superposition requires the appropriate state space and operation.

### 01.6.1 Why alternative branch equations are not primitive D0 equations

The alternatives below change at least one rule in [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21).

| Candidate | Changed assumption |
|---|---|
| `p+p=1` | equal one-step weights |
| `p+p^k=1` for `k>2` | later terminal return |
| `p+p^α=1` for nonintegral `α` | new weighting rule beyond integer repetition |
| `p+q=1` with independent `q` | return weight supplied separately |

These alternatives are excluded within the stipulated grammar. A physical use must explain why that grammar applies. All these tests compare labels at a fixed resolution. Even for $p$, signed sums include $p(1-p)=2p-1$, smaller than either original mass. Nonnegative copies alone cannot make it.

### 01.6.1a Routes to `\varphi` and their shared premises

The same quadratic can appear in several calculations that share inputs. The [route analysis](../02_REGISTRY/forcing_routes.json) records the dependencies.

**A. Channel balance.** Direct weight `p` and return weight `p²` exhaust the unit mass.

**B. Continued fractions.** The all-ones continued fraction satisfies `x=1+1/x`. One asymptotic approximation identity is

```math
\liminf_{q\to\infty} q^2\min_{m\in\mathbb Z}\bigl|\varphi-\tfrac mq\bigr|=\frac1{\sqrt5}.
```

For the [classical liminf](https://webusers.imj-prg.fr/~michel.waldschmidt/articles/pdf/MarkoffFrVI.pdf), let $m$ be nearest to $q\varphi$. Then $m/q\to\varphi$ and $|(m-q\varphi)(m-q\psi)|=|m^2-mq-q^2|\ge1$. Divide by $|m/q-\psi|\to\sqrt5$ for the lower bound. Successive Fibonacci pairs $(m,q)=(F_{k+1},F_k)$ attain the limit, since $(m,q)\mapsto(m+q,m)$ negates the integer form and $F_{k+1}/F_k\to\varphi$. There is no assertion of the same extremum at each finite denominator.

With `p=1/x` the continued-fraction equation becomes the balance equation. The two presentations thus share a premise.

[`D0PhaseGeneratorAdmissible`](../03_FORMALIZATION/D0/NumberTheory/HurwitzMinimaxPhi.lean#L27-L40) already uses a positive response root. The [period-one comparison](../03_FORMALIZATION/D0/NumberTheory/HurwitzMinimaxPhi.lean#L87-L160) maximizes the defined quantity $1/\sqrt{a^2+4}$ for integers $a\ge1$. The displayed liminf alone cannot choose a representative. Translating by an integer preserves it.

Two variants expose the additional restrictions.

- **Hurwitz and canonicalization** (`D0-PHI-HURWITZ-CLASS-CANONIZATION-001`). For a constant positive partial quotient $n$, the equation $x=n+1/x$ has [discriminant](../03_FORMALIZATION/D0/NumberTheory/HurwitzClassCanonization.lean#L20-L56) $n^2+4$. The least $n$ gives 5 and the next gives 8. Justify the ordering separately.
- **Jones slots** (`D0-JONES-SLOT-SELECTOR-001`). Assume the [index theorem for type $`\mathrm{II}_1`$ subfactors](https://people.math.osu.edu/penneys.2/archive/talks/PenneysUCLA2014.pdf#page=3) and index below four. The slots $4\cos^2(\pi/n)$ start at $1,2,(3+\sqrt5)/2$ for $n=3,4,5$. The [least integer $`n\ge3`$ with irrational slot](../03_FORMALIZATION/D0/NumberTheory/JonesSlotSelector.lean#L84-L101) is 5, giving $\varphi^2$.

The below-four condition, irrationality and least-slot rule are inputs. Each application must establish them for its own operator.

### 01.6.1b Quadratic response and Fibonacci fusion

Two further calculations use different data.

**Phase blindness.** Start with a homogeneous quadratic form on two real coordinates. Invariance under $J(x,y)=(-y,x)$ and calibration $Q(1,0)=1$ give

```math
Q(z)=x^2+y^2.
```

Comparing coefficients gives $a=c$ and $b=0$ in $ax^2+bxy+cy^2$. The [Lean calculation](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean#L26-L93) uses rational coordinates and coefficients. The quadratic ansatz matters, since $(x^2+y^2)^2$ is rotation invariant too. The [shear](../03_FORMALIZATION/D0/Core/BornAreaPreservationNoGo.lean#L14-L30) $(1,1)\mapsto(2,1)$ preserves area but changes the squared norm from 2 to 5.

**Fusion.** Suppose a representation supplies the rule

```math
\tau\otimes\tau=1\oplus\tau.
```

If dimension is additive and multiplicative with $\dim(1)=1$, the value $d=\dim(\tau)>0$ solves $d^2=1+d$, hence $d=\varphi$. With $p=1/d$ this gives $p+p^2=1$. The integer matrix $`N=\left(\begin{smallmatrix}0&1\\1&1\end{smallmatrix}\right)`$ [realizes](../03_FORMALIZATION/D0/Claims/FibonacciFusionRing.lean#L27-L50) $`N^2=I+N`$ in the ring (`D0-FIBONACCI-FUSION-RING-001`). This identity supplies no associativity maps for a category.

The [branch count](../03_FORMALIZATION/D0/Geometry/FibonacciAnyonUniqueness.lean#L94-L142) compares two declared toral branches with the two Fibonacci labels and three Ising labels. A third simple object exceeds this budget if labels must inject into the branches. A physical exclusion requires that constraint. Matching the count alone cannot classify a category.

The equality $2\cos(\pi/5)=\varphi$ in [`D0-E8-COLDEA-ANCHOR-001`](../04_CERTIFICATES/vp_e8_coldea_anchor.py) is an identity. A measurement comparison needs an identification of the two modes, data and uncertainties. The identity cannot supply the fusion rule.

### 01.6.1c Which implications survive?

**One read or two?** Fix the starting value $k$. A write increases
it by one. A read leaves it unchanged. The histories $R$
and $RR$ end at the same value for every $k$. A comparison of
the value with an identical copy can accept both histories.

Now increment a second counter on every operation. Write $w(h)$ for
the number of writes in a word $h$. Starting from $(k,n)$ we obtain

$$
(k+w(h),\ n+|h|).
$$

This distinguishes $R$ from $RR$. It loses the order in $RW$ and $WR$, even inside a longer
word. The [register proof](../03_FORMALIZATION/D0/Foundation/CascadeFloorOneLoop.lean)
gives both directions of the test in `runTwo_eq_iff`. Two words end at
the same pair exactly when they have the same length and write count.

A noncommuting action can distinguish the two orders. For example, the products $(12)(23)$ and $(23)(12)$
act differently on $1$. Recovering an entire history requires more information than separating this pair.

**What changes if we add a scale?** In [`ScaleMemoryModel`](../03_FORMALIZATION/D0/Foundation/CascadeFullForcingSynthesis.lean#L53-L82), the ratio and update are separate fields. Choose $\varphi$ and the first register. Reading still
forgets how many times it has been used. This is the counterexample in `D0-CASCADE-INSUFFICIENCY-CHAIN-001`.

**Four tests** in `D0-CASCADE-CHAIN-SCAFFOLD-001` ([Lean](../03_FORMALIZATION/D0/Foundation/CascadeChain.lean)) compare specified rules.

| Step | Required observation | Failing example | Successful example | Result |
|---|---|---|---|---|
| 2→3 | Both acceptance and refusal occur | Constant acceptor | Equality of two readings | `D0-CASCADE-FLOOR-COMPARISON-001` |
| 4→5 | Distinguish one and two reads | Value only | Value and operation count | `D0-CASCADE-FLOOR-ONE-LOOP-001` |
| 5→6 | Some products satisfy $ab\ne ba$ | Addition in $\mathbb Z^2$ | $S_3$ and $Q_8$ | `D0-CASCADE-FLOOR-ORDER-MEMORY-001` |
| 6→7 | A scale outside the rationals | A ratio of finite counts | $\sqrt5$ and $\varphi$ | `D0-CASCADE-FLOOR-SCALE-RATIO-001` |

**Limits of the comparison.** The second counter passes the read test and fails the order
test. If arbitrary storage and access are allowed, appending each operation to a word lets one read both length and order.
The [separation of the tests](../03_FORMALIZATION/D0/Foundation/CascadeChain.lean#L75-L99) gives no general lower bound on the number of changes to an encoding.
[Book 03 §03.23.2](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03232-storing-a-value-and-an-access-mode) explains how the answer depends on the allowed operations.

Every ratio of finite cardinalities with nonzero denominator is rational
(`D0-CASCADE-INTERLOCK-SCALE-001`). An irrational scale therefore needs
a different realization. Choosing $\varphi$ among irrational numbers
takes an additional condition (`D0-PHI-HURWITZ-CLASS-CANONIZATION-001`).

**Orientation of a shift.** For the Lucas numbers $L_n=\varphi^n+(-\varphi^{-1})^n$ take the sign of $\varphi^n-L_n$ as the orientation at address $n$. It is positive at odd addresses. A shift by $k$ preserves every sign [exactly for even](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrientationParity.lean#L33-L44) $`k`$ (`D0-CASCADE-FLOOR-ORIENTATION-PARITY-001`). Choosing the least positive such shift gives two. The orientation rule and the minimality requirement are separate inputs.

**How many zones?** `D0-CASCADE-CARRIED-ASSEMBLY-001` adds a conjugacy-class test and a reflection
test to the table. Each test compares particular
objects. Counting tests does not count physical zones.

To check this, let the scene have $k>0$ zones. The premises of [`PresentM1CascadeSceneModel`](../03_FORMALIZATION/D0/Foundation/M1CascadeSceneNoGo.lean#L121-L169) can be interpreted at every
such $k$, including 2 and 4 (`D0-M1-CASCADE-SCENE-PARAMETRIC-NOGO-001`). A lower bound of three needs
three distinguishable zones. An upper bound needs
a way to assign every zone to a distinct one of
three classes. The [two embeddings](../03_FORMALIZATION/D0/Foundation/SceneCountReduction.lean#L53-L80) in `D0-SCENE-COUNT-REDUCTION-001` give the exact count when supplied. Dropping the lower bound admits 2 and dropping the upper admits 4 ([controls](../03_FORMALIZATION/D0/Foundation/M1CascadeSceneNoGo.lean#L235-L263)).

**A different counting problem.** Start with two radii
$r_{\rm in}<r_{\rm core}$ and require closure under reflection
about $r_{\rm core}$. The image of the inner radius is
$r_{\rm out}=2r_{\rm core}-r_{\rm in}$. Reflection interchanges
the extreme radii and fixes the centre. These three points
form the least closed set containing the initial two
(`D0-CASCADE-FLOOR-SHELL-CLOSURE-001`, `D0-CASCADE-TERMINAL-COUNT-001`).
Applying this [least-closure result](../03_FORMALIZATION/D0/Foundation/CascadeTerminalCount.lean#L28-L65) requires the reflection law. Larger closed sets are possible.

**Counting distinctions in a repair task.** In `D0-M1-REPAIR-OBSERVATIONAL-QUOTIENT-001` a repair is identified by the failure it
addresses. We distinguish a failed comparison, loss of a read history
and loss of order. Two witnesses of the same failure give one class.

Consider a proposed extra label $\theta$ in the [extension model](../03_FORMALIZATION/D0/Foundation/M1RepairObservationalQuotient.lean#L174-L220).
It lies outside the current grammar and protocol data. Its record component
is disconnected from every current observer. Two admissible assignments can agree
on all those components and differ on the new Boolean value.
[Compelling a value](../03_FORMALIZATION/D0/Foundation/M1RepairObservationalQuotient.lean#L236-L303) in this model would require an outside catalogue.
For an actual protocol, first exclude an internal source, including a later permitted test.
A connection to an observed component changes the premise.

On the scene built from these classes, a zone is a class. On a
separately supplied scene we must establish the correspondence.
In both cases [Lean](../03_FORMALIZATION/D0/Foundation/M1RepairObservationalQuotient.lean#L353-L375) counts three zones once the representation
provides injections in both directions. The size of each zone is a further question.

<a name="0161c-history-support"></a>**What can an observer tell apart?** Consider two repetitions of
a test. Hold the [membership and value bits](../03_FORMALIZATION/D0/Foundation/ConcreteIndependentDetectionRepairSemantics.lean#L33-L58) fixed and vary the recorded
history on just one side. If the answer can change, the comparison
uses that side. Call the set of used sides its support.

**Counting by arity.** The arity is the size of the support.
A budget of $b$ independently variable histories gives the index set $0,\ldots,b$
(`D0-INDEPENDENT-DETECTION-REPAIR-GRAMMAR-COMPLETENESS-001`). There are $b+1$
possible values. A proposed classification
by arity must answer two questions.

1. Can a comparison realize each of the claimed supports?
2. Does the task identify all supports with the same cardinality?

For example, with one history there are at
most two arities, and with three there
are at most four. For two histories both questions can be checked directly.

**Realization.** In `D0-CONCRETE-INDEPENDENT-DETECTION-REPAIR-SEMANTICS-001` and its [right-side extension](../03_FORMALIZATION/D0/Foundation/IndependentDetectionSideSymmetryBoundary.lean#L132-L155)
the following comparisons suffice.

| Comparison | Support | Arity |
|---|---|---|
| Test equality of current membership bits | $\varnothing$ | 0 |
| Read the left history | $`\{L\}`$ | 1 |
| Read the right history | $`\{R\}`$ | 1 |
| Test equality of histories | $`\{L,R\}`$ | 2 |

Start with both history bits zero. Flip the right bit while keeping the
left fixed. This changes the last
two answers. The left-only answer stays fixed. Flipping just the left bit instead
has the opposite effect on the single-side tests. Both arity-one supports are
therefore realized, and one can tell them apart when the sides have names.

**Labelled sides.**
If the sides have physical labels, the four tests above realize four distinct [history supports](#0161c-history-support) in §01.6.1c. The [distinguishability tuple in §01.1](#0112-the-distinguishability-tuple-σ-def-111) alone leaves the status of those labels open.
The two single-side tests are distinct
functions. The [admissible counterexample](../03_FORMALIZATION/D0/Foundation/IndependentDetectionSideSymmetryBoundary.lean#L95-L130)
reads only the left **membership** bit. It ignores history yet changes under exchange
on unequal memberships. Thus the M1 class criterion alone does not impose symmetry
(`D0-INDEPENDENT-DETECTION-SIDE-SYMMETRY-BOUNDARY-001`). Access to history is a separate extension.

**Interchangeable labels.** Suppose the protocol treats the
two names as arbitrary. A simultaneous relabelling can send
either singleton support to the other. It preserves the empty
and full supports. The four supports now give three orbits.

Two supports belong to the same orbit exactly when their
sizes agree ([`D0-CONCRETE-REPAIR-FORCING-CANONICITY-001`](../03_FORMALIZATION/D0/Foundation/ConcreteRepairForcingCanonicity.lean#L43-L75)).
This result concerns supports. It leaves the truth tables of comparisons separate.

**Assigning shells.** The [rank-preserving equivalence](../03_FORMALIZATION/D0/Foundation/ConcreteRepairForcingCanonicity.lean#L115-L144) `RepairObservationQuotient ≃ TorusShell` sends
arities 0, 1 and 2 to the inner, central and outer
shells. Each rank occurs once on each side, so the
correspondence is unique under this requirement. It
supplies a `FaithfulRepairSceneRepresentation`. With
$q_T=44$, four roles and a dyad of size two, the capacity
[rule](../03_FORMALIZATION/D0/Foundation/ConcreteRepairForcingCanonicity.lean#L148-L174) gives $44/4+2(r-1)$ at rank $r$, hence $9,11,13$.

**Which detector rules are admitted?** Distinguish a side from a coordinate. A test might compare both sides using only the membership coordinate. The side count above tests dependence on their histories. The next count asks which coordinates a comparison uses.

1. Hold the current input fixed. A candidate passes the [class test](../03_FORMALIZATION/D0/Foundation/M1ClassAdmissibility.lean#L143-L168) if its answer is identical under all external catalogues (`D0-M1-CLASS-ADMISSIBILITY-001`). For $`x,y\in\{0,1\}`$ and $o$ a bit on each possible input value, a truth table has $4\cdot4=16$ entries. Independence leaves $2^4=16$ possible tables, one bit per ordered input pair. In particular, [both constant answers](../03_FORMALIZATION/D0/Synthesis/DetectorM1PredicateBoundary.lean#L98-L109) pass. Thus this class predicate cannot select a unique comparison by `M1Forced` (`D0-DETECTOR-M1-PREDICATE-BOUNDARY-001`).
2. For a table $D(o,x,y)$ independent of the catalogue $o$, evaluate at the constant-zero catalogue to get a [table on the current pair](../03_FORMALIZATION/D0/Synthesis/DetectorCatalogueFreedom.lean#L57-L86). Its lift recovers $D$. For comparison, the test $o(x)=o(y)$ at $(0,1)$ gives the bits $1,0,0,1$ for catalogues $00,01,10,11$. Complementing **all** labels leaves this equality unchanged. The criterion rules out the displayed test when the labels are supplied externally. An order computed from the current pair can still pass (`D0-DETECTOR-CATALOGUE-FREEDOM-001`).
3. For a nonempty history space, fixing a history on each side likewise recovers a bare table from any comparison invariant under independent history changes. Lifting in either direction [identifies the two invariant classes](../03_FORMALIZATION/D0/Synthesis/DetectorLayerEquivalence.lean#L56-L87) through their common current tables (`D0-DETECTOR-LAYER-EQUIVALENCE-001`).
4. In a three-coordinate model of membership, value and history, a nonempty support that cannot split into smaller nonempty supports is a singleton. A history-invariant comparison has [two possible primitive profiles](../03_FORMALIZATION/D0/Synthesis/TypedDetectorPrimitiveExhaustion.lean#L138-L181), membership and value. Both occur. Equality of readable histories supplies the third outside this class (`D0-TYPED-DETECTOR-PRIMITIVE-EXHAUSTION-001`).
5. For a [physical representation](../03_FORMALIZATION/D0/Synthesis/DetectorM1ClassRepresentation.lean#L47-L72), show that admissibility agrees in both directions with class membership and that the table map is injective on admitted inputs. Then the [primitive images](../03_FORMALIZATION/D0/Synthesis/DetectorM1ClassRepresentation.lean#L134-L149) are among those two profiles (`D0-DETECTOR-M1-CLASS-REPRESENTATION-001`). Whether a particular detector has this representation depends on its available records and tests.

**Why individual arities do not compose.** Take a test that returns the left history.
Compare its output to itself. Agreement is constant, so this comparison has
arity zero. Compare it to the right history. Agreement can change when either history
changes, so the arity is two. Both inputs have arity one in either experiment.

The joint question requires knowing whether two
tests refer to the same side. A simultaneous
exchange of all names preserves this relation.
Relabelling each input independently would lose it.

[RelationalRepairClosure](../03_FORMALIZATION/D0/Foundation/RelationalRepairClosure.lean) makes
the same point for a group of frame changes. A common change of frame takes $(a,b_i)$ to
$(ga,gb_i)$. The relative values $a^{-1}b_i$ classify
the orbits, and every invariant observation
factors through them. Retaining the reference
$a$ makes the change of variables reversible.

If $n$ relative bits can vary independently and must all
be recovered exactly, two different patterns cannot have the same record. Hence a record needs at least $2^n$ states. This
counts joint records. Applying the bound requires showing
that all these configurations can be prepared and read.

**From order to circulation.** A product of mere frame differences around a loop
telescopes to the identity, as in $(a^{-1}b)(b^{-1}c)(c^{-1}a)=1$. With actual edge maps $u,v,w$ the product can instead be $uvw\ne1$.
A frame change gives $(a^{-1}ub)(b^{-1}vc)(c^{-1}wa)=a^{-1}(uvw)a$. In $S_3$ the commutator itself can
change, while its conjugacy class is invariant
(`D0-CASCADE-FLOOR-DEFECT-CLOSURE-001`).

The [chosen map](../03_FORMALIZATION/D0/Foundation/ConcreteRepairForcingCanonicity.lean#L235-L260) sends the trivial class to zero and every other class to
$(1,1,1)$ on three oriented edges. This choice supplies the chain used in `D0-CASCADE-TOPOLOGICAL-SHELL-ATTACHMENT-001`. Without
any 2-cell the boundary map has zero image. Attaching a cell along
this cycle fills it with coefficient one. [One cell](../03_FORMALIZATION/D0/Foundation/CascadeTopologicalShellAttachment.lean#L47-L96) is
minimal for this filling task.

**How the results fit together.** [`D0-CASCADE-FULL-FORCING-DAG-001`](../03_FORMALIZATION/D0/Foundation/CascadeFullForcingSynthesis.lean#L86-L167) collects the
tests, the cellular construction and the selected scene. For a complete tripartite graph with nonempty parts of integer sizes
$m-d,m,m+d$, compare with the balanced graph. Subtracting the pairwise products from $3m^2$ gives $d^2$. Subtracting the product of all three sizes from $m^3$ gives $md^2$ ([identities](../03_FORMALIZATION/D0/Synthesis/SceneAnisotropyCapacityWeld.lean#L44-L71)).
The [check](../04_CERTIFICATES/vp_cascade_full_forcing_dag.py) gives $d=2,m=11$ for deficits 4 and 44 with $d\ge0$. Changing the deficits to 1 and 11 gives sizes $10,11,12$.

A physical application must still justify the choice of comparisons,
the identification of labels, the attachment rule and the
two capacities. The example at the start of this section rules out
inferring a history requirement from an irrational scale alone.

### 01.6.2 Recursive distinguishability and the detector ladder

Define

```math
\delta^{(0)}=\delta_0,
\qquad
\delta^{(n+1)}=\delta_0\delta^{(n)}.
```

By induction, using $\delta_0>0$ for the quotient,

```math
\delta^{(n)}=\delta_0^{n+1},
\qquad
\frac{\delta^{(n+1)}}{\delta^{(n)}}=\delta_0.
```

Separately, for integer $D\ge1$, use the full gap $2\delta_0=\varphi^{-3}$ and prescribe a factor $\varphi$ per increase in dimension. This defines

```math
Q(D)=2\delta_0\varphi^{D-1}=\varphi^{D-4}.
```

It gives

```math
Q(1)=2\delta_0,
\quad
Q(2)=\varphi^{-2},
\quad
Q(3)=\varphi^{-1},
\quad
Q(4)=1,
\quad
Q(5)=\varphi.
```

The factor 2 converts the half-gap to the full gap. The recursion in $n$ decreases, whereas $Q(D)$ increases with $D$. Identifying either index with a physical resolution requires a map.

The split is unique under [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21). The continued-fraction and fusion interpretations use the further assumptions in [§§01.6.1a–b](#0161a-routes-to-varphi-and-their-shared-premises).
## 01.7 Four roles of the terminal operators

The [scalar identities](../03_FORMALIZATION/D0/Core/Phi.lean#L30-L49) concern the conjugate roots $\varphi,\psi$ of $x^2=x+1$. Since $\psi=-p$, this pair differs from the two positive channel weights $p,p^2$ of [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21). Here $A,B,C,D$ are names for four checks in a proposed readout cycle. The letters $A,B$ used to form address words have a different role.

Take two endomorphisms $T_\varphi,T_\psi$ of the same finite-dimensional space. At each stage impose the following values on the four expressions in [§01.4.2](#0142-four-terminal-roles-abcd-as-a-natural-operator-cycle-over-the-condensed-support), with $I$ the identity.

$$
A_\Sigma:\quad T_\varphi+T_\psi=I,
$$

$$
B_N:\quad T_\varphi T_\psi=-I,
$$

$$
C_+:\quad T_\varphi^2=T_\varphi+I,
$$

$$
D_-:\quad T_\psi^2=T_\psi+I.
$$

Taking $T_\varphi=\varphi I$ and $T_\psi=\psi I$ reduces these checks to

$$
A:\ \varphi+\psi=1,
\qquad
B:\ \varphi\psi=-1,
\qquad
C:\ \varphi^2=\varphi+1,
\qquad
D:\ \psi^2=\psi+1.
$$

The four labels identify what each relation checks.

| Role | Operator condition | Interpretation |
|---|---|---|
| `A_Σ` | sum | unit section |
| `B_N` | product | coupling of conjugates |
| `C_+` | forward quadratic | forward recurrence |
| `D_-` | conjugate quadratic | return recurrence |

The sum gives $T_\psi=I-T_\varphi$. Then the product is $T_\varphi-T_\varphi^2=-I$. Substitution gives $T_\psi^2=I-T_\varphi+I=T_\psi+I$. Thus two equations suffice here. Conversely, the two quadratic equations alone allow $T_\varphi=T_\psi=\varphi I$. Proving that each role is needed in an implementation requires distinct operational failure tests.

**Example.** Return to the two positive weights. Given their unit sum and signed half-difference
`δ₀`, both branch weights can be reconstructed.

$$
p_+=\frac12+\delta_0,\qquad
p_-=\frac12-\delta_0.
$$

Their difference is `2δ₀`. A detector reporting only
the total mass 1 loses the asymmetry. A detector reporting the absolute gap can recover the unordered pair, but still needs a convention for the direct branch.

This distinction also occurs for the signed roles below. The count of outcomes alone cannot decide which label was produced or how labels compose.

For a direct check of the normalization substitute `δ₀ = (√5−2)/2`. One obtains
`(√5−1)/2` for the direct branch and `(3−√5)/2`
for the return, exactly as in [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21).

The additional scaling rule of [§01.6.2](#0162-recursive-distinguishability-and-the-detector-ladder) can be checked by its initial value and ratio.

$$
Q(1)=2\delta_0=\varphi^{-3},\qquad Q(D+1)/Q(D)=\varphi.
$$

Thus $Q(4)=1$. The branch weights alone fix only the initial gap.

### 01.7.1 Terminal two-port realization of `\{A,B,C,D\}`

Suppose two distinguishable input lines each report one of the ports 3 and 4. Keep both addresses in input order and allow all pairs. Encoding $3\mapsto0,4\mapsto1$ gives the [four roles](../03_FORMALIZATION/D0/Core/DyadABCD.lean#L5-L17) (`D0-ABCD-001`)

$$
A=(3,3),\qquad
B=(4,4),\qquad
C=(3,4),\qquad
D=(4,3).
$$

Two coincident and two separated outcomes give four ordered labels. If only port occupancies are retained, the two separated outcomes coincide. Keeping the order and allowing both signs for each pair gives

```math
\Omega_8=\{A,B,C,D\}\times\{+,-\}.
```

In the quaternion representation of [§01.7.1A](#0171a-the-quaternion-representation-of-the-signed-roles) let $I,J,K$ now denote the three imaginary units and $\mathrm{Id}$ the identity. Assign the representatives

$$
U_A=\mathrm{Id}, \qquad U_B=I,
\qquad
U_C=J, \qquad U_D=K.
$$

This assigns eight signed labels. Realizing all eight as distinguishable outputs needs a preparation and a test. Counting them as sites needs the construction in [§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph).

### 01.7.1A The quaternion representation of the signed roles

Give the eight signed labels a product by transporting quaternion multiplication along the following assignment in the **book convention**.

$$
A\mapsto 1,\qquad B\mapsto i,\qquad C\mapsto j,\qquad D\mapsto k,
$$

Extend the assignment by signs. The [typed cocycle](../03_FORMALIZATION/D0/Representation/Omega8Q8TypedBridge.lean) lists the positive axes in order $D,C,B$. To preserve multiplication and the positive choices for $B,C$, [send](../03_FORMALIZATION/D0/Representation/OrientationZoneDescentNoGo.lean) $(i,j,k)$ to $(k,j,-i)$, since $kj=-i$. Merely exchanging $i$ and $k$ reverses this product (`D0-OMEGA8-Q8-TYPED-BRIDGE-001`).

**Which group laws fit?** Suppose $G$ has at most eight elements and some $xy\ne yx$. Require each cyclic subgroup to be invariant
under conjugation. This extra condition does not follow from M1. Given a group element, a process can compute a conjugate internally.

The commutator $z=xyx^{-1}y^{-1}$ is nontrivial. Normality of $\langle x\rangle$ puts $z=x(yx^{-1}y^{-1})$ in that subgroup. Normality of $\langle y\rangle$ puts it in the other one.

Both cyclic subgroups are proper, so each has order at most four by Lagrange's theorem. Write $z=x^i$ with $0<i<\operatorname{ord}(x)$. The first and last possible powers are
excluded. If $x$ or $x^{-1}$ belonged to $\langle y\rangle$, the pair would commute. Only order four and $i=2$ remain. Applying the same argument to $z\in\langle y\rangle$ gives $z=x^2=y^2$.

Now $xy=zyx=yx^3=yx^{-1}$. The eight words $x^i,yx^i$ for $0\le i<4$ are distinct since $y\notin\langle x\rangle$. They exhaust $G$ and multiply by the quaternion rules. Conversely,
conjugation in $Q_8$ fixes or inverts each element. See the [proof and table map](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean) (`D0-Q8-DEDEKIND-MINIMALITY-001`).

**Controls.** The [subgroup check](../04_CERTIFICATES/vp_q8_dedekind_minimality.py) finds three nonnormal subgroups in $S_3$ and four in the dihedral group of order eight. The cyclic group passes normality but commutes. A different test compares the square of
a lift. In the typed product the bit for the central sign is $x^2+xy+y^2$ on $\mathbb F_2^2$ ([`typed_square`](../03_FORMALIZATION/D0/Representation/OrientationZoneDescentNoGo.lean#L193-L210)), equal to one on every nonzero pair. The split form $xy$ vanishes at $(1,0)$ (`D0-Q8-ANISOTROPY-SELECT-001`). Excluding such directions needs a separate reason.

**On the eight labels.** In order $1,i,j,k,-1,-i,-j,-k$ use the mean projector $E_0$, the odd projector $E_4$ and $E_3=I-E_0-E_4$. The [rational matrix check](../03_FORMALIZATION/D0/UnifiedFiniteCore/Q8Terminal.lean#L47-L80) uses `native_decide` for idempotence, completeness, three ordered cross products and traces $1,4,3$ (`D0-Q8-TERMINAL-FOURIER-001`). Symmetry of the matrices gives the reverse products by transposition. The halt point of [§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) changes the mean-zero subspace.

### 01.7.1B Which operations leave the same two signs?

In $Q_8$ the commutator subgroup, the centre and the intersection of the maximal subgroups coincide.

```math
[Q_8,Q_8]=Z(Q_8)=\Phi(Q_8)=\{\pm1\}.
```

Identify $-1$ with the bit 1. Since commutators are central, multiplying either lift by a sign leaves the commutator unchanged and products in either argument add the bits. The resulting form on $Q_8/Z(Q_8)\simeq\mathbb F_2^2$ is alternating. In the basis of $i,j$, the off-diagonal entry is $a=1$ since $ij=-ji$. The [determinant](../03_FORMALIZATION/D0/Foundation/BranchSymplecticForcing.lean#L18-L34) is $-a^2=a$ (`D0-BRANCH-SYMPLECTIC-FORCING-001`). In [role coordinates](../03_FORMALIZATION/D0/Core/RoleAlternatingPairing.lean#L40-L60) the bit is 1 exactly on two distinct nonzero roles (`D0-ROLE-ALTERNATING-PAIRING-001`). Every permutation fixing $A$ preserves that condition [and hence the bit](../03_FORMALIZATION/D0/Core/RoleAlternatingPairing.lean#L71-L103) (`D0-CANONICAL-CROSS-ROLE-Z2-FLUX-001`). The calculation presupposes the plane and cannot select the group.

| object | what it records |
|---|---|
| `[Q_8,Q_8]` | The possible signs relating the products in opposite orders |
| `Z(Q_8)` | The elements commuting with every signed unit (`D0-OMEGA8-CENTER-001`) |
| `\Phi(Q_8)` | The two elements common to all three maximal subgroups |

For example, $ij=k$ while $ji=-k$. The sign cannot recover every word, since $i^4=1$ also represents the empty product. Each noncentral element generates one of $\langle i\rangle,\langle j\rangle,\langle k\rangle$. Two different such subgroups generate the whole group, so these three are exactly the maximal subgroups.

The bit above describes a group commutator. For the [real generator matrices](../03_FORMALIZATION/D0/Geometry/QuaternionMixedCurvature.lean#L90-L102), the additive commutator $G_0G_1-G_1G_0=2G_2$ and its cyclic partners have [squared Frobenius norm](../03_FORMALIZATION/D0/Geometry/QuaternionMixedCurvature.lean#L126-L144) 16, with zero for equal indices (`D0-QUATERNION-CROSS-ROLE-COMMUTATOR-ALGEBRA-001`). A spacetime interpretation needs a connection and a transport law.

### 01.7.1C Quaternion signs and the rotation interpretation

Under the unit-quaternion double cover of spatial rotations choose a unit imaginary axis $u$ and the lift $q(\theta)=\cos(\theta/2)+u\sin(\theta/2)$ starting at 1. Thus $q(\pi)^2=u^2=-1$ and

$$
q(2\pi)=-1,\qquad q(4\pi)=1.
$$

This is a rotation statement. Particle exchange statistics need a separate argument. [Omega8Center](../03_FORMALIZATION/D0/Foundation/Omega8Center.lean) checks the centre and commutator facts (`D0-OMEGA8-CENTER-001`, `vp_omega8_center_collapse.py`). For the Frattini equality, intersect the three maximal cyclic subgroups of order four.

$Q_8$ embeds in the unit quaternions. The [calculation over the integers](../03_FORMALIZATION/D0/Foundation/FrobeniusDivision3D.lean) checks the Hamilton relations and the rank of the imaginary factor (`D0-FROBENIUS-DIVISION-3D-001`, `vp_frobenius_division_3d.py`). The [classification of finite-dimensional associative real division algebras](https://arxiv.org/abs/2405.01876) is external (`ASSUMP-FROBENIUS-1877`). Choosing $\mathbb H$ and identifying its imaginary directions with measured space require further input. `D0-TOWER-STOP-NOEXT-001` has its own hypotheses.

The [route analysis](../02_REGISTRY/forcing_routes.json) distinguishes the quaternion calculation from an independent derivation of spatial dimension.

An algebra dimension, a group order and an adjacency rank can coincide while referring to different objects.

### 01.7.2 Proof cell: eight oriented terminal-role states Ω8 detector cycle

**Claim within this representation.** The [cardinality statement](../03_FORMALIZATION/D0/Core/DyadABCD.lean#L15-L17) (`D0-OMEGA8-001`) gives eight labels. With the product in [§01.7.1A](#0171a-the-quaternion-representation-of-the-signed-roles),

```math
\Omega_8=\{A,B,C,D\}\times\{+,-\}\ \cong\ Q_8,
```

where the sign implements multiplication by the central element $-1$. The direct product with the additive group of two bits would be commutative.

**Support.** In the two-port model the test forgetting the order and sign sends both separated outputs to the same occupancy vector. For port occupancies in the order $(3,4)$ it gives

```math
A\mapsto(2,0),\quad B\mapsto(0,2),\quad C,D\mapsto(1,1).
```

**Test.** To distinguish $C$ from $D$, read both addresses in order. A further reading must distinguish the two signs if both survive the halt.

**Operators.** The four relations of [§01.7](#017-four-roles-of-the-terminal-operators) give normalization, coupling and the two recurrences. Check which ones are read by the detector.

**Readout.** Specify nonnegative responses for the channels with positive total. Exchange symmetry, when imposed, restricts the two-particle sector. A channel of zero response cannot be observed in that preparation.

**Halt.** The signed output must remain accessible after the terminal step. The graph adds a distinct basepoint.

**Failure test.** If the allowed comparisons cannot distinguish the two orders, they cannot require order memory by this argument. If they do distinguish them, check whether they also require subgroup normality.

## 01.8 From eight oriented terminal-role states Ω8 to V9 and construction of the finite incidence graph

To record a separate halt state, extend the signed set by a point (`D0-CAPACITY-V9-001`). The [finite types](../03_FORMALIZATION/D0/Core/FiniteTypes.lean#L9-L37) use $V_{11}=V_9\sqcup\mathrm{Dyad}$ (`D0-CAPACITY-V11-001`) and $V_{13}=V_9\sqcup\mathrm{Role}$ (`D0-CAPACITY-V13-001`). The graph takes **disjoint copies** of all three sets.

```math
V_9=\Omega_8\sqcup\{\omega_0\}.
```

**What survives a change of labels?** Keep the four pair names and $A_+$ fixed. There are [eight ways](../03_FORMALIZATION/D0/Representation/OrientationZoneDescentNoGo.lean#L241-L277) to choose the other signs. In the book convention, preserving $BC=D$ requires the flip of $D$ to be the sum of the flips of $B,C$ modulo two. This leaves four choices. Specifying the positive member of every pair leaves one. None of this assigns a detector state to a particular graph vertex.

The [projectors on the nine points](../03_FORMALIZATION/D0/Representation/OrientationZoneDescentNoGo.lean#L279-L352) are independent of those signs. Split off the added point, the mean over the eight states, the three even contrasts and the four odd directions. To pass to functions of mean zero on all nine points, replace the first two lines by their single contrast of squared norm $8^2+8=72$.

$$
v(\omega_0)=8,\qquad v(x)=-1\quad(x\in\Omega_8),\qquad P_v=vv^\top/72.
$$

The resulting ranks are $1,3,4$. On the original eight states the [action check](../04_CERTIFICATES/vp_q8_holomorph_module.py) uses the constant line in place of the contrast. The axis cycle permutes three even character lines. Left multiplication by $i$ cycles the basis indexed by $1,i,-1,-i$. That four-dimensional span contains both even and odd vectors.

A bijective label fixed by a nontrivial sign change would identify two different points. Fixing all signs removes that particular obstruction. The table itself has exponent four and supplies no translation of order eight. See [Book 05 §05.8.V](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#058v-within-zone-labels) for a test on the response.

The following consistency check encodes the proposed capacities. Write $\Omega$ for the number of signed labels and $J_{\rm coup}$ for a further coupling penalty.

$$
J_{\rm scene}=(\Omega-8)^2+(n_1-\Omega-1)^2+(n_2-n_1-2)^2+(n_3-n_2-2)^2+J_{\rm coup}
$$

with the order constraint

$$
0<\Omega<n_1<n_2<n_3.
$$

If `J_coup` is nonnegative and vanishes at the proposed tuple, the sum of squares has the unique zero

$$
(\Omega,n_1,n_2,n_3)=(8,9,11,13).
$$

Each square specifies the required value or difference. The minimum checks consistency of the inputs 8, 1, 2, 2. See [§01.7](#017-four-roles-of-the-terminal-operators) for the signed roles and [§§01.20](#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9)–[22](#0122-candidate-return-windows-from-terminal-capacity) for the proposed capacity rule. `D0-SCENE-002` is a historical label.

The [Lucas defect](../03_FORMALIZATION/D0/Foundation/LucasDefectSign.lean#L51-L54) $\varphi^n-L_n=(-1)^{n+1}\varphi^{-n}$ explains the even shifts of [§01.6.1c](#0161c-which-implications-survive) (`D0-LUCAS-DEFECT-SIGN-001`). For a different bound, let $n$ count primitive profiles and permit every binary extension of rank $1\le k\le n$. Then $9+2^k\le13$ for every allowed $k$ [exactly when](../03_FORMALIZATION/D0/Synthesis/DetectionSceneBoundEquivalence.lean#L103-L128) $`n\le2`$ (`D0-DETECTION-SCENE-BOUND-EQUIVALENCE-001`). If history is an independent readable coordinate, the third rank gives $9+8=17$. The detector and the extension rule both matter.

The [incidence rule](../03_FORMALIZATION/D0/Synthesis/CarrierForcing.lean#L13-L38) excludes every within-zone edge and includes every cross-zone edge (`D0-CARRIER-FULL-FORCING-001`). Forbidding loops at individual vertices would still allow edges between neighbours in one zone. On [three pairs](../04_CERTIFICATES/vp_carrier_full_forcing.py) the independent swaps give six unordered nonloop orbits. The 64 invariant simple graphs include eight with all cross-edges and just one of those has no internal edges. With the full rule,

$$
\Omega_8\rightarrow (V_9,V_{11},V_{13})\rightarrow K(9,11,13).
$$

For the selected scene the vertex, edge and triangle counts are

$$
|V|=33, \qquad |E|=9\cdot11+9\cdot13+11\cdot13=359,
\qquad
|T|=9\cdot11\cdot13=1287.
$$

For positive integers $a\le b\le c$ the individual counts admit [91, 19 and 10 triples respectively](../04_CERTIFICATES/vp_scene_invariant_overdetermination.py). [Any two counts](../03_FORMALIZATION/D0/Synthesis/SceneInvariantOverdetermination.lean#L97-L110) together select $(9,11,13)$ (`D0-SCENE-INVARIANT-OVERDETERMINATION-001`). Changing the edge count to 360 at fixed vertex count gives both $(9,12,12)$ and $(10,10,13)$. Now take $A$ to be the rational adjacency matrix. Its rows are constant within each part, and choosing one vertex per part gives a [principal minor of determinant 2](../03_FORMALIZATION/D0/Claims/Signature31Split.lean#L77-L112). Hence

$$
|V|=33,\qquad \operatorname{rank}(A)=3,\qquad \operatorname{nullity}(A)=30,\qquad \gamma=\frac{\operatorname{nullity}(A)}{\operatorname{rank}(A)}=10.
$$

A [basis of the kernel](../04_CERTIFICATES/vp_kernel_zone_split.py) consists of the $8+10+12$ differences from one fixed vertex per part. The degree on a part of size $s$ is $33-s$, giving

$$
d_9=24,\qquad d_{11}=22,\qquad d_{13}=20.
$$

**From records to the graph.** For the converse test, attach a history to each sampled site. Require an edge exactly when the verified comparison of [§01.1](#011-standard-language-reading-of-the-foundation) distinguishes their full future profiles. Then equal-profile classes are the parts. [`verified_scene`](../03_FORMALIZATION/D0/Synthesis/VerifiedScene.lean#L245-L266) recovers their sizes if there are exactly 7,722 oriented closed three-step walks and, for example, 660–724 directed edges. [Book 02 §02.34a](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234a-operator-recognition-without-a-preselected-tripartite-class) gives a second sufficient range using two-step walks. Deriving these readings from the proposed graph checks consistency only. They need independent justification to select the graph for action, matter, gravity or cosmology.

### 01.8.1 Homology reads the quotient scene, not a preferred label

Take the clique complex of the complete tripartite graph. Each triangle uses one site from each part, so there is [no tetrahedron](../03_FORMALIZATION/D0/Combinatorics/Tripartite.lean#L16-L26) (`D0-NCG-INDEX-001`).
The graph alone has no two-chains. Here the triangles are filled and $\partial_3=0$. Start with the top Betti
number and vertex count. Locally $p,q,r$ denote nonnegative integers, each one less than a part size.

$$
K(p+1,q+1,r+1),\qquad p\le q\le r.
$$

Consider two readings of this complex,

$$
|V|=33,\qquad
\beta_2=\dim_{\mathbb Q}\ker\partial_2=960
$$

which have a unique preimage in this ordered class,

$$
(p,q,r)=(8,10,12),
\qquad
(|V_1|,|V_2|,|V_3|)=(9,11,13).
$$

The [boundary calculation](../03_FORMALIZATION/D0/Topology/GenericTripartiteHomology.lean#L930-L945) gives $\beta_2=pqr$. With $p+q+r=30$ and the given order, the two readings define an
[`M1Forced` answer](../03_FORMALIZATION/D0/Synthesis/M1HomologicalSceneReading.lean#L72-L111) in this class (`D0-M1-HOMOLOGICAL-SCENE-READING-001`). For $(p,q,r)$ the vertex
constraint alone permits $(7,10,13)$, and the Betti constraint alone permits $(8,8,15)$. If
the number of zones is free, sizes $(3,5,9,16)$ give the same sum 33 and reduced product 960. The top simplices now have dimension three, so this is a collision of numerical inputs across different dimensions.

In the [three-level calculation](../03_FORMALIZATION/D0/Synthesis/HodgeThreeLevelSpectrum.lean#L63-L96) (`D0-HODGE-THREE-LEVEL-SPECTRUM-001`) powers of $x$ label eigenvalues and coefficients count multiplicities. Here $P_2=(8+x^9)(10+x^{11})(12+x^{13})$ and $P_0=1+12x^{20}+10x^{22}+8x^{24}+2x^{33}$.
The polynomial identity $P_1=(P_0-1)+(P_2-960)$ gives $P_0-P_1+P_2=961$. The spectral interpretation of $P_1$ additionally uses the [exact and coexact splitting](../03_FORMALIZATION/D0/Geometry/SceneHodgeDecomposition.lean#L125-L163).
On edges, $\Delta_1=\partial_1^{\mathsf T}\partial_1+\partial_2\partial_2^{\mathsf T}$. Since $\partial_1\partial_2=0$, the maps $\partial_1^{\mathsf T}$ and $\partial_2$ carry positive modes from their respective neighbours with unchanged eigenvalues. Their orthogonal images have dimensions $33-1$ and $1287-960$, accounting for all 359 edges.

To replace the supplied vertex count
by operator data,
use the spectrum of

$$
\Delta_2=\partial_2^{\mathsf T}\partial_2
$$

on rational triangle chains with the oriented simplices orthonormal. Count each distinct eigenvalue with its multiplicity and set

$$
D=\dim C_2,\qquad
H=\dim\ker\Delta_2,\qquad
M_2=\sum_{\lambda\in\operatorname{spec}(\Delta_2)}
       \operatorname{mult}(\lambda)\lambda^2.
$$

[Applying](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L259-L313) $`\Delta_2`$ adds three sums, each over one vertex with the other two fixed. In a factor of size $a$ the sum has eigenvalue $a$ on constants and 0 on the $a-1$ differences. Tensor products give a basis and the three eigenvalues add. For zone sizes
$a=p+1,b=q+1,c=r+1$ this gives

$$
D=abc,\qquad
H=(a-1)(b-1)(c-1),\qquad
M_2=D(a+b+c+6).
$$

Summing the squares gives $D(a+b+c)$ from the three diagonal terms and $6D$ from the cross terms. Expanding $H=T-E+V-1$ then gives the [three counts](../03_FORMALIZATION/D0/Synthesis/TopHodgeSpectralSceneReconstruction.lean#L79-L162).

$$
T=D,\qquad
V={M_2\over D}-6,\qquad
E=T+V-1-H.
$$

Equivalently, it recovers the root multiset of

$$
x^3-Vx^2+Ex-T.
$$

For the [source spectrum](../03_FORMALIZATION/D0/Topology/GenericTripartiteTopHodgeSpectrum.lean#L345-L367) the data are

$$
(D,H,M_2)=(1287,960,50193)
$$

and the reconstruction gives

$$
(V,E,T)=(33,359,1287),\qquad
x^3-33x^2+359x-1287=(x-9)(x-11)(x-13).
$$

**In this case the second moment alone suffices.** In the positive complete tripartite family
$M_2=50193$ [fixes the multiset](../03_FORMALIZATION/D0/Synthesis/TopHodgeSpectralSceneReconstruction.lean#L245-L307) $`\{a,b,c\}=\{9,11,13\}`$.
[Book 02, §02.34](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234-master-evolution-and-φ-quasicrystal-proof-spine) gives the divisor argument
(`D0-TOP-HODGE-SPECTRAL-SCENE-RECONSTRUCTION-001`).

The [general inverse and controls](../03_FORMALIZATION/D0/Synthesis/TopHodgeInverseSpectralRigidity.lean#L133-L217) use all three coordinates (`D0-TOP-HODGE-INVERSE-SPECTRAL-RIGIDITY-001`). Dropping $D$ permits both $(3,17,22)$ and $(4,8,33)$. Dropping $M_2$ permits $(2,15,15)$ and $(3,3,50)$.
Dropping $H$ permits $K(2,6,6)$ and $K(3,3,8)$, with $D=72$ and $M_2=1440$ but $H=25$ and $H=28$ respectively.

The number of parts matters for the one-moment test. With $k\ge2$ positive parts, each top simplex has diagonal
entry $k$ in the top Laplacian and $\sum_i(n_i-1)$ neighbours sharing a facet. Each contributes one squared off-diagonal entry to the trace of the square.
Thus $M_2=(\prod_i n_i)(k^2+\sum_i(n_i-1))$. For $K(1,1,1,3,117)$ this is also $351\cdot143=50193$.

**At the stated values two products suffice, even with no prescribed number of zones.** Suppose a list of natural sizes satisfies
```math
\prod_i n_i=1287,\qquad \prod_i(n_i-1)=960.
```
Each part divides $1287=3^2\cdot11\cdot13$ and exceeds one. Among the divisors greater than one, only 11 gives
$5\mid n_i-1$ and only 13 gives $3\mid n_i-1$. Since $5$ and $3$ divide 960, both parts occur.

The remaining products are 9 and 8. If a part $a$ has remaining cofactor $b$, reducing all
factors by one gives at most $(a-1)b=9-b$. Hence $b=1$, and 9 is the only remaining part. The
[proof for arbitrary lists](../03_FORMALIZATION/D0/Synthesis/ZoneCountCompleteness.lean#L74-L145) (`D0-ZONE-COUNT-MULTIPLICATIVE-001`)
recovers exactly three parts up to permutation. Applying this test
to a physical scene requires independent reasons for both products.

The spectral triple also determines the normalized quotient up to a permutation of coordinates. This uses the prescribed random walk on the
three parts. For a positive complete tripartite scene write

$$
V=a+b+c,\qquad E=ab+ac+bc,\qquad T=abc
$$

and let $L=I-M$. In row $i$ of the [equitable quotient](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L72-L90), set $M_{ii}=0$ and $M_{ij}=n_j/(V-n_i)$ for $j\ne i$, with $(n_1,n_2,n_3)=(a,b,c)$.
For positive sizes each pair sum is nonzero.
The [determinant calculation](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L153-L173) then gives

$$
\det(xI-L)
  =x\left(x^2-3x+\frac{2VE}{VE-T}\right),
\qquad
VE-T=(a+b)(a+c)(b+c)>0.
$$

The factor $x$ comes from the constant vector, since $M\mathbf 1=\mathbf 1$.
The data $V,E,T$ determine both coefficients of the remaining quadratic. For
$(D,H,M_2)=(1287,960,50193)$ the active product is

$$
\frac{2VE}{VE-T}=\frac{359}{160},
$$

so the active factor is exactly

$$
x^2-3x+\frac{359}{160},
$$

the characteristic polynomial of the two-mode $S_{DE}$ transfer
(`D0-TOP-HODGE-NORMALIZED-QUOTIENT-SPECTRUM-001`). [Lean](../03_FORMALIZATION/D0/Synthesis/TopHodgeNormalizedQuotientSpectrum.lean#L317-L369) compares the determinants.
For the actual change of coordinates see [Book 08 §08.12.5](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08125-exact-normalized-conjugacy).
Scaling an intertwiner by two preserves the intertwining equation.
Equal $D,M_2$ alone need not even give the same active quadratic.
$K(2,6,6)$ and $K(3,3,8)$ have active products $35/16$ and $266/121$.
Thus $H$ matters for the generic reconstruction.

To check how normalization affects the product, put

$$
d_a=b+c,\qquad d_b=a+c,\qquad d_c=a+b,\qquad
S=ad_a+bd_b+cd_c=2E
$$

and let $\delta=2VE/(VE-T)$ be the coefficient of $x$ in $\det(xI-L)$, hence
the product of its two nonzero eigenvalues. In the [tensor basis](../03_FORMALIZATION/D0/Synthesis/TopHodgeKirchhoffStationaryBridge.lean#L86-L134) multiply all positive eigenvalues of $\Delta_2$ with multiplicities.
Modes with one constant factor contribute $K_{\rm low}=a^{(b-1)(c-1)}b^{(a-1)(c-1)}c^{(a-1)(b-1)}$. Those with two or three constant factors contribute

$$
K_{\rm high}
  =(a+b+c)d_a^{a-1}d_b^{b-1}d_c^{c-1}.
$$

Since $\delta=(a+b+c)S/(d_ad_bd_c)$ we have

```math
K_{\rm high}
 =\delta\,\frac{d_a^a d_b^b d_c^c}{S},
```

and consequently

```math
\operatorname{pdet}^{+}(\Delta_2)
 =K_{\rm low}\,
   \delta\,\frac{d_a^a d_b^b d_c^c}{S}
```

from the [product identity](../03_FORMALIZATION/D0/Synthesis/TopHodgeKirchhoffStationaryBridge.lean#L253-L289)
(`D0-TOP-HODGE-KIRCHHOFF-STATIONARY-BRIDGE-001`). The stationary row of $M$ can be taken as $(ad_a,bd_b,cd_c)$.
Its sum is $S$. A common scaling of all part sizes leaves $M$ unchanged
and can change the degree product.
For instance $K(1,1,1)$ and $K(2,2,2)$
have the same $\delta=9/4$ but $K_{\rm high}$ changes from $3$ to
$384$. This rules out recovery from $\delta$ alone. It leaves open other ways of supplying scale.

**Which Laplacian gives this cofactor?** Return to the full, unnormalized graph Laplacian $L_G=\operatorname{diag}(\deg)-A$.
On the [complete tripartite graph](../03_FORMALIZATION/D0/Synthesis/CompleteTripartiteMatrixTreeBridge.lean#L192-L268), Lean deletes the row and column of the first vertex in part $a$,
retaining the original degrees. For this minor,

$$
\det\widehat L_{K(a,b,c)}
  =(a+b+c)d_a^{a-1}d_b^{b-1}d_c^{c-1}
  =K_{\rm high}
$$

by a diagonal factorization followed by a correction of rank at most three.
After factoring out $d_a^{a-1}d_b^b d_c^c$, the [compressed determinant](../03_FORMALIZATION/D0/Synthesis/CompleteTripartiteMatrixTreeBridge.lean#L419-L464) is $(a+b+c)/(d_b d_c)$
(`D0-COMPLETE-TRIPARTITE-LAPLACIAN-COFACTOR-BRIDGE-001`).
This proves the cofactor formula without enumerating trees. In particular, the minor still counts connections to the removed site in its diagonal.
Equating its determinant with the number of spanning trees requires
the combinatorial Matrix–Tree theorem.
The cited Lean result ends at the determinant.

A unique answer to a symmetry-invariant question must be fixed by each
allowed symmetry (`D0-EQUIVARIANT-M1-001`,
[`m1_forced_is_fixed_under_symmetry`](../03_FORMALIZATION/D0/Foundation/EquivariantM1.lean#L35-L55)).
For every vertex there is a transposition in $S_9\times S_{11}\times S_{13}$ moving it.
So an invariant predicate cannot force a particular vertex
([`no_invariant_m1_forced_scene_vertex`](../03_FORMALIZATION/D0/Synthesis/M1HomologicalSceneReading.lean#L191-L233)). A complete labelling would also
have to survive a transposition (`D0-CANONICAL-WITHIN-ZONE-SELECTOR-M1-NOGO-001`). A label that is fixed under that swap must agree at its two sites, contradicting injectivity.

The unordered part sizes can still be read.
Writing $(9,11,13)$ chooses the increasing order.
For the one-moment calculation we assume the positive complete tripartite family and
$M_2=50193$. This numerical input does not follow from M1 alone.

**Which vertex questions survive?** Take the [30 adjacent swaps](../03_FORMALIZATION/D0/Foundation/InvariantMinimal.lean#L103-L184) in the ordered list of sites.
The list omits swaps across the two part boundaries. Each remaining move preserves the degree.
Conversely, two vertices of equal degree lie in the same interval,
and successive swaps join them (`D0-ZONE-CONNECTIVITY-001`).
Thus every classifier fixed by these swaps that separates unequal
degrees has exactly three fibres. The physical choice of classifier and allowed symmetries remains open (`D0-P-INVARIANT-MINIMAL-001`).
A constant classifier shows why separation matters.

Graph automorphisms preserve degrees. Every swap inside a part is
itself an automorphism. A rational vertex function is therefore
invariant precisely when it is constant on the degree fibres.
On these three fibres Lagrange interpolation gives
```math
\bigl(\mathbb Q^V\bigr)^{\mathrm{Aut}(K)}
=\mathbb Q[\deg]
=\operatorname{span}_{\mathbb Q}\{1,\deg,\deg^2\}.
```

For each such function there is a unique triple $(a,b,c)$ with
$f(v)=a+b\deg(v)+c\deg(v)^2$. The values $20,22,24$ determine the
three coefficients. Two degrees would admit different quadratics
with the same restriction (`D0-SCENE-DEGREE-INVARIANT-ALGEBRA-001`,
[`degree_generates_full_invariant_algebra`](../03_FORMALIZATION/D0/Foundation/InvariantAlgebraDegree.lean#L161-L225)).

**Inclusion and equality.** For a unital rational subalgebra of vertex functions, put $v\sim w$ when all its functions agree at $v,w$. On a finite set the algebra
contains exactly the functions constant on these [classes](../03_FORMALIZATION/D0/Foundation/PartitionAlgebra.lean#L128-L159)
(`D0-PARTITION-ALGEBRA-001`). If it separates unequal degrees, it therefore
contains the whole invariant algebra above. If the swaps also fix every
member individually, the two algebras are equal by
[`minimal_degree_algebra`](../03_FORMALIZATION/D0/Foundation/InvariantAlgebraDegree.lean).
Stability of the algebra as a set is weaker. All vertex functions form
a stable algebra, including single-vertex indicators that the swaps move.
A retained address can change the allowed swaps. The physical preparation
must establish which addresses are available.

**From degree fibres to the quotient.** For $`D_*=\{20,22,24\}`$ and $`d\in D_*`$ evaluate $`\prod_{e\in D_*\setminus\{d\}}\frac{x-e}{d-e}`$ at the diagonal degree matrix.
The resulting [three projectors](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L53-L147)
recover the degree fibres. In degree order $24,22,20$ their sizes are $9,11,13$. Use the three indicator columns
for $C:\mathbb Q^3\to\mathbb Q^{33}$ and let $R_{iv}=C_{vi}/n_i$ for part size $n_i$. The lift and averaging restriction
$R:\mathbb Q^{33}\to\mathbb Q^3$ choose no representative vertex and obey

$$
RC=I_3,\qquad CR=P_{\rm Reynolds}.
$$

Compression by $R(-)C$ recovers the quotient adjacency,
degree, random walk and normalized Laplacian. For $L_{\rm full}=I-\operatorname{diag}(\deg)^{-1}A$ the walk first averages on each part, so

```math
L_{\rm full}=(I-CR)+C\,L_{\rm quot}\,R,
```

and $I-CR$ is an exact two-sided eigenvalue-one block
([`D0-INTRINSIC-QUOTIENT-RECONSTRUCTION-001`](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L476-L514)). Combining this with the
stationary/active quotient split gives three pairwise-annihilating projectors
of traces $30,1,2$ and the exact operator factorization

$$
\mathbb Q^{33}=A_{30}\oplus S_1\oplus D_2,\qquad
L_{\rm full}\simeq I_{30}\oplus 0\oplus T_{S_{DE}}.
$$

Use the [embedding](../03_FORMALIZATION/D0/Synthesis/PhasonActiveSceneConjugacy.lean#L61-L112) $`X`$ and retraction $`Y`$ on the quotient. The three projectors are $I-CR$, $C(I-XY)R$ and $CXYR$. The [full operator identity](../03_FORMALIZATION/D0/Synthesis/AutomorphismHodgeSDEDecomposition.lean#L457-L518) uses the active coefficient
$359/160$ recovered above
(`D0-AUTOMORPHISM-HODGE-SDE-DECOMPOSITION-001`). For this normalized walk the three summands and the
active similarity class are intrinsic. Neither a basis on the active plane nor
physical names for the degree fibres follow from this decomposition. [Book 08 §08.12.4](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08124-why-the-unnormalized-cubic-cannot-supply-the-same-operator) explains why the unnormalized adjacency has a different polynomial.

**Can a permutation change the sign on top homology?** Within-zone relabellings act on
the actual integral top-homology lattice

```math
H_2\!\left(\operatorname{Cl} K(9,11,13)\,;\mathbb Z\right)\cong\mathbb Z^{960}
```

of the clique complex $\operatorname{Cl} K$ by pullback of 2-chains. In the octahedral basis the action matrix is
the triple Kronecker product of the three augmentation-zero permutation
actions. Denote their reduced matrices by $A,B,C$. The determinant on top homology is

```math
\det(A)^{10\cdot12}\,
\det(B)^{8\cdot12}\,
\det(C)^{8\cdot10}=+1
```

for every triple of permutations in $S_9\times S_{11}\times S_{13}$. Each reduced integral
determinant is $\pm1$, while all three exponents are even
(`D0-SCENE-TOP-HOMOLOGY-ORIENTATION-TRIVIAL-001`, Lean
[`scene_topHomologyAction_det_one`](../03_FORMALIZATION/D0/Topology/SceneTopHomologyOrientation.lean#L233-L292)).
The action on the determinant line of $H_2$ is therefore trivial. It cannot distinguish
the two signs of a role exchanged by a within-zone permutation. For comparison, in
the octahedral complex of $K(2,2,2)$ a swap in one zone acts
with determinant $-1$. The difference comes from the parity of the products
of the reduced sizes.

### 01.8.2 Scene-free class selection by comparison statistics

Let $n_i$ be positive integers, $N=\sum n_i$ and $P_j=\sum(n_i/N)^j$. For $j\ge2$, this is the probability of one common label in $j$ independent uniform draws from the $N$ sites. At $N=33$ and $P_2=371/1089$, [17 unordered partitions](../04_CERTIFICATES/vp_scene_free_class_selection.py) qualify. The unique minimizer of $P_3$ and its value are (`D0-SCENE-FREE-PARTITION-SELECTOR-001`)
```math
(n_1, n_2, n_3) = (9, 11, 13),\qquad P_3 = \frac{4257}{35937} = \frac{43}{363}.
```
**Why just three classes?** For integer $m\ge9$, fix $\sum n_i=3m$ and $\sum n_i^2=3m^2+8$. Matching or beating the cube sum $3m^3+24m$ of $(m-2,m,m+2)$ gives $\sum f(n_i)\le35m-32$ by expansion with $f(x)=x(2x-2m-1)^2$. On $[1,m-3]$ the excess above the chord is $(x-1)(m-3-x)(4(m-x)+12)\ge0$. Both endpoints exceed the bound. Every part is at least $m-2$, so four cannot fit. One or two parts would give $9m^2\le2(3m^2+8)$ by Cauchy. The three integral deviations sum to zero with squares summing to eight, forcing $-2,0,2$. See [`cubic_minimum`](../03_FORMALIZATION/D0/Synthesis/ZoneCountCompleteness.lean#L173-L262).

**Why cubes?** Take $L\ge2$ independent uniform draws with replacement. Let $\hat U_2$ be the mean of the $\binom L2$ pair-match indicators. Each has mean $P_2$. For any pair there are $2(L-2)$ others sharing a draw, with joint expectation $P_3$. Disjoint pairs are independent. Counting ordered covariance terms gives ([`D0-COMPOSITIONAL-U-STATISTICS-VARIANCE-001`](../04_CERTIFICATES/vp_compositional_statistics_and_native_size.py#L15-L42))
```math
\operatorname{Var}(\hat U_2) = \frac{2}{L(L-1)}P_2(1 - P_2) + \frac{4(L-2)}{L(L-1)}(P_3 - P_2^2).
```
At fixed $P_2$, variance increases strictly with $P_3$ for $L\ge3$. Two draws give a tie. The graph additionally requires the rule joining exactly the pairs in different classes.

**Why charge for capacity?** Uniform replication leaves $n_i/N$ unchanged. Couple the label draws identically, so even adaptive choices based only on earlier matches see the same answers. At the same $P_2$, $(61,83,87)$ uses 231 atoms and has smaller $P_3$. For two independent copies the nine sizes $n_i n_j$ have cube sum 18,122,049. The [competing sizes](../04_CERTIFICATES/vp_compositional_statistics_and_native_size.py#L51-L77) $(73,99,99,117,117,143,143,145,153)$ lower this by 110,592 at the same total 1089 and square sum 137,641. They change the preparation (`D0-NATIVE-SIZE-COMPOSITIONAL-LIMIT-NOGO-001`).

**One conditional solution.** For $\rho_L=\operatorname{Var}(\hat U_2)/P_2^2$, charge (`D0-FINITE-COST-COMPOSITIONAL-SELECTOR-001`)
```math
\mathcal C_{\lambda, L} = \log N + \lambda \log(1 + \rho_L),\qquad 0 < \lambda \le 1.
```
At $P_2=371/1089$ and $L\ge3$, [the unique minimizer up to order](../03_FORMALIZATION/D0/Synthesis/ZoneCountCompleteness.lean#L341-L380) over all positive integer capacities is $(9,11,13)$. The reduced denominator forces $33\mid N$, while the triple costs strictly less than $\log 66$. See [Book 02 §02.34b](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234b-scene-selection-from-comparison-statistics-without-rank-bounds). The choice of cost and attainment by the actual process remain assumptions.

### 01.8.3 Typed memory from future continuations and atomicity boundary

In the [write model](../04_CERTIFICATES/vp_typed_memory_and_atomicity.py#L11-L76) (`D0-TYPED-MEMORY-CONTINUATION-MINIMALITY-001`), start with $r$ blank lines. Each command overwrites one chosen line with a letter from an alphabet of size $q\ge1$. A read reports the tuple if complete and a single failure symbol otherwise. All partial assignments are reachable. For any unequal pair, keep a differing line untouched and write 0 on every other line. Reading now distinguishes them. Hence the minimal deterministic memory, up to renaming reachable states, is
```math
M_r \simeq \{\bot, 0, \ldots, q-1\}^r,\qquad |M_r| = (q+1)^r.
```
For two binary lines at most one future write suffices. The two records $(\bot,\bot),(0,\bot)$ both fail now. Writing 0 on the second line separates them. Merging all incomplete records gives five snapshots instead of nine continuation states. On the eight nonempty partial assignments the swap fixes $(0,0),(1,1)$. On signed complete assignments it fixes both pairs with either sign. Thus there is no swap-equivariant bijection. [The check](../04_CERTIFICATES/vp_typed_memory_and_atomicity.py#L127-L174) tests $q=2,3$ and $0\le r\le4$ and distinguishes masks from orbits of whole records ([§01.22a](#0122a-two-channel-origin-of-the-scene-toral-return-groups-and-typed-preparation)).

### 01.8.4 Compositional multi-register algebra, AF-tower and reference frame threshold

Let $H=\mathbb C^{33}$ and let $G=S_9\times S_{11}\times S_{13}$ permute its vertex basis. For the diagonal action on $H^{\otimes k}$ write $\mathcal A_k=\operatorname{End}_G(H^{\otimes k})$ (`D0-COMPOSITIONAL-SCENE-ALGEBRA-TOWER-001`). Matrix entries must be constant on orbits of ordered pairs of $k$-tuples, with one free value per orbit. Thus $\dim\mathcal A_1=12$ and $\dim\mathcal A_2=309>12^2$. A tuple with trivial pointwise stabilizer must name all but at most one vertex per zone, since two omitted vertices can be swapped. Naming $8+10+12=30$ distinct vertices in this distribution suffices.

**Blocks at two copies.** Let $W_i$ be the zero-sum subspace in zone $i$. The three constant lines and three $W_i$ give $H$. In $H^{\otimes2}$ the trivial constituent occurs 12 times, each $W_i$ seven times, each $W_i\otimes W_j$ for $i<j$ twice, and the six constituents from $\wedge^2W_i$ and $\operatorname{Sym}^2W_i-\mathbf1-W_i$ once each. Thus $\mathcal A_2\simeq M_{12}(\mathbb C)\oplus M_7(\mathbb C)^{\oplus3}\oplus\mathbb C^6\oplus M_2(\mathbb C)^{\oplus3}$.

[The exact check](../04_CERTIFICATES/vp_compositional_closure_spectral_limit.py) computes character inner products using fixed points and two-cycles. Each of the 13 integral virtual characters has norm one, so it is an irreducible character up to sign. Positive dimension fixes the sign and orthogonality distinguishes the constituents. The multiplicities exhaust $33^2$ dimensions. [Book 02 §02.34c](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234c-covariant-active-archive-channels-memory-dimension-31-and-degree-preservation) specifies the tower and its scale.

## 01.9 Internal causality and the single line/tick section

The internal metrological section is defined before SI calibration:

$$
\ell_0=1,\qquad \tau_0=1,
$$

and therefore

$$
\boxed{c_{D0}=\ell_0/\tau_0=1.}
$$

This fixes units. Showing that a measured propagation speed has the same value requires the dynamics of the measured signal. The [SI calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) defines the line length from the tick duration and the supplied value of $c$.

$$
\ell_0^{\rm SI}=c_{\rm SI}\tau_0^{\rm SI},\qquad \ell_0^{\rm SI}/\tau_0^{\rm SI}=c_{\rm SI}.
$$

In the proposed photon representation the return map is taken to be the identity.

$$
T_B^\gamma=I,
\qquad
D_B^\gamma=T_B^\gamma-I=0,
$$

so

```math
m_\gamma^2\propto \|D_B^\gamma\gamma\|^2=0.
```

The zero follows within that choice of operator and mass formula. See the [terminal model](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#045-terminal-matter-triad). Identifying a neutral return with a neutrino also requires a [choice of probe](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0449-neutrino-as-neutral-bulk-phason-wave).

## 01.10 Boundary, mass forgetting and cross-book placement

The following quantities enter later comparisons. Read each formula with its own inputs before using it elsewhere. Keep these comparison data out of the construction of the graph.

| object | assumption or use | source |
|---|---|---|
| boundary residual $r_\partial$ (historical label) | the chosen sum of two squares fixes $r_*$ at its minimum | [§03.7](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#037-boundary-curvature-and-interaction-information-cell) |
| baryon-boundary coefficient $I_B$ and mass factor $q_{\rm mass}$ | $I_B=I_*/24$ follows after solving for $I$. The mass factor is defined separately | [§03.19.2](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03192-solving-the-coupled-boundary-problem) |
| residual threshold $I_{12}$ | a choice of resolution. Compare $\mathcal I_{12}=\delta_0^{12}$ for higher curvature | [§02.10.1](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02101-proof-cell-finite-φ-runtime-and-terminal-quotient-ideal), [§07.10](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0710-a-proposed-threshold-for-higher-curvature) |
| electron coefficient $C_e=1/38$ | the two traversals each count the turn once | [§03.18](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0318-counting-the-terminal-cycle), [§03.19.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) |
| non-reduced Compton section and $\Lambda_{\rm act}$ | full cycle with $h$ and a calibrated rest energy | [§03.6](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#036-single-full-cycle-action-section) |
| finite circle parameter $\pi_0$ | compare the prescribed angle with $\pi$ after $N$ cycles | [§04.6.π](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#046π-the-structural-angle-and-its-normalization), [§07.11](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0711-finite-phase-and-newton-calibration) |


## 01.11 Operational scope

These three conventions specify the intended physical interpretation.

### 01.11.1 No interaction without information

D0 counts an interaction as physical only if it can alter or constrain an addressable registration. A narrower [record theorem](../03_FORMALIZATION/D0/Foundation/InformationConnectivity.lean#L63-L156) (`D0-INFORMATION-CONNECTIVITY-001`) applies when records copy values faithfully. An observed value fixes every value connected to it by a chain of copies. If at least two values are possible, changing the value on a disconnected component leaves the observation intact. This tests what the observer can assert. Graph connectivity in [§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) uses a different relation.

### 01.11.2 No information without detector/register

A bare information line is not a physical event. It becomes physical only through finite detector response.

### 01.11.3 Particles are not the bottom layer

Particles are stable re-detection classes over finite detector records. They are not primitive objects of BOOK_01.

## 01.12 Active guardrails

1. Derive `φ` under the explicit weighting and stopping assumptions of [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21).
2. Do not use `\delta_0=\varphi^{-3}`. The active convention is `\delta_0=1/(2\varphi^3)`.
3. Distinguish the signed role set $\Omega_8$, the part $V_9$ obtained by adding a halt point and the graph on three disjoint parts.
4. State which scene data select `K(9,11,13)` and why the intended application provides them.
5. Do not introduce a second scale anchor. `c_{D0}=1`, `\ell_0=1`, `\tau_0=1` are internal; SI values are section maps.
6. Do not treat bridge formulas like `q_{mass}`, `I_B`, `38`, or `\pi_0` as foundation primitives. They are preserved here as cross-references.

## 01.13 Claim coverage from theorem database

| Reference | What to check |
|---|---|
| `D0-FOUND-001` | [Uniqueness](../03_FORMALIZATION/D0/Core/Phi.lean#L51-L69) for $0<p<1$ with $p+p^2=1$. The root in [§01.14](#0114-integrated-theorem-φ-rigidity-and-dimension-graded-detector-quantum) is its reciprocal. |
| `D0-FOUND-002` | Historical label for a record split |
| `D0-SCENE-001` | Counts on the specified complete tripartite graph |
| `D0-SCENE-002` | Historical label for the consistency polynomial `J_scene` in [§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) |
| `D0-METRO-001` | Historical label for the line/tick convention |
| `D0-METRO-002` | [Calibration check](../04_CERTIFICATES/vp_calibration_dag_and_lambda_section_rigidity_20260522.py) using a supplied electron rest energy |

## 01.14 Integrated theorem: φ-rigidity and dimension-graded detector quantum

Can a change in the positive parameter $x$ be compensated by a later convention? Keep the two weights $p_+(x)=x^{-1}$ and $p_-(x)=x^{-2}$, their required sum of one and the following expressions for the same half-gap.

Let

```math
C(x)=x^2-x-1,
```

and compare the three detector definitions which coincide at the φ point:

```math
p_+(x)+p_-(x)=x^{-1}+x^{-2},
```

```math
\delta_{split}(x)=\frac{x^{-1}-x^{-2}}2,
\qquad
\delta_{linear}(x)=x-\frac32,
```

```math
\delta_{norm}(x)=\frac{x^{-1}-x^{-2}}{2(x^{-1}+x^{-2})}.
```

At

```math
x=\varphi,
\qquad
\varphi^2-\varphi-1=0,
\qquad
\varphi^{-1}+\varphi^{-2}=1,
```

these definitions collapse to the same detector quantum

```math
\delta_0=\frac{\varphi^{-1}-\varphi^{-2}}2
=\varphi-\frac32
=\frac1{2\varphi^3}.
```

Multiplying the normalization equation by $x^2$ gives $C(x)=0$. Of its two roots only $\varphi$ is positive. Thus the normalization already determines $x$ before any comparison of half-gaps. Renormalizing arbitrary positive weights instead would remove this constraint.

### Related calculations with the same root

Track their common premises in [forcing_routes.json](../02_REGISTRY/forcing_routes.json).

- **Algebra.** The conjugate roots $\varphi,1-\varphi$ have [sum 1 and product −1](../04_CERTIFICATES/vp_vieta_galois_abcd.py). Their sum and product are invariant under conjugation.
- **Arithmetic.** The convergents of $[1,1,\ldots]$ are successive Fibonacci ratios. For $\varphi^{-2}=[0,2,1,1,\ldots]$ the [numerical check](../04_CERTIFICATES/vp_v1142_hurwitz_phi_phase_rigidity.py) tests twelve entries and the last scaled error.
- **Dynamics.** The recursion `r ↦ 1+1/r` has this unique positive fixed point [^b01-33].
- **Representation.** The quaternion and lattice comparisons of [Book 02 §02.18](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0218-sensitivity-and-uniqueness) require additional maps.

The first three calculations use the same quadratic relation. They cannot be counted as independent physical tests.

The proposed correspondence between M1 and the phase needs a selector on the class of rotations. Nonperiodicity alone leaves many choices [^b01-34].

### Distance from the fair binary distribution

Compare the following normalized binary laws.

- The symmetric pair `(1/2,1/2)`.
- The ordered pair `(φ⁻¹,φ⁻²)` of [§01.6](#016-minimal-positive-response-closure-and-the-equation-pp21).

The total variation distance is

```math
\delta_0=\Bigl|\tfrac12-\varphi^{-1}\Bigr|=\frac{\sqrt5-2}2=\varphi-\frac32=\frac1{2\varphi^3}.
```

This distance is unchanged if both labels are exchanged. Algebraic conjugation is a different operation. For example, the conjugate of `φ⁻¹` is negative.

A proposed application assigns the following value to a CP parameter.

```math
\bar\eta=3\,\delta_0.
```

This identification remains a proof target. A nonzero bias in a two-letter model alone establishes no matter–antimatter asymmetry.

### Dimension-graded detector quantum

To check which input gives the unit value in [§01.6.2](#0162-recursive-distinguishability-and-the-detector-ladder), keep the full gap and let the step factor be $g>0$.

```math
Q_g(D)=2\delta_0 g^{D-1},\qquad Q_g(4)=(g/\varphi)^3.
```

Hence $Q_g(4)=1$ exactly for $g=\varphi$. With that choice $Q=Q_\varphi$ and $\varphi>1$ gives

```math
Q(D)<1\quad(D<4),
\qquad
Q(4)=1,
\qquad
Q(D)>1\quad(D>4).
```

The [integer identity](../03_FORMALIZATION/D0/Claims/DimLadderCompact.lean#L44-L57) extends the formula from positive grades to $D\in\mathbb Z$.
The [exact arithmetic check](../04_CERTIFICATES/vp_dim_ladder_compact.py) samples $-32\le D\le32$ and tests 33 successive triples of powers of $\delta_0$.

A factor of one would preserve the full gap at every grade. The half-gap calculation alone therefore leaves the choice of step open.


### Symmetric and antisymmetric components

Exchanging $(1/2+s,1/2-s)$ negates $s$. The exchange has eigenlines $(1,1)$ and $(1,-1)$. The matrix $T(x,y)=(y,x-y)$ instead sends these vectors to $(1,0)$ and $(-1,2)$. Its determinant is $-1$ and its eigenvalues are $\varphi^{-1},-\varphi$ (`D0-UNITY-SPLIT-SPACETIME-001`). The [arithmetic check](../04_CERTIFICATES/vp_unity_split_spacetime.py#L86-L118) detects a sign flip. The inverse $T^{-1}(x,y)=(x+y,x)$ still exists. A physical arrow needs a clock and the causal interpretation needs a [choice of metric](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#07513-which-quadratic-form) (`D0-RANK3-CAUSAL-CONE-FORCING-001`).

### Degree-2 from the detection act (the type-theoretic 2nd channel)

[The Lean theorem](../03_FORMALIZATION/D0/Tower/DetectionQuadratic.lean) `D0-DETECTION-QUADRATIC-001` is `CORE-FORMALIZED` for the **declared** type. Its constructors are membership and value. It counts them and uses $p+p^2=1$ and $p^3=2p-1$. The original comments call this forcing. The open step is to show that every physically admissible comparison has such a representation. In particular $0<p=\varphi^{-1}<1$ makes $n\mapsto p^n$ strictly decreasing ([`D0.Tower.NoExtensionBoundary`](../03_FORMALIZATION/D0/Tower/NoExtensionBoundary.lean#L99-L146)). The two linear generators $1,p$ therefore accommodate infinitely many distinct readings.

`D0-ADMISSIBLE-COMPARISON-GRAMMAR-BOUNDARY-001` treats membership and value as two capabilities. The nonempty subsets are the two singletons and their union. Only the [singletons](../03_FORMALIZATION/D0/Foundation/AdmissibleComparisonGrammar.lean#L237-L252) cannot be written as unions of two proper operational subsets. Extending this conclusion to every physical comparison still requires a representation (`D0-TOWER-STOP-NOEXT-001`, `D0-P-DEGREE2-EXHAUSTION-001`).

[PhysicalComparisonRepresentation](../03_FORMALIZATION/D0/Foundation/PhysicalComparisonRepresentation.lean#L58-L89) (`D0-PHYSICAL-COMPARISON-REPRESENTATION-REDUCTION-001`) requires preservation and reflection of operationality and subcomparisons, closure under composition, a composition law on capabilities, injectivity on admissible comparisons and realization of their proper operational components. Omitting realization can make a hybrid appear primitive. Duplicated names can inflate the count without injectivity. The [finite upper bound of two](../03_FORMALIZATION/D0/Foundation/PhysicalComparisonRepresentation.lean#L259-L281) becomes equality when both atoms are realized.

On Boolean supports with $n$ coordinates there are exactly [$`n`$ nonempty indecomposable supports](../03_FORMALIZATION/D0/Foundation/GeneralComparisonGrammar.lean#L148-L195) (`D0-GENERAL-COMPARISON-CAPABILITY-COUNT-001`). A singleton cannot split. Any larger support splits into one singleton and its nonempty complement within the support. One physical operation can inspect several coordinates.

In [the three-bit example](../03_FORMALIZATION/D0/Foundation/DetectionCapabilityBoundary.lean#L194-L253) (`D0-DETECTION-CAPABILITY-THIRD-HISTORY-NOGO-001`), fix membership and value on both sides. Changing just the history bit on one side reverses the answer to history equality. This third capability requires a readable bit.

For an inhabited history type, [invariance under changing both histories](../03_FORMALIZATION/D0/Foundation/CurrentDataFactorization.lean#L114-L169) is equivalent to unique factorization through the current pair (`D0-CURRENT-DATA-FACTORIZATION-001`). With empty history, distinct constant comparisons on current bits have the same empty lift. For a complete execution use [FutureExecution](../03_FORMALIZATION/D0/Foundation/FutureExecution.lean#L109-L120). Its `sufficient_memory_reflects_future` requires a correct decoder for **every** allowed word and test. Specify which physical tests are available before applying the result.

Equality and inequality have the same coordinate support. In this pair reflexivity selects equality (`D0-CURRENT-DATA-COMPARISON-CANONICITY-NOGO-001`). The [full128 application](../02_REGISTRY/research/A4D_PAID_MOMENT_FIELD_WRITER_2026_10_21.md#15-closed-physical-memory-an-internal-comparer-and-its-complete-book-source) still needs physical selection of the operations, readout and price.

**Theorem 12.1.** For positive $x$, the three expressions $\delta_{\rm split},\delta_{\rm linear},\delta_{\rm norm}$ agree at the unique normalized choice $x=\varphi$. The proof is the normalization argument at the start of [§01.14](#0114-integrated-theorem-φ-rigidity-and-dimension-graded-detector-quantum).

[FibonacciAnyonUniqueness](../03_FORMALIZATION/D0/Geometry/FibonacciAnyonUniqueness.lean) compares cardinalities. The specified two-branch budget accommodates two labels and excludes an injection of three distinct labels (`D0-FIBONACCI-ANYON-UNIQUENESS-001`, `D0-ISING-ANYON-EXCLUSION-001`, `vp_fibonacci_anyon_uniqueness.py`, `vp_ising_anyon_exclusion.py`). This test does not classify fusion categories.

**First return on the torus.** For $T(x,y)=(y,x-y)$ modulo one, put $`S=\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)`$. The change $C(x,y)=(-y,x)$ gives [the conjugacy](../03_FORMALIZATION/D0/Geometry/ToralIntegralConjugacy.lean#L12-L21) $`CTC^{-1}=-S`$ (`D0-TORAL-INTEGRAL-CONJUGACY-OWNER-001`). The sign prevents direct use as transition counts. Since $T^3-I=-2T^2$ and $T$ is invertible, $T^3$ fixes exactly the points with both coordinates in $`\{0,1/2\}`$. The three nonzero points form [one cycle](../03_FORMALIZATION/D0/Geometry/ToralLucasPeriodicSeed.lean#L89-L149) (`D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001`). Thus $T^{44}\ne I$ since $3$ does not divide $q_T=44$. For the different matrix used to code words see [§01.21.4](#01214-growth-rate-and-symbolic-coding).
## 01.15 Condensed/profinite formal specification

The terminal-role presentation uses a different alphabet from [§01.4](#014-condensedprofinite-support). Write its stages as `S_N^role`. Identifying these records with binary histories requires a projection compatible with the operations and halt relation.

```math
S^{\rm role}=\varprojlim_N S_N^{\rm role},
\qquad
S_N^{\rm role}=\{A,B,C,D\}^{N}/\sim_N,
```

Specify the equivalences for finite halt, address stability and role preservation. For truncation to descend, equivalent words at level $N+1$ must have equivalent prefixes at $N$. With this condition, compose the induced maps to obtain the tower. Write $S_{D0}$ and $S_N$ for these **role** objects in this section only.

The associated representable test functor is

$$
\underline S_{D0}(T)=\operatorname{Hom}_{cont}(T,S_{D0})
$$

for profinite test objects $T$. As in [§01.4.1](#0141-the-d0-condensed-site-and-admissible-subfunctor), take families of readings on $T\times S_{D0}$ and restrict them by precomposition in $T$. Require the physically admissible families to form a subfunctor

$$
\operatorname{Obs}^{D0}\subset \operatorname{Obs}
$$

whose sections satisfy the following finite obligations:

1. factorization of the reading through some $S_N$ before comparison.
2. a lift to finite linear detector maps $D_N$ with specified inner products and linear projections $P_{N+1,N}$ compatible with the stages.
3. positive semidefinite response $R_N=D_N^\dagger D_N$.
4. trace or finite quadratic readout, with positive total when normalizing.
5. halt quotient and stable re-detection class.
6. naturality of the specified old amplitude and response under refinement,

$$
P_{N+1,N}D_{N+1}=D_NP_{N+1,N},
\qquad
P_{N+1,N}R_{N+1}=R_NP_{N+1,N}.
$$

With $P=(1,0)$, $D_N=(1)$ and $`D_{N+1}=\left(\begin{smallmatrix}1&0\\1&1\end{smallmatrix}\right)`$ the first identity holds, but $PR_{N+1}=(2,1)\ne R_NP$. If both hold and $P=W^\dagger$ for an isometry $W$, the orthogonal projection of $D_{N+1}Wx$ is $WD_Nx$. The second identity gives equality of their norms, hence $D_{N+1}W=WD_N$. Check the isometry separately. The word map in [§01.4.2](#0142-four-terminal-roles-abcd-as-a-natural-operator-cycle-over-the-condensed-support) has $PP^\dagger=2I$. These tests protect an **old** question. A [delayed output](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#prior-letter-instead-of-new-measurement) can reveal a change to its answer. A [new question](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#continuation-compatibility-check) need not have been issued earlier.

## 01.16 Condensed finite stages and response-order comparison

At a chosen finite stage, specify the density matrix $\rho$, positive semidefinite response operators $R_{N,a}$ and a family of real-valued tests

```math
\Phi_N(\rho)=F(\operatorname{Tr}(\rho R_{N,a_1}),\ldots,\operatorname{Tr}(\rho R_{N,a_k})),
\qquad F\ \text{convex}.
```

To compare with a continuum observable, require a family of finite approximations preserving the specified readings under projection. This is an additional condition on the families in [§01.15](#0115-condensedprofinite-formal-specification).

```math
\underline{Obs}^{D0}_{bridge}
\subset
\underline{Obs}^{D0}
\subset
\underline{Obs}.
```

For laws of random inputs $X_N,Y_N$, compare $\mathbb E\Phi_N(X_N)\le\mathbb E\Phi_N(Y_N)$ for every admitted test. A coupling that preserves the response vector in conditional mean gives the inequalities by Jensen. For a restricted list of tests the converse needs a [separate feasibility check](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02201-finite-response-coupling). Here $\Phi_N$ is scalar. Book 06 uses the same letter for an operation on states.

## 01.17 Finite-frame Born and EPR closures

The foundational detector stage carries two finite proof cells.

### 01.17.1 Finite-frame Born 2.0: effects, coarse-graining and tensor consistency

The [finite-effect model](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L17-L42) uses rational entries in Lean. The same normalization argument works over the reals. Specify

```text
finite outcome support I
finite detector support S
nonnegative effects E_i(s) >= 0
nonnegative detector state R(s) >= 0
strictly positive total response Σ_i Σ_s E_i(s)R(s) > 0
```

The raw response of outcome `i` is therefore

```math
r_i=\sum_{s\in S}E_i(s)R(s).
```

Require the [response-recovery equation](../03_FORMALIZATION/D0/Core/BornFinite.lean#L104-L133) $p_i\sum_j r_j=r_i$. Division by the strictly positive total forces

```math
p_i=\frac{r_i}{\sum_j r_j}.
```

To recover the matrix rule of [§01.5](#015-finite-hilbert-stage-response-and-halt), choose an orthonormal basis $e_s$ adapted to mutually orthogonal projections $\Pi_a$ summing to $I$. Set $E_a(s)=\langle e_s,\Pi_a e_s\rangle$ and $R(s)=\langle e_s,R_N e_s\rangle$ for $R_N\ge0$ with positive trace. The first factor is zero or one. Thus

```math
r_a=\operatorname{Tr}(\Pi_a R_N),\qquad \sum_a r_a=\operatorname{Tr}R_N,\qquad p_a=P_N(a).
```

General finite effects need not sum to one at each $s$. In that case retain the actual total $\sum_j r_j$. The [uniqueness theorem for the finite sums](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L55-L74) is

```text
D0.finite_effect_born_readout_unique
```

with the no-hidden-response form

```text
D0.finite_effect_born_no_hidden_response
```

The response fixes the probabilities. The converse fails. Multiplying all responses by the same positive number leaves the probabilities unchanged. For a [delivery with several possible times](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#payment-verification-by-issue-number), conditioning separately at each time also loses the relative weights of the times.

If `π : I -> K` groups fine outcomes under one label `k`, add their responses before normalizing.

```math
r_k^{coarse}=\sum_{i:\,\pi(i)=k}r_i.
```

Every fine outcome occurs in one fibre, so the total stays positive and $p_k^{\rm coarse}=\sum_{\pi(i)=k}p_i$. The [coarse readout theorem](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L81-L117) uses this aggregate response.

```text
D0.finite_coarse_born_readout_unique
```

An empty fibre has weight zero. So does a nonempty fibre of zero responses. For instance, grouping $(1,2,0)$ by putting the first two outcomes together gives probabilities $(1,0)$.

For a [product response](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L150-L173) $r_{ik}=r_i s_k$, the total is $(\sum_i r_i)(\sum_k s_k)$. Normalization therefore gives the product of the two probabilities. The factorization of the raw response is an input to

```text
D0.finite_tensor_born_readout_unique
```

A nonlinear or power readout, for example a rule of the form `p_i ∝ r_i^q`, is admissible only if it still satisfies the response-recovery equation

```math
p_i\sum_jr_j=r_i.
```

This fixes the weights. It also fixes a [natural-number exponent](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L123-L148) at $q=1$ if two positive responses differ, by taking their ratio. Equal positive channels cannot distinguish powers. For any candidate at fixed response the general exclusion is

```text
D0.finite_power_readout_no_alternative
```

The conclusion at this stage is finite. If $r_i$ comes from amplitudes, [the quadratic argument](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean#L35-L51) starts with a quadratic form. The parallelogram identity follows from its coefficients (`D0-BORN-QUADRATIC-ORIGIN-001`). The [next section](#01171a-quarter-turn-invariance-within-the-quadratic-class) tests the remaining symmetry and calibration.

```text
nonnegative raw responses + positive total + recovery
=> unique normalized nonnegative probabilities
=> the same rule for summed responses and supplied products
=> no different probabilities at the same response
```


### 01.17.1a Quarter-turn invariance within the quadratic class

To obtain raw responses from amplitudes, specify their functional class and symmetry before applying the normalization theorem.

At one finite detector atom the amplitude is a two-component phase quadrature

```math
z=(x,y).
```

Take a homogeneous quadratic detector response on this atom. Its general form is

```math
Q(z)=a x^2+bxy+c y^2.
```

Assume the response is invariant under the quarter-turn

```math
(x,y)\mapsto(-y,x).
```

Evaluating at $(1,0)$ and $(1,1)$ gives $a=c$ and $2b=0$. In the [characteristic-zero domain](../03_FORMALIZATION/D0/Synthesis/CarrierForcing.lean#L53-L62) of `D0-SYMPLECTIC-GLEASON-001` this gives

```math
a=c,\qquad b=0.
```

Hence the response in this class is

```math
Q(z)=a(x^2+y^2).
```

A nonnegative response requires $a\ge0$. With the additional calibration $Q(1,0)=1$,

```math
Q(z)=x^2+y^2.
```

The [shear](../03_FORMALIZATION/D0/Core/BornAreaPreservationNoGo.lean#L18-L58) $(x,y)\mapsto(x+y,y)$ also has determinant one. It takes the squared norm of $(1,1)$ from 2 to 5 while preserving $y^2$ (`D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001`). Conversely $x^4+y^4$ survives a quarter-turn but fails quadratic scaling. Assuming the calibrated quadratic class **and addition of the atom responses**, take

```math
r_i=\sum_s\bigl(x_{i,s}^2+y_{i,s}^2\bigr),
```

and apply [§01.17.1](#01171-finite-frame-born-20-effects-coarse-graining-and-tensor-consistency) when the total is positive and the readout recovers the responses,

```math
p_i={r_i\over\sum_j r_j}.
```

The [rational amplitude calculation](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean#L17-L152) separates the two steps.

```text
D0.phase_blind_quadratic_response_is_norm_sq_scaled
D0.unit_phase_blind_quadratic_response_is_norm_sq
D0.finite_amplitude_born_readout_unique
D0.finite_amplitude_born_no_alternative
```

Read [the parallelogram lemma](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean#L24-L40) in its proved direction. The response already has three quadratic coefficients. It then satisfies the parallelogram identity. The argument here uses

```text
finite two-component amplitudes
+ a homogeneous quadratic form on each atom
+ quarter-turn invariance and unit calibration
=> squared norms, summed under the stated addition rule
+ positive total and response recovery => unique finite normalization.
```

For a linear detector $D$ and input $u$, summing over output coordinates gives $`\|Du\|^2=\langle u,D^\dagger D u\rangle`$. Add amplitudes before squaring if they feed the same coordinate. Two contributions $1,-1$ there give zero, whereas two separate outputs give 2. Establish the detector and its grouping on the admitted preparations.

### 01.17.2 Shared-support EPR representation

Model the pair on a shared finite support $\mathbb C^2\otimes\mathbb C^2$. In the basis $|0\rangle,|1\rangle$ take $\sigma_z=\operatorname{diag}(1,-1)$ and let $\sigma_x$ exchange the basis vectors. Choose

```math
A_0=\sigma_z,\quad A_1=\sigma_x,\quad
B_0=(\sigma_z+\sigma_x)/\sqrt2,\quad
B_1=(\sigma_z-\sigma_x)/\sqrt2,
```

the finite CHSH operator

```math
\mathcal C=A_0\otimes(B_0+B_1)+A_1\otimes(B_0-B_1)
```

satisfies

```math
\|\mathcal C\|=2\sqrt2.
```

Indeed $\mathcal C=\sqrt2(\sigma_z\otimes\sigma_z+\sigma_x\otimes\sigma_x)$. Each summand inside the parentheses has norm one.
Both fix $(|00\rangle+|11\rangle)/\sqrt2$, so this preparation attains the triangle bound. The input $|00\rangle$ has expectation $\sqrt2$.

The norm is an upper bound for any normalized input with these settings. A [Bell comparison](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0228-bornepr-assumption-split)
needs the actual preparation and a map from the two readouts to the measured regions.

## 01.18 Spatial branch emergence from finite phase return

Write $q=m\tau+\varepsilon$ for positive integers $q,m$, circumference $\tau$ and one unit of phase per tick. The class $n=a+tq$ reads $a+t\varepsilon$ modulo $\tau$. The **unwrapped** drift grows linearly. The distance on the circle is at most $\lvert t\varepsilon\rvert$.

At $\tau=2\pi$, the window of 44 ticks gives $44-7\tau\approx0.017703$. The symbol $\tau_0$ in [§01.9](#019-internal-causality-and-the-single-linetick-section) denotes a tick duration. Restricting the 44 residue classes to units leaves 20. Their number equals the degree $d_{13}=9+11$ in [§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph). To use this equality a detector must supply both the restriction and the correspondence.

## 01.19 Phase-unfolding master chain

A phase readout assigns a point on a circle to each recorded tick. For circumference $\tau>0$ and unit increment, keep the tick index as well as the reading.

$$
U_\tau(n)=(n,n\bmod \tau)
$$

If the detector groups a reading with the first one whenever their circular distance is below $\eta>0$, the condition $\lvert t\varepsilon\rvert<\eta$ suffices. For fixed bins, also check the starting point's distance to a bin boundary. Even a very small drift can cross it.

Two choices enter before one can interpret this grouping geometrically.

```text
recorded ticks
  ├─ choose a phase increment and circumference → orbit on a circle
  └─ choose an integer window and a residue test → finite labels
compare phase drift within each label at the stated resolution
specify a map to the proposed spatial observable
```

For increment $\alpha=\varphi^{-2}$ on the unit circle, the
integer multiples are dense and no positive multiple is zero
([`phase_orbit_dense` and `phase_no_positive_return`](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean), `D0-INFORMATION-QUASICRYSTAL-PHASE-UNFOLDING-001`).
A constant readout still has period one. For the different increment $\varphi^{-1}$ on **16 cyclic sites**, [Book 02 §02.34](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234-master-evolution-and-φ-quasicrystal-proof-spine) checks the rank-one defect $`1-\exp(2\pi i\,16/\varphi)`$ at the wrap ([`D0-SOLENOID-001`](../04_CERTIFICATES/vp_noncommutative_solenoid_gravity.py)). Neither calculation supplies the following integer windows.

To separate the [grouping rules](#0122-candidate-return-windows-from-terminal-capacity) from their phase tests, take the first proposed pair

```math
q_T=|\mathrm{Role}|\,|V_{11}|=4\cdot11=44,
\qquad
m_T=|\mathrm{Role}|+\operatorname{rank}(A_K)=4+3=7
```

The coprime count uses Euler's totient $\varphi_E$. Only odd residues not divisible by 11 survive, so

$$
\varphi_E(44)=20=d_{13}.
$$

The least positive multiple of both 4 and 11 is 44. Replacing the shell size $s$ by $\max(1,\varphi_E(\operatorname{lcm}(4,s)))$ gives $11\to20\to8\to4\to2\to2$. With [four roles throughout](../03_FORMALIZATION/D0/Combinatorics/InfinitePhaseTower.lean#L31-L37) and [two a fixed point](../03_FORMALIZATION/D0/Combinatorics/InfinitePhaseTower.lean#L130-L146), every later shell has size two (`D0-PHASE-TOWER-002`).

The second proposed pair is

$$
q_{EW}=2(|\mathrm{Role}|+1)(2|V|+|\mathrm{Role}|+1)=710,
\qquad
m_{EW}=(|\mathrm{Role}|+1)d_{13}+|V_{13}|=113.
$$

For $2\pi$ the [ratio error](../03_FORMALIZATION/D0/Geometry/PhaseReturnBranchCount.lean#L54-L90) is below $10^{-6}$ only for this pair among natural numerators and $1\le m\le113$. The displacement $710-113\cdot2\pi\approx6.029\times10^{-5}$ exceeds that tolerance. Independently, $710=2\cdot5\cdot71$ gives

$$
\varphi_E(710)=1\cdot4\cdot70=280=|\Omega_8|\cdot 35.
$$

Under an equal partition the count per signed role is

$$
D_{EW}=35.
$$

Interpreting 35 as an electroweak depth requires the partition and physical identification. The totient calculation does not supply them.

The [second synchronization test](../03_FORMALIZATION/D0/Combinatorics/PhaseTowerMinimality.lean#L26-L62) requires divisibility by 10 and 71. Coprimality makes 710 the least positive solution (`D0-PHASE-TOWER-001`). This minimality depends on using those divisors. Compare [§06.29](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0629-phase-unfolding-and-return-windows) and [§07.23](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0723-return-windows-and-residue-counts).

## 01.19a Cut-and-project origin of visible branches

A cut-and-project description needs a lattice, two projections and an acceptance window. The tick model in [§01.19](#0119-phase-unfolding-master-chain) fixes only some of these data. Distinguish the recorded index from the phase when reading the proposed construction.

```text
archive support with an ordered tick n
  ├─ choose an irrational increment → phase {nα}
  └─ keep the index modulo q → residue n mod q
supply a detector that can recover the requested labels
specify the spatial projection and the acceptance window
compare the resulting patches with the tiling hull
```

For $q>1$, each residue $a$ gives a dense set of phases because $q\alpha$ is irrational. No phase bin with interior can separate these residues for all ticks. A finite window in time or access to the index changes the test.

### 01.19a.1 Choice of slope

Setting the slope equal to the return weight gives `α = p² = φ⁻²`. This uses an identification between a branch weight and a rotation increment.

### 01.19a.2 Comparing substitution, rotation and toral return

There are three objects to compare. A substitution produces a word, a rotation produces an itinerary after choosing a partition, and an automorphism acts on the torus.

Check the following data before identifying any of the three.

- For $T$ in [§01.14](#0114-integrated-theorem-φ-rigidity-and-dimension-graded-detector-quantum), $(1,\lambda)$ is an eigenvector exactly when $\lambda^2+\lambda-1=0$. Its two possible slopes are $\varphi^{-1}$ and $-\varphi$.
- Start `a→ab, b→a` at `a`. For $k\ge1$ the [4,000-letter check](../04_CERTIFICATES/vp_quasicrystal_time_sturmian.py#L19-L59) uses $f_k=\lfloor k\varphi\rfloor=(k+\lfloor\sqrt{5k^2}\rfloor)\mathbin{//}2$ with integer division. It excludes periods 1 through 200 on that prefix (`D0-TIME-MODULAR-FLOW-001`) and takes $f_{k+1}-f_k-1$ as the indicator of `a`. Its complement marks `b` and equals $\lfloor(k+1)\alpha\rfloor-\lfloor k\alpha\rfloor$ since $\alpha=2-\varphi$ and $k\varphi$ is nonintegral. For every integer $m$, the [fractional parts](../03_FORMALIZATION/D0/Metrology/PhasonBragg.lean#L24-L41) of $m\alpha$ and $-m\varphi$ agree. Detecting Bragg peaks remains an experimental target (`D0-QUANT-MET-004`).

Thus `b` is read when $`\{k\alpha\}\in[1-\alpha,1)`$. An all-time comparison must specify

```text
initial intercept and partition endpoints
map between the two alphabets
compatibility with each shift or return
```

A matching prefix leaves these obligations open beyond the tested depth.

For odd `n` the Lucas identity gives `φⁿ=Lₙ+φ⁻ⁿ`. Hence `φ⁵=11+φ⁻⁵` and `Tr(T⁵)=−11`.

The quantities `L₅`, `round(φ⁵)`, `|Tr(T⁵)|` and `|det(T⁵−I)|` all give 11. The [exact check](../04_CERTIFICATES/vp_scene_center_spacetime_convergence.py) compares them to [the capacity](../03_FORMALIZATION/D0/VNext2/SceneCenterSpacetimeConvergence.lean). The historical label is `D0-SCENE-CENTER-SPACETIME-CONVERGENCE-001`. These counts share inputs. See the [route comparison](../02_REGISTRY/forcing_routes.json).

**With an interval.** Suppose the centre of a step-two triple is a Lucas number in $[9,13]$. With $L_0=2,L_1=1$, the values $L_4=7,L_5=11,L_6=18$ and increase from index 1 fix the centre. The triple is $(9,11,13)$ (`D0-SCENE-TRIPLE-UNIQUE-001`, [check](../04_CERTIFICATES/vp_scene_triple_unique.py)). Independently, a [positive even step](../03_FORMALIZATION/D0/Foundation/SceneStepParity.lean#L28-L39) from 9 that cannot skip 11 is 2. If skipping is allowed, 4 works too. Neither restriction follows from $\det T=-1$ (`D0-SCENE-STEP-PARITY-001`).

**From the order of operations.** For the same two-bit observation, [question timing](#how-many-messages-must-arrive-before-the-question) gives two minima. For a known question send the answer. A later choice of either coordinate requires the pair. With a unique invariant address on the marked octet and [minimal alphabets at both cuts](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L189-L215), this gives $(9,9+2,9+4)$. [`scene_triple_from_record`](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L81-L113) takes full binary alphabets of positive ranks $r<s$ bounded by the number of primitive profiles. In the two-sided model below that number is two, so $r=1,s=2$. [Replay the two arguments](../04_CERTIFICATES/window_forcing_check.py) with their separate assumptions (`D0-WINDOW-9-13-DISSOLVE-001`).

### 01.19a.3 Declared gap

A matching prefix cannot establish a conjugacy. The [finite language comparison](../04_CERTIFICATES/vp_phi_sturmian_cylinder_conjugacy.py) distinguishes the Fibonacci prefix from the larger shift forbidding `bb`. The latter permits `aaa`. No image of a word without `bb` contains `aaa` under this substitution, since only `b` has a one-letter image and each image begins with `a`. Thus the obstruction persists under iteration from `a`.

To compare return systems, give the domain, section, boundary convention and degree of invertibility. See [§01.21.4](#01214-growth-rate-and-symbolic-coding) for the code and [Book 06 §06.6.C](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066c-from-steps-to-continuous-and-symbolic-descriptions) for symbolic refinement. The [joint statement about physical examples](../03_FORMALIZATION/D0/Physics/QuasicrystalPhenomenology.lean#L89-L110) uses separate data for generation labels, strain, window offset, motion cost and sector weights. In [the flip model](../03_FORMALIZATION/D0/Physics/PhasonFlipInertia.lean#L20-L42), `NonzeroAcceleration` already means a flip tick is supplied. The theorem gives a positive count at some step (`D0-QUASICRYSTAL-PHENOMENOLOGY-OPERATOR-ORIGIN-001`). Connecting measured acceleration to a flip and giving a common projection onto physical patches remain separate tasks.

### 01.19a.4 What the carrier checks establish

**What fixes the length?** For $A\mapsto AB,\ B\mapsto A$, write $a>0$ for the length of $B$. Stretching $B$ by $\varphi$ makes the length of $A$ equal to $a\varphi$. The image of $A$ then has length $a(\varphi+1)=a\varphi^2$ for every $a$.

The [substitution check](../04_CERTIFICATES/vp_quasicrystal_carrier_forcing.py) uses the count matrix in the order $A,B$, its positive eigenvalue and $2\cos(\pi/5)=\varphi$. Reversing the images preserves the counts while changing the labelled word after 20 steps (`D0-QUASICRYSTAL-CARRIER-FORCING-001`).

[Doubling](../04_CERTIFICATES/vp_lattice_finiteness_bridge.py) $`a`$ preserves inflation in the same word (`D0-LATTICE-FINITENESS-BRIDGE-001`). [Wilson's lattice construction](https://doi.org/10.1103/PhysRevD.10.2445) preserves gauge invariance in the model presented there. [`ASSUMP-WILSON-LATTICE-1974`](../03_FORMALIZATION/D0/Bridge/Assumptions/Wilson.lean) separately assumes exclusivity. The length calculation uses no such premise.

In the [icosahedral map](../04_CERTIFICATES/vp_icosahedral_cutproject.py#L74-L90), columns 1, 3 and 5 give determinant $-2\varphi^2$. Its rank is three on a six-dimensional domain, hence its kernel has dimension three. The adjacency matrix on 33 vertices has kernel dimension 30. Equal ranks leave the map between these carriers open (`D0-QUASICRYSTAL-PROJECTION-001`).

**Which action?** Nonadjacency, including equality, recovers the three zones. Vertices of a zone have identical adjacency rows. Thus differences of their basis vectors lie in the adjacency kernel. [Lean](../03_FORMALIZATION/D0/Claims/KernelZoneSplit.lean#L77-L88) counts $8+10+12$ such vectors and the [rank check](../04_CERTIFICATES/vp_kernel_zone_split.py) verifies independence (`D0-KERNEL-ZONE-SPLIT-001`). Distinct zone sizes fix each zone under graph automorphisms. Even equal sizes allow at most six zone permutations, too few for a faithful action of $A_5$ on labels (`D0-CARRIER-NOT-ICOSAHEDRAL-001`). On vertices all [60 even permutations](../04_CERTIFICATES/vp_carrier_not_icosahedral.py#L10-L35) of five vertices within one zone preserve adjacency and fix every zone label. In [`D0-MODULAR-TIME-FLAVOR-001`](../04_CERTIFICATES/vp_modular_time_flavor.py#L17-L39), $T^2$ modulo five generates just five projective elements among sixty.

The [lattice comparison](../04_CERTIFICATES/vp_e8_quasicrystal_slice.py#L36-L60) assumes the lattice identification and checks $8\ge6\ge3$. The dimensions alone supply no embedding. Exhaustion of extension types in `D0-TOWER-STOP-NOEXT-001` is open.
## 01.20 Capacity closure of four terminal roles A,B,C,D, Ω8 and V9

Write $D_2$ for a two-element set. Assume that all four ordered pairs of terminal outputs are jointly realizable and distinguishable. Observing each marginal in both states would also allow just the diagonal. With the joint requirement the alphabet is

$$
\mathrm{Role}=D_2\times D_2,
\qquad |\mathrm{Role}|=4.
$$

Calling the four outcomes A, B, C and D specifies the registration format.

Adjoin one readable sign to each joint label.

```math
\Omega_8=\mathrm{Role}\times\{+,-\},
\qquad |\Omega_8|=8.
```

This doubles the count. A sign distinguishing two orientations does not itself make a process irreversible.

For a distinct stationary witness `ω₀`, the count becomes

```math
V_9=\Omega_8\sqcup\{\omega_0\},
\qquad |V_9|=9.
```

Extend the marked set by a dyad or the full role square.

$$
V_{11}=V_9\sqcup D_2,
\qquad
V_{13}=V_9\sqcup \mathrm{Role}.
$$

This gives $(9,11,13)$. Both extensions start from $V_9$ (`D0-ZONE-TOWER-READING-FORK-001`). In a bit presentation, $d\mapsto(d,1-d)$ on the extra summand embeds the first extension into the second over $V_9$. This choice identifies no vertices of the graph. It also supplies no metric or weights for nested shells.

[Check the count](../04_CERTIFICATES/vp_v1141_abcd_omega8_v9_phi_capacity.py#L18-L55) on three disjoint parts. Identifying repeated base labels across them would lose $2\cdot9$ of the 33 vertices even before identifying any extra labels.

The centre of `Q₈` and its quotient by the centre have sizes 2 and 4. Identifying these with physical extension alphabets requires maps of the actual operations and tests.

**Which address survives?** Start with a rotating octet and $m$ extra marks. [Summing an address marker over the cycle](../03_FORMALIZATION/D0/Core/WRecArchitecture.lean#L44-L68) gives $I$ for every starting phase, hence the mean is $I/8$. Suppose [reading this stored sum](../03_FORMALIZATION/D0/Core/WRecArchitecture.lean#L124-L152) selects one address (`ASSUMP-CLASS-RECORD-IS-ADDRESSABLE`), rotates with the phase and treats the marks as interchangeable. No octet address survives rotation. Selection therefore needs a mark. With two or more, exchanging the chosen mark with another contradicts uniqueness. [One suffices](../03_FORMALIZATION/D0/Core/WitnessForcing.lean#L88-L112) (`D0-GAP-W-WITNESS-PLUS-ONE-001`). An invariant matrix can exist without selecting an address. The physical need for such a selection remains open (`D0-GAP-W-COPY-CAP-M1-001`).

**Which tests count?** In the [two-sided detector](../03_FORMALIZATION/D0/Synthesis/ConcretePhysicalDetectorRepresentation.lean) admissible comparisons must survive independent changes of the two histories. This assumes the histories are supplied by two independent catalogues. A compulsory readable record would change the model. The only primitive profiles are membership and value (`D0-CONCRETE-PHYSICAL-DETECTOR-REPRESENTATION-001`). The [two cuts](#how-many-messages-must-arrive-before-the-question) explain how one device can require two or four messages. [Test all continuations](#can-three-messages-be-enough) for the effect of the moves, the sign and a fixed clock. The earlier [port calculation](../03_FORMALIZATION/D0/Tower/PortPowerExhaustion.lean) assumes the full binary ladder at ranks one and two. The timing test replaces that assumption for these tasks. A [single record](#without-a-reset-or-a-group-assumption) can test the proposed moves under two short memory bounds. Which extensions are physical remains open (`D0-GAP-E-PORT-EXHAUSTION-001`).

### Orbital rigidity for a fixed partition

Consider a finite simple graph. We seek the comparisons that give

$$
G=K(9,11,13),\qquad V=V_9\sqcup V_{11}\sqcup V_{13}.
$$

With these parts already identified, two observable conditions are necessary and sufficient [^b01-42].

- **C2.** Every two distinct parts have at least one edge between them.
- **C3.** Vertices in the same part have identical open neighbourhoods.

By C3 we can replace either end of the edge in C2 by any vertex in its own part. This fills every cross block. An internal edge would give a loop by the same substitution. Conversely the proposed graph has both properties. Invariance under permutations inside a part (C1) follows. It need not be postulated.

Omit C2 and the graph joining only successive parts still passes C3. Omit C3 and one may add a clique inside one part, preserving even C1 and C2.

**Which comparisons can do this?** Give each site its row of answers to the same permitted future questions. Join sites if some column distinguishes them. The equal rows form the parts. This uses the [two quantifiers in the first study](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). One trial need not reveal the entire row.

Three sites with exactly one edge refute this interpretation. The third row would equal both different rows. Conversely, absence of such triples makes nonadjacency transitive, hence an equivalence relation. A column for each class testing membership gives a possible table. Realizing those tests remains a physical obligation.

[Book 02 §02.34a](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234a-operator-recognition-without-a-preselected-tripartite-class) recovers the parts from short histories. It also treats graphs that come with no comparison table. The holder, common preparation and admissible tests must be specified before counting.
The edges in the rest of this section refer to the complete graph between the three parts.

**Adjacency matrix (DEF 17.0.2).** The block-constant form forced above is

$$
A=\begin{pmatrix}
0_{9\times 9} & \mathbf{1}_{9\times 11} & \mathbf{1}_{9\times 13}\\
\mathbf{1}_{11\times 9} & 0_{11\times 11} & \mathbf{1}_{11\times 13}\\
\mathbf{1}_{13\times 9} & \mathbf{1}_{13\times 11} & 0_{13\times 13}
\end{pmatrix},
$$

All the off-diagonal blocks consist of ones by C2 and C3. This recovers the incidence rule of [§01.8](#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) for the given partition.

### Carrier invariants and honest spectrum

For the selected graph the following finite invariants follow directly.

- The three part sizes sum to 33. The three cross blocks above the diagonal have $9\cdot11+9\cdot13+11\cdot13=359$ entries, a prime number. Taking one vertex in each part gives 1287 triangles.
- **Adjacency rank 3, nullity 30.** The six nonzero blocks make $Ax$ constant on each part. The quotient on those three values has determinant $2\cdot9\cdot11\cdot13=2574\ne0$. The kernel consists of vectors summing to zero on each part.
- The nonzero eigenvalues are approximately $21.8374,-9.7583,-12.0791$. [The three disjoint intervals](../03_FORMALIZATION/D0/Combinatorics/TripartiteSignatureGeneral.lean#L47-L66) each have radius $0.00005$.

**Using these numbers.**

- The degrees are 20, 22 and 24. A bound for a regular graph with one degree `d` cannot be applied directly here.
- The graph has cycle rank $359-33+1=327$. Filling all triangles gives the clique complex in [§01.8.1](#0181-homology-reads-the-quotient-scene-not-a-preferred-label). The historical “homological index 38” uses $\gamma=\operatorname{nullity}(A)/\operatorname{rank}(A)=10$. The arithmetic expression $2(2\gamma-1)$ is invariant under relabelling. Its interpretation as **38 visits** uses the [turn and traversal conventions](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0318-counting-the-terminal-cycle).

The three nonzero eigenvalues are the roots of `x³−359x−2574`, from the quotient adjacency on functions constant within each zone [^b01-43].

### Terminal-window weld: d₁₃ = 20 = φ_E(44) and m_s/m_d

Each vertex in the 13-zone has degree 20. The proposed mass comparison uses this count ([source note b01-50](../02_REGISTRY/LEGACY_CROSSWALK.md#book-01)).

- **THE-A.** Given the terminal window $`q_T=\lvert\mathrm{Role}\rvert\,\lvert V_{11}\rvert=44`$, take the admissible branches to be the units. Then $G=(\mathbb Z/44)^\times$ has [order 20](../03_FORMALIZATION/D0/Claims/Window44GroupSpectrum.lean#L28-L51), equal to $d_{13}$.
- **Group calculation.** The Chinese remainder theorem gives $G\cong C_2\times C_{10}\cong C_2^2\times C_5$. A characteristic subgroup splits into its primary parts by taking powers. Automorphisms permute the three nonzero vectors of $C_2^2$ transitively. Each part must therefore be trivial or full. This gives orders 1, 4, 5 and 20. No element has order 20.
- **Selection question.** The proposed exclusion of 4 uses orientation blindness. The [diagonal readout](../03_FORMALIZATION/D0/Claims/Class5Aliasing.lean#L43-L58) for 5 distinguishes only five pairs out of 25. This matters if both labels must vary independently and the device has just one index. Equal cardinalities alone do not impose this constraint.
- **Conditional output.** Even after excluding 4 and 5, orders 1 and 20 remain. The [comparison in §04.5.5](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0455-the-units-modulo-44-and-the-cabibbo-comparison) uses a further assignment $m_s/m_d=20$.

`vp_v1141_abcd_omega8_v9_phi_capacity.py` checks the finite count [^b01-44]. The comparison to quark masses requires a common scheme, scale and independent data.

## 01.21 Hurwitz-rigid phase generator and non-resonant spatial unfolding

In [`D0-PHI-HURWITZ-001`](../03_FORMALIZATION/D0/NumberTheory/HurwitzMinimaxPhi.lean#L27-L40) the definition of an admissible phase already identifies its
increment in turns with the normalized return weight,

```math
\alpha_{D0}=p^2=\varphi^{-2}.
```

Thus the rotation angle in radians is
`2π/φ²`. If the rotation had period
`q>0`, then `q/φ²` would be an
integer, contrary to irrationality.

This rules out exact periodicity. It
allows approximate returns. At a
fixed resolution, two different phases
can fall in the same detector bin.

The two calculations
have different inputs.

```text
irrational increment -> no exact period
integer modulus q -> q residue classes
```

A physical identification of residue classes with
spatial positions needs an observation map.

For the continued fraction $[0;2,1,1,\ldots]$,
the [recurrences](../03_FORMALIZATION/D0/NumberTheory/HurwitzMinimaxPhi.lean#L42-L85)
give numerator $F_n$ and denominator $F_{n+2}$ starting at $n=0$.
The asymptotic bound in [§01.6.1a](#0161a-routes-to-varphi-and-their-shared-premises) uses the integer form
$m^2-mq-q^2$ with a nearest numerator.
Identifying the return weight with the angle is a further premise.

### 01.21.1 Comparing phase selection criteria

The historical label `D0-PHI-M1-DUALITY-001` refers to a proposed
correspondence. To assess it,
ask which set each test leaves.

| Requirement | Remaining possibilities |
|---|---|
| No periodic winding | Every irrational rotation |
| Extremal liminf in [§01.6.1a](#0161a-routes-to-varphi-and-their-shared-premises) | At least the two angles $p$ and $1-p$ modulo one. Reflection replaces $m$ by $q-m$ at every denominator $q$. |
| Positive normalized direct and first-return weights `p,p²` | One value of `p` |
| Increment equal to the return weight **and** the preceding normalization | One rotation angle modulo a full turn |

**A simple separation.** The
angle `√2−1` is irrational.
It passes the first test. Its square root is not the
positive root of `p+p²=1`, so
interpreting this angle as
the return weight fails the last two tests together.

An alternative detector could achieve aperiodicity with
this angle. To rule it out on
the actual task, exhibit the
operation that couples the angle to the measured return.
The words “no catalogue” do not
specify such an operation.

For comparison with a perturbation problem, state the family
of maps being perturbed, the invariant object and the
parameter range. A return estimate
for the unperturbed circle
does not by itself determine
the breakup of invariant tori.

**Distance from symmetry.**
Compare the normalized binary laws in [§01.14](#0114-integrated-theorem-φ-rigidity-and-dimension-graded-detector-quantum).
The second moves a mass $\delta_0$ from B to A.
For an event $`E\subseteq\{A,B\}`$ write $\mu$ for the weighted law
and $\nu$ for the fair law. The change is

```math
\mu(E)-\nu(E)=\delta_0\left(\mathbf 1_E(A)-\mathbf 1_E(B)\right).
```

Each nonconstant binary test therefore has absolute bias $\delta_0$.
For two **independent** letters with the same law, a parity test illustrates why the
length of the record matters. If the probability of
A is `p`, the probability of exactly one A is `2p(1−p)`.
Its distance from a fair bit is `2(p−1/2)²`.

Thus the bias falls from $\delta_0$ to $2\delta_0^2$. With the same marginals but two copies of a single draw, the parity is constant and the bias is $1/2$.
[Book 00 §00.3b](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003b-symmetrizing-the-golden-source-exact-price-and-parity-uniqueness)
states the general deterministic test result.

The two-letter test consumes two source symbols.
Relating improved balance to the physical
cost requires accounting for generation, storage
and the comparison operation [^b01-51].

### 01.21.2 From a word to a dynamical system

The substitution and the circle itinerary of
[§01.19a.2](#0119a2-comparing-substitution-rotation-and-toral-return) have a common checked prefix. To extend
this statement to infinite words, establish the
symbol rule at each position and fix the intercept.

A different question asks how densely the [Beatty set](../03_FORMALIZATION/D0/Topology/DeloneInstance.lean#L27-L111) $`\{\lfloor n\varphi\rfloor:n\in\mathbb Z\}`$ meets the real line. Distinct indices give integers at least one unit apart. Given $x$, round $x/\varphi$ to $n$. Then $|x-\lfloor n\varphi\rfloor|<\varphi/2+1<2$. These are packing and covering bounds (`D0-DELONE-PHI-001`). They give no conjugacy.

For a first return, specify a section of the flow and prove the first return exists on its domain. For a topological conjugacy, require a continuous bijection with continuous inverse intertwining the dynamics. A particular observation only needs to be constant on each fibre to define a function on the image.

**Which bit is lost?** Take [two-sided binary words](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean#L23-L50) without adjacent ones. Let $r=\varphi^{-1}$, $u=\sum_{j\ge0}w_jr^j$ and $v=\sum_{j\ge1}w_{-j}(-r)^j$. The [planar representative](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean#L156-L183) of the torus code $\Pi$ is

$$
\frac{1}{\sqrt5}\left(u+v,\ \varphi u-rv\right).
$$

Set the past to zero. The futures `1000…` and `010101…` both give $u=1$ because $r/(1-r^2)=1$. In both cases $v=0$. The representative $(1,\varphi)/\sqrt5$ lies in the **open** unit square, yet the answers to “is $w_0=1$?” differ. [Equality of representatives](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean#L248-L284) cannot recover the word. See the [worked comparison](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations).
The torus point itself does have a unique next point under the map in [§01.21.4](#01214-growth-rate-and-symbolic-coding). For the raw letters of [§01.4](#014-condensedprofinite-support) encoded as `0` and `10`, one raw step takes either one or two symbolic shifts.

### 01.21.3 The index calculation

For an inclusion $N\subseteq M$ of type $\mathrm{II}_1$ factors, assume the Jones index theorem ([article metadata, DOI 10.1007/BF01389127](https://api.crossref.org/works/10.1007/BF01389127), [Jones, Morrison and Snyder, Theorem 1.2](https://arxiv.org/pdf/1304.6141#page=3))
(`ASSUMP-JONES-INDEX`). For $1\le [M:N]<4$ the possible values are
$4\cos^2(\pi/n)$ with integer $n\ge3$.
For the parameter $n=5$, substitute $\cos(\pi/5)=(1+\sqrt5)/4$ to obtain the index

```math
4\cos^2(\pi/5)=\tfrac{3+\sqrt5}{2}=\varphi^2.
```

At $n=3,4$ the values are 1 and 2. Thus 5 is the least parameter
giving an irrational index. [JonesSlotSelector](../03_FORMALIZATION/D0/NumberTheory/JonesSlotSelector.lean#L84-L101) proves
minimality by excluding just 3 and 4. [JonesIndexPhi](../03_FORMALIZATION/D0/Claims/JonesIndexPhi.lean)
connects the exact trigonometric value to `D0-JONES-INDEX-PHI-001`. [Finite check](../04_CERTIFICATES/vp_jones_index_phi_finite.py).

An application has three more obligations.

1. Exhibit the inclusion and check the theorem's hypotheses.
2. Bound the index below four.
3. Establish irrationality and justify choosing the least such parameter.

For example, $n=6$ gives 3 and fails the irrationality test.
Yet $n=8$ gives $2+\sqrt2$, also irrational and below four.
These tests leave the physical choice open.
In [§01.6.1b](#0161b-quadratic-response-and-fibonacci-fusion) the square of the positive fusion dimension is also $\varphi^2$.
The [audit of shared inputs](../02_REGISTRY/forcing_routes.json) explains
which calculations reuse the golden root.
Here the link is $2\cos(\pi/5)=\varphi$, the positive root of $x^2=x+1$.
This numerical identity supplies no inclusion of factors.

### 01.21.4 Growth rate and symbolic coding

In the basis `1,τ` the Fibonacci fusion
rule of [§01.6.1b](#0161b-quadratic-response-and-fibonacci-fusion) gives the integer matrix

```math
N_\tau=\begin{pmatrix}0&1\\1&1\end{pmatrix},\qquad N_\tau^2=N_\tau+I.
```

Its Perron root is $\varphi$. The characteristic polynomial of $T$ is $x^2+x-1$, with dominant root $-\varphi$.

**Which direction of shift?** On the torus $N_\tau(x,y)=(y,x+y)$. For $`(\sigma w)_j=w_{j+1}`$ the [shift law](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean#L224-L241) is $N_\tau\Pi=\Pi\sigma$. The code is [onto](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean#L589-L611). The two words of [§01.21.2](#01212-from-a-word-to-a-dynamical-system) show exactly why this does not give an inverse.

With $J(x,y)=(y,x)$ and $`(Rw)_j=w_{-j}`$, multiplication gives $T=JN_\tau^{-1}J$. Hence $T(J\Pi R)=(J\Pi R)\sigma$ since $R\sigma=\sigma^{-1}R$. Reversal is available on two-sided words. A detector still needs access to the required past. Compare the [return convention in §06.30a.1](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0630a1-toral-markov-coding-and-its-boundary).

For the edge shift of $N_\tau$, path counts grow at the Perron rate. For $T$ with [Haar probability](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0903-an-entropy-per-step), the entropy formula counts one expanding eigenvalue.
These two entropy formulas give the following rates in nats per iterate,

```math
I_f=\log\varphi=h_{\mathrm{top}}(\Sigma_{N_\tau})=h_{\mathrm{KS}}(T,\mathrm{Haar})=\log|\lambda_{\max}(T)|.
```

The [algebraic theorem](../03_FORMALIZATION/D0/Claims/FibonacciIfBridge.lean) (`D0-FIBONACCI-IF-FORCING-001`) proves the two polynomial identities and the absolute value. The [finite comparison](../04_CERTIFICATES/vp_fibonacci_if_bridge.py) uses the entropy formulas.
In [`vp_fibonacci_if_bratteli.py`](../04_CERTIFICATES/vp_fibonacci_if_bratteli.py#L140-L165) the line labelled `PASS_CATEGORICAL_TORAL_MAP` tests equality of two numbers to within $10^{-12}$. It does not construct a map between systems.

A torus is connected. Distinct sequences in a finite-alphabet subshift can be separated
by a clopen cylinder. There can be no homeomorphism of the whole torus onto this
nontrivial shift. For a hyperbolic toral automorphism and a sufficiently fine [Markov partition (Propositions 3–4)](https://arxiv.org/pdf/2106.10079#page=11), the associated shift maps continuously onto the torus with finite fibres. Two different codes for one point require a visit to the common boundary of rectangles at a time when their symbols differ. This general result concerns the shift of that partition. For a geometric construction see [the article record, DOI 10.1090/S0002-9947-02-03003-9](https://api.crossref.org/works/10.1090/S0002-9947-02-03003-9).

For two symbolic presentations, conjugacy of two-sided shifts
of finite type requires strong shift equivalence of the
presenting matrices. Ordinary shift equivalence is insufficient in
general ([Kim and Roush](https://arxiv.org/abs/math/9907095)).

`D0-ADLER-WEISS-PARTITION-OWNER-001` uses `ASSUMP-ADLER-WEISS`.
[The Lean declaration](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean) combines the
two propositions supplied by the caller. It constructs no partition or conjugacy.
Any use of this rate in Book 09 needs a measured clock and a readout. For the specific matrix and the scope of surjectivity see [the coding test](#which-map-is-available).
## 01.22 Candidate return windows from terminal capacity

Reconstruct the proposed windows using only the stated capacities. Check the independent origin of the grouping rule before comparing with a physical frequency.

Let $d=|D_2|=2$ for the direct/return dyad of [§01.20](#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9). With both ordered outputs jointly available, the number of roles is

```math
|\mathrm{Role}|=d^2=4,
```

counting each role with two signs gives

```math
|\Omega_8|=2d^2=8,
```

and adding one distinguished point gives

```math
|V_9|=2d^2+1=9.
```

Extending separate copies by a dyad or by the role square gives

```math
|V_{11}|=|V_9|+d=11,
\qquad
|V_{13}|=|V_9|+|\mathrm{Role}|=13.
```

Assume two cycles advance together, one visiting each unsigned role once per period and one visiting each address of the first extended shell once. A joint return requires both periods to divide the number of ticks. The first such return occurs at

```math
q_T=\operatorname{lcm}(|\mathrm{Role}|,|V_{11}|)=4\cdot 11=44.
```

The proposed turn count adds the number of roles to the adjacency rank,

```math
m_T=|\mathrm{Role}|+\operatorname{rank}(A_K)=4+3=7.
```

With these choices, test $44/7$ against $2\pi$ as in [§01.19](#0119-phase-unfolding-master-chain). Multiplication by 7 permutes **all** residues modulo 44 since $\gcd(7,44)=1$. Restricting to residues coprime to 44 is a further rule. It gives

```math
\varphi_E(44)=44(1-1/2)(1-1/11)=20=d_{13}.
```

To construct the second proposed window define the pointed terminal capacity

```math
B=|\mathrm{Role}|+1=5
```

and the bilateral scene line

```math
L=2|V|+B=2\cdot 33+5=71.
```

Count both orientations for each pair of a pointed label and a position on the bilateral line,

```math
q_{EW}=2BL=2\cdot 5\cdot 71=710.
```

A separate rule assigns $d_{13}$ turns to each pointed label, then adds $|V_{13}|$ turns,

```math
m_{EW}=B d_{13}+|V_{13}|=5\cdot 20+13=113.
```

This gives $710/113$. See [§01.19](#0119-phase-unfolding-master-chain) for the difference between the error of this ratio and the accumulated phase error. Applying the same unit restriction now gives

```math
\varphi_E(710)=(2-1)(5-1)(71-1)=280,
\qquad
280/|\Omega_8|=35.
```

The equal allocation of branches and interpretation of 35 as an electroweak depth are additional assumptions.

### Orientation and the smallest positive step

The capacity construction and the orientation argument concern different questions. First determine which steps preserve the sign.

For $n\ge0$ the integer Lucas numbers start at $L_0=2,L_1=1$. The two roots of $x^2=x+1$ give the recurrence $L_{n+2}=L_{n+1}+L_n$ and an exact signed difference from $\varphi^n$,

```math
L_n=\varphi^n+\psi^n,\quad \psi=-\varphi^{-1}
\ \Longrightarrow
\ \epsilon_n:=\varphi^n-L_n=-\psi^n=(-1)^{n+1}\varphi^{-n}.
```

For $n\ge2$ the error has magnitude below $1/2$, so $L_n$ is the nearest integer. At $n=1$ the nearest integer is 2. The sign of $\epsilon_n$ is preserved exactly by even increments. If the least positive such increment is required, it is two. Starting at nine gives

```math
\underbrace{4+5=9}_{\text{defect}}\ \xrightarrow{+2}\ \underbrace{11}_{\text{torus-memory}}\ \xrightarrow{+2}\ \underbrace{13}_{\text{shell}}.
```

A step of four also preserves the sign. A step of one reverses it predictably from the index. The physical requirement of preserving orientation, minimality and the identification of a step in `n` with a step in capacity all need justification.

### Nine equal cycle positions

Suppose a cycle addresses nine distinguishable positions, one at each step.

- Fewer than nine steps omit at least one address.
- A longer cycle can revisit addresses. It fails the requirement of visiting each exactly once.

Let $\mathfrak D=9$ be the number of addresses. With each visited once for an equal duration, the fraction of the cycle spent at each address is

```math
\nu^*=\frac{1}{\mathfrak{D}}=\frac{1}{9},
```

and if the cycle represents one turn at constant angular speed the corresponding angle is

```math
v^*:=\frac{2\pi}{9}=\frac{360^\circ}{9}=40^\circ.
```

The angle expresses a fraction of a turn. To compare the two proposed windows with a physical cycle one needs a rule relating their counts to the same clock.

In particular, using a measured value to decide how to group the counts would invalidate a claim of independent prediction.

## 01.22a Two-channel origin of the scene: toral return groups and typed preparation

Computing the centre from `q_T/4` after setting `q_T=4·11` would be circular. Two constructions avoid taking 11 directly as an input. Compare their hypotheses as well as their outputs.

```math
(|\mathrm{Role}|,\ \Delta,\ |\Omega_8|,\ m,\ q_T) = (4,\ 2,\ 8,\ 11,\ 44),
\qquad
(9,11,13),\qquad P_2=\tfrac{371}{1089}.
```

**Channel I. Toral returns** (`D0-TORAL-RETURN-GROUP-LADDER-001`, `D0-GOLDEN-CLASS-STERILE-RETURNS-001`). Take $`T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)`$ and $n>0$. The eigenvalues in [§01.21.4](#01214-growth-rate-and-symbolic-coding) have moduli different from one, so $B_n=T^n-I$ is invertible over $\mathbb R$. A lift $x$ represents a point fixed by $T^n$ exactly when $B_nx$ is integral. Changing the lift adds an element of $B_n\mathbb Z^2$. The inverse $[v]\mapsto[B_n^{-1}v]$ gives $\operatorname{Fix}(T^n)\simeq\mathbb Z^2/B_n\mathbb Z^2$. The two [Smith factors](../04_CERTIFICATES/vp_toral_return_group_origin_of_scene.py#L21-L30) are the gcd $g$ of the four entries and $|\det B_n|/g$. Here `0` denotes the one-element group. Each count includes shorter orbits whose period divides $n$.

```
n      : 1      2      3        4      5       6
Fix    : 0      0      (Z/2)^2  Z/5    Z/11    (Z/4)^2
#Fix_n : 1      1      4        5      11      16
```

The [periodic determinant](../03_FORMALIZATION/D0/Synthesis/LefschetzZoneExclusion.lean#L123-L138) is $(-1)^n-(-1)^nL_n+1$. Its absolute value is $L_n$ for odd $n$ and $L_n-2$ for even $n$. Since $T^3-I=-2T^2$ with $T$ unimodular, the third return is precisely the two-torsion. Its three nonzero points form one cycle (`D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001`). Compare the [anti-periodic count](../03_FORMALIZATION/D0/Dynamics/TraceHeatLucasCore.lean#L32-L62) $|\det(T^n+I)|$. [Neither count equals 13](../03_FORMALIZATION/D0/Synthesis/LefschetzZoneExclusion.lean#L224-L235). A sum of two anti-periodic counts equal to 13 must use 4 and 9. This determines a value pair, leaving the levels ambiguous (`D0-LEFSCHETZ-ZONE-EXCLUSION-001`). Both index pairs $(0,4)$ and $(3,4)$ work if zero is allowed.

To construct a candidate window, attach a sign to each role and take the first count above the resulting capacity (`D0-TORAL-ORIGIN-OF-QT-NONCIRCULAR-001`). The determinant describes orientation reversal. Retaining the sign as a separate bit is part of this rule.

```math
\begin{aligned}\mathrm{Role}_T&=\mathrm{Fix}(T^3),\quad |\mathrm{Role}_T|=4,\quad \exp \mathrm{Fix}(T^3)=\Delta_T=2,
\\\mathrm{Orient}&=\mathbb Z/2\quad (\det T=-1),
\\\Omega_T&=\mathrm{Role}_T\times\mathrm{Orient},\quad |\Omega_T|=8.\end{aligned}
```

```math
\begin{aligned}n^*&=\min\{n\ge1:\#\mathrm{Fix}_n>|\Omega_T|\}=5,
\\m&=\#\mathrm{Fix}_{n^*}=11,
\\q_T'&=|\mathrm{Fix}(T^3)|\,|\mathrm{Fix}(T^5)|=4\cdot11=44.\end{aligned}
```

Every strict integer threshold from 5 through 10 gives 11. Thresholds 4 and 11 give 5 and 16 respectively. Here $m$ is a capacity. The turn count of [§01.22](#0122-candidate-return-windows-from-terminal-capacity) is $m_T=7$.

**Consequence for the invariant (`D0-TORAL-ORIGIN-OF-P2-001`).** Use $m=11$ as the centre and the exponent $\Delta_T=2$ as the spacing $\Delta$. For $(m-\Delta,m,m+\Delta)$ one gets $N=33$ and $\sum_i n_i^2=371$. With two independent uniform draws of vertices, $P_2$ is the probability of a common zone. The [centred identities](../03_FORMALIZATION/D0/Synthesis/SceneAnisotropyCapacityWeld.lean#L63-L81) give (`D0-EXCESS-COLLISION-EQUALS-OMEGA8-001`)

```math
\begin{aligned}
\sum_i n_i^2 - \frac{N^2}{3} &= 2\Delta^2=|\Omega_8|=8,
\\P_2 &= \frac13+\frac{|\Omega_8|}{N^2}=\frac{371}{1089},
\\m^3-\prod_i n_i &= m\Delta^2=44=q_T.
\end{aligned}
```

The excess equals the number of signed roles. The triangle deficit of the complete tripartite graph equals the return modulus. These equalities of counts do not identify the underlying sets. For the dependence on spacing see [§02.34d](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234d-centred-triple-calculus-the-excess-collision-identity-and-the-toral-reading-of-p_2).

**Channel II. Typed preparation** (`D0-TYPED-LADDER-CENTERING-FORCES-Q2R2-001`). Use $r\ge2$ independent write lines over $q\ge1$ letters. A complete record includes one sign, so $|\Omega|=2q^r$. An atomic snapshot of $k$ lines is blank or, for $k>0$, fully filled. Thus $a(q,0)=1$ and $a(q,k)=1+q^k$ for $k>0$. Keep one mask per weight $k$. The $r+1$ levels below give the adjacency rank over $\mathbb R$ **if** joined as a complete multipartite graph. Indeed, one row per part on one column per part gives the all-ones matrix minus the identity, with eigenvalues $r,-1$. All other rows repeat.

```math
z_k(q,r) = 2q^r + a(q,k),\qquad k = 0,\dots,r,\qquad \operatorname{rank} = r+1.
```

The first two increments are $q$ and $q^2-q$. For $q\ge1$ they coincide exactly at $q=2$. A third increment would then be $2^3-2^2=4$. Hence for $r\ge2$ the [positive constant-step condition](../03_FORMALIZATION/D0/Synthesis/ZoneCountCompleteness.lean#L381-L406) holds exactly at $(q,r)=(2,2)$, giving $(9,11,13)$. With just two levels there is only one step and no comparison. Equal steps are an additional assumption.

To count **all** masks (`D0-TYPED-INVENTORY-ORIGIN-OF-QT-001`), keep the mask as part of each [inventory entry](../04_CERTIFICATES/vp_typed_memory_and_atomicity.py#L81-L99). Every mask has $2q^r$ live entries and one blank archive entry. The nonempty masks contribute $\sum_{k=1}^r\binom rk q^k=(1+q)^r-1$ additional filled entries. Thus

```math
\mathrm{Inv}(q,r) = 2^r\cdot 2q^r + 2^r + (1+q)^r - 1,\qquad \mathrm{Inv}(2,2) = 32 + 4 + 9 - 1 = 44.
```

**What is exchanged?** The four masks have 9, 11, 11 and 13 entries. Choosing a whole fibre at each weight gives 33. Now [swap the lines in each entry as well as in its mask](../04_CERTIFICATES/vp_typed_ladder_centering_and_two_channel_weld.py#L20-L50). Only the empty and full masks are fixed. Each fixes four live values (two equal-bit pairs with either sign). The empty mask fixes one blank archive entry, the full mask one blank and two filled entries ([§01.8.3](#0183-typed-memory-from-future-continuations-and-atomicity-boundary), `D0-OMEGA8-CARRIER-SWAP-EQUIVARIANCE-001`). There are $8+4=12$ fixed entries. The others come in pairs, giving $12+(44-12)/2=28$ orbits.

**Agreement and its limit** (`D0-TWO-CHANNEL-SCENE-WELD-001`, `D0-LUCAS-WELD-NOT-A-SELECTOR-NOGO-001`). The calculated tuples agree in all five counts. At $q=42$ the first return above $2q^2=3528$ is also $2q^2+q+1=3571$ at $n=17$, but the typed increments are 42 and 1722. Agreement of centres cannot replace the equal-step rule.

**Two actions on the masks** (`D0-THREE-ZONES-SEED-ORBIT-IDENTIFICATION-001`). The swap has three orbits by weight. Modulo two, $T$ fixes $00$ and cycles $10\to01\to11\to10$. The two weight-one masks have images of different weights. Thus $T$ does not act on the swap quotient. Interpreting a state as a halt needs a rule. Eight signed roles **plus** a distinct halt require at least nine places. The first eligible return has 11 (`D0-M1-MINIMALITY-THRESHOLD-FORCING-001`). [Check the actions and thresholds](../04_CERTIFICATES/vp_three_zones_seed_orbit_functor.py).

**Integral returns** (`D0-GLOBAL-RETURN-STERILITY-GOLDEN-FORCING-001`). Take an integral two-by-two matrix $A$ with trace $t$ and determinant $d$. Requiring exactly one fixed point for $A$ and $A^2$ gives $|1+d-t|=|1+d+t|=1$ by $A^2-I=(A-I)(A+I)$. Equal signs give $(t,d)=(0,0)$ or $(0,-2)$. Opposite signs give $d=-1$ and $|t|=1$, precisely the [unimodular possibilities](../03_FORMALIZATION/D0/Synthesis/LefschetzZoneExclusion.lean#L109-L121). [Comparing Smith factors](../04_CERTIFICATES/vp_toral_return_group_origin_of_scene.py#L70-L84) for entries from −4 to 4 tests just the first eight returns of the qualifying sample.

**Line count** (`D0-STEP-TWO-AND-LINE-COUNT-NOGO-001`). The atomic ladder above has equal increments over at least three levels only for two binary lines. This result concerns that ladder. A third checking line is compatible with the general verification contract.

**What a finite test can decide** (`D0-TRANSITIVE-DEFECT-AND-COLLISION-UNIQUENESS-001`).
1. For an element of $\mathrm{GL}_2(\mathbb F_2)$, order three is equivalent to transitivity on the three rays. Each ray has one nonzero vector, so the action is faithful. The lifts $`A_t=\left(\begin{smallmatrix}0&1\\1&t\end{smallmatrix}\right)`$ with $t=1,3$ have identical reductions. Their integer return counts $(|t|,t^2)$ are $(1,1)$ and $(3,9)$. [Replay the distinction](../04_CERTIFICATES/vp_transitive_defect_and_collision_uniqueness.py).
2. Write the offsets from an integral mean as $(-d_1,d_1-d_2,d_2)$ with $d_1,d_2$ nonnegative integers. Requiring the sum of their squares to be eight gives $d_1^2-d_1d_2+d_2^2=4$. Thus $(2d_1-d_2)^2+3d_2^2=16$, and likewise with the indices exchanged. Each coordinate is at most two. The solutions $(0,2),(2,0),(2,2)$ permute $(-2,0,2)$. Only the last puts them in increasing order.
3. Two binary lines have four complete joint outcomes when every pair in $`\{0,1\}^2`$ occurs and can be distinguished ([§01.20](#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9)).

**Representation assumptions** (`D0-M1-REPRESENTATION-UNIQUENESS-001`).
1. By the [classification of connected abelian Lie groups, Theorem 5.1](https://mathweb.ucsd.edu/~hwenzl/torus.pdf#page=1), such a group is $\mathbb R^k\times\mathbb T^m$ up to isomorphism. Compactness gives $k=0$ and dimension two then gives $m=2$. Distinct checking lines alone imply none of those hypotheses.
2. Over a field of $q$ elements, nonzero vectors in dimension $r$ split into rays of $q-1$ elements. For **integers** $q,r\ge2$, the equation $(q^r-1)/(q-1)=3$ gives $1+q=3$ when $r=2$. For $r\ge3$ the sum is at least $1+2+4=7$. Thus the only solution is $(2,2)$.
3. For a positive integral spacing, $\Delta^2=2^r$ requires an even exponent $r$. The least even $r\ge2$ is two. Without minimality $r=4,\Delta=4$ also works. The [finite checks](../04_CERTIFICATES/vp_m1_representation_uniqueness.py#L43-L90) use specified ranks, $2\le q,r\le9$ for the ray count and $1\le r\le20$ for the square test.

**What remains to be justified.** Each calculation is reusable at its stated inputs. For a physical application derive the admissible operations, the way the two lines compare retained records and the costs at which they do so. Numerical agreement on the scene cannot supply that derivation.

## 01.23 Using the finite support

Each application adds a representation or a readout to the stated finite data.

### Lorentz interpretation of four roles
The [four matrices](../03_FORMALIZATION/D0/Algebra/GammaMatrices.lean#L37-L84) use the convention $\eta=\operatorname{diag}(1,-1,-1,-1)$.
Their [Clifford relation](../03_FORMALIZATION/D0/Algebra/Clifford.lean#L5-L8) is $`\{\gamma^\mu,\gamma^\nu\}=2\eta^{\mu\nu}I`$.
Four labels alone would also admit a positive definite form ([§01.14](#0114-integrated-theorem-φ-rigidity-and-dimension-graded-detector-quantum)). The [Lorentz bridge](../03_FORMALIZATION/D0/Bridge/LorentzBridge.lean#L7-L20) takes the macroscopic limit and integration of the spin cover as hypotheses.
Identify the measured metric and clock before applying this algebra. See [§07.26](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0726-graph-distance-signature-and-the-smooth-limit).

### Projective closure of the two-branch defect plane
In $\mathbb F_2^2$ each ray has exactly one nonzero vector. The [map](../03_FORMALIZATION/D0/Defect/Basic.lean#L8-L23) $(x,y)\mapsto(y,x+y)$
[cycles the rays](../03_FORMALIZATION/D0/Spectrum/BranchDefectProjectiveGeneration.lean#L34-L53) in the order $(1,0),(0,1),(1,1)$.
This is the action on masks in [§01.22a](#0122a-two-channel-origin-of-the-scene-toral-return-groups-and-typed-preparation). Assigning the three rays to physical generations requires a further map.

### Topological tick-gauge and archive floor projection
Here $\eta$ denotes a step size. For real scores, injectivity of the exponential gives [equality of the raw responses](../03_FORMALIZATION/D0/Geometry/ArchiveTickGaugeFixing.lean#L7-L23) $e^{\eta G_i(x)}=e^{H_i(x)}$ for all $x,i$ exactly when $H=\eta G$.
After normalizing $\rho_i e^{H_i}$ at fixed $\rho_i>0$, adding the same constant to all scores leaves the output unchanged. [Book 08 §08.37](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0837-results-available-for-a-transfer) gives the converse and the separate projection at fixed mass.
On $N>0$ sites each constant state of total mass $M$ has value $M/N$. A map preserving mass and homogeneity fixes that state.

### Born readout as finite effect-frame theorem
In [§01.17.1](#01171-finite-frame-born-20-effects-coarse-graining-and-tensor-consistency) the finite responses $r_i$ are nonnegative rationals with sum $R>0$.
[Recovery](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L44-L73) requires $p_iR=r_i$, so each $p_i$ is fixed.
Multiplying both responses $(1,2)$ by two leaves the same probabilities $(1/3,2/3)$. The total cannot be recovered from the normalized weights.

### Which response is quadratic?
The [parallelogram identity](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean#L23-L50) is proved for a supplied rational quadratic form.
A quarter turn changes the sign of the mixed term and exchanges the diagonal coefficients.
Invariance and unit calibration then give $x^2+y^2$ ([§01.17.1a](#01171a-quarter-turn-invariance-within-the-quadratic-class), [finite check](../04_CERTIFICATES/vp_born_quadratic_origin.py)).
The same rotation also preserves $(x^2+y^2)^2$, which agrees on unit inputs and gives 16 instead of 4 at $(2,0)$. The detector model must justify the quadratic restriction.

### Torus shell overlap
[Noncommutation](../03_FORMALIZATION/D0/Matter/GenerationOverlapResponseOrigin.lean#L85-L95) concerns radial adjacency $A$ and phase drift $D$.
The [numerical example](../04_CERTIFICATES/vp_generation_selector_origin.py#L22-L79) uses orthonormal eigenbases of $D$ and $D+A$. It squares their overlaps to form $O_{ij}=|\langle u_i,v_j\rangle|^2$.
This choice of bases and readout needs its own justification for [flavour mixing in §04.10](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0410-ckm-basis-selection-and-mixing).

### Fixed detector time ladder
The [integer model](../03_FORMALIZATION/D0/Core/FixedDetectorTimeLadder.lean#L8-L45) uses the same weights at every step,
$\psi_n=T^n\psi_0$ and $R_n=\sum_i w_i\psi_n(i)^2$.
Equal evolved states give equal readings. The converse fails for $\psi$ and $-\psi$. A negative weight gives a negative reading on its coordinate vector and a zero weight hides that coordinate.

### Cut-and-project quasicrystal operator origin
Irrational rotation rules out an exact phase period ([§01.21](#0121-hurwitz-rigid-phase-generator-and-non-resonant-spatial-unfolding)). The [record of window sizes](../03_FORMALIZATION/D0/Physics/QuasicrystalPhenomenology.lean#L19-L39) supplies 44, 20, 710 and 35 as data.
The [finite applications](../03_FORMALIZATION/D0/Physics/QuasicrystalPhenomenology.lean#L50-L70) use separate windows, flips and sector weights.
For instance, [`NonzeroAcceleration`](../03_FORMALIZATION/D0/Physics/PhasonFlipInertia.lean#L12-L36) already supplies a flip at some tick $k$. The count is zero at $k$ and one at $k+1$.
[Replaying the count](../04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py) still leaves the relation to measured acceleration open.

## 01.24 Mobius-Witness topological halting

Choose a cyclic order of the signed roles in [§01.20](#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9). The underlying set is

```math
\Omega_8=\{A,B,C,D\}\times\{+,-\}.
```

A separate witness $\omega_0$ provides an address fixed by the shifts,

```math
V_9=\Omega_8\sqcup\{\omega_0\}.
```

The [cardinalities and archive growth](../03_FORMALIZATION/D0/IM/FractalContinuumAndWitnessHalting.lean#L28-L40) leave the time of reading open (`D0-IM-005`). Suppose the witness is read after one cycle. For $G_8=\mathbb Z/8$ write $P_g$ for [shift](../03_FORMALIZATION/D0/Topology/WitnessHalting.lean#L19-L28) by $`g`$ and $F_N$ for the emission matrix on these eight slots. With equal weights the average is

$$
E_\Omega = \frac{1}{|G_8|} \sum_{g \in G_8} P_g F_N P_g^\dagger.
$$

Conjugating by a shift permutes the summands. For [a diagonal input](../03_FORMALIZATION/D0/Topology/WitnessHalting.lean#L54-L76) each entry occurs once in each diagonal slot. Entries $1,\ldots,8$ thus give $(9/2)I$ (`D0-IM-004`). The [one-step shift](../03_FORMALIZATION/D0/Topology/WitnessHalting.lean#L78-L91) itself survives unchanged and is nonscalar. A visit to each label alone does not imply equal weights.

For a physical return [Book 03 §03.18](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0318-counting-the-terminal-cycle) needs the step and traversal rule. [Book 06 §06.5](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#065-forgetting-maps-as-typed-quotients) asks which answers survive a projection.

## 01.25 Who can distinguish two histories in time?

The [finite comparison contract](../03_FORMALIZATION/D0/Foundation/FutureExecution.lean#L109-L142) separates histories with different required future answers. For an action due now fix the holder $i$, deadline $t$, permitted adaptive strategies $\pi$ and visible transcript $o$. Include refusals and unavailability only when readable by that holder in time. For a finite transcript alphabet write

$$
 h\sim_{i,t}h' \quad\Longleftrightarrow\quad
 \Pr(o\mid h,\pi)=\Pr(o\mid h',\pi)\quad\text{for every permitted }\pi,o .
$$

Compute a finite deterministic table backwards from the deadline. At each step compare immediate outputs and successor classes for every permitted input. Preserve the time and recipient of each output. For stochastic histories compare laws of visible transcripts, using all measurable events in place of individual $o$ for general signals. Different transitions between hidden states can give identical laws on the visible data.

The [three levels of information](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) are the researcher's profile of all future answers, the holder's local data at the deadline and one realized transcript. For an unknown two-bit word, some coordinate query separates each pair of words. No one coordinate identifies all four words. For another example, let $r$ be a fair bit independent of $b$. The early answer $r\oplus b$ alone has the same law for both values of $b$. Releasing $r$ later restores $b$ exactly by a joint reading.

For an exact Boolean answer $f$ on deterministic histories, the same permitted plan $\pi$ must work on **every** history. A decoder exists precisely when equal transcripts under this plan imply equal values of $f$. Necessity follows by applying the decoder. For sufficiency, assign each observed transcript its common answer and choose either answer off the image. For example, the parity of the two bits above cannot be recovered with one coordinate query.

At the [source revision](https://github.com/gvakhrushev/d0_15/blob/66386793c6d1aa5543ab3f562102f8082a2c9124/03_FORMALIZATION/D0/Foundation/VerificationCore.lean#L500-L539), `represented_deadline_eq` assumes the view is a function of the future profile. Equal represented states give equal views for each plan. The separate criterion `one_strategy_iff` above tests **one** plan across histories. Its proof uses classical decidability to test for a true answer in a fibre. It supplies no time or cost bound on decoding.

**A return that conceals its own error.** In the [old-letter comparison](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#genuine-verification-of-prior-letter), the old socket is reconnected at the output of the second exchange $W$ in the first pass $V$. Its holder has no copy of the old letter and cannot see the other socket. With the other visible data fixed, let $AB$ become $BA$ and $BB$ stay $BB$. The holder sees B in both cases but owes different answers. The two error probabilities of any randomized binary decision sum to one, giving worst-case error at least $1/2$.

A second pass restores the input even after a wrong first answer. In the [two-pass experiment](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) the first return is already testable. [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0327-applying-the-action-to-gravity) also uses the times of delivery to charge work. The old letter and the absolute scale of the price are tested in separate repetitions on the same protocol.

### The cost of replacing an experiment

Let $C(o\mid h)$ give the required answer law and $Q(y\mid h)$ a proposed substitute on finite sets. A common stochastic matrix $D(o\mid y)$ gives $(QD)(o\mid h)=\sum_y Q(y\mid h)D(o\mid y)$ without access to $h$. The [Blackwell comparison](https://arxiv.org/pdf/1701.07602#page=2) concerns exact simulation. Measure the error in the direction $Q\to C$ by

$$
 \min_D\max_h \tfrac12\sum_o|C(o\mid h)-(QD)(o\mid h)|.
$$

For the [two reference assignments](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) with count difference two, the aggregate threshold gives one in both cases. A named contact answers zero and one. Any processor of the constant output gives a common probability $s$ of saying yes. The minimum of $\max(s,1-s)$ is $1/2$. [Paid processing](#when-can-the-same-processor-meet-a-deadline) below gives the loss at a deadline. Additional data leave the bound intact if their **joint** law with the available signal agrees across histories. Equal marginals alone need not suffice, as the pair $(r\oplus b,r)$ shows.

There is a simple test even when the processor may drop outcomes. Suppose the two columns of a response table correspond to two prior histories. All entries are positive. Divide each first-column entry by its second-column entry. For a nonzero output row with coefficients $a_i\ge0$ and columns $x_i,y_i$, the ratio is $\sum_i a_i x_i/\sum_i a_i y_i$. This averages $x_i/y_i$ with weights proportional to $a_i y_i$. Thus the largest ratio divided by the smallest cannot increase. Changing the units of either column or either row cancels from this quotient. If a purported continuation strictly reduces it, no common processing can reproduce the old table up to these unit changes. Conditioning the processing on the hidden history changes the experiment.

For a [staged protocol](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), marginalize all future outputs before checking a prefix. Later choices cannot change the law already received. In addition, the local action must be a function of the actual predecessors available to its holder. A perfectly reversible global permutation may fail this second test. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) applies the distinction to causal order.

The input distribution matters even for a deterministic clock. In the [four-position calculation](../90_ARCHIVE/d0_closure_2026_12_22/d0_research_checks.py#L193-L226), two permutations $P,R$ of 65,536 words disagree on 65,280 successors. The answers $[y=Px]$ and $[y=Rx]$ differ on two values of $y$ for each such $x$. The fraction is $255/8388608$ on independent uniform pairs but $255/256$ on uniform pairs $(x,Px)$. A small error measured on independent inputs may thus miss most errors on actual continuations. See the [order of events in the same two routes](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points).

### What can still be asked after an exact answer?

Consider the [alternative field test in Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread). Two preparations $\xi_0,\xi_1$ must be identified without error. Take orthonormal inputs $e$ (early receipt) and $\Omega$ (coherent later delivery) and put

```math
 p=\varphi^{-1},\qquad q=p^2=1-p,\qquad
 \xi_0=\sqrt p\,e+\sqrt q\,\Omega,\qquad
 \xi_1=-\sqrt q\,e+\sqrt p\,\Omega .
```

Keep the first answer. On separate trials give the same instrument either $e$ or $\Omega$ without a tag identifying the input. Write $E,B$ for the respective probabilities of a later yes. Even with additional quantum memory they have the form

$$
  E=p u+q v,\qquad B=q u+p v,\qquad 0\le u,v\le1 .
$$

For example, the positive effect of the joint outcome “first 0, later yes” has zero expectation on $\xi_1$, so its positive square root annihilates $\xi_1$. Its compression to the plane is $u|\xi_0\rangle\langle\xi_0|$. The other yes effect gives $v|\xi_1\rangle\langle\xi_1|$. This uses [exact verification](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003a-exact-verification-forces-orthogonal-registration-supports). Conversely a reader allowed to randomize can use $u,v$ as conditional probabilities after the first answer.

Suppose the target rates on $e,\Omega$ are $0,r$ with $0\le r\le1$. If both errors are at most $\delta$, then $q(r-\delta)\le qB\le pE\le p\delta$, hence $\delta\ge qr$. Equality holds at $u=0,v=r$ ([exact bounds](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/Blackwell.lean#L17-L35)). If the sum of the two first-answer error probabilities including refusals is $\epsilon$, then [the imperfect bound](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_QUESTION_RU.md) gives $qr\le2(\epsilon+\delta)$. The [optimal tradeoff](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/ONE_QUESTION_RU.md) allows arbitrary finite positive measurements on the plane. Restricted instruments can do worse.

Book 03 computes $r$ from the fraction of signed inputs on which two switch commands differ, using the assigned probabilities. Requiring the same rate on the coherent $\Omega$ with the origin answer retained is an additional physical condition. The two exact readings then force $r=0$. Separately, for any $r$, one can measure in the $\xi$ basis for the first question or use the effect $r|\Omega\rangle\langle\Omega|$ for the second. Two lines in the [verification contract](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean) do not supply the joint operation.

### What can fresh letters reconstruct?

Take independent letters with probabilities $p,p^2$ and costs one and two for A and B respectively. Keep just the fact that the first two letters differed. The lost names AB and BA each had mass $p^3$. A holder with this label can ask two different questions.

* **Which order occurred?** The label is constant across the two histories. If the reader always guesses and reports AB with probability $s$, its conditional errors are $1-s$ and $s$, with average $1/2$ for equal priors. The worst is $1/2+|s-1/2|$. Using only $N\ge1$ independent fresh letters, with no other random input, the best worst-case error is $1/2+p^{3N}/2$ by [Book 00 §00.3b](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003b-symmetrizing-the-golden-source-exact-price-and-parity-uniqueness). Early decisions can ignore the unused letters.
* **Draw another name with the right frequencies.** A fair coin would suffice. A deterministic choice from those $N$ letters misses the conditional law in total variation by at least $p^{3N}/2$, attained by [parity](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L380-L403) (`GoldenAddress.parity_optimum`). Multiplied by the probability $2p^3$ of this label the contribution is $p^{3N+3}$. An exact fresh choice with finite mean work is possible if we remove the deadline.

Counting refusal as an error cannot improve the minimum, since it could always be replaced by a guess. The distribution of a new draw can be tested by repeating the preparation with just the label and independent fresh letters.

**Least mean work for a fresh fair choice.** Read B as one order and AA as the other. After AB start again. Both decisive words cost 2 and have mass $p^2$. A repeat costs 3 and has mass $p^3$. The probability of still waiting after $n$ attempts is $p^{3n}$. Each order has probability $p^2/(1-p^3)=1/2$. The mean work is

$$
 C=2+\frac{3p^3}{1-p^3}=2+\tfrac32 p .
$$

This is half the work of reading pairs until they differ. That rule spends $2(p+2p^2)$ per attempt and succeeds with probability $2p^3$, so the mean is $(p+2p^2)/p^3=2C$. It also works at unknown nondegenerate weights. The shorter rule uses $p^2=1-p$.

**Why no stopping rule costs less.** Let $W$ be the work of an almost surely terminating fair rule using only fresh letters. Each terminal word of cost $k$ has mass $p^k$. For each answer separately, cap the bill at $3n$ and count even the paths still waiting. Neither cost 0 nor 1 fits in mass $1/2$. If no word costs 2 for this answer, it contributes at least $3/2$ for $n\ge1$, more than $C/2$. Otherwise there is exactly one. The remaining mass is $1/2-p^2=p^3/2$. The first three units contribute $2p^2+3p^3/2$. For the tail subtract 3 from each remaining cost and divide its mass by $p^3$. This gives the same single-answer bound at cap $3(n-1)$, even without requiring the shifted costs to come from a tree. Induction from cap zero and addition over the two answers give

$$
 \mathbb E\min(W,3n)\ \ge\ C(1-p^{3n}) .
$$

The proposed rule attains equality at every such cap. Monotone convergence gives the mean bound. [`trialBill_eq` and `fair_work_minimum`](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L407-L475) check the geometric sum and the capped bound. At cost $k$ the mass still required for one answer must decrease by a nonnegative integer multiple of $p^k$. This part of `D0-GOLDEN-READOUT-SYMMETRIZATION-COST-001` concerns one independent fresh choice without an auxiliary signal. The worst-case time is unbounded.

**A binary answer.** The exact probabilities of bounded deterministic tests are the elements of $G=\mathbb Z+\mathbb Zp$ between zero and one. Each branch preserves $G$ because $p^2=1-p$. For the converse ask for the less likely answer, of probability $z=a+bp\le1/2$. If $|b|\le1$ only $0$ and $p^2$ are possible. Otherwise put the entire answer inside A. Its new conditional probability is

$$
 z/p=(a+b)+ap,\qquad |a|\le1/2+p|b|<|b|.
$$

Take complements as needed and repeat. Since $1/2<p<2/3$, the probability stays in $[0,1]$ and the absolute integer coefficient decreases until the base case. Only one branch needs another letter. See [`finite_event_iff`](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L45-L97).

**A list of answers by a given deadline.** The full cost is due before each letter is available. A decision to read must allow time for **either** result. Fix $D=n+1\ge2$. For each requested mass $z_i=a_i+b_i p$ with integer coefficients, apply the [count update](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L246-L259)

$$
 (u_i,v_i)=S^n(a_i,b_i),\qquad S(a,b)=(a+b,a).
$$

A finite probability list is attainable by $D$ exactly when it has such integer representations and all resulting counts are nonnegative. Stop each word on first reaching cost $n$. The cost-one and cost-two choices give the Fibonacci recurrence. There are $F_{n+1}$ words ending at $n$ and $F_n$ overshooting to $n+1$ by a final B, with $F_0=0,F_1=1$. This is the [cut](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) $`W_n`$. Earlier decisions extend to the cut. Splitting a cost-$`n`$ word risks a B beyond the deadline. Each $S$ divides the represented mass by $p$, so $z_i=u_i p^n+v_i p^{n+1}$. Irrationality makes the integer counts unique. They sum to the two available counts since $\sum_i z_i=1$, so disjoint allocations suffice.

For a nonconstant law the first successful $D\ge2$ is the least deadline. [Book 03 §03.28](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#earliest-finish-and-least-mean-work) shows that a larger deadline can lower the mean work and that $2D-2$ always suffices for the minimum. Its [exchange rule](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#a-direct-rule-for-any-number-of-answers) uses the same two counts to resolve competing requests for one word. A constant answer takes zero work. For every positive mass in $G$ both counts eventually become positive since $u_i/F_{n+1}=a_i+b_i F_n/F_{n+1}\to z_i$ and $v_i$ is the previous first count. A zero mass uses no words.

**Can a holder sample the addresses inside a label?** Consider a positive label of mass $x$ from such a cut. To give a particular old word of cost $m$ its correct share a fresh test must have probability $p^m/x$. A bounded fresh test exists precisely when $x=p^j$ for an integer $0\le j\le m$. Thus one requested word already tests the label. When the test succeeds the entire conditional list lies in $G$, and the preceding allocation realizes it at a finite new deadline.

Here is why. Both $p$ and $1/p=1+p$ belong to $G$. A successful bounded test gives $1/x=(p^m/x)p^{-m}\in G$. Each $y=c+dp\in G$ satisfies $y^2=d^2+cd-c^2+(2c-d)y$. Apply this to $x$ and $1/x$, multiplying the latter equation by $x^2$. These are the two integer equations of [Book 06 §06.6.A](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split), which exclude $p<x<1$. While $x<1$, divide by $p$ and keep the reciprocal in $G$ as well. Since $x\ge p^m$, we reach 1 within $m$ divisions. Conversely $p^{m-j}$ is the mass of $m-j$ successive A's. See [`exact_address_iff`](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L158-L178).

The mixed label $2p^3$ fails this test. Its inverse is $(3+2p)/2$, outside $G$. [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#minimum-work-with-several-words-per-answer) computes the cost of producing a new label when whole words are scarce. **Recovering the original cut** is a different task. For example, suppose an additional reading approximates $z=p\sum_{j\ge0}C_jp^j$ with absolute error at most $\varepsilon$, where $C$ codes A as 0 and B as 10. At $n=2$ the words AA, AB and B give intervals $[0,p^2],[p^2,p],[p,1]$. Their indices modulo two suffice when $2\varepsilon<p^3$. At equality all three can give the reading $1/2$, so one extra bit cannot suffice. See the [general threshold for a fixed cut](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) and [finite checks](../02_REGISTRY/research/sources/d0_condensed_observations_2026-12-29/check_observations.py#L66-L95).

### When can the same processor meet a deadline?

Apply the [comparison of experiments](#the-cost-of-replacing-an-experiment) with the independent letters of this section. The holder receives only the output of $Q$, then uses these letters as its sole source of randomness. Charge just this extra work. Write $R$ for the common stochastic processor (called $D$ in the earlier minimum). Let $\delta$ be the least worst-row total variation error between $C$ and $QR$ over unrestricted $R$, and $\delta_D$ the least error when **every** run must finish by cost $D$. Here $G=\mathbb Z[p]$ and $K=\mathbb Q(p)$ with $p=1/\varphi$.

**A sharp error for a lost bit.** For the two reference assignments the statistical optimum uses probability $1/2$. At a paid deadline $D=n+1\ge2$ put

$$
 E_D=3\max(1,\lfloor 2n/3\rfloor),\qquad
 \delta_D=\tfrac12(1+p^{E_D}).
$$

For $D=2,3,4,5,6,7$ the respective exponents are $3,3,6,6,9,12$. Allowing an extra unit of work need not improve the best error.

Minimize $z=|2s-1|$ over attainable probabilities $s$ of saying yes. The worst error is $(1+z)/2$. At $D=2$ inspect $0,p^2,p,1$. For $n\ge2$, [Book 03, gap proof](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-precisely-must-the-two-probabilities-be-known) expands the difference of the event and complement counts as $M(F_{n-1},-F_n)+L(F_n,-F_{n+1})$ in an integer basis. Thus $z=p^{2n}|M-pL|$ with $|MF_n+LF_{n+1}|\le F_n$. The gap is nonzero since $1/2\notin G$. If $L=0$, then $|M|=1$. Otherwise $M,L$ have opposite signs. A factor below $\varphi^2=2+p$ requires $|M|=1$, and the count bound then forces $|L|=1$, giving factor $\varphi$.

Thus a gap at most $p^{2n-2}$ can only be $p^{2n},p^{2n-1}$ or $p^{2n-2}$. Also $z\equiv1\bmod 2G$ and the powers of $p$ repeat $1,p,1+p$ modulo $2G$. Exactly one candidate remains, $p^{E_D}$. To attain it write $p^{E_D-n}=u+vp$. For $n\ge2$ we have $1\le E_D-n\le n$, so the Fibonacci recurrence gives $|u|\le F_{n+1}$ and $|v|\le F_n$. The parities match $p^{-n}=F_{n+1}+F_np$. Thus $(F_{n+1}+u)/2,(F_n+v)/2$ are valid counts for one event. The [finite check](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L114-L158) compares all attainable probabilities through $D=12$.

An independent [Lean proof](../03_FORMALIZATION/D0/Representation/GoldenAddress.lean#L849-L910) (`GoldenAddress.paid_bias_minimum`) gives the least absolute imbalance over both signed count columns with their bounds and parities. It shifts the counts $n$ times, then bounds the value at the other root $-\varphi$. For $n\ge2$ any value below $\varphi^2$ in the scaled comparison has second coefficient $0,1$ or $-1$. The parities again determine the minimum, and reversing the shift constructs a witness.

**Two short experiments that need a long conversion.** Let the available signal and the required success probabilities be

```math
 Q=\begin{pmatrix}p&p^2&0\\p^3&0&2p^2\end{pmatrix},
 \qquad C_{\rm yes}=\binom{0}{p^2}.
```

Both can be generated by cost 3. In the second row of $Q$ use AB for the first output, B and AA for the last. A processor with success column $r$ needs $Qr=C_{\rm yes}$. Nonnegativity forces $r_1=r_2=0$, then $r_3=1/2$. The [fair repeat](#what-can-fresh-letters-reconstruct) realizes zero error with finite memory and almost sure termination. No fixed deadline does since $1/2\notin G$. In fact

$$
 \delta_D=p^{E_D+2}\qquad(D\ge2).
$$

Each word delivered by the deadline has mass at least $p^D$. Hence any positive $r_1$ costs at least $p^{D+1}$ in first-row error, more than the proposed bound since $E_D\ge D$. With $r_1=0$ set $r_2=0$ and minimize $p^2|2r_3-1|$ by the preceding result. The signed solution $(\varphi,-\varphi^2,0)$ satisfies $Qr=C_{\rm yes}$ over $G$ but violates the probability bounds. [The two-channel check](../04_CERTIFICATES/vp_golden_readout_symmetrization.py#L114-L158) runs through $D=6$.

**A test for any two finite channels over $K$.** A finite-state machine terminating almost surely attains the statistical minimum if no deadline is set. A bounded deadline attains it exactly under the following arithmetic test.

1. Find $\delta$ by linear programming. For every history and subset of output labels bound the target subset probability minus the processed one by the same error. These inequalities give total variation. Include row sums and nonnegativity. A minimizing vertex has entries in $K$ by linear elimination. Thus $\delta\in K$ and the [finite machine of Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#optimal-choices-with-finite-memory) can implement each row of this processor.
2. Fix $\delta$. Keep the row sums and every inequality tight **throughout** the optimal face, including any entry forced to zero. Detect these constraints by maximizing each slack on that face. Check whether the resulting equalities admit a signed solution over $G$. Substitute $a+bp$ for each entry, clear rational denominators and equate the coefficients of $1,p$. This is an integer linear system.
3. Necessity follows from the finite cut. For sufficiency average optimal points witnessing strict slack in each remaining inequality, or take any optimum if none remain. A relative neighbourhood of this point in the retained affine space is feasible. Its directions have a basis over $K$, scalable to vectors over $G$. From the signed solution approach the average by rounding the coordinates of the displacement in this basis to multiples of $p^k$ as $k$ grows. This gives a stochastic optimum over $G$ and hence a common finite deadline.

**If the test fails**, the gap $\delta_D-\delta$ is bounded above and below by positive constant multiples of $p^{2D}$ for all sufficiently large $D$. The constants may depend on both channels. In fact $(\delta_D-\delta)/p^{2D}$ takes only finitely many values.

For the upper bound approximate each optimal row on its positive entries. Use $n=D-1$. The two ideal counts for probability $z$ are $z F_{n+1},z F_n$ since $F_{n+1}+pF_n=p^{-n}$. Reserve one positive entry for the remainders. For the others, choose the second count $v$ among $q=F_{n-c}$ consecutive integers starting at $\lfloor zF_n\rfloor$, with $c$ a sufficiently large fixed integer. Modulo one the values $vp$ come within $2/q$ of every point. Indeed the corresponding consecutive multiples of $F_{n-c-1}/q$ give an exact grid, and, after a common translation, each point moves by at most $p^{n-c}<1/q$. Choose $v$ and the integer $u$ so that $|u+vp-z/p^n|\le2/q$. Both count errors are $O(q)$. Since $q/F_n$ can be made as small as needed, the counts and the reserved remainders are nonnegative. Each error in probability is $O(p^n/q)=O(p^{2D})$. A stochastic input mixture preserves this order.

For the lower bound, the finite minimum is attained and one subset comparison gives its value. Clear a common denominator $m$ for all channel entries and $\delta$. Then $b=m(\delta_D-\delta)p^{-2D}$ lies in $G$. It is bounded by the upper estimate. Its conjugate is bounded too. Each finite processor entry $p^n(u+pv)$ has conjugate of size $O(\varphi^{2n})$ by the two count bounds, cancelled by the conjugate of $p^{-2D}$. Writing $b=s+tp$ and its conjugate $b'=s-t\varphi$ gives $t=(b-b')/\sqrt5$. Thus both integer coefficients stay bounded. This proves finiteness and, when zero is absent, the positive lower estimate.

### How many messages must arrive before the question?

Apply the order of operations in [§2 of the first study](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) to the scene count. Use the same preparation and questions at two cuts. The writer sees an observation and sends the holder one message. The holder must answer the chosen question, which includes its reference. The writer learns the question before sending in the first experiment and has no access to it when sending in the second. The length, time, silence or refusal of the message counts if visible. In this comparison the holder has no other signal about the observation. Free recomputation of a known table is allowed. Count the least number of messages. This says nothing about their physical work yet.

**Exact answers.** For a [finite table](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L123-L167) $f(x,q)$ of Boolean answers, suppose some question takes both values. If the writer knows the question before writing, the minimum is two. Send the answer. If the question can be chosen **after** writing, the minimum is the number of distinct rows $f(x,\cdot)$. One message cannot serve two rows that disagree on a later question. The row number suffices. The lower bound survives private randomness at zero error since different rows then need disjoint message supports. With common randomness, fix a common draw on which all finitely many answers are correct.

In the [detector of §01.20](#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9), prepare all four pairs of current bits. Any allowed comparison ignores the two histories by the [catalogue test](../03_FORMALIZATION/D0/Synthesis/ConcretePhysicalDetectorRepresentation.lean). Equality of membership against a fixed reference and equality of value against the same reference separate the four pairs. Any further question of current data leaves this count unchanged. This gives

$$
 \text{question first}\ \longrightarrow 2,\qquad
 \text{message first}\ \longrightarrow 4,\qquad
 (9,9+2,9+4)=(9,11,13).
$$

[Lean](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L169-L215) proves the two minima, the row equivalence and the resulting triple (`question_minima`, `answer_eq_iff`, `scene_triple_from_questions`). This removes the two ranks, their cap and the full binary alphabet premise of the [earlier calculation](../03_FORMALIZATION/D0/Tower/PortPowerExhaustion.lean). For a physical count justify the marked base, the two timings and the accessible distinctions. The [observable extension](#can-three-messages-be-enough) is independent of redundant names if no further test can distinguish them.

One can use fewer questions than the full detector. Separation of the four pairs is necessary and sufficient within this model. Asking for membership and, separately, whether both bits are set gives three rows. Both questions depend only on current data. If all eight triples can be prepared and one history bit can also be queried, the eight rows require eight messages. Merely observing two primitive profiles does not settle the timing or the availability of a question.

**With errors, the menu matters.** Choose the question after the message. Use independent private randomness and require success strictly above $1/2$ on each fixed input and question, averaging over the protocol's random choices. For $n\ge2$ prepared states, $n$ messages are necessary exactly when every nonconstant Boolean question is available up to negation.

* Suppose fewer than $n$ messages suffice. Their conditional probability rows $P_x$ are linearly dependent. Choose nonzero coefficients $a_x$ with $\sum_x a_xP_x=0$. They sum to zero. Ask whether $a_x>0$, inverting the reply if necessary. Write $d_m$ for twice the probability of yes on message $m$ minus one. Each nonzero $a_x$ has $a_x(P_xd)>0$, contradicting the dependence. The question is fixed from the protocol before any run. [Lean](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L219-L271) proves the rank implication for all Boolean functions and applies it to the concrete detector. Missing negations can be supplied by reversing scores. Constant questions need no information. Every Boolean function of the current pair passes the catalogue test by ignoring the history and the reference.
* Let a cut $A\mid B$ and its complement be missing. Join the states by a tree with edges only across that cut. Send a uniformly chosen incident edge, one of $n-1$ messages. For any allowed question give state $x$ the desired sign $`b_x\in\{1,-1\}`$. Put $c_x=b_x$ on $A$ and $c_x=-b_x$ on $B$. Both signs occur in $c$. Prescribe the sum of incident edge scores at $x$ to be $`t_x=b_x\#\{y:c_y\ne c_x\}`$. The two sides have equal sums of $t_x$, each difference cancelling by pairs. Assign the required score at a leaf to its edge, subtract it from the neighbour and remove the leaf. Equality of the two sums persists, so the last equation holds. Divide all scores by their largest absolute value. Answer yes with probability $(1+d_m)/2$ for the resulting edge score $d_m$. The expected sign is correct with a strict margin at every state. All these choices are rational. By [§03.28](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#optimal-choices-with-finite-memory) finite machines implement them, and sufficiently late truncation preserves the strict advantage for finitely many questions.

For four states there are seven nonconstant cuts up to negation. The [checker](../04_CERTIFICATES/vp_scene_triple_unique.py#L78-L109) tries all 128 menus. In `python3 -B 04_CERTIFICATES/vp_scene_triple_unique.py --questions 3 5`, bit $x$ of a mask gives the answer on state $x$, starting at zero. The two coordinates give four distinct rows. The three-message tree guarantees $5/9$ success. With `--questions 1 2 3 4 5 6 7` the four rows remain distinct and four messages are required even for a strict advantage.

**How well can we read just two coordinates?** With independent private randomness, three messages can guarantee success at least $u,v\in[1/2,1]$ on the respective queries for every input exactly when $uv\le1/2$. For each message plot the two probabilities of replying one. The four inputs give points in the convex hull of these three decoder points. The hull must contain $[1-u,u]\times[1-v,v]$. Indeed in each linear direction the input with the corresponding signs reaches at least the maximum of that functional on the rectangle. Conversely one can encode the corners. Under $(x,y)\mapsto(2x-1,2y-1)$ the outer square becomes $[-1,1]^2$ and the inner half-widths are $a=2u-1,b=2v-1$. [Fawzi and Parrilo, Proposition 4](https://arxiv.org/pdf/1404.3240#page=22) gives $(1+a)(1+b)\le2$, the stated condition.

An explicit decoder uses $(0,v),(1,v),(1/2,0)$. If the second bit is one, send the first or second message according to the first bit. If it is zero, do this with probability $2u-1$ and otherwise send the third. In the latter case the first answer is correct with probability $(2u-1)+(1-u)=u$ and the second with probability $1-(2u-1)v\ge v$. Thus for equal accuracy the optimum is $1/\sqrt2$. [Finite machines driven by golden letters](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#optimal-choices-with-finite-memory) can approach it using rational probabilities. They cannot attain it since their worst probability belongs to $\mathbb Q(\sqrt5)$, and $(a+b\sqrt5)^2=1/2$ would force $ab=0$ with neither rational square $a^2=1/2$ nor $b^2=1/10$ possible. Requiring all cuts rules out even a strict uniform advantage with three messages.

### What does a shared preparation change?

Both parties see the same random seed before the message. Its $s\ge1$ values have positive probabilities $\pi_j$ independent of the state and question. Conditional on the seed the parties have only private randomness. Count the $k\ge1$ possible messages after this preparation. Average over the seed for each **fixed** input and question. An adversary choosing the question after inspecting the seed would change the task. For all Boolean questions on $n$ states, success strictly above chance on each pair is possible exactly when

$$
 n\le 1+s(k-1).
$$

For each seed discard the default message coordinate and recover it as one minus the sum of the others. Each expected signed answer is linear in the remaining $s(k-1)$ entries and one common constant. The [rank bound](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L276-L314) applies to these vectors.

For attainment assign states distinct names from a default and the pairs $(j,i)$ of a seed and a nondefault message. A pair sends $i$ at seed $j$ and the default message otherwise. For a question assign the desired signs $g_0,g_{ji}$ to the names, arbitrarily on unused ones. Put $t=\min_j\pi_j$ and $r=t/(2-t)$. Decode the default with score $rg_0$ and the other messages with

$$
 d_{ji}=rg_0+\frac r{\pi_j}(g_{ji}-g_0).
$$

These scores give probability $(1+d_{ji})/2$ of saying yes. Their magnitudes are bounded by $2r/\pi_j-r\le1$. Each state receives its desired sign in expectation times $r$ ([construction](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean#L316-L376)). The margin, defined as twice the success probability minus one, can be larger.

**Sharp rates for the four current pairs.** Suppose $n>1+(s-1)(k-1)$. The worst signed margin cannot exceed $t$. If it did, deleting a seed of mass $t$ would leave all signs strict because its contribution has magnitude at most $t$. Normalizing the remaining frequencies would contradict the rank bound. For four states both rows below attain margin $t$. The last column uses equally likely seeds.

| Messages | Least seeds | What to transmit | Best worst success |
|---:|---:|---|---:|
| 3 | 2 | Use the seed to select one of two disjoint pairs. Name the state in that pair or send the third message. | $3/4$ |
| 2 | 3 | Use the seed to choose membership, value or parity. Send that bit. | $2/3$ |

For the first row answer exactly on the named pair. Otherwise guess fairly. For the second, a balanced cut gets an exact answer on its own seed and a fair guess on the other two. For a singleton answer yes if the transmitted bit matches the singleton's bit. Every other state differs on two of the three seeds. Negate for complements and answer constants directly. For unequal weights multiply each seed's scores by $t/\pi_j$, equivalently using the indicated reply with probability $t/\pi_j$ and a fair guess otherwise. This gives worst success $(1+t)/2$. The [finite check](../04_CERTIFICATES/vp_scene_triple_unique.py#L49-L96) tests all 16 questions for seed weights proportional to $(1,1),(2,3),(1,1,1),(1,2,3)$.

Finally give only the **preparation of the common seed** a deadline $D\ge2$ in golden work. Allow independent finite machines without a deadline for the replies. For three messages and two seeds the [attained imbalance](#when-can-the-same-processor-meet-a-deadline) gives $t_{\max}=(1-p^{E_D})/2$. The best worst-case success is therefore

$$
 \frac34-\frac{p^{E_D}}4.
$$

For instance $D=2$ gives success $(1+p^2)/2$. The private decoder probabilities lie in $\mathbb Q(p)$ and are realizable. A fresh independent draw unknown to the writer would leave the private bound intact. The shared preparation helps because the writer can use it before issuing the message. It cannot restore a name already lost.

### Can three messages be enough?

Fix the holder and the cut of the [first study](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). Let the writer see the preparation. Require an exact answer for every allowed choice after the message. No information about the preparation reaches the holder by another channel. For now every action is defined on every state and the holder may choose **any finite word**, including the empty word, followed by any test from a fixed menu. We will change only the allowed words in [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#the-work-of-choosing-a-question).

First count what can be distinguished, even on a wasteful device. Each message that can actually be issued has a row of decoded answers. It must be the row of every preparation that can produce the message. Every preparation produces at least one message. Hence the set of reachable decoded rows is exactly the set of preparation rows. This works even with several possible messages per preparation. A physical label, transmission delay or private tag independently open to another test must be included before taking this quotient.

#### A single move can rule out a merger

Suppose $n\ge2$ visible labels are all realized. Different preparations of one label can have different hidden states. Require every complete question (a word followed by a test) to give the same answer on **all** preparations of each label. To decide whether some Boolean menu can require exactly $n-1$ messages, try the following on each pair of labels.

1. Merge the pair. Leave all other labels separate.
2. For every allowed single move, check that all preparations in each resulting class land in one resulting class. This includes different preparations of the same original label.

One surviving merger is necessary and sufficient. Exactly $n-1$ rows merge just one pair. If a move broke that merger, following it by a distinguishing question would contradict equality of the original rows. Conversely, for a surviving merger ask only for equality with each outside label, using a constant test if none remains. The empty word distinguishes the classes. Stability keeps the pair equal through every longer word. See [`missing_one_iff`](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L208-L220) and [future equivalence](../03_FORMALIZATION/D0/Foundation/FutureExecution.lean#L122-L144). This is an existence test over menus. For a given menu use its actual rows.

**How long to test.** Check that for each label all its preparations agree for every test and every word of length at most $n-1$. Then they agree forever, and $n-2$ moves suffice to distinguish any two preparations that can be distinguished ([`visible_depth` and `blind_iff_short`](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L289-L326)). Choose a representative of each label and replace each successor by the representative of its label. For words through length $n-1$ this preserves answers by the check just performed. On the resulting $n$-state machine refine rows by their successors' rows. A nonconstant menu starts with at least two classes. Each change adds at least one. Equality at consecutive depths is stable, so depth $n-2$ suffices. Back on the original states the extra tested step gives the same stability. A constant menu needs no moves.

Both bounds are sharp. Run $i\mapsto\max(i-1,0)$ on $0,1,2,3,4$ and test equality with zero. Give states 3 and 4 the same label, leaving four visible labels. They first disagree after three moves. On just the first four states with distinct labels, 2 and 3 first disagree after two. In the second command below the [checker](../04_CERTIFICATES/close_gap_e_dimensional_check.py#L53-L90) finds states 3 and 4, word `[0,0,0]`, question 0 and answers 1 and 0. Each transition or test lists outputs in order of state index, starting at zero.

```sh
python3 -B 04_CERTIFICATES/close_gap_e_dimensional_check.py --future
echo '{"view":[0,1,2,3,3],"moves":[[0,0,1,2,3]],"tests":[[1,0,0,0,0]]}' |
  python3 -B 04_CERTIFICATES/close_gap_e_dimensional_check.py --machine -
```

#### What the signed product adds

Use the typed axes of [§01.7.1A](#0171a-the-quaternion-representation-of-the-signed-roles). The [two moves](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L378-L410) multiply on the left by lifts of $D=(1,0)$ and $C=(0,1)$. Each flips one bit. Every pair of distinct roles is sent to a different pair by at least one flip. Thus every nonconstant menu ignoring sign needs [two or four messages](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L353-L373). Either coordinate alone gives two. For the single test “are both bits set?”, the empty word and the two single moves single out $B,C,D$ respectively. Only $A$ gives three negative answers. Allowing just the first flip and its repetitions gives three rows since $A,D$ both have second bit zero.

There is a way to test the choice of group itself. Let $z$ be the sign, of order two. Allow all left translations. Consider this operational requirement.

> Whenever a binary detector distinguishes $u$ and $uz$ anywhere, its complete rows $g\mapsto f(gx)$ must distinguish every pair of starting states $x$.

This is equivalent to $z\in\langle d\rangle$ for every $d\ne1$. Equal rows for $x\ne y$ would make $d=x^{-1}y$ a right period of $f$. All its powers would be periods too. Conversely, if the inclusion fails, use membership in $\langle d\rangle$ as the detector. It distinguishes $1,z$ while identifying $1,d$ even after every left translation. The counterexample uses only the given group and element.

For a noncommuting group of at most eight elements this requirement is equivalent to the quaternion law up to isomorphism. Take noncommuting $x,y$. Then $xy$ also fails to commute with $x$. The shared-power argument of [§01.7.1A](#0171a-the-quaternion-representation-of-the-signed-roles) applied to $x,y$ and $xy,x$ gives $x^2=y^2=(xy)^2=z$. Cancelling the last $y$ in $xyxy=y^2$ gives $xyx=y$. [`sign_recovery_quaternion`](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean#L287-L324) checks both directions. In $Q_8$ each nonidentity element is the sign or squares to it. The two generators realize all left translations by words ([`eight_iff`](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L467-L514)).

The [independent check](../04_CERTIFICATES/vp_q8_dedekind_minimality.py#L239-L247) finds 240 sign-sensitive Boolean detectors. All 240 recover the original state in $Q_8$ and in the cyclic group of order eight. In the symmetry group of a square, 48 fail with the half turn as sign. The cyclic example shows why order sensitivity matters. On the signed octet a detector sensitive to sign therefore needs eight messages for these complete futures. For a catalogue that can independently change either sign, such a detector fails the history-independence test.

**What follows for the scene.** For the test of both bits, a word known before writing needs two replies. Each word permutes the roles, so this holds already for the empty word. A free choice afterwards needs [four rows](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L520-L538). The [extension theorem](../03_FORMALIZATION/D0/Synthesis/FutureQuestions.lean#L578-L597) counts reachable replies to the empty word and reachable complete rows. With the [marked base](#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9) it gives $(9,11,13)$ even with redundant hardware. The physical model must justify the moves, the two cuts and which replies constitute the extension. To infer adjacency from comparisons return to [§01.20](#orbital-rigidity-for-a-fixed-partition) and [Book 02 §02.34a](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234a-operator-recognition-without-a-preselected-tripartite-class). M1 alone supplies neither unrestricted words nor the requirement on every sign detector.

### Can a single record identify the operations?

The [first study](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) separates two questions. Can some experiment distinguish each pair? Can one experiment distinguish all pairs? Here we can go further. A single retained record can identify both transition maps on the **observable** states. The only actions are two deterministic commands $a,b$ defined everywhere. One fixed detector gives one bit at the start and after every command. A reading does not change the state. A later question can ask for the bit after any finite word. Include any clock or history that can affect the answer in the state.

**Test the group hypothesis separately.** With repeatable preparation and a group of at most eight transformations there is a short sufficient test. Compare the terminal readings of four words in chronological order.

| Word | $a$ | $aaa$ | $abb$ | $bab$ |
|---|---:|---:|---:|---:|
| Required bit | $s$ | $1-s$ | $1-s$ | $s$ |

Comparing $a$ with $aaa$ and $abb$ excludes $a^2=1$ and $b^2=1$ respectively. The different answers for $abb$ and $bab$ exclude commutation. Both cyclic subgroups are proper and have order at least three. Since the group has order at most eight, their indices are two and both are normal. The [common square argument](#0171a-the-quaternion-representation-of-the-signed-roles) needs just these two normal subgroups. Therefore the group is $Q_8$. With $a=i,b=j$ the words give $i,-i,-i,i$ from the identity. The detector need only distinguish the two signs here. See [`quaternion_of_four`](../03_FORMALIZATION/D0/Foundation/CascadeFloorOrderMemory.lean#L260-L273) and [Book 03 on the price of readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-many-readings-identify-the-law).

#### Without a reset or a group assumption

Allow arbitrary hidden states and arbitrary total deterministic updates. In the [reference table](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L21-L46), $a,b$ multiply on the left by $i,j$ in the typed order of [§01.7.1A](#0171a-the-quaternion-representation-of-the-signed-roles). Words are chronological. Thus $P=ab$ acts by $ji=-k$. Pick $R=P^d$ with $d=1,2,3$ (Lean index $d-1$). The **name** $N(u)$ is the sequence of readings from the start through the end of $R$ from $u$, including the initial bit. For $d=3$ this is a seven-bit string.

**Independent input.** For each $c=a,b$ establish the [capacity bound](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L48-L56) of at most eight different pairs

$$
 (N(u),N(cu))
$$

occur over the allowed preparations, closed under both moves. Here $cu$ is the state after applying $c$ to $u$. Equivalently the writer can issue one of eight messages before a reader chooses any prefix of $R$ or $cR$ and asks for the final bit. The writer knows $c$ before writing. Even the encodings for the two bounds may differ. For $d=3$ no question in this input needs more than seven commands. Counting only pairs seen on the trial would be circular.

**One run.** Put $L=P^4R$ and make the uninterrupted record

```math
 L\,a\,L\,(aR)^3\,P\,(aR)^3 .
```

Including the initial bit, the [first eight readings](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L282-L303) assign detector bits to $1,i,-k,j,-1,-i,k,-j$ in that order. With the start named $1$ this fixes the only possible calibration. Predict every remaining bit and require an exact match **and** eight different reference names. All three versions share the calibration segment.

| $d$ | Commands | Work at prices 1 and 2 | Detectors giving eight names out of 256 |
|---:|---:|---:|---:|
| 1 | 41 | 58 | 16 |
| 2 | 57 | 82 | 176 |
| 3 | 73 | 106 | 240 |

At $d=3$ the probe visits seven of the eight left translations. Equal outputs on those seven force equality on the eighth since the sum over each translated octet is the same. By [sign recovery](#what-the-signed-product-adds) eight different names occur exactly when the detector distinguishes a sign somewhere. Seven readings are optimal for a fixed probe that must distinguish the starts with **any** such known detector. With six readings at most six starts can encounter a detector's unique positive state. Two starts then give only zeros. No optimality of the entire run length is assumed here.

**Recovery proof.**

1. Each $L$ reads the names at five positions separated by $P$. The two blocks visit separate four-cycles, each returning to its first name. Thus all eight names actually occur. If the same name could lead to two names after $c$, there would already be nine pairs in the bound for $c$. Hence both commands act on the names everywhere.
2. The cycles give the whole permutation $P$ on names. Its first factor $a$ is injective and therefore bijective. At each isolated $a$ we know the preceding name by advancing through $R$ with the known $P$. We read the next name from the following $R$.
3. The [seven isolated commands](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L80-L104) test $a$ on seven different sources, leaving out $-j$ in each trial. At $d=3$ they are $k,i,-k,-i,1,j,-1$. Bijection fixes the last image. Recover $b=P\circ a^{-1}$ and use induction on future words. Different names already disagree on a prefix of $R$.

Conversely the observable reference table gives the record and both bounds. [`one_record`](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L211-L277) assumes distinct names. At $d=3$ [`seven_iff` and `identify_signed`](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L338-L383) allow the sign test instead. In each case the unknown state space maps **onto** the eight names. Redundant hidden copies can remain. The [work column](../03_FORMALIZATION/D0/Synthesis/OneRecord.lean#L115-L120) charges commands alone.

**Why each bound matters.** Use $d=3$ and let only $i$ read one. Each device below visits all nine states and gives the same 74 readings. All transitions not specified are unchanged. The extra state reads zero.

| Device | Pairs for $a,b$ | Shortest word giving a different answer |
|---|---:|---|
| Start in a copy of $1$. Its $a$ goes to $i$ as usual, its $b$ also goes to $i$. | 8, 9 | $b$ |
| Start at $1$. Send $-j$ under $a$ to a copy of $-k$. From the copy send $a$ to $-1$ and $b$ to $-i$. | 9, 8 | $aabaaab$ |

The first construction works against any fixed single run starting with $a$. Change the other first answer at the copy and leave the recorded branch alone. A redundant copy with both transitions unchanged passes. The [two controls](../04_CERTIFICATES/vp_q8_dedekind_minimality.py#L183-L219) also check all words shorter than each displayed witness.

**Reproduction.** The first command uses the common record. It reports `null` for the unknown bounds and identification. The second tests the second device on all preparations. It reports 9 and 8 pairs and rejects identification. The word `[0,0,1]` there separates states 7 and 8. The longer word `aabaaab` in the table compares the two devices from their starts. JSON lists $a,b$ in that order, with start zero and state order $1,-1,i,-i,j,-j,k,-k$ followed by the extra state.

```sh
python3 -B 04_CERTIFICATES/vp_q8_dedekind_minimality.py --record 01000000010000000000010000000100000100010000010000000100000000010000000100
echo '{"view":[0,1,2,3,4,5,6,7,7],"moves":[[2,3,1,0,6,8,5,4,1],[4,5,7,6,1,0,2,3,3]],"tests":[[0,0,1,0,0,0,0,0,0]]}' |
  python3 -B 04_CERTIFICATES/close_gap_e_dimensional_check.py --machine -
```

A device whose readings change the state, whose future questions have different permissions or whose output is stochastic requires its own experiment. M1 alone supplies neither the observed bits nor the two bounds.

## 01.26 What a verification cycle must supply

Start with a retained distinction and ask what each further construction
uses. A single experiment could realize several rows of this table. To
compose them, exhibit the same preparations, permitted operations and
readable records at each step.

| Question | Further input to test | Consequence within the stated model |
|---|---|---|
| Can the readers disagree with a prediction? | Both alternatives are possible and the comparison must be exact. | Records that require opposite answers must remain distinguishable. Orthogonality uses the [measurement model in Book 00 §00.3a](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003a-exact-verification-forces-orthogonal-registration-supports). |
| Which relative scale survives reuse? | Take $1/2\le x<1$, independent repetitions and $xG_x=G_x$ for $G_x=\mathbb Z+\mathbb Zx$. | The [integer comparison test](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split) gives $x=p=\varphi^{-1}$ and $1-p=p^2$. |
| When can one record recover the initial signed role? | Use the eight states, the specified left translations and a sign-sensitive detector ([§§01.7.1A](#0171a-the-quaternion-representation-of-the-signed-roles), [01.25](#0125-who-can-distinguish-two-histories-in-time)). | The quaternion model admits a separating record. |
| What do two timing cuts cost? | Fix the two-bit row, allow both questions, and require exact one-way recovery with the query either known or unknown when sending. | [Two messages suffice after the question, four are needed before it](#how-many-messages-must-arrive-before-the-question). Appending these budgets to a common nine-state shell gives counts 11 and 13. |
| Which edges follow? | In a simple undirected graph with parts of these sizes require [C2 and C3 in §01.20](#orbital-rigidity-for-a-fixed-partition). | Neighbourhood equality propagates one edge between each pair of parts to the whole block and excludes internal edges. The graph is $K(9,11,13)$. |

For instance, equal weights pass a normalized two-way split. They fail
the additional scale test because $G_{1/2}=\tfrac12\mathbb Z$ and
$\tfrac12 G_{1/2}=\tfrac14\mathbb Z$. This checks exactly where the
reusable integer unit enters. The requirement to reuse it needs its own
justification for an apparatus.

The [transition examples](../03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean)
isolate another missing premise. In one example the paired functions
agree, and a constant step erases a distinction. Both functions use the
same reader. The example tests the weaker structure in that file. A
test of the full M1 comparison must also account for independent access
and for the observations required after the step.

### Checking a detector along a tower

Start with [finite observations](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean) and check that refinement preserves each answer.
[Column-finite matrices](../03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean) act on finitely supported vectors.
To obtain a section of the [real sequence space](../03_FORMALIZATION/D0/Condensed/LightSolidLiquidBridge.lean) from
[compatible truncations](../03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean), supply a uniform bound on sums of absolute $`p`$th powers. A physical readout must justify both the compatibility and the bound.
[Descent](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean) along a continuous surjection also uses agreement on the fibers.

For $0<p\le1$ a real matrix has a unique [linear extension natural in the probe](../03_FORMALIZATION/D0/Condensed/SectionProbe.lean#L57-L68)
[exactly when](../03_FORMALIZATION/D0/Condensed/SectionCriterion.lean#L207-L214) the columns have a common bound on those sums and each row tends to zero.
For the map $(x,y)\mapsto(y,x+y)$ on consecutive pairs and its inverse, an input prefix determines the output prefix
of the same length [exactly for even lengths](../03_FORMALIZATION/D0/Condensed/SectionOperator.lean#L125-L163).
At length $2k+1$, zero and $e_{2k+1}$ look alike. In either direction the output at index $2k$ distinguishes them (indices start at zero).

### Which map is available?

The registered claim
`D0-ADLER-WEISS-PARTITION-OWNER-001` uses `ASSUMP-ADLER-WEISS`.
[Its Lean interface](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean)
accepts two propositions as inputs. For the specific matrix acting by
$(x,y)\mapsto(y,x+y)$ the following constructions give a direct test.

1. [Count the words](../03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean)
   of the golden shift with no adjacent ones.
2. [Map each two-sided word to the torus](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean).
   Shifting the word changes its representative by the linear map and an
   integer vector, so the two actions agree on the quotient.
3. [Check surjectivity](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean)
   using `torusCode_surjective`.
4. [Examine possible ambiguity](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean#L128-L139).
   Equal torus points with both representatives in the open unit square have the same representative.
   Even there, [two distinct words](#01212-from-a-word-to-a-dynamical-system) can have that representative.
   The boundary lines and their countably many translates have zero area.
   The unique normalized stationary pair in `parryArea_stationary_unique`
   solves a two-state equation. Identifying the pushforward of a symbolic
   measure with Haar measure and assigning a physical clock remain separate
   questions.

For [Book 06 §06.30a.1](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0630a1-toral-markov-coding-and-its-boundary), use the
[inverse matrix and coordinate swap](#01214-growth-rate-and-symbolic-coding) and check access to the past.

### How much do local records save?

In the [message-first question](#how-many-messages-must-arrive-before-the-question),
allow the second reader at address $i$ to use old data $a_i(e)$.
The [old knots in (76)](https://github.com/gvakhrushev/d0_15/blob/4593f254351d19d0f3bde068f600f009cc6d794d/02_REGISTRY/research/sources/d0_theory_closure_2026-12-25/work/D8/M1/M1_LEDGER_RU.md#L1671-L1706)
give different internal lists with the same external transports.
An old word $e$ and two freely chosen command signs at each site
determine the charge verdicts $Y$. Encode plus by one. The second
sign is $(\sigma_i\lor e_i)\oplus Y_i$, where $\sigma_i$ is the first.
The price reader gets only the message and the address. The sign
reader also has $a_i(e)$ and $\sigma_i$.

On two sites take all four old words. If each reader sees its own
bit, sending $Y$ suffices. If each sees only its neighbor's bit,
send $Y$ and the parity of the old pair. With all first signs negative,
changing just the first old bit at fixed $Y$ forces a different answer
at the first address. The old observation there remains the same.
Each of the four price words therefore requires at least two messages.
Without any old access each word requires four. These minima assume
the sender sees the old word. Parity already suffices at the sender
in the exchanged case. No increase in message size can help a sender
who sees neither the missing distinction nor any way to reconstruct it.

The [general theorem](../03_FORMALIZATION/D0/Condensed/ResourceClosedChannelBound.lean)
allows correlated words and restricted sender access. The [continuous
descent theorem](../03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean)
concerns constancy on every fiber of a specified cover. Applying it
requires a map that preserves the actual observations at each reader.

## Apparatus — sources & open obligations

These notes preserve the source numbering of the earlier arguments. Use the hypotheses in the text, [claims.csv](../02_REGISTRY/claims.csv), and [ASSUMPTIONS_STRATIFICATION.md](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md) when applying them.

[^b01-21]: For words the argument compares the last letter of each prefix. For another tower check that the projections jointly separate its points. A finite sample cannot establish separation by every depth.
[^b01-33]: The fixed-point identity alone supplies no perturbative stability theorem.
[^b01-34]: The identification with a physical rotation remains conditional. See [§01.21](#0121-hurwitz-rigid-phase-generator-and-non-resonant-spatial-unfolding).
[^b01-42]: C2 supplies one edge between the chosen parts, C3 lets either endpoint vary. The proof assumes the partition and a simple undirected graph.
[^b01-43]: For the three roots and their signs see [Book 07 §07.51.3](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#07513-which-quadratic-form). A transport to particle or metric variables would need a specified map.
[^b01-44]: [The finite count](../04_CERTIFICATES/vp_v1141_abcd_omega8_v9_phi_capacity.py) uses the selected capacity. The mass comparison needs the independent choices in Book 04.
[^b01-51]: Count both letters before assigning a price to the improved balance. Compare the [tests for a permitted comparison](../03_FORMALIZATION/D0/Foundation/AdmissibleComparisonGrammar.lean) and the [price of a history](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0330a-work-and-information-along-a-history).
