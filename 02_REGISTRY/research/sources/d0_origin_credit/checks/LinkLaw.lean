import LinkAccount

/-!
A lost tick can always be exposed by three old feasibility reports.
No hypothetical clock restart, prefix substitution or payment record
is used by the test. A universal cap of 27 suffices at every cut.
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

theorem combines_at (i n : ℕ) :
    combines (account fund) () i n ↔ (account fund).HasRun () i 1 ∨
      (account fund).quote i (n+1) () ≤
        (account fund).quote i 1 () + joint (y (i+1)).1 n := by
  rw [combines_iff,policy]
  have gap := missing_joint fund i n
  dsimp only at gap
  have bound := never_more fund i (i+1)
  have prev := quote_nat fund i 1
  have cost := paid_nat fund i
  omega

theorem all_27 (i : ℕ) :
    combines (account fund) () i 27 ↔ (account fund).HasRun () i 1 := by
  rw [combines_at,twenty_seven]
  have le := (from_27 fund i).1
  exact or_iff_left (Nat.not_le_of_gt le)

theorem by_name (i : ℕ) :
    combines (account fund) () i (look (y (i+1)).1) ↔ (account fund).HasRun () i 1 := by
  rw [combines_at]
  exact or_iff_left (premium_at fund i _ (fun s l pos =>
    destination s (y (i+1)).1 l pos)).not_ge

/-- No minimizer or observed cost occurs on the left-hand side. -/
theorem one_report (i : ℕ) :
    (∀ b c, sameName fund i b → admits (account fund) () (i+1) 27 c →
      admits (account fund) () i 28 (b+c)) ↔ (account fund).HasRun () i 1 := by
  simp only [same_name]
  exact all_27 fund i

theorem fixed_test (i : ℕ) :
    let a := account fund
    let c := a.quote i 28 () - a.quote i 1 () - 1
    (c=345 ∨ c=346) ∧
    (admits a () (i+1) 27 c ↔ ¬ a.HasRun () i 1) ∧
    sameName fund i (a.quote i 1 ()) ∧ ¬ admits a () i 28 (a.quote i 1 () + c) := by
  dsimp only
  rw [same_name,budget,budget,budget,← all_27,combines_iff]
  change _ ∧ (_ ↔ ¬ (account fund).quote i 28 () ≤ _) ∧ _
  obtain ⟨a,b⟩ := from_27 fund i
  omega

theorem law_of_reports (i : ℕ) :
    (∀ j ≥ i, combines (account fund) () j 27) ↔
      (∀ j, f j = dueAt y f i j) ∧
      (∀ j ≥ i, ∀ n, (account fund).HasRun () j n) ∧
      (∀ j ≥ i, ∀ n, combines (account fund) () j n) := by
  simp only [all_27]
  exact ⟨fun h => ⟨(one_step fund i).mp h,(whole fund i).mp h,
      fun j le => exact_combines (h j le)⟩,fun h => (one_step fund i).mpr h.1⟩

theorem first_report :
    (∀ i, combines (account fund) () i 27) ↔
      ∀ j, f j = joint (y 0).1 j := by
  have eq := one_step fund 0
  simp only [Nat.zero_le,forall_const,root_rule fund] at eq
  simp only [all_27]
  exact eq

#print axioms D0.Origin.Path.combines_at
#print axioms D0.Origin.Path.all_27
#print axioms D0.Origin.Path.by_name
#print axioms D0.Origin.Path.one_report
#print axioms D0.Origin.Path.fixed_test
#print axioms D0.Origin.Path.law_of_reports
#print axioms D0.Origin.Path.first_report
end D0.Origin.Path
