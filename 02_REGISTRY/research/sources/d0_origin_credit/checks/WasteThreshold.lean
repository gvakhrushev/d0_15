import WasteCap
import WasteMenu

/-!
Some extra work buys a real right at the next state. Past the exact
saturation threshold no further payment can improve any future answer.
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

def saturation (fund : Funded y f) (i : ℕ) := (account fund).quote i 1 () +
  if ∃ n, (account fund).quote i (n+1) () =
      (account fund).quote i 1 () + 2 + joint (y (i+1)).1 n then 2 else 1

def reduced (fund : Funded y f) (i : ℕ) :=
  min ((account fund).spent i ()) (saturation fund i)

def compatible (fund : Funded y f) (i v : ℕ) :=
  ∀ n, v+(account fund).quote (i+1) n () =
    max ((account fund).quote i (n+1) ()) (v+joint (y (i+1)).1 n)

variable (fund : Funded y f)
include fund

theorem limits (i : ℕ) :
    saturation fund i = (account fund).quote i 1 ()+1 ∨
    saturation fund i = (account fund).quote i 1 ()+2 := by
  unfold saturation
  split <;> omega

theorem saturated (i n : ℕ) :
    (account fund).quote i (n+1) () ≤ saturation fund i + joint (y (i+1)).1 n := by
  have cap := room_for_two fund i n (y (i+1)).1
  unfold saturation
  split
  · omega
  rename_i no
  push Not at no
  have := no n
  omega

theorem reaches (i : ℕ) :
    ∃ n, (account fund).quote i (n+1) () = saturation fund i + joint (y (i+1)).1 n := by
  unfold saturation
  split
  · exact ‹∃ _, _›
  rename_i no
  push Not at no
  specialize no 27
  refine ⟨27,?_⟩
  rw [twenty_seven] at no ⊢
  obtain ⟨a,b⟩ := from_27 fund i
  norm_num only at no ⊢
  omega

theorem compatibility (i v : ℕ) :
    compatible fund i v ↔ min v (saturation fund i) = reduced fund i := by
  unfold reduced
  constructor
  · intro same
    obtain ⟨n,eq⟩ := reaches fund i
    have updated := bill_update fund i n
    dsimp only at updated
    specialize same n
    omega
  intro clips n
  have updated := bill_update fund i n
  dsimp only at updated
  have cap := saturated fund i n
  omega

theorem enough (i : ℕ) :
    (account fund).quote i 1 () ≤ reduced fund i ∧
    reduced fund i ≤ (account fund).spent i () ∧ compatible fund i (reduced fund i) := by
  rw [compatibility]
  have hi := paid_nat fund i
  have lo := quote_nat fund i 1
  have ok := never_more fund i (i+1)
  have lt := limits fund i
  unfold reduced
  omega

theorem price_of_menu (i : ℕ) :
    IsLeast {v | compatible fund i v} (reduced fund i) := by
  refine ⟨(enough fund i).2.2,?_⟩
  intro v yes
  exact ((compatibility fund i v).mp yes).symm.trans_le (min_le_left _ _)

theorem first_useful (i : ℕ) :
    reduced fund i = (account fund).quote i 1 () ↔ (account fund).HasRun () i 1 := by
  rw [policy]
  have hi := paid_nat fund i
  have lo := quote_nat fund i 1
  have higher := limits fund i
  unfold reduced
  omega

theorem full_room (i : ℕ) :
    saturation fund i ≤ (account fund).spent i () ↔
      ∀ n, (account fund).quote (i+1) n () = joint (y (i+1)).1 n := by
  constructor
  · intro ok n
    have cap := saturated fund i n
    have cost := bill_update fund i n
    dsimp only at cost
    omega
  intro yes
  obtain ⟨n,eq⟩ := reaches fund i
  have cost := bill_update fund i n
  dsimp only at cost
  specialize yes n
  omega

#print axioms D0.Origin.Path.limits
#print axioms D0.Origin.Path.saturated
#print axioms D0.Origin.Path.reaches
#print axioms D0.Origin.Path.compatibility
#print axioms D0.Origin.Path.enough
#print axioms D0.Origin.Path.price_of_menu
#print axioms D0.Origin.Path.first_useful
#print axioms D0.Origin.Path.full_room
end D0.Origin.Path
