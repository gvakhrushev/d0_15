import SwitchSign

/-! No copy of the history is read between passes. The receiver may
interact arbitrarily with a reference prepared before the experiment.
Only the Gram identities on the four actual inputs are needed. -/
namespace D0.Independent.Echo.Frame
open Finset
open scoped RealInnerProductSpace
noncomputable section

variable {X : Type} [Fintype X]

def rolled (d : X → Bool) (w : X → ℝ) (s : Bool) (x : X) :=
  sign s (d x) * w x

def beginAt (g : Gate) (d : X → Bool) (w : X → ℝ) (s j : Bool) :=
  if j then basis (-g.b) g.a (rolled d w s) else basis g.a g.b (rolled d w s)

def input (g : Gate) (d : X → Bool) (w : X → ℝ) (r : Reference) (s j : Bool)
    (i : Option X × r.I) := beginAt g d w s j i.1 * r.state s i.2

theorem split (g : Gate) (d : X → Bool) (w : X → ℝ) (r : Reference) (s j t k : Bool) :
    common (input g d w r s j) (input g d w r t k) =
      common (beginAt g d w s j) (beginAt g d w t k) * common (r.state s) (r.state t) := by
  unfold common
  rw [Fintype.sum_prod_type,sum_mul]
  refine sum_congr rfl fun i _ => ?_
  rw [mul_sum]
  refine sum_congr rfl fun j _ => ?_
  unfold input
  ring

omit [Fintype X] in
theorem square (d : X → Bool) (w : X → ℝ) (s : Bool) (x : X) :
    rolled d w s x * rolled d w s x = w x^2 := by
  rw [rolled,channel,pow_two]

theorem inner_basis (a b c e : ℝ) (z w : X → ℝ) :
    common (basis a b z) (basis c e w) = a*c + b*e*common z w := by
  simp only [common,Fintype.sum_option,basis,mul_sum]
  exact congrArg (_ + ·) (sum_congr rfl fun _ _ => mul_mul_mul_comm _ _ _ _)

variable (g : Gate) (d : X → Bool) (w : X → ℝ)

theorem normal (unit : ∑ x, w x^2 = 1) (s t j k : Bool) (same : rolled d w s = rolled d w t) :
    common (beginAt g d w s j) (beginAt g d w t k) = if j = k then 1 else 0 := by
  have z : common (rolled d w s) (rolled d w t) = 1 := by
    rw [same,common]
    simp only [square,unit]
  cases j <;> cases k <;> simp [beginAt,inner_basis,z] <;> nlinarith only [g.one]

theorem difference (unit : ∑ x, w x^2 = 1) :
    common (rolled d w false) (rolled d w true) = 1-2*Instrument.mass d w := by
  unfold common Instrument.mass
  rw [← unit,mul_sum,← sum_sub_distrib]
  refine sum_congr rfl fun x _ => ?_
  cases h : d x <;> simp [rolled,h,sign] <;> ring

theorem cross (unit : ∑ x, w x^2 = 1) (r : Reference) :
    common (input g d w r false false) (input g d w r true true) =
      -2*g.a*g.b*Instrument.mass d w*r.visibility := by
  rw [split]
  simp only [beginAt,Bool.false_eq_true,↓reduceIte,inner_basis,difference d w unit,
    Reference.visibility]
  ring

theorem diag (unit : ∑ x, w x^2 = 1) (r : Reference) (s j : Bool) :
    common (input g d w r s j) (input g d w r s j) = 1 := by
  rw [split,normal g d w unit _ _ _ _ rfl,if_pos rfl,one_mul]
  simp only [common,← pow_two,r.unit]

theorem mass_zero (live : ∀ x, w x ≠ 0) :
    Instrument.mass d w = 0 ↔ ∀ x, d x ≠ true := by
  constructor
  · intro z x hit
    have h := single_le_sum (s := univ) (f := fun i => if d i then w i^2 else 0)
      (fun i _ => by dsimp only; split <;> positivity) (mem_univ x)
    dsimp only at h
    rw [if_pos hit] at h
    exact (sq_pos_of_ne_zero (live x)).not_ge (h.trans_eq z)
  · intro off
    simp [Instrument.mass,off]

/-- Any single receiver (including unobserved apparatus, coherent
quantum side information, and refusals assigned to an answer).
The first two Booleans are inputs, the last is an output. -/
structure Read {Z : Type} [Fintype Z] (v : Bool → Bool → Z → ℝ) where
  E : Type
  [n : NormedAddCommGroup E]
  [i : InnerProductSpace ℝ E]
  out : Bool → Bool → Bool → E
  gram : ∀ s j t k, ⟪out s j false,out t k false⟫ + ⟪out s j true,out t k true⟫ =
    common (v s j) (v t k)

attribute [instance] Read.n Read.i

namespace Read
variable {Z : Type} [Fintype Z] {v : Bool → Bool → Z → ℝ} (r : Read v)

def loss := ‖r.out false false true‖^2 + ‖r.out true true false‖^2

theorem limit (a : common (v false false) (v false false) = 1)
    (b : common (v true true) (v true true) = 1) :
    common (v false false) (v true true)^2 ≤ r.loss*(2-r.loss) := by
  rw [← r.gram] at a b ⊢
  simp only [real_inner_self_eq_norm_sq] at a b
  have cross := TwoRows.estimate (r.out true true false) (r.out false false true)
    (r.out false false false) (-r.out true true true)
  rw [real_inner_comm (r.out false false false),inner_neg_right,sub_neg_eq_add,norm_neg] at cross
  apply cross.trans
  have e : ‖r.out false false false‖^2 + ‖r.out true true true‖^2 = 2-r.loss := by
    unfold loss
    linarith only [a,b]
  rw [e,add_comm]
  exact le_rfl

theorem rigid (sure : r.loss = 0) : common (v false false) (v true true) = 0 := by
  have a : r.out false false true = 0 :=
    norm_eq_zero.mp (sq_eq_zero_iff.mp (by unfold loss at sure; nlinarith))
  have b : r.out true true false = 0 :=
    norm_eq_zero.mp (sq_eq_zero_iff.mp (by unfold loss at sure; nlinarith))
  rw [← r.gram,a,b,inner_zero_right,inner_zero_left,zero_add]

end Read
end
end D0.Independent.Echo.Frame
