import LinkLaw

/-!
A common past of length 15 for the two bills. The next name can lie in any zone,
provided the path is chosen accordingly. No shorter horizon separates
the two successor menus, even if all shorter questions can be asked.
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

private def sampleA (n : ℕ) : ℕ :=
  [0,12,25,38,51,64,76,89,102,115,128,140,153,166,179,192,205,217,230,243,256,
    269,281,294,307,320,333][n]?.getD 0

private theorem sample (n : ℕ) (pos : 0 < n) (small : n < 27) :
    joint .a n = sampleA n ∧ joint .a (16+n) = 205 + sampleA n := by
  constructor <;> apply price_test <;> interval_cases n <;> decide +kernel

theorem fee_at_16 : joint .a 16 = 205 :=
  price_test _ _ _ (by decide +kernel)

theorem hidden_before (u : Zone) (n : ℕ) (early : n < look u) :
    joint .a (16+n) = joint .a 16 + joint u n := by
  rcases Nat.eq_zero_or_pos n with rfl|pos
  · simp [D0.Shared.joint]
  have before : n < 27 := early.trans_le (by cases u <;> decide)
  rw [(sample n pos before).2,fee_at_16]
  congr 1
  symm
  cases u with
  | a => exact (sample n pos before).1
  | b =>
    change n < 4 at early
    apply price_test
    interval_cases n <;> decide +kernel
  | c =>
    change n < 3 at early
    apply price_test
    interval_cases n <;> decide +kernel

#print axioms D0.Origin.Path.fee_at_16
#print axioms D0.Origin.Path.hidden_before
end D0.Origin.Path
