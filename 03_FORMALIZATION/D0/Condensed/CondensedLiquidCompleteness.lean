import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Analysis.SpecialFunctions.Pow.Continuity
import Mathlib.Analysis.MeanInequalitiesPow
import Mathlib.Topology.Algebra.InfiniteSum.Order
import Mathlib.Topology.Algebra.InfiniteSum.Real
import Mathlib.Topology.Instances.Real.Lemmas
import D0.Condensed.LightSolidLiquidBridge

/-!
# Track 28A: Clausen–Scholze `p`-Liquid Metric Space, Cauchy Completeness & Golden Contraction

Advances D0's condensed mathematics apparatus (`D0.Condensed.LightSolidLiquidBridge`) from
algebraic closure of `PLiquidSeq p` (`0 < p ≤ 1`) to full analytic metric completeness and
contraction fixed-point theory:

1. **Exact `p`-Liquid Quasinorm & Metric (`pLiquidQuasinorm`, `pLiquidDist`)**:
   - `pLiquid_summable`: every `u : PLiquidSeq p` has `Summable (fun n => |u.seq n| ^ p)`.
   - `pLiquidQuasinorm_eq_zero_iff`: `∑' n, |u.seq n|^p = 0 ↔ ∀ n, u.seq n = 0`.
   - `pLiquidDist`: `d_p(u, v) = ∑' n, |u.seq n - v.seq n|^p` satisfies nonnegativity,
     self-zero, symmetry, identity of indiscernibles (`d_p(u, v) = 0 ↔ u.seq = v.seq`),
     and the exact triangle inequality `d_p(u, w) ≤ d_p(u, v) + d_p(v, w)` for `0 < p ≤ 1`.
2. **Full Cauchy Completeness of `PLiquidSeq p` (`pLiquid_cauchy_converges`)**:
   - Every `pLiquidDist`-Cauchy sequence `f : ℕ → PLiquidSeq p` converges in `pLiquidDist`
     to a unique limit `uLim : PLiquidSeq p` (`pLiquid_limit_unique`).
3. **Golden-Decay Transfer Operator & Unique Fixed Point (`goldenTransferOp`)**:
   - The affine golden-decay operator `(T_c u)(0) = c(0)`,
     `(T_c u)(n + 1) = c(n + 1) + φ⁻¹ · u(n)` is an exact contraction in `pLiquidDist`
     with strict contraction factor `q = (φ⁻¹)^p < 1`, and admits a unique fixed point
     `u* : PLiquidSeq p` (`goldenTransferOp_unique_fixed_point`).
4. **Sharp Negative Controls**:
   - `p_gt_one_breaks_subadditivity`: for every `p > 1`, `|1 + 1|^p > |1|^p + |1|^p`,
     showing why Clausen–Scholze's `p`-liquid subadditive metric requires `0 < p ≤ 1`.
   - `harmonic_not_pLiquid`: for every `0 < p ≤ 1`, the harmonic sequence `n ↦ 1 / (n + 1)`
     lies outside `PLiquidSeq p`, sharply separating harmonic decay from `goldenDecay`.

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed

open Filter Topology

noncomputable section

/-! ## Part 1: Summability, `p`-Liquid Quasinorm & `p`-Liquid Metric -/

/-- Every `u : PLiquidSeq p` has a summable `p`-power series `∑' n, |u.seq n|^p`. -/
theorem pLiquid_summable {p : ℝ} (u : PLiquidSeq p) :
    Summable (fun n : ℕ => |u.seq n| ^ p) :=
  summable_of_sum_range_le
    (fun n => Real.rpow_nonneg (abs_nonneg (u.seq n)) p)
    u.partial_sum_le

/-- Exact `p`-liquid quasinorm `‖u‖_p := ∑' n, |u.seq n|^p`. -/
def pLiquidQuasinorm {p : ℝ} (u : PLiquidSeq p) : ℝ :=
  ∑' n : ℕ, |u.seq n| ^ p

theorem pLiquidQuasinorm_nonneg {p : ℝ} (u : PLiquidSeq p) :
    0 ≤ pLiquidQuasinorm u :=
  tsum_nonneg fun n => Real.rpow_nonneg (abs_nonneg (u.seq n)) p

theorem pLiquidQuasinorm_le_bound {p : ℝ} (u : PLiquidSeq p) :
    pLiquidQuasinorm u ≤ u.bound :=
  Real.tsum_le_of_sum_range_le
    (fun n => Real.rpow_nonneg (abs_nonneg (u.seq n)) p)
    u.partial_sum_le

theorem pLiquid_term_le_quasinorm {p : ℝ} (u : PLiquidSeq p) (n : ℕ) :
    |u.seq n| ^ p ≤ pLiquidQuasinorm u :=
  Summable.le_tsum (pLiquid_summable u) n
    (fun k _ => Real.rpow_nonneg (abs_nonneg (u.seq k)) p)

theorem pLiquidQuasinorm_eq_zero_iff {p : ℝ} (hp0 : 0 < p) (u : PLiquidSeq p) :
    pLiquidQuasinorm u = 0 ↔ ∀ n : ℕ, u.seq n = 0 := by
  constructor
  · intro h0 n
    have hle : |u.seq n| ^ p ≤ 0 := h0 ▸ pLiquid_term_le_quasinorm u n
    have hge : 0 ≤ |u.seq n| ^ p := Real.rpow_nonneg (abs_nonneg _) p
    have heq : |u.seq n| ^ p = 0 := le_antisymm hle hge
    have habs : |u.seq n| = 0 := by
      by_contra hne
      have hpos : 0 < |u.seq n| := lt_of_le_of_ne (abs_nonneg _) (Ne.symm hne)
      exact (Real.rpow_pos_of_pos hpos p).ne' heq
    exact abs_eq_zero.mp habs
  · intro hall
    unfold pLiquidQuasinorm
    simp [hall, Real.zero_rpow hp0.ne']

/-- Exact subadditivity of the `p`-liquid quasinorm for `0 < p ≤ 1`. -/
theorem pLiquidQuasinorm_add_le {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSeq p) :
    pLiquidQuasinorm (PLiquidSeq.add hp0 hp1 u v) ≤
      pLiquidQuasinorm u + pLiquidQuasinorm v := by
  unfold pLiquidQuasinorm
  have hsu := pLiquid_summable u
  have hsv := pLiquid_summable v
  have hsum : Summable (fun n : ℕ => |u.seq n| ^ p + |v.seq n| ^ p) := hsu.add hsv
  have hle : (∑' n : ℕ, |(PLiquidSeq.add hp0 hp1 u v).seq n| ^ p) ≤
      ∑' n : ℕ, (|u.seq n| ^ p + |v.seq n| ^ p) :=
    Summable.tsum_le_tsum
      (fun n => PLiquidSeq.abs_add_rpow_le hp0 hp1 (u.seq n) (v.seq n))
      (pLiquid_summable (PLiquidSeq.add hp0 hp1 u v))
      hsum
  simpa [hsu.tsum_add hsv] using hle

/-- Exact `p`-homogeneity of the `p`-liquid quasinorm under scalar multiplication. -/
theorem pLiquidQuasinorm_smul {p : ℝ} (c : ℝ) (u : PLiquidSeq p) :
    pLiquidQuasinorm (PLiquidSeq.smul c u) = |c| ^ p * pLiquidQuasinorm u := by
  unfold pLiquidQuasinorm
  have hterm : ∀ n : ℕ, |(PLiquidSeq.smul c u).seq n| ^ p = |c| ^ p * |u.seq n| ^ p := by
    intro n
    change |c * u.seq n| ^ p = _
    rw [abs_mul, Real.mul_rpow (abs_nonneg c) (abs_nonneg (u.seq n))]
  simp_rw [hterm, tsum_mul_left]

/-- Exact `p`-liquid metric between two `p`-liquid sequences:
    `d_p(u, v) = ∑' n, |u.seq n - v.seq n|^p`. -/
def pLiquidDist {p : ℝ} (u v : PLiquidSeq p) : ℝ :=
  ∑' n : ℕ, |u.seq n - v.seq n| ^ p

theorem pLiquidDist_summable {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSeq p) :
    Summable (fun n : ℕ => |u.seq n - v.seq n| ^ p) := by
  have h := pLiquid_summable (PLiquidSeq.add hp0 hp1 u v.neg)
  simpa [PLiquidSeq.add, PLiquidSeq.neg, sub_eq_add_neg] using h

theorem pLiquidDist_eq_quasinorm_sub {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSeq p) :
    pLiquidDist u v = pLiquidQuasinorm (PLiquidSeq.add hp0 hp1 u v.neg) := by
  unfold pLiquidDist pLiquidQuasinorm
  simp [PLiquidSeq.add, PLiquidSeq.neg, sub_eq_add_neg]

theorem pLiquidDist_nonneg {p : ℝ} (u v : PLiquidSeq p) :
    0 ≤ pLiquidDist u v :=
  tsum_nonneg fun _ => Real.rpow_nonneg (abs_nonneg _) p

theorem pLiquidDist_self {p : ℝ} (hp0 : 0 < p) (u : PLiquidSeq p) :
    pLiquidDist u u = 0 := by
  unfold pLiquidDist
  simp [Real.zero_rpow hp0.ne']

theorem pLiquidDist_symm {p : ℝ} (u v : PLiquidSeq p) :
    pLiquidDist u v = pLiquidDist v u := by
  unfold pLiquidDist
  congr 1
  ext n
  rw [abs_sub_comm]

theorem pLiquidDist_eq_zero_iff {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSeq p) :
    pLiquidDist u v = 0 ↔ u.seq = v.seq := by
  rw [pLiquidDist_eq_quasinorm_sub hp0 hp1, pLiquidQuasinorm_eq_zero_iff hp0]
  constructor
  · intro h
    ext n
    have hn := h n
    change u.seq n + -v.seq n = 0 at hn
    linarith
  · intro h n
    change u.seq n + -v.seq n = 0
    rw [h]
    ring

/-- Exact triangle inequality for `pLiquidDist` (`0 < p ≤ 1`):
    `d_p(u, w) ≤ d_p(u, v) + d_p(v, w)`. -/
theorem pLiquidDist_triangle {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v w : PLiquidSeq p) :
    pLiquidDist u w ≤ pLiquidDist u v + pLiquidDist v w := by
  unfold pLiquidDist
  have huv := pLiquidDist_summable hp0 hp1 u v
  have hvw := pLiquidDist_summable hp0 hp1 v w
  have huw := pLiquidDist_summable hp0 hp1 u w
  have hle : (∑' n : ℕ, |u.seq n - w.seq n| ^ p) ≤
      ∑' n : ℕ, (|u.seq n - v.seq n| ^ p + |v.seq n - w.seq n| ^ p) := by
    apply Summable.tsum_le_tsum _ huw (huv.add hvw)
    intro n
    have hsplit : u.seq n - w.seq n = (u.seq n - v.seq n) + (v.seq n - w.seq n) := by ring
    rw [hsplit]
    exact PLiquidSeq.abs_add_rpow_le hp0 hp1 _ _
  simpa [huv.tsum_add hvw] using hle

theorem pLiquid_coord_le_dist {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSeq p) (n : ℕ) :
    |u.seq n - v.seq n| ^ p ≤ pLiquidDist u v :=
  Summable.le_tsum (pLiquidDist_summable hp0 hp1 u v) n
    (fun _ _ => Real.rpow_nonneg (abs_nonneg _) p)

theorem pLiquid_sum_range_le_dist {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (u v : PLiquidSeq p) (M : ℕ) :
    (Finset.range M).sum (fun n => |u.seq n - v.seq n| ^ p) ≤ pLiquidDist u v :=
  Summable.sum_le_tsum (Finset.range M)
    (fun _ _ => Real.rpow_nonneg (abs_nonneg _) p)
    (pLiquidDist_summable hp0 hp1 u v)

/-! ## Part 2: Full Cauchy Completeness of `PLiquidSeq p` (`0 < p ≤ 1`) -/

/-- A sequence `f : ℕ → PLiquidSeq p` is `p`-liquid Cauchy. -/
def IsPLiquidCauchy {p : ℝ} (f : ℕ → PLiquidSeq p) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, ∀ k ≥ N, pLiquidDist (f m) (f k) < ε

/-- **Clausen–Scholze `p`-Liquid Completeness Theorem**:
    Every `p`-liquid Cauchy sequence `f : ℕ → PLiquidSeq p` (`0 < p ≤ 1`) converges
    in `pLiquidDist` to a constructive limit `uLim : PLiquidSeq p`. -/
theorem pLiquid_cauchy_converges {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (f : ℕ → PLiquidSeq p) (hf : IsPLiquidCauchy f) :
    ∃ uLim : PLiquidSeq p,
      ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (f m) uLim < ε := by
  -- Step 1: Each coordinate sequence `m ↦ (f m).seq n` is Cauchy in `ℝ`.
  have hcoord_cauchy : ∀ n : ℕ, CauchySeq (fun m => (f m).seq n) := by
    intro n
    rw [Metric.cauchySeq_iff]
    intro δ hδ
    have hδp : 0 < δ ^ p := Real.rpow_pos_of_pos hδ p
    obtain ⟨N, hN⟩ := hf (δ ^ p) hδp
    refine ⟨N, fun m hm k hk => ?_⟩
    have hlt : |(f m).seq n - (f k).seq n| ^ p < δ ^ p :=
      lt_of_le_of_lt (pLiquid_coord_le_dist hp0 hp1 (f m) (f k) n) (hN m hm k hk)
    rw [Real.dist_eq]
    by_contra hge
    push Not at hge
    have hpow : δ ^ p ≤ |(f m).seq n - (f k).seq n| ^ p :=
      Real.rpow_le_rpow hδ.le hge hp0.le
    linarith
  -- Step 2: Extract pointwise limit `L : ℕ → ℝ` via completeness of `ℝ`.
  have hcoord_tendsto : ∀ n : ℕ, ∃ y : ℝ, Tendsto (fun m => (f m).seq n) atTop (nhds y) :=
    fun n => cauchySeq_tendsto_of_complete (hcoord_cauchy n)
  choose L hL using hcoord_tendsto
  -- Step 3: Uniform finite-cutoff bound for `L` via `p`-liquid Cauchy tail at `ε = 1`.
  obtain ⟨N0, hN0⟩ := hf 1 zero_lt_one
  have hL_bound : ∀ M : ℕ,
      (Finset.range M).sum (fun n => |L n| ^ p) ≤ (f N0).bound + 1 := by
    intro M
    have hsum_tendsto :
        Tendsto (fun m => (Finset.range M).sum (fun n => |(f m).seq n| ^ p))
          atTop (nhds ((Finset.range M).sum (fun n => |L n| ^ p))) := by
      refine tendsto_finsetSum (Finset.range M) fun n _ => ?_
      exact ((continuous_abs.rpow_const fun _ => Or.inr hp0.le).tendsto (L n)).comp (hL n)
    refine le_of_tendsto hsum_tendsto ?_
    rw [Filter.eventually_atTop]
    refine ⟨N0, fun m hm => ?_⟩
    have hdist_lt : pLiquidDist (f m) (f N0) < 1 := hN0 m hm N0 le_rfl
    calc (Finset.range M).sum (fun n => |(f m).seq n| ^ p)
        ≤ (Finset.range M).sum (fun n => |(f m).seq n - (f N0).seq n| ^ p + |(f N0).seq n| ^ p) := by
          apply Finset.sum_le_sum
          intro n _
          have hsplit : (f m).seq n = ((f m).seq n - (f N0).seq n) + (f N0).seq n := by ring
          conv_lhs => rw [hsplit]
          exact PLiquidSeq.abs_add_rpow_le hp0 hp1 _ _
      _ = (Finset.range M).sum (fun n => |(f m).seq n - (f N0).seq n| ^ p) +
          (Finset.range M).sum (fun n => |(f N0).seq n| ^ p) := Finset.sum_add_distrib
      _ ≤ pLiquidDist (f m) (f N0) + (f N0).bound :=
          add_le_add (pLiquid_sum_range_le_dist hp0 hp1 (f m) (f N0) M) ((f N0).partial_sum_le M)
      _ ≤ (f N0).bound + 1 := by linarith
  -- Step 4: Package `uLim : PLiquidSeq p`.
  let uLim : PLiquidSeq p :=
    { seq := L
      bound := (f N0).bound + 1
      bound_nonneg := by linarith [(f N0).bound_nonneg]
      partial_sum_le := hL_bound }
  refine ⟨uLim, ?_⟩
  -- Step 5: Prove `pLiquidDist (f m) uLim < ε` for `m ≥ N`.
  intro ε hε
  obtain ⟨N, hN⟩ := hf (ε / 2) (half_pos hε)
  refine ⟨N, fun m hm => ?_⟩
  have hrange_le : ∀ M : ℕ,
      (Finset.range M).sum (fun n => |(f m).seq n - uLim.seq n| ^ p) ≤ ε / 2 := by
    intro M
    have hsum_tendsto :
        Tendsto (fun k => (Finset.range M).sum (fun n => |(f m).seq n - (f k).seq n| ^ p))
          atTop (nhds ((Finset.range M).sum (fun n => |(f m).seq n - L n| ^ p))) := by
      refine tendsto_finsetSum (Finset.range M) fun n _ => ?_
      have hsub : Tendsto (fun k => (f m).seq n - (f k).seq n) atTop (nhds ((f m).seq n - L n)) :=
        tendsto_const_nhds.sub (hL n)
      exact ((continuous_abs.rpow_const fun _ => Or.inr hp0.le).tendsto _).comp hsub
    refine le_of_tendsto hsum_tendsto ?_
    rw [Filter.eventually_atTop]
    refine ⟨N, fun k hk => ?_⟩
    exact le_trans (pLiquid_sum_range_le_dist hp0 hp1 (f m) (f k) M) (le_of_lt (hN m hm k hk))
  have htsum_le : pLiquidDist (f m) uLim ≤ ε / 2 :=
    Real.tsum_le_of_sum_range_le
      (fun _ => Real.rpow_nonneg (abs_nonneg _) p)
      hrange_le
  linarith

/-- Uniqueness of limits in `pLiquidDist` (`0 < p ≤ 1`). -/
theorem pLiquid_limit_unique {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (f : ℕ → PLiquidSeq p) (u v : PLiquidSeq p)
    (hu : ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (f m) u < ε)
    (hv : ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (f m) v < ε) :
    u.seq = v.seq := by
  rw [← pLiquidDist_eq_zero_iff hp0 hp1]
  by_contra hne
  have hpos : 0 < pLiquidDist u v :=
    lt_of_le_of_ne (pLiquidDist_nonneg u v) (Ne.symm hne)
  obtain ⟨N1, hN1⟩ := hu (pLiquidDist u v / 2) (half_pos hpos)
  obtain ⟨N2, hN2⟩ := hv (pLiquidDist u v / 2) (half_pos hpos)
  let N := max N1 N2
  have h1 : pLiquidDist u (f N) < pLiquidDist u v / 2 := by
    rw [pLiquidDist_symm]
    exact hN1 N (le_max_left _ _)
  have h2 : pLiquidDist (f N) v < pLiquidDist u v / 2 := hN2 N (le_max_right _ _)
  have htri : pLiquidDist u v ≤ pLiquidDist u (f N) + pLiquidDist (f N) v :=
    pLiquidDist_triangle hp0 hp1 u (f N) v
  linarith

/-! ## Part 3: Golden-Decay Transfer Contraction & Unique Fixed Point -/

/-- Golden-decay affine transfer operator on `PLiquidSeq p` (`0 < p ≤ 1`):
    `(T_c u)(0) = c(0)` and `(T_c u)(n + 1) = c(n + 1) + φ⁻¹ · u(n)`. -/
def goldenTransferOp {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (c u : PLiquidSeq p) : PLiquidSeq p where
  seq
    | 0 => c.seq 0
    | n + 1 => c.seq (n + 1) + PLiquidSeq.goldenInvReal * u.seq n
  bound := c.bound + PLiquidSeq.goldenInvReal ^ p * u.bound
  bound_nonneg := add_nonneg c.bound_nonneg
    (mul_nonneg (Real.rpow_nonneg PLiquidSeq.goldenInvReal_pos.le p) u.bound_nonneg)
  partial_sum_le N := by
    cases N with
    | zero =>
      simp only [Finset.range_zero, Finset.sum_empty]
      exact add_nonneg c.bound_nonneg
        (mul_nonneg (Real.rpow_nonneg PLiquidSeq.goldenInvReal_pos.le p) u.bound_nonneg)
    | succ M =>
      rw [Finset.sum_range_succ']
      have htail :
          (Finset.range M).sum
            (fun k => |c.seq (k + 1) + PLiquidSeq.goldenInvReal * u.seq k| ^ p) ≤
          (Finset.range M).sum (fun k => |c.seq (k + 1)| ^ p) +
          PLiquidSeq.goldenInvReal ^ p * (Finset.range M).sum (fun k => |u.seq k| ^ p) := by
        calc (Finset.range M).sum
              (fun k => |c.seq (k + 1) + PLiquidSeq.goldenInvReal * u.seq k| ^ p)
            ≤ (Finset.range M).sum
                (fun k => |c.seq (k + 1)| ^ p + |PLiquidSeq.goldenInvReal * u.seq k| ^ p) := by
              apply Finset.sum_le_sum
              intro k _
              exact PLiquidSeq.abs_add_rpow_le hp0 hp1 _ _
          _ = (Finset.range M).sum (fun k => |c.seq (k + 1)| ^ p) +
              (Finset.range M).sum (fun k => |PLiquidSeq.goldenInvReal * u.seq k| ^ p) :=
              Finset.sum_add_distrib
          _ = (Finset.range M).sum (fun k => |c.seq (k + 1)| ^ p) +
              PLiquidSeq.goldenInvReal ^ p * (Finset.range M).sum (fun k => |u.seq k| ^ p) := by
              congr 1
              have hterm : ∀ k : ℕ, |PLiquidSeq.goldenInvReal * u.seq k| ^ p =
                  PLiquidSeq.goldenInvReal ^ p * |u.seq k| ^ p := by
                intro k
                rw [abs_mul, abs_of_pos PLiquidSeq.goldenInvReal_pos,
                  Real.mul_rpow PLiquidSeq.goldenInvReal_pos.le (abs_nonneg _)]
              simp_rw [hterm, ← Finset.mul_sum]
      have hc : (Finset.range M).sum (fun k => |c.seq (k + 1)| ^ p) + |c.seq 0| ^ p ≤ c.bound := by
        rw [← Finset.sum_range_succ' (fun k => |c.seq k| ^ p) M]
        exact c.partial_sum_le (M + 1)
      have hu : PLiquidSeq.goldenInvReal ^ p * (Finset.range M).sum (fun k => |u.seq k| ^ p) ≤
          PLiquidSeq.goldenInvReal ^ p * u.bound :=
        mul_le_mul_of_nonneg_left (u.partial_sum_le M)
          (Real.rpow_nonneg PLiquidSeq.goldenInvReal_pos.le p)
      linarith

/-- Exact contraction identity for `goldenTransferOp` in `pLiquidDist`:
    `d_p(T_c u, T_c v) = (φ⁻¹)^p · d_p(u, v)`. -/
theorem goldenTransferOp_dist_eq {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (c u v : PLiquidSeq p) :
    pLiquidDist (goldenTransferOp hp0 hp1 c u) (goldenTransferOp hp0 hp1 c v) =
      PLiquidSeq.goldenInvReal ^ p * pLiquidDist u v := by
  unfold pLiquidDist
  have hsum : Summable (fun n : ℕ =>
      |(goldenTransferOp hp0 hp1 c u).seq n - (goldenTransferOp hp0 hp1 c v).seq n| ^ p) :=
    pLiquidDist_summable hp0 hp1 _ _
  rw [hsum.tsum_eq_zero_add]
  have h0 : |(goldenTransferOp hp0 hp1 c u).seq 0 -
      (goldenTransferOp hp0 hp1 c v).seq 0| ^ p = 0 := by
    change |c.seq 0 - c.seq 0| ^ p = 0
    simp [Real.zero_rpow hp0.ne']
  rw [h0, zero_add]
  have hshift : ∀ n : ℕ,
      |(goldenTransferOp hp0 hp1 c u).seq (n + 1) -
        (goldenTransferOp hp0 hp1 c v).seq (n + 1)| ^ p =
      PLiquidSeq.goldenInvReal ^ p * |u.seq n - v.seq n| ^ p := by
    intro n
    change |(c.seq (n + 1) + PLiquidSeq.goldenInvReal * u.seq n) -
      (c.seq (n + 1) + PLiquidSeq.goldenInvReal * v.seq n)| ^ p = _
    have hsub : (c.seq (n + 1) + PLiquidSeq.goldenInvReal * u.seq n) -
        (c.seq (n + 1) + PLiquidSeq.goldenInvReal * v.seq n) =
        PLiquidSeq.goldenInvReal * (u.seq n - v.seq n) := by ring
    rw [hsub, abs_mul, abs_of_pos PLiquidSeq.goldenInvReal_pos,
      Real.mul_rpow PLiquidSeq.goldenInvReal_pos.le (abs_nonneg _)]
  simp_rw [hshift, tsum_mul_left]

/-- Strict contraction factor `q = (φ⁻¹)^p < 1` for every `p > 0`. -/
theorem goldenInvReal_rpow_lt_one {p : ℝ} (hp0 : 0 < p) :
    PLiquidSeq.goldenInvReal ^ p < 1 :=
  Real.rpow_lt_one PLiquidSeq.goldenInvReal_pos.le PLiquidSeq.goldenInvReal_lt_one hp0

/-- **Banach Fixed-Point Theorem in `PLiquidSeq p` (`0 < p ≤ 1`)**:
    For every `p`-liquid forcing sequence `c : PLiquidSeq p`, the golden transfer operator
    `goldenTransferOp hp0 hp1 c` has a unique fixed point `u* : PLiquidSeq p`. -/
theorem goldenTransferOp_unique_fixed_point {p : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1)
    (c : PLiquidSeq p) :
    ∃ u : PLiquidSeq p,
      (goldenTransferOp hp0 hp1 c u).seq = u.seq ∧
      ∀ v : PLiquidSeq p, (goldenTransferOp hp0 hp1 c v).seq = v.seq → v.seq = u.seq := by
  let T : PLiquidSeq p → PLiquidSeq p := goldenTransferOp hp0 hp1 c
  let q : ℝ := PLiquidSeq.goldenInvReal ^ p
  have hq0 : 0 ≤ q := Real.rpow_nonneg PLiquidSeq.goldenInvReal_pos.le p
  have hq1 : q < 1 := goldenInvReal_rpow_lt_one hp0
  have h1mq_pos : 0 < 1 - q := by linarith
  let f : ℕ → PLiquidSeq p := fun m => T^[m] (PLiquidSeq.zero p hp0)
  have hstep : ∀ m : ℕ, pLiquidDist (f m) (f (m + 1)) = q ^ m * pLiquidDist (f 0) (f 1) := by
    intro m
    induction m with
    | zero => simp [f]
    | succ k ih =>
      have hfk : f (k + 1) = T (f k) := Function.iterate_succ_apply' T k _
      have hfk1 : f (k + 2) = T (f (k + 1)) := Function.iterate_succ_apply' T (k + 1) _
      rw [hfk, hfk1, goldenTransferOp_dist_eq hp0 hp1 c (f k) (f (k + 1)), ih]
      ring
  -- Telescope distance bound `d_p(f m, f (m + r)) ≤ q^m * d_p(f 0, f 1) / (1 - q)`.
  have htelescope : ∀ m r : ℕ,
      pLiquidDist (f m) (f (m + r)) ≤ q ^ m * pLiquidDist (f 0) (f 1) / (1 - q) := by
    intro m r
    have hsum_le : pLiquidDist (f m) (f (m + r)) ≤
        (Finset.range r).sum (fun j => q ^ (m + j) * pLiquidDist (f 0) (f 1)) := by
      induction r with
      | zero =>
        simp [pLiquidDist_self hp0]
      | succ s ih =>
        rw [Finset.sum_range_succ, ← Nat.add_assoc]
        calc pLiquidDist (f m) (f (m + s + 1))
            ≤ pLiquidDist (f m) (f (m + s)) + pLiquidDist (f (m + s)) (f (m + s + 1)) :=
              pLiquidDist_triangle hp0 hp1 _ _ _
          _ ≤ (Finset.range s).sum (fun j => q ^ (m + j) * pLiquidDist (f 0) (f 1)) +
              q ^ (m + s) * pLiquidDist (f 0) (f 1) := by
              rw [hstep (m + s)]
              exact add_le_add ih le_rfl
    have hgeom : (Finset.range r).sum (fun j => q ^ (m + j) * pLiquidDist (f 0) (f 1)) =
        q ^ m * pLiquidDist (f 0) (f 1) * (Finset.range r).sum (fun j => q ^ j) := by
      rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro j _
      rw [pow_add]
      ring
    have hgeom_le : (Finset.range r).sum (fun j => q ^ j) ≤ (1 - q)⁻¹ := by
      rw [geom_sum_eq (ne_of_lt hq1)]
      have hrew : (q ^ r - 1) / (q - 1) = (1 - q ^ r) * (1 - q)⁻¹ := by
        have hne1 : 1 - q ≠ 0 := h1mq_pos.ne'
        have hne2 : q - 1 ≠ 0 := by linarith
        field_simp [hne1, hne2]
        ring
      rw [hrew]
      have hqr : 0 ≤ q ^ r := pow_nonneg hq0 r
      calc (1 - q ^ r) * (1 - q)⁻¹ ≤ 1 * (1 - q)⁻¹ :=
            mul_le_mul_of_nonneg_right (by linarith) (inv_nonneg.mpr h1mq_pos.le)
        _ = (1 - q)⁻¹ := one_mul _
    calc pLiquidDist (f m) (f (m + r))
        ≤ q ^ m * pLiquidDist (f 0) (f 1) * (Finset.range r).sum (fun j => q ^ j) := by
          rw [← hgeom]; exact hsum_le
      _ ≤ q ^ m * pLiquidDist (f 0) (f 1) * (1 - q)⁻¹ :=
          mul_le_mul_of_nonneg_left hgeom_le
            (mul_nonneg (pow_nonneg hq0 m) (pLiquidDist_nonneg _ _))
      _ = q ^ m * pLiquidDist (f 0) (f 1) / (1 - q) := by rw [div_eq_mul_inv]
  -- Prove `f` is `p`-liquid Cauchy.
  have hf_cauchy : IsPLiquidCauchy f := by
    intro ε hε
    have htend : Tendsto (fun m : ℕ => q ^ m * pLiquidDist (f 0) (f 1) / (1 - q))
        atTop (nhds 0) := by
      have hq_tend : Tendsto (fun m : ℕ => q ^ m) atTop (nhds 0) :=
        tendsto_pow_atTop_nhds_zero_of_lt_one hq0 hq1
      simpa [zero_mul, zero_div] using
        (hq_tend.mul_const (pLiquidDist (f 0) (f 1))).div_const (1 - q)
    rw [Metric.tendsto_atTop] at htend
    obtain ⟨N, hN⟩ := htend ε hε
    refine ⟨N, fun m hm k hk => ?_⟩
    rcases le_total m k with hmk | hkm
    · obtain ⟨r, rfl⟩ := Nat.exists_eq_add_of_le hmk
      have hbound := htelescope m r
      have hlt : q ^ m * pLiquidDist (f 0) (f 1) / (1 - q) < ε := by
        have hdist := hN m hm
        rw [Real.dist_eq, sub_zero, abs_of_nonneg
          (div_nonneg (mul_nonneg (pow_nonneg hq0 m) (pLiquidDist_nonneg _ _)) h1mq_pos.le)] at hdist
        exact hdist
      exact lt_of_le_of_lt hbound hlt
    · obtain ⟨r, rfl⟩ := Nat.exists_eq_add_of_le hkm
      rw [pLiquidDist_symm]
      have hbound := htelescope k r
      have hlt : q ^ k * pLiquidDist (f 0) (f 1) / (1 - q) < ε := by
        have hdist := hN k hk
        rw [Real.dist_eq, sub_zero, abs_of_nonneg
          (div_nonneg (mul_nonneg (pow_nonneg hq0 k) (pLiquidDist_nonneg _ _)) h1mq_pos.le)] at hdist
        exact hdist
      exact lt_of_le_of_lt hbound hlt
  -- Obtain limit `u*` via Cauchy completeness.
  obtain ⟨u, hu⟩ := pLiquid_cauchy_converges hp0 hp1 f hf_cauchy
  -- Show `T u` is also a limit of `f`, hence `(T u).seq = u.seq`.
  have hTu : ∀ ε : ℝ, 0 < ε → ∃ N : ℕ, ∀ m ≥ N, pLiquidDist (f m) (T u) < ε := by
    intro ε hε
    obtain ⟨N, hN⟩ := hu ε hε
    refine ⟨N + 1, fun m hm => ?_⟩
    cases m with
    | zero => omega
    | succ k =>
      have hfk : f (k + 1) = T (f k) := Function.iterate_succ_apply' T k _
      rw [hfk, goldenTransferOp_dist_eq hp0 hp1 c (f k) u]
      have hkN : k ≥ N := by omega
      calc q * pLiquidDist (f k) u ≤ 1 * pLiquidDist (f k) u :=
            mul_le_mul_of_nonneg_right hq1.le (pLiquidDist_nonneg _ _)
        _ = pLiquidDist (f k) u := one_mul _
        _ < ε := hN k hkN
  have hfix : (T u).seq = u.seq :=
    pLiquid_limit_unique hp0 hp1 f (T u) u hTu hu
  refine ⟨u, hfix, ?_⟩
  -- Uniqueness: `d_p(v, u) = d_p(T v, T u) = q * d_p(v, u)` with `q < 1` forces `d_p(v, u) = 0`.
  intro v hv
  rw [← pLiquidDist_eq_zero_iff hp0 hp1]
  have hvT : (T v).seq = v.seq := hv
  have hdist_eq : pLiquidDist v u = q * pLiquidDist v u := by
    have h1 : pLiquidDist v u = pLiquidDist (T v) (T u) := by
      unfold pLiquidDist
      simp [hvT, hfix]
    rw [goldenTransferOp_dist_eq hp0 hp1 c v u] at h1
    exact h1
  have hnonneg : 0 ≤ pLiquidDist v u := pLiquidDist_nonneg v u
  nlinarith

/-! ## Part 4: Sharp Negative Controls -/

/-- **Negative Control 1 (`p > 1` breaks `p`-liquid subadditivity)**:
    For every `p > 1`, `|1 + 1|^p > |1|^p + |1|^p`, proving Clausen–Scholze's
    `p`-concavity metric strictly requires `0 < p ≤ 1`. -/
theorem p_gt_one_breaks_subadditivity {p : ℝ} (hp : 1 < p) :
    |(1 : ℝ) + 1| ^ p > |(1 : ℝ)| ^ p + |(1 : ℝ)| ^ p := by
  have h1 : |(1 : ℝ) + 1| = 2 := by norm_num
  have h2 : |(1 : ℝ)| = 1 := by norm_num
  rw [h1, h2, Real.one_rpow]
  have hlt : (2 : ℝ) ^ (1 : ℝ) < (2 : ℝ) ^ p :=
    Real.rpow_lt_rpow_of_exponent_lt (by norm_num) hp
  norm_num at hlt ⊢
  linarith

/-- Elementary dyadic block lower bound for the harmonic series:
    for every `m : ℕ`, `∑_{n < 2^m} 1 / (n + 1 : ℝ) ≥ 1 + m / 2`. -/
private lemma harmonic_partial_sum_ge (m : ℕ) :
    (1 : ℝ) + (m : ℝ) / 2 ≤ (Finset.range (2 ^ m)).sum (fun n => (1 : ℝ) / (n + 1 : ℝ)) := by
  induction m with
  | zero =>
    simp
  | succ k ih =>
    have hpow : 2 ^ (k + 1) = 2 ^ k + 2 ^ k := by ring
    rw [hpow, Finset.sum_range_add]
    have hblock : (1 : ℝ) / 2 ≤
        (Finset.range (2 ^ k)).sum (fun j => (1 : ℝ) / ((2 ^ k : ℝ) + (j : ℝ) + 1)) := by
      have hterm : ∀ j ∈ Finset.range (2 ^ k),
          (1 : ℝ) / (2 * (2 ^ k : ℝ)) ≤ (1 : ℝ) / ((2 ^ k : ℝ) + (j : ℝ) + 1) := by
        intro j hj
        rw [Finset.mem_range] at hj
        have hpos : (0 : ℝ) < (2 ^ k : ℝ) + (j : ℝ) + 1 := by positivity
        have hle : (2 ^ k : ℝ) + (j : ℝ) + 1 ≤ 2 * (2 ^ k : ℝ) := by
          have hnat : 2 ^ k + j + 1 ≤ 2 * 2 ^ k := by omega
          have hcast : ((2 ^ k + j + 1 : ℕ) : ℝ) ≤ ((2 * 2 ^ k : ℕ) : ℝ) := by exact_mod_cast hnat
          push_cast at hcast
          linarith
        exact one_div_le_one_div_of_le hpos hle
      have hsum := Finset.sum_le_sum hterm
      simp only [Finset.sum_const, Finset.card_range, nsmul_eq_mul] at hsum
      have h2k_pos : (0 : ℝ) < (2 ^ k : ℝ) := by positivity
      have hsimp : (2 ^ k : ℝ) * (1 / (2 * (2 ^ k : ℝ))) = 1 / 2 := by
        field_simp [h2k_pos.ne']
      have hcast_lhs : ((2 ^ k : ℕ) : ℝ) * (1 / (2 * (2 ^ k : ℝ))) = 1 / 2 := by
        push_cast; exact hsimp
      linarith
    push_cast
    linarith

/-- **Negative Control 2 (Harmonic sequence is NOT `p`-liquid for any `0 < p ≤ 1`)**:
    Contrasts sharply with `goldenDecay ∈ PLiquidSeq p`. -/
theorem harmonic_not_pLiquid {p : ℝ} (_hp0 : 0 < p) (hp1 : p ≤ 1) :
    ¬ ∃ u : PLiquidSeq p, u.seq = fun n : ℕ => (1 : ℝ) / (n + 1 : ℝ) := by
  rintro ⟨u, hseq⟩
  obtain ⟨m, hm⟩ := exists_nat_gt (2 * u.bound)
  have hle := u.partial_sum_le (2 ^ m)
  rw [hseq] at hle
  have hge_harm : (Finset.range (2 ^ m)).sum (fun n => (1 : ℝ) / (n + 1 : ℝ)) ≤
      (Finset.range (2 ^ m)).sum (fun n => |(1 : ℝ) / (n + 1 : ℝ)| ^ p) := by
    apply Finset.sum_le_sum
    intro n _
    have hpos : (0 : ℝ) < (1 : ℝ) / (n + 1 : ℝ) := by positivity
    have hle1 : (1 : ℝ) / (n + 1 : ℝ) ≤ 1 := by
      rw [div_le_one (by positivity)]
      linarith
    rw [abs_of_pos hpos]
    calc (1 : ℝ) / (n + 1 : ℝ) = ((1 : ℝ) / (n + 1 : ℝ)) ^ (1 : ℝ) := (Real.rpow_one _).symm
      _ ≤ ((1 : ℝ) / (n + 1 : ℝ)) ^ p := Real.rpow_le_rpow_of_exponent_ge hpos hle1 hp1
  have hdyad := harmonic_partial_sum_ge m
  linarith

end

end D0.Condensed
