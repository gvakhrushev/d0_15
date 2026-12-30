import D0.Condensed.IncrementMetricTower
import Mathlib.Topology.UniformSpace.Dini
import Mathlib.Topology.UniformSpace.Matrix

/-!
# Pointwise limits, observable error bounds and uniformity

The unused part of the declared budget bounds every continuation. The
actual tail can be smaller. Its uniform decay is equivalent to continuity
of total p-cost, which is not an input to pointwise reconstruction.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Data

open CategoryTheory Matrix SectionOperator Filter Topology

variable {p B : ℝ} {T : LightProfinite.{0}} (u : Data p B T)

/-- Cost already charged by one of the ten records. -/
def spent (n : ℕ) (t : T) (c : Fin 10) : ℝ :=
  ∑ i ∈ Finset.range n, |(u.stream c).toFun t i| ^ p

def radius (n : ℕ) (t : T) (c : Fin 10) : ℝ := (B - u.spent n t c) ^ p⁻¹

def total (t : T) (c : Fin 10) : ℝ := ∑' i, |(u.stream c).toFun t i| ^ p

def tail (n : ℕ) (t : T) (c : Fin 10) : ℝ :=
  ∑' i, |(u.stream c).toFun t (n+i)| ^ p

theorem spent_read (n : ℕ) (t : T) (c : Fin 10) :
    u.spent n t c = ∑ i : Fin n, |u.x n t i c| ^ p := by
  rw [spent, ← Fin.sum_univ_eq_sum_range (fun i => |(u.stream c).toFun t i| ^ p)]
  simp_rw [u.stream_eval]

theorem spent_le (n : ℕ) (t : T) (c : Fin 10) : u.spent n t c ≤ B :=
  u.stream_bound t c n

theorem radius_nonneg (n : ℕ) (t : T) (c : Fin 10) : 0 ≤ u.radius n t c :=
  Real.rpow_nonneg (sub_nonneg.mpr (u.spent_le n t c)) _

theorem radius_pow (hp : 0 < p) (n : ℕ) (t : T) (c : Fin 10) :
    u.radius n t c ^ p = B - u.spent n t c :=
  Real.rpow_inv_rpow (sub_nonneg.mpr (u.spent_le n t c)) hp.ne'

theorem spent_continuous (hp : 0 < p) (n : ℕ) (c : Fin 10) :
    Continuous (fun t => u.spent n t c) :=
  continuous_finsetSum _ fun i _ =>
    (((continuous_apply i).comp (u.stream c).continuous_toFun).abs.rpow_const
      (fun _ => Or.inr hp.le))

theorem radius_continuous (hp : 0 < p) (n : ℕ) (c : Fin 10) :
    Continuous (fun t => u.radius n t c) :=
  (continuous_const.sub (u.spent_continuous hp n c)).rpow_const
    (fun _ => Or.inr (inv_pos.mpr hp).le)

theorem cost_summable (t : T) (c : Fin 10) :
    Summable (fun i => |(u.stream c).toFun t i| ^ p) :=
  summable_of_sum_range_le (fun _ => Real.rpow_nonneg (abs_nonneg _) _) (u.stream_bound t c)

theorem total_le (t : T) (c : Fin 10) : u.total t c ≤ B :=
  Real.tsum_le_of_sum_range_le (fun _ => Real.rpow_nonneg (abs_nonneg _) _) (u.stream_bound t c)

theorem tail_nonneg (n : ℕ) (t : T) (c : Fin 10) : 0 ≤ u.tail n t c :=
  tsum_nonneg fun _ => Real.rpow_nonneg (abs_nonneg _) _

theorem split_cost (n : ℕ) (t : T) (c : Fin 10) :
    u.spent n t c + u.tail n t c = u.total t c := by
  simpa only [spent, tail, total, Nat.add_comm n] using
    (u.cost_summable t c).sum_add_tsum_nat_add n

theorem absolute (hp : 0 < p) (h1 : p ≤ 1) (t : T) (a b : Fin 4) :
    Summable (fun i => |u.inc t i a b|) ∧ (∑' i, |u.inc t i a b|) ≤ B ^ p⁻¹ :=
  (u.stream_bound t (sym4Index a b)).absolute hp h1

theorem tendsto_entry (hp : 0 < p) (h1 : p ≤ 1) (t : T) (a b : Fin 4) :
    Tendsto (fun n => u.stage n t a b) atTop (𝓝 (u.endpoint t a b)) := by
  simp_rw [u.stage_apply]
  exact ((u.absolute hp h1 t a b).1.of_abs.hasSum.tendsto_sum_nat).const_add _

theorem stage_bound (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) (t : T) (a b : Fin 4) :
    |u.stage n t a b - minkowski4 a b| ≤ B ^ p⁻¹ := by
  rw [u.stage_apply, add_sub_cancel_left]
  exact (Finset.abs_sum_le_sum_abs _ _).trans
    ((u.stream_bound t (sym4Index a b)).sum_abs_le hp h1 n)

theorem endpoint_bound (hp : 0 < p) (h1 : p ≤ 1) (t : T) (a b : Fin 4) :
    |u.endpoint t a b - minkowski4 a b| ≤ B ^ p⁻¹ :=
  le_of_tendsto ((u.tendsto_entry hp h1 t a b).sub_const _).abs
    (Eventually.of_forall fun n => u.stage_bound hp h1 n t a b)

theorem tail_error (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) (t : T) (a b : Fin 4) :
    |u.endpoint t a b - u.stage n t a b| ≤ u.tail n t (sym4Index a b) ^ p⁻¹ := by
  have htail : Bound p (u.tail n t (sym4Index a b)) (fun i => u.inc t (n+i) a b) := by
    intro k
    have hs := (summable_nat_add_iff n).mpr (u.cost_summable t (sym4Index a b))
    simp only [Nat.add_comm _ n] at hs
    exact hs.sum_le_tsum _ (fun i _ => Real.rpow_nonneg (abs_nonneg _) _)
  refine le_of_tendsto ((u.tendsto_entry hp h1 t a b).sub_const _).abs ?_
  filter_upwards [eventually_ge_atTop n] with m hm
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le hm
  rw [u.stage_apply, u.stage_apply, Finset.sum_range_add, ← add_assoc, add_sub_cancel_left]
  exact (Finset.abs_sum_le_sum_abs _ _).trans (htail.sum_abs_le hp h1 k)

/-- The radius depends only on the retained prefix and the original budget. -/
theorem prefix_error (hp : 0 < p) (h1 : p ≤ 1) (n : ℕ) (t : T) (a b : Fin 4) :
    |u.endpoint t a b - u.stage n t a b| ≤ u.radius n t (sym4Index a b) := by
  refine (u.tail_error hp h1 n t a b).trans (Real.rpow_le_rpow
    (u.tail_nonneg _ _ _) ?_ (inv_pos.mpr hp).le)
  rw [le_sub_iff_add_le, add_comm, u.split_cost]
  exact u.total_le _ _

def UniformTails : Prop :=
  ∀ c : Fin 10, TendstoUniformly (fun n t => u.tail n t c) (fun _ => 0) atTop

/-- Dini's theorem reduces the tail condition to an exact test on p-cost. -/
theorem uniform_iff_total_continuous (hp : 0 < p) :
    u.UniformTails ↔ ∀ c, Continuous (fun t => u.total t c) := by
  have h (c : Fin 10) :
      TendstoUniformly (fun n t => u.tail n t c) (fun _ => 0) atTop ↔
      TendstoUniformly (fun n t => u.spent n t c) (fun t => u.total t c) atTop := by
    have he (n : ℕ) (t : T) : u.total t c - u.spent n t c = u.tail n t c := by
      rw [← u.split_cost n, add_sub_cancel_left]
    simp only [Metric.tendstoUniformly_iff, Real.dist_eq, zero_sub, abs_neg, he]
  constructor
  · intro hu c
    exact ((h c).mp (hu c)).continuous
      (Eventually.of_forall fun n => u.spent_continuous hp n c).frequently
  · intro hc c
    refine (h c).mpr (Monotone.tendstoUniformly_of_forall_tendsto
      (fun n => u.spent_continuous hp n c) ?_ (hc c)
      (fun t => (u.cost_summable t c).hasSum.tendsto_sum_nat))
    intro m n hmn t
    exact Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hmn)
      (fun _ _ _ => Real.rpow_nonneg (abs_nonneg _) _)

theorem uniform_entry (hp : 0 < p) (h1 : p ≤ 1) (hu : u.UniformTails) (a b : Fin 4) :
    TendstoUniformly (fun n t => u.stage n t a b) (fun t => u.endpoint t a b) atTop := by
  apply Metric.tendstoUniformly_iff.mpr
  intro ε hε
  filter_upwards [Metric.tendstoUniformly_iff.mp (hu (sym4Index a b)) (ε ^ p)
    (Real.rpow_pos_of_pos hε _)] with n hn
  intro t
  have h := hn t
  rw [Real.dist_eq, zero_sub, abs_neg, abs_of_nonneg (u.tail_nonneg _ _ _)] at h
  rw [Real.dist_eq]
  apply (u.tail_error hp h1 n t a b).trans_lt
  simpa only [Real.rpow_rpow_inv hε.le hp.ne'] using
    Real.rpow_lt_rpow (u.tail_nonneg _ _ _) h (inv_pos.mpr hp)

theorem uniform_stage (hp : 0 < p) (h1 : p ≤ 1) (hu : u.UniformTails) :
    TendstoUniformly u.stage u.endpoint atTop := by
  simp only [tendstoUniformly_iff_tendsto, Matrix.uniformity, tendsto_iInf, tendsto_comap_iff]
  exact fun a b => tendstoUniformly_iff_tendsto.mp (u.uniform_entry hp h1 hu a b)

theorem continuous_endpoint (hp : 0 < p) (h1 : p ≤ 1) (hu : u.UniformTails) :
    Continuous u.endpoint :=
  (u.uniform_stage hp h1 hu).continuous
    (Eventually.of_forall u.continuous_stage).frequently

end D0.Condensed.IncrementMetric.Data
