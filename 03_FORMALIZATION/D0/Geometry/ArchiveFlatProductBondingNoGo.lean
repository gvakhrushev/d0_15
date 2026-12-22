import D0.Geometry.ArchiveLaplacianProperties
import D0.Geometry.ArchiveRolePhaseCarrier

/-!
# D0-ARCHIVE-FLAT-PRODUCT-BONDING-NOGO-001

At equal levels both carriers have (n+2)⁴ points. A flat fibre has
at most six elements, whereas the product over zero has sixteen.
This survives any relabelling of either level, including the origin.
-/

namespace D0.Geometry.ArchiveFlatProductBondingNoGo

open D0

def flatZeroFiber : Finset (ArchivePoints 1) :=
  Finset.univ.filter fun x => archiveProjection 0 x = zeroArchivePoint 0

theorem card_flat_zero_fiber : flatZeroFiber.card = 6 := by decide

def cycleZeroFiber1D : Finset (archivePhaseIndex 1) :=
  Finset.univ.filter fun x => (archiveRGPhaseProjection 0 x).val = 0

theorem card_cycle_zero_fiber_1D : cycleZeroFiber1D.card = 2 := by decide

/-- In a fixed residue class the integer quotient separates the inputs. -/
theorem flat_fiber_bound (n : ℕ) (y : ArchivePoints n) :
    Fintype.card {x // archiveProjection n x = y} ≤ 6 := by
  let m := (archiveTower n).modes
  have hm : 0 < m := by
    change 0 < (n + 2) ^ 4
    positivity
  have hu : (archiveTower (n+1)).modes ≤ 6 * m := by
    change (n + 3) ^ 4 ≤ 6 * (n + 2) ^ 4
    calc
      _ ≤ (n + 3) ^ 4 + (5*n^4 + 36*n^3 + 90*n^2 + 84*n + 15) := Nat.le_add_right _ _
      _ = _ := by ring
  let index : {x // archiveProjection n x = y} → Fin 6 :=
    fun x => ⟨x.val.val / m, (Nat.div_lt_iff_lt_mul hm).mpr (x.val.isLt.trans_le hu)⟩
  have hi : Function.Injective index := by
    intro a b he
    have hq : a.val.val / m = b.val.val / m := congrArg Fin.val he
    have hr : a.val.val % m = b.val.val % m :=
      congrArg Fin.val (a.property.trans b.property.symm)
    apply Subtype.ext
    apply Fin.ext
    exact (Nat.mod_add_div a.val.val m).symm.trans
      ((congrArg₂ (· + ·) hr (congrArg (m * ·) hq)).trans (Nat.mod_add_div b.val.val m))
  simpa using Fintype.card_le_of_injective index hi

def origin (n : ℕ) : ArchiveRolePhasePoint n :=
  fun _ => ⟨0, by unfold archiveFibers; omega⟩

abbrev ProductZeroFiber (n : ℕ) :=
  {x // archiveRolePhaseProjection n x = origin n}

/-- Independently choose the old zero or the added point on each role. -/
def productZeroChoices (n : ℕ) : (Role → Bool) ≃ ProductZeroFiber n where
  toFun b := ⟨fun r => if b r then ⟨n + 2, by unfold archiveFibers; omega⟩
      else ⟨0, by unfold archiveFibers; omega⟩, by
    funext r
    apply Fin.ext
    simp [archiveRolePhaseProjection, archiveRGPhaseProjection, archiveFibers, origin]
    split <;> simp⟩
  invFun x r := decide ((x.val r).val = n + 2)
  left_inv b := by
    funext r
    cases h : b r <;> simp [h]
  right_inv x := by
    apply Subtype.ext
    funext r
    apply Fin.ext
    have hl : (x.val r).val < n + 3 := (x.val r).isLt
    have hz : (x.val r).val % (n + 2) = 0 := congrArg Fin.val (congrFun x.property r)
    dsimp
    split
    · simp_all
    · have hlt : (x.val r).val < n + 2 := by simp_all; omega
      rw [Nat.mod_eq_of_lt hlt] at hz
      exact hz.symm

theorem product_fiber_count (n : ℕ) : Fintype.card (ProductZeroFiber n) = 16 := by
  rw [← Fintype.card_congr (productZeroChoices n), Fintype.card_fun, card_role]
  decide

def productZeroFiberCard := Fintype.card (ProductZeroFiber 0)

theorem product_zero_fiber_card_eq_sixteen : productZeroFiberCard = 16 :=
  product_fiber_count 0

theorem flat_ne_product_fiber_card : flatZeroFiber.card ≠ productZeroFiberCard := by
  rw [card_flat_zero_fiber, product_zero_fiber_card_eq_sixteen]
  decide

theorem archive_flat_product_bonding_nogo_owner :
    flatZeroFiber.card = 6 ∧ productZeroFiberCard = 16 ∧
    flatZeroFiber.card ≠ productZeroFiberCard :=
  ⟨card_flat_zero_fiber, product_zero_fiber_card_eq_sixteen, flat_ne_product_fiber_card⟩

/-- Even a noninjective coarse relabelling cannot make a fine injection commute. -/
theorem no_stagewise_injection (n : ℕ)
    (fine : ArchiveRolePhasePoint (n+1) → ArchivePoints (n+1))
    (coarse : ArchiveRolePhasePoint n → ArchivePoints n)
    (hf : Function.Injective fine) :
    ¬ ∀ x, archiveProjection n (fine x) = coarse (archiveRolePhaseProjection n x) := by
  intro h
  let f : ProductZeroFiber n → {x // archiveProjection n x = coarse (origin n)} :=
    fun x => ⟨fine x.val, by rw [h, x.property]⟩
  have hi : Function.Injective f :=
    fun _ _ e => Subtype.ext (hf (congrArg Subtype.val e))
  have hu := (Fintype.card_le_of_injective f hi).trans (flat_fiber_bound n (coarse (origin n)))
  rw [product_fiber_count] at hu
  exact absurd hu (by decide)

end D0.Geometry.ArchiveFlatProductBondingNoGo
