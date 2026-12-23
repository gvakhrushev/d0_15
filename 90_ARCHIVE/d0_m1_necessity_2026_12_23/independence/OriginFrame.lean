import SignedOrigin

/-! Independent preparation at either of the two implementations.  No
inference from the verification kernel to the availability of that
replacement is used. The old table of ranks is set before the test. -/
namespace D0.Independent.Echo.Frame
open Finset D0.GRFinish
noncomputable section

variable {X : Type} [Fintype X] (g : Gate) (d : X → Bool) (w : X → ℝ)

theorem price (unit : ∑ x, w x^2 = 1) (r : Reference)
    (m : Read (input g d w r)) :
    4*g.a^2*g.b^2*(Instrument.mass d w)^2*r.visibility^2 ≤ m.loss*(2-m.loss) := by
  have h := m.limit (diag g d w unit r _ _) (diag g d w unit r _ _)
  rw [cross g d w unit] at h
  exact le_trans (le_of_eq (by ring)) h

theorem needed (unit : ∑ x, w x^2 = 1) (live : ∀ x, w x ≠ 0)
    (r : Reference) (m : Read (input g d w r)) (ok : m.loss = 0) :
    ∀ x, d x ≠ true := by
  have c := m.rigid ok
  rw [cross g d w unit] at c
  have e := (mul_eq_zero.mp c).resolve_right r.seen
  have a : g.a ≠ 0 := by
    rintro eq
    have k := g.ordered
    rw [eq] at k
    nlinarith only [k,sq_pos_of_pos g.pos]
  exact (mass_zero d w live).mp
    ((mul_eq_zero.mp e).resolve_left (mul_ne_zero (mul_ne_zero (by norm_num) a) g.pos.ne'))

/-- Keep the two output origins, with all calibration registers
absent. On the span of the actual inputs the ordinary old projection
in PublicOrigin.lean implements this isometry. -/
def direct (unit : ∑ x, w x^2 = 1) (off : ∀ x, d x ≠ true) :
    Read (input g d w empty) where
  E := ℝ
  out _ j k := if j = k then 1 else 0
  gram s j t k := by
    have same : rolled d w s = rolled d w t := by
      funext x
      simp [rolled,sign,off]
    rw [split,normal g d w unit s t j k same]
    have h : common (empty.state s) (empty.state t) = 1 := by simp [common,empty]
    rw [h,mul_one]
    cases j <;> cases k <;> simp

theorem satisfied (unit : ∑ x, w x^2 = 1) (off : ∀ x, d x ≠ true) :
    ∀ s j, (direct g d w unit off).out s j (!j) = 0 := by
  intro s j
  cases j <;> rfl

def possible := ∃ r : Reference, ∃ m : Read (input g d w r), m.loss = 0

theorem iff_none (unit : ∑ x, w x^2 = 1) (live : ∀ x, w x ≠ 0) :
    possible g d w ↔ ∀ x, d x ≠ true := by
  constructor
  · rintro ⟨r,m,ok⟩
    exact needed g d w unit live r m ok
  intro off
  refine ⟨empty,direct g d w unit off,?_⟩
  simp [Read.loss,direct]
  exact (norm_zero (E := ℝ))

end
end D0.Independent.Echo.Frame

namespace D0.Independent.Echo
open D0.GRFinish
noncomputable section

namespace Issue
variable {I : Type} {q : I → Reading} (b : Issue q) (d : Contact) (s : Gate)

def acceptsBoth := ∃ p, Frame.possible s (b.toRun.flags d p) b.w

theorem accepts_iff (p : ∀ j, Order (q j)) :
    Frame.possible s (b.toRun.flags d p) b.w ↔ ∀ j, (p j).good :=
  (Frame.iff_none _ _ _ b.unit b.live).trans (b.toRun.changes d p)

theorem same_orders : b.acceptsBoth d s ↔ b.can d s := by
  simp only [acceptsBoth,can,b.accepts_iff d s,b.toRun.together d _ s _ b.unit b.live]

end Issue

namespace Use
variable (F : Family) (d : Contact) (s : Gate) (u : Application F)

theorem replacements (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∀ n, (u t n).acceptsBoth d s)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (u t n).acceptsBoth d s) → F.issued t) :
    F.Conclusion := by
  apply F.sameFamily limits _ work
  constructor
  · intro t ok
    exact (test F d s u t).mp fun n => ((u t n).same_orders d s).mp (take t ok n)
  · intro t lift ready
    exact issue t lift fun n => ((u t n).same_orders d s).mpr ((test F d s u t).mpr ready n)

theorem replacement_image (limits : F.Limits) (work : F.Work) (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ ∀ n, (u t n).acceptsBoth d s := by
  simp only [Issue.same_orders]
  exact image F d s u limits work x

end Use
end
end D0.Independent.Echo
