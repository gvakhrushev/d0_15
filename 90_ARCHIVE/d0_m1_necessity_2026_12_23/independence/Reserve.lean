import Filling

/-! The cost of hiding a persistent old difference in newly empty
places. No limitation on a finite initial concentration, or on the
number of further uniformly occupied letters. -/
namespace D0.Independent.Sweep
open scoped BigOperators
open Filter Topology
noncomputable section

def totalBefore (a : ℕ → ℝ) (n : ℕ) := ∑ i ∈ Finset.range n, a i

/-- b is the logarithm of the measured concentration factor.
The public finite trials may be different for every final horizon. -/
def keeps (b l : ℕ → ℝ) := ∃ D δ : ℝ, 0 < D ∧ 0 < δ ∧ ∀ n : ℕ, ∃ E : ℕ → ℝ,
    E 0 ≤ D ∧ δ ≤ E n ∧ ∀ j < n,
    0 ≤ E j ∧ E (j+1) ≤ E j * Real.exp (b j) * (1-l j)

variable {b l : ℕ → ℝ}

theorem account (h : keeps b l) :
    ∃ K, ∀ n, totalBefore l n ≤ K + totalBefore b n := by
  obtain ⟨D,δ,d,u,v⟩ := h
  refine ⟨Real.log D - Real.log δ,fun n => ?_⟩
  obtain ⟨E,a,w,j⟩ := v n
  have val (k) (z : k ≤ n) :
      E k ≤ D * Real.exp (totalBefore b k - totalBefore l k) := by
    induction k with
    | zero => simpa [totalBefore] using a
    | succ k ih =>
      obtain ⟨p,s⟩ := j k z
      have y : 1 - l k ≤ Real.exp (-l k) := by linarith [Real.add_one_le_exp (-l k)]
      have x : E (k+1) ≤ D * Real.exp (totalBefore b k - totalBefore l k) *
          Real.exp (b k) * Real.exp (-l k) := by
        exact s.trans ((mul_le_mul_of_nonneg_left y (mul_nonneg p (Real.exp_pos _).le)).trans
          (mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_right (ih (by omega))
            (Real.exp_pos _).le) (Real.exp_pos _).le))
      apply x.trans_eq
      simp only [totalBefore,Finset.sum_range_succ,mul_assoc,← Real.exp_add]
      congr 2
      ring
  have q := Real.log_le_log u (w.trans (val n le_rfl))
  rw [Real.log_mul d.ne' (Real.exp_pos _).ne',Real.log_exp] at q
  linarith

theorem bounded (h : keeps b l) (pos : ∀ n, 0 ≤ l n) (finite : ∃ B, ∀ n, totalBefore b n ≤ B) :
    Summable l := by
  obtain ⟨K,k⟩ := account h
  obtain ⟨B,v⟩ := finite
  exact summable_of_sum_range_le pos (fun n => (k n).trans (add_le_add le_rfl (v n)))

def thin (b w : ℕ → ℝ) :=
  ∀ r : ℝ, 0 < r → ∀ D : ℝ, ∃ n, D + totalBefore b n < r * totalBefore w n

theorem rare {w y : ℕ → ℝ} (h : keeps b l) (little : thin b w)
    (q : ∀ i, 0 ≤ w i) (gap : ∀ i, w i*y i ≤ l i) (p : ∀ i, 0 ≤ l i)
    {r : ℝ} (hr : 0 < r) : ∃ᶠ i in atTop, y i < r := by
  intro bad
  obtain ⟨N,f⟩ := eventually_atTop.mp bad
  obtain ⟨K,k⟩ := account h
  obtain ⟨n,e⟩ := little r hr (K+r*totalBefore w N)
  have u (i : ℕ) : r*w i ≤ l i + (if i < N then r*w i else 0) := by
    split
    · exact le_add_of_nonneg_left (p _)
    · rename_i j
      rw [add_zero,mul_comm]
      exact (mul_le_mul_of_nonneg_left (not_lt.mp (f i (not_lt.mp j))) (q i)).trans (gap i)
  have v := Finset.sum_le_sum (s := Finset.range n) fun i _ => u i
  rw [← Finset.mul_sum,Finset.sum_add_distrib,← Finset.sum_filter] at v
  have c : (∑ i ∈ (Finset.range n).filter (· < N), r*w i) ≤ r*totalBefore w N := by
    unfold totalBefore
    rw [Finset.mul_sum]
    refine Finset.sum_le_sum_of_subset_of_nonneg (fun i m => ?_) (fun i _ _ => ?_)
    · exact Finset.mem_range.mpr (Finset.mem_filter.mp m).2
    exact mul_nonneg hr.le (q _)
  have g := k n
  unfold totalBefore at e g c
  linarith only [v,c,g,e]

end
end D0.Independent.Sweep
