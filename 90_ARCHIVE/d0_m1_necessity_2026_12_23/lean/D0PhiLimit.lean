import D0PhiFlow

/-! A change of the admission question is declared explicitly.
The stage, entire paid functional, old releases, gain, charts, tests and all
probe coordinates are reused. No additional row is put into the field system.
The verification kernel alone does not supply an obligation at this cut. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

structure Blocks (F : Family) where
  zone : ∀ t k i, Zone (ask F t k i)
  near : ∀ t k i, localized _ (zone t k i)

variable {F : Family} {q : ℕ → ℕ} {V : ℝ}

def atOrigin (b : Blocks F) : Family :=
  { F with
    issued := fun t => ∀ k i, checked _ (b.zone t k i)
    question := fun t k c i s => narrow _ (b.zone t k (c,i,s)) }

theorem record_unchanged (b : Blocks F) :
    (atOrigin b).stage = F.stage ∧ (atOrigin b).tends = F.tends ∧
    (atOrigin b).equation = F.equation ∧ (atOrigin b).extraCopies = F.extraCopies ∧
    (atOrigin b).liftCandidate = F.liftCandidate :=
  ⟨rfl,rfl,rfl,rfl,rfl⟩

theorem origin_admission (b : Blocks F) : (atOrigin b).Admission := by
  constructor
  · intro t h k c i s
    exact (cut_iff _ _ (b.near t k (c,i,s))).mp (h k (c,i,s))
  · intro t _ h k i
    exact (cut_iff _ _ (b.near t k i)).mpr (h k i.1 i.2.1 i.2.2)

def allowance (b : Blocks F) (q : ℕ → ℕ) (V : ℝ) (t : F.Tape) (k : ℕ)
    (i : Index F t k) := V / width (q k) * share _ (b.zone t k i)

/-- The physical obligation is stated entirely at the relay, before the
field equation is known. The equivalent inequality uses the actual gain. -/
theorem issue_iff (b : Blocks F) (a : Sequence F q V) (t : F.Tape) :
    (atOrigin b).issued t ↔ ∀ k i, |(a.panels t k).dK i / (a.panels t k).U| ≤
      allowance b q V t k i := by
  exact forall_congr' fun k => forall_congr' fun i =>
    (cut_iff _ _ (b.near t k i)).trans (narrow_iff (a.panels t k) i (b.zone t k i))

theorem stationary_from_bound (a : Sequence F q V) (t : F.Tape) {u : ℕ → ℝ}
    (small : Tendsto u atTop (𝓝 0))
    (up : ∀ᶠ k in atTop, ∀ i, |(a.panels t k).dK i / (a.panels t k).U| ≤ u k) :
    F.stationary t := by
  obtain ⟨A,e,pos,zero,est⟩ := measured a t
  have bound : Tendsto (fun k => A * u k + e k) atTop (𝓝 0) := by
    simpa using (small.const_mul A).add zero
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds bound
    (Eventually.of_forall fun k => by positivity) ?_
  filter_upwards [est,up] with k h hk
  have mx : peak V (q k) F t k ≤ u k := by
    rw [peak,Finset.sup'_le_iff]
    intro i _
    exact (magnitude (a.panels t k) i).symm.le.trans (hk i)
  exact h.trans (add_le_add_left (mul_le_mul_of_nonneg_left mx pos) _)

/-- Both limits, including an exact finite requirement on the recovery tapes.
No uniform decay speed is required. A bound for each tape separately suffices. -/
theorem origin_execution (b : Blocks F) (a : Sequence F q V) (c : ChartData F)
    (up : ∀ t, ∃ u : ℕ → ℝ, Tendsto u atTop (𝓝 0) ∧
      ∀ᶠ k in atTop, ∀ i, allowance b q V t k i ≤ u k)
    (lift : ∀ x, (∀ i v, c.E x i v = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      ∀ k i, let r := a.panels t k
             |r.dK i / r.U - r.signed i| + |r.signed i| ≤ allowance b q V t k i) :
    (atOrigin b).Limits ∧ (atOrigin b).Admission ∧
    (atOrigin b).Work ∧ (atOrigin b).Conclusion := by
  have adm := origin_admission b
  have bill := work a
  have paid : (atOrigin b).Work := ⟨bill.positive,bill.right,bill.residual⟩
  have lim : (atOrigin b).Limits := by
    constructor
    · obtain ⟨x,h,e⟩ := c.curved
      exact ⟨x,h,fun i => (c.names x i).mpr (e i)⟩
    · obtain ⟨t,x,i,u,tx,bad⟩ := c.probe
      exact ⟨t,x,tx,fun sol => bad ((c.names x i).mp (sol i) u)⟩
    · intro t pass
      have ok := ((atOrigin b).capacity t).mpr pass
      obtain ⟨u,h,z⟩ := up t
      apply (F.transfer bill t).mp
      apply stationary_from_bound a t h
      filter_upwards [z] with k hk
      intro i
      exact ((narrow_iff (a.panels t k) i (b.zone t k i)).mp
        (ok k i.1 i.2.1 i.2.2)).trans (hk i)
    · intro t x tx small
      exact (eliminate c t x tx small).2
    · intro x sol
      obtain ⟨t,h,tx,approx⟩ := lift x (fun i => (c.names x i).mp (sol i))
      refine ⟨t,h,tx,((atOrigin b).capacity t).mp (adm.required t ?_)⟩
      apply (issue_iff b a t).mpr
      intro k i
      let r := a.panels t k
      apply le_trans _ (approx k i)
      simpa only [sub_add_cancel] using
        abs_add_le (r.dK i / r.U - r.signed i) (r.signed i)
  exact ⟨lim,adm,paid,(atOrigin b).sameFamily lim adm paid⟩

/-- A measured number of starts, one word, and a count of the last
positions on the actual relay. No width growth is part of this data. -/
def usesCylinder (b : Blocks F) (a : Log) (J : ℕ) :=
  ∀ t k i, ∃ (x : Path) (N : ℕ), 1 ≤ (N:ℝ) * floorRate J k ∧
    share _ (b.zone t k i) = fraction N (quota N (mass x (count a (J+k))))

theorem rates (b : Blocks F) {l : Log} {J : ℕ} (account : usesCylinder b l J)
    (v : 0 < V) (t : F.Tape) (k : ℕ) (i : Index F t k) :
    V * floorRate J k ≤ allowance b (fun _ => 0) V t k i ∧
    allowance b (fun _ => 0) V t k i ≤ V * ceilingRate l J k := by
  obtain ⟨x,N,h,e⟩ := account t k i
  have z := between l J k x N h
  simp only [allowance,width,Nat.cast_zero,zero_add,div_one,e]
  exact ⟨mul_le_mul_of_nonneg_left z.2.1 v.le,mul_le_mul_of_nonneg_left z.2.2 v.le⟩

/-- The multiplier T/M² is identically one. The larger information
requirement is exactly the intermediate origin bit in checked. -/
theorem phi_execution (b : Blocks F) (a : Sequence F (fun _ => 0) V) (c : ChartData F)
    (l : Log) (sep : separates l) (v : 0 < V) {A : ℝ} {J : ℕ}
    (account : usesCylinder b l J)
    (start : ∀ k, A * standardMesh J k ≤ V * floorRate J k)
    (samples : ∀ x, (∀ i u, c.E x i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      ∀ k i, let r := a.panels t k
             |r.dK i / r.U - r.signed i| + |r.signed i| ≤ A * standardMesh J k) :
    (atOrigin b).Limits ∧ (atOrigin b).Admission ∧
    (atOrigin b).Work ∧ (atOrigin b).Conclusion := by
  apply origin_execution b a c
  · intro t
    refine ⟨fun k => V * ceilingRate l J k,?_,Eventually.of_forall fun k i =>
      (rates b account v t k i).2⟩
    simpa using (rate_zero l sep J).const_mul V
  · intro x s
    obtain ⟨t,h,tx,e⟩ := samples x s
    exact ⟨t,h,tx,fun k i => (e k i).trans ((start k).trans (rates b account v t k i).1)⟩

end
end D0.PhiTest
