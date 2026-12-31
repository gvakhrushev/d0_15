import PathWords

/-!
Repeat a finite context at an arbitrarily prescribed feasible spacing.
Only two filler edges are needed to return from any end zone to any
starting zone. The repetitions belong to the original order alphabet.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

open D0.ScenePrice.Zone

theorem suffix (rec : Record F) (i d : ℕ) (z : Zone) (a : Orders d z)
    (m : ℕ) (w : Orders m (arriving d z a))
    (got : item F (m+d) i = ⟨z,appendTail m d z a w⟩) :
    item F m (i+d) = ⟨arriving d z a,w⟩ := by
  induction d generalizing i z with
  | zero => exact got
  | succ d ih =>
    have rest := (congrArg (strip (m+d)) got).symm.trans (rec.next i (m+d))
    rw [show i+(d+1) = i+1+d by omega]
    cases z <;> cases a with
    | inl a =>
      simp only [strip,appendTail,D0.Origin.separate,arriving] at rest
      exact ih (i+1) _ a.2 w rest.symm
    | inr a =>
      simp only [strip,appendTail,D0.Origin.separate,arriving] at rest
      exact ih (i+1) _ a.2 w rest.symm

theorem return_word (rec : Record F) (u : Orders q z) (enough : q+2 ≤ d) :
    ∃ a : Orders d z, arriving d z a = z ∧
      ∀ i, item F d i = ⟨z,a⟩ → item F q i = ⟨z,u⟩ := by
  let t := d-(q+2)
  have eq : d=t+2+q := by unfold t; omega
  obtain ⟨w,back⟩ := D0.Bias.available t (arriving q z u) z
  rw [eq]
  exact ⟨appendTail (t+2) q z u w,(D0.Origin.last _ _ _ _ _).trans back,
    fun i => initial rec i _ _ _ _ _⟩

theorem echo (rec : Record F) (u : Orders q z) (enough : q+2 ≤ d) (L : ℕ) :
    ∃ m, ∃ w : Orders m z, ∀ i, item F m i = ⟨z,w⟩ →
      ∀ j ≤ L, item F q (i+d*j) = ⟨z,u⟩ := by
  obtain ⟨a,loop,start⟩ := return_word rec u enough
  induction L with
  | zero =>
    refine ⟨q,u,fun i h j le => ?_⟩
    simpa [Nat.eq_zero_of_le_zero le] using h
  | succ L ih =>
    obtain ⟨m,w,works⟩ := ih
    let b : Orders m (arriving d z a) := loop.symm ▸ w
    have back : (⟨arriving d z a,b⟩ : Item m) = ⟨z,w⟩ := by
      have cast_back {s t : Zone} (e : s=t) (w : Orders m t) :
          (⟨s,e.symm ▸ w⟩ : Item m) = ⟨t,w⟩ := by subst s; rfl
      exact cast_back loop w
    refine ⟨m+d,appendTail m d z a b,fun i got j le => ?_⟩
    cases j with
    | zero =>
      rw [Nat.mul_zero,Nat.add_zero]
      exact start i (initial rec _ _ _ _ _ _ got)
    | succ j =>
      rw [show i+d*(j+1) = i+d+d*j by ring]
      exact works _ ((suffix rec _ _ _ _ _ _ got).trans back) j (by omega)

#print axioms D0.Origin.Path.suffix
#print axioms D0.Origin.Path.return_word
#print axioms D0.Origin.Path.echo
end D0.Origin.Path
