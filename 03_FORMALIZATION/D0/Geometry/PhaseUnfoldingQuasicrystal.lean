import Mathlib.Topology.Instances.AddCircle.DenseSubgroup
import D0.Dynamics.ToralAutomorphism
import D0.Geometry.HurwitzRigidPhaseGenerator
import D0.Geometry.PhaseReturnBranchCount

namespace D0.Geometry

/-!
# Book 01 §01.19. Integer multiples on the unit circle

The phase orbit is dense and has no positive period. The finite windows
below are specified separately. The historical predicates denote lists of
equalities and irrationality. They assert no spatial embedding, stability
under perturbation, or absence of periods for a projected record.
-/

theorem phase_orbit_dense :
    DenseRange (fun k : ℤ => k • (D0.alphaD0 : AddCircle (1 : ℝ))) :=
  AddCircle.denseRange_zsmul_coe_iff.mpr (by simpa using alphaD0_irrational)

theorem phase_no_positive_return (n : ℕ) (hn : 0 < n) :
    n • (D0.alphaD0 : AddCircle (1 : ℝ)) ≠ 0 := by
  have h := AddCircle.denseRange_zsmul_iff.mp phase_orbit_dense
  rw [Ne, ← addOrderOf_dvd_iff_nsmul_eq_zero, h, zero_dvd_iff]
  exact hn.ne'

def StableLongRangeReturnStructure : Prop :=
  NonPeriodicPhase D0.alphaD0 /\
    D0.qT = 44 /\
      D0.d13 = 20 /\
        D0.qEW = 710 /\
          D0.DEW = 35

def PeriodicLatticeLock (alpha : Real) : Prop :=
  ¬ NonPeriodicPhase alpha

def QuasicrystalOrderNotPeriodicLattice : Prop :=
  StableLongRangeReturnStructure /\ ¬ PeriodicLatticeLock D0.alphaD0

def ToralOrderedRuntime : Prop :=
  Matrix.trace (D0.Dynamics.T ^ 2) = 3 /\
    Matrix.trace (D0.Dynamics.T ^ 3) = -4 /\
      Matrix.trace (D0.Dynamics.T ^ 5) = -11

theorem toral_runtime_supplies_quasicrystal_order :
    ToralOrderedRuntime /\
      StableLongRangeReturnStructure := by
  refine ⟨?_, ?_⟩
  · exact D0.Dynamics.trace_evolution_unfolds_d0_geometry
  · unfold StableLongRangeReturnStructure
    exact
      ⟨phi_phase_is_nonperiodic,
        D0.lcm_abcd_v11,
        D0.d13_from_return_window,
        D0.qEW_forced,
        D0.ew_depth_from_omega8⟩

theorem quasicrystal_order_not_periodic_lattice :
    QuasicrystalOrderNotPeriodicLattice := by
  unfold QuasicrystalOrderNotPeriodicLattice PeriodicLatticeLock
  constructor
  · exact (toral_runtime_supplies_quasicrystal_order).2
  · intro h
    exact h phi_phase_is_nonperiodic

structure PhaseUnfoldingQuasicrystalClosure where
  phase_nonperiodic : NonPeriodicPhase D0.alphaD0
  finite_return_branches : FiniteReturnModulusBranchCount
  quasicrystal_not_lattice : QuasicrystalOrderNotPeriodicLattice

def phaseUnfoldingQuasicrystalClosure :
    PhaseUnfoldingQuasicrystalClosure where
  phase_nonperiodic := phi_phase_is_nonperiodic
  finite_return_branches := finite_return_modulus_unfolds_branches
  quasicrystal_not_lattice := quasicrystal_order_not_periodic_lattice

end D0.Geometry
