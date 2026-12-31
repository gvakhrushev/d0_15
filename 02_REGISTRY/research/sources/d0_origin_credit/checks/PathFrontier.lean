import PathDial

/-!
Whenever the stale input can afford the complete initial segment
at zero extra load, the first passing setting is one more than the
actual remaining budget. Both success and refusal matter.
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


def lastFailure (test : ℕ → Prop) (b : ℕ) := ¬ test b ∧ test (b+1)

theorem price_tick (x : Run D Ω) (v : Ω) (i n : ℕ) :
    ∃ a : ℕ, x.priceAt v i n = (a:ℝ) := ⟨_,x.sum i n v⟩

theorem integer_left (ok : 0 ≤ leftOver x v A t u N w i j) :
    ∃ a : ℕ, leftOver x v A t u N w i j = (a:ℝ) := by
  unfold leftOver at *
  dsimp only at *
  obtain ⟨b,eq⟩ := price_tick x v i (N*(Calendar.frame N (Calendar.width d) j+2))
  rw [eq] at ok ⊢
  let carry := Batch.saved (Calendar.keep N (Calendar.width d)) (j+1)
  let need := D0.Shared.joint .a N + w*(Calendar.frame N (Calendar.width d) j+1) +
    sumAt (A.send d) t u i (j+1)
  have enough : need ≤ b+carry := by
    have high : (need:ℝ) ≤ (b:ℝ)+carry := by
      unfold need carry
      rw [Nat.cast_add,Nat.cast_add,Nat.cast_mul]
      linarith
    exact_mod_cast high
  refine ⟨b+carry-need,?_⟩
  rw [Nat.cast_sub enough,Nat.cast_add]
  unfold need carry
  simp only [Nat.cast_add,Nat.cast_mul]
  ring

theorem last_failure (V : VerificationContract P) (ready : supplies emit) (pos : 0 < N)
    (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (ok : ∀ j ≤ n, 0 ≤ leftOver x v A t u N w i j) :
    ∃ a : ℕ, (∀ b, lastFailure (byPair x v P emit A t u N w i n) b ↔ b=a) ∧
      leftOver x v A t u N w i n = (a:ℝ) := by
  obtain ⟨a,eq⟩ := integer_left (ok n le_rfl)
  have test := can_read V ready pos left right n (fun j early => ok j early.le)
  refine ⟨a,fun b => ?_,eq⟩
  rw [lastFailure,test,test,eq,Nat.cast_lt,Nat.cast_lt]
  omega

theorem ample (h : Scale p r k) (old : SingleBill.retest x)
    (hd : 0 < d) (jump : ∀ i, A.jump i = i+d) (pos : 0 < N)
    (left : OneReader.fits_all d .a d t) (right : OneReader.fits_all d .b d u)
    (early : j ≤ w+3) (frame : Calendar.frame N (Calendar.width d) j ≤ 1)
    (time : Calendar.width d*(j+1)+2*(w+4) ≤ N*(Calendar.frame N (Calendar.width d) j+1)) :
    0 ≤ leftOver x v A t u N w i j := by
  let f := Calendar.frame N (Calendar.width d) j
  have dates : (Calendar.width d:ℝ)*(j+1:ℕ)+2*((w:ℝ)+4) ≤ (N:ℝ)*(f+1:ℕ) := by
    exact_mod_cast time
  have slack := mul_le_mul_of_nonneg_left dates (show 0 ≤ 2*k by linarith [D0.Bias.strict h])
  have bill := SingleBill.payment h old v i (N*(f+2))
  have reserve := D0.Shared.joint_rate h pos .a
  have raw := two_fees h hd jump left right i (j+1)
  have small : (j:ℝ) ≤ (w:ℝ)+3 := by exact_mod_cast early
  have first : (f:ℝ) ≤ 1 := by exact_mod_cast frame
  have mark := Nat.cast_nonneg (α:=ℝ) (Batch.saved (Calendar.keep N (Calendar.width d)) (j+1))
  have discount := mul_nonneg (Nat.cast_nonneg (α:=ℝ) d) (Finset.sum_nonneg
    (s:=Finset.range (j+1)) (fun m _ => (count_bounds A (i+Calendar.width d*(m+2))).1))
  have rate := mul_le_mul_of_nonneg_right (show 6 ≤ k by linarith [(D0.Far.bounds h).1])
    (show 0 ≤ (w:ℝ)+4 by positivity)
  have fixed := mul_le_mul_of_nonneg_left first (Nat.cast_nonneg w)
  unfold leftOver
  dsimp only
  unfold f at *
  push_cast at slack bill raw ⊢
  linarith [Nat.cast_nonneg (α:=ℝ) w]

#print axioms D0.Origin.Path.price_tick
#print axioms D0.Origin.Path.integer_left
#print axioms D0.Origin.Path.last_failure
#print axioms D0.Origin.Path.ample
end D0.Origin.Path
