import Ledger

/-! Read a single retained distinction on one complete register at a
time. The forward implication does not need the lower scale or freedom.
Analytic convergence and the physical two directions are separate. -/
namespace D0.Independent
open D0.GRFinish Filter Topology
noncomputable section

variable {F : Family} {d : Ledger F}

structure Registers (d : Ledger F) where
  a : ∀ t n, Volume (d.p t n).I (d.p t n).x
  tests : ∀ t n, (d.p t n).tests
  lift : ∀ t, ∃ B : ℝ, ∀ n, 1 + ‖(F.stage t n).lift‖ ≤ B
  upper : ∀ t, ∃ C : ℝ, ∀ n i, (d.p t n).scale (a t n) i ≤ C

namespace Registers
variable (r : Registers d)

/-- The physical and analytic properties needed only to infer existence
of verifiable comparisons from paid stationarity, not conversely. -/
def separate (t : F.Tape) :=
  (∀ n, (d.p t n).free) ∧
  ∃ c : ℝ, 0 < c ∧ ∀ n i, c ≤ (d.p t n).scale (r.a t n) i

def repeatable (t : F.Tape) := Volume.robust (r.a t)

theorem force (t : F.Tape) (h : r.repeatable t) : F.stationary t := by
  obtain ⟨C,k⟩ := r.upper t
  obtain ⟨B,b⟩ := r.lift t
  have g := ((d.past t).add ((Volume.small _ h).const_mul C)).const_mul B
  simp only [mul_zero,add_zero] at g
  refine squeeze_zero (fun n => by positivity) (fun n => ?_) g
  have e := ((d.p t n).up (r.tests t n)).trans
    (add_le_add le_rfl ((d.p t n).upper _ (k n)))
  exact mul_le_mul (b n) e (norm_nonneg _) ((by positivity :
    0 ≤ 1 + ‖(F.stage t n).lift‖).trans (b n))

theorem restore (t : F.Tape) (ok : r.separate t) (h : F.stationary t) :
    r.repeatable t := by
  obtain ⟨free,c,pos,k⟩ := ok
  have small : Tendsto (fun n => ‖(F.stage t n).normalized‖) atTop (𝓝 0) :=
    squeeze_zero (fun _ => norm_nonneg _) (fun n => le_mul_of_one_le_left
      (norm_nonneg _) (le_add_of_nonneg_right (norm_nonneg _))) h
  have g := (((small.add (d.past t)).const_mul 2).div_const c)
  simp only [add_zero,mul_zero,zero_div] at g
  apply (Volume.threshold _).mpr
  refine squeeze_zero (fun n => by unfold Volume.load; positivity) (fun n => ?_) g
  exact (le_div_iff₀' pos).mpr (((d.p t n).lower _ (k n)).trans ((d.p t n).down (free n)))

theorem test (t : F.Tape) (ok : r.separate t) :
    r.repeatable t ↔ F.small t (fun n => (F.stage t n).pull) :=
  (Iff.intro (r.force t) (r.restore t ok)).trans (F.transfer d.work t)

variable
  (reduce : ∀ t x, F.tends t x →
    Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
  (lift : ∀ x, F.solves x →
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.separate t ∧
      F.small t (fun n => (F.stage t n).pull))

include reduce lift in
theorem image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.repeatable t := by
  constructor
  · intro sol
    obtain ⟨t,_,v,sep,s⟩ := lift x sol
    exact ⟨t,v,(r.test t sep).mpr s⟩
  rintro ⟨t,v,u⟩
  exact reduce t x v (F.recoverSource d.work t (r.force t u))

include reduce lift in
theorem physical
    (need : ∀ t, F.issued t → r.repeatable t)
    (allow : ∀ t, F.liftCandidate t → r.repeatable t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x) : F.Conclusion := by
  have stat (t) (h : F.issued t) := r.force t (need t h)
  have build (x) (h : F.solves x) : ∃ t, F.issued t ∧ F.tends t x := by
    obtain ⟨t,c,v,sep,s⟩ := lift x h
    exact ⟨t,allow t c ((r.test t sep).mpr s),v⟩
  refine ⟨d.work.positive,stat,?_,?_,fun x => ⟨?_,?_⟩⟩
  · obtain ⟨t,x,v,k⟩ := wrong
    exact ⟨t,x,v,k,fun h => k (reduce t x v (F.recoverSource d.work t h))⟩
  · obtain ⟨x,b,h⟩ := curved
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,x,i,v,b,h⟩
  · intro h
    obtain ⟨t,i,v⟩ := build x h
    exact ⟨t,i,v,stat t i⟩
  · rintro ⟨t,_,v,h⟩
    exact reduce t x v (F.recoverSource d.work t h)

end Registers
end
end D0.Independent
