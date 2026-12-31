import Histories

/-!
Endpoint exchanges alone force the law of every recorded path.
The common comparison word in a class is arbitrary. A single spanning
star per class suffices. The calibrated endpoints are never given to
the old decoder.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice Zone D0.Stationary MeasureTheory Filter
open D0.Far (amp amp_pos)
open D0.Foundation.VerifiabilityNecessity

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s : Zone} {p r k : ℝ} {P : VerificationProtocol} {d : ℕ}

theorem one_more (h : Scale p r k) (u : Orders d s) :
    (∑ e, weight r (d+1) s (attach d s u e)) = weight r d s u := by
  have pos : 0 < r := by linarith [h.left]
  simp only [weight,complete,← Finset.sum_div,path_sum h,pow_succ]
  field_simp

namespace HistoryBook
variable (H : HistoryBook μ s)

/-- Equal mass within each terminal class fixes the relative class
masses as well. This conclusion does not use a stationary law. -/
theorem tall (h : Scale p r k) (eq : H.Fair) (n : ℕ) (u : Orders (n+2) s) :
    H.value (n+2) u = weight r (n+2) s u * μ.real ((H.frame (n+2)).atZone s) := by
  let g := fun n t => H.per n t * (r^(n+2)*amp r s)/amp r t
  have a : Reverse g := scaled h s H.per (fun _ _ => measureReal_nonneg)
    (H.recurrence eq)
  have pos : 0 < r := by linarith [h.left]
  have eqv (x : Orders (n+2) s) : H.value (n+2) x = weight r (n+2) s x * g n Zone.a := by
    rw [H.from_end eq n x,a.uniform n Zone.a (arriving (n+2) s x)]
    have z := amp_pos h (arriving (n+2) s x)
    have y := amp_pos h s
    unfold weight g
    field_simp
  have total := H.actual_sum (n+2)
  simp only [eqv,← Finset.sum_mul,weight_sum h, one_mul] at total
  rw [eqv,total]

theorem down (h : Scale p r k)
    (long : ∀ x : Orders (d+1) s, H.value (d+1) x =
      weight r (d+1) s x * μ.real ((H.frame (d+1)).atZone s))
    (u : Orders d s) :
    H.value d u = weight r d s u * μ.real ((H.frame d).atZone s) := by
  rw [H.longer]
  simp only [long,H.same d,← Finset.sum_mul,one_more h]

theorem from_swaps (h : Scale p r k) (eq : H.Fair) (d : ℕ) (u : Orders d s) :
    H.value d u = weight r d s u * μ.real ((H.frame d).atZone s) :=
  H.down h (H.down h (H.tall h eq d)) u

def Exchanges (P : VerificationProtocol) (r k : ℝ) : Prop :=
  ∀ n t, ∃ v : Orders (n+2) s, arriving (n+2) s v = t ∧
    ∀ u : Orders (n+2) s, u ≠ v → arriving (n+2) s u = t →
      ∃ᶠ L in atTop, (H.frame (n+2)).Permitted μ P r k (swap s u v) L

theorem fair_by_tests (h : Scale p r k) (V : VerificationContract P)
    (ok : H.Exchanges P r k) : H.Fair := by
  intro n u w e
  obtain ⟨v,hv,tests⟩ := ok n (arriving (n+2) s w)
  have eq (x : Orders (n+2) s) (a : arriving (n+2) s x = arriving (n+2) s w) :
      H.value (n+2) x = H.value (n+2) v := by
    by_cases same : x=v
    · rw [same]
    exact equal_routes h (by omega) V (H.visible (n+2)) (a.trans hv.symm) (tests x same a)
  exact (eq u e).trans (eq w rfl).symm

theorem law (h : Scale p r k) (V : VerificationContract P) (ok : H.Exchanges P r k)
    (d : ℕ) (u : Orders d s) :
    μ.real ((H.frame d).named s u) =
      weight r d s u * μ.real ((H.frame d).atZone s) :=
  H.from_swaps h (H.fair_by_tests h V ok) d u

#print axioms tall
#print axioms from_swaps
#print axioms fair_by_tests
#print axioms law

end HistoryBook
end D0.Bias
