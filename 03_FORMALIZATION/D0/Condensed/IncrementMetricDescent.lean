import D0.Condensed.IncrementMetricProbes
import D0.Condensed.CondensedLorentzianDescent

/-!
# A finite observational sufficient condition on the actual archive

Only finite signed tests enter the application. The ten streams, a budget,
uniform tails, the coframe and the unique descended field are outputs.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open CategoryTheory Matrix Filter Topology

namespace Data

variable {p B : ℝ} {S T : LightProfinite.{0}} (u : Data p B S)

def limitFrame (hp : 0 < p) (h1 : p ≤ 1) (hr : 3 * B^p⁻¹ < 1)
    (hu : u.UniformTails) : CondensedLorentzianCoframe S where
  e := ⟨fun s => frame (u.endpoint s), u.frame_continuous hp h1 hr hu⟩
  nondeg s := (u.sharp_limit hp h1 hr s).2.2.2.2.2.ne'

theorem limitFrame_metric (hp : 0 < p) (h1 : p ≤ 1) (hr : 3 * B^p⁻¹ < 1)
    (hu : u.UniformTails) (s : S) :
    coframeMetric ((u.limitFrame hp h1 hr hu).e s) = u.endpoint s :=
  (u.sharp_limit hp h1 hr s).2.2.2.2.1

/-- The fiber equality needed by Track 29 follows already at finite stages.
No equality of a chosen frame on fibers needs to be specified. -/
theorem descend (hp : 0 < p) (h1 : p ≤ 1) (hr : 3 * B^p⁻¹ < 1)
    (hu : u.UniformTails) (π : S ⟶ T) [EffectiveEpi π]
    (hf : ∀ n x y, π x = π y → u.stage n x = u.stage n y) :
    ∃! G : C(T, Mat), (∀ x : S, G (π x) = u.endpoint x) ∧
      ∀ t : T, (G t).IsSymm ∧ (G t).det < 0 := by
  have he (x y : S) (hxy : π x = π y) : u.endpoint x = u.endpoint y := by
    ext i j
    exact tendsto_nhds_unique (u.tendsto_entry hp h1 x i j)
      ((u.tendsto_entry hp h1 y i j).congr' (Eventually.of_forall fun n =>
        congrArg (fun A : Mat => A i j) (hf n x y hxy).symm))
  have hd := condensed_lorentzian_effectiveEpi_descent π (u.limitFrame hp h1 hr hu)
    (by intro x y hxy; rw [u.limitFrame_metric, u.limitFrame_metric, he x y hxy])
  simpa only [u.limitFrame_metric] using hd

end Data

namespace Archive

open D0.Foundation Records SectionOperator VerificationCore
  EmpiricalTheoryFactorization VerifiabilityNecessity

def project : D0Continuum ⟶ LightProfinite.of History :=
  CompHausLike.ofHom _ ⟨beta, continuous_beta⟩

theorem effective : EffectiveEpi project :=
  (LightProfinite.effectiveEpi_iff_surjective project).mpr beta_onto

variable {A : ℕ → Mat}

/-- All operations below use the same ten finite comparisons.
The stronger radius matters since 4 * (13/40) exceeds 1. -/
theorem comparison_limit (hs : ∀ i, (A i).IsSymm) (h : ∀ n x, Pass (observed A n x)) :
    ∃ u : Data 1 (13/40) D0Continuum,
      (∀ n, u.stage n = observed A n) ∧
      (∀ n, ReadsAt (Records.stage n) (u.stage n)) ∧
      u.UniformTails ∧ TendstoUniformly (observed A) u.endpoint atTop ∧
      (∀ x, (u.endpoint x).IsSymm ∧ (u.endpoint x).det ≤ -(27/1600) ∧ Split (u.endpoint x)) ∧
      (∃ cf : CondensedLorentzianCoframe D0Continuum,
        ∀ x, coframeMetric (cf.e x) = u.endpoint x) ∧
      ∃! G : C(History, Mat), (∀ x, G (beta x) = u.endpoint x) ∧
        ∀ s, (G s).IsSymm ∧ (G s).det < 0 := by
  have hb := tests_budget hs h
  have hB : (0 : ℝ) ≤ 13/40 := by norm_num
  let u := tower hB hb
  have hu : u.UniformTails := tower_uniform hB hb
  have hr : 3 * (13/40 : ℝ)^((1 : ℝ)⁻¹) < 1 := by norm_num
  have he (n : ℕ) : u.stage n = observed A n := funext (tower_stage hB hb hs n)
  have ht : u.stage = observed A := funext he
  refine ⟨u, he, (fun n => (he n).symm ▸ observed_reads A n), hu, ?_, ?_,
    ⟨u.limitFrame zero_lt_one le_rfl hr hu, u.limitFrame_metric zero_lt_one le_rfl hr hu⟩, ?_⟩
  · rw [← ht]
    exact u.uniform_stage zero_lt_one le_rfl hu
  · intro x
    have hv := u.sharp_limit zero_lt_one le_rfl hr x
    exact ⟨hv.1, by convert hv.2.1 using 1; norm_num, hv.2.2.2.1⟩
  · letI := effective
    apply u.descend zero_lt_one le_rfl hr hu project
    intro n x y hxy
    change beta x = beta y at hxy
    rw [he]
    simp only [observed, deviation, changeAt, hxy]

/-- If the two limits differ, every represented comparison on this
archive reader must retain the distinction, on every catalogue. -/
theorem forced_comparison (G : C(History, Mat))
    (E : TheoryVerification (archiveReader liftDrop).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) (x y : D0Continuum)
    (hd : G (beta x) ≠ G (beta y)) :
    E.protocol.compare l c (representedRecord E x) (representedRecord E y) = true := by
  apply (representedComparison_iff E l c x y).mpr
  intro he
  exact hd (congrArg G ((archive_profile_eq_iff liftDrop liftDrop_law x y).mp he))

end Archive

end D0.Condensed.IncrementMetric
