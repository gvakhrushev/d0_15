import D0.Condensed.IncrementMetricInstrument

/-!
# Finite tests for all futures compatible with measured tables

Fix all raw tables up to and including n. A future may change every later
table but must pass the same comparisons and keep the very same archive.
Replacing the old prefix transports each tail to any old word and its
negative to a second continuation. This forces simultaneous bounds.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

def shown (R : Report) := paired (decode R)

theorem shown_congr {R Q : Report} {k : ℕ} (h : R k = Q k) : shown R k = shown Q k := by
  funext x
  simp only [shown, paired, score, decode, h]

/-- All permitted futures are measured by the same instrument. -/
def Possible (R : Report) (n : ℕ) (x : D0Continuum) (W : Mat) : Prop :=
  ∃ Q : Report, (∀ i ≤ n, Q i = R i) ∧ Checks Q ∧
    Tendsto (fun m => shown Q m x) atTop (𝓝 (shown R n x + W))

def WeakPass (G : Mat) : Prop := 4 * G 0 0 ≤ -3 ∧ nine G (0 ≤ ·)

/-- A finite test on the old words and a candidate displacement. -/
def Fits (R : Report) (n : ℕ) (W : Mat) : Prop :=
  W.IsSymm ∧ ∀ y b, WeakPass (shown R n y + sign b • W)

lemma weak_limit {f : ℕ → Mat} {G : Mat}
    (h : Tendsto f atTop (𝓝 G)) (hp : ∀ᶠ m in atTop, Pass (f m)) : WeakPass G := by
  have cq (v : Vec) : Continuous (fun H : Mat => q H v) := by
    unfold q mulVec dotProduct
    fun_prop
  have hv (v : Vec) (ht : ∀ᶠ m in atTop, 0 < q (f m) v) : 0 ≤ q G v :=
    ge_of_tendsto ((cq v).continuousAt.tendsto.comp h) (ht.mono fun _ hi => hi.le)
  have hr (i j : Fin 4) (ht : ∀ᶠ m in atTop, rays (f m) i j (0 < ·)) :
      rays G i j (0 ≤ ·) :=
    ⟨hv _ (ht.mono fun _ h' => h'.1), hv _ (ht.mono fun _ h' => h'.2.1),
      hv _ (ht.mono fun _ h' => h'.2.2)⟩
  have h0 : Continuous (fun H : Mat => 4 * H 0 0) :=
    continuous_const.mul (continuous_id.matrix_elem _ _)
  exact ⟨le_of_tendsto (h0.continuousAt.tendsto.comp h) (hp.mono fun _ hi => hi.1.le),
    hr _ _ (hp.mono fun _ hi => hi.2.1), hr _ _ (hp.mono fun _ hi => hi.2.2.1),
    hr _ _ (hp.mono fun _ hi => hi.2.2.2)⟩

/-- Finite readings must be strict even on a way to a boundary point. -/
lemma strict_part {G W : Mat} (hg : Pass G) (hw : WeakPass (G + W))
    {t : ℝ} (h0 : 0 ≤ t) (h1 : t < 1) : Pass (G + t • W) := by
  have hv (v : Vec) (hp : 0 < q G v) (hq : 0 ≤ q (G+W) v) :
      0 < q (G + t • W) v := by
    rw [q_add, q_smul]
    rw [q_add] at hq
    nlinarith [mul_nonneg h0 hq, mul_pos (sub_pos.mpr h1) hp]
  have hr {i j : Fin 4} (ha : rays G i j (0 < ·)) (hb : rays (G+W) i j (0 ≤ ·)) :
      rays (G + t • W) i j (0 < ·) :=
    ⟨hv _ ha.1 hb.1, hv _ ha.2.1 hb.2.1, hv _ ha.2.2 hb.2.2⟩
  refine ⟨?_, hr hg.2.1 hw.2.1, hr hg.2.2.1 hw.2.2.1, hr hg.2.2.2 hw.2.2.2⟩
  have h := hw.1
  rw [add_apply] at h
  rw [add_apply, smul_apply, smul_eq_mul]
  nlinarith [mul_le_mul_of_nonneg_left h h0, mul_lt_mul_of_pos_left hg.1 (sub_pos.mpr h1)]

theorem Fits.strict {R : Report} {n : ℕ} {W : Mat} (hw : Fits R n W) (h : Checks R)
    (y : D0Continuum) {t : ℝ} (ht : |t| < 1) : Pass (shown R n y + t • W) := by
  have hg : Pass (shown R n y) := (checks_iff R).mp h |>.2 n y
  rcases le_or_gt 0 t with e | e
  · have ha := hw.2 y true
    simp only [sign, if_true, one_smul] at ha
    exact strict_part hg ha e ((le_abs_self _).trans_lt ht)
  · have ha := hw.2 y false
    have hb := strict_part hg ha (neg_nonneg.mpr e.le) (by rwa [abs_of_neg e] at ht)
    simpa [sign, smul_smul] using hb

def joined (n : ℕ) (x y : D0Continuum) (b : Bool) : D0Continuum :=
  embed fun i => if i < n then beta y i else if b then beta x i else !(beta x i)

theorem joined_read (A : ℕ → Mat) (n : ℕ) (x y : D0Continuum) (b : Bool)
    (m : ℕ) (hm : n ≤ m) :
    observed A m (joined n x y b) =
      observed A n y + sign b • (observed A m x - observed A n x) := by
  induction m, hm using Nat.le_induction with
  | base =>
    rw [sub_self, smul_zero, add_zero]
    unfold observed deviation
    refine congrArg (minkowski4 + ·) (Finset.sum_congr rfl ?_)
    intro i hi
    simp [changeAt, joined, Finset.mem_range.mp hi]
  | succ m hm ih =>
    have he : sign (beta (joined n x y b) m) = sign b * sign (beta x m) := by
      cases b <;> cases e : beta x m <;> norm_num [joined, Nat.not_lt.mpr hm, e, sign]
    rw [observed_succ, observed_succ, ih, he, mul_smul, add_sub_right_comm, smul_add, add_assoc]

theorem Possible.fits {R : Report} {n : ℕ} {x : D0Continuum} {W : Mat}
    (hw : Possible R n x W) : Fits R n W := by
  obtain ⟨Q, he, hq, ht⟩ := hw
  have hs := shown_congr (he n le_rfl)
  have hm : (shown R n x + W).IsSymm := by
    ext a b
    rw [transpose_apply]
    apply tendsto_nhds_unique ((continuous_id.matrix_elem b a).continuousAt.tendsto.comp ht)
    apply ((continuous_id.matrix_elem a b).continuousAt.tendsto.comp ht).congr'
    exact Eventually.of_forall fun m => ((paired_symm (decode Q) m x).apply a b).symm
  have hp := (checks_iff Q).mp hq
  refine ⟨?_, ?_⟩
  · have hh : (shown R n x).IsSymm := paired_symm _ _ _
    simpa only [add_sub_cancel_left] using hm.sub hh
  intro y b
  have he' : shown Q = observed (response (shown Q)) := recover hp.1
  have hj (m : ℕ) (hm : n ≤ m) : shown Q m (joined n x y b) =
      shown R n y + sign b • (shown Q m x - shown R n x) := by
    rw [← hs, he']
    exact joined_read _ n x y b m hm
  apply weak_limit (f := fun m => shown Q m (joined n x y b)) _
    (Eventually.of_forall fun m => hp.2 m _)
  have hu := ((ht.sub_const (shown R n x)).const_smul (sign b)).const_add (shown R n y)
  rw [add_sub_cancel_left] at hu
  apply hu.congr'
  filter_upwards [eventually_ge_atTop n] with m h
  exact (hj m h).symm

end D0.Condensed.IncrementMetric.Archive
