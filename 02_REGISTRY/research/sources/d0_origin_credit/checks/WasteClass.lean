import WasteCounter

/-!
Classification of every price history with exactly the same menu.
The additional integer pulses are supported on states with the cheapest
possible suffix of every length. No regularity assumption on the pulses.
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

def freshRights (fund : Funded y f) (i : ℕ) :=
  ∀ n, (account fund).quote (i+1) n () = D0.Shared.joint (y (i+1)).1 n

def optionalPay (fund : Funded y f) (U : ℕ → ℕ) :=
  ∀ i, 0 < U i → freshRights fund i

def withExtra (fund : Funded y f) (U : ℕ → ℕ) :=
  cumulative (fun i => reduced fund i + U i)

theorem sum_prices (b : Funded y f) :
    cumulative (fun i => (account b).spent i ()) = f := by
  funext i
  induction i with
  | zero => exact b.zero.symm
  | succ i ih =>
    rw [cumulative,ih]
    exact paid_nat b i

variable (fund : Funded y f)
include fund

theorem compatible_extra (ok : optionalPay fund U) (i : ℕ) :
    compatible fund i (reduced fund i + U i) := by
  rw [compatibility]
  rcases Nat.eq_zero_or_pos (U i) with no|yes
  · unfold reduced
    omega
  have full := (full_room fund i).mpr (ok i yes)
  unfold reduced
  omega

theorem with_extra (ok : optionalPay fund U) : Funded y (withExtra fund U) :=
  on_one_tape fund (compatible_extra fund ok)

theorem with_menu (ok : optionalPay fund U) :
    menu (account fund) (account (with_extra fund ok)) :=
  preserves_all fund (compatible_extra fund ok)

theorem recover_extra (other : Funded y g) (same : menu (account fund) (account other)) :
    ∃ U, optionalPay fund U ∧ g = withExtra fund U := by
  let U i := (account other).spent i () - reduced fund i
  have eq := (clipping_iff fund other).mp same
  refine ⟨U,?_,?_⟩
  · intro i pos
    apply (full_room fund i).mp
    specialize eq i
    unfold U at pos
    unfold reduced at pos eq
    omega
  have rule (i) : reduced fund i + U i = (account other).spent i () := by
    unfold U
    specialize eq i
    omega
  rw [withExtra,funext rule,sum_prices]

theorem all_schedules :
    (∃ other : Funded y g, menu (account fund) (account other)) ↔
      ∃ U, optionalPay fund U ∧ g = withExtra fund U := by
  constructor
  · rintro ⟨other,yes⟩
    exact recover_extra fund other yes
  rintro ⟨U,ok,rfl⟩
  exact ⟨with_extra fund ok,with_menu fund ok⟩

theorem separation_of_cost (U : ℕ → ℕ) (n : ℕ) :
    withExtra fund U n = cumulative (trim fund 0) n + cumulative U n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change withExtra fund U n + (reduced fund n + U n) = _
    rw [cumulative,cumulative,ih,trim,if_neg (Nat.not_lt_zero n)]
    omega

theorem only_extra (U H : ℕ → ℕ) (eq : withExtra fund U = withExtra fund H) : U = H := by
  funext i
  have now := congrFun eq i
  have next := congrFun eq (i+1)
  change withExtra fund U i + (reduced fund i+U i) =
    withExtra fund H i + (reduced fund i+H i) at next
  omega

#print axioms D0.Origin.Path.sum_prices
#print axioms D0.Origin.Path.compatible_extra
#print axioms D0.Origin.Path.with_extra
#print axioms D0.Origin.Path.with_menu
#print axioms D0.Origin.Path.recover_extra
#print axioms D0.Origin.Path.all_schedules
#print axioms D0.Origin.Path.separation_of_cost
#print axioms D0.Origin.Path.only_extra
end D0.Origin.Path
