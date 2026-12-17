import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-!
A positive passive test detects nonzero nonnegative diagonal responses.
A separate counting bound converts acceptance mass into a lower bound
on the number of retained directions and their scalar gain.
-/

namespace D0ReturnWitness

theorem zero_response {a b c x y z : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hx : 0 ≤ x) (hy : 0 ≤ y) (hz : 0 ≤ z) (h : a*x + b*y + c*z = 0) :
    x = 0 ∧ y = 0 ∧ z = 0 := by
  have hax := mul_nonneg ha.le hx
  have hby := mul_nonneg hb.le hy
  have hcz := mul_nonneg hc.le hz
  obtain ⟨hxy, hz'⟩ := (add_eq_zero_iff_of_nonneg (add_nonneg hax hby) hcz).mp h
  obtain ⟨hx', hy'⟩ := (add_eq_zero_iff_of_nonneg hax hby).mp hxy
  exact ⟨(mul_eq_zero.mp hx').resolve_left ha.ne',
    (mul_eq_zero.mp hy').resolve_left hb.ne', (mul_eq_zero.mp hz').resolve_left hc.ne'⟩

variable {ι : Type*} {s : Finset ι} {f : ι → ℝ} {δ cap : ℝ}

theorem mass_bound (hδ : δ ≤ ∑ i ∈ s, f i) (hf : ∀ i ∈ s, f i ≤ cap) :
    δ ≤ (s.card : ℝ) * cap := by
  simpa only [nsmul_eq_mul] using hδ.trans (s.sum_le_card_nsmul f cap hf)

theorem count_lower (hδ : δ ≤ ∑ i ∈ s, f i) (hf : ∀ i ∈ s, f i ≤ cap)
    (hcap : 0 < cap) : δ / cap ≤ (s.card : ℝ) :=
  (div_le_iff₀ hcap).mpr (mass_bound hδ hf)

/-- The slope includes all common calibration factors per retained direction. -/
theorem gain_lower {rank slope : ℝ} (hδ : δ ≤ ∑ i ∈ s, f i)
    (hf : ∀ i ∈ s, f i ≤ cap) (hcap : 0 < cap) (hpos : 0 < δ)
    (hr : 0 < rank) (hs : 0 < slope) :
    0 < rank * (δ / cap) * slope ∧
    rank * (δ / cap) * slope ≤ rank * (s.card : ℝ) * slope :=
  ⟨mul_pos (mul_pos hr (div_pos hpos hcap)) hs,
    mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_left (count_lower hδ hf hcap) hr.le) hs.le⟩

end D0ReturnWitness
