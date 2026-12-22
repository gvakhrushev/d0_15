import D0.Core.WitnessForcing
import D0.Bridge.Assumptions.ClassRecordIsAddressable
import Mathlib.Tactic

/-!
# Averaging a record and selecting a unique address

The concrete partition on `Fin 9` illustrates complementary projections.
It already uses nine slots. The count at the end instead starts with an
arbitrary number of additional marks. It uses only the averaged octet,
the symmetries of the readout and an explicit addressability input.
-/

namespace D0.Core.WRecArchitecture

open Matrix
open D0.Core.WitnessForcing

abbrev RecordSupport := Fin 9

/-- Retained/readout projection (0/1 diagonal on slot `0`). -/
def Pret : Matrix RecordSupport RecordSupport ℤ :=
  Matrix.of fun i j => if i = j ∧ (i : ℕ) = 0 then 1 else 0

/-- Traced/archive projection (0/1 diagonal on slots `1..8`). -/
def Qtr : Matrix RecordSupport RecordSupport ℤ :=
  Matrix.of fun i j => if i = j ∧ (i : ℕ) ≠ 0 then 1 else 0

theorem retained_traced_partition :
    Pret + Qtr = (1 : Matrix RecordSupport RecordSupport ℤ) ∧ Pret * Qtr = 0 := by
  constructor
  · ext i j
    by_cases h : i = 0 <;> simp [Pret, Qtr, h, Matrix.one_apply]
  · ext i j
    rw [Matrix.mul_apply]
    apply Finset.sum_eq_zero
    intro k _
    by_cases h : i = k
    · subst k
      by_cases hi : i = 0 <;> simp [Pret, Qtr, hi]
    · simp [Pret, h]

/-- Address marker at `a`: the diagonal matrix unit `E_{aa}` over the 8 signed roles. -/
def marker (a : Fin 8) : Matrix (Fin 8) (Fin 8) ℤ :=
  Matrix.of fun i j => if i = a ∧ j = a then 1 else 0

/-- ℤ-scaled `C₈` orbit average: `cAvgSum M = Σ_k S^k M S^{-k}` entrywise
(`= 8 · cAvg M`; kept over `ℤ` so every leg is checker-friendly without `ℚ`). -/
def cAvgSum (M : Matrix (Fin 8) (Fin 8) ℤ) : Matrix (Fin 8) (Fin 8) ℤ :=
  Matrix.of fun i j => ∑ k : Fin 8, M (i - k) (j - k)

/-- Each diagonal entry gets one copy of the mark. A different pair of
indices cannot simultaneously hit a under the same translation. -/
theorem marker_average_address_blind :
    ∀ a : Fin 8, cAvgSum (marker a) = (1 : Matrix (Fin 8) (Fin 8) ℤ) := by
  intro a
  ext i j
  simp only [cAvgSum, marker, Matrix.of_apply, Matrix.one_apply]
  rw [Finset.sum_eq_single (i - a)]
  · have eq : j - (i - a) = a ↔ i = j := by
      rw [sub_eq_iff_eq_add, add_sub_cancel, eq_comm]
    simp [eq]
  · intro k _ hk
    have ne : i - k ≠ a := by
      intro he
      exact hk ((eq_sub_iff_add_eq).mpr (by rw [add_comm]; exact (sub_eq_iff_eq_add.mp he).symm))
    simp [ne]
  · simp

/-- Shift invariance (circulant property): constant along the `C₈` translation action. -/
def ShiftInvariant (M : Matrix (Fin 8) (Fin 8) ℤ) : Prop :=
  ∀ k i j : Fin 8, M (i - k) (j - k) = M i j

instance : DecidablePred ShiftInvariant := fun M => by
  unfold ShiftInvariant; infer_instance

/-- Circulant basis element `d`: ones exactly on the stripe `j - i = d`. -/
def circ (d : Fin 8) : Matrix (Fin 8) (Fin 8) ℤ :=
  Matrix.of fun i j => if j - i = d then 1 else 0

/-- "Is an address marker" (decidable finite existential). -/
def IsMarker (M : Matrix (Fin 8) (Fin 8) ℤ) : Prop := ∃ a : Fin 8, M = marker a

instance : DecidablePred IsMarker := fun M => by
  unfold IsMarker; infer_instance

theorem addr_disjoint_from_trace :
    (∀ a : Fin 8, ¬ ShiftInvariant (marker a)) ∧
    (∀ d : Fin 8, ShiftInvariant (circ d) ∧ circ d ≠ 0 ∧ ¬ IsMarker (circ d)) := by
  have moved : ∀ a : Fin 8, ¬ ShiftInvariant (marker a) := by
    intro a h
    have ne : a - 1 ≠ a := by simp
    simpa [marker, ne] using h 1 a a
  refine ⟨moved, fun d => ?_⟩
  have fixed : ShiftInvariant (circ d) := by
    intro k i j
    simp [circ]
  refine ⟨fixed, ?_, ?_⟩
  · intro h
    simpa [circ] using congrArg (fun M : Matrix (Fin 8) (Fin 8) ℤ => M 0 d) h
  · rintro ⟨a, h⟩
    exact moved a (h ▸ fixed)

/-- The second sum is eight copies of the first for every matrix. -/
theorem avg_idempotent_all (M : Matrix (Fin 8) (Fin 8) ℤ) :
    cAvgSum (cAvgSum M) = (8 : ℤ) • cAvgSum M := by
  have fixed : ShiftInvariant (cAvgSum M) := by
    intro k i j
    simp only [cAvgSum, Matrix.of_apply]
    refine Fintype.sum_equiv (Equiv.addLeft k) _ _ ?_
    intro l
    simp [sub_sub]
  ext i j
  change (∑ k : Fin 8, cAvgSum M (i - k) (j - k)) = (8 : ℤ) • cAvgSum M i j
  simp [fixed _ i j]

/-- Matrix unit `E_e` at position `e = (r, c)` (the full basis, not only diagonals). -/
def stdB (e : Fin 8 × Fin 8) : Matrix (Fin 8) (Fin 8) ℤ :=
  Matrix.of fun i j => if i = e.1 ∧ j = e.2 then 1 else 0

theorem avg_idempotent :
    ∀ e : Fin 8 × Fin 8, cAvgSum (cAvgSum (stdB e)) = (8 : ℤ) • cAvgSum (stdB e) :=
  fun e => avg_idempotent_all (stdB e)

variable (m : ℕ)
    (read : Matrix (Fin 8) (Fin 8) ℤ → Fin 8 ⊕ Fin m → Prop)
    (address : D0.Bridge.ClassRecordIsAddressableAssumption (read (cAvgSum (marker 0))))
    (rotate : ∀ x : Fin 8, read (cAvgSum (marker 0)) (.inl x) →
        read (cAvgSum (marker 1)) (.inl (x + 1)))
    (relabel : D0.Tower.NoExtensionBoundary.CopyRelabellingInvariant
        (fun i => read (cAvgSum (marker 0)) (.inr i)))

include address rotate relabel

/-- Read only the stored average, so changing the original phase cannot
change the input to the query. The readout must rotate with the phase on
the octet and treat interchangeable marks alike. The addressability
hypothesis is used to obtain an actual unique answer among all candidates. -/
theorem has_invariant_address_wrec :
    HasInvariantAddress m := by
  obtain ⟨a, hits, unique⟩ := address.unique
  refine ⟨read (cAvgSum (marker 0)), ?_, relabel, a, hits, unique⟩
  intro x hx
  have h := rotate x hx
  simpa only [marker_average_address_blind] using h

/-- The lower and upper bounds on m are both conclusions of the selection
argument. The partition on `Fin 9` is deliberately absent from the proof. -/
theorem card_base_forced_wrec :
    Fintype.card D0.Omega8 + m = 9 := by
  rw [D0.card_omega8, (invariant_address_iff m).mp
    (has_invariant_address_wrec m read address rotate relabel)]

end D0.Core.WRecArchitecture
