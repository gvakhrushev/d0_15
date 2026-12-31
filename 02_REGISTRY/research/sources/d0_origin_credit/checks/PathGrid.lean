import PathLedger

/-!
A sum over every possible starting place is controlled by the same
dictionary, including the two packets skipped before the first question.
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

theorem group (f : ℕ → ℝ) (K L : ℕ) :
    ∑ i ∈ Finset.range (K*L), f i =
      ∑ a ∈ Finset.range K, ∑ j ∈ Finset.range L, f (a+K*j) := by
  induction L with
  | zero => simp
  | succ L ih =>
    rw [Nat.mul_succ,Finset.sum_range_add,ih]
    simp only [Finset.sum_range_succ,Finset.sum_add_distrib]
    congr 1
    exact Finset.sum_congr rfl (fun a _ => congrArg f (by omega))

theorem lattice (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (pass : Probe x v P emit work A N w c b) (L : ℕ) :
    d * ∑ i ∈ Finset.range (Calendar.width d * L), flags A (2*Calendar.width d+i) ≤
      (19+(work.limit:ℝ))*((1+c:ℝ)*(Calendar.width d:ℝ)*L + Calendar.width d*b) := by
  let K := Calendar.width d
  rw [group (fun i => flags A (2*Calendar.width d+i)),Finset.mul_sum]
  have per (a) (ha : a ∈ Finset.range K) :
      d * ∑ j ∈ Finset.range L, flags A (2*K+(a+K*j)) ≤
      (19+(work.limit:ℝ))*((1+c:ℝ)*L+b) := by
    have eq (j) : 2*K + (a+K*j) = a+K*(j+2) := by ring
    simp only [eq]
    exact phase h V ready old pass a L (Finset.mem_range.mp ha)
  apply le_trans (Finset.sum_le_sum per)
  rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul]
  unfold K
  exact le_of_eq (by ring)

def cost (work : Expenses ℕ) (c : ℕ) : ℝ := (19+work.limit:ℝ)*(1+c)
def edge (work : Expenses ℕ) (c b d : ℕ) : ℝ :=
  (4*d+(19+work.limit:ℝ)*(1+c+b))*Calendar.width d

theorem discounted (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (pass : Probe x v P emit work A N w c b) (n : ℕ) :
    d * ∑ i ∈ Finset.range n, flags A i ≤ cost work c*n + edge work c b d := by
  let K := Calendar.width d
  have pos : 0 < K := Calendar.width_pos pass.depth
  let L := n/K + 1
  have span : n ≤ K*L := le_of_lt (Nat.lt_mul_div_succ n pos)
  have last : K*L ≤ n+K := by
    unfold L
    rw [Nat.mul_succ]
    exact Nat.add_le_add (Nat.mul_div_le n K) le_rfl
  have bigger : (∑ i ∈ Finset.range n, flags A i) ≤ ∑ i ∈ Finset.range (2*K+K*L), flags A i :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono (by omega))
      (fun _ _ _ => (count_bounds _ _).1)
  have initial : ∑ i ∈ Finset.range (2*K), flags A i ≤ 4*(K:ℝ) := by
    apply le_trans (Finset.sum_le_sum (s:=Finset.range (2*K)) (fun i _ => (count_bounds A i).2))
    rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul]
    push_cast
    exact le_of_eq (by ring)
  rw [Finset.sum_range_add] at bigger
  apply le_trans (mul_le_mul_of_nonneg_left bigger (Nat.cast_nonneg _))
  rw [mul_add]
  apply le_trans (add_le_add (mul_le_mul_of_nonneg_left initial (Nat.cast_nonneg _))
    (lattice h V ready old pass L))
  have len : (K:ℝ)*L ≤ (n:ℝ)+K := by exact_mod_cast last
  have high := mul_le_mul_of_nonneg_left len (by unfold cost; positivity : 0 ≤ cost work c)
  unfold cost edge at *
  unfold K at *
  linarith

#print axioms D0.Origin.Path.group
#print axioms D0.Origin.Path.lattice
#print axioms D0.Origin.Path.discounted
end D0.Origin.Path
