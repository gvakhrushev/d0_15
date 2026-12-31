import LinkPair
import PathCompletion

/-!
The shorter reports are consistent at every date of a real execution.
Exactly one step is more expensive than necessary. Even a checker allowed
to try every shorter action list at the changed cut cannot recover the
difference from the menu. The two balances remain observable.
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
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}
open D0.Shared

structure PairTrial (F : ∀ d, D0.Bias.Stream d ℕ) (x a : Run device Unit) (u : Zone) : Prop where
  start : (routeOf F 0).1 = .a
  at16 : (routeOf F 16).1 = u
  first : ∀ i ≤ 15, x.here i () = a.here i ()
  same : ∀ i < 15, x.step i () = a.step i ()
  exact : ∀ i n, x.HasRun () i n
  one : a.spent 15 () = x.spent 15 () + 1
  lost : ¬ a.HasRun () 15 1
  rest : ∀ i, i ≠ 15 → a.HasRun () i 1
  short : ∀ n < look u, ∀ i, combines a () i n
  literal : ∀ w : List Move, w.length < look u → sameList (a.here 16 ()) (x.here 16 ()) w
  firstMiss : ¬ combines a () 15 (look u)
  commonMiss : ¬ combines a () 15 27
  original : acceptsAll x F
  altered : acceptsAll a F

theorem hidden_pair (u : Zone) :
    VerificationContract archive ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem archive) l) ∧
    ∃ F : ∀ d, D0.Bias.Stream d ℕ, Record F ∧ aligned F ∧
    ∃ x a : Run device Unit, PairTrial F x a u ∧
      (∀ work, tests x () archive Serial.spell work F 1) ∧
      ∀ work, tests a () archive Serial.spell work F 1 := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  obtain ⟨path,endAt⟩ := D0.Bias.available 14 .a u
  obtain ⟨F,rec,al,light,first,last⟩ := begins_with h path
  have done : (routeOf F 16).1 = u := last.trans endAt
  have align : aligned F := fun L => ⟨L+1,by omega,al _⟩
  let y := routeOf F
  let base := main_account (legal rec) first
  let a := continues (advance_ok base) 16
  have stage : through15 (dueAt y advanceOne 16) := by
    intro j le
    rw [← past _ _ _ _ (show j ≤ 16 by omega),advanceOne,if_pos le,Nat.add_zero]
  have pay : dueAt y advanceOne 16 16 = joint .a 16 + 1 := by
    rw [← past _ _ _ _ le_rfl]
    rfl
  have xok : ∀ i n, (account base).HasRun () i n :=
    fun i n => exact_at base i n (by rw [first])
  have ok : ∀ i, i ≠ 15 → (account a).HasRun () i 1 := by
    intro i ne
    rcases lt_or_gt_of_ne ne with less|more
    · apply exact_at
      rw [first]
      exact stage (i+1) less
    exact all_later (advance_ok base) 16 i more 1
  have fails := first_failure a base first stage pay
  have xall : acceptsAll (account base) F := fun {_} V {_} _ _ =>
    sound h V rec light base (account_speed h base (z:=.a) (fun _ => Nat.le_succ _))
  have aall : acceptsAll (account a) F := fun {_} V {_} _ _ =>
    sound h V rec light a (recovers (advance_ok base) h 16)
  refine ⟨checks,independent_lines,F,rec,align,account base,account a,?_,
    fun work => probes h align (xall checks Serial.spell work).2.2.2,
    fun work => probes h align (aall checks Serial.spell work).2.2.2⟩
  refine ⟨first,done,?_,?_,xok,?_,fails,ok,?_,?_,?_,?_,xall,aall⟩
  · exact fun i le => preserved base a (fun t ht => (stage t (ht.trans le)).symm)
  · intro i lt
    change [advance y (joint .a) i] = [advance y (dueAt y advanceOne 16) i]
    rw [advance,advance,stage i lt.le,stage (i+1) lt]
  · have hi := paid_nat a 15
    have lo := paid_nat base 15
    norm_num only at hi lo
    change dueAt y advanceOne 16 15 + _ = dueAt y advanceOne 16 16 at hi
    rw [stage 15 le_rfl,pay] at hi
    omega
  · intro n small i
    by_cases eq : i=15
    · subst i
      exact (delay a base first stage (by rw [done]; exact small)).1
    exact exact_combines (ok i eq) n
  · intro w short
    exact common_lists a base first stage w (by rw [done]; exact short)
  · rw [← done]
    exact mt (by_name a 15).mp fails
  · exact mt (all_27 a 15).mp fails

#print axioms D0.Origin.Path.hidden_pair
end D0.Origin.Path
