import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

namespace D0Q8Exchange

-- Neutral exterior names. In a primitive edge presentation one half of
-- the visit carries the signed unit and the other is idle.
theorem unit_lift (b c : ℤ) (hb : -1 ≤ b ∧ b ≤ 1)
    (hc : -1 ≤ c ∧ c ≤ 1) (h : c - b = 1) :
    (b = 0 ∧ c = 1) ∨ (b = -1 ∧ c = 0) := by omega

-- An outgoing blank remembers its old role on both origins, including
-- the sign on the first. Its initial side is u, its other side v.
def nextSide (u v b : Bool) : Bool := if b then v else u
def negOn (k b : Bool) : Bool := b && k
def twice (u v k im b : Bool) : Bool :=
  (nextSide u v (nextSide u v b) == b) &&
    (negOn k b ^^ negOn k (nextSide u v b) ^^ im)

theorem signed_blanks (u v k im : Bool) :
    (twice u v k im false = true ∧ twice u v k im true = true) ↔
    (if im then
      ((u = true ∧ v = false ∧ k = false) ∨ (u = false ∧ v = true))
    else (u = true ∧ v = false ∧ k = true)) := by
  cases u <;> cases v <;> cases k <;> cases im <;> decide

inductive Kind where
  | unit
  | cross
  | opposite
  deriving DecidableEq

open Kind

def mixed (x : Kind) : Bool := x != unit
def space (x y : Kind) : Bool := x == unit || y == unit || x == y

theorem cyclic (x y z : Kind) :
    ((mixed x = mixed y ∧ mixed y = mixed z) ∧
      (space x y = space y z ∧ space y z = space z x)) ↔
    (x = y ∧ y = z) := by
  cases x <;> cases y <;> cases z <;> decide

-- Only the binary answers to the order questions must be cyclic.
-- A measured first variation within the stated error excludes the
-- unexchanged record. No choice between the other two codings is needed.
theorem selected (x y z : Kind) (gain signal err row : ℝ)
    (hm : mixed x = mixed y ∧ mixed y = mixed z)
    (hs : space x y = space y z ∧ space y z = space z x)
    (hbad : x = unit → row = gain*signal + err)
    (hsmall : |row| + |err| < gain * |signal|) (hg : 0 < gain) :
    (x = cross ∧ y = cross ∧ z = cross) ∨
    (x = opposite ∧ y = opposite ∧ z = opposite) := by
  obtain ⟨rfl, rfl⟩ := (cyclic x y z).mp ⟨hm, hs⟩
  have hn : x ≠ unit := by
    intro e
    have h := abs_sub row err
    rw [show row - err = gain*signal by linarith [hbad e],
        abs_mul, abs_of_pos hg] at h
    exact (not_lt.mpr h) hsmall
  cases x <;> simp_all

open Matrix

section
variable {α : Type*} [Fintype α]
abbrev M (α : Type*) := Matrix α α ℝ

def br (u v : M α) : M α := u*v-v*u

theorem end_exchange (x y w : M α) (hx : xᵀ = -x) (hy : yᵀ = -y) :
    trace (yᵀ*w*x) - trace (xᵀ*w*y) = trace ((br x y)ᵀ*w) := by
  rw [trace_mul_comm _ x, trace_mul_comm _ y, ← trace_sub, br,
      transpose_sub, transpose_mul, transpose_mul, hx, hy]
  congr 1
  classical
  noncomm_ring

theorem even_invisible (x y w : M α) (hx : xᵀ = x) (hy : yᵀ = y)
    (hc : x*y = y*x) : trace (yᵀ*w*x) - trace (xᵀ*w*y) = 0 := by
  rw [trace_mul_comm _ x, trace_mul_comm _ y, hx, hy, ← mul_assoc, ← mul_assoc, hc,
      sub_self]

theorem trace_flip [DecidableEq α] (x w : M α) (h : x*w = -(w*x)) (hs : x*x = -1) :
    trace w = 0 := by
  have ht := trace_mul_comm x (x*w)
  rw [← mul_assoc, hs, h, neg_one_mul, neg_mul, mul_assoc w x x, hs,
      mul_neg_one, neg_neg, trace_neg] at ht
  linarith

theorem product_flip (x a b : M α)
    (ha : x*a = -(a*x)) (hb : x*b = b*x) :
    x*(a*b) = -(a*b*x) := by
  rw [← mul_assoc, ha, neg_mul, mul_assoc, hb, mul_assoc]

theorem order_contrast [DecidableEq α] (x y : M α) (h : x*y = -(y*x))
    (hx : xᵀ*x = 1) (hy : yᵀ*y = 1) :
    trace ((br x y)ᵀ*(x*y)) = 2 * (Fintype.card α : ℝ) := by
  have he : y*x = -(x*y) := by rw [h, neg_neg]
  have hxy : (x*y)ᵀ*(x*y) = 1 := by
    rw [transpose_mul, ← mul_assoc, mul_assoc yᵀ xᵀ x, hx, mul_one, hy]
  rw [br, he, sub_neg_eq_add, transpose_add, add_mul, hxy, trace_add, trace_one]
  ring

theorem pair_reversal (x y a b : M α)
    (h : x*y = -(y*x)) (ha : a*y = y*a) (hb : b*x = x*b) :
    (x*a)*(y*b)+(y*b)*(x*a) = x*y*(a*b-b*a) := by
  rw [← mul_assoc, mul_assoc x a y, ha, ← mul_assoc (y*b) x a,
    mul_assoc y b x, hb, ← mul_assoc x y a, ← mul_assoc y x b, h]
  classical
  noncomm_ring

theorem cyclic_triple (x y z : M α) :
    trace (br x y*z) = trace (x*br y z) := by
  rw [br, br, sub_mul, mul_sub, trace_sub, trace_sub, mul_assoc x y z,
      mul_assoc y x z, trace_mul_comm y (x*z), mul_assoc x z y]

theorem trace_bianchi (x y z t : M α) :
    trace (br x y*br z t) + trace (br x z*br t y) +
      trace (br x t*br y z) = 0 := by
  rw [cyclic_triple, cyclic_triple, cyclic_triple, ← trace_add, ← trace_add,
      ← mul_add, ← mul_add]
  have h : br y (br z t)+br z (br t y)+br t (br y z) = 0 := by
    unfold br
    classical
    noncomm_ring
  rw [h, mul_zero, trace_zero]

end

-- Evaluation of the even-order coefficient at the common fourth root.
theorem collapsed_lengths (m : ℕ) :
    ((m+1 : ℕ) : ℤ)*4*(0 : ℤ)^m = if m = 0 then 4 else 0 := by
  cases m <;> simp

theorem positive_gain (fee slope ratio weight h : ℝ) (hf : 0 < fee)
    (hs : 0 < slope) (hq : 0 < ratio) (hw : 0 < weight) (hh : 0 < h) :
    0 < 4 * fee * slope * ratio * (4*weight) / h^2 := by positivity

end D0Q8Exchange
