import Receipt

/-!
Read only comparisons on *completed* records in independent preparations.
Use the existing comparison contract on whichever verified states carry the names.
The law at the stop is allowed to differ from the law at the origin.
-/
namespace D0.Independent
open D0GRExecution D0.Foundation.VerifiabilityNecessity
noncomputable section

/-- A single event on an independent pair. Either line and any catalogue work. -/
def meet {X : Type} [Fintype X] (P : VerificationProtocol)
    (read : X → P.State) (l : P.Line) (c : P.Catalogue) (p q : X → ℝ) :=
  ∑ x, p x * ∑ y, q y *
    bit (!(P.compare l c (P.record (read x)) (P.record (read y))))

theorem diagonal {X : Type} [Fintype X] (P : VerificationProtocol)
    (M : VerificationContract P) (read : X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) (p q : X → ℝ) :
    meet P read l c p q = ∑ x, p x * q x := by
  unfold meet
  refine Finset.sum_congr rfl fun x _ => ?_
  congr 1
  rw [Finset.sum_eq_single x]
  · simp [M.correct,bit]
  · intro y _ ne
    have h : read x ≠ read y := one.ne (Ne.symm ne)
    simp [M.correct,h,bit]
  · simp

def distance {X : Type} [Fintype X] (P : VerificationProtocol)
    (read : X → P.State) (l : P.Line) (c : P.Catalogue) (p q : X → ℝ) :=
  meet P read l c p p - 2 * meet P read l c p q + meet P read l c q q

theorem square {X : Type} [Fintype X] (P : VerificationProtocol)
    (M : VerificationContract P) (read : X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) (p q : X → ℝ) :
    distance P read l c p q = ∑ x, (p x - q x)^2 := by
  simp only [distance,diagonal P M read one,Finset.mul_sum,
    ← Finset.sum_sub_distrib,← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun x _ => by ring

theorem same_law {X : Type} [Fintype X] (P : VerificationProtocol)
    (M : VerificationContract P) (read : X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) (p q : X → ℝ) :
    distance P read l c p q ≤ 0 ↔ p = q := by
  rw [square P M read one]
  constructor
  · intro h
    have e := le_antisymm h (Finset.sum_nonneg fun _ _ => sq_nonneg _)
    have s := (Finset.sum_eq_zero_iff_of_nonneg fun _ _ => sq_nonneg _).mp e
    funext x
    exact sub_eq_zero.mp (sq_eq_zero_iff.mp (s x (Finset.mem_univ _)))
  · rintro rfl
    simp

namespace Bill
variable (d : Bill)

/-- none is the e receipt. Each signed full B record is a separate name. -/
def birth : Option d.X → ℝ
  | none => d.a
  | some x => d.b * d.μ x

def stop : Option d.X → ℝ
  | none => d.early
  | some x => d.b * d.μ x * d.f x ^ 2 / (d.a + d.b*d.Z)

theorem earlier : d.late ≤ d.early := by
  have hg : 0 < d.clock := Finset.prod_pos fun t _ => (d.moving t).1
  have h : d.clock ≤ 1 := Finset.prod_le_one
    (fun t _ => (d.moving t).1.le) (fun t _ => (d.moving t).2)
  have ha := d.left
  have hb := d.right
  have hz := d.positive
  rw [late,early,div_le_div_iff₀ (by positivity) (by positivity)]
  nlinarith [mul_le_mul_of_nonneg_left h (show 0 ≤ d.a*d.b*d.Z by positivity)]

theorem no_loss :
    d.birth = d.stop ∧ d.early ≤ d.late ↔ d.calibrated := by
  constructor
  · rintro ⟨same,bound⟩
    have a : d.a = d.early := congrFun same none
    obtain ⟨z,e⟩ := d.readings.mp ⟨a.ge,a.le.trans bound⟩
    refine ⟨d.individual e, d.no_discount (fun x => ?_)⟩
    have h := congrFun same (some x)
    simp only [birth,stop,z,mul_one,d.full,div_one] at h
    have e := mul_left_cancel₀ (mul_pos d.right (d.support x)).ne'
      (show d.b*d.μ x * 1 = d.b*d.μ x * d.f x^2 by rw [mul_one]; exact h)
    exact le_of_eq e
  · intro paid
    obtain ⟨a,b⟩ := d.calibrated_readings paid
    have z := (d.readings.mp ⟨a.le,b.ge⟩).1
    refine ⟨?_,by rw [a,b]⟩
    funext x
    cases x with
    | none => exact a.symm
    | some x =>
      simp [stop,birth,z,d.full,d.path_unit paid.2]

/-- No coherent reference, pointwise upper bound on r, or prescribed
numerical value of a comparison probability appears on the left. -/
theorem compare_only (P : VerificationProtocol) (M : VerificationContract P)
    (read : Option d.X → P.State) (one : Function.Injective read)
    (l : P.Line) (c : P.Catalogue) :
    distance P read l c d.birth d.stop + (d.early - d.late) ≤ 0 ↔ d.calibrated := by
  rw [← d.no_loss, ← same_law P M read one l c]
  have h : 0 ≤ distance P read l c d.birth d.stop := by
    rw [square P M read one]
    exact Finset.sum_nonneg fun _ _ => sq_nonneg _
  have k := d.earlier
  constructor
  · intro t
    constructor <;> linarith
  · rintro ⟨t,s⟩
    linarith

end Bill
end
end D0.Independent
