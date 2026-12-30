import Stream

/-!
A test chosen before examining any frequencies. The requirement is a
verifiable distinction under timed replacement for this restricted
family only. Two prices per vertex are sufficient. The comparison
weights receive their probabilistic interpretation in the conclusion.
-/
noncomputable section
namespace D0.Bias
open D0.Foundation.VerifiabilityNecessity D0.ScenePrice D0.Stationary
open MeasureTheory Filter
open scoped Classical

variable {d L : ℕ} {p r k : ℝ} {Ω : Type} [MeasurableSpace Ω]
  {μ : Measure Ω} [IsProbabilityMeasure μ] {P : VerificationProtocol}

def one (s : Zone) (u : Orders d s) : Feature d where
  count t x := if (⟨t,x⟩ : (w : Zone) × Orders d w) = ⟨s,u⟩ then 1 else 0
  small := by intros; split <;> norm_num

theorem target (s : Zone) (u : Orders d s) (t : Zone) :
    forecast r (one s u) t = if t=s then weight r d s u else 0 := by
  by_cases e : t = s
  · subst t
    simp [forecast,one]
  · simp [forecast,one,e]

namespace Stream
variable {b : Stream d Ω}

theorem atom (v : b.Published μ) (s : Zone) (u : Orders d s) :
    (∫ y, b.single r (one s u) y ∂μ) =
      μ.real (b.named s u) - weight r d s u * μ.real (b.atZone s) := by
  have x : MeasurableSet (b.named s u) := v.localSet 1 (fun t a =>
    (⟨t,a.1⟩ : (w : Zone) × Orders d w) = ⟨s,u⟩)
  have y : MeasurableSet (b.atZone s) := v.localSet 0 (fun t _ => t=s)
  have eq : b.single r (one s u) = fun z =>
      (b.named s u).indicator (fun _ => (1:ℝ)) z -
        (b.atZone s).indicator (fun _ => weight r d s u) z := by
    ext z
    unfold single score
    rw [target]
    simp only [one,named,atZone,Set.indicator,Set.mem_setOf_eq]
  rw [eq,integral_sub ((integrable_const _).indicator x) ((integrable_const _).indicator y),
    integral_indicator_const _ x,integral_indicator_const _ y]
  rw [smul_eq_mul,smul_eq_mul,mul_one,mul_comm (μ.real (b.atZone s))]

/-- This is an operational assumption on experiments. No probability
of a particular named path and no average code length is specified. -/
def Permitted (b : Stream d Ω) (μ : Measure Ω) (P : VerificationProtocol)
    (r k : ℝ) (f : Feature d) (L : ℕ) : Prop :=
  ∃ (t : Dictionary d L), (∀ s, Reader r f L s (t s)) ∧
    ∃ z : Shipping.Trial P μ (b.send L) t,
      ∀ᵐ y ∂μ, ∀ i : ℕ, ((i+1:ℕ):ℝ)*Shipping.baseline k d L ≤ z.slots y i

theorem margin (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (V : VerificationContract P)
    (v : b.Published μ) (f : Feature d) (adm : b.Permitted μ P r k f L) :
    L*|∫ y, b.single r f y ∂μ| ≤ 9 := by
  obtain ⟨t,ok,z,times⟩ := adm
  have bound := (b.send L).bias h hd hi V z ok (v.stays.iterate _)
    (bill_int h hd hi v f) (read_int h v f _) times
  change (L:ℝ)*|∫ y, b.read r f (steps L) y ∂μ| ≤ _ at bound
  have pos : 0 < (steps L:ℝ) := by unfold steps; positivity
  rw [linear h v,abs_mul,abs_of_pos pos,mul_left_comm] at bound
  exact le_of_mul_le_mul_left bound pos

/-- Finite certificate for excluding any proposed discrepancy. -/
theorem finite (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (V : VerificationContract P) (v : b.Published μ) (s : Zone) (u : Orders d s)
    (adm : b.Permitted μ P r k (one s u) L) :
    L * |μ.real (b.named s u) - weight r d s u * μ.real (b.atZone s)| ≤ 9 := by
  rw [← atom v]
  exact margin h hd hi V v _ adm

theorem forced (h : Scale p r k) (hd : 0 < d) (V : VerificationContract P)
    (v : b.Published μ) (s : Zone) (u : Orders d s)
    (adm : ∃ᶠ L in atTop, b.Permitted μ P r k (one s u) L) :
    μ.real (b.named s u) = weight r d s u * μ.real (b.atZone s) := by
  by_contra no
  let e := |μ.real (b.named s u) - weight r d s u * μ.real (b.atZone s)|
  have pos : 0 < e := abs_pos.mpr (sub_ne_zero.mpr no)
  obtain ⟨n,big⟩ := exists_nat_gt (9/e)
  obtain ⟨L,a,hi⟩ := (adm.and_eventually (eventually_gt_atTop n)).exists
  have c : 9 < (L:ℝ)*e :=
    (div_lt_iff₀ pos).mp (big.trans (Nat.cast_lt.mpr hi))
  exact c.not_ge (finite h hd (by omega) V v s u a)

theorem surprise (h : Scale p r k) (hd : 0 < d) (V : VerificationContract P)
    (v : b.Published μ) (s : Zone) (u : Orders d s)
    (active : 0 < μ.real (b.atZone s))
    (adm : ∃ᶠ L in atTop, b.Permitted μ P r k (one s u) L) :
    0 < μ.real (b.named s u) ∧
    -Real.logb p (μ.real (b.named s u)/μ.real (b.atZone s)) =
      k*d + D0.Far.potential p r s (arriving d s u) := by
  rw [forced h hd V v s u adm,mul_div_cancel_right₀ _ active.ne']
  exact ⟨mul_pos (weight_pos h _ _ _) active,points h _ _ _⟩

#print axioms atom
#print axioms margin
#print axioms finite
#print axioms forced
#print axioms surprise
end Stream
end D0.Bias
