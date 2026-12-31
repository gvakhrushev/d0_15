import PathWords

/-!
No distribution on the alignment of packets. Moving any counter k steps
can change only the two ends of the observed interval.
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

variable {f : ℕ → ℝ}

theorem ends (small : ∀ i, |f i| ≤ 1) (k n : ℕ) :
    |(∑ i ∈ Finset.range n, f (i+k)) - ∑ i ∈ Finset.range n, f i| ≤ 2*(k:ℝ) := by
  have eq := Finset.sum_range_add f k n
  have across := Finset.sum_range_add f n k
  rw [Nat.add_comm k n,across] at eq
  have est (j : ℕ) : |∑ t ∈ Finset.range k, f (j+t)| ≤ k := by
    apply le_trans (Finset.abs_sum_le_sum_abs _ _)
    refine (Finset.sum_le_sum (fun i _ => small (j+i))).trans ?_
    simp
  have first : |∑ t ∈ Finset.range k, f t| ≤ k := by simpa using est 0
  simp only [Nat.add_comm k] at eq
  rw [abs_le]
  have l := abs_le.mp first
  have u := abs_le.mp (est n)
  constructor <;> linarith [l.1,l.2,u.1,u.2]

theorem shift_limit (small : ∀ i, |f i| ≤ 1) (k : ℕ) :
    Tendsto (fun n : ℕ => ((∑ i ∈ Finset.range n, f (i+k)) -
      ∑ i ∈ Finset.range n, f i)/(n:ℝ)) atTop (𝓝 0) := by
  apply dilute (C:=0)
  intro l
  refine ⟨l+1,by omega,(l+1:ℕ)*(2*(k:ℝ)),fun n => ?_⟩
  rw [zero_mul,zero_add]
  exact mul_le_mul_of_nonneg_left (ends small k n) (Nat.cast_nonneg _)

theorem slide (small : ∀ i, |f i| ≤ 1) (M d n : ℕ) :
    |(∑ i ∈ Finset.range n, ∑ j ∈ Finset.range M, f (i+d*j)) -
      (M:ℝ)*∑ i ∈ Finset.range n, f i| ≤ M*(2*(d:ℝ)*M) := by
  have eq : (M:ℝ)*(∑ i ∈ Finset.range n, f i) =
      ∑ _ ∈ Finset.range M, ∑ i ∈ Finset.range n, f i := by
    rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul]
  rw [Finset.sum_comm,eq,← Finset.sum_sub_distrib]
  apply le_trans (Finset.abs_sum_le_sum_abs _ _)
  have each (j) (hj : j ∈ Finset.range M) :
      |(∑ i ∈ Finset.range n, f (i+d*j))-∑ i ∈ Finset.range n, f i| ≤ 2*(d:ℝ)*M := by
    apply (ends small _ _).trans
    rw [Nat.cast_mul,← mul_assoc]
    exact mul_le_mul_of_nonneg_left (Nat.cast_le.mpr (Finset.mem_range.mp hj).le) (by positivity)
  apply le_trans (Finset.sum_le_sum each)
  rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul]

theorem smooth (small : ∀ i, |f i| ≤ 1) (m : 0 < M) (n d : ℕ) (g : ℕ → ℝ)
    (all : ∀ i, d*|∑ j ∈ Finset.range M, f (i+d*j)| ≤ (M:ℝ)*g i) :
    d*|∑ i ∈ Finset.range n, f i| ≤ (∑ i ∈ Finset.range n, g i)+2*d*(d*M:ℝ) := by
  let U := ∑ i ∈ Finset.range n, ∑ j ∈ Finset.range M, f (i+d*j)
  let S := ∑ i ∈ Finset.range n, f i
  have a : d * |U| ≤ (M:ℝ)*∑ i ∈ Finset.range n, g i := by
    apply le_trans (mul_le_mul_of_nonneg_left (Finset.abs_sum_le_sum_abs _ _) (Nat.cast_nonneg _))
    rw [Finset.mul_sum,Finset.mul_sum]
    exact Finset.sum_le_sum fun i _ => all i
  have bound : M * |S| ≤ |U| + M*(2*(d:ℝ)*M) := by
    rw [← abs_of_nonneg (Nat.cast_nonneg M (α:=ℝ)),← abs_mul,abs_of_nonneg (Nat.cast_nonneg M (α:=ℝ))]
    have aa : |U-M*S| ≤ M*(2*(d:ℝ)*M) := slide small M d n
    have tr := abs_add_le U (-(U-M*S))
    rw [← sub_eq_add_neg,sub_sub_cancel,abs_neg] at tr
    exact tr.trans (add_le_add le_rfl aa)
  apply le_of_mul_le_mul_left _ (Nat.cast_pos.mpr m : 0 < (M:ℝ))
  change (M:ℝ)*(d*|S|) ≤ _
  linarith [mul_le_mul_of_nonneg_left bound (Nat.cast_nonneg (α:=ℝ) d)]

#print axioms D0.Origin.Path.ends
#print axioms D0.Origin.Path.shift_limit
#print axioms D0.Origin.Path.slide
#print axioms D0.Origin.Path.smooth
end D0.Origin.Path
