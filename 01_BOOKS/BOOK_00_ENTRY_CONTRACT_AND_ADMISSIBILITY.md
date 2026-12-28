# BOOK 00 — Entry Contract and Admissibility Discipline

**What must survive a check?** Suppose an instrument records a bit. A second reader must
be able to decide later whether that bit agrees with a prediction. If both possible
answers leave the same record, comparing with the prediction 0 must give the same verdict
for both. One verdict would be wrong. This is the simplest reason to retain a distinction.

The argument needs two possible answers and a correct comparison. It leaves the memory format open. One bit and a pair consisting of
that bit and a spare zero both work. This difference between a necessary function and a possible implementation runs through the books.

**Standard-language guide.** A record is the state available to a later test. A carrier is the set or space of such states. M1
excludes a compulsory outside list of answers. [Vocabulary](../02_REGISTRY/VOCABULARY.md) explains the terms used in the various models.

| Question | Start here |
|---|---|
| What does the verification contract imply? | [The protocol and its counterexamples](#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) |
| What makes a solution unique? | [Proof by contradiction](#method-forcing-by-contradiction-not-enumeration) and §00.8 |
| Where does a physical model enter? | [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) builds one support. [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) assigns dynamics. |
| What does the GR result cover? | [One admitted family](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations) gives a local Einstein system with two scalar fields. [Test the missing energy equation](#0018-a-worked-test-of-the-gravity-claim) and [check the scope of acceptance](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0513-current-inherited-priority-gates). |

## 00.16 Active entry contract

D0 starts with verification. Its finite model represents successive records by finite projections of a profinite support. Given an orthogonal split into a retained subspace and its complement, and a unitary step, the model defines the positive operator

```text
F_N = P_N U_N^dagger Q_N U_N P_N
```

with `Q_N = I − P_N`. It measures the loss of squared norm from the retained subspace in one step.

The same split supports three different questions.

| Question | Operator | Required input |
|---|---|---|
| How strongly does the detector respond? | `R_N = D_N† D_N` | detector map and normalization |
| How much leaves the retained subspace? | `F_N` | full step and split |
| What amplitude remains? | `U_eff = P_N U_N P_N` | same step and split |

Unitarity gives `U_eff† U_eff + F_N = P_N`. Indeed, insert `P_N + Q_N = I` between the two factors of
`U_N† U_N`. This identity fixes the loss for a given step.
It leaves the choice of step and active projection open.

A detector that measures the lost amplitude can take `D_N = Q_N U_N P_N`. With
another detector, check the equality before identifying its readout with the loss.

A physical use also needs the record that selects the split, the
operations that implement the step and the cost of those operations.

Feedback pressure `β⁻¹ ∂_V log Z_N` additionally requires a specified ensemble and a variable `V`. The three operators alone supply neither.

A finite theorem has its own scope. Translating it to an observable adds a separate obligation. Under the seven conditions of `D0-BRIDGE-COMPRESSION-001` (Book 05 §05.6), a fully specified comparison may be `PASSPORT-CLOSED`. Missing internal results remain `PROOF-TARGET`. A comparison without a fixed object or test stays `INACTIVE-BRIDGE`.

Read [claims](../02_REGISTRY/claims.csv) for release scope and [assumptions](../02_REGISTRY/assumptions.csv) for named inputs. A book heading carries no independent status.

**Testing uniqueness.** Freeze the admission conditions, retained record and observable. On realized records, a unique decoder exists exactly when equal records always give equal answers. One admissible pair with equal records and different answers excludes every decoder, even after further forgetting. [Proof](../03_FORMALIZATION/D0/Extensions/CompletionAdmissibility.lean) (`D0-COMPLETION-ADMISSIBILITY-001`). This does not classify all completions. E1–E5 state their scope separately (`D0-TWO-COMPLETION-NOGO-STRENGTH-001`). Four outputs remain undetermined by the partial functor (`D0-CANONICAL-SELF-READING-FUNCTOR-001`).

**Example.** On K(9,11,13), the pair-orbit count 12 follows from the partition (`D0-RAW-SCENE-GRAPH-001`, `D0-SELF-READING-NO-STIPULATION-001`). The raw construction remains partial (`D0-RAW-CANONICAL-SELF-READING-FUNCTOR-001`).

Five cases illustrate the limits. G gives the Wedderburn decomposition with a grading ambiguity. H admits several towers. L needs a row operator. P1 lacks a common sector. P2 is an external comparison.

`D0-X5-EXTENSION-001` defines five optional contracts. Cite the contracts used, the concrete examples and any proof of their laws. [Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) distinguishes the records from those proofs.

## 00.0 Publication entry status

Use the statement that matches the question.

1. For a record that must support future tests, [VerificationCore](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean) identifies empirical classes by equality of all available future answers.
2. To reuse a result from another theory, [TheoryTransfer](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean)
  requires maps of states, operations and tests that preserve the relevant observations.
3. To apply a transferred theorem to the physical process, establish
  its hypotheses on the same preparation, retained record and clock.

The [review of one GR family](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md) checks step 3 under A–D. A new task needs its own application.
For instance, a code reproducing today's bit may discard the order of yesterday's operations.
If a future test asks about that order, the code already fails step 1.

**How to check an assertion**

Follow the theorem name to its declaration. Read the arguments before the conclusion. For a numerical result inspect the
certificate's inputs, arithmetic and controls. For a comparison identify what was calibrated and what could refute the prediction.

[FinalBridgeIndex](../03_FORMALIZATION/D0/Bridge/FinalBridgeIndex.lean)
collects references across finite geometry, source equations, gauge
covariance, cosmology and calibration. An import or a successful `#check`
confirms availability. Applying the theorem to another carrier takes a proof.

For instance, [phase unfolding](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean) contains
`quasicrystal_order_not_periodic_lattice`. Before using it to describe a detector,
identify the detector's phase and establish the hypotheses on that phase.

Books 01–03 develop the construction. Book 05 explains evidence. Books 04 and 06–09
examine different uses of the construction and the additional inputs they need.

## 00.1 Standard-language protocol

The meaning of an operation depends on its domain. Read these as possible mathematical implementations. State the actual map before using its properties.

```math
\begin{aligned}
\text{archive} &:= \text{traced-out complement / unresolved environment},\\
\text{forgetting} &:= \text{conditional expectation, partial trace, or RG coarse-graining},\\
\text{readout} &:= \text{positive operator-valued instrument outcome},\\
\text{terminal readout} &:= \text{rank-reducing absorbing measurement channel},\\
\text{comparison protocol} &:= \text{external comparison protocol},\\
\text{carrier} &:= \text{representation carrier or compact Lie carrier algebra}.
\end{aligned}
```

The D0 name is the framework identifier. The proof is the support object, the operator, the response functional, the quotient or coupling, and the falsification condition. A reader may ignore the D0 mnemonic and follow the standard object alone.

In the [glossary](../02_REGISTRY/VOCABULARY.md), “forcing” means a reductio against M1. `MECH-LIMIT` marks a mechanism awaiting a limit or external step. `LEM` and `THE` in the proof numbering stand for lemma and theorem.

### The three status layers: CORE / FORMALISM / BRIDGE

Distinguish the internal construction, its mathematical representation and its interpretation in an experiment. One argument may contain all three.

**CORE.** Exhibit the codes, operations and tests used to distinguish outcomes. A use of `D_min` needs a specified class and a rule for comparing descriptions.

**M1+.** A canonical encoding can remove an arbitrary choice of spelling. A finite rule may describe infinitely many objects. Cardinality alone does not decide whether the rule needs an external catalogue. A use of `ℝ` or `i` as mathematical notation and a calibration of `ℏ`, `c` or `G` have different proof obligations.

**FORMALISM.** A Hilbert representation, spectral triple or limiting procedure must preserve the distinctions under study. Name the map, the topology for any limit and the hypotheses of imported theorems.

**BRIDGE.** Specify the observable, units, calibration data and independent test. Record what would falsify this particular translation.

### Finite observers and spectral resolution

A finite graph admits a complete finite basis, including global eigenmodes. An infinite expansion used by a finite observer needs an effective truncation rule and a bound on the resulting error.

Localized packets are one way to control resolution in scale and diffusion time. Their uniqueness does not follow from finite observation. The proposed UV/IR bound still requires a proof.

A constrained Hamiltonian embedding is one possible comparison for active dynamics after auxiliary variables are eliminated. See `D0-CONSTRAINED-HAMILTONIAN-EMBEDDING-PASSPORT-001` for its scope.

The static scene, order obstruction `[J,Y] ≠ 0`, archive delay and semigroup envelope constitute a mechanism (`D0-STATIC-TO-DYNAMICS-OWNER-001`, Book 06 §06.8.S). For status edits see `vp_continuation_no_status_only_diff.py` and the [frontier](../02_REGISTRY/frontier/continuation_frontier.csv).

A named owner is a pointer to check, not evidence that every surrounding prose claim follows. Compare the exact theorem signature, hypotheses and carrier with the statement, and compare certificate inputs and executable checks with the claimed conclusion. The [Lean reference audit](../02_REGISTRY/LEAN_REFERENCE_AUDIT.md) records known mismatches and their current scope.

The [verification protocol](../02_REGISTRY/frontier/verification_protocol.md) describes the evidence needed for promotion, including negative controls (`D0-VERIFIED-CLOSURE-PROTOCOL-001`).

## 00.2 Primitive thesis

Start with a finite detector record. Which later questions must that record answer?

The model in §00.4 uses a weighted binary support. Its ability
to answer a particular question must be demonstrated.

### What question the corpus answers

The question is which features every implementation of a declared verification task must share.

- **M1** excludes a decision that requires a privileged external catalogue. The formal test compares records for every permitted catalogue value.
- **M1+** uses a canonical representative `Can(S)` when the equivalence class and an effective ordering are supplied.

A theory can share this verification structure while having its own state space and dynamical law. Reusing its results requires the interpretation in §00.0.

### Two uses of M1

Ask separately whether the answer depends on a hidden convention and whether an implementation has a minimal description.

- **Operational test.** Vary the catalogue while keeping the records fixed. Does a verdict change?
- **Coding test.** Compare equivalent descriptions under a specified order. Does the canonical representative exist and can it be computed?

Neither test alone gives a transition law. In the golden model, the particular normalization `p + p² = 1` fixes a positive root. The origin of the two weights is a separate question (§00.3).

### Method: forcing-by-contradiction, not enumeration

[M1Forced](../03_FORMALIZATION/D0/Foundation/M1Predicate.lean) requires a witness `a` satisfying a predicate and a proof that every witness equals `a`. Specify the predicate independently of the answer.

- A search can prove a finite result if it covers the whole stated domain. Finding a good candidate in a larger class leaves uniqueness open.
- For a reductio, assume an alternative and show that every such alternative violates a named requirement. See DEF-0.2.2 below.

Check where the assumptions enter.

- Four labels encode the four states of a pair of binary registers. Distinct witnesses alone need not form a pair of binary registers.
- The minimal nonabelian Hamiltonian group example uses the normality requirement on subgroups. Justify that requirement before invoking the classification.
- Torus loops commute in the fundamental group. A test sensitive to order needs additional structure.
- The ladder 9, 11, 13 uses a specified inventory, centre and step. §00.3d records the arithmetic.

For each claim, ask which test would fail under an alternative and whether the alternatives considered exhaust the declared class.

### The Finite Holographic Self-Reading Principle

The following proposal adds structure to the verification contract.

> Model a finite readout by a symplectic pair across a retained/archive split. Require the comparison to be executable on the system's own records.

Each use has a separate hypothesis.

1. **Quadratic response.** In two real dimensions quarter-turn invariance (`QuarterTurnInvariant`) fixes the normalized quadratic in §00.15. Area preservation alone fails the test in `BornAreaPreservationNoGo` (`D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001`).
2. **Fusion.** For the rule `τ ⊗ τ = 1 ⊕ τ` the positive dimension satisfies `d² = 1 + d`. The rule itself and the application of an index theorem require justification.
3. **Symplectic extensions.** Adding conjugate pairs explains increments of two in this construction. It leaves the starting size and the number of zones to be justified.
4. **Rank.** The specified scene adjacency has rank 3 and nullity 30. Identification with physical space or an action scale requires a map. See Book 03 §03.18 for `Λ_act = 38`.

The fusion object above is non-invertible. To infer irreversible evolution one must identify a physical time step and the records it loses.

### Carried objects and the feedback layer

The toral model uses an integer automorphism T. Its return counts and traces are inputs to comparisons with other sectors.
Observable sectors are represented by standard finite objects over this support: positive measurement outcomes, defect classes, holonomies, domain-wall operators, K0 gap labels and boundary-capacity saturation.  When a finite sector is split into retained and traced-out parts, the downstream closed-vacuum feedback layer may form the derived return-defect operator

```math
F_N=P_NU_N^\dagger Q_NU_NP_N,\qquad Q_N=I-P_N.
```

For `D_N` a detector, `D_N† D_N` determines its response. The compressed step `P_N U_N P_N` evolves retained amplitudes. See §00.16 for the identity relating compression to `F_N`.

`D0.Dynamics.InternalFeedbackResolvent` studies feedback on the full carrier. The condition `external_mirror_model_forbidden` excludes an outside mirror. Actual return to the retained sector needs dynamics.

`D0.Bridge.InterpretationSpine.InterpretationPackage` records physical interpretations separately.
## 00.3 Admissible measurement skeleton

One model of a scale comparison uses `Q₀ > 0` and a fixed ratio `x > 1`. Write `Δ_x` for the declared test distinguishing scales.

```math
\mathfrak C_x=(\mathcal S_x,\rho_x,\Delta_x),
\qquad
\mathcal S_x=\{Q_0x^k:k\in\mathbb Z\},
\qquad
\rho_x(Q_k)=Q_{k+1}=xQ_k.
```

A detector can compare two registered scales once the rule for moving between them is specified.

```math
\boxed{
Q_{k+j}=x^j Q_k.
}
```

In the model of Book 01 §01.6 the direct channel has weight `p` and the two-step return has multiplicative weight `p²`. If these exhaust the normalized response, then

```math
p+p^2=1.
```

Thus

```math
p=\frac{\sqrt5-1}{2}=\varphi^{-1},
\qquad
x=\frac1p=\varphi,
\qquad
\varphi^2=\varphi+1.
```

[Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split) recovers these weights without specifying a return length. [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-precisely-must-the-two-probabilities-be-known) treats finite precision. [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-fresh-letters-reconstruct) gives the minimum work for a fair choice with no fixed deadline. Its [channel comparison](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#when-can-the-same-processor-meet-a-deadline) separates a finite number of states from a fixed work limit. The corresponding half-difference is

```math
\delta_0=\frac{\varphi^{-1}-\varphi^{-2}}{2}=\frac{\sqrt5-2}{2}.
```

Positive-root uniqueness uses the stated equation. Applying this price to a physical comparison requires its actual operations and normalization.

### 00.3a Exact verification forces orthogonal registration supports

For density operators $\tau_x$ suppose one two-input effect $0\le C\le I$ reports inequality without error on independently prepared pairs. For $x\ne y$ the expectation of $C$ on $\tau_x\otimes\tau_x$ is zero, as is that of $I-C$ on $\tau_y\otimes\tau_x$. Positivity places their supports in the zero and unit eigenspaces of $C$. Taking the same nonzero vector from the second factor gives (`D0-VERIFIABLE-REGISTRATION-ORTHOGONALITY-001`)
$$
\operatorname{supp}(\tau_x) \perp \operatorname{supp}(\tau_y)\qquad\text{for all }x \ne y.
$$
Counting memory needs other inputs. One construction omitting the middle sector counts $2\cdot8+12+2=30$ dimensions. A coherent channel with one copy of each archive counts $1+8+10+12=31$ ([Book 02 §02.34c](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234c-covariant-active-archive-channels-memory-dimension-31-and-degree-preservation)). Orthogonality alone gives neither minimum.

### 00.3b Symmetrizing the golden source: exact price and parity uniqueness

Take $N\ge1$ independent letters $A,B$ of weights $p=\varphi^{-1}$ and $q=p^2$. Among deterministic bits $f$ of the whole word, parity of the number of $A$'s and its complement attain (`D0-GOLDEN-READOUT-SYMMETRIZATION-COST-001`)
$$
\varepsilon_N^* = \min_f \left|\Pr(f = 1) - \frac{1}{2}\right| = \frac{1}{2}\varphi^{-3N}.
$$
Write $z=\sum_w(-1)^{f(w)}P(w)=1-2\Pr(f=1)$. In $\mathbb Z[p]$, $z\equiv1\bmod 2$, so its integer norm is odd. Under conjugation $p\mapsto-\varphi$ we have $|z'|\le(\varphi+\varphi^2)^N=\varphi^{3N}$. Thus $|z|\ge1/|z'|\ge\varphi^{-3N}$. Equality requires all conjugate summands to share a sign, forcing parity up to inversion. It works since $p-q=p^3$, giving $\varepsilon_1^*=\delta_0$. This proof assumes a fixed word length and no auxiliary randomness.

### 00.3c Operational independence defect on finite preparation records

For a finite pair $(A,B)$ with law $p$ and marginals $u,v$, compare equalities in independent copies of the pair (`D0-PREPARATION-INDEPENDENCE-DEFECT-001`). Define
$$
J = \Pr[A_1 = A_2, B_1 = B_2],\quad M = \Pr[A_1 = A_2, B_1 = B_3],\quad K = \Pr[A_1 = A_2, B_3 = B_4],
$$
Expanding gives a defect measurable from these event probabilities,
$$
\Delta = J - 2M + K = \sum_{a,b} (p_{ab} - u_a v_b)^2 \ge 0,
$$
which vanishes exactly for $p=u\otimes v$. Four copies define an event. Determining its probability requires repeated trials or a law. For independent unbiased estimates of the two nonzero marginal coincidence probabilities, second moments multiply. Their product estimates the joint coincidence probability with relative mean squared error $\rho$ satisfying $1+\rho_{A\otimes B}=(1+\rho_A)(1+\rho_B)$.

## 00.3d External-input ledger after the two-channel origin

Keep three steps separate. The toral return calculation (`D0-TORAL-ORIGIN-OF-QT-NONCIRCULAR-001`, `D0-TORAL-ORIGIN-OF-P2-001`) and binary inventory (`D0-TYPED-LADDER-CENTERING-FORCES-Q2R2-001`, `D0-TYPED-INVENTORY-ORIGIN-OF-QT-001`) agree on four roles, step 2, eight signed roles, centre 11 and modulus 44 (`D0-TWO-CHANNEL-SCENE-WELD-001`). The resulting zone sizes give `P₂ = (9² + 11² + 13²)/33² = 371/1089`.

For `T ∈ GL₂(ℤ)`, unit first and second return counts give determinant −1 and absolute trace 1 (`D0-GLOBAL-RETURN-STERILITY-GOLDEN-FORCING-001`). Transitivity modulo two alone tests parity, so it cannot replace the integer counts (`D0-TRANSITIVE-DEFECT-AND-COLLISION-UNIQUENESS-001`). Requiring capacity at least nine and choosing the first qualifying return gives 11 (`D0-M1-MINIMALITY-THRESHOLD-FORCING-001`). The constant-step and representation tests use their own hypotheses (`D0-STEP-TWO-AND-LINE-COUNT-NOGO-001`, `D0-M1-REPRESENTATION-UNIQUENESS-001`, `D0-THREE-ZONES-SEED-ORBIT-IDENTIFICATION-001`). A physical application must supply those hypotheses.

## 00.3e Popperian bootstrap: falsifiability forces the functional tuple

The [formal comparison](../03_FORMALIZATION/D0/Foundation/PopperianBootstrap.lean) specifies exactly what counts as a refuting test in this argument.

In `D0-POPPERIAN-BOOTSTRAP-001`, `KillingTest P` has four inputs.
1. Two distinct states can represent prediction and violation.
2. Two distinct observation lines are available.
3. The catalogue type is inhabited. A single dummy value suffices.
4. For every line and catalogue, comparison of recorded states returns precisely their inequality bit.

From these inputs the Lean file proves the following.
- `killingTest_iff_contract` translates between two formulations of the same requirements.
- `killingTest_forces_functional_tuple` gives the functional roles. In particular the record is injective and the verdict is catalogue invariant.
- `no_killingTest_single_line` uses the two-line requirement. Distinct line labels alone give no causal independence theorem.
- `alternative_burden` applies within this definition. `killing_test_does_not_fix_line_card` and `killing_test_does_not_fix_record_card` exhibit different implementations.

[EndogenousActionQuantum](../03_FORMALIZATION/D0/Foundation/EndogenousActionQuantum.lean) (`D0-ENDOGENOUS-ACTION-QUANTUM-001`) adds `ActionProtocol`.
- `endogenous_action_quantum_minimal` uses the unit floor in `action_nontrivial`. Every cost profile above it is allowed, with arbitrary nonnegative excess on each ordered pair of distinct states.
- `subquantum_collapse` says a threshold detector returns false for `0 < s < 1`. It does not identify the underlying transition with the identity.
- `relative_action_scale_invariant` preserves ratios under common positive rescaling. It leaves the return price open. Even two agreeing lines can admit a forward cost of 2 and a least return cost of 4 with all closed bills unchanged. See [the counterexample](../90_ARCHIVE/d0_strategy_2026_12_21/D0PaidReturn.lean#L95-L120) and Book 03 §03.3.0a.

**Closing the excess-cost freedom under M1 survival normalization.** The `(2, 4)` excess above survives only when `ActionProtocol` checks closed-loop bills without enforcing exhaustive survival normalization on open branch cuts. Requiring (i) additive operational cost $C(\gamma_1\gamma_2)=C(\gamma_1)+C(\gamma_2)$ with unit floor $c_1>0$, (ii) multiplicative survival $w(s+t)=w(s)w(t)>0$ with exhaustive branch normalization $w(c_1)+w(c_2)=1$, and (iii) M1 two-use return additivity ($c_2=2c_1$, invariant under `TheoryTransfer.Interpretation`) uniquely fixes the dimensionless cost ratio and base up to a single universal action quantum $\hbar_{\rm D0}:=c_1>0$: $c_1=\hbar_{\rm D0}$, $c_2=2\hbar_{\rm D0}$, $w(\gamma)=\varphi^{-C(\gamma)/\hbar_{\rm D0}}$ (checked with exact $\mathbb Q(\varphi)$ unit partitions through cut depth 8 and negative controls rejecting `(2, 4)` at base $\varphi$ with $p^2+p^4=7-4\varphi\ne 1$ and all 34 non-$(1,2)$ integer pairs in [vp_track3_endogenous_action_unification.py](../04_CERTIFICATES/vp_track3_endogenous_action_unification.py)). See [Book 03 §03.3.0a](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0330a-action-is-assembly-cost-not-an-imported-functional) for the unified derivation linking this cost law to the history score $S(\gamma)$, coherent phase interference, and the feedback-heat functional $\mathcal B_N=H+J$.

## 00.4 Condensed/profinite placement

The binary model uses a product measure on infinite records. A finite test reads a finite projection.

```math
S_{D0}=\{A,B\}^{\mathbb N},
\qquad
S_{D0}^\varphi=(S_{D0},\mu_\varphi),
\qquad
\mu(A)=\varphi^{-1},\quad \mu(B)=\varphi^{-2}.
```

The ambient condensed test functor

```math
\underline X(S)=\operatorname{Hom}_{Top}(S,X)
```

A continuous map need not be an available physical operation. The model restricts to finite readouts with the following additional conditions.

```math
\boxed{
\underline M^{D0}(S_{D0}^\varphi)\subset \underline M(S_{D0})
}
```

Require finite factorization, φ self-return, quadratic response, a single scale section, stationarity, an archive/active split and a way to test the prediction. To obtain a subfunctor, check stability under the specified changes of test space.

These are restrictions of the model. A claim of physical necessity requires a separate argument for each restriction.

## 00.4a D0 vacuum as condensed φ-quasicrystalline tiling hull

The tiling interpretation requires a geometric realization of the weighted record space.

A proposed cut-and-project map must specify the window and prove which observations
it preserves. A smooth spacetime limit requires additional convergence estimates.

Neither a bare binary sequence nor its probability measure supplies that map.

## 00.5 Terminal alphabet and scene orientation

In this grammar four roles label four operations. These labels are distinct from the two source letters in §00.4.

| Role | Function in the detector grammar |
|---|---|
| A | unit normalization |
| B | conjugate-root coupling |
| C | active-branch recursion |
| D | archive/conjugate-branch recursion |

Together with the sign/conjugate branch they form

```math
ABCD\times\{+,-\}\Rightarrow\Omega_8.
```

Adding a separate address witness gives

```math
\Omega_8\sqcup\{\omega_0\}\simeq V_9,
```

and the finite scene is oriented by the odd addressed runtime ladder

```math
V_9\rightarrow V_{11}\rightarrow V_{13},
\qquad
K(9,11,13).
```

The arrows denote increasing capacities. They do not define dynamics. Book 01 builds the scene and Book 02 studies its invariants.

## 00.6 The scientific reading order

For the direct route to gravity, read 00 → 01 → 02 → 03 → 06 → 07. Use 05 to check evidence at each step. The full reading order is

```text
00 entry contract
01 condensed finite support and graph birth
02 mathematical proof spine and invariant calculus
03 finite action operators and scene dynamics
04 spectrum, matter and finite selector theory
05 certificate discipline and negative controls
06 evolution, forgetting and time
07 gravity, finite geometry and Einstein macro-interface
08 cosmology and survey transfer, 09 gravitational waves and interferometry
```

Books 04, 08 and 09 develop additional applications. A comparison there cannot justify an input used earlier.

### 00.6A The scope of the coding argument

M1 is the admission rule for catalogue-independent verification. It is useful to ask whether that rule has a description-length interpretation.

A real parameter can have a finite description. A finite rational approximation can also be supplied as data. Neither operation automatically provides an oracle for arbitrary halting problems. Ask which bits a particular test needs and how the process obtains them.

In a fixed coding language compare the descriptions of a rule and a rule with auxiliary data. A shorter description may take more steps to execute. The cost of describing a rule, the memory used to keep its output and the physical price of carrying it out require separate accounts.

Even a unique shortest description within a coding convention leaves the dynamical law open. See [ProspectiveExecution](../03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean) for the explicit optimality assumption.

## 00.7 Relation to established physics

The following arrows are proposed directions of interpretation. Each needs its own map and hypotheses.

```math
D0\overset{\mathcal D_Q}{\longrightarrow}QM/QFT\overset{\mathcal D_C}{\longrightarrow}classical/GR/cosmology.
```

A Standard-Model comparison uses a typed dressing functor, not a hidden fit:

```math
\mathfrak D_{SM}^{D0}(\tau)[O]
=
\mathcal P_{phase}(\tau)
\mathcal R_{SM}(s_K(\tau);\Lambda_{act})[O]
\mathcal P_{name}.
```

The functor may apply ordinary radiative, renormalization and naming conventions.  It may not change the D0 support operator, choose a post-hoc permutation, or introduce a second mass/action scale.

## 00.8 Proof ownership and promotion discipline

D0 separates proof, calculation and comparison.  A certificate can verify arithmetic, finite matrices, dependency graphs and tolerances.  It does not by itself prove uniqueness of the selected expression.

```math
\text{proof of selection}\ne\text{certificate of calculation}.
```

### The admissible proof protocol

To claim necessity, construct an admissible witness and exclude alternatives within the declared class. Direct construction, exact classification and proof by contradiction can all contribute.

The following reductio is useful when an alternative would require an externally supplied choice. Demonstrate where the choice enters a real comparison.

### DEF-0.2.2 — forcing-by-contradiction via exogenous parameterization

To prove a statement `X` by this route, first check that the class is inhabited and that its constraints do not already stipulate `X`.

```text
(i)   assume not-X;
(ii)  for every such alternative, identify a required datum theta
      unavailable from the admitted preparation, rules and operations;
(iii) show which test or reproducible operation needs theta;
(iv)  rule out a change of representation or a permitted internal source
      for theta, so the remaining obligation contradicts M1;
(v)   so not-X is impossible and X is forced.  []
```

This procedure tests necessity relative to the inputs. A failed attempt to construct an alternative supplies no general exclusion.

**Standard-language note.** This is ordinary proof by contradiction. M1 supplies the constraint. The term “forcing” here has no set-theoretic meaning.

If an extra degree of freedom is invisible today, test its effect on future readings and on the full price before discarding it.

### THE-0.4.5 — the minimality / canonicity template

For a minimality claim, fix the task, alternatives, cost and conditions for a tie.

```text
(A) assume an equivalent description of smaller complexity, or of other structure;
(B) show it either violates M1 (introduces an obligatory selection super-structure / catalog)
    or contradicts the canonization rule (DEF 0.5.x ordering, owner GOLDEN §0.5);
(C) conclude the chosen description is minimal-canonical.
```

Existence, optimality and uniqueness are distinct. If only the observable result must be unique, prove equivalence of all minimizers on the required tests. To claim physical selection, also show that the actual process attains the bound.

### From a finite result to a physical test

1. Specify the support, operator and allowed comparisons.
2. Prove the stationarity or trace statement under these conditions.
3. Check the same operator on a reproducible example and a control that should fail.
4. Give the map from the mathematical output to the measured quantity.
5. State which observation would count against that map.

A finite computation can establish uniqueness on an exhaustively covered finite class. The argument that this is the correct class belongs in the proof.

The [registry](../02_REGISTRY/claims.csv) and [historical labels](../02_REGISTRY/aliases.csv) resolve the following references.

| Reference | Meaning here |
|---|---|
| `D0-FOUND-001` | Unique positive root of the quadratic in §00.3 |
| `D0-SCENE-001` | Counts of vertices, edges and triangles of the given scene |
| `D0-FOUND-002` | Historical label for record splitting |
| `D0-FOUND-003` | Historical label for measurement scales |
| `D0-SCENE-002` | Historical label for scene selection |
| `D0-META-001` | Historical editorial check |
| `D0-PROOF-PROTOCOL` | Method described above |
| `D0-FORCING-SCHEMA` | DEF-0.2.2 and THE-0.4.5 |
## 00.9 Anti-numerology firewall

Fix the expression class and selection rule before comparison. Check the size of the set of winners.

```math
\#\operatorname{argmin}_{x\in\mathcal A} S_{\rm gate}(x)=1\quad\text{is a claim to prove.}
```

The hostile-reading question is mandatory:

```math
\text{Could a different admissible finite expression hit the same benchmark?}
```

If so, show which independent criterion separates the candidates or report the ambiguity. If no rival was found, state the scope of the search.

### The law the firewall enforces: M1

The question is whether reproducing the result requires an unaccounted choice.

**Exogenous parameter — the thing M1 forbids.** An *exogenous parameter* (background dependence) is required-but-underivable structure — a constant table, an exception list, an external label, an index-scheme, a choice rule — satisfying all three clauses at once:

1. it is **not derived** inside the corpus (does not follow from the axioms);
2. it **affects the result** or the statement of the laws;
3. it is **not an inevitable part of the distinguishability protocol**.

A mass table is external input if a purported prediction has to read the mass from it. The same table can serve as a test after the prediction has been frozen.

**M1.** No mandatory external catalogue may determine the verdict.

```math
\operatorname{compare}(l,c,Rx,Ry)=\operatorname{compare}(l,c',Rx,Ry).
```

In §00.3e this follows by equating both sides to the inequality bit. The two-line premise enters separately. A whole class of tests can satisfy this equation. Uniqueness needs an independent constraint.

**Changing descriptions.** Suppose a map $F$ preserves and reflects admission of candidate answers, and only $a$ passes in the source. Then $F(a)$ is the unique target answer [exactly when](../03_FORMALIZATION/D0/Foundation/M1Universality.lean#L65-L104) every admitted target answer lies in the image. Conversely, given target uniqueness at $F(a)$, source uniqueness requires exactly $F^{-1}(F(a))=\{a\}$. A second accepted target outside the image or two sources with the same image defeat the respective inferences. For inhabited classes of implementations, apply the coverage test to actual readouts. Whether a datum is compulsory and affects a reading must still be checked (`D0-M1-UNIVERSALITY-001`).

**Description length.** Shared information and coding overhead prevent an exact general rule $K(T,\theta)=K(T)+K(\theta\mid T)$. **External inputs.** [Masanes and Müller](https://arxiv.org/abs/1004.1483) use five physical requirements. Finite capacity alone gives no such reconstruction (`D0-M1-INFO-RECONSTRUCTION-001`, `ASSUMP-M1-INFO-RECONSTRUCTION`). Testing a real quantum model also requires its composition rule (`D0-COMPLEX-QM-FORCING-001`, `ASSUMP-COMPLEX-QM`). [Book 02 §02.28](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0228-bornepr-assumption-split) compares two rules.

**Test an added structure `K` on the full set of admitted futures.**

- If a test can distinguish it, identify the source of the new information.
- If all tests agree, it is observationally redundant for this protocol. Its implementation may still change clock or work.

For example, ignore the spare zero in the opening example. The comparison still works. If writing the zero costs one more tick, deleting it changes the clock. A comparison of physical prices must retain this difference.

A prospective choice compares alternatives from the same initial preparation and task. It may allow different finishing times.

Replacing an already retained history has a different requirement. The replacement must preserve every distinction the task still makes readable, including elapsed time when it can be queried.

The criterion for dropping a register is thus relative to the task. A lossless description for one question may fail for a later question.

**M1+ and canonical forms.** For a nonempty class of finite strings over a finite ordered alphabet, length followed by lexicographic order gives a least element. To compute it, supply a decision procedure or an effective normal form. A proof using only the quotient may avoid choosing representatives entirely.

### The science/numerology boundary is instrumental, not aesthetic

The positive root calculation in §00.3 is exact. Using the same number in an unrelated observable still needs an independent argument.

- **Example.** `710/113 = 2·355/113` approximates `2π`. The decompositions `710 = 2·D_Σ·(2|V|+D_Σ)` and `113 = (|ABCD|+1)·d₁₃+|V₁₃|` only help if the grammar and selection criterion were fixed before comparison. See `D0-EW-WINDOW-FORCING-001` and Book 05 §05.8.R.
- **Test.** Record alternatives, fitted quantities and independent measurements. Count shared inputs only once.

**Expected accidental matches.** With a predeclared grammar and approximately constant local density of candidates, a first estimate is

```math
E[\text{accidental}] \simeq (\text{local density})\times 2\,|\text{miss}|.
```

State the null model and account for searches over multiple families. Correlated CKM quantities, for example, need a joint test. The estimate alone gives no significance level.

Two rejected arguments illustrate the procedure.

- `sin² θ₁₂ = 9/40` lacked an independently justified denominator in the proposed construction.
- `|λ₃|/|λ₂| ≈ 2/φ` had a reported 0.15% discrepancy in a dense family of alternatives.

A useful certificate includes a test that can fail on a relevant input.

### Rejected forcing-links — the external-theorem audit (kept as calibration)

The external results cited in the books have narrower conclusions than some proposed
applications. A failed identification can often be seen before running a numerical check.

**Dimension.** The rank of the Leech lattice is 24. The kernel of the scene adjacency matrix has
dimension 30. A construction involving the lattice
in Book 02 §02.18 does not identify these spaces.

**Symmetry.** Triality permutes the three eight-dimensional
representations `V, Δ₊, Δ₋`. Identifying them with three
fermion families would require maps of representations and
observables. A shared count does not give those maps.

**Compactness.** The value `3/8` in `D0-COMPACTNESS-DEF-FORCING-001`
uses the proposed ratio of rank to signed roles. It cannot
be attributed to the Weinberg–Witten theorem. It takes a separate
argument to transfer an internal ratio to a physical threshold.

**Substitution systems.** Use the two-letter spectral result only in its stated class. An
application to a larger alphabet must provide a theorem applicable to the actual substitution.

**Integrability.** A theorem that associates leaves
with an involutive distribution still requires
a specified distribution satisfying the hypotheses. It does not prescribe the golden foliation.

For each proposed transfer write down the two objects,
the operation on each and the equality to check. A
failure of the equality rules out that map. If no map
is known, leave that particular application open.

Book 05 §05.8.R explains how to report the missing hypothesis. Book 02 supplies examples
of invariants that admit several representations with identical numerical readouts.

Book 01 owns the detector weights, role alphabet and finite support. Book 03 defines the action section.
## 00.9a Gap-label firewall

A spectral number is admissible only if it is owned by:

1. a frozen finite operator;
2. a tiling-hull carrier;
3. a K-theory / K0 Gap Label or explicit spectral certificate;
4. an optional external passport.

K-theory and Gap Labeling cannot tune an operator after comparison.
They label spectra of frozen operators.

## 00.10 Benchmark closure table

The entries below reproduce model outputs and proposed comparisons. The input column describes the proposed protocol. It does not certify independence, current observational agreement or full pipeline replay.

| Object | D0 status | Readout/observable-transfer role | External comparison role | Used as input? |
|---|---|---:|---|---|
| electron full cycle | section dictionary | `Λ_act=38 m_e c^2` | SI unit section | yes, section only |
| neutron lifetime | proposed single-section transfer | `877.8706191589381 s` | bottle/beam lifetime | no |
| `M_Z` | bare EW radial readout | `91180.882562 MeV` | pole/RG dressing | no |
| `M_W` | bare EW ratio readout | `80359.420522 MeV` | pole/RG dressing | no |
| `m_μ/m_e` | lepton generation readout | `206.769987111730` | PDG mass comparison | no |
| scalar amplitude | survey comparison protocol | `2.0553825512209827×10^-9` | CLASS/CAMB likelihood | no |
| Newton coupling | Planck-shadow bridge | `G_N^{D0}` | CODATA stress test | no |
| Born probabilities | calibrated quadratic response | finite trace ratio | QM/QFT comparison | no |

## 00.11 Spectrum before transfer

A static coefficient alone rarely supplies a prediction. Even for a fixed finite operator, the trace over all modes and the trace over a selected band answer different questions.

For example, a zero eigenvalue contributes one to the heat trace and nothing to the weighted energy numerator. Removing this mode changes the normalized mean. If the detector sees only positive modes, justify that selection before comparing means.

| Step | What to fix |
|---|---|
| Coefficient | Give its definition, units and assumptions. |
| Spectrum | Name the operator, support, multiplicities and zero modes. |
| Window | Derive the weights from the proposed $S_{DE}$, heat trace, memory response or finite return. |
| Transfer | Give the map to the observed quantity, including its calibration. |
| Test | Reserve independent data and specify the negative controls. |

A successful comparison tests the composition under those inputs.
It cannot identify which intermediate choice was necessary.
If a coefficient was chosen from the same data,
report it as a fit.

For the BAO/S_DE example see [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md). Separate the finite window from the survey likelihood.

## 00.12 Bridge austerity

All external bridges are typed.  The following are downstream applications of finite readout, not new foundations:

- Standard Model and QFT: dressing and operator-comparison languages after finite support and response are fixed.
- The [gravity application](../02_REGISTRY/gr_assembly/reviews/one-history-gr-composition.md) carries one paid history through the joint equations and both directions of the refinement limit.
- F-theory/carrier geometry: tested carrier application, not the source of D0.
- Cosmology: survey readout of archive pressure and finite-window transfer.
- Collider physics: transition probability, area section, luminosity/PDF/cuts/detector pipeline.

No bridge may introduce a hidden second anchor, a target-table fit, a new free forgetting map, or a post-hoc naming permutation.

## 00.13 Constructive formalization and EFT-matching discipline

D0 uses finite and profinite constructions as the normative layer of the theory.  Physical claims are not allowed to depend on an uncomputable continuum object, on an unrestricted choice principle, or on a hidden infinite regulator.  The continuum language used by established physics is therefore treated as a comparison and evolution language, not as the primitive source of a D0 invariant.

The constructive hierarchy is:

```text
proof object
> finite/profinite construction
> executable certificate
> external numerical comparison protocol
```

A proof object owns the theorem.  A certificate evaluates a finite invariant or a finite operator identity.  A comparison protocol compares the resulting invariant with an external convention, experiment, table or renormalization scheme.  This separation is part of the anti-numerology firewall: a floating-point comparison cannot replace a proof object, and a proof object cannot be demoted into a fit.

### CORE and BRIDGE: the admissibility split is forced, not a style choice

Apply the distinction in §00.1 to the assumptions and to the conclusion separately.

**CORE.**  A CORE statement is derivable *only* from the axioms and constructions of the corpus inside the internal algebra — typically `\mathbb Q(\varphi)` (the field BOOK_01 forces from `p+p^2=1`; see BOOK_01 §01.6) and the finite combinatorial objects of the scene `K(9,11,13)` — with no appeal to external numerical constants and no hand-chosen SI scale.  A CORE statement must be:

1. **finite/constructive** — it is an explicit construction, not an existence claim resting on choice or a continuum limit;
2. **representation-invariant** — invariant under any computable bijective re-encoding `f` of codes that preserves meaning-equivalence and the distinguishability bit `\Delta`; changing alphabet/encoding moves only the carrier, never the `{0,1}` content;
3. **checked at the claimed precision**. For exact agreement prove equality. For an error budget such as `ε²` state the norm, normalization and justification for that budget.

When using canonical forms, also verify that recoding commutes with the operations in the claim. A least string alone does not supply this property.

**BRIDGE.**  A BRIDGE statement is the *packaging* of a CORE invariant into a standard observable (SI units, PDG parameters, cosmological `\Omega`, spectra, `H(z)`, and so on).  A BRIDGE statement is admissible only if it carries both:

1. **an explicit translation/calibration protocol** — what is fixed as the scale, which data are used only to set the convention, and which data remain a genuine test rather than an input;
2. **an independent falsification criterion** — a stated observation that refutes *this specific* BRIDGE variant, written so the translation cannot be silently re-tuned after the fact.

A bridge without its calibration and falsification conditions remains open.

### Proof-assistant target

A Lean declaration determines the scope of its conclusion through its type. Inspect explicit and implicit hypotheses, including the fields of each structure. The books also contain arguments and proposals outside the formal library.

### The QFT/EFT bridge is one instance of the BRIDGE layer

For example, an effective field theory may carry a bare quantity to an experimental convention.

```math
O_{\mathrm{D0}}^{\mathrm{bare}}
\;\xrightarrow{\;\mathfrak D_{\mathrm{SM}}^{D0}(\mathsf S,\mu,\Lambda_{\mathrm{act}})\;}\;
O_{\mathrm{SM}}^{\mathsf S}(\mu),
```

Specify the scheme `𝕊`, comparison scale `μ` and action section `Λ_act`. Establish the match for the chosen sector. Record the discrepancy that would refute the comparison.

Reuse the [vocabulary](../02_REGISTRY/VOCABULARY.md) when translating to another sector.
## 00.14 Rosetta stone for standard physics language

D0 uses finite-registration terminology because its primitive object is a finite detector record rather than a continuum Lagrangian.  For external communication these terms must always be translated into standard mathematical and physical language before a result is presented as a bridge claim.

| D0 term | Standard mathematical/physical reading | Status warning |
|---|---|---|
| condensed/profinite support | inverse system of finite test spaces; finite quotients of a profinite object | not a smooth spacetime primitive |
| D0-admissible subfunctor | finite-factorizing observable functor with response, halt and projection compatibility | not all continuous maps are physical observables |
| archive complement | traced-out / unresolved / quotient sector of a finite measurement | not a hidden matter sector by default |
| forgetting map | finite quotient, partial trace, decoherence map, or Wilsonian coarse-graining depending on sector | the sector must declare which one is used |
| terminal-destructive readout | inelastic/projection-like terminal response; a positive trace of a finite operator | not a reusable numerical correction |
| archive pressure | boundary/complement response entering a finite window or survey transfer | not a primitive dark fluid unless a separate operator is declared |
| dressing functor | EFT/RG/scheme-dependent comparison map from a bare D0 object to an external observable | cannot introduce new fields, scales or fitted exponents |
| comparison protocol | typed comparison with an external table, covariance, experiment or survey | not identical to a core theorem |
| forcing | contradiction with M1 within a stated class | check that the class is justified |
| M1 | independence from an obligatory catalogue | give the records and test |
| `MECH-LIMIT` | established mechanism with a remaining limit | name the missing estimate |
| `THE` | theorem | inspect its hypotheses |

For comparison with another theory, specify the carrier, observable and units on both sides.

## 00.14a Theory-improvement rule: no decorative layer

An improvement resolves a concrete ambiguity. For a finite selector, identify its candidate set and explain how a tie is excluded. In Book 04, uniqueness of a CKM matrix at a fixed origin leaves the origin to be selected. In Book 07, a spin-2 quotient leaves the nonlinear dynamics to be derived.

**Which part of a payment can be checked?** Compare two represented states in the same experiment with the same tests. Three questions require different evidence.

| Question | What suffices | What remains free |
|---|---|---|
| Did the state change? | A finite continuation and test with different answers. Under `ActionProtocol` this is equivalent to [positive cost](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidExistence.lean#L16-L32) between the represented states. | The amount above the unit floor. |
| Where do two bills differ? | With one tariff and readable ordered endpoints, a changed bill implies a changed endpoint at [one of the two positions](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidTrace.lean#L44-L60). | An unknown tariff. |
| Did a continuation disappear? | An executable word with a [finite stopping point](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidFutures.lean#L29-L41) loses at least one continuation after its first execution. | Positive cost alone allows all commands to remain executable. |

**A total does not determine the first payment.** Keep three distinct represented states $x,y,z$ and the same archive of $x\to y\to z$. One symmetric tariff charges 2 then 1. Another charges 1 then 2. Both respect the unit floor and give the same total 3. A decoder using only the archive and this total must give the same answer in both cases and hence fails for one. See [no_tariff_free_decoder](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidTrace.lean#L61-L82).

A way to measure an integer balance $B$ is to ask whether at least $k$ common units remain. Success at $k=B$ and failure at $k=B+1$ fix the threshold.
For a comparison of two runs this requires the same unit, an actual stock and access to the two tests at each relevant time. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0619-integrated-causal-information-invariants) explains why the extra tests matter.

## 00.15 Assertion discipline

Cite a result at the strongest scope for which the evidence supplies all the hypotheses. A measurement adds calibration, data provenance and an independent test.

**Example.** Quarter-turn invariance of $a x^2 + bxy + c y^2$ gives $a=c$ and $b=0$ by coefficient comparison.
Unit calibration fixes the remaining scalar. Probabilities then require normalization by a positive total.

**Application to the price of a history.** A change of represented state can be detected by some allowed test.
There is no guarantee that the test is already in the retained record, that performing it preserves interference,
or that the work is proportional to the number of bits read.
For the effect of adding one bit see [Book 03 §03.3.0a](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#L164-L176).

## 00.17 Self-substrate trace and informational mechanics

D0 assumes no external vacuum, no external observer and no background arena. Motion is the production of an internal trace by the same finite substrate that continues to evolve. A detector is an internal terminal readout node; an observer is not a primitive.

For a retained/traced split

$$
\mathcal H_N=\mathcal H_N^{ret}\oplus\mathcal H_N^{tr},
\qquad
P_N+Q_N=I,
$$

the trace intensity of a retained state $\psi$ is

$$
\langle\psi,F_N\psi\rangle=\|Q_NU_NP_N\psi\|^2,
\qquad
F_N=(Q_NU_NP_N)^\dagger(Q_NU_NP_N).
$$

This identity quantifies leakage into the complement. A recorded event needs a readable trace, and a later test may require additional memory. [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) develops the finite representation. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md) considers what survives repeated steps.

## 00.18 A worked test of the gravity claim

The [study of the missing equation](../90_ARCHIVE/d0_closure_2026_12_22/D0_closure_strategy_RU.md#1-d0-и-недостающее-уравнение) poses a concrete question. Suppose a history passes every comparison of mixed fluxes, every local scale test and the relative scalar equation. Is that enough to derive gravity with the two specified scalar fields? **No.** There is a smooth expanding history with exactly those properties. At unit time its energy error is $15/16$. Its two scalar errors are both $-5/8$.

There is a precise repair on smooth connected regions, once the independent link and internal equations hold. The [calculation in Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) leaves one constant. One absolute energy comparison fixes it. This example shows why the allowed operations have to be specified before concluding that a solution passes.

| Step | What would decide the issue? |
|---|---|
| [Identify the operation](../90_ARCHIVE/d0_closure_2026_12_22/D0_research_RU.md#1-как-проверить-вывод-ото-из-d0) | [Which holder can distinguish the histories before the deadline?](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0125-who-can-distinguish-two-histories-in-time) A final answer can arrive too late. |
| Compare full prices | [Change the scales on the issued data](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03273-use-the-issued-centre-unchanged) and keep both sides of every independent field variation. |
| Identify the events | [Exclude packet order and uncontrolled registration density](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0641-which-clock-events-can-count-as-points) before interpreting a graph as a spacetime sample. |
| Check the result | With the issued record use [the two legs before a return](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03275-read-the-field-equations-before-the-return). With physical volume use [order](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0754-what-one-causal-interval-can-measure) or [clock moments](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#two-clock-readings-per-event). With calibrated [geodesics](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0756-five-geodesics-for-energy-seven-for-curvature) the volume is unnecessary. |
| Try to refute it | [Change the relative payment](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0425-distinguishing-a-matter-weight-from-a-volume-term), [bend a scalar trajectory](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace) and [test a null source](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0910-a-scalar-wave-and-a-change-in-the-metric-source). |

[Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0530-four-ways-to-reject-a-gravity-interpretation) gives the controls. In the [accepted family](../02_REGISTRY/research/D0_GR_CLOSURE_CONTRACT_RU.md#77с6-два-обмена-и-прежний-ответ-о-начале) the receiver must give the old answer on the first return. The full price tests both signs of all 74 variations, including the temporal one that rules out this expanding solution. A different apparatus would need its own derivation.

**What if the first return is inaccessible?** [Compare the two commands at the end](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread). A reader can tell which preparation was sent. A reader can also tell whether the commands differed on any given signed word. On wrong fields these two tests can succeed in separate trials. [The exact loss in Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-still-be-asked-after-an-exact-answer) tests whether the second question is still answerable once the first has been answered. Specifying the records that must survive a reading is part of the physics.
