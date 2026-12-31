import WasteInternal

/-!
All tariffs below are specified before the next move using just the
initial zone, the depth and the old price table. In particular there
is a computable pair with identical full continuation menus.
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

def fromPrices (s : Zone) (K i : ℕ) := joint s i + K*occasions s i

theorem fund_plus (base : Funded y f) (U : ℕ → ℕ) (head : U 0 = 0) (mono : Monotone U) :
    Funded y (fun i => f i + U i) := by
  refine ⟨base.edge,by simp [base.zero,head],?_⟩
  intro j i le
  have bound := base.old j i le
  have yes := mono le
  dsimp only
  omega

variable (base : Funded y (joint s))
include base

theorem internal_bill (K : ℕ) : Funded y (fromPrices s K) :=
  fund_plus base (fun i => K*occasions s i) (by simp [(events s).start])
    (fun _ _ le => Nat.mul_le_mul_left _ ((events s).grows le))

theorem internal_speed (h : Scale p r k) (K : ℕ) :
    pace (account (internal_bill base K)) () k := by
  intro ε pos
  obtain ⟨B,flat⟩ := (events s).small (ε / ((K:ℝ)+1)) (by positivity)
  refine ⟨((K:ℝ)+1)*B,fun n => ?_⟩
  have first : (joint s n:ℝ) ≤ 2*k*n := by
    rcases Nat.eq_zero_or_pos n with rfl|plus
    · simp [D0.Shared.joint]
    linarith [D0.Shared.joint_rate h plus s]
  rw [amount,Nat.zero_add,(internal_bill base K).zero,Nat.cast_zero,sub_zero,fromPrices]
  have mul := mul_le_mul_of_nonneg_left (flat n) (show 0 ≤ (K:ℝ)+1 by positivity)
  rw [mul_add,← mul_assoc,mul_div_cancel₀ _ (by positivity : (K:ℝ)+1 ≠ 0)] at mul
  push_cast
  linarith [Nat.cast_nonneg (α:=ℝ) (occasions s n)]

theorem internal_step (K i : ℕ) :
    let a := account (internal_bill base K)
    (occasions s (i+1) = occasions s i ∧
      a.spent i () + joint s i = joint s (i+1) ∧ a.spent i () ≤ 13) ∨
    (occasions s (i+1) = occasions s i+1 ∧
      joint s (i+1) = joint s i+12 ∧ a.spent i () = 12+K) := by
  dsimp only
  have pay := paid_nat (internal_bill base K) i
  change joint s i + K*occasions s i + (account (internal_bill base K)).spent i () =
    joint s (i+1) + K*occasions s (i+1) at pay
  rcases event_step s i with same|⟨step,rare⟩
  · rw [same] at pay
    have cap := (steps_12_13 s i).2
    exact Or.inl ⟨same,by omega,by omega⟩
  rw [step,Nat.mul_succ] at pay
  exact Or.inr ⟨step,rare,by omega⟩

theorem same_service :
    menu (account (internal_bill base 4)) (account (internal_bill base 3)) := by
  apply (clipping_iff _ _).mpr
  intro i
  have cap := limits (internal_bill base 4) i
  have levels := two_levels (internal_bill base 4) i
  dsimp only at levels
  have a := internal_step base 4 i
  have b := internal_step base 3 i
  dsimp only at a b
  unfold reduced
  omega

theorem minimum_with_rights : ∀ d n, servesRights (internal_bill base 1) d n := by
  intro d n
  apply (retained_iff _ _ _).mpr
  intro i _ _
  have cap := limits (internal_bill base 1) i
  have levels := two_levels (internal_bill base 1) i
  have step := internal_step base 1 i
  dsimp only at levels step
  omega

#print axioms D0.Origin.Path.fund_plus
#print axioms D0.Origin.Path.internal_bill
#print axioms D0.Origin.Path.internal_speed
#print axioms D0.Origin.Path.internal_step
#print axioms D0.Origin.Path.same_service
#print axioms D0.Origin.Path.minimum_with_rights
end D0.Origin.Path
