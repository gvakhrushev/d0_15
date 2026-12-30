import D0.Condensed.IncrementMetricExample

/-!
# Exact minimax error on the residue archive for the concrete metric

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

def reverseAfter (n : ℕ) : D0Continuum := embed (fun i => decide (i < n))

theorem agree_after (n j : ℕ) (h : j ≤ threshold n) :
    archiveStageProj j allA = archiveStageProj j (reverseAfter n) :=
  same_residue (n := n) (s := fun _ => true) (t := fun i => decide (i<n))
    (fun _ hi => (decide_eq_true hi).symm) h

theorem reverse_amount (n k : ℕ) :
    amount (n+k) (reverseAfter n) = 1 - 2*(1/2 : ℝ)^n + (1/2 : ℝ)^(n+k) := by
  induction k with
  | zero =>
    simp only [Nat.add_zero, amount, reverseAfter, beta_embed]
    rw [show (∑ i ∈ Finset.range n, sign (decide (i<n)) * weight i) =
        ∑ i ∈ Finset.range n, weight i from Finset.sum_congr rfl
        (fun i hi => by simp [sign, Finset.mem_range.mp hi])]
    rw [weight_sum]
    ring
  | succ k ih =>
    unfold amount at *
    rw [← Nat.add_assoc, Finset.sum_range_succ, ih]
    have h : sign (beta (reverseAfter n) (n+k)) = -1 := by
      simp [reverseAfter, sign]
    rw [h, weight, pow_succ]
    ring

theorem reverse_endpoint (n : ℕ) :
    exampleData.endpoint (reverseAfter n) =
      minkowski4 + (1 - 2*(1/2 : ℝ)^n) • sample := by
  apply sample_limit
  have h := dyadic_zero.const_add (1 - 2*(1/2 : ℝ)^n)
  rw [add_zero] at h
  apply h.congr'
  filter_upwards [eventually_ge_atTop n] with m hm
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hm
  exact (reverse_amount n k).symm

theorem amount_error (n m : ℕ) (x : D0Continuum) (hm : n ≤ m) :
    |amount m x - amount n x| ≤ (1/2 : ℝ)^n := by
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hm
  rw [amount, amount, Finset.sum_range_add, add_sub_cancel_left]
  refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
  have he (i : ℕ) : |sign (beta x i) * weight i| = weight i := by
    rw [abs_mul, abs_sign, one_mul, abs_of_nonneg (by unfold weight; positivity : 0 ≤ weight i)]
  simp_rw [he]
  have hs := weight_sum (n+k)
  rw [Finset.sum_range_add, weight_sum] at hs
  linarith [show (0 : ℝ) ≤ (1/2 : ℝ)^(n+k) by positivity]

lemma sample_bound (i j : Fin 4) : |sample i j| ≤ 13/40 := by
  have h := exampleData.endpoint_bound zero_lt_one le_rfl allA i j
  rw [sample_attains.1, add_apply, add_sub_cancel_left] at h
  simpa only [inv_one, Real.rpow_one] using h

theorem example_error (n : ℕ) (x : D0Continuum) (a b : Fin 4) :
    |exampleData.endpoint x a b - observed signal n x a b| ≤ (13/40) * (1/2 : ℝ)^n := by
  apply le_of_tendsto
    ((exampleData.tendsto_entry zero_lt_one le_rfl x a b).sub_const _).abs
  filter_upwards [eventually_ge_atTop n] with m hm
  unfold signal
  rw [example_stage, observed_dyadic, add_apply, add_apply, add_sub_add_left_eq_sub,
    smul_apply, smul_apply, smul_eq_mul, smul_eq_mul, ← sub_mul, abs_mul, mul_comm]
  exact mul_le_mul (sample_bound a b) (amount_error n m x hm) (abs_nonneg _) (by norm_num)

/-- Exact uniform error for any rule on a full observed residue. -/
theorem archive_accuracy {n j : ℕ} (start : Records.stage n ≤ j) (last : j ≤ threshold n)
    (ε : ℝ) :
    (∃ readout : ArchivePoints j → Mat, ∀ (x : D0Continuum) (a b : Fin 4),
      |exampleData.endpoint x a b - readout (archiveStageProj j x) a b| ≤ ε) ↔
      13/40 * (1/2 : ℝ)^n ≤ ε := by
  constructor
  · rintro ⟨d, hd⟩
    have h := (abs_le.mp (hd allA 1 1)).2
    have k := (abs_le.mp (hd (reverseAfter n) 1 1)).1
    rw [sample_attains.1, add_apply, agree_after n j last] at h
    rw [reverse_endpoint, add_apply, smul_apply, smul_eq_mul] at k
    rw [show sample 1 1 = 13/40 by rfl] at h k
    linarith
  · intro h
    obtain ⟨d, hd⟩ := (observed_reads signal n).mono start
    refine ⟨d, fun x a b => ?_⟩
    rw [hd]
    exact (example_error n x a b).trans h

theorem no_exact_stage : ¬ CommonStage exampleData.endpoint := by
  rintro ⟨n, hn⟩
  have h := hn.mono (stage_strict.id_le n)
  obtain ⟨d, hd⟩ := h
  have hf := (archive_accuracy (n := n) le_rfl (before_threshold n).le 0).mp
    ⟨d, fun x a b => by rw [hd, sub_self, abs_zero]⟩
  exact (not_lt_of_ge hf) (by positivity)

end D0.Condensed.IncrementMetric.Archive
