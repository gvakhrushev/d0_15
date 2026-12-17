import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Data.Real.StarOrdered
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
A finite journal with non-returning outcomes and possible loss.
The frequencies are multiplied by the rank of the root.
-/

open Matrix
namespace D0TagJournal

/-- The return average is truncated without assigning a fictitious
return to surviving or lost branches. -/
theorem weighted_hits (alive hit loss : ℕ → ℝ)
    (step : ∀ j, alive (j+1) + hit j + loss j = alive j) (N : ℕ) :
    (∑ j ∈ Finset.range N, ((j:ℝ)+1) * hit j) + N * alive N +
    (∑ j ∈ Finset.range N, ((j:ℝ)+1) * loss j) =
    ∑ j ∈ Finset.range N, alive j := by
  induction N with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, Finset.sum_range_succ, Finset.sum_range_succ,
      Nat.cast_succ]
    linarith [congrArg (fun x : ℝ => ((n:ℝ)+1)*x) (step n)]

theorem loss_budget (alive hit loss : ℕ → ℝ)
    (step : ∀ j, alive (j+1) + hit j + loss j = alive j)
    (hn : ∀ j, 0 ≤ loss j) (N : ℕ) (survive : 0 ≤ alive N) (D : ℝ) :
    D - (∑ j ∈ Finset.range N, alive j) + (∑ j ∈ Finset.range N, loss j) ≤
      D - (∑ j ∈ Finset.range N, ((j:ℝ)+1) * hit j) := by
  have cost : (∑ j ∈ Finset.range N, loss j) ≤
      ∑ j ∈ Finset.range N, ((j:ℝ)+1) * loss j := by
    apply Finset.sum_le_sum
    intro j _
    simpa only [one_mul] using
      mul_le_mul_of_nonneg_right (show (1:ℝ) ≤ (j:ℝ)+1 by simp) (hn j)
  linarith [weighted_hits alive hit loss step N,
    mul_nonneg (Nat.cast_nonneg (α := ℝ) N) survive]

section Matrices

variable {n : Type*} [Fintype n] [DecidableEq n]

omit [Fintype n] in
/-- The surviving map can dephase as many output branches as are recorded.
Its one-step missing mass gives a positive deficit for all horizons. -/
theorem occupation (L : Matrix n n ℝ →ₗ[ℝ] Matrix n n ℝ)
    (positive : ∀ X, PosSemidef X → PosSemidef (L X))
    (J : Matrix n n ℝ) (cap : PosSemidef (1 - J - L 1)) (N : ℕ) :
    PosSemidef (1 - ∑ i ∈ Finset.range N, L^[i] J) := by
  induction N with
  | zero => simpa using (PosSemidef.one : PosSemidef (1 : Matrix n n ℝ))
  | succ n ih =>
    have h := cap.add (positive _ ih)
    rw [map_sub, map_sum, sub_add_sub_cancel, ← sub_add_eq_sub_sub] at h
    rw [Finset.sum_range_succ', add_comm _ (L^[0] J)]
    simpa only [Function.iterate_zero_apply, Function.iterate_succ_apply'] using h

/-- Missing one-step isometry is bounded by lost visits plus the total
lost probability on the surviving ensemble. -/
theorem matrix_deficit (T V : Matrix n n ℝ) (rest : PosSemidef (1 - V)) :
    trace (1 - Tᴴ * T) ≤ trace (1 - V) + trace ((1 - Tᴴ * T) * V) := by
  have h := (rest.mul_mul_conjTranspose_same T).trace_nonneg
  rw [trace_mul_comm, ← Matrix.mul_assoc, Matrix.mul_sub, Matrix.mul_one, trace_sub] at h
  rw [Matrix.sub_mul, one_mul, trace_sub, trace_sub, trace_sub]
  linarith

theorem no_count (Q V : Matrix n n ℝ) (hq : Qᴴ = Q) (hqq : Q * Q = Q)
    (rest : PosSemidef (1 - V)) :
    trace (Q * V) ≤ trace Q := by
  have h := (rest.mul_mul_conjTranspose_same Q).trace_nonneg
  rw [hq, trace_mul_comm, ← Matrix.mul_assoc, hqq, Matrix.mul_sub, mul_one,
      trace_sub] at h
  exact sub_nonneg.mp h

theorem exact_cut (P E V : Matrix n n ℝ) (d : ℕ)
    (hP : (1-P)ᴴ = 1-P) (hp : (1-P)*(1-P) = 1-P)
    (inc : PosSemidef (P-E)) (rank : trace (P-E) = (d:ℝ))
    (rest : PosSemidef (1-V))
    (small : trace (1-E) - trace ((1-P)*V) < 1) :
    P = E := by
  have h := no_count (1-P) V hP hp rest
  rw [trace_sub] at rank h small
  have hd : (d:ℝ) < 1 := by linarith
  have eq : d = 0 := Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ
    (show d < 1 by exact_mod_cast hd))
  apply sub_eq_zero.mp
  apply inc.trace_eq_zero_iff.mp
  rw [trace_sub, rank, eq, Nat.cast_zero]

end Matrices

theorem golden_gap (p : ℝ) (hp : 0 < p) (gold : p + p^2 = 1) :
    1/8 < p^4 ∧ 2*p^2 + p^4 ≤ 1 ∧ p + p^3 + p^4 = 1 ∧ 1 < 2*p := by
  have hi : p < 5/8 := by
    by_contra! h
    nlinarith
  have lo : 1/2 < p := by
    by_contra! h
    nlinarith
  have h3 : p^3 = 2*p - 1 := by
    linarith [congrArg (fun x : ℝ => p*x) gold]
  have h4 : p^4 = 2 - 3*p := by
    linarith [congrArg (fun x : ℝ => p^2*x) gold]
  refine ⟨by linarith, ?_, by linarith, by linarith⟩
  nlinarith [sq_nonneg (p-1/2)]

theorem pure_row (p : ℝ) (hp : 0 < p) (gold : p + p^2 = 1)
    (k : ℕ) (small : 1 - p^k < p^4) : k = 0 := by
  have hh := golden_gap p hp gold
  have one : p ≤ 1 := by nlinarith
  by_contra h
  have le := pow_le_pow_of_le_one hp.le one (show 1 ≤ k by omega)
  rw [pow_one] at le
  linarith [hh.2.2.1, show 0 < p^3 by positivity]

theorem golden_pair (p : ℝ) (hp : 0 < p) (gold : p + p^2 = 1)
    (m n : ℕ) (cap : p^m + p^n ≤ 1) (small : 1 - (p^m+p^n) < p^4) :
    (m = 1 ∧ n = 2) ∨ (m = 2 ∧ n = 1) := by
  have hh := golden_gap p hp gold
  have one : p ≤ 1 := by nlinarith
  have hm : m ≠ 0 := by
    intro h
    rw [h, pow_zero] at cap
    linarith [show 0 < p^n by positivity]
  have hn : n ≠ 0 := by
    intro h
    rw [h, pow_zero] at cap
    linarith [show 0 < p^m by positivity]
  by_cases a : m = 1
  · rw [a, pow_one] at cap small
    have b : n ≠ 1 := by
      intro h
      rw [h, pow_one] at cap
      linarith [hh.2.2.2]
    left
    refine ⟨a, ?_⟩
    by_contra h
    linarith [hh.2.2.1, pow_le_pow_of_le_one hp.le one (show 3 ≤ n by omega)]
  by_cases b : n = 1
  · rw [b, pow_one] at cap small
    right
    refine ⟨?_, b⟩
    by_contra h
    linarith [hh.2.2.1, pow_le_pow_of_le_one hp.le one (show 3 ≤ m by omega)]
  exfalso
  linarith [hh.2.1, pow_le_pow_of_le_one hp.le one (show 2 ≤ n by omega),
    pow_le_pow_of_le_one hp.le one (show 2 ≤ m by omega)]

def Row (p mass : ℝ) : Prop :=
  (∃ k : ℕ, mass = p^k) ∨ (∃ m n : ℕ, mass = p^m + p^n)

theorem row_rigid (p mass : ℝ) (hp : 0 < p) (gold : p + p^2 = 1)
    (row : Row p mass) (cap : mass ≤ 1) (small : 1 - mass < 1/8) :
    mass = 1 := by
  have h := small.trans (golden_gap p hp gold).1
  rcases row with ⟨k, rfl⟩ | ⟨m,n,rfl⟩
  · rw [pure_row p hp gold k h, pow_zero]
  · rcases golden_pair p hp gold m n cap h with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
    · simpa using gold
    · simpa [add_comm] using gold

section Joint

variable {n : Type*} [Fintype n] [DecidableEq n]

theorem clock (p : ℝ) (hp : 0 < p) (gold : p+p^2 = 1)
    (T : Matrix n n ℝ) (ht : PosSemidef (1 - T * Tᴴ))
    (rows : ∀ i, Row p ((T * Tᴴ) i i)) (small : trace (1 - Tᴴ*T) < 1/8) :
    T * Tᴴ = 1 := by
  suffices trace (1 - T * Tᴴ) = 0 from
    (sub_eq_zero.mp (ht.trace_eq_zero_iff.mp this)).symm
  have bound : trace (1 - T * Tᴴ) < 1/8 := by
    rw [trace_sub, trace_mul_comm, ← trace_sub]
    exact small
  have diag (i : n) : 0 ≤ (1-T*Tᴴ) i i := ht.diag_nonneg
  apply Finset.sum_eq_zero
  intro i _
  have hi : (1 - T*Tᴴ) i i ≤ trace (1 - T*Tᴴ) :=
    Finset.single_le_sum (s := Finset.univ) (f := fun j => (1-T*Tᴴ) j j)
      (fun j _ => diag j) (Finset.mem_univ i)
  have lo := diag i
  have sub := hi.trans_lt bound
  rw [Matrix.sub_apply, Matrix.one_apply_eq] at lo sub
  change (1 - T * Tᴴ) i i = 0
  rw [Matrix.sub_apply, Matrix.one_apply_eq,
    row_rigid p _ hp gold (rows i) (sub_nonneg.mp lo) sub, sub_self]

/-- A finite list of absolute return masses plus the number of recorded
rejections. No isometry or equality of active cuts is assumed. -/
theorem finite_selector (p : ℝ) (hp : 0 < p) (gold : p+p^2 = 1)
    (T P E V : Matrix n n ℝ) (ht : PosSemidef (1 - T*Tᴴ))
    (rows : ∀ i, Row p ((T*Tᴴ) i i))
    (hP : (1-P)ᴴ = 1-P) (hp' : (1-P)*(1-P) = 1-P)
    (d : ℕ) (inc : PosSemidef (P-E)) (rank : trace (P-E) = (d:ℝ))
    (rest : PosSemidef (1-V))
    (alive hit loss : ℕ → ℝ) (N : ℕ)
    (step : ∀ j, alive (j+1) + hit j + loss j = alive j)
    (hn : ∀ j, 0 ≤ loss j) (survive : 0 ≤ alive N)
    (occ : trace V = ∑ j ∈ Finset.range N, alive j)
    (spent : trace ((1 - Tᴴ*T) * V) = ∑ j ∈ Finset.range N, loss j)
    (small : trace (1 : Matrix n n ℝ) -
      (∑ j ∈ Finset.range N, ((j:ℝ)+1) * hit j) +
       (trace (1-E) - trace ((1-P)*V)) < 1/8) :
    P = E ∧ T * Tᴴ = 1 := by
  have hlow := no_count (1-P) V hP hp' rest
  have hinc := inc.trace_nonneg
  have hclock := matrix_deficit T V rest
  rw [trace_sub (1 : Matrix n n ℝ) V, occ, spent] at hclock
  have hupper := hclock.trans
    (loss_budget alive hit loss step hn N survive (trace (1 : Matrix n n ℝ)))
  have hpos : 0 ≤ trace (1 - Tᴴ*T) := by
    rw [trace_sub, trace_mul_comm, ← trace_sub]
    exact ht.trace_nonneg
  have hno : 0 ≤ trace (1-E) - trace ((1-P)*V) := by
    rw [trace_sub] at hlow hinc ⊢
    linarith
  exact ⟨exact_cut P E V d hP hp' inc rank rest (by linarith),
    clock p hp gold T ht rows (by linarith)⟩

end Joint

section Actual

variable {n a : Type*} [Fintype n] [DecidableEq n] [Fintype a]

/-- A non-returning measurement branches into subnormalised states.
Zero-mass branches are included. -/
noncomputable def meter (T : Matrix n n ℝ) (B : a → Matrix n n ℝ) :
    Matrix n n ℝ →ₗ[ℝ] Matrix n n ℝ where
  toFun X := ∑ i, B i * (T * X * Tᴴ) * (B i)ᴴ
  map_add' X Y := by simp only [Matrix.mul_add, Matrix.add_mul, Finset.sum_add_distrib]
  map_smul' c X := by
    simp only [RingHom.id_apply, Matrix.mul_smul, Matrix.smul_mul, Finset.smul_sum]

omit [DecidableEq n] in
theorem meter_positive (T : Matrix n n ℝ) (B : a → Matrix n n ℝ)
    (X : Matrix n n ℝ) (hx : PosSemidef X) : PosSemidef (meter T B X) :=
  posSemidef_sum _ (fun i _ => (hx.mul_mul_conjTranspose_same T).mul_mul_conjTranspose_same (B i))

theorem meter_cap (T H : Matrix n n ℝ) (B : a → Matrix n n ℝ)
    (ht : PosSemidef (1-T*Tᴴ)) (whole : ∑ i, B i * (B i)ᴴ = 1-H) :
    PosSemidef (1-H-meter T B 1) := by
  have h := posSemidef_sum (x := fun i => B i * (1-T*Tᴴ) * (B i)ᴴ)
    Finset.univ (fun i _ => ht.mul_mul_conjTranspose_same (B i))
  change PosSemidef (1-H-∑ i, B i * (T * 1 * Tᴴ) * (B i)ᴴ)
  simpa only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one,
    Finset.sum_sub_distrib, whole] using h

theorem meter_balance (T H : Matrix n n ℝ) (B : a → Matrix n n ℝ)
    (whole : ∑ i, (B i)ᴴ * B i = 1-H) (X : Matrix n n ℝ) :
    trace (meter T B X) + trace (H * (T * X * Tᴴ)) +
      trace ((1-Tᴴ*T)*X) = trace X := by
  change trace (∑ i, B i * (T * X * Tᴴ) * (B i)ᴴ) + _ + _ = _
  rw [trace_sum]
  simp_rw [trace_mul_cycle (B _) _ (B _)ᴴ]
  rw [← trace_sum, ← Matrix.sum_mul, whole, Matrix.sub_mul, Matrix.one_mul,
    trace_sub, sub_add_cancel, trace_mul_cycle T, Matrix.sub_mul, Matrix.one_mul, trace_sub]
  exact add_sub_cancel _ _

omit [DecidableEq n] in
/-- Nonnegativity for each possible positive cost on the surviving
states follows by moving the test back to the initial projection. -/
theorem meter_pairing (T H : Matrix n n ℝ) (B : a → Matrix n n ℝ)
    (hh : Hᴴ = H) (hid : H*H = H) (j : ℕ) (C : Matrix n n ℝ) (hc : PosSemidef C) :
    0 ≤ trace (C * (meter T B)^[j] H) := by
  induction j generalizing C with
  | zero =>
    have aux := (hc.mul_mul_conjTranspose_same H).trace_nonneg
    rw [hh, trace_mul_cycle, hid, trace_mul_comm] at aux
    exact aux
  | succ j ih =>
    rw [Function.iterate_succ_apply']
    let X := (meter T B)^[j] H
    change 0 ≤ trace (C * ∑ i, B i * (T*X*Tᴴ) * (B i)ᴴ)
    rw [Matrix.mul_sum, trace_sum]
    apply Finset.sum_nonneg
    intro i _
    have h := ih _ ((hc.conjTranspose_mul_mul_same (B i)).conjTranspose_mul_mul_same T)
    rw [← Matrix.mul_assoc, trace_mul_cycle, ← Matrix.mul_assoc,
      ← Matrix.mul_assoc, trace_mul_cycle, ← Matrix.mul_assoc]
    exact h

/-- Two finite moments from the physical branch matrices. The known
dimension bound may include an arbitrary nonnegative integer slack.
All probabilities in the statement are scaled by the initial rank. -/
theorem meter_selector (p : ℝ) (hp : 0 < p) (gold : p+p^2 = 1)
    (T H P E : Matrix n n ℝ) (B : a → Matrix n n ℝ)
    (ht : PosSemidef (1 - T*Tᴴ)) (ht' : PosSemidef (1 - Tᴴ*T))
    (rows : ∀ i, Row p ((T*Tᴴ) i i))
    (hh : Hᴴ = H) (hid : H*H = H)
    (inB : ∑ i, (B i)ᴴ * B i = 1-H) (outB : ∑ i, B i * (B i)ᴴ = 1-H)
    (hP : (1-P)ᴴ = 1-P) (hp' : (1-P)*(1-P) = 1-P)
    (d slack : ℕ) (inc : PosSemidef (P-E)) (rank : trace (P-E) = (d:ℝ))
    (N : ℕ)
    (small : (trace (1 : Matrix n n ℝ) + (slack:ℝ) -
      ∑ j ∈ Finset.range N, ((j:ℝ)+1) * trace (H * (T * (meter T B)^[j] H * Tᴴ))) +
      (trace (1-E) + (slack:ℝ) -
      ∑ j ∈ Finset.range N, trace ((1-P) * (meter T B)^[j] H)) < 1/8) :
    slack = 0 ∧ P = E ∧ T * Tᴴ = 1 ∧ Tᴴ * T = 1 := by
  let X : ℕ → Matrix n n ℝ := fun j => (meter T B)^[j] H
  let V := ∑ j ∈ Finset.range N, X j
  let alive : ℕ → ℝ := fun j => trace (X j)
  let hit : ℕ → ℝ := fun j => trace (H * (T * X j * Tᴴ))
  let loss : ℕ → ℝ := fun j => trace ((1 - Tᴴ*T) * X j)
  have rest : PosSemidef (1-V) :=
    occupation (meter T B) (meter_positive T B) H (meter_cap T H B ht outB) N
  have step (j : ℕ) : alive (j+1) + hit j + loss j = alive j := by
    unfold alive X
    rw [Function.iterate_succ_apply']
    exact meter_balance T H B inB (X j)
  have hn (j : ℕ) : 0 ≤ loss j := meter_pairing T H B hh hid j _ ht'
  have tail : 0 ≤ alive N := by
    have h := meter_pairing T H B hh hid N 1 PosSemidef.one
    rw [Matrix.one_mul] at h
    exact h
  have occ : trace V = ∑ j ∈ Finset.range N, alive j := trace_sum _ _
  have spent : trace ((1 - Tᴴ*T) * V) = ∑ j ∈ Finset.range N, loss j := by
    unfold V
    rw [Matrix.mul_sum, trace_sum]
  rw [← trace_sum, ← Matrix.mul_sum] at small
  change trace (1 : Matrix n n ℝ) + (slack:ℝ) -
    (∑ j ∈ Finset.range N, ((j:ℝ)+1) * hit j) +
    (trace (1-E) + (slack:ℝ) - trace ((1-P) * V)) < 1/8 at small
  have pos : 0 ≤ (slack:ℝ) := Nat.cast_nonneg _
  have selected := finite_selector p hp gold T P E V ht rows hP hp' d inc rank rest
    alive hit loss N step hn tail occ spent (by linarith only [small, pos])
  have hlow := no_count (1-P) V hP hp' rest
  rw [selected.1] at hlow small
  have hrem := rest.trace_nonneg
  rw [trace_sub, occ] at hrem
  have lost := Finset.sum_nonneg (s := Finset.range N) (f := loss) (fun i _ => hn i)
  have budget := loss_budget alive hit loss step hn N tail (trace (1 : Matrix n n ℝ))
  have hs : (slack:ℝ) < 1 := by linarith only [hlow, small, hrem, lost, budget]
  exact ⟨Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ
     (show slack < 1 by exact_mod_cast hs)), selected.1, selected.2,
       mul_eq_one_comm.mp selected.2⟩

end Actual

end D0TagJournal
