import D0History

/-! Full raw stationarity is stricter than getting the correct equations
on a single smooth limit. The counterexample alternates small connection
perturbations with undisturbed data on exactly the same time sequence. -/
namespace D0.Resolution
open Filter Topology

theorem raw_upper {s p e : ℕ → ℝ} {C A : ℝ}
    (go : Tendsto s atTop atTop)
    (err : Tendsto e atTop (𝓝 0))
    (lower : ∀ᶠ n in atTop, 0 ≤ p n)
    (upper : ∀ᶠ n in atTop, p n ≤ A * (C / s n) + e n) :
    Tendsto p atTop (𝓝 0) := by
  have bound : Tendsto (fun n => A * (C / s n) + e n) atTop (𝓝 0) := by
    have z := go.inv_tendsto_atTop
    simpa [div_eq_mul_inv] using ((z.const_mul C).const_mul A).add err
  exact tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds bound lower upper

theorem width_ge (n : ℕ) : 1 ≤ width n := by
  unfold width
  simp

theorem persistent {q : ℕ → ℕ}
    (fail : ¬ Tendsto (fun k => width (q k)) atTop atTop) :
    ∃ B : ℝ, 0 < B ∧ ∀ K : ℕ, ∃ k ≥ K, width (q k) < B := by
  simp only [tendsto_atTop, eventually_atTop] at fail
  push Not at fail
  obtain ⟨B,r⟩ := fail
  obtain ⟨k,_,h⟩ := r 0
  exact ⟨B,lt_trans (width_pos _) h,r⟩

noncomputable def target (q : ℕ → ℕ) (B d : ℝ) (k : ℕ) : ℝ :=
  if width (q k) < B then d else 0

theorem recurring_failure {q : ℕ → ℕ} {C : ℝ}
    (fail : ¬ Tendsto (fun k => width (q k)) atTop atTop) (pos : 0 < C) :
    ∃ (B : ℝ) (m : ℕ), 0 < B ∧ 0 < (1/2 : ℝ)^m ∧
      (∀ K : ℕ, ∃ k ≥ K, width (q k) < B) ∧
      ∀ p : ℕ → ℝ,
        Tendsto (fun k => width (q k) * |p k - target q B ((1/2 : ℝ)^m) k|) atTop (𝓝 0) →
        (∀ᶠ k in atTop, width (q k) * p k < C) ∧ ¬ Tendsto p atTop (𝓝 0) := by
  obtain ⟨B,pb,recurs⟩ := persistent fail
  have conv : Tendsto (fun i : ℕ => B * (1/2 : ℝ)^i) atTop (𝓝 0) := by
    simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one
      (r := (1/2 : ℝ)) (by norm_num) (by norm_num)).const_mul B
  obtain ⟨m,hm⟩ := (conv.eventually (gt_mem_nhds (half_pos pos))).exists
  let d := (1/2 : ℝ)^m
  have pd : 0 < d := by unfold d; positivity
  refine ⟨B,m,pb,pd,recurs,?_⟩
  intro p t
  constructor
  · filter_upwards [t.eventually (gt_mem_nhds (half_pos pos))] with k hk
    change width (q k) * |p k - target q B d k| < C/2 at hk
    have h : width (q k) * target q B d k < C/2 := by
      unfold target
      split
      · exact lt_trans (mul_lt_mul_of_pos_right (by assumption) pd) hm
      · rw [mul_zero]; exact half_pos pos
    have step := mul_le_mul_of_nonneg_left (le_abs_self (p k - target q B d k))
      (width_pos (q k)).le
    rw [mul_sub] at step
    linarith
  · intro pzero
    obtain ⟨K,hK⟩ := eventually_atTop.1
      ((pzero.eventually (gt_mem_nhds (half_pos pd))).and
       (t.eventually (gt_mem_nhds (half_pos pd))))
    obtain ⟨k,ge,b⟩ := recurs K
    obtain ⟨e,h⟩ := hK k ge
    change width (q k) * |p k - target q B d k| < d/2 at h
    rw [target,if_pos b] at h
    have low := mul_le_mul_of_nonneg_right (width_ge (q k)) (abs_nonneg (p k - d))
    rw [one_mul] at low
    linarith [neg_le_abs (p k - d)]

theorem sharp_raw {q : ℕ → ℕ} {C : ℝ} (pos : 0 < C) :
    Tendsto (fun k => width (q k)) atTop atTop ↔
    ∀ p : ℕ → ℝ, (∀ k, 0 ≤ p k) → (∀ᶠ k in atTop, width (q k) * p k ≤ C) →
      Tendsto p atTop (𝓝 0) := by
  constructor
  · intro go p nneg h
    refine raw_upper (A := 1) (C := C) go
      (tendsto_const_nhds (x := (0 : ℝ))) (Eventually.of_forall nneg) ?_
    filter_upwards [h] with k e
    simpa [le_div_iff₀ (width_pos (q k)), mul_comm] using e
  · intro forces
    by_contra bad
    obtain ⟨B,m,_,pd,_,f⟩ := recurring_failure bad pos
    specialize f (target q B ((1/2 : ℝ)^m)) (by simp)
    exact f.2 (forces _ (fun k => by
      unfold target
      split <;> first | exact pd.le | exact le_rfl) (f.1.mono fun _ h => h.le))

theorem historic_width (H : ℝ) :
    Tendsto (fun k : ℕ => width k) atTop atTop ∧
    Tendsto (fun k : ℕ => width k * (H * (1/4 : ℝ)^k)) atTop (𝓝 0) := by
  refine ⟨?_,(record_count H).2⟩
  exact tendsto_atTop_mono (fun k => show (k : ℝ) ≤ width k by unfold width; simp)
    tendsto_natCast_atTop_atTop

end D0.Resolution
