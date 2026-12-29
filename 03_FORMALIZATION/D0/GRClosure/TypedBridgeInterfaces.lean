import D0.Bridge.ConnesReconstructionBridge
import D0.Bridge.RieffelGHPBridge
import D0.Bridge.SmoothMetricBridge
import D0.Bridge.LorentzBridge
import D0.Bridge.PhiDiscreteRG
import D0.Bridge.DixmierTraceBridge
import D0.GRClosure.ConnesSpectralTripleTorus
import D0.Condensed.LatremoliereBridgePropinquity
import D0.Condensed.CoframeCovarianceTower
import D0.GRClosure.HeatTraceWeylAsymptotics
import D0.GRClosure.SeeleyDeWittCurvature
import D0.GRClosure.CliffordSpinLorentz
import D0.Condensed.GoldenRGFlow
import D0.GRClosure.R5CliffordFockDichotomy

/-!
# Track 21A. Seven records of example calculations

Research draft. Each field states a particular lemma or supplies its data.
The final conjunction gives seven independent inhabitants, potentially on
different carriers. It does not assemble a common physical object.

Six earlier records accept arbitrary propositions with proofs. Changing the
proposition in a field such as `metricEqualsSpectrum` or `lorentzSignature`
changes what is proved. The `toLegacy` functions below demonstrate that lack
of constraints by putting the displayed equalities or bounds in those fields.
The field names cannot turn a symbol norm estimate into metric recovery
or a nonzero series coefficient into a spacetime signature.

The seventh case uses the corrected integer-to-real scale and the existing
affine beta identity. It leaves interpolation of general data open. The
historical declaration from revision `49a73abd4` is tested at its old type.
None of these examples changes the assumptions ledger or the GR assembly.
-/

namespace D0.GRClosure

open Filter Topology D0.GRClosure.SeeleyDeWittCurvature
open scoped Matrix.Norms.Frobenius

/-! ## Part 1: Six unrestricted propositions and a historical scale field -/

theorem legacy_connes_stub_trivial : Nonempty D0.Bridge.ConnesReconstruction :=
  ⟨⟨True, True, trivial, trivial⟩⟩

theorem legacy_rieffel_stub_trivial : Nonempty D0.Bridge.RieffelGHPContinuum :=
  ⟨⟨True, True, trivial, trivial⟩⟩

theorem legacy_covariance_stub_trivial : Nonempty D0.Bridge.CovarianceSystem :=
  ⟨⟨True, True, trivial, trivial⟩⟩

theorem legacy_heattrace_stub_trivial : Nonempty D0.Bridge.HeatTraceWeylAssumptions :=
  ⟨⟨True, True, True, trivial, trivial, trivial⟩⟩

theorem legacy_lorentz_stub_trivial : Nonempty D0.Bridge.LorentzBridgeAssumptions :=
  ⟨⟨True, True, trivial, trivial⟩⟩

/-- With no import for the two notations, the historical field quantified over
arbitrary types. The choice `Unit → Empty` rules out such a field. -/
theorem former_polymorphic_scale_uninhabited : IsEmpty (∀ {A B : Type}, A → B) :=
  ⟨fun f => (f Unit.unit : Empty).elim⟩

theorem legacy_dixmier_stub_trivial : Nonempty D0.Bridge.DixmierResidue :=
  ⟨⟨True, True, trivial, trivial⟩⟩

/-! ## Part 2: Seven records with specified fields -/

/-- First-order and norm tests on the given differential algebra.
No bare `Prop` slots: carries the concrete grading `γ₅`, Dirac commutators, exact first-order
condition `[[D, a], b] = 0`, and Frobenius regularity bound. -/
structure TypedConnesSpectralTriple where
  grading : Matrix (Fin 4) (Fin 4) ℂ
  grading_sq : grading * grading = 1
  grading_trace_zero : grading.trace = 0
  grading_anticomm : ∀ μ : Fin 4, grading * diracGamma μ + diracGamma μ * grading = 0
  first_order : ∀ (A : DiffAlg4) (a b : A.Carrier) (ψ : Fin 4 → A.Carrier),
    (fun i => diracComm A a (spinorMul A b ψ) i - spinorMul A b (diracComm A a ψ) i) = 0
  regularity_bound : ∀ (da : Fin 4 → ℂ) (M : ℝ),
    (∀ μ : Fin 4, ‖da μ‖ ≤ M) → ‖diracCommSymbol da‖ ≤ M * ∑ μ : Fin 4, ‖diracGamma μ‖

/-- Convergence of the specified scalar grid bound for a fixed bundle. -/
structure TypedLatremolierePropinquity where
  bundle : D0.Condensed.CurvedFiberBundle
  bridge_tendsto_zero :
    Tendsto (fun L : ℕ => (D0.Condensed.curvedStageBridge bundle L).length) atTop (𝓝 0)
  cauchy_bound : ∀ L M : ℕ,
    ((D0.Condensed.curvedStageBridge bundle L).comp
      (D0.Condensed.curvedStageBridge bundle M)).length ≤
      bundle.cMax * (Real.pi * (1 / (L : ℝ) + 1 / (M : ℝ)))

/-- Milnor shift and preservation of the supplied uniform determinant bound. -/
structure TypedCovarianceTower where
  lim1_vanishes : ∀ T : LightProfinite.{0},
    Function.Surjective (D0.Condensed.coframeCovTower T).milnorShift
  lorentzian_limit_preserved :
    ∀ (A : ℕ → Matrix (Fin 4) (Fin 4) ℝ) (A_lim : Matrix (Fin 4) (Fin 4) ℝ)
      {c : ℝ}, 0 < c →
      (∀ n, (A n).IsSymm) →
      (∀ n, (A n).det ≤ -(c ^ 2)) →
      (∀ i j, Tendsto (fun n => A n i j) atTop (𝓝 (A_lim i j))) →
      A_lim.IsSymm ∧ A_lim.det ≤ -(c ^ 2) ∧ A_lim.det < 0

/-- Cutoff limit, power-law comparison and second coefficient of the given series. -/
structure TypedCurvedHeatTrace where
  radius : ℝ
  radius_pos : 0 < radius
  car_zero_mode_limit : ∀ K : ℕ, Tendsto (heatCAR K) atTop (𝓝 16)
  weyl_dim_unique : ∀ {t : ℝ}, 0 < t → t ≠ 1 → ∀ D : ℕ,
    t ^ (-(D : ℝ) / 2) = t ^ (-2 : ℝ) ↔ D = 4
  seeley_dewitt_a2_asymptotic :
    Tendsto (fun t : ℝ => ((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 radius t - a0S4 radius) / t)
      (𝓝[>] 0) (𝓝 (a2S4 radius))
  seeley_dewitt_a2_nonzero : a2S4 radius ≠ 0

/-- Clifford identities, determinant preservation, a trace bound and kernel. Surjectivity is open here. -/
structure TypedLorentzSpinCover where
  clifford_anticomm : ∀ μ ν : Fin 4,
    diracGamma μ * diracGamma ν + diracGamma ν * diracGamma μ =
      (2 * etaDiag μ ν) • (1 : Matrix (Fin 4) (Fin 4) ℂ)
  preserves_minkowski : ∀ (A : Matrix (Fin 2) (Fin 2) ℂ), A.det = 1 → ∀ v : Fin 4 → ℝ,
    (sl2cAct A (hermVec v)).det = (minkowskiQuad v : ℂ)
  orthochronous : ∀ (A : Matrix (Fin 2) (Fin 2) ℂ), A.det = 1 →
    2 ≤ ((sl2cAct A 1).trace).re
  double_cover_kernel : ∀ (A : Matrix (Fin 2) (Fin 2) ℂ), A.det = 1 →
    ((∀ v : Fin 4 → ℝ, sl2cAct A (hermVec v) = hermVec v) ↔ (A = 1 ∨ A = -1))

/-- Positive continuous semigroup and affine beta calculation. -/
structure TypedGoldenRGFlow where
  semigroup_unique : ∀ (G : ℝ → ℝ),
    Continuous G → (∀ s, 0 < G s) → (∀ s t, G (s + t) = G s * G t / G 0) →
    G 1 = G 0 / Real.goldenRatio → ∀ s : ℝ, G s = D0.Condensed.rgScale (G 0) s
  affine_beta_exact : ∀ (g₀ c : ℝ) (k : ℤ),
    D0.Condensed.discreteGoldenBeta (D0.Condensed.affineCoupling g₀ c) k =
      D0.Condensed.smoothBetaFromDeriv c

/-- Exact scalar identities and a multiplicity ambiguity. No operator trace is constructed. -/
structure TypedDixmierBoundary where
  clifford_fock_sum : ((2 : ℝ) ^ 11) / (1 - (Real.goldenRatio⁻¹) ^ 3) =
    1024 * Real.goldenRatio ^ 2
  intrinsic_target : ((6 : ℚ) / 5) * 2 ^ 11 = 12288 / 5
  trace_gram_det :
    goldenTrace 1 0 * goldenTrace 1 1 - goldenTrace 0 1 * goldenTrace 0 1 = 5
  v7_selection_boundary : ∀ m : ℕ,
    (6 * (((1 : ℚ) / 5) / (2 : ℚ) ^ m)) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ (7 + m)) = 12288 / 5 ∧
    (1 ≤ m → 7 + m ≠ 7)

/-! ## Part 3: Examples and the limits of packaging arbitrary propositions -/

noncomputable def torus4D_typedConnes : TypedConnesSpectralTriple where
  grading := gamma5
  grading_sq := gamma5_sq
  grading_trace_zero := gamma5_trace_zero
  grading_anticomm := gamma5_anticomm_diracGamma
  first_order := connes_first_order_exact
  regularity_bound := norm_diracCommSymbol_le

def TypedConnesSpectralTriple.toLegacy (h : TypedConnesSpectralTriple) :
    D0.Bridge.ConnesReconstruction where
  d0FiniteSpectralTriple := h.grading * h.grading = 1 ∧
    ∀ (A : DiffAlg4) (a b : A.Carrier) (ψ : Fin 4 → A.Carrier),
      (fun i => diracComm A a (spinorMul A b ψ) i - spinorMul A b (diracComm A a ψ) i) = 0
  metricEqualsSpectrum := ∀ (da : Fin 4 → ℂ) (M : ℝ),
    (∀ μ : Fin 4, ‖da μ‖ ≤ M) → ‖diracCommSymbol da‖ ≤ M * ∑ μ : Fin 4, ‖diracGamma μ‖
  d0Witness := ⟨h.grading_sq, h.first_order⟩
  cited := h.regularity_bound

noncomputable def curvedCAR_typedPropinquity (B : D0.Condensed.CurvedFiberBundle) :
    TypedLatremolierePropinquity where
  bundle := B
  bridge_tendsto_zero := D0.Condensed.curvedStageBridge_tendsto_zero B
  cauchy_bound := D0.Condensed.curvedStageBridge_cauchy_length B

def TypedLatremolierePropinquity.toLegacy (h : TypedLatremolierePropinquity) :
    D0.Bridge.RieffelGHPContinuum where
  d0FiniteInternalQuantumMetric := ∀ L M : ℕ,
    ((D0.Condensed.curvedStageBridge h.bundle L).comp
      (D0.Condensed.curvedStageBridge h.bundle M)).length ≤
      h.bundle.cMax * (Real.pi * (1 / (L : ℝ) + 1 / (M : ℝ)))
  ghpCauchyConvergesToSmooth :=
    Tendsto (fun L : ℕ => (D0.Condensed.curvedStageBridge h.bundle L).length) atTop (𝓝 0)
  d0Witness := h.cauchy_bound
  cited := h.bridge_tendsto_zero

def coframe4D_typedCovariance : TypedCovarianceTower where
  lim1_vanishes := D0.Condensed.coframeCovTower_lim1_vanishes
  lorentzian_limit_preserved := fun A A_lim _ hc hS hD hL =>
    D0.Condensed.lorentzian_limit_det_le_neg_sq A A_lim hc hS hD hL

def TypedCovarianceTower.toLegacy (h : TypedCovarianceTower) :
    D0.Bridge.CovarianceSystem where
  compatible := ∀ T : LightProfinite.{0},
    Function.Surjective (D0.Condensed.coframeCovTower T).milnorShift
  nondegenerate :=
    ∀ (A : ℕ → Matrix (Fin 4) (Fin 4) ℝ) (A_lim : Matrix (Fin 4) (Fin 4) ℝ)
      {c : ℝ}, 0 < c →
      (∀ n, (A n).IsSymm) →
      (∀ n, (A n).det ≤ -(c ^ 2)) →
      (∀ i j, Tendsto (fun n => A n i j) atTop (𝓝 (A_lim i j))) →
      A_lim.IsSymm ∧ A_lim.det ≤ -(c ^ 2) ∧ A_lim.det < 0
  compatibleProof := h.lim1_vanishes
  nondegenerateProof := h.lorentzian_limit_preserved

lemma a2S4_ne_zero (r : ℝ) (hr : 0 < r) : a2S4 r ≠ 0 := by
  unfold a2S4 scalarCurvatureS4 volumeS4
  have hrne : r ≠ 0 := ne_of_gt hr
  have hval : -(1 / 3 : ℝ) * (12 / r ^ 2) * (8 * Real.pi ^ 2 / 3 * r ^ 4) =
      -(32 * Real.pi ^ 2 / 3) * r ^ 2 := by
    field_simp [hrne]; ring
  rw [hval]
  have hpos : 0 < (32 * Real.pi ^ 2 / 3) * r ^ 2 := by positivity
  linarith

noncomputable def curved4D_typedHeatTrace (r : ℝ) (hr : 0 < r) : TypedCurvedHeatTrace where
  radius := r
  radius_pos := hr
  car_zero_mode_limit := heatCAR_tendsto_sixteen
  weyl_dim_unique := fun ht hne D => weyl_dimension_unique_four ht hne D
  seeley_dewitt_a2_asymptotic := dirac_S4_seeley_dewitt_a2 r hr
  seeley_dewitt_a2_nonzero := a2S4_ne_zero r hr

def TypedCurvedHeatTrace.toLegacy (h : TypedCurvedHeatTrace) :
    D0.Bridge.HeatTraceWeylAssumptions where
  heatTraceConverges :=
    Tendsto (fun t : ℝ => ((4 * Real.pi * t) ^ 2 * diracHeatTraceS4 h.radius t - a0S4 h.radius) / t)
      (𝓝[>] 0) (𝓝 (a2S4 h.radius))
  fourDimensionalWeyl := ∀ {t : ℝ}, 0 < t → t ≠ 1 → ∀ D : ℕ,
    t ^ (-(D : ℝ) / 2) = t ^ (-2 : ℝ) ↔ D = 4
  lorentzSignature := a2S4 h.radius ≠ 0
  convergenceProof := h.seeley_dewitt_a2_asymptotic
  weylProof := h.weyl_dim_unique
  signatureProof := h.seeley_dewitt_a2_nonzero

def sl2c_typedLorentzCover : TypedLorentzSpinCover where
  clifford_anticomm := dirac_clifford_anticomm
  preserves_minkowski := sl2c_preserves_minkowski_quad
  orthochronous := sl2c_orthochronous
  double_cover_kernel := sl2c_double_cover_kernel

def TypedLorentzSpinCover.toLegacy (h : TypedLorentzSpinCover) :
    D0.Bridge.LorentzBridgeAssumptions where
  macroLimitExists := ∀ μ ν : Fin 4,
    diracGamma μ * diracGamma ν + diracGamma ν * diracGamma μ =
      (2 * etaDiag μ ν) • (1 : Matrix (Fin 4) (Fin 4) ℂ)
  spinCoverIntegrates := ∀ (A : Matrix (Fin 2) (Fin 2) ℂ), A.det = 1 →
    ((∀ v : Fin 4 → ℝ, sl2cAct A (hermVec v) = hermVec v) ↔ (A = 1 ∨ A = -1))
  macroLimitProof := h.clifford_anticomm
  spinProof := h.double_cover_kernel

def golden_typedRGFlow : TypedGoldenRGFlow where
  semigroup_unique := D0.Condensed.goldenRG_semigroup_unique
  affine_beta_exact := D0.Condensed.goldenRG_affine_beta_exact

/-- Particular instance using the original scale and the affine derivative.
Neither the discrete samples alone nor the record forces this trajectory. -/
noncomputable def TypedGoldenRGFlow.affineExample (h : TypedGoldenRGFlow)
    (Λ g₀ c : ℝ) : D0.Bridge.SmoothInterpolationAssumptions where
  Coupling := ℝ
  scale := D0.Bridge.phiScale Λ
  beta := fun _ => D0.Condensed.smoothBetaFromDeriv c
  interpolation_exists := ∀ k : ℤ,
    D0.Condensed.discreteGoldenBeta (D0.Condensed.affineCoupling g₀ c) k =
      D0.Condensed.smoothBetaFromDeriv c
  interpolation_valid := h.affine_beta_exact g₀ c

/-- A nonempty input to the original conditional readout, with its actual scale. -/
theorem typedGoldenRGFlow_affine_readout (Λ g₀ c : ℝ) (k : ℤ) :
    let h := golden_typedRGFlow.affineExample Λ g₀ c
    h.scale (k + 1) = h.scale k * D0.phi⁻¹ ∧ h.interpolation_exists :=
  ⟨D0.Bridge.phi_scale_step Λ k,
   D0.Bridge.phi_rg_bridge_conditional (golden_typedRGFlow.affineExample Λ g₀ c)⟩

def r5_typedDixmierBoundary : TypedDixmierBoundary where
  clifford_fock_sum := r5_clifford_fock_exact_sum
  intrinsic_target := r5_intrinsic_target_exact
  trace_gram_det := golden_trace_gram_det.2.2.2
  v7_selection_boundary := r5_v7_selection_nogo

def TypedDixmierBoundary.toLegacy (h : TypedDixmierBoundary) :
    D0.Bridge.DixmierResidue where
  d0CliffordFockCandidate :=
    ((2 : ℝ) ^ 11) / (1 - (Real.goldenRatio⁻¹) ^ 3) = 1024 * Real.goldenRatio ^ 2
  dixmierResidueRecoversFockMultiplicity :=
    ∀ m : ℕ,
      (6 * (((1 : ℚ) / 5) / (2 : ℚ) ^ m)) * ((2 : ℚ) ^ 4 * (2 : ℚ) ^ (7 + m)) = 12288 / 5 ∧
      (1 ≤ m → 7 + m ≠ 7)
  d0Witness := h.clifford_fock_sum
  cited := h.v7_selection_boundary

/-! ## Part 4: Product of example statements -/

/-- Canonical unit curved bundle witness for `TypedLatremolierePropinquity`. -/
noncomputable def unitCurvedFiberBundle : D0.Condensed.CurvedFiberBundle where
  cMin := 1
  cMax := 1
  cMin_pos := zero_lt_one
  cMin_le_cMax := le_rfl
  scale := fun _ => 1
  scale_ge := fun _ => le_rfl
  scale_le := fun _ => le_rfl
  diracFib := fun _ => 0

/-- Seven separate examples and three controls for those examples.
The historical theorem name denotes inhabitation of these local types only. -/
theorem all_seven_classA_typed_interfaces_closed :
    Nonempty TypedConnesSpectralTriple ∧
    Nonempty TypedLatremolierePropinquity ∧
    Nonempty TypedCovarianceTower ∧
    Nonempty TypedCurvedHeatTrace ∧
    Nonempty TypedLorentzSpinCover ∧
    Nonempty TypedGoldenRGFlow ∧
    Nonempty TypedDixmierBoundary ∧
    -- Controls under the indicated hypotheses:
    (∀ (O : SecondOrderOp ℂ) (a b : ℂ),
      O.deriv a ≠ 0 → O.deriv b ≠ 0 → doubleCommAtOne O a b ≠ 0) ∧
    (∀ e : Matrix (Fin 4) (Fin 4) ℝ, e.det = 0 → (D0.Condensed.coframeMetric e).det = 0) ∧
    Tendsto (fun r : ℝ => a2S4 r / volumeS4 r) atTop (𝓝 0) :=
  ⟨⟨torus4D_typedConnes⟩,
   ⟨curvedCAR_typedPropinquity unitCurvedFiberBundle⟩,
   ⟨coframe4D_typedCovariance⟩,
   ⟨curved4D_typedHeatTrace 1 zero_lt_one⟩,
   ⟨sl2c_typedLorentzCover⟩,
   ⟨golden_typedRGFlow⟩,
   ⟨r5_typedDixmierBoundary⟩,
   second_order_violates_connes_first_order,
   D0.Condensed.coframeMetric_singular_det_zero,
   flat_limit_curvature_density_zero.2⟩

end D0.GRClosure
