import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
A single finite schedule for countably many probes (IX25–28).
The block signals are supplied by a finite experiment. Uniform control of
their tails and persistence of every individual address are explicit.
-/

namespace PairedSettings

open Filter Topology Finset

/-- JA97–99. Work within one sector in the coordinates of the replay F B*. -/
noncomputable def vertex {V : Type*} [DecidableEq V] (x : V) : V → ℝ :=
  fun y => if y = x then 1 else 0

/-- A test preserving the ray of a two-vertex superposition fixes the
relative sign, without fixing the overall sign of the test. -/
theorem edge_sign {V : Type*} [DecidableEq V] (T : (V → ℝ) →ₗ[ℝ] (V → ℝ))
    (s : V → ℝ) (basis : ∀ x, T (vertex x) = s x • vertex x)
    {x y : V} (a b : ℝ) (ha : a ≠ 0) (hb : b ≠ 0)
    (test : ∃ c : ℝ, T (a • vertex x + b • vertex y) =
      c • (a • vertex x + b • vertex y)) : s x = s y := by
  by_cases h : x = y
  · rw [h]
  obtain ⟨c, hc⟩ := test
  rw [map_add, map_smul, map_smul, basis, basis] at hc
  have hx := congrFun hc x
  have hy := congrFun hc y
  simp [vertex, h, Ne.symm h] at hx hy
  exact (mul_left_cancel₀ ha (hx.trans (mul_comm c a))).trans
    (mul_left_cancel₀ hb (hy.trans (mul_comm c b))).symm

/-- Connected tests suffice for a single real sign on the entire finite
sector. Each edge may have its own pair of nonzero coefficients. -/
theorem sector_sign {V : Type*} [DecidableEq V] [Fintype V]
    (T : (V → ℝ) →ₗ[ℝ] (V → ℝ)) (s : V → ℝ)
    (basis : ∀ x, T (vertex x) = s x • vertex x) (unit : ∀ x, s x ^ 2 = 1)
    (edge : V → V → Prop) (root : V)
    (connected : ∀ x, Relation.ReflTransGen edge root x)
    (tests : ∀ x y, edge x y → ∃ a b c : ℝ, a ≠ 0 ∧ b ≠ 0 ∧
      T (a • vertex x + b • vertex y) = c • (a • vertex x + b • vertex y)) :
    ∃ σ : ℝ, (σ = 1 ∨ σ = -1) ∧ ∀ v, T v = σ • v := by
  have same (x : V) : s root = s x := by
    induction connected x with
    | refl => rfl
    | @tail i j _ e ih =>
      obtain ⟨a, b, c, ha, hb, hc⟩ := tests i j e
      exact ih.trans (edge_sign T s basis a b ha hb ⟨c, hc⟩)
  refine ⟨s root, sq_eq_one_iff.mp (unit root), fun v => ?_⟩
  have expand : v = ∑ x, v x • vertex x := by
    funext i
    simp [Finset.sum_apply, vertex]
  conv_lhs => rw [expand]
  rw [map_sum]
  simp_rw [map_smul, basis, ← same]
  conv_rhs => rw [expand]
  rw [Finset.smul_sum]
  exact Finset.sum_congr rfl fun x _ => smul_comm _ _ _

/-- IX16. Arbitrary separate prefix prices and the global normalizer drop out. -/
noncomputable def mixed (f : Bool → Bool → ℝ) : ℝ :=
  (f false true + f true false - f false false - f true true) / 2

theorem tree_balance (work entropy : Bool → Bool → ℝ)
    (early late : Bool → ℝ) (base rate : ℝ)
    (law : ∀ a b, work a b = base + rate * (early a + late b + entropy a b) +
      entropy a b) :
    mixed work = (1 + rate) * mixed entropy := by
  simp only [mixed, law]
  ring

/-- IX26. A signal with either sign cannot be used for this aggregation. -/
noncomputable def signal (w f : ℕ → ℕ → ℝ) (h : ℕ) : ℝ :=
  ∑ i ∈ range (h + 1), w h i * f h i

theorem joint_iff (w f : ℕ → ℕ → ℝ)
    (hw : ∀ h i, 0 ≤ w h i) (hf : ∀ h i, 0 ≤ f h i)
    (hw1 : ∀ h i, w h i ≤ 1)
    (persistent : ∀ i, ∃ c : ℝ, 0 < c ∧ ∀ᶠ h in atTop, c ≤ w h i)
    (tails : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, ∀ᶠ h in atTop,
      signal w f h ≤ (∑ i ∈ range k, w h i * f h i) + ε) :
    Tendsto (signal w f) atTop (𝓝 0) ↔
      ∀ i, Tendsto (fun h => f h i) atTop (𝓝 0) := by
  have hp : ∀ h i, 0 ≤ w h i * f h i := fun h i => mul_nonneg (hw h i) (hf h i)
  constructor
  · intro ht i
    obtain ⟨c, hc, hl⟩ := persistent i
    refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h =>
      lt_of_lt_of_le hb (hf h i), ?_⟩
    intro b hb
    filter_upwards [hl, eventually_ge_atTop i, ht.eventually (gt_mem_nhds (mul_pos hc hb))]
      with h hlow hi hsmall
    have sub : w h i * f h i ≤ signal w f h :=
      single_le_sum (fun j _ => hp h j) (mem_range.mpr (Nat.lt_succ_of_le hi))
    exact lt_of_mul_lt_mul_left
      ((mul_le_mul_of_nonneg_right hlow (hf h i)).trans_lt (sub.trans_lt hsmall))
      hc.le
  · intro ht
    refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h =>
      lt_of_lt_of_le hb (sum_nonneg fun i _ => hp h i), ?_⟩
    intro b hb
    obtain ⟨k, hk⟩ := tails (b / 2) (half_pos hb)
    have hs : Tendsto (fun h => ∑ i ∈ range k, f h i) atTop (𝓝 0) := by
      simpa using tendsto_finsetSum (range k) (fun i _ => ht i)
    filter_upwards [hk, hs.eventually (gt_mem_nhds (half_pos hb))] with h htail hsum
    have hle : (∑ i ∈ range k, w h i * f h i) ≤ ∑ i ∈ range k, f h i :=
      sum_le_sum fun i _ => mul_le_of_le_one_left (hf h i) (hw1 h i)
    change (∑ i ∈ range k, f h i) < b / 2 at hsum
    linarith


open Filter Topology Finset

/-- JA16. The retained value is also charged in the second arm. Summing out
only its isolated label gives the same law even for a biased binary key. -/
theorem sealed_bit (p₀ p₁ q₀ q₁ : ℝ) (hp : p₀ + p₁ = 1) :
    (p₀ * p₀ * q₀ + p₁ * p₁ * q₁ =
       p₀ * (p₀ * p₀ * q₀ + p₁ * p₁ * q₁) +
       p₁ * (p₀ * p₀ * q₀ + p₁ * p₁ * q₁)) ∧
    (p₁ * p₀ * q₁ + p₀ * p₁ * q₀ =
       p₀ * (p₀ * p₁ * q₀ + p₁ * p₀ * q₁) +
       p₁ * (p₀ * p₁ * q₀ + p₁ * p₀ * q₁)) := by
  obtain rfl := show p₁ = 1 - p₀ by linarith
  constructor <;> ring

/-- An arbitrary tariff may couple all accessible early and late outcomes.
Only equality of the visible law across the first setting is needed. -/
theorem joint_charge {Ω : Type*} (outcomes : Finset Ω)
    (mass : Bool → Bool → Ω → ℝ) (charge : Bool → Ω → ℝ)
    (early : Bool → ℝ) (same : ∀ b x, mass false b x = mass true b x) :
    mixed (fun a b => early a + ∑ x ∈ outcomes, mass a b x * charge b x) = 0 := by
  simp only [mixed, same]
  ring

/-- JA18–21. Under the measured channel comparison, the new balance tests
exactly the old pointwise limits. No uniform bound on the number of probes
or on the values of a joint tariff is used here. -/
theorem retained_iff (w f j : ℕ → ℕ → ℝ) (balance : ℕ → ℝ)
    (c r : ℝ) (hc : 0 < c) (hr : 0 < r)
    (hw : ∀ h i, 0 ≤ w h i) (hf : ∀ h i, 0 ≤ f h i)
    (hw1 : ∀ h i, w h i ≤ 1)
    (persistent : ∀ i, ∃ c : ℝ, 0 < c ∧ ∀ᶠ h in atTop, c ≤ w h i)
    (tails : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, ∀ᶠ h in atTop,
      signal w f h ≤ (∑ i ∈ range k, w h i * f h i) + ε)
    (bounds : ∀ h i, c * f h i ≤ j h i ∧ j h i ≤ f h i)
    (book : ∀ h, balance h = r * signal w j h) :
    Tendsto balance atTop (𝓝 0) ↔ ∀ i, Tendsto (fun h => f h i) atTop (𝓝 0) := by
  rw [← joint_iff w f hw hf hw1 persistent tails]
  have nonneg : ∀ h, 0 ≤ signal w f h := fun h =>
    sum_nonneg fun i _ => mul_nonneg (hw h i) (hf h i)
  have lo : ∀ h, (r * c) * signal w f h ≤ balance h := by
    intro h
    rw [book h, mul_assoc]
    apply mul_le_mul_of_nonneg_left _ hr.le
    unfold signal
    rw [mul_sum]
    refine sum_le_sum fun i _ => ?_
    rw [mul_left_comm]
    exact mul_le_mul_of_nonneg_left (bounds h i).1 (hw h i)
  have hi : ∀ h, balance h ≤ r * signal w f h := by
    intro h
    rw [book h]
    apply mul_le_mul_of_nonneg_left _ hr.le
    exact sum_le_sum fun i _ => mul_le_mul_of_nonneg_left (bounds h i).2 (hw h i)
  constructor
  · intro ht
    refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h =>
      hb.trans_le (nonneg h), ?_⟩
    intro b hb
    have hp := mul_pos hr hc
    filter_upwards [ht.eventually (gt_mem_nhds (mul_pos hp hb))] with h hl
    exact lt_of_mul_lt_mul_left ((lo h).trans_lt hl) hp.le
  · intro ht
    have hn : ∀ h, 0 ≤ balance h := fun h =>
      (mul_nonneg (mul_pos hr hc).le (nonneg h)).trans (lo h)
    refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h =>
      hb.trans_le (hn h), ?_⟩
    intro b hb
    filter_upwards [ht.eventually (gt_mem_nhds (div_pos hb hr))] with h hu
    apply (hi h).trans_lt
    rw [mul_comm]
    exact (lt_div_iff₀ hr).mp hu


/-- JA29. All controls used in this relabelling are unchanged. -/
theorem decode_bit (z control : Bool) :
    ((z ^^ control) ^^ control) = z := by
  cases z <;> cases control <;> rfl

/-- JA30. Conditional on both r being one, let u and v be the two
non-tie probabilities of L for K=1.  The control block has the same
orientation.  Reversing the orientation in both blocks changes nothing. -/
theorem paired_saving (u v t : ℝ) :
    t * t * ((u * u + v * v) / 2 - (u * v + v * u) / 2)
      = t^2 / 2 * (u - v)^2 := by ring

/-- JA32. A single comparison of two executions suffices. The costs and
the remaining work are normalized by the same positive scale. Both
one-sided allowances must be proved for these actual executions. -/
theorem paired_no_saving (w bias : ℕ → ℕ → ℝ)
    (literal coded rest loss slack : ℕ → ℝ) (c : ℝ) (hc : 0 < c)
    (hw : ∀ h i, 0 ≤ w h i) (hw1 : ∀ h i, w h i ≤ 1)
    (persistent : ∀ i, ∃ a : ℝ, 0 < a ∧ ∀ᶠ h in atTop, a ≤ w h i)
    (tails : ∀ ε : ℝ, 0 < ε → ∃ k : ℕ, ∀ᶠ h in atTop,
      signal w (fun d i => (bias d i)^2) h ≤
        (∑ i ∈ range k, w h i * (bias h i)^2) + ε)
    (price : ∀ h, c * signal w (fun d i => (bias d i)^2) h ≤
      literal h - coded h + rest h)
    (actual : ∀ h, literal h ≤ coded h + loss h)
    (other : ∀ h, rest h ≤ slack h)
    (small : Tendsto (fun h => loss h + slack h) atTop (𝓝 0)) :
    ∀ i, Tendsto (fun h => (bias h i)^2) atTop (𝓝 0) := by
  apply (joint_iff w (fun d i => (bias d i)^2) hw (fun _ _ => sq_nonneg _)
    hw1 persistent tails).mp
  refine tendsto_order.2 ⟨fun b hb => Eventually.of_forall fun h => ?_, ?_⟩
  · exact lt_of_lt_of_le hb
      (sum_nonneg fun i _ => mul_nonneg (hw h i) (sq_nonneg _))
  · intro b hb
    filter_upwards [small.eventually (gt_mem_nhds (mul_pos hc hb))] with h hs
    apply lt_of_mul_lt_mul_left _ hc.le
    refine (price h).trans_lt (lt_of_le_of_lt ?_ hs)
    linarith only [actual h, other h]

/-- JA38. A fixed reader with an injective decoding map forces the
printed word even when the implementation is chosen after the question. -/
theorem fixed_decoder {Word Answer : Type*} (D : Word → Answer)
    (hd : Function.Injective D) (T flipT : Word) (print : Bool → Word)
    (correct : ∀ q, D (print q) = if q then D flipT else D T) :
    print false = T ∧ print true = flipT := by
  exact ⟨hd (correct false), hd (correct true)⟩

/-- JA41. Each prefix may have its own normalization and arbitrarily
large separate charges. Only the odds bound and four one-sided estimates are used. -/
theorem readout_gap (K R : Bool → Bool → ℝ) (l r : Bool → ℝ) (a b e : ℝ)
    (account : ∀ u v, K u v = (if u == v then a else b) + l u + r v + R u v)
    (odds : mixed K ≤ e)
    (diag₀ : R false false ≤ e) (diag₁ : R true true ≤ e)
    (off₀ : -e ≤ R false true) (off₁ : -e ≤ R true false) :
    b - a ≤ 3 * e := by
  have h : mixed K = b - a + mixed R := by
    unfold mixed
    rw [account, account, account, account]
    simp
    ring
  rw [h] at odds
  unfold mixed at odds
  linarith

/-- JA43. Before optimizing over the tilt, the good set supplies the
lower bound on the exponential moment. A positive limiting signal
would force its logarithmic rarity per block to stay positive. -/
theorem readout_rarity (s e k c t : ℝ) (ht : 0 < t)
    (hc : 0 < c)
    (moment : ∀ z : ℝ, 0 < z → z * (s - 3 * e) ≤ k + 5 * c^2 * z^2 / 16)
    (gap : t ≤ s - 3 * e) :
    4 * t^2 ≤ 5 * c^2 * k := by
  have hd : 0 < 5 * c^2 := mul_pos (by norm_num) (pow_pos hc _)
  let z := 8 * t / (5 * c^2)
  have hz : 0 < z := div_pos (mul_pos (by norm_num) ht) hd
  have hz' : 5 * c^2 * z = 8 * t := mul_div_cancel₀ _ hd.ne'
  have h := (mul_le_mul_of_nonneg_left gap hz.le).trans (moment z hz)
  have h' := mul_le_mul_of_nonneg_left h hd.le
  have eq : 5 * c^2 * (k + 5 * c^2 * z^2 / 16) =
      5 * c^2 * k + (5 * c^2 * z)^2 / 16 := by ring
  rw [eq, ← mul_assoc, hz'] at h'
  linarith

/-- JA68–72. All three directional derivatives use the same past.
The two complementary continuations share the same price and derivative. -/
theorem continuation_cancel (q L dq dL P Zs Z₁ Z₀ e₁ e₀ : ℝ)
    (stop : Zs = P) (one : Z₁ = P + L * dq + q * dL + e₁)
    (zero : Z₀ = P - L * dq + (1 - q) * dL + e₀) :
    (1 - q) * (Z₁ - Zs - e₁) - q * (Z₀ - Zs - e₀) = L * dq := by
  rw [stop, one, zero]
  ring

/-- JA68–72. The error bound is uniform even at q = 0 and q = 1. -/
theorem continuation_bound (q L dq dL P Zs Z₁ Z₀ e₁ e₀ r t : ℝ)
    (stop : Zs = P) (one : Z₁ = P + L * dq + q * dL + e₁)
    (zero : Z₀ = P - L * dq + (1 - q) * dL + e₀)
    (hq : 0 ≤ q) (hq' : q ≤ 1)
    (hs : |Zs| ≤ r) (h₁ : |Z₁| ≤ r) (h₀ : |Z₀| ≤ r)
    (he₁ : |e₁| ≤ t) (he₀ : |e₀| ≤ t) :
    |L * dq| ≤ 2 * r + t := by
  have part (Z e : ℝ) (hZ : |Z| ≤ r) (he : |e| ≤ t) :
      |Z - Zs - e| ≤ 2 * r + t := by
    linarith only [abs_sub Z Zs, abs_sub (Z - Zs) e, hZ, hs, he]
  have hc := sub_nonneg.mpr hq'
  rw [← continuation_cancel q L dq dL P Zs Z₁ Z₀ e₁ e₀ stop one zero]
  refine (abs_sub _ _).trans ?_
  rw [abs_mul, abs_mul, abs_of_nonneg hc, abs_of_nonneg hq]
  exact (add_le_add (mul_le_mul_of_nonneg_left (part Z₁ e₁ h₁ he₁) hc)
    (mul_le_mul_of_nonneg_left (part Z₀ e₀ h₀ he₀) hq)).trans_eq (by ring)

/-- JA90–96. One positive output and its overlap with the baseline. -/
theorem overlap_deficit (pF pB x : ℝ) (hp : 0 < pF) (hx : x^2 ≤ pF * pB) :
    pB - x^2 / pF = (pB * pF - x^2) / pF ∧ 0 ≤ pB - x^2 / pF := by
  rw [sub_div, mul_div_cancel_right₀ _ hp.ne']
  exact ⟨rfl, sub_nonneg.mpr ((div_le_iff₀ hp).mpr (mul_comm pF pB ▸ hx))⟩

/-- At a matched output the first variation recovers the baseline rate. -/
theorem matched_overlap_rate (pF pB x dF dB dX : ℝ) (hp : 0 < pF)
    (hF : pF = pB) (hX : pB = x) (hd : 2 * dX = dF + dB) :
    (2 * x * dX * pF - x^2 * dF) / pF^2 = dB := by
  rw [← hX, ← hF, div_eq_iff (pow_ne_zero 2 hp.ne')]
  linarith only [congrArg (fun a : ℝ => a * pF^2) hd]

/-- The two passive weights give a signed response to the output rate. -/
theorem golden_overlap_rate (p dq μ₀ μ₁ dh : ℝ) (hp : p + p^2 = 1)
    (h₀ : μ₀ = p^2) (h₁ : μ₁ = p^3) (hr : dh = μ₀ * (-dq) + μ₁ * dq) :
    dh = -(p^4) * dq := by
  rw [hr, h₀, h₁]
  linarith only [congrArg (fun a : ℝ => a * p^2 * dq) hp]

section EventOverlap

open scoped RealInnerProductSpace

variable {V ι : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- JB1–5. The event vectors can include all retained memory. -/
theorem event_overlap_bound (s : Finset ι) (u v : ι → V) :
    |∑ i ∈ s, ⟪u i, v i⟫| ≤ ∑ i ∈ s, ‖u i‖ * ‖v i‖ :=
  (Finset.abs_sum_le_sum_abs _ _).trans
    (sum_le_sum fun i _ => abs_real_inner_le_norm (u i) (v i))

private theorem signed_deficit (x y : V) (σ : ℝ) (hs : |σ| = 1) :
    ‖x‖ * ‖y‖ - σ * ⟪x, y⟫ =
      ‖x‖ * ‖y‖ / 2 * ‖‖x‖⁻¹ • x - σ • (‖y‖⁻¹ • y)‖ ^ 2 := by
  by_cases hx : x = 0
  · simp [hx]
  by_cases hy : y = 0
  · simp [hy]
  have normed (z : V) (hz : z ≠ 0) : ‖‖z‖⁻¹ • z‖ = 1 := by
    rw [norm_smul, norm_inv, Real.norm_of_nonneg (norm_nonneg z),
      inv_mul_cancel₀ (norm_ne_zero_iff.mpr hz)]
  have scaled : (‖x‖ * ‖y‖) * ⟪‖x‖⁻¹ • x, ‖y‖⁻¹ • y⟫ = ⟪x, y⟫ := by
    rw [mul_assoc, ← real_inner_smul_right, ← real_inner_smul_left,
      smul_inv_smul₀ (norm_ne_zero_iff.mpr hx), smul_inv_smul₀ (norm_ne_zero_iff.mpr hy)]
  rw [norm_sub_sq_real, normed x hx, norm_smul σ, normed y hy, Real.norm_eq_abs,
    hs, real_inner_smul_right, ← scaled]
  ring

/-- The sign is chosen once for the entire sum. Zero vectors have zero
weight and require no nonvanishing hypothesis. -/
theorem event_overlap_deficit (s : Finset ι) (u v : ι → V) :
    ∃ σ : ℝ, |σ| = 1 ∧
      (∑ i ∈ s, ‖u i‖ * ‖v i‖) - |∑ i ∈ s, ⟪u i, v i⟫| =
        ∑ i ∈ s, ‖u i‖ * ‖v i‖ / 2 *
          ‖‖u i‖⁻¹ • u i - σ • (‖v i‖⁻¹ • v i)‖ ^ 2 := by
  have sign (a : ℝ) : ∃ σ : ℝ, |σ| = 1 ∧ |a| = σ * a := by
    rcases le_total 0 a with h | h
    · exact ⟨1, abs_one, by rw [abs_of_nonneg h, one_mul]⟩
    · exact ⟨-1, by simp, by rw [abs_of_nonpos h, neg_one_mul]⟩
  obtain ⟨σ, hs, h⟩ := sign (∑ i ∈ s, ⟪u i, v i⟫)
  refine ⟨σ, hs, ?_⟩
  rw [h, Finset.mul_sum, ← Finset.sum_sub_distrib]
  exact Finset.sum_congr rfl fun i _ => signed_deficit (u i) (v i) σ hs

/-- In particular the two NPS2 events may use different memory vectors. -/
theorem event_overlap_saturated (s : Finset ι) (w : ι → V) (a b : ι → ℝ)
    (ha : ∀ i ∈ s, 0 ≤ a i) (hb : ∀ i ∈ s, 0 ≤ b i) :
    |∑ i ∈ s, ⟪a i • w i, b i • w i⟫| =
      ∑ i ∈ s, ‖a i • w i‖ * ‖b i • w i‖ := by
  have eq (i : ι) (hi : i ∈ s) : ⟪a i • w i, b i • w i⟫ =
      ‖a i • w i‖ * ‖b i • w i‖ := by
    rw [real_inner_smul_left, real_inner_smul_right, real_inner_self_eq_norm_sq,
      norm_smul, norm_smul, Real.norm_of_nonneg (ha i hi), Real.norm_of_nonneg (hb i hi)]
    ring
  rw [Finset.sum_congr rfl eq]
  exact abs_of_nonneg (sum_nonneg fun _ _ => mul_nonneg (norm_nonneg _) (norm_nonneg _))

end EventOverlap

/-- JB42. T is the actual positive scale g s t. Endpoint errors are
measured before dividing by either the scale or the response gain. -/
theorem preparation_secant_bound (T G ω δ E c qPlus qMinus SPlus SMinus : ℝ)
    (hT : 0 < T) (hG : 0 < G)
    (hqPlus : |qPlus - T * ω| ≤ δ) (hqMinus : |qMinus + T * ω| ≤ δ)
    (hSPlus : |SPlus - (c + G * qPlus)| ≤ E) (hSMinus : |SMinus - (c + G * qMinus)| ≤ E) :
    |(SPlus - SMinus) / (2 * G * T) - ω| ≤ δ / T + E / (G * T) ∧
      (SPlus = SMinus → |ω| ≤ δ / T + E / (G * T)) := by
  have den : 0 < 2 * G * T := mul_pos (mul_pos zero_lt_two hG) hT
  have price (S q x : ℝ) (hs : |S - (c + G * q)| ≤ E) (hx : |q - x| ≤ δ) :
      |S - (c + G * x)| ≤ E + G * δ := by
    rw [show S - (c + G * x) = (S - (c + G * q)) + G * (q - x) by ring]
    refine (abs_add_le _ _).trans (add_le_add hs ?_)
    rw [abs_mul, abs_of_pos hG]
    exact mul_le_mul_of_nonneg_left hx hG.le
  have bound : |(SPlus - SMinus) / (2 * G * T) - ω| ≤ δ / T + E / (G * T) := by
    have hp := price SPlus qPlus (T * ω) hSPlus hqPlus
    have hm := price SMinus qMinus (-(T * ω)) hSMinus (by rwa [sub_neg_eq_add])
    have eq : (SPlus - SMinus) / (2 * G * T) - ω =
        ((SPlus - (c + G * (T * ω))) - (SMinus - (c + G * -(T * ω)))) / (2 * G * T) := by
      rw [eq_div_iff den.ne', sub_mul, div_mul_cancel₀ _ den.ne']
      ring
    rw [eq, abs_div, abs_of_pos den, div_le_iff₀ den]
    refine (abs_sub _ _).trans ((add_le_add hp hm).trans_eq ?_)
    calc
      _ = 2 * G * (δ / T * T) + 2 * (E / (G * T) * (G * T)) := by
        rw [div_mul_cancel₀ _ hT.ne', div_mul_cancel₀ _ (mul_pos hG hT).ne']
        ring
      _ = _ := by ring
  refine ⟨bound, fun h => ?_⟩
  simpa only [h, sub_self, zero_div, zero_sub, abs_neg] using bound

end PairedSettings
