import Relabel
import Bound

/-! Uniform marginals, finite decisions and two fixed questions. The public high bit is a masked message. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open scoped ENNReal

def lot : Measure Addr := (4 : ℝ≥0∞)⁻¹ • Measure.count

instance probLot : IsProbabilityMeasure lot where
  measure_univ := by
    rw [lot,Measure.smul_apply,Measure.count_univ]
    norm_num [ENat.card_eq_coe_fintype_card,smul_eq_mul,Addr]
    exact ENNReal.inv_mul_cancel (by norm_num) (by finiteness)

def partner (i j : Addr) : Addr :=
  if high i = high j then ![2,3,0,1] i else mate j

def exchange (i j : Addr) (u v : Bool) (x : Addr) :=
  if x = i then (if u then partner i j else i)
  else if x = partner i j then (if u then i else partner i j)
  else if x = j then (if v then partner j i else j)
  else if v then j else x

theorem twice_exchange : ∀ i j : Addr, i ≠ j → ∀ u v x,
    exchange i j u v (exchange i j u v x) = x := by decide

theorem marked_left : ∀ i j : Addr, i ≠ j → ∀ u v a x,
    exchange i j u v x = i ↔ exchange i j u a x = i := by decide

theorem marked_right : ∀ i j : Addr, i ≠ j → ∀ u v a x,
    exchange i j u v x = j ↔ exchange i j a v x = j := by decide

theorem exchange_bit : ∀ i j : Addr, i ≠ j → ∀ b x,
    high (exchange i j b b x) = xor (high x) b := by decide

theorem equiprobable {i j : Addr} (ne : i ≠ j) (u v : Bool) (a : Addr) :
    (1:ℝ)/4 = lot.real {x | exchange i j u v x = a} := by
  have e : {x | exchange i j u v x = a} = {exchange i j u v a} := by
    ext x
    change (exchange i j u v x = a) ↔ x = exchange i j u v a
    constructor
    · intro h
      rw [← h,twice_exchange i j ne]
    intro h
    rw [h,twice_exchange i j ne]
  rw [e,measureReal_def,lot,Measure.smul_apply,Measure.count_singleton]
  norm_num [smul_eq_mul]

def flag (z : Vector) (i : Addr) := decide (digit 1 (z i).re ≠ digit 1 (start i).re)

theorem at_blank (i : Addr) : flag start i = false := by simp [flag]

theorem at_mixture {t p : ℝ} (ht : 0 < t) (hp : 0 < p)
    (root : p + p^2 = 1) (square : t^2 = p) (i : Addr) :
    flag ![(p:ℂ),-(p:ℂ)^2,p*t,p*t] i = true := by
  have lo : 1/2 < p := by nlinarith
  have hi : p < 3/4 := by nlinarith
  have tlo : 1/2 < t := by nlinarith
  have prod : 1/4 < p*t := by nlinarith
  have h0 : digit 1 p ≠ 3 := by
    intro eq
    have b := (Int.floor_eq_iff.mp eq).1
    norm_num at b
    linarith
  have h1 : digit 1 (-(p^2)) ≠ 0 := by
    intro eq
    have b := (Int.floor_eq_iff.mp eq).1
    norm_num at b
    linarith
  have h2 : digit 1 (p*t) ≠ 0 := by
    intro eq
    have b := (Int.floor_eq_iff.mp eq).2
    norm_num at b
    linarith
  have blank : digit 1 1 = 3 := by norm_num [digit]
  have empty : digit 1 0 = 0 := by norm_num [digit]
  fin_cases i <;> simp [flag,start,blank,empty,h0,h1,h2,← Complex.ofReal_pow]

def flagAt (n : ℕ) (r : Input) (i : Addr) :=
  decide (coarse n (r i).1 ≠ digit 1 (start i).re)

theorem flag_correct (z : Vector) (n : ℕ) (i : Addr) :
    flagAt n (record (n+1) z) i = flag z i := by
  have e : coarse n (digit (n+1) (z i).re) = digit 1 (z i).re := by
    simpa [digit,pow_succ,mul_assoc] using first_digit (3*(z i).re) n
  change decide (coarse n (digit (n+1) (z i).re) ≠ _) = _
  rw [e]; rfl

end D0Audit.Splitter.Board.Retention
