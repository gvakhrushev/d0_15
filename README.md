# D0 — Finite Verification Theory

**[Scientific status · `GR_closed=false`](02_REGISTRY/STATUS_BOARD.md)** · **[Core Paper](00_CORE_PAPER/D0_CORE_PAPER.md)** · **[Lean Depth Audit](02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md)** · **[Assumptions Stratification](02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md)** · **[Open Proof Targets](02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md)**

Two independent verifiers inside one system check the same distinction without a hidden external catalogue (**M1**). D0 studies what finite algebraic, combinatorial, condensed, and geometric structures are forced by repeatable verification, and where additional structural or analytic hypotheses are strictly required.

---

## 15-Minute Referee Quickstart (English-Only, Zero-Dependency Core)

An external reviewer does **not** need to read 10 books, 889 claim IDs, or any external Python packages (`sympy`, etc.) to audit the defensible mathematical core. Everything in the core path is self-contained in English, compiles in Lean 4.30.0 with `0 sorry` and `0 custom axioms`, and runs on the pure Python 3 standard library:

```bash
# 1. Read the self-contained core synthesis (English, ~150 lines)
cat 00_CORE_PAPER/D0_CORE_PAPER.md

# 2. Run all 32 core Python certificates (pure Python 3 stdlib — no venv/sympy needed)
python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py

# 3. Compile all 55 Track 1–31 constructive Lean 4 modules (+ 5 foundational D0.Condensed.* = 60 total; 0 errors, 0 warnings, 0 sorry)
cd 03_FORMALIZATION
lake build \
  D0.GRClosure.CoreFamily D0.GRClosure.M1InvolutiveReturn \
  D0.GRClosure.Q8EYMBianchi D0.GRClosure.Cech0GlobalContinuation \
  D0.GRClosure.NonlinearMeshLift D0.GRClosure.RAW216StencilThreshold \
  D0.GRClosure.GlobalSynthesis D0.GRClosure.RealizationPrototype \
  D0.GRClosure.Curved4DRealization D0.GRClosure.CompactCoframeInfSup \
  D0.GRClosure.CompactCurvedFamily D0.GRClosure.NonlinearCurved4DGR \
  D0.GRClosure.CliffordSpinLorentz D0.GRClosure.M1RealizationBoundary \
  D0.GRClosure.R5CliffordFockDichotomy D0.GRClosure.HeatTraceWeylAsymptotics \
  D0.GRClosure.ConnesSpectralTripleTorus D0.GRClosure.CurvedLorentzianBianchi \
  D0.GRClosure.SeeleyDeWittCurvature D0.GRClosure.TypedBridgeInterfaces \
  D0.GRClosure.GRFinishWiring D0.GRClosure.InhomogeneousLorentzianBianchi \
  D0.GRClosure.CurvedSpectralAction D0.GRClosure.EinsteinMaxwellCoupling \
  D0.GRClosure.CurvedSpectralActionA4 D0.GRClosure.EinsteinFriedmannCosmology \
  D0.GRClosure.SpectralActionGaugeCurvature \
  D0.GRClosure.DeSitterBlackHoleHorizons D0.GRClosure.SpectralActionRenormFlow \
  D0.GRClosure.ReissnerNordstromDeSitterHorizons D0.GRClosure.HiggsQuarticStabilityRG \
  D0.GRClosure.RNdSThermodynamicsExtremal D0.GRClosure.TwoLoopSMBetaInvariants \
  D0.Condensed.LightVerificationSheaf D0.Condensed.ColumnFiniteSolidTower \
  D0.Condensed.LightSolidLiquidBridge D0.Condensed.MittagLefflerCovariance \
  D0.Condensed.GoldenMarkovPartition D0.Condensed.LightLiquidFunctor \
  D0.Condensed.GoldenTorusCoding D0.Condensed.CoframeCovarianceTower \
  D0.Condensed.GoldenTorusSurjectivity D0.Condensed.TorusMeasureUniqueness \
  D0.Condensed.TorusSpectralPropinquity D0.Condensed.GoldenRGFlow \
  D0.Condensed.FiberSpectralPropinquity D0.Condensed.LatremoliereBridgePropinquity \
  D0.Condensed.CondensedLiquidCompleteness D0.Condensed.CondensedQuantumPropinquity \
  D0.Condensed.CondensedLorentzianDescent D0.Condensed.CondensedEinsteinBianchi \
  D0.Condensed.CondensedSpectralActionGravity D0.Condensed.CondensedLorentzianCausalWave \
  D0.Condensed.CondensedADMHamiltonianGR D0.Condensed.CondensedGeodesicRaychaudhuri

# 4. Run repository integrity checks
cd ..
python3 -B tools/validate_repo.py
python3 -B tools/check_status_board.py
```

---

## Honest Scope & Explicit Boundaries

1. **Formalization depth (do not over-read `670 LEAN_PROVED`):** The aggregate `claims.csv` count (`670 LEAN_PROVED`) mixes deep constructive proofs with tiny inequalities, conditional interface wrappers (`02_REGISTRY/gr_assembly/GRFinish.lean`), and frozen empirical wrappers (`D0/Matter/PMNSSeamTopology.lean`). See the machine-checked breakdown in [`02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md`](02_REGISTRY/LEAN_DEPTH_CLASSIFICATION.md) (`vp_lean_depth_audit.py`). The defensible mathematical core for external review is the **60-module constructive core spine** (`33 D0.GRClosure.*` + `27 D0.Condensed.*` [22 Track 11–31 + 5 pre-Track-11 foundational], 0 `sorry`, 0 custom axioms).
2. **M1 independence boundary (`D0.GRClosure.M1RealizationBoundary`):** M1 + involutive return ($V^2 = I$) does **not** logically force a smooth 2-torus $\mathbb{T}^2$, linearity in $\mathrm{GL}_2(\mathbb{Z})$, area preservation $|\det| = 1$, or fixed-point sterility $\#\mathrm{Fix}_1 = 1$. `M1RealizationBoundary.lean` proves this directly by explicit finite dissipative, linear contractive ($\det = 1/4$), and identity counterexamples; restricting to $(\mathbb{T}^2, \mathrm{GL}_2(\mathbb{Z}), |\det|=1)$ is an explicit model-selection postulate.
3. **Continuum GR status (`GR_closed=false`):** While Tracks 1–31 formalize curved 4D `CoreFamily` realizations (including concrete `GRFinish.Reading`-compatible `Finset` combinatorial wiring in `GRFinishWiring.lean`), 7 genuinely typed analytic Class-A bridge interfaces replacing legacy `Prop`-only stubs (`TypedBridgeInterfaces.lean`), analytical Neumann inf-sup bounds, nonlinear Kantorovich + RAW-216 closure, multi-chart Lorentzian atlas gluing, $\mathrm{Cl}(1,3)$ / $\mathrm{SL}(2,\mathbb{C})\xrightarrow{2:1}\mathrm{SO}^+(1,3)$, curved 4D FLRW and spatially inhomogeneous static spherically symmetric differential Bianchi / TOV identities ($\nabla^\mu G_{\mu\nu}=0$) with coupled dynamic 4D Einstein–Friedmann perfect-fluid cosmology ($\dot\rho+3H(\rho+p)=0$, Raychaudhuri acceleration dichotomy $w<-1/3$, exact power-law radiation/matter eras, `EinsteinFriedmannCosmology.lean`), exact 4D Schwarzschild vacuum ($G^\mu_\nu=0$, $K=48M^2/r^6>0$, `InhomogeneousLorentzianBianchi.lean`) and coupled 4D Reissner–Nordström Einstein–Maxwell electrovacuum ($G^\mu_\nu = T^\mu_\nu$, $T^\mu_\mu = 0$, $\nabla^\mu T_{\mu\nu}=0$, $R=0$, $K>0$, `EinsteinMaxwellCoupling.lean`), curved $S^4_r$ Dirac Seeley–DeWitt coefficients $a_2(S^4_r) = -\frac{32\pi^2}{3} r^2 \ne 0$ and $a_4(S^4_r) = \frac{88\pi^2}{45} = \frac{11}{360}\cdot 32\pi^2\chi(S^4_r)$ tied to 4D Gilkey–Vassilevich curvature invariants, Chern–Gauss–Bonnet $\chi(S^4_r)=2$, Yang–Mills $+\frac{1}{12}F^2$ gauge curvature, and unique $D=4$ conformal scale invariance (`CurvedSpectralAction.lean`, `CurvedSpectralActionA4.lean`, `SpectralActionGaugeCurvature.lean`), 4D torus Connes spectral triple, quantitative 4D torus and noncommutative 16-state CAR fiber / curved-bundle Latrémolière propinquity, Clausen–Scholze $p$-liquid Cauchy completeness & golden-decay Banach fixed-point transfer (`CondensedLiquidCompleteness.lean`), constructive inhabitation of `D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget` with uniform `LightProfinite.{0}` condensed curved-fiber propinquity (`CondensedQuantumPropinquity.lean`), direct condensed-to-GR descent, variational Einstein–Hilbert, hyperbolic wave, 3+1 ADM Hamiltonian & Penrose–Hawking Raychaudhuri bridges (`CondensedLorentzianDescent.lean`, `CondensedEinsteinBianchi.lean`, `CondensedSpectralActionGravity.lean`, `CondensedLorentzianCausalWave.lean`, `CondensedADMHamiltonianGR.lean`: exact 4×4 ADM metric/Schur-complement inverse/determinant $\det g=-N^2\det\gamma$, Lichnerowicz–York $\phi^{-12}$ scaling, exact Kasner vacuum Hamiltonian/evolution & anisotropy theorem, `LightProfinite.{0}` uniform lapse/volume floor & `[EffectiveEpi π]` ADM constraint descent; `CondensedGeodesicRaychaudhuri.lean`: exact Raychaudhuri focusing, Penrose–Hawking finite-time incompleteness bound $T<d/|\theta_0|$, Hawking null area-radius concavity $A''\le 0$, 4D Schwarzschild traceless Weyl tidal tensor, `LightProfinite.{0}` uniform focal-time ceiling & $p$-liquid energy-condition stability), 4D CAR heat-trace Weyl scaling, and functorial $\lim^1=0$ covariance towers, the general continuum PDE limit on arbitrary smooth 4D Lorentzian manifolds remains open (`02_REGISTRY/ASSUMPTIONS_STRATIFICATION.md`, 7 Class A bridges; `02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md`).
4. **Quarantined frozen empirical layer (excluded from core claims):** `05_EXPERIMENTS/`, `BOOK_04`, `BOOK_08`, and `BOOK_09` (including Newton's $G$ at $-28.46\sigma$, PMNS passports, and $\alpha^{-1}$ formulas) are **frozen** and **excluded** from the defended claims of the mathematical core. None of the 60 Lean core modules or 32 core Python certificates depend on them.
5. **Cleanup of obsolete artifacts:** Legacy session dumps (`90_ARCHIVE/`, `02_REGISTRY/research/`) and internal AI self-review dashboards (`gr_assembly` reviews/orchestration) have been removed from the active tree (preserved only in git history) to eliminate self-review ambiguity and cognitive overhead. Only `02_REGISTRY/gr_assembly/GRFinish.lean` is retained as a conditional Lean reference.

---

## Repository Map

- `00_CORE_PAPER/D0_CORE_PAPER.md` — concise technical synthesis of the verified core and open boundaries.
- `01_BOOKS/` — full monograph:
  - **Core mathematical books:**
    - [Book 00 — Entry Contract and Admissibility](01_BOOKS/BOOK_00_ENTRY_CONTRACT_AND_ADMISSIBILITY.md)
    - [Book 01 — Condensed Foundations and Graph Birth](01_BOOKS/BOOK_01_CONDENSED_FOUNDATIONS_AND_GRAPH_BIRTH.md)
    - [Book 02 — Mathematical Proof Spine and Invariant Calculus](01_BOOKS/BOOK_02_MATHEMATICAL_PROOF_SPINE_AND_INVARIANT_CALCULUS.md)
    - [Book 03 — Finite Action, Operators, and Scene Dynamics](01_BOOKS/BOOK_03_FINITE_ACTION_OPERATORS_AND_SCENE_DYNAMICS.md)
    - [Book 05 — Verification Status and Certificate Discipline](01_BOOKS/BOOK_05_VERIFICATION_STATUS_AND_CERTIFICATE_DISCIPLINE.md)
    - [Book 06 — Evolution, Forgetting, and Time](01_BOOKS/BOOK_06_EVOLUTION_FORGETTING_AND_TIME.md)
    - [Book 07 — Gravity Limit and Finite Geometry](01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md)
  - **Frozen empirical / phenomenological books (excluded from core claims):**
    - [Book 04 — Spectrum, Matter, and Finite Selector Theory](01_BOOKS/BOOK_04_SPECTRUM_MATTER_AND_FINITE_SELECTOR_THEORY.md) *(frozen)*
    - [Book 08 — Cosmology, Archive, and SDE Transfer](01_BOOKS/BOOK_08_COSMOLOGY_ARCHIVE_AND_SDE_TRANSFER.md) *(frozen)*
    - [Book 09 — Gravitational Waves and Quantum Interferometry](01_BOOKS/BOOK_09_GRAVITATIONAL_WAVES_AND_QUANTUM_INTERFEROMETRY.md) *(frozen)*
- `02_REGISTRY/` — machine-audited registries (`claims.csv`, `assumptions.csv`, `formal_support.csv`, `ASSUMPTIONS_STRATIFICATION.md`, `LEAN_DEPTH_CLASSIFICATION.md`, `OPEN_PROOF_TARGETS_AUDIT.md`, `STATUS_BOARD.md`, `VOCABULARY.md`).
- `03_FORMALIZATION/` — Lean 4.30.0 / Mathlib 4.30 formalization (`D0/GRClosure/`, `D0/Condensed/`, and supporting finite-math modules).
- `04_CERTIFICATES/` — verification scripts; start with `vp_run_all_core_tracks.py` (`32/32 PASS`, stdlib only).
- `05_EXPERIMENTS/` — frozen empirical passports and optional causal-interval checks. Running `05_EXPERIMENTS/CausalIntervals/check_interval.py` or `check_price.py` requires installing `requirements.txt` (`sympy`) inside a virtual environment:
  ```bash
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt
  python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_interval.py
  python3 -B -W error 05_EXPERIMENTS/CausalIntervals/check_price.py
  ```
- `tools/` — repository integrity and Lean/Markdown/CSV validation (`validate_repo.py`, `check_status_board.py`).
