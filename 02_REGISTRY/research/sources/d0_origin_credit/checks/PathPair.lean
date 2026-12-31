import PathFrontier

/-!
Two feasible calendar settings, with common depth and overhead.
Use just the first pair in the longer period and the first pair at
the second deadline in the shorter period. The physical end is the same.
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


structure Pairing (d w N L : ℕ) : Prop where
  depth : 0 < d
  lower : Calendar.width d*(w+3)+2*(w+4) ≤ N
  upper : N < Calendar.width d*(w+4)
  sameEnd : L*2 = N*3+1

theorem pairing_example : Pairing 2 2 177 266 := by constructor <;> decide

theorem calendars (w d : ℕ) (pos : 0 < d) (space : 2*(w+4)+2 ≤ Calendar.width d) :
    ∃ N L, Pairing d w N L := by
  let K := Calendar.width d
  let f := K*(w+3)+2*(w+4)
  let N := 2*(f/2)+1
  refine ⟨N,(N*3+1)/2,pos,?_,?_,?_⟩
  · unfold N f K; omega
  · rw [Nat.mul_succ (Calendar.width d) (w+3)]
    unfold N f K
    omega
  unfold N
  omega

theorem any_overhead (w : ℕ) : ∃ d N L, Pairing d w N L := by
  let d := 2*(w+4)+2
  have pos : 0 < d := by unfold d; omega
  exact ⟨d,calendars w d pos (blocks pos pos)⟩

variable (pair : Pairing d w N L)
include pair

theorem both_fit : Calendar.fitsAt N w d ∧ Calendar.fitsAt L w d := by
  have a := pair.lower
  have b := pair.sameEnd
  unfold Calendar.fitsAt
  rw [Nat.mul_comm (3+w),Nat.add_comm 3 w]
  omega

theorem first_slot : Calendar.frame L (Calendar.width d) 0 = 0 ∧
    Calendar.width d*(0+1)+2*(w+4) ≤ L*(Calendar.frame L (Calendar.width d) 0+1) := by
  have le := Nat.le_mul_of_pos_right (Calendar.width d) (by omega : 0 < w+3)
  have low := pair.lower
  have last := pair.sameEnd
  have zero : Calendar.frame L (Calendar.width d) 0 = 0 := by
    rw [Calendar.frame,Nat.mul_one]
    exact Nat.div_eq_of_lt (by omega)
  rw [zero]
  simp only [zero_add,Nat.mul_one,true_and]
  omega

theorem at_second : Calendar.frame N (Calendar.width d) (w+3) = 1 ∧
    Calendar.width d*(w+3+1)+2*(w+4) ≤ N*(Calendar.frame N (Calendar.width d) (w+3)+1) := by
  have le := Nat.le_mul_of_pos_right (Calendar.width d) (by omega : 0 < w+3)
  have low := pair.lower
  have hi := pair.upper
  rw [Nat.mul_succ (Calendar.width d) (w+3)] at hi
  have pos : 0 < N := by omega
  have next : Calendar.frame N (Calendar.width d) (w+3) = 1 := by
    rw [Calendar.frame,Nat.mul_succ (Calendar.width d) (w+3)]
    apply Nat.le_antisymm
    · apply Nat.le_of_lt_succ
      rw [Nat.div_lt_iff_lt_mul pos]
      omega
    rw [Nat.le_div_iff_mul_le pos]
    omega
  rw [next,Nat.mul_succ (Calendar.width d) (w+3)]
  omega

theorem each_slot (j : ℕ) (le : j ≤ w+3) :
    Calendar.frame N (Calendar.width d) j ≤ 1 ∧
    Calendar.width d*(j+1)+2*(w+4) ≤ N*(Calendar.frame N (Calendar.width d) j+1) := by
  rcases le.eq_or_lt with eq|lt
  · subst j; exact ⟨(at_second pair).1.le,(at_second pair).2⟩
  have low := Nat.mul_le_mul_left (Calendar.width d) (show j+1 ≤ w+3 by omega)
  have eq := pair.lower
  have zero : Calendar.frame N (Calendar.width d) j = 0 := Nat.div_eq_of_lt (by omega)
  rw [zero,Nat.zero_add,Nat.mul_one]
  omega

#print axioms D0.Origin.Path.pairing_example
#print axioms D0.Origin.Path.calendars
#print axioms D0.Origin.Path.any_overhead
#print axioms D0.Origin.Path.both_fit
#print axioms D0.Origin.Path.first_slot
#print axioms D0.Origin.Path.at_second
#print axioms D0.Origin.Path.each_slot
end D0.Origin.Path
