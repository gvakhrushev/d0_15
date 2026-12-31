import WasteThree

/-!
A concrete lost comparison. Immediately after every marked increment
the expensive history and its canonical reduction can still buy all
27 moves for 345 ticks. No run with a cheapest preceding move can do so.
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
variable (fund : Funded y f)
include fund

theorem excludes_345 (i : ℕ) (best : (account fund).HasRun () i 1) :
    ¬ admits (account fund) () (i+1) 27 345 := by
  intro yes
  have le := (combines_iff.mp (exact_combines best 27))
  have low := (from_27 fund i).1
  have hi := budget.mp yes
  norm_num only at le
  omega

theorem advance_tariff (i : ℕ) (can : admits (account fund) () (i+1) 27 345) :
    13 ≤ (account fund).spent i () := by
  have low := (account fund).join i 27 ()
  have cheap := budget.mp can
  have options := two_levels fund i
  norm_num only at low options
  omega

theorem at_345 (i : ℕ) (paid : saturation fund i ≤ (account fund).spent i ()) :
    admits (account fund) () (i+1) 27 345 := by
  rw [budget,(full_room fund i).mp paid,twenty_seven]

omit fund
variable (base : Funded y (joint s))
include base

theorem lost_right (d i : ℕ) (after : d ≤ i) (extra : occasions s i < occasions s (i+1)) :
    let b := internal_bill base 4
    admits (account b) () (i+1) 27 345 ∧
    admits (account (cut_bill b d)) () (i+1) 27 345 ∧
    ¬ admits (account (continues b d)) () (i+1) 27 345 ∧
    ¬ servesRights b i 1 := by
  let b := internal_bill base 4
  have low := limits b i
  have levels := two_levels b i
  dsimp only at levels
  have used : (account b).spent i () = 16 := by
    rcases internal_step base 4 i with same|go
    · exact (extra.ne' same.1).elim
    exact go.2.2
  have high : saturation b i < (account b).spent i () := by omega
  have yes := at_345 b i high.le
  have same := (menu_readings _ _).mp (cut_menu b d)
  refine ⟨yes,?_,excludes_345 (continues b d) i (all_later b d i after 1),?_⟩
  · change admits (account (cut_bill b d)) () _ _ _
    rw [budget,← same]
    exact budget.mp yes
  intro no
  exact high.not_ge ((retained_iff b i 1).mp no i le_rfl (by omega))

omit base in
theorem again_after (s : Zone) (M : ℕ) :
    ∃ i ≥ M, occasions s i < occasions s (i+1) := by
  by_contra! absent
  obtain ⟨n,later⟩ := repeated s M 0
  have same (i : ℕ) (le : M ≤ i) : occasions s i ≤ occasions s M := by
    induction i,le using Nat.le_induction with
    | base => exact le_rfl
    | succ i hi ih => exact (absent i hi).trans ih
  have hi := later n le_rfl
  have lo := same (M+n) (by omega)
  omega

#print axioms D0.Origin.Path.excludes_345
#print axioms D0.Origin.Path.advance_tariff
#print axioms D0.Origin.Path.at_345
#print axioms D0.Origin.Path.lost_right
#print axioms D0.Origin.Path.again_after
end D0.Origin.Path
