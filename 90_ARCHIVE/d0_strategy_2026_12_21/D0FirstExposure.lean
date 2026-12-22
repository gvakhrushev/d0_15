import D0GRExecution
import Mathlib.Tactic.Abel

/-!
First exposure on a retained clock. The medium P, the observer K and
the physical input of the detector are separate. The last theorem uses
the original price lemma from the pinned clock, with no replacement
of the paid action by the observer's response.
-/

namespace D0.FirstExposure

/-- Nilpotent continuation has at most one solution, with no bound
on the norm and no limit of an infinite series. -/
theorem unique_forward {E : Type*} [AddCommGroup E] (C : E →+ E) (n : ℕ)
    (stop : ∀ v, C^[n] v = 0) {b x y : E}
    (one : x = b + C x) (two : y = b + C y) : x = y := by
  have h : C (x-y) = x-y := by
    rw [map_sub]
    exact (show C x - C y = (b + C x) - (b + C y) by abel).trans
      (congrArg₂ (· - ·) one two).symm
  exact sub_eq_zero.mp ((Function.iterate_fixed h n).symm.trans (stop _))

/-- F sends any request a to all arrivals up to and including the
first medium receipt. Retaining only those contacts selected by K
gives the same output whether the unused ones were removed at once
or after the medium calculation. No isometry of T is assumed. -/
theorem nested {E : Type*} [AddCommGroup E] (P K : E →+ E) (T F : E → E)
    (below : ∀ v, K (P v) = K v)
    (medium : ∀ a x, x = T (a + (x - P x)) ↔ x = F a) (a y : E) :
    (∃ x, x = T (a + (x - K x)) ∧ y = K x) ↔
      ∃ z, z = P (F (a + (z - K z))) ∧ y = K z := by
  constructor
  · rintro ⟨x, hx, rfl⟩
    have h : x = F (a + (P x - K x)) := by
      apply (medium _ _).mp
      conv => lhs; rw [hx]
      congr 1
      abel
    refine ⟨P x, ?_, (below x).symm⟩
    rw [below]
    exact congrArg P h
  · rintro ⟨z,hz,rfl⟩
    let x := F (a + (z - K z))
    have p : z = P x := hz
    have k : K z = K x := (congrArg K p).trans (below x)
    refine ⟨x,?_,k⟩
    have h := (medium (a + (z - K z)) x).mpr rfl
    rw [k,p] at h
    convert h using 2
    abel

/-- A is read on the first full handoff b. At the other handoff t
the B part is (1-p) times the full receipt. These two one-sided
inequalities suffice. No individual early B share enters. -/
theorem total_bound {p b t a : ℝ} (pos : 0 < p) (lt : p < 1)
    (early : p * b ≤ a)
    (mixed : a ≤ p * (a + (1-p) * t)) : b ≤ t := by
  have h : a ≤ p*t := by
    apply le_of_mul_le_mul_left _ (sub_pos.mpr lt : 0 < 1-p)
    linarith
  exact le_of_mul_le_mul_left (early.trans h) pos

/-- Write the mass at b, spread over its descendants, in units of
the unknown final total. Its sum is at most one by total_bound.
Index none is this vector, not a new paid event. The other rows run
over the two endpoint accounts of every real transfer. -/
theorem all_after_first {T X : Type*} [Fintype T] [Fintype X]
    (μ a : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (first : ∀ x, 0 < a x) (bound : ∑ x, a x ≤ 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (last : ∀ x, a x * (∏ t, power t x) = μ x) :
    (∀ x, a x = μ x) ∧ ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  let R : Option (T × Bool) → X → ℝ := fun w => w.elim a (fun i => r i.1)
  let S : Option (T × Bool) → X → ℝ := fun w =>
    w.elim μ (fun i => if i.2 then s i.1 else u i.1)
  have h : ∀ w x, R w x = μ x ∧ S w x = μ x := by
    apply D0GRExecution.every_occupied_price μ R S positive total
    · rintro (_|⟨t,b⟩) x
      · exact first x
      · exact gross t x
    · rintro (_|⟨t,b⟩)
      · exact bound
      · exact prefixCode t
    · rintro (_|⟨t,_|_⟩)
      · exact fun _ => le_rfl
      · exact finish t
      · exact start t
    · intro x
      rw [Fintype.prod_option, Fintype.prod_prod_type]
      simp only [Fintype.prod_bool, R, S, Option.elim, if_true, Bool.false_eq_true,
        if_false, div_mul_div_comm, ← pow_two, ← joint]
      rw [div_mul_eq_mul_div, last, div_self (positive x).ne']
  exact ⟨fun x => (h none x).1, fun t x =>
    ⟨(h (some (t,true)) x).1, (h (some (t,true)) x).2, (h (some (t,false)) x).2⟩⟩

#print axioms unique_forward
#print axioms nested
#print axioms total_bound
#print axioms all_after_first

end D0.FirstExposure
