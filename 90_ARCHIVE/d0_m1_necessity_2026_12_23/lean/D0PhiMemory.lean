import D0PhiSignal

/-! A different check on the same one-method comparison. Never
condition on success. A fresh block is opened after every retained
history, with the original weights. Inactive histories are not failures.
Keeping a finite record of a past outcome is weaker than requiring the
ongoing joint test to keep a nonzero part of its original mass. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section
open scoped Classical

/-- The active fraction is θ. This equality counts the complete input
before the fresh words have been read. -/
theorem response_total (n : ℕ) (f : ℕ → Prop) (θ b : ℝ) :
    b * (1-θ) + ∑ w : Word n, b * θ * weight w * tell f (walk n w) =
    b * (1-θ*(1-yes n f)) := by
  rw [yes,actual_average]
  simp only [mul_assoc,← Finset.mul_sum]
  ring

def remaining (loss : ℕ → ℝ) (θ : ℝ) : ℕ → ℝ
  | 0 => 1
  | k+1 => remaining loss θ k * (1-θ * loss k)

def persists (loss : ℕ → ℝ) (θ : ℝ) :=
  ∃ δ : ℝ, 0 < δ ∧ ∀ k, δ ≤ remaining loss θ k

variable {loss : ℕ → ℝ} {θ : ℝ}

theorem progress_sum (low : ∀ k, 0 ≤ loss k) (pos : 0 < θ)
    (live : persists loss θ) : Summable loss := by
  obtain ⟨δ,d,bound⟩ := live
  refine summable_of_sum_range_le (c := 1/(δ*θ)) low ?_
  intro n
  rw [le_div_iff₀ (mul_pos d pos)]
  have h : (∑ k ∈ Finset.range n, loss k) * (δ*θ) ≤ 1 - remaining loss θ n := by
    induction n with
    | zero => simp [remaining]
    | succ k ih =>
      rw [Finset.sum_range_succ,add_mul,remaining]
      have z := mul_le_mul_of_nonneg_right (bound k) (mul_nonneg pos.le (low k))
      linarith
  linarith [bound n]

theorem positive_history (low : ∀ k, 0 ≤ loss k) (high : ∀ k, loss k < 1)
    (pos : 0 < θ) (le : θ ≤ 1) :
    (∀ k, 0 < remaining loss θ k) ∧ Antitone (remaining loss θ) := by
  have hp (k : ℕ) : 0 < remaining loss θ k := by
    induction k with
    | zero => simp [remaining]
    | succ k ih =>
      have lt : θ*loss k < 1 := lt_of_le_of_lt (mul_le_of_le_one_left (low k) le) (high k)
      rw [remaining]
      exact mul_pos ih (by linarith)
  refine ⟨hp,antitone_nat_of_succ_le (fun k => ?_)⟩
  rw [remaining]
  exact mul_le_of_le_one_right (hp k).le (sub_le_self _ (mul_nonneg pos.le (low k)))

theorem persists_iff (low : ∀ k, 0 ≤ loss k) (high : ∀ k, loss k < 1)
    (pos : 0 < θ) (le : θ ≤ 1) : persists loss θ ↔ Summable loss := by
  refine ⟨progress_sum low pos,?_⟩
  intro total
  have g := positive_history low high pos le
  let S (n : ℕ) := ∑ k ∈ Finset.range n, loss k
  obtain ⟨K,late⟩ := eventually_atTop.mp
    ((Metric.tendsto_nhds.mp total.hasSum.tendsto_sum_nat) (1/4) (by norm_num))
  let u := remaining loss θ
  have cost : ∀ n ≥ K, u K * (1 - S n + S K) ≤ u n := by
    intro n kn
    induction n, kn using Nat.le_induction with
    | base => simp [sub_add_cancel]
    | succ k hk ih =>
      have hs : S (k+1) = S k + loss k := Finset.sum_range_succ loss k
      have hu : u (k+1) = u k * (1-θ * loss k) := by simp only [u,remaining]
      have z := mul_le_mul_of_nonneg_right
        ((mul_le_of_le_one_right (g.1 k).le le).trans (g.2 hk)) (low k)
      rw [hu,hs]
      change u k * θ * loss k ≤ u K * loss k at z
      linarith
  have pk : 0 < u K := g.1 K
  refine ⟨u K / 2, by positivity,fun n => ?_⟩
  rcases le_total n K with h|h
  · exact (half_le_self pk.le).trans (g.2 h)
  have close (j : ℕ) (hj : K ≤ j) : |S j - ∑' i, loss i| < 1/4 := by
    simpa only [Real.dist_eq,S] using late j hj
  have tiny : 1/2 ≤ 1-S n+S K := by
    linarith [(abs_lt.mp (close n h)).2,(abs_lt.mp (close K le_rfl)).1]
  refine le_trans ?_ (cost n h)
  simpa only [mul_one_div] using (mul_le_mul_of_nonneg_left tiny pk.le)

/-- A nonzero weight at every finite horizon never suffices. -/
theorem no_positive_limit (low : ∀ k, 0 ≤ loss k) (high : ∀ k, loss k < 1)
    (pos : 0 < θ) (le : θ ≤ 1) {d : ℝ} (live : 0 < d)
    (limit : Tendsto loss atTop (𝓝 d)) :
    (∀ k, 0 < remaining loss θ k) ∧ Tendsto (remaining loss θ) atTop (𝓝 0) := by
  have h := positive_history low high pos le
  refine ⟨h.1,?_⟩
  have small : ¬persists loss θ := by
    intro kept
    exact live.ne (tendsto_nhds_unique (progress_sum low pos kept).tendsto_atTop_zero limit)
  apply Metric.tendsto_nhds.2
  intro ε ep
  have fail : ¬ ∀ k, ε ≤ remaining loss θ k := fun b => small ⟨ε,ep,b⟩
  obtain ⟨k,hk⟩ := not_forall.mp fail
  filter_upwards [eventually_ge_atTop k] with j hkj
  rw [Real.dist_eq,sub_zero,abs_of_pos (h.1 j)]
  exact lt_of_le_of_lt (h.2 hkj) (lt_of_not_ge hk)

theorem vanishing_branch (m : ℕ) (pos : 0 < θ) (le : θ ≤ 1) :
    let u := fun j => 1-yes (2*j) (untilStep m)
    (∀ k, 0 < remaining u θ k) ∧ Tendsto (remaining u θ) atTop (𝓝 0) := by
  have hi : ∀ k, 1-yes (2*k) (untilStep m) < 1 := by
    intro k
    have g := zero_enough k (untilStep m) (Nat.zero_le _)
    linarith [pow_pos p_pos 2]
  have h := tendsto_const_nhds (x := (1:ℝ)) |>.sub (feedback_limit m)
  rw [sub_sub_cancel] at h
  exact no_positive_limit (fun k => sub_nonneg.mpr (yes_bounds _ _).2)
    hi pos le (pow_pos p_pos _) h

variable {F : Family} {V A : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

theorem keeps_iff (t : F.Tape) (pos : 0 < θ) (le : θ ≤ 1) :
    persists (refused s t) θ ↔ Summable (refused s t) := by
  apply persists_iff (fun k => (refusal_unit s t k).1) _ pos le
  intro k
  unfold refused
  linarith [zero_enough (pairs l (J+k)) (result s t k) (balance_pass s t k),pow_pos p_pos 2]

end
end D0.PhiTest
