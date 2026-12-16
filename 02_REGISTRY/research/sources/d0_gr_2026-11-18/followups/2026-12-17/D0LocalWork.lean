import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
The scalar arithmetic of the local work test.  Membership in the two
half-open intervals [0,1/2) and [1,3/2) modulo 2 is equivalently membership
in [k,k+1/2) for some integer k.  No finite truncation of the real tariff
or of its integer part is needed.
-/

namespace D0LocalWork

def Allowed (x : ℝ) : Prop :=
  ∃ k : ℤ, (k : ℝ) ≤ x ∧ x < (k : ℝ) + 1 / 2

/-- Two opposite increments in the admissible half-intervals are integral. -/
theorem opposite (x : ℝ) (hp : Allowed x) (hm : Allowed (-x)) :
    ∃ k : ℤ, x = (k : ℝ) := by
  obtain ⟨i, hi, hi'⟩ := hp
  obtain ⟨j, hj, hj'⟩ := hm
  have pos : (-1 : ℝ) < ((i + j : ℤ) : ℝ) := by
    rw [Int.cast_add]
    linarith
  have posZ : (-1 : ℤ) < i + j := by exact_mod_cast pos
  have h : (0 : ℤ) ≤ i + j := by omega
  have h' : (0 : ℝ) ≤ (i : ℝ) + (j : ℝ) := by exact_mod_cast h
  exact ⟨i, by linarith⟩

/-- Three successive birth gaps force the relative work to be integral. -/
theorem three_gaps (δ : ℝ) (first : Allowed (-δ))
    (second : Allowed (2 * δ)) (third : Allowed (-(2 * δ))) :
    ∃ k : ℤ, δ = (k : ℝ) := by
  obtain ⟨i, hi, hi'⟩ := first
  obtain ⟨j, hj⟩ := opposite _ second third
  have pos : (-1 : ℝ) < 2 * (i : ℝ) + (j : ℝ) := by linarith
  have posZ : (-1 : ℤ) < 2 * i + j := by exact_mod_cast pos
  have h : (0 : ℤ) ≤ 2 * i + j := by omega
  have h' : (0 : ℝ) ≤ 2 * (i : ℝ) + (j : ℝ) := by exact_mod_cast h
  exact ⟨-i, by rw [Int.cast_neg]; linarith⟩

theorem reduced (δ : ℝ) (lo : 0 ≤ δ) (hi : δ < 2)
    (first : Allowed (-δ)) (second : Allowed (2 * δ))
    (third : Allowed (-(2 * δ))) : δ = 0 ∨ δ = 1 := by
  obtain ⟨k, rfl⟩ := three_gaps δ first second third
  have kl : (0 : ℤ) ≤ k := by exact_mod_cast lo
  have ku : k < (2 : ℤ) := by exact_mod_cast hi
  have casesK : k = 0 ∨ k = 1 := by omega
  rcases casesK with rfl | rfl <;> simp

/-- The update of the centred offset is n - u.  Integer signs therefore
disappear modulo two, even for an arbitrary integer starting offset. -/
theorem gap_parity (charges : List ℤ) (u : ℤ) :
    ∃ k : ℤ, charges.foldl (fun x n => n - x) u = u + charges.sum + 2 * k := by
  induction charges generalizing u with
  | nil => exact ⟨0, by simp⟩
  | cons n rest ih =>
    obtain ⟨k, hk⟩ := ih (n - u)
    refine ⟨k - u, ?_⟩
    rw [List.foldl_cons, List.sum_cons, hk]
    ring

end D0LocalWork
