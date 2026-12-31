import PathLast
import PathPreserve
import PathOneTick

/-!
A full extension theorem, not only two admissible examples. Every
solvent finite past can be preserved, even one with an arbitrarily
large internal expenditure. An optimal all-horizon continuation is
physical and passes the very same verification questions.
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

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}

theorem recovers (fund : Funded y f) (h : Scale p r k) (i : ℕ) :
    pace (account (continues fund i)) () k := by
  have kp := D0.Bias.strict h
  intro ε pos
  refine ⟨f i,fun j => ?_⟩
  rw [amount,zero_add,(continues fund i).zero,Nat.cast_zero,sub_zero]
  rcases le_or_gt j i with early|late
  · rw [← past y f i j early]
    have small : f j ≤ f i := (Nat.le_add_right _ _).trans (fund.old i _ early)
    exact (Nat.cast_le.mpr small).trans (le_add_of_nonneg_left (by positivity))
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le late.le
  obtain ⟨t,le,eq⟩ := D0.Shared.tight f (pairOf y) i n
  have small : (f t:ℝ) ≤ f i := Nat.cast_le.mpr
    ((Nat.le_add_right _ _).trans (fund.old i _ le))
  have pay := D0.Shared.joint_rate h (show 0 < i-t+n by omega) (y t).1
  rw [future fund,eq,Nat.cast_add]
  change (f t:ℝ)+D0.Shared.joint (y t).1 (i-t+n) ≤ _
  have width : ((i-t+n:ℕ):ℝ) ≤ (i+n:ℕ) := by exact_mod_cast (show i-t+n ≤ i+n by omega)
  linarith [mul_le_mul_of_nonneg_left width kp.le,
    mul_nonneg pos.le (Nat.cast_nonneg (α:=ℝ) (i+n))]

variable (fund : Funded (routeOf F) f) (h : Scale p r k) (V : VerificationContract P)
  (rec : Record F) (light : diffuse F r)

theorem identical_past (fund : Funded y f) (i : ℕ) :
    (∀ j ≤ i, (account fund).here j () = (account (continues fund i)).here j ()) ∧
      ∀ j < i, (account fund).step j () = (account (continues fund i)).step j () := by
  refine ⟨fun j le => preserved fund (continues fund i) (fun t small => past _ _ i t (small.trans le)),?_⟩
  intro j less
  change [advance y f j] = [advance y (dueAt y f i) j]
  rw [advance,advance,← past _ _ _ _ less,← past _ _ _ _ less.le]

include fund h V rec light in
theorem completion (emit : R → List Bool) (work : Expenses ℕ) (i : ℕ) :
    let a := account (continues fund i)
    verified a F P emit work ∧
    (∀ j ≤ i, a.here j () = (account fund).here j ()) ∧
    (∀ j < i, a.step j () = (account fund).step j ()) ∧
    (∀ j ≥ i, ∀ n, a.HasRun () j n) ∧
    (∀ n, a.priceAt () i n ≤ (account fund).priceAt () i n) ∧
    (∀ j ≥ i, lastTick (routeOf F) (dueAt (routeOf F) f i) j (a.priceAt () j 1)) := by
  have optimal := all_later fund i
  have pasts := identical_past fund i
  refine ⟨sound h V rec light (continues fund i) (recovers fund h i),
    fun j le => (pasts.1 _ le).symm,fun j le => (pasts.2 _ le).symm,optimal,?_,
    (needed_iff (continues fund i) i).mpr optimal⟩
  intro n
  rw [amount,amount,← past _ _ _ _ le_rfl]
  exact sub_le_sub (Nat.cast_le.mpr (never_more fund i _)) le_rfl

#print axioms D0.Origin.Path.recovers
#print axioms D0.Origin.Path.identical_past
#print axioms D0.Origin.Path.completion
end D0.Origin.Path
