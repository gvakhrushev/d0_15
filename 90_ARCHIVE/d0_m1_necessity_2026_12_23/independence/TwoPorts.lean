import Presence

/-! Two old birth times already separate the two letters statistically.
Equal-weight completion pairs exclude every alternative reader of the old
record, even if the missing probabilities are observable as refusals. -/
namespace D0.Independent
open D0.GRFinish D0GRExecution D0.Foundation.VerifiabilityNecessity
noncomputable section

namespace Times

def direct (p : ℝ) (a : Bool) := if a then p^2 else p
def cross (p : ℝ) (a : Bool) := if a then p else p^2

/-- Last and penultimate retained A rows. s is the common positive
weight of the completed word. No division by a success probability. -/
def clock (p s : ℝ) (d a : Bool) :=
  (s * p^2 * cross p a, s * p^2 * cross p d * direct p a)

def score (y : ℝ × ℝ) := y.1 - 2*y.2

theorem margin (p s : ℝ) (hp : 0 < p) (gold : p+p^2=1) (hs : 0 < s)
    (d a : Bool) :
    s*p^7 ≤ (if a then (1:ℝ) else -1) * score (clock p s d a) := by
  have lo : p < 1 := by nlinarith
  have h : p^2 ≤ p := by nlinarith
  have eq : 2*p-1=p^3 := by linear_combination (1-p)*gold
  cases d <;> cases a <;> simp only [score,clock,cross,direct,Bool.false_eq_true,if_true,if_false]
  · exact le_of_eq (by linear_combination -(s*p^4)*eq)
  · have l : p^3 ≤ p^2 := by nlinarith [mul_le_mul_of_nonneg_left h hp.le]
    have k : p^4 ≤ p^3 := by nlinarith [mul_le_mul_of_nonneg_left l hp.le]
    nlinarith only [mul_le_mul_of_nonneg_left (show p^4 ≤ 1-2*p^3 by nlinarith)
      (show 0 ≤ s*p^3 by positivity)]
  · have h1 : p^3 ≤ 1 := by nlinarith [mul_le_mul_of_nonneg_left h hp.le]
    nlinarith only [mul_le_mul_of_nonneg_left h1 (show 0 ≤ s*p^4 by positivity)]
  · have e : 1-2*p^2=p^3 := by linarith
    have h1 : p^4 ≤ p^3 := by nlinarith [mul_le_mul_of_nonneg_left lo.le (pow_pos hp 3).le]
    nlinarith only [mul_le_mul_of_nonneg_left (h1.trans_eq e.symm) (show 0 ≤ s*p^3 by positivity)]

theorem read (p s : ℝ) (hp : 0 < p) (gold : p+p^2=1) (hs : 0 < s)
    (d a : Bool) : decide (0 < score (clock p s d a)) = a := by
  have strict : 0 < s*p^7 := by positivity
  have h := margin p s hp gold hs d a
  cases a
  · apply decide_eq_false
    simp only [Bool.false_eq_true,if_false] at h
    linarith
  · apply decide_eq_true
    simpa using strict.trans_le h

/-- Coherent alternative, if mixing the three old ports is allowed.
The second output of Gᵀ on the two last rows is the k-component. One
application of G then resolves a with an explicit refusal outcome. -/
def v (s p : ℝ) (a : Bool) : ℝ := if a then p else s
def k (s p : ℝ) (a : Bool) : ℝ := if a then s else -p

theorem inverse (s p : ℝ) (unit : s^2+p^2=1) (d a : Bool) :
    let first := k s p d * v s p a
    let x := (if d then 0 else k s p a)
    let y := (if d then k s p a else 0)
    let second := -p*x + s*y
    (s*first-p*second, p*first+s*second) =
      if a then (0,k s p d) else (k s p d,0) := by
  cases d <;> cases a <;> simp [k,v] <;> constructor <;>
    ring_nf
  · linear_combination -p*unit
  · linear_combination -p*unit
  · linear_combination s*unit
  · linear_combination s*unit

end Times

namespace Block
variable {I : Type} {q : I → Reading} (d : Block q)

/-- For each old question choose an opposite input and a diagonal one
at the very same price. A spare occupied r digit balances the swap. -/
def twins := ∀ j i, ∀ hi : i ∉ (q j).last, ∀ s m, ∃ x y h,
    d.fresh x = !d.old ∧ d.fresh y = d.old ∧ d.port.w x = d.port.w y ∧
    d.hit x = ⟨j,i,s,m,h,true,true,fun _ => hi⟩

def separates (p : ∀ j, Order (q j)) :=
  ∀ x y, d.port.output x = d.port.output y → d.current p x = d.current p y

theorem priced (same : d.twins) (p : ∀ j, Order (q j)) :
    d.separates p ↔ ∀ j, (p j).good := by
  constructor
  · intro sep j i hi s m
    obtain ⟨x,y,h,c,e,t,v⟩ := same j i hi s m
    have z := sep x y (by rw [Port.output,Port.output,t])
    rw [current,current,e,c,v,Hit.route,Hit.route] at z
    by_contra ne
    cases b : d.old <;> simp [pass_pair,Ne.symm ne,b] at z
  · intro h x y _
    rw [d.fixed p h,d.fixed p h]

/-- Actual application of the M1 contract. The records must be obtainable
from the old output without the new word. Their exact encoding is free. -/
theorem from_verification (same : d.twins) (p : ∀ j, Order (q j))
    (P : VerificationProtocol) (M : VerificationContract P)
    (state : Bool → P.State) (two : Function.Injective state)
    (only : ∀ x y, d.port.output x = d.port.output y →
      P.record (state (d.current p x)) = P.record (state (d.current p y))) :
    Nonempty (Mark d.port (d.current p)) := by
  rw [d.on_record p, ← d.priced same p]
  exact fun x y e => two (record_injective M (only x y e))

end Block
end
end D0.Independent
