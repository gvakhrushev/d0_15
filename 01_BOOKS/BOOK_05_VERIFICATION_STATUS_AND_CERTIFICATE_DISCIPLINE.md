# BOOK 05 — Verification, Proof Ownership, and Certificate Discipline

Use this book as a verification appendix. Start with a claim, identify the theorem or calculation that supports it and list every additional input needed to use it in a physical comparison. Run commands from the repository root, with the [project dependencies](../requirements.txt) installed. For a worked example see [§05.5](#055-claim-object-schema).

**Standard-language guide.** A carrier is a state space. A selector ranks alternatives. A bridge specifies how to transfer a result between models. A passport specifies an external comparison. The [vocabulary](../02_REGISTRY/VOCABULARY.md) gives the mathematical definitions and the extra hypotheses behind physical interpretations.

| Question | Start here |
|---|---|
| Where should I start? | Find the [registered statement](../02_REGISTRY/claims.csv) and [book references](../02_REGISTRY/book_claim_coverage.csv). Use `primary_book` and `line` for the section. The separate `book_mentions` field lists books printing the ID. See also the [Core Paper](../00_CORE_PAPER/D0_CORE_PAPER.md). |
| Which data enter the proof? | Read the [assumption ledger](../02_REGISTRY/assumptions.csv), its [index by role](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md), the hypotheses in the proof and any code assigning the score. |
| How can I check the draft? | `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` runs the [listed finite and source checks](../04_CERTIFICATES/vp_run_all_core_tracks.py). With the [Lean toolchain](../03_FORMALIZATION/lean-toolchain), use `python3 -B tools/lean_task_build.py narrow D0.Matter.NuclearShellContactSRC` for one module. For the final `D0.All` build see the [build helper](../tools/lean_task_build.py#L69-L99) and `python3 -B tools/lean_task_build.py final`. |
| What has the gravity argument established? | [Check the hypotheses](#0513-current-inherited-priority-gates) of the local two-scalar derivation. Use `python3 -B tools/gr_assembly.py finish` to inspect the current status. |

## 05.0 Active closure law and centralized no-go ledger

A result can be complete on a specified finite space while its application remains open. To apply it, match the state, map, domain, observable and hypotheses. To use an impossibility result, check that the proposed alternative lies inside the excluded class.

### Centralized no-go ledger

The examples below give the scope of checks reused across books. Look up each registered identifier beginning with `D0-` as in [§05.5](#055-claim-object-schema). Sections 05.6–05.15 explain how to apply the result. For example, the [two-level heat check](../04_CERTIFICATES/vp_phason_wz_logdet_window_owner.py#L9-L17) exits successfully after reporting a missing physical map. Read its output, especially `SKIP` and the negative controls.

### Phase-unfolding reference

[The phase calculation](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean#L17-L57) gives signed toral traces $(3,-4,-11)$ at powers $(2,3,5)$, irrationality of $\varphi^{-2}$ and finite return data $q_T=44$, $q_{\rm EW}=710$. The phase rotation has no positive period. These moduli specify finite windows. [Book 04 §04.16.7](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04167-yukawa-overlap-and-scalar-sector-boundary) gives order **30** for the toral matrix modulo 44.

### Three different uses of the golden ratio

1. **Evolution.** For $A_0>0$, $A_n=A_0\varphi^{-n}$ gives $B_n=A_0-A_n$, $R_n=B_n/A_n=\varphi^n-1$ (`D0-IM-003`). [Uniqueness on the real line](../03_FORMALIZATION/D0/IM/ContinuumFromFractalTick.lean#L82-L107) uses continuity, positivity, the value at one and $A(s+t)=A(s)A(t)/A_0$ (`D0-PHI-LADDER-SEMIGROUP-001`). Then $\log(A/A_0)$ is additive and continuous. The [finite check](../04_CERTIFICATES/vp_phi_ladder_semigroup.py) goes through 16 ticks. [`D0-DIM-LADDER-COMPACT-001`](../03_FORMALIZATION/D0/Claims/DimLadderCompact.lean#L75-L81) concerns the separate identities for $2\delta_0=\varphi^{-3}$.
2. **Symbolic counts.** The normalized positive solution of $\pi M=\varphi\pi$ for $`M=\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)`$ is $(\varphi^{-1},\varphi^{-2})$ (`D0-PHI-CYLINDER-TRACE-UNIQUE-001`, [`vp_phi_cylinder_trace_unique.py`](../04_CERTIFICATES/vp_phi_cylinder_trace_unique.py)). Mixing the constant `a` orbit and the alternating `ab` orbit with weights $1-2\varphi^{-2}$ and $2\varphi^{-2}$ preserves those frequencies and forbids `bb`, yet gives `aaa` positive mass. For the unique trace on the crossed product use the [two-sided substitution hull, freeness and external theorem](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066c-from-steps-to-continuous-and-symbolic-descriptions) (`D0-PHI-CSTAR-PASSPORT-001`). [`vp_phi_cstar_passport.py`](../04_CERTIFICATES/vp_phi_cstar_passport.py) checks the references and wording.
3. **Coding.** `D0-PHI-STURMIAN-CYLINDER-CONJUGACY-001` and `D0-PHI-STURMIAN-PROFINITE-CODE-CONJUGACY-001` compare finite factors and frequencies of Fibonacci codings ([`vp_phi_sturmian_cylinder_conjugacy.py`](../04_CERTIFICATES/vp_phi_sturmian_cylinder_conjugacy.py), [`vp_phi_sturmian_profinite_code_conjugacy.py`](../04_CERTIFICATES/vp_phi_sturmian_profinite_code_conjugacy.py)). The larger shift of finite type forbidding `bb` contains `aaa`, which the Fibonacci word lacks. Equal finite samples do not establish conjugacy at every depth.

For toral coding distinguish [trace arithmetic](../04_CERTIFICATES/vp_lucas_voronoi_markov_partition.py#L75-L95) (`D0-LUCAS-VORONOI-MARKOV-PARTITION-001`), [integral matrix conjugacy](../03_FORMALIZATION/D0/VNext2/AdlerWeissInternalMarkov.lean#L26-L57) $UTU^{-1}=-M$ (`D0-ADLER-WEISS-INTERNAL-CONSTRUCTION-001`) and the [supplied partition hypothesis](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean#L18-L30) (`D0-ADLER-WEISS-PARTITION-OWNER-001`). A connected nontrivial torus cannot be [homeomorphic to the raw shift](../03_FORMALIZATION/D0/Dynamics/ToralSFTConjugacyNoGo.lean#L76-L102) (`D0-TORAL-TIME-MARKOV-CONJUGACY-001`). For a factor and its boundary fibres see [Book 01 §01.21.4](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01214-growth-rate-and-symbolic-coding).

### Finite arithmetic and physical identification

- **Trace inputs.** A rank-one projector on a rank-three space gives $\mu_1=1/3$ by normalized trace (`D0-ALPHA-MU1-RANKTRACE-001`, [`vp_alpha_mu1_rank_trace.py`](../04_CERTIFICATES/vp_alpha_mu1_rank_trace.py)). Counting all subsets of 11 labels and applying the [prescribed weight](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0213h-seam-closure-holonomy-the-closure-holonomy-law) $\pi_0\varphi^{-2}=6/5$ gives $\mu_2=2^{11}\pi_0\varphi^{-2}=12288/5$ (`D0-ALPHA-MU2-FULL-LEDGER-001`, [`vp_alpha_mu2_full_ledger.py`](../04_CERTIFICATES/vp_alpha_mu2_full_ledger.py)). One must justify that the physical trace includes each subset with this weight.
- **Algebraic value.** With $u=\varphi^{-3}$ the value $\mu_2u^2+\mu_1u=159739/5-(294902/15)\varphi$ is exact (`D0-DELTA-ALPHA-MOMENT-001`, `D0-ALPHA-ALG-CLOSED-001`, [`vp_alpha_alg_closed.py`](../04_CERTIFICATES/vp_alpha_alg_closed.py)). `D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001` [evaluates a polynomial by definition](../03_FORMALIZATION/D0/Spectral/AlphaFeshbachDixmierOwner.lean#L41-L86) ([`vp_alpha_feshbach_residue_finite_sum.py`](../04_CERTIFICATES/vp_alpha_feshbach_residue_finite_sum.py)). Realizing it as the residue of a specific reduced operator requires additional work (`D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`, `D0-DIXMIER-RESIDUE-OWNER-001`).
- **Signed difference.** $\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}=-156109/5+(289442/15)\varphi<0$. The bound applies to $0<|\Delta_\alpha|<\varphi^{-16}$ (`D0-DELTA-ALPHA-EXACT-001`, `D0-DELTA-ALPHA-SEAM-CLOSED-001`, [`vp_delta_alpha_seam_closed.py`](../04_CERTIFICATES/vp_delta_alpha_seam_closed.py)). The square $P_{\rm sterile}=\Delta_\alpha^2$ is dimensionless (`D0-NEUTRINO-DELTA-ALPHA-NORM-SQUARE-001`, [`vp_neutrino_delta_alpha_norm_square.py`](../04_CERTIFICATES/vp_neutrino_delta_alpha_norm_square.py)). [Book 04 §04.9](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0492-distinct-inputs-to-the-comparison) specifies the extra mass scale for a separate comparison (`D0-NEUTRINO-MASS-PASSPORT-001`, [`vp_neutrino_mass_passport.py`](../04_CERTIFICATES/vp_neutrino_mass_passport.py)).
- **Gauge and matter.** The [fixed pair](../03_FORMALIZATION/D0/Claims/NonabelianSeamGap.lean#L19-L41) has squared commutator norm two. In [`vp_gauge_mass_gap_plaquette.py`](../04_CERTIFICATES/vp_gauge_mass_gap_plaquette.py) the second generator differs. Scaling it by $1/10$ leaves a nonzero commutator of squared norm $1/50$. Neither this comparison nor the [positive step cost](../03_FORMALIZATION/D0/Gauge/MassGapCostQuantum.lean#L24-L45) gives a uniform confinement bound (`D0-GAUGE-MASS-GAP-PLAQUETTE-001`, `D0-NONABELIAN-SEAM-001`, `D0-MASSGAP-COSTQUANTUM-001`).
- **Charges.** The anomaly sums vanish for the specified fields (`D0-GAUGE-MATTER-002`, `D0-SM-ANOMALY-CANCELLATION-OWNER-001`, [`vp_sm_anomaly_cancellation_owner.py`](../04_CERTIFICATES/vp_sm_anomaly_cancellation_owner.py)). For a positive rational doublet hypercharge $Y_q$ the condition $3Y_q+1/2\in\mathbb Z$ gives [minimum](../03_FORMALIZATION/D0/Matter/HyperchargeMinimalDenominator.lean#L53-L85) $`1/6`$ (`D0-SM-HYPERCHARGE-MINIMAL-DENOMINATOR-001`, [`vp_sm_hypercharge_minimal_denominator.py`](../04_CERTIFICATES/vp_sm_hypercharge_minimal_denominator.py)). The [map from graph currents](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0411-sm-facing-finite-gauge-decomposition) remains open (`D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001`).
- **Mass transfer.** `D0-BARE-GRAPH-DECIMAL-NOGO-001` ([`vp_bare_graph_decimal_nogo.py`](../04_CERTIFICATES/vp_bare_graph_decimal_nogo.py)) excludes eight expressions for the muon coefficient. [`D0-LEPTON-002`](../04_CERTIFICATES/vp_charged_lepton_transfer_certificate.py) checks a Lucas sum, a benchmark difference and an exponent table. The mass coefficients are supplied. The three-shell path matrix has rank two (`D0-YUKAWA-SHELL-OVERLAP-MATRIX-001`, [`vp_yukawa_shell_overlap_matrix.py`](../04_CERTIFICATES/vp_yukawa_shell_overlap_matrix.py)). The hierarchy and a stable condensate require further equations (`D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001`, `D0-HIGGS-PHASON-CONDENSATION-OWNER-001`).

**Lepton resolvent.** [Book 04 §04.8](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#what-the-shell-resolvent-determines) gives the finite $G(z)$. The earlier inventory `D0-LEPTON-INDIRECT-GREEN-PUISEUX-SCOUT-001` ([`vp_lepton_green_puiseux_scout.py`](../04_CERTIFICATES/vp_lepton_green_puiseux_scout.py)) groups `D0-EDGE-002`, `D0-EDGE-ALPHA-001` and `D0-EDGE-RAMIFICATION-001`. For `D0-GENERATIVE-DYNAMICS-001` compare the [block elimination](../04_CERTIFICATES/vp_feshbach_schur_dynamics.py#L11-L36) and [restriction without intertwining](../03_FORMALIZATION/D0/Claims/GluingAnomalyTime.lean#L41-L60). [`vp_feshbach_residue_amplitudes.py`](../04_CERTIFICATES/vp_feshbach_residue_amplitudes.py) checks the inputs of the separate coefficient calculation above. The exponents in the companion parameter and a proposed coefficient sequence are tested by `D0-LEPTON-GREEN-PUISEUX-OPERATOR-001` ([`vp_lepton_green_puiseux_operator.py`](../04_CERTIFICATES/vp_lepton_green_puiseux_operator.py)) and `D0-LEPTON-STURMIAN-PUISEUX-COEFFICIENTS-001` ([`vp_lepton_sturmian_puiseux_coefficients.py`](../04_CERTIFICATES/vp_lepton_sturmian_puiseux_coefficients.py)). What selects these branches and yields the physical coefficients remains open (`D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001`, `D0-LEPTON-PUISEUX-DECIMAL-SECTION-001`).

### Geometry, time and external observables

| Computation | Limit of the inference |
|---|---|
| For $0<\delta_0<1$, step bounds $C\delta_0^k$ give a tail at most $C\delta_0^n/(1-\delta_0)$ from step $n$ (`D0-GHP-GOLDEN-CAUCHY-BOUND-001`, [`vp_ghp_golden_cauchy_bound.py`](../04_CERTIFICATES/vp_ghp_golden_cauchy_bound.py)). With a [direct sum of edge swaps](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0726-graph-distance-signature-and-the-smooth-limit) spectral distance recovers graph distance (`D0-CONNES-GRAPH-DISTANCE-OWNER-001`, [`vp_connes_graph_distance_owner.py`](../04_CERTIFICATES/vp_connes_graph_distance_owner.py)). | Vertex adjacency changes the commutator norm already on a three-vertex path. Supply the actual refinement bound and reconstruction hypotheses for a smooth manifold (`D0-SMOOTH-MANIFOLD-PASSPORT-001`, [`vp_smooth_manifold_passport.py`](../04_CERTIFICATES/vp_smooth_manifold_passport.py), `D0-SMOOTH-MANIFOLD-INTERNAL-LIMIT-001`, [`vp_smooth_manifold_internal_limit.py`](../04_CERTIFICATES/vp_smooth_manifold_internal_limit.py)). |
| For nonnegative ranks with $n_A+n_E=D>0$, adding the two inequalities for the minimum gives $\min(n_A,n_E)/D\le1/2$ (`D0-PAGE-CURVE-FINITE-RANK-OWNER-001`, [`vp_page_curve_finite_rank_owner.py`](../04_CERTIFICATES/vp_page_curve_finite_rank_owner.py)). [The sum is an input](../03_FORMALIZATION/D0/Gravity/PageCurveFiniteRankOwner.lean#L26-L49). | A shift and a many-to-one map on the same eight-dimensional space pass the same count (`D0-BLACK-HOLE-INFORMATION-UNITARITY-OWNER-001`, [`vp_black_hole_information_unitarity_owner.py`](../04_CERTIFICATES/vp_black_hole_information_unitarity_owner.py)). Neither the count nor a finite coupling block (`D0-HORIZON-FESHBACH-RADIATION-OWNER-001`, [`vp_horizon_feshbach_radiation_owner.py`](../04_CERTIFICATES/vp_horizon_feshbach_radiation_owner.py)) yields an entropy law or Hawking spectrum. [§07.50](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0750-capacity-rank-and-unitarity) uses `ASSUMP-HAWKING-SPECTRUM` as a label for the missing physical input. There is no corresponding row in the assumption ledger. |
| Three directed interfaces with unit weight each contribute a total of $3\delta_0$ under the additive rule (`D0-BARYON-ASYMMETRY-DELTA0-001`, [`vp_baryon_asymmetry_delta0.py`](../04_CERTIFICATES/vp_baryon_asymmetry_delta0.py)). | The observed baryon-to-photon ratio needs a dynamical calculation. |
| The edgeless graph on 33 vertices and $K(9,11,13)$ have 33 components and one component respectively (`D0-COSMOLOGY-CONNECTIVITY-THRESHOLD-OWNER-001`, [`vp_connectivity_threshold_owner.py`](../04_CERTIFICATES/vp_connectivity_threshold_owner.py)). | A transition between them needs a time law and an energy budget (`D0-REHEATING-PERCOLATION-OWNER-001`, `D0-INFLATIONLESS-EARLY-UNIVERSE-OWNER-001`, `D0-CMB-PHASON-SPECTRUM-OWNER-001`). |

**Pressure.** The 30-dimensional kernel does not determine a ratio $w=p/\rho$. Even this definition requires $\rho\ne0$ (`D0-PHASON-WZ-KERNEL-ONLY-NOGO-001`, [`vp_phason_wz_transfer_owner.py`](../04_CERTIFICATES/vp_phason_wz_transfer_owner.py), `D0-PHASON-PRESSURE-EOS-SCAFFOLD-001`, [`vp_phason_pressure_eos.py`](../04_CERTIFICATES/vp_phason_pressure_eos.py)). As a separate model, take [energy](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#what-fixes-a-pressure-ratio) $`R_n`$ and pressure $`R_{n+1}-R_n`$. This fixes the pressure scale and additive constant. With $R_n=\varphi^n-1$ the forward difference is $\varphi^{n-1}$, so for $n>0$

$$w_n=\frac{R_{n+1}-R_n}{R_n}=\frac{\varphi^{-1}}{1-\varphi^{-n}}\ \downarrow\ \varphi^{-1}.$$

See `D0-IM-COSMO-001`, `D0-IM-COSMO-002` and `D0-PHASON-WZ-FINITE-SEQUENCE-SCAFFOLD-001` ([`vp_phason_wz_explicit_function.py`](../04_CERTIFICATES/vp_phason_wz_explicit_function.py), [`vp_phason_energy_pressure_compatibility.py`](../04_CERTIFICATES/vp_phason_energy_pressure_compatibility.py)). Algebraic conjugation sends the **limit** $\varphi^{-1}$ to $-\varphi$. The [conjugated sequence](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#conjugation-and-the-real-limit) tends to zero (`D0-PHASON-WDE-SIGN-NORMALIZATION-OWNER-001`, [`vp_phason_wde_sign_normalization_owner.py`](../04_CERTIFICATES/vp_phason_wde_sign_normalization_owner.py)). It takes a physical argument to choose an operation.

The [archive eigenvalues](../03_FORMALIZATION/D0/Extensions/ArchiveCommonSectorConstruction.lean#L25-L36) $24,22,20$ all fail the window polynomial $x^2-3x+359/160$ (`D0-PHASON-WZ-TRANSFER-OWNER-001`). Thus direct eigenvalue matching fails. The identification problem remains in `D0-PHASON-WZ-EXPLICIT-FUNCTION-001` and `D0-PHASON-WZ-LOGDET-WINDOW-OWNER-001`. Redshift and CPL comparisons have separate conditions. `D0-PHASON-WZ-CPL-PASSPORT-001` uses synthetic curves ([`vp_phason_wz_cpl_passport.py`](../04_CERTIFICATES/vp_phason_wz_cpl_passport.py)). [`vp_phason_wz_passport_boundary.py`](../04_CERTIFICATES/vp_phason_wz_passport_boundary.py) checks wording.

### How to read the dependency tables

The [root table](../02_REGISTRY/frontier/root_operator_frontier.csv) groups five questions (`D0-ROOT-OPERATOR-COMPLETION-PROGRAM-001`). `D0-ROOT-OPERATOR-SEMANTIC-DEPENDENCE-001` counts the single entry R3 → R5 in a [declared Boolean matrix](../03_FORMALIZATION/D0/Verification/RootOperatorSemanticDependence.lean). The matrix comment names [`rate_three_eq_one`](../03_FORMALIZATION/D0/Spectral/AlphaPresentCoreMaximalityNoGo.lean#L44-L48). The registered [R5 proof](../03_FORMALIZATION/D0/Spectral/AlphaLogCesaroMeasurability.lean#L19-L44) applies [`logCesaroPhi3_tendsto 1`](../03_FORMALIZATION/D0/Spectral/PerronPhi3Carrier.lean#L163-L175) and an elementary logarithm bound. The [R3 comparison](../03_FORMALIZATION/D0/Spectral/SceneNativeMultiscaleTower.lean#L23-L52) for the full graph is absent from this proof. Its Rayleigh bound can fail on [a single induced edge](../04_CERTIFICATES/vp_root_r3_multiscale_tower.py#L13-L30). For the word refinement and the remaining choices of scale, score and transport see [the five tests in Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0244-what-the-five-operator-tests-leave-open).

The [extension record](../03_FORMALIZATION/D0/Extensions/AdmissibleExtensionCategory.lean#L27-L63) (`D0-POSTCORE-EXTENSION-CATEGORY-001`) compares subsets of five components when the manual-data and post-hoc flags are both false. The [relation](../03_FORMALIZATION/D0/Extensions/ExtensionMinimality.lean#L17-L35) (`D0-POSTCORE-EXTENSION-SEMANTIC-DEPENDENCE-001`) declares two inputs E2 and E3 to E5. [`D0-POSTCORE-EXTENSION-BOUNDARY-001`](../03_FORMALIZATION/D0/Verification/PostCoreExtensionBoundary.lean#L20-L33) collects five numerical comparisons and the edge count. The [five tests in the CSV](../04_CERTIFICATES/data/two_completion_witnesses.csv) use different arguments. E1 enumerates signs in a fixed frame. E2 compares two histories. E3 considers a pair of assignments and a pair of clocks. E4 compares conjugate actions in fixed labels. E5 excludes a target using the limit for one normalization. Substituting E2 or E3 in that limit would require a map from their data into the sequence (`D0-ALPHA-ANALYTIC-FORMALISM-BOUNDARY-001`).

[`D0-CANONICAL-SELF-READING-FUNCTOR-001`](../03_FORMALIZATION/D0/Extensions/CanonicalSelfReadingFunctor.lean#L48-L61) and [`D0-RAW-CANONICAL-SELF-READING-FUNCTOR-001`](../03_FORMALIZATION/D0/SelfReading/RawCanonicalSelfReadingFunctor.lean#L18-L26) collect finite results. The [conditions](../04_CERTIFICATES/data/self_reading_functor_candidates.csv) still require the action on morphisms and proofs of naturality. In particular, two different choices considered separately need not both respect the same joint constraints. See `D0-SELF-READING-PRIMITIVE-MINIMALITY-001` and `D0-RAW-PRIMITIVE-MINIMALITY-001`.

The `D0-X5` extension records five hypotheses. The [table](../03_FORMALIZATION/D0/Extensions/FivePrimitiveSemanticDependence.lean#L15-L35) records pressure and energy as an input to the coordinate construction, P1 → P2 (`D0-FIVE-PRIMITIVE-DEPENDENCE-001`). The [joint record](../03_FORMALIZATION/D0/Extensions/X5/Synthesis.lean) checks the dimensions, counts and law names for each slot (`D0-X5-FULL-MODEL-001`). A recorded count of two surviving models still requires two actual witnesses satisfying the remaining laws. For example, the two labelled lepton assignments differ. To use this as a deletion proof one must show that each satisfies the other four requirements and that the omitted requirement distinguishes them.

The [list of extension inputs](../02_REGISTRY/frontier/extension_primitives.csv) has twenty entries including bundles. The eleven codes in [`D0-TOTAL-EXTENSION-PRIMITIVES-MINIMALITY-001`](../03_FORMALIZATION/D0/Verification/TotalExtensionPrimitiveMinimality.lean#L18-L57) are distinct. Its two empty lists were supplied by definition. In the larger [matrix](../02_REGISTRY/frontier/extension_primitive_independence_matrix.csv), `independent` records the absence of a registered edge. A proof of logical independence would have to compare admissible models or rule out all permitted constructions.

The comparison rule `D0-BRIDGE-COMPRESSION-001` ([`vp_bridge_compression.py`](../04_CERTIFICATES/vp_bridge_compression.py)) is stated in [§05.6](#056-status-vocabulary). The gravity criteria in [§05.13](#0513-current-inherited-priority-gates) apply to the full physical derivation.

## 05.1 Role of this book

Books 00–04 and 06–09 develop the mathematical and physical proposals. Here we ask what a proof or experiment licenses the next argument to use. A change of name, chapter or score in a reporting tool changes no mathematical conclusion.

**Discipline against vacuous reductios and horizontal proliferation.** Two failure modes are explicitly prohibited in formalizations:
1. **Wrapper `Bool`-flag reductios:** encoding the target conclusion (dimension, derivative order, coupling, or sign) inside an `Admissible` structure and proving uniqueness by record unpacking. A genuine D0 proof by contradiction must derive a breakdown of `[EffectiveEpi]` two-verifier descent, two-experiment reproducibility, or M1 catalogue-independence from the fourfold operational core of Book 00.
2. **Horizontal `↔`-proliferation on bare M1:** repeatedly reformulating `Reading.bound` without discharging the delivery-budget decay or curved-limit hypotheses. Every new Lean module must either close an explicit mathematical bridge or establish a sharp counterexample/obstruction.
3. **No internal AI reviews:** scientific acceptance requires external review; internal agent notes carry zero promotion status.

### What “admissible” means before a claim enters this chain

Fix a task and the distinctions it requires. Specify a finite record, or a family of records with maps between levels, and how an independent comparison gives its verdict. Make any precision, basis, auxiliary catalogue or calibration explicit. [Agreement alone](../00_CORE_PAPER/D0_CORE_PAPER.md#what-can-two-reports-establish) allows a shared error. To check descent, specify which pairs of records an observer can actually compare.

The historical uniqueness argument needs a restriction on alternatives. The same bit can be read from $x$ or from the first coordinate of $(x,x)$. Both rules are internal. For uniqueness up to the chosen equivalence, show that all successful encodings agree on the required tests. For uniqueness by cost, show that the selected class attains a strict optimum over all other admissible classes. Even a strictly cheaper encoding matters only if the process optimizes that cost.

For a reformulation, use five steps.

1. Define the original question and the proposed finite representation.
2. Identify the inputs required to encode, test and compare states.
3. Give the quotient or approximation and bound the information it loses.
4. Prove the finite statement with explicit quantifiers and check an example that could fail.
5. Prove what transfers back to the original question. State any missing direction or uniform estimate. For example, [operators commuting with projections](../03_FORMALIZATION/D0/Condensed/OperatorNaturality.lean#L5-L15) preserve [compatible points](../03_FORMALIZATION/D0/Condensed/ProfiniteSupport.lean#L5-L11). Does such a point exist? The [`ProjectiveSystem` record](../03_FORMALIZATION/D0/Condensed/ProjectiveSystem.lean#L6-L10) requires identities at equal levels and omits the composition law. Give every level a single bit and make all projections identities except for a swap from level 2 to 0. Adjacent levels force $x_0=x_1=x_2$ while the swap forces $x_0\ne x_2$.

### Finite versions of classical problems

A fixed-precision decision procedure can settle a finite version of a classical question. Solving the original question also requires the implication from the finite theorem to the original quantifiers. For example, $x_n=1/n>0$ for $n\ge1$ at every finite stage leaves $\inf_n x_n=0$. Even complete finite-stage positivity gives no uniform positive gap. An unbuilt test remains an obligation. A successful test on selected examples carries only those examples.

## 05.2 Verification as finite measurement

Verification can return a record, a trace, a response, a quotient class, a decision between alternatives or a counterexample. State which result the test would reject.

For instance, for a [finite selector](../03_FORMALIZATION/D0/Matter/FiniteSelector.lean#L20-L51) on $S$ and a candidate $`x_*`$, a strict minimum means $`x_*\in S`$ and $`f(x_*)<f(x)`$ for every different $`x\in S`$. A tied score or a missing candidate invalidates this certificate. The score $`f(x)=1_{x\ne x_*}`$ works for any designated target. Applying it in physics requires an independent reason to use this score.

## 05.3 Standard-language audit rule

The [shared vocabulary](../02_REGISTRY/VOCABULARY.md) supplies a starting point. A proof must identify the actual operation.

| Word in the books | Required information |
|---|---|
| Archive or forgetting | Complement, conditional expectation, partial trace or quotient, including which information survives |
| Readout | Effect, outcome rule or response functional, with domain and normalization |
| Transfer or bridge | Source, target, map and hypotheses preserved |
| Support | Space, inner product and allowed states or observables |
| Stiffness | The particular property, such as a Hessian bound, a spectral gap or uniqueness in a stated class |

## 05.4 Evidence levels

| Evidence | What can be used |
|---|---|
| Theorem | Its conclusion for inputs satisfying all hypotheses |
| Certificate | The checked object and property, including its size, precision and domain |
| No-go | A counterexample to a universal statement or an exclusion on a specified class |
| Bridge | An implication requiring the stated identification or calibration |
| External comparison | The outcome on the named data under the fixed protocol |

A finite exhaustive check can prove a finite theorem. A fit on the data used to select it is an in-sample comparison. The [Lean status tests](../03_FORMALIZATION/D0/TheoremLedger/ReleaseStatus.lean) check three core labels (`D0-LEAN-CORE-001`) and two conditional labels (`D0-LEAN-BRIDGE-001`). For example, compare the [finite heat sums](../04_CERTIFICATES/vp_track23_einstein_maxwell_spectral_a4.py) with the [infinite-series proof](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralActionA4.lean). The former test precision at positive times. The latter proves a limit for specified spectral data. Identifying the spectrum on the physical records requires further evidence. The [affine examples](../04_CERTIFICATES/vp_track25_kottler_sm_rg.py) also test distinct initial values. They preserve the invariant while failing the ratio test. The [charged examples](../04_CERTIFICATES/vp_track27_rn_thermo_qcd_rg.py) also test where a term can be dropped, by comparing zero and nonzero charge. The [finite shift test](../04_CERTIFICATES/vp_track28_condensed_liquid_propinquity.py) shows why a cutoff matters. Two inputs differing only at the last retained coordinate give identical shifted prefixes. The [infinite shift](../03_FORMALIZATION/D0/Condensed/CondensedLiquidCompleteness.lean) preserves that difference with a known scale factor. A second [test](../04_CERTIFICATES/vp_track29_condensed_to_gr.py) checks the range of a quantifier. A comparison against every bounded family includes the zero operator. For a [derivative test](../04_CERTIFICATES/vp_track30_condensed_variational_gr_wave.py), record which arguments vary. Moving the supplied curvature matrix alone can change a zero derivative to four. Compare a [numerical evolution](../04_CERTIFICATES/vp_track31_condensed_adm_raychaudhuri.py) with an independent solution as well as the required inequality. An incorrect trajectory can obey the same bound. Check the [discriminant](../04_CERTIFICATES/vp_track32_condensed_positive_energy_kerr_newman.py) before rounding. A negative value can round to zero in the intermediate calculation.

## 05.5 Claim object schema

Read the [registry](../02_REGISTRY/claims.csv) alongside the cited proof. To compare it by ID with the [20 December 2026 snapshot](https://github.com/gvakhrushev/d0_15/blob/be88bf4e895fbc15e12269d47662cc7f318efdf3/02_REGISTRY/claims.csv), run `python3 -B tools/research_find.py --status-since be88bf4e8`. Choose any local commit containing a compatible register. [The comparison](../tools/research_claims.py#L69-L106) counts additions, removals and changes in four fields, `release_status`, `lean_status`, `uses_bridge_assumptions` and `assumption_ids`. It ignores a change solely to `notes` or to the meaning of an assumption under an unchanged ID. `--limit 20` displays up to twenty results and `--json` includes both rows when available. A change of status may reflect a narrower claim.

- `claim_id`, `book` and `section` locate the statement. [Aliases](../02_REGISTRY/aliases.csv) preserve historical names. Follow a canonical target only when one is supplied.
- `lean_module` and `lean_theorem` locate the formal statement. `python_cert` names a check. [Supporting modules](../02_REGISTRY/formal_support.csv) list files and their consumers. Inspect the particular theorem application even if a name resolves.
- `uses_bridge_assumptions` and `assumption_ids` name explicit dependencies. Read the statement itself for additional premises.
- `lean_status`, `release_status` and `notes` describe different aspects of the evidence. Keep the supported conclusion, limitations and contrary tests visible in the linked sources.

**Worked example.** Run `python3 -B tools/research_find.py --claim D0-SRC-001`. Open [§04.V](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04v-nuclear-shell-contact-src-operator) and compare the [Lean declaration](../03_FORMALIZATION/D0/Matter/NuclearShellContactSRC.lean#L108-L114) with the [definition of the quotient](../03_FORMALIZATION/D0/Matter/NuclearShellContactSRC.lean#L33-L36). `LEAN_PROVED` records the formal proof and `CORE-FORMALIZED` its release scope. Run `python3 -B 04_CERTIFICATES/vp_nuclear_shell_contact_src.py`. The shell calculation gives increments 0 and 6. To check the two measured cross-section ratios use the separate data command in [§04.V](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#L1063-L1073). [§05.12a](#0512a-destructive-no-go-stress-tests) identifies which ordering fails.

## 05.6 Status vocabulary

The [release vocabulary](../tools/d0_status_model.py#L12-L28) has fourteen values. The [translation](../tools/d0_status_model.py#L76-L107) groups ten of them into six Lean constructors. The last two rows of this table have no such constructor.

| Release values | How to read them |
|---|---|
| `CORE-FORMALIZED` | Check the proved statement in the specified model. |
| `CERT-CLOSED` | The named finite calculation or check is available. |
| `NO-GO`, `NO_GO_PROVED` | Read the precise domain of the negative result. |
| `BRIDGE-ASSUMPTIONS-EXPLICIT`, `BRIDGE-CALIBRATION`, `CORE_BRIDGE_SPLIT` | Carry the comparison premises into every subsequent use. |
| `EMPIRICAL-PASSPORT`, `PASSPORT-CLOSED` | An external comparison or its procedure. Both map to `EMPIRICAL_PASSPORT`. |
| `EXTERNAL-BACKGROUND` | External information is required. |
| `PROOF-TARGET`, `OPEN` | A proof or an application is missing. A related finite check may already exist. |
| `FORMALISM`, `DEPRECATED` | A formulation or a retired claim, without a positive closure classification. |

The [Lean relation](../03_FORMALIZATION/D0/Traceability/StatusTaxonomy.lean#L12-L23) blocks transitions from `EMPIRICAL_PASSPORT`, `EXTERNAL_DATA_REQUIRED` and `BRIDGE_CALIBRATION` to `CORE_CLOSED` (`D0-TRACEABILITY-STATUS-TAXONOMY-001`). The [foundation index](../03_FORMALIZATION/D0/Bridge/FinalBridgeIndex.lean#L448-L541) includes the calibration and passport guards (`D0-FINAL-BRIDGE-INDEX-001`). An allowed pair of labels supplies no proof. For example, the relation returns true for `NO_GO` and `CORE_CLOSED`. An exclusion on one class remains an exclusion on that class.

The phrase `MECH-LIMIT` in older text identifies an additional limit or identification needed after a finite calculation, as in `D0-GENERATIVE-DYNAMICS-001` and `D0-MODULAR-TIME-FLAVOR-001`. It is a prose qualifier. `LEM` means lemma.

**When can a passport close?** `D0-BRIDGE-COMPRESSION-001` requires all seven conditions.

1. Freeze the internal object.
2. Identify its theorem, certificate, no-go or explicit assumption.
3. Define the translation into the external model.
4. Enforce **no reverse selection**. The comparison data cannot choose the internal construction.
5. Name the observables and conventions.
6. Supply a deterministic PASS/FAIL rule.
7. Include negative controls.

A missing mathematical step is a `PROOF-TARGET`. In this protocol `INACTIVE-BRIDGE` describes a proposed comparison with no fixed input or decision rule. It is outside the release vocabulary. The [bridge check](../04_CERTIFICATES/vp_bridge_compression.py#L55-L88) checks the mapping and looks for five expressions in this book. Reviewing an individual passport against all seven conditions is a separate step. A completed passport cannot supply a core theorem.

### 05.6.1 Which questions remain open?

A finite list of questions gives no estimate of the distance to completion. Use the [current registry](../02_REGISTRY/claims.csv) and the consuming argument. In particular, the full gravity argument has its own ordered premises ([§05.13](#0513-current-inherited-priority-gates)). The following examples show how a finite result changes a question.

**Exhaustivity.** Under [all relabellings](../03_FORMALIZATION/D0/Tower/NoExtensionBoundary.lean#L41-L59), an invariant criterion cannot pick one of several interchangeable copies. For $p=\varphi^{-1}$, $p^3=2p-1$ expresses linear dependence, yet [all powers differ](../03_FORMALIZATION/D0/Tower/NoExtensionBoundary.lean#L101-L145). To settle `D0-TOWER-STOP-NOEXT-001` and `D0-P-DEGREE2-EXHAUSTION-001` one must still classify possible new roles. Equating roles with orbits, removing a cover or excluding class five needs its own map. [Parity alone fails on 1 and 5](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#class-5-and-the-cost-of-remembering-a-label) (`D0-CKM-CLASS5-PARITY-EXCLUSION-001`).

**Phase and coding.** For $T(x,y)=(y,x-y)$ the [integer change of basis](../03_FORMALIZATION/D0/Geometry/ToralIntegralConjugacy.lean#L15-L21) gives $CTC^{-1}=-M_\varphi$ (`D0-TORAL-INTEGRAL-CONJUGACY-OWNER-001`). The minus sign precludes reading the result directly as transition counts. A [period-three orbit](../03_FORMALIZATION/D0/Geometry/ToralLucasPeriodicSeed.lean#L111-L155) leaves the partition unspecified (`D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001`, `D0-TORAL-CANONICAL-MARKOV-PARTITION-NOGO-001`, `D0-TORAL-SEED-MARKOV-MAXIMALITY-NOGO-001`). Agreement on [finite words](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0119a2-comparing-substitution-rotation-and-toral-return) cannot identify a rotation of the circle with the toral return.

For two-sided binary words without adjacent ones, the [map](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean#L225-L284) $\Pi$ (`torusCode`) is [onto](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean#L589-L611). It satisfies $N_\tau\Pi=\Pi\sigma$ for the shift $\sigma$ and [the matrix](../03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean#L20-L30) $N_\tau(x,y)=(y,x+y)$. To obtain $T$, [reverse time and swap coordinates](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01214-growth-rate-and-symbolic-coding). Inside the open unit square, equality on the torus means [equality of planar representatives](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean#L127-L137). The [two futures with zero past](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#01212-from-a-word-to-a-dynamical-system) give the same interior representative with different first bits.

[Planar nullity of the indicated lines](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean#L82-L101) and [stationarity of the two weights](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean#L145-L186) leave a measure comparison to prove. One must show which words are identified almost everywhere and which measure pushes forward to Haar probability. The [conditional theorem](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean#L18-L30) takes the entropy and partition statements as inputs (`ASSUMP-ADLER-WEISS`). See the [toral questions](../02_REGISTRY/frontier/toral_markov_frontier.csv).

**Time.** [The joint statement](../03_FORMALIZATION/D0/Evolution/StaticToDynamicsOwner.lean#L43-L58) gives $JY\ne YJ$ for particular matrices, the archive count $k$ on the $`k`$th Neumann term and the one-step factor $\varphi^{-1}$ in the specified sequence. The second theorem retains the first and third conclusions (`D0-STATIC-TO-DYNAMICS-OWNER-001`, `D0-DYNAMICS-NOT-PRIMITIVE-CERT-CLOSED-001`, [`vp_static_to_dynamics_owner.py`](../04_CERTIFICATES/vp_static_to_dynamics_owner.py), [`vp_dynamics_not_primitive.py`](../04_CERTIFICATES/vp_dynamics_not_primitive.py)). The constrained Hamiltonian construction is a comparison framework (`D0-CONSTRAINED-HAMILTONIAN-EMBEDDING-PASSPORT-001`, [`vp_constrained_hamiltonian_embedding_passport.py`](../04_CERTIFICATES/vp_constrained_hamiltonian_embedding_passport.py)). The Python check searches the source text and registry. Even [replacing declarations with comments](../02_REGISTRY/research/sources/d0_passport_inputs/README.md) can leave its output unchanged. Check the [Lean declarations](../03_FORMALIZATION/D0/Bridge/ConstrainedHamiltonianEmbeddingPassport.lean#L82-L107) separately. A physical update and clock still need identification.

**When do the observations fit together?** On `LightProfinite.{0}`, a section descends uniquely along a continuous surjection if it [agrees on each fibre](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean#L165-L200). Appending zero makes the truncations of continuous sections onto, giving the [Milnor shift calculation](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#checking-a-detector-along-a-tower) $\lim^1=0$. Gluing [scalar](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean#L215-L259) or [ten-component](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L159-L196) truncations into a section also uses compatibility and a uniform bound on the sums of absolute $`p`$th powers in each component.

For symmetric matrices converging entrywise, a uniform bound $\det A_n\le -c^2$ with $c>0$ [passes to the limit](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L293-L317). Check this premise before using it. In the unweighted tower just described, for $p>0$ every component tends to zero at each test point. For a realization by coframes $e_n$, [a uniform lower bound](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L319-L347) $|\det e_n|\ge c>0$ is then impossible. The [constant coframe example](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean#L262-L275) drops the power-sum bound.

**Coefficient extraction.** The polynomial in [§05.0](#050-active-closure-law-and-centralized-no-go-ledger) ([`vp_delta_alpha_pi0_moment.py`](../04_CERTIFICATES/vp_delta_alpha_pi0_moment.py)) leaves the reference in a difference [undetermined](../03_FORMALIZATION/D0/Spectral/DeltaAlphaNormalizationNoGo.lean#L151-L157) (`D0-ALPHA-RESIDUE-DELTA-NORMALIZATION-NOGO-001`). Under `ASSUMP-LINDEMANN-LNPHI` the [residue obstruction](../03_FORMALIZATION/D0/Spectral/DeltaAlphaResidueBlocked.lean#L55-L69) excludes $1/\log\varphi$ from $\mathbb Q(\varphi)$ (`D0-CVFT-F1`). [The second proof](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L60-L114) takes $\log\varphi\notin\mathbb Q(\varphi)$ as input and places $w/(3\log\varphi)$ outside that field for every nonzero rational $w$. For $a,b\in\mathbb Q$ the [same premise](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L148-L159) rules out $(a+b\varphi)/(3\log\varphi)=12288/5$. This argument assumes the quotient formula.

The [summable tower](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02151-finite-feshbach-and-the-profinite-tower) has total weight $2^{11}/(1-\varphi^{-3})=1024\varphi^2$. Its logarithmically normalized partial sums tend to zero (`D0-ALPHA-PROFINITE-SPECTRAL-TOWER-OWNER-001`, `D0-ALPHA-PROFINITE-TOWER-NOGO-001`). See the [growth hypothesis](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0321-finite-spectral-action-ladder) in `D0-ALPHA-PRESENT-CORE-MAXIMALITY-NOGO-001` and the [remaining questions](../02_REGISTRY/frontier/alpha_dixmier_frontier.csv). The proposed physical realization needs more than `ASSUMP-DIXMIER-TRACE` and the numerical comparison `D0-ALPHA-HOLONOMY-002`.

**Does the target fix the dimension?** In the [current R5 module](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean), write $N$ for the total exponent in $`w\,2^N=12288/5`$. Each natural $N$ gives [one positive rational weight](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L161-L186). Fixing $w=6/5$ forces $N=11$. In the [graph check](../04_CERTIFICATES/vp_track10_r5_selection_boundary.py#L22-L59), 22 occurs eleven times on the degree diagonal but has multiplicity ten in the [Laplacian](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02153-scene-matched-owners-and-spectral-obstructions). Using ten in the exponent halves the result. The linked proofs at `27e6053d5` use $N=4+d$ and $w=6c$. With [the factor](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L133-L137) $`96/16=6`$ and a fixed factor $2^4$, the [remaining equation](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L172-L200) is

```math
6c\,2^{4+d}=12288/5\quad\Longleftrightarrow\quad c\,2^d=128/5.
```

Fixing $c=1/5$ gives $d=7$, hence $N=11$. The [trace pairing](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L218-L241) on $1,\varphi$ has Gram determinant five. The dual elements are $(3-\varphi)/5$ and $(2\varphi-1)/5$. Using the reciprocal determinant for the physical weight requires a separate argument. For example, $c=1/10$ gives $d=8$. More generally [the same value](https://github.com/gvakhrushev/d0_15/blob/27e6053d51fda0d1a59458ea2ec36033e9ca3071/03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean#L248-L263) results from $(d+m,c/2^m)$ for every natural $m$. See [the operator tests](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0244-what-the-five-operator-tests-leave-open).

**Matter.** The [candidate counts](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0454-fibonacci-fusion-and-the-index-comparison) in `D0-FIBONACCI-ANYON-UNIQUENESS-001` and `D0-ISING-ANYON-EXCLUSION-001` compare two available branches to two or three labels. They require an injective assignment to impose an exclusion. The following distinctions in Book 04 affect the [gauge and matter questions](../02_REGISTRY/frontier/gauge_matter_frontier.csv).

| Observation | What remains to show |
|---|---|
| The role cycle exists. [Triangles form one orbit under permutations within zones](../03_FORMALIZATION/D0/Matter/DSigmaRoleCycleCarrierNoGo.lean#L28-L55) (`D0-DSIGMA-CANONICAL-ROLE-ADDRESS-OWNER-001`, `D0-DSIGMA-ROLE-CYCLE-CARRIER-CANONICAL-NOGO-001`). | A distinction between five roles beyond the orbit label, with an action on operators. See the [role table](../02_REGISTRY/frontier/role_operator_frontier.csv). |
| The [cycle rank](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#from-graph-currents-to-charges) is 327. The [five-field anomaly equations](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#five-fields-and-six-fields-give-different-problems) fix a nondegenerate branch after normalization and labelling (`D0-HYPERCHARGE-FLOW-LATTICE-001`, `D0-SM-HYPERCHARGE-ROW-OWNER-001`). | A map from currents to physical charges. The six-field calculation has extra freedom. |
| The [finite resolvent](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#what-the-shell-resolvent-determines) exists off its poles (`D0-LEPTON-FINITE-GREEN-RESOLVENT-OWNER-001`). Conjugate matrices can differ in fixed coordinates (`D0-LEPTON-RAW-GRAPH-COEFFICIENT-OWNER-001`, `D0-LEPTON-PUISEUX-UNIQUENESS-OBSTRUCTION-001`). | Which invariant or labelled output supplies the coefficient? Which frames determine the CKM overlap (`D0-CKM-OVERLAP-UNDERDETERMINATION-NOGO-001`)? |
| The [return modulo 44](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#L904-L906) has order 30. A commuting projector has constant conjugation orbit (`D0-HIGGS-RETURN-QUOTIENT-ACTION-OWNER-001`, `D0-HIGGS-PHASON-ORBIT-TRIVIAL-NOGO-001`, `D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001`). | For a changing orbit one needs a projector outside the commutant. A scalar action and an instability calculation are still required. See the [Higgs table](../02_REGISTRY/frontier/higgs_phason_frontier.csv). |

**Cosmology.** Changing from 33 isolated vertices to the [complete tripartite graph](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0849-rank-heat-and-the-cmb-proxy) changes the zero-mode count from 33 to one. For the connected graph put $H(u)=1+12e^{-20u}+10e^{-22u}+8e^{-24u}+2e^{-33u}$. The average $E(u)=-H'(u)/H(u)$ starts at $718/33$ and tends to zero as $u\to\infty$ since $H(u)\to1$ and $H'(u)\to0$. The [formal calculation](../03_FORMALIZATION/D0/Cosmology/HeatTraceEnergyFunctional.lean#L36-L65) evaluates the quotient at the two endpoint tuples. The edgeless baseline has $H=33$ and $E=0$. This budget for the prescribed change uses no inflaton. It leaves the physical mechanism and rate open.

- The spectral counts are `D0-REHEATING-HEAT-TRACE-JUMP-001` and `D0-CONNECTIVITY-SPECTRAL-GAP-SPEED-001`. The convention $c_{\rm D0}=\ell_0/\tau_0=1$ in internal units is `D0-C-LIGHTCONE-PERCOLATION-OWNER-001`.
- For the heat average see `D0-REHEATING-ENERGY-BUDGET-OWNER-001`, `D0-REHEATING-HEATTRACE-ENERGY-FUNCTIONAL-001`, `D0-INFLATIONLESS-THRESHOLD-ENERGY-OWNER-001` and `D0-REHEATING-NO-INFLATON-NOGO-001`. Both [`vp_heat_trace_energy_functional.py`](../04_CERTIFICATES/vp_heat_trace_energy_functional.py) and [`vp_inflationless_threshold_energy_owner.py`](../04_CERTIFICATES/vp_inflationless_threshold_energy_owner.py) call the same [`vp_reheating_energy_budget_owner.py`](../04_CERTIFICATES/vp_reheating_energy_budget_owner.py).
- The [covariance mean](../03_FORMALIZATION/D0/Cosmology/PhasonInitialCovariance.lean#L35-L76) uses positive weights and excludes the zero mode. It lies in $[20,33]$ and equals $718/32$ for equal weight per positive mode (`D0-REHEATING-PHASON-INITIAL-DATA-OWNER-001`, `D0-PHASON-INITIAL-COVARIANCE-OWNER-001`). The [choice](../03_FORMALIZATION/D0/Cosmology/CMBFiedlerFreezeout.lean#L25-L38) $k_*^2=20$ uses the minimum positive eigenvalue (`D0-CMB-FIEDLER-FREEZEOUT-OWNER-001`). The [tilt varies](../03_FORMALIZATION/D0/Cosmology/CMBCanonicalSmoothingMaximalityNoGo.lean#L28-L45) with smoothing and wavenumber (`D0-CMB-CANONICAL-SMOOTHING-MAXIMALITY-NOGO-001`).
- The [adjacency dimensions](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#087-counting-visible-modes) give $\gamma=30/3=10$. With positive weights $a,b$ per active and archive mode, [the share](../03_FORMALIZATION/D0/Cosmology/DarkArchiveTransfer.lean#L29-L52) $3a/(3a+30b)$ equals $1/11$ exactly when $a=b$ (`D0-DARK-RATIO-TRANSFER-OWNER-001`, `D0-ARCHIVE-PHASON-METRIC-TRANSFER-OWNER-001`, `D0-COSMOLOGY-INTERNAL-TRANSFER-COMPOSITION-001`).
- For $s>0$, the [interpolation](../03_FORMALIZATION/D0/Cosmology/PhasonContinuumEnvelope.lean#L46-L66) $w(s)=1/[\varphi(1-e^{-s\log\varphi})]$ agrees with the positive sequence of [§05.0](#050-active-closure-law-and-centralized-no-go-ledger) at every positive integer (`D0-PHASON-CONTINUUM-ENVELOPE-OWNER-001`). A continuous positive multiplicative flow $g(s+t)=g(s)g(t)$ with $g(1)=\varphi$ fixes this exponential through $\log g(s)=s\log\varphi$. The physical magnitude remains underdetermined (`D0-PHASON-MAGNITUDE-MAXIMALITY-NOGO-001`). See the [cosmology questions](../02_REGISTRY/frontier/cosmology_frontier.csv), [`vp_cosmology_closure_dependency_graph.py`](../04_CERTIFICATES/vp_cosmology_closure_dependency_graph.py) and [`vp_cosmology_final_no_overclaim.py`](../04_CERTIFICATES/vp_cosmology_final_no_overclaim.py).

**Other boundaries.** For integers $0\le a\le D$ the [proxy](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0750-capacity-rank-and-unitarity) $\min(a,D-a)$ peaks at the integers nearest $D/2$, with value $\lfloor D/2\rfloor$ (`D0-PAGE-TURNING-POINT-RANK-THEOREM-001`). The finite order obstruction does not set a dimensional value for $\hbar$ (`D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001`, [`vp_hbar_symplectic_capacity_status.py`](../04_CERTIFICATES/vp_hbar_symplectic_capacity_status.py)).

### AF tower, scene anchor and refinement boundaries

The historical summaries `D0-FINAL-CORE-COMPLETION-001` and `D0-FINAL-RESEARCH-TO-CLOSURE-MAP-001` collect specific statements. The [first conjunction](../03_FORMALIZATION/D0/Verification/PresentCoreMaximality.lean#L16-L46) includes two polynomial identities for transition matrices and a return with $U^{12}=1$. The [second](../03_FORMALIZATION/D0/Verification/FinalResearchClosureBoundary.lean#L13-L22) uses the Fibonacci relation, a step ratio for the specified scale and summability at exponents $0,1,2$. Neither quantifies over every future construction.

#### AF/GNS isometry and the Dirac-tower boundary

The incidence matrix of the Fibonacci refinement has Perron root $\varphi$ (`D0-CANONICAL-RENORMALIZATION-SPECTRAL-TOWER-001`, `D0-BRATTELI-FIBONACCI-REFINEMENT-OWNER-001`, `D0-PERRON-SCALE-FLOW-OWNER-001`). Its use as a ratio of nonzero physical scales requires the [inheritance assumption in Book 03 §03.21](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#af-martingale-dirac-tower-and-scene-comparison).

A map preserving multiplication, involution and the trace preserves [the form](../03_FORMALIZATION/D0/VNext/PerronGNSTower.lean#L21-L28) $\tau(y^*x)$ (`D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001`). For a Hilbert space one needs positivity, quotient by null vectors and completion. The filtration leaves [Dirac scales](../03_FORMALIZATION/D0/VNext/AFMartingaleDiracScaleNoGo.lean#L42-L57) open, and [every unreduced level](../03_FORMALIZATION/D0/VNext/AFD0LaplacianComparisonNoGo.lean#L69-L89) misses dimension 33 (`D0-VNEXT-MARTINGALE-DIRAC-OWNER-001`, `D0-VNEXT-DIRAC-LAPLACIAN-COMPATIBILITY-OWNER-001`).

`D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001` has an explicit all-level inclusion for the word representation in [Book 02 §02.15.2](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02152-bratteli-refinement-and-the-finite-dirac-compatible-leg). Its commutator seminorm vanishes on an initial nonscalar projection. A physical representation with a finite metric remains open. The metric comparison is `D0-VNEXT-QUANTUM-METRIC-EXTENSION-PASSPORT-001`.

#### 33-scene anchor and spectral obstruction

Removing one direction from [the level of dimension 34](../03_FORMALIZATION/D0/VNext/AFSceneAnchorDimensionAudit.lean#L30-L45) gives dimension 33. The [proposed blocks](../03_FORMALIZATION/D0/VNext/AFOneDimensionalReductionClassification.lean#L15-L36) $(24,8,1)$ retain a line absent from $(9,11,13)$. In the filtration by levels, removing the trace line at the first level gives [increments](../03_FORMALIZATION/D0/VNext/AFD0SpectralInvariantComparison.lean#L23-L57) $(1,3,8,21)$. A scalar on each gives at most four distinct eigenvalues. The scene Laplacian has five, with sorted multiplicities $(1,2,8,10,12)$. No choice of those four scalars can give a unitary identification. A different comparison map $\Xi_N$ still needs a construction on compatible carriers.

#### Scene-native refinement

The scene data (`D0-VNEXT2-SCENE-FINGERPRINT-OWNER-001`) allow ordinary walks and walks without immediate reversals. Counting by the middle vertex gives [depth-two totals](../03_FORMALIZATION/D0/VNext2/SceneNativeRefinementClassification.lean#L16-L40) $\sum_v d_v^2=15708$ and $\sum_v d_v(d_v-1)=14990$. The difference is $\sum_v d_v=718$. The vertex and directed-edge spaces have dimensions 33 and 718. Choose or derive a history rule before comparing their operators (`D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001`).

**What the checks cover.** [`vp_verified_closure_protocol.py`](../04_CERTIFICATES/vp_verified_closure_protocol.py) checks the [written protocol](../02_REGISTRY/frontier/verification_protocol.md) (`D0-VERIFIED-CLOSURE-PROTOCOL-001`). [`vp_assumption_ledger_green.py`](../04_CERTIFICATES/vp_assumption_ledger_green.py) checks how assumptions are recorded (`D0-ASSUMPTION-LEDGER-GREEN-001`). For `D0-EXTERNAL-RESEARCH-STATUS-INFLATION-AUDIT-001`, [Lean counts four entries](../03_FORMALIZATION/D0/Verification/ExternalResearchStatusInflationAudit.lean#L38-L39). [`vp_external_research_status_guard.py`](../04_CERTIFICATES/vp_external_research_status_guard.py) checks the associated statuses and theorem names. [`vp_five_math_stitches_no_overclaim.py`](../04_CERTIFICATES/vp_five_math_stitches_no_overclaim.py), [`vp_rosetta_standard_language_guard.py`](../04_CERTIFICATES/vp_rosetta_standard_language_guard.py) and [`vp_standard_language_rewrite_integrity.py`](../04_CERTIFICATES/vp_standard_language_rewrite_integrity.py) test phrases and references. The mathematics requires separate evidence.

## 05.7 One promotion process

Start with the space and allowed operations. Establish the result, integrate it in the relevant book and record its scope in the registry. Add an external comparison if the claim concerns measurements. Reopen the affected statement when a premise fails or the evidence proves less than the stated result. Keep every part that remains valid.

For example, [row 36 of the continuation table](../02_REGISTRY/frontier/continuation_frontier.csv#L36) names a missing normalization. [The table check](../04_CERTIFICATES/vp_final_continuation_dependency_graph.py#L11-L15) compares registered references, statuses and dependencies and [tests altered rows](../tools/frontier_links.py#L96-L126) (`D0-CONTINUATION-FINAL-BLOCKER-GRAPH-001`). An open item in this table becomes a prerequisite of an application only when the application needs it.

The [owner check](../04_CERTIFICATES/vp_continuation_no_status_only_diff.py#L19-L46) reads a single snapshot. For `CERT-CLOSED`, `NO-GO`, `NO_GO_PROVED` and `PASSPORT-CLOSED` it requires a nonempty module or certificate field. The last class must name a certificate. A planted row with both fields empty fails. A misspelled but nonempty filename passes this particular test (`D0-CONTINUATION-NO-STATUS-ONLY-DIFF-001`). Follow the reference and inspect the result.

## 05.8 Forbidden shortcuts

| Available result | Missing step for a stronger claim |
|---|---|
| A [Poisson response](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0732-the-missing-mode-in-the-poisson-equation) or a [symmetric tensor with two transverse traceless components](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0735-the-transverse-traceless-sector) | Derive an evolution equation, constraints, source and physical limit. |
| A [gauge decomposition or anomaly cancellation](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-fixed-representation-and-the-charge-equations) | Derive the representations and action. Establish any continuum and renormalization map. |
| A [rank-two projector](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04151-higgs-scalar-projector-closure) on a chosen doublet | Select the doublet in the full space, derive the potential and show how masses arise with one scale. |
| A [seed 400](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0415-mesons-and-the-chiral-transfer), gap, pole or [baryon subspace](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0414-baryon-4056-carriers-and-anonymous-poles) | Fix the operator and physical sector, prove stability, derive the units and identify the observable. |
| A [basis overlap](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0410-ckm-basis-selection-and-mixing) or [coefficient row](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-operator-origin-coefficient-row) | Justify the bases, phases and coefficient rule independently of the data. |
| An [agreement with observations](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0907-a-residual-requires-a-sensitivity-test) | Check the assumptions that turn the internal result into a prediction. State how the model was chosen. |

### 05.8a Classification principle (derived-not-fitted)

A claim of necessity has to cover all alternatives it quantifies over. To establish uniqueness up to the required equivalence, show that the admissible choices all belong to one class. If only an observable matters, equality of that observable across the class of alternatives can suffice. Optimization needs a specified objective and constraints, a proof of attainment and, for uniqueness, control of ties. Choosing the objective to recover a desired answer leaves the physical question open.

- For positive multiplicities bounded above and below by fixed positive multiples of $\varphi^{an}$, a weight $\varphi^{-3n}$ per copy gives a total at level $n$ comparable to $(\varphi^{a-3})^n$. At $a=3$ it stays bounded away from zero. An upper bound alone would also allow multiplicity one at every level. See [§05.8.W](#058w-extremality-and-its-domain) for the sharp threshold.
- In [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#016-minimal-positive-response-closure-and-the-equation-pp21), $p+p^2=1$ fixes the positive root $\varphi^{-1}$. The argument counts two disjoint terminal events, direct and first return. It multiplies the same weight twice for the return and normalizes their sum to one. Rank three and nullity thirty for $K(9,11,13)$ likewise apply once the graph is given.
- In [Book 03](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#0320-what-the-adjacent-counts-test), a specified traversal has ten outbound visits and nine return visits in each orientation. Charging both endpoints gives $2(10+9)=38$. Identifying the final visit with the first in each list gives 36. A universal claim needs a reason for the traversal and the counting convention.

### 05.8.R Reviewing a necessity claim

An admissible counterexample can disprove uniqueness. A gap in the argument can leave it unproved even without a counterexample. Check the class itself. A first return in a fixed grammar is a result about that grammar. When a search informed the grammar, report the search and account for selection before interpreting the agreement. See [Book 00 §00.9](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#009-anti-numerology-firewall).

### 05.8.S Testing a literature link

Check the theorem's hypotheses on both objects and exhibit the map needed for its intended use. Exchanging the two indices in the [fusion matrix](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0161b-quadratic-response-and-fibonacci-fusion) $`\left(\begin{smallmatrix}0&1\\1&1\end{smallmatrix}\right)`$ gives the golden-mean transition matrix $`\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)`$. Their path counts have the same logarithmic growth rate. The [numerical comparison](../04_CERTIFICATES/vp_fibonacci_if_bratteli.py#L161-L164) tests equality of rates. To use the [conditional partition statement](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean#L18-L30) specify the rectangles and boundary identifications (`D0-ADLER-WEISS-PARTITION-OWNER-001`). See [§05.6.1](#0561-which-questions-remain-open). Likewise, if a proposed critical exponent is near $3/8$ at one choice of dimension, test how it varies with dimension before inferring a law.

### 05.8.T Correcting a contribution

Keep the sound implication and record the first failed step. The [row-normalized zone matrix](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02184-the-zone-matrix-m-and-its-active-spectrum) $M$ has eigenvalues $1,-1/2\pm\sqrt{10}/40$. For $I-M$ these become $0,3/2\mp\sqrt{10}/40$. Neither list contains the proposed tick $\varphi^{-1}$. For the toral return $T$, [Haar entropy](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0903-an-entropy-per-step) sums the positive logarithms of eigenvalue moduli and gives $\log\varphi$ per iterate. The mean over **both** logarithms is zero since $|\det T|=1$.

### 05.8.U Reusing an earlier result

Find the [ID](../02_REGISTRY/claims.csv) or [alias](../02_REGISTRY/aliases.csv). Follow the proof and any correction before repeating the calculation. In `D0-GEN-MASS-001` [the formal result](../03_FORMALIZATION/D0/Spectrum/BranchDefectProjectiveControls.lean#L5-L14) counts three defect generations and gives a return after three applications. The [rest mass proposal](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#what-would-count-as-a-mass-derivation) $m=m_0W$ still needs an assignment of windings $W$ to particles, a clock and a mass scale $m_0$.

### 05.8.V Within-zone labels

A full labelling assigns distinct names within each zone. Any two such labellings differ by exactly one element of $S_9\times S_{11}\times S_{13}$, so the set of labellings is a torsor. Treat relabelling as gauge only when it preserves the required operations and observables (`D0-WITHINZONE-GAUGE-ORGANIZING-LEMMA-001`). The zone projectors of [Book 01 §01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) are invariant. By [injectivity](../03_FORMALIZATION/D0/Representation/OrientationZoneDescentNoGo.lean#L229-L235), a phase label fixed by a flip would force the flip to fix every point. This test needs a nontrivial allowed flip (`D0-M2-PHASE-LABELING-V9-SHELL-001`, `D0-M2-NO-CANONICAL-CYCLIC-LABELING-V9-001`).

For the [response test](../04_CERTIFICATES/m2_phase_labeling_check.py#L85-L118) take the diagonal involution $U$ with four signs of each kind and sign $b=\pm1$ at the added point. Write $e=(1,\ldots,1)^\top/3\in\mathbb R^9$, $Q=I-ee^\top$ and $v=QUe$. Since $e^\top Ue=b/9$, we have $v=Ue-(b/9)e$, $`\|v\|^2=80/81`$ and $QUQv=-(b/9)v$. Thus

```math
\sum_{k\ge0}v^\top(QUQ)^k v=\frac{80/81}{1+b/9}=\begin{cases}8/9& b=1,\\10/9& b=-1.\end{cases}
```

Only the reached line is needed. A difference of two standard basis vectors with the same sign is an eigenvector of $QUQ$ with eigenvalue $1$ or $-1$. The full operator series therefore fails to converge.

### 05.8.W Extremality and its domain

[The formal statement](../03_FORMALIZATION/D0/Foundation/M1CoreSaturation.lean#L127-L143) in `D0-P-M1-SATURATION-001` combines four results.

1. For a degree triple $d$, count ordered pairs with $d_i=d_j$, including the diagonal. Count separately the permutations preserving the triple. Among [the three frames](../03_FORMALIZATION/D0/Foundation/M1CoreSaturation.lean#L58-L71) $(22,22,22),(24,24,20),(24,22,20)$ only the last reaches both lower bounds $(3,1)$. Every triple with distinct entries reaches them.
2. For natural $a$, $\varphi^{a-3}<1$ exactly when $a\le2$. A [separate summability theorem](../03_FORMALIZATION/D0/Spectral/SubcriticalTraceClass.lean#L53-L70) gives exactly the same range for convergence of $\sum_{n\ge0}(\varphi^{a-3})^n$ (`D0-P-SUBCRIT-001`). Interpreting the weights as singular values needs an operator.
3. The [specified multiplicities](../03_FORMALIZATION/D0/Representation/FinitePathRepresentation.lean#L24-L38) give $3^2+1+1+1=12$ in the commutant count. Also requiring commutation with adjacency [reduces this to six](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02184-the-zone-matrix-m-and-its-active-spectrum).
4. Over $\mathbb Z/44$ the [commutant](../03_FORMALIZATION/D0/Foundation/M1CoreSaturation.lean#L102-L124) of $`T=\left(\begin{smallmatrix}0&1\\1&-1\end{smallmatrix}\right)`$ consists of $aI+bT$ (`D0-P-ABELIAN-001`). This leaves the sign in the symmetry-breaking potential undetermined.

These instances give no rule selecting an arbitrary physical objective. In `D0-P-INVARIANT-MINIMAL-001` a classifier invariant under the adjacent swaps and separating unequal degrees has [exactly three fibres](../03_FORMALIZATION/D0/Foundation/InvariantMinimal.lean#L160-L184). Without separation even the constant classifier is invariant. Distinguish [observables fixed individually from an algebra preserved as a set](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0181-homology-reads-the-quotient-scene-not-a-preferred-label).

## 05.9 What a negative control tests

State which answers should change when a weight, support or operator changes. A face weight $\theta$ annihilates every exact density $d_1B$ [exactly when](../03_FORMALIZATION/D0/Topology/FiniteCochainNoAxion.lean#L25-L44) $d_1^\top\theta=0$. On the oriented tetrahedron [the test](../04_CERTIFICATES/vp_no_axion_finite_cochain.py#L14-L27) starts from $(-1,1,-1,1)$. Raising the first entry to zero gives a pairing of one on edge $01$, while $d_1d_0=0$ stays true. Keeping all six edges and retaining four, three, two or no faces gives $b_1=0,0,1,3$ respectively. Neither test excludes a physical axion (`D0-NOAXION-001`).

## 05.10 Certificate tiers

| Tier | Role | Public meaning |
|---|---|---|
| Tier 1 | Core calculation | The finite statement at the checked inputs and precision |
| Tier 2 | Bridge or comparison protocol | The outcome under stated conventions or external data |
| Tier 3 | Helper | A development aid requiring a separate argument for any claim |
| Tier 4 | Retired script, generator or tool changing files | A source of history or inputs. Verify the result independently. |

These tiers describe how a check is used. The registry assigns statuses to claims. To see which claims cite a script, run the following from the repository root.

```sh
python3 -B tools/run_registered_certs.py --list | grep 'vp_phason_flip_entropy_sde.py,'
python3 -B 04_CERTIFICATES/vp_phason_flip_entropy_sde.py
```

The [inventory](../tools/run_registered_certs.py#L20-L46) reads direct references in `python_cert`. A blank ID means there is no direct reference. A single script can serve several claims. Here the [finite calculation](../04_CERTIFICATES/vp_phason_flip_entropy_sde.py#L7-L28) checks the polynomial $160x^2-480x+359$ for `D0-QUASI008-PHASON-FLIP-ENTROPY-SDE-001`. It exits successfully and also prints `OPEN D0-SDE-K0-001`. Read each claim separately. For the execution categories see [§05.16](#0516-reproducibility-requirements).

## 05.10a Gap-label certificate discipline

Freeze the space, operator, approximants, gap and labelling map before comparison. A finite gap requires a stability argument to pass to a limit. An allowed label need not be attained. A label alone gives neither a mass nor a mixing angle.

The [50-site spectrum](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0443-meson-k0-gap-labeled-fluctuation-spectrum), [rational rotation](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0445-ckm-k-class-and-oriented-cp-area) and [two-level polynomial](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#08123-what-a-gap-label-would-require) are finite checks. The corresponding `D0-MESON-K0-001`, `D0-CKM-K0-001` and `D0-SDE-K0-001` remain `PROOF-TARGET`. To use them here, construct the spectral projection for the declared family and compute its class with the specified pairing. A Boolean flag cannot do this.

## 05.11 External-data and scheme discipline

Fix an internal object $O$, a map $B$ to the measured quantity and a discrepancy $d$. Report $d(B(O),O_{\rm obs})$ with the data version, units, uncertainties, selection procedure and number of adjustable inputs. For quantum field theory, specify the scheme, both scales, running, thresholds and matching. Freeze phase and permutation conventions before measuring the residual.

**Example from cosmic nuclei.** For rigidity $R$, AMS fits $\Phi_X(R)=a_X\Phi_{\rm Si}(R)+b_X\Phi_{\rm F}(R)$. The coefficient $b_X$ scales the fluorine flux. The secondary fraction of species $X$ is $b_X\Phi_{\rm F}(R)/\Phi_X(R)$, which can vary with $R$. Read the fit limits in Fig. 4 and the coefficients in [Table I of the AMS paper](https://journals.aps.org/prl/pdf/10.1103/d2vf-fw3v#page=6) (Phys. Rev. Lett. **136**, 241002).

| Rigidity used in the fit | Species $X$ | Fitted $b_X$ in the same order |
|---|---|---|
| Above 10 GV | P, Cl, K | $0.33\pm0.01$, $0.30\pm0.02$, $0.47\pm0.02$ |
| Above 2.15 GV | S, Ar, Ca | $0.33\pm0.04$, $0.48\pm0.02$, $0.45\pm0.03$ |

[The passport](../03_FORMALIZATION/D0/Integration/V15/PhysicalBoundary.lean#L55-L67) stores $1/3$ for P, S and Cl and $1/2$ for Ar, K and Ca (`D0-AMS-HEAVY-NUCLEI-PASSPORT-001`). These are rough comparison values. Lean unfolds the definitions and the flag recording the missing internal model. A prediction would require a nuclear transport operator and an independent test.

## 05.11a Risky prediction passport discipline

For an empirical claim, preserve the prediction made before testing, the data manifest and hashes, the statistic, null, systematics, controls, independent baseline and decision threshold. If the data influenced any of these choices, describe the comparison as exploratory and reserve independent data for testing.

## 05.12 Theory-improvement gate

Ask which proof can use the change. A derivation can remove an assumption. A counterexample can close a route. A corrected claim can prevent a false application. A clearer index can make an existing proof reusable. Only the first two change the mathematical argument directly.

## 05.12a Destructive NO-GO stress tests

Modify one assumption and identify the invariant that fails. In the [shell model](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#04v-nuclear-shell-contact-src-operator) the contact counts are $0,0,6$ for Ca-40, Ca-48 and Fe-54 (`D0-SRC-NOGO-001`). Compare [two order tests](../03_FORMALIZATION/D0/Matter/NuclearShellContactSRC.lean#L79-L103). The larger mass increment 8 produces the smaller contact increment. The larger neutron excess 8 belongs to the lower of the last two counts. These comparisons exclude a contact **increment** nondecreasing with mass increment and a contact **count** nondecreasing with neutron excess. A contact count nondecreasing with total mass fits all three points. There is no density observable in this test.

For [the tower questions](#0561-which-questions-remain-open), let a relabelling exchange the chosen copy with another. A unique invariant selection would have to fix the chosen copy under that exchange (`D0-REPEATED-ZONE-M1-NOGO-001`). Marking the first copy removes this symmetry. For $p=\varphi^{-1}$ every $p^n$ belongs to the rational span of $1,p$, yet $0<p<1$ makes the sequence strictly decreasing (`D0-DEGREE2-VALUE-EXHAUSTION-NOGO-001`). Neither test rules out all possible new roles.

**Test the stated class.** In the [four finite tests](../03_FORMALIZATION/D0/NoGo/StressTestSuite.lean#L121-L133) a single label gives only one ordered triple. It cannot replace either the three generation labels or the ten symmetric triples. The signature test uses the [assigned counts](../03_FORMALIZATION/D0/Algebra/LorentzNoGo.lean#L5-L20) $(1,3)$ to exclude $(4,0)$. The [tick argument](../03_FORMALIZATION/D0/Bridge/TickGaugeLorentz.lean#L31-L40) is unused in that exclusion.

The fourth test takes [coordinate masks](../03_FORMALIZATION/D0/NoGo/StressTestSuite.lean#L34-L56). Swapping the two coordinates exchanges the two rank-one masks. Only the empty and full masks commute with the swap. For general real orthogonal projectors the line spanned by $(1,1)$ has rank-one projector $`\tfrac12\left(\begin{smallmatrix}1&1\\1&1\end{smallmatrix}\right)`$ commuting with the swap. This shows why [the finite test](../04_CERTIFICATES/vp_no_go_stress_test_suite.py#L21-L62) needs its domain (`D0-NO-GO-STRESS-SUITE-001`). Commutation with one swap does not establish invariance under the full group.

**Check what is observed.** The [common section](../03_FORMALIZATION/D0/Bridge/InternalConeSpeed.lean#L43-L60) equates both tick sizes to the same positive rational. Rescaling both by one positive rational preserves their ratio of one. In a separate two-site model the [local ratio](../03_FORMALIZATION/D0/Bridge/LocalTickGaugeDiscrimination.lean#L41-L80) differs from one when the two durations differ (`D0-LOCAL-TICK-GAUGE-DISCRIMINATION-001`). For durations 1 and 2 it is $1/2$. Observing only their sum would give the same answer after exchanging them. A physical clock field requires an operational readout and a law for those durations.

**Change the direction.** For $F=\operatorname{diag}(1/4,3/4)$ the ratio of the derivatives of $\operatorname{Tr}(F^2)$ and $\operatorname{Tr}F$ is respectively $`1/2`$ and $`3/2`$ ([calculation](../04_CERTIFICATES/vp_sde_feedback_reduction.py#L9-L29)) for diagonal tangents $(1,0)$ and $(0,1)$. For $(1,-1)$ the denominator vanishes. A survey discrepancy alone cannot fix the direction. [Book 08 §08.11](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0811-the-window-and-the-derivative) identifies the extra assumptions of the [conditional diagnosis](../03_FORMALIZATION/D0/Cosmology/SDEFeedbackReduction.lean#L19-L73) (`D0-CVFT-NOGO-001`).

**Check the index.** The [list of six references](../03_FORMALIZATION/D0/Integration/V15/PhysicalBoundary.lean#L45-L51) has a proof of its length (`D0-PRESENT-CORE-LIMITS-REGRESSION-V15`). Its second entry, `D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`, is still a [proof target](../02_REGISTRY/claims.csv#L339). The [manifest](../04_CERTIFICATES/vp_alpha_feshbach_dixmier_owner.py#L42-L64) names the missing normalization. A finite heat trace, a finite polynomial and a normalized residue on a tower require different arguments.

## 05.13 Current inherited priority gates

**General relativity.** The [assembly](../02_REGISTRY/gr_assembly/VIEW.md) lists proposed applications for **one** family under [A–D](../02_REGISTRY/research/A4D_SCOPED_NATIVE_KAPPA_CONTRACT_2026_11_03.md). Start from [the physical preparation](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) and trace each hypothesis to the same record. From the repository root, `python3 -B tools/gr_assembly.py finish --require-closed` reports failure while obligations are outstanding.

| Step | What to check |
|---|---|
| [Old signal and payment](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#two-exchanges-and-prior-start-verdict) | First-return access, the early receipt and the coherent test on the same charged process. |
| [Composition on one history](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-history-for-all-applications) | Keep both signs, [the actual gain](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#complete-price-and-both-derivation-directions) and [the norm](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). Test all 74 coordinates before eliminating 32 internal equations. Check [both limits](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#all-equations-necessity-and-recovery), including recovery of computable regular solutions with the two specified scalars. |
| [Conditional Lean theorem](../02_REGISTRY/gr_assembly/GRFinish.lean#L182-L206) | `sameFamily` takes `Limits`, `Admission` and `Work` as inputs. The physical and analytic hypotheses require separate proofs. |
| [Wave comparison](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response) | Exact finite vacuum zeros, and the distinction between a limiting solution and zero response at every mesh. |

External review is outstanding. The [public status](../02_REGISTRY/STATUS_BOARD.md) remains `GR_closed=false`. The [original response problem](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#raw-contract-boundary) (RAW-216), universal selection of the apparatus and experimental confirmation remain separate.

Keep the two failure tests at hand. [Continuity of discrete names](../90_ARCHIVE/d0_paid_existence_2026_12_21/NECESSITY_RU.md#L28-L73) misses a genuine one-step comparison. [Agreement of central prices](../90_ARCHIVE/d0_strategy_2026_12_21/M1_STATIONARITY_RU.md#L1937-L1977) misses how the price changes. An [earlier exact solution family](../02_REGISTRY/research/D0_GR_PRIMARY_POSITIVE_CASE.md) uses its own configured source.

**Other reusable results.** Begin with the proposition in the linked module. The names below locate the point where additional physical assumptions enter.

| Module or check | Result for the stated inputs | What to check on reuse |
|---|---|---|
| [Quadratic response](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean#L28-L50) and [finite effects](../03_FORMALIZATION/D0/Core/BornFiniteEffects.lean#L17-L63) | A quadratic form satisfies the parallelogram identity. Quarter-turn invariance and unit calibration give norm square. For nonnegative finite responses of positive total, recovering each response at that total fixes its normalized weight. | What supplies the quadratic model and the recovery rule for this detector? |
| [Full supports](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean#L12-L45) and [coefficient table](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean#L55-L98) | The score $`1_{d\ne d_*}`$ selects any supplied $`d_*`$. The specified row uses tabulated rational coefficients. | Derive the support, physical score and coefficients from the operator ([§05.32](#0532-open-choices-of-exponents-and-selectors)). |
| [CKM basis selection](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean#L45-L65) and [`vp_generation_selector_origin.py`](../04_CERTIFICATES/vp_generation_selector_origin.py) | Given strict choices in both sectors, [the uniqueness theorem](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean#L102-L111) fixes the rational [coordinate matrix](../03_FORMALIZATION/D0/Matter/CKMBasisMismatch.lean#L11-L22). The [numerical example](../04_CERTIFICATES/vp_generation_selector_origin.py#L65-L79) squares the moduli of a shell overlap and rules out a permutation matrix. | Relate the two constructions. Derive physical quark bases, phase and scale. |
| [Baryon triples](../03_FORMALIZATION/D0/Matter/BaryonS3Symmetrizer.lean#L43-L89) | There are 27 ordered triples on three labels. Permuting positions groups them by their sorted triples, of which there are ten. | Distinguish this space from the [spaces of dimensions 40 and 56](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0414-baryon-4056-carriers-and-anonymous-poles) and from poles of a compression. |
| [Meson transfer](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean#L108-L141) | Given $L\succeq0$, the masked sum of its lift and the lifts of three Gram matrices is positive semidefinite. With an edge-only mask, same-edge diagonal splitting occurs exactly when an edge survives and two flavour diagonals differ. | Derive the operator, window, spectral interpretation and scale. |
| [HiggsScalarProjectorConstructive](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean), [HiggsYukawaBlock](../03_FORMALIZATION/D0/Claims/HiggsYukawaBlock.lean) | On a single doublet, the nonzero idempotent commuting with $X,Z$ is $I_2$. Additional copies allow other projectors. | Derive the multiplicity, physical profile and Yukawa entries. |
| [Toral map](../03_FORMALIZATION/D0/Dynamics/ToralAutomorphism.lean#L18-L40), [traces](../03_FORMALIZATION/D0/Dynamics/GaloisConjugateBalance.lean#L16-L27) and [alternating sum](../03_FORMALIZATION/D0/Dynamics/DarkSectorCoarseGrain.lean#L26-L44) | $\det T^n=(-1)^n$. The traces at powers $2,3,5$ are $3,-4,-11$. An even window cancels the alternating sign with equal weights. | Which observable uses those weights and that clock? |
| [Spin-2 projection](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L238-L282) and [`vp_finite_spin2_wave_operator_concrete.py`](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py) | $W=\Pi L\Pi$ has transverse traceless output. Annihilating trace and gauge inputs uses $L(0)=0$. Nonnegative energy assumes positivity on the projected sector. The rational test sets $L=I$. | Give the dynamics, source and constraints. |
| [Gauge decomposition](../03_FORMALIZATION/D0/Gauge/SMGaugeDecomposition.lean#L46-L64) | Four anomaly sums cancel for the specified generation. | Derive the representations, action and matching. |
| [Tick rescaling](../03_FORMALIZATION/D0/Bridge/TickGaugeLorentz.lean#L46-L52) and [survey input](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean#L18-L26) | Scaling both units together preserves internal speed one. The definition of the internal shape ignores survey parameters. | Justify physical units and check the actual data path in [Book 08](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0831-what-the-formal-split-establishes). |

## 05.14 Sector verification protocols

For foundations, give the finite test, the allowed operations and the maps between levels. For action, specify variables, the cost, the boundary and each independent variation. For matter, follow the sequence from support to selector, operator, spectrum, units and observation. For electroweak comparisons, distinguish depth from pole mass and specify loop corrections.

A test for equality **up to column relabelling** must use one permutation for all rows. Taking each row's best column may reuse a column. In a [basis overlap](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0410-ckm-basis-selection-and-mixing) the matrix itself can mix several columns. For gravity use [§05.13](#0513-current-inherited-priority-gates). For a survey use [§05.20](#0520-empirical-cosmology-and-survey-rule).

## 05.15 Falsification matrix

| Claim type | Failure mode |
|---|---|
| foundational algebra | contradiction in finite/profinite construction |
| condensed admissibility | uses a morphism outside halt/readout constraints |
| support spectrum | independent recomputation gives a different invariant |
| action operator | a claimed stationary solution has a nonzero allowed first variation, or the compared sections differ |
| Born/readout theorem | response is not positive, finite, quotient-stable or phase-consistent |
| unique selector | a distinct admissible element attains the same minimum outside the allowed equivalence |
| coefficient transfer | coefficient row changes without changing the declared origin |
| CKM bridge | matrix convention is chosen after comparison, a row-only permutation witness is used, or the comparison does not read the frozen matrix |
| baryon S3 carrier | a three-dimensional vertex space is used in place of the ten symmetric combinations of the 27 ordered triples |
| meson transfer algebra | edge-space and generation-space operators are added without a common tensor/lift carrier |
| Higgs/scalar | a proposed projector fails the idempotence, rank or commutation test on the declared space |
| spin-2 | a trace or stated gauge input survives a claimed annihilation, or the projected output fails the stated constraints |
| SM action | an action term is used without deriving or declaring it |
| cosmology external comparison protocol | data manifest, hashes, baseline or parameter-count ledger are missing |
| external bridge | scheme dictionary is incomplete or contains hidden repair parameters |

The [rational calculation](../04_CERTIFICATES/vp_finite_spin2_wave_operator_concrete.py#L123-L166) tests ten basis tensors of $\mathrm{Sym}(4)$, the trace, four gauge generators and three stresses. The [coupling theorem](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean#L298-L315) takes the stress itself in the span of the two polarizations. Conservation alone does not put it there. For a wave along $x$, a tensor whose only nonzero component is $T_{yy}=1$ has zero contraction with the wave covector and a nonzero transverse trace.

### 05.15.0 What would a failed check refute?

A contradiction refutes the conjunction of premises used to derive a prediction. To identify the failing link, separate the mathematical claim, its realization and the measurement model. Even a formula with no adjustable constants can fail because its application is wrong. A failed implementation should first be checked against the definition and an independent evaluation.

The historical proposal used $\varepsilon^2=\varphi^{-16}\approx4.531\times10^{-4}$ for several comparisons. Specify whether the discrepancy is absolute or relative. For example, the [signed difference](#finite-arithmetic-and-physical-identification) is negative. An upper bound on that signed value alone would be automatic. Its magnitude is about $4.15217\times10^{-4}$. The tolerance supplies no statistical significance level. Use a declared statistical test where measurement uncertainty matters.

### 05.15.0.1 Proposed physical tests

A fourth generation would test a model that proves an exhaustive correspondence between zones and generations. A decay observation tests a specified lifetime or stability law. A time variation of $\alpha$ tests a fixed prediction for a measured coupling under identified conditions. Counts of zones, stability of an abstract node and a dimensionless algebraic number require these respective physical identifications before such conclusions follow.

### 05.15.0.2 The verification lattice `S_L` and the choice `L = 129`

$S_L$ is a periodic cubic lattice of side $L$. The [historical heat-trace diagnostic](https://github.com/gvakhrushev/d0_15/blob/60a69d617fee1fcb78044037722bdc916e59a983/01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#L767-L796) compares the median $d_{\rm ref}(L)$ of $d_{\rm space}(t)$ on selected windows in $[1,3000]$. It rewards length and penalizes median absolute deviation (MAD) and displacement from three, using

$$
-\mathrm{MAD}-|\mathrm{median}-3|+0.02\log(\mathrm{length}).
$$

The reported differences from size 321 are about $3.92\times10^{-3}$ at 101 and at most about $10^{-12}$ at 129. They lie on opposite sides of $\varepsilon^2$. The source leaves the certificate open. Reproduction requires the heat operator, time grid, definition of length, candidate windows, size sweep and tie rule. Even accepting both differences leaves sizes 102 through 128 untested by this pair. There is no bound here on the error against the infinite lattice. Treat 129 as a computation budget.

### 05.15.0.3 Interpreting the historical test IDs

These are questions for the relevant calculation, without an implied numerical verdict.

| ID | Comparison | Scope of a discrepancy |
|---|---|---|
| F-spec | Rank 3 and nullity $30=8+10+12$ for adjacency of $K(9,11,13)$ | Over the rationals the [quotient](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02184-the-zone-matrix-m-and-its-active-spectrum) has determinant $2\cdot9\cdot11\cdot13\ne0$. Equal rows within each part give rank at most three. |
| F-alpha | Check $0<\lvert\Delta_\alpha\rvert<\varepsilon^2$ in [§05.0](#finite-arithmetic-and-physical-identification) | This tests an inequality between two formulas. Comparison with a measured coupling needs a separate map. |
| F-mu, F-p | Relative error in the frozen [muon](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#muon-ratio-from-the-lucas-proposal) and [proton](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0413-baryon-support-and-nucleon-readout) ratios | Check the coefficients, translation, data and tolerance. |
| F-nu | A proposed mass window using $\Delta_\alpha^2$ and the [IceCube damping test](../05_EXPERIMENTS/IceCube/README_DATA_REQUIREMENTS.md) (`D0-ICECUBE-001`) | Distinguish a mass sum from an effective mass. Fix the flux and exposure independently. A [free incident spectrum](../03_FORMALIZATION/D0/Passport/IceCubePhasonDecoherence.lean#L49-L64) can absorb damping in every bin. |
| B-z | For scale factor $a>0$ and $\dot a>0$, check a sign change of $q=-a\ddot a/\dot a^2$ from positive to negative as time increases. | A zero alone allows tangency. Specify the [dynamics](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0813-expansion-and-the-equation-of-state) and redshift map. |
| B-tau_n | Neutron lifetime against bottle and beam determinations | The [script](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py#L30-L39) uses one benchmark. Identify the predicted observable in each experimental definition. |

### 05.15.0.4 Constructive selection

A nonempty finite set supplied as a list and a computable total order admit a least-element algorithm. Scan the list once, retaining the smaller element at each step. For $n$ entries this uses $n-1$ comparisons. With only a membership test on an unbounded domain one also needs a way to certify that no smaller member was missed. A mathematical proof may use an abstract existence theorem. An implementation still needs a realizable rule at the required precision.

### 05.15.1 PDG Strict Passport Protocol

[The radius identities](../03_FORMALIZATION/D0/Geometry/TorusCore13GeometryOrigin.lean#L12-L52) use a rational $a>1$ with inner radius one. The numerical check [`vp_torus_core13_geometry_origin.py`](../04_CERTIFICATES/vp_torus_core13_geometry_origin.py) uses a floating approximation to $\varphi^5=5\varphi+3$, which is irrational. To specialize the algebra exactly one must extend the scalar domain.

The [shell comparison](../04_CERTIFICATES/vp_core13_shell_geometry_passport.py#L131-L189) uses [PDG masses](../05_EXPERIMENTS/PDG/pdg_dataset_manifest.json), fits circles and takes the middle shell to set the scale. The two other ratios must lie between 0.5 and 1.5. A match cannot choose radii, matrix conventions or a clock.

- Run `python3 -B 04_CERTIFICATES/vp_pdg_strict_passport.py` (`D0-PASSPORT-PDG-STRICT-001`). Check the [protocol](../05_EXPERIMENTS/PDG/pdg_strict_protocol.json) against the [actual use of the sample](../04_CERTIFICATES/vp_pdg_strict_passport.py#L64-L189).
- The split assigns 262 distinct absolute particle IDs to training and 55 to holdout. The diagnostic takes 12 IDs from the full table, including holdout ID 3. For each it selects the nearest base-ten log mass in MeV among 11,979 lattice entries **using that measured mass**. The median relative error, about $9.03\times10^{-4}$, describes that fit.
- Why does the [5% median test](../04_CERTIFICATES/vp_pdg_strict_passport.py#L156-L175) pass? For every input, the [search](../04_CERTIFICATES/vp_pdg_strict_passport.py#L94-L113) includes $2^n\varphi^k$ with $-16\le n\le16$ and $3\le k\le15$ at multiplier one. Changing the log base rescales every distance by the same positive factor. The nearest entry in the full table therefore meets the [subgrid comparison](../02_REGISTRY/audit_2026_12_29/inputs/PDGCover.lean#L71-L109) required by [`nearest`](../02_REGISTRY/audit_2026_12_29/inputs/PDGCover.lean#L111-L136). In exact arithmetic, **any** twelve masses from 0.5 to 200,000 MeV inclusive give individual relative errors below 3%. The [proof for the full search](../05_EXPERIMENTS/PDG/coverage/Passport.lean#L74-L91) allows any tie resolution. The [exact grid](../05_EXPERIMENTS/PDG/coverage/README.md) tightens the bound to 0.925%. The [rounding argument](../05_EXPERIMENTS/PDG/coverage/README.md) retains 3% under explicit bounds on the input logarithm and the search error. Explaining the smaller observed median remains a separate question. Run `python3 -B 02_REGISTRY/audit_2026_12_29/inputs/pdg_control.py` to [check the interval and repeat the fit](../02_REGISTRY/audit_2026_12_29/inputs/pdg_control.py#L26-L90).
- Among $k=13,\ldots,17$ the mean distance selects 17 while the maximum distance selects 13. The script checks the name of the Bonferroni method and the hypothesis family in the protocol. It computes neither adjusted probabilities nor an independent holdout statistic.
- The optional `lucas_trace_layer_diagnostic` checks the signed traces. It supplies no independent mass prediction.

## 05.16 Reproducibility requirements

Record the revision, environment, input hashes, exact command and output together with the result. For the registered checks, run `python3 -B tools/run_registered_certs.py --workers 6 --timeout 90` on the final inputs from the repository root. Inspect `.build/cert_results.csv`. Each file is run once even when several claims cite it.

The [runner](../tools/run_registered_certs.py#L49-L72) distinguishes execution outcomes. `PASS` means the process exited successfully without the recognized skip or open markers. `SKIP` leaves a required input or step unavailable. `OPEN` requires code 2, the explicit `RESULT: HONEST-OPEN rc=2` marker and only `PROOF-TARGET` claims. A failure or a timeout makes the batch fail. For an example of a successful process with an open application see [§05.10](#0510-certificate-tiers).

A dedicated mode may require extra arguments. In [the IceCube example](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0845-icecube), first verify the [pinned events and license](../05_EXPERIMENTS/IceCube/icecube_manifest.json) as in the [data instructions](../05_EXPERIMENTS/IceCube/README_DATA_REQUIREMENTS.md). The [three-bin replay](../04_CERTIFICATES/vp_icecube_hese_baseline_comparison.py#L16-L46) counts $127+33+4=164$ events. All four observations in the last bin also enter its mean damping. The physical comparison still requires an independent incident flux and detector exposure.

## 05.17 ABCD and capacity proof-cell rule

Start with [two dyads](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#0120-capacity-closure-of-four-terminal-roles-abcd-ω8-and-v9). Each $D_2$ has two elements. The diagonal in $D_2\times D_2$ realizes both values in each coordinate but only two joint labels. To obtain $A,B,C,D$ one must realize and distinguish every ordered pair.

For each further step to $\Omega_8$, $V_9$ and the three parts of sizes $9,11,13$, identify the finite space and the operation. Check compatibility with any projections. Specify the positive response or invariant quotient before identifying an actual readout. A capacity count alone supplies no action.

## 05.18 Bridge proof-cell rule

State how the internal object is sent to the target. Specify retained tests, the coupling or forgetting operation, the metric for the residual and any uniqueness or stationarity hypothesis. In [§02.20](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02202-proof-cell-role), a uniform sign and a constant zero agree on affine tests. No coupling recovers the sign as the conditional mean of that output. A map erasing the sign changes the recovery requirement. For a finite grid justify any extension between nodes. For a limiting argument give uniform bounds in the required norm.

## 05.19 Gauge, matter and anomaly release rule

Give the decomposition, non-mixing conditions, compact and chiral factors, representations and abelian charges. Evaluate the [anomaly sums](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-fixed-representation-and-the-charge-equations) for that assignment. Exhibit the relevant Ward or incidence identity and [the variables on which the gauge group acts](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#where-can-a-gauge-action-live). Which terms then enter the action? What additional assumptions give a smooth effective description?

## 05.20 Empirical cosmology and survey rule

### 05.20.1 Survey inputs

Fix the internal prediction and observable map before applying [§05.11](#0511-external-data-and-scheme-discipline). Include the survey selection, covariance, likelihood command, parameter counts, baseline and rejection thresholds. A saved likelihood value is insufficient for a replay. In the [DESI comparison](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0848-desi-baryon-acoustic-oscillations), a change of root, window, $H_0$, $\Omega_m$ or $r_d$ after inspecting the residual defines a different comparison.

### 05.20.2 Status boundary

The [formal manifest test](../03_FORMALIZATION/D0/Cosmology/SurveyReproducibilitySplit.lean#L56-L78) asks whether a list is nonempty. Even `[""]` passes. [Check the contents](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#0831-what-the-formal-split-establishes) and reproduce the statistic with the stated data and thresholds. Preserve a failed prediction when adding a revised model.

## 05.21 Lepton magnetic-moment and precision bridge rule

For a precision residual, fix the finite operator, trace convention, units, reference calculation, error correlations and negative controls. For a model value $X$ and a reference $Y$ with finite second moments,

$$
\operatorname{Var}(X-Y)=\operatorname{Var}X+\operatorname{Var}Y-2\operatorname{Cov}(X,Y).
$$

Trace any shared calibration through both terms. If only the reference uncertainty is known, label a difference in those units as in [§05.31](#0531-benchmark-inputs-and-comparisons).

## 05.22 Transition theorem promotion rule

Specify the sequence of finite models, maps to a common space, mode of convergence and estimates. A proof that [every convergent sequence of solutions has a continuum solution as its limit](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0752-which-limit-would-finish-the-argument) can hold when no sequence converges. Give compactness or another existence argument where needed. Approximating **each** continuum solution requires a recovery construction.

## 05.23 What BOOK_05 proves

This book gives [rules for interpreting evidence](#055-claim-object-schema). The sector proofs establish the mathematical statements under their own assumptions. A compliance check can find a missing link. It cannot supply that link.

## 05.24 Editorial rule for this book

Keep the current scope beside each claim. Use the [registry](../02_REGISTRY/claims.csv) for status and Git history for earlier formulations.

## 05.25 Standard-language and external-runner compression

Pair a local name with its mathematical object on first use. For an external comparison, give a [reproducible path](#0516-reproducibility-requirements) from the inputs to the reported statistic.

## 05.26 Trace-heat-capacity and empirical no-go summary

A rank bound, a heat moment and a trace count address different quantities. Derive [saturation](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0721-boundary-counts-and-the-proposed-area-law) and a [conversion to physical area](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#078-a-separate-area-normalization) before using a coefficient such as $1/4$. A spin-only comparison, an adjustable lensing kernel or a retuned survey window cannot establish the source required in [§05.13](#0513-current-inherited-priority-gates).

## 05.27 CVFT operator admissibility

Let $P$ be an orthogonal projection on a finite-dimensional Hilbert space $\mathcal H$, $Q=I-P$ and $U:\mathcal H\to\mathcal H$ linear. Assume that $U$ preserves norms on $\operatorname{ran}P$. Write $D=QUP$ and $U_{\rm eff}=PUP$. The [feedback operator](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#feedback-construction) extended by zero on $\operatorname{ran}Q$ satisfies

$$
F=PU^\dagger QUP=D^\dagger D=P-U_{\rm eff}^\dagger U_{\rm eff},
\qquad 0\le F\le P,\qquad \ker F=\ker D.
$$

Indeed $UP=U_{\rm eff}+D$ has orthogonal output components and $(UP)^\dagger UP=P$. Also $`\langle v,Fv\rangle=\|Dv\|^2`$, proving the kernel identity. Thus $\operatorname{rank}F=\operatorname{rank}D\le\min(\operatorname{rank}P,\operatorname{rank}Q)$. If $\operatorname{im}D\subseteq B$ for a subspace $B$, the rank is also bounded by $\dim B$. Even $Q\ne0$ permits $F=0$, for instance with $U=I$.

In the finite partition function $Z=\operatorname{Tr}(e^{-\beta\Delta(V)})/\det(I-zF(V))$, the [determinant term](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#log-det-and-refined-bounds) in $\log Z$ uses the branch vanishing at $z=0$.

$$
-\log\det(I-zF)=\sum_{k\ge1}\frac{z^k}{k}\operatorname{Tr}(F^k),\qquad |z|\rho(F)<1.
$$

For [pressure](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#finite-deformation-and-pressure), fix $\beta>0$ and real $z$. Use differentiable matrices of fixed size with $\Delta(V)$ self-adjoint on a nonzero space and $\det(I-zF(V))>0$. Both the heat trace and determinant contribute to $\beta^{-1}\partial_V\log Z$ when both vary.

A pole of $(I-zF)^{-1}$ requires $z=1/\lambda$ for a positive eigenvalue $\lambda$ of $F$. A pole of [the resolvent](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02cvftv5-refined-feedback-bounds-and-compressed-pole-discipline) $`(wI-U_{\rm eff})^{-1}`$ can be nonreal. For [baryons](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#0414-baryon-4056-carriers-and-anonymous-poles), specify the spin and flavour projection and check the poles before naming particles.

## 05.28 Closure classes

Historical labels for scalar projectors, Yukawa transfer, meson transfer and spin-flavour spaces denote the corresponding finite statements in [§05.13](#0513-current-inherited-priority-gates). Use [§05.6](#056-status-vocabulary) for release status. Even a nonzero channel with a known rank need not give thermal emission.

## 05.29 Informational mechanics and seam closure classes

$PUQ$ takes input from $\operatorname{ran}Q$ and sends it to $\operatorname{ran}P$. It need not invert $D$. Its Gram operator $QU^\dagger PUQ$ is positive. To bound it by $Q$ one needs control of this second input sector. For $P=\operatorname{diag}(1,0)$ take

```math
U=\begin{pmatrix}1&2\\0&0\end{pmatrix}.
```

This satisfies [§05.27](#0527-cvft-operator-admissibility) and gives $D=0$ but $(PUQ)^\dagger(PUQ)=4Q$. A unitary $U$ gives both bounds. The [clock ratio](BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md#066-two-contractions-and-their-indices), a continuous interpolation and a macroscopic emission law each require a separate argument. Identify the retained and discarded data and derive the dynamics before interpreting either channel as a horizon.

## 05.30 Four ways to reject a gravity interpretation

Use the [unchanged studies and programs](../90_ARCHIVE/d0_closure_2026_12_22/README.md) with the [joint tests](../05_EXPERIMENTS/CausalIntervals/README.md). The [first program](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) can run its own examples, list directions or read supplied intervals. A successful run verifies the calculation on those inputs. Scientific acceptance uses the [assembly](../02_REGISTRY/gr_assembly/VIEW.md).

| Proposed inference | Keep fixed | Decisive control |
|---|---|---|
| A final answer was available earlier | Holder and deadline | Give the holder [a bit masked by an independent fair bit](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations). The early laws coincide. Release the mask after the deadline and recovery is exact. |
| A count identifies a four-dimensional order | Interior events and strict comparison | Divide increasing tuples by the number of ordered tuples of distinct events. [Ten equal disjoint chains](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) approach the flat four-dimensional pair fraction $1/20$, yet give $1/600$ for triples against $1/2100$. Order alone cannot fix the physical volume per event. |
| The metric determines the scalar motion | Metric, kinetic tensor, central values and first derivatives | The [line and circle](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) give the same source. At $t=1$, $\Box\Phi_0$ is zero on the line and $-\sqrt 2/3$ on the circle. |
| All local checks have fixed the energy | Mixed fluxes, relative scalar balance and every loop-origin density | On the [expanding branch](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) with $C=15/16$, the normalized temporal and two scalar responses of $W$ approach $-15/16,-15/8,-15/8$. The [full price reverses the sign](../05_EXPERIMENTS/CausalIntervals/README.md#L15-L32). Test both one-sided limits. |

**Check what survives the first reading.** For [two questions on one output](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread) let $r$ be the total weight of inputs giving different commands. The target discrepancy rates are zero on the early receipt and $r$ on the coherent delivery. Keeping the exact origin answer with no extra preparation tag restricts the two rates to $pu+p^2v,p^2u+pv$ with $p=1/\varphi$ and $0\le u,v\le1$. [Book 01](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#what-can-still-be-asked-after-an-exact-answer) gives the sharp minimum of the larger absolute error, $p^2r$, attained at $u=0,v=r$ if randomization is allowed. Requiring both readings on that apparatus is a separate physical premise.

For example, [projecting onto the first origin and then testing the flag](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/shared_question.py#L38-L44) gives false positives on the early receipt at rate $2p^3r$. This procedure is causal and fails for every $r>0$. [After 40 refinements](https://github.com/gvakhrushev/d0_15/blob/4c084f7ead7b8272a39009a9694a67aa1f3ca204/90_ARCHIVE/d0_m1_necessity_2026_12_23/independence/shared_question.py#L196-L221), a reader always answering “no” can look accurate on a new event of weight $(2p^3)^{40}$. The old event with all continuations still weighs $2p^3$. Fix the question before refining the record.

A finite accuracy claim needs an error bound. In [the two payment tests](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-precisely-must-the-two-probabilities-be-known), the rarest name sets the scale for the second test. A large extra charge there can escape a tolerance held fixed as the record grows.

For [each proposed repair](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations), state [the earliest measurement](../02_REGISTRY/research/D0_GR_CLOSURE_ARCHITECTURE.md#single-execution-from-first-distinction-to-field-equations) that distinguishes the two cases. Include failures and the full price of any additional reader. Record the raw orientation and normalization before comparing numerical values. [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0754-what-one-causal-interval-can-measure) uses nine boosts and a trace inferred with triples under its sampling and expansion assumptions. This leaves the rest direction as a check. Correlated errors between these measurements still need a joint bound.

## 05.31 Benchmark inputs and comparisons

The [entry contract](BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md#0010-benchmark-closure-table)
separates a proposed test from the evidence for it. Here the last column
lists the inputs needed to repeat each calculation. Read each row from
the inputs on the right to the result. A reference absent from the final
formula could still have influenced the choice of operator or parameters.

| Object | Scope | Calculated value | Comparison | Inputs to retain |
|---|---|---|---|---|
| [Electron cycle](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#03191-from-the-electron-slot-to-si-units) | Unit calibration | $\Lambda_{\rm act}=19.4179601262866254$ MeV | Electron sets the scale | $38m_e c^2$ with [electron energy in MeV](../04_CERTIFICATES/vp_proton_terminal_destructive_readout.py#L14-L20) |
| [Neutron lifetime](../04_CERTIFICATES/vp_neutron_lifetime_rate_closure.py#L10-L36) | Proposed rate | $877.870619$ s | One benchmark of 878.4 s. Separate beam and bottle tests remain | $\Lambda_{\rm act}$, nucleon levels, fifth power of the beta window, exponents 19 and 14 |
| $`M_Z`$ | [Bare radial level](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) | $91180.882562$ MeV | Pole conversion remains | $\Lambda_{\rm act}$, depth 35 and radial correction |
| $`M_W`$ | [Bare ratio](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#047-electroweak-radial-depth-as-a-concrete-finite-variational-selector) | $80359.420522$ MeV | Same scheme required | $M_Z$ above and $T_W/T_Z=0.7767227212877189$ for the **squared** mass ratio |
| $`m_\mu/m_e`$ | [Archived generation action](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0242-charged-lepton-generation-action) | $206.769987111730$ | Mass ratio in the same convention | $B_\mu\simeq0.777401418$ and the stated level. The [Lean row](BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md#the-operator-origin-coefficient-row) with $B_\mu=1$ gives $265.975830$. See the [comparison at fixed depth](../02_REGISTRY/research/sources/d0_lepton_scale/README.md) |
| [Scalar amplitude](BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md#089-a-proposed-scalar-amplitude) | Proposed normalization | $2.05538255\times10^{-9}$ | Likelihood with evolved perturbations still needed | $(1+\delta_0/4)I_B$ divided by $2\cdot33\cdot13=858$ |
| [Newton coupling](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison) | Calibrated length | $6.67003131\times10^{-11}$ in SI | CODATA 2022 | [Electron mass, cycle count and depth 99](../04_CERTIFICATES/vp_single_section_gravity_completion.py#L14-L45) |
| [Born probabilities](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#015-finite-hilbert-stage-response-and-halt) | Finite normalization | $\operatorname{Tr}(\Pi_i R)/\operatorname{Tr}R$ | A detector comparison needs a physical identification | Orthogonal resolution of identity, positive response with positive trace. For [rational effects](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#feedback-construction) use the specified weights and $r_i/r$ with $r>0$ |

For the [earlier numerical precision](https://github.com/gvakhrushev/d0_15/blob/1853b1d57a064f26f2304796ead314168149e6b2/01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md#L495-L511), compare the unrounded inputs first. The lifetime uses a small difference of square roots raised to the fifth power. The program reports hundredths of a second. The displayed digits above help check arithmetic only.

For the Newton comparison the arithmetic in `D0-GRAV-002` is
`PYTHON_CERTIFIED`. Its release status is `BRIDGE-CALIBRATION`. The
[fixed reference comparison](../02_REGISTRY/STATUS_BOARD.md#five-comparisons-with-fixed-reference-data) gives
a difference of −28.46 reference standard uncertainties. No uncertainty for the model enters this ratio. The electron
scale and the chosen depth enter the calculation. Reusing them for
a length comparison leaves the same calibration in place.

## 05.32 Open choices of exponents and selectors

The following questions collect inputs to check before using the formulas
in [Book 02](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#0244-stiffness-uniqueness-protocol). To see what the counts fix, put $\delta_0=\varphi-3/2$.
The [registered status](../02_REGISTRY/claims.csv) of each claim continues
to apply.

| Proposed quantity | Candidate count | Question for an independent derivation |
|---|---|---|
| Gravity depth | $99=9\cdot11$ | Which geometric operation counts these pairs? |
| Weak threshold | $19=2\gamma-1$ with $\gamma=(33-3)/3$ | Which charged-current comparison selects this threshold? |
| Cycle count | $38=2(2\gamma-1)$ | Does the physical traversal realize both passes at this cost? |
| Electroweak depth | $35=33+3-1$ | Which operator distinguishes depth 35 from its neighbors? |
| [Electromagnetic correction](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02136-analytic-proof-cell-for-the-electromagnetic-residual-exponent) | $5/8+\delta_0/384$ | Where do the weight and normalization enter the gauge response? |

**Check the score first.** The [concrete selectors](../03_FORMALIZATION/D0/Matter/Book04ConcreteSelectors.lean)
assign the candidate scores explicitly. The [full-support selectors](../03_FORMALIZATION/D0/Matter/Book04FullSupportSelectors.lean)
give zero only at a designated target. The [coefficient example](../03_FORMALIZATION/D0/Matter/Book04CoefficientOrigin.lean)
uses a supplied rational table. The [mixing example](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean)
uses two chosen bases. Changing one of these inputs while keeping the
comparison protocol fixed tests which conclusion depends on it.

**Read the types of the gravity interfaces.**

* [MacroEinsteinInterface](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean#L61-L89)
  sets `divergenceFree` to a zero sum of net fluxes and `secondOrder` to [a cutoff identity](../03_FORMALIZATION/D0/Geometry/SpectralActionAdmissibility.lean#L17-L18) with $\delta_0>0$ and `stopIdeal` equal to $\delta_0^{12}$.
  The [next map](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean#L101-L114) repeats the cutoff and uses preservation of a transverse traceless probe for `ttStressCoupling`. Deriving a local continuum conservation law and a second-order field equation takes additional work.
* [FiniteSpin2Dynamics](../03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean#L14-L41)
  stores proofs of its propagation, coupling, polarization and ghost
  conditions as fields. Its projections reuse those proofs.
* [CriticalCollapseDSS](../03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean#L33-L59)
  builds an example with period one and propositional fields set to `True`. A collapse
  solution and a measured echoing period require separate evidence.

For other proposed applications, follow the [seven analytic assumptions](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md#analytic-transfer)
to their owners and compare the [open targets](../02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md)
with the exact inputs of the chosen theorem.

## Historical sources

See the [crosswalk](../02_REGISTRY/LEGACY_CROSSWALK.md#book-05) for the manuscript references. The qualifications in the active text govern all implications.
