import D0.Condensed.IncrementMetricCompletion
import D0.Condensed.IncrementMetricGeometry

/-!
# Exact radius and sharp determinant on the whole class of inputs
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open Matrix

/-- The simultaneous worst change of the time diagonal and the spatial
all-ones direction. -/
def edge (r : ℝ) : Mat :=
  !![-1+r, 0, 0, 0; 0, 1-r, -r, -r; 0, -r, 1-r, -r; 0, -r, -r, 1-r]

theorem edge_symm (r : ℝ) : (edge r).IsSymm := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

theorem edge_det (r : ℝ) : (edge r).det = -((1-r)*(1-3*r)) := by
  rw [det_succ_row_zero, Fin.sum_univ_four]
  have hz (i : Fin 4) (hi : i ≠ 0) : edge r 0 i = 0 := by
    fin_cases i <;> first | rfl | contradiction
  rw [hz 1 (by decide), hz 2 (by decide), hz 3 (by decide)]
  simp only [mul_zero, zero_mul, add_zero, Fin.val_zero, pow_zero, one_mul,
    Fin.zero_succAbove, det_fin_three, submatrix_apply]
  change (-1+r)*((1-r)*(1-r)*(1-r) - (1-r)*(-r)*(-r) -
    (-r)*(-r)*(1-r) + (-r)*(-r)*(-r) + (-r)*(-r)*(-r) - (-r)*(1-r)*(-r)) = _
  ring

theorem edge_near {r : ℝ} (h : 0 ≤ r) : Near (edge r) r := by
  intro i j
  fin_cases i <;> fin_cases j <;>
    norm_num [edge, minkowski4, minkowskiDiag, abs_le] <;> exact h

variable {p B : ℝ} {T : LightProfinite.{0}}

namespace Data

def blank (hp : 0 < p) (hB : 0 ≤ B) (T : LightProfinite.{0}) : Data p B T :=
  ofStreams hB (fun _ _ _ => 0) (fun _ _ => continuous_const)
    (by intro t c n; simpa [Real.zero_rpow hp.ne'] using hB)

theorem blank_stage (hp : 0 < p) (hB : 0 ≤ B) (n : ℕ) (t : T) :
    (blank hp hB T).stage n t = minkowski4 := by
  ext i j
  rw [stage_apply]
  change minkowski4 i j + ∑ _k ∈ Finset.range n, (0 : ℝ) = _
  simp

theorem blank_endpoint (hp : 0 < p) (hB : 0 ≤ B) (t : T) :
    (blank hp hB T).endpoint t = minkowski4 := by
  ext i j
  change minkowski4 i j + ∑' _k : ℕ, (0 : ℝ) = _
  simp

theorem blank_radius (hp : 0 < p) (hB : 0 ≤ B) (n : ℕ) (t : T) (c : Fin 10) :
    (blank hp hB T).radius n t c = B ^ p⁻¹ := by
  change (B - ∑ _i ∈ Finset.range n, |(0 : ℝ)| ^ p) ^ p⁻¹ = _
  simp [Real.zero_rpow hp.ne']

/-- An arbitrary matrix in the box can follow any number of zero
increments, preserving even the observation on the whole probe. -/
theorem delayed (hp : 0 < p) (h1 : p ≤ 1) (hB : 0 ≤ B) (n : ℕ) (t : T)
    (G : Mat) (hs : G.IsSymm) (hg : Near G (B ^ p⁻¹)) :
    ∃ v : Data p B T, v.x n = (blank hp hB T).x n ∧ v.UniformTails ∧ v.endpoint t = G := by
  have h (i j : Fin 4) :
      |(G-minkowski4) i j| ≤ (blank hp hB T).radius n t (sym4Index i j) := by
    rw [blank_radius]
    exact hg i j
  obtain ⟨v, hx, ht, hv⟩ := (blank hp hB T).realize hp n h1 t (G-minkowski4)
    (hs.sub minkowski4_isSymm) h
  rw [blank_stage] at hv
  exact ⟨v, hx, ht, hv.trans (by abel)⟩

theorem attain (hp : 0 < p) (h1 : p ≤ 1) (hB : 0 ≤ B) (n : ℕ) (t : T) :
    ∃ v : Data p B T, v.x n = (blank hp hB T).x n ∧ v.UniformTails ∧
      (v.endpoint t).det = -((1-B^p⁻¹)*(1-3*B^p⁻¹)) := by
  obtain ⟨v, hx, hu, hv⟩ := delayed hp h1 hB n t _ (edge_symm _)
    (edge_near (Real.rpow_nonneg hB _))
  exact ⟨v, hx, hu, by rw [hv, edge_det]⟩

theorem collapse (hp : 0 < p) (h1 : p ≤ 1) (hB : 0 ≤ B) (n : ℕ) (t : T)
    (hr : 1 ≤ 3 * B^p⁻¹) :
    ∃ v : Data p B T, v.x n = (blank hp hB T).x n ∧ v.UniformTails ∧
      (v.endpoint t).det = 0 := by
  have h : Near (edge (1/3)) (B ^ p⁻¹) :=
    fun i j => (edge_near (by norm_num : (0 : ℝ) ≤ 1/3) i j).trans (by linarith)
  obtain ⟨v, hx, hu, hv⟩ := delayed hp h1 hB n t _ (edge_symm _) h
  exact ⟨v, hx, hu, by rw [hv, edge_det]; norm_num⟩

/-- Necessity holds for a uniform guarantee over all admissible inputs,
not for an individual sequence. The point t rules out vacuity. -/
theorem sharp_iff (hp : 0 < p) (h1 : p ≤ 1) (hB : 0 ≤ B) (t : T) :
    (∀ u : Data p B T, (u.endpoint t).det ≠ 0) ↔ 3 * B^p⁻¹ < 1 := by
  constructor
  · intro h
    by_contra! hr
    obtain ⟨v, _, _, hv⟩ := collapse hp h1 hB 0 t hr
    exact h v hv
  · intro hr u
    exact (u.sharp_limit hp h1 hr t).2.2.1.ne

end Data

end D0.Condensed.IncrementMetric
