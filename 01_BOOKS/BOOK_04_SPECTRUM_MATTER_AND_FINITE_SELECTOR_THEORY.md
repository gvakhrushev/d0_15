# BOOK 04 — Spectrum, Matter, and Finite Selector Theory

Three questions separate a finite calculation from a particle prediction. See also the [selector tests](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0532-open-choices-of-exponents-and-selectors).

1. **What is the state?** Give the space, transition and detector. Explain which records survive.
2. **What selects the state?** Give the admissible alternatives and a score fixed before comparison. Show why this score applies.
3. **What is measured?** Supply the map to an observable and the calibration. [Two scalar fields](#0425-distinguishing-a-matter-weight-from-a-volume-term) illustrate when a relative weight can be measured. [Three pairs of readings](#0426-two-wave-equations-from-the-shape-of-a-curve) test both waves on a regular field curve.

For example, the two cycles of lengths four and three give two exponents. Assigning them to three particles still needs another datum ([§04.8](#048-charged-leptons-as-a-concrete-finite-variational-selector-family)). A degree count alone cannot supply it.

**Standard-language guide.** A carrier is the state space, a selector chooses a minimizer, and a passport states the assumptions for comparison with data. See the [vocabulary](../02_REGISTRY/VOCABULARY.md), [claims](../02_REGISTRY/claims.csv) and [explicit assumptions](../02_REGISTRY/assumptions.csv). The [16 open tests for this book](../02_REGISTRY/REVIEW_TESTS.md#book-04) give alternatives to check before fitting data.

## 04.0 Active matter sector law

For a proposed matter mode, test the terminal condition and the magnitude of the feedback factor on a unit vector $\psi_j$. To test proximity to a pole of $(I-zF_N)^{-1}$ also retain the phase.

```text
F_N psi_j = r_j psi_j
|z r_j| approx 1  (magnitude only)
P_term psi_j = psi_j
R_N = D_N^dagger D_N
```

With $L=(I-P)UP$ on the retained subspace, [Book 03 §03.3.2](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0332-the-closed-feedback-action-component) gives $F_N=L^\dagger L$ and $0\le r_j\le1$. For $r_j>0$ the feedback pole is at $z=1/r_j$. To probe it use $0<\lvert1-zr_j\rvert\le\epsilon$ with $0<\epsilon<1$ fixed beforehand. The magnitude test alone accepts $zr_j=-1$ where the denominator is 2. $P_{\rm term}$ selects the terminal space. The [detector response](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#020-active-mathematical-spine) $R_N$ equals $F_N$ for $D_N=L$ and need not do so for other detectors.

### Resonance law

With an orthogonal projection $P$ and a unitary $U$, use the compression $U_{\rm eff}=PUP$ on the retained subspace. For a nonzero eigenvalue $\lambda$,

```math
U_{\rm eff}\psi=\lambda\psi,\qquad
\lambda=e^{-\Gamma+iE},\qquad
E=\arg\lambda\pmod{2\pi},\quad \Gamma=-\log|\lambda|\ge0.
```

The compression is contractive, so $\lvert\lambda\rvert\le1$. Here $E$ is a phase per tick. The amplitude decays by $e^{-\Gamma}$ and the squared norm by $e^{-2\Gamma}$ per step on this mode. Assigning physical energy and width requires a clock and conventions.

For a block Hamiltonian, $E$ below denotes a spectral parameter outside the spectrum of $H_{QQ}$, where $Q=I-P$. In $H\psi=E\psi$ solve $Q\psi=(E-H_{QQ})^{-1}H_{QP}P\psi$. Substitution into the retained equation gives $H_{\rm eff}(E)P\psi=E P\psi$ with

```math
H_{\rm eff}(E)=H_{PP}+H_{PQ}(E-H_{QQ})^{-1}H_{QP}.
```

Read poles from the [specified resolvent](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02cvftv5-refined-feedback-bounds-and-compressed-pole-discipline). The same eigenmode gives $1/\lambda$ for $(I-zU_{\rm eff})^{-1}$ and $\lambda$ for $(zI-U_{\rm eff})^{-1}$. A large leakage response alone does not specify a complex resonance.

### A neutral leakage scale

Book 02 defines a signed difference.

```math
\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}
=-156109/5+(289442/15)\varphi\approx-0.0004152168623564.
```

The nonzero coefficient of the irrational $\varphi$ proves that the difference is nonzero. The [exact bounds](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law) are $-\varphi^{-16}<\Delta_\alpha<0$ (`D0-DELTA-ALPHA-EXACT-001`, `D0-DELTA-ALPHA-SEAM-CLOSED-001`).

For an isolated amplitude equal to this difference, a unit quadratic detector gives

```math
P_{\rm sterile}:=\Delta_\alpha^2
=\frac{303106850293-187330335704\varphi}{225}
\approx 1.724050427851\times10^{-7}.
```

Use $(a+b\varphi)^2=(a^2+b^2)+(2ab+b^2)\varphi$ before evaluating decimals. The [certificate](../04_CERTIFICATES/vp_neutrino_delta_alpha_norm_square.py) checks the rational coordinates of the [square in §02.13.7](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02137-laboratory-isolation-operator-lemma). [`p_sterile_in_qphi`](../03_FORMALIZATION/D0/Spectral/AlphaFeshbachDixmierOwner.lean#L60-L75) quantifies over real coefficients and supplies these specific witnesses. Direct floating-point subtraction of the large terms loses precision. Sign blindness alone would allow a fourth power. With a reference amplitude a linear interference term is possible.

Multiplying by the electron rest energy of Book 03 gives a [one-mode comparison](../04_CERTIFICATES/vp_neutrino_mass_passport.py) of about $0.0881$ eV. This assignment (`D0-NEUTRINO-MASS-PASSPORT-001`) needs further maps to a beta-decay mass or a sum over eigenstates.

The [reference energy](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) for that comparison is $510998.9506917533$ eV. The [moment calculation](../03_FORMALIZATION/D0/Spectral/DeltaAlphaMoment.lean#L34-L72) uses given coefficients (`D0-DELTA-ALPHA-MOMENT-001`, `D0-ALPHA-MU2-FULL-LEDGER-001`). Under `ASSUMP-LINDEMANN-LNPHI` the [inverse-log obstruction](../03_FORMALIZATION/D0/Spectral/DeltaAlphaResidueBlocked.lean#L55-L69) excludes $1/\log\varphi$ from $\mathbb Q(\varphi)$ (`D0-CVFT-F1`). The [conditional residue statement](../03_FORMALIZATION/D0/Bridge/DixmierTraceBridge.lean#L14-L26) requires the operator and multiplicity identification (`D0-DIXMIER-RESIDUE-OWNER-001`). On [the geometric tower](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02151-finite-feshbach-and-the-profinite-tower) the partial sums are bounded while the logarithm diverges, giving zero. None of these steps selects a neutrino detector.

### Winding and charge

Consider a connected graph as a one-dimensional complex. Set the phases on a spanning tree to one by a vertex gauge transformation. Each remaining edge carries an independent cycle phase. For $b_1=|E|-|V|+1$ the two coefficient choices give

```math
H^1(G;U(1))\cong U(1)^{b_1},\qquad
H^1(G;\mathbb Z)\cong\mathbb Z^{b_1}.
```

On a single cycle the holonomy can be any $e^{i\theta}$. Integer winding instead counts turns of a continuous circle map. Likewise, a character $e^{i\theta}\mapsto e^{iq\theta}$ is single-valued only when $q$ is an integer in the chosen unit. One must specify which object represents physical charge. Filling triangles would change the complex and the relevant cycles.

### Which integer does a golden power determine?

On $\mathbb Z[\varphi]$, one integer map is the sum over the two real embeddings.

```math
\operatorname{Tr}(\varphi^k)=L_k=\varphi^k+\psi^k,\qquad \psi=-1/\varphi.
```

The recurrence $L_{k+2}=L_{k+1}+L_k$ with $L_0=2,L_1=1$ gives $1,3,4,7,11,18$ for $k=1,\ldots,6$. For positive indices the first primes are 3, 7 and 11. For the [toral matrix of Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0323-k91113-torus-shell-interpretation) the eigenvalues are $-\varphi,-\psi$, giving the signed trace $(-1)^k L_k$. The field norm $N(a+b\varphi)=a^2+ab-b^2$ has $N(1)=1$. Even $2N$ agrees with the trace at 1 but gives $-2$ at $\varphi$.

To prove uniqueness, specify the class of maps. Conjugation-invariant additive maps to $\mathbb Z$ with $f(1)=2$ satisfy $2f(\varphi)=f(\varphi)+f(1-\varphi)=2$. Additivity then gives $f(a+b\varphi)=2a+b$, the trace. Dropping additivity admits $2N$ with the same normalization. Using primes from the sequence as mixing denominators is a further model choice.

### Supports and selectors

Over $\mathbb C$, for a three-dimensional shell the tensor cube has dimension 27. Averaging permutations over $S_3$ projects onto symmetric tensors. Its image has dimension $\binom{5}{3}=10$ by counting unordered triples. The choice of shell and detector still requires a representation of the physical states (`D0-FINITE-SPECTRAL-TRIPLE-REPRESENTATION-PASSPORT-001`). See [§04.14](#0414-baryon-4056-carriers-and-anonymous-poles) for spin and flavour.

| Question | Finite result |
|---|---|
| Why these window sizes? | [Combinatorial origins](../03_FORMALIZATION/D0/Matter/Book04CombinatorialSelectorOrigins.lean) give centered spans 71, 613 and 39 for radii 35, 306 and 19. |
| What is unique? | [Centered supports](../03_FORMALIZATION/D0/Matter/Book04CenteredSupportSelectors.lean) have a unique midpoint for the chosen radius. [Full supports](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean) use the supplied target in the score. |
| What fixes an overlap matrix? | [CKMBasisOrigin](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean) checks uniqueness with both ordered bases already chosen. |
| What makes a mass comparison? | Sections 04.13–17 specify the required transfers, including the meson defect and scalar projector. |

#### What remains free

**Representation.** On $\mathbb C^{33}$ use the graph automorphisms of $K(9,11,13)$. The three zone constants form a trivial component of multiplicity three. Each zero-sum zone gives one standard component of dimension 8, 10 or 12. In a nonzero invariant subspace of such a component choose a nonzero vector and exchange two unequal coordinates. Subtracting the result produces a multiple of a coordinate difference. Its orbit spans the zero-sum space, proving irreducibility. Distinct dimensions separate the three components. Thus the commutant is $M_3(\mathbb C)\oplus\mathbb C^3$ with [block dimensions](../03_FORMALIZATION/D0/Extensions/RawCommutantWedderburn.lean#L28-L57) $9+1+1+1=12$ (`D0-RAW-READOUT-CATEGORY-001`, `D0-RAW-COMMUTANT-WEDDERBURN-001`).

Each graph automorphism preserves degree. Vertices of the same degree have identical neighbours, so all permutations within each part are possible. For an ordered pair, its two part labels and the equality of its entries determine its orbit. There are three diagonal classes, three off-diagonal classes within parts and six across parts. A commuting matrix is constant on each orbit, giving the same dimension 12. The [finite check](../04_CERTIFICATES/vp_raw_self_reading_actual_aut_group.py) generates the action on all $33^2$ ordered pairs.

On the multiplicity space the full rational matrix algebra has dimension 9 (`D0-REPRESENTATION-RECONSTRUCTION-MAXIMALITY-NOGO-001`). Commuting with $\operatorname{diag}(24,22,20)$ leaves the [three independent diagonal entries](../03_FORMALIZATION/D0/Representation/TypedRepresentationFunctor.lean#L48-L100), since each off-diagonal entry is killed by a nonzero degree difference. In a grading eigenbasis with $p$ positive and $q$ negative signs, a matrix unit commutes with the grading exactly when its two signs agree. The count including the three simple summands is $p^2+q^2+3$. It takes values 8 and 12 on $p+q=3$, and [two signatures agree in count precisely up to exchange](../03_FORMALIZATION/D0/Representation/CompletionResidualCollapse.lean) (`D0-POSTCORE-REPRESENTATION-EXTENSION-NOGO-001`).

**Which symmetry?** The [minimum 8](../03_FORMALIZATION/D0/Extensions/GradingMinimalCompletion.lean#L15-L40) occurs at both $(2,1)$ and $(1,2)$. Choosing this count as an objective and identifying the two minima remain open (`D0-GRADING-MINIMAL-COMPLETION-SELECTION-001`). If [both signs are required](../03_FORMALIZATION/D0/Synthesis/RepresentationAndCirculationCanonicity.lean#L54-L72), every remaining signature gives 8 without minimization. A rational involution commuting with the degree operator has three diagonal signs. Permuting them preserves the count. Requiring the operator itself to be fixed under every permutation leaves only $\pm I$, both with count 12. [The proof](../03_FORMALIZATION/D0/Extensions/GradingNeutralCurrentConstruction.lean) uses `degree_commutant_diagonal` and `compatible_diagonal_signs` (`D0-GRADING-NEUTRAL-CURRENT-MAXIMALITY-NOGO-001`). Graph automorphisms already fix each part constant, so the extra permutations need their own justification. In the [classification](../03_FORMALIZATION/D0/Representation/GenerationGradingPresentCoreMaximality.lean#L45-L74) scene parity gives 12. Transporting a grading with two positive signs and one negative sign gives 8 for every bijection. The physical reason for this transport remains open (`D0-GENERATION-GRADING-PRESENT-CORE-MAXIMALITY-NOGO-001`).

**Lepton branches.** A permutation consisting of a four-cycle and a disjoint three-cycle has order 12 and no fixed point on the seven-element set. Their orbit indicators are fixed vectors. Reading one value per orbit gives only two labels for three generations (`D0-LEPTON-BRANCH-SELECTOR-MAXIMALITY-NOGO-001`, `D0-POSTCORE-LEPTON-SELECTOR-MAXIMALITY-NOGO-001`). See [the cardinality proof](../03_FORMALIZATION/D0/Extensions/LeptonBranchFixingNoGo.lean), `vp_lepton_branch_fixing_operator_nogo.py` and `D0-LEPTON-BRANCH-FIXING-OPERATOR-OWNER-001`.

In $Q_8$ two elements square to $1$ and six to $-1$. On the ordered terminal sectors $E_0,E_4,E_3$ the corresponding trace triples are $(1,4,3)$ and $(1,-4,3)$. Their [weighted means](../03_FORMALIZATION/D0/Representation/TypedRepresentationFunctorClassification.lean#L39-L65) are $(1,-2,3)$. Counting the negative sector in the $q$ slot gives $(2,1)$ and counting it in the $p$ slot reverses the pair. The count cannot recover this [orientation](../03_FORMALIZATION/D0/Representation/CompletionResidualCollapse.lean#L32-L56) (`D0-COMPLETION-RESIDUAL-COLLAPSE-001`). Neither `D0-CANONICAL-SELF-READING-FUNCTOR-001` nor `D0-RAW-SELF-READING-EXTRACTIONS-001` selects this convention. The additional inputs in `D0-X5` supply $(2,1)$ under `D0-X5-G` (`D0-X5-GRADING-CONTRACT-001`) and $(0,1/4,1/3)$ under `D0-X5-LEPTON-CONTRACT-001`.

## 04.U Matter as defects and gap-labeled spectra of the φ-quasicrystal hull

Which probes can see a proposed neutral phason? On the 33-site scene, let $v$ be a rational profile in the adjacency kernel. Its sum in each zone vanishes by [the kernel criterion](../03_FORMALIZATION/D0/Spectral/DarkArchiveStructure.lean#L55-L82). A linear reading $\sum_i c_i v_i$ vanishes for every such $v$ exactly when the coefficients $c_i$ are constant in each zone. Sufficiency follows by summing per zone. For necessity, use $v=e_i-e_j$ inside one zone. Its reading is $c_i-c_j$ ([`archive_invisible_iff`](../03_FORMALIZATION/D0/Matter/NeutrinoPhasonWaves.lean#L22-L74)).

[The three operator tests](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L142-L155) identify insufficient data. The nucleon line alone does not supply a multiplet. The generation-blind lower Hodge lift with tension seed 400 cannot distinguish the required meson channels. A scalar transfer needs a projector that preserves the Yukawa leg.

## 04.1 Role of the matter book

Books 01–03 supply a scene, response calculus and action proposals. To make a matter comparison, specify the operator acting on the support. The sector projection programme remains open (`D0-CVFT-001B`). The three proposed uses below share the [historical label](../02_REGISTRY/aliases.csv#L22) `D0-CVFT-005`.

| Sector | Space to examine | Further question |
|---|---|---|
| scalar | rank-two feedback subspace | Which scalar projection and Yukawa map? |
| meson | defects on one-cochains | How does the wall fluctuation reach the detector? |
| baryon | permutation sectors of a tensor cube | Which transfer has the proposed poles? |

Use $F=PU^\dagger QUP$ for leakage, $R=D^\dagger D$ for readout and an effective transfer for complex resonances. Before identifying two operators, compare their domains and calibrations. A choice of transfer must specify the retained subspace and clock.

### 04.1.SPINE The rank-three split

In $K(9,11,13)$ the adjacency $A$ maps every vector to one constant on each zone. Let $\mathcal R$ be the span of the three zone indicators. In that basis its restriction has matrix

```math
A|_{\mathcal R}=\begin{pmatrix}0&11&13\\9&0&13\\9&11&0\end{pmatrix},
\qquad \det(A|_{\mathcal R})=2\cdot9\cdot11\cdot13=2574.
```

Thus the image equals $\mathcal R$. The orthogonal complement is the direct sum of three zero-sum subspaces of dimensions 8, 10 and 12. Adjacency kills each, giving $\dim\ker A=30$ (`D0-SCENE-DARK-ARCHIVE-STRUCTURE-001`). Inside $\mathcal R$ there is a different [one plus two split](../03_FORMALIZATION/D0/Integration/V15/RawZone.lean#L108-L149) (`D0-ZONE-NEUTRAL-ACTIVE-SPLIT-001`). With $D_W=\operatorname{diag}(24,22,20)$ the commutator $C=[D_W,A\vert_{\mathcal R}]$ kills $(143,-234,99)^\top$ and $-C^2/2840$ projects onto the complementary plane in the metric $\operatorname{diag}(9,11,13)$. This neutral line lies in the image of $A$.

For transport $J(x)=Ax$ these 30 directions are invisible. A spectral trace can still count them. For example, $\operatorname{Tr}e^{-tA^2}$ includes 30 terms equal to one. Calling them dark matter would require specifying which physical detectors and interactions continue to miss them.

### 04.1.START The first shell and a counting assumption

The shell model assigns separate addresses to four roles (Book 03 [§03.23](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0323-k91113-torus-shell-interpretation)) and five operations — code, canonization, test, history and access. With disjoint sets the sum is $4+5=9$. Taking the smallest positive step preserving orientation then gives $9,11,13$. Separating the operations requires five addresses under that encoding rule. It does not require the two sets to be disjoint.

For a different count, suppose each of the five coordinates independently has order $R$ choices and a positive fraction of tuples are allowed. Then $`\#\Omega(R)\asymp R^5`$. Merely naming five operations does not establish independence or explain a decay rate.

### 04.CVFT.F3 Which baryon poles?

For the three-dimensional shell, let $P_\sigma$ permute tensor factors. The average $\Pi=\frac16\sum_{\sigma\in S_3}P_\sigma$ projects the 27 ordered triples onto the ten symmetric states. In the [finite test](../04_CERTIFICATES/vp_cvft_baryon_s3_scaffold.py) (`D0-CVFT-F3`), choose a transfer $PUP$. Let $B$ have orthonormal columns spanning the chosen image, so $B^\dagger B=I$ on the smaller space. Set

```math
C=B^\dagger PUPB,\qquad q(\zeta)=\det(I-\zeta C).
```

A nonzero eigenvalue $\lambda$ gives a resolvent pole at $1/\lambda$. A zero eigenvalue gives none at finite $\zeta$. Padding the matrix with the discarded complement would add artificial zero eigenvalues. For a detector matrix element, test whether the singular part survives projection. For example, the second coordinate misses the pole at $1$ of $C=\operatorname{diag}(1,0)$.

### 04.CVFT.F3b Two spin and flavour projections

Give each slot a three-state flavour and a two-state spin. In dimension $6^3=216$ group all three flavour indices first, then the three spin indices. Apply permutations independently or together.

```math
\Pi_{40}=\Pi^{\rm flavour}_{S_3}\otimes\Pi^{\rm spin}_{S_3},
\qquad
\Pi_{56}=\frac16\sum_\sigma P_\sigma^{\rm flavour}\otimes P_\sigma^{\rm spin}.
```

The first rank is $10\cdot4=40$. The second is $\binom{8}{3}=56$. Independent symmetry implies simultaneous symmetry, so $\Pi_{56}\Pi_{40}=\Pi_{40}=\Pi_{40}\Pi_{56}$. The difference $\Pi_{56}-\Pi_{40}$ is therefore a rank-16 orthogonal projector. [Lean](../03_FORMALIZATION/D0/Matter/BaryonSpinFlavourRanks.lean#L20-L42) counts sorted triples (`D0-CVFT-F3B`). The [matrix check](../04_CERTIFICATES/vp_cvft_baryon_spin_flavour_40_56.py) tests the projections. Orthogonal projection and unitary evolution are contractions. A strict estimate on any subspace requires loss of norm for each of its nonzero vectors.

### 04.CVFT.F3c The example and its physical scope

The Core-13 model identifies the three flavour axes with $|9\rangle,|11\rangle,|13\rangle$. The [pole calculation](../04_CERTIFICATES/vp_baryon_40_56_anonymous_poles.py) uses $P=I$ and the signed shift $U_{i,i+1\bmod216}=-1$ for $3\mid i$ and $+1$ otherwise. Number the states from 0 in lexicographic order with the eight spin triples varying fastest. This ordering is part of the test operator. For the orbit indicator matrix $M$, $D=M^\top M$ is diagonal. For $B=MD^{-1/2}$ and $K=M^\top UM$, $B^\dagger UB=D^{1/2}(D^{-1}K)D^{-1/2}$. The matrix $D^{-1}K$ has rational entries, so one can compute the polynomial exactly, even though the compression is nonsymmetric.

| Image dimension | Zero multiplicity | Degree of $q$ | Distinct finite poles |
|---:|---:|---:|---:|
| 40 | 12 | 28 | 24 |
| 56 | 12 | 44 | 38 |

Reverse the coefficients of the characteristic polynomial to get $q$. Its degree is the image dimension minus the algebraic multiplicity at zero. The [degree of its square-free part](../04_CERTIFICATES/vp_baryon_40_56_anonymous_poles.py#L67-L92) counts distinct finite poles. These counts apply to the stated shift (`D0-BARYON-POLES-001`). A physical assignment needs the evolution, state labels, scale and width convention fixed independently of any mass ordering.

## 04.2 The theorem owners used by this book

Use these files to check the hypotheses of a result before applying it. In particular the Born calculation takes a positive total response. To obtain a squared amplitude, the quadratic form, phase symmetry and unit calibration enter separately.

| Question | Source |
|---|---|
| Which probabilities are fixed? | [Finite Born rule](../03_FORMALIZATION/D0/Core/BornFinite.lean) and [quadratic calibration](../03_FORMALIZATION/D0/Core/BornQuadraticResponse.lean) |
| What makes a minimizer unique? | Inspect the strict inequalities in [StrictSelectorCertificate](../03_FORMALIZATION/D0/Matter/FiniteSelector.lean) and [Book04SelectorClaim](../03_FORMALIZATION/D0/Matter/Book04Selectors.lean). Then check the [actual scores](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean). |
| What follows from the choice of bases? | [CKM mismatch](../03_FORMALIZATION/D0/Matter/CKMBasisMismatch.lean), [generation selector](../03_FORMALIZATION/D0/Matter/GenerationSelectorOrigin.lean), [overlap response](../03_FORMALIZATION/D0/Matter/GenerationOverlapResponseOrigin.lean) |
| What changes with the number of copies? | [Multiplicity](../03_FORMALIZATION/D0/Matter/GenerationMultiplicity.lean), [anomaly preservation](../03_FORMALIZATION/D0/Matter/GenerationAnomalyPreservation.lean), [archive stress](../03_FORMALIZATION/D0/Matter/ArchiveStressCoupling.lean#L8-L45) proportional to the anomaly sum and zero when it vanishes |
| Which data are missing for a mass? | [Operator boundaries](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean), [meson transfer](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean) |
| Which finite gauge examples are available? | [Nonnegative squared commutator](../03_FORMALIZATION/D0/Gauge/NonAbelianSeamObstructionGap.lean#L20-L40) and [different interface weights with the same sum](../03_FORMALIZATION/D0/Matter/TickS3BaryonAsymmetry.lean#L28-L51) |

### The spectral operator the matter book reads from

Let $n=(9,11,13)$ and $d_i=33-n_i$, so the zone degrees are $(24,22,20)$. Write $D$ for the diagonal degree matrix. We use

```math
L_{\rm sym}=I-D^{-1/2}AD^{-1/2}
=D^{1/2}(I-D^{-1}A)D^{-1/2}.
```

The random-walk Laplacian has the same spectrum by similarity. A symmetric eigensolver is valid on $L_{\rm sym}$. Applying it directly to the nonsymmetric matrix can change the answer.

On the normalized zone indicators the matrix $S=I-L_{\rm sym}$ has zero diagonal and entries $\sqrt{n_i n_j/(d_i d_j)}$ off the diagonal. Its determinant on that space is $2\prod_i(n_i/d_i)=39/160$ and its trace is zero. Since $\sum_i n_i d_i=718$, the unit eigenvector at $S$ eigenvalue 1 is $D^{1/2}\mathbf1/\sqrt{718}$. The other two eigenvalues of $L_{\rm sym}$ on that space therefore have sum 3 and product $2+39/160=359/160$.

The 30 within-zone differences give eigenvalue 1 for $L_{\rm sym}$. The complete spectrum with multiplicities is

```math
0,\quad 1^{(30)},\quad
\lambda_\pm=\frac32\pm\frac{\sqrt{10}}{40}.
```

Thus $160\lambda_\pm^2-480\lambda_\pm+359=0$ (`D0-SCENE-ACTIVE-EIGENVALUES-001`, `vp_scene_active_eigenvalues_exact.py`). The proposed rescaling by $\varphi^{-1}$ gives $0.8781911$ and $0.9759109$ for the pair. Neither a uniform population of the 30 modes nor a particle assignment follows from multiplicity.

## 04.3 What a selector proves

On a finite set $X$ suppose $`s(x_*)<s(x)`$ for each $`x\ne x_*`$. A second minimizer would violate that [strict inequality](../03_FORMALIZATION/D0/Matter/FiniteSelector.lean#L26-L46). For instance, on $0,\ldots,2R$ the [midpoint](../03_FORMALIZATION/D0/Claims/Book04Selectors.lean#L16-L36) is the only zero of $(2x-2R)^2$ (`D0-BOOK04-SELECTORS-001`). The [three radius formulas](../03_FORMALIZATION/D0/Matter/Book04CombinatorialSelectorOrigins.lean#L11-L54) give $35,18\cdot17,2\cdot10-1$ (`D0-BOOK04-SELECTORS-002`). The proof fixes the minimizer **given the score and support**. To explain a physical selection, derive both from the admissible preparation. Then identify how the selected mode is read.

For a basis mismatch the same distinction applies twice. For two ordered orthonormal bases the overlap has entries $\langle u_i,v_j\rangle$. The [selector example](../03_FORMALIZATION/D0/Matter/GenerationOverlapResponseOrigin.lean#L73-L96) establishes noncommutation. Numerical entries still require the bases. Its response, the observable derived from that response and the data used to test it have separate assumptions.

## 04.4 Matter as defects and gap-labeled spectra over the φ-quasicrystalline hull

The model treats a phason as a change in the internal position of a cut-and-project window. This interpretation needs a link between the hull and the actual detector. The [search over five operators](../04_CERTIFICATES/vp_canonical_operator_search.py) (`D0-CANONICAL-OP-001`) declares which choices are missing. In the [Lean model](../03_FORMALIZATION/D0/Spectrum/GenerationSpectralRays.lean#L12-L34) `isCanonical` is false by definition for these five (`D0-GENERATION-RAYS-001`). This leaves other operators untested.

### 04.4.1 Phason-mode generations and baryon S3

[PhasonStrainGenerations](../03_FORMALIZATION/D0/Matter/PhasonStrainGenerations.lean) takes the three shell labels as modes. Their ordered triples number 27 and their sorted triples 10 (`D0-QUASI002-PHASON-STRAIN-GENERATIONS-BARYON-001`). Separately, the [projective line](../03_FORMALIZATION/D0/Spectrum/BranchDefectProjectiveGeneration.lean#L33-L53) over $`\mathbb F_2`$ has three rays because all three nonzero vectors represent distinct rays. The given defect action cycles them (`D0-GEN-INDEX-001`). Equal counts alone do not identify these two sets. [GenerationMultiplicity](../03_FORMALIZATION/D0/Matter/GenerationMultiplicity.lean) uses a three-element branch index and replicates charges over it (`D0-MATTER-REP-001`).

**Does a budget give three independently?** The proposed ratio is $I_n=L_n/(9n)$. The Lucas recurrence gives

| $n$ | 9 | 10 | 13 | 14 | 15 | 16 | 17 |
|---|---:|---:|---:|---:|---:|---:|---:|
| $L_n$ | 76 | 123 | 521 | 843 | 1364 | 2207 | 3571 |
| $I_n$ | 0.938 | 1.367 | 4.453 | 6.690 | 10.104 | 15.326 | 23.340 |

For $n\ge1$ the budget $L_n\le9n$ first fails at 10. The first eight terms are $1,3,4,7,11,18,29,47$. A threshold of ten in the ratio would give 15, but would require its own explanation. This test supplies no independent count of generations.

**Orbit averages.** [The 30 adjacent swaps](../03_FORMALIZATION/D0/Foundation/InvariantMinimal.lean) connect each zone and preserve degree. [InvariantGenerationBridge](../03_FORMALIZATION/D0/Claims/InvariantGenerationBridge.lean) sums over each orbit and divides by its size. The two matrices agree entrywise since the orbit of each vertex is exactly its zone. Squaring preserves each zone average. Each block contributes its size times its reciprocal to the trace, giving three. Book 01 [§01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#L1333-L1366) explains which observable algebras must contain its image (`D0-P-INVARIANT-MINIMAL-001`). Identifying the three lines with physical generations still requires a map (`D0-INVARIANT-GENERATION-BRIDGE-001`).

**What is independent of the choice?** Compare [two invariants](../03_FORMALIZATION/D0/Synthesis/RepresentationAndCirculationCanonicity.lean#L227-L232) (`D0-REPRESENTATION-AND-CIRCULATION-CANONICITY-001`). All [six bijections](../03_FORMALIZATION/D0/Synthesis/RepresentationAndCirculationCanonicity.lean#L147-L173) between the three terminal sectors and these three lines preserve the count 8 in [the grading test](#what-remains-free). Separately, a nonzero rational [current constant on each oriented zone pair](#from-graph-currents-to-charges) with zero divergence has [ratio](../03_FORMALIZATION/D0/Synthesis/RepresentationAndCirculationCanonicity.lean#L200-L222) $x/y=13/9$. This leaves both the magnitude and the direction of circulation free.

### 04.4.2 Mesons as phason domain walls

[The wall model](../03_FORMALIZATION/D0/Matter/MesonPhasonDomainWalls.lean) uses ordered pairs of different shell labels. There are $3\cdot2=6$. Replication over the three-element generation index gives [18 wall and generation pairs](../03_FORMALIZATION/D0/Matter/MesonPhasonDomainWalls.lean#L38-L56). The [finite check](../04_CERTIFICATES/vp_phason_domain_wall_mesons.py#L14-L33) also tests a 50-site chain (`D0-QUASI007-MESON-PHASON-DOMAIN-WALLS-001`). The proposed lower Hodge value 400 is a tension seed. The fluctuation operator still needs a strain profile and boundary conditions.

### 04.4.3 Meson K0 Gap-Labeled fluctuation spectrum

The [finite example](../04_CERTIFICATES/vp_phason_domain_wall_mesons.py) uses a Dirichlet chain with diagonal $2+\sin(\pi j/49)$ for $0\le j<50$ and adjacent entries $-1$. The run gives 44 spacings above 0.05. The check requires at least one and compares the first level against a flat profile at the same seed 400. To establish a stable gap, identify the operator family on the hull and track a spectral projection under refinement. Computing its topological label is open (`D0-MESON-K0-001`).

[The golden gap arithmetic](../03_FORMALIZATION/D0/Claims/KTheoryGapModule.lean) in $`p=\varphi^{-1}`$ proves $p+p^2=1$ and $0<p<1$. [The interface](../03_FORMALIZATION/D0/Matter/KTheoryGapLabeling.lean) stores flags in a canonical structure. Neither constructs the missing spectral projection. A mass assignment would need a further transfer.

### 04.4.4 CKM as noncommutative phason holonomy

The [finite holonomy example](../03_FORMALIZATION/D0/Matter/CKMPhasonHolonomy.lean) starts with a radial adjacency and a diagonal drift. In the [rational model](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L70-L99) the drift diagonal is $(1,(a+1)/2,a)$ with $a>1$. Unit hopping between the first two sites gives commutator entry $(0,1)$ equal to $(a+1)/2-1=(a-1)/2$. Separately the transport is given by

```math
U=\frac15\begin{pmatrix}3&4&0\\-4&3&0\\0&0&5\end{pmatrix}.
```

Its rows are orthonormal and the first row of the entrywise squared response is $(9/25,16/25,0)$. This supplies a non-permutation example. The commutator alone does not select the angle.

The three interfaces form a triangle with cycle rank $3-3+1=1$. Identifying this cycle with the phase in the [three-angle CKM convention](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-ckm-matrix.pdf) requires a map to a complex mixing matrix. The static ratio $M_{ij}={\rm shared}/\sqrt{{\rm cap}_i{\rm cap}_j}$ gives a proposed comparison. A poor fit would exclude that choice alone.

A fourth generation requires a fourth zone only under an additional assignment rule. The exclusion of a new zone type remains `D0-TOWER-STOP-NOEXT-001`.

### 04.4.5 CKM K-class and oriented CP area

[The finite check](../04_CERTIFICATES/vp_ckm_phason_holonomy_k0.py) distinguishes loop reversal from CP violation (`D0-QUASI009-CKM-PHASON-HOLONOMY-001`). For a unitary three-family matrix the [area of a unitarity triangle](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-ckm-matrix.pdf#page=2) is half the magnitude of the Jarlskog invariant. In this convention $U_{11},U_{22}$ denote the first two diagonal entries. For the real $U$ above, the imaginary part of $U_{11}U_{22}\overline{U_{12}U_{21}}$ vanishes. Also, $\operatorname{Tr}[A,D]=0$ for all finite matrices. Neither a sign assigned to a reversal nor this trace computes a nonzero CP area. Constructing the proposed K-class and its physical readout remains open (`D0-CKM-K0-001`, [§04.10](#0410-ckm-basis-selection-and-mixing)).

### 04.4.6 CKM↔PMNS hierarchy inversion from rank-nullity

The nonzero adjacency eigenvalues are approximately $21.8374,-9.7583,-12.0791$. Their separations matter only in relation to a perturbation. A bound on subspace rotation requires a mismatch and an isolated spectral gap (`D0-CKM-DAVIS-KAHAN-GAP-BOUND-001`).

For a unit $H_u$ eigenvector $x$ at $\lambda$, put $H_d=H_u+V$ with both matrices Hermitian. Let $P_d$ select the corresponding spectral cluster of $H_d$. If all omitted eigenvalues of $H_d$ are at distance at least $\gamma>0$ from $\lambda$, expansion in its eigenbasis gives $`\gamma\|(I-P_d)x\|\le\|(H_d-\lambda I)x\|=\|Vx\|`$. Use this [separation between the two spectra](../03_FORMALIZATION/D0/ParallelClosure/FiniteDavisKahanGapBound.lean#L52-L60). The [random trials](../04_CERTIFICATES/d0_ckm_mismatch_bound_verify.py#L32-L43) use the gap in $H_u$ alone, which can invalidate that bound. The 30-dimensional kernel permits equal bases with zero mixing even within the $8+10+12$ split. See [the CKM ambiguity](#0410-ckm-basis-selection-and-mixing) (`D0-CKM-OVERLAP-UNDERDETERMINATION-NOGO-001`) and [the separate PMNS proposal](#0455-the-units-modulo-44-and-the-cabibbo-comparison).

### 04.4.7 Window-sector fractional charges

The [signed window weight](../03_FORMALIZATION/D0/Physics/WindowFractionalCharge.lean#L19-L57) of a subset of three sectors is its cardinality divided by three, times the chosen sign. A subset of size one or two therefore gives $\pm1/3$ or $\pm2/3$. The empty and full subsets would also allow zero and $\pm1$. Physical charge requires justifying the partition, allowed subsets, normalization and sign map.

### 04.4.8 Window-offset chirality

A rational interval $[c-r,c+r]$ with $r\ge0$ is [invariant under inversion](../03_FORMALIZATION/D0/Physics/WindowOffsetChirality.lean#L28-L60) exactly when $c=0$. For $c>0$ the reflection of the right endpoint lies below the left one. For $c<0$ reflect the left endpoint instead. Identifying this asymmetry with weak chirality requires the action on a physical representation.

### 04.4.9 Neutrino as neutral bulk phason wave

To apply [§04.U](#04u-matter-as-defects-and-gap-labeled-spectra-of-the-φ-quasicrystal-hull) to a neutrino, identify both its mode and the actual electromagnetic probe. A single-site probe distinguishes $e_0-e_1$ from zero even though the mode belongs to the kernel. The proposed mass ratio $m_\nu/m_e\sim\Delta_\alpha^2$ needs a separate mechanism. A nonzero commutator on one space can vanish on another block. The four-state example of Book 03 does not identify a least positive eigenvalue on the 30-dimensional kernel.

## 04.5 Terminal matter triad

In the [photon model of Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#019-internal-causality-and-the-single-linetick-section), take the return $T_B^\gamma=I$, the defect $D_B^\gamma=T_B^\gamma-I$ and squared mass proportional to $`\|D_B^\gamma\gamma\|^2`$. With the usual energy assignment at frequency $\nu$ and $\omega=2\pi\nu$, this gives

```math
D_B^\gamma=0,\qquad m_\gamma=0,\qquad E_\gamma=h\nu=\hbar\omega.
```

Use the [electron reference](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) and the [half-gap](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0252-centered-half-gap-and-dimension-ladder) $\delta_0=(\sqrt5-2)/2$. The model proposes a neutral leakage fraction $\ell_\nu=\frac{\delta_0}{4}$.

Define the dimensionless electron factor $D_e^2=1+\delta_0/3$ used in [§04.17](#0417-photon-scattering-and-finite-resolution-comparisons). Substituting these two assignments gives $3(D_e^2-1)=4\ell_\nu=\delta_0$.

A common physical origin for the two assignments remains to be shown. The leakage fraction $\ell_\nu\simeq0.02951$ enters [a proposed splitting ratio](#049-neutrino-leakage-sector). The [single-mode mass comparison](#a-neutral-leakage-scale) uses the much smaller $\Delta_\alpha^2$. Neither supplies an exposure or a response for the [IceCube events in Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0845-icecube) (`D0-CVFT-F5`).

### 04.5.1 What follows from the prime edge count?

The scene has $9\cdot11+9\cdot13+11\cdot13=359$ edges. The number is prime. The suggested implication from primality to absence of continuous internal orbits fails for a vector space on these edges. For example, rotating the plane spanned by two edge coordinates while fixing the others gives a continuous orthogonal action in dimension 359. To exclude it one must specify the structure that allowed transformations preserve.

The count alone does not even determine the graph (`D0-EDGE359-SCENE-SELECTION-NOGO-001`). The triple $(7,10,17)$ also gives 359, with 34 vertices. [Fixing 33 vertices as well](../03_FORMALIZATION/D0/Synthesis/Edge359SceneSelectionBoundary.lean#L70-L97) recovers $(9,11,13)$ among complete tripartite graphs with parts in increasing order.

### 04.5.2 Capacity of a single address

If a channel must be recoverable from a single edge label, at most 359 labels can be distinguished. Two successive labels allow more words. A quantum claim about decoherence requires a state, dynamics and an interference test. A collision of labels alone is a failure of that encoding.

### 04.5.3 The companion blocks

In the proposed edge space take a direct sum of a 352-dimensional bulk and cyclic companion blocks $C_4(\lambda),R_3(\lambda)$. Each block shifts through a basis and multiplies by $\lambda$ on return. Its $`n`$th power is $\lambda I$ for $n=4,3$ respectively, and its characteristic polynomial is $z^n-\lambda$. Thus

```math
D_E(z,\lambda)=D_{\rm bulk}(z)(z^4-\lambda)(z^3-\lambda).
```

Over $\mathbb C$ the roots are $\lambda^{1/n}\xi_n^j$ with $\xi_n=e^{2\pi i/n}$ and $0\le j<n$. They coalesce at zero for $\lambda=0$. [Lean checks the cycles over the rationals](../03_FORMALIZATION/D0/Edge/RamificationFromUeEffCompanion.lean#L32-L55) (`D0-EDGE-RAMIFICATION-001`). For $\lambda\ne0$ their [projective orders](../03_FORMALIZATION/D0/Edge/HolonomyRamificationSeparation.lean#L158-L166) are 4 and 3 (`D0-PROJECTIVE-TERMINAL-RETURN-ORDER-001`). [Python checks the two factors](../04_CERTIFICATES/vp_lepton_puiseux_uniqueness_obstruction.py#L17-L40) and [a shifted example](../04_CERTIFICATES/vp_ramification_edge_ueff_companion.py#L16-L27) with centres 1 and $1/2$. The sum $352+4+3=359$ leaves their physical placement and the [assignment to leptons](#048-charged-leptons-as-a-concrete-finite-variational-selector-family) open.

### 04.5.4 Fibonacci fusion and the index comparison

For the rule $\tau\otimes\tau=1\oplus\tau$, a positive additive and multiplicative dimension satisfies $d^2=1+d$ and gives $d=\varphi$. Its square equals $(3+\sqrt5)/2$, also the $n=5$ index value in Book 01 [§01.21.3](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01213-the-index-calculation). This numerical identity does not construct a subfactor or a braiding on the edges. Relating the exponents or a Higgs projector to that structure remains open.

### 04.5.5 The units modulo 44 and the Cabibbo comparison

Take the return modulus $q_T=44=4\cdot11$. The Chinese remainder theorem gives

```math
G=(\mathbb Z/44)^\times\cong C_2\times C_{10}\cong C_2^2\times C_5,\qquad |G|=20.
```

In additive notation a subgroup containing $(x,y)\in C_2^2\times C_5$ contains $5(x,y)=(x,0)$ and hence $(0,y)$. Automorphisms permute the three nonzero vectors of $C_2^2$ transitively. Each primary part therefore occurs in a characteristic subgroup either in full or trivially. The possible orders are $1,4,5,20$. Element orders are $1,2,5,10$. Pairing inverses leaves the four self-inverse elements, whose product is one. [Lean checks the cardinalities, exponent and product](../03_FORMALIZATION/D0/Claims/Window44GroupSpectrum.lean#L31-L80) (`D0-WINDOW44-GROUP-SPECTRUM-001`).

**Class five.** The [diagonal readout](../03_FORMALIZATION/D0/Claims/Class5Aliasing.lean#L22-L58) $k\mapsto(k,k)$ reaches five of 25 winding and address pairs. If both labels can vary independently, any readout with only five values loses information. Equal set sizes alone do not require the diagonal rule. [Parity](../03_FORMALIZATION/D0/Matter/CKMClass5ParityExclusion.lean) also cannot distinguish orders 1 and 5. The reduction to $1,20$ assumes exclusions of both 4 and 5. See [§04.10](#0410-ckm-basis-selection-and-mixing) for the additional score.

**Comparison.** Assigning $m_s/m_d=20$ and using the leading square-root relation gives $\sin\theta_C\simeq1/\sqrt{20}=0.22361$. Against the reference value 0.22501 in [the finite check](../04_CERTIFICATES/vp_class5_aliasing_cabibbo.py) the relative difference is about 0.62%. The group order is exact. Turning that order into a quark mass ratio needs an additional mass law.

**Lepton mixing.** The [three-zone cubic](../03_FORMALIZATION/D0/Claims/MixingHierarchyInversion.lean#L66-L119) $x^3-359x-2574$ has positive discriminant (`D0-MIXING-HIERARCHY-INVERSION-001`). The PMNS proposal adds the half-gap $\delta_0$ and [the same factor](../03_FORMALIZATION/D0/Synthesis/ToralCompositionSeventeen.lean#L73-L78) $\xi_5=\varphi^{-5}=\varphi^5-11$ used in the inverse coupling (`D0-XI5-CROSS-SECTOR-001`). It assigns
```math
\sin^2\theta_{12}=\tfrac13-2\delta_0^2,\qquad
\sin^2\theta_{13}=\tfrac14\varphi^{-5},\qquad
\sin^2\theta_{23}=\tfrac12+\tfrac12\delta_0.
```

[Lean](../03_FORMALIZATION/D0/Matter/PMNSSeamTopology.lean#L25-L54) proves the three directions relative to $1/3,0,1/2$ from these definitions (`D0-PMNS-SEAM-TOPOLOGY-001`). The [comparison](../05_EXPERIMENTS/passport_pmns.md#comparisons-at-fixed-normal-ordering) gives $0.30547,0.02254,0.55902$ (`D0-PMNS-DELTA0-NUFIT-001`). In each of the [four normal-ordering selections](../05_EXPERIMENTS/calibration_references/README.md) from NuFIT 6.0 and 6.1 all three values lie inside the individual $3\sigma$ intervals. At $1\sigma$ the reactor value misses for 6.0 IC19 without SK and the atmospheric value misses for the other three. The earlier agreement used project tolerances. These marginal tests give no joint likelihood.

For the solar angle, $1/3-\delta_0/4=0.30382\ldots$ also lies within both quoted JUNO intervals. The exponent and coefficient remain choices. None of the three angles fixes the phase. To test $\delta_{\rm CP}\simeq\pi_0$ (`D0-PMNS-DELTACP-PI0-001`), specify normal ordering, the mixing convention, [the proposed angle in radians](#046π-the-structural-angle-and-its-normalization) and a tolerance on the distance modulo $2\pi$ before comparing. The prediction remains open.

## 04.6 Finite readout in matter calculations

Within the unit-calibrated quadratic family a quarter-turn invariant channel has response $x^2+y^2$ ([Book 03 §03.10](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0310-vertex-registry-and-finite-scattering-discipline)). For nonnegative rational effects $E_i(s)$ and detector weights $R(s)$ on finite outcome and atom sets, put

```math
r_i=\sum_s E_i(s)R(s),\qquad T=\sum_i r_i.
```

For $T>0$, the recovery equation $T P(i)=r_i$ uniquely gives $P(i)=r_i/T$. The sum of the resulting probabilities is one. On the positive support a power rule $P_q(i)=r_i^q/\sum_{j:r_j>0}r_j^q$ with $q\in\mathbb N$ must give the same ratios if it recovers the original responses. For two unequal positive responses, $(r_i/r_j)^q=r_i/r_j$ forces $q=1$. Equal positive responses give the same distribution for every power. Zero-response outcomes have probability zero by recovery.

[BornFiniteEffects](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L120-L160) states the power test and the product hypothesis for tensor readout. The [coarse calculation](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L76-L118) adds responses over fibres. A scattering or branching comparison must identify the effect frame before normalization.

### 04.6.π The structural angle and its normalization

The proposed angular step is $\delta\theta=\rho/(\pi_0\varphi)$. Two inputs determine the answer.

1. Use $\rho=3/5$, the ratio of zone count to operational role count. Counting alone does not specify which weights are appropriate.
2. Require $\delta\theta=\delta_0=1/(2\varphi^3)$. A different internal rule, for example a step of $2\delta_0$, would also introduce no fitted constant.

**04.6.π.4.** With these inputs the closure balance gives

```math
\frac1{2\varphi^3}=\frac3{5\pi_0\varphi}
\quad\Longrightarrow\quad
\pi_0=\frac65\varphi^2\approx3.1416407865.
```

[The Lean implication](../03_FORMALIZATION/D0/Geometry/Pi0DiscreteAngle.lean) and `vp_pi0_discrete_angle.py` use the balance (`D0-PI0-DISCRETE-ANGLE-001`). The result belongs to $\mathbb Q(\varphi)$. Its difference from $\pi$ is about $4.81\times10^{-5}$. A curvature interpretation needs a geometry and an error law.

**04.6.π.5.** Define $m_0=2\pi_0$ and $t_0=1/m_0=(5/12)\varphi^{-2}$. Their [dimensionless product](../04_CERTIFICATES/vp_mass_chain_alpha.py#L9-L19) is one (`D0-MASS-CHAIN-001`). In [Book 02 §02.13.4](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02134-electromagnetic-runtime-normalization) this substitution gives

```math
\mu_2=2^{11}\pi_0\varphi^{-2}=2^{10}m_0\varphi^{-2}=12288/5.
```

This rewrites `D0-DELTA-ALPHA-MOMENT-001`. Counting [all subsets of eleven bits](../04_CERTIFICATES/vp_alpha_mu2_full_ledger.py) gives $2^{11}$. Realizing that multiplicity in a feedback trace still needs an operator (`vp_feshbach_residue_amplitudes.py`, `D0-CVFT-F1`). A proposed mass $m_0 W$ requires an independently determined winding $W$ for each state. The [index proof](../03_FORMALIZATION/D0/Spectrum/BranchDefectProjectiveControls.lean#L5-L14) counts three labels (`D0-GEN-MASS-001`).

**Frequency convention.** For a rest period $\tau$, ordinary frequency is $1/\tau$ and angular frequency is $2\pi/\tau$. With $c=\hbar=1$, assume $E=\gamma\omega_0$, $\mathbf p=\gamma\omega_0\mathbf v$ and $\gamma=(1-|\mathbf v|^2)^{-1/2}$. Then $E^2-|\mathbf p|^2=\omega_0^2$. This checks the relativistic assignment for a given rest frequency.

### 04.6B Quaternionic signs and spin

Left multiplication by $i$ satisfies $L_i^2=-I$ and $L_i^4=I$. $F_N=PU^\dagger QUP$ is positive. On a nonzero space it cannot equal $L_i$, since its square has nonnegative quadratic form. The order sign belongs to a transport operator. To interpret it as spin or weak chirality, identify physical rotations and the interaction.

### 04.6.PAULI Exchange, exclusion and a separate rate estimate

Assume the canonical anticommutation relations over $\mathbb C$.

```math
\{a_i,a_j^\dagger\}=\delta_{ij}I,\qquad
\{a_i,a_j\}=\{a_i^\dagger,a_j^\dagger\}=0.
```

For $i=j$, $2(a_i^\dagger)^2=0$, so double creation in a mode vanishes. This proves exclusion under the CAR assumption.

**Four roles.** In the [occupation basis](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#which-operators-act-on-the-16-labels), permuting two occupied roles exchanges their creators and contributes a minus sign. The [inversion sign](../03_FORMALIZATION/D0/Geometry/RoleFockPermutation.lean#L350-L363) satisfies $\epsilon(\sigma\tau,S)=\epsilon(\sigma,\tau S)\epsilon(\tau,S)$ for occupied set $S$, with $\tau$ acting first. [Signed conjugation](../03_FORMALIZATION/D0/Geometry/RoleFockPermutation.lean#L967-L991) carries $a_r$ and $a_r^\dagger$ to $a_{\sigma r}$ and $a_{\sigma r}^\dagger$ (`D0-ROLE-FOCK-PERMUTATION-001`).

For $n_r=a_r^\dagger a_r$ the product of $n_r$ on the occupied roles and $I-n_r$ elsewhere gives [one diagonal matrix unit](../03_FORMALIZATION/D0/Geometry/ArchiveCARAssociativeEnvelope.lean#L183-L193). A linear combination of $a_s^\dagger a_r$ [kills the vacuum](../03_FORMALIZATION/D0/Geometry/ArchiveCARAssociativeEnvelope.lean#L208-L219) and misses its projector (`D0-CAR-OCCUPATION-PROJECTOR-001`). The [sum of squares](../03_FORMALIZATION/D0/Geometry/ArchiveCARAssociativeEnvelope.lean#L222-L228) $1+16+36+16+1=70$ counts all degree-preserving matrix units. To identify the generated algebra with all those blocks one must also account for the off-diagonal units.

An [integer matrix commuting with all creators and annihilators](../03_FORMALIZATION/D0/Geometry/ArchiveFockIntrinsicCommutant.lean#L209-L262) commutes with those diagonal units, so it is diagonal. Creation equates its entries on sets differing by one role. All sets connect to the empty set, hence the matrix is scalar. Commuting only with $\gamma_s=a_s+a_s^\dagger$ is weaker. With parity $\Pi$, both $\Pi$ and $a_r-a_r^\dagger$ anticommute with each $\gamma_s$, so [their product commutes](../03_FORMALIZATION/D0/Geometry/ArchiveFockIntrinsicCommutant.lean#L178-L190) and moves the vacuum to a one-particle state (`D0-FOCK-INTRINSIC-COMMUTANT-001`).

For two indistinguishable separated points in $\mathbb R^3$, remove the centre and distance. The relative direction is a point of $\mathbb{RP}^2$, whose double cover is $S^2$. Since the sphere is simply connected, the fundamental group is the two-element deck group. The two one-dimensional exchange characters are $+1$ and $-1$. Choosing the Fermi character takes the latter. In the plane the relative direction modulo reversal is a circle. The [two-strand braid group](../03_FORMALIZATION/D0/Gauge/BraidValence.lean#L45-L71) is infinite cyclic and its generator may take any unit phase (`D0-BRAID-VALENCE-U1-001`). A spin-statistics theorem would have to connect exchange to rotations.

The decay estimate uses the separate count of [§04.1.START](#041start-the-first-shell-and-a-counting-assumption). If $`\#\Omega(R)\asymp R^5`$ and the mean contribution per configuration stays bounded above and away from zero, the total rate has that order. The number of role names alone fixes no exponent.

### 04.6.M1 Which assumptions carry the other interpretations?

**Orientation.** The Lucas error $L_n-\varphi^n=(-\varphi)^{-n}$ alternates. Two is the least positive step preserving its sign (Book 03 [§03.23.6](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03236-orientation-and-the-address-step)).

**Spatial dimension.** The knot interpretation starts with stable one-dimensional defects of codimension two. That choice gives dimension three. One must still derive the defect type, its stability and a time variable.

**Gauge.** Port counts do not specify a representation of a braid group or its image. Even the trivial representation exists for every valence. Section 04.11 separates finite decompositions from gauge dynamics.

**Charge.** Projecting three equally spaced planar vectors onto the direction of one gives ratios $1,-1/2,-1/2$. Scaling the first to $2/3$ gives $2/3,-1/3,-1/3$. The scale and the physical projection are inputs, as in [§04.4.7](#0447-window-sector-fractional-charges).

**Generations.** One can assign the point, cycle and shell to $e,\mu,\tau$. The assignment must explain the two-orbit obstruction and the open exhaustivity condition `D0-TOWER-STOP-NOEXT-001`.

**Gravity.** Assuming strengths proportional to inverse partner counts and counts of orders $R^4$ and $R^2$ gives $F_{\rm grav}/F_{\rm local}\asymp R^{-2}$. This dimensional comparison cannot supply the source or field equations of Book 07.

**Energy fraction.** The proposed expression $1/(1+\varphi^{-1})$ equals $\varphi^{-1}\simeq0.618034$. The earlier values 0.72 and 0.69 do not follow from it. Book 08 needs a separate calculation for a cosmological fraction.

**Antimatter.** The scarcity argument assigns an erasure cost to NOT. A bit flip is bijective, so logical erasure cannot justify this cost. [A physical implementation](https://arxiv.org/abs/2302.11908) can dissipate work, which depends on the protocol. One would need the production dynamics and both complete costs.

**Scalar mass.** A square face has diagonal-to-edge ratio $\sqrt2$. The [frozen assignment](../04_CERTIFICATES/vp_higgs_cube_forcing.py) gives $`\sqrt2\,m_Z=128.95874`$ GeV for $m_Z=91.1876$ GeV. The comparison value 125.25 GeV is 2.876% lower (`D0-HIGGS-CUBE-DIAGONAL-001`). Neither the particle assignment nor a running correction follows from the square.

**Time.** For fixed positive semidefinite $L$, $\partial_t\operatorname{Tr}e^{-tL}=-\operatorname{Tr}(Le^{-tL})\le0$. A varying generator or a reversible evolution with memory needs a new argument. Losing a local label can preserve the distinction in correlations.

## 04.7 Electroweak radial depth as a concrete finite variational selector

Compare the [three candidates](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean#L46-L79), the [full support](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean#L36-L59) and the [radius calculation](../03_FORMALIZATION/D0/Matter/Book04CombinatorialSelectorOrigins.lean#L26-L59). In each case check where 35 first enters.

| Module | Hypothesis | Result |
|---|---|---|
| `Book04ConcreteSelectors` | Hand-supplied scores $(1,0,1)$ on $`\{34,35,36\}`$ | Unique zero at 35 for this score |
| `Book04FullSupportSelectors` | Indicator score $1_{d\ne35}$ on $0,\ldots,70$ | `electroweakDepth35FullSupportClaim` and `electroweak_depth35_full_support_no_free_alternative` for this score |
| `Book04CombinatorialSelectorOrigins` | Centred support with radius `DEW` | `ew35` gives $\varphi_{\rm Euler}(710)/8=280/8=35$ |

The [return model](../03_FORMALIZATION/D0/Combinatorics/PhaseUnfolding.lean#L7-L24) sets $L=2\cdot33+5=71$ and $q_{EW}=2\cdot5L=710$. Its totient is $(2-1)(5-1)(71-1)=280$. The divisor eight and the use of a centred support need physical justification. The [common energy scale](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0311-electroweak-and-photon-channels-as-action-layers) cancels in the ratio below. Take $T_W/T_Z$ as an input and define the angle by its complement.

```math
{M_W^2\over M_Z^2}=T_W/T_Z=0.7767227212877189,
\qquad
\sin^2\theta_W^{D0}=0.2232772787122811.
```

For the $Z$ channel use the [proposed squared level](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0241-electroweak-radial-depth)

```math
\lambda_Z^{D0}=\varphi^{35}\left(1+{\delta_0\over\varphi}-\varphi^2\delta_0^3\right).
```

With [the calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) $\Lambda_{\rm act}=38m_ec^2=19.4179601262866254$ MeV, the level $22049582.62500039\ldots$ gives $M_Z=\Lambda_{\rm act}\sqrt{\lambda_Z^{D0}}\simeq91180.882562$ MeV and $M_W=M_Z\sqrt{T_W/T_Z}\simeq80359.420522$ MeV. These [bare energies](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0531-benchmark-inputs-and-comparisons) need a map to pole masses. The [Higgs and Yukawa comparison](#0416-what-determines-a-yukawa-hierarchy) also requires a scalar projector.

### 04.7.1 Electron reference and the two expressions for the index

The calibration fixes $R_e=1$. Its finite selection proof is in [§04.8](#048-charged-leptons-as-a-concrete-finite-variational-selector-family). A separate proposal identifies the electron with a shortest stable charged cycle. It needs a charged dynamics, a periodic mode and uniqueness up to equivalence. Under the inverse-period convention a shortest cycle actually has the **largest** mass index. Longer cycles would give lighter copies.

The proposed normalization $m(e)\equiv\alpha^{-1}$ uses the scene count $9\cdot11+11\cdot13+13\cdot9=359$ for one of two expressions. Book 02 compares them with the signed difference $\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}$. A meaningful closeness test bounds $|\Delta_\alpha|$. The nonzero residual leaves the normalization an input. The raw inverse of an integer period is at most one, so a rescaling would be required even to express this index.

## 04.8 Charged leptons as a concrete finite variational selector family

**Where the target enters.** [`Book04ConcreteSelectors.lean`](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean) defines `chargedLeptonBranchFiniteSupport` with three branches and a hand-supplied `chargedLeptonTerminalScore` with values $(0,1,1)$ for $(e,\mu,\tau)$. Thus `chargedLeptonElectronTerminalClaim` and `charged_lepton_terminal_no_free_alternative` prove uniqueness for this score. The numerical hierarchy still needs an independent derivation.

### What would count as a mass derivation?

The M1 proposal requires a rule for the ratios that can be fixed before comparison. Distinguish three mechanisms.

1. **Period (04.8.M.1–3).** Supply a history update $\Pi$ and a reproducible equivalence $\sim$. For a recurrent state with a finite exact return define

   $$\tau(X)=\min\lbrace n>0:\Pi^n(X)\sim X\rbrace,\qquad m_{\rm per}(X)=1/\tau(X).$$

   If $\Pi$ respects $\sim$, the orbit of the class repeats. Counting one return per primitive cycle gives long-run density $1/\tau$. An idempotent canonical representative map gives period one on its image. Verification alone does not supply the recurrent update.
2. **Winding (04.8.M.rest).** The proposal $m_{\rm rest}=m_0 W$ requires the charge, winding and clock of the internal loop. Zero address motion alone fixes none of these. With $W$ windings per period the frequency would be $W/\tau$.
3. **Path length (04.8.L.1.B).** Concatenation at a common endpoint gives $Z(\gamma_1\circ\gamma_2)=Z(\gamma_1)+Z(\gamma_2)$ for edge count $Z$. A mass proportional to length and one proportional to inverse period give opposite orderings when each edge costs one tick.

**Check the return rule.** If $X\sim Y$ implies $\Pi X\sim\Pi Y$, the quotient has a well-defined update and a returning orbit repeats its primitive cycle. Otherwise the first match can misstate the frequency. On a three-cycle with labels $0,0,1$ start at the first zero and compare only labels. The first match is one tick later, yet zero occupies two ticks in three. Relating period, winding and length requires a common dynamics and readout.

### Lucas counts and the three-family proposal

For the transfer matrix of [§04.0](#040-active-matter-sector-law) the signed trace is $(-1)^n L_n$. Integrality by itself allows many other sequences. The threshold test in [§04.4](#044-matter-as-defects-and-gap-labeled-spectra-over-the-φ-quasicrystalline-hull) does not derive a cutoff at 15. The independent algebraic question is whether an actual representation supplies three families.

**04.8.SEDENION.3.** The deprecated `D0-SEDENIONS-THREE-GENERATIONS-001` supplies [three labels](../03_FORMALIZATION/D0/Algebra/Sedenions.lean#L106-L149) (`D0-SEDENION-BRANCH-THREESET-SCAFFOLD-001`). Both $(x,y)\mapsto x$ and $(x,y)\mapsto y$ respect every permutation of the labels. The action alone leaves even the product unspecified.

- `D0-CAYLEY-DICKSON-TOWER-001` uses [integer doubling](../03_FORMALIZATION/D0/Algebra/CayleyDickson.lean#L26-L38) with $(a,b)(c,d)=(ac-\bar d b,da+b\bar c)$ and $\overline{(a,b)}=(\bar a,-b)$. See [Book 02 §02.18.3](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02183-the-dimension-8-forcing-network-synthesis) for composition of the norm. [The rank-16 test](../03_FORMALIZATION/D0/Algebra/SedenionTower.lean#L75-L170) exhibits $(e_1+e_{10})(e_4-e_{15})=0$, failure of left alternativity and three closed basis blocks $H\cup(k+H)$ with $`H=\{0,1,2,3\}`$ and $k=4,8,12$ (`D0-SEDENION-ALGEBRAIC-CORE-001`).
- `D0-SEDENION-SIGNED-BASIS-S3-NOGO-001` fixes $H$ setwise. Since $e_ie_j=\pm e_{i\oplus j}$, a signed basis automorphism induces an invertible binary linear map. There are $3\cdot2$ choices for an ordered basis of $H$, then $12\cdot8$ choices to complete it, giving 576 maps. The signs on the four generators determine all other signs. [Of 9,216 candidates](../04_CERTIFICATES/vp_sedenion_signed_basis_s3_nogo.py#L175-L259), 384 preserve multiplication and each stabilizes all three blocks. Every sign lift of the generator swap $4\leftrightarrow8$ fails.
- Over $\mathbb Q(\sqrt3)$ the [Brown action](../03_FORMALIZATION/D0/Algebra/SedenionBrownS3.lean#L131-L193) (`D0-SEDENION-BROWN-S3-SCALAR-EXTENSION-001`) mixes basis elements. The generator $\psi$ fixes $e_0,e_8$ and rotates $(e_i,e_{i+8})$ by $-2\pi/3$ for $1\le i\le7$. The involution $\epsilon$ negates the second half. Lean checks basis multiplication, $\psi^3=\epsilon^2=1$ and $\epsilon\psi=\psi^2\epsilon$. The [three closed blocks here](../03_FORMALIZATION/D0/Algebra/SedenionBrownS3.lean#L197-L258) are $`\{0,j,4,4+j,8,8+j,12,12+j\}`$ for $j=1,2,3$. Their common quaternion block is $`\{0,4,8,12\}`$. Each span is stable under both generators.

**How to count the spaces.** Let $L_j$ denote left multiplication by $e_j$. [Lean checks](../03_FORMALIZATION/D0/Algebra/SedenionClifford8.lean#L72-L154) $`\{L_j,L_k\}=-2\delta_{jk}I`$ for $1\le j,k\le8$, the monomial traces and integer CAR. The [Gram test](../04_CERTIFICATES/vp_sedenion_clifford8_car.py#L29-L58) gives $16I$ for the 256 ordered monomials, so they span $M_{16}(\mathbb R)$. After complexification use $a_j=(-L_j+iL_{j+4})/2$ for $1\le j\le4$. Dividing each integer ladder operator by two changes the mixed anticommutator from $4\delta_{jk}I$ to $\delta_{jk}I$.

1. Write $`vv^*=\prod_j a_ja_j^\dagger`$, with $`v`$ the unit vacuum, and let $`B`$ span the eight states obtained by an even number of distinct creations, including $`v`$. Compare $`Bv^*`$, its [extension](../04_CERTIFICATES/vp_sedenion_clifford8_car.py#L60-L68) by right multiplication by $`a_4`$ to $`Bv^*+B(a_4^\dagger v)^*`$ and the full left ideal $\mathbb C^{16}v^*$. Right multiplication changes the row. A full ideal lets the column vary freely.
2. For each space sum its conjugates by $I,g,g^2$. For the Brown rotation $g=P=\psi$, the dimensions are **24, 46, 48** in that order. The old four-term formula uses $g=T=P(-I+\sqrt3L_8)/2$ and gives **24, 48, 32**. [The exact calculation](../04_CERTIFICATES/vp_sedenion_clifford8_car.py#L78-L139) works over $\mathbb Q(i,\sqrt3)$ using $`\langle bu^*,cz^*\rangle=(b^*c)(z^*u)`$. For full ideals multiply the rank of the three rows by 16.
3. [The vectors](../04_CERTIFICATES/vp_sedenion_clifford8_car.py#L137-L146) $v,Pv,P^2v,\epsilon v$ have rank four, so the three vacuum rows do not close under reflection. Choosing $w=v+\epsilon v=e_0+i e_4$ gives a reflection-fixed line. [Entries](../03_FORMALIZATION/D0/Algebra/CliffordThreeFamilies.lean#L35-L74) at $`0,4,12`$ recover all three columns in $\sum_{j=0}^2 x_j(P^jw)^*$. These three minimal left ideals are independent. [Conjugation](../03_FORMALIZATION/D0/Algebra/CliffordThreeFamilies.lean#L107-L132) by $P$ cycles them and $\epsilon$ exchanges the last two. The new row still needs physical justification (`D0-CLIFFORD-THREE-INDEPENDENT-FAMILIES-001`).
4. With $N_j=a_j^\dagger a_j$, $W=N_3-N_2$ and $C=a_2^\dagger a_3$, [the color test](../04_CERTIFICATES/vp_sedenion_clifford8_car.py#L70-L75) gives $[W,C]=-2C\ne0$. [Lean](../03_FORMALIZATION/D0/Algebra/CliffordThreeFamilies.lean#L154-L171) uses $4W$ and $4C$, giving $-8(4C)$. A common gauge action (`D0-CLIFFORD-SINGLE-GAUGE-SECTOR-001`) and a map to D0 preserving the action and adjoints (`D0-SEDENION-D0-REPRESENTATION-FUNCTOR-001`) remain open. Matching traces or group orders cannot supply such a map. [The triality check](../03_FORMALIZATION/D0/Algebra/Sedenions.lean#L172-L196) compares natural and trivial actions of the same group (`D0-TRIALITY-SEDENION-S3-DISJOINTNESS-GUARD-001`). It leaves the actual triality comparison open.

<a name="majorana-albert-charge"></a>

**04.8.JORDAN.BL. Which charge does a Majorana pair remove?** (`D0-ALBERT-JORDAN-BL-ELIMINATION-001`)

In [AlbertJordan](../03_FORMALIZATION/D0/Algebra/AlbertJordan.lean#L40-L65) the pair has charge $2X_{\nu^c}$. On the branch $X=uY+b(B-L)$ this equals $2b$ since $Y_{\nu^c}=0$ and $(B-L)_{\nu^c}=1$. Neutrality of the pair forces $b=0$. This branch is one of [three solution planes](#five-fields-and-six-fields-give-different-problems).

On the full six-field locus [`normalized_neutral_iff`](../03_FORMALIZATION/D0/Algebra/AlbertJordan.lean#L123-L137) says that among anomaly-free rational rows, $2X_{\nu^c}=0$, $X_{e^c}=1$ and $X_{u^c}<X_{d^c}$ together are equivalent to $X=Y$. The first two give $3a-s=0$ and $3a+s=1$ in [§04.11](#0411-sm-facing-finite-gauge-decomposition), hence $a=1/6$ and $s=1/2$. The cubic permits $t=\pm1/2$. The order fixes $t=-1/2$. All three conditions are inputs.

The [charged-scalar control](../03_FORMALIZATION/D0/Algebra/AlbertJordan.lean#L73-L83) (`D0-MAJORANA-BL-SCALAR-COMPENSATION-NOGO-001`) permits $2b+q_\phi=0$ through $q_\phi=-2b$. The charge theorem takes uncompensated neutrality as a premise. The [frozen-scene calculation in §04.11](#majorana-frozen-scene) tests whether the fixed carrier supplies that premise.

### Muon ratio from the Lucas proposal

For the memory and reference layers $11,4$, $L_{11}=199$ and $L_4=7$. Assigning these counts to two required loops and adding their lengths gives 206. Each assignment needs justification. Charging an extra $\varphi^{-2}$ on entry and exit gives the candidate

$$R_\mu^{\rm Lucas}=L_{11}+L_4+2\varphi^{-2}=209-\sqrt5.$$

[`LucasMuonElectronRatio.lean`](../03_FORMALIZATION/D0/Matter/LucasMuonElectronRatio.lean) proves the following facts about the expression (`D0-LUCAS-MUON-ELECTRON-RATIO-001`).

- `lucasRatio_eq` and `lucasRatio_algebraic` give the radical form and $x^2-418x+43676=0$.
- `lucasRatio_interval` places it in $(206.7639,206.76394)$.
- `lucasRatio_pdg_defect` puts the frozen reference $206.7682830$ minus $209-\sqrt5$ in $(0.00434,0.00436)$.

[Recompute](../04_CERTIFICATES/vp_charged_lepton_transfer_certificate.py#L35-L57) the proposed value $206.7639320\ldots$ and the gap $0.00435098$ (rounded). The coefficient calculation below uses different inputs and supplies no independent proof of the Lucas rule.

### The operator-origin coefficient row

One [archived candidate](https://github.com/gvakhrushev/d0_15/tree/4f12d7d340234f388c719a9c7b42dd9ba3c51bdf/90_ARCHIVE/d0_branch_recovery_2026_12_04/snapshots/archive-d0v15-main/05_CERTS) (`ported_legacy_primary/D0-LEPTON-002`, gate mass operator, lines 30–48) uses $D_\ell=\operatorname{diag}(4,3,1)$ and $G_R^+=Q^T L_{\rm sym}^+ Q$, where $+$ denotes the Moore–Penrose inverse. To test it, take $Q$ to have the three [normalized zone indicators](#the-spectral-operator-the-matter-book-reads-from) as columns in order $9,11,13$. Set $\kappa$ so that the lowest eigenvalue is one.

$$M_\ell^{D0}=D_\ell^TG_R^+D_\ell+\kappa I.$$

With this choice the unshifted matrix is positive semidefinite of rank two, so $\kappa=1$. The other two eigenvalues of $M_\ell^{D0}$ are approximately $3.881432868104724$ and $10.318348325399361$. They agree closely with the table below. The exact decimals in the table do **not** solve $128881x^2-1830082x+5161681=0$ for these eigenvalues. Swapping the last two zone assignments with $D_\ell$ fixed gives about $3.77663$ and $10.154997$. Selecting the operator, ordering and precision remains open.

**Where the target enters.** For $`\mathcal G_\ell=\{e,\mu,\tau\}`$, [`Book04CoefficientOrigin.lean`](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean) ranks the operator, depth-only and free-Yukawa rows by hand-supplied scores $(0,1,2)$. The selected row in `concreteChargedLeptonCoefficientOrigin` sets

$$r=(1,3.8814328681047283,10.3183483253993735),\quad p=(0,1/4,1/3),\quad B=(1,1,1).$$

[Uniqueness and no retuning](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L90-L156) follow from the score and the equations binding each function to its row. [`chargedLeptonMassTransferRatio`](../03_FORMALIZATION/D0/Matter/ChargedLeptonMassTransfer.lean#L12-L28) stores $r_gB_g$ and the transfer record stores $p_g$ separately. The [certificate](../04_CERTIFICATES/vp_charged_lepton_transfer_certificate.py#L17-L57) compares the literal $r,p$ entries with the assigned data and checks the [Lucas proposal](#muon-ratio-from-the-lucas-proposal) (`D0-LEPTON-002`).

For $R_g=m_g/m_e$ and positive $R_g,r_g,A_{EW},B_g$ consider the additional real-valued action
```math
\mathcal S_{\ell,gen}[R]
=\sum_{g\in\mathcal G_\ell}\left(\log R_g-\log r_g-p_g\log A_{EW}-\log B_g\right)^2.
```

In the coordinates $\log R_g$ the Hessian is $2I$. Each square vanishes at the unique minimizer $R_g^{D0}=r_gA_{EW}^{p_g}B_g$. With the unit factors in the first row below, [a common depth](../02_REGISTRY/research/sources/d0_lepton_scale/Application.lean#L87-L108) must equal both $(R_\mu/r_\mu)^4$ and $(R_\tau/r_\tau)^3$. The first is at most $60^4$ for $R_\mu\le230$, while the second is at least $300^3>60^4$ for $R_\tau\ge3100$. Thus [the two measured ranges](../02_REGISTRY/research/sources/d0_lepton_scale/Application.lean#L32-L55) already exclude this row at every positive depth. This argument leaves the second row open. For [the depth in §04.7](#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) set $A_{EW}=\lambda_Z^{D0}$ and compare the two inputs below.

| Source of the factors | $B_\mu$ | $B_\tau$ | $R_\mu$ | $R_\tau$ |
|---|---:|---:|---:|---:|
| [Lean row](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L55-L84) | 1 | 1 | 265.975830 | 2893.412205 |
| [Archived action](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0242-charged-lepton-generation-action) dated 20260522, lines 4–18 | 0.777401418 | 1.201820225 | 206.769987 | 3477.361307 |

Use unrounded inputs. The second calculation sets $B_\mu=(T_W/T_Z)(1+\delta_0^3/(2-\delta_0))$ and $B_\tau=1+\delta_0+\delta_0/\varphi+\delta_0^2-(2-\delta_0)\delta_0^3$. It gives [the benchmark in Book 05](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0531-benchmark-inputs-and-comparisons). Deriving the coefficients and these corrections from a single physical rule remains open.
### What the shell resolvent determines

Where can the two cycles occur? In the [regular action](../04_CERTIFICATES/vp_q8_holomorph_module.py#L16-L56) of $`Q_8`$, left multiplication by $i$ cycles $1,i,-1,-i$. A different operation, the automorphism cycling $i,j,k$, permutes three character lines. Both preserve the sectors of ranks 1, 3 and 4. The sum of the four basis vectors in the cycle is nonzero and fixed by left multiplication by $-1$. Their span therefore differs from the odd rank-four sector, where that central element acts as $-I$. These two actions do not by themselves specify the direct sum below or identify generations (`D0-Q8-HOLOMORPH-MODULE-001`).

1. **Cover.** The [assigned companions](#0453-the-companion-blocks) have $C_n^n=\lambda I$ for $n=4,3$ (`D0-EDGE-RAMIFICATION-001`, [`D0-LEPTON-GREEN-PUISEUX-OPERATOR-001`](../03_FORMALIZATION/D0/Matter/LeptonGreenPuiseuxOwner.lean#L22-L56)). Replacing the corner entry $\lambda$ by $\lambda^n$ changes the exponent of $\lambda$ in a root from $1/n$ to 1. The two families agree at 0 and 1 even as matrices ([cycle test](../04_CERTIFICATES/vp_lepton_branch_index_unique.py), `D0-LEPTON-CYCLIC-GENERATOR-001`). For a connected degree-$`n`$ sphere cover totally ramified at just two points, the [genus calculation](../03_FORMALIZATION/D0/Matter/LeptonRiemannHurwitzBranchIndex.lean#L55-L89) $2-2g=2n-2(n-1)=2$ also leaves $n$ free (`D0-LEPTON-RIEMANN-HURWITZ-BRANCH-INDEX-001`).
2. **Resolvent.** Multiplying $I-zC_n$ by $\sum_{k=0}^{n-1}(zC_n)^k$ gives $(1-\lambda z^n)I$. At $\lambda=1$, $U=\operatorname{diag}(P_4,P_3)$ has order $\operatorname{lcm}(4,3)=12$. [Lean](../03_FORMALIZATION/D0/Matter/LeptonFiniteGreenResolventOwner.lean#L31-L67) checks $U^{12}=I$, invertibility and regularity at zero. [The polynomial calculation](../04_CERTIFICATES/vp_lepton_finite_green_resolvent_owner.py#L11-L32) gives $\det(I-zU)=(1-z^4)(1-z^3)$. Off these zeros, $G(z)=(I-zU)^{-1}$ is rational in $z$ (`D0-LEPTON-FINITE-GREEN-RESOLVENT-OWNER-001`). The fractional powers concern variation in $\lambda$.
3. **Coordinates.** An order-12 permutation on seven points needs disjoint cycles of lengths four and three. There are $\binom74=35$ placements of the four-cycle, $\binom63=20$ if it contains point zero, and $3!2!=12$ permutations per placement ([420 in all](../04_CERTIFICATES/d0_branch_row_minimal_extension_verify.py), `D0-LEPTON-BRANCH-ROW-MINIMAL-EXTENSION-001`). In fixed coordinates $U=G'(0)$. The [determinant](../04_CERTIFICATES/vp_lepton_raw_graph_coefficient_nogo.py) loses the labels (`D0-LEPTON-RAW-GRAPH-COEFFICIENT-OWNER-001`). The [two companions](../04_CERTIFICATES/vp_lepton_puiseux_uniqueness_obstruction.py#L23-L40) for $x^4-\lambda$ differ by basis reversal (`D0-LEPTON-PUISEUX-UNIQUENESS-OBSTRUCTION-001`).
4. **Where the constant enters.** An [eighth point](../03_FORMALIZATION/D0/TasksCenterAttack/LeptonWitnessBranchConstruction.lean#L30-L76) supplies one fixed orbit (`D0-LEPTON-WITNESS-BRANCH-001`). The [rank readout](../03_FORMALIZATION/D0/LeptonClosure/ObservableBranchCanonicity.lean#L43-L103) sends rank one to zero and ranks four and three to their reciprocals. Both `rawReadout` and [`terminalExponentRow`](../03_FORMALIZATION/D0/Edge/HolonomyRamificationSeparation.lean#L158-L180) return the same list by definition (`D0-LEPTON-OBSERVABLE-BRANCH-CANONICITY-001`, `D0-LEPTON-HOLONOMY-BLIND-EXPONENT-CANONICITY-001`). Neither identifies a physical electron.
5. **Holonomy.** In the [deformation](../03_FORMALIZATION/D0/Edge/HolonomyRamificationSeparation.lean#L38-L80) use $\lambda=th$ with rational $t,h$ and $h^2=1$. Setting $t=0$ makes [both blocks nilpotent](../03_FORMALIZATION/D0/Edge/HolonomyRamificationSeparation.lean#L83-L101) for either $h$ (`D0-HOLONOMY-RAMIFICATION-SEPARATION-001`). At $t=1$ the $z^3$ coefficient of the determinant is $-h$. Both $h=1$ and $h=-1$ are admissible and give different readings (`D0-EDGE-HOLONOMY-ADMISSIBLE-FAMILY-001`). The [earlier control](../03_FORMALIZATION/D0/Integration/V15/EdgeAudit.lean#L24-L42) uses 1 and 2 (`D0-EDGE-COVER-FAMILY-001`). The latter has modulus two.
6. **Feedback.** The [finite composition](../03_FORMALIZATION/D0/UnifiedFiniteCore/UnifiedTheorem.lean#L29-L54) checks terminal traces, return powers, a cubic for the commutator and a replication law. The [numerical example](../04_CERTIFICATES/verify_unified_feedback.py#L97-L117) chooses $h=e^{0.7i}$ and a balanced rotation $R_*$ between the seven states and a copy. It gives feedback $I_7/2$ on that branch. For the separate resolvent transfer see `D0-GENERATIVE-DYNAMICS-001`. Deriving this coupling, contact and holonomy remains open (`D0-UNIFIED-EDGE-SPINE-001`). The retired label `D0-EDGE-001` splits into [a finite identity](../03_FORMALIZATION/D0/Spectral/ZetaResidueAlpha.lean#L33-L59) (`D0-ALPHA-ZETA-RESIDUE-001`) and a physical realization problem. The [edge trace](#04cvftedge-sector-electromagnetic-coefficient-target) (`D0-EDGE-ALPHA-001`) also assumes its seam and does not select the seven coordinates (`D0-EDGE-002`).
7. **Decimals.** [Eight exclusions](../04_CERTIFICATES/vp_bare_graph_decimal_nogo.py#L11-L25) for $r_\mu$ (`D0-BARE-GRAPH-DECIMAL-NOGO-001`) leave other invariants open. The [Fibonacci word](../04_CERTIFICATES/vp_lepton_sturmian_puiseux_coefficients.py#L51-L75) from $a\mapsto ab,\ b\mapsto a$ supplies eight signs via $a\mapsto1,\ b\mapsto-1$ (`D0-LEPTON-STURMIAN-PUISEUX-COEFFICIENTS-001`). A map from these signs to the coefficients is missing. The [Vandermonde determinant](../03_FORMALIZATION/D0/Integration/V15/BranchAudit.lean#L65-L76) at $0,1/4,1/3$ is $1/144$. One can interpolate any three log ratios by a quadratic and exponentiate it (`D0-LEPTON-DECIMAL-MASS-RATIOS`).
8. **Required step.** Keep $G$ fixed and swap the assignments of the two powers. With $B_g=1$ and the same depth this gives $R_\mu\simeq1088.41$ and $R_\tau\simeq707.07$. Derive the projectors or an equivalent readout (`D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001`). Even with the powers fixed, [changing $`r_g`$ changes the ratios](../04_CERTIFICATES/vp_lepton_puiseux_decimal_section.py#L19-L31) (`D0-LEPTON-PUISEUX-DECIMAL-SECTION-001`). A physical matching rule remains open. `ASSUMP-EFT-IR-MATCHING-SCHEME` is a proposal here without a corresponding Lean assumption. The [inventory](../04_CERTIFICATES/vp_lepton_green_puiseux_scout.py) (`D0-LEPTON-INDIRECT-GREEN-PUISEUX-SCOUT-001`) and [status check](../04_CERTIFICATES/vp_lepton_indirect_coefficient_owner.py) track scope.

## 04.9 Neutrino leakage sector

Work in the mass basis with normal ordering $0=m_1<m_2<m_3$. Use $\Delta m_{ij}^2=m_i^2-m_j^2$ and the [half-gap](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0252-centered-half-gap-and-dimension-ladder) $\delta_0=(\sqrt5-2)/2$. The [leakage proposal](#0449-neutrino-as-neutral-bulk-phason-wave) assigns

```math
{M_\nu^2\over m_3^2}=\operatorname{diag}(0,\delta_0/4,1).
```

Subtract the first entry from each of the other two. The ratio of the resulting splittings and the mass ratio are

```math
{\Delta m_{21}^2\over \Delta m_{31}^2}=\delta_0/4,
\qquad
{m_2\over m_3}=\sqrt{\delta_0/4}.
```

A supplied $\Delta m_{31}^2>0$ now gives $m_3=\sqrt{\Delta m_{31}^2}$ and $\sum_i m_i=m_3(1+\sqrt{\delta_0/4})$. This uses $m_1=0$. Adding the same positive constant to all three squared masses would preserve both splittings and change the sum. The diagonal ansatz also leaves the flavour basis free.

### 04.9.1 Conditional beat law

In the beat proposal, suppose two coherent amplitudes reach the same detector with frequencies $f_1=f_c$ and $f_2=f_c(1+\Delta)$. Squaring their sum gives
```math
I(t)=\left|A_1 e^{2\pi i f_1t}+A_2 e^{2\pi i f_2t}\right|^2=|A_1|^2+|A_2|^2+2\operatorname{Re}\!\left(\overline{A_1}A_2 e^{2\pi i\Delta f_ct}\right).
```
For nonzero amplitudes and $f_c>0$, the modulation frequency is $|\Delta|f_c$. Taking $\Delta=\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}$ uses the **signed** Book 02 residual. Two expressions for a constant supply no evolution law. To establish a physical oscillation one must derive the two propagating modes, their detuning, phases as a function of energy and distance, and the flavour projections at source and detector.

### 04.9.2 Distinct inputs to the comparison

- [The archive probe criterion](../03_FORMALIZATION/D0/Matter/NeutrinoPhasonWaves.lean) concerns a linear observable on a finite graph. A propagation model needs an additional law. The proposed attenuation in [Book 08 §08.45](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0845-icecube) is strictly below one for positive depth. Whether this changes a detector prediction depends on the source spectrum and response.
- Start from the [signed difference](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law) (`D0-DELTA-ALPHA-EXACT-001`). The [square](#a-neutral-leakage-scale) $P_{\rm sterile}=\Delta_\alpha^2$ is calculated in `D0-NEUTRINO-DELTA-ALPHA-NORM-SQUARE-001`. The [one-mode comparison](../04_CERTIFICATES/vp_neutrino_mass_passport.py) $m_\nu/m_e\sim P_{\rm sterile}$ is an additional assignment (`D0-NEUTRINO-MASS-PASSPORT-001`, `D0-BRIDGE-COMPRESSION-001`). `PASSPORT-CLOSED` applies to the comparison procedure. No eigenstate assignment or matching to the splitting scale above follows. A beat rate and a mass law need separate derivations.
- In the [summable tower](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02151-finite-feshbach-and-the-profinite-tower), bounded partial sums divided by $\log(1+2048(M+1))$ [tend to zero](../03_FORMALIZATION/D0/Spectral/AlphaProfiniteTowerNoGo.lean#L40-L88) (`D0-ALPHA-PROFINITE-TOWER-NOGO-001`). This excludes $12288/5$ for that logarithmic coefficient. It supplies no mass scale or measured $\alpha$.

## 04.10 CKM basis selection and mixing

### Counting parameters

The three interfaces $(9,11),(11,13),(9,13)$ give the triangle in [§04.4.4](#0444-ckm-as-noncommutative-phason-holonomy). Its cycle rank one counts a graph cycle. The familiar CKM count uses further structure. A generic $3\times3$ unitary has nine real parameters. Rephasing three up and three down states removes five phase parameters because the common phase acts trivially. The four parameters left can be written as three angles and a CP phase. The number of generations requires its own assignment. `D0-TOWER-STOP-NOEXT-001` still needs the exhaustivity argument.

### What would imply a hierarchy?

Rank and nullity leave the relative bases free. In the [finite example](../03_FORMALIZATION/D0/ParallelClosure/FiniteDavisKahanGapBound.lean#L27-L60) (`D0-CKM-DAVIS-KAHAN-GAP-BOUND-001`) the selected eigenvalue of $H_u$ is 4 and the omitted eigenvalue of $H_d$ is 0. Thus the [separation in §04.4.6](#0446-ckmpmns-hierarchy-inversion-from-rank-nullity) is 4. With $`\|(I-P_d)P_u\|_{\rm HS}^2=1/5`$ and $`\|V\|_{\rm HS}^2=8`$ the bound reads $16/5\le8$. Physical mixing needs the actual mismatch, projectors and separation. Degeneracy alone permits zero mixing too.

### The two-step finite object

Select up and down bases separately by their scores, then read one in the coordinates of the other. For the proposed orientation seed use the matrix units $E_{ij}$. Take $O_I=E_{12}-E_{21}$ and cycle the indices to obtain $O_J$ and $O_K$.

```math
O_{cyc}=O_I+O_J+O_K
=
\begin{pmatrix}
0&1&-1
\\-1&0&1
\\1&-1&0
\end{pmatrix}.
```

To test one choice, use the [zone order and inverse of §04.8](#the-operator-origin-coefficient-row), with $D_{\rm PNO}=D_\ell=\operatorname{diag}(4,3,1)$. This additional assignment gives

```math
T_{CKM}^{D0}=O_{cyc}G_R^+D_{PNO},
```

with polar factor on the support of $(T_{CKM}^{D0})^\dagger T_{CKM}^{D0}$

```math
U_{addr}=\operatorname{polar}(O_{cyc}G_R^+D_{PNO}).
```

The rows of $O_{\rm cyc}$ sum to zero and its leading $2\times2$ minor is one. Its kernel is the constant line. With $v_i=\sqrt{n_i(33-n_i)}$ and $n=(9,11,13)$, the image of $G_R^+$ is $v^\perp$, which misses that line except at zero. Thus $T=T_{CKM}^{D0}$ has rank two. The polar factor maps $(\ker T)^\perp$ onto $\operatorname{im} T$. A unitary extension must map the line through $D_{\rm PNO}^{-1}v$ onto the constant line $\ker T^\dagger$. Its phase is free.

**Where the target enters.** [`CKMBasisOrigin.lean`](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean) proves `ckm_origin_candidate_matrix_unique` and `ckm_no_free_matrix_at_fixed_basis_origin` given externally supplied strict basis selections. Its concrete carrier has canonical, cyclic and reversed orderings. Scores $(0,1,2)$ and $(1,0,2)$ pick the first two. Their coordinate mismatch is a permutation.

With the [cyclic choice](../03_FORMALIZATION/D0/Claims/CkmExactMatrix.lean#L20-L44), column $j$ has its one in row $j+1$ modulo three (`D0-CKM-EXACT-001`). For general unitary frames set $O_{ij}=\lvert(U_{\rm up}^\dagger U_{\rm down})_{ij}\rvert^2$. The [shell result](../03_FORMALIZATION/D0/Matter/GenerationOverlapResponseOrigin.lean#L78-L94) gives noncommuting selectors. If the frames diagonalize those selectors, a permutation response would make them the same frame up to phases and order, contradicting noncommutation. This argument requires the link to the frames. [§04.4.4](#0444-ckm-as-noncommutative-phason-holonomy) supplies a separate rotation.

For $F_{\rm fl}=I-O$, the [column tests](../03_FORMALIZATION/D0/Matter/CKMNontrivialFlavourAlgebra.lean#L61-L82) sum squares even for permutations. `D0-CKM-NONTRIVIAL-FLAVOUR-ALGEBRA-001` requires the nonpermutation test separately. The [two rotations](../03_FORMALIZATION/D0/Matter/CKMOverlapUnderdeterminationNoGo.lean) $`3`$–$`4`$–$`5`$ and $`5`$–$`12`$–$`13`$ give $O_{12}=16/25$ and $144/169$ in one-based indices (`D0-CKM-OVERLAP-UNDERDETERMINATION-NOGO-001`). A comparison needs physical basis scores, phase and permutation conventions and a renormalization map fixed before reading the data.

### Class 5 and the cost of remembering a label

The unit group modulo 44 has order 20 and is isomorphic to $C_2\times C_{10}$ by reduction modulo 4 and 11. Its subgroups have orders $1,2,4,5,10,20$. Both 1 and 5 are odd. A parity rule that keeps 1 cannot exclude 5 (`D0-CKM-CLASS5-PARITY-EXCLUSION-001`, [parity test](../03_FORMALIZATION/D0/Matter/CKMClass5ParityExclusion.lean#L151-L166), [certificate](../04_CERTIFICATES/vp_ckm_class5_parity_exclusion.py)).

Among the restricted choices $`\{1,5,20\}`$ only length five matches the address count. Diagonal reading accesses five of 25 pairs (`D0-CLASS5-ALIASING-001`). The [selector](../03_FORMALIZATION/D0/Matter/CKMClass5SelectorOwner.lean#L69-L146) prices diagonal, partial and full-register options at $(0,1,20)$ (`D0-CKM-CLASS5-SELECTOR-OWNER-001`). `selector_M1Forced` and `m1_alternative_needs_catalogue` apply at this score. The count 20 measures omitted pairs. It gives neither a storage cost in bits nor a proof that the diagonal preserves every required comparison. The physical costs and coverage of alternatives remain open.

### Three zone lines and two orbits

Let $n=(9,11,13)$, $v_i=\sqrt{n_i}$, $D=\operatorname{diag}(24,22,20)$, $S_{ii}=0$, $S_{ij}=v_i v_j$ for $i\ne j$. Here $v$ uses the zone sizes alone. Then $D-S=33I-vv^T$ annihilates $v$. Neither $D$ nor $S$ separately preserves its line. The [projectors below](#the-intrinsic-degree-frame-and-the-remaining-map) isolate each coordinate and $E_{ii} S E_{jj}=v_iv_j E_{ij}$ gives every off-diagonal matrix unit. The generated algebra is $M_3(\mathbb C)$. Choosing Yukawa frames within it still determines the mixing.

Mapping three zone lines to two window classes or to the two cycles of $P_4\oplus P_3$ requires an assignment. A set map has fibres. A one-dimensional kernel requires a rank-two linear map. Even fixed diagonal weights leave coherences free (`D0-BRANCH-CP-READOUT-NOGO-V15`). In the [two readouts](../03_FORMALIZATION/D0/Integration/V15/BranchAudit.lean#L45-L63), start at $\operatorname{diag}(1/2,1/3,1/6)$ and set the first off-diagonal pair to $1/10$. The leading two-by-two determinant remains positive at $47/300$. Both matrices are positive with trace one and the same diagonal.

## 04.11 SM-facing finite gauge decomposition

### The fixed representation and the charge equations

[`D0.Gauge.FrozenSMGaugeDecomposition`](../03_FORMALIZATION/D0/Gauge/SMGaugeDecomposition.lean#L24-L43) fixes the labels $SU(3),SU(2),U(1)$ and [one generation](../03_FORMALIZATION/D0/Gauge/SMCharges.lean) of left-handed Weyl fields. In the order $(q_L,u^c,d^c,\ell_L,e^c,\nu^c)$ the charges and multiplicities are

$$Y=(1/6,-2/3,1/3,-1/2,1,0),\qquad m=(6,3,3,2,1,1).$$

**Global group.** For the assumed triplet, antitriplet and doublet actions take central phases $(c,w,z)$ with $c^3=w^2=1$ and abelian weights $6Y$. The six phases are $(cwz,c^{-1}z^{-4},c^{-1}z^2,wz^{-3},z^6,1)$. All are trivial exactly when $(c,w)=(z^2,z^3)$ and $z^6=1$ ([central kernel](../03_FORMALIZATION/D0/Gauge/AlbertSMProjection.lean#L95-L137), `D0-ALBERT-SM-GAUGE-PROJECTION-001`). In particular $(1,-1,-1)$ acts trivially. The comparison $12<52$ supplies no embedding into $F_4$. An action on the 27 Albert coordinates must specify its own kernel and preserve the product (`D0-ALBERT-SM-SUBGROUP-REPRESENTATION-OWNER-001`, open).

For a proposed row of rational charges write $X$ as a column. Test the mixed gravitational, $SU(2)^2$, $SU(3)^2$ anomalies in that order, then the abelian cubic
```math
AX=0,\qquad A=\begin{pmatrix}6&3&3&2&1&1\\3&0&0&1&0&0\\2&1&1&0&0&0\end{pmatrix},\qquad C(X)=\sum_i m_i X_i^3=0.
```
[Direct substitution](../03_FORMALIZATION/D0/Gauge/AnomalySums.lean) verifies $Y$ (`D0-GAUGE-MATTER-002`, `D0-SM-ANOMALY-CANCELLATION-OWNER-001`, [certificate](../04_CERTIFICATES/vp_sm_anomaly_cancellation_owner.py)). [Three identical copies](../03_FORMALIZATION/D0/Matter/GenerationAnomalyPreservation.lean#L9-L32) triple the sum of any fixed function of charge (`D0-MATTER-ANOMALY-001`). The number of copies is an input. The [EFT comparison](../03_FORMALIZATION/D0/Gauge/SMGaugeDecomposition.lean#L91-L106) holds the assignment fixed. Its origin and the running of couplings remain open.

**What does neutrality fix?** [`MatterRep.anomalySum`](../03_FORMALIZATION/D0/Matter/RepresentationCarrier.lean#L8-L14) is an input. The [first source](../03_FORMALIZATION/D0/Matter/GeneratedMatterSource.lean#L8-L24) is zero by definition (`D0-MATTER-SOURCE-NEUTRALITY-001`). The [localization interface](../03_FORMALIZATION/D0/Interface/MatterLocalization.lean#L6-L19) requires the source sum to equal this input (`D0-MATTER-LOCALIZATION-001`). A zero total still permits [different local sources](../03_FORMALIZATION/D0/Matter/MatterLocalizationNonuniquenessNoGo.lean#L36-L88) such as $(1,-1)$ and $(2,-2)$. Thus `D0-MATTER-LOCALIZATION-OBSERVABLE-CANONICITY-001` fixes only the total (see `D0-MATTER-LOCALIZATION-NONUNIQUENESS-NOGO-001`).

### Five fields and six fields give different problems

**Five fields.** Omit the last column. Solving the linear equations gives $(a,-a+t,-a-t,-3a,6a)$. Then

$$C=-18a(t-3a)(t+3a).$$

Normalizing $X_{e^c}=6a=1$ excludes $a=0$. The convention $Y_{u^c}<Y_{d^c}$ selects $t=-3a$. The opposite sign exchanges the two quark singlets. See `D0-SM-HYPERCHARGE-ROW-OWNER-001`, [the row theorem](../03_FORMALIZATION/D0/Matter/SMHyperchargeRowOwner.lean#L94-L100) and [its check](../04_CERTIFICATES/vp_sm_hypercharge_row_owner.py).

**Six fields.** The [minor on columns](../03_FORMALIZATION/D0/Matter/HyperchargeAnomalyVariety.lean#L25-L67) $`0,1,4`$ has determinant 3 (zero-based indices). Solve the linear equations with $a=X_0$, $t=X_1+a$, $s=X_4-3a$. Substitution gives

$$X=(a,-a+t,-a-t,-3a,3a+s,3a-s),\qquad C(X)=18a(s-t)(s+t).$$

All rational solutions lie on the three planes $a=0$, $s=t$ or $s=-t$, and every point on them works. See [`six_field_classification`](../03_FORMALIZATION/D0/Matter/HyperchargeAnomalyVariety.lean#L181-L195) and the [exact test](../04_CERTIFICATES/vp_hypercharge_anomaly_variety.py) (`D0-HYPERCHARGE-ANOMALY-VARIETY-2DIM-001`). With $\nu^c$ neutral ($s=3a$), both singlet orders and the line $a=s=0$ survive. The sum of $Y$ and its quark-singlet swap has $(a,t,s)=(1/3,0,1)$ and fails the cubic with $C=6$.

**Normalization.** For $Q=T_3+Y$ with $T_3=\pm1/2$, an integral charge of a $uud$ baryon requires $3Y_q+1/2\in\mathbb Z$. Hence $Y_q$ is an odd multiple of $1/6$. Selecting the smallest positive value gives $1/6$ (`D0-SM-HYPERCHARGE-MINIMAL-DENOMINATOR-001`, [`one_sixth_minimal`](../03_FORMALIZATION/D0/Matter/HyperchargeMinimalDenominator.lean#L51-L65), [certificate](../04_CERTIFICATES/vp_sm_hypercharge_minimal_denominator.py)). Both $1/6$ and $1/2$ pass integrality. The three-quark and minimum rules are extra inputs.

**Choose the branch $s=-t$.** Write $X=uY+b(B-L)$ with $B-L=(1/3,-1/3,-1/3,-1,1,1)$, $a=u/6+b/3$, $t=-u/2$. Before normalization $X_{\nu^c}=b=0$ selects the entire $Y$ line, including zero. Fixing the doublets to their displayed values gives $u+2b=1$, hence [the residual](../04_CERTIFICATES/vp_hypercharge_bl_freedom_localized.py#L63-L84) $X-Y=b(0,1,-1,0,-1,1)$. Now fixing any one singlet to its displayed charge gives $X=Y$. [Lohitsiri and Tong, pp. 2–4](https://arxiv.org/pdf/1907.00514#page=2) use quantization and gauge anomalies to infer gravitational cancellation for five fields. Here we included the gravitational equation from the start.

### From graph currents to charges

On $K(9,11,13)$ a spanning tree gives incidence rank 32 and cycle rank $359-32=327$. Compare the [counts](../03_FORMALIZATION/D0/Matter/HyperchargeFlowLattice.lean#L25-L45) with the [unit minor and triangle](../04_CERTIFICATES/vp_hypercharge_graph_flow_owner.py#L10-L53) (`D0-HYPERCHARGE-FLOW-LATTICE-001`). On the cycle $0\to9\to20\to0$ with unit flow $j$, both $j_{0,9}Y$ and $j_{0,9}(B-L)$ pass all four anomaly tests. These maps pick an edge and an output row. The [representation](../02_REGISTRY/frontier/extension_primitives.csv) and [physical readout](../02_REGISTRY/frontier/passport_index.csv) remain open (`D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001`, `D0-HYPERCHARGE-FLOW-ORIGIN-PASSPORT-001`).

What if the readout respects the graph symmetries? The [zone test](../04_CERTIFICATES/vp_hypercharge_flow_weyl_nogo.py) and [current calculation](../03_FORMALIZATION/D0/Matter/HyperchargeGraphFlowOwner.lean#L43-L109) impose invariance under all within-zone permutations.

- Vertices and symmetric edges each give at most three invariant scalar values. For cyclic weights $(x,y,z)$ in the order $9\to11\to13\to9$, conservation gives $11x=13z$ and $13y=9x$, hence $(13t,9t,11t)$. Reversal adds at most three more values. The five required nonzero charges have [distinct absolute values](../03_FORMALIZATION/D0/Synthesis/EquivariantHyperchargeCarrier.lean#L127-L179). An odd scalar readout would have to realize all ten signs, which is impossible (`D0-EQUIVARIANT-HYPERCHARGE-CARRIER-001`). A different readout or a reason to break the symmetry is needed.
- [Distinct zone sizes](../03_FORMALIZATION/D0/Foundation/GraphSpaceNoIsometry.lean#L27-L51) make the induced action on the zone lines trivial. For equal sizes $11,11,11$ all six zone permutations act and the adjacency quotient has spectrum $22,-11,-11$. On a three-dimensional unitary carrier the commuting Hermitian Cartan generators are simultaneously diagonalizable. Four independent ones would require more space.
- On orthonormal zone indicators the symmetric adjacency has entries $\sqrt{n_i n_j}$ off the diagonal. Its orthogonal eigenlines do not give simple $A_2$ roots at $120^\circ$. The cubic $x^3-359x-2574$ has no root modulo 5 and is irreducible over $\mathbb Q$. Its discriminant $`6\,185\,264`$ lies strictly between $2487^2$ and $2488^2$. The Galois action on the roots supplies no graph symmetry exchanging distinct eigenspaces while commuting with adjacency.

**A sufficient condition.** Supply the [six states and one common charge readout](../03_FORMALIZATION/D0/Bridge/Assumptions/KernelChargeLocalization.lean#L15-L28) through the three zone sums, with zero value at zero. Put the sixth state in the adjacency kernel (`ASSUMP-KERNEL-CHARGE-LOCALIZATION`). Its three sums vanish, [forcing $`b=0`$ on the chosen plane](../03_FORMALIZATION/D0/Matter/HyperchargeBLDirectionBridge.lean#L62-L84) (`D0-HYPERCHARGE-BL-DIRECTION-BRIDGE-001`). The [converse fails](../04_CERTIFICATES/vp_hypercharge_bl_direction_bridge.py) for a probe of only the first zone on a single vertex in the second. Neither the physical readout nor the branch follows from the graph.
<a name="majorana-frozen-scene"></a>

**Does the graph require a Majorana term?** The [charge result of §04.8](#majorana-albert-charge) assumes uncompensated neutrality. It implies $2b=0$. Conversely, $b=0$ permits the term but cannot force a nonzero mass.

1. The rank-four sector of $\mathbb C[Q_8]$ contains two copies of the two-dimensional irreducible representation. On each, two group elements square to $I$ and six to $-I$. The average of the squares is $-I/2$ and its trace is $-1$. A [separate pairing test](../03_FORMALIZATION/D0/Representation/RoleRealStructureNoGo.lean#L74-L105) assumes $J$ surjective and $JR_i=LJ$ for a left convolution $L$. If also $JR_i=R_i^{\pm1}J$, surjectivity gives $L=R_i^{\pm1}$. But $L$ commutes with $R_j$ while $R_i^{\pm1}$ does not, since $ij=-ji$. Other pairings remain open.
2. In the 33-dimensional vertex representation, the adjacency kernel consists of vectors summing to zero on each zone. Every automorphism-invariant covector is zone-constant and annihilates this kernel. A singlet coordinate in the six-field charge space is a different object. Comparing codimensions on different spaces cannot prove or disprove the required identification.
3. [Primality of 359](#0451-what-follows-from-the-prime-edge-count) supplies no map to a direction in this rational charge family. In the [proposed coupling](../03_FORMALIZATION/D0/Matter/HyperchargeU1MassKernelA2.lean#L29-L60), $C(Y)=0$ and $C(B-L)\ne0$ are fields of the input. The theorem returns these fields. It does not construct $C$ from currents or even assume linearity.

The [Majorana test](../04_CERTIFICATES/vp_majorana_not_forced.py) allows both zero and nonzero mass at $b=0$. For the [algebraic coordinate test](../03_FORMALIZATION/D0/Matter/HyperchargeU1MassKernelA2.lean#L67-L71) see `D0.Matter.HyperchargeU1MassKernelA2` (legacy label `D0-HYPERCHARGE-U1-MASS-KERNEL-A2`). The [localization premise](../03_FORMALIZATION/D0/Bridge/Assumptions/KernelChargeLocalization.lean) remains explicit in `D0-HYPERCHARGE-BL-DIRECTION-BRIDGE-001`.

### Where can a gauge action live?

The [given successor](../03_FORMALIZATION/D0/Matter/DSigmaRoleTransitionGraph.lean#L17-L51) cycles through Code, Canon, Test, History and Access (`D0-DSIGMA-CANONICAL-ROLE-ADDRESS-OWNER-001`). The proof checks this table. With part order fixed, the $9\cdot11\cdot13=1287$ triangles form [one orbit](../03_FORMALIZATION/D0/Matter/DSigmaRoleCycleCarrierNoGo.lean#L17-L55) under $S_9\times S_{11}\times S_{13}$. Five roles therefore cannot be identified by five triangle orbits (`D0-DSIGMA-ROLE-CYCLE-CARRIER-CANONICAL-NOGO-001`). The [role frontier](../02_REGISTRY/frontier/role_operator_frontier.csv) lists the remaining maps.

Two [commutant tests](../04_CERTIFICATES/vp_colour_generation_typed_carrier_nogo.py) constrain colour (`D0-COLOUR-GENERATION-TYPED-CARRIER-NOGO-001`).

- On the zone lines, commuting with the simple degree operator restricts $M_3(\mathbb C)$ to the diagonal algebra of dimension three. Replacing the degrees by $24,24,20$ leaves dimension $2^2+1=5$. Requiring commutation with both the original degrees and the adjacency [leaves only scalars](../03_FORMALIZATION/D0/Synthesis/IntrinsicDegreeFibreFrame.lean#L59-L92), since all off-diagonal adjacency entries are nonzero.
- On $\mathbb C[Q_8]$, an operator commuting with all left translations is determined by the image of the identity basis vector. Sending the identity vector to any one of the eight basis vectors extends by right translation. The commutant has dimension eight and cannot contain a nine-dimensional $M_3(\mathbb C)$. Supplying a colour factor in $\mathbb C^3\otimes\mathbb C^2$ enlarges the representation. Edge and feedback carriers remain open.

### The intrinsic degree frame and the remaining map

Compress the $33\times33$ degree operator to the space of zone-constant functions. This [recovers](../03_FORMALIZATION/D0/Synthesis/IntrinsicDegreeFibreFrame.lean#L29-L55) `TypedRepresentationFunctor.degreeOp` (`D0-INTRINSIC-DEGREE-FIBRE-FRAME-001`).

The full degree projectors have ranks $9,11,13$. In the quotient $D=\operatorname{diag}(24,22,20)$ their ranks are one.
Each projector is a polynomial equal to one at its own degree and zero at both others.
Interpolation gives

$$
P_{24}=\frac{(D-22I)(D-20I)}8,\quad
P_{22}=-\frac{(D-24I)(D-20I)}4,\quad
P_{20}=\frac{(D-24I)(D-22I)}8.
$$

The [projectors](../03_FORMALIZATION/D0/Synthesis/IntrinsicDegreeFibreFrame.lean#L115-L162) are pairwise orthogonal, sum to $I$ and reconstruct $D$. [Pairings](../03_FORMALIZATION/D0/Synthesis/IntrinsicDegreeFibreFrame.lean#L165-L188) with the terminal $Q_8$ ranks $(1,4,3)$ and $(4,1,3)$ both give distinct labels. Diagonal signatures $(3,0)$ and $(2,1)$ both commute with $D$. The [current grading](../03_FORMALIZATION/D0/Synthesis/IntrinsicDegreeFibreFrame.lean#L193-L250) from the [neutral and active split](../03_FORMALIZATION/D0/Integration/V15/RawZone.lean#L137-L149) has signature $(2,1)$ but fails degree compatibility (`D0-ZONE-CURRENT-001`).

The full projectors [recover the quotient](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L129-L210) without choosing a vertex per zone (`D0-INTRINSIC-QUOTIENT-RECONSTRUCTION-001`). Let $C$ lift zone values to constants on the fibres and $R$ average over each fibre. Then $RC=I_3,\qquad CR=P_{\rm Reynolds}$.

Invariant rational vertex functions are $\mathbb Q[\deg]$ by the same interpolation. Here the [full transport](../03_FORMALIZATION/D0/Synthesis/SceneNormalizedQuotientDescent.lean#L81-L90) is $T=D_{\rm full}^{-1}A$. Its compression $RTC$ has entries $n_j/(33-n_i)$ for $i\ne j$ and zero diagonal. Use the random-walk operators $L_{\rm full}=I-T$ and $L_{\rm quot}=I-RTC$. Since $`T=CR\,T\,CR`$, [the decomposition](../03_FORMALIZATION/D0/Synthesis/IntrinsicQuotientReconstruction.lean#L410-L483) is

```math
L_{\rm full}=(I-CR)+C\,L_{\rm quot}\,R.
```

The [zone split](../03_FORMALIZATION/D0/Synthesis/ZoneIsGeneration.lean#L89-L128) (`D0-ZONE-IS-GENERATION-001`) is unique. $L_{\rm full}$ acts as the identity on the [archive](#041spine-the-rank-three-split). For the symmetric convention in [§04.8](#the-operator-origin-coefficient-row), conjugate $L_{\rm quot}$ by $\operatorname{diag}(\sqrt{n_i(33-n_i)})$ on the left and its inverse on the right. A physical generation assignment still requires the cross-carrier map.

## 04.12 QCD runtime and confinement grammar

The [coupling comparison in Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02135-qcd-runtime-and-archive-scale) gives a dimensionless value at a specified scale. To predict a hadron mass we still need a colour and support operator, an energy scale, spin, flavour and chiral transfer and a comparison convention. A support gap alone gives neither confinement nor a mass in MeV.

## 04.13 Baryon support and nucleon readout

[Book 02 §02.11.1](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02111-proof-cell-schur-complement-nucleon-core) distinguishes the unweighted gap 9 from the weighted input $\lambda_{B2}=440\cdot9=3960$. Taking $Q^2=2/3$ gives the starting value 2640. The second shift below uses $I/2640$ for the complementary resolvent. With the stated shifts,

$$\lambda_{N{\rm-core}}=2640+1/72+1/1710720+2/3+\delta_0\simeq2640.79859012885.$$

The [proton check](../04_CERTIFICATES/vp_proton_terminal_destructive_readout.py#L8-L36) compares this sum with the archived $2640.7985901288725$. The difference is about $1.79\times10^{-11}$. The [terminal counts](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02112-terminal-destructive-readout-and-the-306-action-cost-theorem) agree exactly at the specified sizes (`D0-PROTON-001`)

$$\Delta_{\rm readout}=\frac{3960}{13}+\frac{3960}{13\cdot20\cdot11}=18\cdot17=306.$$

Thus $\lambda_p^{D0}=\lambda_{N{\rm-core}}-306\simeq2334.79859012885$. Using [Book 03 §03.19.1](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units), take $\Lambda_{\rm act}=38m_ec^2=19.4179601262866254$ MeV and $m_pc^2=\Lambda_{\rm act}\sqrt{\lambda_p^{D0}}$. Then

```math
m_p/m_e=38\sqrt{\lambda_p^{D0}}.
```

[`neutronArchiveSiblingClaim`](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean#L117-L151) gives scores $(1,0,1)$ to the proton line, beta/archive sibling and neutral-leakage branch. [`neutron_archive_sibling_no_free_alternative`](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean#L206-L212) selects the middle label at those scores. The numerical shift is another input

```math
\lambda_n^{D0}=\lambda_p^{D0}+2\sqrt{10}+\delta_0.
```

At the same scale $m_nc^2=\Lambda_{\rm act}\sqrt{\lambda_n^{D0}}$. The proposed beta window $Q_\beta=(m_n-m_p-m_e)c^2$ subtracts one electron rest energy. In units of $\Lambda_{\rm act}$ it is

```math
\epsilon_\beta^{D0}=\sqrt{\lambda_n^{D0}}-\sqrt{\lambda_p^{D0}}-{1\over38}.
```

The [lifetime check](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py#L10-L45) (`D0-NEUTRON-002`) uses $\Gamma_n^{D0}=1/\tau_n$, $\tau_0=h/\Lambda_{\rm act}\simeq2.129816\times10^{-22}$ s and $q_{\rm mass}=1/(1+\delta_0^3)$. It proposes the dimensionless law

```math
\Gamma_n^{D0}\tau_0=(\epsilon_\beta^{D0})^5\delta_0^{19}q_{\rm mass}^{14}.
```

This gives $m_pc^2\simeq938.27105$ MeV, $Q_\beta\simeq0.78263$ MeV and $\tau_n\simeq877.87$ s. The scripts compare with the frozen $938.27208816$ MeV and $878.4$ s references. Replacing 19 by 18 multiplies the lifetime by $\delta_0$, giving $103.62$ s. The check tests sensitivity to that choice. The shifts, exponents and physical transition law still need independent justification.

### 04.13.1 Full-support replacement of local finite variational selector windows

**Where the target enters.** [`Book04FullSupportSelectors.lean`](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean) minimizes the indicator $1_{d \ne d_*}$ of being different from an externally designated target.

| Target | Support | Claim | Uniqueness at this score |
|---|---|---|---|
| 35 | `Fin 71` | `electroweakDepth35FullSupportClaim` | `electroweak_depth35_full_support_no_free_alternative` |
| 306 | `Fin 613` | `protonReadout306FullSupportClaim` | `proton_readout306_full_support_no_free_alternative` |
| 19 | `Fin 39` | `betaUnlockDepth19FullSupportClaim` | `beta_unlock_depth19_full_support_no_free_alternative` |

The supports run from zero through twice the target. The [indicator proof](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean#L12-L31) also selects 18 on `Fin 39` if the target changes to 18. The counts $280/8$, $18\cdot17$ and $2\cdot10-1$ motivate the displayed values. The physical score remains to be derived.

## 04.14 Baryon 40/56 carriers and anonymous poles

The tensor basis `Fin 3 × Fin 3 × Fin 3` has 27 ordered triples. Each orbit under $S_3$ has one sorted representative. The three multiplicities are nonnegative and sum to three, giving $\binom{5}{3}=10$ orbits (`D0-BARYON-S3-SYM-001`, [sorted triples](../03_FORMALIZATION/D0/Matter/BaryonS3Symmetrizer.lean#L67-L89)). The [Lean cancellation](../03_FORMALIZATION/D0/Matter/BaryonS3Symmetrizer.lean#L92-L107) pairs two terms related by a transposition. Pair the six terms this way to see why the full average kills the alternating line.

Adding spin gives the [separate and simultaneous projections](#04cvftf3-which-baryon-poles) of ranks 40 and 56. For the specified signed shift the [exact check](../04_CERTIFICATES/vp_baryon_40_56_anonymous_poles.py) gives 24 and 38 distinct finite poles, respectively. The poles carry no particle names.

The [multiplet criterion](../03_FORMALIZATION/D0/Matter/BaryonMultipletBoundary.lean#L12-L49) `D0.Matter.CanPromoteBaryonMultiplet` requires spin and flavour resolution, the symmetric carrier and a transfer window. The record `nucleonLineOnlyBaryonOperator` deliberately omits them. Its failure identifies which data the nucleon line leaves unspecified. Other baryon masses and widths remain open.

## 04.15 Mesons and the chiral transfer

In the [six-wall example](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L45-L59) of [§04.4.2](#0442-mesons-as-phason-domain-walls) the lower operator is set to $400I_6$. More generally let $E$ index edges, $G$ generations, and $L$ the lower operator on edges. On $E\times G$ take

$$
T=\Pi\left[(L+C^\top C+V^\top V)\otimes I_G
+I_E\otimes F^\top F\right]\Pi.
$$

Here $C$ and $V$ are chiral and spin defects on edges. Only $F$ acts on generations. The diagonal mask $\Pi$ retains a subset of pairs.
For rational matrices and $L\succeq0$, each tensor summand is positive semidefinite. Testing the sum on $\Pi x$ gives $x^\top T x\ge0$
([`meson_transfer_psd`](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean#L89-L113), `D0-MESON-POSITIVE-DEFECT-TRANSFER-001`).

For an edge-only mask, at each retained edge the difference between generations $g,h$ is $`(F^\top F)_{gg}-(F^\top F)_{hh}`$. Hence separation occurs exactly when some edge survives and two of these diagonal entries differ
([`meson_separation_iff`](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean#L115-L142) applied to the squared responses). The lift of $400I_6$ alone fails this test. A generation-dependent mask could itself split responses.

The [finite check](../04_CERTIFICATES/vp_meson_defect_transfer_algebra.py#L16-L59) uses four edges and three generations (`D0-MESON-DEFECT-ALGEBRA-001`). Here `C` and `F` already denote positive responses. The appropriate lemma is [`compressed_psd`](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean#L89-L104).
Their determinants $3849/10000$ and $8639/8000$ are nonsquares in $\mathbb Q$. Neither response is literally $B^\top B$ for a **square rational** $B$, since its determinant would be $(\det B)^2$. The spin term has an explicit rational factor.
The diagonal difference is $(23-19)/20=1/5$. The unmasked matrix is positive definite, so retaining three edges gives rank nine. The script rejects swapped factors. The [mass criterion](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L25-L36) additionally requires a factorization of the full operator and a transfer window.
[Stable gap labels](#0443-meson-k0-gap-labeled-fluctuation-spectrum) (`D0-MESON-K0-001`) and the pion, kaon and rho masses remain open.

### 04.15.1 Higgs scalar projector closure

For the [fixed doublet](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean#L32-L78), $Z=\operatorname{diag}(1,-1)$ eliminates the off-diagonal blocks of a commuting matrix and the swap $X$ equates the diagonal blocks. With multiplicity the [commutant](../03_FORMALIZATION/D0/Claims/HiggsYukawaBlock.lean#L39-L63) consists of $\operatorname{diag}(A,A)$. An idempotent needs $A^2=A$. On a single doublet the only nonzero choice is $I_2$ (`D0-HIGGS-SCALAR-PROJECTOR-CONSTRUCTIVE-001`).

### 04.CVFT.Higgs-Yukawa section transfer

For $Y:\mathcal H_R\to\mathcal H_L\otimes\mathcal H_\phi$, the block $`\left(\begin{smallmatrix}0&Y^\dagger\\Y&0\end{smallmatrix}\right)`$ is Hermitian by construction. [Left compression](../03_FORMALIZATION/D0/Claims/HiggsYukawaBlock.lean#L24-L36) by the identity on $\mathcal H_R$ and $I_L\otimes P_\phi$ on the other block leaves it fixed precisely when $(I_L\otimes P_\phi)Y=Y$ (`D0-HIGGS-YUKAWA-001`).

For $Y=(1,1/2)^\top$, $\operatorname{diag}(1,0)$ fails, yet the [rank-one projection](../03_FORMALIZATION/D0/Claims/HiggsYukawaBlock.lean#L93-L115) $YY^\top/(Y^\top Y)$ fixes $Y$. Neither commutes with both generators. The [two coordinate projectors](../03_FORMALIZATION/D0/Matter/HiggsRadialInstabilityBoundary.lean#L54-L84) are exchanged by $X$. Neither commutes with $T$ of [§04.16.7](#04167-yukawa-overlap-and-scalar-sector-boundary) (`D0-HIGGS-RADIAL-DYNAMICS-MAXIMALITY-NOGO-001`).

A normalized constant vector gives a different test. For every $n>0$, entries $a/\sqrt n$ have norm $\lvert a\rvert$ ([`constant_norm`](../03_FORMALIZATION/D0/VNext2/HiggsAnchorProjector.lean#L40-L56), `D0-EW-002`). The choices $n=39$ and $a=(\sqrt5-2)/2$ give no GeV calibration. See also the [square-face comparison](#046m1-which-assumptions-carry-the-other-interpretations).
In the rational linear section $aY+bZ'$ the second matrix $Z'$ is a possible extra term, distinct from the doublet generator $Z$. Requiring equality to $aY$ for all $a,b$ gives $Z'=0$ at $(0,1)$. The converse is immediate. The choice of $Y$ and the transfer convention remain open. We use $\Lambda_{\rm act}=38m_ec^2$ from [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units).

## 04.16 What determines a Yukawa hierarchy?

Separate the operator coefficients, the shell metric and the basis. Each physical identification needs a map. In particular the [two rotations of §04.10](#the-two-step-finite-object) give off-diagonal entries $12/25$ and $60/169$ in $R^\top E_{11}R$. [Fixing the projector](../03_FORMALIZATION/D0/Matter/YukawaBasisCanonicity.lean#L52-L93) by $R^\top E_{11}R=E_{11}$ forces a rational orthogonal $2\times2$ matrix to be diagonal (`D0-YUKAWA-BASIS-CANONICITY-001`). A physical principle selecting that projector is a further requirement.

### 04.16.1 Coefficient selector boundary

Let $Q$ denote the adjacency quotient **before** row normalization in [Book 02 §02.18.4](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02184-the-zone-matrix-m-and-its-active-spectrum). For a rational operator on the 33 vertices commuting with within-zone permutations and adjacency, the visible block is $aI+bQ+cQ^2$. Commutation with degrees as well [forces a scalar](#where-can-a-gauge-action-live).
Without the degree condition the [value on a mode](../03_FORMALIZATION/D0/Synthesis/YukawaCommutantSpectrum.lean#L25-L76) of eigenvalue $x$ is $a+bx+cx^2$. For $(b,c)\ne(0,0)$ it is irrational since $x$ has degree three. Equality at distinct roots $x,y$ would force $b+c(x+y)=0$, making the third root rational. Thus all three values differ (`D0-YUKAWA-COMMUTANT-SPECTRUM-001`). [Every triple](../03_FORMALIZATION/D0/Synthesis/YukawaQualitativeSelectorNoGo.lean#L68-L104) $(0,1,t)$ for rational $t$ passes (`D0-YUKAWA-QUALITATIVE-SELECTOR-NOGO-001`).
**Inverse problem.** The [spectral comparison](../03_FORMALIZATION/D0/Synthesis/YukawaSpectralFiber.lean#L77-L111) has at most six solutions given the unordered eigenvalues with multiplicity (`D0-YUKAWA-SPECTRAL-FIBER-LADDER-001`). Each of the six labellings fixes at most one rational triple by interpolation. Existence needs a compatible target spectrum.

### 04.16.2 Shell-metric boundary

For $f(t)=t^3-359t-2574$, the endpoint values on $[-13,-12],[-10,-9],[21,22]$ are $(-104,6),(16,-72),(-852,176)$. Continuity puts [one root in each interval](../03_FORMALIZATION/D0/Synthesis/YukawaCommutantSpectrum.lean#L78-L102). A cubic has at most three distinct roots. This proves separation without rounding. There is [one increasing enumeration](../03_FORMALIZATION/D0/Synthesis/TransportRootLabeling.lean#L26-L63) (`D0-TRANSPORT-ROOT-LABELING-CANONICAL-001`). Compare [the numerical check](../04_CERTIFICATES/vp_transport_root_labeling.py#L20-L46).

[Increasing radii](../03_FORMALIZATION/D0/Synthesis/ChargedLeptonShellBridge.lean#L51-L73) assign $e,\mu,\tau$ to the inner, core and outer shells (`D0-CHARGED-LEPTON-SHELL-BRIDGE-001`). [Preserving order](../03_FORMALIZATION/D0/Synthesis/GenerationRootOrderBridge.lean#L24-L64) then assigns the low, middle and high roots (`D0-GENERATION-ROOT-ORDER-BRIDGE-001`). Allowing either monotone orientation leaves [two choices](../03_FORMALIZATION/D0/Synthesis/MassSectorSelection.lean#L23-L53), as [enumerated on six permutations](../04_CERTIFICATES/vp_mass_sector_orientation_bit.py#L19-L47) (`D0-MASS-SECTOR-ORIENTATION-BIT-001`). For radii $(1,1+g,1+2g)$, [the rational parameter](../03_FORMALIZATION/D0/Synthesis/MassSectorMetricUnderdetermination.lean#L53-L82) $a=1+2g$ can be 2 or 3, giving gaps $1/2$ or 1 at the same order (`D0-MASS-SECTOR-METRIC-UNDERDETERMINATION-001`). Choosing $a=\varphi^5=5\varphi+3$ requires extending the scalar field and independently fixing the gap (`D0-PRIM-WINDING-METRIC-001`).

### 04.16.3 Joint completion boundary

On the product of non-scalar coefficient triples and positive rational gaps, the tests for equality, rationality and radial order give the [same answers](../03_FORMALIZATION/D0/Synthesis/MassSectorCompletionNoGo.lean#L136-L170) (`D0-MASS-SECTOR-COMPLETION-NOGO-001`). A unique selection must be sensitive to each factor when the other is fixed. Both dependencies could come from the same physical functional.

### 04.16.4 Nonlinear transfer requirement

An affine function of the radii has zero second difference. The [assigned exponents](#the-operator-origin-coefficient-row) $(0,1/4,1/3)$ have second difference $1/3-2/4=-1/6$. A [direct affine transfer](../03_FORMALIZATION/D0/Synthesis/AffineShellReadoutNoGo.lean) fails for every $g>0$ (`D0-AFFINE-SHELL-READOUT-NOGO-001`).

### 04.16.5 Unique minimal transfer

Set $u=(r-1)/g$. The three coordinates $0,1,2$ give the unique interpolant of degree at most two

$$ P(u)=u/3-u^2/12. $$

The nonzero second difference proves minimal degree two. A difference of two such fits has three zeros and degree at most two, so it vanishes ([uniqueness](../03_FORMALIZATION/D0/Synthesis/CanonicalPuiseuxShellTransfer.lean#L105-L141), `D0-CANONICAL-PUISEUX-SHELL-TRANSFER-001`). Adding $u(u-1)(u-2)R(u)$ for any polynomial $R$ leaves all samples unchanged. A dynamical derivation must explain the interpolation rule or predict the samples directly.

### 04.16.6 Saturation law

The [identity](../03_FORMALIZATION/D0/Synthesis/PuiseuxTransferSaturation.lean#L32-L80) $P(2)-P(u)=(u-2)^2/12$ puts the maximum at two. The increments $1/4$ and $1/12$ have ratio three (`D0-PUISEUX-TRANSFER-SATURATION-001`). This concerns exponents only.

### 04.16.7 Yukawa overlap and scalar-sector boundary

**Overlap.** The [shell matrix](../03_FORMALIZATION/D0/Matter/YukawaShellOverlapMatrix.lean#L39-L66) $`M=\left(\begin{smallmatrix}0&1&0\\1&0&1\\0&1&0\end{smallmatrix}\right)`$ has equal outer rows and a leading minor $-1$, hence rank two (`D0-YUKAWA-SHELL-OVERLAP-MATRIX-001`). The [polynomial](../04_CERTIFICATES/vp_yukawa_shell_overlap_matrix.py) $x(x^2-2)$ gives eigenvalues $0,\pm\sqrt2$ and singular values $0,\sqrt2,\sqrt2$. A separate shell factor ensures commutation with the scalar projector. Keep $M$ fixed and exchange $1/4$ and $1/3$ in the [mass readout](#what-the-shell-resolvent-determines). Both ratios change at fixed coefficients and depth greater than one. The [spectrum](../04_CERTIFICATES/vp_lepton_yukawa_hierarchy_owner.py) leaves the assignment open (`D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001`).

The [trace form on the diagonal](../03_FORMALIZATION/D0/Algebra/AlbertTrilinearInvariant.lean#L61-L112) $\sum_i a_i b_i c_i$ is symmetric. Setting $b=c=e_i$ recovers $a_i$, proving nondegeneracy (`D0-ALBERT-TRILINEAR-INVARIANT-001`). With coordinate projectors $E_i$ the [real calculation](../03_FORMALIZATION/D0/Matter/AlbertYukawaIntertwiner.lean#L125-L140) gives $\operatorname{Tr}(E_i M E_j)=0$ since the diagonal of $M$ vanishes, and $\operatorname{Tr}(E_i M E_j M)=M_{ij} M_{ji}=M_{ij}$ (`D0-ALBERT-TO-YUKAWA-INTERTWINER-001`). The last equality uses symmetric binary entries. In general the product loses the sign of a real symmetric coupling.

**Charge.** In the [Yukawa test](../03_FORMALIZATION/D0/ParallelClosure/CrossGate.lean#L24-L40) use right-handed quarks, hence $X_{u_R}=-X_{u^c}$ and $X_{d_R}=-X_{d^c}$ from [§04.11](#the-fixed-representation-and-the-charge-equations). Both residuals $X_q-X_{u_R}+X_H$ and $X_q-X_{d_R}-X_H$ vanish for $Y$ with $X_H=1/2$ and for $B-L$ with $X_H=0$. Linearity preserves this for the entire plane with the corresponding Higgs charge (`D0-CKM-YUKAWA-KERNEL-CROSSGATE-001`). Setting $X_H=1$ at fixed quark hypercharges fails.

**Stationarity.** Let $f$ be real differentiable, $1-zf>0$ and $z\ne0$. Use [`scalarFeedback_deriv`](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L107-L116) for the derivative. The [rational zero test](../03_FORMALIZATION/D0/Matter/HiggsLogdetStationary.lean#L138-L147) uses a nonzero denominator (`D0-HIGGS-LOGDET-STATIONARY-POTENTIAL-001`).

$$ S=-2\log(1-zf),\qquad S'=\frac{2zf'}{1-zf},\qquad S'=0\iff f'=0.$$

For $f=\theta/(1+\theta^2)$ at $z=1/3$ both $\theta=-1$ and $1$ are stationary. For $f=a\theta+b\theta^2$ the quadratic coefficient of $S$ is $z^2a^2+2zb$. More generally, [`scalarFeedback_profile`](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L118-L140) shows that **any** real potential $U$ has a unique unrestricted profile $f=(1-\exp(-U/2))/z$ on the positive logarithm domain.

Fix $z=1/3$ and the same doublet projector $I_2$. The [two potentials](../04_CERTIFICATES/vp_higgs_logdet_stationary.py#L39-L55) $U=\theta^2$ and $U=(\theta^2-v^2)^2$ are stationary at zero. Their curvatures there are $2$ and $-4v^2$ for $v>0$. The minima occur at zero in the first case and at $\pm v$ in the second. Fixing the sign or the nonzero radius requires an independent restriction on the physical profile (`D0-PRIM-HIGGS-SSB-SIGN-001`).

**Orbit.** For $`T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)`$, $T^2$ has determinant one and trace three. Its larger eigenvalue exceeds one, so $T$ has infinite integral order. Modulo 44 the [order is 30](../03_FORMALIZATION/D0/Matter/HiggsReturnQuotientAction.lean#L20-L32) (`D0-HIGGS-RETURN-QUOTIENT-ACTION-OWNER-001`). Check $T^{30}=I$ and exclude exponents $15,10,6$, hence every proper divisor. In particular $T^{44}\ne I$.
Over $\mathbb Z/44$, comparing entries gives $TQ=QT$ exactly for $Q=aI+bT$. Since $T^2=I-T$, this includes every polynomial in $T$. Of the $44^2$ matrices [eight are idempotent](../04_CERTIFICATES/vp_higgs_condensation_present_core_maximality_nogo.py). All are fixed under $Q_n=T^nQ_0T^{-n}$ (`D0-HIGGS-PHASON-ORBIT-TRIVIAL-NOGO-001`). The [polynomial obstruction](../03_FORMALIZATION/D0/Matter/HiggsCondensationPresentCoreMaximalityNoGo.lean#L16-L34) concerns this conjugation route (`D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001`).
Choosing $Q_0=\operatorname{diag}(1,0)$ gives [30 distinct idempotents](../04_CERTIFICATES/vp_higgs_phason_orbit_nontriviality.py#L18-L28). Already $`Q_1=\left(\begin{smallmatrix}0&0\\1&1\end{smallmatrix}\right)`$ is nonsymmetric. This calculation uses inverse conjugation in a residue ring. The [condensation question](../02_REGISTRY/frontier/higgs_phason_frontier.csv) (`D0-HIGGS-PHASON-CONDENSATION-OWNER-001`) still needs a physical action, an equation for the order parameter, stability and calibration. The geometry (`D0-TORUS-CORE13-GEOMETRY-001`) and the scalar projector supply no vacuum expectation value.

## 04.17 Photon scattering and finite resolution comparisons

For unpolarized beams take only the tree-level photon channel

```math
e^+e^-\to\gamma^*\to\mu^+\mu^-.
```

Let $s$ be the squared centre-of-mass energy in units with $\hbar=c=1$. Neglect the electron mass. For $s\ge4m_\mu^2$ put $\beta_\mu=\sqrt{1-4m_\mu^2/s}$. With [the proposed factor](#045-terminal-matter-triad) $`D_e^2=1+\delta_0/3`$ and a specified exponent $n$, consider

```math
\sigma^{(n)}(s)=
{4\pi\alpha_{top}^2\over3s}\beta_\mu
\left(1+{2m_\mu^2\over s}\right)(D_e^2)^n.
```

**Which part comes from scattering theory?** In the [muon pair cross section](https://people.physik.hu-berlin.de/~fjeger/ll.pdf#page=127) take $m_e^2/s\to0$ at fixed $m_\mu^2/s$. For $t=\cos\theta$ the angular factor $1+t^2+(4m_\mu^2/s)(1-t^2)$ integrates to $\tfrac83(1+2m_\mu^2/s)$ on $[-1,1]$. Multiplication by $\pi\alpha^2\beta_\mu/(2s)$ gives the result at $n=0$ with the chosen $\alpha$.

The [edge value](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0312-spectral-action-reading-of-mass-and-α-the-zeta-residue-route-the-1542) $`\alpha_{\rm top}`$ and $n$ require separate justification. A change $n\to n+1$ rescales the full rate by $D_e^2$ while leaving the normalized angular shape unchanged. This comparison omits $Z$ exchange, loops, event selection and [detector cuts](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0317-scattering-and-decay-comparisons).

**A proposed deep-inelastic readout.** Fix a normalized baryon state $\psi_{\rm bar}$, a self-adjoint generator $L_{B,2}$ on a finite support, a resolution projector $\Pi_{B,2}(\lambda)$ and a partition of the identity by channel projections $\Pi_i$. At $u\ge0$ consider

```math
f_i^{D0}(\lambda,u)=
{\langle\psi_{bar}|\Pi_i\Pi_{B,2}(\lambda)e^{-uL_{B,2}}|\psi_{bar}\rangle
\over
\sum_j\langle\psi_{bar}|\Pi_j\Pi_{B,2}(\lambda)e^{-uL_{B,2}}|\psi_{bar}\rangle}.
```

For mutually commuting factors the products are positive semidefinite by simultaneous diagonalization. A positive denominator then gives a probability vector.

To test the role of commutation, set $u=0$, $\Pi_1=\operatorname{diag}(1,0)$, $\Pi_2=I-\Pi_1$, project onto $(1,1)/\sqrt2$ for the resolution cut and take $\psi_{\rm bar}=(1,-2)/\sqrt5$. The numerators are $-1/10,1/5$ and the normalized pair is $(-1,2)$. With $(1,i)/\sqrt2$ the first numerator becomes $(1+i)/4$. Interpreting these channels as parton distributions requires a map to the kinematic variables, a factorization scheme and a sampling model.

## 04.18 External carrier and string/F-theory comparison

**Structural comparison.** The [three inputs to the filter](../04_CERTIFICATES/vp_ftheory_lw2016_d0_filter.py#L147-L246) (`D0-FTHEORY-001`) have different roles. Before lifting, $SU(3)\times SU(2)\times U(1)^2$ has rank five and the test lists two exotic sectors. Removing one abelian factor and lifting the exotics are assumptions of the second row. It leaves the number of free scales and the terminal dimension unknown. The third row supplies zero free scales and dimension 13 to test the acceptance rule.

**Chiral indices.** Read [Lin and Weigand, §4.3, Tables 4.1 and 4.2](https://arxiv.org/pdf/1604.04292v2#page=24). Group the supplied signed entries as in the [recombination test](../04_CERTIFICATES/vp_ftheory_lw2016_chiral_recombination_layer.py#L77-L158) (`D0-FTHEORY-002`). For $Q,u^c,d^c,L+H_u+H_d,e^c$ the five sums in the first table's convention are $3,-2-1,1-4,-2+1-2,2+1+0$. Their absolute values are three. This checks an assignment of labels. The proposed lifting depends on the available vector-like states. The sign convention and the map to physical observations still need justification.

**Source check.** The [flux record](../04_CERTIFICATES/vp_ftheory_lw2016_chiral_recombination_layer.py#L52-L74) states $\mathbb P^3$ and $H^3=1$. The example at [equations (4.3) and (4.5)](https://arxiv.org/pdf/1604.04292v2#page=23) uses $\operatorname{Bl}_1\mathbb P^3$ and $H^3=0$ in the indicated basis. A comparison of the flux expressions would also need a change of basis. The sums use only the table entries. The [printed decision](../04_CERTIFICATES/vp_ftheory_lw2016_chiral_recombination_layer.py#L159-L184) supplies no independent computation of their intersections.

## 04.19 Bare invariants and dressed comparison values

A finite observable belongs to the specified carrier and detector

```math
O_{D0}^{bare}\in \operatorname{Obs}_{D0}^{finite}.
```

A comparison value is

```math
O_{SM}^{\mathsf S}(\mu)
=
\mathfrak D_{SM}^{D0}(\mathsf S,\mu,\Lambda_{act})
[O_{D0}^{bare}].
```

Record the scheme $\mathsf S$, scale $\mu$, fields, beta functions, threshold conventions, reference data, allowable variations and a failure criterion before evaluation. For example the [electron calibration](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) enters $\Lambda_{\rm act}$. A comparison using that same electron mass inherits this input. Introducing fields or thresholds after comparison changes the model.

## 04.20 Claim classification for the active matter book

| Sector | Reusable result | Needed for a physical prediction |
|---|---|---|
| [Photon](#0417-photon-scattering-and-finite-resolution-comparisons) | Massless line model and restricted scattering expression | Coupling, exponent, detector and radiative corrections |
| Charged leptons | Finite transfer for a specified coefficient row | Coefficients, gap and physical matching |
| [Neutrinos](#049-neutrino-leakage-sector) | Conditional splitting ratios and one-mode comparison | Propagating modes and mass assignment |
| CKM and PMNS | Basis and overlap examples, numerical comparisons | Physical basis completion, phases and running |
| Generations | Three degree lines and conditional order matching | Representation and exhaustivity |
| Gauge | Fixed field ledger with anomaly cancellation | Origin of the ledger and singlet rule |
| Proton and neutron | Subtraction by 306 and a conditional lifetime calculation | Physical transition and score |
| Other baryons | Symmetric triple space and signed-shift poles | Spin, flavour and resonance identification |
| Mesons | Typed lifted defects | Stable gap labels and spectroscopy |
| Higgs | Doublet projector and Hermitian block | Condensation, stability and hierarchy |

## 04.21 Falsification rules

1. At fixed score and support, test the strict inequality against **every** other candidate. Even a tie with the proposed minimizer refutes [strict selection](../03_FORMALIZATION/D0/Matter/FiniteSelector.lean#L20-L51).
2. At fixed bases, ordering and convention, a different matrix contradicts the transfer. To test a [permutation witness](../03_FORMALIZATION/D0/Matter/GenerationOverlapResponseOrigin.lean#L31-L38), require a single bijection of the column indices, with a one at the assigned column of each row and zeros elsewhere. Three equal rows $(1,0,0)$ pass the row count and fail this test.
3. A support value used as a mass without a transfer, a second hidden calibration or a fit to the test data invalidates the predictive comparison. Preserve the resulting negative evidence at that scope. In the [PDG example](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#05151-pdg-strict-passport-protocol), choosing a formula after observing each mass guarantees a passing median throughout the stated interval in exact arithmetic.

## 04.22 Remaining matter operator frontiers

Start with the missing map in [§04.20](#0420-claim-classification-for-the-active-matter-book). For the [edge coefficient](#04cvftedge-sector-electromagnetic-coefficient-target) check which input sets the correction. For the [lepton cover](#what-the-shell-resolvent-determines) check the branch assignment. Gravitational use also needs the variation of the full matter action in [Book 07 §07.31](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0731-which-stress-is-visible-to-a-variation).

## 04.23 Finite transfer interfaces

| Interface in `D0.Matter` | What a caller receives |
|---|---|
| [`ChargedLeptonMassTransfer`](../03_FORMALIZATION/D0/Matter/ChargedLeptonMassTransfer.lean#L12-L53) | At the fixed electron terminal and coefficient origin, the rational factors $r_g B_g$ and exponents are determined. For the depth and physical units see [§04.8](#the-operator-origin-coefficient-row). |
| [`FrozenCKMMatrixTransfer`](../03_FORMALIZATION/D0/Matter/CKMExactTransfer.lean#L11-L30) | `origin_is_concrete` fixes the ordered bases. `matrix_eq` fixes how to read the [overlap](#0410-ckm-basis-selection-and-mixing). |
| [`HiggsYukawaProjectorBridge`](../03_FORMALIZATION/D0/Matter/Book04OperatorBoundary.lean#L67-L96) | `higgs_section_iff` reduces this rational linear test to $P=I_2$, zero extra column and a supplied transfer convention. A common scale hidden in the input column escapes the test. |

## 04.24 How to apply the selection proofs

A [strict selector certificate](../03_FORMALIZATION/D0/Matter/FiniteSelector.lean#L57-L74) supplies the strict inequalities. [`book04_selector_claim_no_free_alternative`](../03_FORMALIZATION/D0/Matter/Book04Selectors.lean#L23-L44) excludes a second selection for the same score. In [`CKMExactMatrixCertificate`](../03_FORMALIZATION/D0/Matter/CKMExactMatrixCertificate.lean#L6-L30), `concrete_ckm_matrix_entries_closed` and `frozen_ckm_exact_matrix_closed` put the ones at $(0,2),(1,0),(2,1)$ and all other entries at zero. Each column occurs once. The physical basis choice remains in [§04.10](#0410-ckm-basis-selection-and-mixing).

For a [single doublet](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean#L48-L78) a nonzero idempotent commuting with the two specified matrices is the identity. With several copies, [`D0.Claims.doublet_commutant`](../03_FORMALIZATION/D0/Claims/HiggsYukawaBlock.lean#L37-L61) gives $\operatorname{diag}(A,A)$. A projector onto one copy already gives a proper nonzero choice. See [§04.16](#0416-what-determines-a-yukawa-hierarchy) for the additional selection problem.

## 04.T Torus/Core13 Matter Integration Boundary

- For [rational](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L11-L30) $`a>1`$, [the three radii](../03_FORMALIZATION/D0/Geometry/TorusShellAttachment.lean#L39-L95) are $1,(a+1)/2,a$. The shell sizes 9, 11, 13 are assigned by name (`D0-TORUS-SHELL-ATTACHMENT-001`). Using the irrational $\varphi^5$ exactly would require a change of scalars.
- The [commutator](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L85-L99) at $`(0,1)`$ is $(a-1)/2>0$ (`D0-TORUS-CORE13-GEOMETRY-001`, `D0-TORUS-GENERATION-SELECTOR-001`). The [overlap source](../03_FORMALIZATION/D0/Matter/GenerationOverlapResponseOrigin.lean#L85-L95) concludes noncommutation (`D0-TORUS-GENERATION-OVERLAP-001`). [Transferring a non-permutation response](../03_FORMALIZATION/D0/Matter/CKMNontrivialFlavourAlgebra.lean#L44-L50) requires that property as a premise. The [numerical test](../04_CERTIFICATES/vp_generation_selector_origin.py#L49-L79) chooses eigenbases of phase drift $D$ and $D+A_{\rm radial}$ at $a\approx\varphi^5$. For this pair a permutation of squared overlaps would make the eigenbases agree up to phases and ordering. The two operators would commute, contradicting the displayed entry. Other choices need their own comparison.
- For $F_{\rm fl}=I-O$, [squared column norms](../03_FORMALIZATION/D0/Matter/CKMNontrivialFlavourAlgebra.lean#L55-L82) are nonnegative for every real $O$. Even the permutation in [§04.24](#0424-how-to-apply-the-selection-proofs) gives three values of 2, since each column moves to a different coordinate. Use the [lift of §04.15](#0415-mesons-and-the-chiral-transfer) on the product carrier.
- [`BaryonS3Symmetrizer`](../03_FORMALIZATION/D0/Matter/BaryonS3Symmetrizer.lean#L9-L23) counts $3^3=27$ ordered triples. The [Core-13 comparison](../04_CERTIFICATES/vp_core13_shell_geometry_passport.py#L149-L189) (`D0-PASSPORT-CORE13-001`) uses the [PDG masses](../05_EXPERIMENTS/PDG/pdg_dataset_manifest.json) to fit circles. Sets A and C in the [protocol](../05_EXPERIMENTS/PDG/core13_geometry_protocol.json) share indices 2 and 3. The two reported ratios use the same fitted radius B. Treating the two fits as independent evidence would require a covariance analysis. A Higgs observable needs its own readout.

## 04.V Nuclear shell-contact SRC operator

Let $\mathcal W_J^{D0}$ map the neutron shell space to the proton shell space. Write $P_n^{\rm shell},P_p^{\rm shell}$ for the respective orthogonal projectors on occupied states. The proposed short-range proton-neutron contact is

```math
\mathcal C^{D0}_{SRC}(A)
=
\operatorname{Tr}\!\left(
P_p^{shell}\,
\mathcal W_J^{D0}\,
P_n^{shell}\,
(\mathcal W_J^{D0})^\dagger
\right).
```

The trace is over the proton space. Writing $P_n,P_p$ for the two projectors and using idempotence and cyclicity, we obtain $`\|P_p^{\rm shell}\mathcal W_J^{D0}P_n^{\rm shell}\|_{\rm HS}^2`$. This sums squared matrix elements between occupied states. The occupancies $`p_\alpha,n_\alpha`$ count the selected states in each shell $\alpha$ of degeneracy $g_\alpha=2j_\alpha+1$. Suppose the mean squared element for each occupied pair of shells is $\omega_\alpha/g_\alpha$ on the diagonal and $\delta_0\omega_{\alpha\beta}/\sqrt{g_\alpha g_\beta}$ off it. Counting pairs then gives the model

```math
\mathrm{SCI}_{D0}(A)
=
\sum_{\alpha=(n,\ell,j)}
\omega_\alpha
\frac{p_\alpha n_\alpha}{2j_\alpha+1}
+
\delta_0
\sum_{\alpha\ne\beta}
\omega_{\alpha\beta}
\frac{p_\alpha n_\beta}{\sqrt{g_\alpha g_\beta}}.
```

The map, occupancies and weights are inputs. For the **same-shell term only**, take a common closed core and one valence $f_{7/2}$ shell of degeneracy eight with weight one. Occupancies $(p,n)$ for Ca-40, Ca-48 and Fe-54 are $(0,0),(0,8),(6,8)$. The core cancels in the differences of this term.

```math
\Delta \mathrm{SCI}^{same}_{Ca48-Ca40}=\frac{0\cdot 8}{8}=0,
\qquad
\Delta \mathrm{SCI}^{same}_{Fe54-Ca48}=\frac{6\cdot 8}{8}=6.
```

The [Lean calculation](../03_FORMALIZATION/D0/Matter/NuclearShellContactSRC.lean#L33-L77) uses natural-number division (`D0-SRC-001`). It is exact for these inputs. With one proton and one neutron in that shell it would give 0 where the formula gives $1/8$.

The [two order tests](../03_FORMALIZATION/D0/Matter/NuclearShellContactSRC.lean#L79-L114) use **mass increments** $(8,6)$ and **neutron excesses** $N-Z=(8,2)$ in Ca-48 and Fe-54. The [Python witness](../04_CERTIFICATES/vp_nuclear_shell_contact_src.py#L55-L87) also checks the **increments** in neutron excess $(8,-6)$. Each pair decreases while the two contact increments rise. This excludes nondecreasing predictions from each indicated variable alone for that comparison. [Book 05 §05.12a](BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#0512a-destructive-no-go-stress-tests) explains why this leaves other mass laws and density dependence open.

The [saved comparison](../05_EXPERIMENTS/NuclearSRC/nature2026_src_results.csv) uses per-nucleus $(e,e'p)$ cross-section ratios from [Nguyen et al.](https://doi.org/10.1038/s41586-026-10616-2) (PMID 42236944). [Figure 2](https://www.nature.com/articles/s41586-026-10616-2#Fig2) gives ten bins in missing momentum from 0.375 to 0.700 GeV/$`c`$. [Figure 3](https://www.nature.com/articles/s41586-026-10616-2#Fig3) gives the integrated ratios.

| Ratio | Integrated value (Fig. 3) | Inverse-variance mean of ten bins (Fig. 2) | Model contact increment |
|---|---|---|---|
| Ca-48 / Ca-40 | $1.097\pm0.028$ | $1.09270\pm0.01757$ | 0 |
| Fe-54 / Ca-48 | $1.493\pm0.039$ | $1.47410\pm0.02631$ | 6 |

Only the ordering is compared. For bin ratios $r_i$ and quoted errors $\sigma_i$, use $w_i=1/\sigma_i^2$, $\bar r=\sum_i w_i r_i/\sum_i w_i$ and standard error $1/\sqrt{\sum_i w_i}$, ignoring correlations. Averaging ratios this way differs from integrating the two cross sections before division.

Predicting cross-section ratios from contact increments requires a separate response model. From the repository root run the [synthetic witness](../05_EXPERIMENTS/NuclearSRC/synthetic_src_results.csv) and check the [manifest](../05_EXPERIMENTS/NuclearSRC/nature2026_src_manifest.json). The final command also needs `pandas`, an XLSX reader such as `openpyxl` and the two workbooks. It uses the manifest's local paths first, downloads missing files and checks both digests before comparing with the saved results.

```sh
python3 -B 04_CERTIFICATES/vp_nuclear_shell_contact_src.py
python3 -B 04_CERTIFICATES/vp_nuclear_shell_contact_src.py --mode manifest_only
python3 -B 04_CERTIFICATES/vp_nuclear_shell_contact_src.py --mode nature2026_source_data --fetch --check
```

If the publisher is unavailable, the [saved-table check](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#maintenance-and-empirical-verification-notes) verifies the displayed rounding and ordering from the CSV only. Recomputing the bin means requires the original workbooks.

### 04.CVFT.Gauge-boundary commutator obstruction

For an orthogonal projector $P_N$ put $Q_N=I-P_N$. If $g_{U(1)}$ commutes with $P_N$, then $Q_Ng_{U(1)}P_N=0$. Commutation with this projector is an assumption even for an abelian group. For a general update $U_N$ and $F_N=P_NU_N^\dagger Q_NU_NP_N$,
```math
\langle\psi,F_N\psi\rangle
=
\|Q_NU_NP_N\psi\|^2.
```
The internal lower-bound target is
```math
\langle\psi_{color},F_N\psi_{color}\rangle\ge m_{gap}^2\|\psi_{color}\|^2.
```
Suppose $P_N$ retains $e_1,e_2$ of an orthonormal triple and $U_N$ swaps $e_2,e_3$ while fixing $e_1$. Then $[P_N,U_N]\ne0$ but $F_Ne_1=0$. A gap $m_{\rm gap}>0$ on the proposed colour space requires the least singular value of the restricted leakage map to be at least $m_{\rm gap}$. Even then one needs a theorem relating the bound to stable poles and its behaviour under refinement to compare with confinement.

### 04.CVFT.Edge-sector electromagnetic coefficient target

The finite model takes $F_E=\varphi^{-2}I_{359}-\varphi^{-5}|\omega_0\rangle\langle\omega_0|$ for a unit seam vector. Both eigenvalues lie in $[0,1]$. Thus $S=\sqrt{F_E}$ and $C=\sqrt{I-F_E}$ are commuting self-adjoint functions of $F_E$ with $C^2+S^2=I$. On two copies let $U_E$ have block rows $(C,-S)$ and $(S,C)$. These identities give $U_E^\dagger U_E=I$. Projecting onto the first and second copies with $P_E$ and $Q_E$ gives, on the first copy,
```math
F_E=P_EU_E^\dagger Q_EU_EP_E,
\qquad
\operatorname{Tr}(F_E)=\frac{359}{\varphi^2}-\varphi^{-5}.
```
The [numerical dilation](../04_CERTIFICATES/vp_edge_alpha_trace_constructive.py#L29-L65) assigns the seam to the first coordinate. The [exact zeta identity](../03_FORMALIZATION/D0/Spectral/ZetaResidueAlpha.lean#L32-L59) at $-1$ counts 358 bulk entries and one corrected entry (`D0-EDGE-ALPHA-001`). The physical origin of the seam, the embedding of the [seven auxiliary coordinates](#what-the-shell-resolvent-determines) and the continuation for the physical dynamics remain open (`D0-EDGE-002`).

**Does proximity select the trace?** Compare the leading term alone with the [2018 reference](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law) $137.035999084$. The [search](../04_CERTIFICATES/vp_alpha_leading_term_sweep.py) takes $N\varphi^p+m\varphi^q$ with integers $1\le N\le500$, $1\le |m|\le12$ and $|p|,|q|\le20$. At absolute error below $4\times10^{-4}$, [checking the full range](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#maintenance-and-empirical-verification-notes) gives twelve tuples and three values. Both $221\varphi^{-1}+5\varphi^{-5}$ and $375\varphi^{-6}+4\varphi^7$ are closer than the assigned trace. Only the latter rival survives at $2.5\times10^{-4}$. The extra terms in §02.13.h have their own assumptions.

## 04.25 Distinguishing a matter weight from a volume term

The two scalar scales in [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) have fixed independent readings. Consider two explanations of an observed metric error. The [payment ambiguity](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#joint-limit) gives opposite changes to their weights at the same total gain. A missing variation of the volume gives an error proportional to the metric. The [early and coherent readings](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-the-early-receipt-fixes-the-price) rule out that freedom on the [two-pass clock](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#receiver-payment-verification), with its specified earlier tests. The following test separates these errors in observations or proposed changes of the clock.

Write $\Phi_a=\log\ell_a$, $J_a=d\Phi_a\otimes d\Phi_a$ and $T_a=3(J_a-\tfrac12\operatorname{tr}_g(J_a)g)$ for $a=0,15$. Use four dimensions with signature $(+---)$. For this test suppose the measured error relative to equal weights has the form

$$
 E=L g+r(T_0-T_{15}),\qquad D_J=J_0-J_{15}.
$$

Here $L$ and $r$ are unknown, and the measured fields keep their original units. Since $\operatorname{tr}_g E=4L-3r\operatorname{tr}_g D_J$, the trace-free part $S=E-\tfrac14(\operatorname{tr}_g E)g$ equals $rU$ with $U=3(D_J-\tfrac14\operatorname{tr}_g(D_J)g)$. On any unit timelike direction $u$ with $U(u,u)\ne0$,

$$
 r=S(u,u)/U(u,u),\qquad L=\tfrac14\operatorname{tr}_g E+
                         \tfrac34r\operatorname{tr}_g D_J .
$$

The [interval moments](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0754-what-one-causal-interval-can-measure) give $J_a(u,u)$ and $\operatorname{tr}_gJ_a$ in the limit by applying the variance formula to each field separately. Keep the two variances before taking their sum. Use other directions to test the same two coefficients. An interval with $U(u,u)=0$ cannot identify $r$ this way. Require a measured lower bound on the denominator before using noisy data. Alternatively use the field slopes on the [five geodesics](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0756-five-geodesics-for-energy-seven-for-curvature). The square on the rest ray estimates each longitudinal component and the signed weighted sum of squares estimates its trace.

If $U(u,u)=0$ for **all** unit timelike directions, homogeneity gives zero on the open timelike cone. The quadratic polynomial is then identically zero, so $D_J$ is proportional to $g$. Its rank is at most two, whereas $g$ has rank four. Hence $D_J=0$. Equality of the two outer products forces the covectors to agree up to sign, as one sees by comparing a nonzero column or observing that both vanish. Conversely, this equality makes every $r$ invisible in the metric.

The [extra expanding branch](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0852-the-extra-expanding-solution) has equal gradients. Nullity alone does not imply this degeneracy. With covectors $(1,1,0,0)$ and $(2,2,0,0)$ in an orthonormal frame, both traces vanish and $U_{00}=-9$. The test identifies coefficients within the stated form of $E$. The scalar equations and the origin of each physical coefficient remain independent checks.

## 04.26 Two wave equations from the shape of a curve

**What can the metric miss?** Use the smooth fields of [§07.53](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing) after the internal equations. Here $E=G-T_0-T_{15}$ denotes the full metric residual, with $G$ the Einstein tensor. No two-parameter form from [§04.25](#0425-distinguishing-a-matter-weight-from-a-volume-term) is assumed. Put $\Phi=(\log\ell_0,\log\ell_{15})$, $b=\Box_g\Phi$ and write $R$ for the spacetime scalar curvature. Suppose first that $E=0$ throughout the region. Then the two wave equations follow wherever $d\Phi$ has rank two. On a patch of constant rank one there is one possible error, normal to the curve traced by the fields. Its **vector**, in the two original field coordinates, is

$$
 3b=R K,\qquad K=\frac{d^2\gamma}{ds^2},
$$

where $\gamma$ is the field curve with Euclidean arc length $s$. A straight curve gives both waves. So does any bend carried by a null gradient. The [two circles](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#identical-fields-along-a-clock) have equal bending and different $R$.

### Proof and the missing parallel component

Symmetry of the scalar Hessian cancels the derivative of the trace term in each divergence, giving $`\operatorname{div}_g T_a=3b_a\,d\Phi_a`$. Thus by Bianchi, $(\operatorname{div}_g E)(X)=-3 b\cdot d\Phi(X)$ for every $X$. This proves the rank-two assertion. Work on an open patch of constant rank one. Use one field with nonzero differential as a coordinate. The other is independent of all the remaining coordinates, so locally $\Phi=\gamma(s)$ with $ds\ne0$. Write $T=\gamma'$ and $J=ds\otimes ds$. Direct differentiation gives

```math
 b=T\Box_g s+K\,\operatorname{tr}_gJ,\qquad
 T\cdot K=0,\qquad 3\operatorname{tr}_gJ=R+\operatorname{tr}_g E.
```

The last equality is the trace of the metric residual. The first is the chain rule for the wave operator, obtained by contracting the Hessian with $g^{-1}$ of signature $(+---)$ (compare the [Riemannian composition formula, Lemma 1.1.5](https://d-nb.info/138522679X/34#page=18)). Thus along **any** smooth path of velocity $X$ with $V=d\Phi(X)\ne0$,

$$
 3b=(R+\operatorname{tr}_g E)K
     -(\operatorname{div}_g E)(X)\frac{V}{|V|^2}.
$$

Indeed $V$ spans the tangent line. Bianchi fixes the projection of $3b$ onto this line. Both terms are unchanged by a regular reparametrization. This proves the formula for $E=0$. Conversely, start with $E=0$ for one harmonic field $s$ and stress $3(J-\tfrac12 g\operatorname{tr}_g J)$. Every unit-speed bending of $s$ preserves $J$ and hence the metric equation. The new pair solves the waves exactly when $RK=0$.

At rank zero on an open set the fields are constant. The open sets of locally constant rank together are dense, since in every open set a nonzero minor of maximal rank stays nonzero nearby, or the rank is zero throughout. Continuity of $b$ extends the zero test across rank changes. Do not divide by a small speed at a critical point or infer rank one from one path.

### Three readings without a time calibration

On a constant rank-one patch take the two positive scales at three ordered events on a path with nonzero field velocity $V$ at the centre. Work locally so the centre lies between the other readings in arc length. Compute componentwise

$$
 A=2\frac{\ell_- -\ell_c}{\ell_-+\ell_c},\qquad
 B=2\frac{\ell_+ -\ell_c}{\ell_++\ell_c},\qquad D=B-A,\quad P=I-\frac{DD^\top}{D^\top D}.
$$

Each ratio is $2\tanh(\Delta\Phi/2)=\Delta\Phi+O(|\Delta\Phi|^3)$. For $E=\lambda g$ on the patch supply the scalar curvature $R_c$ at the centre and the three values of $\lambda$ independently. The [rational estimator](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/delivery.py#L41-L63) is

$$
 \widehat K=\frac{P(A+B)}{-A\cdot B},\qquad
 \widehat{3b}=(R_c+4\lambda_c)\widehat K
              -(\lambda_+-\lambda_-)\frac{D}{|D|^2}.
$$

Here $\operatorname{div}_g E=d\lambda$. The two scale units cancel separately. Reversing the event order preserves the result. Require $A\cdot B<0$ and resolve both chords above noise.

To see convergence, orient the curve along the path. For successive arc lengths $a,c>0$ shrinking to zero,

$$
 A=-aT+a^2K/2+O(a^3),\qquad B=cT+c^2K/2+O(c^3).
$$

Use $P(A+B)=2\det(B,A)(-D_2,D_1)/|D|^2$ in coordinates $1,2$. The determinant is $ac(a+c)\det(T,K)/2+O(ac(a+c)^2)$ and $-A\cdot B\sim ac$. Hence $\widehat K=K+O(a+c)$ even for unequal spacings. Since $D/(a+c)\to T$, the factor $(\lambda_+-\lambda_-)D/|D|^2$ tends to $(d\lambda/ds)T$ along the path. For a smooth symmetric step $\pm h$ the errors are $O(h^2)$ by parity and Taylor expansion. With comparable spacings of order $h$, errors $o(h^2)$ in the scales and $o(h)$ in the two endpoint values of $\lambda$ suffice for convergence at a fixed nonzero speed.

These are limits. Even with the metric fixed, reflecting a circular arc in its chord preserves its two endpoint readings and all kinetic tensors, while changing the curvature vector. The metric condition, the rank and the regularity have to be checked independently. The [integer comparison](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/check_fields.py) keeps both signs and tests the two sectors before combining them.

### Comparing the two field conventions

In the [circle and line calculation](../90_ARCHIVE/d0_closure_2026_12_22/d0_closure_checks.py#L49-L89) the logarithms of the [two test fields](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) are rotated by $`U=\tfrac15\left(\begin{smallmatrix}3&-4\\4&3\end{smallmatrix}\right)`$. In the [unrotated comparison](https://github.com/gvakhrushev/d0_15/blob/66386793c6d1aa5543ab3f562102f8082a2c9124/02_REGISTRY/research/sources/d0_gr_2026-11-18/followups/2026-12-18/check_gr_execution.py#L7239-L7323) the signed price has the opposite sign to the corresponding derivative of $W$. First restore the sign of $W$. If $x_a$ is the local derivative density with respect to $\ell_a$, the covector in log coordinates is $z_a=\ell_a x_a$. Its limit is $3\det(e)b_a$ by [§07.53](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0753-which-equation-is-missing). Thus $z'=Uz$ in the limit, while $x'=Ux$ generally fails.

At the common event $t=1$ of the [expanding circle](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#controls-with-identical-stress-or-zero-trace), $\det e=1$ and $b=-\Phi$ with $|\Phi|^2=2/9$. Hence $|z|^2\to 2$ in either convention. For both signs at $n=256,1024,4096$ the [finite error](https://github.com/gvakhrushev/d0_15/blob/8b224f24bcc900be1c225366dca1ef5257d5f3db/05_EXPERIMENTS/CausalIntervals/README.md) $`\|z'-Uz\|_\infty`$ is below $3/(4n^2)$ for the circle and the line. Omitting the factors $\ell_a$ gives an error above $1/10$ for the circle on every tested mesh. This comparison does not rotate the physical addresses or exchange their payment rights. Use [both pinned revisions](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#maintenance-and-empirical-verification-notes) to compare the signed rows before elimination.

### Commuting 12D Standard Model Gauge Representation, Global 27D Albert Embedding, and Spin-Dirac Matter Ward (Waves 3 & 6)

[CommutingSMGaugeAndSpinDiracWard](../03_FORMALIZATION/D0/Gauge/CommutingSMGaugeAndSpinDiracWard.lean) (verified by [vp_wave3_prospective_dynamics_and_sm_ward.py](../04_CERTIFICATES/vp_wave3_prospective_dynamics_and_sm_ward.py)) constructs the commuting 12-dimensional Standard Model gauge algebra $\mathfrak{su}(3) \oplus \mathfrak{su}(2) \oplus \mathfrak{u}(1)$ on $\mathcal{H}_{16} = \mathbb{C}^4 \otimes \mathbb{C}^4$, discharging `CompactLieKillingNegative`, proving 3-generation intertwining and the 27-dimensional Albert $E_6$ $\mathbb{Z}_6$ central kernel, and proving condensed Spin-Dirac covariant matter Ward conservation ($\nabla_\mu T^{\mu\nu} = 0$) with $O(1/(N+1)^2)$ resolution of the fixed-$h=1$ degree-5 plaquette obstruction. Complementing this Lie-algebraic layer, [AlbertSMGlobalGroupEmbedding](../03_FORMALIZATION/D0/Gauge/AlbertSMGlobalGroupEmbedding.lean) ([vp_wave6_multirow74_spindirac_s3_albert27.py](../04_CERTIFICATES/vp_wave6_multirow74_spindirac_s3_albert27.py)) constructs the full non-abelian compact group representation $SU(3) \times SU(2) \times U(1) \to U(27)$ across all 11 multiplets ($27 = 16 \oplus 10 \oplus 1$), proves the exact non-abelian $\mathbb{Z}_6$ kernel theorem without assuming centrality (`albert27Rep_eq_one_iff_z6`), proves faithful quotient embedding $G_{\mathrm{SM}} = (SU(3) \times SU(2) \times U(1))/\mathbb{Z}_6 \hookrightarrow GL(27, \mathbb{C})$, and proves the sharp $F_4$ ($T(I_3) = I_3$) vs $E_6$ ($\det(\zeta X) = \det X$) Jordan-identity dichotomy (`f4_vs_e6_jordan_identity_dichotomy`). Physical embedding and Book 04 `PROOF-TARGET` items (including real octonionic $F_4$ Jordan-product subgroup closure `D0-ALBERT-SM-SUBGROUP-REPRESENTATION-OWNER-001`) remain subject to external review.

## Apparatus — sources & open obligations

Historical manuscript provenance has been moved to [the Book 04 crosswalk](../02_REGISTRY/LEGACY_CROSSWALK.md#book-04). Current scope is specified in the corresponding section and in the [claim registry](../02_REGISTRY/claims.csv).
