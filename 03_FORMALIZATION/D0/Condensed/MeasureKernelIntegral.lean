import D0.Condensed.MeasureKernelEstimates
import Mathlib.Topology.DiscreteQuotient
import Mathlib.Topology.ContinuousMap.Compact
import Mathlib.Topology.UniformSpace.CompactConvergence

/-!
# Uniform integration on a bounded stage

S may be any profinite space. The parameter T can be a light probe
or the whole compact stage of measures. An inequality P ≤ Q means
that P refines Q. Thus the net of tagged sums converges atBot.
-/

noncomputable section

namespace D0.Condensed.MeasureKernel

open SectionOperator Filter Topology DiscreteQuotient
open scoped Classical

variable {S T : Type*} [TopologicalSpace S] [CompactSpace S] [TopologicalSpace T]
    {q p B c : ℝ}

local instance quotientFintype (P : DiscreteQuotient S) : Fintype P := Fintype.ofFinite P

/-- The discrete quotients separate points. Compactness gives one quotient
separating every pair with a prescribed positive oscillation. -/
theorem small_oscillation [T2Space S] [TotallyDisconnectedSpace S] (u : C(S, ℝ))
    {d : ℝ} (hd : 0 < d) :
    ∃ P : DiscreteQuotient S, ∀ x y, P.proj x = P.proj y → |u x - u y| < d := by
  let K : Set (S × S) := {z | d ≤ |u z.1 - u z.2|}
  have hK : IsCompact K :=
    (isClosed_le continuous_const
      ((u.continuous.comp continuous_fst).sub (u.continuous.comp continuous_snd)).abs).isCompact
  let U (P : DiscreteQuotient S) : Set (S × S) := {z | P.proj z.1 ≠ P.proj z.2}
  have ho (P : DiscreteQuotient S) : IsOpen (U P) :=
    isOpen_ne_fun (P.proj_continuous.comp continuous_fst)
      (P.proj_continuous.comp continuous_snd)
  have hcover : K ⊆ ⋃ P, U P := by
    rintro ⟨x, y⟩ hxy
    apply Set.mem_iUnion.mpr
    change ∃ P : DiscreteQuotient S, P.proj x ≠ P.proj y
    by_contra! h
    obtain rfl := eq_of_forall_proj_eq h
    exact hd.not_ge (by simpa [K] using hxy)
  have hmono {P Q : DiscreteQuotient S} (h : P ≤ Q) : U Q ⊆ U P := by
    intro z hz he
    exact hz (congrArg (ofLE h) he)
  obtain ⟨P, hP⟩ := hK.elim_directed_cover U ho hcover
    (fun A B => ⟨A ⊓ B, hmono inf_le_left, hmono inf_le_right⟩)
  exact ⟨P, fun x y he => lt_of_not_ge fun h => hP (show (x, y) ∈ K from h) he⟩

/-- Signed weights on every finite quotient, with the genuine fiber sum
rule for refinements. The bound is on the whole parameter space. -/
structure StageMass (q c : ℝ) (S T : Type*) [TopologicalSpace S] [CompactSpace S]
    [TopologicalSpace T] where
  nonneg : 0 ≤ c
  weight : ∀ P : DiscreteQuotient S, P → C(T, ℝ)
  merge : ∀ {P Q : DiscreteQuotient S} (h : P ≤ Q) (b : Q) (t : T),
    (∑ a : P, if ofLE h a = b then weight P a t else 0) = weight Q b t
  bound : ∀ (P : DiscreteQuotient S) (t : T), ∑ a : P, |weight P a t| ^ q ≤ c

namespace StageMass

def tag (P : DiscreteQuotient S) (a : P) : S := (P.proj_surjective a).choose

omit [CompactSpace S] in
theorem tag_proj (P : DiscreteQuotient S) (a : P) : P.proj (tag P a) = a :=
  (P.proj_surjective a).choose_spec

theorem merge_test (μ : StageMass q c S T) {P Q : DiscreteQuotient S} (h : P ≤ Q)
    (v : Q → ℝ) (t : T) :
    ∑ a : P, μ.weight P a t * v (ofLE h a) = ∑ b : Q, μ.weight Q b t * v b := by
  simp_rw [← μ.merge h _ t, Finset.sum_mul]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro a _
  simp [ite_mul]

/-- A finite sum of continuous functions of the masses, with fixed tags. -/
def approx (μ : StageMass q c S T) (u : C(S, ℝ)) (P : DiscreteQuotient S) : C(T, ℝ) where
  toFun t := ∑ a : P, μ.weight P a t * u (tag P a)
  continuous_toFun := continuous_finsetSum _ fun a _ =>
    (μ.weight P a).continuous.mul continuous_const

variable [CompactSpace T]

theorem refinement_error (μ : StageMass q c S T) (hq : 0 < q) (h1 : q ≤ 1) (u : C(S, ℝ))
    {P Q : DiscreteQuotient S} (h : P ≤ Q) {d : ℝ} (hd : 0 ≤ d)
    (hosc : ∀ x y, Q.proj x = Q.proj y → |u x - u y| < d) :
    dist (μ.approx u P) (μ.approx u Q) ≤ c ^ q⁻¹ * d := by
  have hc := μ.nonneg
  apply (ContinuousMap.dist_le (by positivity)).mpr
  intro t
  rw [Real.dist_eq]
  change |(∑ a : P, μ.weight P a t * u (tag P a)) -
    ∑ b : Q, μ.weight Q b t * u (tag Q b)| ≤ _
  rw [← μ.merge_test h (fun b => u (tag Q b)) t]
  refine tagged_error hq h1 (μ.bound P t) hd (fun a => (hosc _ _ ?_).le)
  rw [tag_proj, ← ofLE_proj h, tag_proj]

variable [T2Space S] [TotallyDisconnectedSpace S]

/-- Completeness is used in C(T,ℝ), one output coordinate at a time. -/
theorem uniform_integral (μ : StageMass q c S T) (hq : 0 < q) (h1 : q ≤ 1) (u : C(S, ℝ)) :
    ∃ g : C(T, ℝ), TendstoUniformly (fun P t => μ.approx u P t) g atBot := by
  let v (P : (DiscreteQuotient S)ᵒᵈ) := μ.approx u (OrderDual.ofDual P)
  have hv : CauchySeq v := by
    apply Metric.cauchySeq_iff'.mpr
    intro ε hε
    have hc := μ.nonneg
    let d := ε / (c ^ q⁻¹ + 1)
    have hd : 0 < d := by unfold d; positivity
    obtain ⟨Q, hQ⟩ := small_oscillation u hd
    refine ⟨OrderDual.toDual Q, fun P h => ?_⟩
    have he : (c ^ q⁻¹ + 1) * d = ε := mul_div_cancel₀ ε (by positivity)
    exact (μ.refinement_error hq h1 u (show OrderDual.ofDual P ≤ Q from h) hd.le hQ).trans_lt
      ((mul_lt_mul_of_pos_right (lt_add_one _) hd).trans_eq he)
  obtain ⟨g, hg⟩ := cauchySeq_tendsto_of_complete hv
  exact ⟨g, ContinuousMap.tendsto_iff_tendstoUniformly.mp
    (show Tendsto (μ.approx u) atBot (𝓝 g) from hg)⟩

/-- Simultaneous passage of all finite p-estimates. No vector norm limit
and no uniform smallness of the input tails is required. -/
theorem integrate (μ : StageMass q c S T) (hq : 0 < q) (hqp : q ≤ p) (h1 : p ≤ 1)
    (f : ℕ → C(S, ℝ)) (hB : 0 ≤ B) (hf : ∀ s, Bound p B (fun i => f i s)) :
    ∃ g : ℕ → C(T, ℝ),
      (∀ i, TendstoUniformly (fun P t => μ.approx (f i) P t) (g i) atBot) ∧
      ∀ t, Bound p (B * c ^ (p/q)) (fun i => g i t) := by
  choose g hg using fun i => μ.uniform_integral hq (hqp.trans h1) (f i)
  refine ⟨g, hg, fun t n => ?_⟩
  refine le_of_tendsto (tendsto_finsetSum (Finset.range n)
    fun i _ => ((hg i).tendsto_at t).abs.rpow_const (p := p) (.inr (hq.trans_le hqp).le)) ?_
  exact Eventually.of_forall fun P =>
    tagged_bound hq hqp h1 hB (μ.bound P t)
      (f := fun a i => f i (tag P a)) (fun a => hf (tag P a)) n

theorem light_integral {X Y : LightProfinite.{0}} (μ : StageMass q c X Y)
    (hq : 0 < q) (hqp : q ≤ p) (h1 : p ≤ 1) (f : LightLiquidSection p X)
    (hB : 0 ≤ B) (hf : ∀ x, Bound p B (f.toFun x)) :
    ∃ g : LightLiquidSection p Y, (∀ y, Bound p (B * c ^ (p/q)) (g.toFun y)) ∧
      ∀ i, TendstoUniformly
        (fun (P : DiscreteQuotient X) y =>
          ∑ a : P, μ.weight P a y * f.toFun (tag P a) i)
        (fun y => g.toFun y i) atBot := by
  let u (i : ℕ) : C(X, ℝ) :=
    ⟨fun x => f.toFun x i, (continuous_apply i).comp f.continuous_toFun⟩
  obtain ⟨g, hg, hb⟩ := μ.integrate hq hqp h1 u hB hf
  have hc := μ.nonneg
  exact ⟨⟨fun y i => g i y, continuous_pi fun i => (g i).continuous,
    B * c ^ (p/q), by positivity, hb⟩, hb, hg⟩

end StageMass

end D0.Condensed.MeasureKernel
