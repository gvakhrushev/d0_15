import D0.GRClosure.CurvedLorentzianBianchi

/- Test the exact scope of the c = -1/2 result at the repository's own covDiv.
   Vary the constant coefficient of the metric, keeping the Ricci coefficient one. -/
set_option autoImplicit false
namespace Audit20
open D0.GRClosure.CurvedLorentzianBianchi
open D0.GRClosure.CurvedLorentzianBianchi.ScaleFactor
noncomputable section

def plusMetric (S : ScaleFactor) (T : ℝ → Fin 4 → Fin 4 → ℝ) (Λ : ℝ)
    (t : ℝ) (μ ν : Fin 4) : ℝ := T t μ ν + Λ * S.g t μ ν

set_option maxHeartbeats 2000000 in
theorem independent (S : ScaleFactor) (T : ℝ → Fin 4 → Fin 4 → ℝ)
    (Λ t : ℝ) (ν : Fin 4) :
    S.covDiv (plusMetric S T Λ) t ν = S.covDiv T t ν := by
  have ha := S.a_ne_zero t
  fin_cases ν <;>
    simp [covDiv, gInv, pd, S.christoffel_closed t, Fin.sum_univ_four,
          plusMetric, g, deriv_add_const] <;>
    field_simp [ha] <;> ring

theorem test_all (c Λ : ℝ) :
    (∀ (S : ScaleFactor) (t : ℝ) (ν : Fin 4),
      S.covDiv (plusMetric S (S.perturbedTensor c) Λ) t ν = 0) ↔
      c = -(1 / 2) := by
  constructor
  · intro h
    have one := h bounceFactor 1 0
    rw [independent] at one
    exact (bounce_uniquely_forces_einstein_coeff c).mp one
  · rintro rfl S t ν
    have he : S.perturbedTensor (-(1 / 2)) = S.einstein := by
      funext t μ ν
      unfold perturbedTensor einstein
      ring
    rw [independent, he]
    exact S.einstein_covDiv_zero t ν

theorem distinguish (S : ScaleFactor) (Λ Λ' t : ℝ) (h : Λ ≠ Λ') :
    plusMetric S S.einstein Λ t 0 0 ≠ plusMetric S S.einstein Λ' t 0 0 := by
  simpa [plusMetric, g] using h

theorem constant_scalar_blind (H : ℝ) (h : 0 < H) (c Λ t : ℝ) :
    (deSitter H).covDiv (plusMetric (deSitter H) ((deSitter H).perturbedTensor c) Λ) t 0 = 0 := by
  have eq : (deSitter H).ricciScalar = fun _ => 12 * H ^ 2 :=
    funext fun x => (deSitter_ricciScalar H h x).1
  rw [independent, perturbedTensor_covDiv_zero_comp, eq]
  simp

#print axioms test_all
#print axioms distinguish
#print axioms constant_scalar_blind
end
end Audit20
