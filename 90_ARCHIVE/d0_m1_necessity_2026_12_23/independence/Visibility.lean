import Recheck

/-!
For a classical retained record, one measurable interference contrast on
a named subevent suffices. This works even when the conditional states
of the delayed branch are no longer identical. All remaining outcomes,
including failures, enter both normalizations.
-/
namespace D0.Independent.Recheck
noncomputable section

structure Fringe (W : Type) [Fintype W] where
  P : W → ℝ
  Q : W → ℝ
  cross : W → ℝ
  nonneg : ∀ i, 0 ≤ P i
  other : ∀ i, 0 ≤ Q i
  pos : ∀ i, (cross i)^2 ≤ P i * Q i
  one : ∑ i, P i = 1
  two : ∑ i, Q i = 1

namespace Fringe
variable {W : Type} [Fintype W] (d : Fringe W)

def common (i : W) := min (d.P i) (d.Q i)
def weight (e : Finset W) := ∑ i ∈ e, (d.P i + d.Q i)
def mix (e : Finset W) (a b : ℝ) :=
  ∑ i ∈ e, (a^2*d.P i + b^2*d.Q i + 2*a*b*d.cross i)
def jump (e : Finset W) (a b : ℝ) :=
  d.mix e a b - (a^2 * ∑ i ∈ e, d.P i + b^2 * ∑ i ∈ e, d.Q i)

theorem nn (i : W) : 0 ≤ d.common i := le_min (d.nonneg i) (d.other i)

theorem square (i : W) :
    d.cross i ^ 2 ≤ d.common i * (d.P i + d.Q i) := by
  apply (d.pos i).trans
  have p := d.nonneg i
  have q := d.other i
  rcases le_total (d.P i) (d.Q i) with h|h
  · rw [common,min_eq_left h]
    exact mul_le_mul_of_nonneg_left (le_add_of_nonneg_left p) p
  rw [common,min_eq_right h,mul_comm (d.P i)]
  exact mul_le_mul_of_nonneg_left (le_add_of_nonneg_right q) q

theorem measured (e : Finset W) (a b : ℝ) :
    (d.jump e a b)^2 ≤ (2*a*b)^2 * ((∑ i ∈ e, d.common i) * d.weight e) := by
  have h := Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul e (fun i _ => d.nn i)
    (fun i _ => add_nonneg (d.nonneg i) (d.other i)) (fun i _ => d.square i)
  have j : d.jump e a b = 2*a*b * ∑ i ∈ e, d.cross i := by
    simp only [jump,mix,Finset.sum_add_distrib,← Finset.mul_sum,add_sub_cancel_left]
  rw [j,mul_pow]
  exact mul_le_mul_of_nonneg_left h (sq_nonneg _)

theorem overlap (e : Finset W) (a b η : ℝ)
    (live : 0 < (2*a*b)^2 * d.weight e)
    (signal : (2*a*b)^2 * d.weight e * η ≤ (d.jump e a b)^2) :
    η ≤ ∑ i, d.common i := by
  apply le_trans _ (Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ e)
    (fun i _ _ => d.nn i))
  apply le_of_mul_le_mul_left _ live
  exact (signal.trans (d.measured e a b)).trans_eq (by ring)

theorem use (f : W → ℝ) (c η : ℝ) (h : ∀ i, |f i| ≤ c)
    (share : η ≤ ∑ i, d.common i) (pos : 0 ≤ c) :
    |(∑ i, d.P i * f i) - ∑ i, d.Q i * f i| ≤ 2*(1-η)*c := by
  rw [← Finset.sum_sub_distrib]
  apply (Finset.abs_sum_le_sum_abs _ _).trans
  have z (i : W) : |d.P i*f i - d.Q i*f i| ≤
      (d.P i + d.Q i - 2*d.common i)*c := by
    rw [← sub_mul, abs_mul]
    apply (mul_le_mul_of_nonneg_left (h i) (abs_nonneg _)).trans_eq
    rcases le_total (d.P i) (d.Q i) with he | he
    · rw [abs_of_nonpos (sub_nonpos.mpr he),common,min_eq_left he]
      ring
    rw [abs_of_nonneg (sub_nonneg.mpr he),common,min_eq_right he]
    ring
  apply (Finset.sum_le_sum (s := Finset.univ) (fun i _ => z i)).trans
  rw [← Finset.sum_mul,Finset.sum_sub_distrib,Finset.sum_add_distrib,
    d.one,d.two,← Finset.mul_sum]
  exact mul_le_mul_of_nonneg_right (by linarith) pos

end Fringe
end
end D0.Independent.Recheck
