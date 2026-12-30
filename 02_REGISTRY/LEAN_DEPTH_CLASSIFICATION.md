# Lean source inventory for the Core Paper draft

The [scanner](../04_CERTIFICATES/vp_lean_depth_audit.py) reads Lean sources under `03_FORMALIZATION/D0/` except `All.lean`, plus the separate family theorem in [GRFinish.lean](gr_assembly/GRFinish.lean). It strips comments and string literals.

The groups below use file paths and a line threshold in the listed order. The declaration counts match a limited set of spellings. Use the declarations and their hypotheses for review. File length and group membership cannot establish proof quality or scientific acceptance.

| Group | Files | Code lines | Theorem or lemma headers |
|---|---:|---:|---:|
| Files explicitly listed for checking hypotheses | 8 | 499 | 25 |
| GRClosure, Condensed and the extra named sources | 98 | 20900 | 1362 |
| Remaining Matter and Cosmology paths | 118 | 6979 | 710 |
| Other sources under 45 nonblank code lines | 341 | 8334 | 1307 |
| All remaining files | 567 | 109324 | 8636 |

## Sources to read alongside the draft

| Module | Code lines | Theorem or lemma headers |
|---|---:|---:|
| [CausalIntervalAndGeodesicCurvatureClosure.lean](../03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean) | 171 | 12 |
| [CoframeCovarianceTower.lean](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean) | 242 | 21 |
| [ColumnFiniteSolidTower.lean](../03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean) | 429 | 24 |
| [CondensedADMHamiltonianGR.lean](../03_FORMALIZATION/D0/Condensed/CondensedADMHamiltonianGR.lean) | 436 | 19 |
| [CondensedEinsteinBianchi.lean](../03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean) | 270 | 23 |
| [CondensedGRFinish42Realization.lean](../03_FORMALIZATION/D0/Condensed/CondensedGRFinish42Realization.lean) | 325 | 15 |
| [CondensedGRFinishRealization.lean](../03_FORMALIZATION/D0/Condensed/CondensedGRFinishRealization.lean) | 326 | 16 |
| [CondensedGeodesicRaychaudhuri.lean](../03_FORMALIZATION/D0/Condensed/CondensedGeodesicRaychaudhuri.lean) | 282 | 13 |
| [CondensedKerrNewmanBH.lean](../03_FORMALIZATION/D0/Condensed/CondensedKerrNewmanBH.lean) | 322 | 12 |
| [CondensedLiquidCompleteness.lean](../03_FORMALIZATION/D0/Condensed/CondensedLiquidCompleteness.lean) | 493 | 28 |
| [CondensedLorentzianCausalWave.lean](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianCausalWave.lean) | 438 | 14 |
| [CondensedLorentzianDescent.lean](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean) | 189 | 11 |
| [CondensedPhiVacuum.lean](../03_FORMALIZATION/D0/Condensed/CondensedPhiVacuum.lean) | 93 | 3 |
| [CondensedPositiveEnergyADM.lean](../03_FORMALIZATION/D0/Condensed/CondensedPositiveEnergyADM.lean) | 255 | 14 |
| [CondensedQuantumPropinquity.lean](../03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean) | 360 | 32 |
| [CondensedSpectralActionGravity.lean](../03_FORMALIZATION/D0/Condensed/CondensedSpectralActionGravity.lean) | 561 | 17 |
| [CondensedTwoVerifierGRMasterBridge.lean](../03_FORMALIZATION/D0/Condensed/CondensedTwoVerifierGRMasterBridge.lean) | 52 | 2 |
| [FiberSpectralPropinquity.lean](../03_FORMALIZATION/D0/Condensed/FiberSpectralPropinquity.lean) | 222 | 17 |
| [GenuineLatremolierePropinquity.lean](../03_FORMALIZATION/D0/Condensed/GenuineLatremolierePropinquity.lean) | 929 | 49 |
| [GoldenMarkovPartition.lean](../03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean) | 102 | 10 |
| [GoldenRGFlow.lean](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean) | 133 | 9 |
| [GoldenTorusCoding.lean](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean) | 190 | 21 |
| [GoldenTorusSurjectivity.lean](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean) | 536 | 21 |
| [LatremoliereBridgePropinquity.lean](../03_FORMALIZATION/D0/Condensed/LatremoliereBridgePropinquity.lean) | 291 | 16 |
| [LightLiquidFunctor.lean](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean) | 189 | 11 |
| [LightSolidLiquidBridge.lean](../03_FORMALIZATION/D0/Condensed/LightSolidLiquidBridge.lean) | 383 | 21 |
| [LightVerificationSheaf.lean](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean) | 96 | 11 |
| [MissingEnergyBianchiClosure.lean](../03_FORMALIZATION/D0/Condensed/MissingEnergyBianchiClosure.lean) | 245 | 9 |
| [MittagLefflerCovariance.lean](../03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean) | 163 | 11 |
| [OperatorNaturality.lean](../03_FORMALIZATION/D0/Condensed/OperatorNaturality.lean) | 13 | 0 |
| [ProfiniteSupport.lean](../03_FORMALIZATION/D0/Condensed/ProfiniteSupport.lean) | 9 | 1 |
| [ProjectiveSystem.lean](../03_FORMALIZATION/D0/Condensed/ProjectiveSystem.lean) | 9 | 0 |
| [RecordAction.lean](../03_FORMALIZATION/D0/Condensed/RecordAction.lean) | 106 | 12 |
| [RecordArchive.lean](../03_FORMALIZATION/D0/Condensed/RecordArchive.lean) | 200 | 25 |
| [RecordCode.lean](../03_FORMALIZATION/D0/Condensed/RecordCode.lean) | 152 | 14 |
| [RecordCoordinate.lean](../03_FORMALIZATION/D0/Condensed/RecordCoordinate.lean) | 113 | 18 |
| [RecordCut.lean](../03_FORMALIZATION/D0/Condensed/RecordCut.lean) | 233 | 22 |
| [RecordIntervals.lean](../03_FORMALIZATION/D0/Condensed/RecordIntervals.lean) | 122 | 15 |
| [RecordLabelBudget.lean](../03_FORMALIZATION/D0/Condensed/RecordLabelBudget.lean) | 89 | 6 |
| [RecordNoise.lean](../03_FORMALIZATION/D0/Condensed/RecordNoise.lean) | 121 | 11 |
| [RecordProfile.lean](../03_FORMALIZATION/D0/Condensed/RecordProfile.lean) | 158 | 16 |
| [RecordPrograms.lean](../03_FORMALIZATION/D0/Condensed/RecordPrograms.lean) | 260 | 20 |
| [RecordStage.lean](../03_FORMALIZATION/D0/Condensed/RecordStage.lean) | 74 | 6 |
| [RecordTower.lean](../03_FORMALIZATION/D0/Condensed/RecordTower.lean) | 192 | 26 |
| [RecordTransfer.lean](../03_FORMALIZATION/D0/Condensed/RecordTransfer.lean) | 166 | 14 |
| [ResourceClosedChannelBound.lean](../03_FORMALIZATION/D0/Condensed/ResourceClosedChannelBound.lean) | 91 | 8 |
| [SectionChannels.lean](../03_FORMALIZATION/D0/Condensed/SectionChannels.lean) | 74 | 4 |
| [SectionCriterion.lean](../03_FORMALIZATION/D0/Condensed/SectionCriterion.lean) | 218 | 18 |
| [SectionGolden.lean](../03_FORMALIZATION/D0/Condensed/SectionGolden.lean) | 196 | 21 |
| [SectionOperator.lean](../03_FORMALIZATION/D0/Condensed/SectionOperator.lean) | 119 | 11 |
| [SectionProbe.lean](../03_FORMALIZATION/D0/Condensed/SectionProbe.lean) | 162 | 11 |
| [SectionResidual.lean](../03_FORMALIZATION/D0/Condensed/SectionResidual.lean) | 48 | 3 |
| [SolidPhi.lean](../03_FORMALIZATION/D0/Condensed/SolidPhi.lean) | 58 | 8 |
| [TorusMeasureUniqueness.lean](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean) | 137 | 12 |
| [TorusSpectralPropinquity.lean](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean) | 220 | 16 |
| [TwoVerifierContradictionSeams.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierContradictionSeams.lean) | 189 | 12 |
| [TwoVerifierReproducibilityDescent.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean) | 145 | 10 |
| [Cech0GlobalContinuation.lean](../03_FORMALIZATION/D0/GRClosure/Cech0GlobalContinuation.lean) | 55 | 3 |
| [CliffordSpinLorentz.lean](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean) | 178 | 19 |
| [CompactCoframeInfSup.lean](../03_FORMALIZATION/D0/GRClosure/CompactCoframeInfSup.lean) | 221 | 12 |
| [CompactCurvedFamily.lean](../03_FORMALIZATION/D0/GRClosure/CompactCurvedFamily.lean) | 208 | 13 |
| [ConnesSpectralTripleTorus.lean](../03_FORMALIZATION/D0/GRClosure/ConnesSpectralTripleTorus.lean) | 180 | 19 |
| [CoreFamily.lean](../03_FORMALIZATION/D0/GRClosure/CoreFamily.lean) | 197 | 6 |
| [Curved4DRealization.lean](../03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean) | 241 | 13 |
| [CurvedLorentzianBianchi.lean](../03_FORMALIZATION/D0/GRClosure/CurvedLorentzianBianchi.lean) | 457 | 24 |
| [CurvedSpectralAction.lean](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralAction.lean) | 143 | 12 |
| [CurvedSpectralActionA4.lean](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralActionA4.lean) | 675 | 16 |
| [DeSitterBlackHoleHorizons.lean](../03_FORMALIZATION/D0/GRClosure/DeSitterBlackHoleHorizons.lean) | 228 | 19 |
| [EinsteinFriedmannCosmology.lean](../03_FORMALIZATION/D0/GRClosure/EinsteinFriedmannCosmology.lean) | 189 | 13 |
| [EinsteinMaxwellCoupling.lean](../03_FORMALIZATION/D0/GRClosure/EinsteinMaxwellCoupling.lean) | 195 | 15 |
| [GRFinishWiring.lean](../03_FORMALIZATION/D0/GRClosure/GRFinishWiring.lean) | 185 | 11 |
| [GlobalSynthesis.lean](../03_FORMALIZATION/D0/GRClosure/GlobalSynthesis.lean) | 27 | 1 |
| [HeatTraceWeylAsymptotics.lean](../03_FORMALIZATION/D0/GRClosure/HeatTraceWeylAsymptotics.lean) | 165 | 19 |
| [HiggsQuarticStabilityRG.lean](../03_FORMALIZATION/D0/GRClosure/HiggsQuarticStabilityRG.lean) | 133 | 8 |
| [InhomogeneousLorentzianBianchi.lean](../03_FORMALIZATION/D0/GRClosure/InhomogeneousLorentzianBianchi.lean) | 321 | 15 |
| [M1InvolutiveReturn.lean](../03_FORMALIZATION/D0/GRClosure/M1InvolutiveReturn.lean) | 47 | 4 |
| [M1RealizationBoundary.lean](../03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean) | 98 | 8 |
| [NonlinearCurved4DGR.lean](../03_FORMALIZATION/D0/GRClosure/NonlinearCurved4DGR.lean) | 115 | 5 |
| [NonlinearMeshLift.lean](../03_FORMALIZATION/D0/GRClosure/NonlinearMeshLift.lean) | 40 | 3 |
| [Q8EYMBianchi.lean](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean) | 53 | 9 |
| [R5CliffordFockDichotomy.lean](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean) | 247 | 19 |
| [RAW216StencilThreshold.lean](../03_FORMALIZATION/D0/GRClosure/RAW216StencilThreshold.lean) | 73 | 8 |
| [RNdSThermodynamicsExtremal.lean](../03_FORMALIZATION/D0/GRClosure/RNdSThermodynamicsExtremal.lean) | 182 | 18 |
| [RealizationPrototype.lean](../03_FORMALIZATION/D0/GRClosure/RealizationPrototype.lean) | 120 | 6 |
| [ReissnerNordstromDeSitterHorizons.lean](../03_FORMALIZATION/D0/GRClosure/ReissnerNordstromDeSitterHorizons.lean) | 273 | 17 |
| [SeeleyDeWittCurvature.lean](../03_FORMALIZATION/D0/GRClosure/SeeleyDeWittCurvature.lean) | 742 | 22 |
| [SpectralActionGaugeCurvature.lean](../03_FORMALIZATION/D0/GRClosure/SpectralActionGaugeCurvature.lean) | 123 | 11 |
| [SpectralActionRenormFlow.lean](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean) | 116 | 11 |
| [TwoLoopSMBetaInvariants.lean](../03_FORMALIZATION/D0/GRClosure/TwoLoopSMBetaInvariants.lean) | 92 | 9 |
| [TypedBridgeInterfaces.lean](../03_FORMALIZATION/D0/GRClosure/TypedBridgeInterfaces.lean) | 247 | 10 |

## Interfaces selected for review

- [03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean)
- [03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean](../03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean)
- [03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean](../03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean)
- [03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean](../03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean)
- [03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean](../03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean)
- [03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean](../03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean)
- [03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean)
- [02_REGISTRY/gr_assembly/GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean)
