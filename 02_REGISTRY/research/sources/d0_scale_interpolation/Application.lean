import D0.Bridge.InterpretationSpine
import D0.GRClosure.TypedBridgeInterfaces
import Mathlib.Analysis.SpecialFunctions.ExpDeriv

set_option autoImplicit false

namespace D0Audit.Scale

open D0.Bridge D0.Condensed D0.GRClosure
noncomputable section

/-! The affine anchor in D0-RG-001 supplies a statement about β.  The
additional check concerns a *specified* real function on the same scale. -/

abbrev anchor (Λ g₀ c : ℝ) := golden_typedRGFlow.affineExample Λ g₀ c

def Fits (h : SmoothInterpolationAssumptions) (G : ℝ → ℝ) : Prop :=
  (∀ n : ℕ, ContDiff ℝ n G) ∧ ∀ k : ℤ, G (k : ℝ) = h.scale k

def Step (G : ℝ → ℝ) : Prop :=
  ∀ s : ℝ, G (s + 1) = G s / Real.goldenRatio

def Composes (G : ℝ → ℝ) : Prop :=
  ∀ s t : ℝ, G (s + t) = G s * G t / G 0

theorem phi_eq : D0.phi = Real.goldenRatio := rfl

theorem scale_zero (Λ : ℝ) : rgScale Λ 0 = Λ := by
  simp [rgScale]

theorem scale_smooth (Λ : ℝ) (n : ℕ) : ContDiff ℝ n (rgScale Λ) := by
  unfold rgScale
  simp only [Real.rpow_def_of_pos Real.goldenRatio_pos]
  fun_prop

/-- A new normalization changes the scale at zero. Both old RG readouts
are definitionally identical, including their successful β checks. -/
theorem reject_substitution (Λ Λ' g₀ c : ℝ) (hne : Λ' ≠ Λ) :
    rgReadoutFromAnchors (anchor Λ g₀ c) = rgReadoutFromAnchors (anchor Λ' g₀ c) ∧
    (rgReadoutFromAnchors (anchor Λ g₀ c)).smoothBridgeConditional ∧
    (∀ n : ℕ, ContDiff ℝ n (rgScale Λ')) ∧ Step (rgScale Λ') ∧
    rgScale Λ' 0 ≠ (anchor Λ g₀ c).scale 0 ∧
    ¬ Fits (anchor Λ g₀ c) (rgScale Λ') := by
  have bad : rgScale Λ' 0 ≠ phiScale Λ 0 := by
    simpa only [scale_zero, phiScale, neg_zero, zpow_zero, mul_one] using hne
  refine ⟨rfl, (rgReadoutFromAnchors (anchor Λ g₀ c)).smooth_bridge_conditional_ok,
    scale_smooth Λ', rgScale_step Λ', bad, ?_⟩
  intro h
  exact bad (by simpa only [Int.cast_zero] using h.2 0)

/-- For an arbitrary curve with the step law, a single comparison at
zero determines every integer reading, also on negative stages. -/
theorem samples_iff_zero (Λ : ℝ) {G : ℝ → ℝ} (step : Step G) :
    (∀ k : ℤ, G (k : ℝ) = phiScale Λ k) ↔ G 0 = Λ := by
  have next (i : ℤ) :
      G ((i + 1 : ℤ) : ℝ) = phiScale Λ (i + 1) ↔ G (i : ℝ) = phiScale Λ i := by
    rw [Int.cast_add, Int.cast_one, step (i : ℝ), phi_scale_step, phi_eq, ← div_eq_mul_inv]
    exact div_left_inj' Real.goldenRatio_pos.ne'
  constructor
  · intro h
    simpa [phiScale] using h 0
  · intro h k
    refine Int.inductionOn' (motive := fun i => G (i : ℝ) = phiScale Λ i) k 0 ?_ ?_ ?_
    · simpa [phiScale] using h
    · exact fun i _ ih => (next i).mpr ih
    · intro i _ ih
      exact (next (i - 1)).mp (by simpa using ih)

/-- Convert the real power at an integer into exactly the library's zpow. -/
theorem scale_sample (Λ : ℝ) (k : ℤ) : rgScale Λ k = phiScale Λ k := by
  unfold rgScale phiScale
  rw [phi_eq, ← Real.rpow_intCast, Int.cast_neg]

theorem standard_fits (Λ g₀ c : ℝ) : Fits (anchor Λ g₀ c) (rgScale Λ) :=
  ⟨scale_smooth Λ, scale_sample Λ⟩

/-- A refinement of the record. No old proof or field is replaced by a
fresh equivalence, and G is fixed before the check is made. -/
def attach (h : SmoothInterpolationAssumptions) (G : ℝ → ℝ) (ok : Fits h G) :
    SmoothInterpolationAssumptions :=
  { h with
    interpolation_exists := h.interpolation_exists ∧ Fits h G
    interpolation_valid := ⟨h.interpolation_valid, ok⟩ }

theorem retained (h : SmoothInterpolationAssumptions) (G : ℝ → ℝ) (ok : Fits h G) :
    let h' := attach h G ok
    h'.Coupling = h.Coupling ∧ h'.scale = h.scale ∧ h'.beta = h.beta ∧
      h'.interpolation_exists = (h.interpolation_exists ∧ Fits h G) ∧
      h'.interpolation_valid = And.intro h.interpolation_valid ok :=
  ⟨rfl, rfl, rfl, rfl, rfl⟩

theorem readout (h : SmoothInterpolationAssumptions) (G : ℝ → ℝ) (ok : Fits h G) :
    h.interpolation_exists ∧ Fits h G :=
  (rgReadoutFromAnchors (attach h G ok)).smooth_bridge_conditional_ok

def geometricInput (Λ g₀ c : ℝ) : SmoothInterpolationAssumptions :=
  attach (anchor Λ g₀ c) (rgScale Λ) (standard_fits Λ g₀ c)

def bundle (Λ g₀ c : ℝ) (P : Prop) (hP : P) : InterpretationPackage :=
  interpretationPackageFromAnchors (geometricInput Λ g₀ c) P hP

/-- The general coherence theorem still receives every other input. -/
theorem coherent (core : DimensionlessCoreTraces) (si : ExternalSICalibration)
    (Λ g₀ c : ℝ) (noContinuumPromotion : Prop) (hP : noContinuumPromotion) :
    interpretationSpineCoherenceContract
      {core := core, package := bundle Λ g₀ c noContinuumPromotion hP, siCalibration := si} :=
  interpretation_package_from_existing_anchors_coherent
    core si (geometricInput Λ g₀ c) noContinuumPromotion hP

/-- Both pieces are projected from the package field, not supplied as
additional hypotheses of the extraction. -/
theorem extract (Λ g₀ c : ℝ) (P : Prop) (hP : P) (k : ℤ) :
    (∀ n : ℕ, ContDiff ℝ n (rgScale Λ)) ∧
    rgScale Λ (k : ℝ) = (anchor Λ g₀ c).scale k ∧
    discreteGoldenBeta (affineCoupling g₀ c) k = smoothBetaFromDeriv c := by
  have evidence : (anchor Λ g₀ c).interpolation_exists ∧ Fits (anchor Λ g₀ c) (rgScale Λ) :=
    (bundle Λ g₀ c P hP).rg.smooth_bridge_conditional_ok
  exact ⟨evidence.2.1, evidence.2.2 k, evidence.1 k⟩

/-! What makes the scale unique? -/

theorem scale_pos {Λ : ℝ} (hΛ : 0 < Λ) (s : ℝ) : 0 < rgScale Λ s :=
  mul_pos hΛ (Real.rpow_pos_of_pos Real.goldenRatio_pos _)

/-- Identify all freedom left by the step law before choosing an example.
The integer readings constrain the periodic ratio at zero only. -/
theorem step_iff_periodic_ratio {Λ : ℝ} (hΛ : 0 < Λ) (G : ℝ → ℝ) :
    Step G ↔ Function.Periodic (fun s => G s / rgScale Λ s) 1 := by
  have nz := Real.goldenRatio_pos.ne'
  constructor
  · intro step s
    change G (s + 1) / rgScale Λ (s + 1) = G s / rgScale Λ s
    rw [step s, rgScale_step, div_div_div_cancel_right₀ nz]
  · intro periodic s
    have same : G (s + 1) / rgScale Λ (s + 1) = G s / rgScale Λ s := periodic s
    rw [rgScale_step] at same
    apply (div_left_inj' (div_ne_zero (scale_pos hΛ s).ne' nz)).mp
    rw [div_div_div_cancel_right₀ nz]
    exact same

theorem scale_composes {Λ : ℝ} (hΛ : 0 < Λ) : Composes (rgScale Λ) := by
  intro s t
  rw [scale_zero]
  unfold rgScale
  rw [neg_add, Real.rpow_add Real.goldenRatio_pos]
  field_simp

/-- The general uniqueness lemma requests positivity everywhere. On this
domain it follows from composition and positivity at the initial stage. -/
theorem positive_of_composition {G : ℝ → ℝ} (hz : 0 < G 0) (law : Composes G) :
    ∀ s, 0 < G s := by
  intro s
  have hn : G (s / 2) ≠ 0 := by
    intro h
    have back := law (s / 2) (-(s / 2))
    rw [add_neg_cancel, h, zero_mul, zero_div] at back
    exact hz.ne' back
  rw [← add_halves s, law (s / 2) (s / 2)]
  exact div_pos (mul_self_pos.mpr hn) hz

/-- Only continuity, two readings and composition are used here.
The four inputs of goldenRG_semigroup_unique are exhibited separately. -/
theorem unique_of_two_readings {Λ : ℝ} (hΛ : 0 < Λ) {G : ℝ → ℝ}
    (cont : Continuous G) (zero : G 0 = Λ) (one : G 1 = Λ / Real.goldenRatio)
    (law : Composes G) : G = rgScale Λ := by
  have pos : ∀ s, 0 < G s := positive_of_composition (by rwa [zero]) law
  have step : G 1 = G 0 / Real.goldenRatio := by rw [zero, one]
  have result := goldenRG_semigroup_unique G cont pos law step
  rw [zero] at result
  exact funext result

/-- Necessity and sufficiency for a specified, smooth sampled scale.
No extra readings at nonintegral times are imported into Fits. -/
theorem composition_iff {Λ g₀ c : ℝ} (hΛ : 0 < Λ) {G : ℝ → ℝ}
    (ok : Fits (anchor Λ g₀ c) G) : Composes G ↔ G = rgScale Λ := by
  constructor
  · intro law
    have zero : G 0 = Λ := by
      simpa only [Int.cast_zero, scale_zero] using (ok.2 0).trans (scale_sample Λ 0).symm
    have one : G 1 = Λ / Real.goldenRatio := by
      have a := (ok.2 1).trans (scale_sample Λ 1).symm
      have b := rgScale_step Λ 0
      rw [Int.cast_one] at a
      rw [zero_add, scale_zero] at b
      exact a.trans b
    exact unique_of_two_readings hΛ (ok.1 0).continuous zero one law
  · rintro rfl
    exact scale_composes hΛ

/-- Keep every unit step but allow a positive periodic factor. -/
def modulated (Λ s : ℝ) : ℝ :=
  rgScale Λ s * (1 + aliasedCoupling 0 0 1 s ^ 2)

theorem modulated_fits (Λ g₀ c : ℝ) : Fits (anchor Λ g₀ c) (modulated Λ) := by
  constructor
  · intro n
    have smooth := scale_smooth Λ n
    unfold modulated aliasedCoupling
    fun_prop
  · intro k
    unfold modulated
    rw [aliasedCoupling_eq_at_int, scale_sample]
    simp [affineCoupling, anchor, TypedGoldenRGFlow.affineExample]

theorem modulated_step (Λ : ℝ) : Step (modulated Λ) := by
  intro s
  have periodic : aliasedCoupling 0 0 1 (s + 1) = aliasedCoupling 0 0 1 s := by
    simp only [aliasedCoupling, zero_mul, zero_add, one_mul]
    rw [mul_add, mul_one, Real.sin_add_two_pi]
  unfold modulated
  rw [rgScale_step, periodic]
  ring

theorem modulated_pos {Λ : ℝ} (hΛ : 0 < Λ) (s : ℝ) : 0 < modulated Λ s :=
  mul_pos (scale_pos hΛ s) (add_pos_of_pos_of_nonneg zero_lt_one (sq_nonneg _))

theorem quarter_distinguishes {Λ : ℝ} (hΛ : 0 < Λ) :
    rgScale Λ (1/4) < modulated Λ (1/4) := by
  have quarter : aliasedCoupling 0 0 1 (1/4) = 1 := by
    unfold aliasedCoupling
    rw [show 2 * Real.pi * (1 / 4) = Real.pi / 2 by ring, Real.sin_pi_div_two]
    ring
  unfold modulated
  rw [quarter]
  linarith [scale_pos hΛ (1/4)]

theorem modulated_not_composing {Λ : ℝ} (hΛ : 0 < Λ) : ¬ Composes (modulated Λ) := by
  intro law
  have same := (composition_iff hΛ (modulated_fits Λ 0 0)).mp law
  exact (quarter_distinguishes hΛ).ne' (congrFun same (1/4))

/-- Refutation by an identical retained record. The decoder may depend
on the fixed Λ, g₀, c. It has no separate access to the curve. -/
theorem no_quarter_decoder {Λ : ℝ} (hΛ : 0 < Λ) (g₀ c : ℝ) :
    ¬ ∃ decode : (ℤ → ℝ) → ℝ, ∀ G : ℝ → ℝ,
      Fits (anchor Λ g₀ c) G → (∀ s, 0 < G s) → Step G →
      decode (fun k : ℤ => G k) = G (1/4) := by
  rintro ⟨decode, reads⟩
  have a := standard_fits Λ g₀ c
  have b := modulated_fits Λ g₀ c
  have same : (fun k : ℤ => rgScale Λ k) = (fun k : ℤ => modulated Λ k) :=
    funext fun k => (a.2 k).trans (b.2 k).symm
  have left := reads _ a (scale_pos hΛ) (rgScale_step Λ)
  have right := reads _ b (modulated_pos hΛ) (modulated_step Λ)
  exact (quarter_distinguishes hΛ).ne (left.symm.trans ((congrArg decode same).trans right))

/-! The derivative of the coupling is a different comparison. -/

/-- Keep the geometric scale fixed. For every requested derivative d
a smooth coupling has the same samples and the same packaged finite β. -/
theorem prescribed_coupling (Λ g₀ c d : ℝ) (P : Prop) (hP : P) :
    ∃ A : ℝ, (∀ n : ℕ, ContDiff ℝ n (aliasedCoupling g₀ c A)) ∧ ∀ k : ℤ,
      rgScale Λ (k : ℝ) = (anchor Λ g₀ c).scale k ∧
      aliasedCoupling g₀ c A k = affineCoupling g₀ c k ∧
      discreteGoldenBeta (aliasedCoupling g₀ c A) k = smoothBetaFromDeriv c ∧
      HasDerivAt (aliasedCoupling g₀ c A) d (k : ℝ) := by
  obtain ⟨A, samples⟩ := goldenRG_prescribed_derivative g₀ c d
  refine ⟨A, ?_, ?_⟩
  · intro n
    unfold aliasedCoupling
    fun_prop
  · intro k
    have entry := extract Λ g₀ c P hP k
    have same := (goldenRG_periodic_aliasing_nogo g₀ c A k).2.1
    exact ⟨entry.2.1, (samples k).1, same.trans entry.2.2, (samples k).2⟩

theorem smooth_beta_injective : Function.Injective smoothBetaFromDeriv := by
  intro d c equal
  exact neg_injective ((div_left_inj' log_goldenRatio_pos.ne').mp equal)

end
end D0Audit.Scale
