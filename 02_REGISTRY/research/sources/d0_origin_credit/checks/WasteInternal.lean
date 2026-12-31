import LinkBits
import WasteSound

/-!
The counter is obtained from old public fees alone. Count how often
the consecutive root fees increase by twelve, then count the squares
among those events. All decisions are integer functions of the tape.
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

def shortCount (s : Zone) (i : ℕ) := 13*i - joint s i

def occasions (s : Zone) (i : ℕ) := (shortCount s i).sqrt

theorem steps_12_13 (s : Zone) (i : ℕ) :
    joint s i + 12 ≤ joint s (i+1) ∧ joint s (i+1) ≤ joint s i + 13 := by
  constructor
  · rcases Nat.eq_zero_or_pos i with rfl|pos
    · rw [show joint s 0 = 0 from D0.Shared.empty _]
      exact twelve (by decide) _
    have more := D0.Shared.join (j:=1) pos (s,s) (s,s)
    exact le_trans (Nat.add_le_add_left (twelve (i:=1) (by decide) (s,s)) _) more
  have before := (premium s (i+1) (by omega)).1
  rw [show i+1+27=i+28 by omega] at before
  have cap := fee_cap s i
  omega

theorem short_formula (s : Zone) (i : ℕ) :
    shortCount s i + joint s i = 13*i := by
  apply Nat.sub_add_cancel
  induction i with
  | zero => simp [D0.Shared.joint]
  | succ i ih =>
    have step := (steps_12_13 s i).2
    omega

theorem count_step (s : Zone) (i : ℕ) :
    shortCount s i ≤ shortCount s (i+1) ∧ shortCount s (i+1) ≤ shortCount s i+1 := by
  have hi := short_formula s (i+1)
  have lo := short_formula s i
  obtain ⟨a,b⟩ := steps_12_13 s i
  omega

theorem events (s : Zone) : Sparse (occasions s) := by
  have mono := monotone_nat_of_le_succ (f:=shortCount s) fun i => (count_step s i).1
  have small (j : ℕ) : shortCount s j ≤ j := by
    induction j with
    | zero => simp [shortCount]
    | succ j ih => exact (count_step s j).2.trans (Nat.succ_le_succ ih)
  refine ⟨by simp [occasions,shortCount],fun _ _ le => Nat.sqrt_le_sqrt (mono le),?_⟩
  intro ε pos
  obtain ⟨b,cap⟩ := squares.small ε pos
  exact ⟨b,fun j => (Nat.cast_le.mpr (Nat.sqrt_le_sqrt (small j))).trans (cap j)⟩

theorem event_step (s : Zone) (i : ℕ) :
    occasions s (i+1) = occasions s i ∨
    (occasions s (i+1) = occasions s i+1 ∧ joint s (i+1) = joint s i+12) := by
  have monotone : occasions s i ≤ occasions s (i+1) := (events s).grows (Nat.le_succ i)
  rcases monotone.eq_or_lt with same|more
  · exact Or.inl same.symm
  have high := (count_step s i).2
  have diff : shortCount s i < shortCount s (i+1) :=
    lt_of_not_ge (fun le => more.not_ge (Nat.sqrt_le_sqrt le))
  have low : shortCount s i < (occasions s i+1)*(occasions s i+1) :=
    Nat.sqrt_lt.mp (Nat.lt_succ_self _)
  have cap : occasions s (i+1) ≤ occasions s i+1 := by
    have use := Nat.sqrt_le_sqrt (m:=shortCount s (i+1)) (n:=(occasions s i+1)*(occasions s i+1))
      (by omega)
    rw [Nat.sqrt_eq] at use
    exact use
  have a := short_formula s (i+1)
  have b := short_formula s i
  exact Or.inr ⟨by omega,by omega⟩

theorem repeated (s : Zone) (i B : ℕ) :
    ∃ m, ∀ n ≥ m, occasions s i + B < occasions s (i+n) := by
  have many (n : ℕ) : n ≤ shortCount s (28*n) := by
    induction n with
    | zero => exact Nat.zero_le _
    | succ n ih =>
      have u := short_formula s (28*n)
      have v := short_formula s (28*n+28)
      have w := fee_cap s (28*n)
      rw [Nat.mul_succ]
      omega
  let a := occasions s i+B+1
  refine ⟨28*(a*a),fun n late => ?_⟩
  have grow := (events s).grows (late.trans (Nat.le_add_left n i))
  exact (show a ≤ occasions s (28*(a*a)) from Nat.le_sqrt.mpr (many _)).trans grow

#print axioms D0.Origin.Path.steps_12_13
#print axioms D0.Origin.Path.short_formula
#print axioms D0.Origin.Path.count_step
#print axioms D0.Origin.Path.events
#print axioms D0.Origin.Path.event_step
#print axioms D0.Origin.Path.repeated
end D0.Origin.Path
