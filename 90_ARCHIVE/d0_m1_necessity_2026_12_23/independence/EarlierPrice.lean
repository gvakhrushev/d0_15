import EarlierRecord

/-! The trace cost of one previous outcome, possibly noisy. The
constraint applies only to an old output that is certain on one
specified coherent input. The remaining modes can be arbitrary. -/
namespace D0.Independent.Echo
open Finset Joint
open scoped RealInnerProductSpace
noncomputable section

namespace Prior
variable {X E : Type} [Fintype X] [NormedAddCommGroup E] [InnerProductSpace ℝ E]

def second (w p : X → ℝ) := ∑ i, w i ^ 2 * p i ^ 2

def share (w p : X → ℝ) := second w p / mean w p

theorem moments (w p : X → ℝ) (unit : ∑ i, w i ^ 2 = 1) :
    spread w p = second w p - (mean w p)^2 := by
  calc
    _ = second w p - 2 * mean w p * (∑ i, w i ^ 2 * p i) +
        (∑ i, w i^2) * (mean w p)^2 := by
      rw [spread,second,mul_sum,sum_mul,← sum_sub_distrib,← sum_add_distrib]
      exact sum_congr rfl fun i _ => by unfold residual; ring
    _ = _ := by rw [unit]; unfold mean; ring

def split (p : X → ℝ) (ok fail : X → E) :=
  ∀ f : X → ℝ, ‖coherent f ok‖ ^ 2 + ‖coherent f fail‖ ^ 2 = mean f p

theorem one [DecidableEq X] (h : X → E) (i : X) :
    coherent (fun j => if j = i then 1 else 0) h = h i := by
  simp [coherent,ite_smul]

theorem cross (p : X → ℝ) (ok fail : X → E) (law : split p ok fail)
    (w : X → ℝ) (sure : coherent w fail = 0) (i : X) :
    ⟪coherent w ok,ok i⟫ = w i * p i := by
  classical
  let d : X → ℝ := fun j => if j = i then 1 else 0
  have a := law (w+d)
  rw [TwoRows.add,TwoRows.add,one ok,one fail,sure,zero_add,norm_add_sq_real] at a
  have b := law d
  rw [one ok,one fail] at b
  have c := law w
  rw [sure,norm_zero] at c
  have e : mean (w+d) p = mean w p + 2*w i*p i + mean d p := by
    have h : mean (w+d) p = mean w p + (∑ j, 2*w j*d j*p j) + mean d p := by
      simp only [mean,← sum_add_distrib]
      exact sum_congr rfl fun j _ => by rw [Pi.add_apply]; ring
    simpa [d] using h
  linarith only [a,b,c,e]

theorem product (p : X → ℝ) (ok fail : X → E) (law : split p ok fail)
    (w : X → ℝ) (sure : coherent w fail = 0) :
    second w p ≤ mean w p * total ok := by
  have eq := law w
  simp only [sure,norm_zero,zero_pow (by decide : 2 ≠ 0),add_zero] at eq
  rw [← eq,total,mul_sum,second]
  refine sum_le_sum fun i _ => ?_
  have e := real_inner_mul_inner_self_le (coherent w ok) (ok i)
  rw [cross p ok fail law w sure,real_inner_self_eq_norm_sq,real_inner_self_eq_norm_sq] at e
  nlinarith only [e]

theorem cost (w p : X → ℝ) (ok fail : X → E) (law : split p ok fail)
    (sure : coherent w fail = 0) : share w p ≤ total ok := by
  have h := law w
  simp only [sure,norm_zero,zero_pow (by decide : 2 ≠ 0),add_zero] at h
  rcases (show 0 ≤ mean w p by rw [← h]; exact sq_nonneg _).eq_or_lt with zero|pos
  · rw [share,← zero,div_zero,total]
    exact sum_nonneg fun _ _ => sq_nonneg _
  rw [share,div_le_iff₀ pos,mul_comm]
  exact product p ok fail law w sure

theorem occurs (w p : X → ℝ) (live : ∀ i, w i ≠ 0) (nn : ∀ i, 0 ≤ p i)
    (seen : ∃ i, 0 < p i) : 0 < mean w p := by
  obtain ⟨i,ok⟩ := seen
  exact sum_pos' (fun j _ => mul_nonneg (sq_nonneg _) (nn j))
    ⟨i,mem_univ _,mul_pos (sq_pos_of_ne_zero (live i)) ok⟩

theorem sharpPrice (w p : X → ℝ) (live : ∀ i, w i ≠ 0)
    (bit : ∀ i, p i = 0 ∨ p i = 1) (seen : ∃ i, p i = 1) :
    share w p = 1 := by
  have h : second w p = mean w p := by
    refine sum_congr rfl fun i _ => ?_
    rcases bit i with a|a <;> simp [a]
  have e : 0 < mean w p := by
    refine occurs w p live (fun i => ?_) ?_
    · rcases bit i with a|a <;> simp [a]
    · obtain ⟨i,u⟩ := seen
      exact ⟨i,u.symm ▸ zero_lt_one⟩
  rw [share,h,div_self e.ne']

end Prior
end
end D0.Independent.Echo

/-! Exact attainment for a general record of one event. Keep the name in
one orthogonal coordinate per input. Within the event project on the
conditional vector of the desired old answer. Zero mass is permitted. -/
namespace D0.Independent.Echo.Prior
open Finset Joint
open scoped RealInnerProductSpace
noncomputable section
variable {X : Type} [Fintype X] [DecidableEq X]

def marked (p : X → ℝ) (i : X) : EuclideanSpace ℝ X :=
    EuclideanSpace.single i (Real.sqrt (p i))

theorem column (p : X → ℝ) (nn : ∀ i, 0 ≤ p i) (f : X → ℝ) (i : X) :
    ⟪coherent f (marked p),marked p i⟫ = f i*p i := by
  rw [coherent,sum_inner]
  have h (j : X) : ⟪f j • marked p j,marked p i⟫ =
      if i = j then f j*p i else 0 := by
    rw [real_inner_smul_left]
    simp only [marked,EuclideanSpace.inner_single_right,EuclideanSpace.single,PiLp.single_apply]
    by_cases eq : i = j
    · subst j
      simpa only [ite_true,starRingEnd_apply,star_trivial,← pow_two] using
        congrArg (fun r => f i*r) (Real.sq_sqrt (nn i))
    · simp [eq]
  simp [h]

theorem power (p : X → ℝ) (nn : ∀ i, 0 ≤ p i) (f : X → ℝ) :
    ‖coherent f (marked p)‖^2 = mean f p := by
  let v := coherent f (marked p)
  have h : ⟪v,coherent f (marked p)⟫ = mean f p := by
    rw [coherent,inner_sum]
    refine sum_congr rfl fun i _ => ?_
    rw [real_inner_smul_right,column p nn]
    ring
  rw [← real_inner_self_eq_norm_sq]
  exact h

variable (w p : X → ℝ)

def hit (i : X) := (w i*p i / mean w p) • coherent w (marked p)
def miss (i : X) := marked p i - hit w p i

theorem recovery (nn : ∀ i, 0 ≤ p i) : coherent w (miss w p) = 0 := by
  have k : coherent w (hit w p) = coherent w (marked p) := by
    unfold hit
    rw [coherent]
    simp only [← mul_smul,← Finset.sum_smul]
    have e : ∑ i, w i * (w i*p i / mean w p) = mean w p/mean w p := by
      simp only [← mul_div_assoc,← sum_div,← mul_assoc,← pow_two,mean]
    rw [e]
    by_cases z : mean w p = 0
    · have eq := power p nn w
      rw [z] at eq
      rw [z,zero_div,zero_smul,norm_eq_zero.mp (sq_eq_zero_iff.mp eq)]
    · rw [div_self z,one_smul]
  unfold coherent at k ⊢
  simp only [miss,smul_sub,sum_sub_distrib,k,sub_self]

theorem separates (nn : ∀ i, 0 ≤ p i) :
    split p (hit w p) (miss w p) := by
  have o (i j : X) : ⟪hit w p i,miss w p j⟫ = 0 := by
    by_cases z : mean w p = 0
    · simp [hit,z]
    unfold hit miss
    rw [real_inner_smul_left,inner_sub_right,column p nn,hit,real_inner_smul_right,
      real_inner_self_eq_norm_sq,power p nn,div_mul_cancel₀ _ z,sub_self,mul_zero]
  intro f
  have s : coherent f (hit w p)+coherent f (miss w p) = coherent f (marked p) := by
    simp only [coherent,miss,smul_sub,sum_sub_distrib]
    abel
  have e : ⟪coherent f (hit w p),coherent f (miss w p)⟫ = 0 := by
    simp only [coherent,sum_inner,inner_sum,real_inner_smul_left,real_inner_smul_right,
      o,mul_zero,sum_const_zero]
  rw [← power p nn,← s,norm_add_sq_real,e,mul_zero,add_zero]

theorem attained (nn : ∀ i, 0 ≤ p i) : total (hit w p) = share w p := by
  rw [total,share,second,sum_div]
  refine sum_congr rfl fun i _ => ?_
  rw [hit,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs,power p nn]
  by_cases z : mean w p = 0
  · simp [z]
  field_simp

end
end D0.Independent.Echo.Prior

/-! Minimum summed power of an error-free old response in the presence
of a binary record. The first outcome given each input can be noisy. -/
namespace D0.Independent.Echo
open Finset Joint
noncomputable section

namespace Prior
variable {X : Type} [Fintype X] (w p : X → ℝ)

def rest (i : X) := 1-p i

theorem sumMean : mean w p + mean w (rest p) = ∑ i, w i^2 := by
  rw [mean,mean,← sum_add_distrib]
  exact sum_congr rfl fun i _ => by unfold rest; ring

theorem sameSpread (unit : ∑ i, w i^2 = 1) : spread w (rest p) = spread w p := by
  have h : mean w (rest p) = 1-mean w p := by linarith only [unit,sumMean w p]
  refine sum_congr rfl fun i _ => ?_
  simp only [residual,h,rest]
  ring

def price := share w p + share w (rest p)

theorem exactPrice (unit : ∑ i, w i^2 = 1)
    (yes : 0 < mean w p) (no : mean w p < 1) :
    price w p = 1 + spread w p / (mean w p * (1-mean w p)) := by
  have eq := moments w p unit
  have ne := moments w (rest p) unit
  rw [sameSpread w p unit] at ne
  have h : mean w (rest p) = 1-mean w p := by linarith only [unit,sumMean w p]
  have pos : 0 < 1-mean w p := sub_pos.mpr no
  rw [price,share,share,sub_eq_iff_eq_add.mp eq.symm,sub_eq_iff_eq_add.mp ne.symm,h]
  field_simp
  ring

theorem whole (live : ∀ i, w i ≠ 0)
    (bit : ∀ i, p i = 0 ∨ p i = 1) (up : ∃ i, p i = 1) (down : ∃ i, p i = 0) :
    price w p = 2 := by
  have other : ∀ i, rest p i = 0 ∨ rest p i = 1 := by
    intro i
    rcases bit i with e|e <;> simp [rest,e]
  obtain ⟨i,k⟩ := down
  rw [price,sharpPrice w p live bit up,sharpPrice w (rest p) live other
    ⟨i,by simp [rest,k]⟩]
  norm_num

end Prior

namespace Late
open Prior
variable {X : Type} [Fintype X] (t : Late X) (w p : X → ℝ)

theorem other (onWord : t.diagonal p) (f : X → ℝ) :
    t.history false f = mean f (rest p) := by
  have a : t.history true f = mean f p := onWord f
  linarith only [a,t.earlier f,sumMean f p]

theorem necessaryPrice (onWord : t.diagonal p) (sure : t.mass false w = 0) :
    price w p ≤ t.totalOK := by
  unfold mass at sure
  obtain ⟨a,b⟩ := (add_eq_zero_iff_of_nonneg (sq_nonneg _) (sq_nonneg _)).mp sure
  have ok : coherent w (t.row false true) = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp a)
  have no : coherent w (t.row false false) = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp b)
  exact add_le_add (Prior.cost w p (t.row true true) _ onWord ok)
    (Prior.cost w (rest p) (t.row true false) _ (t.other p onWord) no)

end Late

namespace Prior
variable {X : Type} [Fintype X] [DecidableEq X] (w p : X → ℝ)

def rows (a b : Bool) :=
  if a then hit w (if b then p else rest p)
  else miss w (if b then p else rest p)

def achieve (pos : ∀ i, 0 ≤ p i) (cap : ∀ i, p i ≤ 1) : Choice X where
  E := EuclideanSpace ℝ X
  row := rows w p
  full := by
    intro f
    have no : ∀ i, 0 ≤ rest p i := fun i => sub_nonneg.mpr (cap i)
    simp only [Fintype.sum_bool,rows,if_true,Bool.false_eq_true,if_false]
    linarith only [separates w p pos f,separates w (rest p) no f,sumMean f p]
  labels i j := if j = i then marked p i else 0
  signed := fun _ _ ne => if_neg (Ne.symm ne)
  same := by
    intro f
    have h (i : X) : coherent f (fun j => if j = i then marked p i else 0) =
        f i • marked p i := by simp [coherent]
    change ‖coherent f (hit w p)‖ ^ 2 + ‖coherent f (miss w p)‖ ^ 2 = _
    rw [separates w p pos f]
    refine sum_congr rfl fun i _ => ?_
    rw [h,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs]
    simp [marked,Real.sq_sqrt (pos i)]

theorem optimum (pos : ∀ i, 0 ≤ p i) (cap : ∀ i, p i ≤ 1) :
    ∃ t : Choice X, t.toLate.diagonal p ∧ t.mass false w = 0 ∧ t.totalOK = price w p := by
  have no : ∀ i, 0 ≤ rest p i := fun i => sub_nonneg.mpr (cap i)
  refine ⟨achieve w p pos cap,fun f => separates w p pos f,?_,?_⟩
  · change ‖coherent w (miss w p)‖^2 + ‖coherent w (miss w (rest p))‖^2 = 0
    rw [recovery w p pos,recovery w (rest p) no]
    simp
  · exact congrArg₂ (· + ·) (attained w p pos) (attained w (rest p) no)

end Prior
end
end D0.Independent.Echo
