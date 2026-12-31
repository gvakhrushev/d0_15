import EntropyGap

/-!
For every issued name the comparison uses a real history in that
cylinder and the very two states reached just after the issuance.
Rivals may choose their continuation separately at every name and every
scale. The statistical test is a consequence, not an assumption.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.Forecast MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D E : ProspectiveDynamics} {p r k : ℝ} {Y Z : Ω → Ω}
  {s : Run D Ω} {t : Run E Ω} {z o : Zone} {d m N : ℕ}

def showBill (s : Run D Ω) (t : Run E Ω) (o : Zone) (d m N : ℕ)
    (f : Orders 1 z → Ω) (e : Orders 1 z) := panel s t (f e) o z (arriving 1 z e) d m N

def rivals (s : Run D Ω) (t : Run E Ω) (d m N : ℕ)
    (f : Orders 1 z → Ω) (c : Orders 1 z → ℝ) :=
  ∀ e, ∃ a b, makes s (f e) (d+1) N a ∧ makes t (f e) (d+1) N b ∧
    c e = bill z (arriving 1 z e) m N a b

theorem available (s : Run D Ω) (t : Run E Ω) (o : Zone) (d m N : ℕ)
    (f : Orders 1 z → Ω) : rivals s t d m N f (showBill s t o d m N f) :=
  fun e => ⟨_,_,paid s (f e) (d+1) N,paid t (f e) (d+1) N,account ..⟩

theorem no_escape (h : Scale p r k) (v : s.Replay) (other : t.Replay) (pos : 0 < N)
    {f : Orders 1 z → Ω} {w c : Orders 1 z → ℝ} (trial : probability w)
    (legal : rivals s t d m N f c) :
    distance w (weight r 1 z) / Real.log p ≤ excess p w c + radius p r k z m N := by
  have fixed (e : Orders 1 z) : stepPrice p r k z e = -Real.logb p (weight r 1 z e) := by
    rw [points h,stepPrice,Nat.cast_one,mul_one]
  refine (lower (by linarith [h.lo] : 1 < p) (weight_pos h 1 z) (weight_sum h 1 z)
    fixed trial).trans (comparison trial ?_)
  intro e
  obtain ⟨a,b,x,y,eq⟩ := legal e
  rw [eq]
  exact cheaper h v other x y pos _ _ m

variable [MeasurableSpace Ω] {μ : Measure Ω}

def Good (s : Run D Ω) (t : Run E Ω) (k : ℝ) (Y Z : Ω → Ω) (x : Ω) :=
  Work.Clock s k Y x ∧ Work.Clock t k Z x

theorem achieved (h : Scale p r k) (v : Signal s Y μ) (other : Signal t Z μ)
    (pos : 0 < N) {f : Orders 1 z → Ω} (healthy : ∀ e, Good s t k Y Z (f e))
    (o : Zone) (d m : ℕ) :
    excess p (weight r 1 z) (showBill s t o d m N f) ≤ radius p r k z m N := by
  have target := predicted_law h z
  have identity : excess p (weight r 1 z) (stepPrice p r k z) = 0 :=
    sub_eq_zero.mpr (((target.2.2 _ target.1).2).mpr rfl).symm
  have comp (e : Orders 1 z) : showBill s t o d m N f e ≤
      stepPrice p r k z e + radius p r k z m N :=
    within h v (healthy e).1 other (healthy e).2 o _ _ d m pos
  simpa only [identity,zero_add] using comparison (p:=p) target.1 comp

/-- The actual distribution and history-wise paid strategy cannot be
improved by an amount bounded away from zero. This is uniform over the
whole class of policies, including policies changing with the scale. -/
theorem stable (h : Scale p r k) (v : Signal s Y μ) (other : Signal t Z μ)
    (pos : 0 < N) {f : Orders 1 z → Ω} (healthy : ∀ e, Good s t k Y Z (f e))
    (o : Zone) {w c : Orders 1 z → ℝ} (trial : probability w) (legal : rivals s t d m N f c) :
    let q := weight r 1 z
    excess p q (showBill s t o d m N f) + distance w q / Real.log p ≤
      excess p w c + 2 * radius p r k z m N := by
  dsimp only
  linarith [achieved h v other pos healthy o d m,no_escape h v.tests other.tests pos trial legal]

#print axioms D0.Origin.Competition.available
#print axioms D0.Origin.Competition.no_escape
#print axioms D0.Origin.Competition.achieved
#print axioms D0.Origin.Competition.stable
end D0.Origin.Competition
