import TwoOrders

/-! Use pairs of marks from the union of two lists. A mixed pair
permits a comparison. Include the pairs from just one list as refusals. -/
namespace D0.Independent
open scoped BigOperators Classical
noncomputable section

namespace Meter
variable (m : Meter)

def mixed : Meter where
  energy := m.energy
  pos := m.pos
  mark n := |m.mark n|/(1+|m.mark n|)
  bounded n := by
    rw [abs_of_nonneg (by positivity : 0 ≤ |m.mark n|/(1+|m.mark n|))]
    rw [div_le_iff₀ (by positivity : 0 < 1+|m.mark n|)]
    linarith
  limits n := by
    have le := div_le_self (abs_nonneg (m.mark n)) (by simp : 1 ≤ 1+|m.mark n|)
    refine le_trans (mul_le_mul_of_nonneg_right (pow_le_pow_left₀ (by positivity) le 2)
      (m.pos _)) ?_
    rw [sq_abs]
    exact m.limits _

theorem mixed_scale (h : m.scale) : m.mixed.scale := by
  obtain ⟨d,p,h⟩ := h
  refine ⟨d/2,by positivity,fun i => ?_⟩
  change d/2 ≤ |(|m.mark i|/(1+|m.mark i|))| * (1+m.energy i)
  rw [abs_of_nonneg (by positivity : 0 ≤ |m.mark i|/(1+|m.mark i|)),
    div_mul_eq_mul_div]
  rw [div_le_div_iff₀ (by norm_num : (0:ℝ)<2) (by positivity : 0 < 1+|m.mark i|)]
  nlinarith only [h i,mul_le_mul_of_nonneg_left (m.bounded i) p.le]

def gate (n : ℕ) : Batch Bool where
  R := Bool
  S := Bool
  initial := false
  prob r := if r then |m.mark n| else 1-|m.mark n|
  pos r := by cases r; exact sub_nonneg.mpr (m.bounded n); exact abs_nonneg _
  unit := by simp
  run r s := if r || !s then Equiv.refl _ else Equiv.swap false true
  clear r := r = true
  fixed r h s t x := by subst r; rfl
  moves r k s x := by
    refine ⟨!s,?_⟩
    cases r <;> cases s <;> cases x <;> simp_all

def reference (n : ℕ) : Two where
  W := Bool
  a := m.gate n
  second := true
  apart r h x := by
    change ¬r = true at h
    cases r <;> cases x <;> simp_all [gate]

theorem share (n : ℕ) : (m.reference n).a.chance = |m.mark n| := by
  change (∑ r : Bool, if (m.gate n).clear r then (m.gate n).prob r else 0) = _
  simp [gate]

end Meter

namespace Signs
variable {J : Type} [Fintype J] [Nonempty J] (z : J → ℝ)

def orient (i : J) : ℝ := if 0 ≤ z i then 1 else -1
def amplitude := 𝔼 i, |z i|

omit [Fintype J] [Nonempty J] in
theorem choice (i : J) : |orient z i| ≤ 1 := by unfold orient; split <;> norm_num

theorem absolute : contrast z (orient z) = 2*amplitude z/(1+energy z) := by
  have sign (i) : orient z i * z i = |z i| := by
    unfold orient
    split
    · simpa only [one_mul] using (abs_of_nonneg ‹0 ≤ z i›).symm
    rw [neg_one_mul,abs_of_neg (lt_of_not_ge ‹¬ 0 ≤ z i›)]
  simp_rw [linear,sign,amplitude]

theorem cross :
    |contrast z (orient z)| / (1+|contrast z (orient z)|) =
    2*amplitude z/(1+energy z+2*amplitude z) := by
  have a : 0 ≤ amplitude z := Finset.le_expect Finset.univ_nonempty fun _ _ => abs_nonneg _
  have b := positive z
  rw [absolute,abs_of_nonneg (by positivity : 0 ≤ 2*amplitude z/(1+energy z))]
  field_simp

end Signs
end
end D0.Independent
