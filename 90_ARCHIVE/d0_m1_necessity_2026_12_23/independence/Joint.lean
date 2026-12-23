import Work

/-!
One event of a joint verification. A fixed old name is held throughout.
An old click is split into the unambiguous response j and everything else,
including refusal. The two output spaces may contain arbitrarily many modes.
Complex output spaces are used as real inner product spaces via restriction
of scalars. Only real combinations of the input columns are needed.
-/
namespace D0.Independent
open D0.GRFinish D0GRExecution
open scoped RealInnerProductSpace
noncomputable section

namespace Joint
variable {X E : Type} [Fintype X] [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def coherent (w : X → ℝ) (h : X → E) := ∑ i, w i • h i
def total (h : X → E) := ∑ i, ‖h i‖^2
def deficit (w : X → ℝ) (h : X → E) := total h - ‖coherent w h‖^2

theorem defect (w : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) (h : X → E) :
    ∑ i, ‖h i - w i • coherent w h‖^2 = deficit w h := by
  let v := coherent w h
  have cross : ∑ i, ⟪h i, w i • v⟫ = ‖v‖^2 := by
    simp only [real_inner_smul_right,← real_inner_smul_left,← sum_inner]
    exact real_inner_self_eq_norm_sq v
  have n : ∑ i, ‖w i • v‖^2 = ‖v‖^2 := by
    simp only [norm_smul,mul_pow,Real.norm_eq_abs,sq_abs,← Finset.sum_mul,unit,one_mul]
  change ∑ i, ‖h i - w i • v‖^2 = total h - ‖v‖^2
  simp only [norm_sub_sq_real,Finset.sum_add_distrib,Finset.sum_sub_distrib,
    ← Finset.mul_sum,cross,n,total]
  ring

theorem nonneg (w : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) (h : X → E) :
    0 ≤ deficit w h := by
  rw [← defect w unit]
  exact Finset.sum_nonneg fun _ _ => sq_nonneg _

theorem aligned (w : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) (h : X → E)
    (sat : deficit w h ≤ 0) : ∀ i, h i = w i • coherent w h := by
  have e := le_antisymm sat (nonneg w unit h)
  rw [← defect w unit, Finset.sum_eq_zero_iff_of_nonneg (fun _ _ => sq_nonneg _)] at e
  intro i
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp (e i (Finset.mem_univ _))))

/-- An arbitrary imperfect joint detector. On a set of false names D, the
weight of the claimed old hit is controlled by the sum of false diagonals
and the loss of coherence. No lower bound on individual word probabilities. -/
theorem robust (w : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) (h : X → E)
    (D : Finset X) :
    (∑ i ∈ D, w i^2) * ‖coherent w h‖^2 ≤
      2 * (deficit w h + ∑ i ∈ D, ‖h i‖^2) := by
  let v := coherent w h
  have bound : ∑ i ∈ D, ‖h i - w i • v‖^2 ≤ deficit w h := by
    rw [← defect w unit h]
    exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ _) (fun _ _ _ => sq_nonneg _)
  apply le_trans _ (mul_le_mul_of_nonneg_left (add_le_add_left bound _) (by norm_num : (0:ℝ) ≤ 2))
  rw [← Finset.sum_add_distrib,Finset.mul_sum,Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  have tri : ‖w i • v‖ ≤ ‖h i‖ + ‖h i - w i • v‖ := by
    rw [norm_sub_rev]
    exact norm_le_norm_add_norm_sub' _ _
  have eq : w i^2 * ‖coherent w h‖^2 = ‖w i • v‖^2 := by
    rw [norm_smul,mul_pow,Real.norm_eq_abs,sq_abs]
  rw [eq]
  nlinarith only [sq_nonneg (‖h i‖ - ‖h i - w i • v‖), norm_nonneg (w i • v),
    pow_le_pow_left₀ (norm_nonneg _) tri 2]

/-- For a genuinely conclusive response the factor two is unnecessary.
D may include every failed test on an entire set of ranks. -/
theorem excluded (w : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) (h : X → E)
    (D : Finset X) (absent : ∀ i ∈ D, h i = 0) :
    (∑ i ∈ D, w i^2) * ‖coherent w h‖^2 ≤ deficit w h := by
  rw [← defect w unit,Finset.sum_mul]
  apply le_trans _ (Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ D)
    (fun _ _ _ => sq_nonneg _))
  apply Finset.sum_le_sum
  intro i hi
  simp [absent i hi,norm_smul,mul_pow]

end Joint

/-- On one fixed old address the part of Rg in the previous retained
ports sends each new word i to w i times the very same vector. -/
structure Port (X : Type) [Fintype X] where
  w : X → ℝ
  positive : ∀ i, 0 < w i
  unit : ∑ i, w i^2 = 1
  Y : Type
  [ny : NormedAddCommGroup Y]
  [iy : InnerProductSpace ℝ Y]
  old : Y
  visible : old ≠ 0

attribute [instance] Port.ny Port.iy

variable {X : Type} [Fintype X]
namespace Port
open Joint
variable (p : Port X)

def output (i : X) := p.w i • p.old

theorem trace : total p.output = ‖p.old‖^2 := by
  simp only [total,output,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs,
    ← Finset.sum_mul,p.unit,one_mul]

theorem previous : coherent p.w p.output = p.old := by
  simp only [coherent,output,smul_smul,← pow_two,← Finset.sum_smul,p.unit,one_smul]

end Port

/-- h is one certified result of the current local bit on some old
clicks. All other old clicks, including refusals, are in rest.
The two inequalities compare just the total over the signed inputs and
the coherent old input. They follow from retaining the old marginal. -/
structure Mark (p : Port X) (bit : X → Bool) where
  Y : Type
  Z : Type
  [ny : NormedAddCommGroup Y]
  [iy : InnerProductSpace ℝ Y]
  [nz : NormedAddCommGroup Z]
  [iz : InnerProductSpace ℝ Z]
  h : X → Y
  rest : X → Z
  answer : Bool
  sound : ∀ i, h i ≠ 0 → bit i = answer
  once : ∃ i, h i ≠ 0
  basic : Joint.total h + Joint.total rest ≤ Joint.total p.output
  retest : ‖Joint.coherent p.w p.output‖^2 ≤
    ‖Joint.coherent p.w h‖^2 + ‖Joint.coherent p.w rest‖^2

attribute [instance] Mark.ny Mark.iy Mark.nz Mark.iz

namespace Mark
open Joint
variable {p : Port X} {bit : X → Bool} (d : Mark p bit)

theorem everywhere : ∀ i, bit i = d.answer := by
  have e : deficit p.w d.h ≤ 0 := by
    have n := nonneg p.w p.unit d.rest
    have t := d.basic
    have r := d.retest
    rw [p.trace] at t
    rw [p.previous] at r
    unfold deficit at *
    linarith
  have eq := aligned p.w p.unit d.h e
  have nz : coherent p.w d.h ≠ 0 := by
    obtain ⟨i,hi⟩ := d.once
    intro z
    exact hi (by rw [eq,z,smul_zero])
  exact fun i => d.sound i (by rw [eq]; exact smul_ne_zero (p.positive i).ne' nz)

/-- Undisturbed old receiver, with the answer already fixed on the old
address. This is an existence statement for the joint measurement.
Charging a newly inserted physical register would be a separate operation. -/
theorem iff_constant (p : Port X) (bit : X → Bool) :
    Nonempty (Mark p bit) ↔ ∃ a, ∀ i, bit i = a := by
  constructor
  · rintro ⟨d⟩
    exact ⟨d.answer,d.everywhere⟩
  · rintro ⟨a,ha⟩
    haveI : Nonempty X := by
      by_contra! no
      have eq := p.unit
      simp at eq
    refine ⟨⟨p.Y, ℝ, p.output, fun _ => 0, a, fun i _ => ha i, ?_, ?_, ?_⟩⟩
    · obtain ⟨i⟩ := ‹Nonempty X›
      exact ⟨i,smul_ne_zero (p.positive i).ne' p.visible⟩
    · simp [total]
    · simp [coherent]

end Mark

end
end D0.Independent
