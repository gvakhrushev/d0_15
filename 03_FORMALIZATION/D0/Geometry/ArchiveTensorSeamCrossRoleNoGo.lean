import D0.Geometry.ArchiveCochainRefinement

/-! The scalar and one-form diagonal weights are read from the same
unscaled duplication map. The result excludes transverse variation
in their ratio. A continuum curvature tensor needs a separate argument. -/

namespace D0.Geometry.ArchiveTensorSeamCrossRoleNoGo

open CochainRefinement
open scoped Matrix

noncomputable section

variable {n : ℕ}

def weight (S : ArchiveFockState) (x : ArchiveRolePhaseGroup n) : ℝ :=
  ((sector n 1 S)ᵀ * sector n 1 S) x x

def mu (x : ArchiveRolePhaseGroup n) := weight vacuumFockState x

def conductance (r : Role) (x : ArchiveRolePhaseGroup n) :=
  weight (singletonFockState r) x

def metricComponent (r : Role) (x : ArchiveRolePhaseGroup n) := mu x / conductance r x

theorem mu_eq (x : ArchiveRolePhaseGroup n) : mu x = ∏ r, mass x r := by
  simp [mu, weight, gram, vacuumFockState, fockVacuumState, mass]

private theorem mass_pos (x : ArchiveRolePhaseGroup n) (r : Role) : 0 < mass x r := by
  unfold mass
  split <;> norm_num

theorem mu_pos (x : ArchiveRolePhaseGroup n) : 0 < mu x := by
  rw [mu_eq]
  exact Finset.prod_pos fun r _ => mass_pos x r

theorem conductance_eq_mu_div_m (r : Role) (x : ArchiveRolePhaseGroup n) :
    conductance r x = mu x / mass x r := by
  have only : Finset.univ.filter (fun s => singletonFockState r s = true) = {r} := by
    ext s
    simp [singletonFockState, fockSingletonState]
  rw [conductance, weight, gram_metric_measure, mu_eq]
  simp only [fockDegree, only, Finset.card_singleton, Finset.prod_singleton]
  simp [hodgeMetricMeasureWeight, muExponent]

theorem conductance_pos (r : Role) (x : ArchiveRolePhaseGroup n) : 0 < conductance r x := by
  rw [conductance_eq_mu_div_m]
  exact div_pos (mu_pos x) (mass_pos x r)

theorem metric_component_eq_1d_seam (r : Role) (x : ArchiveRolePhaseGroup n) :
    metricComponent r x = mass x r := by
  rw [metricComponent, conductance_eq_mu_div_m]
  have h := mu_pos x
  have h' := mass_pos x r
  field_simp

theorem cross_role_variation_vanishes (r : Role) (x y : ArchiveRolePhaseGroup n)
    (h : x r = y r) : metricComponent r x = metricComponent r y := by
  simp only [metric_component_eq_1d_seam, mass, h]

theorem tensor_seam_cross_role_nogo (r s : Role) (hs : s ≠ r)
    (x : ArchiveRolePhaseGroup n) :
    forwardDifference n s (metricComponent r) x = 0 := by
  have h : roleTranslatePlus n s x r = x r := by
    simp [roleTranslatePlus, roleTranslate, roleStep, Ne.symm hs]
  rw [forwardDifference, cross_role_variation_vanishes r _ _ h, sub_self, mul_zero]

end

end D0.Geometry.ArchiveTensorSeamCrossRoleNoGo
