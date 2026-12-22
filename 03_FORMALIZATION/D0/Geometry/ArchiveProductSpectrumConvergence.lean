import D0.Geometry.ArchiveLorentzianFourierApplication
import D0.Geometry.ArchiveLatremoliereTorusInstantiation
import Mathlib.Analysis.Normed.Algebra.MatrixExponential
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Bounds
import Mathlib.Analysis.SpecialFunctions.Gaussian.PoissonSummation
import Mathlib.Analysis.Normed.Group.Tannery
import Mathlib.Data.ZMod.ValMinAbs

namespace D0.Geometry

open D0 Filter Topology FiniteCycleFourier
noncomputable section

/-! Book 06 §06.33. Fixed integer modes sampled at each length, followed by
the heat trace on the actual untwisted scalar archive differences. -/

def continuumFlatTorusEigenvalue (k : Role → ℤ) : ℝ :=
  4 * Real.pi ^ 2 * ∑ r, (k r : ℝ) ^ 2

def discreteProductLaplacianEigenvalue (L : ℕ) (k : Role → ℤ) : ℝ :=
  4 * (L : ℝ) ^ 2 * ∑ r, Real.sin (Real.pi * (k r : ℝ) / L) ^ 2

def spectralDiscrepancyBound (L : ℕ) (k : Role → ℤ) : ℝ :=
  4 * Real.pi ^ 4 / (3 * (L : ℝ) ^ 2) * ∑ r, (k r : ℝ) ^ 4

theorem discrete_product_zero_mode (L : ℕ) :
    discreteProductLaplacianEigenvalue L (fun _ => 0) = 0 := by
  simp [discreteProductLaplacianEigenvalue]

theorem continuum_flat_zero_mode :
    continuumFlatTorusEigenvalue (fun _ => 0) = 0 := by
  simp [continuumFlatTorusEigenvalue]

private theorem sine_defect (x : ℝ) : x ^ 2 - Real.sin x ^ 2 ≤ x ^ 4 / 3 := by
  have aux : ∀ y : ℝ, 0 ≤ y → y ^ 2 - Real.sin y ^ 2 ≤ y ^ 4 / 3 := by
    intro y hy
    have hm : Monotone (fun z : ℝ => Real.sin z - z + z ^ 3 / 6) := by
      apply monotone_of_hasDerivAt_nonneg
        (f' := fun z => Real.cos z - 1 + z ^ 2 / 2)
      · intro z
        convert ((Real.hasDerivAt_sin z).sub (hasDerivAt_id' z)).add
          (((hasDerivAt_id' z).pow 3).div_const 6) using 1
        norm_num
        ring
      · intro z
        change 0 ≤ Real.cos z - 1 + z ^ 2 / 2
        linarith [Real.one_sub_sq_div_two_le_cos (x := z)]
    have h := hm hy
    simp only [Real.sin_zero, sub_zero, zero_pow, ne_eq, OfNat.ofNat_ne_zero,
      not_false_eq_true, zero_div, add_zero] at h
    obtain ⟨hl, hu⟩ := abs_le.mp ((Real.abs_sin_le_abs (x := y)).trans_eq (abs_of_nonneg hy))
    calc
      _ = (y - Real.sin y) * (y + Real.sin y) := by ring
      _ ≤ (y ^ 3 / 6) * (2 * y) :=
        mul_le_mul (by linarith) (by linarith) (by linarith) (by positivity)
      _ = y ^ 4 / 3 := by ring
  rcases le_total 0 x with hx | hx
  · exact aux x hx
  · simpa [even_two.neg_pow, show (-x) ^ 4 = x ^ 4 by ring] using aux (-x) (neg_nonneg.mpr hx)

private theorem coordinate_defect (x t : ℝ) (ht : 0 < t) :
    |4 * Real.pi ^ 2 * x ^ 2 - 4 * t ^ 2 * Real.sin (Real.pi * x / t) ^ 2| ≤
      4 * Real.pi ^ 4 / (3 * t ^ 2) * x ^ 4 := by
  let a := Real.pi * x / t
  have he : 4 * Real.pi ^ 2 * x ^ 2 = 4 * t ^ 2 * a ^ 2 := by
    dsimp [a]
    field_simp
  rw [he, ← mul_sub, abs_of_nonneg
    (mul_nonneg (by positivity) (sub_nonneg.mpr Real.sin_sq_le_sq))]
  calc
    _ ≤ 4 * t ^ 2 * (a ^ 4 / 3) := mul_le_mul_of_nonneg_left (sine_defect a) (by positivity)
    _ = _ := by dsimp [a]; field_simp

theorem fixed_mode_error {L : ℕ} (hL : 0 < L) (k : Role → ℤ) :
    |continuumFlatTorusEigenvalue k - discreteProductLaplacianEigenvalue L k| ≤
      spectralDiscrepancyBound L k := by
  unfold continuumFlatTorusEigenvalue discreteProductLaplacianEigenvalue spectralDiscrepancyBound
  rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib]
  exact (Finset.abs_sum_le_sum_abs _ _).trans
    (Finset.sum_le_sum fun r _ => coordinate_defect (k r) L (by exact_mod_cast hL))

theorem fixed_mode_convergence (k : Role → ℤ) :
    Tendsto (fun L => discreteProductLaplacianEigenvalue L k) atTop
      (𝓝 (continuumFlatTorusEigenvalue k)) := by
  have hc : Tendsto (fun L : ℕ => 4 * Real.pi ^ 4 / (3 * (L : ℝ) ^ 2)) atTop (𝓝 0) := by
    apply tendsto_const_nhds.div_atTop
    exact Tendsto.const_mul_atTop (by norm_num)
      ((tendsto_pow_atTop (by decide : 2 ≠ 0)).comp tendsto_natCast_atTop_atTop)
  have hb : Tendsto (fun L => spectralDiscrepancyBound L k) atTop (𝓝 0) := by
    simpa [spectralDiscrepancyBound] using hc.mul_const (∑ r, (k r : ℝ) ^ 4)
  rw [tendsto_iff_norm_sub_tendsto_zero]
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hb
    (Eventually.of_forall (fun _ => norm_nonneg _)) ?_
  filter_upwards [eventually_gt_atTop 0] with L hL
  rw [Real.norm_eq_abs, abs_sub_comm]
  exact fixed_mode_error hL k

private theorem cycle_sample (L : ℕ) [NeZero L] (i : ℤ) :
    Real.sin (Real.pi * ((i : ZMod L).val : ℝ) / L) ^ 2 =
    Real.sin (Real.pi * (i : ℝ) / L) ^ 2 := by
  let b := (i : ZMod L).val
  have h : (L : ℤ) ∣ (b : ℤ) - i := by
    rw [← ZMod.intCast_eq_intCast_iff_dvd_sub]
    simp [b]
  obtain ⟨m, hm⟩ := h
  have he : (b : ℝ) = (i : ℝ) + L * (m : ℝ) := by
    exact_mod_cast (sub_eq_iff_eq_add'.mp hm)
  have ha : Real.pi * (b : ℝ) / L = Real.pi * (i : ℝ) / L + m * Real.pi := by
    have hn : (L : ℝ) ≠ 0 := by exact_mod_cast NeZero.ne L
    rw [he]
    field_simp
  rw [ha, Real.sin_add_int_mul_pi, ← sq_abs, abs_mul, abs_neg_one_zpow, one_mul, sq_abs]

/-- Negative as well as positive frequencies use their residue at every level. -/
theorem archive_sampled_symbol (N : ℕ) (k : Role → ℤ) :
    roleWeightedArchiveFourierSymbol N (fun _ => 1) (fun r => (k r : ZMod (archiveFibers N))) =
      discreteProductLaplacianEigenvalue (archiveFibers N) k := by
  unfold roleWeightedArchiveFourierSymbol discreteProductLaplacianEigenvalue
  congr 1
  refine Finset.sum_congr rfl fun r _ => ?_
  rw [one_mul]
  exact cycle_sample _ _

theorem sampled_symbol_tendsto (k : Role → ℤ) :
    Tendsto (fun N => roleWeightedArchiveFourierSymbol N (fun _ => 1)
      (fun r => (k r : ZMod (archiveFibers N)))) atTop
        (𝓝 (continuumFlatTorusEigenvalue k)) := by
  simp_rw [archive_sampled_symbol]
  exact (fixed_mode_convergence k).comp (tendsto_add_atTop_nat 2)

/-- The heat weight of one cyclic factor of length N+2. -/
def archiveCycleHeatTrace (N : ℕ) (u : ℝ) : ℝ :=
  ∑ j : ZMod (archiveFibers N), Real.exp
    (-u * (4 * (archiveFibers N : ℝ) ^ 2 *
      Real.sin (Real.pi * (j.val : ℝ) / archiveFibers N) ^ 2))

theorem archive_symbol_heat_sum (N : ℕ) (u : ℝ) :
    ∑ k : ArchiveRolePhaseGroup N, Real.exp
      (-u * roleWeightedArchiveFourierSymbol N (fun _ => 1) k) =
        archiveCycleHeatTrace N u ^ 4 := by
  let g := fun j : ZMod (archiveFibers N) => Real.exp
    (-u * (4 * (archiveFibers N : ℝ) ^ 2 *
      Real.sin (Real.pi * (j.val : ℝ) / archiveFibers N) ^ 2))
  have he : archiveCycleHeatTrace N u ^ 4 = ∏ _r : Role, ∑ j, g j := by
    simp [g, archiveCycleHeatTrace]
  rw [he, Fintype.prod_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp only [roleWeightedArchiveFourierSymbol, one_mul, Finset.mul_sum, Real.exp_sum, g]

/-- Both orientations are counted at length two. This is the untwisted
difference operator with all weights positive. -/
private def archivePositiveDifference (N : ℕ) :
    (ArchiveRolePhaseGroup N → ℂ) →ₗ[ℂ] (ArchiveRolePhaseGroup N → ℂ) where
  toFun := roleWeightedArchiveDifferenceLaplacian N (fun _ => 1)
  map_add' f g := by
    funext x
    simp only [roleWeightedArchiveDifferenceLaplacian, Pi.add_apply, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun r _ => ?_
    simp only [twistedBackwardDifference, twistedRoleShiftInv, twistedForwardDifference,
      twistedRoleShift_one, Pi.add_apply]
    ring
  map_smul' c f := roleWeightedArchiveDifferenceLaplacian_const_mul N _ c f

private def archiveDifferenceMatrix (N : ℕ) :=
  LinearMap.toMatrix' (archivePositiveDifference N)

private def transform (N : ℕ) : Matrix (ArchiveRolePhaseGroup N) (ArchiveRolePhaseGroup N) ℂ :=
  Matrix.of (fun x k => piCycleChar k x)

/-- Fourier inversion on this very carrier rules out missing modes. -/
private theorem transform_unit (N : ℕ) : IsUnit (transform N) := by
  rw [← Matrix.mulVec_surjective_iff_isUnit]
  intro f
  let c := (archiveFibers N : ℂ) ^ Fintype.card Role
  have hc : c ≠ 0 := by
    have hn : (archiveFibers N : ℂ) ≠ 0 := by exact_mod_cast NeZero.ne (archiveFibers N)
    exact pow_ne_zero _ hn
  refine ⟨fun k => fourierCoeff f k / c, ?_⟩
  funext x
  simp only [transform, Matrix.mulVec, dotProduct, Matrix.of_apply, ← mul_div_assoc,
    ← Finset.sum_div]
  rw [div_eq_iff hc, mul_comm, archiveRoleFourierInversion]
  exact Finset.sum_congr rfl fun _ _ => mul_comm _ _

private def frequency (N : ℕ) (k : ArchiveRolePhaseGroup N) : ℂ :=
  roleWeightedArchiveFourierSymbol N (fun _ => 1) k

private theorem diagonalization (N : ℕ) :
    archiveDifferenceMatrix N =
      transform N * Matrix.diagonal (frequency N) * (transform N)⁻¹ := by
  have h : archiveDifferenceMatrix N * transform N =
      transform N * Matrix.diagonal (frequency N) := by
    ext x k
    rw [Matrix.mul_diagonal]
    change ((LinearMap.toMatrix' (archivePositiveDifference N)).mulVec (piCycleChar k)) x =
      piCycleChar k x * frequency N k
    rw [LinearMap.toMatrix'_mulVec, mul_comm]
    exact roleWeightedArchiveDifferenceLaplacian_fourier N (fun _ => 1) k x
  rw [← h, Matrix.mul_assoc, Matrix.mul_nonsing_inv _
    ((transform N).isUnit_iff_isUnit_det.mp (transform_unit N)), Matrix.mul_one]

/-- Actual matrix exponential, including multiplicities and the scalar zero mode. -/
private theorem complex_heat_trace (N : ℕ) (u : ℝ) :
    Matrix.trace (NormedSpace.exp ((-u : ℂ) • archiveDifferenceMatrix N)) =
      ((archiveCycleHeatTrace N u ^ 4 : ℝ) : ℂ) := by
  rw [diagonalization, ← smul_mul_assoc, ← mul_smul_comm, ← Matrix.diagonal_smul,
    Matrix.exp_conj _ _ (transform_unit N), Matrix.trace_conj (transform_unit N),
    Matrix.exp_diagonal, Matrix.trace_diagonal, ← archive_symbol_heat_sum, Complex.ofReal_sum]
  refine Finset.sum_congr rfl fun k _ => ?_
  simp [Pi.coe_exp, Complex.ofReal_exp, Complex.exp_eq_exp_ℂ, frequency]

/-- The real scalar matrix used in the Hodge square, after extending scalars. -/
private theorem same_difference_matrix (N : ℕ) :
    Complex.ofRealHom.mapMatrix (scalarDifferenceMatrix N) = archiveDifferenceMatrix N := by
  ext x y
  rw [archiveDifferenceMatrix, LinearMap.toMatrix'_apply, RingHom.mapMatrix_apply,
    Matrix.map_apply, Complex.ofRealHom_eq_coe]
  change ((scalarDifferenceLaplacian N (Pi.single y 1) x : ℝ) : ℂ) =
    roleWeightedArchiveDifferenceLaplacian N (fun _ => 1) (Pi.single y 1) x
  rw [scalarDifferenceLaplacian_apply, Complex.ofReal_sum]
  refine Finset.sum_congr rfl fun r _ => ?_
  have hback : roleTranslatePlus N r (roleTranslateMinus N r x) = x := by
    dsimp [roleTranslatePlus, roleTranslateMinus, roleTranslate]
    abel
  have hδ (z : ArchiveRolePhaseGroup N) :
      ((Pi.single (M := fun _ => ℝ) y 1 z : ℝ) : ℂ) = Pi.single (M := fun _ => ℂ) y 1 z := by
    by_cases hz : z = y <;> simp [hz]
  simp [twistedBackwardDifference, twistedForwardDifference, twistedRoleShift_one,
    twistedRoleShiftInv, forwardDifferenceScale, hback, hδ]
  ring

/-- Heat trace of the real scalar difference matrix, in counting measure. -/
theorem archive_product_heat_trace (N : ℕ) (u : ℝ) :
    Matrix.trace (NormedSpace.exp ((-u) • scalarDifferenceMatrix N)) =
      archiveCycleHeatTrace N u ^ 4 := by
  let X := ArchiveRolePhaseGroup N
  let c : Matrix X X ℝ →+* Matrix X X ℂ := Complex.ofRealHom.mapMatrix
  have hm (M : Matrix X X ℝ) :
      c (NormedSpace.exp M) = NormedSpace.exp (c M) := by
    open scoped Matrix.Norms.Operator in
      exact NormedSpace.map_exp c
        (Continuous.matrix_map continuous_id Complex.continuous_ofReal) _
  have hs : c ((-u) • scalarDifferenceMatrix N) = (-u : ℂ) • archiveDifferenceMatrix N := by
    rw [← same_difference_matrix]
    ext x y
    simp [c]
  apply Complex.ofReal_injective
  rw [← complex_heat_trace, ← hs, ← hm]
  simp [c, Matrix.trace]

theorem hodge_product_heat_trace (N : ℕ) (u : ℝ) :
    Matrix.trace (NormedSpace.exp ((-u) • (hodgeMatrix N ^ 2))) =
      16 * (archiveCycleHeatTrace N u ^ 4) := by
  rw [hodge_heat_trace, archive_product_heat_trace]

/-! Heat convergence. Each residue has one representative in (-L/2,L/2].
The majorant is independent of L, including the even endpoint. -/

private theorem summable_gaussian {a : ℝ} (ha : 0 < a) :
    Summable (fun k : ℤ => Real.exp (-a * (k : ℝ) ^ 2)) := by
  have h : Summable (fun k : ℕ => Real.exp (-a * (k : ℝ) ^ 2)) := by
    refine (summable_geometric_of_lt_one (Real.exp_pos (-a)).le
      (Real.exp_lt_one_iff.mpr (by linarith))).of_nonneg_of_le
        (fun _ => (Real.exp_pos _).le) (fun k => ?_)
    rw [← Real.exp_nat_mul, Real.exp_le_exp, mul_comm (k : ℝ)]
    apply mul_le_mul_of_nonpos_left _ (by linarith)
    exact_mod_cast Nat.le_self_pow (by decide : 2 ≠ 0) k
  rw [summable_int_iff_summable_nat_and_neg]
  simpa using And.intro h h

private def circleWeight (u : ℝ) (N : ℕ) (k : ℤ) : ℝ :=
  let L := archiveFibers N
  if (k : ZMod L).valMinAbs = k then
    Real.exp (-u * (4 * (L : ℝ) ^ 2 * Real.sin (Real.pi * (k : ℝ) / L) ^ 2))
  else 0

private theorem weight_sum (u : ℝ) (N : ℕ) :
    ∑' k, circleWeight u N k = archiveCycleHeatTrace N u := by
  have hs : Function.support (circleWeight u N) ⊆
      Set.range (ZMod.valMinAbs : ZMod (archiveFibers N) → ℤ) := by
    intro k hk
    change circleWeight u N k ≠ 0 at hk
    refine ⟨(k : ZMod (archiveFibers N)), ?_⟩
    by_contra hn
    exact hk (by simp [circleWeight, hn])
  rw [← ZMod.injective_valMinAbs.tsum_eq hs, tsum_fintype]
  refine Finset.sum_congr rfl fun j _ => ?_
  simp only [circleWeight, ZMod.coe_valMinAbs, if_true]
  rw [← cycle_sample, ZMod.coe_valMinAbs]

private theorem weight_limit (u : ℝ) (k : ℤ) :
    Tendsto (fun N => circleWeight u N k) atTop
      (𝓝 (Real.exp (-(4 * Real.pi ^ 2 * u) * (k : ℝ) ^ 2))) := by
  have hc := (fixed_mode_convergence (fun r => if r = A then k else 0)).comp
    (tendsto_add_atTop_nat 2)
  have he := (Real.continuous_exp.tendsto _).comp (hc.const_mul (-u))
  simp [discreteProductLaplacianEigenvalue, continuumFlatTorusEigenvalue, Function.comp_def,
    apply_ite, ite_div, ite_pow, -neg_mul] at he
  rw [show -(4 * Real.pi ^ 2 * u) * (k : ℝ) ^ 2 = -u * (4 * Real.pi ^ 2 * (k : ℝ) ^ 2) by ring]
  refine he.congr' ?_
  filter_upwards [eventually_ge_atTop (2 * k.natAbs)] with N hN
  have hk : (k : ZMod (archiveFibers N)).valMinAbs = k :=
    (ZMod.valMinAbs_spec _ _).mpr ⟨rfl, by
      simp only [Set.mem_Ioc, archiveFibers]
      omega⟩
  simp only [circleWeight, hk, if_true]
  simp [archiveFibers]

private theorem weight_bound {u : ℝ} (hu : 0 < u) (N : ℕ) (k : ℤ) :
    ‖circleWeight u N k‖ ≤ Real.exp (-(16 * u) * (k : ℝ) ^ 2) := by
  let L := archiveFibers N
  by_cases hk : (k : ZMod L).valMinAbs = k
  · have ht : 0 < (L : ℝ) := by exact_mod_cast Nat.pos_of_ne_zero (NeZero.ne L)
    have hs := ((ZMod.valMinAbs_spec _ _).mp hk).2
    have ha : |(k : ℝ)| * 2 ≤ (L : ℝ) := by
      have hi : |k| * 2 ≤ (L : ℤ) := by
        rw [← abs_of_nonneg (show (0 : ℤ) ≤ 2 by decide), ← abs_mul, abs_le]
        exact ⟨hs.1.le, hs.2⟩
      exact_mod_cast hi
    have hπ := Real.pi_pos
    let x := Real.pi * |(k : ℝ)| / L
    have hx : x ≤ Real.pi / 2 := by
      dsimp [x]
      rw [div_le_div_iff₀ ht (by norm_num)]
      nlinarith [mul_le_mul_of_nonneg_left ha hπ.le]
    have h := Real.mul_le_sin (x := x) (by dsimp [x]; positivity) hx
    have key : 16 * (k : ℝ) ^ 2 ≤ 4 * (L : ℝ) ^ 2 * Real.sin x ^ 2 := by
      calc
        _ = 4 * (L : ℝ) ^ 2 * (2 / Real.pi * x) ^ 2 := by
          dsimp [x]
          field_simp
          rw [sq_abs]
          ring
        _ ≤ _ := by gcongr
    have he : Real.sin x ^ 2 = Real.sin (Real.pi * (k : ℝ) / L) ^ 2 := by
      rcases le_total 0 (k : ℝ) with h | h
      · simp [x, abs_of_nonneg h]
      · simp [x, abs_of_nonpos h, neg_div]
    rw [he] at key
    simp only [circleWeight, hk, if_true, Real.norm_eq_abs, abs_of_pos (Real.exp_pos _),
      Real.exp_le_exp]
    change -u * (4 * (L : ℝ) ^ 2 * _) ≤ _
    linarith [mul_le_mul_of_nonneg_left key hu.le]
  · simp [circleWeight, hk, Real.exp_nonneg]

def flatTorusHeat (u : ℝ) : ℝ :=
  (∑' k : ℤ, Real.exp (-(4 * Real.pi ^ 2 * u) * (k : ℝ) ^ 2)) ^ 4

theorem archive_heat_convergence {u : ℝ} (hu : 0 < u) :
    Tendsto (fun N => Matrix.trace
      (NormedSpace.exp ((-u) • scalarDifferenceMatrix N))) atTop (𝓝 (flatTorusHeat u)) := by
  have h := tendsto_tsum_of_dominated_convergence
    (summable_gaussian (show 0 < 16 * u by positivity))
    (weight_limit u) (Eventually.of_forall (weight_bound hu))
  simp_rw [archive_product_heat_trace, ← weight_sum]
  exact h.pow 4

theorem hodge_heat_convergence {u : ℝ} (hu : 0 < u) :
    Tendsto (fun N => Matrix.trace
      (NormedSpace.exp ((-u) • (hodgeMatrix N ^ 2)))) atTop (𝓝 (16 * flatTorusHeat u)) := by
  simp_rw [hodge_heat_trace]
  exact (archive_heat_convergence hu).const_mul 16

private theorem gaussian_at_infinity :
    Tendsto (fun a : ℝ => ∑' k : ℤ, Real.exp (-a * (k : ℝ) ^ 2)) atTop (𝓝 1) := by
  let g := fun k : ℤ => if k = 0 then (1 : ℝ) else 0
  have hs : (∑' k, g k) = 1 := tsum_ite_eq 0 (fun _ => 1)
  rw [← hs]
  apply tendsto_tsum_of_dominated_convergence (summable_gaussian (a := 1) one_pos)
  · intro k
    by_cases hk : k = 0
    · simp [hk, g]
    · have hpos : 0 < (k : ℝ) ^ 2 := sq_pos_of_ne_zero (by exact_mod_cast hk)
      have h := Real.tendsto_exp_atBot.comp
        (tendsto_id.const_mul_atTop_of_neg (neg_lt_zero.mpr hpos))
      simpa [Function.comp_def, g, hk, mul_comm] using h
  · filter_upwards [eventually_ge_atTop (1 : ℝ)] with a ha k
    rw [Real.norm_eq_abs, abs_of_pos (Real.exp_pos _), Real.exp_le_exp]
    exact mul_le_mul_of_nonneg_right (neg_le_neg ha) (sq_nonneg _)

/-- Refinement first. This is the leading heat coefficient on the unit flat torus. -/
theorem flat_heat_leading_coefficient :
    Tendsto (fun u : ℝ => u ^ 2 * flatTorusHeat u) (𝓝[>] 0)
      (𝓝 (1 / (16 * Real.pi ^ 2))) := by
  have hs : Tendsto (fun u : ℝ => (1 / 4) * u⁻¹) (𝓝[>] 0) atTop :=
    tendsto_inv_nhdsGT_zero.const_mul_atTop (by norm_num)
  have h := ((gaussian_at_infinity.comp hs).pow 4).const_mul (1 / (16 * Real.pi ^ 2))
  rw [one_pow, mul_one] at h
  refine h.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with u hu
  change 0 < u at hu
  have hπ := Real.pi_pos
  have hx : 0 < 4 * Real.pi * u := by positivity
  have hp := Real.tsum_exp_neg_mul_int_sq hx
  rw [show -Real.pi * (4 * Real.pi * u) = -(4 * Real.pi ^ 2 * u) by ring,
    show -Real.pi / (4 * Real.pi * u) = -(1 / 4 * u⁻¹) by field_simp,
    ← Real.sqrt_eq_rpow] at hp
  simp only [flatTorusHeat, hp, Function.comp_apply, mul_pow, div_pow, one_pow,
    show Real.sqrt (4 * Real.pi * u) ^ 4 = (4 * Real.pi * u) ^ 2 by
      rw [show 4 = 2 * 2 from rfl, pow_mul, Real.sq_sqrt hx.le]]
  field_simp
  ring

/-- At every finite level the same rescaling gives zero. -/
theorem finite_archive_heat_leading_coefficient (N : ℕ) :
    Tendsto (fun u : ℝ => u ^ 2 * Matrix.trace
      (NormedSpace.exp ((-u) • scalarDifferenceMatrix N))) (𝓝[>] 0) (𝓝 0) := by
  simp_rw [archive_product_heat_trace]
  have h : Continuous (fun u : ℝ =>
      u ^ 2 * archiveCycleHeatTrace N u ^ 4) := by
    unfold archiveCycleHeatTrace
    fun_prop
  simpa using (h.tendsto 0).mono_left (nhdsWithin_le_nhds (s := Set.Ioi 0))

/-! Compatibility with the earlier zero-mode and cardinality checks. -/

def heatTraceFactorizationPower : ℕ := 4

theorem heatTraceFactorizationPower_eq_card_role :
    heatTraceFactorizationPower = Fintype.card Role := card_role.symm

theorem archive_product_spectrum_convergence_owner (L : ℕ) :
    (discreteProductLaplacianEigenvalue L (fun _ => 0) = 0) ∧
    (continuumFlatTorusEigenvalue (fun _ => 0) = 0) ∧
    (heatTraceFactorizationPower = 4) ∧
    (Fintype.card Role = 4) :=
  ⟨discrete_product_zero_mode L, continuum_flat_zero_mode, rfl, card_role⟩

end
end D0.Geometry
