# BOOK 05 — Verification, Proof Ownership, and Certificate Discipline

*Appendix A (Formalization, Proof Ownership, and Certificate Discipline).* This volume serves as the verification and governance appendix to the core monograph (`BOOK_00`–`BOOK_03`, `BOOK_06`–`BOOK_07`). A reader checking a claim needs the exact statement, its assumptions, the evidence and the next use. The [claim registry](../02_REGISTRY/claims.csv) records release and Lean statuses separately. For gravity, [four counterexamples](#0530-four-ways-to-reject-a-gravity-interpretation) show how to test the scope of a claim.

**Standard-language guide.** A carrier is a state space. A selector ranks alternatives. A bridge specifies how to transfer a result between models. A passport specifies an external comparison. The [vocabulary](../02_REGISTRY/VOCABULARY.md) gives the mathematical definitions and the extra hypotheses behind physical interpretations.

| Question | Start here |
|---|---|
| Where should I start? | The [book index](../02_REGISTRY/book_claim_coverage.csv) gives a section and line for every claim, and [D0_CORE_PAPER.md](../00_CORE_PAPER/D0_CORE_PAPER.md) synthesizes the mathematical core. |
| Which data enter the proof? | Read [explicit assumptions](../02_REGISTRY/assumptions.csv) and [ASSUMPTIONS_STRATIFICATION.md](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md) (31 assumptions: Class M=8 / A=7 / P=16). |
| How do I verify all core tracks? | Run `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` (32/32 PASS, pure stdlib) and `lake build` in `03_FORMALIZATION/` (33 `D0.GRClosure.*` + 27 `D0.Condensed.*` [22 Track 11–31 + 5 foundational] = 60 core modules; see `02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md`). |
| What has the gravity argument established? | [The scope and decisions](#0513-current-inherited-priority-gates) distinguish the accepted family from the wider theory. Inspect [GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean) for the conditional interface and run `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` to verify the active core tracks (`GR_closed=false`). |

## 05.0 Active closure law and centralized no-go ledger

A result can be complete on a specified finite space while its application remains open. To apply it, match the state, map, domain, observable and hypotheses. To use an impossibility result, check that the proposed alternative lies inside the excluded class.

### Centralized no-go ledger

The examples below give the scope of the checks most often reused across books. For current statuses use the linked registry. Sections 05.6–05.15 give the decision rules.

### Phase-unfolding reference

[`PhaseUnfoldingQuasicrystal.lean`](../03_FORMALIZATION/D0/Geometry/PhaseUnfoldingQuasicrystal.lean) combines the toral traces at 2, 3 and 5 with irrationality of $\varphi^{-2}$ and finite return data $q_T=44$, $q_{\rm EW}=710$. These are return moduli. Book 04 §04.16.7 shows why 44 cannot also be used as the order of the toral matrix modulo 44.

### Three different uses of the golden ratio

1. **Evolution.** For $A_0>0$, $A_n=A_0\varphi^{-n}$ gives $B_n=A_0-A_n$, $R_n=B_n/A_n=\varphi^n-1$. A continuous positive interpolation satisfying $A(s+t)=A(s)A(t)/A_0$ is unique by additivity of $\log(A/A_0)$. The extra law matters (`D0-PHI-LADDER-SEMIGROUP-001`, `vp_phi_ladder_semigroup.py`, `D0-IM-003`, `D0-DIM-LADDER-COMPACT-001`).
2. **Symbolic counts.** The normalized positive solution of $\pi M=\varphi\pi$ for $M=\left(\begin{smallmatrix}1&1\\1&0\end{smallmatrix}\right)$ is $(\varphi^{-1},\varphi^{-2})$ (`D0-PHI-CYLINDER-TRACE-UNIQUE-001`, `vp_phi_cylinder_trace_unique.py`). The shift forbidding `bb` also supports invariant measures on periodic sequences. A unique invariant trace on the crossed product requires the intended hull and the external theorem in `D0-PHI-CSTAR-PASSPORT-001` (`vp_phi_cstar_passport.py`).
3. **Coding.** `D0-PHI-STURMIAN-CYLINDER-CONJUGACY-001` and `D0-PHI-STURMIAN-PROFINITE-CODE-CONJUGACY-001` compare finite factors and frequencies of Fibonacci codings (`vp_phi_sturmian_cylinder_conjugacy.py`, `vp_phi_sturmian_profinite_code_conjugacy.py`). The full shift with `bb` forbidden contains `aaa`, which the Fibonacci word lacks. Equal finite samples do not establish conjugacy at every depth.

For toral coding distinguish the trace arithmetic (`D0-LUCAS-VORONOI-MARKOV-PARTITION-001`, `vp_lucas_voronoi_markov_partition.py`), the integral matrix conjugacy (`D0-ADLER-WEISS-INTERNAL-CONSTRUCTION-001`) and the external partition (`D0-ADLER-WEISS-PARTITION-OWNER-001`). A connected nontrivial torus cannot be homeomorphic to a totally disconnected symbolic space (`D0-TORAL-TIME-MARKOV-CONJUGACY-001`). A factor or a boundary quotient can change that question.

### Finite arithmetic and physical identification

- **Trace inputs.** A rank-one projector on a rank-three space gives $\mu_1=1/3$ by normalized trace (`D0-ALPHA-MU1-RANKTRACE-001`, `vp_alpha_mu1_rank_trace.py`). Counting all subsets of 11 labels and applying the prescribed weight gives $\mu_2=2^{11}\pi_0\varphi^{-2}=12288/5$ (`D0-ALPHA-MU2-FULL-LEDGER-001`, `vp_alpha_mu2_full_ledger.py`). One must justify that the physical trace includes each subset with this weight.
- **Algebraic value.** With $u=\varphi^{-3}$ the value $\mu_2u^2+\mu_1u=159739/5-(294902/15)\varphi$ is exact (`D0-DELTA-ALPHA-MOMENT-001`, `D0-ALPHA-ALG-CLOSED-001`, `vp_alpha_alg_closed.py`). `D0-ALPHA-FESHBACH-RESIDUE-FINITE-SUM-001` evaluates a polynomial (`vp_alpha_feshbach_residue_finite_sum.py`). Realizing it as the residue of a specific reduced operator requires additional work (`D0-ALPHA-FESHBACH-DIXMIER-OWNER-001`, `D0-DIXMIER-RESIDUE-OWNER-001`).
- **Signed difference.** $\Delta_\alpha=\alpha_{\rm top}^{-1}-\alpha_{\rm alg}^{-1}=-156109/5+(289442/15)\varphi<0$. The bound applies to $0<|\Delta_\alpha|<\varphi^{-16}$ (`D0-DELTA-ALPHA-EXACT-001`, `D0-DELTA-ALPHA-SEAM-CLOSED-001`, `vp_delta_alpha_seam_closed.py`). The square $P_{\rm sterile}=\Delta_\alpha^2$ is dimensionless (`D0-NEUTRINO-DELTA-ALPHA-NORM-SQUARE-001`, `vp_neutrino_delta_alpha_norm_square.py`). Book 04 §04.9 states the separate comparison (`D0-NEUTRINO-MASS-PASSPORT-001`, `vp_neutrino_mass_passport.py`).
- **Gauge and matter.** A commutator with squared Frobenius norm two and a positive step cost in one model supply no uniform confinement bound (`D0-GAUGE-MASS-GAP-PLAQUETTE-001`, `vp_gauge_mass_gap_plaquette.py`, `D0-NONABELIAN-SEAM-001`, `D0-MASSGAP-COSTQUANTUM-001`). The anomaly sums vanish for the specified fields (`D0-GAUGE-MATTER-002`, `D0-SM-ANOMALY-CANCELLATION-OWNER-001`, `vp_sm_anomaly_cancellation_owner.py`). The smallest positive quark hypercharge $1/6$ uses doublet splitting and an integral three-quark charge (`D0-SM-HYPERCHARGE-MINIMAL-DENOMINATOR-001`, `vp_sm_hypercharge_minimal_denominator.py`). The map from graph currents remains `D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001`.
- **Mass transfer.** `D0-BARE-GRAPH-DECIMAL-NOGO-001` (`vp_bare_graph_decimal_nogo.py`) excludes eight expressions for the muon coefficient. `D0-LEPTON-002` checks the frozen transfer. The three-shell path matrix has rank two (`D0-YUKAWA-SHELL-OVERLAP-MATRIX-001`, `vp_yukawa_shell_overlap_matrix.py`). The hierarchy and a stable condensate require further equations (`D0-LEPTON-YUKAWA-HIERARCHY-OWNER-001`, `D0-HIGGS-PHASON-CONDENSATION-OWNER-001`).

**Lepton resolvent.** Use Book 04 §04.8 for the actual finite $G(z)$. The earlier inventory `D0-LEPTON-INDIRECT-GREEN-PUISEUX-SCOUT-001` (`vp_lepton_green_puiseux_scout.py`) groups the edge statements `D0-EDGE-002`, `D0-EDGE-ALPHA-001`, `D0-EDGE-RAMIFICATION-001` and the reduced transfer `D0-GENERATIVE-DYNAMICS-001` (`vp_feshbach_residue_amplitudes.py`). The exponents in the companion parameter and a proposed coefficient sequence are tested by `D0-LEPTON-GREEN-PUISEUX-OPERATOR-001` (`vp_lepton_green_puiseux_operator.py`) and `D0-LEPTON-STURMIAN-PUISEUX-COEFFICIENTS-001` (`vp_lepton_sturmian_puiseux_coefficients.py`). What selects these branches and yields the physical coefficients remains open (`D0-LEPTON-INDIRECT-COEFFICIENT-OWNER-001`, `D0-LEPTON-PUISEUX-DECIMAL-SECTION-001`).

### Geometry, time and external observables

| Computation | Limit of the inference |
|---|---|
| A step bound $C\delta_0^k$ gives a summable series (`D0-GHP-GOLDEN-CAUCHY-BOUND-001`, `vp_ghp_golden_cauchy_bound.py`). A specified finite spectral distance recovers a graph distance (`D0-CONNES-GRAPH-DISTANCE-OWNER-001`, `vp_connes_graph_distance_owner.py`). | Supply the actual refinement bound and reconstruction hypotheses for a smooth manifold (`D0-SMOOTH-MANIFOLD-PASSPORT-001`, `vp_smooth_manifold_passport.py`, `D0-SMOOTH-MANIFOLD-INTERNAL-LIMIT-001`, `vp_smooth_manifold_internal_limit.py`). |
| For $n_A+n_E=D>0$, $\min(n_A,n_E)/D\le1/2$ (`D0-PAGE-CURVE-FINITE-RANK-OWNER-001`, `vp_page_curve_finite_rank_owner.py`). | Rank bookkeeping and a finite coupling block (`D0-BLACK-HOLE-INFORMATION-UNITARITY-OWNER-001`, `vp_black_hole_information_unitarity_owner.py`, `D0-HORIZON-FESHBACH-RADIATION-OWNER-001`, `vp_horizon_feshbach_radiation_owner.py`) yield no entropy law or Hawking spectrum (`ASSUMP-HAWKING-SPECTRUM`). |
| Three directed interfaces contribute $3\delta_0$ under the additive rule (`D0-BARYON-ASYMMETRY-DELTA0-001`, `vp_baryon_asymmetry_delta0.py`). | The observed baryon-to-photon ratio needs a dynamical calculation. |
| The edgeless graph and $K(9,11,13)$ have 33 components and one component respectively (`D0-COSMOLOGY-CONNECTIVITY-THRESHOLD-OWNER-001`, `vp_connectivity_threshold_owner.py`). | A transition between them needs a time law and an energy budget (`D0-REHEATING-PERCOLATION-OWNER-001`, `D0-INFLATIONLESS-EARLY-UNIVERSE-OWNER-001`, `D0-CMB-PHASON-SPECTRUM-OWNER-001`). |

**Pressure.** The 30-dimensional kernel does not determine a ratio $w=p/\rho$. Even this definition requires $\rho\ne0$ (`D0-PHASON-WZ-KERNEL-ONLY-NOGO-001`, `vp_phason_wz_transfer_owner.py`, `D0-PHASON-PRESSURE-EOS-SCAFFOLD-001`, `vp_phason_pressure_eos.py`). With $R_n=\varphi^n-1$ the forward difference is $\varphi^{n-1}$, so for $n>0$

$$w_n=\frac{R_{n+1}-R_n}{R_n}=\frac{\varphi^{-1}}{1-\varphi^{-n}}\ \downarrow\ \varphi^{-1}.$$

See `D0-IM-COSMO-001`, `D0-IM-COSMO-002` and `D0-PHASON-WZ-FINITE-SEQUENCE-SCAFFOLD-001` (`vp_phason_wz_explicit_function.py`, `vp_phason_energy_pressure_compatibility.py`). Algebraic conjugation sends $\varphi^{-1}$ to $-\varphi$ (`D0-PHASON-WDE-SIGN-NORMALIZATION-OWNER-001`, `vp_phason_wde_sign_normalization_owner.py`). It takes a physical argument to use this conjugation. The tested archive transfer fails at the spectral window (`D0-PHASON-WZ-TRANSFER-OWNER-001`). The identification problem remains in `D0-PHASON-WZ-EXPLICIT-FUNCTION-001` and `D0-PHASON-WZ-LOGDET-WINDOW-OWNER-001`. Redshift and CPL comparisons have separate conditions (`D0-PHASON-WZ-CPL-PASSPORT-001`, `vp_phason_wz_cpl_passport.py`, `vp_phason_wz_passport_boundary.py`).

### How to read the dependency tables

The [root table](../02_REGISTRY/frontier/root_operator_frontier.csv) groups five questions (`D0-ROOT-OPERATOR-COMPLETION-PROGRAM-001`). `D0-ROOT-OPERATOR-SEMANTIC-DEPENDENCE-001` counts the single entry R3 → R5 in a [declared Boolean matrix](../03_FORMALIZATION/D0/Verification/RootOperatorSemanticDependence.lean). To confirm actual reuse inspect the proof of the consuming statement. For the structural resolution of R1, R2, R3, and R4 via the Base–Fiber refinement and the canonical $(D,A,Q_8)$ algebra—together with the confirmed fixed-fiber no-go boundary on R5—see [Book 02 §§02.15.6–02.15.7](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md#02157-root-operator-frontier-r1-r2-r4-r5-under-the-canonical-da-and-q_8-algebra) (`vp_track1_m1_base_fiber_refinement.py`, `vp_track4_root_frontier_q8_resolution.py`).

The extension records `D0-POSTCORE-EXTENSION-CATEGORY-001`, `D0-POSTCORE-EXTENSION-SEMANTIC-DEPENDENCE-001` and `D0-POSTCORE-EXTENSION-BOUNDARY-001` declare two inputs E2 and E3 to E5. The [five comparisons](../04_CERTIFICATES/data/two_completion_witnesses.csv) use different arguments. E1 enumerates signs in a fixed frame. E2 compares two histories. E3 considers a pair of assignments and a pair of clocks. E4 compares conjugate actions in fixed labels. E5 excludes a target using the limit for one normalization. Substituting E2 or E3 in that limit would require a map from their data into the sequence (`D0-ALPHA-ANALYTIC-FORMALISM-BOUNDARY-001`).

`D0-CANONICAL-SELF-READING-FUNCTOR-001` and `D0-RAW-CANONICAL-SELF-READING-FUNCTOR-001` collect finite results. The [conditions](../04_CERTIFICATES/data/self_reading_functor_candidates.csv) still require the action on morphisms and proofs of naturality. In particular, two different choices considered separately need not both respect the same joint constraints. See `D0-SELF-READING-PRIMITIVE-MINIMALITY-001` and `D0-RAW-PRIMITIVE-MINIMALITY-001`.

The `D0-X5` extension records five hypotheses. The coordinate construction uses the pressure and energy sector P1 → P2 (`D0-FIVE-PRIMITIVE-DEPENDENCE-001`). The [joint record](../03_FORMALIZATION/D0/Extensions/X5/Synthesis.lean) checks the dimensions, counts and law names for each slot (`D0-X5-FULL-MODEL-001`). A recorded count of two surviving models still requires two actual witnesses satisfying the remaining laws. For example, the two labelled lepton assignments differ. To use this as a deletion proof one must show that each satisfies the other four requirements and that the omitted requirement distinguishes them.

The [list of extension inputs](../02_REGISTRY/frontier/extension_primitives.csv) has twenty entries including bundles. The eleven codes in `D0-TOTAL-EXTENSION-PRIMITIVES-MINIMALITY-001` are distinct. Its two empty lists were supplied by definition. In the larger [matrix](../02_REGISTRY/frontier/extension_primitive_independence_matrix.csv), `independent` records the absence of a registered edge. A proof of logical independence would have to compare admissible models or rule out all permitted constructions.

The comparison rule `D0-BRIDGE-COMPRESSION-001` (`vp_bridge_compression.py`) is stated in §05.6. The gravity criteria in §05.13 apply to the full physical derivation.

## 05.1 Role of this book

Books 00–04 and 06–09 develop the mathematical and physical proposals. Here we ask what a proof or experiment licenses the next argument to use. A change of name, chapter or score in a reporting tool changes no mathematical conclusion.

### What “admissible” means before a claim enters this chain

Fix a task and the distinctions it requires. Specify a finite record, or a family of records with maps between levels, and how an independent comparison gives its verdict. Make any precision, basis, auxiliary catalogue or calibration explicit.

The historical uniqueness argument needs a restriction on alternatives. The same bit can be read from $x$ or from the first coordinate of $(x,x)$. Both rules are internal. To obtain uniqueness, prove equivalence on the required tests, or derive an ordering that separates every admissible alternative. Even a strictly cheaper encoding matters only if the process optimizes that cost.

For a reformulation, use five steps.

1. Define the original question and the proposed finite representation.
2. Identify the inputs required to encode, test and compare states.
3. Give the quotient or approximation and bound the information it loses.
4. Prove the finite statement with explicit quantifiers and check an example that could fail.
5. Prove what transfers back to the original question. State any missing direction or uniform estimate.

### Finite versions of classical problems

A fixed-precision decision procedure can settle a finite version of a classical question. Solving the original question also requires the implication from the finite theorem to the original quantifiers. For example, $x_n=1/n>0$ at every finite stage leaves $\inf_n x_n=0$. Even complete finite-stage positivity gives no uniform positive gap. An unbuilt test remains an obligation. A successful test on selected examples carries only those examples.

## 05.2 Verification as finite measurement

Verification can return a record, a trace, a response, a quotient class, a decision between alternatives or a counterexample. State which result the test would reject.

For instance, for a finite selector on $S$ and a candidate $x_*$, a strict minimum means $x_*\in S$ and $f(x_*)<f(x)$ for every different $x\in S$. A tied score or a missing candidate invalidates this certificate. The score $f(x)=1_{x\ne x_*}$ works for any designated target. Applying it in physics requires an independent reason to use this score.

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

A finite exhaustive check can prove a finite theorem. A fit on the data used to select it is an in-sample comparison. The [Lean status tests](../03_FORMALIZATION/D0/TheoremLedger/ReleaseStatus.lean) check three core labels (`D0-LEAN-CORE-001`) and two conditional labels (`D0-LEAN-BRIDGE-001`). Check the declarations and their hypotheses separately.

## 05.5 Claim object schema

Read the [registry](../02_REGISTRY/claims.csv) alongside the cited proof. Use `git diff -- 02_REGISTRY/claims.csv` against any earlier commit to inspect changes to declared statuses and explicit assumptions. A change of status may reflect a narrower claim.

- `claim_id`, `book` and `section` locate the statement. [Aliases](../02_REGISTRY/aliases.csv) preserve historical names. Follow a canonical target only when one is supplied.
- `lean_module` and `lean_theorem` locate the formal statement. `python_cert` names a check. Verify the mathematical hypotheses even if a name resolves.
- `uses_bridge_assumptions` and `assumption_ids` name explicit dependencies. Read the statement itself for additional premises.
- `lean_status`, `release_status` and `notes` describe different aspects of the evidence. Keep the supported conclusion, limitations and contrary tests visible in the linked sources.

## 05.6 Status vocabulary

The [status model](../tools/d0_status_model.py) defines the canonical release vocabulary and its mapping to the [Lean taxonomy](../03_FORMALIZATION/D0/Traceability/StatusTaxonomy.lean).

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

The phrase `MECH-LIMIT` in older text identifies an additional limit or identification needed after a finite calculation, as in `D0-GENERATIVE-DYNAMICS-001` and `D0-MODULAR-TIME-FLAVOR-001`. It is a prose qualifier. `LEM` means lemma.

**When can a passport close?** `D0-BRIDGE-COMPRESSION-001` requires all seven conditions.

1. Freeze the internal object.
2. Identify its theorem, certificate, no-go or explicit assumption.
3. Define the translation into the external model.
4. Enforce **no reverse selection**. The comparison data cannot choose the internal construction.
5. Name the observables and conventions.
6. Supply a deterministic PASS/FAIL rule.
7. Include negative controls.

A missing mathematical step is a `PROOF-TARGET`. In this protocol `INACTIVE-BRIDGE` describes a proposed comparison with no fixed input or decision rule. It is outside the release vocabulary. The [bridge check](../04_CERTIFICATES/vp_bridge_compression.py) verifies the status mapping and documentation guards. A reviewer must still check the seven conditions. A completed passport cannot supply a core theorem.

### 05.6.1 Which questions remain open?

A finite list of questions gives no estimate of the distance to completion. Use the current registry and the consuming argument. In particular, the full gravity argument has its own ordered premises (§05.13). The following examples show how a finite result changes a question.

**Exhaustivity.** `D0.Tower.NoExtensionBoundary` excludes selecting one of several interchangeable copies by a relabelling-invariant criterion. For $p=\varphi^{-1}$, $p^3=2p-1$ expresses linear dependence, yet all powers of $p$ differ. `D0-TOWER-STOP-NOEXT-001` and `D0-P-DEGREE2-EXHAUSTION-001` still need to classify possible new roles. Equating roles with orbits, removing a cover or excluding class five needs its own map. Parity alone fails on 1 and 5 (`D0-CKM-CLASS5-PARITY-EXCLUSION-001`).

**Phase and coding.** `D0-TORAL-INTEGRAL-CONJUGACY-OWNER-001` gives $CTC^{-1}=-M_\varphi$. The minus sign precludes reading this matrix directly as transition counts. A period-three seed (`D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001`) leaves the partition unspecified (`D0-TORAL-CANONICAL-MARKOV-PARTITION-NOGO-001`, `D0-TORAL-SEED-MARKOV-MAXIMALITY-NOGO-001`). On the geometric coding side (`ASSUMP-ADLER-WEISS`), the two-sided golden SFT coding map `torusCode : TwoSidedGoldenSFT → Torus2` is compiled in Lean 4 with exact torus intertwining (`D0.Condensed.GoldenMarkovPartition`, `D0.Condensed.GoldenTorusCoding`: `torusCatMap_torusCode`, `torusCode_eq_iff`, `torusCode_interior_eq_iff`), constructive Adler–Weiss two-rectangle surjectivity (`D0.Condensed.GoldenTorusSurjectivity.torusCode_surjective`), and 2D Lebesgue boundary nullity, interior uniqueness, and Parry–Haar Markov stationarity (`D0.Condensed.TorusMeasureUniqueness`: `volume_adlerWeissBoundaryLines_eq_zero`, `torusCode_interior_unique`, `parryArea_stationary_markov`). See the [toral questions](../02_REGISTRY/frontier/toral_markov_frontier.csv).

**Time.** [`StaticToDynamicsOwner.lean`](../03_FORMALIZATION/D0/Evolution/StaticToDynamicsOwner.lean) combines $JY\ne YJ$ for particular matrices, the archive count $k$ on the $k$th Neumann term and the one-step ratio $\varphi^{-1}$ in the specified sequence. The second theorem projects two of these statements (`D0-STATIC-TO-DYNAMICS-OWNER-001`, `D0-DYNAMICS-NOT-PRIMITIVE-CERT-CLOSED-001`, `vp_static_to_dynamics_owner.py`, `vp_dynamics_not_primitive.py`). Functorial $p$-liquid sheaf descent, $\lim^1=0$ gluing over `LightProfinite.{0}` (including 4D symmetric coframe covariance towers), and uniform Lorentzian non-degeneracy limit preservation (`lorentzian_limit_det_le_neg_sq`) are compiled in `D0.Condensed.LightLiquidFunctor` and `D0.Condensed.CoframeCovarianceTower`. A physical update and clock still need identification.

**Coefficient extraction.** The polynomial in §05.0 (`vp_delta_alpha_pi0_moment.py`) does not fix the reference used in a difference (`D0-ALPHA-RESIDUE-DELTA-NORMALIZATION-NOGO-001`). The proposed $1/\log\varphi$ residue lies outside $\mathbb Q(\varphi)$ under `ASSUMP-LINDEMANN-LNPHI` (`D0-CVFT-F1`, formalized in `D0.GRClosure.R5CliffordFockDichotomy.r5_base_e_nogo`). `D0.GRClosure.R5CliffordFockDichotomy` further proves that $6=96/16$ (Hodge–CAR shell/kernel ratio), $2^4=16$ (4D Dirac kernel), and $1/5=1/\Delta(\mathbb Z[\varphi])$ (inverse different $\mathfrak D^{-1}=(1/\sqrt 5)\mathbb Z[\varphi]$) isolate the 7-dimensional internal carrier $V_7$ ($2^7=128$) as the sole remaining independent selector to reach $12288/5=2457.6$, and establishes sharp fiber-scale invariance and the $V_7$ selection no-go (`r5_residual_selection_boundary`, `golden_inverse_different_dual_basis`, `r5_v7_fiber_scale_invariance`, `r5_v7_selection_nogo`). See [alpha_dixmier_frontier.csv](../02_REGISTRY/frontier/alpha_dixmier_frontier.csv).

**Matter.** The candidate counts in `D0-FIBONACCI-ANYON-UNIQUENESS-001` and `D0-ISING-ANYON-EXCLUSION-001` compare two available branches to two or three labels. They require an injective assignment to impose an exclusion. The following distinctions in Book 04 affect the [gauge and matter questions](../02_REGISTRY/frontier/gauge_matter_frontier.csv).

| Observation | What remains to show |
|---|---|
| The role cycle exists. Triangles form one orbit (`D0-DSIGMA-CANONICAL-ROLE-ADDRESS-OWNER-001`, `D0-DSIGMA-ROLE-CYCLE-CARRIER-CANONICAL-NOGO-001`). | A different realization of roles on operators. See the [role table](../02_REGISTRY/frontier/role_operator_frontier.csv). |
| The cycle rank is 327. The five-field anomaly equations fix a nondegenerate branch after normalization and labelling (`D0-HYPERCHARGE-FLOW-LATTICE-001`, `D0-SM-HYPERCHARGE-ROW-OWNER-001`). | A map from currents to physical charges. The six-field calculation has extra freedom. |
| The finite resolvent exists (`D0-LEPTON-FINITE-GREEN-RESOLVENT-OWNER-001`). Conjugate matrices can differ in fixed coordinates (`D0-LEPTON-RAW-GRAPH-COEFFICIENT-OWNER-001`, `D0-LEPTON-PUISEUX-UNIQUENESS-OBSTRUCTION-001`). | Which invariant or labelled output supplies the coefficient? Which frames determine the CKM overlap (`D0-CKM-OVERLAP-UNDERDETERMINATION-NOGO-001`)? |
| The return modulo 44 has order 30. A commuting projector has constant conjugation orbit (`D0-HIGGS-RETURN-QUOTIENT-ACTION-OWNER-001`, `D0-HIGGS-PHASON-ORBIT-TRIVIAL-NOGO-001`, `D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001`). | A physical scalar action outside this commuting class and an instability calculation. See the [Higgs table](../02_REGISTRY/frontier/higgs_phason_frontier.csv). |

**Cosmology.** Connecting the graph changes the zero-mode count from 33 to one. The connected Laplacian has gap 20 and largest eigenvalue 33. Its finite heat average $E(u)=-\partial_u\log H(u)$ starts at $718/33$ and tends to zero. The edgeless baseline gives zero. This defines a budget for the prescribed change, with no assumed inflaton. A physical rate and evolution require a separate model.

- The spectral counts are `D0-REHEATING-HEAT-TRACE-JUMP-001` and `D0-CONNECTIVITY-SPECTRAL-GAP-SPEED-001`. The convention $c_{\rm D0}=\ell_0/\tau_0=1$ in internal units is `D0-C-LIGHTCONE-PERCOLATION-OWNER-001`.
- For the heat average see `D0-REHEATING-ENERGY-BUDGET-OWNER-001`, `D0-REHEATING-HEATTRACE-ENERGY-FUNCTIONAL-001`, `D0-INFLATIONLESS-THRESHOLD-ENERGY-OWNER-001` and `D0-REHEATING-NO-INFLATON-NOGO-001` (`vp_reheating_energy_budget_owner.py`, `vp_heat_trace_energy_functional.py`, `vp_inflationless_threshold_energy_owner.py`).
- The proposed covariance scale in $[20,33]$ and $k_*^2=20$ use the same spectrum (`D0-REHEATING-PHASON-INITIAL-DATA-OWNER-001`, `D0-PHASON-INITIAL-COVARIANCE-OWNER-001`, `D0-CMB-FIEDLER-FREEZEOUT-OWNER-001`). The tilt varies with smoothing (`D0-CMB-CANONICAL-SMOOTHING-MAXIMALITY-NOGO-001`).
- The split $1/11,10/11$ uses $\gamma=10$ (`D0-DARK-RATIO-TRANSFER-OWNER-001`, `D0-ARCHIVE-PHASON-METRIC-TRANSFER-OWNER-001`, `D0-COSMOLOGY-INTERNAL-TRANSFER-COMPOSITION-001`). With the semigroup law, $w(s)=1/[\varphi(1-e^{-s\log\varphi})]$ interpolates the positive sequence of §05.0 (`D0-PHASON-CONTINUUM-ENVELOPE-OWNER-001`). The physical magnitude remains underdetermined (`D0-PHASON-MAGNITUDE-MAXIMALITY-NOGO-001`). See the [cosmology questions](../02_REGISTRY/frontier/cosmology_frontier.csv), `vp_cosmology_closure_dependency_graph.py` and `vp_cosmology_final_no_overclaim.py`.

**Other boundaries.** The proxy $\min(a,D-a)$ peaks at the integers nearest $D/2$ (`D0-PAGE-TURNING-POINT-RANK-THEOREM-001`). The finite order obstruction does not set a dimensional value for $\hbar$ (`D0-HBAR-SYMPLECTIC-CAPACITY-MECH-LIMIT-001`, `vp_hbar_symplectic_capacity_status.py`).

### AF tower, scene anchor and refinement boundaries

The historical summaries `D0-FINAL-CORE-COMPLETION-001` and `D0-FINAL-RESEARCH-TO-CLOSURE-MAP-001` collect specific statements. Read the [first conjunction](../03_FORMALIZATION/D0/Verification/PresentCoreMaximality.lean) and [second conjunction](../03_FORMALIZATION/D0/Verification/FinalResearchClosureBoundary.lean) before invoking either. They do not quantify over every future construction.

#### AF/GNS isometry and the Dirac-tower boundary

The incidence matrix of the Fibonacci refinement has Perron root $\varphi$ (`D0-CANONICAL-RENORMALIZATION-SPECTRAL-TOWER-001`, `D0-BRATTELI-FIBONACCI-REFINEMENT-OWNER-001`, `D0-PERRON-SCALE-FLOW-OWNER-001`). Its use as a ratio of nonzero physical scales requires the source condition in Book 03 §03.21.

A trace-preserving $*$-homomorphism preserves the corresponding GNS inner product (`D0-VNEXT-AF-GNS-ISOMETRY-OWNER-001`). This does not determine Dirac scales or ensure agreement with the D0 Laplacian (`D0-VNEXT-MARTINGALE-DIRAC-OWNER-001`, `D0-VNEXT-DIRAC-LAPLACIAN-COMPATIBILITY-OWNER-001`). `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001` has an explicit all-level inclusion for the word representation in Book 02 §02.15.2. Its commutator seminorm vanishes on an initial nonscalar projection. A physical representation with a finite metric remains open. The metric comparison is `D0-VNEXT-QUANTUM-METRIC-EXTENSION-PASSPORT-001`.

#### 33-scene anchor and spectral obstruction

Removing one direction from 34 gives dimension 33. The proposed blocks $(24,8,1)$ differ from $(9,11,13)$ and the reduced multiplicities $(1,3,8,21)$ differ from $(1,2,8,10,12)$. Scaling cannot repair unequal multiplicities. See `D0.VNext.AFSceneAnchorDimensionAudit`, `AFOneDimensionalReductionClassification` and `AFD0SpectralInvariantComparison`. The proposed comparison map $\Xi_N$ still needs a construction on compatible carriers.

#### Scene-native refinement

The scene data (`D0-VNEXT2-SCENE-FINGERPRINT-OWNER-001`) allow ordinary walks and non-backtracking walks. Their depth-two counts differ by $\sum_v d_v=718$. The vertex and directed-edge spaces have dimensions 33 and 718. Choose or derive a history rule before comparing their operators (`D0-VNEXT2-SCENE-NATIVE-REFINEMENT-NOGO-001`, `D0.VNext2.SceneNativeRefinementClassification`).

**What the checks cover.** `vp_verified_closure_protocol.py` checks the [written protocol](../02_REGISTRY/frontier/verification_protocol.md) (`D0-VERIFIED-CLOSURE-PROTOCOL-001`). `vp_assumption_ledger_green.py` checks how assumptions are recorded (`D0-ASSUMPTION-LEDGER-GREEN-001`). For `D0-EXTERNAL-RESEARCH-STATUS-INFLATION-AUDIT-001`, Lean counts four entries. `vp_external_research_status_guard.py` checks the associated statuses and theorem names. `vp_five_math_stitches_no_overclaim.py`, `vp_rosetta_standard_language_guard.py` and `vp_standard_language_rewrite_integrity.py` test phrases and references. The mathematics requires separate evidence.

## 05.7 One promotion process

Start with the space and allowed operations. Establish the result, integrate it in the relevant book and record its scope in the registry. Add an external comparison if the claim concerns measurements. Reopen the affected statement when a premise fails or the evidence proves less than the stated result. Keep every part that remains valid.

## 05.8 Forbidden shortcuts

| Available result | Missing step for a stronger claim |
|---|---|
| A Poisson response or a symmetric tensor with two transverse traceless components | Derive an evolution equation, constraints, source and physical limit. |
| A gauge decomposition or anomaly cancellation | Derive the representations and action. Establish any continuum and renormalization map. |
| A rank-two scalar on a chosen doublet | Select the doublet in the full space, derive the potential and show how masses arise with one scale. |
| A seed 400, gap, pole or baryon subspace | Fix the operator and physical sector, prove stability, derive the units and identify the observable. |
| A basis overlap or coefficient row | Justify the bases, phases and coefficient rule independently of the data. |
| An agreement with observations | Check the assumptions that turn the internal result into a prediction. State how the model was chosen. |

### 05.8a Classification principle (derived-not-fitted)

A claim of necessity has to cover all alternatives it quantifies over. Classify them, prove uniqueness up to the required equivalence, or show that they agree on the observable. Optimization can give a theorem if its objective, constraints and attainment are justified. Choosing the objective to recover a desired answer leaves the physical question open.

- In **Book 01**, $p+p^2=1$ fixes the positive root $\varphi^{-1}$. The branching assumptions leading to that equation need a separate argument. The rank and nullity of $K(9,11,13)$ apply once the three sizes are given.
- In **Book 03**, a specified traversal has ten forward contributions and nine turns in each orientation. Its count is $2(10+9)=38$. A universal claim needs a reason why the process must execute this traversal.

### 05.8.R Reviewing a necessity claim

An admissible counterexample can disprove uniqueness. A gap in the argument can leave it unproved even without a counterexample. Check the class itself. A first return in a fixed grammar is a result about that grammar. When a search informed the grammar, report the search and account for selection before interpreting the agreement. See Book 00 §00.9.

### 05.8.S Testing a literature link

Check the theorem's hypotheses on both objects and exhibit the map needed for its intended use. The Fibonacci fusion matrix and the golden-mean transition matrix agree after a permutation. The common Perron root gives the same logarithmic growth rate. The toral coding still needs a geometric partition and treatment of its boundary (`D0-ADLER-WEISS-PARTITION-OWNER-001`). A numerical resemblance such as a critical exponent close to $3/8$ at one dimension warrants a separate test of variation with dimension.

### 05.8.T Correcting a contribution

Keep the sound implication and record the first failed step. The spectrum of $M$, the spectrum of $I-M$ and a proposed tick $\varphi^{-1}$ have different meanings (Book 02). For a hyperbolic toral automorphism with invariant Haar measure the entropy formula uses the sum of positive logarithms of eigenvalue moduli, which here is $\log\varphi$ (Book 09). The mean of all logarithms of moduli is zero since $|\det T|=1$.

### 05.8.U Reusing an earlier result

Find the ID or alias in the registry. Follow the proof and any correction before repeating the calculation. In `D0-GEN-MASS-001` an index is available, but $m=m_0W$ still needs $W$. Restoring the formula alone would reintroduce the input.

### 05.8.V Within-zone labels

Within-zone labels form a torsor for $S_9\times S_{11}\times S_{13}$. Treat a choice as gauge only if the operations and observables respect it (`D0-WITHINZONE-GAUGE-ORGANIZING-LEMMA-001`). In [Book 01 §01.8](BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md#018-from-eight-oriented-terminal-role-states-ω8-to-v9-and-construction-of-the-finite-incidence-graph) the block projectors are invariant. An injective phase label cannot be invariant under a flip that moves a point (`D0-M2-PHASE-LABELING-V9-SHELL-001`, `D0-M2-NO-CANONICAL-CYCLIC-LABELING-V9-001`). For an [exact response test](../04_CERTIFICATES/m2_phase_labeling_check.py), take the diagonal involution $U$ with four signs of each kind and sign $b=\pm1$ at the added point. Write $e=\mathbf 1/3$, $Q=I-ee^\top$ and $v=QUe$. Then $\|v\|^2=80/81$ but $QUQv=-(b/9)v$. The sum of the resulting scalar series is $8/9$ for $b=1$ and $10/9$ for $b=-1$. This calculation uses only the reached line. Other modes have modulus one.

### 05.8.W Extremality and its domain

[The formal statement](../03_FORMALIZATION/D0/Foundation/M1CoreSaturation.lean) in `D0-P-M1-SATURATION-001` combines four results.

1. The frame $(24,22,20)$ reaches the lower bounds 3 for equal pairs and 1 for stabilizer order. Uniqueness holds on the three listed frames. Every triple with distinct entries reaches those bounds.
2. For natural $a$, $\varphi^{a-3}<1$ exactly when $a\le2$. The associated geometric weights are summable in exactly that range (`D0-P-SUBCRIT-001`). Interpreting them as singular values needs an operator.
3. The stated multiplicities give $3^2+1+1+1=12$ in the commutant count.
4. Over $\mathbb Z/44$, the commutant of the given $T$ consists of $aI+bT$ (`D0-P-ABELIAN-001`). This leaves the sign in the symmetry-breaking potential undetermined.

These instances give no rule selecting an arbitrary physical objective. `D0-P-INVARIANT-MINIMAL-001` addresses a different minimum, the common classification by the three vertex orbits. Distinguish observables fixed individually from an algebra preserved as a set.

## 05.9 What a negative control tests

State which answers should change when a weight, support or operator changes. For example, a face weight $\theta$ kills every exact density $d_1 B$ [exactly when](../03_FORMALIZATION/D0/Topology/FiniteCochainNoAxion.lean) $d_1^\top\theta=0$. Changing one weight can break this while $d_1d_0=0$ stays true. The [tetrahedron test](../04_CERTIFICATES/vp_no_axion_finite_cochain.py) gives $b_1=0,0,1,3$ with four, three, two and no faces. Neither test excludes a physical axion (`D0-NOAXION-001`).

## 05.10 Certificate tiers

| Tier | Role | Public meaning |
|---|---|---|
| Tier 1 | canonical core certificate | safe finite theorem witness |
| Tier 2 | bridge/external comparison protocol certificate | external data or convention required |
| Tier 3 | workbench/helper certificate | development aid, not release evidence |
| Tier 4 | retired/generator/mutating script | scaffold, not public evidence |

Release evidence must be reproducible from the active import spine or a named executable check. Read the result of the check, including the domain and failure conditions.

## 05.10a Gap-label certificate discipline

Freeze the space, operator, approximants, gap and labelling map before comparison. A finite gap requires a stability argument to pass to a limit. An allowed label need not be attained. A label alone gives neither a mass nor a mixing angle.

The three claims `D0-MESON-K0-001`, `D0-CKM-K0-001` and `D0-SDE-K0-001` remain `PROOF-TARGET`. A finite profile, a rational shell rotation and a polynomial with two specified levels can be checked separately. To use them here, construct the relevant spectral projection and compute its class with the specified pairing. A Boolean flag cannot do this.

## 05.11 External-data and scheme discipline

Fix an internal object $O$, a map $B$ to the measured quantity and a discrepancy $d$. Report $d(B(O),O_{\rm obs})$ with the data version, units, uncertainties, selection procedure and number of adjustable inputs. For quantum field theory, specify the scheme, both scales, running, thresholds and matching. Freeze phase and permutation conventions before measuring the residual.

## 05.11a Risky prediction passport discipline

For an empirical claim, preserve the prediction made before testing, the data manifest and hashes, the statistic, null, systematics, controls, independent baseline and decision threshold. If the data influenced any of these choices, describe the comparison as exploratory and reserve independent data for testing.

## 05.12 Theory-improvement gate

Ask which proof can use the change. A derivation can remove an assumption. A counterexample can close a route. A corrected claim can prevent a false application. A clearer index can make an existing proof reusable. Only the first two change the mathematical argument directly.

## 05.12a Destructive NO-GO stress tests

Modify one assumption and identify the invariant that fails. For a useful example, read [NuclearShellContactSRC.lean](../03_FORMALIZATION/D0/Matter/NuclearShellContactSRC.lean) (`D0-SRC-NOGO-001`). The specified shell has contact counts $0,0,6$ for Ca-40, Ca-48 and Fe-54. The larger mass increment 8 produces the smaller contact increment. The larger neutron excess 8 belongs to the lower of the last two counts. These comparisons rule out the proposed monotone orderings. An arbitrary function of distinct masses can interpolate all three values. The calculation includes no density observable.

## 05.13 Current inherited priority gates

**General relativity.** Verify the active constructive core via `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` (32/32 PASS) and `lake build` in `03_FORMALIZATION/`. The conditional composition interface in [GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean) applies only to **one** admitted family under supplied hypotheses A–D; general closure remains `GR_closed=false`.

| What was checked | What the result covers |
|---|---|
| Old signal and payment | First-return access, the early receipt and the coherent test on the same charged process. |
| Composition on one history | All 74 variations, actual gain and norm, the direct limit, and recovery of computable regular solutions with the two specified scalars. |
| [Conditional Lean theorem](../02_REGISTRY/gr_assembly/GRFinish.lean) | Composition from its supplied hypotheses. The physical and analytic substitutions are reviewed in prose. |
| [Wave comparison](BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md#0911-curvature-with-zero-price-response) | Exact finite vacuum zeros, and the distinction between a limiting solution and zero response at every mesh. |

These checks are internal repository verifications; external peer review has not yet been performed. This is a scoped research result. It carries no automatic release of a CORE claim or experimental confirmation. The general status remains `GR_closed=false`. The original response problem and universal selection of the apparatus remain separate (see [Book 07 §07.0a](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#070a-core-to-gr-unification-from-φ-q_8-and-k91113-to-13-geometry-and-field-equations) for the Core-Carried GR Closure obligations).

**Compiled `D0.GRClosure.*` (33 modules) & `D0.Condensed.*` (27 modules: 22 Track 11–31 + 5 foundational) core spine.** The active Lean 4 formalization (60 modules total, zero `sorry`, zero custom axioms, verified alongside 32/32 core Python certificates in `04_CERTIFICATES/vp_run_all_core_tracks.py` and audited by tier in `02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md` so aggregate `670 LEAN_PROVED` counts are never misread) closes: `RNdSThermodynamicsExtremal` (4D RN exact Smarr formula $2T_HS+\Phi_+Q=M$, First Law $dM=T_HdS+\Phi_+dQ$, extremal $T_H=0$ limit, naked-singularity cosmic censorship control), `TwoLoopSMBetaInvariants` (top Yukawa Pendleton–Ross ratio $y_t^2/g_3^2=16/9$, exact one-loop QCD asymptotic freedom ODE, two-loop SM QCD no-Banks–Zaks and wrong-sign Landau-pole controls), `ReissnerNordstromDeSitterHorizons` (4D RNdS spacetime $G^\mu_\nu+\Lambda\delta^\mu_\nu=T^\mu_\nu$, $R=4\Lambda$, exact Kretschmann scalar, lukewarm horizon thermal equilibrium $T_h=T_c=H\sqrt{1-4HM}/(2\pi)$, and negative controls), `HiggsQuarticStabilityRG` (SSB Higgs potential $V''(v)=8\lambda v^2$, one-loop Higgs–top beta function zero at $(\sqrt{5}-1)/4$, stability sign dichotomy, pure-scalar Landau pole ODE, and negative controls), `DeSitterBlackHoleHorizons` (4D Schwarzschild–de Sitter Kottler spacetime $G^\mu_\nu+\Lambda\delta^\mu_\nu=0$, $R=4\Lambda$, $K=48M^2/r^6+\frac{8}{3}\Lambda^2$, Nariai extremal double root, Schwarzschild first law $T_H\,dS/dM=1$ & Smarr formula $M=2T_HS$, super-Nariai no-static-region control), `SpectralActionRenormFlow` (Chamseddine–Connes cutoff hierarchy, exact GUT coupling unification $\sin^2\theta_W=3/8$, one-loop Standard Model RG invariant and ratio $218/115$ with negative controls), `EinsteinFriedmannCosmology` (coupled dynamic 4D FLRW Einstein–Friedmann perfect-fluid cosmology $\dot\rho+3H(\rho+p)=0$, Raychaudhuri acceleration dichotomy $w<-1/3$, exact radiation/matter power-law eras, and negative controls), `SpectralActionGaugeCurvature` (Gilkey–Vassilevich curvature invariants on $S^4_r$, Chern–Gauss–Bonnet $\chi(S^4_r)=2$, $a_4(S^4_r)=\frac{11}{360}\cdot 32\pi^2\chi(S^4_r)=88\pi^2/45$, Yang–Mills $+\frac{1}{12}F^2$ term, and unique $D=4$ conformal scale invariance), `EinsteinMaxwellCoupling` (coupled inhomogeneous 4D Reissner–Nordström Einstein–Maxwell electrovacuum $G^\mu_\nu=T^\mu_\nu$, 4D Maxwell tracelessness $T^\mu_\mu=0$, radial covariant conservation $\nabla^\mu T_{\mu r}=0$, $R=0$, Kretschmann curvature $K=(48(Mr-Q^2)^2+8Q^4)/r^8>0$, and negative controls forcing $\kappa=1$), `CurvedSpectralActionA4` (5th-order Euler–Maclaurin Peano bound, exact scale-invariant $a_4(S^4_r)=\frac{88\pi^2}{45}$, almost-commutative product expansion $a_4(S^4_r \times F_{16})=16\,a_4(S^4_r)-a_2(S^4_r)\,\mathrm{Tr}(D_F^2)+\frac{1}{2}a_0(S^4_r)\,\mathrm{Tr}(D_F^4)$, and Chamseddine–Connes Mexican-hat Higgs potential dichotomy), `InhomogeneousLorentzianBianchi` (spatially inhomogeneous static spherically symmetric 4D Lorentzian radial Bianchi/TOV identity, exact 4D Schwarzschild vacuum $G^\mu_\nu=0$ with Kretschmann curvature $K=48M^2/r^6>0$, and inhomogeneous negative control forcing $c=-1/2$), `CurvedSpectralAction` (almost-commutative $S^4_r \times F_{16}$ Dirac Seeley–DeWitt expansion $a_0^{\mathrm{tot}}=64\,\mathrm{Vol}(S^4_r)$, $a_2^{\mathrm{tot}}=16\,a_2(S^4_r)-a_0(S^4_r)\,\mathrm{Tr}(D_F^2)$, Chamseddine–Connes spectral action decomposition, and flat-limit Higgs-vs-gravity separation), `TypedBridgeInterfaces` (formal audit of the 7 legacy `D0/Bridge/*` stubs + 7 genuinely typed analytic Class-A bridge interfaces instantiated from Tracks 11–20 with sharp negative controls), `GRFinishWiring` (concrete `GRFinish.Reading`-compatible `Finset` combinatorial wiring `wiredCompactCurved4D_realization` and off-shell negative control), `CoreFamily`, `RealizationPrototype`, `Curved4DRealization`, `CompactCoframeInfSup`, `CompactCurvedFamily` (stage-varying 4D Brinkmann coframe family over compact `[0, √2−1]`), `NonlinearCurved4DGR` (nonlinear 4D curved Kantorovich + RAW-216 closure and multi-chart Lorentzian atlas gluing), `CliffordSpinLorentz` (exact `SL(2,ℂ) → SO⁺(1,3)` 2-to-1 double cover and 4×4 `Cl(1,3)` Dirac–Clifford algebra), `M1RealizationBoundary` (explicit independence/counterexample proof that M1 does not force `𝕋²`, `GL₂(ℤ)`, or `|det|=1`), `M1InvolutiveReturn`, `NonlinearMeshLift`, `RAW216StencilThreshold`, `Q8EYMBianchi`, `Cech0GlobalContinuation`, `GlobalSynthesis`, `R5CliffordFockDichotomy`, `HeatTraceWeylAsymptotics` (4D torus heat-trace factorization, 16-state CAR zero-mode persistence vs. 0 negative control, unique $D=4$ Weyl scaling, and constructive `HeatTraceWeylAssumptions` instantiation), `ConnesSpectralTripleTorus` (4D chirality grading $\gamma_5$, exact first-order condition $[[D,a],b]=0$ on 4D differential algebra `DiffAlg4`, Frobenius regularity bound, constructive `D0.Bridge.ConnesReconstruction` witness, and second-order negative control), `CurvedLorentzianBianchi` (curved 4D Lorentzian FLRW metric/Christoffel/Ricci/Einstein geometry via Mathlib `deriv`, de Sitter witness $R=12H^2>0$, exact differential Bianchi $\nabla^\mu G_{\mu\nu}=0$, and bounce negative control forcing $c=-1/2$), `SeeleyDeWittCurvature` (round 4-sphere $S^4_r$ Dirac heat trace via 3rd-order Euler–Maclaurin Peano bounds, exact non-zero Einstein–Hilbert coefficient $a_2(S^4_r)=-\frac{32\pi^2}{3}r^2=-\frac{1}{3}R\,\mathrm{Vol}\ne 0$, and flat-limit negative control $-4/r^2\to 0$), plus `SolidPhi`, `CondensedPhiVacuum`, `OperatorNaturality`, `ProfiniteSupport`, `ProjectiveSystem`, `LightVerificationSheaf`, `ColumnFiniteSolidTower`, `LightSolidLiquidBridge`, `MittagLefflerCovariance`, `LightLiquidFunctor`, `CoframeCovarianceTower`, `GoldenMarkovPartition`, `GoldenTorusCoding`, `GoldenTorusSurjectivity`, `TorusMeasureUniqueness`, `TorusSpectralPropinquity` (quantitative 4D torus Hausdorff reach `≤ π/L`, Rieffel Lip-norm Leibniz bound, and stage-to-stage Cauchy convergence), `GoldenRGFlow` (multiplicative semigroup uniqueness and sharp periodic-aliasing no-go for smooth β-functions), `FiberSpectralPropinquity` (noncommutative 16-state CAR fiber $C(\mathbb{T}^4, M_{16}(\mathbb{C}))$ composite Rieffel Lip-norm Leibniz bound, exact kernel characterization, 4D grid approximation `≤ L_NC π/L`, and non-abelian negative control), `LatremoliereBridgePropinquity` (Latrémolière `QuantumBridge`, curved/deformed 16-state CAR fiber bundle `CurvedFiberBundle`, stage-to-continuum & Cauchy bridge bounds along $L_k=10^k$, and degenerate-metric blow-up negative control), `CondensedLiquidCompleteness` (Clausen–Scholze $p$-liquid metric `pLiquidDist_triangle`, Cauchy completeness `pLiquid_cauchy_converges`, golden-decay affine transfer Banach fixed point, and $p>1$/harmonic negative controls), `CondensedQuantumPropinquity` (finite-stage state spaces `StageStateSpace L`, Monge–Kantorovich diameter bound, non-vacuous `RieffelLeibnizAndKernel`/`LatremoliereBridgeMetric`, constructive inhabitation of `D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget`, uniform `LightProfinite.{0}` condensed curved-fiber propinquity, and unbounded-distortion negative control), `CondensedLorentzianDescent` (direct `LightProfinite.{0}` uniform Lorentzian determinant floor, unique continuous $O(1,3)$-invariant `[EffectiveEpi π]` metric descent, uniform condensed GR Neumann inf-sup & `CoreFamily` closure, and non-surjective/singular-fiber negative controls), and `CondensedEinsteinBianchi` ($p$-liquid 4D symmetric tensor completeness `PLiquidSym4 p` preserving Lorentzian signature, golden-transfer Banach fixed-point uniqueness, `CondensedKottlerFamily T` 4D Einstein–Bianchi equations with automatic uniform Nariai staticity margin, and super-Nariai/wrong-coefficient negative controls), `CondensedSpectralActionGravity` (exact Jacobi determinant/volume/inverse variation, variational 4D Einstein–Hilbert stationarity $\iff G + \Lambda g = \kappa T_{\mathrm{mat}}$, `[EffectiveEpi π]` variational descent, Chamseddine–Connes spectral-action coupling, and de Sitter/off-shell negative controls), `CondensedLorentzianCausalWave` (4D TT spin-2 gravitational waves, exact local energy conservation, dominant energy condition, finite-speed causal domain of dependence, `LightProfinite.{0}` uniform causal light cone, $p$-liquid TT gauge completeness, and Euclidean-Laplace/superluminal negative controls), `CondensedADMHamiltonianGR` (exact 3+1 ADM 4×4 metric/Schur-complement inverse/determinant $\det g=-N^2\det\gamma$, Lichnerowicz–York $\phi^{-12}$ conformal scaling, Bianchi I / Kasner vacuum Hamiltonian constraint & anisotropy, `LightProfinite.{0}` uniform lapse/volume floor, `[EffectiveEpi π]` ADM constraint descent, and zero-lapse/isotropic negative controls), and `CondensedGeodesicRaychaudhuri` (exact Raychaudhuri focusing, Penrose–Hawking finite-time focal-point / geodesic-incompleteness bound $T<d/(-\theta_0)$, Hawking null area concavity, 4D Schwarzschild traceless Weyl tidal tensor, `LightProfinite.{0}` uniform focal-time ceiling & `[EffectiveEpi π]` descent, $p$-liquid energy-condition preservation, and de Sitter/vorticity negative controls). Flipping `GR_closed=true` still requires discharging the continuum smooth-Lorentzian PDE limit (`ASSUMP-SMOOTH-INTERPOLATION`, `ASSUMP-CONNES-RECONSTRUCTION`) and physical apparatus identification.

Keep the two failure tests at hand. Continuity of discrete names misses a genuine one-step comparison. Agreement of central prices misses how the price changes. An earlier exact solution family uses its own configured source.

**Other reusable results.** Begin with the proposition in the linked module. The names below locate the point where additional physical assumptions enter.

| Module or check | Result for the stated inputs | What to check on reuse |
|---|---|---|
| [BornQuadraticOrigin](../03_FORMALIZATION/D0/Core/BornQuadraticOrigin.lean) and `D0.Core.BornFiniteEffects` | A quadratic form satisfies the parallelogram identity. Quarter-turn invariance and unit calibration reduce it to norm square. Finite normalization and compatible readouts are unique under the specified hypotheses. | Where is the quadratic model derived for this detector? |
| `D0.Matter.Book04FullSupportSelectors`, `Book04CoefficientOrigin` (`TARGET-FIT-ONLY`, excluded from `Theorem Owners`) | Indicator scores $1_{d\ne d_*}$ and hardcoded rational tables fix only their pre-supplied targets. | Open derivation problem: derive the support, physical score, and coefficients from the operator (§05.32). |
| [CKMBasisOrigin](../03_FORMALIZATION/D0/Matter/CKMBasisOrigin.lean) (`TARGET-FIT-ONLY`, excluded from `Theorem Owners`), `vp_generation_selector_origin.py` | Hand-supplied strict basis scores fix a permutation matrix. | Open derivation problem: derive physical quark bases, phase, and scale (§05.32). |
| `D0.Matter.BaryonS3Symmetrizer` | Symmetrizing 27 ordered triples on three labels leaves ten sorted representatives. | Distinguish this carrier from the spaces of dimensions 40 and 56 and the poles of a compression. |
| [MesonDefectTransferOrigin](../03_FORMALIZATION/D0/Matter/MesonDefectTransferOrigin.lean) | A masked sum of positive edge and generation lifts is positive. With edge-only support, same-edge diagonal splitting requires a surviving edge and unequal flavour diagonals. | Derive the operator, window, spectral interpretation and scale. |
| [HiggsScalarProjectorConstructive](../03_FORMALIZATION/D0/Matter/HiggsScalarProjectorConstructive.lean), [HiggsYukawaBlock](../03_FORMALIZATION/D0/Claims/HiggsYukawaBlock.lean) | On a single doublet, the nonzero idempotent commuting with $X,Z$ is $I_2$. Additional copies allow other projectors. | Derive the multiplicity, physical profile and Yukawa entries. |
| `D0.Dynamics.ToralAutomorphism`, `GaloisConjugateBalance` and `DarkSectorCoarseGrain` | The prescribed matrix gives signed Lucas traces and a determinant balance. | Which time law and observable justify an average or a conjugation? |
| [FiniteSpin2WaveOperator](../03_FORMALIZATION/D0/Geometry/FiniteSpin2WaveOperator.lean) and `vp_finite_spin2_wave_operator_concrete.py` | $\Pi$ projects onto the specified transverse traceless pair. $W=\Pi L\Pi$ uses a supplied $L$. | Give the dynamics, source and constraints. Positivity needs a hypothesis on $L$. |
| `D0.Gauge.SMGaugeDecomposition` | Anomaly sums cancel for the given generation. | Derive the representations, action and matching. |
| `D0.Bridge.TickGaugeLorentz` and `D0.Cosmology.SurveyReproducibilitySplit` | The cone and survey comparisons have stated input conventions. | Keep the speed convention and internal prediction fixed during comparison. |

## 05.14 Sector verification protocols

For foundations, give the finite test, the allowed operations and the maps between levels. For action, specify variables, the cost, the boundary and each independent variation. For matter, follow the sequence from support to selector, operator, spectrum, units and observation. For electroweak comparisons, distinguish depth from pole mass and specify loop corrections.

For CKM, test one simultaneous permutation on the full set of generation columns (`Equiv.Perm`). Choosing a different best column in each row may use one column twice. For gravity, §05.13 controls the inference from the finite model. For a survey, §05.20 controls the statistical comparison.

## 05.15 Falsification matrix

| Claim type | Failure mode |
|---|---|
| foundational algebra | contradiction in finite/profinite construction |
| condensed admissibility | uses a morphism outside halt/readout constraints |
| support spectrum | independent recomputation gives a different invariant |
| action operator | gate/scene functional is not stationary or not single-section compatible |
| Born/readout theorem | response is not positive, finite, quotient-stable or phase-consistent |
| selector theorem | another admissible support element satisfies the same score obligations |
| coefficient transfer | coefficient row changes without changing the declared origin |
| CKM bridge | matrix convention is chosen after comparison, a row-only permutation witness is used, or the comparison does not read the frozen matrix |
| baryon S3 carrier | a 3-dimensional vertex invariant is used as the decuplet instead of the 27-dimensional triple carrier |
| meson transfer algebra | edge-space and generation-space operators are added without a common tensor/lift carrier |
| Higgs/scalar | scalar terms are promoted without constructive rank-2 scalar-projector closure |
| spin-2 | scalar/vector/longitudinal modes couple as physical spin-2 under conserved stress |
| SM action | action term appears without finite ledger owner |
| cosmology external comparison protocol | data manifest, hashes, baseline or parameter-count ledger are missing |
| external bridge | scheme dictionary is incomplete or contains hidden repair parameters |

A concrete transverse traceless calculation should test all ten basis tensors of $\mathrm{Sym}(4)$, the trace direction and the stated gauge directions. To infer a stress coupling, verify the stress hypotheses as well.

### 05.15.0 What would a failed check refute?

A contradiction refutes the conjunction of premises used to derive a prediction. To identify the failing link, separate the mathematical claim, its realization and the measurement model. Even a formula with no adjustable constants can fail because its application is wrong. A failed implementation should first be checked against the definition and an independent evaluation.

The historical proposal used $\varepsilon^2=\varphi^{-16}\approx4.531\times10^{-4}$ for several comparisons. Specify whether the discrepancy is absolute or relative. This number alone supplies no statistical significance level. Use a declared statistical test where measurement uncertainty matters.

### 05.15.0.1 Proposed physical tests

A fourth generation would test a model that proves an exhaustive correspondence between zones and generations. A decay observation tests a specified lifetime or stability law. A time variation of $\alpha$ tests a fixed prediction for a measured coupling under identified conditions. Counts of zones, stability of an abstract node and a dimensionless algebraic number require these respective physical identifications before such conclusions follow.

### 05.15.0.2 The verification lattice `S_L` and the choice `L = 129`

$S_L$ is a periodic cubic lattice of side $L$ used to approximate a heat trace. The historical plateau diagnostic compares medians of $d_{\rm space}(t)$ on windows in $[1,3000]$ scored by $-\mathrm{MAD}-|\mathrm{median}-3|+0.02\log(\mathrm{length})$. With reference size 321 it reports differences around $3.92\times10^{-3}$ at 101 and at most about $10^{-12}$ at 129. Reproducing those numbers needs the time grid, candidate windows, full size sweep and tie rule. Comparing two sizes cannot prove the least passing integer or an error bound against the infinite lattice. Treat 129 as a computation budget.

### 05.15.0.3 Interpreting the historical test IDs

These are questions for the relevant calculation, without an implied numerical verdict.

| ID | Comparison | Scope of a discrepancy |
|---|---|---|
| F-spec | Exact rank 3 and nullity $30=8+10+12$ for the adjacency of $K(9,11,13)$ | Check the matrix, field and proof. Over the rationals the quotient determinant is $2\cdot9\cdot11\cdot13\ne0$. |
| F-alpha | Check $0<\lvert\Delta_\alpha\rvert<\varepsilon^2$ in §05.0 | This tests an inequality between two formulas. Comparison with a measured coupling needs a separate map. |
| F-mu, F-p | Relative error in the frozen mass ratios of Book 04 | Check the coefficients, translation, data and tolerance. |
| F-nu | A neutrino mass window from $\Delta_\alpha^2$ and a separate [IceCube damping test](../05_EXPERIMENTS/IceCube/README_DATA_REQUIREMENTS.md) (`D0-ICECUBE-001`) | Distinguish a mass sum from an effective mass. Fix the incident spectrum and exposure independently. A free spectrum can cancel damping in every bin. |
| B-z | Acceleration onset from $q(z)=0$ | Check the redshift map and the assumed cosmological dynamics. |
| B-tau_n | Neutron lifetime against bottle and beam determinations | Specify both experimental definitions and the predicted quantity. |

### 05.15.0.4 Constructive selection

A nonempty finite set with decidable membership and a fixed effective order admits a least-element algorithm. Include its inputs and work. A bound on the cost of this algorithm requires a bound on the search. An abstract existence theorem, including one using choice, may be used in a mathematical proof. An implementation still needs a realizable selection rule at the required precision. This distinction is sufficient for the verification question.

### 05.15.1 PDG Strict Passport Protocol

`D0.Geometry.TorusCore13GeometryOrigin` and `vp_torus_core13_geometry_origin.py` give the radius identities under the specified normalization. `vp_core13_shell_geometry_passport.py` and `vp_pdg_strict_passport.py` address external alignment. Check the dataset, holdout and multiple-testing rules. A shell match cannot choose radii, matrix conventions or the time operator. The optional `lucas_trace_layer_diagnostic` has the same restriction.

## 05.16 Reproducibility requirements

Record the revision, environment, input hashes, exact command and output together with the result. Use the [registered runner](../tools/run_registered_certs.py) for callable certificates. Check the individual status, including missing data, modules, manual steps or stale evidence. In a release, the book, registry, executable and data must describe the same test.

## 05.17 ABCD and capacity proof-cell rule

For the proposed chain $D_2\to ABCD\to\Omega_8\to V_9\to(V_9,V_{11},V_{13})$, identify the finite space, morphism or operator at each arrow, any compatibility with projections and the positive response or invariant quotient. Check which choices change the answer. Distinguish capacity, the set of realizable records and an actual readout. A capacity count alone supplies no action.

## 05.18 Bridge proof-cell rule

State how the internal object is sent to the target. Specify retained tests, the coupling or forgetting operation, the metric for the residual and any uniqueness or stationarity hypothesis. Test both the transfer and a case where it would fail. For a finite grid, explain any extension between nodes. For a limiting argument give uniform bounds in the required norm.

## 05.19 Gauge, matter and anomaly release rule

Specify the decomposition, non-mixing conditions, compact and chiral factors, abelian charges, representations, Ward or incidence identity and anomaly sums. Then specify which terms enter the action and what additional assumptions give a smooth effective description. Each is a separate claim.

## 05.20 Empirical cosmology and survey rule

Fix the internal prediction and observable map before applying §05.11. Include the survey selection, covariance, likelihood command, parameter counts, baseline and rejection thresholds. A saved likelihood value is insufficient for a replay. A change of root, window, $H_0$, $\Omega_m$ or $r_d$ after inspecting the residual defines a different comparison.

### 05.20.2 Status boundary

A reproducible comparison can test an application. Its data and thresholds remain part of the comparison. Preserve a failed prediction when adding a revised model.

## 05.21 Lepton magnetic-moment and precision bridge rule

For a precision residual, fix the finite operator, trace convention, units, reference calculation, error correlations and negative controls. Report the uncertainty of the difference.

## 05.22 Transition theorem promotion rule

A continuum claim needs a sequence of finite models, maps to a common space, the mode of convergence and the required estimates. State whether the argument provides a limit of solutions, approximations to every solution, or both.

## 05.23 What BOOK_05 proves

This book gives rules for interpreting evidence. The sector proofs establish the mathematical statements under their own assumptions. A compliance check can find a missing link, but it cannot supply that link.

## 05.24 Editorial rule for this book

Keep the current scope beside each claim. Use the registry for status and Git history for earlier formulations.

## 05.25 Standard-language and external-runner compression

Pair a local name with its mathematical object on first use. For an external comparison, give a reproducible path from the inputs to the reported statistic.

## 05.26 Trace-heat-capacity and empirical no-go summary

A rank bound, a heat moment and a trace count address different quantities. Derive a saturation law and a conversion to physical area before using a coefficient such as $1/4$. A spin-only comparison, an adjustable lensing kernel or a retuned survey window cannot establish the source required in §05.13.

## 05.27 CVFT operator admissibility

Let $P$ be an orthogonal projection on a finite Hilbert space, $Q=I-P$, and $U$ an isometry on $\operatorname{ran}P$. Write $D=QUP$ and $U_{\rm eff}=PUP$. Then

$$
F=PU^\dagger QUP=D^\dagger D=P-U_{\rm eff}^\dagger U_{\rm eff},
\qquad 0\le F\le P,\qquad \ker F=\ker D .
$$

Indeed $\langle v,Fv\rangle=\|Dv\|^2$. Hence $\operatorname{rank}F=\operatorname{rank}D$. If $\operatorname{im}D\subseteq B$, this gives an upper bound $\dim B$. Even $Q\ne0$ permits $F=0$, for instance with $U=I$.

In the finite partition function $Z=\operatorname{Tr}(e^{-\beta\Delta(V)})/\det(I-zF(V))$, the branch at zero satisfies

$$
-\log\det(I-zF)=\sum_{k\ge1}\frac{z^k}{k}\operatorname{Tr}(F^k),\qquad |z|\rho(F)<1.
$$

State the finite variation in $V$ before interpreting a derivative as pressure. The spectrum of $F$ is real and nonnegative. Complex poles can be sought in a compression or a specified Schur complement. For baryon examples, fix the spin and flavour projection and check the poles before introducing physical names (Book 04).

## 05.28 Closure classes

Historical labels for scalar projectors, Yukawa transfer, meson transfer and spin-flavour spaces denote the corresponding finite statements in §05.13. Use §05.6 for release status. Converting a rank bound to an area law requires both saturation and physical normalization. In particular a nonzero channel alone does not imply thermality.

## 05.29 Informational mechanics and seam closure classes

For the complementary channel the positive operator $QU^\dagger PUQ=(PUQ)^\dagger(PUQ)$ measures the reverse transfer. The forward and reverse channels, a clock-sector ratio, a continuous interpolation and a macroscopic emission law require separate arguments. Identify the retained and discarded data and derive the dynamics before interpreting either channel as a horizon.

## 05.30 Four ways to reject a gravity interpretation

Use the unchanged studies and programs with the [joint tests](../05_EXPERIMENTS/CausalIntervals/README.md). The first program can run its own examples, list directions or read supplied intervals. A successful run verifies the calculation on those inputs. Scientific acceptance uses the assembly.

| Proposed inference | Keep fixed | Decisive control |
|---|---|---|
| A final answer was available earlier | Holder and deadline | Release the old mask after the deadline. Late recovery is exact while the early conditional laws coincide. |
| A count identifies a four-dimensional order | Interior events and strict comparison | Ten equal chains approach the right pair fraction and the wrong triple fraction. Even all counts miss an unknown conformal registration density. |
| The metric determines the scalar motion | Metric, kinetic tensor and central first derivatives | A circle and a straight trajectory give the same source and different accelerations. |
| All local checks have fixed the energy | Mixed fluxes, relative scalar balance and every loop-origin density | The expanding solution with $C=15/16$ fails the temporal and both scalar comparisons on both sides. |

**Check what survives the first reading.** For [two questions on one output](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#can-the-first-return-be-left-unread) compare the reference receipt and the complete later delivery. With a perfect answer about the origin, a command discrepancy of mass $r$ forces an error at least $p^2r$ in one of the two rates. Measuring the origin first and then testing for a discrepancy can give false positives on the reference alone at rate $2p^3r$. This procedure is causal. It fails the required comparison whenever $r>0$. The finite discrepancy check also tests a reader that always denies discrepancies while the question moves to progressively rarer new words. Fix the old question before refining the record.

A finite accuracy claim needs an error bound. In [the two payment tests](BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md#how-precisely-must-the-two-probabilities-be-known), the rarest name sets the scale for the second test. A large extra charge there can escape a tolerance held fixed as the record grows.

For each proposed repair, state the earliest measurement that distinguishes the two cases. Include failures and the full price of any additional reader. Record the raw orientation and normalization before comparing numerical values. [Book 07](BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#0754-what-one-causal-interval-can-measure) can now reserve the rest direction for a check when a separate triple statistic supplies the trace. Correlated errors between these measurements still need a joint bound.

## 05.31 Working benchmark status ledger (relocated from Book 00 §00.10)

The table below preserves the eight proposed physical benchmark readouts formerly placed in Book 00 §00.10, separated from the universal entry contract and tagged with their current verification status. The input column describes the proposed protocol only; it does not certify independence, observational agreement, or full pipeline replay.

| Object | D0 status | Readout/observable-transfer role | External comparison role | Used as input? | Current audit status |
|---|---|---:|---|---|---|
| electron full cycle | section dictionary | `Λ_act=38 m_e c^2` | SI unit section | yes, section only | `CALIBRATION` (external unit convention map) |
| neutron lifetime | proposed single-section transfer | `877.8706191589381 s` | bottle/beam lifetime | no | `OPEN BRIDGE` / working hypothesis |
| `M_Z` | bare EW radial readout | `91180.882562 MeV` | pole/RG dressing | no | `OPEN BRIDGE` / working hypothesis |
| `M_W` | bare EW ratio readout | `80359.420522 MeV` | pole/RG dressing | no | `OPEN BRIDGE` / working hypothesis |
| `m_μ/m_e` | lepton generation readout | `206.769987111730` | PDG mass comparison | no | `OPEN BRIDGE` / working hypothesis |
| scalar amplitude | survey comparison protocol | `2.0553825512209827×10^-9` | CLASS/CAMB likelihood | no | `OPEN BRIDGE` / working hypothesis |
| Newton coupling | Planck-shadow bridge | `G_N^{D0}` | CODATA stress test | no | `FALSIFIED-BRIDGE` (`-28.46σ` offset in Book 07 §07.7) |
| Born probabilities | calibrated quadratic response | finite trace ratio | QM/QFT comparison | no | `CORE-FORMALIZED` (finite frame) / `OPEN` (physical detector) |

## 05.32 Unified stiffness and selector open-problems ledger

> **[UNPROVED ANSATZ / WORKING HYPOTHESIS]:** Every entry below is an open research problem rather than a proved derivation. None of these exponents or target-fit encodings may be cited as `CORE-FORMALIZED` or as a `Theorem Owner`.

### A. Open stiffness exponents (`STIFFNESS-PROOF-CELL-MISSING`)

Tracked from [Book 02 §02.4.4](BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md):

| Quantity | Candidate exponent / expression | Status | Missing derivation obligation |
|---|---|---:|---|
| Gravity length-depth | `99 = |V_9| · |V_11|` | `STIFFNESS-PROOF-CELL-MISSING` | Derive from the finite geometry / causal-interval operator rather than combinatorial product counting. |
| Weak-unlock depth | `19 = 2γ − 1` (`γ = (|V|−Rank)/Rank = 10`) | `STIFFNESS-PROOF-CELL-MISSING` | Derive the depth-19 threshold from the charged-current / beta-decay operator. |
| Action section count | `38 = 2(2γ − 1)` | `STIFFNESS-PROOF-CELL-MISSING` | Derive the 38-step charged full cycle dynamically without taking it as a calibration ansatz. |
| Electroweak radial depth | `35 = |V| + Rank − 1 = 33 + 3 − 1` | `STIFFNESS-PROOF-CELL-MISSING` | Derive why the weak scale sits at radial depth 35 instead of another graph invariant. |
| EM residual exponent | `5/8 + δ_0/384` (`384 = Ω_8 · ABCD · dim(g_light)`) | `STIFFNESS-PROOF-CELL-MISSING` | Derive the fine-structure residual term from an explicit gauge-sector operator trace. |

### B. Excluded Book 04 selector encodings (`TARGET-FIT-ONLY` / `ENCODING-STUB`)

The four Lean modules below remain in the build for import compatibility (`FinalBridgeIndex.lean`), but are excluded from `Theorem Owners` and `Proof Spine`:

| Module | What it actually proves | Why excluded from Proof Spine |
|---|---|---|
| `D0.Matter.Book04ConcreteSelectors` | Minimality of a target under hand-supplied scores $(0,1,1)$ / $(1,0,1)$ | Score values are external inputs, not derived from dynamics. |
| `D0.Matter.Book04FullSupportSelectors` | Minimality of $1_{d \ne d_*}$ on `Fin (2d_* + 1)` | Indicator score encodes the target $d_*$ directly. |
| `D0.Matter.Book04CoefficientOrigin` | Uniqueness of a hardcoded rational table under scores $(0,1,2)$ | Rational lepton coefficients $r_g$ are literal external data. |
| `D0.Matter.CKMBasisOrigin` | Uniqueness of a permutation matrix at fixed bases and scores $(0,1,2)$ / $(1,0,2)$ | Physical quark bases and mixing angles are not derived. |

### C. Gravity `INTERFACE-STUB` modules (excluded from unconditional GR closure)

| Module | What it proves | Why it does not flip `GR_closed=true` |
|---|---|---|
| `D0.Gravity.MacroEinsteinInterface` | Conditional interface wrapper for macroscopic Einstein tensor matching | Takes continuum metric & stress-tensor identification as hypotheses. |
| `D0.Geometry.FiniteSpin2Dynamics` | Finite-rank spin-2 algebraic mode decomposition | Does not construct the continuum hyperbolic wave-operator limit. |
| `D0.Gravity.CriticalCollapseDSS` | Discrete self-similarity ratio algebra | Does not solve the nonlinear Einstein evolution PDE. |

### D. Seven Class-A analytic bridge obligations (`ASSUMPTIONS_STRATIFICATION.md`)

Full stratification of all 31 registered assumptions (Class M=8 / Class A=7 / Class P=16) lives in [ASSUMPTIONS_STRATIFICATION.md](../02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md) (audited by `vp_assumptions_stratification_audit.py`), alongside the 27-entry core open-targets classification in [OPEN_PROOF_TARGETS_AUDIT.md](../02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md). The 7 Class-A analytic bridges are: `ASSUMP-ADLER-WEISS` (golden coding, surjectivity, 2D Lebesgue boundary nullity, interior uniqueness & Parry–Haar stationarity compiled in `GoldenTorusCoding`/`GoldenTorusSurjectivity`/`TorusMeasureUniqueness`), `ASSUMP-CONNES-RECONSTRUCTION` (4D chirality grading, exact first-order condition $[[D,a],b]=0$, regularity bound & constructive `ConnesReconstruction` witness compiled in `ConnesSpectralTripleTorus`; curved-manifold Connes reconstruction open), `ASSUMP-DIXMIER-TRACE`, `ASSUMP-HEAT-TRACE-WEYL` (4D torus + 16-state CAR heat-trace factorization, unique $D=4$ Weyl scaling & constructive `HeatTraceWeylAssumptions` witness compiled in `HeatTraceWeylAsymptotics`, plus exact curved round 4-sphere $S^4_r$ Dirac Seeley–DeWitt $a_2(S^4_r)=-\frac{32\pi^2}{3}r^2\ne 0$ in `SeeleyDeWittCurvature`; general inhomogeneous curved-manifold Seeley–DeWitt expansion open), `ASSUMP-SMOOTH-INTERPOLATION`, `ASSUMP-SMOOTH-COVARIANCE` (4D symmetric coframe covariance tower `lim¹=0`, `p`-liquid gluing & uniform Lorentzian non-degeneracy limit `lorentzian_limit_det_le_neg_sq` compiled in `CoframeCovarianceTower`; continuum manifold limit open), and `ASSUMP-LINDEMANN-LNPHI`.
