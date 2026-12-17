import Mathlib.Data.Finset.Card
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Data.Real.Basic

/-! One independently variable reference and a genuine comparison of two
words. The physical readout, clock and transfer to the field are separate. -/
namespace D0VerdictOrder

def verdict (c b f : Bool) : Bool := decide ((c, c) ≠ (b, f))

theorem unresolved (c b : Bool) :
    verdict c b false ≠ verdict c b true ↔ c = b := by
  cases c <;> cases b <;> decide

def joint (x q : ℝ) := x * (1-q) + (1-x) * q
def factor (z t : ℝ) := 1-z*t
def pair (z t : ℝ) := factor z t * factor z (1-t)

theorem pair_difference (z a b : ℝ) :
    pair z a - pair z b = z^2*(b-a)*(a+b-1) := by
  unfold pair factor
  ring

theorem simultaneous_difference (z q a b : ℝ) :
    factor z (joint a q) - factor z (joint b q) =
      z*(b-a)*(1-2*q) := by
  unfold factor joint
  ring

theorem native_pair (p : ℝ) (hp : p^2+p = 1) (hl : 0 < p) :
    let a := p^2
    let b := (3*p-4*p^3)^2
    0 < a ∧ a < b ∧ b < 1 ∧ 1 < a+b := by
  have h4 : (3*p-4*p^3)^2 = 41-65*p := by
    linear_combination (16*p^4-16*p^3+8*p^2-24*p+41)*hp
  have h5 : 8/13 < p := by
    by_contra! le
    nlinarith [mul_le_mul_of_nonneg_left le hl.le]
  have h6 : p < 41/66 := by nlinarith [sq_nonneg (p-41/66)]
  dsimp only
  refine ⟨by positivity, ?_, ?_, ?_⟩ <;> linarith

/-- One actual reference probe distinguishes the two rejected schedules
from the surviving one, even on a mixture of addressed schedules. -/
theorem selection (z q a b : ℝ) (hz : 0 < z) (hq : 2*q < 1)
    (hab : a < b) (hs : 1 < a+b) :
    factor z (joint b q) < factor z (joint a q) ∧ pair z b < pair z a := by
  constructor
  · rw [← sub_pos, simultaneous_difference]
    exact mul_pos (mul_pos hz (sub_pos.mpr hab)) (sub_pos.mpr hq)
  · rw [← sub_pos, pair_difference]
    exact mul_pos (mul_pos (pow_pos hz 2) (sub_pos.mpr hab)) (sub_pos.mpr hs)

theorem free_order (z q x : ℝ) (hz : 0 < z) (hz1 : z < 1)
    (hq : 0 < q) (hq2 : 2*q < 1) (hx : x ≤ 1) :
    pair z q < factor z (joint x q) := by
  have h : 0 < z*q*(1-z*(1-q)) :=
    mul_pos (mul_pos hz hq) (by nlinarith)
  have h' : 0 ≤ z*(1-x)*(1-2*q) :=
    mul_nonneg (mul_nonneg hz.le (by linarith)) (by linarith)
  unfold pair factor joint
  nlinarith

theorem surviving_response (z q : ℝ) (hz : 0 < z) (hz1 : z < 1)
    (hq : 0 < q) (hq2 : 2*q < 1) :
    let g := z^2*(1-2*q)/pair z q
    0 < g ∧ z/factor z q - z/factor z (1-q) = -g := by
  have h : 0 < factor z q := by unfold factor; nlinarith
  have k : 0 < factor z (1-q) := by unfold factor; nlinarith
  dsimp only [pair]
  constructor
  · exact div_pos (mul_pos (pow_pos hz 2) (by linarith)) (mul_pos h k)
  · field_simp
    unfold factor
    ring

/-- Two independent native probes can both be kept below one half. -/
theorem below_half (p : ℝ) (hp : p^2+p = 1) (hl : 0 < p) :
    let a := (5*p-20*p^3+16*p^5)^2
    0 < a ∧ a < p^2 ∧ p^2 < 499/1000 := by
  have l : 61803/100000 < p := by
    by_contra! h
    nlinarith [mul_le_mul_of_nonneg_left h hl.le]
  have u : p < 61804/100000 := by nlinarith [sq_nonneg (p-61804/100000)]
  have h : (5*p-20*p^3+16*p^5)^2 = 2809-4545*p := by
    linear_combination (256*p^8-256*p^7-128*p^6-128*p^5+560*p^4-
      688*p^3+1048*p^2-1736*p+2809)*hp
  dsimp only
  constructor
  · linarith
  · constructor <;> linarith

def middle (z A B t : ℝ) := (1-z+z*A*t)*(1-z+z*B*(1-t))

/-- Every non-singleton internal block sees a strict nuisance response.
    A and B are the products for the other addresses of this block. -/
theorem tied_block (z A B a b : ℝ) (hz : 0 < z)
    (ha : 0 < A) (hb : 0 < B) (hx : 0 < a) (hab : a < b)
    (margin : z*A*B < (1-z)*(B-A)) :
    middle z A B b < middle z A B a := by
  have h : 0 < (1-z)*(B-A)-z*A*B*(1-a-b) := by
    have hs : 0 < z*A*B*(a+b) := mul_pos (mul_pos (mul_pos hz ha) hb) (by linarith)
    linarith
  have he : middle z A B a - middle z A B b =
      z*(b-a)*((1-z)*(B-A)-z*A*B*(1-a-b)) := by
    unfold middle
    ring
  rw [← sub_pos, he]
  exact mul_pos (mul_pos hz (sub_pos.mpr hab)) h

/-- Once block responses have the signs above, all interior letters are
sensitive and the first group contributes exactly when it has size > 1.
The sensitive set is exactly one specified field iff the first group and
the union of all interior groups each have the required singleton shape. -/
theorem singleton_shape {α : Type*} [DecidableEq α]
    (first interior : Finset α) (b : α) (hne : first.Nonempty) :
    (if first.card = 1 then interior else first ∪ interior) = {b} ↔
      first.card = 1 ∧ interior = {b} := by
  by_cases h : first.card = 1
  · simp [h]
  · rw [if_neg h]
    constructor
    · intro he
      have sub : first ⊆ ({b} : Finset α) := by
        rw [← he]
        exact Finset.subset_union_left
      have hc := Finset.card_le_card sub
      rw [Finset.card_singleton] at hc
      have hp := Finset.card_pos.mpr hne
      omega
    · exact fun h' => (h h'.1).elim

end D0VerdictOrder
