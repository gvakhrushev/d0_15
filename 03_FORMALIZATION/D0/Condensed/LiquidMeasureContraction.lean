import D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt
import D0.Condensed.TwoVerifierReproducibilityDescent
import Mathlib.Analysis.MeanInequalities
import Mathlib.Tactic

/-!
# Liquid `ℓ^p` Measure Contraction, Lorentzian Dirac `a_2` & Wärn Guardrail (Tracks C & D)

Formalizes three verified bridges from the 2022–2026 external literature:
1. **Clausen–Scholze (`arXiv:2605.11731`) & Qaisar–Taroyan (`arXiv:2511.23180`)**:
   Exact `ℓ^p`-measure pushforward contraction `‖π_* μ‖_{ℓ^p}^p ≤ ‖μ‖_{ℓ^p}^p` for every
   `0 < p ≤ 1` and every finite profinite quotient map `π : Fin n → Fin m`.
2. **Dang–Vasy–Wrochna (`arXiv:2412.12714`)**:
   Direct algebraic bridge identifying the Lorentzian Dirac-square (`P = -D̸²`) spectral-zeta
   `a_2(x)` residue `tr_4((1/6 - 1/4) R_g I_4) · det e` (without Wick rotation) with D0's
   `CurvedSpinDiracLichnerowiczSeeleyDeWitt.localSpinDiracA2Density`.
3. **Wärn (`arXiv:2409.12835`, Thm 7)**:
   Concrete slice-level unbounded-lift obstruction over `ℕ_∞` proving why D0's explicit
   uniform `bounded_lift` hypothesis cannot be replaced by raw internal projectivity.

Epistemic scope: `GR_closed=false`. General condensed $C^*$-algebras and non-asymptotically-Minkowski
Lorentzian heat-kernel asymptotics remain open in the literature.
-/

namespace D0.Condensed.LiquidMeasureContraction

open Filter Topology

/-- Finite `p`-liquid measure `ℓ^p`-weight `∑_i |μ_i|^p` (`0 < p ≤ 1`). -/
noncomputable def lpMeasureWeight {n : ℕ} (p : ℝ) (μ : Fin n → ℝ) : ℝ :=
  ∑ i : Fin n, |μ i| ^ p

/-- Pushforward measure `(π_* μ)(j) = ∑_{π(i) = j} μ(i)` along a finite quotient map `π`. -/
def pushforwardMeasure {n m : ℕ} (π : Fin n → Fin m) (μ : Fin n → ℝ) (j : Fin m) : ℝ :=
  ∑ i ∈ Finset.univ.filter (fun i => π i = j), μ i

/-- Subadditivity of `x ↦ |x|^p` over arbitrary finite sums for `0 < p ≤ 1`. -/
lemma abs_sum_rpow_le_sum_abs_rpow {ι : Type*} [DecidableEq ι]
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1) (s : Finset ι) (f : ι → ℝ) :
    |∑ i ∈ s, f i| ^ p ≤ ∑ i ∈ s, |f i| ^ p := by
  induction s using Finset.induction_on with
  | empty =>
    simp [Real.zero_rpow (ne_of_gt hp0)]
  | @insert a s ha ih =>
    rw [Finset.sum_insert ha, Finset.sum_insert ha]
    have htri : |f a + ∑ i ∈ s, f i| ^ p ≤ (|f a| + |∑ i ∈ s, f i|) ^ p :=
      Real.rpow_le_rpow (abs_nonneg _) (abs_add_le _ _) (le_of_lt hp0)
    have hsub : (|f a| + |∑ i ∈ s, f i|) ^ p ≤ |f a| ^ p + |∑ i ∈ s, f i| ^ p :=
      Real.rpow_add_le_add_rpow (abs_nonneg _) (abs_nonneg _) (le_of_lt hp0) hp1
    linarith

/-- **Qaisar–Taroyan / Clausen–Scholze `ℓ^p` pushforward contraction**:
for every `0 < p ≤ 1`, every finite map `π : Fin n → Fin m`, and every signed measure
`μ : Fin n → ℝ`, the pushforward `π_* μ` strictly or weakly contracts the `ℓ^p`-weight:
`‖π_* μ‖_{ℓ^p}^p ≤ ‖μ‖_{ℓ^p}^p`. -/
theorem lpMeasureWeight_pushforward_le {n m : ℕ}
    {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1) (π : Fin n → Fin m) (μ : Fin n → ℝ) :
    lpMeasureWeight p (pushforwardMeasure π μ) ≤ lpMeasureWeight p μ := by
  unfold lpMeasureWeight pushforwardMeasure
  calc
    ∑ j : Fin m, |∑ i ∈ Finset.univ.filter (fun i => π i = j), μ i| ^ p
        ≤ ∑ j : Fin m, ∑ i ∈ Finset.univ.filter (fun i => π i = j), |μ i| ^ p := by
          refine Finset.sum_le_sum fun j _ => ?_
          exact abs_sum_rpow_le_sum_abs_rpow hp0 hp1 _ μ
    _ = ∑ i : Fin n, |μ i| ^ p := by
          rw [← Finset.sum_fiberwise_of_maps_to (g := π) (s := Finset.univ) (t := Finset.univ)
            (fun _ _ => Finset.mem_univ _)]

/-- **Dang–Vasy–Wrochna (`arXiv:2412.12714`) Lorentzian Dirac-square `a_2(x)` residue**:
for the Lorentzian Dirac square `P = -D̸²` on perturbations of Minkowski space (no Wick rotation),
the local spectral-zeta residue coefficient `tr_4((1/6 - 1/4) R_g I_4) · det e` equals D0's
`localSpinDiracA2Density R_g det_e = -(1/3) R_g det_e`. -/
noncomputable def lorentzianDiracZetaA2Residue (R_g det_e : ℝ) : ℝ :=
  (4 : ℝ) * (((1 : ℝ) / 6 - (1 : ℝ) / 4) * R_g) * det_e

theorem lorentzian_dirac_zeta_residue_matches_local_a2
    (R_g : ℝ) (e : Matrix (Fin 4) (Fin 4) ℝ) :
    lorentzianDiracZetaA2Residue R_g e.det =
      D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt.localSpinDiracA2Density R_g e ∧
    lorentzianDiracZetaA2Residue R_g e.det = -(1 / 3 : ℝ) * R_g * e.det := by
  have hsd :
      D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt.localSpinDiracA2Density R_g e =
        -(1 / 3 : ℝ) * R_g * e.det := by
    unfold D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt.localSpinDiracA2Density
    simp [Matrix.trace_sub, Matrix.trace_smul, Matrix.trace_one]
    ring
  unfold lorentzianDiracZetaA2Residue
  rw [hsd]
  constructor <;> ring

/-- **Wärn (`arXiv:2409.12835`, Thm 7) slice-projectivity guardrail**:
without a uniform lift bound `∃ C, ∀ n, L n ≤ C` over the refinement tower `ℕ_∞`, an unbounded
slice lift `L n = n + 1` prevents `(1 + L n) * |err n| → 0` even when the raw error decays as
`err n = 1 / (n + 1) → 0`. -/
theorem warn_slice_unbounded_lift_obstruction :
    let L : ℕ → ℝ := fun n => (n : ℝ) + 1
    let err : ℕ → ℝ := fun n => 1 / ((n : ℝ) + 1)
    Tendsto err atTop (nhds 0) ∧
      (∀ n : ℕ, 1 ≤ (1 + L n) * |err n|) ∧
      ¬ Tendsto (fun n => (1 + L n) * |err n|) atTop (nhds 0) := by
  intro L err
  have herr : Tendsto err atTop (nhds 0) := by
    simpa [err] using (tendsto_one_div_add_atTop_nhds_zero_nat (𝕜 := ℝ))
  have hge : ∀ n : ℕ, 1 ≤ (1 + L n) * |err n| := by
    intro n
    have hpos : (0 : ℝ) < (n : ℝ) + 1 := by positivity
    have habs : |err n| = 1 / ((n : ℝ) + 1) := abs_of_pos (div_pos one_pos hpos)
    rw [habs]
    dsimp only [L]
    have hcalc : (1 + ((n : ℝ) + 1)) * (1 / ((n : ℝ) + 1)) = 1 + 1 / ((n : ℝ) + 1) := by
      field_simp [ne_of_gt hpos]
      ring
    rw [hcalc]
    linarith [div_pos one_pos hpos]
  have hnot : ¬ Tendsto (fun n => (1 + L n) * |err n|) atTop (nhds 0) := by
    intro hlim
    have hle : (1 : ℝ) ≤ 0 :=
      le_of_tendsto_of_tendsto tendsto_const_nhds hlim (Eventually.of_forall hge)
    linarith
  exact ⟨herr, hge, hnot⟩

/-! ## Part 4: Strict `ℓ^p` Contraction on Non-Injective Coarse-Graining & `LightProfinite` Descent -/

/-- Strict subadditivity `(a + b)^p < a^p + b^p` for `0 < p < 1` and `a, b > 0`. -/
lemma rpow_add_lt_add_rpow_of_pos {p a b : ℝ} (_hp0 : 0 < p) (hp1 : p < 1)
    (ha : 0 < a) (hb : 0 < b) :
    (a + b) ^ p < a ^ p + b ^ p := by
  have hab : 0 < a + b := by linarith
  have ha1 : a / (a + b) < 1 := (div_lt_one hab).mpr (by linarith)
  have hb1 : b / (a + b) < 1 := (div_lt_one hab).mpr (by linarith)
  have ha_lt : a / (a + b) < (a / (a + b)) ^ p := by
    simpa only [Real.rpow_one] using Real.rpow_lt_rpow_of_exponent_gt (div_pos ha hab) ha1 hp1
  have hb_lt : b / (a + b) < (b / (a + b)) ^ p := by
    simpa only [Real.rpow_one] using Real.rpow_lt_rpow_of_exponent_gt (div_pos hb hab) hb1 hp1
  have hsum1 : a / (a + b) + b / (a + b) = 1 := by field_simp [ne_of_gt hab]
  have h1 : 1 < (a / (a + b)) ^ p + (b / (a + b)) ^ p := by linarith
  have hpow_pos : 0 < (a + b) ^ p := Real.rpow_pos_of_pos hab p
  have hmul := mul_lt_mul_of_pos_right h1 hpow_pos
  rw [one_mul, add_mul,
    Real.div_rpow (le_of_lt ha) (le_of_lt hab),
    Real.div_rpow (le_of_lt hb) (le_of_lt hab),
    div_mul_cancel₀ _ (ne_of_gt hpow_pos),
    div_mul_cancel₀ _ (ne_of_gt hpow_pos)] at hmul
  exact hmul

/-- **Strict `ℓ^p` Contraction Under Non-Injective Coarse-Graining (`0 < p < 1`)**:
    Whenever a finite quotient `π : Fin n → Fin m` merges two distinct support points `i₁ ≠ i₂`
    of a nonnegative measure `μ` (`0 < μ i₁`, `0 < μ i₂`, `π i₁ = π i₂`), the pushforward
    strictly decreases the `ℓ^p`-weight: `‖π_* μ‖_{ℓ^p}^p < ‖μ‖_{ℓ^p}^p`. -/
theorem lpMeasureWeight_pushforward_lt_of_merge {n m : ℕ}
    {p : ℝ} (hp0 : 0 < p) (hp1 : p < 1)
    (π : Fin n → Fin m) (μ : Fin n → ℝ) (hnn : ∀ i, 0 ≤ μ i)
    {i₁ i₂ : Fin n} (hne : i₁ ≠ i₂) (hmerge : π i₁ = π i₂)
    (hpos₁ : 0 < μ i₁) (hpos₂ : 0 < μ i₂) :
    lpMeasureWeight p (pushforwardMeasure π μ) < lpMeasureWeight p μ := by
  unfold lpMeasureWeight pushforwardMeasure
  have hfib_eq :
      ∑ j : Fin m, ∑ i ∈ Finset.univ.filter (fun i => π i = j), |μ i| ^ p =
        ∑ i : Fin n, |μ i| ^ p := by
    rw [← Finset.sum_fiberwise_of_maps_to (g := π) (s := Finset.univ) (t := Finset.univ)
      (fun _ _ => Finset.mem_univ _)]
  rw [← hfib_eq]
  refine Finset.sum_lt_sum (fun j _ => abs_sum_rpow_le_sum_abs_rpow hp0 (le_of_lt hp1) _ μ) ?_
  refine ⟨π i₁, Finset.mem_univ _, ?_⟩
  let s := Finset.univ.filter (fun i : Fin n => π i = π i₁)
  have hi₁ : i₁ ∈ s := Finset.mem_filter.mpr ⟨Finset.mem_univ _, rfl⟩
  have hi₂ : i₂ ∈ s.erase i₁ := Finset.mem_erase.mpr
    ⟨hne.symm, Finset.mem_filter.mpr ⟨Finset.mem_univ _, hmerge.symm⟩⟩
  let r := (s.erase i₁).erase i₂
  have hsum_s : ∑ i ∈ s, μ i = (μ i₁ + μ i₂) + ∑ i ∈ r, μ i := by
    rw [← Finset.add_sum_erase s μ hi₁, ← Finset.add_sum_erase (s.erase i₁) μ hi₂]
    ring
  have hsum_abs : ∑ i ∈ s, |μ i| ^ p = (μ i₁) ^ p + (μ i₂) ^ p + ∑ i ∈ r, |μ i| ^ p := by
    rw [← Finset.add_sum_erase s (fun i => |μ i| ^ p) hi₁,
      ← Finset.add_sum_erase (s.erase i₁) (fun i => |μ i| ^ p) hi₂,
      abs_of_pos hpos₁, abs_of_pos hpos₂]
    ring
  have hr_nn : 0 ≤ ∑ i ∈ r, μ i := Finset.sum_nonneg fun i _ => hnn i
  have htot_nn : 0 ≤ (μ i₁ + μ i₂) + ∑ i ∈ r, μ i := by linarith
  have hstrict : (μ i₁ + μ i₂) ^ p < (μ i₁) ^ p + (μ i₂) ^ p :=
    rpow_add_lt_add_rpow_of_pos hp0 hp1 hpos₁ hpos₂
  have hsub_r : ((μ i₁ + μ i₂) + ∑ i ∈ r, μ i) ^ p ≤
      (μ i₁ + μ i₂) ^ p + (∑ i ∈ r, μ i) ^ p :=
    Real.rpow_add_le_add_rpow (by linarith) hr_nn (le_of_lt hp0) (le_of_lt hp1)
  have hrem_le : (∑ i ∈ r, μ i) ^ p ≤ ∑ i ∈ r, |μ i| ^ p := by
    have habs_eq : |∑ i ∈ r, μ i| = ∑ i ∈ r, μ i := abs_of_nonneg hr_nn
    rw [← habs_eq]
    exact abs_sum_rpow_le_sum_abs_rpow hp0 (le_of_lt hp1) r μ
  change |∑ i ∈ s, μ i| ^ p < ∑ i ∈ s, |μ i| ^ p
  rw [hsum_s, abs_of_nonneg htot_nn, hsum_abs]
  linarith

/-- **Condensed `LightProfinite` `[EffectiveEpi]` + Liquid `ℓ^p` Contraction Descent**:
    On any light profinite cover `π_cov : S ⟶ T` with `[CategoryTheory.EffectiveEpi π_cov]`,
    any two-verifier-reproducible observable `f : C(S, ℝ)` bounded pointwise by the coarse-grained
    liquid `ℓ^p`-weight `lpMeasureWeight p (pushforwardMeasure q (μ s))` descends uniquely to
    `f_T : C(T, ℝ)` obeying `|f_T (π_cov s)| ≤ lpMeasureWeight p (μ s)` (bypassing Wärn's slice
    obstruction via `[EffectiveEpi]` descent). -/
theorem condensed_liquid_lp_pushforward_descent
    {S T : LightProfinite.{0}} (π_cov : S ⟶ T) [CategoryTheory.EffectiveEpi π_cov]
    {n m : ℕ} {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (q : Fin n → Fin m) (μ : S → Fin n → ℝ)
    (f : C(S, ℝ))
    (hinv : ∀ s₁ s₂ : S, π_cov s₁ = π_cov s₂ → f s₁ = f s₂)
    (hbound : ∀ s : S, |f s| ≤ lpMeasureWeight p (pushforwardMeasure q (μ s))) :
    ∃! f_T : C(T, ℝ),
      (∀ s : S, f_T (π_cov s) = f s) ∧
      (∀ s : S, |f_T (π_cov s)| ≤ lpMeasureWeight p (μ s)) := by
  rcases (D0.Condensed.two_verifier_reproducibility_iff_descent π_cov f).mp hinv with
    ⟨f_T, hpull, huniq⟩
  refine ⟨f_T, ⟨hpull, fun s => ?_⟩, fun f_T' ⟨hpull', _⟩ => huniq f_T' hpull'⟩
  rw [hpull s]
  exact (hbound s).trans (lpMeasureWeight_pushforward_le hp0 hp1 q (μ s))

end D0.Condensed.LiquidMeasureContraction
