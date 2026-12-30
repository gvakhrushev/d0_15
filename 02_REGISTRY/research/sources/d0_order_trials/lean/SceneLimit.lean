import RoundMean

/-!
Path counts divided by the Perron power. A two-variable contraction
gives the common constant at the three initial vertices without
diagonalizing a matrix or assuming a probability law.
-/
noncomputable section
namespace D0.Far
open D0.Stationary D0.ScenePrice Filter
open scoped Topology

def mass (r : ℝ) (s : Zone) (n : ℕ) := (entries n s:ℝ)/r^n
def size : Zone → ℝ
  | .a => 9 | .b => 11 | .c => 13
def amp (r : ℝ) (s : Zone) :=
  ((r^2-359) + (33-size s)*r + entries 2 s)/(2*r^2+(r^2-359))

def error (r : ℝ) (s : Zone) (n : ℕ) := mass r s n - amp r s

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem amp_pos (s : Zone) : 0 < amp r s := by
  have a := h.left
  unfold amp
  apply div_pos
  · cases s <;> norm_num [size,entries,D0.Fourteen.counts] <;> nlinarith
  · nlinarith

theorem common_constant (s t : Zone) : amp r s * (r+size s) = amp r t * (r+size t) := by
  have e (u : Zone) : amp r u * (r + size u) = (33*r^2+718*r+3861)/(2*r^2+(r^2-359)) := by
    rw [amp,div_mul_eq_mul_div]
    congr 1
    cases u <;> norm_num [entries,D0.Fourteen.counts,size] <;> linarith [h.root]
  rw [e,e]

theorem recurrence (s : Zone) (n : ℕ) :
    error r s (n+2) + error r s (n+1) + ((r^2-359)/r^2)*error r s n = 0 := by
  have pos : 0 < r := by linarith [h.left]
  have den : 0 < 2*r^2+(r^2-359) := by nlinarith [h.left]
  induction n with
  | zero =>
    have formula : amp r s * (2*r^2+(r^2-359)) =
        ((r^2-359) + (33-size s)*r + entries 2 s) := div_mul_cancel₀ _ den.ne'
    unfold error mass
    rw [show entries 0 s = 1 by cases s <;> rfl, pow_zero, div_one, Nat.cast_one,
      show 0+1=1 by rfl,show 0+2=2 by rfl,pow_one]
    field_simp
    have head : (entries 1 s:ℝ)=33-size s := by
      cases s <;> norm_num [size,entries,D0.Fourteen.counts]
    rw [head]
    linear_combination -formula
  | succ n ih =>
    have identity : mass r s (n+3) = (359/r^2)*mass r s (n+1) +
        ((r^2-359)/r^2)*mass r s n := by
      unfold mass
      rw [step_three, pow_add r n 3,pow_succ]
      push_cast
      field_simp
      linear_combination -(entries n s : ℝ)*r*r^n*h.root
    unfold error at ih ⊢
    rw [show n.succ+2=n+3 by omega,identity]
    rw [show n+1+1=n+2 by omega]
    have coefficient : 359/r^2+(r^2-359)/r^2=1 := by field_simp; ring
    linarith [congrArg (fun x => x*mass r s (n+1)) coefficient]

theorem close_ratio : |(1:ℝ)-4*((r^2-359)/r^2)| ≤ 1/10 := by
  have pos : 0 < r := by linarith [h.left]
  rw [abs_le]
  constructor <;> field_simp <;> nlinarith [h.left,h.right]

omit h in
theorem squeeze_step {a b c q : ℝ} (step : c+b+q*a=0) (m : |1-4*q| ≤ 1/10) :
    |b|+2*|2*c+b| ≤ (3/4)*(|a|+2*|2*b+a|) := by
  have x : |b| ≤ (|2*b+a|+|a|)/2 := by
    have z := abs_sub_le (2*b+a) 0 a
    rw [sub_zero,zero_sub,abs_neg] at z
    rw [add_sub_cancel_right,abs_mul,abs_of_pos (show (0:ℝ)<2 by norm_num)] at z
    linarith
  have y := abs_sub_le ((1-4*q)*a) 0 (2*b+a)
  rw [sub_zero,zero_sub,abs_neg] at y
  rw [show (1-4*q)*a-(2*b+a) = 2*(2*c+b) by linarith,
    abs_mul,abs_of_pos (show (0:ℝ)<2 by norm_num),abs_mul] at y
  have h := mul_le_mul_of_nonneg_right m (abs_nonneg a)
  linarith [abs_nonneg a]

theorem ratio (s : Zone) :
    Tendsto (mass r s) atTop (𝓝 (amp r s)) := by
  let e := error r s
  let a := fun n => |e n|+2*|2*e (n+1)+e n|
  have drop (n : ℕ) : a (n+1) ≤ (3/4)*a n :=
    squeeze_step (recurrence h s n) (close_ratio h)
  have bounded (n : ℕ) : a n ≤ (3/4:ℝ)^n * a 0 := by
    induction n with
    | zero => simp
    | succ n ih =>
      rw [pow_succ]
      linarith [drop n]
  apply tendsto_iff_norm_sub_tendsto_zero.mpr
  have decay := (tendsto_pow_atTop_nhds_zero_of_lt_one
    (show (0:ℝ)≤3/4 by norm_num) (by norm_num)).mul_const (a 0)
  rw [zero_mul] at decay
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds decay
    (fun _ => norm_nonneg _) ?_
  intro n
  apply le_trans _ (bounded n)
  change ‖e n‖ ≤ |e n| + 2*|2*e (n+1)+e n|
  rw [Real.norm_eq_abs]
  exact le_add_of_nonneg_right (by positivity)

#print axioms amp_pos
#print axioms common_constant
#print axioms recurrence
#print axioms close_ratio
#print axioms squeeze_step
#print axioms ratio
end D0.Far
