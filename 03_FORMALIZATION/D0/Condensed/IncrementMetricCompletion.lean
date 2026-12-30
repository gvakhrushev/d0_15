import D0.Condensed.IncrementMetricLimit

/-!
# All completions of a finite observation

The competing families agree on the entire observed probe. Every matrix
in the coordinate box is attained at the chosen point by a continuous
continuation with just one more possibly nonzero increment.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Data

open CategoryTheory Matrix Filter Topology SectionOperator

variable {p B : ℝ} {T : LightProfinite.{0}} (u : Data p B T)

theorem stage_congr {v : Data p B T} {n : ℕ} (h : v.x n = u.x n) (t : T) :
    v.stage n t = u.stage n t := by
  rw [v.finite_read, u.finite_read, h]

theorem radius_congr {v : Data p B T} {n : ℕ} (h : v.x n = u.x n) (t : T) (c : Fin 10) :
    v.radius n t c = u.radius n t c := by
  rw [radius, radius, v.spent_read, u.spent_read, h]

/-- Keep the prefix, deposit the proposed change at n, then stop. -/
def patch (n : ℕ) (z : T → Sym4Vec) (t : T) (i : ℕ) (c : Fin 10) : ℝ :=
  if i < n then (u.stream c).toFun t i else if i = n then z t c else 0

variable (hp : 0 < p) (n : ℕ) (z : T → Sym4Vec)
  (hc : ∀ c, Continuous (fun t => z t c))
  (hz : ∀ t c, |z t c| ≤ u.radius n t c)

include hp hz in
theorem patch_bound (t : T) (c : Fin 10) : Bound p B (fun i => u.patch n z t i c) := by
  intro m
  have hpreCost (k : ℕ) (hk : k ≤ n) :
      ∑ i ∈ Finset.range k, |u.patch n z t i c| ^ p = u.spent k t c := by
    apply Finset.sum_congr rfl
    intro i hi
    rw [patch, if_pos (lt_of_lt_of_le (Finset.mem_range.mp hi) hk)]
  by_cases hm : m ≤ n
  · rw [hpreCost m hm]
    exact u.spent_le m t c
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le (show n+1 ≤ m by omega)
  rw [Finset.sum_range_add, Finset.sum_range_succ, hpreCost n le_rfl]
  have hf (i : ℕ) : |u.patch n z t (n+1+i) c| ^ p = 0 := by
    rw [patch, if_neg (by omega), if_neg (by omega), abs_zero, Real.zero_rpow hp.ne']
  simp only [hf, Finset.sum_const_zero, add_zero]
  rw [patch, if_neg (lt_irrefl n), if_pos rfl, add_comm, ← le_sub_iff_add_le,
    ← u.radius_pow hp n t c]
  exact Real.rpow_le_rpow (abs_nonneg _) (hz t c) hp.le

def splice (hp : 0 < p) (n : ℕ) (z : T → Sym4Vec)
    (hc : ∀ c, Continuous (fun t => z t c)) (hz : ∀ t c, |z t c| ≤ u.radius n t c) :
    Data p B T :=
  ofStreams u.nonneg (u.patch n z) (fun i c => by
    by_cases h : i < n
    · simpa only [patch, if_pos h] using
        (show Continuous (fun t => (u.stream c).toFun t i) from
          (continuous_apply i).comp (u.stream c).continuous_toFun)
    by_cases he : i = n
    · simpa only [patch, if_neg h, if_pos he] using hc c
    · simp only [patch, if_neg h, if_neg he]
      exact continuous_const)
    (u.patch_bound hp n z hz)

theorem splice_x : (u.splice hp n z hc hz).x n = u.x n := by
  ext t i c
  change u.patch n z t i c = _
  rw [patch, if_pos i.isLt]
  exact u.stream_eval t n i c

theorem splice_tail : (u.splice hp n z hc hz).UniformTails := by
  intro c
  apply Metric.tendstoUniformly_iff.mpr
  intro ε hε
  filter_upwards [eventually_gt_atTop n] with m hm
  intro t
  have h : (u.splice hp n z hc hz).tail m t c = 0 := by
    change (∑' i, |u.patch n z t (m+i) c| ^ p) = 0
    have h0 (i : ℕ) : |u.patch n z t (m+i) c| ^ p = 0 := by
      rw [patch, if_neg (by omega), if_neg (by omega), abs_zero, Real.zero_rpow hp.ne']
    simp only [h0, tsum_zero]
  rwa [h, dist_self]

theorem splice_endpoint (h1 : p ≤ 1) (t : T) :
    (u.splice hp n z hc hz).endpoint t = u.stage n t + sym4OfVec (z t) := by
  let v := u.splice hp n z hc hz
  have hpre := u.stage_congr (u.splice_x hp n z hc hz) t
  have hlast : v.inc t n = sym4OfVec (z t) := by
    ext i j
    change u.patch n z t n (sym4Index i j) = _
    rw [patch, if_neg (lt_irrefl n), if_pos rfl]
    rfl
  have hstop (m : ℕ) (hm : n < m) : v.inc t m = 0 := by
    ext i j
    change u.patch n z t m (sym4Index i j) = 0
    rw [patch, if_neg (by omega), if_neg (by omega)]
  ext i j
  apply tendsto_nhds_unique (v.tendsto_entry hp h1 t i j)
  apply tendsto_const_nhds.congr'
  filter_upwards [eventually_gt_atTop n] with m hm
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le (show n+1 ≤ m by omega)
  have he : v.stage (n+1+k) t = u.stage n t + sym4OfVec (z t) := by
    have hf : ∑ i ∈ Finset.range k, v.inc t (n+1+i) = 0 :=
      Finset.sum_eq_zero fun i _ => hstop _ (by omega)
    rw [stage, Finset.sum_range_add, hf, add_zero, Finset.sum_range_succ, hlast,
      ← add_assoc, ← stage, hpre]
  exact congrArg (fun A : Mat => A i j) he.symm

include hp in
/-- Attain any simultaneous symmetric change in the available box at t.
Clipping away from t keeps the entire prefix fixed on the original probe. -/
theorem realize (h1 : p ≤ 1) (t : T) (W : Mat) (hs : W.IsSymm)
    (hw : ∀ a b, |W a b| ≤ u.radius n t (sym4Index a b)) :
    ∃ v : Data p B T, v.x n = u.x n ∧ v.UniformTails ∧ v.endpoint t = u.stage n t + W := by
  let w := vecOfSym4 W
  let z : T → Sym4Vec := fun s c =>
    max (-(u.radius n s c)) (min (w c) (u.radius n s c))
  have hc (c : Fin 10) : Continuous (fun s => z s c) :=
    (u.radius_continuous hp n c).neg.max (continuous_const.min (u.radius_continuous hp n c))
  have hz (s : T) (c : Fin 10) : |z s c| ≤ u.radius n s c :=
    abs_le.mpr ⟨le_max_left _ _, max_le (neg_le_self (u.radius_nonneg _ _ _)) (min_le_right _ _)⟩
  refine ⟨u.splice hp n z hc hz, u.splice_x hp n z hc hz, u.splice_tail hp n z hc hz, ?_⟩
  rw [u.splice_endpoint hp n z hc hz h1 t]
  apply congrArg (u.stage n t + ·)
  ext a b
  have he : w (sym4Index a b) = W a b :=
    congrArg (fun A : Mat => A a b) (sym4OfVec_vecOfSym4 W hs)
  change max _ (min (w (sym4Index a b)) _) = _
  rw [he, min_eq_left (abs_le.mp (hw a b)).2, max_eq_right (abs_le.mp (hw a b)).1]

include hp in
/-- A sharp classification. The forward implication works even when no
uniform-tail assumption is supplied for the competing continuation. -/
theorem reachable_iff (h1 : p ≤ 1) (t : T) (G : Mat) :
    (∃ v : Data p B T, v.x n = u.x n ∧ v.endpoint t = G) ↔
    G.IsSymm ∧ ∀ a b, |G a b - u.stage n t a b| ≤ u.radius n t (sym4Index a b) := by
  constructor
  · rintro ⟨v, hv, rfl⟩
    refine ⟨v.endpoint_symm t, fun a b => ?_⟩
    rw [← u.stage_congr hv t, ← u.radius_congr hv t]
    exact v.prefix_error hp h1 n t a b
  · rintro ⟨hs, hw⟩
    obtain ⟨v, hx, _, he⟩ := u.realize hp n h1 t (G - u.stage n t) (hs.sub (u.stage_symm n t)) hw
    exact ⟨v, hx, he.trans (by abel)⟩

include hp in
/-- Test any reported number against all completions, including an
arbitrary nonlinear rule acting on the retained prefix. -/
theorem minimax_iff (h1 : p ≤ 1) (t : T) (a b : Fin 4) (y ε : ℝ) :
    (∀ v : Data p B T, v.x n = u.x n → v.UniformTails → |y - v.endpoint t a b| ≤ ε) ↔
    |y - u.stage n t a b| + u.radius n t (sym4Index a b) ≤ ε := by
  constructor
  · intro ha
    let Z : Mat := sym4OfVec (u.radius n t)
    have hs : Z.IsSymm := sym4OfVec_isSymm _
    have hz (i j : Fin 4) : |Z i j| ≤ u.radius n t (sym4Index i j) :=
      (abs_of_nonneg (u.radius_nonneg n t _)).le
    obtain ⟨v, hv, hvt, hev⟩ := u.realize hp n h1 t Z hs hz
    obtain ⟨w, hw, hwt, hew⟩ := u.realize hp n h1 t (-Z) hs.neg
      (by intro i j; rw [neg_apply, abs_neg]; exact hz i j)
    have hplus := (abs_le.mp (ha v hv hvt)).1
    have hminus := (abs_le.mp (ha w hw hwt)).2
    rw [hev, add_apply] at hplus
    rw [hew, add_apply, neg_apply] at hminus
    change |y - u.stage n t a b| + Z a b ≤ ε
    rw [← le_sub_iff_add_le, abs_le]
    constructor <;> linarith
  · intro he v hv _
    have h := v.prefix_error hp h1 n t a b
    rw [u.stage_congr hv, u.radius_congr hv] at h
    rw [abs_sub_comm] at h
    exact (abs_sub_le y (u.stage n t a b) _).trans ((add_le_add le_rfl h).trans he)

include hp in
/-- There is only one answer with the smallest worst-case error. -/
theorem forced_reading (h1 : p ≤ 1) (t : T) (a b : Fin 4) (y : ℝ) :
    (∀ v : Data p B T, v.x n = u.x n → v.UniformTails →
      |y - v.endpoint t a b| ≤ u.radius n t (sym4Index a b)) ↔ y = u.stage n t a b := by
  rw [u.minimax_iff hp n h1, add_le_iff_nonpos_left, abs_nonpos_iff, sub_eq_zero]

end D0.Condensed.IncrementMetric.Data
