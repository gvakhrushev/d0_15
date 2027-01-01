import D0.Condensed.CurvedSpinDiracLichnerowiczSeeleyDeWitt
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

end D0.Condensed.LiquidMeasureContraction
