# BOOK 01 — Condensed Foundations, Finite Registration, and Construction of the Finite Incidence Graph

**How does a record become a graph?** Start with a question that two readers can check. Specify a code for its
answers and the order in which records are made. Then choose the finite comparisons that the graph must implement.

Three results do different work here.

1. Correct comparison requires distinguishable records (§01.1). The verification contract permits several encodings.
2. A binary tower with specified direct and return weights has a unique positive
  normalized root (§01.6). This calculation uses the composition and stopping rules.
3. The number of zones depends on how comparisons are identified. Determining their sizes requires further data (§01.8 and §01.22a).

**Standard-language guide.** A scene is a finite graph with its clique complex. The archive is the complementary
subspace at a chosen readout. A tick is one operation. See [the vocabulary](../02_REGISTRY/VOCABULARY.md).

[Entry conditions](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md) ·
[Invariants](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md)
· [Action](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md)

## 01.0 Active support/foundation layer

Use this book to identify the carrier, the allowed tests and the extra hypotheses needed for a particular representation.

```text
finite/profinite support -> graph birth -> retained/traced split -> P_N,Q_N -> finite tick U_N -> Book 02 feedback operator
```

At finite stage `N`:

```text
H_N = H_N^ret direct_sum H_N^tr,
P_N + Q_N = I,
P_N Q_N = 0.
```

`P_N` is the retained/readout projection. `Q_N` is the traced/archive projection. `U_N` is the finite tick. The handoff to BOOK_02 is:

```text
F_N = P_N U_N^dagger Q_N U_N P_N.
```

A finite word determines a cylinder of the inverse limit. There is no prescribed spatial lattice in this construction.

For a [finite effect frame](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean) with positive total response, readouts recovering that response satisfy

```text
D0.finite_effect_born_readout_unique
D0.finite_effect_born_no_hidden_response
```

## 01.1 Standard-language reading of the foundation

The foundational object is a profinite support represented as a condensed set on profinite test objects:

```math
S_{D0}=\varprojlim_N S_N,\qquad
\underline S_{D0}(T)=\operatorname{Hom}_{\mathrm{cont}}(T,S_{D0}).
```

A physical observable is not an arbitrary morphism out of this object. It is an element of an admissible subfunctor:

```math
\operatorname{Obs}^{D0}(S_{D0})\subset \operatorname{Obs}(S_{D0}),
```

with finite-stage factorization, projection compatibility, a positive response operator, and a halt quotient. Thus D0 words `registration`, `readout`, `four terminal roles A,B,C,D`, and `eight oriented terminal-role states Ω8` are local names for finite instruments and quotient data on this profinite/condensed support.

### 01.1.0 Σ as the realizability gate, not invented physics

A theory using the [verification contract](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean) needs distinguishable states, records and an independently checkable verdict [^b01-1]. We first describe one way of representing these functions.

**Encoding.** In a coded implementation, distinguish the objects being compared and the rules for checking them.

| object type | status | fixed as code in `C*` | what breaks if unfixed (⊥M1) |
|---|---|---|---|
| inference rule | DEF/AX | code of the derivation template | proof not reproducible; "why does this follow?" needs an external oracle |
| axiom | AX | axiom code `c_AX` | axiom and consequence indistinguishable; everything is "true by fiat" |
| theorem | THE | theorem code `c_THE` + derivation ref | provability lost; "true as consequence" vs "written arbitrarily" indistinguishable |
| experiment | OBS | result code `c_OBS` in frame `L_n` | not reproducible; "repeated" ≡ "learned nothing", no record to compare |
| whole theory | SYS | code of the assertion set | two theories differing only in what is accepted cannot be told apart |

The table motivates typing [^b01-2]. Within a fixed encoding, one can choose `Can(s) := min_⪯ [s]_≡` if the order is well founded. An effective choice additionally needs a way to find the minimum [^b01-3].

### 01.1.1 Σ is not a tautology (per-component bottom-reduction)

Consider a comparison that can be repeated after its original input disappears. Removing a function changes what the second reader can verify.

- **Retention.** If two required answers become one record, the same prediction cannot be checked correctly against both.
- **Compatibility.** Different encodings need a common comparison procedure or an explicit translation.
- **Test.** Without access to a verdict the reader cannot perform the specified check.

These arguments motivate the functions [^b01-4]. Each implementation still has to supply its code and access procedures.
<a name="0112-the-distinguishability-structure"></a>
### 01.1.2 The distinguishability tuple Σ (DEF 1.1.1)

The distinguishability structure is the tuple

```math
\Sigma = (C,\; C^*,\; D_{\min},\; \Delta,\; R,\; O),
```

in the following coded model [^b01-5].

1. `C` — fixed **finite** alphabet of elementary symbols.
2. `C*` — space of all finite strings over `C` (the code universe).
3. `D_min(X) := Can(Enc(X))` chooses one representative under the specified order.
4. `Δ : C* × C* → {0,1}` — binary distinguishability predicate, `Δ(s,t)=0` indistinguishable, `=1` distinguishable, with reflexivity `Δ(s,s)=0`.
5. `R : ℕ → 𝒫(C*)` — history (order memory); maps time step `n` to a frame `L_n`, the set of codes of objects fixed so far.
6. `O := (Gr(R), Query_O)` gives access to the history. Specify a computable query and the distinctions it can read [^b01-6].

The roles are code, canonicalization, test, history and access. Use [VerificationCore](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean) to compare states by the full profile of permitted future tests. A semantic quotient alone gives no coding algorithm.

### 01.1.3 The binary-fork proof method (the reusable forcing template)

To test a necessity claim, try to disprove it while holding the verification task fixed [^b01-7].

- **Branch A — component absent:** show the set of distinguishable objects cannot be specified or fixed (realizability violated).
- **Branch B — component present:** show it suffices to build the model.
- **Branch C — replacement:** test the alternative against the same observations, operations and initial data.

A successful replacement refutes uniqueness of the implementation. It may preserve the underlying function. A single failed replacement cannot exclude an entire class.

### 01.1.4 A common comparison space (LEM 1.1.5.2)

Comparing codes from two different alphabets requires a typed procedure. For instance, first tag each word by its source.

- A computable translation into one format gives a common code space.
- A direct test on the two tagged formats may suffice without a bijection between them.

The requirement is a reproducible verdict [^b01-8]. Over a finite ordered alphabet the length-first lexicographic order gives each nonempty class a least word [^b01-9].

### 01.1.5 CORE Δ is a bit, not a probability (LEM 1.1.7.2)

The predicate `Δ` returns one bit because it answers one yes/no question. A probability distribution over many possible recorded values can coexist with a definite verdict about two completed records [^b01-10].

For example, a detector with three outcomes can compare each recorded label with a predicted label. Each equality test has two answers. An inference from many repetitions needs a declared statistical rule [^b01-11].

### 01.1.6 No hidden parameters (THE 1.1.11.B)

Test any proposed parameter `Y` against every admitted future program and query.

1. If all answers agree, the states define the same empirical class for this protocol. Storage or execution costs may still differ.
2. If a future answer changes, the code must retain enough information to recover the distinction.

An idle bit can become visible after a later operation [^b01-12]. Even a data type can matter if a later query distinguishes `1` from `1.0` [^b01-13]. The test applies relative to the specified operations.

### 01.1.7 Summary of the forced foundation

For this coded implementation check the following.

1. A comparison operation on the permitted formats.
2. A definite verdict for each completed comparison.
3. A retained history sufficient for every required future query.
4. Access to the history at the time of comparison.

We next construct one such implementation.
## 01.2 Role of this book

[Book 00 §00.3e](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) states the contract. Here we introduce finite words and a weighted model.

A finite registration is a readable record of an outcome. In the binary model, successive refinements supply longer prefixes.

The diagram is a construction order. Branch weights, role inventory and graph realization have separate hypotheses.

\[
\text{verification task}\leadsto
S_{D0}^{\varphi}\leadsto
\mathcal M^{D0}\subset\mathcal M\leadsto
(\mathcal H_N,\mathcal D_N,R_N)\leadsto
x^2=x+1\leadsto
\delta_0\leadsto
\{A,B,C,D\}\times\{\pm\}\simeq
\Omega_8\hookrightarrow
V_9\hookrightarrow
K(9,11,13).
\]

The feedback-return object is derived, not primitive, and it is kept distinct
from the positive response operator `R_N = D_N^dagger D_N`:

```text
F_N = P_N U_N^dagger Q_N U_N P_N
```

The terminal labels describe the instrument. `F_N` measures the squared norm transferred to the complement. A return at a later time depends on the intervening operations.

### What "mass/energy" is allowed to mean before calibration

One magnitude available before calibration is the length of the canonical code in a fixed format.

Definition (F_0, owned here). For a state X with minimal code `D_min(X)`,

\[
F_0(X) := |D_{\min}(X)|.
\]

This is a size in symbols [^b01-14]. It can depend on the encoding even for identical records. A physical mass interpretation needs a separate invariant and calibration.

Suppose the canonical pairing of `X` and `Y` is an admissible description of their composite. Prefixing the first code with its length gives

\[
F_0(X\oplus Y)\le F_0(X)+F_0(Y)+|\mathrm{EncLen}(F_0(X))|,
\]

where `EncLen` is the length code [^b01-15]. For a logarithmic prefix this bounds the overhead of this particular code [^b01-16]. A joint description can be much shorter if the parts share information. The inequality alone gives no binding energy.

In particular, a short program may generate a long history.

### Binary composition and linearity

Consider a law describing a link between two given states [^b01-17].

A connection law is realized by a mediator `P(S,T)`: the minimal state describing the link between two given states `S` and `T` (DEF 2.2.1, owned here).

Which inputs are used [^b01-18]?

1. If `P` does not depend on its input, it cannot distinguish the pair `(S,T)` and so is not a connection law at all.
2. If `P` depends on only one argument, it describes internal evolution, not a binary "between" relation.
3. If `P` demands a third argument `U`, then at fixed `S,T` the value of `U` must be supplied separately; if `U` is not derivable from the task data and prior definitions it is an exogenous parameter, which M1 forbids (DEF-0.2.2).

This fixes the inputs of the binary model. It leaves the operations on those inputs open.

For example, consider an extra term [^b01-19].

\[
P(S,T)=S\oplus T\oplus G(S,T).
\]

On integer records take `G(S,T) = ST`. This is a finite symmetric rule with no adjustable constant. To exclude it one needs a further property, such as additivity of the mediator on pairs. In a scalar linear representation one may then write

\[
P(S,T)=aS\oplus bT.
\]

Symmetry on all pairs gives `a=b` by evaluating at `(1,0)` and `(0,1)`. Unit normalization `P(1,0)=1` fixes the common value [^b01-20]. These hypotheses specify the linear model used here.

The direct and return weights in §01.6 additionally use a multiplicative composition rule.

### Construction proper

The following construction specifies address, comparison and halt before assigning an operator.
## 01.3 No-monopoly verification and the measurement dyad

The no-monopoly task requires two separately addressable checking lines. Its detector/object diagram represents the roles used in a comparison.

D0 writes this as a detector/object exchange:

\[
D\otimes O\longrightarrow O\oplus\mathfrak q.
\]

Here `D` denotes the detector role, `O` the object and `𝔮` a finite record available after the comparison.

For the subset of interactions designated as successful registrations we require

\[
\text{interaction}\Rightarrow\text{information},\qquad
\text{information}\Rightarrow\text{detector/register}.
\]

The converse guardrail is equally important. D0 does not allow a bare information line to count as physics:

\[
\text{information line}\not\Rightarrow\text{physics}.
\]

Physics begins only when the information line enters a finite detector/register relation and admits a positive response functional.

## 01.4 Condensed/profinite support

The support of the first detector is an inverse system of finite address words. Let

\[
S_n=\{A,B\}^n,
\]

with projection maps that erase the final letter,

\[
\pi_{n+1,n}:S_{n+1}\to S_n.
\]

The profinite support is

\[
S_{D0}=\varprojlim_n S_n=\{A,B\}^{\mathbb N}.
\]

D0 does not use the ambient condensed mapping space without restriction. The physical subfunctor is the D0-admissible one:

\[
\mathcal M^{D0}(S_{D0}^{\varphi})\subset \mathcal M(S_{D0}).
\]

A morphism is D0-admissible only if it is visible through finite stages, has a halt quotient, produces a positive quadratic response, respects direct/return asymmetry, and does not introduce a second hidden calibration section.

The weighted detector path object is

\[
\boxed{ S_{D0}^{\varphi}=(S_{D0},\mu_{\varphi}) }
\]

where cylinder weights are

\[
\mu_{\varphi}([w])=\prod_{i=1}^{|w|}\mu(w_i),\qquad
\mu(A)=p,
\qquad
\mu(B)=p^2,
\qquad
p+p^2=1.
\]

For this model, summing over both extensions of a word preserves its weight. This follows from `p + p² = 1`. A particular detector can stop even when the tower admits further extensions.

### 01.4.0 No hidden points: the inverse limit *is* the support (forced)

The coordinate projections separate points of the specified inverse limit.

**THE 01.4.0.** If `π_k(x) = π_k(y)` for every finite depth `k`, then `x = y` in `S_D0`.

This is an identity of coherent threads [^b01-22].

**Proof.** Compare the prefixes of length `j`. They agree by hypothesis, so their last letters agree. This holds for every `j ≥ 1`. The words are therefore equal. Every test factoring through any prefix takes the same value on them.

Two qualifications matter in applications.

1. Separation by all projections need not mean that a given detector can read them all. For restricted tests use the empirical quotient.
2. For convergent numerical sequences whose discrepancy is bounded by `φ⁻ᵏ` at every depth `k`, the two limits agree. An estimate at a single depth only bounds the discrepancy at that depth.

The proof uses all finite projections [^b01-21]. Finitely many replay examples cannot replace that quantifier.

### 01.4.1 The D0 condensed site and admissible subfunctor

The previous paragraph gives the support.  The present paragraph fixes the category-level meaning.  Let `\mathsf{ProfFin}` denote the test category of finite sets and profinite limits with continuous maps, equipped with the usual finite-cover topology.  D0 uses the condensed representative

\[
\underline S_{D0}:\mathsf{ProfFin}^{op}\to\mathsf{Set},
\qquad
T\mapsto\operatorname{Hom}_{\mathrm{cont}}(T,S_{D0}).
\]

At finite stage `N`, every admissible section must factor through a clopen quotient:

\[
T\times S_{D0}\longrightarrow T\times S_N\longrightarrow V_N,
\]

where `V_N` is a finite readout object or a finite-dimensional vector space assigned to the detector stage.  The full ambient condensed mapping object is too large because it contains maps with no finite halt, no positive response, and no stable terminal quotient.

D0 therefore uses the subfunctor

\[
\underline{\mathrm{Obs}}^{D0}(S_{D0}^{\varphi})(T)
\subset
\underline{\mathrm{Obs}}(S_{D0})(T)
\]

whose sections are exactly those satisfying the following descent obligations:

1. **finite quotient:** locally on `T`, the section factors through some `S_N`;
2. **operator lift:** the finite factor carries a channel `\mathcal D_N` on `\mathcal H_N=\mathbb C^{S_N}`;
3. **positive response:** `R_N=\mathcal D_N^\dagger\mathcal D_N`;
4. **projection compatibility:** refinement from `N+1` to `N` preserves the readout after applying the projection `S_{N+1}\to S_N`;
5. **halt quotient:** the comparison has a terminal finite quotient, rather than an infinite request for metadata;
6. **single section:** dimensionful external representatives factor through the declared D0 section, not through a hidden second scale.

When applying this definition, check that changes of the test object preserve the conditions. An arbitrary continuous map need not be an admitted measurement.

## 01.4a Condensed φ-quasicrystalline support

The phase model adds an irrational rotation to the profinite support.

Use the angle

```math
\alpha_{D0}=\varphi^{-2},
\qquad
\Delta\theta=\frac{2\pi}{\varphi^2}.
```

Irrationality rules out an exact period. A bound on near returns is a separate approximation statement.

Given a modulus `q`, label ticks by their residue classes. To interpret a class spatially, specify the geometric readout.

```text
ordered ticks
-> irrational φ phase
-> finite return modulus
-> residue branches
-> visible spatial arms
-> tiling-hull patches
```

The last two arrows require a representation. A continuum metric further needs a refinement theorem.
### 01.4.2 four terminal roles A,B,C,D as a natural operator cycle over the condensed support

Let `T_φ` and `T_ψ` represent the two branches. At finite stages require

\[
P_{N+1,N}T_{\bullet,N+1}=T_{\bullet,N}P_{N+1,N},
\]

where `P_{N+1,N}:\mathcal H_{N+1}\to\mathcal H_N` is induced by the projection of address words.  Thus the four operators

\[
A_\Sigma=T_\varphi+T_\psi,
\quad
B_N=T_\varphi T_\psi,
\quad
C_+=T_\varphi^2-T_\varphi,
\quad
D_-=T_\psi^2-T_\psi
\]

commute with the same projections by substitution. Identifying these four expressions with physically necessary terminal operations requires a test for each.

## 01.5 Finite Hilbert stage, response and halt

At finite stage `N` the detector has the finite support

\[
S_N=\{A,B\}^N
\]

and finite-dimensional state space

\[
\mathcal H_N=\mathbb C^{S_N}.
\]

A detector amplitude map is a finite operator

\[
\mathcal D_N:\mathcal H_N\to \mathcal H_N,
\]

with positive response

\[
R_N=\mathcal D_N^\dagger\mathcal D_N.
\]

For a nonzero detector and an exhaustive orthogonal family of event projections `Π_a` the probabilities are

\[
P_N(a)=\frac{\operatorname{Tr}(\Pi_aR_N)}{\operatorname{Tr}(R_N)}.
\]

For an amplitude vector with squared moduli equal to the cylinder weights, dephasing in the word basis gives the diagonal state below. Readout probabilities use the separately specified response.

\[
\rho_N=|\psi_N\rangle\langle\psi_N|,
\]

\[
\Delta(\rho_N)=\operatorname{diag}(\mu_\varphi([w])),
\]

\[
P_N(a)=\operatorname{Tr}(\Pi_aR_N)/\operatorname{Tr}(R_N).
\]

Here `Δ` denotes dephasing. It is distinct from the comparison bit in §01.1. A halt quotient specifies when further admissible refinement leaves a completed event unchanged.

## 01.6 Minimal positive-response closure and the equation `p+p^2=1`

The golden root is determined by the following detector model. Identify the composition rule and the stopping condition before using the root.

The same quadratic response equation `x^2+x-1=0` that defines the finite response split also gives the time automorphism spectrum of `T = [[0,1],[1,-1]]`; the time layer uses the conjugate pair only through finite integer traces.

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

**Single halt.** Count exactly the direct and first-return alternatives. Using a longer word as a terminal event changes this assumption.

**Normalization.** Since the two alternatives exhaust the unit mass,

```math
p+p^2=1.
```

The solution in the physical interval is unique. Since

```math
f(p)=p^2+p-1,
\qquad
f'(p)=2p+1>0\quad (0<p<1),
```

there is exactly one root in `(0,1)`:

```math
p=\frac{\sqrt5-1}{2}=\varphi^{-1}.
```

The negative root of `p²+p−1` is `−φ`. For the reciprocal variable satisfying `x²−x−1=0` the conjugate of `φ` is

```math
\psi=1-\varphi=\frac{1-\sqrt5}{2}.
```

The direct and return branch weights are therefore

```math
p_+=\varphi^{-1},
\qquad
p_-=\varphi^{-2},
\qquad
p_++p_-=1.
```

The detector asymmetry quantum is the centered half-gap

```math
\delta_0=\frac{p_+-p_-}{2}=\frac{\sqrt5-2}{2}=\frac1{2\varphi^3}.
```

The full gap is `φ⁻³`. Keep the factor of two when using the half-gap `δ₀`. Both identities follow by substituting the exact root.

### 01.6.0 Which assumptions give superposition? [^b01-23]

Two operations enter the calculation. We add the weights of exclusive alternatives and multiply weights along the specified return.

The binary mediator uses two inputs [^b01-24]. Its arity does not determine whether it is linear.

To test linearity, write an additional term [^b01-25].

```math
P(S,T)=S\oplus T\oplus G(S,T).
```

As in §01.2, `G(S,T)=ST` needs no coefficient table. Within the narrower class of linear scalar maps,

```math
P(S,T)=aS\oplus bT.
```

symmetry fixes the ratio of the two nonzero coefficients.

Normalization then fixes the scale [^b01-26]. With `P(1,0)=1` one obtains `a=b=1`.

These observations concern the scalar mediator. A claim of physical superposition requires the appropriate state space and operation.

### 01.6.1 Why alternative branch equations are not primitive D0 equations

The alternatives below change at least one rule in §01.6.

| Candidate | Changed assumption |
|---|---|
| `p+p=1` | equal one-step weights |
| `p+p^k=1` for `k>2` | later terminal return |
| `p+p^α=1` for nonintegral `α` | new weighting rule beyond integer repetition |
| `p+q=1` with independent `q` | return weight supplied separately |

These alternatives are excluded within the stipulated grammar. A physical use must explain why that grammar applies.

### 01.6.1a Routes to `\varphi` and their shared premises [^b01-27]

The same quadratic can appear in several calculations that share inputs. The [route analysis](../02_REGISTRY/forcing_routes.json) records the dependencies.

**A. Channel balance.** Direct weight `p` and return weight `p²` exhaust the unit mass.

**B. Continued fractions.** The all-ones continued fraction satisfies `x=1+1/x`. One asymptotic approximation identity is

```math
\liminf_{q\to\infty} q^2\min_{m\in\mathbb Z}\bigl|\varphi-\tfrac mq\bigr|=\frac1{\sqrt5}.
```

The liminf does not assert the same extremum at each finite denominator.

With `p=1/x` the continued-fraction equation becomes the balance equation. The two presentations thus share a premise.

In `D0.NumberTheory.HurwitzMinimaxPhi`, `D0PhaseGeneratorAdmissible` already uses a positive response root. Extremality by itself admits an entire class of equivalent irrationals. For example, translating by an integer preserves the displayed approximation constant.

Two variants expose the additional restrictions.

- **Hurwitz and canonicalization** (`D0-PHI-HURWITZ-CLASS-CANONIZATION-001`). Among constant positive partial quotients `n`, selecting the least `n` gives 1 and discriminant 5. Taking 2 instead gives discriminant 8. Justify the ordering separately.
- **Jones slots** (`D0-JONES-SLOT-SELECTOR-001`). Assume the below-four index regime and the corresponding index theorem. The slots `4 cos²(π/n)` start at 1, 2 and `(3+√5)/2` for `n=3,4,5`. Selecting the least irrational slot gives `φ²`.

The below-four condition, irrationality and least-slot rule are inputs. Each application must establish them for its own operator.

### 01.6.1b Quadratic response and Fibonacci fusion [^b01-28]

Two further calculations use different data.

**Phase blindness.** Start with a quadratic form on two real coordinates. Invariance under `J(x,y)=(-y,x)` and unit calibration give

```math
Q(z)=x^2+y^2.
```

Comparing coefficients gives `a=c` and `b=0` in `ax²+bxy+cy²`. This calculation uses the quadratic ansatz. A quartic radial function is also rotation invariant. See `BornAreaPreservationNoGo` for the limit of area preservation.

**Fusion.** Suppose a representation supplies the rule

```math
\tau\otimes\tau=1\oplus\tau.
```

Taking quantum dimensions gives `d^2=1+d`, hence `d=\varphi`; normalized to unit probability capacity this is again `p+p^2=1`.

A category with a third simple object falls outside a two-object problem. Excluding that carrier physically requires an argument that the allowed observations and dynamics admit no such sector.

The spectral ratio `2 cos(π/5)=φ` can be compared with an external measurement only under a specified identification of the two modes. Numerical agreement cannot supply the fusion rule.

### 01.6.1c Which implications survive? [^b01-29]

A direct inference from irrational scale to two-loop memory fails. `D0-CASCADE-INSUFFICIENCY-CHAIN-001` records the
obstruction. `D0-CASCADE-FULL-FORCING-DAG-001` keeps the comparison, memory, scale and scene arguments as separate branches.

**Example.** A record that counts the occurrences of `a` and
`b` distinguishes `aa` from `ab`. The same record assigns
`(1,1)` to both `ab` and `ba`. If a later test asks which
letter came first, both counters together are insufficient.

A noncommuting representation can separate this pair. To use it for a particular history one must
still show that the representation preserves all the distinctions needed by the chosen tests.

**How to read the following results**

1. Specify the task. In the example, the task changes when the order question is admitted.
2. Exhibit two inputs with the same proposed record and different
  required answers. This disproves sufficiency for that record.
3. Give a representation that separates the pair. Check it on the full task before claiming sufficiency.
4. For uniqueness, rule out every admissible alternative or
  show that all agree on the observables needed downstream.

The scale question has its own criterion. A nonperiodic rotation need not keep track of an ordered pair
of operations. A finite group can record the difference between two words without selecting a scale.

**Four floors are carried, machine-checked** (`D0-CASCADE-CHAIN-SCAFFOLD-001`, Lean `D0.Foundation.CascadeChain`):

| step | obligation | fails on | repaired by | owner |
|---|---|---|---|---|
| 2→3 | verifiability — the acceptor must be able to fail | a monopoly acceptor, *provably constant* | the dyad: direct vs return | `D0-CASCADE-FLOOR-COMPARISON-001` |
| 4→5 | operation memory — the state determines its history | one `ℤ` register | two registers | `D0-CASCADE-FLOOR-ONE-LOOP-001` |
| 5→6 | order memory — the record distinguishes `ab` from `ba` | `π₁(T²) = ℤ×ℤ`, abelian | `S₃`, and `Q₈` | `D0-CASCADE-FLOOR-ORDER-MEMORY-001` |
| 6→7 | non-capture — no finite stage matches the scale ratio | any rational ratio | an irrational one | `D0-CASCADE-FLOOR-SCALE-RATIO-001` |

The two-register example explains the role
of `ℤ × ℤ`. It can remember both counts but
commutation erases order. A nonabelian
representation can preserve more of the history.

The non-capture criterion yields irrationality. For
example, `√5` survives the same exclusion of rational
scales. The additional selection step for `φ` is specified
separately (`D0-PHI-HURWITZ-CLASS-CANONIZATION-001`).

**Structural count boundary (2026-08-25).** The carried spine is now larger than the four-floor
snapshot above: `D0-CASCADE-CARRIED-ASSEMBLY-001` assembles six genuine ordered floors, four
interlocks, the terminal shell-count leg, and the separate orientation-parity floor. The remaining
scene-count problem has also been settled at the correct logical level. The complete present
package — carried cascade, three computed datum kinds, both no-extension owner facts, and the
concrete two-sided class-M1 detector representation — admits variable-scene models with every
positive zone count. In particular, the same premises survive at two and four zones
(`D0-M1-CASCADE-SCENE-PARAMETRIC-NOGO-001`). Thus the current M1/cascade grammar does not determine
any unique zone count; this is a formal non-derivability theorem, not a failed search.

**What extra data fix the count?** Two realizations can
satisfy the comparison task while having different
numbers of zones. To identify a count, specify which
repairs are observable and when two have the same effect.

Then check whether the equivalence classes map bijectively to the
proposed zones. The choice of zone
capacities is a further problem.

**Observational-quotient closure (2026-08-25).** That owner is now constructed in
`D0-M1-REPAIR-OBSERVATIONAL-QUOTIENT-001`. The carrier being quotiented is the existing structural
type `Discrimination`; two repairs are equivalent exactly when their observable failure kind
agrees. Duplicate witnesses of the same failure collapse, while the carried comparison,
one-loop-history and order-memory discriminations occupy distinct classes. Only after this quotient
is fixed does Lean compute its cardinality.

The no-extension leg is a universal M1 reductio over an arbitrary extension type `Θ`, not a fourth
candidate list. A new tag `θ : Θ` is record-disconnected from every current quotient observer.
Consequently it is underived in the current repair grammar, changes a distinguishable admissible
outcome while current observations remain fixed, is not current protocol data, and every proposed
value for it requires an external catalogue. Therefore a mandatory fourth repair class is
incompatible with M1 resolution. Connecting `θ` to an existing component is an explicit mutation
control and makes it resolvable, so the disconnection argument is load-bearing.

The quotient itself generates a variable `SceneCandidate`; Lean constructs embeddings in both
directions between its repair classes and zones and derives `zoneCount = 3`. More generally, every
external scene supplied with the same faithful representation has three zones. The remaining
application obligation is concrete rather than foundational: identify the zones of an external
physical scene with this derived observational quotient. Selection of the zone sizes
`(9,11,13)` remains independent of the count theorem.

**Counting by arity.** `D0-INDEPENDENT-DETECTION-REPAIR-GRAMMAR-COMPLETENESS-001`
uses a budget of `b` registered loops. A test can
depend on the histories of zero through `b` loops. If each arity occurs
and labels carry no further distinction, there are `b+1` classes.

For two loops these are the present reading,
a single history and a comparison using both
histories. A one-loop budget has only two possible arities. A three-loop budget has four.

The premise about labels matters. When the observer
can address the two lines separately, changing the
first history and changing the second may have different
effects even though each changes just one history.

**Concrete test.** `D0-CONCRETE-INDEPENDENT-DETECTION-REPAIR-SEMANTICS-001` computes
the support of a comparison by varying each
side's history at fixed present readings.

A test of present membership uses neither history.
Reading the left side uses its history alone. Testing
history equality uses both. The quotient by support
cardinality is equivalent to the
structural repair quotient.

For this quotient the equivalence `RepairObservationQuotient ≃ TorusShell`
pairs arities 0, 1 and 2 with inner, core and outer shells. This gives a
`FaithfulRepairSceneRepresentation`. A
physical use must justify that quotient. With
the additional capacities `(|Role|,q_T)=(4,44)`
the centre is 11 and the spread is 2.

**Labelled-side boundary and structural repair (2026-08-25).** The preceding formulation needs one
qualification. With the left and right repetitions kept as physical labels, the exact support
grammar has four realised profiles, not three: `∅`, `{left}`, `{right}`, and `{left,right}`. The two
singleton comparisons are distinct functions with distinct supports, and class-M1 admissibility
does not force a comparison to be invariant under exchanging its arguments. This is formalized as
the structural no-go `D0-INDEPENDENT-DETECTION-SIDE-SYMMETRY-BOUNDARY-001`. Therefore equality of
support cardinality is not a consequence of M1 alone and must not be read as one.

The corrected positive theorem is
`D0-CONCRETE-REPAIR-FORCING-CANONICITY-001`. The protocol preregisters two independent repetitions
but treats their names as gauge: two exact supports represent the same repair precisely when a
permutation of those registered labels carries one to the other. For arbitrary concrete
comparisons, Lean proves structurally that this orbit relation is equivalent to equality of support
arity; no catalogue of possible comparisons is enumerated. Hence the three repair classes are the
three permutation orbits of the four labelled supports. The claim is deliberately conditional on
this protocol-label gauge and does not assert that M1 forces every external detector to adopt it.

The downstream choices are strengthened at the same time. The repair-to-shell equivalence is the
unique equivalence preserving computed support rank and radial rank. Shell sizes are computed as
`q_T/|Role| + (rank-1)|Dyad|`, giving `9,11,13`, and only afterwards proved equal to the legacy named
shell table. Finally, the trivial defect class generates the zero cycle while the carried
nontrivial closed defect generates the circulation filled by the shell cell. Thus the forcing DAG
now consumes an orbit theorem, a unique rank-preserving representation, capacity-derived sizes,
and a defect-generated cycle rather than four adjacent definitional choices.

**Composition boundary and relative repair data (2026-09-09).**
The three support orbits classify individual repairs. They do not support composition of
comparisons sharing an internal source. The separately built module
`D0.Foundation.RelationalRepairClosure` proves that no operation on marginal repair ranks can
compute the rank of output equality: comparing left-history with itself has rank `0`, whereas
comparing left-history with right-history has rank `2`, although both inputs have rank `1` in
both cases. A simultaneous swap of the whole apparatus preserves this distinction.

Consequently composition must retain relative alignment in addition to marginal ranks. For an
arbitrary group of frame changes, the module proves that the family `a⁻¹bᵢ` completely classifies
joint frames modulo a common frame change, and that every invariant readout factors through this
family. For binary frames, relative recording is reversible while retaining the reference; a
record recovering `n` independently variable relative bits needs at least `2^n` states. These
are joint configurations, not new repair kinds or spatial zones. The theorem does not supply
the physical preparation or M1 admissibility of all such configurations.

Frame differences alone have trivial closed product. Nontrivial closed transport therefore
needs actual edge transformations beyond local frame names. Given such transformations, their
triangle product transforms by conjugation at the base point. This supplies a precise interface
to the closed-defect layer; it does not yet force the transformation group or its dynamics.
The earlier three-class count remains valid within its individual-support scope.

**Topological shell and full forcing architecture (2026-08-25).**
`D0-CASCADE-TOPOLOGICAL-SHELL-ATTACHMENT-001` upgrades the reflection proxy to a finite cellular
theorem. The closed conjugacy-class defect labels a nonzero three-edge circulation cycle. With no
2-cell every cellular boundary is zero, so the cycle is not fillable; one shell 2-cell attached
along that cycle fills it, and any filling needs a nonempty cell carrier. Thus `closure⇒shell` is
owned at 2-cell grade and the one-cell shell is minimal.

The two branches of `D0-CASCADE-FULL-FORCING-DAG-001`
share the order-memory problem. A one-register
model can carry an irrational scale, so the
implication from that scale
to two-loop memory fails.

```text
comparison → one-loop memory → order memory → scale non-capture
                                 │
                                 └→ closed defect → shell 2-cell
                                                      → repair scene → (9,11,13).
```

Use the witness and the failed obligation at each arrow. Applying the graph
branch still requires the specified label symmetry and capacity data.

### 01.6.2 Recursive distinguishability and the detector ladder

Define

```math
\delta^{(0)}=\delta_0,
\qquad
\delta^{(n+1)}=\delta_0\delta^{(n)}.
```

Then

```math
\delta^{(n)}=\delta_0^{n+1},
\qquad
\frac{\delta^{(n+1)}}{\delta^{(n)}}=\delta_0.
```

Separately define the dimension-graded quantity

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

The factor `2` is structural: `\delta_0` is half of the branch asymmetry, while `2\delta_0` is the full one-dimensional branch gap.

The split is unique under §01.6. The continued-fraction and fusion interpretations use the further assumptions in §§01.6.1a–b.
## 01.7 Four roles of the terminal operators

The pair `\varphi,\psi` gives a scalar presentation of the quadratic relation, but D0 does not use the four `A,B,C,D` entries merely as four algebraic equations.  At the scalar level some relations imply others.  At the detector level, however, the four entries are four typed operator roles in one completed readout cycle.

Let `T_\varphi` and `T_\psi` denote the two conjugate branch operators acting on the finite two-branch comparison module.  The four `A,B,C,D` roles are:

\[
A_\Sigma:\quad T_\varphi+T_\psi=I,
\]

\[
B_N:\quad T_\varphi T_\psi=-I,
\]

\[
C_+:\quad T_\varphi^2=T_\varphi+I,
\]

\[
D_-:\quad T_\psi^2=T_\psi+I.
\]

They reduce on scalar representatives to

\[
A:\ \varphi+\psi=1,
\qquad
B:\ \varphi\psi=-1,
\qquad
C:\ \varphi^2=\varphi+1,
\qquad
D:\ \psi^2=\psi+1.
\]

The four labels identify what each relation checks.

| Role | Operator condition | Interpretation |
|---|---|---|
| `A_Σ` | sum | unit section |
| `B_N` | product | coupling of conjugates |
| `C_+` | forward quadratic | forward recurrence |
| `D_-` | conjugate quadratic | return recurrence |

The first equation gives `T_ψ=I−T_φ`. Substituting in the second gives the forward quadratic and then the return quadratic. The algebra therefore allows redundant checks. Proving that each role is needed in an implementation requires distinct operational failure tests.

**Example.** With a unit sum and the measured half-gap
`δ₀`, both branch weights can be reconstructed.

\[
p_+=\frac12+\delta_0,\qquad
p_-=\frac12-\delta_0.
\]

Their difference is `2δ₀`. A detector reporting only
the total mass 1 loses the asymmetry. A detector
reporting the absolute gap can
recover the unordered pair,
but still needs a convention for the direct branch.

This distinction also occurs for the
signed roles below. The count of
outcomes alone cannot decide which label
was produced or how labels compose.

For a direct check of the normalization
substitute `δ₀ = (√5−2)/2`. One obtains
`(√5−1)/2` for the direct branch and `(3−√5)/2`
for the return, exactly as in §01.6.

The dimension-graded quantum follows from the same centered split:

\[
Q(D)=2\delta_0\varphi^{D-1}=\varphi^{D-4}.
\]

This is the active `\varphi`-ladder relation used downstream.

### 01.7.1 Terminal two-port realization of `\{A,B,C,D\}`

The physical two-port detector gives a terminal representation of the same four-role cycle.  For two inputs and two outputs there are four terminal registration roles:

\[
A=(3,3),\qquad
B=(4,4),\qquad
C=(3,4),\qquad
D=(4,3).
\]

Two coincident and two separated outcomes give four ordered labels. Adding a sign produces

\[
\Omega_8=\{A,B,C,D\}\times\{+,-\}.
\]

The associated role representatives are recorded as

\[
U_A=Id,
\qquad
U_B=I,
\qquad
U_C=J,
\qquad
U_D=K.
\]

The detector closure is therefore not `8` as a graph vertex count.  It is a closed signed terminal role cycle.  The graph begins only after this cycle is lifted.

### 01.7.1A The quaternion representation of the signed roles

Give the eight signed terminal labels the quaternion multiplication table by the correspondence

\[
A\mapsto 1,\qquad B\mapsto i,\qquad C\mapsto j,\qquad D\mapsto k,
\]

extending it by signs [^b01-30]. This identifies the resulting group with `Q₈`.

Why use this group? A conditional classification requires two hypotheses.

1. **Normality.** Require every subgroup to be invariant under conjugation. M1 by itself does not establish this. A conjugate subgroup can be computed internally from a supplied group element.

2. **Order memory.** Require at least one pair whose product changes when the order is reversed. This excludes abelian groups.

For the nonabelian groups of order at most eight, the counts of non-normal proper subgroups are

\[
S_3:\ 3,\qquad D_4:\ 4,\qquad Q_8:\ 0.
\]

Here `D₄` has order eight. Only `Q₈` meets both requirements in this size range. This identifies a group type given the requirements. A physical application still needs to show that the operations on its actual records implement this multiplication.

### 01.7.1B Triple identity: order-memory, orientation and remainder are one `\mathbb Z_2`

Inside `Q_8` the three canonical structural subgroups collapse to a single copy of `\mathbb Z_2`:

\[
[Q_8,Q_8]\;=\;Z(Q_8)\;=\;\Phi(Q_8)\;=\;\{\pm1\}.
\]

Status: **THEOREM** [^b01-31].  The three objects are:

| object | what it records |
|---|---|
| `[Q_8,Q_8]` (commutator) | **order memory** — the non-commutativity remainder of read/write order |
| `Z(Q_8)` (center) | the **orientation** `+/-` bit of `\Omega_8` |
| `\Phi(Q_8)` (Frattini) | the **non-generating remainder** left after the role generators |

For example, `ij=k` while `ji=−k`. The sign records the difference of these two orders. It cannot recover every word, since `i⁴=1` also represents the empty product.

### 01.7.1C Quaternion signs and the rotation interpretation

Under the unit-quaternion double cover of spatial rotations, a lifted half-turn squares to `−1`. Along the same lifted path,

\[
q(2\pi)=-1,\qquad q(4\pi)=1.
\]

This is a rotation statement [^b01-32]. Particle exchange statistics need a separate argument. [Omega8Center](../03_FORMALIZATION/D0/Foundation/Omega8Center.lean) checks the centre and commutator facts (`D0-OMEGA8-CENTER-001`, `vp_omega8_center_collapse.py`). For the Frattini equality, intersect the three maximal cyclic subgroups of order four.

`Q₈` is a finite subgroup of the unit quaternions. The imaginary subspace of `ℍ` has basis `i,j,k`. The classification of real associative division algebras enters as `ASSUMP-FROBENIUS-1877` (`D0-FROBENIUS-DIVISION-3D-001`, `vp_frobenius_division_3d.py`). Identifying this space with measured directions requires a physical map. The tower argument `D0-TOWER-STOP-NOEXT-001` has its own hypotheses.

The [route analysis](../02_REGISTRY/forcing_routes.json) distinguishes the quaternion calculation from an independent derivation of spatial dimension.

An algebra dimension, a group order and an adjacency rank can coincide while referring to different objects.

### 01.7.2 Proof cell: eight oriented terminal-role states Ω8 detector cycle

**Claim within this representation.** With the product in §01.7.1A,

```math
\Omega_8=\{A,B,C,D\}\times\{+,-\}\ \cong\ Q_8,
```

where the sign implements multiplication by a central element.

**Support.**  The support is the terminal four-role readout algebra obtained after the `\varphi` halt quotient.  Its two-port representation is

```math
A=(3,3),\qquad B=(4,4),\qquad C=(3,4),\qquad D=(4,3).
```

**Test.** Read both output addresses and the orientation. Collapsing the two separated outputs erases their order.

**Operators.** The four relations of §01.7 give normalization, coupling and the two recurrences. Check which ones are read by the detector.

**Readout.** Assign a positive response to the channel for each outcome. Exchange symmetry, when imposed, restricts the two-particle sector.

**Halt.** The signed output must remain accessible after the terminal step. The graph adds a distinct basepoint.

**Failure test.** If the allowed comparisons cannot distinguish the two orders, they cannot require order memory by this argument. If they do distinguish them, check whether they also require subgroup normality.

## 01.8 From eight oriented terminal-role states Ω8 to V9 and construction of the finite incidence graph

To record a separate halt state, extend the signed set by a point.

\[
V_9=\Omega_8\sqcup\{\omega_0\}.
\]

Thus

\[
8\quad\text{belongs to detector closure},
\]

while

\[
9\quad\text{belongs to construction of the finite incidence graph}.
\]

The following consistency check encodes the proposed capacities.

\[
J_{scene}=(\Omega-8)^2+(n_1-\Omega-1)^2+(n_2-n_1-2)^2+(n_3-n_2-2)^2+J_{coup}.
\]

with admissible order constraint

\[
0<\Omega<n_1<n_2<n_3,
\]

If `J_coup` is nonnegative and vanishes at the proposed tuple, the sum of squares has the unique zero

\[
(\Omega,n_1,n_2,n_3)=(8,9,11,13).
\]

Each square specifies the required value or difference. The minimum checks consistency of the inputs 8, 1, 2, 2. See §01.7 for the signed roles and §§01.20–22 for the proposed capacity rule. `D0-SCENE-002` is a historical label.

With the additional complete tripartite incidence rule, the construction is

\[
\Omega_8\rightarrow (V_9,V_{11},V_{13})\rightarrow K(9,11,13).
\]

For the selected scene,

\[
|V|=33,
\qquad
|E|=9\cdot11+9\cdot13+11\cdot13=359,
\qquad
|T|=9\cdot11\cdot13=1287.
\]

The graph invariants used downstream include

\[
|V|=33,\qquad rank(A)=3,\qquad nullity(A)=30,\qquad \gamma=10,
\]

and the shell degrees

\[
d_9=24,\qquad d_{11}=22,\qquad d_{13}=20.
\]

BOOK_01 stops at construction of the finite incidence graph. The action, boundary, matter, gravity and cosmology books may use this scene, but they may not refit it.

### 01.8.1 Homology reads the quotient scene, not a preferred label

There are now two non-circular reverse readings of the already-constructed
scene.  The first fixes an ordered representative of the canonical
complete-tripartite class,

\[
K(p+1,q+1,r+1),\qquad p\le q\le r.
\]

The pair of intrinsic coordinates

\[
|V|=33,\qquad
\beta_2=\dim_{\mathbb Q}\ker\partial_2=960
\]

has exactly one preimage:

\[
(p,q,r)=(8,10,12),
\qquad
(|V_1|,|V_2|,|V_3|)=(9,11,13).
\]

The second coordinate is the Betti number of the actual generic boundary
matrix, not an inserted arithmetic proxy: the constructive homology theorem
proves \(\beta_2=pqr\).  The resulting predicate is therefore genuinely
`M1Forced` in this candidate class
(`D0-M1-HOMOLOGICAL-SCENE-READING-001`, Lean
`D0.Synthesis.M1HomologicalSceneReading.homological_scene_m1_forced`).
Both observations are load-bearing.  The vertex count alone also admits
\((7,10,13)\), while \(\beta_2=960\) alone also admits \((8,8,15)\).

The stronger form removes the order from the conclusion and removes the
separately supplied vertex coordinate.  Use the spectrum of the one actual
operator

\[
\Delta_2=\partial_2^{\mathsf T}\partial_2
\]

on top chains, and write

\[
D=\dim C_2,\qquad
H=\dim\ker\Delta_2,\qquad
M_2=\sum_{\lambda\in\operatorname{spec}(\Delta_2)}
       \operatorname{mult}(\lambda)\lambda^2 .
\]

The proved complete tensor eigenbasis gives, for zone sizes
\(a=p+1,b=q+1,c=r+1\),

\[
D=abc,\qquad
H=(a-1)(b-1)(c-1),\qquad
M_2=D(a+b+c+6).
\]

Consequently the spectrum recovers all three elementary scene counts:

\[
T=D,\qquad
V={M_2\over D}-6,\qquad
E=T+V-1-H.
\]

Equivalently, it recovers the root multiset of

\[
x^3-Vx^2+Ex-T.
\]

For the source spectrum

\[
(D,H,M_2)=(1287,960,50193)
\]

this gives

\[
(V,E,T)=(33,359,1287),\qquad
x^3-33x^2+359x-1287=(x-9)(x-11)(x-13),
\]

and Lean proves directly that every canonical tripartite preimage has the
unordered zone multiset

\[
\{a,b,c\}=\{9,11,13\}.
\]

No ordering hypothesis and no numerical search bound occurs in this
statement
(`D0-TOP-HODGE-SPECTRAL-SCENE-RECONSTRUCTION-001`, Lean
`D0.Synthesis.TopHodgeSpectralSceneReconstruction.reconstruct_scene_unordered_from_topHodge_spectral_data`).
The inverse statement is now generic, not only a classification of the source
numbers.  For any two positive complete-tripartite scenes, equality of their
actual triples \((D,H,M_2)\) forces equality of the unordered multisets of zone
sizes.  Lean constructs the common monic Vieta polynomial and identifies its
actual root multiset with the three sizes, so no distinctness, ordering or
finite search is hidden in the proof
(`D0-TOP-HODGE-INVERSE-SPECTRAL-RIGIDITY-001`).  Permuting the zones proves
that their displayed order is unrecoverable, while separate positive
counterexamples show that deleting any one of \(D,H,M_2\) destroys the
generic conclusion.
The harmonic coordinate is genuinely necessary:
\(K(2,6,6)\) and \(K(3,3,8)\) have the same \(D=72\) and
\(M_2=1440\), but \(H=25\) and \(H=28\), respectively.

The same spectral triple also determines the normalized dynamics on the
three quotient cells.  For a positive complete-tripartite scene write

\[
V=a+b+c,\qquad E=ab+ac+bc,\qquad T=abc
\]

and let \(L=I-M\), where \(M\) is the row-normalized equitable quotient.
Direct computation of the actual \(3\times3\) determinant gives the generic
identity

\[
\det(xI-L)
  =x\left(x^2-3x+\frac{2VE}{VE-T}\right),
\qquad
VE-T=(a+b)(a+c)(b+c)>0.
\]

Since the top-Hodge data recover \(V,E,T\), they therefore recover the whole
active characteristic polynomial, not just the scene cardinalities.  For
\((D,H,M_2)=(1287,960,50193)\) the active product is

\[
\frac{2VE}{VE-T}=\frac{359}{160},
\]

so the active factor is exactly

\[
x^2-3x+\frac{359}{160},
\]

the characteristic polynomial of the owned two-mode \(S_{DE}\) transfer
(`D0-TOP-HODGE-NORMALIZED-QUOTIENT-SPECTRUM-001`).  This implication is
operator-level: Lean proves the determinant of the generic normalized
quotient and then composes it with the actual top-Hodge reconstruction.
The previous control pair remains destructive at this stronger level:
\(K(2,6,6)\) and \(K(3,3,8)\) have active products \(35/16\) and \(266/121\).
Thus omitting \(H\) changes the dynamics even when \(D\) and \(M_2\) agree.

There is a deeper cross-dimensional product law.  Put

\[
d_a=b+c,\qquad d_b=a+c,\qquad d_c=a+b,\qquad
S=ad_a+bd_b+cd_c=2E
\]

and let \(\delta\) be the second characteristic coefficient of \(L\), hence
the product of its two nonzero eigenvalues.  The complete top-Hodge
eigenbasis splits its positive pseudodeterminant into a low factor and

\[
K_{\rm high}
  =(a+b+c)d_a^{a-1}d_b^{b-1}d_c^{c-1}.
\]

Lean proves the exact restoration identity

\[
K_{\rm high}
 =\delta\,\frac{d_a^a d_b^b d_c^c}{S},
\]

and consequently

\[
\operatorname{pdet}^{+}(\Delta_2)
 =K_{\rm low}\,
   \delta\,\frac{d_a^a d_b^b d_c^c}{S}
\]

from the actual complete eigenbasis
(`D0-TOP-HODGE-KIRCHHOFF-STATIONARY-BRIDGE-001`).  Thus the upper-Hodge
spectral volume and the normalized active relaxation are two normalizations
of one finite invariant; the stationary mass and literal degree volume carry
the scale discarded by \(M\).  The control \(K(1,1,1)\) versus \(K(2,2,2)\)
keeps the same \(\delta=9/4\) but changes \(K_{\rm high}\) from \(3\) to
\(384\), proving those restoration factors necessary.

The operator half of the classical Matrix-Tree reading is now internal.
Starting from the actual `SimpleGraph` \(K(a,b,c)\), Lean forms its literal
graph Laplacian, deletes one vertex, and proves

\[
\det\widehat L_{K(a,b,c)}
  =(a+b+c)d_a^{a-1}d_b^{b-1}d_c^{c-1}
  =K_{\rm high}
\]

by a diagonal-plus-rank-three factorization and a \(3\times3\) determinant
compression
(`D0-COMPLETE-TRIPARTITE-LAPLACIAN-COFACTOR-BRIDGE-001`).  What remains is
now exactly combinatorial: the current Lean dependency graph still contains
no theorem equating this cofactor with the cardinality of spanning trees.
Thus the cofactor identity is formalized, while the spanning-tree count is
not promoted.

The same theorem package fixes the exact boundary of this self-reading.  The
local gauge group \(S_9\times S_{11}\times S_{13}\) moves every typed vertex.
Consequently every forcing predicate invariant under within-zone relabeling
fails to M1-force an individual vertex
(`no_invariant_m1_forced_scene_vertex`).  In general, a unique forced answer
under an invariant predicate must be fixed by every allowed symmetry
(`D0-EQUIVARIANT-M1-001`, Lean
`D0.Foundation.EquivariantM1.m1_forced_is_fixed_under_symmetry`).

Thus the scene can read its orbit data — the three zone cardinalities — without
reading a preferred name inside any orbit.  This is the positive quotient face
of the canonical-selector no-go, not a way around it.  Ordering is load-bearing
only for choosing the displayed representative \((9,11,13)\); it is not
load-bearing for the quotient theorem.  Scope remains the canonical positive
complete-tripartite class.  The spectral theorem does not classify arbitrary
finite complexes, and it does not claim that M1 alone generates the numerical
spectrum \((1287,960,50193)\).

The quotient statement is stronger than a count of three orbits.  On the
frozen scene, let \(\mathrm{Aut}(K)\) mean the full graph-automorphism group,
not a hand-selected generator list.  A machine-checked interpolation theorem
now gives

\[
\bigl(\mathbb Q^V\bigr)^{\mathrm{Aut}(K)}
  =\mathbb Q[\deg]
  =\operatorname{span}_{\mathbb Q}\{1,\deg,\deg^2\}.
\]

Equivalently, every rational intrinsic vertex observable has one and only one
representation

\[
f(v)=a+b\,\deg(v)+c\,\deg(v)^2.
\]

The coefficients are recovered by Lagrange interpolation at the three actual
degree values \(20,22,24\)
(`D0-SCENE-DEGREE-INVARIANT-ALGEBRA-001`, Lean
`D0.Foundation.InvariantAlgebraDegree.degree_generates_full_invariant_algebra`).
A two-degree negative control produces two distinct quadratics defining the
same function, so the third orbit is essential to uniqueness.

This closes the previously evidence-grade “every invariant scalar is a class
function” leg for rational vertex observables on the fixed graph.  It still
does not derive the graph, privilege degree before the graph is constructed,
or select physical names for the three polynomial idempotents.

The quotient itself is now reconstructed with the same intrinsic discipline.
The three Lagrange projectors of the literal \(33\times33\) degree operator
recover the degree fibres and their masses \(9,11,13\).  Their diagonal
indicator \(C:\mathbb Q^3\to\mathbb Q^{33}\) and orbit-average restriction
\(R:\mathbb Q^{33}\to\mathbb Q^3\) choose no representative vertex and obey

\[
RC=I_3,\qquad CR=P_{\rm Reynolds}.
\]

Compression by \(R(-)C\) recovers the already-owned quotient adjacency,
degree, random walk and normalized Laplacian.  At full-scene level,

\[
L_{\rm full}=(I-CR)+C\,L_{\rm quot}\,R,
\]

and \(I-CR\) is an exact two-sided eigenvalue-one block
(`D0-INTRINSIC-QUOTIENT-RECONSTRUCTION-001`).  Combining this with the
stationary/active quotient split gives three pairwise-annihilating projectors
of traces \(30,1,2\) and the exact operator factorization

\[
\mathbb Q^{33}=A_{30}\oplus S_1\oplus D_2,\qquad
L_{\rm full}\simeq I_{30}\oplus 0\oplus T_{S_{DE}}.
\]

Here the active embedding and retraction are explicit and the top-Hodge data
force the active coefficient \(359/160\)
(`D0-AUTOMORPHISM-HODGE-SDE-DECOMPOSITION-001`).  The three summands and the
active similarity class are canonical; a basis on the active plane and
physical names for the degree fibres are not.

There is also a sharp orientation boundary.  Within-zone relabelings act on
the actual integral top-homology lattice

\[
H_2\!\left(K(9,11,13);\mathbb Z\right)\cong\mathbb Z^{960}
\]

by pullback of 2-chains.  In the explicit octahedral basis the action matrix is
the triple Kronecker product of the three augmentation-zero permutation
actions.  Its determinant is

\[
\det(A)^{10\cdot12}\,
\det(B)^{8\cdot12}\,
\det(C)^{8\cdot10}=+1
\]

for every \((A,B,C)\in S_9\times S_{11}\times S_{13}\): each reduced integral
determinant is \(\pm1\), while all three exponents are even
(`D0-SCENE-TOP-HOMOLOGY-ORIENTATION-TRIVIAL-001`, Lean
`D0.Topology.SceneTopHomologyOrientation.scene_topHomologyAction_det_one`).
The determinant line of \(H_2\) is therefore trivial; it cannot be a hidden
source of the D0 orientation bit.  This is not true for every tripartite
complex: the formal negative control \(K(2,2,2)\) has a one-zone swap acting
with determinant \(-1\).  The no-go is specific to the parity of
\((8,10,12)\), not an artefact of the construction.

### 01.8.2 Scene-free class selection by comparison statistics

`D0-SCENE-FREE-PARTITION-SELECTOR-001` selects sizes from comparison statistics. Given 33 equiprobable alternatives with pair coincidence `P₂ = 371/1089`, there are 17 partitions satisfying the sum-of-squares constraint. The cubic coincidence probability has its unique minimum at
\[
(n_1, n_2, n_3) = (9, 11, 13),\qquad P_3 = \frac{4257}{35937} = \frac{43}{363}.
\]
The next smallest sum of cubes is 4617 (for \((1, 8, 9, 15)\)), or 4797 for partitions with all parts \(\ge 2\). Furthermore, this is proved for the infinite family: for any \(m \ge 9\), on partitions of \(3m\) with sum of squares \(3m^2 + 8\), the unique minimizer of the sum of cubes is \((m-2, m, m+2)\).

In `D0-COMPOSITIONAL-U-STATISTICS-VARIANCE-001`, this cubic selection criterion is given an operational origin: an unbiased U-statistic estimator \(\hat U_2\) of \(P_2\) from \(L\) independent preparations has exact sample variance
\[
\operatorname{Var}(\hat U_2) = \frac{2}{L(L-1)}P_2(1 - P_2) + \frac{4(L-2)}{L(L-1)}(P_3 - P_2^2).
\]
For `L ≥ 3` the coefficient of `P₃` is positive, so minimizing this variance at fixed `P₂` is equivalent to minimizing `P₃`. At `L=2` all candidates tie. Obtaining a graph from sizes additionally uses the incidence rule.

In `D0-NATIVE-SIZE-COMPOSITIONAL-LIMIT-NOGO-001`, the limitations of this operational derivation are mapped: uniform scaling \(N \mapsto aN, n_i \mapsto a n_i\) preserves all moments \(P_k\) and all adaptive comparison experiments, showing that the micro-scale 33 cannot be derived from record statistics alone without a capacity anchor. Furthermore, for the tensor product \(K(9,11,13) \otimes K(9,11,13)\) on 1089 vertices, an asymmetric competitor partition achieves a smaller sum of cubes by 110,592, showing that naive \(P_3\) minimization is not tensor-compositional without preparation factorization.

`D0-FINITE-COST-COMPOSITIONAL-SELECTOR-001` considers a criterion including the cost of capacity,
\[
\mathcal C_{\lambda, L} = \log N + \lambda \log(1 + \rho_L),\qquad 0 < \lambda \le 1,
\]
where `ρ_L` is relative mean squared error. At `P₂ = 371/1089` it selects `(9,11,13)` for `L ≥ 3` among the 17 partitions of 33. The stated finite comparison keeps the capacity fixed.

### 01.8.3 Typed memory from future continuations and atomicity boundary

In `D0-TYPED-MEMORY-CONTINUATION-MINIMALITY-001`, the memory required to maintain distinguishable records is reconstructed without assuming an ad-hoc state space. Under independent line filling and distinguishability under future write continuations, the minimal memory for \(r\) lines with an alphabet of size \(q\) is uniquely isomorphic to partial assignments:
\[
M_r \simeq \{\bot, 0, \ldots, q-1\}^r,\qquad |M_r| = (q+1)^r.
\]
For two binary lines the nine states can be distinguished by at most one future write. Among the eight nonempty partial assignments, swapping lines fixes two, `(0,0)` and `(1,1)`. On `Role × Orient` it fixes four since either equal pair permits both signs. Hence no swap-equivariant bijection exists. [The check](../04_CERTIFICATES/vp_typed_memory_and_atomicity.py) distinguishes the 33 representative snapshots from 44 full inventory states and at most 32 swap orbits.

### 01.8.4 Compositional multi-register algebra, AF-tower and reference frame threshold

In `D0-COMPOSITIONAL-SCENE-ALGEBRA-TOWER-001`, joint registers \(H^{\otimes k}\) of the scene \(K(9,11,13)\) are analyzed under the diagonal action of the automorphism group \(G = S_9 \times S_{11} \times S_{13}\). On two registers, the commutant \(\mathcal A_2 = \operatorname{End}_G(H^{\otimes 2})\) has dimension 309 (exceeding \(\dim(\mathcal A_1 \otimes \mathcal A_1) = 144\)), decomposing into
\[
\mathcal A_2 \simeq M_{12}(\mathbb C) \oplus M_7(\mathbb C)^{\oplus 3} \oplus \mathbb C^6 \oplus M_2(\mathbb C)^{\oplus 3}.
\]
For the stated tower construction the proposed limit has a unique trace and metric dimension `2 ln(33)/ln(b)` at scale `b>1`. Check the limit hypotheses separately from the finite computation. Fixing all but one vertex in each zone requires `8+10+12=30` addressed copies for the pointwise frame.

## 01.9 Internal causality and the single line/tick section

The internal metrological section is defined before SI calibration:

\[
\ell_0=1,\qquad \tau_0=1,
\]

and therefore

\[
\boxed{c_{D0}=\ell_0/\tau_0=1.}
\]

This fixes units. Showing that a measured propagation speed has the same value requires the dynamics of the measured signal. The external section is

\[
c_{SI}:\quad [\ell_0]/[\tau_0]\mapsto \mathrm{m/s}.
\]

In the proposed photon representation the return map is taken to be the identity.

\[
T_B^\gamma=I,
\qquad
D_B^\gamma=T_B^\gamma-I=0,
\]

so

\[
m_\gamma^2\propto \|D_B^\gamma\gamma\|^2=0.
\]

The zero follows within that choice of operator and mass formula. Identifying a neutral return with a neutrino is another sector assignment.

## 01.10 Boundary, mass forgetting and cross-book placement

BOOK_01 does not use downstream bridge formulas to define the foundation. It keeps only the handoff map needed by later books.

| object | BOOK_01 role | owner book |
|---|---|---|
| Boundary Residual Eigenvalue r_∂ | handed off as boundary-response data | Books 03, 04, 07 |
| baryon-boundary information coefficient `I_B` | handed off as boundary-response data | Books 03, 04 |
| residual smallness order `I_12` | kept as a finite-cycle audit scale | Books 03, 05 |
| electron terminal coefficient `C_e=1/38` | section dictionary, not a foundation axiom | Books 03, 04 |
| non-reduced Compton section and `Λ_act` | single-section metrology bridge | BOOK_03 |
| finite circle audit `π_0` | phase-closure audit, not continuum replacement | Books 02, 05 |

Use these cross-references to find downstream assumptions. Keep the comparison data out of the construction of the graph.
## 01.11 Operational scope

These three conventions specify the intended physical interpretation.

### 01.11.1 No interaction without information

Any interaction that cannot alter or constrain an addressable registration is not physical inside D0.

### 01.11.2 No information without detector/register

A bare information line is not a physical event. It becomes physical only through finite detector response.

### 01.11.3 Particles are not the bottom layer

Particles are stable re-detection classes over finite detector records. They are not primitive objects of BOOK_01.

## 01.12 Active guardrails

1. Derive `φ` under the explicit weighting and stopping assumptions of §01.6.
2. Do not use `\delta_0=\varphi^{-3}`. The active convention is `\delta_0=1/(2\varphi^3)`.
3. Do not read `\Omega_8` as a graph. It is detector closure; `V_9` is construction of the finite incidence graph.
4. State which scene data select `K(9,11,13)` and why the intended application provides them.
5. Do not introduce a second scale anchor. `c_{D0}=1`, `\ell_0=1`, `\tau_0=1` are internal; SI values are section maps.
6. Do not treat bridge formulas like `q_{mass}`, `I_B`, `38`, or `\pi_0` as foundation primitives. They are preserved here as cross-references.

## 01.13 Claim coverage from theorem database

| Reference | What to check |
|---|---|
| `D0-FOUND-001` | Uniqueness of the positive quadratic root |
| `D0-FOUND-002` | Historical label for a record split |
| `D0-SCENE-001` | Counts on the specified complete tripartite graph |
| `D0-SCENE-002` | Historical label for the consistency polynomial `J_scene` |
| `D0-METRO-001` | Historical label for the line/tick convention |
| `D0-METRO-002` | Calibration check in `vp_calibration_dag_and_lambda_section_rigidity_20260522.py` |

## 01.14 Integrated theorem: φ-rigidity and dimension-graded detector quantum

This rigidity theorem belongs in the foundation book because it answers the first external objection to the φ split: whether the value can be perturbed and compensated later by a convention.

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

For `x>0` the normalization is equivalent to `C(x)=0`. Since the other root is negative, no other positive value satisfies all three requirements. A different response model would require its own argument.

### Related calculations with the same root [^b01-35]

Track their common premises in [forcing_routes.json](../02_REGISTRY/forcing_routes.json).

- **Algebra.** The conjugate roots `φ, 1−φ` have sum 1 and product −1 (`vp_vieta_galois_abcd.py`).
- **Arithmetic.** The all-ones continued fraction has Fibonacci convergents (`vp_v1142_hurwitz_phi_phase_rigidity.py`).
- **Dynamics.** The recursion `r ↦ 1+1/r` has this unique positive fixed point [^b01-33].
- **Representation.** The quaternion and lattice comparisons of Book 02 §02.18 require additional maps.

The first three calculations use the same quadratic relation. They cannot be counted as independent physical tests.

The proposed correspondence between M1 and the phase [^b01-36] needs a selector on the class of rotations. Nonperiodicity alone leaves many choices [^b01-34].

### Distance from the fair binary distribution [^b01-37]

Compare the following normalized binary laws.

- The symmetric pair `(1/2,1/2)`.
- The ordered pair `(φ⁻¹,φ⁻²)` of §01.6.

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

For clarity, the grading of §01.6.2 uses

```math
Q(D)=2\delta_0\varphi^{D-1}=\varphi^{D-4}.
```

Hence

```math
Q(1)=\varphi^{-3}=2\delta_0,
\quad
Q(2)=\varphi^{-2},
\quad
Q(3)=\varphi^{-1},
\quad
Q(4)=1,
\quad
Q(5)=\varphi.
```

`Q(1)` is the full gap. `Q(4)=1` follows from the chosen exponent. `vp_dim_ladder_compact.py` checks grades 1 through 8 over the quadratic field.

### Symmetric and antisymmetric components [^b01-37]

Under exchange, `(1/2+s,1/2−s)` goes to the pair with `−s`. Independently, `T=[[0,1],[1,−1]]` has determinant −1 and eigenvalues `φ⁻¹,−φ` (`D0-UNITY-SPLIT-SPACETIME-001`, `vp_unity_split_spacetime.py`). The negative eigenvalue reverses a sign. The matrix is invertible. Inferring a physical arrow of time, a causal cone or its speed requires a clock and a geometric interpretation (see `D0-RANK3-CAUSAL-CONE-FORCING-001`).

### Degree-2 from the detection act (the type-theoretic 2nd channel) [^b01-35]

The quadratic recursion \(C(x)=x^2-x-1\) at the head of this section has a proposed **type-theoretic** reading (`D0-DETECTION-QUADRATIC-001`, `PROOF-TARGET`): membership and value are the two named comparison kinds. Lean verifies the algebra \(p+p^2=1\), the reduction \(p^3=2p-1\), and the cardinality of the explicitly declared inductive type `{membership, value}`. It does **not** prove that these constructors exhaust every admissible comparison kind. The 2026-07-29 stress test `D0.Tower.NoExtensionBoundary` also kills the former algebraic shortcut: because \(0<p=\varphi^{-1}<1\), the power ladder \(n\mapsto p^n\) is strictly decreasing and injective, so \(1,p,p^2,p^3\) are four distinct values even though \(p^3\in\mathrm{span}\{1,p\}\). Linear dependence is not repetition.

`D0-ADMISSIBLE-COMPARISON-GRAMMAR-BOUNDARY-001` treats membership and value as two capabilities. The nonempty subsets are the two singletons and their union. Only the singletons are indecomposable under union. Extending this conclusion to every physical comparison still requires a representation (`D0-TOWER-STOP-NOEXT-001`, `D0-P-DEGREE2-EXHAUSTION-001`).

[PhysicalComparisonRepresentation](../03_FORMALIZATION/D0/Foundation/PhysicalComparisonRepresentation.lean) (`D0-PHYSICAL-COMPARISON-REPRESENTATION-REDUCTION-001`) states the required map. Preserve and reflect operationality and subcomparisons, preserve composition, distinguish admissible comparisons and realize their proper operational components. Omitting the last condition can make a hybrid appear primitive. Without injectivity duplicate names can inflate the count.

`D0-GENERAL-COMPARISON-CAPABILITY-COUNT-001` proves the general formula. On Boolean support vectors with `n` available coordinates there are exactly `n` indecomposable supports. This counts supports in the stipulated representation. One physical operation can inspect several coordinates.

`D0-DETECTION-CAPABILITY-THIRD-HISTORY-NOGO-001` gives a third coordinate for history. Erasing it can destroy the answer to a later equality question. The trace is part of the current state when the physical reader can access it.

`D0-CURRENT-DATA-FACTORIZATION-001` tests a particular projection by invariance under changes to the forgotten history, with separate inhabited and empty cases. For a complete execution use [FutureExecution](../03_FORMALIZATION/D0/Foundation/EmpiricalTheoryFactorization.lean) and its `sufficient_memory_reflects_future` theorem on the actual operations and questions.

Equality and inequality have the same coordinate support. In this pair reflexivity selects equality (`D0-CURRENT-DATA-COMPARISON-CANONICITY-NOGO-001`). The [full128 application](../02_REGISTRY/research/A4D_PAID_MOMENT_FIELD_WRITER_2026_10_21.md#15-closed-physical-memory-an-internal-comparer-and-its-complete-book-source) still needs physical selection of the operations, readout and price.

**Theorem 12.1.** The positive value satisfying the three stated conditions is unique because normalization alone fixes it (§01.14).

[FibonacciAnyonUniqueness](../03_FORMALIZATION/D0/Geometry/FibonacciAnyonUniqueness.lean) compares cardinalities. The specified two-branch budget accommodates two labels and excludes an injection of three distinct labels (`D0-FIBONACCI-ANYON-UNIQUENESS-001`, `D0-ISING-ANYON-EXCLUSION-001`, `vp_fibonacci_anyon_uniqueness.py`, `vp_ising_anyon_exclusion.py`). This test does not classify fusion categories.

**[Toral integral conjugacy + Lucas seed].** The D0 toral operator `T=[[0,1],[1,-1]]` is integrally conjugate to `-M_phi` (golden cylinder matrix `M_phi=[[1,1],[1,0]]`) via the unimodular `C=[[0,-1],[1,0]]`: `C T C^-1 = -M_phi` (`D0-TORAL-INTEGRAL-CONJUGACY-OWNER-001`, Lean `D0.Geometry.ToralIntegralConjugacy`) -- an integral matrix conjugacy only (entropy `log phi`; `-M_phi` has a negative entry, so NOT the symbolic SSE). The canonical periodic seed is the primitive period-3 orbit, `#Fix_n=|det(T^n-I)|=1,1,4,5,11`, `#Fix_3-#Fix_1=3` (`D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001`). `q_T=44` is a return modulus, `T^44 != I`.
## 01.15 Condensed/profinite formal specification

The terminal-role presentation uses a different alphabet from §01.4. Write its stages as `S_N^role`. Identifying these records with binary histories requires a projection compatible with the operations and halt relation.

\[
S^{\rm role}=\varprojlim_N S_N^{\rm role},
\qquad
S_N^{\rm role}=\{A,B,C,D\}^{N}/\sim_N,
\]

where the equivalence uses finite halt, address stability and preservation of roles. For the remainder of this section abbreviate these objects to `S_D0` and `S_N`.

The associated representable test functor is

\[
\underline S_{D0}(T)=\operatorname{Hom}_{cont}(T,S_{D0})
\]

for profinite test objects `T`.  The physically admissible observables are not all maps out of this functor.  They form a subfunctor

\[
\operatorname{Obs}^{D0}\subset \operatorname{Obs}
\]

whose sections satisfy the following finite obligations:

1. finite-stage factorization through some `S_N` before comparison;
2. lift to a finite operator family `D_N` compatible with projections;
3. positive response `R_N=D_N^\dagger D_N`;
4. trace or finite quadratic readout;
5. halt quotient and stable re-detection class;
6. naturality under finite refinements:

\[
P_{N+1,N}D_{N+1}=D_NP_{N+1,N},
\qquad
P_{N+1,N}R_{N+1}=R_NP_{N+1,N}.
\]

Verify both commutation relations. An intertwiner for detector amplitudes need not intertwine their adjoints. For instance, projection onto the first coordinate intertwines a lower triangular matrix with its first diagonal entry but can fail for the transposed matrix.

## 01.16 Condensed finite stages and response-order comparison

The D0 condensed/profinite support is not used merely to name an infinite object. It supplies finite stages on which external comparisons can be tested. For a finite quotient `S_N`, every admissible comparison must be phrased in terms of finite response tests:

```math
\Phi_N(\rho)=F(\operatorname{Tr}(\rho R_{N,a_1}),\ldots,\operatorname{Tr}(\rho R_{N,a_k})),
\qquad F\ \text{convex}.
```

A continuum or external observable is admitted only through a projective family of finite approximations preserving these response tests. This adds a bridge-level condition to the D0-admissible subfunctor:

```math
\underline{Obs}^{D0}_{bridge}
\subset
\underline{Obs}^{D0}
\subset
\underline{Obs}.
```

Thus the condensed support does not authorize arbitrary continuum dressing. It forces a finite response-order comparison at each stage.

## 01.17 Finite-frame Born and EPR closures

The foundational detector stage carries two finite proof cells.

### 01.17.1 Finite-frame Born 2.0: effects, coarse-graining and tensor consistency

The detector-stage Born rule is stated at the finite-effect level, not as a two-channel or raw-list normalization.  A finite D0 readout consists of:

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

Require `p_i Σ_j r_j = r_i`. Division by the strictly positive total forces

```math
p_i=\frac{r_i}{\sum_j r_j}.
```

For a family of orthogonal event projections summing to the identity the corresponding matrix expression is

```math
P_N(a)=\frac{\operatorname{Tr}(\Pi_aR_N)}{\operatorname{Tr}(R_N)}
```

is the matrix presentation of the finite-effect sum.  The Lean owner is

```text
D0.finite_effect_born_readout_unique
```

with the no-hidden-response form

```text
D0.finite_effect_born_no_hidden_response
```

The result fixes probabilities for the given responses. Many detector models could supply the same list.

Coarse-graining is also not a new probability postulate.  If a map `π : I -> K` merges fine outcomes into a coarse outcome `k`, the coarse response is the aggregate

```math
r_k^{coarse}=\sum_{i:\,\pi(i)=k}r_i.
```

The coarse probability must be the normalized aggregate response.  The Lean owner is

```text
D0.finite_coarse_born_readout_unique
```

Therefore a calculation cannot normalize before and after coarse-graining using different hidden rules.  The same finite response object controls both levels.

Tensor/product readout is treated the same way.  Once a finite product response over `I x K` is frozen, the joint probability assignment is unique:

```text
D0.finite_tensor_born_readout_unique
```

A nonlinear or power readout, for example a rule of the form `p_i ∝ r_i^q`, is admissible only if it still satisfies the response-recovery equation

```math
p_i\sum_jr_j=r_i.
```

At fixed response this collapses pointwise to the Born weight.  If it differs anywhere, it is not a D0 readout.  The Lean owner is

```text
D0.finite_power_readout_no_alternative
```

The active claim is therefore finite and exact:

```text
finite effects + positivity + response recovery + coarse/tensor consistency
=> unique normalized positive measurement outcomes (D0: readout);
no independent probability knob;
no alternative power readout at fixed response.
```


### 01.17.1a Quarter-turn invariance within the quadratic class

To obtain raw responses from amplitudes, specify their functional class and symmetry before applying the normalization theorem.

At one finite detector atom the amplitude is a two-component phase quadrature

```math
z=(x,y).
```

The most general quadratic detector response on this atom is

```math
Q(z)=a x^2+bxy+c y^2.
```

Assume the response is invariant under the quarter-turn

```math
(x,y)\mapsto(-y,x).
```

Imposing `Q(x,y)=Q(-y,x)` for all finite amplitudes gives, by evaluating at `(1,0)` and `(1,1)`,

```math
a=c,\qquad b=0.
```

Hence every phase-blind quadratic detector response has the forced form

```math
Q(z)=a(x^2+y^2).
```

After unit calibration of the detector channel,

```math
Q(z)=x^2+y^2.
```

This is the finite D0 content of the usual `D†D` response.  The probability rule is then not postulated: a finite family of amplitude channels first produces raw responses

```math
r_i=\sum_s\bigl(x_{i,s}^2+y_{i,s}^2\bigr),
```

and the already-proved finite Born readout gives

```math
p_i={r_i\over\sum_j r_j}.
```

The Lean owners are

```text
D0.phase_blind_quadratic_response_is_norm_sq_scaled
D0.unit_phase_blind_quadratic_response_is_norm_sq
D0.finite_amplitude_born_readout_unique
D0.finite_amplitude_born_no_alternative
```

The closure is therefore stronger than finite normalization.  D0 has the chain

```text
finite phase quadrature
+ quadratic detector closure
+ internal phase blindness and unit calibration
=> squared-norm response D†D
+ positive total and response recovery => unique finite normalization.
```

A physical use must establish that the detector realizes these hypotheses on the admitted preparations.

### 01.17.2 Shared-support EPR representation

Before geometric projection, an entangled pair is a shared finite support, not two independent objects connected by a signal in a pre-existing continuum. With Pauli-stage observables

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

Indeed `B₀+B₁=√2 σ_z` and `B₀−B₁=√2 σ_x`. The two tensor products commute and share
a unit eigenvector with eigenvalue 1 for each. This attains the triangle bound.

This calculates the norm of a specified operator. A spacetime interpretation
needs a map from preparation and readout to the two measured regions.

## 01.18 Spatial branch emergence from finite phase return

If a phase returns approximately after `q` ticks, write `q=mτ+ε`. Along the residue class `n=a+tq` the phase modulo `τ` is `a+tε`. Thus the drift scales with the number of returns.

The proposed window `44 ≈ 7τ₀` has 44 residue classes. Restricting to units modulo 44 leaves 20 classes. The equality with `d₁₃` is numerical until the readout supplies this restriction.

## 01.19 Phase-unfolding master chain

D0 does not treat spatial branching as a primitive geometric background.  An ordered finite registration generates visible geometry through a phase quotient.  For a phase circumference \(\tau\), the map

\[
U_\tau(n)=(n,n\bmod \tau)
\]

turns the one-dimensional tick sequence into a branch foliation whenever an integer pair \((q,m)\) satisfies \(|q-m\tau|\ll 1\).  The residue classes modulo \(q\) are the coherent branches.  An admissibility filter selects the branches visible to the detector.

Separate the steps in the construction.

```text
ordered ticks
-> irrational phi^-2 phase
-> finite return modulus
-> residue branches
-> specified readout into geometry
```

An irrational phase prevents exact periodicity. A
quotient modulo an integer labels a finite number of
branches. Neither assertion yields a smooth geometry
without a map and a bound on the accumulated drift.

The D0 structural return

\[
q_T=|\mathrm{Role}|\,|V_{11}|=4\cdot11=44,
\qquad
m_T=|\mathrm{Role}|+\operatorname{rank}(A_K)=4+3=7
\]

defines the first proposed terminal window. Its coprime branch count is

\[
\varphi_E(44)=20=d_{13}.
\]

The coincidence links two counts for this choice of window.

The second return is

\[
q_{EW}=2(|\mathrm{Role}|+1)(2|V|+|\mathrm{Role}|+1)=710,
\qquad
m_{EW}=(|\mathrm{Role}|+1)d_{13}+|V_{13}|=113.
\]

Since \(710/113\) is a near-return for the Euclidean phase circumference, and

\[
\varphi_E(710)=280=|\Omega_8|\cdot 35,
\]

the count per signed role under an equal partition is

\[
D_{EW}=35.
\]

Interpreting 35 as an electroweak depth requires the partition and physical identification. The totient calculation does not supply them.

The Lean owner establishes that the φ phase is non-periodic, that the finite return modulus unfolds branches, and that the quasicrystal order is not a periodic lattice.

## 01.19a Cut-and-project origin of visible branches

Phase unfolding is a cut-and-project mechanism, not a visual metaphor. The ordered tick chain supplies a non-periodic φ phase; a finite readout quotient chooses a return modulus; the quotient residues become detector-visible branches.

```text
higher-dimensional archive support
-> irrational φ active slice
-> finite quotient window
-> residue branches modulo q
-> visible spatial arms
-> tiling-hull patches
```

The last two steps of this proposed interpretation require an actual window and a map onto spatial patches.

### 01.19a.1 Choice of slope

Setting the slope equal to the return weight gives `α = p² = φ⁻²` [^b01-38]. This uses an identification between a branch weight and a rotation increment.

### 01.19a.2 Comparing substitution, rotation and toral return [^b01-39]

There are three objects to compare. A substitution produces a word, a rotation produces an itinerary after choosing a partition, and an automorphism acts on the torus.

Check the following data before identifying any of the three.

- The time operator `T` has golden-slope eigendirections, namely `φ⁻¹` and `−φ` (the conjugate pair of the response equation `x²+x−1=0` re-used by the time layer).
- Under the chosen relabelling the Fibonacci substitution `a→ab, b→a` and the mechanical word of slope `φ⁻²` agree for the first 4,000 letters in the finite check. Integer floors use `⌊kφ⌋ = (k+⌊√(5k²)⌋)//2` for positive `k`.

An all-time comparison must specify

```text
initial intercept and partition endpoints
map between the two alphabets
compatibility with each shift or return
```

A matching prefix leaves these obligations open beyond the tested depth [^b01-40].

For odd `n` the Lucas identity gives `φⁿ=Lₙ+φ⁻ⁿ`. Hence `φ⁵=11+φ⁻⁵` and `Tr(T⁵)=−11` [^b01-41].

The quantities `L₅`, `round(φ⁵)`, `|Tr(T⁵)|` and `|det(T⁵−I)|` all give 11. The [exact check](../04_CERTIFICATES/vp_scene_center_spacetime_convergence.py) compares them to [the capacity](../03_FORMALIZATION/D0/VNext2/SceneCenterSpacetimeConvergence.lean). The historical label is `D0-SCENE-CENTER-SPACETIME-CONVERGENCE-001`. These counts share inputs. See the [route comparison](../02_REGISTRY/forcing_routes.json).

**With an interval.** Suppose the centre of a step-two triple is a Lucas number in `[9,13]`. With `L₀=2` and `L₁=1`, the values `L₄=7`, `L₅=11` and `L₆=18` fix the centre. Later terms increase. The triple is `(9,11,13)` (`D0-SCENE-TRIPLE-UNIQUE-001`, [check](../04_CERTIFICATES/vp_scene_triple_unique.py)). From 9, a positive step preserving parity and never skipping 11 must be 2. A step of 4 preserves parity too (`D0-SCENE-STEP-PARITY-001`).

**From a record.** [`scene_triple_from_record`](../03_FORMALIZATION/D0/VNext2/SceneTripleUnique.lean) needs no interval or Lucas condition. The invariant address test below gives a base of nine. Take two full binary alphabets over that same base with distinct positive ranks `r<s` bounded by the number of primitive detector profiles. In the two-sided model below that number is two. Thus `r=1` and `s=2`, giving `(9,9+2,9+4)`. [The replay](../04_CERTIFICATES/window_forcing_check.py) checks these assumptions separately (`D0-WINDOW-9-13-DISSOLVE-001`).

### 01.19a.3 Declared gap

The prefix check above does not supply a conjugacy. A map between return systems needs an explicit domain, a section, a treatment of boundary itineraries and a proof of the claimed degree of invertibility.

For a separate comparison of growth rates see §01.21.4.

### 01.19a.4 What the carrier checks establish

`D0-QUASICRYSTAL-CARRIER-FORCING-001` and `D0-LATTICE-FINITENESS-BRIDGE-001` compare finite inflation and an external lattice construction.

`vp_quasicrystal_carrier_forcing.py` checks the Fibonacci example. Its declared Boolean exclusions cannot prove that every periodic lattice violates M1.

`vp_lattice_finiteness_bridge.py` uses `ASSUMP-WILSON-LATTICE-1974`. Availability of a rigorous finite construction leaves other carriers open.

The icosahedral projection in `vp_icosahedral_cutproject.py` has rank three on a six-dimensional space. Its kernel has dimension three. The adjacency matrix on 33 vertices has kernel dimension 30. The two projections cannot be identified by rank alone (`D0-QUASICRYSTAL-PROJECTION-001`).

In the graph, the distinct zone sizes make the induced permutation on zones trivial. It cannot support a faithful action of `A₅` (`D0-CARRIER-NOT-ICOSAHEDRAL-001`, `vp_carrier_not_icosahedral.py`). An application in `D0-MODULAR-TIME-FLAVOR-001` must use its own representation.

See `vp_e8_quasicrystal_slice.py` for a separate lattice comparison. The completeness of the proposed extension types in `D0-TOWER-STOP-NOEXT-001` remains open.
## 01.20 Capacity closure of four terminal roles A,B,C,D, Ω8 and V9

Write `D₂` for a two-element set. If both terminal outputs can be registered jointly in either state, the complete alphabet is

\[
\mathrm{Role}=D_2\times D_2,
\qquad |\mathrm{Role}|=4.
\]

Calling the four outcomes A, B, C and D specifies the registration format [^b01-45].

Adjoin one readable sign to each joint label.

\[
\Omega_8=\mathrm{Role}\times\{+,-\},
\qquad |\Omega_8|=8.
\]

This doubles the count. A sign distinguishing two orientations does not itself make a process irreversible [^b01-46].

For a distinct stationary witness `ω₀`, the count becomes

\[
V_9=\Omega_8\sqcup\{\omega_0\},
\qquad |V_9|=9.
\]

Extend the marked set by a dyad or the full role square.

\[
V_{11}=V_9\sqcup D_2,
\qquad
V_{13}=V_9\sqcup \mathrm{Role}.
\]

This construction gives `(9,11,13)`. Uniqueness depends on which extensions are admissible.

[The finite count](../04_CERTIFICATES/vp_v1141_abcd_omega8_v9_phi_capacity.py) checks the sizes and total of 33.

The centre of `Q₈` and its quotient by the centre have sizes 2 and 4. Identifying these with physical extension alphabets requires maps of the actual operations and tests.

**Which address survives?** Start with a rotating octet and `m` extra marks. Averaging a point marker over the octet gives the same matrix at every starting phase. Suppose [reading this average](../03_FORMALIZATION/D0/Core/WRecArchitecture.lean) selects one address (`ASSUMP-CLASS-RECORD-IS-ADDRESSABLE`), rotates with the phase and treats the marks as interchangeable. No octet address survives rotation. Selection therefore needs a mark. With two or more, exchanging the chosen mark with another contradicts uniqueness. One suffices (`D0-GAP-W-WITNESS-PLUS-ONE-001`). An invariant matrix can exist without selecting an address.

**Which tests count?** In the [two-sided detector](../03_FORMALIZATION/D0/Synthesis/ConcretePhysicalDetectorRepresentation.lean) a comparison survives independent changes of the two histories. The only primitive profiles are membership and value (`D0-CONCRETE-PHYSICAL-DETECTOR-REPRESENTATION-001`). [If history counts](../04_CERTIFICATES/close_gap_e_dimensional_check.py), the third rank adds eight positions and admits size 17. Justify both the allowed tests and the full binary alphabet rule for a physical application (`D0-GAP-E-PORT-EXHAUSTION-001`). The algebra in `D0-DETECTION-QUADRATIC-001` alone supplies neither.

### Orbital rigidity for a fixed partition

The scene is the complete tripartite graph

\[
G:=K(9,11,13),\qquad V=V_9\sqcup V_{11}\sqcup V_{13}.
\]

Fix the partition and consider simple loopless graphs [^b01-47]. The following conditions suffice.

- **C1.** Adjacency is invariant under every permutation within a part.
- **C2.** Each pair of different parts has at least one direct edge.
- **C3.** Vertices within the same part have identical open neighbourhoods.

Proof by symmetry.

1. From **(C1)**, `A` is constant on the orbits of `S9 × S11 × S13`. Hence every block `A|_{Vi×Vj}` is block-constant: for `i≠j` it is all-zeros or all-ones; for `i=j` it is the empty or the complete graph on `Vi`.
2. Adjacent vertices cannot have identical open neighbourhoods in a loopless graph. C3 therefore excludes all internal edges.
3. C2 makes each off-diagonal block nonempty. C1 then makes it full.

This proves uniqueness within C1–C3 [^b01-42]. Mere connectivity would also allow edges only between successive parts.

Exchangeability alone permits a clique within any part. To infer the graph from verification, justify C2 and C3 separately [^b01-48].

**Adjacency matrix (DEF 17.0.2).** The block-constant form forced above is

\[
A=\begin{pmatrix}
0_{9\times 9} & \mathbf{1}_{9\times 11} & \mathbf{1}_{9\times 13}\\
\mathbf{1}_{11\times 9} & 0_{11\times 11} & \mathbf{1}_{11\times 13}\\
\mathbf{1}_{13\times 9} & \mathbf{1}_{13\times 11} & 0_{13\times 13}
\end{pmatrix},
\]

The off-diagonal blocks consist entirely of ones. See §01.8 for the separate role of `J_scene` and the historical label `D0-SCENE-002`.

### Carrier invariants and honest spectrum

For the selected graph the following finite invariants follow directly [^b01-49].

- Vertices `|V|=33`; edges `9·11 + 9·13 + 11·13 = 359` (prime); triangles `9·11·13 = 1287`.
- **Adjacency rank = 3, nullity = 30.** The three nonzero blocks collapse `A` onto a rank-3 image; the remaining 30 directions lie in the kernel.
- Nonzero eigenvalues of `A`: `{21.837, −9.758, −12.079}` (the rank-3 spectrum; the other 30 eigenvalues are 0).

**Honesty disclaimers (do not over-claim).**

- The degrees are 20, 22 and 24. A bound for a regular graph with one degree `d` cannot be applied directly here.
- The "homological index 38" is **NOT** a graph invariant: the cycle (cyclomatic) rank of `K(9,11,13)` is `359 − 33 + 1 = 327`. The number `38 = 2(2γ−1)` at `γ=10` is a *derived count*, an output of the scene arithmetic, not a property read off the graph.

The three nonzero eigenvalues are the roots of `x³−359x−2574`, from the quotient adjacency on functions constant within each zone [^b01-43].

### Terminal-window weld: d₁₃ = 20 = φ_E(44) and m_s/m_d

Each vertex in the 13-zone has degree 20. The proposed mass comparison uses this count [^b01-50].

- **THE-A (owner, here).** Terminal window `q_T = ABCD · V11 = 4·11 = 44`; admissible branches form the unit group `G = (ℤ/44)*` with `|G| = φ_E(44) = 20 = d13`.
- **Group calculation.** `G ≅ ℤ₂ × ℤ₂ × ℤ₅`. Its characteristic subgroups have orders 1, 4, 5 and 20.
- **Selection question.** The proposed exclusion of 4 uses orientation blindness. Excluding 5 requires an address-aliasing argument. A shared numerical value with `D_Σ` alone cannot establish that two records collide.
- **Conditional output.** The proposed identification would give `m_s/m_d = 20`.

`vp_v1141_abcd_omega8_v9_phi_capacity.py` checks the finite count [^b01-44]. The comparison to quark masses requires a common scheme, scale and independent data.

## 01.21 Hurwitz-rigid phase generator and non-resonant spatial unfolding

The phase model identifies its increment in
turns with the normalized return weight,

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

A finite continued-fraction
check can verify particular
convergents. The asymptotic bound in §01.6.1a
requires the number-theoretic argument. Assigning
the weight to the angle
is an additional step.

### 01.21.1 Comparing phase selection criteria [^b01-52]

The historical label `D0-PHI-M1-DUALITY-001` refers to a proposed
correspondence. To assess it,
ask which set each test leaves.

| Requirement | Remaining possibilities |
|---|---|
| No periodic winding | Every irrational rotation |
| Extremal asymptotic approximation constant | An equivalence class of irrational numbers |
| Positive normalized direct and first-return weights `p,p²` | One value of `p` |
| Rotation increment equal to the return weight | One rotation angle modulo a full turn |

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
The binary laws in §01.14
differ by the redistribution of a mass `δ₀` from one
letter to the other. In a
single-letter deterministic
readout this is the bias of the nonconstant test.

```math
\delta_0=\frac{p_+-p_-}{2}=\varphi^{-1}-\tfrac12=\frac{\sqrt5-2}{2}=\frac1{2\varphi^3}.
```

For two letters, a parity test illustrates why the
length of the record matters. If the probability of
A is `p`, the probability of exactly one A is `2p(1−p)`.
Its distance from a fair bit is `2(p−1/2)²`.

Thus the bias falls from `δ₀` to `2δ₀²`.
[Book 00 §00.3b](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#003b-symmetrizing-the-golden-source-exact-price-and-parity-uniqueness)
states the general deterministic test result.

The two-letter test consumes two source symbols.
Relating improved balance to the physical
cost requires accounting for generation, storage
and the comparison operation [^b01-51].

### 01.21.2 From a word to a dynamical system [^b01-53]

The substitution and the circle itinerary of
§01.19a.2 have a common checked prefix. To extend
this statement to infinite words, establish the
symbol rule at each position and fix the intercept.

For a return system choose a section of the flow and
determine the first return of every point in the stated
domain. The section, the shift on words and the automorphism
on the whole torus have different state spaces.

If the target is conjugacy, the coding and its inverse must be
continuous and intertwine the dynamics. To transfer a particular
observation, a weaker map may suffice. State exactly which
observations survive a possible
identification of boundary points.

### 01.21.3 The index calculation

Under the subfactor hypotheses of `ASSUMP-JONES-INDEX`
and in the interval `1 ≤ index < 4` the discrete series
is `4 cos²(π/n)` for integers
`n≥3`. We can evaluate the
fifth slot using only the
algebraic value of the cosine.

```math
4\cos^2(\pi/5)=\tfrac{3+\sqrt5}{2}=\varphi^2,
```

The third and fourth slots are 1 and 2. The fifth slot is irrational
and therefore the first irrational value. The sixth is 3.
This is the finite identity used by `D0-JONES-INDEX-PHI-001`
(`vp_jones_index_phi_finite.py` and `D0.Claims.JonesIndexPhi`).

An application has three more obligations.

1. Exhibit the inclusion of factors and
  verify the conditions of the cited result.
2. Bound its index in the stated interval.
3. Justify the selection of the first
  irrational slot for this inclusion.

The arithmetic answers a conditional
question even when all three obligations
are open. In the fusion example of
§01.6.1b the square of the positive
dimension has the same value. The [audit of shared inputs](../02_REGISTRY/forcing_routes.json)
explains which calculations reuse the golden root.

### 01.21.4 Growth rate and symbolic coding

In the basis `1,τ` the Fibonacci fusion
rule of §01.6.1b gives the integer matrix

\[
N_\tau=\begin{pmatrix}0&1\\1&1\end{pmatrix},\qquad N_\tau^2=N_\tau+I.
\]

Its positive Perron root is `φ`. For the toral
automorphism `T` the characteristic polynomial is
`x²+x−1`. The eigenvalue of greatest modulus is
`−φ`. Thus the growth factors agree in magnitude.

Using the entropy formulas for the associated edge shift and for
the toral automorphism with Haar
measure gives the common value

```math
I_f \;=\; \log\varphi \;=\; h_{\mathrm{top}}(N_\tau) \;=\; h_{KS}(T) \;=\; \log|\lambda_{\max}|.
```

The algebraic comparison is recorded in `D0-FIBONACCI-IF-FORCING-001`
(`vp_fibonacci_if_bridge.py`, `vp_fibonacci_if_bratteli.py`). Equal growth rates leave the state map unspecified.

A torus is connected. Distinct sequences in a finite-alphabet subshift can be separated
by a clopen cylinder. There can be no homeomorphism of the whole torus onto this
nontrivial shift. A [Markov partition](https://wrap.warwick.ac.uk/id/eprint/4295/1/WRAP_Manning-Markov_partition.pdf) gives a symbolic coding with possible ambiguity at boundaries.

For two symbolic presentations, conjugacy of two-sided shifts
of finite type requires strong shift equivalence of the
presenting matrices. Ordinary shift equivalence is insufficient in
general ([Kim and Roush](https://arxiv.org/abs/math/9907095)).

`D0-ADLER-WEISS-PARTITION-OWNER-001` uses `ASSUMP-ADLER-WEISS`.
[The Lean declaration](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean) combines the
two propositions supplied by the caller. It constructs no partition or conjugacy.
Any use of this rate in Book 09 needs a measured clock and a readout.
## 01.22 Candidate return windows from terminal capacity

Reconstruct the proposed windows using only the stated capacities. Check the independent origin of the grouping rule before comparing with a physical frequency.

Let the direct/return dyad have cardinality `D2=2`.  Then the terminal role square has cardinality

```math
|\mathrm{Role}|=D_2^2=4,
```

the oriented terminal set is

```math
|\Omega_8|=2|\mathrm{Role}|=8,
```

and the pointed witness shell is

```math
|V_9|=|\Omega_8|+1=9.
```

The first dyadic extension and terminal-role extension are

```math
|V_{11}|=|V_9|+D_2=11,
\qquad
|V_{13}|=|V_9|+|\mathrm{Role}|=13.
```

Require a full period of both the unsigned roles and the first extended shell. The least common period is

```math
q_T=\operatorname{lcm}(|\mathrm{Role}|,|V_{11}|)=4\cdot 11=44.
```

The proposed turn count adds the number of roles to the adjacency rank,

```math
m_T=|\mathrm{Role}|+\operatorname{rank}(A_K)=4+3=7.
```

Thus `44/7` is checked as a phase near-return only after `44` and `7` have been capacity-derived.  Its admissible branch count is

```math
\varphi_{Euler}(44)=20=d_{13}.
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

The associated turn count is

```math
m_{EW}=B d_{13}+|V_{13}|=5\cdot 20+13=113.
```

With this grouping the ratio is `710/113` and the unit group count is

```math
\varphi_{Euler}(710)=280,
\qquad
280/|\Omega_8|=35.
```

The equal allocation of branches and interpretation of 35 as an electroweak depth are additional assumptions.

### Orientation and the smallest positive step

The capacity construction and the orientation argument concern different questions. First determine which steps preserve the sign.

The argument is a reduction to holonomy parity.  In the discrete CORE world the powers `φ^n` are approximated by the integer Lucas numbers `L_n`, and the approximation defect carries an exact `Z₂`-orientation class:

```math
L_n=\varphi^n+\psi^n,\quad \psi=-\varphi^{-1}
\ \Longrightarrow\
\epsilon_n:=\varphi^n-L_n=-\psi^n=(-1)^{n+1}\varphi^{-n}.
```

The sign changes for every odd step. If preserving the sign is required, exactly the even steps qualify. With the additional requirement of the least positive step, the increment is two. Starting at nine gives

```math
\underbrace{4+5=9}_{\text{defect}}\ \xrightarrow{+2}\ \underbrace{11}_{\text{torus-memory}}\ \xrightarrow{+2}\ \underbrace{13}_{\text{shell}} .
```

A step of four also preserves the sign. A step of one reverses it predictably from the index. The physical requirement of preserving orientation, minimality and the identification of a step in `n` with a step in capacity all need justification [^b01-54].

### Nine equal cycle positions

Suppose a cycle addresses nine distinguishable positions, one at each step.

- Fewer than nine steps omit at least one address.
- A longer cycle can revisit addresses. It fails the requirement of visiting each exactly once.

For one visit to each position with equal durations, the fraction per address is

```math
\nu^*=\frac{1}{\mathfrak{D}}=\frac{1}{9},
```

and the BRIDGE angle-packing of that fraction is the phase increment

```math
v^*:=\frac{2\pi}{9}=\frac{360^\circ}{9}=40^\circ .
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

**Channel I — return groups of the toral operator (`D0-TORAL-RETURN-GROUP-LADDER-001`, `D0-GOLDEN-CLASS-STERILE-RETURNS-001`).**  For `T = [[0,1],[1,-1]]` the periodic points of period dividing `n` form the finite group `Fix(T^n) = Z^2/(T^n - I)Z^2`, of order `#Fix_n = |det(T^n - I)|`.  Its Smith normal forms for `n = 1..6` are

```
n      : 1      2      3        4      5       6
Fix    : 0      0      (Z/2)^2  Z/5    Z/11    (Z/4)^2
#Fix_n : 1      1      4        5      11      16
```

For odd `n` the count is `L_n` and for even `n` it is `L_n−2`. The first two counts are one. The first nontrivial return consists of the four two-torsion points, since `T³≡I (mod 2)` and `|det(T³−I)|=4`. The three nonzero points form a cycle (`D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001`).

Now define, using `T` only (`D0-TORAL-ORIGIN-OF-QT-NONCIRCULAR-001`):

```math
\mathrm{Role}_T := \mathrm{Fix}(T^3),\quad |\mathrm{Role}_T| = 4,\quad \Delta_T := \exp \mathrm{Fix}(T^3) = 2;
\qquad
\mathrm{Orient} := \mathbb Z/2 \ \text{(from } \det T = -1\text{)},\quad |\Omega_T| = 8;
```

```math
m := \#\mathrm{Fix}_{n^*},\quad n^* := \min\{n : \#\mathrm{Fix}_n > |\Omega_T|\} = 5,\quad m = 11;
\qquad
q_T' := |\mathrm{Fix}(T^3)|\cdot|\mathrm{Fix}(T^5)| = 4\cdot 11 = 44.
```

The first count strictly above eight is 11. This threshold matters. Thresholds 4 and 11 would instead yield 5 and 16. Here `m` is a capacity, distinct from the turn count `m_T=7` in §01.22.

**Consequence for the invariant (`D0-TORAL-ORIGIN-OF-P2-001`).**  With `(m, Δ) = (11, 2)` read from `T`, the centred triple gives `N = 33`, `Σ n_i^2 = 371`, and the exact identities (`D0-EXCESS-COLLISION-EQUALS-OMEGA8-001`)

```math
\sum_i n_i^2 - \frac{N^2}{3} = 2\Delta^2 = |\Omega_8| = 8,
\qquad
P_2 = \frac13 + \frac{|\Omega_8|}{N^2} = \frac{371}{1089},
\qquad
m^3 - \prod_i n_i = m\Delta^2 = 44 = q_T .
```

The excess collision mass over the uniform three-block baseline is exactly the oriented role carrier, and the triangle deficit of the centred scene is exactly the return modulus.  `P_2 = 371/1089` is therefore no longer an independent external input: it is a function of the golden toral class and the first-return rule.

**Channel II. Typed preparation** (`D0-TYPED-LADDER-CENTERING-FORCES-Q2R2-001`). Use `r` independent write lines over `q` letters and an atomic snapshot with `a(q,k)=1+qᵏ` for `k≥1` and `a(q,0)=1`. A complete record includes one sign, so `|Ω|=2qʳ`. Define

```math
z_k(q,r) = 2q^r + a(q,k),\qquad k = 0,\dots,r,\qquad \operatorname{rank} = r+1 .
```

The steps are `z_1 - z_0 = q` and `z_k - z_{k-1} = q^k - q^{k-1}` for `k >= 2`.  They are all equal only if `q^2 - q = q`, i.e. `q = 2`, and then only up to `k = 2` (since `2^3 - 2^2 = 4 ≠ 2`).  Hence **the zone ladder is arithmetic with at least three zones iff `(q, r) = (2, 2)`** (certified for `q <= 300`, `r <= 12`), and at that point it is `(9, 11, 13)`.  The `+2` step of §01.22 is thus not only forced against `+1`; imposed as a constant step, it selects the binary alphabet and the two-line (dyadic, no-monopoly) verifier at once.  Rank `2` is arithmetic for every `q`, so the third zone is what makes the constraint bite.

The same typed data compute the return modulus without `|V_11|` (`D0-TYPED-INVENTORY-ORIGIN-OF-QT-001`).  The exact support inventory over the `2^r` write masks — live states of the mask plus the atomic classes of the masked sub-register, the empty record counted once — is

```math
\mathrm{Inv}(q,r) = 2^r\cdot 2q^r + 2^r + (1+q)^r - 1,\qquad \mathrm{Inv}(2,2) = 32 + 4 + 9 - 1 = 44 .
```

The masks have sizes 9, 11, 11 and 13. Choosing one mask per swap orbit gives 33 representative entries. The full inventory has 44. Taking orbits of individual states would be a different operation. Under the swap, the signed complete records have four fixed points, the nonempty partial records two (§01.8.3 and `D0-OMEGA8-CARRIER-SWAP-EQUIVARIANCE-001`).

**Agreement and its limit** (`D0-TWO-CHANNEL-SCENE-WELD-001` and `D0-LUCAS-WELD-NOT-A-SELECTOR-NOGO-001`). Both constructions give the displayed tuple. The test that the first return count above `2q²` equals `2q²+q+1` also admits `q=42`. The equality cannot replace the centering rule.

**Two actions on the masks** (`D0-THREE-ZONES-SEED-ORBIT-IDENTIFICATION-001`). The swap has three orbits indexed by Hamming weight. The reduction of `T` modulo two cycles the nonzero masks. With the extra requirement of a separate halt witness, a return carrier needs at least nine positions. The first qualifying return has 11 (`D0-M1-MINIMALITY-THRESHOLD-FORCING-001`).

**Integral returns** (`D0-GLOBAL-RETURN-STERILITY-GOLDEN-FORCING-001`). For an integral unimodular matrix `A` with trace `t` and determinant `d`, the two unit fixed-point counts require `|1+d−t|=|1+d+t|=1` by factoring `A²−I`. At `d=1` the two conditions are incompatible. At `d=−1` they reduce to `|t|=1`.

**Line count** (`D0-STEP-TWO-AND-LINE-COUNT-NOGO-001`). The atomic ladder above has equal increments over at least three levels only for two binary lines. This result concerns that ladder. A third checking line is compatible with the general verification contract.

**What a finite test can decide** (`D0-TRANSITIVE-DEFECT-AND-COLLISION-UNIQUENESS-001`).
1. Over `𝔽₂`, order three is equivalent to transitivity on the three rays. The lifts `A_t=[[0,1],[1,t]]` with `t=1,3` have identical reductions. Their integer first and second return counts are `(|t|,t²)`, hence `(1,1)` and `(3,9)`. [Replay the distinction](../04_CERTIFICATES/vp_transitive_defect_and_collision_uniqueness.py).
2. Collision balance gives `(2d₁−d₂)²+3d₂²=16` and its symmetric counterpart, so each nonnegative coordinate is at most two. The solutions `(0,2),(2,0),(2,2)` all permute the offsets `(−2,0,2)` in `(−d₁,d₁−d₂,d₂)`. Only the last orders them increasingly.
3. *Role cardinality:* The space of complete joint terminal outcomes of `r = 2` binary lines is `\{0, 1\}^2`, with `|\mathrm{Role}| = 2^2 = 4` identically.

**Representation assumptions** (`D0-M1-REPRESENTATION-UNIQUENESS-001`).
1. The torus classification requires a compact connected abelian Lie group of dimension two. Distinct checking lines alone do not give these assumptions.
2. *Defect ray count:* The projective ray count `N_{\mathrm{rays}} = (q^r - 1)/(q - 1) = 3` has the unique non-trivial solution `(q, r) = (2, 2)` across all `q, r \ge 2`.
3. Under the centred balance `Δ²=2ʳ`, integrality requires even `r`. Taking the smallest even `r≥2` gives `r=2`. Without minimality, `r=4, Δ=4` also satisfies this balance.

**What remains to be justified.** Each calculation is reusable at its stated inputs. For a physical application derive the admissible operations, the way the two lines compare retained records and the costs at which they do so. Numerical agreement on the scene cannot supply that derivation.

## 01.23 Using the finite support

Each application adds a representation or a readout to the stated finite data.

### Lorentz interpretation of four roles
A proposed quadratic carrier uses the signature
$$\eta = \operatorname{diag}(+1,-1,-1,-1).$$
- Four labels alone also fit a positive definite form. Selecting this signature requires a physical argument.
- Check `{γ^μ,γ^ν}=2η^{μν}I` on the proposed Clifford representation and identify the actual metric and clock before a Lorentzian application.

### Projective closure of the two-branch defect plane
The active branch, return branch, and their distinguishability gap form the three nonzero rays of the two-dimensional branch-defect plane over $\mathbb{F}_2$.
- **Lean Owner**: `D0.Spectrum.BranchDefectProjectiveGeneration` (`BranchDefectProjectiveGeneration`).
- **Guardrail**: This is the algebraic origin of the core generation index; it is not a graph-spectrum claim and not a mass formula.

### Topological tick-gauge and archive floor projection
The archive tick parameter is fixed as a topological gauge convention: $\eta = 1$.
- **Lean Owners**: `D0.Geometry.ArchiveTickGaugeFixing` (`eta_absorbs_into_response`), `D0.Probability.ArchiveFloorWaterFilling` (`waterFill_preserves_floor`, `waterFill_mass_if_root`), `D0.Cosmology.ArchiveHomogeneousState` (`canonical_archive_density_is_uniform`).
- **Guardrail**: Changing $\eta$ is not a physical readout. Ad hoc localization coefficients do not define the D0 core density and cannot mutate the topological tick-gauge.

### Born readout as finite effect-frame theorem
A finite detector supplies effects, a detector state, raw responses, coarse-grained responses, and product responses before probability is reported.
- **Lean Owner**: `D0.Core.BornFiniteEffects` (`finite_effect_born_readout_unique`, `finite_coarse_born_readout_unique`, `finite_tensor_born_readout_unique`, `finite_power_readout_no_alternative`).
- **Guardrail**: Probability is not a free normalization convention or a downstream passport weight. Under fixed finite response, every admissible readout collapses to the same Born weight.

### Born 4.0 composition to norm-square
The phase-blind quadratic response of a finite phase-quadrature atom.
- **Lean Owner**: `D0.Core.BornQuadraticOrigin` (`phase_blind_quadratic_response_is_norm_sq_scaled`, `unit_phase_blind_quadratic_response_is_norm_sq`).
- **Certificate**: `04_CERTIFICATES/vp_born_quadratic_origin.py` (`PASS_BORN_QUADRATIC_ORIGIN`).
- **Guardrail**: Parallelogram quadratic response and quarter-turn phase blindness select the unit norm-square response before Born normalization.

### Torus shell overlap response (Torus Shell Overlap And Born Readout)
The generation/flavour overlap is a finite phase-blind quadratic response: $O_{ij} = |\langle\text{phase}_i | \text{mixed}_j\rangle|^2$.
- **Lean Owner**: `D0.Matter.GenerationOverlapResponseOrigin` (`torus_shell_noncommutativity_forces_nonpermutation_overlap_source`).
- **Guardrail**: The torus supplies the finite shell carrier and noncommuting selector source; Born readout supplies the normalized quadratic response.

### Fixed detector time ladder
The detector is fixed; the division ladder evolves by $T^n$:
$$\psi_n = T^n \psi_0,\qquad R_n = D^\dagger D(\psi_n),\qquad D_{n+1} = D_n = D.$$
[FixedDetectorTimeLadder](../03_FORMALIZATION/D0/Core/FixedDetectorTimeLadder.lean) uses a fixed detector. Its quadratic response at step `n` is `⟨ψ_n,D†Dψ_n⟩`.

### Cut-and-project quasicrystal operator origin
Aperiodic geometry generated by $\varphi^{-2}$ irrational phase return:
- **Lean Owner**: `D0.Physics.QuasicrystalPhenomenology` (`quasicrystal_phenomenology_operator_origin`, `D0PhiCutProject`, cut-and-project quasicrystal geometry).
- **Certificate**: `04_CERTIFICATES/vp_quasicrystal_phenomenology_operator_origin.py` (`PASS_QUASICRYSTAL_PHENOMENOLOGY_OPERATOR_ORIGIN`).
- **Guardrail**: Generational inflation, archive phason strain, chiral window offset, phason-flip drag, and fractional charge weights are read from a common cut-and-project vacuum support.

## 01.24 Mobius-Witness topological halting

The signed terminal role cycle is

\[
\Omega_8=ABCD\times\{+,-\}.
\]

The witness/basepoint \(\omega_0\) gives the first addressable graph-birth shell

\[
V_9=\Omega_8\sqcup\{\omega_0\}.
\]

Suppose the halt rule reads the witness after the cycle and each symmetry-related contribution enters with equal weight. The resulting orbit average is

\[
E_\Omega = \frac{1}{|G_8|} \sum_{g \in G_8} P_g F_N P_g^\dagger.
\]

Conjugating by any group element permutes the summands. The average therefore commutes with the action. A complex irreducible representation suffices to make it scalar. For reducible representations one must check scalarity separately. Visiting all labels alone does not imply equal weights.

For a physical return, [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) needs the actual step and the active projection on the same history. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md) explains what information can survive the projection.
## Apparatus — sources & open obligations

These notes preserve the source numbering of the earlier arguments. Use the hypotheses in the text and [current registry](../02_REGISTRY/claims.csv) when applying them.

[^b01-1]: forcing: GOLDEN §1.1.0, THE 1.1.0b, BOOK-I-ARCHITECTURE
[^b01-2]: forcing: GOLDEN §1.1.0a, BOOK-I-ARCHITECTURE; ⊥-proof
[^b01-3]: forcing: GOLDEN LEM 1.1.0a.1, BOOK-I-ARCHITECTURE
[^b01-4]: forcing: GOLDEN THE 1.1.0b, BOOK-I-ARCHITECTURE; ⊥-proof, per-component
[^b01-5]: forcing: GOLDEN DEF 1.1.1, BOOK-I-ARCHITECTURE
[^b01-6]: forcing: GOLDEN LEM 1.1.1a, BOOK-I-ARCHITECTURE
[^b01-7]: forcing: GOLDEN §1.1.3, BOOK-I-ARCHITECTURE
[^b01-8]: forcing: GOLDEN LEM 1.1.5.2, BOOK-I-ARCHITECTURE; ⊥-fork
[^b01-9]: forcing: GOLDEN LEM 1.1.6.4, BOOK-I-ARCHITECTURE
[^b01-10]: forcing: GOLDEN LEM 1.1.7.2, BOOK-I-ARCHITECTURE; ⊥-proof
[^b01-11]: forcing: GOLDEN COR 1.1.7.2.B + DEF 1.1.7.E, BOOK-I-ARCHITECTURE
[^b01-12]: forcing: GOLDEN THE 1.1.11.B, BOOK-I-ARCHITECTURE; ⊥-dichotomy
[^b01-13]: forcing: GOLDEN §1.1.11B', BOOK-I-ARCHITECTURE
[^b01-14]: forcing: GOLDEN THE 2.1.3
[^b01-15]: no new parameter; forcing: GOLDEN LEM 2.1.3c
[^b01-16]: forcing: GOLDEN COR 2.1.3d
[^b01-17]: forcing: GOLDEN §2.2
[^b01-18]: forcing: GOLDEN THE 2.2.1
[^b01-19]: forcing: GOLDEN LEM 2.2.2b
[^b01-20]: forcing: GOLDEN LEM 2.2.3
[^b01-21]: open obligation — cert obligation open
[^b01-22]: forcing: GOLDEN THE II.4.APPX5.14.3, BOOK-II-MECHANISM; M1 / DEF-0.2.2 forcing-by-contradiction
[^b01-23]: forcing: GOLDEN LEM 2.2.2b
[^b01-24]: forcing: GOLDEN THE 2.2.1
[^b01-25]: forcing: GOLDEN LEM 2.2.2b
[^b01-26]: forcing: GOLDEN LEM 2.2.3
[^b01-27]: forcing: GOLDEN/DOSSIER I.1, two THE derivations
[^b01-28]: forcing: GOLDEN/v17 §01.5
[^b01-29]: forcing: GOLDEN/PHILOSOPHY §3
[^b01-30]: forcing: GOLDEN THE 17; cert `vp_q8_dedekind_minimality.py`
[^b01-31]: exact, cert `vp_q8_dedekind_minimality.py`; forcing: GOLDEN THE 18
[^b01-32]: forcing: GOLDEN COR 19; algebra carried by cert `vp_q8_dedekind_minimality.py`
[^b01-33]: The fixed-point identity alone supplies no perturbative stability theorem.
[^b01-34]: The identification with a physical rotation remains conditional. See §01.21.
[^b01-35]: forcing: GOLDEN D0-PHILOSOPHY-AND-METHOD §5
[^b01-36]: forcing: GOLDEN D0-PHILOSOPHY-AND-METHOD §5; THE-target
[^b01-37]: forcing: GOLDEN D0-PHILOSOPHY-AND-METHOD §5
[^b01-38]: forcing: GOLDEN/v17 §01.21; cf. 01.21
[^b01-39]: forcing: GOLDEN THE 37, D0-CKM-INTERFACE-ITERATION-REPORT §37
[^b01-40]: forcing: GOLDEN THE 37; M1 / DEF-0.2.2 forcing-by-contradiction — a separate space-vs-time catalog would be an external label, M1-forbidden
[^b01-41]: forcing: GOLDEN THE 36, ITERATION-REPORT §36; cert `vp_xi5_torus_defect.py` — exact ℤ[φ] arithmetic, zero float
[^b01-42]: open obligation — cert obligation open
[^b01-43]: open obligation — cert obligation open
[^b01-44]: open obligation — cert obligation open
[^b01-45]: forcing: GOLDEN THE I.3 / claim `D0-Q8-DEDEKIND-MINIMALITY-001`
[^b01-46]: forcing: GOLDEN THE I.3; claim `D0-SCENE-001`
[^b01-47]: forcing: GOLDEN THE 17.0.1.A "Uniqueness of vacuum connectivity without a catalog"
[^b01-48]: forcing: GOLDEN REM 17.0.1.A.1
[^b01-49]: forcing: transfer D0-THEORY-DOSSIER I.2
[^b01-50]: forcing: transfer D0-CKM-INTERFACE THE-A…COR-E; owner BOOK_01
[^b01-51]: open obligation — cert obligation open
[^b01-52]: forcing: GOLDEN/DOSSIER VII.2
[^b01-53]: forcing: GOLDEN/DOSSIER VI.3
[^b01-54]: forcing: GOLDEN REM 3.11.B.T, BOOK-I-ARCHITECTURE
