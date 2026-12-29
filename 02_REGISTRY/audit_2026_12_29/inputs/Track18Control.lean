import D0.Condensed.FiberSpectralPropinquity
import D0.GRClosure.HeatTraceWeylAsymptotics

/- Independent controls at d14a95181. Neither modifies the original declarations.
   One constant function with two permissible estimates, and a fixed Fourier cutoff. -/
open D0.Condensed D0.GRClosure Matrix Filter Topology
noncomputable section
namespace D0Audit
local instance : NormedRing Mat16 := Matrix.frobeniusNormedRing

def field (a : ℝ) (ha : 0 ≤ a) : FiberLipFn carFiberDirac where
  toFun := fun _ => carFiberDirac
  horizLip := a
  horiz_nonneg := ha
  horiz_bound := by
    intro x y
    rw [sub_self, norm_zero]
    exact mul_nonneg ha dist_nonneg
  commBound := 0
  comm_nonneg := le_rfl
  comm_le := by intro x; simp [matComm]
  supBound := ‖carFiberDirac‖
  sup_nonneg := norm_nonneg _
  sup_le := by intro x; exact le_rfl

theorem bounds_depend_on_certificate :
    ∃ F G : FiberLipFn carFiberDirac, F.toFun = G.toFun ∧
      F.ncLipNorm = 0 ∧ G.ncLipNorm = 1 ∧
      (∀ p, matComm carFiberDirac (G.toFun p) = 0) ∧
      (∀ p q, G.toFun p = G.toFun q) := by
  refine ⟨field 0 le_rfl, field 1 zero_le_one, rfl, ?_, ?_, ?_, fun _ _ => rfl⟩
  · simp [FiberLipFn.ncLipNorm, field]
  · simp [FiberLipFn.ncLipNorm, field]
  · intro p; simp [field, matComm]

theorem zero_nonscalar :
    ∃ F : FiberLipFn carFiberDirac, F.ncLipNorm = 0 ∧
      ∀ p, (F.toFun p) 0 0 ≠ (F.toFun p) 1 1 := by
  refine ⟨field 0 le_rfl, ?_, ?_⟩
  · simp [FiberLipFn.ncLipNorm, field]
  · intro p; simp [field, carFiberDirac]

theorem fixed_cutoff_heat (K : ℕ) :
    Tendsto (fun t : ℝ => t ^ 2 * heatCAR K t) (𝓝[>] (0 : ℝ)) (𝓝 0) := by
  have hc : Continuous (heatCAR K) := by
    unfold heatCAR heat4D heat1D
    fun_prop
  have h : Continuous (fun t : ℝ => t ^ 2 * heatCAR K t) := by fun_prop
  simpa using (h.continuousAt (x := (0 : ℝ))).continuousWithinAt
    (s := Set.Ioi (0 : ℝ)) |>.tendsto

#print axioms bounds_depend_on_certificate
#print axioms zero_nonscalar
#print axioms fixed_cutoff_heat
end D0Audit
end
