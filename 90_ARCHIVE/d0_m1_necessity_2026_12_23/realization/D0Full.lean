import D0Schedule

/-! Use the full norm of the actual pullback before eliminating any fields.
The sparse witness needs only a lower bound on a positive-volume test.
The price estimate includes the inverse lift in both directions. -/
namespace D0.Response.Schedule
open D0.GRFinish Filter Topology
noncomputable section
variable {F : Family} {s : Mask} (P : Schedule F s)

def sizeAt (F : Family) (t : F.Tape) (k : ℕ) :=
  (1 + ‖(F.stage t k).lift‖) * ‖(F.stage t k).pull‖

/-- An upper bound for any input, not just issued tapes. -/
def Control := ∀ t, ∃ (C : ℝ) (e : ℕ → ℝ), Tendsto e atTop (𝓝 0) ∧
  ∀ᶠ k in atTop, ∀ r, P.within t k r → sizeAt F t k ≤ C*r + e k

/-- Quantitative estimate for a small link perturbation. On the selected
levels a smooth test gives a positive lower bound; on other levels only the
original bound is required. This does not require a changed limiting field. -/
def Links := ∀ d : ℝ, 0 < d → ∃ (a : ℝ) (t : F.Tape) (c : ℝ),
  0 < a ∧ a ≤ d ∧ 0 < c ∧
  (∀ k, P.within t k (if a ≤ P.band k then a else P.base k)) ∧
  ∀ᶠ k in atTop, a ≤ P.band k → c ≤ sizeAt F t k

theorem small_from_count (u : P.Control) (go : Tendsto P.band atTop (𝓝 0))
    (t : F.Tape) (ok : (route F s).tests t Reading.bound) :
    F.small t (fun k => (F.stage t k).pull) := by
  have issued : (route F s).issued t := by
    intro k a i side
    exact (wired _ s).realize (wire_ok _ s) (ok k a i side)
  obtain ⟨C,e,zero,upper⟩ := u t
  have z : Tendsto (fun k => C*P.band k + e k) atTop (𝓝 0) := by
    simpa using (go.const_mul C).add zero
  have goal : Tendsto (sizeAt F t) atTop (𝓝 0) := by
    apply tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds z
    · exact Eventually.of_forall fun k => by unfold sizeAt; positivity
    filter_upwards [upper] with k hk
    exact hk _ ((P.issued_iff t).mp issued k)
  exact goal

/-- A source limit is used only for the analytic tests.
`count` is derived here for the changed contact. -/
theorem limits_from_count (u : P.Control) (go : Tendsto P.band atTop (𝓝 0))
    (waves : P.Waves) (r : P.Recovery)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (equations : ∀ t x, F.tends t x →
        Tendsto (fun k => ‖(F.stage t k).source‖) atTop (𝓝 0) → F.solves x) :
    (route F s).Limits where
  inhabited := curved
  offShell := by
    obtain ⟨t,x,tx,w,_⟩ := waves 1 one_pos
    exact ⟨t,x,tx,w⟩
  count := P.small_from_count u go
  forward := equations
  backward x ok := by
    obtain ⟨t,can,tx,held⟩ := P.recover r x ok
    exact ⟨t,can,tx,fun k a i side => (wired _ s).bound (held k a i side)⟩

theorem failure (moves : P.Links) (fail : ¬ Tendsto P.band atTop (𝓝 0)) (w : F.Work) :
    ∃ t, (route F s).issued t ∧ ¬ F.stationary t := by
  simp only [Metric.tendsto_nhds, Real.dist_eq, sub_zero, eventually_atTop] at fail
  push Not at fail
  obtain ⟨d,pos,late⟩ := fail
  obtain ⟨a,t,c,_,small,cp,issued,lower⟩ := moves d pos
  refine ⟨t, (P.issued_iff t).mpr fun k => ?_,?_⟩
  · by_cases wide : a ≤ P.band k
    · exact P.relax t k wide (by simpa only [if_pos wide] using issued k)
    · exact P.relax t k (P.extends_base t k) (by simpa only [if_neg wide] using issued k)
  · intro stationary
    have goes : Tendsto (sizeAt F t) atTop (𝓝 0) := (F.transfer w t).mp stationary
    obtain ⟨N,both⟩ := eventually_atTop.1 (lower.and (goes.eventually (gt_mem_nhds cp)))
    obtain ⟨k,ge,witness⟩ := late N
    have h := both k ge
    rw [abs_of_pos ((P.pos k).trans_le (P.extends_base t k))] at witness
    exact not_lt_of_ge (h.1 (small.trans witness)) h.2

/-- Exact point of application in GRFinish.sameFamily. The reverse
implication uses actual paid work and a lower bound, not mere failure of
an upper estimate. -/
theorem conclusion_iff (u : P.Control) (moves : P.Links) (w : F.Work)
    (waves : P.Waves) (r : P.Recovery)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (equations : ∀ t x, F.tends t x →
        Tendsto (fun k => ‖(F.stage t k).source‖) atTop (𝓝 0) → F.solves x) :
    (route F s).Conclusion ↔ Tendsto P.band atTop (𝓝 0) := by
  constructor
  · intro ok
    by_contra fail
    obtain ⟨t,issued,wrong⟩ := P.failure moves fail w
    exact wrong (ok.2.1 t issued)
  · intro go
    exact (route F s).sameFamily (P.limits_from_count u go waves r curved equations)
      (admission F s) (same_work F s w)

end
end D0.Response.Schedule
