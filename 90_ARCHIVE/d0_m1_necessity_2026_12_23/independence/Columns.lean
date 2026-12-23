import WindowFinish

/-! One signed change in each of m disjoint old copies. We are free to
offer the changed copy to either line, keeping the other at the centre.
A family of m permutations suffices. No regularity or Taylor bound. -/
namespace D0.Independent.Volume
open Finset
noncomputable section

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}

/-- step is the actual signed count increment, measured in units
of one old comparison. The two calibration identities are finite. -/
structure Columns (v : Volume I x) (m : ℕ) where
  g : ℕ
  rows : ∀ i, (v.probe i).q.last.card = g
  scale : ∀ i, (v.probe i).τ = 18
  step : I → ℝ
  receipt : ∀ i, 3 * |step i| = 16 * |x i|
  perm : Fin m → Equiv.Perm I

namespace Columns
variable {m : ℕ} (b : Columns v m)

def first (i : I) := ∑ j, max (b.step (b.perm j i)) 0
def second (i : I) := ∑ j, min (b.step (b.perm j i)) 0
def score (i : I) := b.first i - b.second i

theorem score_eq (i : I) : b.score i = ∑ j, |b.step (b.perm j i)| := by
  rw [score,first,second,← sum_sub_distrib]
  exact sum_congr rfl fun j _ => by simp [max_sub_min_eq_abs]

theorem one (i : I) : |b.step i| * b.g = 96 * Order.H (v.probe i).q := by
  have h := (v.probe i).count
  rw [b.rows,b.scale] at h
  linear_combination (b.g:ℝ)/3 * b.receipt i + 16/3 * h

theorem average : ∑ i, b.score i = Fintype.card I * (96 * (m:ℝ) * v.load) := by
  have g : 0 < (b.g:ℝ) := by
    let i := Classical.choice v.live
    exact_mod_cast (v.probe i).last.trans_eq (b.rows i)
  letI := v.live
  have nz : 0 < (Fintype.card I : ℝ) := by positivity
  have base : (v.base:ℝ) = Fintype.card I * (b.g:ℝ) := by
    simp [Volume.base,b.rows]
  simp_rw [b.score_eq]
  rw [sum_comm]
  have step (j : Fin m) : ∑ i, |b.step (b.perm j i)| = ∑ i, |b.step i| :=
    Equiv.sum_comp (b.perm j) (fun i => |b.step i|)
  simp only [step,sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul,Volume.load,base]
  have h : (∑ i, |b.step i|) * (b.g:ℝ) = 96 * v.shifts := by
    simp only [sum_mul,b.one,Volume.shifts,Nat.cast_sum,mul_sum]
  field_simp
  linear_combination (m:ℝ) * h

theorem pick : ∃ i, (∀ y, b.score y ≤ b.score i) ∧ 96 * (m:ℝ) * v.load ≤ b.score i := by
  letI := v.live
  obtain ⟨i,_,h⟩ := univ.exists_max_image b.score univ_nonempty
  refine ⟨i,fun y => h y (mem_univ _),?_⟩
  apply le_of_mul_le_mul_left _ (by positivity : 0 < (Fintype.card I : ℝ))
  rw [← b.average]
  simpa only [sum_const,card_univ,nsmul_eq_mul] using
    sum_le_sum (s := univ) (fun y hy => h y hy)

theorem all_small {u : ℝ} (q : ∀ i, |b.step i| ≤ u) (i : I) :
    b.score i ≤ m * u := by
  rw [b.score_eq]
  simpa only [sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul] using
    sum_le_sum (s := univ) (fun j _ => q (b.perm j i))

end Columns
end
end D0.Independent.Volume
