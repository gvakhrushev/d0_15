import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.Complex.ExponentialBounds
import Mathlib.Topology.MetricSpace.HausdorffDistance
import D0.Geometry.ArchiveConcreteSpectralPropinquity
import Mathlib.Tactic

/-!
# Finite grids on the four-dimensional torus

The common metric space is the product of four complex planes with
the sup metric. We bound the Hausdorff distance between two grids and
between a grid and the full image. The observable estimates use supplied
Lipschitz and uniform bounds. The final scalar majorant is the one used
in the archive. Construction of a quantum metric, a spectral tunnel or
a propinquity distance requires additional data.
-/

namespace D0.Condensed

open Real Complex Filter Topology

/-- Embedding of `ℝ / ℤ` into the unit circle `S¹ ⊂ ℂ`. -/
noncomputable def s1Point (x : ℝ) : ℂ :=
  Complex.exp ((2 * Real.pi * x : ℝ) * Complex.I)

/-- Exact 1-periodicity of `s1Point`. -/
theorem s1Point_add_int (x : ℝ) (k : ℤ) : s1Point (x + k) = s1Point x := by
  unfold s1Point
  have h : ((2 * Real.pi * (x + (k : ℝ)) : ℝ) : ℂ) * Complex.I =
      ((2 * Real.pi * x : ℝ) : ℂ) * Complex.I + (k : ℤ) * (2 * Real.pi * Complex.I) := by
    push_cast; ring
  rw [h, Complex.exp_add, Complex.exp_int_mul_two_pi_mul_I, mul_one]

/-- Exact norm of `s1Point x` is `1`. -/
theorem norm_s1Point (x : ℝ) : ‖s1Point x‖ = 1 := by
  unfold s1Point
  exact Complex.norm_exp_ofReal_mul_I (2 * Real.pi * x)

/-- Helper chordal bound on `S¹`: `‖exp(i θ) - 1‖ ≤ |θ|` for every `θ : ℝ`. -/
private lemma norm_exp_I_sub_one_le (θ : ℝ) :
    ‖Complex.exp ((θ : ℂ) * Complex.I) - 1‖ ≤ |θ| := by
  have hsq : ‖Complex.exp ((θ : ℂ) * Complex.I) - 1‖ ^ 2 ≤ |θ| ^ 2 := by
    rw [Complex.exp_mul_I, ← Complex.ofReal_cos, ← Complex.ofReal_sin]
    have hnorm : ‖(Real.cos θ : ℂ) + (Real.sin θ : ℂ) * Complex.I - 1‖ ^ 2 =
        (Real.cos θ - 1) ^ 2 + Real.sin θ ^ 2 := by
      rw [Complex.sq_norm, Complex.normSq_apply]
      simp only [Complex.sub_re, Complex.add_re, Complex.mul_re, Complex.ofReal_re,
        Complex.ofReal_im, Complex.I_re, Complex.I_im, Complex.one_re, Complex.one_im,
        Complex.sub_im, Complex.add_im, Complex.mul_im]
      ring
    rw [hnorm]
    have htrig : (Real.cos θ - 1) ^ 2 + Real.sin θ ^ 2 = 4 * Real.sin (θ / 2) ^ 2 := by
      have h1 : Real.cos θ ^ 2 + Real.sin θ ^ 2 = 1 := Real.cos_sq_add_sin_sq θ
      have h2 : Real.cos θ = 1 - 2 * Real.sin (θ / 2) ^ 2 := by
        have hdouble := Real.cos_two_mul (θ / 2)
        have hsc := Real.sin_sq_add_cos_sq (θ / 2)
        have hmul : 2 * (θ / 2) = θ := by ring
        rw [hmul] at hdouble
        linarith
      nlinarith
    rw [htrig, sq_abs]
    have hsin : |Real.sin (θ / 2)| ≤ |θ / 2| := Real.abs_sin_le_abs
    have hsin_sq : Real.sin (θ / 2) ^ 2 ≤ (θ / 2) ^ 2 := by
      rw [← sq_abs (Real.sin (θ / 2)), ← sq_abs (θ / 2)]
      exact pow_le_pow_left₀ (abs_nonneg _) hsin 2
    nlinarith
  nlinarith [norm_nonneg (Complex.exp ((θ : ℂ) * Complex.I) - 1), abs_nonneg θ]

/-- Chordal distance bound on `S¹`: `‖s1Point a - s1Point b‖ ≤ 2π |a - b|`. -/
theorem norm_s1Point_sub_le (a b : ℝ) :
    ‖s1Point a - s1Point b‖ ≤ 2 * Real.pi * |a - b| := by
  unfold s1Point
  have hfac : Complex.exp ((2 * Real.pi * a : ℝ) * Complex.I) -
      Complex.exp ((2 * Real.pi * b : ℝ) * Complex.I) =
      Complex.exp ((2 * Real.pi * b : ℝ) * Complex.I) *
        (Complex.exp ((2 * Real.pi * (a - b) : ℝ) * Complex.I) - 1) := by
    rw [mul_sub, mul_one, ← Complex.exp_add]
    congr 2
    push_cast; ring
  rw [hfac, norm_mul, Complex.norm_exp_ofReal_mul_I, one_mul]
  have hpi : 0 ≤ 2 * Real.pi := by positivity
  calc ‖Complex.exp ((2 * Real.pi * (a - b) : ℝ) * Complex.I) - 1‖
      ≤ |2 * Real.pi * (a - b)| := norm_exp_I_sub_one_le (2 * Real.pi * (a - b))
    _ = 2 * Real.pi * |a - b| := by rw [abs_mul, abs_of_nonneg hpi]

/-- Periodic parametrization of the 4D torus into `ℂ⁴` (sup-metric on `Fin 4 → ℂ`). -/
noncomputable def torus4Point (x : Fin 4 → ℝ) : Fin 4 → ℂ :=
  fun r => s1Point (x r)

/-- Finite $L$-stage 4D grid embedding `(Fin 4 → Fin L) → (Fin 4 → ℂ)`. -/
noncomputable def grid4 (L : ℕ) (k : Fin 4 → Fin L) : Fin 4 → ℂ :=
  fun r => s1Point ((k r : ℝ) / (L : ℝ))

/-- 1D nearest-grid-point approximation on `ℝ / ℤ`:
    for any `x : ℝ` and `L ≥ 1`, there exists `j : Fin L` such that
    `‖s1Point x - s1Point (j / L)‖ ≤ π / L`. -/
theorem exists_s1_grid_approx (x : ℝ) {L : ℕ} (hL : 0 < L) :
    ∃ j : Fin L, ‖s1Point x - s1Point ((j : ℝ) / (L : ℝ))‖ ≤ Real.pi / (L : ℝ) := by
  have hLpos : (0 : ℝ) < (L : ℝ) := Nat.cast_pos.mpr hL
  -- Take n = round (L * x) ∈ ℤ, so |L * x - n| ≤ 1/2
  let n : ℤ := round ((L : ℝ) * x)
  have hround : |(L : ℝ) * x - (n : ℝ)| ≤ (1 : ℝ) / 2 := abs_sub_round ((L : ℝ) * x)
  -- Reduce n mod L to get j ∈ Fin L and integer quotient q with n = q * L + j
  let m : ℤ := n % (L : ℤ)
  have hL_int : (0 : ℤ) < (L : ℤ) := Int.natCast_pos.mpr hL
  have hm_nonneg : 0 ≤ m := Int.emod_nonneg n (ne_of_gt hL_int)
  have hm_lt : m < (L : ℤ) := Int.emod_lt_of_pos n hL_int
  let jNat : ℕ := m.toNat
  have hj_lt : jNat < L := by
    have : (jNat : ℤ) = m := Int.toNat_of_nonneg hm_nonneg
    omega
  let j : Fin L := ⟨jNat, hj_lt⟩
  let q : ℤ := n / (L : ℤ)
  have hdiv : (n : ℝ) = (q : ℝ) * (L : ℝ) + (j : ℝ) := by
    have h1 : (L : ℤ) * q + m = n := Int.mul_ediv_add_emod n (L : ℤ)
    have h2 : (jNat : ℤ) = m := Int.toNat_of_nonneg hm_nonneg
    have h3 : (n : ℤ) = q * (L : ℤ) + (jNat : ℤ) := by linarith
    exact_mod_cast h3
  have hshift : (j : ℝ) / (L : ℝ) + (q : ℝ) = (n : ℝ) / (L : ℝ) := by
    rw [hdiv]
    field_simp [ne_of_gt hLpos]
    ring
  refine ⟨j, ?_⟩
  rw [← s1Point_add_int ((j : ℝ) / (L : ℝ)) q, hshift]
  have hbound := norm_s1Point_sub_le x ((n : ℝ) / (L : ℝ))
  have hdiff : |x - (n : ℝ) / (L : ℝ)| ≤ 1 / (2 * (L : ℝ)) := by
    have hrew : x - (n : ℝ) / (L : ℝ) = ((L : ℝ) * x - (n : ℝ)) / (L : ℝ) := by
      field_simp [ne_of_gt hLpos]
    rw [hrew, abs_div, abs_of_pos hLpos]
    calc |(L : ℝ) * x - (n : ℝ)| / (L : ℝ)
        ≤ ((1 : ℝ) / 2) / (L : ℝ) := div_le_div_of_nonneg_right hround (le_of_lt hLpos)
      _ = 1 / (2 * (L : ℝ)) := by ring
  calc ‖s1Point x - s1Point ((n : ℝ) / (L : ℝ))‖
      ≤ 2 * Real.pi * |x - (n : ℝ) / (L : ℝ)| := hbound
    _ ≤ 2 * Real.pi * (1 / (2 * (L : ℝ))) := by
        exact mul_le_mul_of_nonneg_left hdiff (by positivity)
    _ = Real.pi / (L : ℝ) := by field_simp [ne_of_gt hLpos]

/-- Quantitative 4D Hausdorff covering bound:
    every point of the continuum 4-torus `𝕋⁴` is within sup-distance `π / L`
    of the finite $L$-stage grid `grid4 L`. -/
theorem torus4_grid_hausdorff_reach (x : Fin 4 → ℝ) {L : ℕ} (hL : 0 < L) :
    ∃ k : Fin 4 → Fin L, dist (torus4Point x) (grid4 L k) ≤ Real.pi / (L : ℝ) := by
  have hcoord : ∀ r : Fin 4, ∃ j : Fin L,
      ‖s1Point (x r) - s1Point ((j : ℝ) / (L : ℝ))‖ ≤ Real.pi / (L : ℝ) :=
    fun r => exists_s1_grid_approx (x r) hL
  choose k hk using hcoord
  refine ⟨k, ?_⟩
  rw [dist_pi_le_iff (by positivity)]
  intro r
  simpa [torus4Point, grid4, dist_eq_norm] using hk r

/-- Each grid lies in the full image. -/
theorem grid4_subset_torus4 (L : ℕ) : Set.range (grid4 L) ⊆ Set.range torus4Point := by
  rintro _ ⟨k, rfl⟩
  exact ⟨fun r => (k r : ℝ) / (L : ℝ), rfl⟩

/-- The actual Hausdorff distance in the common sup metric. -/
theorem torus4_grid_hausdorff_le {L : ℕ} (hL : 0 < L) :
    Metric.hausdorffDist (Set.range torus4Point) (Set.range (grid4 L)) ≤ Real.pi / L := by
  refine Metric.hausdorffDist_le_of_mem_dist (by positivity) ?_ ?_
  · rintro _ ⟨x, rfl⟩
    obtain ⟨k, hk⟩ := torus4_grid_hausdorff_reach x hL
    exact ⟨_, Set.mem_range_self k, hk⟩
  · intro y hy
    exact ⟨y, grid4_subset_torus4 L hy, by rw [dist_self]; positivity⟩

/-- Use the other grid directly in each direction. -/
theorem torus4_two_grids_hausdorff_le {L M : ℕ} (hL : 0 < L) (hM : 0 < M) :
    Metric.hausdorffDist (Set.range (grid4 L)) (Set.range (grid4 M)) ≤
      max (Real.pi / L) (Real.pi / M) := by
  refine Metric.hausdorffDist_le_of_mem_dist (by positivity) ?_ ?_
  · intro y hy
    obtain ⟨x, rfl⟩ := grid4_subset_torus4 L hy
    obtain ⟨k, hk⟩ := torus4_grid_hausdorff_reach x hM
    exact ⟨_, Set.mem_range_self k, hk.trans (le_max_right _ _)⟩
  · intro y hy
    obtain ⟨x, rfl⟩ := grid4_subset_torus4 M hy
    obtain ⟨k, hk⟩ := torus4_grid_hausdorff_reach x hL
    exact ⟨_, Set.mem_range_self k, hk.trans (le_max_left _ _)⟩

/-! ### Bounded Lipschitz observables -/

/-- A function `f : (Fin 4 → ℂ) → ℝ` is `K`-Lipschitz on `𝕋⁴` with uniform bound `M`. -/
structure TorusLipFn where
  toFun : (Fin 4 → ℂ) → ℝ
  lipConst : ℝ
  lip_nonneg : 0 ≤ lipConst
  lip_bound : ∀ x y : Fin 4 → ℝ,
    |toFun (torus4Point x) - toFun (torus4Point y)| ≤
      lipConst * dist (torus4Point x) (torus4Point y)
  supBound : ℝ
  sup_nonneg : 0 ≤ supBound
  sup_le : ∀ x : Fin 4 → ℝ, |toFun (torus4Point x)| ≤ supBound

/-- A supplied zero bound forces constancy on the image. -/
theorem const_of_lip_zero (f : TorusLipFn) (h0 : f.lipConst = 0) :
    ∀ x y : Fin 4 → ℝ, f.toFun (torus4Point x) = f.toFun (torus4Point y) := by
  intro x y
  have h := f.lip_bound x y
  rw [h0, zero_mul] at h
  exact sub_eq_zero.mp (abs_nonpos_iff.mp h)

/-- A constant admits a zero bound. Its supplied bound need not be minimal. -/
theorem lip_zero_iff_const (f : TorusLipFn) :
    (∃ g : TorusLipFn, g.toFun = f.toFun ∧ g.lipConst = 0) ↔
      ∀ x y : Fin 4 → ℝ, f.toFun (torus4Point x) = f.toFun (torus4Point y) := by
  constructor
  · rintro ⟨g, he, hz⟩
    rw [← he]
    exact const_of_lip_zero g hz
  · intro h
    refine ⟨⟨f.toFun, 0, le_rfl, ?_, f.supBound, f.sup_nonneg, f.sup_le⟩, rfl, rfl⟩
    intro x y
    simp [h x y]

/-- A product estimate in terms of the supplied bounds. -/
theorem lip_leibniz (f g : TorusLipFn) (x y : Fin 4 → ℝ) :
    |f.toFun (torus4Point x) * g.toFun (torus4Point x) -
     f.toFun (torus4Point y) * g.toFun (torus4Point y)| ≤
      (f.supBound * g.lipConst + f.lipConst * g.supBound) *
        dist (torus4Point x) (torus4Point y) := by
  have hsplit : f.toFun (torus4Point x) * g.toFun (torus4Point x) -
      f.toFun (torus4Point y) * g.toFun (torus4Point y) =
      f.toFun (torus4Point x) * (g.toFun (torus4Point x) - g.toFun (torus4Point y)) +
      (f.toFun (torus4Point x) - f.toFun (torus4Point y)) * g.toFun (torus4Point y) := by ring
  rw [hsplit]
  have h1 : |f.toFun (torus4Point x) * (g.toFun (torus4Point x) - g.toFun (torus4Point y))| ≤
      f.supBound * (g.lipConst * dist (torus4Point x) (torus4Point y)) := by
    rw [abs_mul]
    exact mul_le_mul (f.sup_le x) (g.lip_bound x y) (abs_nonneg _) f.sup_nonneg
  have h2 : |(f.toFun (torus4Point x) - f.toFun (torus4Point y)) * g.toFun (torus4Point y)| ≤
      (f.lipConst * dist (torus4Point x) (torus4Point y)) * g.supBound := by
    rw [abs_mul]
    exact mul_le_mul (f.lip_bound x y) (g.sup_le y) (abs_nonneg _)
      (mul_nonneg f.lip_nonneg dist_nonneg)
  calc |f.toFun (torus4Point x) * (g.toFun (torus4Point x) - g.toFun (torus4Point y)) +
        (f.toFun (torus4Point x) - f.toFun (torus4Point y)) * g.toFun (torus4Point y)|
      ≤ |f.toFun (torus4Point x) * (g.toFun (torus4Point x) - g.toFun (torus4Point y))| +
        |(f.toFun (torus4Point x) - f.toFun (torus4Point y)) * g.toFun (torus4Point y)| :=
          abs_add_le _ _
    _ ≤ f.supBound * (g.lipConst * dist (torus4Point x) (torus4Point y)) +
        (f.lipConst * dist (torus4Point x) (torus4Point y)) * g.supBound := add_le_add h1 h2
    _ = (f.supBound * g.lipConst + f.lipConst * g.supBound) *
          dist (torus4Point x) (torus4Point y) := by ring

/-- Observable approximation on the $L$-stage 4D torus grid:
    for any `K`-Lipschitz observable `f` on `𝕋⁴` and any `x ∈ ℝ⁴`, there exists a
    grid point `k ∈ (Fin L)⁴` whose value agrees with `f(x)` up to `K · π / L`. -/
theorem torus4_grid_lip_approx (f : TorusLipFn) (x : Fin 4 → ℝ) {L : ℕ} (hL : 0 < L) :
    ∃ k : Fin 4 → Fin L,
      |f.toFun (torus4Point x) - f.toFun (grid4 L k)| ≤ f.lipConst * (Real.pi / (L : ℝ)) := by
  obtain ⟨k, hk⟩ := torus4_grid_hausdorff_reach x hL
  refine ⟨k, ?_⟩
  have hgrid : grid4 L k = torus4Point (fun r => (k r : ℝ) / (L : ℝ)) := rfl
  rw [hgrid]
  calc |f.toFun (torus4Point x) - f.toFun (torus4Point (fun r => (k r : ℝ) / (L : ℝ)))|
      ≤ f.lipConst * dist (torus4Point x) (torus4Point (fun r => (k r : ℝ) / (L : ℝ))) :=
        f.lip_bound x (fun r => (k r : ℝ) / (L : ℝ))
    _ ≤ f.lipConst * (Real.pi / (L : ℝ)) :=
        mul_le_mul_of_nonneg_left hk f.lip_nonneg

/-- Arithmetic identity for the archive majorants. -/
theorem torus4_stage_propinquity_bound (L M : ℕ) :
    D0.Geometry.propinquityPolynomialBound Real.pi L +
      D0.Geometry.propinquityPolynomialBound Real.pi M =
      Real.pi * (1 / (L : ℝ) + 1 / (M : ℝ)) :=
  D0.Geometry.common_limit_cauchy_bound Real.pi L M

/-- Decay of the scalar majorant `π / L → 0` as `L → ∞`. -/
theorem torus4_propinquity_tendsto_zero :
    Tendsto (fun L : ℕ => D0.Geometry.propinquityPolynomialBound Real.pi L) atTop (nhds 0) := by
  unfold D0.Geometry.propinquityPolynomialBound
  simpa using tendsto_const_nhds.div_atTop tendsto_natCast_atTop_atTop

/-- The distance of the embedded grids to the torus tends to zero. -/
theorem torus4_grid_hausdorff_tendsto_zero :
    Tendsto (fun L : ℕ =>
      Metric.hausdorffDist (Set.range torus4Point) (Set.range (grid4 L))) atTop (nhds 0) :=
  tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds torus4_propinquity_tendsto_zero
    (Eventually.of_forall fun _ => Metric.hausdorffDist_nonneg)
    ((eventually_gt_atTop 0).mono fun _ hL => torus4_grid_hausdorff_le hL)

end D0.Condensed
