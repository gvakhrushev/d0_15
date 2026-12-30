import Interval
import Mathlib.MeasureTheory.Function.Floor

/-! A draw of the same finite resolution as the lower tickets in the board reader. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {e : Order} {h : H} {i : Addr}

theorem big (n : ℕ) : (0 : ℝ) < budget n := by
  unfold budget
  positivity

def slot (n : ℕ) (x : ℝ) : Fin (budget n) :=
  ⟨⌊(budget n : ℝ) * unitDraw x⌋₊, by
    rw [Nat.floor_lt (mul_nonneg (big n).le (inside x).1)]
    exact mul_lt_of_lt_one_right (big n) (inside x).2⟩

theorem slot_event (n : ℕ) (a : Fin (budget n)) :
    MeasurableSet {x | slot n x = a} := by
  have eq : {x | slot n x = a} = {x | ⌊(budget n : ℝ) * unitDraw x⌋₊ = a.val} := by
    ext x
    exact Fin.ext_iff
  rw [eq]
  exact measurableSet_eq_fun ((measurable_const.mul measurable_draw).nat_floor) measurable_const

abbrev Input := Addr → ℤ × ℤ

def count (n : ℕ) (r : Input) (S : Finset Addr) := ∑ a ∈ S, allot Addr n r a

def fraction (n : ℕ) (z : Vector) (S : Finset Addr) :=
  ∑ a ∈ S, paid (allot Addr) n z a

theorem count_ratio (n : ℕ) (z : Vector) (S : Finset Addr) :
    fraction n z S = (count n (record n z) S : ℝ) / budget n := by
  simp [count,fraction,paid,sum_div]

theorem increase (n : ℕ) (z : Vector) (S : Finset Addr) :
    fraction n z S ≤ fraction (n+1) z S := by
  have rise : 9 * count n (record n z) S ≤ count (n+1) (record (n+1) z) S := by
    simp only [count,mul_sum]
    exact sum_le_sum fun a _ => allot_nested n z a
  have b : budget (n+1) = 9 * budget n := by unfold budget; rw [pow_succ]; ring
  rw [count_ratio,count_ratio,div_le_div_iff₀ (big n) (big (n+1)),b,Nat.cast_mul]
  rw [← mul_assoc,mul_comm _ ((9:ℕ):ℝ)]
  exact mul_le_mul_of_nonneg_right (by exact_mod_cast rise) (big n).le

def pool (e : Order) (n : ℕ) (r : Input) (m : Fin (budget n)) : Finset Addr :=
  univ.filter fun i => m.val < count n r (through e i) ∧
    budget n ≤ count n r (fromHere e i) + m.val

theorem in_pool (e : Order) (n : ℕ) (z : Vector) (x : ℝ) (i : Addr) :
    i ∈ pool e n (record n z) (slot n x) ↔
      unitDraw x < fraction n z (through e i) ∧ 1 ≤ fraction n z (fromHere e i) + unitDraw x := by
  simp only [pool,mem_filter,mem_univ,true_and,slot,count_ratio]
  rw [Nat.floor_lt (mul_nonneg (big n).le (inside x).1),lt_div_iff₀ (big n),mul_comm (unitDraw x)]
  apply and_congr_right
  intro _
  let c := count n (record n z) (fromHere e i)
  let b := budget n
  let u := unitDraw x
  have pos : 0 < (b : ℝ) := big n
  have lo : 0 ≤ u := (inside x).1
  change b ≤ c + ⌊(b:ℝ)*u⌋₊ ↔ 1 ≤ (c:ℝ)/b + u
  rw [← Nat.sub_le_iff_le_add',Nat.le_floor_iff (mul_nonneg pos.le lo)]
  rcases le_total c b with small|large
  · rw [Nat.cast_sub small]
    rw [← sub_le_iff_le_add,le_div_iff₀ pos]
    constructor <;> intro hb <;> nlinarith
  rw [Nat.sub_eq_zero_of_le large,Nat.cast_zero]
  have one : 1 ≤ (c:ℝ)/b := (one_le_div pos).mpr (by exact_mod_cast large)
  exact iff_of_true (mul_nonneg pos.le lo) (by linarith)

def chooseSlot (e : Order) (n : ℕ) (r : Input) (m : Fin (budget n)) : Option Addr :=
  if ok : (pool e n r m).Nonempty then some ((pool e n r m).min' ok) else none

theorem from_pool {n : ℕ} {r : Input} {m : Fin (budget n)}
    (hit : chooseSlot e n r m = some i) : i ∈ pool e n r m := by
  unfold chooseSlot at hit
  split at hit
  · rename_i ok
    rw [← Option.some.inj hit]
    exact min'_mem _ ok
  contradiction

theorem if_member {n : ℕ} {r : Input} {m : Fin (budget n)}
    (hit : i ∈ pool e n r m) : chooseSlot e n r m ≠ none := by
  simp [chooseSlot,show (pool e n r m).Nonempty from ⟨i,hit⟩]

variable (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2)

include law in
theorem covered (h : H) (n : ℕ) (S : Finset Addr) :
    fraction n (D.amp h) S ≤ weight D h S := by
  refine sum_le_sum fun a _ => ?_
  rw [law]
  exact paid_le _ _ _

include law in
theorem paid_limit (h : H) (S : Finset Addr) :
    Tendsto (fun n => fraction n (D.amp h) S) atTop (𝓝 (weight D h S)) := by
  apply tendsto_finsetSum
  intro a _
  simp_rw [law,paid_allot,Complex.sq_norm,Complex.normSq_apply,← pow_two]
  simpa using ((lower_limit (D.amp h a).re).pow 2).add ((lower_limit (D.amp h a).im).pow 2)

include law in
theorem settles {n : ℕ} {x : ℝ} (ok : i ∈ pool e n (record n (D.amp h)) (slot n x)) :
    pick D e h x = i := by
  obtain ⟨f,b⟩ := (in_pool e n (D.amp h) x i).mp ok
  apply (pick_iff D e h i x).mpr
  exact ⟨by linarith [covered law h n (fromHere e i),complement D h e i],
    f.trans_le (covered law h n _)⟩

end D0Audit.Splitter.Board.Retention
