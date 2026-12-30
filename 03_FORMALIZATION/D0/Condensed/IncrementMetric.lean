import D0.Condensed.IncrementMetricPrecision
import D0.Condensed.IncrementMetricMissing
import D0.Condensed.IncrementMetricRisk
import D0.Condensed.IncrementMetricControls
import D0.Condensed.IncrementMetricGolden

/-!
# Metric readings from differences on a common carrier
-/

noncomputable section

namespace D0.Condensed.IncrementMetric

open MeasureKernel Filter Topology

variable {p B : ℝ} {T : LightProfinite.{0}} (u : Data p B T)

/-- The endpoint reading from the residual cell of the ten zero-mass towers.
No continuous value on the singleton at infinity is assumed. -/
theorem measure_limit (hp : 0 < p) (h1 : p ≤ 1) (t : T) (a b : Fin 4) :
    Tendsto (fun n => minkowski4 a b -
      (pack hp h1 (u.stream (sym4Index a b))).val.star n t) atTop (𝓝 (u.endpoint t a b)) := by
  simp_rw [← u.measure_read hp h1]
  exact u.tendsto_entry hp h1 t a b

namespace Archive

open D0.Foundation Records

/-- A complete reading from the ten calibrated outputs. Each finite
witness to excessive error uses only finitely many further table entries.
There is no given summability estimate or limiting object. -/
theorem experiment {R : Report} (h : Checks R) :
    let A := response (paired (decode R))
    ∃ v : Data 1 (13/40) D0Continuum,
      (∀ n x, instrument (vecOfSym4 (v.stage n x)) = values R n x) ∧
      (∀ n x a b, let μ := pack zero_lt_one le_rfl (v.stream (sym4Index a b))
        restore (values R n x) a b = minkowski4 a b - μ.val.star n x ∧
        restore (values R n x) a b = minkowski4 a b -
          (Golden.plus zero_lt_one le_rfl μ x n - Golden.minus zero_lt_one le_rfl μ x n)) ∧
      TendstoUniformly v.stage v.endpoint atTop ∧ Continuous v.endpoint ∧
      (∀ x, (v.endpoint x).det ≤ -(27/1600) ∧ Split (v.endpoint x)) ∧
      (∃ cf : CondensedLorentzianCoframe D0Continuum,
        ∀ x, coframeMetric (cf.e x) = v.endpoint x) ∧
      (CommonStage v.endpoint ↔ ∃ n, ∀ i ≥ n, A i = 0) ∧
      ∀ n j, (n = 0 ∨ Records.stage n ≤ j) → j ≤ threshold n → ∀ ε : ℝ,
        (∃ f : ArchivePoints j → Mat, ∀ (x : D0Continuum) (a b : Fin 4),
          |v.endpoint x a b - f (archiveStageProj j x) a b| ≤ ε) ↔
          ∀ k (a b : Fin 4), (∑ i ∈ Finset.range k, |A (n+i) a b|) ≤ ε := by
  intro A
  obtain ⟨v, hv, hi, _, ht, hc, hg, hf⟩ := instrument_limit h
  have he : v.stage = observed A := by
    refine Eq.trans ?_ (recover ((checks_iff R).mp h).1)
    funext n x
    exact (hv n x).trans (restore_values R n x)
  refine ⟨v, hi, ?_, ht, hc, hg, hf, exact_iff zero_lt_one le_rfl he,
    fun _ _ start last ε => residue_iff zero_lt_one le_rfl he start last ε⟩
  intro n x a b μ
  rw [← hv]
  exact ⟨v.measure_read zero_lt_one le_rfl n x a b,
    Golden.metric_read zero_lt_one le_rfl v x n a b⟩

end Archive

end D0.Condensed.IncrementMetric
