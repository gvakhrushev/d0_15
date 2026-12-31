import Binding
import OriginLaw

/-!
Removal tests. Ordinary correct comparison does not demand a past
identifier. Even full late equality and exact prices admit a change of
the public name. Truth alone also does not force spending the minimum.
-/
noncomputable section
namespace D0.Origin.Controls
open D0.ScenePrice D0.ScenePrice.Zone D0.Far D0.Bias D0.JointTest
open D0.Foundation.VerifiabilityNecessity
open scoped Classical

def now : VerificationProtocol where
  State := Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Bool
  record x := (x,!x)
  compare l _ x y := if l then decide (x.1 ≠ y.1) else decide (x.2 ≠ y.2)

theorem two : VerificationContract now := by
  refine ⟨inferInstanceAs (Nontrivial Bool),inferInstanceAs (Nontrivial Bool),
    inferInstanceAs (Nonempty Bool),?_⟩
  intro l c x y
  cases l <;> cases x <;> cases y <;> rfl

/-- Two different previous bits may both lead to the same current state.
The earlier bit is not among the arguments of the demanded comparison. -/
def present (history : Bool × Bool) : now.State := history.2

theorem erased : VerificationContract now ∧
    ¬ ∃ decode : now.Record → Bool, ∀ w, decode (now.record (present w)) = w.1 := by
  refine ⟨two,?_⟩
  rintro ⟨decode,ok⟩
  exact Bool.false_ne_true ((ok (false,false)).symm.trans (ok (true,false)))

/-- The branch 10 is spent on both continuations if desired. No new
meaning appears in the possible terminal predicates. -/
def pad {Q : Type} (t : Ticket Q) := Ticket.fork t t

theorem waste {Q : Type} (t : Ticket Q) :
    (pad t).work = t.work + 2 ∧ ∀ f, f ∈ (pad t).outputs ↔ f ∈ t.outputs := by
  simp [pad,Ticket.work,Ticket.outputs]

def issued : Orders 1 a := .inl (⟨0,by decide⟩,())
def swapped : Orders 1 a := .inl (⟨1,by decide⟩,())

theorem distinct : issued ≠ swapped := by
  intro e
  have h := congrArg (fun u : Orders 1 a =>
    match u with | .inl q => q.1.val | .inr _ => 0) e
  exact (by decide : (0 : ℕ) ≠ 1) h

theorem plain (v : Orders 1 a) (K n w : ℕ) :
    Using (original {v} K n) id (Orders n b × Orders n b) w ↔
    old (arriving 1 a v) b K n ≤ w := by
  rw [reference_iff (original_injective _ _ _),old_test,singleton,
    and_iff_right (by intro x q eq; exact eq)]

/-- A wrong public label with the same endpoint has the same measured
frontier at every resolution, even with a completely independent right
reference. The masked test rejects it at *every* budget. -/
theorem substitution (K n : ℕ) :
    issued ≠ swapped ∧
    (∀ w, Using (original {issued} K n) id (Orders n b × Orders n b) w ↔
          Using (original {swapped} K n) id (Orders n b × Orders n b) w) ∧
    ∃ z : Whole 1 a K n, z.1 ≠ issued ∧
      ∀ w, ¬ Using (original {swapped} K n) (mask issued z) (Orders n b × Orders n b) w := by
  refine ⟨distinct,fun w => (plain issued K n w).trans (plain swapped K n w).symm,
    completion swapped K n,Ne.symm distinct,?_⟩
  intro w ok
  have off : (completion swapped K n).1 ≠ issued := Ne.symm distinct
  exact distinct (((trial _ (by decide) off b w).mp ok).1 swapped (by simp)).symm

/-- A common loss remains invisible if we normalize raw scores without
identifying them with the actual old test. -/
theorem shifted {p r k : ℝ} (h : D0.Stationary.Scale p r k)
    (δ : ℝ) (d : ℕ) (s : Zone) (u : Orders d s) :
    p ^ (-(2*J p r u - (J p r u - δ))) = p ^ (-δ) * D0.Bias.weight r d s u := by
  have pp : 0 < p := by linarith [h.lo]
  rw [show -(2*J p r u - (J p r u - δ)) =
    -δ + Real.logb p (D0.Bias.weight r d s u) by unfold J; ring,
    Real.rpow_add pp,Real.rpow_logb pp (by linarith [h.lo]) (weight_pos h _ _ _)]

end D0.Origin.Controls

#print axioms D0.Origin.Controls.two
#print axioms D0.Origin.Controls.erased
#print axioms D0.Origin.Controls.waste
#print axioms D0.Origin.Controls.distinct
#print axioms D0.Origin.Controls.plain
#print axioms D0.Origin.Controls.substitution
#print axioms D0.Origin.Controls.shifted
