# Lean 4 Formalization Depth Classification

This machine-generated audit (`04_CERTIFICATES/vp_lean_depth_audit.py`) separates all compiled Lean 4 modules into honest depth tiers so an external referee does **not** misread the aggregate `claims.csv` count (`670 LEAN_PROVED`) as 670 machine-proved continuum physics theorems.

## Honest Reading Rule

- **Do not treat `670 LEAN_PROVED` as a single uniform tier.** It mixes deep constructive core modules (`D0.GRClosure.*`, `D0.Condensed.*`, spectral/probability owners) with tiny inequalities, finite selectors, conditional interface wrappers (`GRFinish.lean`), and frozen empirical-layer wrappers (`D0/Matter/PMNSSeamTopology.lean`).
- **Defensible mathematical core for external review:** the **60** constructive core modules (`33 D0.GRClosure.*` + `27 D0.Condensed.*` [22 Track 11–31 + 5 pre-Track-11 foundational], 0 `sorry`, 0 custom axioms) plus the finite algebraic/analytic support spine.

## Tier Breakdown

| Depth Tier | Lean Files | Theorems/Lemmas | Non-Comment Lines | Interpretation |
|---|---:|---:|---:|---|
| `CORE_CONSTRUCTIVE_SPINE` | 68 | 845 | 14583 | Primary constructive core (`D0.GRClosure.*`, `D0.Condensed.*`, key analytic owners) |
| `FINITE_ALGEBRAIC_SUPPORT` | 567 | 8636 | 109324 | Non-trivial finite combinatorics, algebra, geometry, probability (`≥ 45` code lines) |
| `ELEMENTARY_OR_TINY_CHECK` | 342 | 1311 | 8374 | Short (`< 45` code lines) algebraic identities, sign/inequality checks, or tiny wrappers |
| `CONDITIONAL_INTERFACE_STUB` | 7 | 21 | 460 | Conditional implication wrappers passing analytic/physical inputs as fields (incl. `GRFinish.lean`) |
| `FROZEN_EMPIRICAL_WRAPPER` | 118 | 710 | 6979 | Frozen empirical layer (`D0/Matter/*`, `D0/Cosmology/*`; excluded from core claims) |
| **Total** | **1102** | **11523** | **139720** | `0 sorry`, `0 custom axioms` in core spine |

## Constructive Track 1–31 Core Spine (`33` `D0.GRClosure.*` + `27` `D0.Condensed.*`: `22` Track 11–31 + `5` foundational)

| Module | Code Lines | Theorems/Lemmas | `sorry` | Custom `axiom` |
|---|---:|---:|---:|---:|
| `03_FORMALIZATION/D0/GRClosure/Cech0GlobalContinuation.lean` | 55 | 3 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean` | 178 | 19 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CompactCoframeInfSup.lean` | 221 | 12 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CompactCurvedFamily.lean` | 208 | 13 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/ConnesSpectralTripleTorus.lean` | 162 | 18 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CoreFamily.lean` | 197 | 6 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean` | 241 | 13 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CurvedLorentzianBianchi.lean` | 445 | 22 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CurvedSpectralAction.lean` | 143 | 12 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/CurvedSpectralActionA4.lean` | 675 | 16 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/DeSitterBlackHoleHorizons.lean` | 248 | 16 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/EinsteinFriedmannCosmology.lean` | 189 | 13 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/EinsteinMaxwellCoupling.lean` | 197 | 15 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/GRFinishWiring.lean` | 167 | 9 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/GlobalSynthesis.lean` | 27 | 1 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/HeatTraceWeylAsymptotics.lean` | 156 | 17 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/HiggsQuarticStabilityRG.lean` | 146 | 7 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/InhomogeneousLorentzianBianchi.lean` | 321 | 15 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/M1InvolutiveReturn.lean` | 47 | 4 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean` | 87 | 6 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/NonlinearCurved4DGR.lean` | 90 | 3 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/NonlinearMeshLift.lean` | 40 | 3 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean` | 53 | 9 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean` | 197 | 14 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/RAW216StencilThreshold.lean` | 73 | 8 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/RNdSThermodynamicsExtremal.lean` | 176 | 8 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/RealizationPrototype.lean` | 120 | 6 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/ReissnerNordstromDeSitterHorizons.lean` | 260 | 12 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/SeeleyDeWittCurvature.lean` | 742 | 22 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/SpectralActionGaugeCurvature.lean` | 120 | 10 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean` | 108 | 10 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/TwoLoopSMBetaInvariants.lean` | 73 | 7 | 0 | 0 |
| `03_FORMALIZATION/D0/GRClosure/TypedBridgeInterfaces.lean` | 236 | 10 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean` | 203 | 17 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean` | 429 | 24 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedADMHamiltonianGR.lean` | 436 | 19 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean` | 215 | 16 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedGeodesicRaychaudhuri.lean` | 282 | 13 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedLiquidCompleteness.lean` | 488 | 24 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedLorentzianCausalWave.lean` | 438 | 14 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean` | 160 | 8 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedPhiVacuum.lean` | 93 | 3 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean` | 325 | 16 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/CondensedSpectralActionGravity.lean` | 561 | 17 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/FiberSpectralPropinquity.lean` | 194 | 15 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean` | 102 | 10 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean` | 121 | 8 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean` | 190 | 21 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean` | 536 | 21 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/LatremoliereBridgePropinquity.lean` | 251 | 14 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean` | 189 | 11 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/LightSolidLiquidBridge.lean` | 383 | 21 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean` | 96 | 11 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean` | 163 | 11 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/OperatorNaturality.lean` | 13 | 0 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/ProfiniteSupport.lean` | 9 | 1 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/ProjectiveSystem.lean` | 9 | 0 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/SolidPhi.lean` | 58 | 8 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean` | 124 | 10 | 0 | 0 |
| `03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean` | 180 | 11 | 0 | 0 |

## Explicit Conditional Interface Stubs (Not Continuum Proofs)

- `03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean` (13 code lines, 1 theorems/lemmas)
- `03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean` (46 code lines, 4 theorems/lemmas)
- `03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean` (13 code lines, 1 theorems/lemmas)
- `03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean` (29 code lines, 4 theorems/lemmas)
- `03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean` (45 code lines, 1 theorems/lemmas)
- `03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean` (140 code lines, 4 theorems/lemmas)
- `02_REGISTRY/gr_assembly/GRFinish.lean` (174 code lines, 6 theorems/lemmas)
