import ReceiptLimit

/-! One-step consistency versus late independent comparisons.
Only the upper error on transported signed means has to be summable.
No limit of testing energies or convergence modulus is supplied. -/
namespace D0.Independent
open Filter Topology Set
noncomputable section

variable {X : Type} [NormedAddCommGroup X] (s : Sample X) (m : Meter)

/-- The weighted arrays, their interpolation, and the two finite
comparison estimates. gap is computed on adjacent signed readings. -/
structure Mesh (s : Sample X) (m : Meter) where
  atOld : ℕ → X
  energy : ℕ → ℝ
  cross : ℕ → ℕ → ℝ
  gap : ℕ → ℝ
  localBound : ∀ k, energy k ≤ m.energy k
  diagonal : ∀ k, cross k k = energy k
  step : ∀ k j, k ≤ j →
    cross k j - cross k (j+1) ≤ Real.sqrt (m.energy k) * gap j
  positive : ∀ j, 0 ≤ gap j
  interpolation : m.finite → ∀ k, ∀ δ : ℝ, 0 < δ → ∀ᶠ l in atTop,
    s.v l + dist (atOld k) (s.u l)^2 ≤ energy k + energy l - 2 * cross k l + δ

namespace Mesh
variable {s m} (a : Mesh s m)

def charged (B : ℝ) (n : ℕ) :=
  a.energy n + 2 * (∑ i ∈ Finset.range n, Real.sqrt B * a.gap i)

theorem telescope (B : ℝ) (h : ∀ k, m.energy k ≤ B) (k l : ℕ) (kl : k ≤ l) :
    a.energy k + a.energy l - 2 * a.cross k l ≤ a.charged B l - a.charged B k := by
  induction l, kl using Nat.le_induction with
  | base => rw [a.diagonal]; linarith
  | succ j p ih =>
    have q := (a.step k j p).trans
      (mul_le_mul_of_nonneg_right (Real.sqrt_le_sqrt (h k)) (a.positive j))
    unfold charged at ih ⊢
    rw [Finset.sum_range_succ]
    linarith

theorem close (b : m.finite) (g : Summable a.gap) {δ : ℝ} (d : 0 < δ) :
    ∃ k, ∀ᶠ l in atTop, s.v l + dist (a.atOld k) (s.u l)^2 < δ := by
  obtain ⟨B,p,h⟩ := b
  let f := fun i => Real.sqrt B * a.gap i
  have u : BddAbove (Set.range (a.charged B)) := by
    refine ⟨B + 2 * (∑' i, f i),?_⟩
    rintro _ ⟨i,rfl⟩
    refine add_le_add ((a.localBound i).trans (h i)) (mul_le_mul_of_nonneg_left ?_
      (by norm_num : (0:ℝ) ≤ 2))
    exact (g.mul_left _).sum_le_tsum _ (fun j _ => mul_nonneg (Real.sqrt_nonneg _) (a.positive j))
  obtain ⟨_,⟨k,rfl⟩,w⟩ := exists_lt_of_lt_csSup (Set.range_nonempty (a.charged B))
    (sub_lt_self _ (half_pos d))
  refine ⟨k,?_⟩
  filter_upwards [eventually_ge_atTop k,a.interpolation ⟨B,p,h⟩ k _ (half_pos d)] with l kl e
  have bound := le_csSup u (show a.charged B l ∈ Set.range (a.charged B) from ⟨l,rfl⟩)
  linarith only [e,a.telescope B h k l kl,bound,w]

theorem converge [CompleteSpace X] (b : m.finite) (g : Summable a.gap) : s.strong := by
  constructor
  · apply cauchySeq_tendsto_of_complete
    refine Metric.cauchySeq_iff.mpr fun ε hp => ?_
    obtain ⟨k,w⟩ := a.close b g (by positivity : 0 < (ε/2)^2)
    obtain ⟨N,n⟩ := eventually_atTop.mp w
    have near (l : ℕ) (hl : N ≤ l) : dist (a.atOld k) (s.u l) < ε/2 :=
      (abs_lt_of_sq_lt_sq' (lt_of_le_of_lt (le_add_of_nonneg_left (s.pos l)) (n l hl))
        (half_pos hp).le).2
    refine ⟨N,fun l hl r hr => ?_⟩
    apply lt_of_le_of_lt (dist_triangle_left _ _ (a.atOld k))
    linarith [near l hl,near r hr,dist_comm (s.u l) (a.atOld k),dist_comm (s.u r) (a.atOld k)]
  refine Metric.tendsto_nhds.mpr fun δ pos => ?_
  obtain ⟨k,w⟩ := a.close b g pos
  filter_upwards [w] with l q
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (s.pos l)]
  exact lt_of_le_of_lt (le_add_of_nonneg_right (sq_nonneg _)) q

end Mesh
end
end D0.Independent
