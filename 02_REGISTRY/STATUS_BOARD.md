# GR_closed=false · D0 Verification Status Board

The active mathematical core of D0 is machine-verified in **Lean 4.30.0** (`0` `sorry`, `0` custom axioms) and cross-checked by **24/24 PASS** pure-stdlib Python 3 certificates (`python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py`). General continuum GR closure on arbitrary smooth 4D Lorentzian manifolds remains open (`GR_closed=false`), and the empirical/phenomenological layer (`05_EXPERIMENTS/`, `BOOK_04`, `BOOK_08`, `BOOK_09`) is **frozen** and excluded from defended core claims.

## Core Mathematical Spine (Tracks 1–23)

- **Constructive Lean 4 spine (44 modules, `0 sorry`, `0` custom axioms):**
  - **25 `D0.GRClosure.*` modules:** `CoreFamily`, `M1InvolutiveReturn`, `Q8EYMBianchi`, `Cech0GlobalContinuation`, `NonlinearMeshLift`, `RAW216StencilThreshold`, `GlobalSynthesis`, `RealizationPrototype`, `Curved4DRealization`, `CompactCoframeInfSup`, `CompactCurvedFamily`, `NonlinearCurved4DGR`, `CliffordSpinLorentz`, `M1RealizationBoundary`, `R5CliffordFockDichotomy`, `HeatTraceWeylAsymptotics`, `ConnesSpectralTripleTorus`, `CurvedLorentzianBianchi`, `SeeleyDeWittCurvature`, `TypedBridgeInterfaces`, `GRFinishWiring`, `InhomogeneousLorentzianBianchi`, `CurvedSpectralAction`, `EinsteinMaxwellCoupling`, `CurvedSpectralActionA4`.
  - **19 `D0.Condensed.*` modules (14 Track 11–23 + 5 pre-Track-11 foundational):** `LightVerificationSheaf`, `ColumnFiniteSolidTower`, `LightSolidLiquidBridge`, `MittagLefflerCovariance`, `GoldenMarkovPartition`, `LightLiquidFunctor`, `GoldenTorusCoding`, `CoframeCovarianceTower`, `GoldenTorusSurjectivity`, `TorusMeasureUniqueness`, `TorusSpectralPropinquity`, `GoldenRGFlow`, `FiberSpectralPropinquity`, `LatremoliereBridgePropinquity` (+ foundational `CondensedPhiVacuum`, `OperatorNaturality`, `ProfiniteSupport`, `ProjectiveSystem`, `SolidPhi`).
- **Single-command verification (pure Python 3 stdlib):** `python3 -B -W error 04_CERTIFICATES/vp_run_all_core_tracks.py` (**24/24 PASS**).
- **Compact English synthesis:** [D0_CORE_PAPER.md](../00_CORE_PAPER/D0_CORE_PAPER.md) and [OPEN_PROOF_TARGETS_AUDIT.md](OPEN_PROOF_TARGETS_AUDIT.md).

## Explicit Boundaries & Open Frontier

1. **Continuum GR status (`GR_closed=false`):** [GRFinish.lean](gr_assembly/GRFinish.lean) checks a conditional composition theorem (`Family.sameFamily`) from supplied hypotheses (`Limits`, `Admission`, `Work`). While Tracks 1–23 prove curved 4D `CoreFamily` realizations (including concrete `GRFinish.Reading`-compatible `Finset` combinatorial wiring in `GRFinishWiring.lean`), 7 genuinely typed analytic Class-A bridge interfaces replacing legacy `Prop`-only stubs (`TypedBridgeInterfaces.lean`), analytical Neumann inf-sup bounds, nonlinear Kantorovich + RAW-216 ($r \ge 4$) closure, multi-chart Lorentzian atlas gluing, $\mathrm{Cl}(1,3)$ / $\mathrm{SL}(2,\mathbb{C})\xrightarrow{2:1}\mathrm{SO}^+(1,3)$, curved 4D FLRW and spatially inhomogeneous static spherically symmetric differential Bianchi / TOV identities ($\nabla^\mu G_{\mu\nu}=0$) with exact 4D Schwarzschild vacuum ($G^\mu_\nu=0$, $K=48M^2/r^6>0$, `InhomogeneousLorentzianBianchi.lean`) and coupled 4D Reissner–Nordström Einstein–Maxwell electrovacuum ($G^\mu_\nu=T^\mu_\nu$, $T^\mu_\mu=0$, $\nabla^\mu T_{\mu\nu}=0$, $R=0$, $K>0$, `EinsteinMaxwellCoupling.lean`), curved $S^4_r$ Dirac Seeley–DeWitt coefficients $a_2(S^4_r)=-\frac{32\pi^2}{3} r^2 \ne 0$ and $a_4(S^4_r)=\frac{88\pi^2}{45}$ plus the almost-commutative $S^4_r \times F_{16}$ spectral action decomposition and Chamseddine–Connes Mexican-hat Higgs potential dichotomy (`CurvedSpectralAction.lean`, `CurvedSpectralActionA4.lean`), 4D torus Connes spectral triple, 4D torus and noncommutative 16-state CAR fiber / curved-bundle Latrémolière propinquity, 4D CAR heat-trace Weyl scaling, and functorial $\lim^1=0$ covariance towers, discharging the general smooth 4D Lorentzian PDE limit still requires the **7 Class A analytic bridges** in [ASSUMPTIONS_STRATIFICATION.md](ASSUMPTIONS_STRATIFICATION.md).
2. **M1 independence boundary (`D0.GRClosure.M1RealizationBoundary`):** M1 + involutive return ($V^2 = I$) does **not** logically force a smooth 2-torus $\mathbb{T}^2$, linearity in $\mathrm{GL}_2(\mathbb{Z})$, $|\det| = 1$, or $\#\mathrm{Fix}_1 = 1$. `M1RealizationBoundary.lean` proves this directly via finite dissipative, linear contractive ($\det = 1/4$), and identity counterexamples.
3. **R5 Clifford–Fock selection boundary (`D0.GRClosure.R5CliffordFockDichotomy`):** Base-$e$ transcendence no-go, golden discriminant $\Delta(\mathbb{Z}[\varphi]) = 5$, inverse different $\mathcal{D}^{-1} = \frac{1}{\sqrt{5}}\mathbb{Z}[\varphi]$, and the sharp $V_7$ fiber-selection no-go (`r5_v7_selection_nogo`) establish that $d_{\rm int} = 7$ is a structural identification boundary, not an algebraic consequence over $\mathbb{Q}$.
4. **Honest Lean formalization depth:** Aggregate `claims.csv` counts mix deep constructive proofs with elementary inequalities, conditional stubs, and frozen empirical wrappers. Always consult [LEAN_DEPTH_CLASSIFICATION.md](LEAN_DEPTH_CLASSIFICATION.md) (`vp_lean_depth_audit.py`) before interpreting aggregate counts.

## Registry Coverage

The [registry](claims.csv) contains 889 claims: 670 with status LEAN_PROVED, 130 with PYTHON_CERTIFIED, and 25 with LEAN_PROVED_WITH_BRIDGE_ASSUMPTIONS. (Individual rows can appear in multiple views; see [LEAN_DEPTH_CLASSIFICATION.md](LEAN_DEPTH_CLASSIFICATION.md) for the tier-by-tier audit of all 1,086 Lean files.)

29 claims use bridge assumptions, and the [assumptions registry](assumptions.csv) contains 31 entries (stratified into Class M=8 / Class A=7 / Class P=16 in [ASSUMPTIONS_STRATIFICATION.md](ASSUMPTIONS_STRATIFICATION.md)). There are 16 empirical passports and 139 negative results (NO-GO). 302 rows have no literal claim ID in the books; [book_claim_coverage.csv](book_claim_coverage.csv) maps every claim to its sections and modules.

## Frozen Empirical Diagnostics (Quarantined from Core Claims)

*The empirical layer (`05_EXPERIMENTS/`, `BOOK_04`, `BOOK_08`, `BOOK_09`) is frozen and excluded from the defended mathematical core.* Deviation equals calculation minus reference; the last column uses only the published reference uncertainty in the direction of the calculation. Joint significance and model uncertainty are not evaluated.

| Quantity & dataset | Calculation | Reference | Deviation | In reference σ |
|---|---:|---:|---:|---:|
| [G, CODATA 2022](../01_BOOKS/BOOK_07_GRAVITY_LIMIT_AND_FINITE_GEOMETRY.md#077-a-depth-proposal-and-its-newton-comparison), $10^{-11}$ SI | 6.67003131 | 6.67430(15) | −0.00426869 | −28.46 |
| [$\sin^2\theta_{12}$, JUNO](../05_EXPERIMENTS/passport_pmns.md) | 0.305469 | 0.3036 | +0.001869 | +0.29 |
| [$\sin^2\theta_{13}$, NuFIT 6.1 IC24](../04_CERTIFICATES/vp_pmns_delta0_nufit.py) | 0.0225425 | 0.02248 | +0.0000625 | +0.11 |
| [$\sin^2\theta_{23}$, same dataset](../05_EXPERIMENTS/passport_pmns.md) | 0.559017 | 0.470 | +0.089017 | outside 1σ, inside 3σ |
| [$\sin\theta_C$, fixed test](../04_CERTIFICATES/vp_class5_aliasing_cabibbo.py) | 0.223607 | 0.22501 | −0.001403 | uncertainty unspecified |

$G$ uses electron calibration and a chosen depth; the Planck length repeats the same information. For $\theta_{23}$, local error cannot be continued across the octant boundary.
