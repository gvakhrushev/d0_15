import D0Resolution

/-! A single sequence of issued levels. The implication to the equations
uses an unbounded subsequence. Lifting is a separate estimate on every level. -/
namespace D0.Resolution
open D0.GRFinish Filter Topology

theorem tail {q : ℕ → ℕ} (u : cofinal (Set.range q)) (b : ℝ) (K : ℕ) :
    ∃ k ≥ K, b < width (q k) := by
  obtain ⟨U,hU⟩ := ((Set.finite_Iio K).image (fun k => width (q k))).bddAbove
  obtain ⟨j,⟨k,rfl⟩,h⟩ := u (max b U)
  refine ⟨k,?_, (lt_of_le_of_lt (le_max_left _ _) h)⟩
  by_contra! hk
  have ub : width (q k) ≤ U := hU ⟨k,hk,rfl⟩
  exact (not_lt.mpr ub) (lt_of_le_of_lt (le_max_right _ _) h)

theorem single_sound {q : ℕ → ℕ} (u : cofinal (Set.range q))
    {d C : ℝ} (hd : 0 ≤ d) {p e : ℕ → ℝ} (t : Tendsto e atTop (𝓝 0))
    (lb : ∀ᶠ k in atTop, d - e k ≤ p k)
    (pass : ∀ᶠ k in atTop, width (q k) * p k ≤ C) : d = 0 := by
  by_contra h
  have pd := lt_of_le_of_ne hd (Ne.symm h)
  have pd' := half_pos pd
  obtain ⟨K,hK⟩ := eventually_atTop.1 ((t.eventually (gt_mem_nhds pd')).and (lb.and pass))
  obtain ⟨k,ge,hk⟩ := tail u (C / (d / 2)) K
  obtain ⟨err,small,ok⟩ := hK k ge
  have bot : d/2 ≤ p k := by linarith
  exact (not_le.mpr ((div_lt_iff₀ pd').mp hk))
    ((mul_le_mul_of_nonneg_left bot (width_pos _).le).trans ok)

/-- Even the recovery estimate allows a different constant for each solution. -/
theorem single_recovery {q : ℕ → ℕ} {C A : ℝ} (pos : 0 < C)
    {p h : ℕ → ℝ} (rate : Tendsto (fun k => width (q k) * h k) atTop (𝓝 0))
    (ub : ∀ᶠ k in atTop, p k ≤ A * h k) :
    ∀ᶠ k in atTop, width (q k) * p k ≤ C := by
  have lim : Tendsto (fun k => A * (width (q k) * h k)) atTop (𝓝 0) := by
    simpa using rate.const_mul A
  filter_upwards [ub,lim.eventually (gt_mem_nhds pos)] with k hp lt
  calc
    _ ≤ width (q k) * (A * h k) := mul_le_mul_of_nonneg_left hp (width_pos _).le
    _ = A * (width (q k) * h k) := mul_left_comm _ _ _
    _ ≤ C := lt.le

theorem history_iff {q : ℕ → ℕ} (u : cofinal (Set.range q))
    {C d A : ℝ} (pos : 0 < C) (hd : 0 ≤ d)
    {p e r h : ℕ → ℝ} (t : Tendsto e atTop (𝓝 0))
    (rate : Tendsto (fun k => width (q k) * h k) atTop (𝓝 0))
    (ineq : ∀ᶠ k in atTop, d - e k ≤ p k ∧ p k ≤ r k * d + A * h k) :
    (∀ᶠ k in atTop, width (q k) * p k ≤ C) ↔ d = 0 := by
  refine ⟨single_sound u hd t (ineq.mono fun _ h => h.1),?_⟩
  intro zero
  refine single_recovery (A := A) pos rate ?_
  filter_upwards [ineq] with k b
  simpa [zero] using b.2

/-- A bounded schedule accepts a strictly positive, dyadic limiting
residual, including any two-sided errors that vanish along the tape. -/
theorem bounded_history {q : ℕ → ℕ} (b : ¬ cofinal (Set.range q)) {C : ℝ} (pos : 0 < C) :
    ∃ m : ℕ, 0 < (1/2 : ℝ)^m ∧ ∀ p : ℕ → ℝ, Tendsto p atTop (𝓝 ((1/2 : ℝ)^m)) →
      ∀ᶠ k in atTop, width (q k) * p k < C := by
  obtain ⟨d,hd,sep,_,_⟩ := bounded_leak b pos
  have conv : Tendsto (fun i : ℕ => (1/2 : ℝ)^i) atTop (𝓝 0) :=
    tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)
  obtain ⟨m,hm⟩ := (conv.eventually (gt_mem_nhds hd)).exists
  refine ⟨m, by positivity, ?_⟩
  intro p t
  filter_upwards [t.eventually (gt_mem_nhds hm)] with k e
  exact lt_trans (mul_lt_mul_of_pos_left e (width_pos _)) (sep _ ⟨k,rfl⟩)

theorem sharp_history {q : ℕ → ℕ} {C : ℝ} (pos : 0 < C) :
    cofinal (Set.range q) ↔
    ∀ (d : ℝ) (p e : ℕ → ℝ), 0 ≤ d → Tendsto e atTop (𝓝 0) →
      (∀ᶠ k in atTop, d - e k ≤ p k) →
      (∀ᶠ k in atTop, width (q k) * p k ≤ C) → d = 0 := by
  refine ⟨fun u _ _ _ hd t lo h => single_sound u hd t lo h, ?_⟩
  intro all
  by_contra h
  obtain ⟨m,hm,k⟩ := bounded_history h pos
  exact hm.ne' (all _ (fun _ => (1/2 : ℝ)^m) (fun _ => 0) hm.le tendsto_const_nhds
    (Eventually.of_forall (fun _ => by simp))
    ((k _ tendsto_const_nhds).mono (fun _ e => e.le)))

/-- Obtain a multiplier by counting the issued levels, including today's.
The base mesh can start at any fixed positive width. -/
theorem record_count (H : ℝ) :
    cofinal (Set.range (fun k : ℕ => k)) ∧
    Tendsto (fun k : ℕ => width k * (H * (1/4 : ℝ)^k)) atTop (𝓝 0) := by
  refine ⟨by simpa using cofinal_all,?_⟩
  have lim : Tendsto (fun k : ℕ => width k * (1/4 : ℝ)^k) atTop (𝓝 0) := by
    refine squeeze_zero (fun k => mul_nonneg (width_pos k).le (by positivity))
      (fun k => ?_) (tendsto_pow_atTop_nhds_zero_of_lt_one (r := (1/2 : ℝ))
        (by norm_num) (by norm_num))
    have wk : width k ≤ 2^k := by
      unfold width
      exact_mod_cast Nat.lt_two_pow_self (n := k)
    calc
      _ ≤ (2:ℝ)^k * (1/4 : ℝ)^k := mul_le_mul_of_nonneg_right wk (by positivity)
      _ = (1/2 : ℝ)^k := by rw [← mul_pow]; norm_num
  simpa [mul_left_comm, mul_comm, mul_assoc] using lim.const_mul H

/-- Bound the archived gain on every width T >= n^12. Constants such as
the fixed multiplicity of the scene are external to this dimensionless inequality. -/
theorem old_price (n T E : ℝ) (l : ℕ) (hn : 1 ≤ n) (ht : n^12 ≤ T)
    (he : 2*T ≤ E) (hl : 3 ≤ l) :
    n^10 * T^4 * (l : ℝ) / E^(2*l-1) ≤ (n^2)⁻¹ := by
  have npos : 0 < n := by linarith
  have tone : 1 ≤ T := (one_le_pow₀ hn).trans ht
  have tpos : 0 < T := by linarith
  have epos : 0 < E := by linarith
  have pw : (l:ℝ) ≤ (2:ℝ)^(2*l-1) := by
    have a : l ≤ 2^l := (Nat.lt_two_pow_self (n := l)).le
    have j : (l:ℝ) ≤ (2:ℝ)^l := by exact_mod_cast a
    exact j.trans (pow_le_pow_right₀ (by norm_num) (by omega))
  rw [div_le_iff₀ (by positivity), ← div_eq_inv_mul, le_div_iff₀ (by positivity)]
  calc
    _ = (l:ℝ) * (n^12 * T^4) := by ring
    _ ≤ (l:ℝ) * (T * T^4) := by gcongr
    _ = (l:ℝ) * T^5 := by ring
    _ ≤ (2:ℝ)^(2*l-1) * T^(2*l-1) :=
      mul_le_mul pw (pow_le_pow_right₀ tone (by omega)) (by positivity) (by positivity)
    _ = (2*T)^(2*l-1) := (mul_pow ..).symm
    _ ≤ E^(2*l-1) := by gcongr

/-- Direct contact on every signed coordinate, on one tape. -/
theorem single_contacts (F : Family) (t : F.Tape)
    (z : ∀ k c i s, 0 < (F.question t k c i s).last.card)
    {q : ℕ → ℕ} (u : cofinal (Set.range q))
    {C d A : ℝ} (pos : 0 < C) (hd : 0 ≤ d)
    {e r h : ℕ → ℝ} (err : Tendsto e atTop (𝓝 0))
    (rate : Tendsto (fun k => width (q k) * h k) atTop (𝓝 0))
    (ineq : ∀ᶠ k in atTop, d - e k ≤ peak C (q k) F t k ∧
      peak C (q k) F t k ≤ r k * d + A * h k) :
    (∀ᶠ k in atTop, atLevel F t k) ↔ d = 0 := by
  have tr (k : ℕ) := peak_iff C pos (q k) F t k (z k)
  simp only [tr]
  exact history_iff u pos hd err rate ineq

end D0.Resolution
