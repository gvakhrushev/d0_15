import D0.Condensed.CoframeCovarianceTower
import D0.Condensed.GoldenRGFlow
import D0.Condensed.TorusMeasureUniqueness
import D0.Condensed.TorusSpectralPropinquity

/- Version 932f42a52515eaab348b990d83f80f5854812a12.
   Finite limits of the actual unweighted tower.
   No positive determinant, no coframe representation and no sign of p required. -/
namespace D0Audit
open D0.Condensed Filter

theorem only_zero_finite_limit {p : ℝ} {T : LightProfinite.{0}}
    (u : LightLiquidSection p T) (t : T) {a : ℝ}
    (h : Tendsto (u.toFun t) atTop (nhds a)) : a = 0 := by
  by_contra ha
  obtain ⟨B, _, hB⟩ := u.exists_uniform_bound
  have hs : Summable (fun n => |u.toFun t n| ^ p) :=
    summable_of_sum_range_le (fun _ => Real.rpow_nonneg (abs_nonneg _) _) (hB t)
  have h' := h.abs.rpow_const (p := p) (Or.inl (abs_pos.mpr ha).ne')
  exact (Real.rpow_pos_of_pos (abs_pos.mpr ha) p).ne'
    (tendsto_nhds_unique h' hs.tendsto_atTop_zero)

theorem tower_only_zero_limit (p B : ℝ) (hB : 0 ≤ B)
    (T : LightProfinite.{0}) (x : ∀ n, C(T, Fin n → Sym4Vec))
    (hcompat : ∀ n, coframeCovTruncHom T n (x (n + 1)) = x n)
    (hbound : ∀ (t : T) (N : ℕ) (k : Fin 10), ∑ i : Fin N, |x N t i k| ^ p ≤ B)
    (t : T) (G : Matrix (Fin 4) (Fin 4) ℝ)
    (hLim : ∀ i j, Tendsto (fun n =>
      coframeCov_gluing_matrix p B hB T x hcompat hbound t n i j)
      atTop (nhds (G i j))) : G = 0 := by
  ext i j
  exact only_zero_finite_limit
    (coframeCov_gluing p B hB T x hcompat hbound (sym4Index i j)) t (hLim i j)

#print axioms tower_only_zero_limit
#print axioms D0.Condensed.coframeCov_no_uniform_floor
#print axioms D0.Condensed.goldenRG_prescribed_derivative
#print axioms D0.Condensed.goldenRG_semigroup_unique
#print axioms D0.Condensed.torusCode_openUnitSquare_eq_iff
#print axioms D0.Condensed.parryArea_stationary_unique
#print axioms D0.Condensed.lip_zero_iff_const
#print axioms D0.Condensed.torus4_grid_hausdorff_tendsto_zero
end D0Audit
