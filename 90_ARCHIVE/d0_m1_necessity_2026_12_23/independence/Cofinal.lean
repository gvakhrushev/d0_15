import RareFinish

/-! A lower-frequency check is useful even without any estimate of
how to fill gaps. It forces the equations for the limiting field.
It need not force decay of the full paid norm at every level. -/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

theorem Sweep.often_subseq {v : ℕ → ℝ} (h : often v) (p : ∀ n, 0 ≤ v n) :
    ∃ i : ℕ → ℕ, Tendsto i atTop atTop ∧ Tendsto (v ∘ i) atTop (𝓝 0) := by
  have c : MapClusterPt 0 atTop v := by
    apply mapClusterPt_iff_frequently.mpr
    intro s w
    obtain ⟨r,k,u⟩ := Metric.mem_nhds_iff.mp w
    refine (h _ k).mono fun n q => u ?_
    simpa only [Metric.mem_ball,Real.dist_eq,sub_zero,abs_of_nonneg (p n)] using q
  obtain ⟨i,k,u⟩ := c.tendsto_subseq
  exact ⟨i,k.tendsto_atTop,u⟩

variable {F : Family} {d : Ledger F} {t : F.Tape} {x : F.Field}
  (r : Registers d)

theorem Registers.paid_often (h : Sweep.often (r.charge t)) :
    ∃ i : ℕ → ℕ, Tendsto i atTop atTop ∧
      Tendsto (fun n => (1 + ‖(F.stage t (i n)).lift‖) *
        ‖(F.stage t (i n)).normalized‖) atTop (𝓝 0) ∧
      Tendsto (fun n => ‖(F.stage t (i n)).source‖) atTop (𝓝 0) := by
  obtain ⟨i,k,v⟩ := Sweep.often_subseq h (r.positive_charge t)
  obtain ⟨C,g⟩ := r.upper t
  obtain ⟨B,b⟩ := r.lift t
  have a := (((d.past t).comp k).add (v.const_mul C)).const_mul B
  simp only [mul_zero,add_zero] at a
  have stat : Tendsto (fun n => (1 + ‖(F.stage t (i n)).lift‖) *
      ‖(F.stage t (i n)).normalized‖) atTop (𝓝 0) := by
    refine squeeze_zero (fun n => by positivity) (fun n => ?_) a
    have e := ((d.p t (i n)).up (r.tests t (i n))).trans
      (add_le_add le_rfl ((d.p t (i n)).upper _ (g (i n))))
    exact mul_le_mul (b _) e (norm_nonneg _) ((by positivity :
      0 ≤ 1 + ‖(F.stage t (i n)).lift‖).trans (b _))
  refine ⟨i,k,stat,?_⟩
  have err := stat.add ((d.work.residual t).comp k)
  rw [add_zero] at err
  refine squeeze_zero (fun n => norm_nonneg _) (fun n => ?_) err
  let s := F.stage t (i n)
  have right : s.pull.comp s.lift = s.source :=
    ContinuousLinearMap.ext fun y => congrArg s.source (d.work.right t (i n) y)
  calc
    ‖s.source‖ = ‖s.pull.comp s.lift‖ := congrArg norm right.symm
    _ ≤ ‖s.pull‖ * ‖s.lift‖ := s.pull.opNorm_comp_le s.lift
    _ ≤ (1 + ‖s.lift‖) * ‖s.pull‖ := by
      rw [mul_comm]
      exact mul_le_mul_of_nonneg_right (by simp) (norm_nonneg _)
    _ ≤ (1 + ‖s.lift‖) * ‖s.normalized‖ +
        (1 + ‖s.lift‖) * ‖s.normalized - s.pull‖ := by
      rw [← mul_add]
      exact mul_le_mul_of_nonneg_left (norm_le_norm_add_norm_sub _ _) (by positivity)

theorem Sweep.subseq {v : ℕ → ℝ} (h : sporadic v) (p : ∀ n, 0 ≤ v n) :
    ∃ i : ℕ → ℕ, Tendsto i atTop atTop ∧ Tendsto (v ∘ i) atTop (𝓝 0) :=
  Sweep.often_subseq (Sweep.extract h p) p

theorem Registers.paid_subseq (h : Sweep.sporadic (r.charge t)) :
    ∃ i : ℕ → ℕ, Tendsto i atTop atTop ∧
      Tendsto (fun n => (1 + ‖(F.stage t (i n)).lift‖) *
        ‖(F.stage t (i n)).normalized‖) atTop (𝓝 0) ∧
      Tendsto (fun n => ‖(F.stage t (i n)).source‖) atTop (𝓝 0) :=
  r.paid_often (Sweep.extract h (r.positive_charge t))

namespace Expansion
variable (a : Expansion F t x)

/-- Stability of the uncharged quadratic insertion after the auxiliary
tests have identified the weak errors. Stated off shell and on arbitrary
subsequences. -/
def stable :=
  ∀ i : ℕ → ℕ, Tendsto i atTop atTop →
    (∀ u, Tendsto (a.linear u ∘ i) atTop (𝓝 0)) →
      ∀ z, Tendsto (a.insert z ∘ i) atTop (𝓝 0)

theorem field_often (b : a.stable) (h : Sweep.often (r.charge t)) : F.solves x := by
  obtain ⟨i,k,_,d₀⟩ := r.paid_often h
  have path {u : ProbePath F t} (w : limited F t u) :
      Tendsto (observed F t u ∘ i) atTop (𝓝 0) := by
    obtain ⟨C,g⟩ := w
    apply tendsto_zero_iff_norm_tendsto_zero.mpr
    exact squeeze_zero (fun n => norm_nonneg _) (fun n =>
      ((F.stage t (i n)).source.le_opNorm (u (i n))).trans
        (mul_le_mul_of_nonneg_left (g (i n)) (norm_nonneg _)))
      (by simpa only [zero_mul] using d₀.mul_const C)
  have linear (u) : Tendsto (a.linear u ∘ i) atTop (𝓝 0) := by
    have d₁ := (path (a.first u).1).sub ((a.first u).2.comp k)
    simpa only [Function.comp_def,sub_sub_cancel,sub_zero] using d₁
  apply a.separate.mpr
  intro z
  have d₂ := ((path (a.second z).1).sub (linear (a.compensate z))).sub (b i k linear z)
  simp only [sub_zero] at d₂
  exact tendsto_nhds_unique ((a.second z).2.comp k) d₂

theorem field (b : a.stable) (h : Sweep.sporadic (r.charge t)) : F.solves x :=
  a.field_often r b (Sweep.extract h (r.positive_charge t))

end Expansion

theorem Registers.cofinal_image
    (observations : F.Tape → Prop)
    (need : ∀ t, observations t → Sweep.sporadic (r.charge t))
    (law : ∀ t x, F.tends t x → observations t → ∃ a : Expansion F t x, a.stable)
    (lift : ∀ x, F.solves x → ∃ t, F.tends t x ∧ observations t)
    (z : F.Field) : F.solves z ↔ ∃ t, F.tends t z ∧ observations t := by
  refine ⟨lift z,?_⟩
  rintro ⟨u,k,b⟩
  obtain ⟨a,w⟩ := law u z k b
  exact a.field r w (need u b)

end
end D0.Independent
