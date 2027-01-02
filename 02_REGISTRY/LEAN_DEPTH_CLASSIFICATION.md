# Lean source inventory for the Core Paper draft

The [scanner](../04_CERTIFICATES/vp_lean_depth_audit.py) reads Lean sources under `03_FORMALIZATION/D0/` except `All.lean`, plus the separate family theorem in [GRFinish.lean](gr_assembly/GRFinish.lean). It strips comments and string literals.

The groups below use file paths and a line threshold in the listed order. The declaration counts match a limited set of spellings. Use the declarations and their hypotheses for review. File length and group membership cannot establish proof quality or scientific acceptance.

| Group | Files | Code lines | Theorem or lemma headers |
|---|---:|---:|---:|
| Files explicitly listed for checking hypotheses | 8 | 499 | 25 |
| GRClosure, Condensed and the extra named sources | 214 | 55160 | 3049 |
| Remaining Matter and Cosmology paths | 120 | 7820 | 761 |
| Other sources under 45 nonblank code lines | 340 | 8306 | 1303 |
| All remaining files | 618 | 131002 | 9939 |

## Sources to read alongside the draft

| Module | Code lines | Theorem or lemma headers |
|---|---:|---:|
| [BirkhoffUniquenessWeylAndGoldenSFTBridge.lean](../03_FORMALIZATION/D0/Condensed/BirkhoffUniquenessWeylAndGoldenSFTBridge.lean) | 410 | 17 |
| [BlackHoleThermodynamicsRaychaudhuriAndWeylConformal4D.lean](../03_FORMALIZATION/D0/Condensed/BlackHoleThermodynamicsRaychaudhuriAndWeylConformal4D.lean) | 404 | 17 |
| [CausalDiamondNetBridge.lean](../03_FORMALIZATION/D0/Condensed/CausalDiamondNetBridge.lean) | 145 | 9 |
| [CausalIntervalAndGeodesicCurvatureClosure.lean](../03_FORMALIZATION/D0/Condensed/CausalIntervalAndGeodesicCurvatureClosure.lean) | 314 | 24 |
| [CausalIsoperimetryAndEinsteinMaxwell4D.lean](../03_FORMALIZATION/D0/Condensed/CausalIsoperimetryAndEinsteinMaxwell4D.lean) | 280 | 15 |
| [CoframeCovarianceTower.lean](../03_FORMALIZATION/D0/Condensed/CoframeCovarianceTower.lean) | 242 | 21 |
| [ColumnFiniteSolidTower.lean](../03_FORMALIZATION/D0/Condensed/ColumnFiniteSolidTower.lean) | 429 | 24 |
| [ConcreteDiracLichnerowiczAndTorusObstructions.lean](../03_FORMALIZATION/D0/Condensed/ConcreteDiracLichnerowiczAndTorusObstructions.lean) | 415 | 13 |
| [CondensedADMHamiltonianGR.lean](../03_FORMALIZATION/D0/Condensed/CondensedADMHamiltonianGR.lean) | 540 | 26 |
| [CondensedCurvedEYMHActionLimit4D.lean](../03_FORMALIZATION/D0/Condensed/CondensedCurvedEYMHActionLimit4D.lean) | 332 | 17 |
| [CondensedEinsteinBianchi.lean](../03_FORMALIZATION/D0/Condensed/CondensedEinsteinBianchi.lean) | 270 | 23 |
| [CondensedGRFinish42Realization.lean](../03_FORMALIZATION/D0/Condensed/CondensedGRFinish42Realization.lean) | 860 | 52 |
| [CondensedGRFinishRealization.lean](../03_FORMALIZATION/D0/Condensed/CondensedGRFinishRealization.lean) | 371 | 27 |
| [CondensedGeodesicRaychaudhuri.lean](../03_FORMALIZATION/D0/Condensed/CondensedGeodesicRaychaudhuri.lean) | 361 | 21 |
| [CondensedKerrNewmanBH.lean](../03_FORMALIZATION/D0/Condensed/CondensedKerrNewmanBH.lean) | 397 | 22 |
| [CondensedLiquidCompleteness.lean](../03_FORMALIZATION/D0/Condensed/CondensedLiquidCompleteness.lean) | 493 | 28 |
| [CondensedLorentzianCausalWave.lean](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianCausalWave.lean) | 402 | 24 |
| [CondensedLorentzianDescent.lean](../03_FORMALIZATION/D0/Condensed/CondensedLorentzianDescent.lean) | 189 | 11 |
| [CondensedPhiVacuum.lean](../03_FORMALIZATION/D0/Condensed/CondensedPhiVacuum.lean) | 93 | 3 |
| [CondensedPositiveEnergyADM.lean](../03_FORMALIZATION/D0/Condensed/CondensedPositiveEnergyADM.lean) | 299 | 21 |
| [CondensedQuantumPropinquity.lean](../03_FORMALIZATION/D0/Condensed/CondensedQuantumPropinquity.lean) | 360 | 32 |
| [CondensedSpectralActionGravity.lean](../03_FORMALIZATION/D0/Condensed/CondensedSpectralActionGravity.lean) | 553 | 21 |
| [CondensedTwoVerifierGRMasterBridge.lean](../03_FORMALIZATION/D0/Condensed/CondensedTwoVerifierGRMasterBridge.lean) | 510 | 32 |
| [ContinuumSpinDiracSpectralLimit.lean](../03_FORMALIZATION/D0/Condensed/ContinuumSpinDiracSpectralLimit.lean) | 1005 | 37 |
| [CurvatureDefectBound.lean](../03_FORMALIZATION/D0/Condensed/CurvatureDefectBound.lean) | 132 | 9 |
| [Curved4DHeatKernelAsymptotics.lean](../03_FORMALIZATION/D0/Condensed/Curved4DHeatKernelAsymptotics.lean) | 816 | 17 |
| [CurvedCoframePropinquity.lean](../03_FORMALIZATION/D0/Condensed/CurvedCoframePropinquity.lean) | 495 | 31 |
| [CurvedLiquidRiemannHaar4D.lean](../03_FORMALIZATION/D0/Condensed/CurvedLiquidRiemannHaar4D.lean) | 311 | 13 |
| [CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracLichnerowiczSeeleyDeWitt.lean) | 1254 | 42 |
| [CurvedSpinDiracSelfAdjointAndS3Spectrum.lean](../03_FORMALIZATION/D0/Condensed/CurvedSpinDiracSelfAdjointAndS3Spectrum.lean) | 303 | 11 |
| [DuhamelVolterraHeatKernel.lean](../03_FORMALIZATION/D0/Condensed/DuhamelVolterraHeatKernel.lean) | 212 | 6 |
| [EinsteinSpectralClosureAndScalars.lean](../03_FORMALIZATION/D0/Condensed/EinsteinSpectralClosureAndScalars.lean) | 652 | 20 |
| [ExactFLRWCosmologyAndKretschmann4D.lean](../03_FORMALIZATION/D0/Condensed/ExactFLRWCosmologyAndKretschmann4D.lean) | 299 | 16 |
| [ExactSchwarzschildDeSitter4D.lean](../03_FORMALIZATION/D0/Condensed/ExactSchwarzschildDeSitter4D.lean) | 178 | 8 |
| [FiberSpectralPropinquity.lean](../03_FORMALIZATION/D0/Condensed/FiberSpectralPropinquity.lean) | 222 | 17 |
| [FiniteClockTypeIIAndCausalAction.lean](../03_FORMALIZATION/D0/Condensed/FiniteClockTypeIIAndCausalAction.lean) | 186 | 8 |
| [FundamentalRiemannianBianchiAndGW.lean](../03_FORMALIZATION/D0/Condensed/FundamentalRiemannianBianchiAndGW.lean) | 286 | 5 |
| [GenuineLatremolierePropinquity.lean](../03_FORMALIZATION/D0/Condensed/GenuineLatremolierePropinquity.lean) | 1152 | 58 |
| [GeodesicDeviationPhotonSphereAndNCPropinquityBridge.lean](../03_FORMALIZATION/D0/Condensed/GeodesicDeviationPhotonSphereAndNCPropinquityBridge.lean) | 331 | 12 |
| [GlobalChartGluingSpectralAction.lean](../03_FORMALIZATION/D0/Condensed/GlobalChartGluingSpectralAction.lean) | 154 | 7 |
| [GlobalEinsteinVariation.lean](../03_FORMALIZATION/D0/Condensed/GlobalEinsteinVariation.lean) | 200 | 11 |
| [GoldenMarkovPartition.lean](../03_FORMALIZATION/D0/Condensed/GoldenMarkovPartition.lean) | 102 | 10 |
| [GoldenRGFlow.lean](../03_FORMALIZATION/D0/Condensed/GoldenRGFlow.lean) | 133 | 9 |
| [GoldenTorusCoding.lean](../03_FORMALIZATION/D0/Condensed/GoldenTorusCoding.lean) | 190 | 21 |
| [GoldenTorusSurjectivity.lean](../03_FORMALIZATION/D0/Condensed/GoldenTorusSurjectivity.lean) | 536 | 21 |
| [IncrementMetric.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetric.lean) | 47 | 2 |
| [IncrementMetricArchive.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricArchive.lean) | 117 | 11 |
| [IncrementMetricCompletion.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricCompletion.lean) | 151 | 10 |
| [IncrementMetricContinuation.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricContinuation.lean) | 102 | 9 |
| [IncrementMetricControls.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricControls.lean) | 98 | 8 |
| [IncrementMetricDescent.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricDescent.lean) | 77 | 5 |
| [IncrementMetricExample.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricExample.lean) | 90 | 12 |
| [IncrementMetricExchange.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricExchange.lean) | 151 | 18 |
| [IncrementMetricForecast.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricForecast.lean) | 100 | 6 |
| [IncrementMetricFrame.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricFrame.lean) | 116 | 10 |
| [IncrementMetricGeometry.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricGeometry.lean) | 65 | 8 |
| [IncrementMetricGolden.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricGolden.lean) | 115 | 7 |
| [IncrementMetricInstrument.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricInstrument.lean) | 95 | 9 |
| [IncrementMetricLimit.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricLimit.lean) | 121 | 20 |
| [IncrementMetricMargins.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricMargins.lean) | 82 | 9 |
| [IncrementMetricMinimal.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricMinimal.lean) | 133 | 13 |
| [IncrementMetricMissing.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricMissing.lean) | 130 | 6 |
| [IncrementMetricPivot.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricPivot.lean) | 121 | 14 |
| [IncrementMetricPrecision.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricPrecision.lean) | 165 | 9 |
| [IncrementMetricProbes.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricProbes.lean) | 102 | 9 |
| [IncrementMetricRisk.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricRisk.lean) | 114 | 10 |
| [IncrementMetricSharp.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricSharp.lean) | 80 | 10 |
| [IncrementMetricSplit.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricSplit.lean) | 125 | 13 |
| [IncrementMetricTower.lean](../03_FORMALIZATION/D0/Condensed/IncrementMetricTower.lean) | 110 | 16 |
| [InhomogeneousHeatKernelParametrix.lean](../03_FORMALIZATION/D0/Condensed/InhomogeneousHeatKernelParametrix.lean) | 266 | 14 |
| [InjectivityCutoffHeatKernel.lean](../03_FORMALIZATION/D0/Condensed/InjectivityCutoffHeatKernel.lean) | 238 | 16 |
| [LatremoliereBridgePropinquity.lean](../03_FORMALIZATION/D0/Condensed/LatremoliereBridgePropinquity.lean) | 291 | 16 |
| [LatremoliereTrekMetricPropinquity.lean](../03_FORMALIZATION/D0/Condensed/LatremoliereTrekMetricPropinquity.lean) | 247 | 20 |
| [LeviCivitaGeodesicBianchi.lean](../03_FORMALIZATION/D0/Condensed/LeviCivitaGeodesicBianchi.lean) | 707 | 28 |
| [LeviCivitaVariationAndNewtonianLimit.lean](../03_FORMALIZATION/D0/Condensed/LeviCivitaVariationAndNewtonianLimit.lean) | 322 | 8 |
| [LightLiquidFunctor.lean](../03_FORMALIZATION/D0/Condensed/LightLiquidFunctor.lean) | 189 | 11 |
| [LightSolidLiquidBridge.lean](../03_FORMALIZATION/D0/Condensed/LightSolidLiquidBridge.lean) | 383 | 21 |
| [LightSolidMModules.lean](../03_FORMALIZATION/D0/Condensed/LightSolidMModules.lean) | 214 | 15 |
| [LightVerificationSheaf.lean](../03_FORMALIZATION/D0/Condensed/LightVerificationSheaf.lean) | 96 | 11 |
| [LiquidHaarContinuumLimit.lean](../03_FORMALIZATION/D0/Condensed/LiquidHaarContinuumLimit.lean) | 183 | 10 |
| [LiquidHaarContinuumLimit4D.lean](../03_FORMALIZATION/D0/Condensed/LiquidHaarContinuumLimit4D.lean) | 187 | 9 |
| [LiquidMeasureContraction.lean](../03_FORMALIZATION/D0/Condensed/LiquidMeasureContraction.lean) | 155 | 7 |
| [LorentzianGromovSyntheticEinstein.lean](../03_FORMALIZATION/D0/Condensed/LorentzianGromovSyntheticEinstein.lean) | 71 | 6 |
| [LorentzianSyntheticEinsteinTensor.lean](../03_FORMALIZATION/D0/Condensed/LorentzianSyntheticEinsteinTensor.lean) | 414 | 9 |
| [LorentzianTCDStability.lean](../03_FORMALIZATION/D0/Condensed/LorentzianTCDStability.lean) | 92 | 6 |
| [M1CondensedGRBridge.lean](../03_FORMALIZATION/D0/Condensed/M1CondensedGRBridge.lean) | 506 | 21 |
| [MeasureKernel.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernel.lean) | 116 | 7 |
| [MeasureKernelControls.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernelControls.lean) | 63 | 4 |
| [MeasureKernelEquiv.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernelEquiv.lean) | 134 | 18 |
| [MeasureKernelEstimates.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernelEstimates.lean) | 60 | 4 |
| [MeasureKernelGolden.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernelGolden.lean) | 164 | 12 |
| [MeasureKernelIntegral.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernelIntegral.lean) | 119 | 7 |
| [MeasureKernelTower.lean](../03_FORMALIZATION/D0/Condensed/MeasureKernelTower.lean) | 136 | 9 |
| [MeasuredOrderManifoldBridge.lean](../03_FORMALIZATION/D0/Condensed/MeasuredOrderManifoldBridge.lean) | 160 | 14 |
| [MissingEnergyBianchiClosure.lean](../03_FORMALIZATION/D0/Condensed/MissingEnergyBianchiClosure.lean) | 289 | 12 |
| [MittagLefflerCovariance.lean](../03_FORMALIZATION/D0/Condensed/MittagLefflerCovariance.lean) | 163 | 11 |
| [NoncommutativeDiracPropinquity.lean](../03_FORMALIZATION/D0/Condensed/NoncommutativeDiracPropinquity.lean) | 1692 | 92 |
| [NonlinearGRSolutionsODE.lean](../03_FORMALIZATION/D0/Condensed/NonlinearGRSolutionsODE.lean) | 335 | 17 |
| [OperationalCausalToEinsteinAndDiracBridge.lean](../03_FORMALIZATION/D0/Condensed/OperationalCausalToEinsteinAndDiracBridge.lean) | 140 | 5 |
| [OperationalWorkFromTwoTickPrice.lean](../03_FORMALIZATION/D0/Condensed/OperationalWorkFromTwoTickPrice.lean) | 92 | 4 |
| [OperatorNaturality.lean](../03_FORMALIZATION/D0/Condensed/OperatorNaturality.lean) | 13 | 0 |
| [PalatiniBianchiConservation.lean](../03_FORMALIZATION/D0/Condensed/PalatiniBianchiConservation.lean) | 474 | 9 |
| [PalatiniLovelock4D.lean](../03_FORMALIZATION/D0/Condensed/PalatiniLovelock4D.lean) | 762 | 33 |
| [ProfiniteSupport.lean](../03_FORMALIZATION/D0/Condensed/ProfiniteSupport.lean) | 9 | 1 |
| [ProjectiveSystem.lean](../03_FORMALIZATION/D0/Condensed/ProjectiveSystem.lean) | 9 | 0 |
| [QuadraticMetricNullCone.lean](../03_FORMALIZATION/D0/Condensed/QuadraticMetricNullCone.lean) | 330 | 21 |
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
| [ResourceClosedChannelBound.lean](../03_FORMALIZATION/D0/Condensed/ResourceClosedChannelBound.lean) | 219 | 20 |
| [RiemannChartGRDerivation.lean](../03_FORMALIZATION/D0/Condensed/RiemannChartGRDerivation.lean) | 234 | 9 |
| [RiemannNormalCoordsAndAtlasCovariance.lean](../03_FORMALIZATION/D0/Condensed/RiemannNormalCoordsAndAtlasCovariance.lean) | 148 | 6 |
| [SectionChannels.lean](../03_FORMALIZATION/D0/Condensed/SectionChannels.lean) | 74 | 4 |
| [SectionCriterion.lean](../03_FORMALIZATION/D0/Condensed/SectionCriterion.lean) | 218 | 18 |
| [SectionGolden.lean](../03_FORMALIZATION/D0/Condensed/SectionGolden.lean) | 196 | 21 |
| [SectionOperator.lean](../03_FORMALIZATION/D0/Condensed/SectionOperator.lean) | 119 | 11 |
| [SectionProbe.lean](../03_FORMALIZATION/D0/Condensed/SectionProbe.lean) | 162 | 11 |
| [SectionResidual.lean](../03_FORMALIZATION/D0/Condensed/SectionResidual.lean) | 48 | 3 |
| [Smooth4DManifoldAtlasGR.lean](../03_FORMALIZATION/D0/Condensed/Smooth4DManifoldAtlasGR.lean) | 161 | 6 |
| [SolidPhi.lean](../03_FORMALIZATION/D0/Condensed/SolidPhi.lean) | 58 | 8 |
| [SpatialGaussianParametrix.lean](../03_FORMALIZATION/D0/Condensed/SpatialGaussianParametrix.lean) | 318 | 16 |
| [TorusDecoder.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoder.lean) | 216 | 23 |
| [TorusDecoderBlock.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderBlock.lean) | 86 | 13 |
| [TorusDecoderDescent.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderDescent.lean) | 125 | 15 |
| [TorusDecoderFour.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderFour.lean) | 143 | 13 |
| [TorusDecoderFuture.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderFuture.lean) | 78 | 10 |
| [TorusDecoderGroups.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderGroups.lean) | 156 | 15 |
| [TorusDecoderJoint.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderJoint.lean) | 53 | 2 |
| [TorusDecoderLattice.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderLattice.lean) | 116 | 13 |
| [TorusDecoderLoss.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderLoss.lean) | 55 | 4 |
| [TorusDecoderNear.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderNear.lean) | 118 | 13 |
| [TorusDecoderPacking.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderPacking.lean) | 94 | 7 |
| [TorusDecoderRate.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderRate.lean) | 61 | 3 |
| [TorusDecoderReadout.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderReadout.lean) | 170 | 12 |
| [TorusDecoderRect.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderRect.lean) | 129 | 11 |
| [TorusDecoderRefinement.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderRefinement.lean) | 112 | 11 |
| [TorusDecoderRegister.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderRegister.lean) | 160 | 13 |
| [TorusDecoderSharp.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderSharp.lean) | 83 | 5 |
| [TorusDecoderTree.lean](../03_FORMALIZATION/D0/Condensed/TorusDecoderTree.lean) | 88 | 8 |
| [TorusMeasureUniqueness.lean](../03_FORMALIZATION/D0/Condensed/TorusMeasureUniqueness.lean) | 137 | 12 |
| [TorusSpectralPropinquity.lean](../03_FORMALIZATION/D0/Condensed/TorusSpectralPropinquity.lean) | 220 | 16 |
| [TwoVerifierContradictionSeams.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierContradictionSeams.lean) | 257 | 18 |
| [TwoVerifierDeliveryBudgetReductio.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierDeliveryBudgetReductio.lean) | 388 | 19 |
| [TwoVerifierReproducibilityDescent.lean](../03_FORMALIZATION/D0/Condensed/TwoVerifierReproducibilityDescent.lean) | 153 | 17 |
| [ADMConstraintPropagation.lean](../03_FORMALIZATION/D0/GRClosure/ADMConstraintPropagation.lean) | 276 | 7 |
| [AuditHardening.lean](../03_FORMALIZATION/D0/GRClosure/AuditHardening.lean) | 250 | 13 |
| [Cech0GlobalContinuation.lean](../03_FORMALIZATION/D0/GRClosure/Cech0GlobalContinuation.lean) | 55 | 3 |
| [CliffordSpinLorentz.lean](../03_FORMALIZATION/D0/GRClosure/CliffordSpinLorentz.lean) | 178 | 19 |
| [CompactCoframeInfSup.lean](../03_FORMALIZATION/D0/GRClosure/CompactCoframeInfSup.lean) | 221 | 12 |
| [CompactCurvedFamily.lean](../03_FORMALIZATION/D0/GRClosure/CompactCurvedFamily.lean) | 208 | 13 |
| [ConnesSpectralTripleTorus.lean](../03_FORMALIZATION/D0/GRClosure/ConnesSpectralTripleTorus.lean) | 180 | 19 |
| [CoreFamily.lean](../03_FORMALIZATION/D0/GRClosure/CoreFamily.lean) | 197 | 6 |
| [CoupledCurvedEinsteinFamily.lean](../03_FORMALIZATION/D0/GRClosure/CoupledCurvedEinsteinFamily.lean) | 353 | 15 |
| [Curved4DRealization.lean](../03_FORMALIZATION/D0/GRClosure/Curved4DRealization.lean) | 241 | 13 |
| [CurvedLorentzianBianchi.lean](../03_FORMALIZATION/D0/GRClosure/CurvedLorentzianBianchi.lean) | 457 | 24 |
| [CurvedSpectralAction.lean](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralAction.lean) | 143 | 12 |
| [CurvedSpectralActionA4.lean](../03_FORMALIZATION/D0/GRClosure/CurvedSpectralActionA4.lean) | 675 | 16 |
| [DeSitterBlackHoleHorizons.lean](../03_FORMALIZATION/D0/GRClosure/DeSitterBlackHoleHorizons.lean) | 228 | 19 |
| [DeformationWardTower.lean](../03_FORMALIZATION/D0/GRClosure/DeformationWardTower.lean) | 94 | 10 |
| [DiscretePalatiniCartanVariation.lean](../03_FORMALIZATION/D0/GRClosure/DiscretePalatiniCartanVariation.lean) | 180 | 6 |
| [EinsteinFriedmannCosmology.lean](../03_FORMALIZATION/D0/GRClosure/EinsteinFriedmannCosmology.lean) | 189 | 13 |
| [EinsteinMaxwellCoupling.lean](../03_FORMALIZATION/D0/GRClosure/EinsteinMaxwellCoupling.lean) | 195 | 15 |
| [Full74RowSignAndKantorovichClosure.lean](../03_FORMALIZATION/D0/GRClosure/Full74RowSignAndKantorovichClosure.lean) | 420 | 13 |
| [GRFinishWiring.lean](../03_FORMALIZATION/D0/GRClosure/GRFinishWiring.lean) | 185 | 11 |
| [GlobalSynthesis.lean](../03_FORMALIZATION/D0/GRClosure/GlobalSynthesis.lean) | 27 | 1 |
| [HeatTraceWeylAsymptotics.lean](../03_FORMALIZATION/D0/GRClosure/HeatTraceWeylAsymptotics.lean) | 165 | 19 |
| [HiggsQuarticStabilityRG.lean](../03_FORMALIZATION/D0/GRClosure/HiggsQuarticStabilityRG.lean) | 133 | 8 |
| [InhomogeneousLorentzianBianchi.lean](../03_FORMALIZATION/D0/GRClosure/InhomogeneousLorentzianBianchi.lean) | 321 | 15 |
| [Lattice74ToEinsteinCoreFamily.lean](../03_FORMALIZATION/D0/GRClosure/Lattice74ToEinsteinCoreFamily.lean) | 828 | 21 |
| [M1InvolutiveReturn.lean](../03_FORMALIZATION/D0/GRClosure/M1InvolutiveReturn.lean) | 47 | 4 |
| [M1RealizationBoundary.lean](../03_FORMALIZATION/D0/GRClosure/M1RealizationBoundary.lean) | 272 | 16 |
| [NonlinearADMWardBridge.lean](../03_FORMALIZATION/D0/GRClosure/NonlinearADMWardBridge.lean) | 187 | 6 |
| [NonlinearCurved4DGR.lean](../03_FORMALIZATION/D0/GRClosure/NonlinearCurved4DGR.lean) | 115 | 5 |
| [NonlinearMeshLift.lean](../03_FORMALIZATION/D0/GRClosure/NonlinearMeshLift.lean) | 40 | 3 |
| [ProbeLawConcreteActionLimit.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawConcreteActionLimit.lean) | 1082 | 15 |
| [ProbeLawExpPlaquetteBound.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawExpPlaquetteBound.lean) | 376 | 6 |
| [ProbeLawLatticeEq15.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawLatticeEq15.lean) | 228 | 7 |
| [ProbeLawNoncommutingExp.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawNoncommutingExp.lean) | 426 | 27 |
| [ProbeLawRiemannAndEndToEnd.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawRiemannAndEndToEnd.lean) | 969 | 18 |
| [ProbeLawRoughStability.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawRoughStability.lean) | 169 | 8 |
| [ProbeLawSmoothContinuumLimit.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawSmoothContinuumLimit.lean) | 212 | 8 |
| [ProbeLawZeroHypothesesEndToEnd.lean](../03_FORMALIZATION/D0/GRClosure/ProbeLawZeroHypothesesEndToEnd.lean) | 889 | 13 |
| [Q8EYMBianchi.lean](../03_FORMALIZATION/D0/GRClosure/Q8EYMBianchi.lean) | 53 | 9 |
| [R5CliffordFockDichotomy.lean](../03_FORMALIZATION/D0/GRClosure/R5CliffordFockDichotomy.lean) | 247 | 19 |
| [RAW216ConcreteClosureBridge.lean](../03_FORMALIZATION/D0/GRClosure/RAW216ConcreteClosureBridge.lean) | 766 | 19 |
| [RAW216StencilThreshold.lean](../03_FORMALIZATION/D0/GRClosure/RAW216StencilThreshold.lean) | 73 | 8 |
| [RNdSThermodynamicsExtremal.lean](../03_FORMALIZATION/D0/GRClosure/RNdSThermodynamicsExtremal.lean) | 182 | 18 |
| [RealizationPrototype.lean](../03_FORMALIZATION/D0/GRClosure/RealizationPrototype.lean) | 120 | 6 |
| [ReggeHomotopyBridge.lean](../03_FORMALIZATION/D0/GRClosure/ReggeHomotopyBridge.lean) | 1136 | 29 |
| [ReissnerNordstromDeSitterHorizons.lean](../03_FORMALIZATION/D0/GRClosure/ReissnerNordstromDeSitterHorizons.lean) | 273 | 17 |
| [SeeleyDeWittCurvature.lean](../03_FORMALIZATION/D0/GRClosure/SeeleyDeWittCurvature.lean) | 742 | 22 |
| [SpectralActionGaugeCurvature.lean](../03_FORMALIZATION/D0/GRClosure/SpectralActionGaugeCurvature.lean) | 123 | 11 |
| [SpectralActionRenormFlow.lean](../03_FORMALIZATION/D0/GRClosure/SpectralActionRenormFlow.lean) | 116 | 11 |
| [TwoLoopSMBetaInvariants.lean](../03_FORMALIZATION/D0/GRClosure/TwoLoopSMBetaInvariants.lean) | 92 | 9 |
| [TypedBridgeInterfaces.lean](../03_FORMALIZATION/D0/GRClosure/TypedBridgeInterfaces.lean) | 247 | 10 |
| [WittenPositiveMassAndJacobiCongruence.lean](../03_FORMALIZATION/D0/GRClosure/WittenPositiveMassAndJacobiCongruence.lean) | 257 | 8 |

## Interfaces selected for review

- [03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean](../03_FORMALIZATION/D0/Bridge/AdlerWeissBridge.lean)
- [03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean](../03_FORMALIZATION/D0/Bridge/GromovHausdorff.lean)
- [03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean](../03_FORMALIZATION/D0/Bridge/TomitaTakesakiBridge.lean)
- [03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean](../03_FORMALIZATION/D0/Geometry/ArchiveWeylDimensionVacuityNoGo.lean)
- [03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean](../03_FORMALIZATION/D0/Geometry/FiniteSpin2Dynamics.lean)
- [03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean](../03_FORMALIZATION/D0/Gravity/CriticalCollapseDSS.lean)
- [03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean](../03_FORMALIZATION/D0/Gravity/MacroEinsteinInterface.lean)
- [02_REGISTRY/gr_assembly/GRFinish.lean](../02_REGISTRY/gr_assembly/GRFinish.lean)
