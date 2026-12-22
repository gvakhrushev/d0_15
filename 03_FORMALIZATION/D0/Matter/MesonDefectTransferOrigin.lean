import D0.Matter.MesonDefectTransferAlgebra
import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.Tactic

namespace D0.Matter

/-- A column-positive response induced by `A^T A`. -/
def PositiveColumnResponse {I : Type} [Fintype I]
    (A : Matrix I I Rat) : Prop :=
  forall j : I, 0 <=
    Finset.univ.sum (fun i : I => A i j * A i j)

/-- Every finite defect matrix induces a positive `A^T A` column response. -/
theorem positive_column_response_of_matrix {I : Type} [Fintype I]
    (A : Matrix I I Rat) :
    PositiveColumnResponse A := by
  intro j
  exact Finset.sum_nonneg (fun i _ => mul_self_nonneg (A i j))

/-- The diagonal meson support projector is idempotent. -/
theorem meson_support_projector_idempotent
    {E Gen : Nat}
    [Fintype (MesonCarrier E Gen)] [DecidableEq (MesonCarrier E Gen)]
    (support : MesonCarrier E Gen -> Bool) :
    mesonSupportProjector support * mesonSupportProjector support =
      mesonSupportProjector support := by
  ext x y
  by_cases hxy : x = y
  · subst y
    by_cases hs : support x <;>
      simp [mesonSupportProjector, Matrix.mul_apply, hs]
  · simp [mesonSupportProjector, Matrix.mul_apply, hxy]

/-- The meson carrier is explicitly edge support times generation index. -/
theorem meson_support_projector_separates_from_baryon_support
    (E Gen : Nat) :
    MesonCarrier E Gen = Prod (Fin E) (Fin Gen) := by
  rfl

/-- Chiral defect responses enter as positive finite responses. -/
theorem chiral_defect_positive_response {E : Nat}
    (Gamma_chi : Matrix (Fin E) (Fin E) Rat) :
    PositiveColumnResponse Gamma_chi :=
  positive_column_response_of_matrix Gamma_chi

/-- Flavour defect responses enter as positive finite responses. -/
theorem flavour_defect_positive_response {Gen : Nat}
    (F_fl : Matrix (Fin Gen) (Fin Gen) Rat) :
    PositiveColumnResponse F_fl :=
  positive_column_response_of_matrix F_fl

/-- Vector/spin edge defects enter as positive finite responses. -/
theorem vector_spin_defect_positive_response {E : Nat}
    (V_sp : Matrix (Fin E) (Fin E) Rat) :
    PositiveColumnResponse V_sp :=
  positive_column_response_of_matrix V_sp

open Matrix

private theorem square_psd {I : Type} [Fintype I] (A : Matrix I I ℚ) :
    (Aᵀ * A).PosSemidef := by
  change (Aᴴ * A).PosSemidef
  refine .of_dotProduct_mulVec_nonneg (isHermitian_conjTranspose_mul_self _) fun x => ?_
  rw [← mulVec_mulVec, dotProduct_mulVec, vecMul_conjTranspose, star_star]
  exact Finset.sum_nonneg fun i _ => mul_self_nonneg _

theorem liftEdge_psd {E Gen : ℕ} {A : Matrix (Fin E) (Fin E) ℚ} (h : A.PosSemidef) :
    (liftEdge (Gen := Gen) A).PosSemidef := by
  refine .of_dotProduct_mulVec_nonneg ?_ fun x => ?_
  · ext ⟨e,g⟩ ⟨f,k⟩
    have hs : A f e = A e f := h.isHermitian.apply e f
    simp [liftEdge, eq_comm (a := k), hs]
  · rw [dotProduct, Fintype.sum_prod_type_right]
    refine Finset.sum_nonneg fun g _ => ?_
    simpa [mulVec, dotProduct, liftEdge, Fintype.sum_prod_type, ite_mul] using
      h.dotProduct_mulVec_nonneg (fun i => x (i,g))

theorem liftGen_psd {E Gen : ℕ} {B : Matrix (Fin Gen) (Fin Gen) ℚ} (h : B.PosSemidef) :
    (liftGen (E := E) B).PosSemidef := by
  refine .of_dotProduct_mulVec_nonneg ?_ fun x => ?_
  · ext ⟨e,g⟩ ⟨f,k⟩
    have hs : B k g = B g k := h.isHermitian.apply g k
    simp [liftGen, eq_comm (a := f), hs]
  · rw [dotProduct, Fintype.sum_prod_type]
    refine Finset.sum_nonneg fun e _ => ?_
    simpa [mulVec, dotProduct, liftGen, Fintype.sum_prod_type_right, ite_mul] using
      h.dotProduct_mulVec_nonneg (fun j => x (e,j))

theorem compressed_psd {E Gen : ℕ}
    (support : MesonCarrier E Gen → Bool)
    {L C V : Matrix (Fin E) (Fin E) ℚ} {F : Matrix (Fin Gen) (Fin Gen) ℚ}
    (hL : L.PosSemidef) (hC : C.PosSemidef) (hV : V.PosSemidef) (hF : F.PosSemidef) :
    (mesonDefectTransferOperator support L C V F).PosSemidef := by
  have h := (((liftEdge_psd (Gen := Gen) hL).add (liftEdge_psd hC)).add
    (liftGen_psd hF)).add (liftEdge_psd hV)
  have hs : (mesonSupportProjector support)ᴴ = mesonSupportProjector support := by
    ext x y
    by_cases hxy : x = y
    · subst y
      simp [mesonSupportProjector]
    · simp [mesonSupportProjector, hxy, Ne.symm hxy]
  have hp := h.conjTranspose_mul_mul_same (mesonSupportProjector support)
  rw [hs] at hp
  exact hp

/-- All quadratic responses of the compressed sum in §04.15 are
nonnegative. L remains a hypothesis, the three squares are explicit. -/
theorem meson_transfer_psd {E Gen : ℕ}
    (support : MesonCarrier E Gen → Bool)
    (L C V : Matrix (Fin E) (Fin E) ℚ) (F : Matrix (Fin Gen) (Fin Gen) ℚ)
    (hL : L.PosSemidef) :
    (mesonDefectTransferOperator support L (Cᵀ*C) (Vᵀ*V) (Fᵀ*F)).PosSemidef :=
  compressed_psd support hL (square_psd C) (square_psd V) (square_psd F)

theorem meson_transfer_entry {E Gen : ℕ}
    (support : MesonCarrier E Gen → Bool)
    (L C V : Matrix (Fin E) (Fin E) ℚ) (F : Matrix (Fin Gen) (Fin Gen) ℚ)
    (e : Fin E) (g : Fin Gen) :
    mesonDefectTransferOperator support L C V F (e,g) (e,g) =
      if support (e,g) then L e e + C e e + F g g + V e e else 0 := by
  by_cases hs : support (e,g) <;>
    simp [mesonDefectTransferOperator, mesonSupportProjector, mul_apply, hs, ite_mul,
      mul_ite, liftGen, liftEdge]

/-- For an edge-only mask, equal-edge diagonal splitting has exactly
one possible source. This criterion says nothing about off-diagonal
mixing or mass identification. -/
theorem meson_separation_iff {E Gen : ℕ}
    (keep : Fin E → Bool) (L C V : Matrix (Fin E) (Fin E) ℚ)
    (F : Matrix (Fin Gen) (Fin Gen) ℚ) :
    SeparatesMesonTransferChannels
      (mesonDefectTransferOperator (fun x => keep x.1) L C V F) ↔
    (∃ e, keep e = true) ∧ ∃ g h, F g g ≠ F h h := by
  constructor
  · rintro ⟨e, g, h, hne⟩
    simp only [meson_transfer_entry] at hne
    cases hk : keep e with
    | false => simp [hk] at hne
    | true => exact ⟨⟨e,hk⟩, g,h, by simpa [hk] using hne⟩
  · rintro ⟨⟨e,he⟩,g,h,hne⟩
    exact ⟨e,g,h,by simpa [meson_transfer_entry, he] using hne⟩

/-- Typed admissibility condition for the positive meson defect-transfer sum. -/
def MesonPositiveDefectTransferAdmissible
    {E Gen : Nat}
    [Fintype (MesonCarrier E Gen)] [DecidableEq (MesonCarrier E Gen)]
    [DecidableEq (Fin E)] [DecidableEq (Fin Gen)]
    (support : MesonCarrier E Gen -> Bool)
    (L_M R_chi R_vsp : Matrix (Fin E) (Fin E) Rat)
    (R_fl : Matrix (Fin Gen) (Fin Gen) Rat) : Prop :=
  mesonDefectTransferOperator support L_M R_chi R_vsp R_fl =
    (let Pi := mesonSupportProjector support
     Pi * (liftEdge L_M + liftEdge R_chi + liftGen R_fl + liftEdge R_vsp) * Pi) ∧
  (L_M.PosSemidef → R_chi.PosSemidef → R_vsp.PosSemidef → R_fl.PosSemidef →
    (mesonDefectTransferOperator support L_M R_chi R_vsp R_fl).PosSemidef)

/--
The positive meson defect-transfer operator is admissible only through the common
`Edge x Generation` carrier and the lifted flavour defect.
-/
theorem meson_positive_defect_transfer_admissible
    {E Gen : Nat}
    [Fintype (MesonCarrier E Gen)] [DecidableEq (MesonCarrier E Gen)]
    [DecidableEq (Fin E)] [DecidableEq (Fin Gen)]
    (support : MesonCarrier E Gen -> Bool)
    (L_M R_chi R_vsp : Matrix (Fin E) (Fin E) Rat)
    (R_fl : Matrix (Fin Gen) (Fin Gen) Rat) :
    MesonPositiveDefectTransferAdmissible support L_M R_chi R_vsp R_fl := by
  refine ⟨meson_transfer_operator_uses_lifted_flavour_defect support L_M R_chi R_vsp R_fl, ?_⟩
  -- The legacy interface accepts arbitrary finite enumeration and
  -- equality instances. The product proof uses the canonical ones.
  intro hL hC hV hF
  convert! compressed_psd support hL hC hV hF using 2

/-- Closure package for the meson positive defect-transfer origin. -/
structure MesonDefectTransferOriginClosure where
  projector_idempotent :
    forall {E Gen : Nat}
      [Fintype (MesonCarrier E Gen)] [DecidableEq (MesonCarrier E Gen)]
      (support : MesonCarrier E Gen -> Bool),
      mesonSupportProjector support * mesonSupportProjector support =
        mesonSupportProjector support
  lower_hodge_no_go :
    forall {E Gen : Nat} [DecidableEq (Fin Gen)]
      (L_M : Matrix (Fin E) (Fin E) Rat),
      Not (SeparatesMesonTransferChannels (liftEdge (Gen := Gen) L_M))
  flavour_positive :
    forall {Gen : Nat} (F_fl : Matrix (Fin Gen) (Fin Gen) Rat),
      PositiveColumnResponse F_fl
  admissible :
    forall {E Gen : Nat}
      [Fintype (MesonCarrier E Gen)] [DecidableEq (MesonCarrier E Gen)]
      [DecidableEq (Fin E)] [DecidableEq (Fin Gen)]
      (support : MesonCarrier E Gen -> Bool)
      (L_M R_chi R_vsp : Matrix (Fin E) (Fin E) Rat)
      (R_fl : Matrix (Fin Gen) (Fin Gen) Rat),
      MesonPositiveDefectTransferAdmissible support L_M R_chi R_vsp R_fl

/-- Concrete owner for meson positive defect-transfer origin. -/
def meson_defect_transfer_origin_closure :
    MesonDefectTransferOriginClosure where
  projector_idempotent := by
    intro E Gen hFin hDec support
    exact meson_support_projector_idempotent support
  lower_hodge_no_go := by
    intro E Gen hDec L_M
    exact lower_hodge_seed_not_meson_mass_operator L_M
  flavour_positive := by
    intro Gen F_fl
    exact flavour_defect_positive_response F_fl
  admissible := by
    intro E Gen hFin hDecCarrier hDecE hDecGen support L_M R_chi R_vsp R_fl
    exact meson_positive_defect_transfer_admissible support L_M R_chi R_vsp R_fl

end D0.Matter
