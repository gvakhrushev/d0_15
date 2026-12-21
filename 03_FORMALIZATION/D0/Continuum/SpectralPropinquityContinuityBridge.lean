import Mathlib.Topology.MetricSpace.HausdorffDistance
import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Tactic.Linarith

/-!
# Spectral windows

Book 07 uses only the implication from a supplied window estimate. A list
of compact sets and a sequence of distances do not construct spectral
triples or an admissible bridge. For the usual Hausdorff metric one must
also use nonempty windows. The example below keeps both windows nonempty.
-/

namespace D0.Continuum.SpectralPropinquityContinuityBridge

/-- Only window data from the proposed triples. -/
structure MetricSpectralTripleData where
  id : String
  truncated_spectrum : ℝ → Set ℝ
  spec_compact : ∀ K, 0 ≤ K → IsCompact (truncated_spectrum K)
  spec_subset : ∀ K, 0 ≤ K → truncated_spectrum K ⊆ Set.Icc (-K) K

structure SpectralPropinquityConvergenceHypothesis where
  triples : ℕ → MetricSpectralTripleData
  limit_triple : MetricSpectralTripleData
  propinquity_dist : ℕ → ℝ
  dist_nonneg : ∀ n, 0 ≤ propinquity_dist n
  dist_tendsto_zero : ∀ ε > 0, ∃ N, ∀ n ≥ N, propinquity_dist n < ε

noncomputable abbrev hausdorffDistReal (S T : Set ℝ) : ℝ := Metric.hausdorffDist S T

/-- The modulus on the chosen window is an input. -/
theorem spectral_propinquity_implies_hausdorff_spectral_convergence
    (H : SpectralPropinquityConvergenceHypothesis) (K : ℝ) (_hK : 0 ≤ K)
    (C_spec : ℝ) (hC_pos : 0 < C_spec)
    (h_modulus : ∀ n, hausdorffDistReal ((H.triples n).truncated_spectrum K)
      (H.limit_triple.truncated_spectrum K) ≤ C_spec * H.propinquity_dist n) :
    ∀ ε > 0, ∃ N, ∀ n ≥ N, hausdorffDistReal ((H.triples n).truncated_spectrum K)
      (H.limit_triple.truncated_spectrum K) < ε := by
  intro ε hε
  obtain ⟨N, hN⟩ := H.dist_tendsto_zero (ε / C_spec) (div_pos hε hC_pos)
  refine ⟨N, fun n hn => (h_modulus n).trans_lt ?_⟩
  rw [mul_comm]
  exact (lt_div_iff₀ hC_pos).mp (hN n hn)

theorem spectral_propinquity_continuity_bridge_owner
    (H : SpectralPropinquityConvergenceHypothesis) (K : ℝ) (hK : 0 ≤ K)
    (C_spec : ℝ) (hC_pos : 0 < C_spec)
    (h_modulus : ∀ n, hausdorffDistReal ((H.triples n).truncated_spectrum K)
      (H.limit_triple.truncated_spectrum K) ≤ C_spec * H.propinquity_dist n) :
    (∀ ε > 0, ∃ N, ∀ n ≥ N, hausdorffDistReal ((H.triples n).truncated_spectrum K)
      (H.limit_triple.truncated_spectrum K) < ε) ∧ (∀ n, 0 ≤ H.propinquity_dist n) :=
  ⟨spectral_propinquity_implies_hausdorff_spectral_convergence H K hK C_spec hC_pos h_modulus,
    H.dist_nonneg⟩

/-- Shifting the two eigenvalues by a small positive amount moves the upper
one outside the closed window. Both clipped sets remain nonempty. -/
theorem hard_spectral_cutoff (a : ℝ) (ha : 0 < a) (ha' : a ≤ 1) :
    let S : Set ℝ := {-1, 1}
    let T : Set ℝ := {-1 + a, 1 + a}
    let W : Set ℝ := Set.Icc (-1) 1
    Metric.hausdorffDist S T ≤ a ∧ 2 - a ≤ Metric.hausdorffDist (S ∩ W) (T ∩ W) := by
  intro S T W
  constructor
  · apply Metric.hausdorffDist_le_of_mem_dist ha.le
    · intro x hx
      refine ⟨x + a, ?_, ?_⟩
      · simp [S] at hx
        rcases hx with rfl | rfl <;> simp [T]
      · simp [Real.dist_eq, abs_of_pos ha]
    · intro x hx
      refine ⟨x - a, ?_, ?_⟩
      · simp [T] at hx
        rcases hx with rfl | rfl <;> simp [S]
      · simp [Real.dist_eq, abs_of_pos ha]
  · have hS : S ∩ W = S := by
      apply Set.inter_eq_self_of_subset_left
      intro x hx
      simp [S] at hx
      rcases hx with rfl | rfl <;> simp [W]
    have hT : T ∩ W = {-1 + a} := by
      ext x
      simp only [T, W, Set.mem_inter_iff, Set.mem_Icc, Set.mem_insert_iff,
        Set.mem_singleton_iff]
      constructor
      · rintro ⟨rfl | rfl, h⟩
        · rfl
        · linarith [h.2]
      · rintro rfl
        exact ⟨Or.inl rfl, by constructor <;> linarith⟩
    rw [hS, hT]
    have h1 : (1 : ℝ) ∈ S := by simp [S]
    have fin := Metric.hausdorffEDist_ne_top_of_nonempty_of_bounded
      (Set.nonempty_of_mem h1) (Set.singleton_nonempty (-1 + a))
      ((Set.finite_singleton _).insert _).isBounded
      (Set.finite_singleton _).isBounded
    have lower := Metric.infDist_le_hausdorffDist_of_mem h1 fin
    rw [Metric.infDist_singleton, Real.dist_eq] at lower
    exact le_trans (by linarith [le_abs_self (1 - (-1 + a))]) lower

end D0.Continuum.SpectralPropinquityContinuityBridge
