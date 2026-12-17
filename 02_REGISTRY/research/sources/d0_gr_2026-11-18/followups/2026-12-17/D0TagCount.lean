import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.LinearAlgebra.Matrix.SchurComplement
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
The first adjacent count and the replica tag. Variable ranks are
embedded in the whole fixed apparatus. There is no need to assume
the monitored effect is the effect of an unobserved word.
-/

open Matrix
namespace D0TagCount

theorem ledger (a : ℕ → ℝ) (n : ℕ) :
    (∑ i ∈ Finset.range n, a i*(1-a (i+1))) =
    a 0 - a n + ∑ i ∈ Finset.range n, (1-a i)*a (i+1) := by
  rw [← sub_eq_iff_eq_add, ← Finset.sum_sub_distrib, ← Finset.sum_range_sub' a]
  apply Finset.sum_congr rfl
  intro i _
  ring

theorem address_ledger (A B C D q k b x y u v : ℝ)
    (first : A = q+x) (later : B = y) (archive : C = k+u) (returning : D = v) :
    A+B+C+D-(b+q) = (k-b)+x+y+u+v := by linarith

section Chain

variable {n m : Type*} [Fintype n] [Fintype m] [DecidableEq n] [DecidableEq m]

def charge (z : ℝ) (B : Matrix n n ℝ) := det (1 - z • B)

def loss (A : Matrix m n ℝ) : Matrix n n ℝ := 1 - Aᴴ * A

def slack (A : Matrix m n ℝ) (B : Matrix m m ℝ) :=
  trace (B * (1 - A*Aᴴ))

omit [DecidableEq n] in
theorem telescopic (A : Matrix m n ℝ) (B : Matrix m m ℝ) :
    trace B = trace (Aᴴ*B*A) + slack A B := by
  unfold slack
  rw [Matrix.mul_sub, Matrix.mul_one, trace_sub, trace_mul_cycle, trace_mul_comm B (A*Aᴴ)]
  abel

omit [DecidableEq n] in
theorem gram_slack (A : Matrix m n ℝ) (B C D : Matrix m m ℝ)
    (hb : B = Cᴴ*C) (hd : 1-A*Aᴴ = D*Dᴴ) :
    slack A B = trace ((C*D)ᴴ*(C*D)) := by
  unfold slack
  rw [hb, hd, ← Matrix.mul_assoc, trace_mul_cycle, conjTranspose_mul]
  simp only [Matrix.mul_assoc]

omit [DecidableEq n] in
theorem orthogonal_loss (A : Matrix m n ℝ) (B C D : Matrix m m ℝ)
    (hb : B = Cᴴ*C) (hd : 1-A*Aᴴ = D*Dᴴ)
    (no_waste : slack A B = 0) : B * (A*Aᴴ) = B := by
  rw [gram_slack A B C D hb hd, trace_conjTranspose_mul_self_eq_zero_iff] at no_waste
  have h : B*(1-A*Aᴴ) = 0 := by
    rw [hb, hd, ← Matrix.mul_assoc, Matrix.mul_assoc Cᴴ C D, no_waste, mul_zero, zero_mul]
  rw [Matrix.mul_sub, Matrix.mul_one, sub_eq_zero] at h
  exact h.symm

theorem step (z : ℝ) (A : Matrix m n ℝ) (B : Matrix m m ℝ)
    (eq : B * (A*Aᴴ) = B) :
    charge z (loss A + Aᴴ*B*A) = charge z (loss A) * charge z B := by
  have stop : Aᴴ*B*A*loss A = 0 := by
    unfold loss
    rw [Matrix.mul_sub, Matrix.mul_one, ← Matrix.mul_assoc, Matrix.mul_assoc _ A Aᴴ,
        Matrix.mul_assoc Aᴴ B (A*Aᴴ), eq, sub_self]
  have factor :
      1 - z • (loss A + Aᴴ*B*A) =
       (1-z • (Aᴴ*B*A))*(1-z • loss A) := by
    rw [smul_add, Matrix.sub_mul, Matrix.one_mul, Matrix.mul_sub, Matrix.mul_one,
      Matrix.smul_mul, Matrix.mul_smul, stop, smul_zero, smul_zero]
    abel
  unfold charge
  rw [factor, det_mul, mul_comm]
  congr 1
  rw [Matrix.mul_assoc Aᴴ B A, ← Matrix.mul_smul, det_one_sub_mul_comm, Matrix.smul_mul,
    Matrix.mul_assoc, eq]

theorem charge_chain (z : ℝ) (L : ℕ) (A : ℕ → Matrix m n ℝ)
    (B C D : ℕ → Matrix m m ℝ)
    (start : loss (A 0) = 0)
    (jump : ∀ i < L, loss (A (i+1)) = loss (A i) + (A i)ᴴ*B i*A i)
    (hb : ∀ i < L, B i = (C i)ᴴ*C i)
    (hd : ∀ i < L, 1-A i*(A i)ᴴ = D i*(D i)ᴴ)
    (budget : (∑ i ∈ Finset.range L, trace (B i)) = trace (loss (A L))) :
    (∏ i ∈ Finset.range L, charge z (B i)) = charge z (loss (A L)) := by
  have change (i : ℕ) (hi : i < L) :
      slack (A i) (B i) = trace (B i) -
      (trace (loss (A (i+1))) - trace (loss (A i))) := by
    rw [jump i hi, trace_add]
    linarith [telescopic (A i) (B i)]
  have total : (∑ i ∈ Finset.range L, slack (A i) (B i)) = 0 := by
    rw [Finset.sum_congr rfl (fun i hi => change i (Finset.mem_range.mp hi)),
        Finset.sum_sub_distrib, Finset.sum_range_sub (fun i => trace (loss (A i))),
        start, trace_zero, budget]
    ring
  have nn (i : ℕ) (hi : i ∈ Finset.range L) : 0 ≤ slack (A i) (B i) := by
    have lt := Finset.mem_range.mp hi
    rw [gram_slack _ _ _ _ (hb i lt) (hd i lt)]
    exact (posSemidef_conjTranspose_mul_self _).trace_nonneg
  have every := (Finset.sum_eq_zero_iff_of_nonneg nn).mp total
  suffices h : ∀ k ≤ L, (∏ i ∈ Finset.range k, charge z (B i)) = charge z (loss (A k)) from
    h L le_rfl
  intro k
  induction k with
  | zero => intro _; simp [start, charge]
  | succ i ih =>
    intro lt
    rw [Finset.prod_range_succ, ih (Nat.le_of_lt lt), jump i lt]
    exact (step z (A i) (B i)
      (orthogonal_loss _ _ _ _ (hb i lt) (hd i lt)
        (every i (Finset.mem_range.mpr lt)))).symm

theorem chain_bound (L : ℕ) (A : ℕ → Matrix m n ℝ)
    (B C D : ℕ → Matrix m m ℝ)
    (start : loss (A 0) = 0)
    (jump : ∀ i < L, loss (A (i+1)) = loss (A i) + (A i)ᴴ*B i*A i)
    (hb : ∀ i < L, B i = (C i)ᴴ*C i)
    (hd : ∀ i < L, 1-A i*(A i)ᴴ = D i*(D i)ᴴ) :
    trace (loss (A L)) ≤ ∑ i ∈ Finset.range L, trace (B i) := by
  have inc (i : ℕ) (hi : i ∈ Finset.range L) :
      trace (loss (A (i+1))) - trace (loss (A i)) ≤ trace (B i) := by
    have lt := Finset.mem_range.mp hi
    rw [jump i lt, trace_add]
    have h := telescopic (A i) (B i)
    rw [gram_slack _ _ _ _ (hb i lt) (hd i lt)] at h
    linarith [(posSemidef_conjTranspose_mul_self (C i * D i)).trace_nonneg]
  have sum := Finset.sum_le_sum inc
  rw [Finset.sum_range_sub (fun i => trace (loss (A i))), start, trace_zero,
    sub_zero] at sum
  exact sum

omit [Fintype m] [DecidableEq m] in
theorem zero_tag (p : ℝ) (hp : 0 < p) (E : Matrix n n ℝ)
    (ok : 8*p^3 * trace ((E - diagonal E.diag)ᴴ * (E - diagonal E.diag)) = 0) :
    E = diagonal E.diag := by
  exact sub_eq_zero.mp (trace_conjTranspose_mul_self_eq_zero_iff.mp
    ((mul_eq_zero.mp ok).resolve_left (by positivity)))

/-- On the first leg take all successful strings other than the
one with all answers positive.  Their sum occurs before reading
the intermediate replies, their squared norms after reading.
The observed adjacent count and a tag on the unobserved word
give the determinant for every value of z. -/
theorem select {ι : Type*} [Fintype ι] (z p : ℝ) (hp : 0 < p)
    (L : ℕ) (A : ℕ → Matrix m n ℝ) (B C D : ℕ → Matrix m m ℝ)
    (start : loss (A 0) = 0)
    (jump : ∀ i < L, loss (A (i+1)) = loss (A i) + (A i)ᴴ*B i*A i)
    (hb : ∀ i < L, B i = (C i)ᴴ*C i)
    (hd : ∀ i < L, 1-A i*(A i)ᴴ = D i*(D i)ᴴ)
    (other : ι → Matrix m n ℝ) (U : Matrix m n ℝ) (E : Matrix n n ℝ)
    (sum_paths : U = A L + ∑ i, other i)
    (record : E = loss (A L) - ∑ i, (other i)ᴴ * other i)
    (count : (∑ i ∈ Finset.range L, trace (B i)) ≤ trace E)
    (tag : 8*p^3 * trace ((loss U - diagonal (loss U).diag)ᴴ *
       (loss U - diagonal (loss U).diag)) = 0) :
    (∀ i, other i = 0) ∧ E = loss U ∧ E = diagonal E.diag ∧
    (∏ i ∈ Finset.range L, charge z (B i)) = charge z (diagonal E.diag) := by
  have cap := chain_bound L A B C D start jump hb hd
  rw [record, trace_sub, trace_sum] at count
  have nn (i : ι) (_hi : i ∈ Finset.univ) : 0 ≤ trace ((other i)ᴴ*other i) :=
    (posSemidef_conjTranspose_mul_self _).trace_nonneg
  have summ : (∑ i, trace ((other i)ᴴ*other i)) = 0 :=
    le_antisymm (by linarith) (Finset.sum_nonneg nn)
  have all (i : ι) : other i = 0 :=
    trace_conjTranspose_mul_self_eq_zero_iff.mp
      ((Finset.sum_eq_zero_iff_of_nonneg nn).mp summ i (Finset.mem_univ _))
  have same : U = A L := by simpa only [all, Finset.sum_const_zero, add_zero] using sum_paths
  have final : E = loss (A L) := by simpa [all] using record
  have diag : E = diagonal E.diag := by
    rw [final, ← same]
    exact zero_tag p hp _ tag
  refine ⟨all, by rw [same, final], diag, ?_⟩
  rw [← diag, final]
  exact charge_chain z L A B C D start jump hb hd (by linarith)

end Chain

/-- One comparison of the two extremal tests, independent of ranks. -/
theorem priced_iff (cost delta variance low high c d : ℝ)
    (dl : 0 ≤ delta) (vl : 0 ≤ variance)
    (hl : 0 < low) (hc : 0 < c)
    (lb : low*delta+c*variance ≤ cost) (ub : cost ≤ high*delta+d*variance) :
    cost = 0 ↔ delta = 0 ∧ variance = 0 := by
  constructor
  · intro h
    have x := mul_nonneg hl.le dl
    have y := mul_nonneg hc.le vl
    exact ⟨(mul_eq_zero.mp (show low*delta = 0 by linarith)).resolve_left hl.ne',
      (mul_eq_zero.mp (show c*variance = 0 by linarith)).resolve_left hc.ne'⟩
  · rintro ⟨rfl, rfl⟩
    linarith

/-- Summation by parts in the dual of weak majorization. The
increments of the weights and all leading initial sums are nonnegative. -/
theorem summation (w x : ℕ → ℝ) (n : ℕ)
    (positive : ∀ i < n, 0 ≤ w i)
    (falling : ∀ i < n, w (i+1) ≤ w i)
    (leading : ∀ i ≤ n, 0 ≤ ∑ j ∈ Finset.range i, x j) :
    0 ≤ ∑ i ∈ Finset.range n, w i*x i := by
  have initial : ∀ l ≤ n, w l * (∑ i ∈ Finset.range l, x i) ≤
      ∑ i ∈ Finset.range l, w i*x i := by
    intro l
    induction l with
    | zero => intro _; simp
    | succ l ih =>
      intro h
      have u := ih (Nat.le_of_lt h)
      have a := mul_le_mul_of_nonneg_right (falling l h) (leading (l+1) h)
      rw [Finset.sum_range_succ, Finset.sum_range_succ]
      rw [Finset.sum_range_succ] at a
      linarith
  cases n with
  | zero => simp
  | succ k =>
    have q := initial k (Nat.le_succ k)
    have p := mul_nonneg (positive k (Nat.lt_succ_self k)) (leading (k+1) le_rfl)
    rw [Finset.sum_range_succ] at p
    rw [Finset.sum_range_succ]
    linarith

theorem support_plane (w x cost : ℕ → ℝ) (n : ℕ)
    (positive : ∀ i < n, 0 ≤ w i)
    (falling : ∀ i < n, w (i+1) ≤ w i)
    (leading : ∀ i ≤ n, 0 ≤ ∑ j ∈ Finset.range i, x j)
    (support : ∀ i < n, w i*x i ≤ cost i) :
    0 ≤ ∑ i ∈ Finset.range n, cost i :=
  le_trans (summation w x n positive falling leading)
    (Finset.sum_le_sum fun i hi => support i (Finset.mem_range.mp hi))

theorem log_budget (z m cost : ℝ) (hz : 0 < z)
    (base : 0 ≤ m) (convex : 0 ≤ cost-z*m)
    (reverse : 0 ≤ (1+64*z)*z*m-cost) :
    z*m ≤ cost ∧ cost ≤ (1+64*z)*z*m ∧ (cost = 0 ↔ m = 0) := by
  refine ⟨by linarith, by linarith, ?_⟩
  constructor
  · intro h
    have bound := mul_nonneg hz.le base
    exact (mul_eq_zero.mp (show z*m = 0 by linarith)).resolve_left hz.ne'
  · intro h
    rw [h, mul_zero] at convex reverse
    linarith

theorem measured_window (gap ep em c dp dm : ℝ)
    (pe : 0 ≤ ep) (me : 0 ≤ em) (p : ep ≤ c*dp) (m : em ≤ c*dm)
    (link : gap = ep-em) :
    |gap| ≤ max (c*dp) (c*dm) := by
  exact abs_le.mpr ⟨by linarith [le_max_right (c*dp) (c*dm)],
    by linarith [le_max_left (c*dp) (c*dm)]⟩

end D0TagCount
