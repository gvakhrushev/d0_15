import D0PhiMemory

/-!
Transport the conditional result back to the very same Family, leaving
its issued predicate, original one-step questions, paid covector, all signs
and gain unchanged. No issuance of every compound comparison is assumed.
The physical claim linking an actual issued history to the response
test is explicit. No implication from M1 is built into this bridge.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

variable {F : Family} {V A : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

/-- Each of the last two tests is sufficient, and neither is needed
if the unconditioned mass of refusals is directly measured. -/
theorem signal_or_history (t : F.Tape)
    (visible : (∃ u : Pulses s t, Tendsto (fun k => signalRatio (u k)) atTop (𝓝 0)) ∨
      (∃ θ, 0 < θ ∧ persists (refused s t) θ)) :
    Tendsto (refused s t) atTop (𝓝 0) := by
  rcases visible with ⟨u,h⟩|⟨θ,pos,h⟩
  · exact relative_limit s t u h
  · exact (progress_sum (fun k => (refusal_unit s t k).1) pos h).tendsto_atTop_zero

/-- Readings for the old single probe. This step uses none of the
compound reports. -/
theorem old_samples (pos : 0 < V) (t : F.Tape)
    (bound : ∀ k i, unitBill a t k i ≤ V) : F.available t := by
  intro k c i sign
  let u : Index F t k := (c,i,sign)
  apply (score_iff V pos 0 _ ((a.panels t k).places u)).mpr
  rw [← magnitude (a.panels t k) u]
  simpa only [width,Nat.cast_zero,zero_add,one_mul] using bound k u

/-- SameFamily supplies the conditional compound family and its
geometric and work data. For issuance we use the exact converse
criterion on the original tapes. It has no implication going
from a solution directly to its issuance. -/
theorem unchanged_family (chart : ChartData F) (sep : separates l)
    (v : 0 < V) (nonneg : 0 ≤ A)
    (mesh : ∀ k, 2^(J+k) * (3 * A * standardMesh J k) ≤ V)
    (samples : ∀ x, (∀ i u, chart.E x i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      ∀ k i, unitBill a t k i ≤ A * standardMesh J k)
    (allowed : ∀ t, F.liftCandidate t → F.available t → (compared s).issued t → F.issued t)
    (raw : ∀ t, F.issued t → Tendsto (refused s t) atTop (𝓝 0)) :
    F.Work ∧ F.Conclusion := by
  obtain ⟨lim,_,w,_⟩ := agreement_execution s chart sep nonneg mesh samples
  let G := (compared s).give F.issued
  have gl : G.Limits := ⟨lim.inhabited,lim.offShell,lim.count,lim.forward,lim.backward⟩
  have gw : G.Work := ⟨w.positive,w.right,w.residual⟩
  refine ⟨work a,(G.exact_admission gl gw).mpr ⟨?_,?_⟩⟩
  · intro t h
    exact (F.transfer (work a) t).mp (reproducible s sep t (rare_conflict s t (raw t h)))
  · intro x hx
    have sol : F.solves x := (G.images gl gw.right x).1.mp hx
    obtain ⟨t,candidate,tx,h⟩ := samples x fun i => (chart.names x i).mp (sol i)
    have all : (compared s).issued t := fun k => afford s t k nonneg (mesh k) (h k)
    refine ⟨t,allowed t candidate (old_samples (a := a) v t (fun k i => ?_)) all,tx⟩
    have x0 : 0 ≤ standardMesh J k := by unfold standardMesh; positivity
    have y := mul_le_mul_of_nonneg_right
      (show (1:ℝ) ≤ 2^(J+k) by exact one_le_pow₀ (by norm_num)) (show 0 ≤ 3*A*standardMesh J k
        by positivity)
    linarith [h k i,mesh k,mul_nonneg nonneg x0]

end
end D0.PhiTest
