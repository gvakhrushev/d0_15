import D0.Condensed.IncrementMetricExample

/-!
# Exact minimax error on the residue archive for every signed response

An arbitrary decoder can use the entire permitted residue, including
data beyond the visible letters. Two real archive threads agree even
on that residue. They attain the lower bound.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

open scoped Classical in
/-- The actual transition of BinaryArchive.write, at every residue level. -/
private lemma lift_step (s : History) (j : ℕ) :
    (archiveStageProj (j+1) (embed s)).val =
      (archiveStageProj j (embed s)).val +
        if ∃ k, s k = false ∧ threshold k = j then (archiveTower j).modes else 0 := by
  change ((archiveHomeomorph (embed s)).val (j+1)).val =
    ((archiveHomeomorph (embed s)).val j).val + _
  rw [embed, archiveHomeomorph.apply_symm_apply]
  rfl'

/-- Distinct tails can agree on all extra residue information up to the
very last level before the next letter. -/
theorem same_residue {s t : History} {n j : ℕ} (h : Agree n s t) (hj : j ≤ threshold n) :
    archiveStageProj j (embed s) = archiveStageProj j (embed t) := by
  classical
  induction j with
  | zero =>
    apply Fin.ext
    change ((archiveHomeomorph (embed s)).val 0).val =
      ((archiveHomeomorph (embed t)).val 0).val
    rw [embed, embed, archiveHomeomorph.apply_symm_apply, archiveHomeomorph.apply_symm_apply]
    rfl'
  | succ j ih =>
    have early (k : ℕ) (hk : threshold k = j) : s k = t k := by
      apply h
      apply lt_of_not_ge
      intro hnk
      have hm := stage_strict.monotone (Nat.succ_le_succ hnk)
      rw [stage_succ, stage_succ, hk] at hm
      omega
    have he : (∃ k, s k = false ∧ threshold k = j) ↔ ∃ k, t k = false ∧ threshold k = j := by
      constructor
      · rintro ⟨k,hk,e⟩
        exact ⟨k, (early k e).symm.trans hk, e⟩
      · rintro ⟨k,hk,e⟩
        exact ⟨k, (early k e).trans hk, e⟩
    apply Fin.ext
    rw [lift_step, lift_step, ih (by omega), if_congr he rfl rfl]

/-- The two histories have a common prefix and common final tail. They
differ only on a *finite* block, with signs chosen for one tested entry. -/
def block (A : ℕ → Mat) (n k : ℕ) (a b : Fin 4) (up : Bool) : History :=
  fun i => if n ≤ i ∧ i < n+k then
    (if up then decide (0 ≤ A i a b) else decide (A i a b < 0)) else true

theorem block_gap (A : ℕ → Mat) (n k : ℕ) (a b : Fin 4) (m : ℕ) (hm : n+k ≤ m) :
    observed A m (embed (block A n k a b true)) a b -
    observed A m (embed (block A n k a b false)) a b =
      2 * ∑ i ∈ Finset.range k, |A (n+i) a b| := by
  obtain ⟨l, rfl⟩ := Nat.exists_eq_add_of_le hm
  simp only [observed, add_apply, add_sub_add_left_eq_sub, deviation_apply, beta_embed]
  rw [← Finset.sum_sub_distrib, Finset.sum_range_add, Finset.sum_range_add]
  rw [Finset.sum_eq_zero (s := Finset.range n) (fun i hi => by
      have e : ¬ (n ≤ i ∧ i < n+k) := by have := Finset.mem_range.mp hi; omega
      simp only [block, if_neg e, sub_self]), zero_add]
  rw [Finset.sum_eq_zero (s := Finset.range l) (fun i _ => by
      have e : ¬ (n ≤ n+k+i ∧ n+k+i < n+k) := by omega
      simp only [block, if_neg e, sub_self]), add_zero, Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro i hi
  have e : n ≤ n+i ∧ n+i < n+k := by have := Finset.mem_range.mp hi; omega
  simp only [block, if_pos e]
  rcases le_or_gt 0 (A (n+i) a b) with h | h
  · simp [sign, h, not_lt.mpr h, abs_of_nonneg h, two_mul]
  · simp [sign, h, not_le.mpr h, abs_of_neg h, two_mul, sub_eq_add_neg]

variable {p B : ℝ} {u : Data p B D0Continuum} {A : ℕ → Mat}

/-- An exact test using only sums of absolute values on finite blocks.
In particular any failed accuracy claim has a finite obstruction. -/
theorem residue_iff (hp : 0 < p) (h1 : p ≤ 1) (hs : u.stage = observed A)
    {n j : ℕ} (start : n = 0 ∨ Records.stage n ≤ j) (last : j ≤ threshold n) (ε : ℝ) :
    (∃ f : ArchivePoints j → Mat, ∀ (x : D0Continuum) (a b : Fin 4),
      |u.endpoint x a b - f (archiveStageProj j x) a b| ≤ ε) ↔
      ∀ k (a b : Fin 4), (∑ i ∈ Finset.range k, |A (n+i) a b|) ≤ ε := by
  have ht (x : D0Continuum) (a b : Fin 4) :
      Tendsto (fun m => observed A m x a b) atTop (𝓝 (u.endpoint x a b)) := by
    rw [← hs]
    exact u.tendsto_entry hp h1 x a b
  constructor
  · rintro ⟨f, hf⟩ k a b
    let x := embed (block A n k a b true)
    let y := embed (block A n k a b false)
    have he : archiveStageProj j x = archiveStageProj j y := by
      apply same_residue _ last
      intro i hi
      simp [block, Nat.not_le.mpr hi]
    have hd : u.endpoint x a b - u.endpoint y a b =
        2 * ∑ i ∈ Finset.range k, |A (n+i) a b| := by
      apply tendsto_nhds_unique ((ht x a b).sub (ht y a b))
      apply tendsto_const_nhds.congr'
      filter_upwards [eventually_ge_atTop (n+k)] with m hm
      exact (block_gap A n k a b m hm).symm
    have hu := (abs_le.mp (hf x a b)).2
    rw [he] at hu
    linarith [(abs_le.mp (hf y a b)).1]
  · intro h
    have read : ReadsAt j (observed A n) := by
      rcases start with rfl | hn
      · exact ⟨fun _ => minkowski4, fun x => by simp [observed, deviation]⟩
      · exact (observed_reads A n).mono hn
    obtain ⟨f, hf⟩ := read
    refine ⟨f, fun x a b => ?_⟩
    rw [hf]
    apply le_of_tendsto ((ht x a b).sub_const _).abs
    filter_upwards [eventually_ge_atTop n] with m hm
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hm
    simp only [observed, add_apply, add_sub_add_left_eq_sub, deviation_apply,
      Finset.sum_range_add, add_sub_cancel_left]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    simpa only [abs_mul, abs_sign, one_mul] using h k a b

theorem exact_iff (hp : 0 < p) (h1 : p ≤ 1) (hs : u.stage = observed A) :
    CommonStage u.endpoint ↔ ∃ n, ∀ i ≥ n, A i = 0 := by
  constructor
  · rintro ⟨n, hn⟩
    obtain ⟨f, hf⟩ := hn.mono (stage_strict.id_le n)
    have hz := (residue_iff hp h1 hs (Or.inr le_rfl) (before_threshold n).le 0).mp
      ⟨f, fun x a b => by rw [hf, sub_self, abs_zero]⟩
    refine ⟨n, fun i hi => ?_⟩
    obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hi
    ext a b
    have h := hz (k+1) a b
    rw [Finset.sum_range_succ] at h
    apply abs_nonpos_iff.mp
    exact (le_add_of_nonneg_left (Finset.sum_nonneg (fun _ _ => abs_nonneg _))).trans h
  · rintro ⟨n, hn⟩
    obtain ⟨f, hf⟩ := (residue_iff hp h1 hs (Or.inr le_rfl) (before_threshold n).le 0).mpr
      (fun k a b => by simp [hn _ (Nat.le_add_right n _)])
    refine ⟨Records.stage n, f, fun x => ?_⟩
    ext a b
    exact (sub_eq_zero.mp (abs_nonpos_iff.mp (hf x a b))).symm

lemma sample_bound (i j : Fin 4) : |sample i j| ≤ 13/40 := by
  have h := exampleData.endpoint_bound zero_lt_one le_rfl allA i j
  rw [sample_attains.1, add_apply, add_sub_cancel_left] at h
  simpa only [inv_one, Real.rpow_one] using h

theorem sample_block (n k : ℕ) (a b : Fin 4) :
    (∑ i ∈ Finset.range k, |signal (n+i) a b|) =
      (1/2 : ℝ)^n * (1 - (1/2 : ℝ)^k) * |sample a b| := by
  rw [← weight_sum, Finset.mul_sum, Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro i _
  rw [signal, smul_apply, smul_eq_mul, abs_mul,
    abs_of_nonneg (show 0 ≤ weight (n+i) by unfold weight; positivity)]
  simp only [weight, Nat.add_assoc, pow_add]

/-- Exact uniform error for any rule on a full observed residue. -/
theorem archive_accuracy {n j : ℕ} (start : Records.stage n ≤ j) (last : j ≤ threshold n)
    (ε : ℝ) :
    (∃ readout : ArchivePoints j → Mat, ∀ (x : D0Continuum) (a b : Fin 4),
      |exampleData.endpoint x a b - readout (archiveStageProj j x) a b| ≤ ε) ↔
      13/40 * (1/2 : ℝ)^n ≤ ε := by
  have he : exampleData.stage = observed signal := funext fun m =>
    funext fun x => tower_stage _ _ signal_symm m x
  rw [residue_iff zero_lt_one le_rfl he (Or.inr start) last]
  simp_rw [sample_block]
  constructor
  · intro h
    have ht := ((dyadic_zero.const_sub 1).const_mul ((1/2 : ℝ)^n)).mul_const |sample 1 1|
    have hb := le_of_tendsto ht (Eventually.of_forall fun k => h k 1 1)
    norm_num [show sample 1 1 = 13/40 by rfl] at hb
    linarith
  · intro h k a b
    refine le_trans (mul_le_mul_of_nonneg_right
      (mul_le_of_le_one_right (by positivity) (sub_le_self _ (by positivity))) (abs_nonneg _)) ?_
    rw [mul_comm]
    exact (mul_le_mul_of_nonneg_right (sample_bound a b) (by positivity)).trans h

theorem no_exact_stage : ¬ CommonStage exampleData.endpoint := by
  rintro ⟨n, hn⟩
  have h := hn.mono (stage_strict.id_le n)
  obtain ⟨d, hd⟩ := h
  have hf := (archive_accuracy (n := n) le_rfl (before_threshold n).le 0).mp
    ⟨d, fun x a b => by rw [hd, sub_self, abs_zero]⟩
  exact (not_lt_of_ge hf) (by positivity)

end D0.Condensed.IncrementMetric.Archive
