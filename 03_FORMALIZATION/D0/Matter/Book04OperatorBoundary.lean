import D0.Matter.BaryonMultipletBoundary
import D0.Matter.MesonDefectTransferOrigin
import D0.Matter.HiggsScalarProjectorConstructive
import D0.Claims.HiggsYukawaBlock
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic

/-!
# Finite tests before a physical comparison

The comparison window and the interpretation of the transfer are external
inputs. Passing the matrix tests alone supplies no masses or condensate.
-/

namespace D0.Matter

open Matrix

structure MesonTransferOperator where
  edgeCount : ℕ
  lower : Matrix (Fin edgeCount) (Fin edgeCount) ℚ
  full : Matrix (MesonCarrier edgeCount 3) (MesonCarrier edgeCount 3) ℚ
  hasTransferWindow : Prop

/-- The operator must actually be the stated compression of the lower
part and the three lifted squares. -/
def HasMesonDefectTransferAlgebra (O : MesonTransferOperator) : Prop :=
  ∃ (support : MesonCarrier O.edgeCount 3 → Bool)
    (C V : Matrix (Fin O.edgeCount) (Fin O.edgeCount) ℚ) (F : Matrix (Fin 3) (Fin 3) ℚ),
    O.full = mesonDefectTransferOperator support O.lower (Cᵀ*C) (Vᵀ*V) (Fᵀ*F)

/-- Local test for separation by diagonal responses at a fixed edge.
Other spectral or mixing mechanisms require their own comparison. -/
def CanPromoteMesonMasses (O : MesonTransferOperator) : Prop :=
  O.lower.PosSemidef ∧ HasMesonDefectTransferAlgebra O ∧
  SeparatesMesonTransferChannels O.full ∧ O.hasTransferWindow

theorem promoted_meson_positive (O : MesonTransferOperator)
    (h : CanPromoteMesonMasses O) : O.full.PosSemidef := by
  obtain ⟨support, C, V, F, he⟩ := h.2.1
  rw [he]
  exact meson_transfer_psd support _ _ _ _ h.1

/-- A comparison window cannot restore generation dependence. -/
theorem bare_lift_insufficient (O : MesonTransferOperator)
    (h : O.full = liftEdge O.lower) : ¬ CanPromoteMesonMasses O := by
  intro hO
  exact lower_hodge_seed_not_meson_mass_operator O.lower (Gen := 3) (h ▸ hO.2.2.1)

/-- Six ordered walls, three internal labels and the proposed common seed. -/
def lowerHodge400SeedOnly : MesonTransferOperator where
  edgeCount := 6
  lower := 400 • (1 : Matrix (Fin 6) (Fin 6) ℚ)
  full := liftEdge (400 • (1 : Matrix (Fin 6) (Fin 6) ℚ))
  hasTransferWindow := False

theorem lower_hodge_400_cannot_promote_meson_masses :
    ¬ CanPromoteMesonMasses lowerHodge400SeedOnly :=
  bare_lift_insufficient _ rfl

theorem meson_mass_promotion_requires_chiral_flavour_vector_operator
    (O : MesonTransferOperator) :
    CanPromoteMesonMasses O →
      HasMesonDefectTransferAlgebra O ∧ O.hasTransferWindow :=
  fun h => ⟨h.2.1, h.2.2.2⟩

/-- The rational doublet and a declared two-term linear scale test. -/
structure HiggsYukawaProjectorBridge where
  projector : M2
  leg : Matrix (Fin 2) (Fin 1) ℚ
  extra : Matrix (Fin 2) (Fin 1) ℚ
  hasTransferConvention : Prop

def HasConstructiveScalarProjector (B : HiggsYukawaProjectorBridge) : Prop :=
  IntertwinesFrozenSU2 B.projector ∧ IsProjector B.projector ∧ B.projector ≠ 0

/-- Here the no-second-scale test is limited to the declared linear section.
It cannot detect calibration hidden in dimensionless input data. -/
def CanPromoteHiggsYukawaCore (B : HiggsYukawaProjectorBridge) : Prop :=
  HasConstructiveScalarProjector B ∧ B.projector * B.leg = B.leg ∧
  (∀ a b : ℚ, a • B.leg + b • B.extra = a • B.leg) ∧ B.hasTransferConvention

theorem higgs_section_iff (B : HiggsYukawaProjectorBridge) :
    CanPromoteHiggsYukawaCore B ↔
      B.projector = 1 ∧ B.extra = 0 ∧ B.hasTransferConvention := by
  unfold CanPromoteHiggsYukawaCore
  rw [D0.Claims.single_scale_iff]
  constructor
  · rintro ⟨⟨hc, hp, hn⟩, -, he⟩
    exact ⟨nonzero_gauge_idempotent_eq_identity _ hc hp hn, he⟩
  · rintro ⟨h,he⟩
    unfold HasConstructiveScalarProjector
    rw [h, Matrix.one_mul]
    exact ⟨⟨rank2_scalar_projector_exists.1, rank2_scalar_projector_exists.2.1,
      one_ne_zero⟩, rfl, he⟩

def missingScalarProjectorBridge : HiggsYukawaProjectorBridge :=
  ⟨0, D0.Claims.yLeg, 0, False⟩

theorem higgs_yukawa_requires_scalar_projector (B : HiggsYukawaProjectorBridge) :
    CanPromoteHiggsYukawaCore B → HasConstructiveScalarProjector B := fun h => h.1

theorem missing_scalar_projector_cannot_promote_higgs_yukawa_core :
    ¬ CanPromoteHiggsYukawaCore missingScalarProjectorBridge :=
  fun h => h.1.2.2 rfl

noncomputable def scalarFeedback (z u : ℝ) : ℝ :=
  -2 * Real.log (1 - z*u)

/-- Derive the first variation on the positive real domain. -/
theorem scalarFeedback_deriv {f : ℝ → ℝ} {x d z : ℝ}
    (hf : HasDerivAt f d x) (h : 0 < 1 - z * f x) :
    HasDerivAt (fun t => scalarFeedback z (f t)) (2*z*d / (1-z*f x)) x := by
  have hd := (((hf.const_mul z).const_sub 1).log h.ne').const_mul (-2)
  convert hd using 1
  ring

/-- The profile can encode any potential on any fixed carrier as long
as no independent rule restricts the profile. -/
theorem scalarFeedback_profile {X : Type} (V : X → ℝ) {z : ℝ} (hz : z ≠ 0) :
    ∃! f : X → ℝ, ∀ x, 0 < 1 - z * f x ∧ scalarFeedback z (f x) = V x := by
  let f := fun x => (1 - Real.exp (-V x / 2)) / z
  have arg (x) : 1 - z * f x = Real.exp (-V x / 2) := by
    dsimp [f]
    field_simp
    ring
  refine ⟨f, fun x => ?_, ?_⟩
  · unfold scalarFeedback
    rw [arg, Real.log_exp]
    exact ⟨Real.exp_pos _, by ring⟩
  · intro g hg
    funext x
    have he : Real.log (1 - z * g x) = -V x / 2 := by
      have h := (hg x).2
      unfold scalarFeedback at h
      linarith
    apply mul_left_cancel₀ hz
    have h := (Real.exp_log (hg x).1).symm
    rw [he, ← arg x] at h
    linarith

structure Book04OperatorBoundaryClosed where
  baryonBoundary : ¬ CanPromoteBaryonMultiplet nucleonLineOnlyBaryonOperator
  mesonBoundary : ¬ CanPromoteMesonMasses lowerHodge400SeedOnly
  higgsBoundary : ¬ CanPromoteHiggsYukawaCore missingScalarProjectorBridge

/-- Concrete Book 04 operator-boundary closure witness. -/
def book04OperatorBoundaryClosed : Book04OperatorBoundaryClosed where
  baryonBoundary := nucleon_line_cannot_promote_full_baryon_multiplet
  mesonBoundary := lower_hodge_400_cannot_promote_meson_masses
  higgsBoundary := missing_scalar_projector_cannot_promote_higgs_yukawa_core

/-- Final owner for the Book 04 meson/baryon/Higgs boundaries. -/
def book04_operator_boundaries_closed : Book04OperatorBoundaryClosed :=
  book04OperatorBoundaryClosed

end D0.Matter
