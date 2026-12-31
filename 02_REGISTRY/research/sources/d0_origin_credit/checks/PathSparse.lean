import PathAlternatives

/-!
An arbitrary internal nondecreasing, sublinear counter. Two possible
charges for its increments. There is no renewal, no independent source
of work, and no change of the order goal.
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
open D0.Origin.SingleBill
variable {H : ℕ → ℕ} {l : ℕ}

structure Sparse (H : ℕ → ℕ) : Prop where
  start : H 0 = 0
  grows : Monotone H
  small : ∀ ε : ℝ, 0 < ε → ∃ b : ℝ, ∀ j : ℕ, (H j:ℝ) ≤ ε*j+b

theorem squares : Sparse Nat.sqrt := by
  refine ⟨by decide,fun _ _ hi => Nat.sqrt_le_sqrt hi,fun ε pos => ⟨1/(4*ε),fun j => ?_⟩⟩
  have hi : (j.sqrt:ℝ)*j.sqrt ≤ j := by exact_mod_cast Nat.sqrt_le j
  have aux : 4*ε*(1/(4*ε))=1 := by field_simp
  apply le_of_mul_le_mul_left _ (show 0 < 4*ε by positivity)
  linarith [sq_nonneg (2*ε*j.sqrt-1),mul_le_mul_of_nonneg_left hi (sq_nonneg ε)]

/-- Any subcollection of the increments, with their true dates. -/
structure Savings (H U : ℕ → ℕ) : Prop where
  start : U 0 = 0
  grows : Monotone U
  within : ∀ {i j}, i ≤ j → U j + H i ≤ H j + U i

def charge (k : ℝ) (H U : ℕ → ℕ) (n : ℕ) := high k n + 3*H n - U n

variable {U : ℕ → ℕ} (h : Scale p r k) (sp : Sparse H)
  (sel : Savings H U) (edge : ∀ i, (y i).1 ≠ (y (i+1)).1)
include sp

theorem untouched : Savings H (fun _ => 0) :=
  ⟨rfl,monotone_const,fun le => by simpa using sp.grows le⟩

theorem after_cut (i : ℕ) : Savings H (fun j => H j-H i) := by
  refine ⟨by simp [sp.start],fun _ _ le => Nat.sub_le_sub_right (sp.grows le) _,?_⟩
  intro a b le
  have hi := sp.grows le
  omega

theorem within_rate (sel : Savings H U) (j : ℕ) : U j ≤ H j := by
  simpa only [sel.start,sp.start,Nat.add_zero] using sel.within (Nat.zero_le j)

include sel

theorem give_back (k : ℝ) (n : ℕ) : charge k H U n + U n = charge k H (fun _ => 0) n := by
  simp only [charge,Nat.sub_zero]
  have credit := within_rate sp sel n
  omega

include h edge

theorem funded : Funded y (charge k H U) := by
  have base := any_choice h edge (top_choice k)
  refine ⟨edge,by simp [charge,base.zero,sp.start,sel.start],?_⟩
  intro j i le
  have enough := base.old j _ le
  have more := sp.grows le
  have credit := sel.within le
  have cap := within_rate sp sel i
  unfold charge
  omega

theorem paced : pace (account (funded h sp sel edge)) () k := by
  intro ε pos
  obtain ⟨B,flat⟩ := sp.small (ε/3) (by positivity)
  refine ⟨3*B,fun n => ?_⟩
  have kp := D0.Bias.strict h
  have first : (high k n:ℝ) ≤ 2*k*n := Nat.floor_le (by positivity)
  have low : (charge k H U n:ℝ) ≤ ↑(high k n+3*H n) := Nat.cast_le.mpr (Nat.sub_le _ _)
  rw [amount,Nat.zero_add,(funded h sp sel edge).zero,Nat.cast_zero,sub_zero]
  push_cast at low
  linarith [flat n]

theorem extra (i n : ℕ) :
    (account (funded h sp (untouched sp) edge)).priceAt () i n =
      (account (funded h sp sel edge)).priceAt () i n + (U (i+n)-U i:ℕ) := by
  rw [amount,amount,← give_back sp sel k (i+n),← give_back sp sel k i,
    Nat.cast_sub (sel.grows (Nat.le_add_right i n))]
  push_cast
  ring

theorem ordered_work (i n : ℕ) :
    (account (funded h sp sel edge)).priceAt () i n ≤
      (account (funded h sp (untouched sp) edge)).priceAt () i n := by
  rw [extra h sp sel edge]
  exact le_add_of_nonneg_right (by positivity)

#print axioms D0.Origin.Path.squares
#print axioms D0.Origin.Path.untouched
#print axioms D0.Origin.Path.after_cut
#print axioms D0.Origin.Path.within_rate
#print axioms D0.Origin.Path.give_back
#print axioms D0.Origin.Path.funded
#print axioms D0.Origin.Path.paced
#print axioms D0.Origin.Path.extra
#print axioms D0.Origin.Path.ordered_work
end D0.Origin.Path
