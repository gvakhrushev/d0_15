import FirstMoment
import Schedule

/-! One scalar comparison for *each* of the independent physical probes.
Count affine offsets and heat separately. The observed scalar may be
checked instead of the whole feedback determinant, even at zero steps. -/
namespace D0.Independent.Toll
open D0.Independent.Charge
noncomputable section

structure Change where
  small : ℤ
  middle : ℤ
  large : ℤ

namespace Change

variable (x y : Change)

def count := x.small+x.middle+x.large
def signal := power x.small x.middle x.large
def cost := bill x.small x.middle x.large
def multiple : Change :=
  ⟨y.count*x.small - x.count*y.small,
   y.count*x.middle - x.count*y.middle,
   y.count*x.large - x.count*y.large⟩

theorem size : (x.multiple y).count = 0 := by unfold multiple count; ring

theorem compare_cost : (x.multiple y).cost = y.count*x.cost - x.count*y.cost := by
  simp only [multiple,cost,bill,Int.cast_sub,Int.cast_mul]
  ring

theorem compare_power : (x.multiple y).signal = y.count*x.signal - x.count*y.signal := by
  simp only [multiple,signal,power,Int.cast_sub,Int.cast_mul]
  ring

theorem test : (y.count:ℝ)*x.signal = x.count*y.signal ↔
    (y.count:ℝ)*x.cost = x.count*y.cost := by
  have e : (x.multiple y).signal = 0 ↔ (x.multiple y).cost = 0 := same_zero (x.size y)
  simpa only [compare_power,compare_cost,sub_eq_zero] using e

def width : ℝ := height x.small x.middle x.large

theorem test_with_gap :
    (y.count:ℝ)*x.cost = x.count*y.cost ↔
    |(y.count:ℝ)*x.signal - x.count*y.signal| * (8*(x.multiple y).width) < 1 := by
  rw [← sub_eq_zero,← compare_power,← compare_cost]
  exact resolution (x.size y)

def rate := x.cost / x.count

theorem use_test (ne : y.count ≠ 0) :
    (y.count:ℝ)*x.signal = x.count*y.signal ↔ x.cost = x.count*y.rate := by
  have nn : (y.count:ℝ) ≠ 0 := by exact_mod_cast ne
  rw [test,rate,← mul_div_assoc,eq_div_iff nn,mul_comm x.cost]

theorem all_probes {I : Type} (d : I → Change) (o : I) (ne : (d o).count ≠ 0) :
    (∀ i, ((d o).count:ℝ)*(d i).signal = (d i).count*(d o).signal) ↔
    ∃ r : ℝ, ∀ i, (d i).cost = (d i).count*r := by
  constructor
  · intro checks
    exact ⟨(d o).rate,fun i => ((d i).use_test (d o) ne).mp (checks i)⟩
  rintro ⟨r,h⟩ i
  rw [test,h,h]
  ring

theorem flat (e : x.count = 0) : x.signal = 0 ↔ x.cost = 0 := same_zero e

theorem ratio {lo hi : ℝ} (a : 0 ≤ x.small) (b : 0 ≤ x.middle) (c : 0 ≤ x.large)
    (e : 0 < x.count) (l : ∀ i, 1 ≤ i → i ≤ 3 → lo ≤ J i)
    (u : ∀ i, 1 ≤ i → i ≤ 3 → J i ≤ hi) :
    lo ≤ x.rate ∧ x.rate ≤ hi := by
  have ne : (0:ℝ) < x.count := by exact_mod_cast e
  have s : (0:ℝ) ≤ x.small := by exact_mod_cast a
  have t : (0:ℝ) ≤ x.middle := by exact_mod_cast b
  have r : (0:ℝ) ≤ x.large := by exact_mod_cast c
  rw [rate,le_div_iff₀ ne,div_le_iff₀ ne,cost,bill,count]
  push_cast
  constructor
  · linarith only [mul_le_mul_of_nonneg_left (l 1 (by decide) (by decide)) s,
      mul_le_mul_of_nonneg_left (l 2 (by decide) (by decide)) t,
      mul_le_mul_of_nonneg_left (l 3 (by decide) (by decide)) r]
  linarith only [mul_le_mul_of_nonneg_left (u 1 (by decide) (by decide)) s,
    mul_le_mul_of_nonneg_left (u 2 (by decide) (by decide)) t,
    mul_le_mul_of_nonneg_left (u 3 (by decide) (by decide)) r]

variable {A X : Type} [Fintype A]

def fee (d : A → Change) (lo : ℝ) (pos : 0 < lo) (h : ∀ a, lo ≤ (d a).rate) :
    Tariff A X := exactFee (fun a => (d a).rate) lo pos h

theorem work (d : A → Change) (lo : ℝ) (pos : 0 < lo) (h : ∀ a, lo ≤ (d a).rate)
    (a : A) (ne : (d a).count ≠ 0) (s t : Finset X) (κ : ℝ)
    (slots : (x.count:ℝ) = -κ*((t.card:ℝ)-s.card))
    (check : ((d a).count:ℝ)*x.signal = x.count*(d a).signal) :
    x.cost = -κ*((fee d lo pos h).amount a t - (fee d lo pos h).amount a s) := by
  rw [(x.use_test _ ne).mp check,slots]
  simp only [fee,exactFee]
  ring

end Change
end
end D0.Independent.Toll
