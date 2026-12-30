import D0.Condensed.MeasureKernelControls
import D0.Condensed.MeasureKernelIntegral
import D0.Condensed.MeasureKernelGolden

/-!
# Zero-mass measures and D0 operations

The tower equivalence is `presheafIso`. The following application takes
a family and a bounded stage of signed measures, produces the unique
integrated tower, and proves compatibility with both D0 golden matrices.
The comparison with condensed measures and the full universal property
are proved separately in MEASURES_RU.md.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open SectionOperator Filter

variable {p q c B : ℝ} {S T : LightProfinite.{0}}

def coord (x : LightLiquidSection p T) (i : ℕ) : C(T, ℝ) :=
  ⟨fun t => x.toFun t i, (continuous_apply i).comp x.continuous_toFun⟩

/-- Convergence on an entire parameter space, separately for each output. -/
def Integrates (μ : StageMass q c S T) (f : LightLiquidSection p S)
    (g : LightLiquidSection p T) : Prop :=
  ∀ i, TendstoUniformly (fun P t => μ.approx (coord f i) P t)
    (fun t => coord g i t) atBot

variable {μ : StageMass q c S T} {f : LightLiquidSection p S} {g : LightLiquidSection p T}

theorem Integrates.unique {g' : LightLiquidSection p T} (h : Integrates μ f g)
    (h' : Integrates μ f g') : g = g' :=
  LightLiquidSection.ext fun t i =>
    tendsto_nhds_unique ((h i).tendsto_at t) ((h' i).tendsto_at t)

open CategoryTheory
open scoped Classical

variable {U : LightProfinite.{0}}

/-- Reindex all finite measures with their original common bound. -/
def StageMass.pullback (r : U ⟶ T) (μ : StageMass q c S T) : StageMass q c S U where
  nonneg := μ.nonneg
  weight P a := (μ.weight P a).comp r.hom.hom
  merge h b t := μ.merge h b (r t)
  bound P t := μ.bound P (r t)

theorem Integrates.pullback (h : Integrates μ f g) (r : U ⟶ T) :
    Integrates (μ.pullback r) f (LightLiquidSection.pullback r g) :=
  fun i => (h i).comp r

/-- The whole moving family of unit measures over a map of probes. -/
def StageMass.dirac (hq : 0 < q) (r : T ⟶ S) : StageMass q 1 S T where
  nonneg := zero_le_one
  weight P a := ⟨fun t => if P.proj (r t) = a then 1 else 0, by
    have ht : Continuous (fun b : P => if b = a then (1 : ℝ) else 0) :=
      continuous_of_discreteTopology
    exact ht.comp (P.proj_continuous.comp r.hom.hom.continuous)⟩
  merge {P Q} h b t := by
    rw [Finset.sum_eq_single (P.proj (r t))]
    · simp
    · intro a _ ha
      simp [Ne.symm ha]
    · simp
  bound P t := by
    rw [Finset.sum_eq_single (P.proj (r t))]
    · simp
    · intro a _ ha
      simp [Ne.symm ha, Real.zero_rpow hq.ne']
    · simp

/-- Integrating along moving Dirac masses actually recovers the pullback. -/
theorem dirac_integrates (hq : 0 < q) (r : T ⟶ S) (x : LightLiquidSection p S) :
    Integrates (StageMass.dirac hq r) x (LightLiquidSection.pullback r x) := by
  intro i
  apply Metric.tendstoUniformly_iff.mpr
  intro ε hε
  obtain ⟨Q, hQ⟩ := small_oscillation (coord x i) hε
  filter_upwards [eventually_le_atBot Q] with P hP
  intro t
  have he : (StageMass.dirac hq r).approx (coord x i) P t =
      coord x i (StageMass.tag P (P.proj (r t))) := by
    simp [StageMass.approx, StageMass.dirac, ite_mul]
  rw [Real.dist_eq, he]
  exact hQ (r t) _ (by
    rw [← DiscreteQuotient.ofLE_proj hP, ← DiscreteQuotient.ofLE_proj hP,
      StageMass.tag_proj])

private theorem approx_add (μ : StageMass q c S T) (u v : C(S, ℝ))
    (P : DiscreteQuotient S) (t : T) :
    μ.approx (u+v) P t = μ.approx u P t + μ.approx v P t := by
  simp [StageMass.approx, mul_add, Finset.sum_add_distrib]

private theorem approx_sub (μ : StageMass q c S T) (u v : C(S, ℝ))
    (P : DiscreteQuotient S) (t : T) :
    μ.approx (u-v) P t = μ.approx u P t - μ.approx v P t := by
  simp [StageMass.approx, mul_sub, Finset.sum_sub_distrib]

theorem Integrates.golden (h : Integrates μ f g) (hp : 0 < p) (h1 : p ≤ 1) :
    Integrates μ (forward hp h1 S f) (forward hp h1 T g) ∧
    Integrates μ (backward hp h1 S f) (backward hp h1 T g) := by
  have hf₁ {X : LightProfinite.{0}} (x : LightLiquidSection p X) (k : ℕ) :
      coord (forward hp h1 X x) (2*k) = coord x (2*k+1) :=
    ContinuousMap.ext fun t => congrArg Prod.fst ((forward_spec hp h1).golden_pair x t k)
  have hf₂ {X : LightProfinite.{0}} (x : LightLiquidSection p X) (k : ℕ) :
      coord (forward hp h1 X x) (2*k+1) = coord x (2*k) + coord x (2*k+1) :=
    ContinuousMap.ext fun t => congrArg Prod.snd ((forward_spec hp h1).golden_pair x t k)
  have hg₁ {X : LightProfinite.{0}} (x : LightLiquidSection p X) (k : ℕ) :
      coord (backward hp h1 X x) (2*k) = coord x (2*k+1) - coord x (2*k) :=
    ContinuousMap.ext fun t => congrArg Prod.fst ((backward_spec hp h1).inverse_pair x t k)
  have hg₂ {X : LightProfinite.{0}} (x : LightLiquidSection p X) (k : ℕ) :
      coord (backward hp h1 X x) (2*k+1) = coord x (2*k) :=
    ContinuousMap.ext fun t => congrArg Prod.snd ((backward_spec hp h1).inverse_pair x t k)
  have parity (i : ℕ) : ∃ k, i = 2*k ∨ i = 2*k+1 := ⟨i/2, by omega⟩
  constructor
  · intro i
    obtain ⟨k, rfl | rfl⟩ := parity i
    · simp only [hf₁]
      exact h _
    · simp only [hf₂, approx_add, ContinuousMap.add_apply]
      exact (h (2*k)).add (h (2*k+1))
  · intro i
    obtain ⟨k, rfl | rfl⟩ := parity i
    · simp only [hg₁, approx_sub, ContinuousMap.sub_apply]
      exact (h (2*k+1)).sub (h (2*k))
    · simp only [hg₂]
      exact h _

/-- The input consists only of finite mass data and an original section.
No limit or output bound is supplied. -/
theorem integrated_kernel (μ : StageMass q c S T) (hq : 0 < q)
    (hqp : q ≤ p) (h1 : p ≤ 1) (f : LightLiquidSection p S)
    (hB : 0 ≤ B) (hf : ∀ s, Bound p B (f.toFun s)) :
    let hp := hq.trans_le hqp
    ∃! ν : Kernel p T,
      Integrates μ f (unpack ν) ∧
      (∀ t n, cost p (ν.val.stage t n) ≤ 2 * (B * c ^ (p/q))) ∧
      Integrates μ (forward hp h1 S f) (unpack (act hp h1 (forward hp h1) ν)) ∧
      Integrates μ (backward hp h1 S f) (unpack (act hp h1 (backward hp h1) ν)) := by
  intro hp
  obtain ⟨g, hg, hlim⟩ := μ.light_integral hq hqp h1 f hB hf
  have h : Integrates μ f g := hlim
  refine ⟨pack hp h1 g, ?_, fun ν hν => ?_⟩
  · simp only [act, unpack_pack]
    exact ⟨h, fun t n => pack_bound hp h1 (x := g) (t := t) (hg t) n, h.golden hp h1⟩
  · rw [← hν.1.unique h, pack_unpack]

end D0.Condensed.MeasureKernel
