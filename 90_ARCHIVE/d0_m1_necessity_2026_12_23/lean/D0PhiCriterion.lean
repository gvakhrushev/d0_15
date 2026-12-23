import D0PhiSector

/-! The test concerns the limit field of every eventually successful
regular history. It is distinct from passing every finite probe and from
stationarity in norm along the entire tape. For the converse we use the
actual availability of arbitrarily small nonzero residuals in the sector,
not the failure of an estimate. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

variable {F : Family} {V : ℝ} {q : ℕ → ℕ} {u : ℕ → ℝ}
    (b : Blocks F) (a : Sequence F q V) (c : ChartData F)

def commonBand (b : Blocks F) (q : ℕ → ℕ) (V : ℝ) (u : ℕ → ℝ) :=
  ∀ t, ∀ᶠ k in atTop, ∀ i, allowance b q V t k i = u k

/-- In the scalar example take a sufficiently small positive dyadic β.
The exact analytic construction and the sector membership have to be
checked before invoking the necessary direction. -/
def smallAlternatives (a : Sequence F q V) :=
  ∀ ε : ℝ, 0 < ε → ∃ t x, F.tends t x ∧ ¬F.solves x ∧
    ∀ᶠ k in atTop, ∀ i, |(a.panels t k).dK i / (a.panels t k).U| ≤ ε

theorem survives_on_tape (band : commonBand b q V u)
    (near : smallAlternatives a) (bad : ¬smallCuts u) :
    ∃ t x, F.tends t x ∧ ¬F.solves x ∧ passed b t := by
  unfold smallCuts at bad
  push Not at bad
  obtain ⟨ε,pos,n,large⟩ := bad
  obtain ⟨t,x,tx,wrong,h⟩ := near ε pos
  refine ⟨t,x,tx,wrong,(passed_iff b a t).mpr ?_⟩
  filter_upwards [h,eventually_ge_atTop n,band t] with k hk kn eq
  intro i
  rw [eq i]
  exact (hk i).trans (large k kn)

include c in
theorem field_test_iff (band : commonBand b q V u) (near : smallAlternatives a) :
    (∀ t x, F.tends t x → passed b t → F.solves x) ↔ smallCuts u := by
  constructor
  · intro forces
    by_contra bad
    obtain ⟨t,x,tx,wrong,ok⟩ := survives_on_tape b a band near bad
    exact wrong (forces t x tx ok)
  · intro fine t x tx ok
    exact (field_from_cuts b a c t x tx ok
      ((band t).mono fun _ eq i => (eq i).le) fine).2

/-- Forward and recovery for the field. The samples only have to fit in
the true budget on a tail. In particular this is not an invocation of an
all-stage Admission rule on a discarded prefix. -/
theorem field_image (band : commonBand b q V u) (fine : smallCuts u)
    (samples : ∀ x, (∀ i v, c.E x i v = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      ∀ᶠ k in atTop, ∀ i, |(a.panels t k).dK i / (a.panels t k).U| ≤ u k)
    (x : F.Field) :
    F.solves x ↔ ∃ t, F.liftCandidate t ∧ F.tends t x ∧ passed b t := by
  constructor
  · intro sol
    obtain ⟨t,candidate,tx,h⟩ := samples x fun i => (c.names x i).mp (sol i)
    refine ⟨t,candidate,tx,(passed_iff b a t).mpr ?_⟩
    filter_upwards [band t,h] with k eq ok
    intro i
    rw [eq i]
    exact ok i
  · rintro ⟨t,_,tx,ok⟩
    exact (field_from_cuts b a c t x tx ok
      ((band t).mono fun _ eq i => (eq i).le) fine).2

/-- If the actual allowances tend to zero on the full tail and the
original recovery estimates hold on every level, use the old consumer. -/
theorem complete_band (band : commonBand b q V u) (tiny : Tendsto u atTop (𝓝 0))
    (samples : ∀ x, (∀ i v, c.E x i v = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      ∀ k i, let r := a.panels t k
             |r.dK i / r.U - r.signed i| + |r.signed i| ≤ allowance b q V t k i) :
    (atOrigin b).Limits ∧ (atOrigin b).Admission ∧
    (atOrigin b).Work ∧ (atOrigin b).Conclusion :=
  origin_execution b a c
    (fun t => ⟨u,tiny,(band t).mono fun _ eq i => (eq i).le⟩) samples

end
end D0.PhiTest
