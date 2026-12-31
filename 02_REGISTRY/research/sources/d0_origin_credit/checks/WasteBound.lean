import WasteKeep

/-!
A certificate for all finite contenders. At each new cut only one old
positive response is requested. At a strict interior cut two further
one-move permissions determine the zone. No negative answers are used.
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

variable {τ : ℕ → ℕ} {q₀ : Tape}

def attains (fund : Funded y f) (τ : ℕ → ℕ) :=
  ∀ i, (account fund).quote i (τ i + 1) () =
    reduced fund i + (account fund).quote (i+1) (τ i) ()

def smallRequest (fund : Funded y f) (τ : ℕ → ℕ) (d L : ℕ) (q : Tape) :=
  q.depth = L ∧ ∀ j, d ≤ j → j < L →
    answersAt (recallAt q (j+1)) (τ j) ((account fund).quote (j+1) (τ j) ()) ∧
      (j+1 < L → twoMoves (y (j+1)).1 (recallAt q (j+1)))

variable (fund : Funded y f)
include fund

theorem tight_challenges : ∃ τ, attains fund τ := Classical.axiomOfChoice (price_witness fund)

theorem step_bound (i : ℕ) (after : d ≤ i) (last : i < L)
    (tight : attains fund τ) (yes : smallRequest fund τ d L q₀)
    (prev : ∀ n, cumulative (trim fund d) i + (account fund).quote i n () ≤ pressure q₀ i n) :
    cumulative (trim fund d) (i+1) ≤ q₀.balance (i+1) ∧
      (i+1 < L → ∀ n, cumulative (trim fund d) (i+1) + (account fund).quote (i+1) n () ≤
        pressure q₀ (i+1) n) := by
  obtain ⟨answer,move⟩ := yes.2 i after last
  have roll (n : ℕ) : pressure q₀ (i+1) n =
      max (pressure q₀ i (n+1)) (q₀.balance (i+1)+D0.Shared.joint (q₀.zone (i+1)) n) :=
    renew q₀.balance q₀.point i n
  rw [cumulative,trim,if_neg after.not_gt]
  have lower : cumulative (trim fund d) i + reduced fund i ≤ q₀.balance (i+1) := by
    have one := pressure_low answer
    rw [roll] at one
    have paid := prev (τ i+1)
    rw [tight i] at paid
    omega
  refine ⟨lower,fun interior n => ?_⟩
  have eq := (enough fund i).2.2 n
  rw [zone_from_permission q₀ (i+1) (move interior)] at eq
  specialize prev (n+1)
  rw [roll]
  omega

theorem prefix_bound (tight : attains fund τ) (w : List Move)
    (yes : smallRequest fund τ d L (finish ((account fund).here d ()) w)) (i : ℕ)
    (after : d ≤ i) (last : i ≤ L) :
    let q := finish ((account fund).here d ()) w
    cumulative (trim fund d) i ≤ q.balance i ∧
      (i < L → ∀ n, cumulative (trim fund d) i+(account fund).quote i n () ≤ pressure q i n) := by
  induction i,after using Nat.le_induction with
  | base =>
    dsimp only
    rw [keeps_past fund d d le_rfl]
    refine ⟨?_,fun _ n => (same_past fund d n w).ge⟩
    have old := (D0.Meter.old ((account fund).here d ()) w (t:=d) le_rfl).1
    rw [old]
    simp [account,D0.Stationary.tape]
  | succ j le ih =>
    exact step_bound fund j le last tight yes ((ih (by omega)).2 last)

#print axioms D0.Origin.Path.tight_challenges
#print axioms D0.Origin.Path.step_bound
#print axioms D0.Origin.Path.prefix_bound
end D0.Origin.Path
