# External Literature Bridge Roadmap (2022–2026) for D0 Open Proof Targets

- **Date**: `2027-01-01`
- **Epistemic Status**: `GR_closed=false` (`0/16` externally accepted obligations in `02_REGISTRY/gr_assembly/VIEW.md`). This document is a **research and engineering integration blueprint**; citing external theorems does not discharge any D0 obligation until formalized, connected to D0's hypotheses, and externally accepted.
- **Companion Certificate**: `04_CERTIFICATES/vp_external_literature_bridges.py` (Track 55 in `04_CERTIFICATES/vp_run_all_core_tracks.py`).
- **Scope**: Maps verified 2022–2026 results in Regge/FEEC discrete GR, Lorentzian Gromov–Hausdorff geometry, noncommutative spectral propinquity & Lorentzian Dirac operators, condensed/light-profinite/liquid/solid mathematics (and Mathlib4), and quantum reference frames / 1-loop spectral action onto D0's open proof targets (`02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md`, `02_REGISTRY/gr_assembly/VIEW.md`, and `05_EXPERIMENTS/newton_g_anomaly_audit.md`).

---

## 1. Gap-to-Literature Matrix

| D0 Open Target / Obligation | Primary D0 Modules | Most Actionable External Literature (2022–2026) | What It Supplies | What Remains Open |
|---|---|---|---|---|
| **A. General 4D curved discrete-to-continuum GR (`Limits`, `RAW-216` PDE residual)** | `D0.GRClosure.Lattice74ToEinsteinCoreFamily`, `D0.GRClosure.RAW216ConcreteClosureBridge` | Gawlik–Neunteufel (`arXiv:2310.18802`), Gopalakrishnan–Neunteufel–Schöberl–Wardetzky (`arXiv:2311.01603`), Gawlik–McKee (`arXiv:2410.15579`, `arXiv:2510.25027`), Berchenko-Kogan–Gawlik (`arXiv:2505.17243`), Gao–Wang–Garcia de Andrade–Wang (`arXiv:2612.51094`) | $O(h^{r+1})$ $H^{-2}(\Omega)$ convergence of distributional Riemann/Ricci/Einstein tensors in $N \ge 3$ (including 4D) for degree-$r \ge 1$ Regge metrics via homotopy $\tilde g(t)=(1-t)g+tg_h$; intrinsic FEEC Sobolev/trace inequalities; moving-frame weak Cartan equations | Extending Riemannian $H^{-2}$ Regge FEEC convergence theorems to general **Lorentzian** 4D metrics with D0's endogenous `74 → 42` lattice weights |
| **B. Lorentzian causal-diamond continuum limit & fixed-volume Einstein emergence** | `D0.Condensed.CausalIntervalAndGeodesicCurvatureClosure`, `05_EXPERIMENTS/CausalIntervals/` | Mondino–Sämann (`arXiv:2504.10380`), Cavalletti–Mondino (`arXiv:2204.13330`, `arXiv:2401.03949`), Ketterer–Metsch–Ohanyan–Zanardini (`arXiv:2612.06249`), Che–Gieger–Sämann (`arXiv:2607.21423`), Wang (`arXiv:1904.01034`), Jacobson (`arXiv:1505.04753`), Benincasa–Dowker (`arXiv:1001.2725`) | Pointed Lorentzian Gromov–Hausdorff (pLGH) pre-compactness via finite $\varepsilon$-nets of causal diamonds $J(p_i,q_i)$ (Theorems 6.2, 7.6, 8.9, 10.4, 10.10); timelike Ricci curvature bounds via optimal transport; fixed-volume area variation $\delta A\|_V \propto -(G_{00}+\lambda g_{00})$ | Proving that D0's finite verification poset / golden clock satisfies uniform chronological doubling and timelike $\mathrm{TCD}_p(K,4)$ bounds |
| **C. Lorentzian Spin-Dirac $a_2(x)$ without Wick rotation & curved 4D spectral propinquity** | `D0.Condensed.CurvedCoframePropinquity`, `D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt`, `D0.Condensed.EinsteinSpectralClosureAndScalars` | Dang–Vasy–Wrochna (`arXiv:2412.12714`), Dang–Wrochna (`arXiv:2012.00712`), Sadat Kyaee (`arXiv:2610.05528`), Bär–Strohmaier (`arXiv:2012.01364`), Martinetti (`arXiv:2603.03216`), Farsi–Latrémolière (`arXiv:2504.11715`), Latrémolière (`arXiv:2607.01681`, `arXiv:2112.11000`), Gaudillot-Estrada–van Suijlekom (`arXiv:2310.14733`), Bhatt–Guin–Sharma (`arXiv:2610.01132`), van Suijlekom (`arXiv:2005.08544`) | Lorentzian Dirac square $P = -\not{D}^2$ recovers local scalar curvature $R_g$ ($a_2(x)$) directly from spectral zeta poles of $P - i\varepsilon$ without Wick rotation; spectral propinquity continuity along analytic Riemannian metric paths and for spectral truncations of compact metric groups / quantum tori | **Open in external literature**: no published theorem proves $\Lambda_{\mathrm{spec}} \to 0$ from finite matrix algebras to a general curved 4D spin manifold |
| **D. Condensed / Light-Profinite / Liquid / Solid foundations & Mathlib4 alignment** | `D0.Condensed.M1CondensedGRBridge`, `D0.Condensed.OperationalWorkFromTwoTickPrice`, `D0.Condensed.SectionResidual` | Clausen–Scholze (`arXiv:2605.11731`, `arXiv:2605.03655`), Rodríguez Camargo (`arXiv:2603.03012`), Qaisar–Taroyan (`arXiv:2511.23180`), Schefers (`arXiv:2310.05272`), Wärn (`arXiv:2409.12835`), Aoki (`arXiv:2409.01462`), Asgeirsson–Brasca–Kuhn–Nuccio–Topaz (`arXiv:2407.12840`), Asgeirsson (`arXiv:2410.17847`, `arXiv:2309.07252`) | Explicit 3-step construction of $\mathcal{M}_p(S)$ and nuclearity in $\mathrm{Liq}_p(\mathbb{C})$; `LightProfinite` / `LightCondAb` / `Solid` architecture; entire liquid functional calculus; Mathlib4 `LightProfinite` & `LightCondensed` API | **Caution (Wärn Thm 7)**: $\mathbb{Z}[\mathbb{N}_\infty]$ is internally projective in $\mathrm{Ab}(\mathrm{LCond})$ (with countable choice) but **not** in slice $\mathrm{Ab}(\mathrm{LCond}/\mathbb{N}_\infty)$. **Gap**: no condensed $C^*$-algebra / condensed spectral triple theory exists on arXiv yet; `Solid`/`Liquid`/`\mathcal{M}_p(S)` are not yet in stable Mathlib4 |
| **E. Operational clocks / QRFs & Newton $G$ anomaly ($-28.46\sigma$)** | `D0.Foundation.PhysicalExchangeNecessity`, `D0.Foundation.GoldenClockHarmonics`, `05_EXPERIMENTS/newton_g_anomaly_audit.md` | Mattei–Castro-Ruiz (`arXiv:2512.11407`), Chen–Giacomini (`arXiv:2606.09344`), van Nuland–van Suijlekom (`arXiv:2107.08485`, `arXiv:2209.10094`), Antonov (`arXiv:2603.14081`), Codello–Percacci–Rahmede (`arXiv:0805.2909`) | Operational quantum limits on spacetime quantum reference frame (STQRF) clocks/rods and linearized quantum gravity X-QRFs; 1-loop spectral action quantization for inner/gauge fluctuations | 1-loop spectral action (`van Nuland–van Suijlekom`) covers gauge/inner fluctuations, not gravitational $a_2$/$G$ running. D0's $-6.396 \times 10^{-4}$ ($-28.46\sigma$) deficit vs. CODATA 2022 remains an **unexplained empirical tension** (`\Delta G/G` is order $\alpha/(4\pi) = 5.807 \times 10^{-4}$, ratio `1.1014`, not derived from D0) |

---

## 2. Detailed Integration Tracks

### Track A: Higher-Order 4D Regge / FEEC Convergence (`Limits` & `RAW-216`)

1. **Key External Results**:
   - **Gawlik & Neunteufel (2023), `arXiv:2310.18802`**: Proves (Theorem 4.1) $O(h^{r+1})$ convergence in $H^{-2}(\Omega)$ of the distributional Einstein tensor for degree-$r$ ($r \ge 1$) Regge metrics in dimension $N \ge 3$ (including 4D) via the evolving-metric homotopy $\tilde g(t) = (1-t)g + t g_h$.
   - **Gopalakrishnan, Neunteufel, Schöberl & Wardetzky (2023, v4 Oct 2026), `arXiv:2311.01603`**: Proves (Theorem 5.2, Corollary 5.3) $O(h^{k+1})$ $H^{-2}$ convergence of full distributional Riemann, Ricci, and Einstein tensors for polynomial degree $k \ge 1$ in $N \ge 3$, and proves why piecewise-constant ($k=0$) Regge metrics fail to converge in general.
   - **Gawlik & McKee (`arXiv:2410.15579`, `arXiv:2510.25027`) & Berchenko-Kogan & Gawlik (`arXiv:2505.17243`)**: Supply intrinsic FEEC Sobolev/trace/inverse inequalities, moving-frame weak Cartan equations, and double-form complexes with algebraic/differential Bianchi identities.
   - **Gao, Wang, Garcia de Andrade & Wang (`arXiv:2612.51094`)**: Demonstrates in 4D Lorentzian $R^2$ Regge calculus that nodal curvature lifting avoids the spurious divergence of naive hinge squaring.

2. **Direct Bridge to D0**:
   - D0's `RAW216ConcreteClosureBridge.lean` already discovered the finite-difference analogue of the $k=0$ vs. $k \ge 1$ threshold: under $h^{-6}$ amplification, $r=3$ fails with exact nonzero defect $36 \neq 0$ on $x^7$, whereas $r=4$ cancels $x^7$ identically and leaves $-576 h^2 \to 0$ on $x^9$.
   - Moving-frame weak Cartan equations (`arXiv:2510.25027`) align directly with D0's coframe-first formulation (`74 → 32 + 42` elimination in `Lattice74ToEinsteinCoreFamily.lean`).
   - **Actionable Next Step**: Generalize `RAW216ConcreteClosureBridge` from 1D polynomial stencils + spherical Kottler to a 4D simplicial Regge/Cartan weak residual in $H^{-2}$, importing the homotopy error identity $\tilde g(t) = (1-t)g + t g_h$ while tracking the Lorentzian signature constraint explicitly.

---

### Track B: Lorentzian Gromov–Hausdorff Convergence & Fixed-Volume Causal Diamonds

1. **Key External Results**:
   - **Mondino & Sämann (2025), `arXiv:2504.10380`**: Establishes pointed Lorentzian Gromov–Hausdorff (pLGH) convergence and pre-compactness (Theorems 6.2, 7.6, 8.9, 10.4, 10.10) using finite $\varepsilon$-nets of causal diamonds $J(p_i, q_i)$, providing a rigorous Hauptvermutung framework for discrete causal sets.
   - **Cavalletti & Mondino (`arXiv:2204.13330`, `arXiv:2401.03949`) & Ketterer, Metsch, Ohanyan & Zanardini (`arXiv:2612.06249`)**: Formulate synthetic timelike Ricci and sectional curvature bounds ($\mathrm{TCD}_p(K, N)$) via Lorentzian optimal transport; **Che, Gieger & Sämann (`arXiv:2607.21423`)** establish chronological diamond doubling conditions.
   - **Jacobson (`arXiv:1505.04753`) & Wang (`arXiv:1904.01034`)**: Show that fixed-volume area variation of a small 4D causal diamond yields $\delta A|_V = -\frac{\Omega_2 \ell^4}{60}(G_{00} + \lambda g_{00}) = -\frac{\pi \ell^4}{15}(G_{00} + \lambda g_{00})$, linking causal-diamond volume/area defects directly to the Einstein tensor.

2. **Direct Bridge to D0**:
   - D0's `CausalIntervalAndGeodesicCurvatureClosure.lean` and `05_EXPERIMENTS/CausalIntervals/` already detect the $15/16$ missing energy error on finite causal intervals.
   - Embedding D0's finite verified event poset into Mondino–Sämann's pLGH metric-measure framework replaces ad-hoc continuum limits with an explicit finite-$\varepsilon$-net pre-compactness criterion: once chronological doubling and uniform time-separation distortion are proved for D0's refined causal diamonds, a Lorentzian continuum limit exists by pre-compactness.

---

### Track C: Lorentzian Spin-Dirac $a_2(x)$ (No Wick Rotation) & Spectral Propinquity

1. **Key External Results**:
   - **Dang, Vasy & Wrochna (2024), `arXiv:2412.12714`** (building on **Dang & Wrochna, `arXiv:2012.00712`**, *JEMS* 2025, and extended by **Sadat Kyaee, `arXiv:2610.05528`**): Proves that for the Lorentzian Dirac square $P = -\not{D}^2$ on perturbations of Minkowski space, the residue of the spectral zeta density of $P - i\varepsilon$ recovers the local scalar curvature $R_g$ ($a_2(x)$) **without Wick rotation**.
   - **Bär & Strohmaier (`arXiv:2012.01364`) & Martinetti (`arXiv:2603.03216`)**: Provide Lorentzian local index theory and Krein-space real structures for the twisted Standard Model.
   - **Farsi & Latrémolière (`arXiv:2504.11715`) & Latrémolière (`arXiv:2607.01681`, `arXiv:2112.11000`)**: Prove continuity of spectral propinquity along analytic paths of Riemannian metrics and fuzzy-torus approximations of quantum tori.
   - **Gaudillot-Estrada & van Suijlekom (`arXiv:2310.14733`) & Bhatt, Guin & Sharma (`arXiv:2610.01132`)**: Prove Gromov–Hausdorff / spectral-truncation convergence for compact metric groups and noncommutative tori (building on **van Suijlekom, `arXiv:2005.08544`**).

2. **Direct Bridge to D0 & Explicit Open-Literature Boundary**:
   - D0's `CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean` proves the algebraic 256-term Lichnerowicz identity $D_e^2 = \nabla^*\nabla + \tfrac{1}{4}R$ and the Seeley–DeWitt coefficient $a_2(x) = -\tfrac{1}{3} R \det e$, currently matched to the Euclidean $S^4_r$ infinite series. `arXiv:2412.12714` gives the exact Lorentzian analytic continuation ($P - i\varepsilon$) that removes the Wick-rotation gap on asymptotically Minkowski perturbations.
   - **Honest Gap**: Neither Latrémolière nor van Suijlekom yet has a theorem proving $\Lambda_{\mathrm{spec}} \to 0$ from finite matrix algebras to a general curved 4D Lorentzian (or even Riemannian) spin manifold. D0 must keep this explicitly marked as an open analytic bridge rather than claiming it is closed by citation.

---

### Track D: Condensed / Light-Profinite / Liquid / Solid Math & Mathlib4 Alignment

1. **Key External Results**:
   - **Clausen & Scholze (`arXiv:2605.11731`, `arXiv:2605.03655`)**: Establish $p$-liquid vector spaces ($0 < p \le 1$), the $q$-convex exhaustion criterion for quasi-separated modules, and unique measure extension $\tilde f : \mathcal{M}_{<p}(S) \to V$.
   - **Rodríguez Camargo (`arXiv:2603.03012`)**: Develops solid geometry directly over `LightProfinite` and `LightCondAb` (`Solid ⊂ CondAb_light`) with 6-functor descent.
   - **Qaisar & Taroyan (`arXiv:2511.23180`)**: Gives the explicit 3-step construction of $\mathcal{M}_p(S)$ (finite $\ell^p$-ball colimit $\to$ profinite projective limit $\to$ $\operatorname{colim}_{q<p} \mathcal{M}_q(S)$) and nuclearity in $\mathrm{Liq}_p(\mathbb{C})$.
   - **Schefers (`arXiv:2310.05272`)**: Constructs entire liquid holomorphic functional calculus $\mathcal{O}(\mathbb{C}) \to \mathrm{End}(V)$ via measure extension.
   - **Wärn (`arXiv:2409.12835`)**: Proves $\mathbb{Z}[\mathbb{N}_\infty]$ is internally projective in $\mathrm{Ab}(\mathrm{LCond})$ (using countable choice) but **fails** to be internally projective in the slice category $\mathrm{Ab}(\mathrm{LCond}/\mathbb{N}_\infty)$ (Theorem 7).
   - **Aoki (`arXiv:2409.01462`)**: Connects real Banach algebras $A \mapsto (S \mapsto C(S,A))$ to solidification ($K^{\mathrm{cn}}(A)^\blacksquare \simeq K^{\mathrm{top}}(A)$).
   - **Asgeirsson et al. (`arXiv:2407.12840`, `arXiv:2410.17847`, `arXiv:2309.07252`)**: Formalize `LightProfinite`, `LightCondensed`, `ofSheafLightProfinite`, `NatUnionInfty`, discrete condensed modules, and Nöbeling's theorem in Lean 4 / Mathlib4.

2. **Direct Bridge to D0 & Architectural Guardrails**:
   - **Mathlib4 Alignment**: D0's `M1CondensedGRBridge.lean` and `OperationalWorkFromTwoTickPrice.lean` should align their light-profinite execution spaces with Mathlib4's `LightProfinite` and `LightCondensed` API (`ofSheafLightProfinite`, `EffectiveEpi`).
   - **Critical Warning from Wärn (`arXiv:2409.12835` Thm 7)**: Any D0 proof step that lifts surjections over a **parameterized** family indexed by $\mathbb{N}_\infty$ (i.e., in the slice $\mathrm{Ab}(\mathrm{LCond}/\mathbb{N}_\infty)$) **cannot** assume internal projectivity of $\mathbb{Z}[\mathbb{N}_\infty]$ automatically; it must supply an explicit uniform section / bounded lift (which D0's `OperationalWorkFromTwoTickPrice.lean` already enforces via `bounded_lift`!).
   - **Honest Gap**: No full theory of condensed $C^*$-algebras or condensed spectral triples exists in the literature yet, and `Solid`/`Liquid`/`\mathcal{M}_p(S)` are not yet in stable Mathlib4.

---

### Track E: Operational Clocks (STQRF / X-QRF) & Newton's Constant $G$ Anomaly

1. **Key External Results**:
   - **Mattei & Castro-Ruiz (`arXiv:2512.11407`)**: Establishes operational quantum limits on spacetime quantum reference frame (STQRF) clocks and rods.
   - **Chen & Giacomini (`arXiv:2606.09344`)**: Extends quantum reference frames (X-QRFs) to linearized quantum gravity.
   - **van Nuland & van Suijlekom (`arXiv:2107.08485`, `arXiv:2209.10094`)**: Computes 1-loop quantization of the spectral action for gauge/inner fluctuations (explicitly not gravitational $a_2$/$G$ renormalization).
   - **Antonov (`arXiv:2603.14081`) & Codello–Percacci–Rahmede (`arXiv:0805.2909`)**: Provide asymptotic-safety / functional-RG reference scales for gravitational coupling running.

2. **Direct Bridge to D0**:
   - D0's two-pass operational clock (`GoldenClockHarmonics.lean`, `PhysicalExchangeNecessity.lean`) can be directly benchmarked against STQRF/X-QRF precision bounds (`arXiv:2512.11407`, `arXiv:2606.09344`) to test whether D0's finite-bit exchange budget reproduces the gravitational back-reaction floor on clock resolution.
   - For the **$-28.46\sigma$ Newton $G$ anomaly** (`05_EXPERIMENTS/newton_g_anomaly_audit.md`: $G^{\mathrm{D0}} = 6.67003131 \times 10^{-11}$ vs. CODATA 2022 $6.67430(15) \times 10^{-11}$, $\Delta G / G = -6.39571 \times 10^{-4}$ vs. $\alpha/(4\pi) = 5.80705 \times 10^{-4}$, ratio `1.1014`): external 1-loop spectral-action papers do **not** resolve this discrepancy, because `van Nuland–van Suijlekom` renormalize inner/gauge fluctuations only. The anomaly remains an open empirical falsification pressure on the fixed-depth proposal in Book 07 §07.7.

---

## 3. Compiled Lean 4.30 Bridge Modules (0 `sorry`, 0 custom `axiom`, 0 `native_decide`)

All three target Lean 4.30 bridge modules are implemented, registered in `02_REGISTRY/formal_support.csv`, and compiled via `lake --dir=03_FORMALIZATION build` (verified clean on `#print axioms` with strictly `[propext, Classical.choice, Quot.sound]`):

1. **`D0.GRClosure.ReggeHomotopyBridge`** ([ReggeHomotopyBridge.lean](../../03_FORMALIZATION/D0/GRClosure/ReggeHomotopyBridge.lean), Track A):
   - Formalizes the affine evolving-metric homotopy $\tilde g(t) = (1 - t) g + t g_h$ (`reggeHomotopy`), proves strict Lorentzian signature preservation $\det \tilde g(t) < 0$ for all $t \in [0, 1]$ on admissible small degree-$r$ perturbations (`reggeHomotopy_preserves_lorentz_det`), proves the exact mesh-halving ratio $(1/2)^{r+1} \le 1/4$ for $r \ge 1$ (`regge_halving_ratio_le_quarter`), and proves `regge_homotopy_discharges_coreFamily_work` feeding $(1 + L_{\max})|\mathrm{err}_n| \to 0$ into `CoreFamily.Work` with an explicit `h_lorentz_extension` hypothesis.
2. **`D0.Condensed.CausalDiamondNetBridge`** ([CausalDiamondNetBridge.lean](../../03_FORMALIZATION/D0/Condensed/CausalDiamondNetBridge.lean), Track B):
   - Formalizes finite $\varepsilon$-nets of causal diamonds (`CausalDiamondNet`), proves quantitative $3\varepsilon$ reverse-triangle defect control and exact limit preservation (`causal_diamond_net_limit_preserves_reverse_triangle`), and proves the exact 4D Jacobson–Wang fixed-volume area variation coefficient $-\frac{4\pi}{4(4^2-1)} = -\frac{\pi}{15}$ (`jacobson_area_coeff_exact`), strict negativity for positive energy (`fixed_volume_area_deficit_neg_of_pos_energy`), and the entanglement-equilibrium equivalence $\delta S_{\mathrm{EE}} + \delta S_{\mathrm{mat}} = 0 \iff G_{00} + \Lambda g_{00} = 8\pi G_N T_{00}$ (`entanglement_equilibrium_iff_einstein_00`).
3. **`D0.Condensed.LiquidMeasureContraction`** ([LiquidMeasureContraction.lean](../../03_FORMALIZATION/D0/Condensed/LiquidMeasureContraction.lean), Tracks C & D):
   - Proves exact finite quotient pushforward contraction $\|\pi_* \mu\|_{\ell^p}^p \le \|\mu\|_{\ell^p}^p$ for all $0 < p \le 1$ and all finite maps $\pi : \mathrm{Fin}\,n \to \mathrm{Fin}\,m$ (`lpMeasureWeight_pushforward_le`), bridges Dang–Vasy–Wrochna's Lorentzian Dirac-square $P = -\not{D}^2$ local spectral-zeta residue directly to `localSpinDiracA2Density` (`lorentzian_dirac_zeta_residue_matches_local_a2`), and proves Wärn's slice-projectivity guardrail (`warn_slice_unbounded_lift_obstruction`) showing why D0's explicit uniform `bounded_lift` hypothesis is necessary.

---

## 4. Verification & Reproducibility

Run the companion exact finite certificates and repository validation suite from the repository root:

```sh
python3 -B -W error 04_CERTIFICATES/vp_external_literature_bridges.py
python3 -B -W error 04_CERTIFICATES/vp_cutting_edge_2026_bridges.py
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py
python3 -B tools/validate_repo.py
python3 -B tools/check_status_board.py
python3 -B tools/gr_assembly.py check
```

---

## 5. Cutting-Edge 2025–2026 Breakthrough Modules (Round 2 Integration)

Companion exact certificate: `04_CERTIFICATES/vp_cutting_edge_2026_bridges.py` (`CutEdge26` in `04_CERTIFICATES/vp_run_all_core_tracks.py`). Epistemic boundary remains unchanged (`GR_closed=false`, `0/16` externally accepted obligations).

1. **`D0.Condensed.LightSolidMModules`** ([LightSolidMModules.lean](../../03_FORMALIZATION/D0/Condensed/LightSolidMModules.lean)) — *Condensed Mathematics & Functional Analysis* (`arXiv:2607.10721v1`, `arXiv:2609.28433v1`, `arXiv:2605.03658v1`):
   - Constructs the exact ring `ColumnFiniteIntMat` ($M$, column-finite $\mathbb{N} \times \mathbb{N}$ integer matrices) with verified associativity, identity, and distributivity (`mul_assoc`, `one_mul`, `mul_one`, `left_distrib`, `right_distrib`), the right $M$-module action on $\prod_{\mathbb{N}} \mathbb{Z}$ (`solidRightAct_one`, `solidRightAct_mul`), the left $M$-module action on $\bigoplus_{\mathbb{N}} \mathbb{Z}$ (`finSuppLeftAct`), exact duality adjointness (`solid_pairing_adjoint`), and column-$\ell^1$-contractive unit-ball preservation (`solidRightAct_preserves_linf_ball`, `isColL1Contractive_mul`) matching $\mathsf{Ban}_{\mathbb{C}}^{\le 1}$ / dualisable condensed $C^*$-modules.
2. **`D0.Geometry.NoncommutativeDiracPropinquity`** ([NoncommutativeDiracPropinquity.lean](../../03_FORMALIZATION/D0/Geometry/NoncommutativeDiracPropinquity.lean), Parts 4–6) — *Spectral Propinquity Beyond Equicontinuity* (`arXiv:2607.01681v3`, `arXiv:2610.05952v1`):
   - Proves the volume-independent $\ell^2$ operator-norm bound `dirac4D_comm_mulScalar_l2_opNorm_bound` ($\|[D_4, M_a]\psi\|_{\ell^2}^2 \le 256 G^2 \|\psi\|_{\ell^2}^2$), the matrix twisted commutator Leibniz identity and unitary-twist multiplicative law (`matTwistedComm_leibniz_identity`, `unitaryTwist_mul`), and the hyperbolic Anosov Fibonacci $\mathrm{SL}(2,\mathbb{Z})$ matrix theorem (`anosovFibMat_det_and_trace`, `anosov_fibonacci_adapted_weight_compensates`) showing how adapted weights compensate exponential growth beyond equicontinuity.
3. **`D0.Condensed.LorentzianGromovSyntheticEinstein`** ([LorentzianGromovSyntheticEinstein.lean](../../03_FORMALIZATION/D0/Condensed/LorentzianGromovSyntheticEinstein.lean)) — *Lorentzian Gromov Reconstruction & Synthetic Ricci Pinning* (`arXiv:2506.10852v1`, `arXiv:2507.06836`, Christiansen 2024 warning on Lorentzian Regge mesh instability):
   - Formalizes the operational causet quotient `CausetQuot τ` proving exact Point Distinction (`tauQuot_point_distinction`, `arXiv:2506.10852v1` Lemma 2.9) and preservation of Lorentzian time-separation axioms (`tauQuot_preserves_lorentzian_axioms`), two-sided midpoint entropic convexity pinning Ricci (`synthetic_entropic_bounds_pin_ricci`), 4D Einstein–$\Lambda$ forcing (`synthetic_ricci_pinning_forces_4d_einstein_lambda`), and Bakry–Émery reduction (`bakryEmeryRic_eq_pure_iff`).
4. **`D0.Condensed.FiniteClockTypeIIAndCausalAction`** ([FiniteClockTypeIIAndCausalAction.lean](../../03_FORMALIZATION/D0/Condensed/FiniteClockTypeIIAndCausalAction.lean)) — *Finite Clocks → Type $\mathrm{II}_1$ Algebras & Causal Action Variational Principle* (`arXiv:2612.31257v1`, `arXiv:2601.07910v1`, `arXiv:2607.13871v1`, `arXiv:2610.05528`):
   - Proves Type $\mathrm{II}_1$ normalized tracial state laws (`tracialState_one`, `tracialState_mul_comm`, `tracialState_pos_and_faithful`), stage-invariant AFD block-diagonal doubling (`tracialState_afdDouble_invariant`), Simmons $4^M$-level clock scaling (`simmons_clock_gap_and_max_energy`), analytic `HasDerivAt` first variation of symmetric pairwise causal action (`hasDerivAt_causalAction`), exact fixed-volume Euler–Lagrange stationarity iff constant potential (`causalAction_stationary_iff_const_potential`), and causal convexity no-return locality (`causallyConvex_no_return`).

---

## 6. Strategic Priority Order & Modularization Blueprint (2026–2027)

### Risk Re-Ranking Across the 4 Theoretical Bottlenecks
1. **Priority 1 — Synthetic Lorentzian Bypass of Regge Instability (Track B → Primary GR Route)**:
   - **Critical Risk on Track A**: Snorre Christiansen (*IMA J. Numer. Anal.*, 2024) warns that Minkowski-signature Regge calculus on general 4D simplicial spacetime meshes is likely fundamentally unstable because hyperbolic PDEs resist arbitrary simplicial discretizations. Keep `ReggeHomotopyBridge.lean`'s `h_lorentz_extension` explicitly flagged as high-risk / restricted rather than blocking GR closure on it.
   - **Primary Bypass**: Couple `VerificationCore` directly to the point-distinction causal-set quotient (`arXiv:2506.10852v1`, already seeded in `LorentzianGromovSyntheticEinstein.lean`), tie `KLEarlyReceiptRigidity` / `Cost - Info` to entropic $\mathrm{TCD}_p(K,4)$ convexity (`arXiv:2507.06836`, `arXiv:2612.06249`), and benchmark against `arXiv:2607.26672` (*Relational Quantum Causal Processes*, July 2026) on the shared barrier of jointly fixing $D=4$, the Einstein phase, and the nonlinear continuum from one autonomous dynamics.
2. **Priority 2 — Twisted CAR Spectral Propinquity & $\mathrm{SL}(2,\mathbb{Z})$ Finite-Mode Criterion (Track C)**:
   - Replace the volume-divergent Frobenius norm in `D0.Geometry.NoncommutativeDiracPropinquity` with an operator-norm twisted commutator $[D_L, A]_\sigma = D_L A - \sigma(A) D_L$ on a doubled CAR lattice (`arXiv:2607.01681v3`) and bind convergence of `D0.Phi` / `GoldenClockHarmonics` to Latrémolière's finite-mode criterion for hyperbolic $\mathrm{SL}(2,\mathbb{Z})$ crossed products (`arXiv:2610.05952v1`).
3. **Priority 3 — Operational Causal Convexity & Hadamard Parametrix Locality (Track C)**:
   - Formally connect D0's operational ban on hidden signal return (`FiniteClockTypeIIAndCausalAction.causallyConvex_no_return`) to the causal-convexity no-return condition that makes Hadamard parametrix localization work in Lorentzian signature (`arXiv:2610.05528`), rather than importing $a_2(x)$ purely as an external formula.

### Lean Modularization Targets (Run Under `lake --dir=03_FORMALIZATION build D0.Spine`)
- **Single-command spine build**: `lake --dir=03_FORMALIZATION build D0.Spine` (`03_FORMALIZATION/D0/Spine.lean`).
- **Decompose oversized modules (>1,000 lines)** once verified with `lake`:
  1. `ReggeHomotopyBridge.lean` → split universal 4×4 `HasDerivAt` Einstein–Hilbert variation (`EinsteinHilbertVariationFin4.lean`) out of the simplicial Regge homotopy file.
  2. `D0/Geometry/NoncommutativeDiracPropinquity.lean` vs `D0/Condensed/NoncommutativeDiracPropinquity.lean` → separate twisted CAR operator-norm & finite-mode $\mathrm{SL}(2,\mathbb{Z})$ lemmas from the legacy Track-39 $M_2(\mathbb{R})$ tunnel file.
  3. `CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean` → isolate algebraic Lichnerowicz identities from analytic $a_2(x)$ and causal-convexity Hadamard parametrix locality.

