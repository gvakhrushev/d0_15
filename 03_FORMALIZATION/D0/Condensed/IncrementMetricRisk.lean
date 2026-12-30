import D0.Condensed.IncrementMetricMargins

/-!
# Exact error for an unknown continuation of the same apparatus

The row of the inverse instrument weights the ten finite margins. The
two extremizers are attainable continuations on the same measured data.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

def entry (a b : Fin 4) : Sym4Vec →ₗ[ℝ] ℝ where
  toFun v := restore v a b
  map_add' v w := by simp only [restore, map_add, sym4OfVec, Pi.add_apply]
  map_smul' s v := by
    simp only [restore, map_smul, sym4OfVec, Pi.smul_apply, RingHom.id_apply]

def coefficient (a b : Fin 4) (i : Fin 10) : ℝ := entry a b (Pi.single i 1)

theorem restore_sum (a b : Fin 4) (z : Sym4Vec) :
    restore z a b = ∑ i, z i * coefficient a b i := by
  have he : ∑ i, z i • (Pi.single i 1 : Sym4Vec) = z := by
    funext j
    simp [Finset.sum_apply, Pi.single_apply, mul_ite]
  have h := congrArg (entry a b) he
  simp only [map_sum, map_smul, smul_eq_mul] at h
  exact h.symm

def risk (R : Report) (n : ℕ) (a b : Fin 4) : ℝ :=
  ∑ i, remaining R n i * |coefficient a b i|

variable {R : Report} {n : ℕ} {W : Mat}

theorem Fits.le_risk (hw : Fits R n W) (a b : Fin 4) : |W a b| ≤ risk R n a b := by
  let z := detector (vecOfSym4 W)
  have hz : restore z = W := by
    rw [restore, show z = detector (vecOfSym4 W) from rfl, LinearEquiv.symm_apply_apply,
      sym4OfVec_vecOfSym4 _ hw.1]
  have hm := (fits_restore R n z).mp (by rw [hz]; exact hw)
  rw [← hz, restore_sum]
  refine (Finset.abs_sum_le_sum_abs _ _).trans (Finset.sum_le_sum ?_)
  intro i _
  rw [abs_mul]
  exact mul_le_mul_of_nonneg_right (hm i) (abs_nonneg _)

theorem attain_risk (h : Checks R) (n : ℕ) (a b : Fin 4) :
    ∃ W, Fits R n W ∧ W a b = risk R n a b := by
  let z : Sym4Vec := fun i => if 0 ≤ coefficient a b i then remaining R n i else -remaining R n i
  refine ⟨restore z, (fits_restore _ _ _).mpr ?_, ?_⟩
  · intro i
    unfold z
    split <;> simp [abs_of_pos (remaining_pos h n i)]
  · rw [restore_sum, risk]
    refine Finset.sum_congr rfl ?_
    intro i _
    unfold z
    split
    · next he => rw [abs_of_nonneg he]
    · next he => rw [abs_of_neg (lt_of_not_ge he), mul_neg, neg_mul]

theorem risk_pos (h : Checks R) (n : ℕ) (a b : Fin 4) : 0 < risk R n a b := by
  have he : ∃ i, coefficient a b i ≠ 0 := by
    by_contra! hz
    let v : Sym4Vec := fun _ => 1
    have ht := restore_sum a b (detector v)
    rw [restore, LinearEquiv.symm_apply_apply] at ht
    simp [sym4OfVec, v, hz] at ht
  obtain ⟨i, hi⟩ := he
  apply Finset.sum_pos' (fun j _ => mul_nonneg (remaining_pos h n j).le (abs_nonneg _))
  exact ⟨i, Finset.mem_univ i, mul_pos (remaining_pos h n i) (abs_pos.mpr hi)⟩

theorem calibrated_minimax (h : Checks R) (n : ℕ) (x : D0Continuum) (a b : Fin 4) (y ε : ℝ) :
    (∀ W, Possible R n x W → |y - (shown R n x + W) a b| ≤ ε) ↔
      |y - shown R n x a b| + risk R n a b ≤ ε := by
  rw [prediction_iff h]
  constructor
  · intro hp
    obtain ⟨W, hw, he⟩ := attain_risk h n a b
    have ha := hp W hw
    rwa [he, abs_of_pos (risk_pos h n a b)] at ha
  · intro ht W hw
    exact (add_le_add le_rfl (hw.le_risk a b)).trans ht

theorem calibrated_forced (h : Checks R) (n : ℕ) (x : D0Continuum) (a b : Fin 4) (y : ℝ) :
    (∀ W, Possible R n x W → |y - (shown R n x + W) a b| ≤ risk R n a b) ↔
      y = shown R n x a b := by
  rw [calibrated_minimax h, add_le_iff_nonpos_left, abs_nonpos_iff, sub_eq_zero]

theorem no_exact_forecast (h : Checks R) (n : ℕ) (x : D0Continuum) (a b : Fin 4) (y : ℝ) :
    ∃ W, Possible R n x W ∧ (shown R n x + W) a b ≠ y := by
  by_contra! hn
  have he := (calibrated_minimax h n x a b y 0).mp (fun W hw => by
    rw [hn W hw, sub_self, abs_zero])
  exact (not_lt_of_ge he) (add_pos_of_nonneg_of_pos (abs_nonneg _) (risk_pos h n a b))

theorem Possible.bound {x : D0Continuum} (hw : Possible R n x W) (a b : Fin 4) :
    |minkowski4 a b - (shown R n x + W) a b| ≤ 13/40 := by
  obtain ⟨Q, _, hq, ht⟩ := hw
  obtain ⟨v, hv, _, _, hu, _⟩ := instrument_limit hq
  have he : shown R n x + W = v.endpoint x := by
    refine tendsto_nhds_unique ht ((hu.tendsto_at x).congr' ?_)
    exact Eventually.of_forall fun m => (hv m x).trans (restore_values _ _ _)
  rw [he, abs_sub_comm]
  simpa only [inv_one, Real.rpow_one] using v.endpoint_bound zero_lt_one le_rfl x a b

theorem reserve_bound (h : Checks R) (n : ℕ) (x : D0Continuum) (a b : Fin 4) :
    |minkowski4 a b - shown R n x a b| + risk R n a b ≤ 13/40 :=
  (calibrated_minimax h _ _ _ _ _ _).mp (fun _ hw => hw.bound a b)

/-- Even allowing every later table to change, the first spatial entry
has exactly the same risk as the full-residue decoder for the fixed law. -/
theorem example_risk (n : ℕ) :
    let R := record (encode (deviation signal))
    risk R n 1 1 = 13/40 * (1/2 : ℝ)^n := by
  intro R
  have hr : Checks R := example_instrument.1
  have he (m : ℕ) : shown R m allA = minkowski4 + (1 - (1/2 : ℝ)^m) • sample := by
    rw [shown, ← restore_values]
    have hk : exampleData.stage m allA = restore (values R m allA) := example_instrument.2 m allA
    rw [← hk, example_stage, amount_allA]
  have hw : Possible R n allA (minkowski4 + sample - shown R n allA) := by
    refine ⟨R, fun _ _ => rfl, hr, ?_⟩
    rw [add_sub_cancel]
    have ht := ((dyadic_zero.const_sub 1).smul (tendsto_const_nhds (x := sample))).const_add
      minkowski4
    rw [sub_zero, one_smul] at ht
    exact ht.congr' (Eventually.of_forall fun k => (he k).symm)
  have h1 := hw.fits.le_risk 1 1
  have h2 := reserve_bound hr n allA 1 1
  simp only [he, sub_apply, add_apply, smul_apply, smul_eq_mul,
    show sample 1 1 = 13/40 by rfl] at h1 h2
  have ha := (abs_le.mp h1).2
  rw [← le_sub_iff_add_le] at h2
  have hb := (abs_le.mp h2).1
  linarith

end D0.Condensed.IncrementMetric.Archive
