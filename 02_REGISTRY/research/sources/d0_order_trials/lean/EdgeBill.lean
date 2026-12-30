import LocalMoves

/-!
Equation (69) at a retained prefix. Compare two complete accounts at
one common terminal horizon. No restart of the process at the last zone,
conditional independence or stationarity of unobserved states is assumed.
-/
noncomputable section
namespace D0.Bias.EdgeBill
open D0.ScenePrice D0.Stationary D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter
open scoped Topology

variable {d : ℕ} {s : Zone} {Ω : Type} [MeasurableSpace Ω]
  {μ : Measure Ω} [IsProbabilityMeasure μ] {H : HistoryBook μ s}
  {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol} {p r k : ℝ}

/-- Ratio on the full named record, including the path to this cut. -/
def nextMass (H : HistoryBook μ s) (u : Orders d s) (e : Orders 1 (arriving d s u)) :=
  H.value (d+1) (attach d s u e) / H.value d u

def stepPrice (p r k : ℝ) (z : Zone) (e : Orders 1 z) :=
  k + potential p r z (arriving 1 z e)

variable (h : Scale p r k) (V : VerificationContract P)
  (first : Instrument x H Y) (tests : LocalMoves.Sparse x H P)
  (u : Orders d s) (e : Orders 1 (arriving d s u))
  (active : 0 < μ.real ((H.frame d).atZone s))

include h V first tests active

theorem conditional :
    0 < H.value d u ∧
    nextMass H u e = weight r 1 (arriving d s u) e := by
  have a := LocalMoves.law h V first tests d u
  have b := LocalMoves.law h V first tests (d+1) (attach d s u e)
  have pos : 0 < H.value d u := (measured h active a).1
  refine ⟨pos, (div_eq_iff pos.ne').mpr ?_⟩
  unfold HistoryBook.value
  rw [a,b,H.same,← mul_assoc]
  congr 1
  unfold weight
  rw [complete,pow_succ,pow_one]
  have amp := (amp_pos h (arriving d s u)).ne'
  have posr : 0 < r := by linarith [h.left]
  have base := (amp_pos h s).ne'
  field_simp

theorem normalized :
    (∑ f, nextMass H u f) = 1 ∧
    (∀ f, nextMass H u f = p ^ (-stepPrice p r k (arriving d s u) f)) ∧
    (∑ f, nextMass H u f * stepPrice p r k (arriving d s u) f) =
      -(∑ f, nextMass H u f * Real.logb p (nextMass H u f)) := by
  have ratio (f) := (conditional h V first tests u f active).2
  have charge (f) : -Real.logb p (nextMass H u f) = stepPrice p r k (arriving d s u) f := by
    rw [ratio,points h,stepPrice,Nat.cast_one,mul_one]
  refine ⟨by simp only [ratio,weight_sum h], ?_, ?_⟩
  · intro f
    rw [← charge,neg_neg,ratio]
    exact (Real.rpow_logb (by linarith [h.lo] : 0 < p) (by linarith [h.lo])
      (weight_pos h _ _ _)).symm
  · rw [← Finset.sum_neg_distrib]
    refine Finset.sum_congr rfl fun f _ => ?_
    rw [← charge,mul_neg]

#print axioms conditional
#print axioms normalized

/-- Full stopped cost, including both accounts and one movement of the old address. -/
def cost (l g : ℕ → ℕ → ℝ) (z t : Zone) (T i N : ℕ) :=
  mean (l i) N + mean (g i) N + mean (moved z t T) N

/-- Successive complete bills are subtracted at the same T and N. -/
def PaidStep (s z t : Zone) (d : ℕ) (J : ℝ) (l g : ℕ → ℕ → ℝ) : Prop :=
  ∀ T ≥ d+1,
    let C := fun N => cost l g s t T (d+1) N - cost l g s z T d N
    let I := fun N => mean (saved s t T (d+1)) N - mean (saved s z T d) N
    Tendsto C atTop (𝓝 (2*J)) ∧ Tendsto I atTop (𝓝 J) ∧
      Tendsto (fun N => C N - I N) atTop (𝓝 J)

theorem increment {l g : ℕ → ℕ → ℝ}
    (before : Report p (H.frame d) μ s u (l d) (g d))
    (after : Report p (H.frame (d+1)) μ s (attach d s u e) (l (d+1)) (g (d+1))) :
    PaidStep s (arriving d s u) (arriving 1 (arriving d s u) e) d
      (stepPrice p r k (arriving d s u) e) l g := by
  intro T enough
  have act : 0 < μ.real ((H.frame (d+1)).atZone s) := by rw [H.same]; exact active
  have a := (measured h active (LocalMoves.law h V first tests d u)).2
  have b := (measured h act (LocalMoves.law h V first tests (d+1) (attach d s u e))).2
  have past := before T (by omega)
  have now := after T enough
  dsimp only at past now
  rw [a] at past
  rw [b,complete] at now
  have unit :
      k*↑(d+1:ℕ) + potential p r s (arriving 1 (arriving d s u) e)
      - (k*d + potential p r s (arriving d s u)) = stepPrice p r k (arriving d s u) e := by
    unfold stepPrice potential
    push_cast
    ring
  have c := now.1.sub past.1
  have i := now.2.1.sub past.2.1
  rw [← mul_sub,unit] at c
  rw [unit] at i
  have net := c.sub i
  rw [show ∀ j : ℝ, 2*j-j=j from fun j => by ring] at net
  exact ⟨c,i,net⟩

variable (second : Instrument y H Z) (other : Probes y μ P r k Z)
include second other

theorem actual :
    ∀ᵐ a ∂μ, a ∈ (H.frame (d+1)).named s (attach d s u e) →
      PaidStep s (arriving d s u) (arriving 1 (arriving d s u) e) d
        (stepPrice p r k (arriving d s u) e) (raw x a 0) (raw y a 0) := by
  have act : 0 < μ.real ((H.frame (d+1)).atZone s) := by rw [H.same]; exact active
  filter_upwards [(LocalMoves.book h V first tests second other d u active).2,
    (LocalMoves.book h V first tests second other (d+1) (attach d s u e) act).2] with a l r
  intro mem
  have before : a ∈ (H.frame d).named s u := by
    rw [H.extend]
    exact Set.mem_iUnion_of_mem e mem
  exact increment h V first tests u e active (l before).2.2 (r mem).2.2

theorem offered (qx : Quotes x μ) (qy : Quotes y μ) :
    ∀ᵐ a ∂μ, a ∈ (H.frame (d+1)).named s (attach d s u e) →
      PaidStep s (arriving d s u) (arriving 1 (arriving d s u) e) d
        (stepPrice p r k (arriving d s u) e) (x.charge a 0) (y.charge a 0) := by
  have act : 0 < μ.real ((H.frame (d+1)).atZone s) := by rw [H.same]; exact active
  filter_upwards [(LocalMoves.with_offers h V first tests second other qx qy d u active).2,
    (LocalMoves.with_offers h V first tests second other qx qy (d+1) (attach d s u e) act).2]
    with a l r
  intro mem
  have before : a ∈ (H.frame d).named s u := by
    rw [H.extend]
    exact Set.mem_iUnion_of_mem e mem
  exact increment h V first tests u e active (l before).1 (r mem).1

#print axioms increment
#print axioms actual
#print axioms offered

end D0.Bias.EdgeBill
