import FourUses
import ShiftOrder

/-! A measured gap on one occupied input bounds the loss of the
old question. The forward implication needs only one such input
per tested rank, version and message. -/
namespace D0.Independent.Echo.Single.Trial
open D0.GRFinish D0GRExecution Finset
noncomputable section
local instance realView (H : Type) [NormedAddCommGroup H] [InnerProductSpace ℂ H] :
    InnerProductSpace ℝ H := InnerProductSpace.rclikeToReal ℂ H
variable {I : Type} {q : I → Reading} (b : Trial q) (g : Gate)

theorem from_order (x : b.X) (y : b.H)
    (transport : b.step x false y = b.step x true (b.start x))
    (test : reads (b.step x true) (b.step x false) (b.start x) y) :
    b.distinct g x := by
  have pos := sq_pos_of_pos g.pos
  have hole : g.b^2 < 1 := by linarith only [g.one,g.ordered,pos]
  rw [distinct,single _ _ _ _ pos hole (by simp [start,b.unitSeed])]
  exact forced _ _ _ _ transport test

def gap (x : b.X) := reverse (b.step x true) (b.step x false) (g.b^2)
  (b.start x) (b.step x true (b.start x))

theorem visible (x : b.X) : b.gap g x ≤ g.b^2 * ‖b.out x true - b.out x false‖^2 := by
  have unit : ‖b.start x‖ = 1 := by simp [start,b.unitSeed]
  simp only [out,← map_sub,LinearIsometry.norm_map,gap]
  exact (scale _ _ _ _ unit).2

theorem positive (x : b.X) (seen : b.distinct g x) : 0 < b.gap g x := by
  have pos := sq_pos_of_pos g.pos
  have rest : 0 < 1 - g.b^2 := by linarith only [g.one,g.ordered,pos]
  have unit : ‖b.start x‖ = 1 := by simp [start,b.unitSeed]
  rw [distinct,single _ _ _ _ pos (by linarith only [rest]) unit] at seen
  exact lt_of_lt_of_le (mul_pos (mul_pos pos rest)
    (sq_pos_of_ne_zero (norm_ne_zero_iff.mpr (sub_ne_zero.mpr seen))))
    (scale _ _ _ _ unit).1

variable (p : ∀ j, Order (q j))

theorem at_issue (x : b.X) (ref : b.base x = b.receipt)
    (changed : first (b.hit x) ≠ last (b.hit x) p) :
    g.a^2 * b.w x^2 * b.gap g x ≤ b.error g p := by
  have d : ‖b.receipt-b.vector p x‖ = ‖b.out x true-b.out x false‖ := by
    rw [← ref,base,vector]
    cases hh : first (b.hit x) <;> cases kk : last (b.hit x) p <;>
      first | rfl | exact norm_sub_rev _ _ | simp [hh,kk] at changed
  have e := one g b.w b.receipt (b.vector p) b.unit b.given (fun i => b.clean i _) x
  rw [d] at e
  refine le_trans (mul_le_mul_of_nonneg_left (b.visible g x)
    (show 0 ≤ g.a^2 * b.w x^2 by positivity)) ?_
  unfold error
  convert e using 1
  ring

theorem error_floor (x : b.X) (ref : b.base x = b.receipt) (see : b.distinct g x)
    (changed : first (b.hit x) ≠ last (b.hit x) p) :
    0 < b.error g p :=
  lt_of_lt_of_le (mul_pos (mul_pos (lt_of_lt_of_le (sq_pos_of_pos g.pos) g.ordered)
    (sq_pos_of_ne_zero (b.live x))) (b.positive g x see)) (b.at_issue g p x ref changed)

end
end D0.Independent.Echo.Single.Trial
