import D0.Matter.HiggsPhasonOrbitNoGo

/-!
# D0-HIGGS-CONDENSATION-PRESENT-CORE-MAXIMALITY-NOGO-001

Every polynomial in the given matrix commutes with it. Idempotence is an
additional restriction. The diagonal example has a moving orbit, but its
physical selection and any instability require independent arguments.
-/

namespace D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo

open D0.Matter.HiggsReturnQuotientAction D0.Matter.HiggsPhasonOrbitNoGo

/-- The linear polynomials commute by the scalar and additive laws. -/
theorem tPoly_commutes (a b : ZMod 44) :
    Commute T (a • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) + b • T) :=
  Commute.add_right ((Commute.one_right T).smul_right a) ((Commute.refl T).smul_right b)

/-- Projection onto the first coordinate. -/
def Qnc : Matrix (Fin 2) (Fin 2) (ZMod 44) := !![1, 0; 0, 0]

theorem Qnc_not_commute : ¬ Commute T Qnc := by
  intro h
  have h01 := congrArg (fun M => M (0 : Fin 2) 1) h.eq
  simp [Matrix.mul_apply, Fin.sum_univ_two, T, Qnc] at h01
  exact (by decide : (0 : ZMod 44) ≠ 1) h01

theorem higgs_condensation_present_core_maximality_nogo :
    (∀ a b : ZMod 44, Commute T (a • (1 : Matrix (Fin 2) (Fin 2) (ZMod 44)) + b • T))
      ∧ (∀ Q0 : Matrix (Fin 2) (Fin 2) (ZMod 44), Commute T Q0 → ∀ n, Commute (T ^ n) Q0)
      ∧ ¬ Commute T Qnc :=
  ⟨tPoly_commutes, fun Q0 h n => commuting_projector_has_trivial_orbit Q0 h n, Qnc_not_commute⟩

end D0.Matter.HiggsCondensationPresentCoreMaximalityNoGo
