import HistoryFlow

/-! Allow coherent histories with the same final name. Charge on an
edge is now the joint mass on a coupling. A deterministic inverse is
not obtained unless a still available distinction separates paths. -/
namespace D0.Independent.Paths
open Finset
noncomputable section
open scoped Classical
variable {H V E B : Type} [Fintype H] {p : Flow H}

namespace Paid
variable (c : Paid p V E B)

def dual :=
  (2*p.log (p.m c.pair) - p.log (p.m c.output)) -
  (2*p.log (p.m c.past) - p.log (p.m c.input)) - p.log c.power

theorem reform : c.dual = -2*p.log (c.memory p) - 2*p.log c.bill -
    p.log c.debt - p.log c.due := by
  have f := c.identity
  have y : p.log c.forget = p.log (p.m c.edge) - p.log (p.m c.output) :=
    p.subtract (p.pos _) (p.pos _)
  have x : p.log (c.memory p) =
      p.log (p.m c.past) + p.log (p.m c.edge) -
      p.log (p.m c.input) - p.log (p.m c.pair) := by
    unfold Step.memory
    have l := p.pos c.past
    have r := p.pos c.edge
    have k := p.pos c.input
    have t (w) := mul_pos (l w) (r w)
    rw [p.subtract (fun w => div_pos (t w) (k w)) (p.pos c.pair),
      p.subtract t k,p.add l r]
  unfold loss back at f
  unfold dual
  linarith only [f,x,y]

theorem cost : 0 ≤ c.dual := by
  rw [c.reform]
  linarith only [p.nonpos c.paid,p.nonpos c.paidIn,
    p.nonpos c.paidOut,p.nonpos c.paidPast]

structure Coupled : Prop where
  price : ∀ w, c.r (c.edge w) = p.m c.edge w
  first : ∀ w, c.s (c.input w) = p.m c.input w
  last : ∀ w, c.u (c.output w) = p.m c.output w
  past : ∀ w, c.memory p w = 1

theorem coupled (h : c.dual ≤ 0) : c.Coupled := by
  rw [c.reform] at h
  have a := p.nonpos c.paid
  have b := p.nonpos c.paidIn
  have d := p.nonpos c.paidOut
  have e := p.nonpos c.paidPast
  constructor
  · exact fun w => (div_eq_one_iff_eq (p.pos c.edge w).ne').mp
      (p.one c.paid (by linarith only [h,b,d,e]) w)
  · exact fun w => ((div_eq_one_iff_eq (c.left w).ne').mp
      (p.one c.paidIn (by linarith only [h,a,d,e]) w)).symm
  · exact fun w => ((div_eq_one_iff_eq (c.right w).ne').mp
      (p.one c.paidOut (by linarith only [h,a,b,e]) w)).symm
  exact p.one c.paidPast (by linarith only [h,a,b,d])

theorem sharp (h : c.Coupled) (w : H) :
    c.power w = (p.m c.edge w)^2/(p.m c.input w * p.m c.output w) := by
  rw [power,h.price,h.first,h.last]

end Paid
end
end D0.Independent.Paths
