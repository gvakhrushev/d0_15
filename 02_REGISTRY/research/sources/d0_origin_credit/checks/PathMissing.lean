import PathBoundary
import PathCompletion

/-!
A lost comparison is a physically distinguishable difference: one
verified continuation from the same preparation can archive the true
answer. On the actual continuation one old preparation fools every
observer. The two continuations still issue the same named orders.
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
variable {B : Stream 1 ℕ} {j₀ : Fin 502} {l₀ : Fin 457}

def alternative (b a : Run device Unit) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (i : ℕ) :=
  b.goal = a.goal ∧ (∀ j ≤ i, b.here j () = a.here j ()) ∧
    (∀ j < i, b.step j () = a.step j ()) ∧ acceptsAll a F

def loses (b : Run device Unit) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ)
    (P : VerificationProtocol) (emit : R → List Bool) (work : Expenses ℕ) (N w i : ℕ) :=
  ∃ a : Run device Unit, alternative b a F i ∧ ∃ j l,
    onFile a () P emit (F 1) work N w i j l ∧
    collision work ((F 1).send 1) (cuts b ()) emit N w (bank j l) (bank j 0) i 1

theorem possible_price (alt : alternative b₀ a₀ F i) (n : ℕ) :
    makes b₀ () i n (a₀.priceAt () i n) := by
  unfold makes
  rw [alt.1,alt.2.1 _ le_rfl]
  exact paid _ _ _ _

variable (board : Board N w work) (V : VerificationContract P) (ready : supplies emit)

include board V ready in
theorem lost_is_cheaper (bad : loses b₀ F P emit work N w i) :
    cheaper b₀ () i (N*2) := by
  obtain ⟨a,alt,j,l,ok,fail⟩ := bad
  have low := (fixed_answer board V ready).mp ok
  have high := (fixed_collision board V ready).mpr fail
  rw [fixed_answer board V ready,not_lt] at high
  exact ⟨_,possible_price alt _,low.trans_le high⟩

variable (h : Scale p r k) (rec : Record F) (light : diffuse F r)
  (fund : Funded (routeOf F) f)
include h rec light fund

theorem true_alternative (i : ℕ) :
    alternative (account fund) (account (continues fund i)) F i := by
  have same := identical_past fund i
  exact ⟨rfl,same.1,same.2,fun {_} ok {_} _ _ =>
    sound h ok rec light (continues fund i) (recovers fund h i)⟩

include board V ready

theorem failure_iff (i : ℕ) :
    loses (account fund) F P emit work N w i ↔
      ¬ (account fund).HasRun () i (N*2) := by
  constructor
  · intro bad opt
    obtain ⟨a,ok,lt⟩ := lost_is_cheaper board V ready bad
    exact lt.not_ge ((correct_price opt).le.trans (least ok))
  intro skip
  obtain ⟨j,l,crit⟩ := critical_item h fund board (F 1) i
  have yes : (account (continues fund i)).priceAt () i (N*2) =
      ((account fund).quote i (N*2) ():ℝ) := by
    rw [amount,← past _ _ _ _ le_rfl,bill_at]
  refine ⟨_,true_alternative h rec light fund i,j,l,?_,?_⟩
  · rw [fixed_answer board V ready,crit,yes,Nat.cast_add,Nat.cast_one]
    exact lt_add_of_pos_right _ one_pos
  refine (fixed_collision board V ready).mp ?_
  rw [fixed_answer board V ready,crit]
  intro hit
  obtain ⟨price,eq⟩ := price_tick (account fund) () i (N*2)
  rw [eq,Nat.cast_lt] at hit
  have low := (account fund).covers () i (N*2)
  rw [eq,Nat.cast_le] at low
  have same := Nat.le_antisymm (Nat.le_of_lt_succ hit) low
  rw [same] at eq
  exact skip ⟨(account fund).actual eq,rfl,rfl,rfl⟩

#print axioms D0.Origin.Path.possible_price
#print axioms D0.Origin.Path.lost_is_cheaper
#print axioms D0.Origin.Path.true_alternative
#print axioms D0.Origin.Path.failure_iff
end D0.Origin.Path
