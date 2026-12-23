import LogFlow

/-! A paid step can have several outgoing and several incoming
records. Charge the full transition, credit its two endpoint names.
The input or target may have forgotten earlier distinctions. -/
namespace D0.Independent.Paths
open Finset
noncomputable section
open scoped Classical
variable {H V E B : Type} [Fintype H]

structure Paid (p : Flow H) (V E B : Type) extends Step H V E B where
  r : E → ℝ
  s : V → ℝ
  u : V → ℝ
  gross : ∀ w, 0 < r (edge w)
  code : ∑ e ∈ names edge, r e ≤ 1
  start : ∀ w, p.m toStep.input w ≤ s (toStep.input w)
  finish : ∀ w, p.m toStep.output w ≤ u (toStep.output w)

namespace Paid
variable {p : Flow H} (c : Paid p V E B)

def power (w : H) := c.r (c.edge w)^2 / (c.s (c.input w) * c.u (c.output w))

theorem left (w : H) : 0 < c.s (c.input w) := (p.pos _ _).trans_le (c.start w)
theorem right (w : H) : 0 < c.u (c.output w) := (p.pos _ _).trans_le (c.finish w)
theorem pos (w : H) : 0 < c.power w :=
  div_pos (pow_pos (c.gross w) _) (mul_pos (c.left w) (c.right w))

def bill (w : H) := c.r (c.edge w)/p.m c.edge w
def debt (w : H) := p.m c.input w / c.s (c.input w)
def due (w : H) := p.m c.output w / c.u (c.output w)
def forget (w : H) := p.m c.edge w / p.m c.output w

theorem paid : p.Fits c.bill := p.budget _ _ c.gross c.code
theorem paidIn : p.Fits c.debt :=
  p.small (fun w => div_pos (p.pos _ _) (c.left w)) (fun w => (div_le_one (c.left w)).mpr (c.start w))
theorem paidOut : p.Fits c.due :=
  p.small (fun w => div_pos (p.pos _ _) (c.right w)) (fun w => (div_le_one (c.right w)).mpr (c.finish w))
theorem paidPast : p.Fits (c.memory p) := ⟨c.live p,c.spends p⟩
theorem paidBack : p.Fits c.forget :=
  p.small (fun _ => div_pos (p.pos _ _) (p.pos _ _)) (fun w => (div_le_one (p.pos _ _)).mpr (c.out p w))

theorem split (w : H) :
    p.m c.past w / p.m c.pair w * c.power w =
      c.memory p w * c.bill w * c.bill w * c.debt w * c.due w * c.forget w := by
  unfold Step.memory power bill debt due forget
  have a := (p.pos c.input w).ne'
  have b := (p.pos c.output w).ne'
  have e := (p.pos c.edge w).ne'
  field_simp

/-- The last term in the exact identity is the conditional entropy
of the transition given its target. -/
def loss := p.log (p.m c.pair) - p.log (p.m c.past) - p.log c.power

def back := -p.log c.forget

theorem identity : c.loss =
    -(p.log (c.memory p)) - 2*p.log c.bill - p.log c.debt - p.log c.due + c.back := by
  have eq := congrArg p.log (funext c.split)
  rw [p.add (fun _ => div_pos (p.pos _ _) (p.pos _ _)) c.pos,
    p.subtract (p.pos _) (p.pos _)] at eq
  have h := c.paidPast.positive
  have i := c.paid.positive
  have j := c.paidIn.positive
  have k := c.paidOut.positive
  have x (w) := mul_pos (h w) (i w)
  have y (w) := mul_pos (x w) (i w)
  have z (w) := mul_pos (y w) (j w)
  rw [p.add (fun w => mul_pos (z w) (k w)) c.paidBack.positive,
    p.add z k,p.add y j,p.add x i,p.add h i] at eq
  unfold loss back
  linarith only [eq]

theorem irreversible : 0 ≤ c.back := neg_nonneg.mpr (p.nonpos c.paidBack)

theorem lower : c.back ≤ c.loss := by
  rw [c.identity]
  linarith only [p.nonpos c.paid,p.nonpos c.paidIn,p.nonpos c.paidOut,p.nonpos c.paidPast]

theorem nonneg : 0 ≤ c.loss := c.irreversible.trans c.lower

structure Calibrated : Prop where
  price : ∀ w, c.r (c.edge w) = p.m c.edge w
  first : ∀ w, c.s (c.input w) = p.m c.input w
  last : ∀ w, c.u (c.output w) = p.m c.output w
  reverse : ∀ w, p.m c.edge w = p.m c.output w
  past : ∀ w, c.memory p w = 1

theorem minimal (h : c.loss ≤ 0) : c.Calibrated := by
  rw [c.identity,back] at h
  have a := p.nonpos c.paid
  have b := p.nonpos c.paidIn
  have d := p.nonpos c.paidOut
  have e := p.nonpos c.paidPast
  have g := p.nonpos c.paidBack
  constructor
  · exact fun w => (div_eq_one_iff_eq (p.pos c.edge w).ne').mp
      (p.one c.paid (by linarith only [h,b,d,e,g]) w)
  · exact fun w => ((div_eq_one_iff_eq (c.left w).ne').mp
      (p.one c.paidIn (by linarith only [h,a,d,e,g]) w)).symm
  · exact fun w => ((div_eq_one_iff_eq (c.right w).ne').mp
      (p.one c.paidOut (by linarith only [h,a,b,e,g]) w)).symm
  · exact fun w => (div_eq_one_iff_eq (p.pos c.output w).ne').mp
      (p.one c.paidBack (by linarith only [h,a,b,d,e]) w)
  exact p.one c.paidPast (by linarith only [h,a,b,d,g])

theorem determined (h : c.Calibrated) {v w : H} (same : c.output v = c.output w) :
    c.edge v = c.edge w ∧ c.input v = c.input w := by
  have e := c.unique p h.reverse same
  exact ⟨e,congrArg c.source e⟩

theorem actual (h : c.Calibrated) (w : H) :
    c.power w = p.m c.output w / p.m c.input w := by
  rw [power,h.price,h.first,h.last,h.reverse]
  field_simp [(p.pos c.output w).ne']

end Paid
end
end D0.Independent.Paths
