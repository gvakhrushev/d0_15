import PathCover
import PathBlock

/-!
Subtract the mandatory work of the tail after the last receipt.
A proportional waiting time suffices. The extra work is divided by the
packet length. No factor multiplying the principal work remains.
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

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (pass : Probe x v P emit work A N w c b)
include h V ready old pass

theorem finite_bill (n : ℕ) :
    x.priceAt v 0 n - 2*k*n ≤
      (79/5+(work.limit:ℝ)) / Calendar.width d * ((1+c:ℝ)*n+b) + 32/11 := by
  let K := Calendar.width d
  let Z (i : ℕ) := x.priceAt v 0 i - 2*k*i
  let C := (79/5+(work.limit:ℝ))/(K:ℝ)
  have kp : 0 < K := Calendar.width_pos pass.depth
  have pos : 0 < (K:ℝ) := by exact_mod_cast kp
  have nonneg : 0 ≤ C := by unfold C; positivity
  have tail (i j : ℕ) (le : i ≤ j) : Z i ≤ Z j + 32/11 := by
    obtain ⟨s,rfl⟩ := Nat.exists_eq_add_of_le le
    unfold Z
    rw [forward,Nat.cast_add]
    linarith [SingleBill.payment h old v i s]
  have go (i : ℕ) (inside : i < n) :
      ∃ m : ℕ, 0 < m ∧ m ≤ b+c*n ∧ Z (i+m) ≤ Z i + C*m := by
    obtain ⟨m,more,cap,loss⟩ := block h V ready old pass i
    refine ⟨K*m,Nat.mul_pos kp more,cap.trans (Nat.add_le_add_left (Nat.mul_le_mul_left c inside.le) _),?_⟩
    have above : 0 ≤ (d:ℝ) * ∑ j ∈ Finset.range m, flags A (i+Calendar.width d*(j+2)) :=
      mul_nonneg (Nat.cast_nonneg _) (Finset.sum_nonneg (fun _ _ => (count_bounds _ _).1))
    have rate : C*((K:ℝ)*m) = (79/5+(work.limit:ℝ))*m := by
      rw [← mul_assoc,show C*(K:ℝ) = _ from div_mul_cancel₀ _ pos.ne']
    unfold Z
    rw [forward,Nat.cast_add,Nat.cast_mul,rate]
    unfold K
    linarith
  have bound := cover nonneg tail go
  have start : Z 0 = 0 := by simp [Z,Run.priceAt,Run.sum]
  rw [start,zero_add] at bound
  convert bound using 1
  push_cast
  ring

theorem phase (a L : ℕ) (ha : a < Calendar.width d) :
    d * ∑ j ∈ Finset.range L, flags A (a+Calendar.width d*(j+2)) ≤
      (19+(work.limit:ℝ)) * ((1+c:ℝ)*L+b) := by
  let K := Calendar.width d
  let S (j : ℕ) := flags A (a+K*(j+2))
  let Y (i : ℕ) := d * ∑ j ∈ Finset.range i, S j
  have kp : 0 < K := Calendar.width_pos pass.depth
  have tail (i j : ℕ) (le : i ≤ j) : Y i ≤ Y j + 0 := by
    rw [add_zero]
    exact mul_le_mul_of_nonneg_left (Finset.sum_le_sum_of_subset_of_nonneg
      (Finset.range_mono le) (fun _ _ _ => (count_bounds _ _).1)) (Nat.cast_nonneg _)
  have go (i) (inside : i < L) :
      ∃ m : ℕ, 0 < m ∧ m ≤ b+c*L ∧ Y (i+m) ≤ Y i + (19+(work.limit:ℝ))*m := by
    obtain ⟨m,more,cap,loss⟩ := block h V ready old pass (a+K*i)
    have small : m ≤ b+c*L := by
      have le : a+K*i ≤ K*L := calc
        _ ≤ K*(i+1) := by rw [Nat.mul_succ]; unfold K at *; omega
        _ ≤ K*L := Nat.mul_le_mul_left _ inside
      apply le_of_mul_le_mul_left _ kp
      refine cap.trans ?_
      have base := Nat.le_mul_of_pos_left b kp
      calc
        _ ≤ K*b + c*(K*L) := Nat.add_le_add base (Nat.mul_le_mul_left _ le)
        _ = _ := by ring
    refine ⟨m,more,small,?_⟩
    have low := SingleBill.payment h old v (a+K*i) (Calendar.width d*m)
    rw [Nat.cast_mul] at low
    have eq (j) : S (i+j) = flags A (a+K*i+Calendar.width d*(j+2)) := by
      unfold S K
      congr 1
      ring
    unfold Y
    rw [Finset.sum_range_add,mul_add]
    simp only [eq]
    have one : (1:ℝ) ≤ m := by exact_mod_cast more
    linarith
  have bound := cover (by positivity) tail go
  have start : Y 0 = 0 := by simp [Y]
  rw [start,zero_add,add_zero] at bound
  convert bound using 1
  push_cast
  ring

#print axioms D0.Origin.Path.finite_bill
#print axioms D0.Origin.Path.phase
end D0.Origin.Path
