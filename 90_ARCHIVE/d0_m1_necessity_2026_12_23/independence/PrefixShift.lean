import PairedRead

/-! Twelve integer prefix recodings of five actual words. Their
changed laws have zero average displacement. A fixed one-draw
acceptance probability cannot have a strict maximum at the old law. -/
namespace D0.Independent.Echo.Born.Shift
open Finset
noncomputable section
abbrev Name := Fin 3 ⊕ Fin 2
abbrev Key := Bool × Fin 3 × Fin 2
def pick {n} (i j : Fin n) (a b : ℝ) := b + (if i=j then a-b else 0)

theorem left {n} (j : Fin n) (a b : ℝ) :
    (∑ i, pick i j a b) = (n:ℝ)*b+(a-b) := by
  simp [pick,sum_add_distrib]

theorem right {n} (i : Fin n) (a b : ℝ) :
    (∑ j, pick i j a b) = (n:ℝ)*b+(a-b) := by
  simp [pick,sum_add_distrib]

variable (p : ℝ)

/-- Extra probability on each name after removing the common
prefix probability. All unnamed places have displacement zero. -/
def extra (k : Key) : Name → ℝ
  | .inl i => if k.1 then pick k.2.1 i (p^3) (-p^5) else pick k.2.1 i (-p^5) 0
  | .inr j => if k.1 then pick k.2.2 j (-p^6) 0 else pick k.2.2 j (p^4) (-p^6)

def weight (k : Key) := if k.1 then p else p^2

theorem genuine (pos : 0 < p) (k : Key) : extra p k (.inl k.2.1) ≠ 0 := by
  cases h : k.1 <;> simp [extra,pick,h,pos.ne']

variable (gold : p+p^2=1)
include gold in
theorem normal (k : Key) : ∑ i, extra p k i = 0 := by
  cases h : k.1 <;> simp only [Fintype.sum_sum_type,extra,h,↓reduceIte,
    Bool.false_eq_true,right]
  · norm_num
    linear_combination -p^4*gold
  norm_num
  linear_combination -(1+p)*p^3*gold

include gold in
theorem mixture (x : Name) : ∑ k, weight p k * extra p k x = 0 := by
  cases x <;> simp only [Fintype.sum_prod_type,Fintype.sum_bool,weight,extra,↓reduceIte,
    Bool.false_eq_true,← mul_sum]
  · simp only [sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul,← mul_sum,left]
    norm_num
    linear_combination -2*(1+p)*p^4*gold
  simp only [left,sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul]
  norm_num
  linear_combination -3*p^6*gold

def gain (u : Name → ℝ) (k : Key) := ∑ x, u x * extra p k x

include gold in
theorem one_draw (pos : 0 < p) (u : Name → ℝ) :
    ∃ k, 0 ≤ gain p u k ∧ extra p k (.inl k.2.1) ≠ 0 := by
  have mean : ∑ k, weight p k * gain p u k = 0 := by
    simp only [gain,mul_sum]
    rw [sum_comm]
    exact sum_eq_zero fun x _ => by
      simp only [mul_left_comm (weight p _) (u x) _,← mul_sum,mixture p gold,mul_zero]
  by_contra! fail
  have bad (k : Key) : gain p u k < 0 := lt_of_not_ge
    (fun h => genuine p pos k (fail k h))
  exact mean.not_lt (sum_neg (fun k _ => mul_neg_of_pos_of_neg
    (by unfold weight; split <;> positivity) (bad k)) univ_nonempty)

end
end D0.Independent.Echo.Born.Shift
