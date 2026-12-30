import D0.Condensed.IncrementMetricExchange

/-!
# One omitted contrast at each depth

There is a table passing every numerical test. The exchange comparisons
hold except for the edge from B^n to B^(n-1)A at each n > 0. All readings
eventually stabilize pointwise, but their limit is discontinuous.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive.Missing

open D0.Foundation Records Matrix Filter Topology
open scoped Classical

def constantWord (n : ℕ) (x : D0Continuum) : Prop :=
  ∀ i < n, beta x i = beta x 0

def scale (n : ℕ) (x : D0Continuum) : ℝ :=
  if constantWord n x then 0 else sign (beta x 0) / 2

def table : Report := encode (fun n x => scale n x • sample)

theorem table_read : paired table = fun n x => minkowski4 + scale n x • sample := by
  refine encode_paired _ (fun _ _ => sample_symm.smul _) ?_ ?_
  · intro n x y h
    cases n with
    | zero =>
      have he (z : D0Continuum) : constantWord 0 z := fun _ hi => (Nat.not_lt_zero _ hi).elim
      simp [scale, he]
    | succ n =>
      have h0 := h 0 (Nat.succ_pos n)
      have he : constantWord (n+1) x ↔ constantWord (n+1) y :=
        forall_congr' fun i => forall_congr' fun hi => by rw [h i hi, h0]
      simp only [scale, he, h0]
  · intro n x
    have he : constantWord n (opposite x) ↔ constantWord n x := by
      simp [constantWord, opposite]
    simp only [scale, he]
    simp only [opposite, beta_embed]
    split
    · simp
    · cases beta x 0 <;> norm_num [sign, neg_div, neg_smul]

theorem all_tests (n : ℕ) (x : D0Continuum) : Pass (paired table n x) := by
  rw [table_read]
  apply sample_pass
  unfold scale
  split <;> norm_num [abs_div, abs_sign]

theorem reference_change {n : ℕ} (hn : 0 < n) {x : D0Continuum}
    (hx : beta x n = true) :
    step (paired table) n x =
      if ∀ i < n, beta x i = false then (-1/2 : ℝ) • sample else 0 := by
  rw [step, table_read, add_sub_add_left_eq_sub]
  split
  next h =>
    have h0 := h 0 hn
    have h1 : constantWord n x := fun i hi => (h i hi).trans h0.symm
    have h2 : ¬constantWord (n+1) x := by
      intro hc
      simpa [hx, h0] using hc n (Nat.lt_succ_self n)
    simp [scale, h1, h2, h0, sign]
  next h =>
    have he : constantWord (n+1) x ↔ constantWord n x := by
      refine ⟨fun hb i hi => hb i (by omega), ?_⟩
      intro hc i hi
      by_cases e : i < n
      · exact hc i e
      have : i = n := by omega
      rw [this, hx]
      cases h0 : beta x 0 with
      | true => rfl
      | false => exact (h fun j hj => (hc j hj).trans h0).elim
    simp [scale, he]

/-- Exactly one nontrivial edge is missing, even when the full numerical
contrasts are compared. -/
theorem edge_iff {n k : ℕ} (hk : k < n) (x : D0Continuum) :
    (paired table (n+1) (reset x (k+1)) - paired table (n+1) (reset x k) =
      paired table n (reset x (k+1)) - paired table n (reset x k)) ↔
    ¬ (k+1 = n ∧ ∀ i < n, beta x i = false) := by
  have hn : 0 < n := by omega
  have ha : ¬ ∀ i < n, beta (reset x k) i = false := by
    intro h
    simpa [reset_reference x (le_refl k)] using h k hk
  have hb : (∀ i < n, beta (reset x (k+1)) i = false) ↔
      (k+1 = n ∧ ∀ i < n, beta x i = false) := by
    by_cases e : k+1 = n
    · subst n
      simp only [true_and]
      exact forall_congr' fun i => forall_congr' fun hi => by
        simp only [reset, beta_embed, if_pos hi]
    · have hl : k+1 < n := by omega
      have hz : ¬ ∀ i < n, beta (reset x (k+1)) i = false := by
        intro h
        simpa [reset_reference x (le_refl (k+1))] using h (k+1) hl
      simp only [hz, e, false_and]
  rw [sub_eq_sub_iff_sub_eq_sub]
  change (step (paired table) n _ = step (paired table) n _) ↔ _
  rw [reference_change hn (reset_reference x hk), reference_change hn (reset_reference x hk.le),
    if_neg ha, if_congr hb rfl rfl]
  split
  · next h =>
      refine iff_of_false ?_ (not_not.mpr h)
      intro he
      have hf := congrArg (fun G : Mat => G 1 1) he
      norm_num [smul_apply, show sample 1 1 = 13/40 by rfl] at hf
  · exact iff_of_true rfl (by assumption)

def limit (x : D0Continuum) : Mat :=
  minkowski4 + (if ∀ i, beta x i = beta x 0 then (0:ℝ) else sign (beta x 0) / 2) • sample

theorem stabilizes (x : D0Continuum) :
    ∀ᶠ n in atTop, paired table n x = limit x := by
  by_cases h : ∀ i, beta x i = beta x 0
  · exact Eventually.of_forall fun n => by
      have he : constantWord n x := fun i _ => h i
      simp only [table_read, limit, scale, if_pos h, if_pos he]
  · push Not at h
    obtain ⟨j, hj⟩ := h
    filter_upwards [eventually_gt_atTop j] with n hn
    simp only [table_read, limit, scale,
      if_neg (show ¬ ∀ i, beta x i = beta x 0 from fun e => hj (e j)),
      if_neg (show ¬constantWord n x from fun e => hj (e j hn))]

theorem discontinuous : ¬ Continuous limit := by
  let s (n : ℕ) : History := fun i => decide (n < i)
  let b : History := fun _ => false
  have ht : Tendsto s atTop (𝓝 b) := by
    apply tendsto_pi_nhds.mpr
    intro i
    apply tendsto_const_nhds.congr'
    filter_upwards [eventually_ge_atTop i] with n hn
    simp [s, b, Nat.not_lt.mpr hn]
  have hb : limit (embed b) = minkowski4 := by simp [limit, b]
  have hs (n : ℕ) : limit (embed (s n)) = minkowski4 + (-1/2 : ℝ) • sample := by
    have h : ¬ ∀ i, s n i = s n 0 := by
      intro e
      simpa [s] using e (n+1)
    simp only [limit, beta_embed, if_neg h]
    simp [s, sign]
  intro hc
  have he := (hc.comp continuous_embed).continuousAt.tendsto.comp ht
  change Tendsto (fun n => limit (embed (s n))) atTop (𝓝 (limit (embed b))) at he
  simp only [hb, hs] at he
  have hf : minkowski4 = minkowski4 + (-1/2:ℝ) • sample :=
    tendsto_nhds_unique he tendsto_const_nhds
  have hv := congrArg (fun G : Mat => G 1 1) hf
  norm_num [add_apply, smul_apply, show sample 1 1 = 13/40 by rfl] at hv

end D0.Condensed.IncrementMetric.Archive.Missing
