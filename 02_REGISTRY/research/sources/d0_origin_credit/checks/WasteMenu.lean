import LinkReadout
import LinkPair
import PathPreserve

/-!
For fixed names the full set of future list tests is exactly the
family of old budget thresholds. This includes unsuccessful lists.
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

theorem quote_from_lists (a : Funded y f) (c : Funded y g) (i : ℕ)
    (same : ∀ w, sameList ((account a).here i ()) ((account c).here i ()) w) (n : ℕ) :
    (account c).quote i n () ≤ (account a).quote i n () := by
  obtain ⟨w,go,goal,pay⟩ := (account a).quoted i n ()
  obtain ⟨ok,fee,win⟩ := same w
  apply (budget (x:=account c) (v:=()) (i:=i) (n:=n)).mp
  exact ⟨_,le_rfl,w,ok.mp go,(win n).mp goal,fee.symm.trans pay⟩

theorem menu_at (b : Funded y f) (a : Funded y g) (i : ℕ) :
    (∀ w, sameList ((account b).here i ()) ((account a).here i ()) w) ↔
      ∀ n, (account b).quote i n () = (account a).quote i n () := by
  constructor
  · intro same n
    have back : ∀ w, sameList ((account a).here i ()) ((account b).here i ()) w :=
      fun w => ⟨(same w).1.symm,(same w).2.1.symm,fun j => ((same w).2.2 j).symm⟩
    exact le_antisymm (quote_from_lists a b i back n) (quote_from_lists b a i same n)
  intro eq w
  exact all_lists b a i (fun n _ => eq n) w (Nat.lt_succ_self _)

theorem menu_readings (b : Funded y f) (a : Funded y g) :
    menu (account b) (account a) ↔
      ∀ i n, (account b).quote i n () = (account a).quote i n () := by
  constructor
  · intro keep i
    apply (menu_at b a i).mp
    intro w
    exact ⟨(keep i w 0).1,(keep i w 0).2.1,fun n => (keep i w n).2.2⟩
  intro eq i w n
  have yes := (menu_at b a i).mpr (eq i) w
  exact ⟨yes.1,yes.2.1,yes.2.2 n⟩

#print axioms D0.Origin.Path.quote_from_lists
#print axioms D0.Origin.Path.menu_at
#print axioms D0.Origin.Path.menu_readings
end D0.Origin.Path
