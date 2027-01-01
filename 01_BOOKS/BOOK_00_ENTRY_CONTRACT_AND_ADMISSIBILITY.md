# BOOK 00 — Entry Contract and Admissibility Discipline

**What must survive a check?** Suppose an instrument records a bit. A second reader must
be able to decide later whether that bit agrees with a prediction. If both possible
answers leave **all the evidence available to that reader** unchanged, comparison with 0 must give the same verdict
for both. One verdict would be wrong. This is the simplest reason to retain a distinction.

The argument needs two possible answers and a correct comparison. It leaves the memory format open. One bit and a pair consisting of
that bit and a spare zero both work. This difference between a necessary function and a possible implementation runs through the books.

**Standard-language guide.** A record is the state available to a later test. A carrier is the set or space of such states. M1
excludes a compulsory outside list of answers. [Vocabulary](../02_REGISTRY/VOCABULARY.md) explains the terms used in the various models.

| Question | Start here |
|---|---|
| What does the verification contract imply? | [The protocol and its counterexamples](#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) |
| What makes a solution unique? | [Proof by contradiction](#method-forcing-by-contradiction-not-enumeration) and [the proof protocol](#the-admissible-proof-protocol) |
| Where does a physical model enter? | [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) builds one support. [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) assigns dynamics. |
| What does the GR result cover? | [One admitted family](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070-from-verification-to-the-field-equations) gives a local Einstein system with two scalar fields. [Test the missing energy equation](#0018-a-worked-test-of-the-gravity-claim) and [check the hypotheses](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0513-current-inherited-priority-gates). |

## 00.16 Active entry contract

**Fourfold operational minimum (why D0 is strictly stronger than bare M1).** As `M1QuadraticReadout.trace_not_forced` proves, catalogue-independence (M1) alone cannot force field equations and admits every rational residual $r \in \mathbb{Q}$. The complete D0 entry contract couples **four operational primitives**:

1. **No external catalogue (M1):** no exogenous dictionary, uncalibrated background, or hand-picked constant decides a verdict ([`M1ClassAdmissibility`](../03_FORMALIZATION/D0/Foundation/M1ClassAdmissibility.lean)).
2. **Two independent verifiers ($V_1, V_2$):** one verifier cannot separate fact from fabrication ([`PopperianBootstrap.no_killingTest_single_line`](../03_FORMALIZATION/D0/Foundation/PopperianBootstrap.lean#L90), [`TwoVerifierReproducibilityDescent.single_verifier_indistinguishable_from_fiction`](../03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean#L68)). In the condensed framework (`LightProfinite`), two-verifier reproducibility along $\pi : S \twoheadrightarrow T$ is exact `[EffectiveEpi]` descent.
3. **Two independent measurements / passes ($E_1, E_2$):** one readout cannot distinguish signal from noise or clock/scale drift (operational independence defect, two-pass clocks, and [`paired_frame_forces_zero`](../03_FORMALIZATION/D0/Condensed/CondensedTwoVerifierGRMasterBridge.lean#L306)).
4. **Minimal four-role tuple ($\{A, B, C, D\}$):** preparation, transfer, objection/cut, and registration ([`DirectedObjections.lean`](../03_FORMALIZATION/D0/Foundation/DirectedObjections.lean)), whose three binary objection questions derive $Q_8$ and Lorentzian signature $\operatorname{diag}(+1,-1,-1,-1)$ without postulating a group or metric.

Proof by contradiction is the primary deductive engine over these four primitives: assuming $\neg X$ must constructively break `[EffectiveEpi]` two-verifier descent, two-experiment signal/noise reproducibility, or M1 catalogue-independence—never merely contradict a conclusion encoded as a `Bool` flag in a wrapper record.

D0 starts with verification. Its finite model represents successive records by finite projections of a profinite support. Given an orthogonal split into a retained subspace and its complement, and a unitary step, the model defines the positive operator

```text
F_N = P_N U_N^dagger Q_N U_N P_N
```

with `Q_N = I − P_N`. For a retained vector $v=P_Nv$, the lost squared norm is $\langle v,F_N v\rangle=\lVert Q_N U_N v\rVert^2$. Positivity here allows zero. For instance, the identity step loses nothing.

The same split supports three different questions.

| Question | Operator | Required input |
|---|---|---|
| How strongly does the detector respond? | `R_N = D_N† D_N` | detector map and normalization |
| How much leaves the retained subspace? | `F_N` | full step and split |
| What amplitude remains? | `U_eff = P_N U_N P_N` | same step and split |

Unitarity gives `U_eff† U_eff + F_N = P_N`. Insert `P_N + Q_N = I` between the two factors of `U_N† U_N`. This identity fixes the loss once the step and projection are given.

A detector that measures the lost amplitude can take `D_N = Q_N U_N P_N`. For another detector, check the equality before identifying its response with the loss.

A physical use needs the record that selects the split, the operations that implement the step and their cost. Feedback pressure `β⁻¹ ∂_V log Z_N` also requires an ensemble and a variable `V`.

**Does agreement fix the metric?** On the complete tripartite graph $K(9,11,13)$ let $B_+$ [sum incident edge values](../03_FORMALIZATION/D0/Geometry/SignlessSignedCommonCarrier.lean#L90-L101) at each vertex. Let $W$ weight edges between parts $AB,AC,BC$ by [three positive rationals](../03_FORMALIZATION/D0/Gravity/A1RieszMismatch.lean#L96-L118), respectively. Then $B_+ W^{-1}$ vanishes on $\ker B_+$ [exactly for equal weights](../03_FORMALIZATION/D0/Gravity/A1RieszMismatch.lean#L610-L630).

On the cycle $a,b,a',c,a$ with $a,a'\in A$ distinct, $b\in B$ and $c\in C$, use successive edge values $1,-1,1,-1$ and zero elsewhere. Each vertex sum is zero. With weights $(1,2,3)$ the sum at $a$ after inverse weighting is $1-1/2=1/2$. The correct two-line protocol in [§00.3e](#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) can [coexist](../03_FORMALIZATION/D0/Foundation/M1RieszRepresentationGap.lean#L318-L349) with weights $`(1,2,3)`$. Agreement of the readers leaves this choice open (`D0-M1-RIESZ-REPRESENTATION-GAP-001`).

**Testing uniqueness.** Fix the admitted completions, record $r$ and observable $o$. On **realized** records a unique decoder exists exactly when $r(x)=r(y)$ implies $o(x)=o(y)$. One pair with the same record and different answers defeats every decoder, even after further forgetting. The [proof](../03_FORMALIZATION/D0/Extensions/CompletionAdmissibility.lean#L17-L54) chooses a preimage, so computable access requires more (`D0-COMPLETION-ADMISSIBILITY-001`).

Fix one such record. On its nonempty set of completions the answer is [forced exactly when it is constant](../03_FORMALIZATION/D0/Foundation/ObservableCompletionCanonicity.lean#L86-L124). To recover a unique completion from that answer, show also that the observable separates completions. The bit and the padded bit in the opening example have the same value (`D0-OBSERVABLE-COMPLETION-CANONICITY-001`).

[Book 05 §05.6](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#056-status-vocabulary) gives seven conditions for `PASSPORT-CLOSED` (`D0-BRIDGE-COMPRESSION-001`). Missing internal results remain `PROOF-TARGET`. Without a fixed object or test the comparison is `INACTIVE-BRIDGE`. Read [claims](../02_REGISTRY/claims.csv) for release scope and [assumptions](../02_REGISTRY/assumptions.csv) for named inputs. A heading carries no independent status.

[§00.3e](#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) proves injectivity for states the test must distinguish. [Book 01 §01.6.1c](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0161c-which-implications-survive) asks which further choices a detector needs.

**Example.** In $K(9,11,13)$ degrees distinguish the three parts. Within each part permutations are free. Thus ordered pairs have nine [classes of distinct vertices plus three diagonals](../03_FORMALIZATION/D0/SelfReading/RawSceneGraph.lean#L64-L101) (`D0-RAW-SCENE-GRAPH-001`, `D0-SELF-READING-NO-STIPULATION-001`). The [raw calculation](../03_FORMALIZATION/D0/SelfReading/RawCanonicalSelfReadingFunctor.lean#L15-L27) leaves the action on morphisms open (`D0-RAW-CANONICAL-SELF-READING-FUNCTOR-001`).

The [four comparisons](../03_FORMALIZATION/D0/Extensions/CanonicalSelfReadingFunctor.lean#L34-L61) concern grading, walks, clocks and exponents under separate assumptions (`D0-CANONICAL-SELF-READING-FUNCTOR-001`). They leave open whether one functor satisfies all constraints. In [the E1–E5 check](../04_CERTIFICATES/vp_postcore_nogo_strength.py), E5 excludes a target for one limit by an inequality. Only E1–E4 compare alternatives (`D0-TWO-COMPLETION-NOGO-STRENGTH-001`).

`D0-X5-EXTENSION-001` supplies [five optional slots](../03_FORMALIZATION/D0/Extensions/X5/Base.lean#L14-L34). Check the laws used in each example. [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#040-active-matter-sector-law) treats the choice of grading (G) and lepton labels (L), [06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#060-active-timeevolution-sector-law) the history rule (H), [08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0851-from-a-window-to-a-measurement) the common sector (P1) and the coordinate for comparison (P2).

## 00.0 Publication entry status

Use the statement that matches the question. [Independent verification](#0019-independent-verification) gives an example. The [Core Paper draft](../00_CORE_PAPER/D0_CORE_PAPER.md) has separate guides to [assumptions by role](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md) and [open questions](../02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md).

1. For a record that must support future tests, [VerificationCore](../03_FORMALIZATION/D0/Foundation/VerificationCore.lean) identifies empirical classes by equality of all available future answers.
2. To reuse a result from another theory, [TheoryTransfer](../03_FORMALIZATION/D0/Foundation/TheoryTransfer.lean#L32-L44)
   requires maps sending states to states, actions to finite programs and tests to tests. Steps and observations must commute with the maps, and distinct outcomes must remain distinct.
3. To apply a transferred theorem to the physical process, establish
  its hypotheses on the same preparation, retained record and clock.

The [GR construction](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-history-for-all-applications) illustrates step 3 for one family under A–D. A new task needs its own application.
For instance, a code reproducing today's bit may discard the order of yesterday's operations.
If a future test asks about that order, the code already fails step 1.

**How to check an assertion**

Follow the theorem name to its declaration. Read the arguments before the conclusion. For a numerical result inspect the
certificate's inputs, arithmetic and controls. For a comparison identify what was calibrated and what could refute the prediction.

[FinalBridgeIndex](../03_FORMALIZATION/D0/Bridge/FinalBridgeIndex.lean)
collects references across finite geometry, source equations, gauge
covariance, cosmology and calibration. An import or a successful `#check`
confirms availability. Applying the theorem to another carrier takes a proof.

For instance, [phase unfolding](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean#L17-L38) gives a dense orbit with no positive period on the circle.
`quasicrystal_order_not_periodic_lattice` packages irrationality and finite counts. A detector that reports one constant value
would still give a periodic record. To transfer aperiodicity, specify what the detector distinguishes.

Follow the [record in 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#010-active-supportfoundation-layer), [invariants in 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#020-active-mathematical-spine) and [action in 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#030-active-actionvariation-layer). [Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) explains evidence. Books 04 and 06–09
examine different uses of the construction and the additional inputs they need.

## 00.1 Standard-language protocol

The meaning of an operation depends on its domain. These are possible mathematical implementations. Compression to a subspace uses an orthogonal sum. A partial trace needs a tensor product. An effect specifies a probability, while a second reading also requires the state update.

```math
\begin{aligned}
\text{archive} &:= \text{complement or environment at a specified cut},
\\\text{forgetting} &:= \text{conditional expectation, partial trace, or RG coarse-graining},
\\\text{readout} &:= \text{outcome of a specified instrument},
\\\text{terminal readout} &:= \text{final measurement in the protocol},
\\\text{comparison protocol} &:= \text{specified test of retained evidence},
\\\text{carrier} &:= \text{space on which the stated operations act}.
\end{aligned}
```

The D0 name is the framework identifier. The proof is the support object, the operator, the response functional, the quotient or coupling, and the falsification condition. A reader may ignore the D0 mnemonic and follow the standard object alone.

In the [glossary](../02_REGISTRY/VOCABULARY.md), “forcing” means necessity within a stated class. A contradiction with M1 is one way to prove it. `MECH-LIMIT` marks a mechanism awaiting a limit or external step. `LEM` and `THE` in the proof numbering stand for lemma and theorem.

### The three status layers: CORE / FORMALISM / BRIDGE

Distinguish the internal construction, its mathematical representation and its interpretation in an experiment. One argument may contain all three.

**CORE.** Exhibit the codes, operations and tests used to distinguish outcomes. A use of `D_min` needs a specified class and a rule for comparing descriptions.

**M1+.** A canonical encoding can remove an arbitrary choice of spelling. A finite rule may describe infinitely many objects. Cardinality alone does not decide whether the rule needs an external catalogue. A use of `ℝ` or `i` as mathematical notation and a calibration of `ℏ`, `c` or `G` have different proof obligations.

**FORMALISM.** A Hilbert representation, spectral triple or limiting procedure must preserve the distinctions under study. Name the map, the topology for any limit and the hypotheses of imported theorems.

**BRIDGE.** Specify the observable, units, calibration data and independent test. Record what would falsify this particular translation.

### Finite observers and spectral resolution

On a finite graph the real symmetric adjacency matrix has an orthonormal eigenbasis, which can include global modes. An infinite expansion used for a finite prediction needs an effective truncation rule and a bound on the resulting error.

Localized packets are one way to control resolution in scale and diffusion time. Their uniqueness does not follow from finite observation. The proposed UV/IR bound still requires a proof.

A constrained Hamiltonian embedding is one possible comparison for active dynamics after auxiliary variables are eliminated. For [`D0-CONSTRAINED-HAMILTONIAN-EMBEDDING-PASSPORT-001`](../03_FORMALIZATION/D0/Bridge/ConstrainedHamiltonianEmbeddingPassport.lean#L55-L107), the mirror swap squares to the identity. To infer preservation of a constraint one also needs the flow and its action on the constraint surface.

For the specified [finite operators](../03_FORMALIZATION/D0/Evolution/StaticToDynamicsOwner.lean#L39-L51) the three conclusions are $JY\ne YJ$, $k$ archive circulations in term $k$ and a factor $\varphi^{-1}$ per step. A common physical clock and a continuous evolution require further argument (`D0-STATIC-TO-DYNAMICS-OWNER-001`, [Book 06 §06.8.S](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#068s-static-to-dynamics-closure)). See [the status check](../04_CERTIFICATES/vp_continuation_no_status_only_diff.py) and the [frontier](../02_REGISTRY/frontier/continuation_frontier.csv).

A named owner is a pointer to check, not evidence that every surrounding prose claim follows. Compare the exact theorem signature, hypotheses and carrier with the statement, and compare certificate inputs and executable checks with the claimed conclusion. The [Lean reference audit](../02_REGISTRY/LEAN_REFERENCE_AUDIT.md) records known mismatches and their current scope.

The [verification protocol](../02_REGISTRY/frontier/verification_protocol.md) describes the evidence needed for promotion, including negative controls (`D0-VERIFIED-CLOSURE-PROTOCOL-001`).

## 00.2 Primitive thesis

Start with a finite detector record. Which later questions must that record answer?

The model in [§00.4](#004-condensedprofinite-placement) uses a weighted binary support. Its ability
to answer a particular question must be demonstrated.

### What question the corpus answers

The question is which features every implementation of a declared verification task must share.

- **M1** excludes a decision that requires a privileged external catalogue. The [formal test](../03_FORMALIZATION/D0/Foundation/M1ClassAdmissibility.lean#L38-L51) holds the candidate fixed and compares its **outputs** for every pair of catalogue values.
- **M1+** uses a canonical representative `Can(S)` when the equivalence class and an effective ordering are supplied.

A theory can share this verification structure while having its own state space and dynamical law. Reusing its results requires the interpretation in [§00.0](#000-publication-entry-status).

### Two uses of M1

Ask separately whether the answer depends on a hidden convention and whether an implementation has a minimal description.

- **Operational test.** Vary the catalogue while keeping the records fixed. Does a verdict change?
- **Coding test.** Compare equivalent descriptions under a specified order. Does the canonical representative exist and can it be computed?

Neither test alone gives a transition law. In the golden model, the particular normalization `p + p² = 1` fixes a positive root. The origin of the two weights is a separate question ([§00.3](#003-admissible-measurement-skeleton)).

### Method: forcing-by-contradiction, not enumeration

[M1Forced](../03_FORMALIZATION/D0/Foundation/M1Predicate.lean#L34-L69) requires a witness `a` satisfying a predicate `P` and a proof that every witness equals `a` (`D0-M1-PREDICATE-001`). Specify `P` independently of the answer. Here `RequiresExternalCatalogue P b` means $\neg P(b)$. For the physical inference identify the compulsory external choice and the verdict it changes.

- A search can prove a finite result if it covers the whole stated domain. Finding a good candidate in a larger class leaves uniqueness open.
- For a reductio, assume an alternative and show that every such alternative violates a named requirement. See [DEF-0.2.2](#def-022--forcing-by-contradiction-via-exogenous-parameterization).

Check where the assumptions enter.

- Four labels encode the four states of a pair of binary registers. Distinct witnesses alone need not form a pair of binary registers.
- The minimal nonabelian Hamiltonian group example uses the normality requirement on subgroups. Justify that requirement before invoking the classification.
- Torus loops commute in the fundamental group. A test sensitive to order needs additional structure.
- The ladder 9, 11, 13 uses a specified inventory, centre and step. [§00.3d](#003d-external-input-ledger-after-the-two-channel-origin) records the arithmetic.

For each claim, ask which test would fail under an alternative and whether the alternatives exhaust the class. For a finite device reading its own records, even a reset raises this question. With fixed initial memory, an injective evolution sending every input to one target must [retain the input in memory](../03_FORMALIZATION/D0/Representation/PreparationMemoryBound.lean#L9-L24). The allowed later tests determine which distinctions remain accessible ([Book 03 §03.26.2](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03262-ports-and-interaction-from-the-source-operators)).

### The Finite Holographic Self-Reading Principle

The following proposal adds structure to the verification contract.

> Model a finite readout by a symplectic pair across a retained/archive split. Require the comparison to be executable on the system's own records.

Each use has a separate hypothesis.

1. **Quadratic response.** In two real dimensions quarter-turn invariance and unit calibration fix the quadratic in [§00.15](#0015-assertion-discipline). The [Lean proof](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean#L37-L93) uses rational coefficients and inputs. An [area-preserving shear](../03_FORMALIZATION/D0/Core/BornAreaPreservationNoGo.lean#L41-L60) fixes $y^2$ while changing $x^2+y^2$ (`D0-BORN-AREA-PRESERVATION-INSUFFICIENT-NOGO-001`).
2. **Fusion.** For the rule `τ ⊗ τ = 1 ⊕ τ` the positive dimension satisfies `d² = 1 + d`. The rule itself and the application of an index theorem require justification.
3. **Symplectic extensions.** Adding conjugate pairs explains increments of two in this construction. It leaves the starting size and the number of zones to be justified.
4. **Rank.** The specified scene adjacency has rank 3 and nullity 30. Identification with physical space or an action scale requires a map. The count [`Λ_act = 38`](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0318-counting-the-terminal-cycle) also uses a traversal rule and two orientations.

The fusion object above is non-invertible. To infer irreversible evolution one must identify a physical time step and the records it loses.

### Carried objects and the feedback layer

The toral model uses an integer automorphism T. Its return counts and traces are inputs to comparisons with other sectors.
Observable sectors can carry measurement effects, defect classes, holonomies, domain-wall operators, K0 gap labels and boundary-capacity bounds. Given the orthogonal split and unitary step in [§00.16](#0016-active-entry-contract), the one-step loss operator is

```math
F_N=P_NU_N^\dagger Q_NU_NP_N,\qquad Q_N=I-P_N.
```

For `D_N` a detector, `D_N† D_N` determines its response. The compressed step `P_N U_N P_N` evolves retained amplitudes. See [§00.16](#0016-active-entry-contract) for the identity relating compression to `F_N`.

[InternalFeedbackResolvent](../03_FORMALIZATION/D0/Dynamics/InternalFeedbackResolvent.lean#L28-L50) counts possible slots and combines flags. In `external_mirror_model_forbidden`, `noOutside = true` is a premise. Neither a positive slot count nor a loss proves a later return. For example, a unitary swap takes a retained basis vector out in one step and back in two. A three-cycle can give the same first loss and no return at step two.

[`InterpretationPackage`](../03_FORMALIZATION/D0/Bridge/InterpretationSpine.lean) records physical interpretations separately.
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

In [Book 01 §01.6](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21) the direct channel has positive weight `p` and the two-step return has multiplicative weight `p²`. If these exhaust the normalized response, then

```math
p+p^2=1.
```

Taking the positive root and **identifying the scale ratio with the inverse direct weight** gives

```math
p=\frac{\sqrt5-1}{2}=\varphi^{-1},\qquad
x=\frac1p=\varphi,\qquad \varphi^2=\varphi+1.
```

**Physical distinction.** Fix the observable, the records available for comparison and the operations that produce them. To price the distinction, specify the work of those operations and the conversion to cost units. The scale identity alone supplies none of these inputs.

[Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066a-step-weights-and-the-golden-split) recovers these weights without fixing a return length by requiring the larger share to preserve the group of signed comparisons in both directions. [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-precisely-must-the-two-probabilities-be-known) treats finite precision.
[Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-fresh-letters-reconstruct) gives the minimum work for a fair choice with no fixed deadline. Its [channel comparison](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#when-can-the-same-processor-meet-a-deadline) separates finite state capacity from a fixed work limit. The half-difference of the weights is

```math
\delta_0=\frac{\varphi^{-1}-\varphi^{-2}}{2}=\frac{\sqrt5-2}{2}.
```

For the positive root $p$, use $p^2=1-p$. The half-difference is $p-\tfrac12$.

### 00.3a Exact verification forces orthogonal registration supports

For density operators $\tau_x$, suppose the **same** effect $0\le C\le I$ reports inequality without error on every independently prepared pair. Fix $x\ne y$. On $\tau_x\otimes\tau_x$ the expectation of $C$ is zero, and on $\tau_y\otimes\tau_x$ that of $I-C$ is zero. A positive operator of zero expectation annihilates the support, since the squared norm after applying its square root vanishes on each occupied eigenvector. The product supports thus lie in orthogonal eigenspaces of $C$. Take $u\in\operatorname{supp}\tau_x$ and $v\in\operatorname{supp}\tau_y$. Compare $u\otimes w$ and $v\otimes w$ for a fixed unit vector $w\in\operatorname{supp}\tau_x$. Their inner product is $\langle u,v\rangle$, hence
```math
\operatorname{supp}(\tau_x) \perp \operatorname{supp}(\tau_y)\qquad\text{for all }x \ne y.
```
This proves `D0-VERIFIABLE-REGISTRATION-ORTHOGONALITY-001` under the stated comparison rule. The [finite check](../04_CERTIFICATES/vp_verifiable_registration_metric_closure.py#L138-L147) counts $2\cdot8+12+2=30$ dimensions in a construction omitting the middle archive and $1+8+10+12=31$ in a coherent channel using one copy of each ([Book 02 §02.34c](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0234c-covariant-active-archive-channels-memory-dimension-31-and-degree-preservation)). Neither minimum follows from orthogonality alone.

### 00.3b Symmetrizing the golden source: exact price and parity uniqueness

Take $N\ge1$ independent letters $A,B$ of weights $p=\varphi^{-1}$ and $q=p^2$. Among deterministic bits $f$ of the whole word, parity of the number of $A$'s and its complement attain (`D0-GOLDEN-READOUT-SYMMETRIZATION-COST-001`)
```math
\varepsilon_N^* = \min_f \left|\Pr(f = 1) - \frac{1}{2}\right| = \frac{1}{2}\varphi^{-3N}.
```
Write $z=\sum_w(-1)^{f(w)}P(w)=1-2\Pr(f=1)$. In $\mathbb Z[p]$, $z\equiv1\bmod 2$, so its integer norm is odd. Under conjugation $p\mapsto-\varphi$ we have $|z'|\le(\varphi+\varphi^2)^N=\varphi^{3N}$. Thus $|z|\ge1/|z'|\ge\varphi^{-3N}$. Equality requires all conjugate summands to share a sign, forcing parity up to inversion. It works since $p-q=p^3$, giving $\varepsilon_1^*=\delta_0$. This assumes a fixed length and no extra randomness. The [finite check](../04_CERTIFICATES/vp_golden_readout_symmetrization.py) tests all events through $N=6$. A stopping rule changes the class.

### 00.3c Operational independence defect on finite preparation records

For a finite pair $(A,B)$ with law $p$ and marginals $u,v$, compare equalities in independent copies of the pair (`D0-PREPARATION-INDEPENDENCE-DEFECT-001`). Define
```math
J = \Pr[A_1 = A_2, B_1 = B_2],\quad M = \Pr[A_1 = A_2, B_1 = B_3],\quad K = \Pr[A_1 = A_2, B_3 = B_4],
```
Expanding gives a defect measurable from these event probabilities,
```math
\Delta = J - 2M + K = \sum_{a,b} (p_{ab} - u_a v_b)^2 \ge 0,
```
which vanishes exactly for $p=u\otimes v$. Four copies define an event. Estimating its probability requires repeated trials. For independent unbiased estimators of the two marginal coincidence probabilities, the product estimates $K$, the coincidence probability for independent marginals. The relative mean squared errors obey $1+\rho_K=(1+\rho_A)(1+\rho_B)$ by multiplication of second moments. Under independence $K=J$. For $A=B$ a single fair bit, $J=1/2$ but $M=K=1/4$, so $\Delta=1/4$. [Check the three sums](../04_CERTIFICATES/vp_preparation_factorization_and_finite_cost.py#L15-L33).

## 00.3d External-input ledger after the two-channel origin

Compare the [return group](../04_CERTIFICATES/vp_toral_return_group_origin_of_scene.py) and the [typed inventory](../04_CERTIFICATES/vp_typed_ladder_centering_and_two_channel_weld.py) at the level of counts. The toral return calculation (`D0-TORAL-ORIGIN-OF-QT-NONCIRCULAR-001`, `D0-TORAL-ORIGIN-OF-P2-001`) and binary inventory (`D0-TYPED-LADDER-CENTERING-FORCES-Q2R2-001`, `D0-TYPED-INVENTORY-ORIGIN-OF-QT-001`) agree on four roles, step 2, eight signed roles, centre 11 and modulus 44 (`D0-TWO-CHANNEL-SCENE-WELD-001`). The resulting zone sizes give `P₂ = (9² + 11² + 13²)/33² = 371/1089`.

For `T ∈ GL₂(ℤ)`, unit first and second return counts give determinant −1 and absolute trace 1 (`D0-GLOBAL-RETURN-STERILITY-GOLDEN-FORCING-001`). Transitivity modulo two alone tests parity, so it cannot replace the integer counts (`D0-TRANSITIVE-DEFECT-AND-COLLISION-UNIQUENESS-001`). For the [specified lift](../03_FORMALIZATION/D0/Geometry/ToralLucasPeriodicSeed.lean#L12-L39), the counts begin $1,1,4,5,11$. Requiring capacity at least nine and choosing the first qualifying return gives 11 (`D0-M1-MINIMALITY-THRESHOLD-FORCING-001`). The constant-step and representation tests use their own hypotheses (`D0-STEP-TWO-AND-LINE-COUNT-NOGO-001`, `D0-M1-REPRESENTATION-UNIQUENESS-001`, `D0-THREE-ZONES-SEED-ORBIT-IDENTIFICATION-001`). A physical application must supply those hypotheses.

## 00.3e Popperian bootstrap: falsifiability forces the functional tuple

An [operational verification](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean#L291-L325) represents a theory's observational quotient by the states of a correct protocol (`D0-VERIFIABILITY-CLASS-001`). Two microscopic configurations that no required test distinguishes can already represent the same state.

The [refuting test](../03_FORMALIZATION/D0/Foundation/PopperianBootstrap.lean#L36-L94) `KillingTest P` in `D0-POPPERIAN-BOOTSTRAP-001` has four inputs.
1. Two distinct states can represent prediction and violation.
2. Two distinct observation lines are available.
3. The catalogue type is inhabited. A single dummy value suffices.
4. For every line and catalogue, comparison of recorded states returns precisely their inequality bit.

`killingTest_iff_contract` identifies these requirements with the verification contract. Here is what follows.
- **Retention.** If $x\ne y$ gave the same record, comparing $(x,y)$ and $(y,y)$ would demand opposite bits from identical inputs. Thus [recording is injective](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean#L97-L110). Together with distinction and comparison this gives `killingTest_forces_functional_tuple` (`D0-VERIFIABILITY-FORCES-FUNCTIONAL-TUPLE-001`).
- **Catalogue.** Both answers at fixed $(x,y)$ equal its inequality bit for any choice of catalogue ([proof](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean#L112-L129), `D0-M1-AS-VERIFIABILITY-NECESSITY-001`). Hence the roles and catalogue invariance [follow together](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean#L342-L370) without a second axiom (`D0-M1-REGRESS-CLOSURE-VIA-VERIFIABILITY-001`). This leaves uniqueness of an implementation open.
- **Repetition.** `no_killingTest_single_line` uses the two-line premise. Prove causal independence separately. All lines give the same table. To recover the line as well, [memory must distinguish every line](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean#L137-L209). Storing the label attains the finite bound (`D0-INDEPENDENT-VERIFICATION-PROVENANCE-ARCHIVE-001`).
- **Counting.** A complete vocabulary [costs three](../03_FORMALIZATION/D0/Foundation/VerifiabilityNecessity.lean#L399-L486) when cost counts distinct roles. A second word for comparison adds zero (`D0-OPERATIONAL-MDL-ROLE-MINIMALITY-001`). By [`alternative_burden`](../03_FORMALIZATION/D0/Foundation/PopperianBootstrap.lean#L99-L101) every protocol admitting this test has the tuple. [Different implementations](../03_FORMALIZATION/D0/Foundation/PopperianBootstrap.lean#L163-L180) vary the number of lines or records (`killing_test_does_not_fix_line_card`, `killing_test_does_not_fix_record_card`).

[EndogenousActionQuantum](../03_FORMALIZATION/D0/Foundation/EndogenousActionQuantum.lean) (`D0-ENDOGENOUS-ACTION-QUANTUM-001`) adds `ActionProtocol`.
- `endogenous_action_quantum_minimal` uses the unit floor in `action_nontrivial`. Every cost profile at or above it is allowed, with arbitrary nonnegative excess on each ordered pair of distinct states. A lower bound need never be paid exactly, as when every change costs two.
- `subquantum_collapse` says a threshold detector returns false for `0 < s < 1`. It does not identify the underlying transition with the identity.
- `relative_action_scale_invariant` preserves ratios under common positive rescaling. It leaves the return price open. Even two agreeing lines can admit a forward cost of 2 and a least return cost of 4 with all closed bills unchanged. See [the counterexample](../90_ARCHIVE/d0_strategy_2026_12_21/D0PaidReturn.lean#L95-L122) and Book 03 [§03.3.0a](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0330a-work-and-information-along-a-history).

## 00.4 Condensed/profinite placement

The binary model uses a product measure on infinite records. A finite test reads a finite projection.

```math
S_{D0}=\{A,B\}^{\mathbb N},
\qquad
S_{D0}^\varphi=(S_{D0},\mu_\varphi),
\qquad
\mu(A)=\varphi^{-1},\quad \mu(B)=\varphi^{-2}.
```

On a profinite test space $S$, the ambient condensed object associated to a topological space $X$ assigns the set of continuous maps into $X$, with restriction by precomposition.

```math
\underline X(S)=\operatorname{Hom}_{Top}(S,X)
```

In the example below take $X=M$, the outcome space, and $S=S_{D0}$ with the product topology. The superscript on the support also records the measure. Physical access imposes additional conditions on the chosen finite readouts.

```math
\boxed{
\underline M^{D0}(S_{D0}^\varphi)\subset \underline M(S_{D0})
}
```

Require finite factorization, φ self-return, quadratic response, a single scale section, stationarity, an archive/active split and a way to test the prediction. To obtain a subfunctor, check stability under the specified changes of test space.

**Stationarity example.** If a real matrix commutes with a finite permutation shift, its diagonal is [constant on each orbit](../03_FORMALIZATION/D0/Topology/ArchiveShiftTopology.lean#L46-L72). A single orbit gives equality everywhere. The identity shift commutes even with $\operatorname{diag}(1,2)$. A physical use must identify the shift and prove commutation (`D0-GATE-STATIONARITY-OWNER-001`). Each other restriction also needs a justification in the application.

## 00.4a D0 vacuum as condensed φ-quasicrystalline tiling hull

The [condensed support](../03_FORMALIZATION/D0/Condensed/CondensedPhiVacuum.lean#L77-L104) and [physical readout](../03_FORMALIZATION/D0/Physics/QuasicrystalPhenomenology.lean#L19-L48) agree on four fields. The moduli are 44 and 710, the terminal branch count is 20 and the depth is 35. The support also counts 280 units modulo 710. Compare the [finite calculation](../04_CERTIFICATES/vp_condensed_phi_vacuum_cut_project.py) (`D0-CONDENSED-PHI-VACUUM-CUT-PROJECT-001`).

A tiling interpretation requires a geometric realization of the weighted record space.
A cut-and-project map must specify its window and preserve the observations used in the argument.

A bare sequence and its probability measure leave that map open. A smooth spacetime limit requires additional convergence estimates.

## 00.5 Terminal alphabet and scene orientation

In this grammar four roles label four operations. These labels are distinct from the two source letters in [§00.4](#004-condensedprofinite-placement).

| Role | Function in the detector grammar |
|---|---|
| A | unit normalization |
| B | conjugate-root coupling |
| C | active-branch recursion |
| D | archive/conjugate-branch recursion |

Together with the sign/conjugate branch they form

```math
\{A,B,C,D\}\times\{+,-\}\simeq\Omega_8.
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

The arrows denote increasing capacities. They do not define dynamics. [Book 01 §01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) builds the scene and [Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#020-active-mathematical-spine) studies its invariants.

## 00.6 The scientific reading order

For the direct route to gravity, read 00 → [01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) → [02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md) → [03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md) → [06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md) → [07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md). Use [05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md) to check evidence at each step. The full reading order is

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

Books 04, 08 and 09 apply the earlier models to matter, survey comparisons and interferometry. A measurement used for calibration must be marked as an input when the same data are later used to evaluate a prediction.

### 00.6A The scope of the coding argument

M1 is the admission rule for catalogue-independent verification. It is useful to ask whether that rule has a description-length interpretation.

A real parameter can have a finite description. A finite rational approximation can also be supplied as data. Neither operation automatically provides an oracle for arbitrary halting problems. Ask which bits a particular test needs and how the process obtains them.

In a fixed coding language compare the descriptions of a rule and a rule with auxiliary data. A shorter description may take more steps to execute. The cost of describing a rule, the memory used to keep its output and the physical price of carrying it out require separate accounts.

Even a unique shortest description within a coding convention leaves the dynamical law open. In [ProspectiveExecution](../03_FORMALIZATION/D0/Foundation/ProspectiveExecution.lean#L147-L157) optimality is assumed. To apply it, supply the admissible continuations, the task they must accomplish and their full price.

## 00.7 Relation to established physics

These arrows indicate proposed interpretations. They require maps and hypotheses. The [one-family GR argument](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) has its own direct construction.

```math
\mathrm{D0}\overset{\mathcal D_Q}{\longrightarrow}\mathrm{QM/QFT}\overset{\mathcal D_C}{\longrightarrow}\text{classical physics, GR or cosmology}.
```

In the following [Standard Model comparison](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0419-bare-invariants-and-dressed-comparison-values), $O$ is the bare quantity. Specify the matching data $\tau$, scale prescription $s_K$, radiative map $\mathcal R_{SM}$ and conventions $\mathcal P$ for phases and names before evaluating the expression.

```math
\mathfrak D_{SM}^{D0}(\tau)[O]
=
\mathcal P_{phase}(\tau)
\mathcal R_{SM}(s_K(\tau);\Lambda_{act})[O]
\mathcal P_{name}.
```

State the domains so the displayed products make sense. Calling the dressing map a functor also requires identities and composition to be respected. The comparison must preserve the D0 support operator, fix the permutation in advance and disclose the common mass or action scale.

## 00.8 Proof ownership and promotion discipline

A certificate can verify arithmetic, matrices and tolerances. Different rules may give the same number. Hence $`\text{proof of selection}\ne\text{certificate of calculation}`$.

The [A–J table](../02_REGISTRY/frontier/closure_frontier.csv) names scopes, open inputs and tests. The [checker](../04_CERTIFICATES/vp_total_closure_board.py) follows the references and compares fields with the registry (`D0-TOTAL-CLOSURE-PROGRAM-001`).

[Lean](../03_FORMALIZATION/D0/Verification/TotalClosureBoundary.lean#L30-L58) proves that its fixed list has length ten with distinct labels. A separate theorem checks that four kinds occur (`D0-TOTAL-CLOSURE-BOUNDARY-001`). Neither result discharges the physical inputs.

### The admissible proof protocol

To claim necessity, construct an admissible witness and exclude alternatives within the declared class. Direct construction, exact classification and proof by contradiction can all contribute.

The following reductio is useful when an alternative would require an externally supplied choice. Demonstrate where the choice enters a real comparison.

### DEF-0.2.2 — forcing-by-contradiction via exogenous parameterization

To prove a statement `X` by this route, exhibit a preparation and allowed operations independently of `X`. State what would refute `X` and which evidence lets a second reader repeat the test without relying on the first verdict.

```text
(i)   assume an admissible alternative under which X fails.
(ii)  For every such alternative identify the required extra datum theta.
      Explain why the verification protocol itself does not supply it.
(iii) Show which verdict or law changes when theta changes.
(iv)  Exclude equivalent representations and every permitted internal
      source for theta. The remaining compulsory choice violates M1.
(v)   This excludes every admissible counterexample to X.
```

Apply the same test to the proposed rule. Two deterministic formulas can encode two different choices. If both survive and disagree on a required answer, uniqueness fails. Failure to find a rival leaves the exclusion open.

**Standard-language note.** This is ordinary proof by contradiction. M1 supplies the constraint. The term “forcing” here has no set-theoretic meaning.

If an extra degree of freedom is invisible today, test its effect on future readings and on the full price before discarding it.

### THE-0.4.5 — the minimality / canonicity template

For a minimality claim, fix the task, alternatives, cost and conditions for a tie.

```text
(A) Exhibit an admissible description and give its cost.
(B) Exclude every lower cost on the same task and inputs.
(C) Among ties, prove that the declared order has a least representative
    and that the exhibited description is that representative.
```

Existence, optimality and uniqueness are distinct. [Length then lexicographic order](#the-law-the-firewall-enforces-m1) is one possible convention. If only the observable result must be unique, prove equivalence of all minimizers on the required tests. To claim physical selection, also show that the actual process attains the bound.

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
| `D0-FOUND-001` | Unique positive root of the quadratic in [§00.3](#003-admissible-measurement-skeleton) |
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

Before accepting a numerical match, ask

```math
\text{Could a different admissible finite expression hit the same benchmark?}
```

If so, show which independent criterion separates the candidates or report the ambiguity. If no rival was found, state the scope of the search.

### The law the firewall enforces: M1

The question is whether reproducing the result requires an unaccounted choice.

**Exogenous parameter.** Consider a datum required to reproduce the result. It might be a table, an exception, a label or a rule selecting between formulas. The following three conditions together make it exogenous here.

1. no allowed internal source can provide it from the stated preparation and operations,
2. it affects the result or the statement of the laws, and
3. it is **not an inevitable part of the distinguishability protocol**.

A mass table is external input if a purported prediction has to read the mass from it. The same table can serve as a test after the prediction has been frozen.

**M1.** No mandatory external catalogue may determine the verdict.

```math
\operatorname{compare}(l,c,Rx,Ry)=\operatorname{compare}(l,c',Rx,Ry).
```

In [§00.3e](#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple) this follows by equating both sides to the inequality bit. The two-line premise enters separately. A whole class of tests can satisfy this equation. Uniqueness needs an independent constraint.

**Changing descriptions.** Suppose a map $F$ preserves and reflects admission of candidate answers, and only $a$ passes in the source. Then $F(a)$ is the unique target answer [exactly when](../03_FORMALIZATION/D0/Foundation/M1Universality.lean#L65-L104) every admitted target answer lies in the image. Conversely, given target uniqueness at $F(a)$, source uniqueness requires exactly $`F^{-1}(F(a))=\{a\}`$. A second accepted target outside the image or two sources with the same image defeat the respective inferences. For inhabited classes of implementations, apply the coverage test to actual readouts. Whether a datum is compulsory and affects a reading must still be checked (`D0-M1-UNIVERSALITY-001`).

**Description length.** Shared information and coding overhead prevent an exact general rule $K(T,\theta)=K(T)+K(\theta\mid T)$. **External inputs.** [Masanes and Müller](https://arxiv.org/abs/1004.1483) use five physical requirements. Finite capacity alone gives no such reconstruction (`D0-M1-INFO-RECONSTRUCTION-001`, `ASSUMP-M1-INFO-RECONSTRUCTION`). Testing a real quantum model also requires its composition rule (`D0-COMPLEX-QM-FORCING-001`, `ASSUMP-COMPLEX-QM`). [Book 02 §02.28](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0228-bornepr-assumption-split) compares two rules.

**Test an added structure `K` on the full set of admitted futures.**

- If a test can distinguish it, identify the source of the new information.
- If all tests agree, it is observationally redundant for this protocol. Its implementation may still change clock or work.

For example, ignore the spare zero in the opening example. The comparison still works. If writing the zero costs one more tick, deleting it changes the clock. A comparison of physical prices must retain this difference.

A prospective choice compares alternatives from the same initial preparation and task. It may allow different finishing times.

Replacing an already retained history has a different requirement. The replacement must preserve every distinction the task still makes readable, including elapsed time when it can be queried.

The criterion for dropping a register is thus relative to the task. A lossless description for one question may fail for a later question.

**M1+ and canonical forms.** For a nonempty class of finite strings over a finite ordered alphabet, length followed by lexicographic order gives a least element. To compute it, supply a membership test and enumerate in that order, or give a procedure proved to return the least form. A proof using only the quotient may avoid choosing representatives entirely.

### The science/numerology boundary is instrumental, not aesthetic

The positive root calculation in [§00.3](#003-admissible-measurement-skeleton) is exact. Using the same number in an unrelated observable still needs an independent argument.

- **Example.** For a natural numerator and $1\le m\le113$, only [the ratio](../03_FORMALIZATION/D0/Geometry/PhaseReturnBranchCount.lean#L52-L90) $`710/113`$ approximates $2\pi$ within $10^{-6}$ in **ratio**. The displacement $\lvert710-113\cdot2\pi\rvert$ exceeds that tolerance (`D0-EW-WINDOW-FORCING-001`). The decompositions `710 = 2·D_Σ·(2|V|+D_Σ)` and `113 = (|ABCD|+1)·d₁₃+|V₁₃|` still require independent choices of grammar and criterion. See [Book 07 §07.23](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0723-return-windows-and-residue-counts).
- **Test.** Record alternatives, fitted quantities and independent measurements. Count shared inputs only once.

**Expected accidental matches.** With a predeclared grammar and approximately constant local density of candidates, a first estimate is

```math
E[\text{accidental}] \simeq (\text{local density})\times 2\,|\text{miss}|.
```

State the null model and account for searches over multiple families. Correlated CKM quantities, for example, need a joint test. The estimate alone gives no significance level.

Two [discarded comparisons](https://github.com/gvakhrushev/d0_15/blob/3f7b2b63febe3014e1c4def4cac625d69520a12e/01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#L567-L572) illustrate the procedure.

- The proposed `sin² θ₁₂ = 9/40` lacked an independently justified denominator. Keep it separate from the [current mixing comparison](../05_EXPERIMENTS/passport_pmns.md).
- For the two negative roots of the [unnormalized zone cubic](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02184-the-zone-matrix-m-and-its-active-spectrum), the ratio of larger to smaller modulus is about $12.07909949/9.75828291\simeq1.23783043$ to eight places. Relative to $2/\varphi$ this misses by about $`0.143\%`$. A significance claim would also require a reproducible count of the alternatives.

A useful certificate includes a test that can fail on a relevant input.

### Rejected forcing-links — the external-theorem audit (kept as calibration)

The external results cited in the books have narrower conclusions than some proposed
applications. A failed identification can often be seen before running a numerical check.

**Dimension.** The rank of the Leech lattice is 24. The kernel of the scene adjacency matrix has
dimension 30. A construction involving the lattice
in [Book 02 §02.18](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02183-the-dimension-8-forcing-network-synthesis) does not identify these spaces.

**Symmetry.** Triality permutes the three eight-dimensional
representations `V, Δ₊, Δ₋`. Identifying them with three
fermion families would require maps of representations and
observables. A shared count does not give those maps.

**Compactness.** [`D0-COMPACTNESS-DEF-FORCING-001`](../03_FORMALIZATION/D0/Gravity/CompactnessLimit.lean#L61-L68)
compares $1/2$ at radius $2m$ with $3/8$ at radius $8m/3$. The arithmetic $3/|\Omega_8|=3/8$
supplies no radius. Neither the count nor the Weinberg–Witten theorem selects the
[initial or final compactness](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#07511-which-radius) of a physical star.

**Substitution systems.** [Hollander and Solomyak](https://doi.org/10.1017/S0143385702001384) give pure discrete spectrum for a two-symbol Pisot substitution system. An
application to a larger alphabet or to a different [symbolic model](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066c-from-steps-to-continuous-and-symbolic-descriptions) needs its own justification.

**Integrability.** A theorem that associates leaves
with an involutive distribution still requires
a specified distribution satisfying the hypotheses. It does not prescribe the golden foliation.

For each proposed transfer write down the two objects,
the operation on each and the equality to check. A
failure of the equality rules out that map. If no map
is known, leave that particular application open.

[Book 05 §05.8.R](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#058r-reviewing-a-necessity-claim) explains how to report the missing hypothesis. Book 02 supplies examples
of invariants that admit several representations with identical numerical readouts.

Book 01 owns the detector weights, role alphabet and finite support. Book 03 defines the action section.
## 00.9a Gap-label firewall

To propose a gap label for a spectral readout, follow [Book 02 §02.K](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02k-k-theory--gap-labeling-proof-spine).

1. Freeze the operator and its finite approximants.
2. Specify the hull, trace and passage to the limit.
3. Exhibit the gap and compute its label, or state exactly which finite spectrum was certified.
4. For an external comparison add the corresponding passport.

An allowed $K_0$ label restricts the integrated density of states in a gap. Showing that the gap actually opens may need a stronger theorem.
Choosing the operator after seeing a match would reverse the test.

## 00.10 Benchmark closure table

The [benchmark table in Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0531-benchmark-inputs-and-comparisons)
lists the model outputs and the proposed external comparisons.
Read the last column first. For each quantity, record the measurements
that fixed its units, scale, operator and parameters.

For example, using the electron mass to convert a cycle into seconds
sets a unit. A later lifetime calculation inherits that calibration.
An independent test must keep it fixed when the comparison data change.

The [status board](../02_REGISTRY/STATUS_BOARD.md) reports the size of
selected discrepancies and specifies which uncertainties enter them.
The [review tests](../02_REGISTRY/REVIEW_TESTS.md) give the failure criteria.

## 00.11 Spectrum before transfer

A static coefficient alone rarely supplies a prediction. Even for a fixed finite operator, the trace over all modes and the trace over a selected band answer different questions.

For example, a zero eigenvalue contributes one to the heat trace and nothing to the energy numerator. For a positive semidefinite operator with at least one positive eigenvalue, dropping the zero modes therefore raises the heat-weighted mean energy. Justify that selection before comparing means.

| Step | What to fix |
|---|---|
| Coefficient | Give its definition, units and assumptions. |
| Spectrum | Name the operator, support, multiplicities and zero modes. |
| Window | Derive the weights from the proposed $S_{DE}$ (Book 08), heat trace, memory response or finite return. |
| Transfer | Give the map to the observed quantity, including its calibration. |
| Test | Reserve independent data and specify the negative controls. |

A successful comparison tests the composition under those inputs.
It cannot identify which intermediate choice was necessary.
If a coefficient was chosen from the same data,
report it as a fit.

For the [BAO example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md), separate the finite $S_{DE}$ window from the survey likelihood.

## 00.12 Bridge austerity

A physical comparison requires a map with a specified domain. The [joint interpretation](../03_FORMALIZATION/D0/Bridge/InterpretationSpine.lean#L174-L245) packages renormalization, spectral, cosmological and gauge readouts. It uses one **supplied calibration record** for $H_0,G_N,\Lambda$, leaving the dimensionless core unchanged. [Smooth interpolation and the limit restriction](../03_FORMALIZATION/D0/Bridge/InterpretationSpine.lean#L281-L293) enter as hypotheses. Comparison with measurements is external (`D0-INTERPRETATION-SPINE-001`).

- Standard Model and QFT: dressing and operator-comparison languages after finite support and response are fixed.
- The [gravity application](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-and-both-derivation-directions) carries one paid history through the joint equations and both directions of the refinement limit.
- [F-theory and carrier geometry](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0418-external-carrier-and-stringf-theory-comparison) require an explicit match of orientation, chirality and observations.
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

Apply the distinction in [§00.1](#001-standard-language-protocol) to the assumptions and to the conclusion separately.

**CORE.** Derive the claim from the stated axioms and internal constructions without external numerical constants or a hand-chosen SI scale. Examples include the finite counts of $K(9,11,13)$ and arithmetic in $\mathbb Q(\varphi)$, the **smallest field over the rationals** containing the positive solution of $p+p^2=1$. That equation does not exclude a larger field. Check three requirements.

1. **finite/constructive** — it is an explicit construction, not an existence claim resting on choice or a continuum limit;
2. **representation-invariant** — a computable bijective change of codes preserving the operations, meaning and distinguishability bit $\Delta$ must preserve the claimed content.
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
| archive complement | sector left unresolved by a specified cut | a tensor factor for partial trace needs separate data |
| forgetting map | finite quotient, partial trace, decoherence map, or Wilsonian coarse-graining depending on sector | the sector must declare which one is used |
| terminal-destructive readout | operation merging inputs distinguishable by an earlier test | give the lost distinction and the affected future reading |
| archive pressure | boundary/complement response entering a finite window or survey transfer | not a primitive dark fluid unless a separate operator is declared |
| dressing functor | EFT/RG/scheme-dependent comparison map from a bare D0 object to an external observable | cannot introduce new fields, scales or fitted exponents |
| comparison protocol | typed comparison with an external table, covariance, experiment or survey | not identical to a core theorem |
| forcing | necessity in a stated class, for example by contradiction with M1 | justify the class |
| M1 | independence from an obligatory catalogue | give the records and test |
| `MECH-LIMIT` | established mechanism with a remaining limit | name the missing estimate |
| `THE` | theorem | inspect its hypotheses |

For comparison with another theory, specify the carrier, observable and units on both sides.

## 00.14a Theory-improvement rule: no decorative layer

An improvement resolves a concrete ambiguity. For a finite selector, identify its candidate set and explain how a tie is excluded. In [Book 04](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0410-ckm-basis-selection-and-mixing), uniqueness at a fixed origin leaves the origin to be selected. A spin-2 quotient alone leaves the nonlinear dynamics open. See the [conditional derivation for one GR family](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#all-equations-necessity-and-recovery).

**Which part of a payment can be checked?** Compare two represented states in the same experiment with the same tests. Three questions require different evidence.

| Question | What suffices | What remains free |
|---|---|---|
| Did the state change? | A finite continuation and test with different answers. For `TheoryVerification` of the future profiles and `ActionProtocol` this is equivalent to [positive cost](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidExistence.lean#L16-L36) between the represented states. | The amount above the unit floor. |
| Where do two bills differ? | With one tariff and a `SigmaWitness` giving readable ordered endpoints, a changed bill implies a changed endpoint at [one of the two positions](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidTrace.lean#L44-L60). | An unknown tariff. |
| Did a continuation disappear? | An executable word with a [finite stopping point](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidFutures.lean#L29-L42) loses at least one continuation after its first execution. | Positive cost alone allows all commands to remain executable. |

**A total does not determine the first payment.** Keep three distinct represented states $x,y,z$ and the same archive of $x\to y\to z$. One symmetric tariff charges 2 then 1. Another charges 1 then 2. Both respect the unit floor and give the same total 3. A decoder using only the archive and this total must give the same answer in both cases and hence fails for one. See [no_tariff_free_decoder](../90_ARCHIVE/d0_paid_existence_2026_12_21/PaidTrace.lean#L61-L82).

A way to measure an integer balance $B$ is to ask whether at least $k$ common units remain. Success at $k=B$ and failure at $k=B+1$ fix the threshold.
For a comparison of two runs this requires the same unit, an actual stock and access to the two tests at each relevant time. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#0619-integrated-causal-information-invariants) explains why the extra tests matter.

## 00.15 Assertion discipline

Cite a result at the strongest scope for which the evidence supplies all the hypotheses. A measurement adds calibration, data provenance and an independent test.

**Example.** Quarter-turn invariance of $a x^2 + bxy + c y^2$ gives $a=c$ and $b=0$ by coefficient comparison.
Unit calibration fixes the remaining scalar. Probabilities then require normalization by a positive total.

**Application to the price of a history.** A change of represented state is witnessed by some allowed continuation and test when the representation identifies exactly the equal future profiles.
There is no guarantee that the test is already in the retained record, that performing it preserves interference,
or that the work is proportional to the number of bits read.
For the effect of adding one bit see [Book 03 §03.3.0a](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0330a-work-and-information-along-a-history).

## 00.17 Self-substrate trace and informational mechanics

The internal-trace model assumes no external vacuum, observer or background arena. It describes motion through readable changes made by the evolving substrate. A detector acts inside that substrate. The split below measures a transfer of amplitude. An application must also specify how it creates a readable record.

For the orthogonal split and the unitary step of [§00.16](#0016-active-entry-contract),

$$
\mathcal H_N=\mathcal H_N^{ret}\oplus\mathcal H_N^{tr},
\qquad
P_N+Q_N=I,
$$

define the trace intensity of a retained state $\psi$ by

```math
\langle\psi,F_N\psi\rangle=\|Q_NU_NP_N\psi\|^2,
\qquad
F_N=(Q_NU_NP_N)^\dagger(Q_NU_NP_N).
```

This identity quantifies leakage into the complement. A recorded event needs a readable trace, and a later test may require additional memory. [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md) develops the finite representation. [Book 06](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md) considers what survives repeated steps.

## 00.18 A worked test of the gravity claim

[Book 07 §07.57](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0757-a-worked-test-of-the-gravity-claim)
tracks the missing energy equation through the field test. Follow the
links there to check each step against its original evidence.

## 00.19 Independent verification

To repeat the comparison in the opening example, a second reader needs
the preparation, the permitted operations and the evidence left after
the measurement. Suppose both readers consult the same erroneous lookup
table. Their answers can agree on every run. Change the table while keeping
the preparation fixed. If the verdict changes, the table supplied an input
that must be disclosed.

This separates three tests.

1. Can the record distinguish the alternatives that require different answers?
2. Can a second reader reconstruct the comparison from the disclosed data?
3. Does any compulsory outside catalogue decide the result?

D0 uses these tests when choosing a physical interpretation. The finite
contract in [§00.3e](#003e-popperian-bootstrap-falsifiability-forces-the-functional-tuple)
makes its assumptions explicit. Two distinct line labels there express
an input of the model. Establishing independent access still requires
an experiment or a proof about the proposed apparatus.

**Look for a conflicting pair.** Keep the preparation rules and the
deadline fixed. If two histories leave the same evidence at a reader
but require opposite answers to the same question, an exact verifier
would have to return both answers. List every internal record that can
arrive in time before invoking M1. A shared table can only help if the
reader has a way to choose the correct entry. In the [two-site example](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#how-much-do-local-records-save)
the same archive costs four message states with local access and eight
when the records are exchanged. Moving the question before the message
would change the test.

**Check the proposed rule as well.** A [single rewrite](../03_FORMALIZATION/D0/Condensed/TwoVerifierContradictionSeams.lean)
can preserve a prediction even when two representatives of the same
region disagree. A finite cyclic counter can retain a periodic answer
after a saturating counter has lost it. Unbounded growth over all
frequencies does not settle an experiment with a frequency cutoff.
The arithmetic conclusion $s=2$ uses both $s\ge2$ and $s(s-1)/2\le1$.
Each restriction on the apparatus or the allowed modes needs a source.

**An additional normalization test.** Apply [§00.3](#003-admissible-measurement-skeleton) to a complete cut with two
alternatives of cost $c$ and $2c$, where $c>0$. Assume positive
multiplicative weights on the integer multiples of $c$ and require the
weights of the two alternatives to sum to one. Writing $p=w(c)$ gives
$p+p^2=1$, so $p=\varphi^{-1}$ and $w(nc)=p^n$. At this *fixed*
unit, the pair $(2c,4c)$ has sum $p^2+p^4=7-4\varphi<1$. If the unit
is free, take $c'=2c$ and **rescale the weight** to $w'(nc')=p^n$. This restores normalization. The calculation
leaves the absolute price, the choice of exhaustive cut and the two-use
rule open. Extending the weight to arbitrary real costs needs a further
condition such as monotonicity. Compare the [finite checks at depths 1 through 8](../04_CERTIFICATES/vp_track3_endogenous_action_unification.py#L130-L159)
and [the price of a history](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0330a-work-and-information-along-a-history).


### Waves 1–3 Formalization Chain (Status Sync)

The operational entry contract connects directly to three verified Lean 4.30 formalization waves (zero `sorry`, zero custom axioms, zero `native_decide`; external review status remains `GR_closed=false`):

- **Wave 1 (Execution Core & 74-Row Bridge)**: [QuaternionPriceDeterminant](../03_FORMALIZATION/D0/Foundation/QuaternionPriceDeterminant.lean), [GoldenClockHarmonics](../03_FORMALIZATION/D0/Foundation/GoldenClockHarmonics.lean), [KLEarlyReceiptRigidity](../03_FORMALIZATION/D0/Foundation/KLEarlyReceiptRigidity.lean), and [Lattice74ToEinsteinCoreFamily](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean) (`vp_wave1_foundation_execution_and_74_bridge.py`).
- **Wave 2 (Curved 4D Spin-Dirac & Local Seeley–DeWitt)**: [CurvedSpinDiracLichnerowiczSeeleyDeWitt](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean) (`vp_wave2_curved_spin_dirac_lichnerowicz.py`).
- **Wave 3 (Prospective `Cost - Info` & Commuting 12D SM Gauge-Ward)**: [ProspectiveCostInfoAndTwoTickArrow](../03_FORMALIZATION/D0/Foundation/ProspectiveCostInfoAndTwoTickArrow.lean) and [CommutingSMGaugeAndSpinDiracWard](../03_FORMALIZATION/D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean) (`vp_wave3_prospective_dynamics_and_sm_ward.py`).
