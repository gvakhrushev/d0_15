import D0.Condensed.IncrementMetricDescent
import D0.Condensed.IncrementMetricMinimal

/-!
# An infinite archive realization at the extremal budget

All finite comparisons are strict. The first spatial coefficient uses the
entire derived budget in the limit. In particular, the original sufficient
condition 4r < 1 cannot certify this example.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records SectionOperator Matrix Filter Topology

/-- Choose an extremizer of the first diagonal reconstruction formula. -/
def sample : Mat :=
  !![-1/4, 0, 1/70, -1/70;
     0, 13/40, -1/50, -1/50;
     1/70, -1/50, 41/200, 1/50;
     -1/70, -1/50, 1/50, 41/200]

theorem sample_symm : sample.IsSymm := by
  ext i j
  fin_cases i <;> fin_cases j <;> rfl

theorem sample_nine : nine sample (fun z => |z| ≤ 1) := by
  simp only [nine, rays, beam_eq sample_symm]
  norm_num [show sample 0 0 = -1/4 by rfl, show sample 0 1 = 0 by rfl,
    show sample 0 2 = 1/70 by rfl, show sample 0 3 = -1/70 by rfl,
    show sample 1 1 = 13/40 by rfl, show sample 2 2 = 41/200 by rfl,
    show sample 3 3 = 41/200 by rfl, show sample 1 2 = -1/50 by rfl,
    show sample 2 3 = 1/50 by rfl, show sample 3 1 = -1/50 by rfl]

theorem sample_ray {s : ℝ} (hs : |s| < 1) {v : Vec}
    (hm : q minkowski4 v = 1) (hc : |q sample v| ≤ 1) :
    0 < q (minkowski4 + s • sample) v := by
  rw [q_add, hm, q_smul]
  have ht : |s * q sample v| < 1 := by
    rw [abs_mul]
    exact (mul_le_of_le_one_right (abs_nonneg _) hc).trans_lt hs
  linarith [(abs_lt.mp ht).1]

theorem sample_pass {s : ℝ} (hs : |s| < 1) : Pass (minkowski4 + s • sample) := by
  have h {i j : Fin 4} (hm : rays minkowski4 i j (· = 1))
      (hc : rays sample i j (fun z => |z| ≤ 1)) :
      rays (minkowski4 + s • sample) i j (0 < ·) :=
    ⟨sample_ray hs hm.1 hc.1, sample_ray hs hm.2.1 hc.2.1, sample_ray hs hm.2.2 hc.2.2⟩
  refine ⟨?_, h background.1 sample_nine.1, h background.2.1 sample_nine.2.1,
    h background.2.2 sample_nine.2.2⟩
  rw [add_apply, smul_apply, smul_eq_mul, show sample 0 0 = -1/4 by rfl,
    show minkowski4 0 0 = -1 by rfl]
  linarith [(abs_lt.mp hs).1]

def signal (i : ℕ) : Mat := weight i • sample

theorem signal_symm (i : ℕ) : (signal i).IsSymm := sample_symm.smul _

theorem signal_pass (n : ℕ) (x : D0Continuum) : Pass (observed signal n x) := by
  unfold signal
  rw [observed_dyadic]
  exact sample_pass (amount_small n x)

def exampleData : Data 1 (13/40) D0Continuum :=
  tower (by norm_num) (tests_budget signal_symm signal_pass)

theorem example_stage (n : ℕ) (x : D0Continuum) :
    exampleData.stage n x = minkowski4 + amount n x • sample :=
  (tower_stage _ _ signal_symm n x).trans (observed_dyadic sample n x)

theorem example_uniform : exampleData.UniformTails :=
  tower_uniform _ (tests_budget signal_symm signal_pass)

/-- No limiting matrix or budget is passed in. -/
theorem example_geometry :
    Continuous exampleData.endpoint ∧
    (∀ x, (exampleData.endpoint x).det ≤ -(27/1600) ∧ Split (exampleData.endpoint x)) ∧
    ∃ cf : CondensedLorentzianCoframe D0Continuum,
      ∀ x, coframeMetric (cf.e x) = exampleData.endpoint x := by
  have hr : 3 * (13/40 : ℝ) ^ ((1 : ℝ)⁻¹) < 1 := by norm_num
  refine ⟨exampleData.continuous_endpoint zero_lt_one le_rfl example_uniform, ?_,
    exampleData.limitFrame zero_lt_one le_rfl hr example_uniform,
    exampleData.limitFrame_metric zero_lt_one le_rfl hr example_uniform⟩
  intro x
  have hv := exampleData.sharp_limit zero_lt_one le_rfl hr x
  exact ⟨by convert hv.2.1 using 1; norm_num, hv.2.2.2.1⟩

theorem dyadic_zero : Tendsto (fun n : ℕ => (1/2 : ℝ)^n) atTop (𝓝 0) :=
  tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)

theorem sample_limit {x : D0Continuum} {s : ℝ}
    (h : Tendsto (fun n => amount n x) atTop (𝓝 s)) :
    exampleData.endpoint x = minkowski4 + s • sample := by
  ext i j
  apply tendsto_nhds_unique (exampleData.tendsto_entry zero_lt_one le_rfl x i j)
  simp_rw [example_stage, add_apply, smul_apply, smul_eq_mul]
  exact tendsto_const_nhds.add (h.mul_const _)

theorem sample_attains :
    exampleData.endpoint allA = minkowski4 + sample ∧
      (∀ B, (∀ n x, Near (observed signal n x) B) → 13/40 ≤ B) := by
  have h : exampleData.endpoint allA = minkowski4 + sample := by
    have ht : Tendsto (fun n => amount n allA) atTop (𝓝 1) := by
      simpa only [amount_allA, sub_zero] using dyadic_zero.const_sub 1
    simpa only [one_smul] using sample_limit ht
  refine ⟨h, ?_⟩
  intro B hb
  have he := le_of_tendsto
    ((exampleData.tendsto_entry zero_lt_one le_rfl allA 1 1).sub_const (minkowski4 1 1)).abs
    (b := B) (Eventually.of_forall fun n => by
      rw [example_stage, ← observed_dyadic]
      exact hb n allA 1 1)
  rw [h, add_apply, add_sub_cancel_left, show sample 1 1 = 13/40 by rfl,
    abs_of_nonneg (by norm_num : (0 : ℝ) ≤ 13/40)] at he
  exact he

end D0.Condensed.IncrementMetric.Archive
