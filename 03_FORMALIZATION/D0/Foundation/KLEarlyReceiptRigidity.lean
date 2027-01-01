import Mathlib.Algebra.BigOperators.Field
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Analysis.SpecialFunctions.Pow.Real
import Mathlib.Data.Fintype.Prod
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# KL / Gibbs Prefix-Code and Early-Receipt Rigidity (`D0.Foundation`)

Formalizes the information-theoretic KL / Kraft–Gibbs rigidity theorems that uniquely
pin code weights `r_t(x)` and endpoint credits `s_t(x), u_t(x)` to the true occupied
measure `μ(x)` without assuming intermediate stage normalizers (promoted and cleaned
from `D0GRExecution.lean`).

## Main Proved Results (0 `sorry`, 0 custom `axiom`)
1. **Pointwise Code-Information Gap (`code_gap`)**:
   - For `0 < m ≤ s` and `0 < r`, `0 ≤ r - m - m log (r / s)` with equality iff `r = m ∧ s = m`.
2. **Global KL Prefix-Code Rigidity (`price_of_log_bound`, `every_occupied_price`)**:
   - Prefix-code admissibility `∑_x r_t(x) ≤ 1`, information lower bound `μ(x) ≤ s_t(x)`,
     and non-negative mean log return force `r_t(x) = s_t(x) = μ(x)` at every stage `t` and name `x`.
3. **Anchored, Early-Receipt, and Two-Header Self-Calibration
   (`anchored_audit`, `growing_return`, `early_receipt`, `two_paid_headers`)**:
   - Eliminates unknown global normalizers `Z` and unknown header rates `a_t ∈ (0, 1]` using
     a single early receipt or two disjoint paid headers.
4. **Passive-Delivery and Interval Rigidity
   (`passive_bill`, `price_from_same_receiver`, `paid_whole`, `paid_interval`)**:
   - Proves exact weight identification `r_t = s_t = u_t = μ` across any paid interval without
     contractivity hypotheses on unobserved internal clock stages.
-/

namespace D0.Foundation.KLEarlyReceiptRigidity

open Finset

/-- Pointwise KL / prefix-code gap on a positive mass `m`:
    `0 ≤ r - m - m log (r / s)` with equality iff `r = m` and `s = m`. -/
theorem code_gap (m r s : ℝ) (hm : 0 < m) (hr : 0 < r) (hs : m ≤ s) :
    0 ≤ r - m - m * Real.log (r / s) ∧
    (r - m - m * Real.log (r / s) = 0 → r = m ∧ s = m) := by
  have hp := lt_of_lt_of_le hm hs
  have h := Real.log_le_sub_one_of_pos (div_pos hr hm)
  have h₁ : m * Real.log (r / m) ≤ r - m := by
    have h₂ := mul_le_mul_of_nonneg_left h hm.le
    rwa [mul_sub, mul_div_cancel₀ _ hm.ne', mul_one] at h₂
  have h₂ : Real.log (r / s) ≤ Real.log (r / m) := by
    exact Real.strictMonoOn_log.monotoneOn (div_pos hr hp) (div_pos hr hm)
      (div_le_div_of_nonneg_left hr.le hm hs)
  have h₃ := mul_le_mul_of_nonneg_left h₂ hm.le
  constructor
  · linarith
  intro hz
  have eq : r = m := by
    by_contra ne
    have hlt := Real.log_lt_sub_one_of_pos (div_pos hr hm)
      (mt (div_eq_one_iff_eq hm.ne').mp ne)
    have h₄ := mul_lt_mul_of_pos_left hlt hm
    rw [mul_sub, mul_div_cancel₀ _ hm.ne', mul_one] at h₄
    linarith
  refine ⟨eq, ?_⟩
  by_contra ne
  have lt := lt_of_le_of_ne hs (Ne.symm ne)
  have h₄ := Real.strictMonoOn_log (div_pos hr hp) (div_pos hr hm)
    (div_lt_div_of_pos_left hr hm lt)
  have h₅ := mul_lt_mul_of_pos_left h₄ hm
  linarith

/-- Mean log return bound + Kraft prefix inequality `∑_x r_t(x) ≤ 1` + `μ(x) ≤ s_t(x)`
    uniquely force `r_t(x) = μ(x)` and `s_t(x) = μ(x)` everywhere. -/
theorem price_of_log_bound {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (info : ∀ t x, μ x ≤ s t x)
    (bound : 0 ≤ ∑ x, μ x * Real.log (∏ t, r t x / s t x)) :
    ∀ t x, r t x = μ x ∧ s t x = μ x := by
  let d (t : T) (x : X) := r t x - μ x - μ x * Real.log (r t x / s t x)
  have pos : ∀ t x, 0 ≤ d t x :=
    fun t x => (code_gap _ _ _ (positive x) (gross t x) (info t x)).1
  have acc : ∑ t, ∑ x, d t x ≤ 0 := by
    simp only [d, Finset.sum_sub_distrib]
    rw [Finset.sum_comm (f := fun t x => μ x * Real.log (r t x / s t x))]
    have good : 0 ≤ ∑ x, ∑ t, μ x * Real.log (r t x / s t x) := by
      refine bound.trans_eq (Finset.sum_congr rfl ?_)
      intro x _
      have nz : ∀ t ∈ (univ : Finset T), r t x / s t x ≠ 0 :=
        fun t _ => (div_pos (gross t x) (lt_of_lt_of_le (positive x) (info t x))).ne'
      rw [← Finset.mul_sum, ← Real.log_prod nz]
    rw [← Finset.sum_sub_distrib]
    exact sub_nonpos.mpr ((Finset.sum_nonpos
      (fun t _ => by rw [total]; exact sub_nonpos.mpr (prefixCode t))).trans good)
  have curve : ∀ t ∈ univ, 0 ≤ ∑ x, d t x :=
    fun t _ => Finset.sum_nonneg (fun x _ => pos t x)
  have h := (Finset.sum_eq_zero_iff_of_nonneg curve).mp
    (le_antisymm acc (Finset.sum_nonneg curve))
  intro t x
  have h' := (Finset.sum_eq_zero_iff_of_nonneg (s := (univ : Finset X))
    (fun y _ => pos t y)).mp (h t (mem_univ t)) x (mem_univ x)
  exact (code_gap _ _ _ (positive x) (gross t x) (info t x)).2 h'

/-- Unit total product return `∏_t (r_t(x) / s_t(x)) = 1` on each name forces exact calibration. -/
theorem every_occupied_price {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (info : ∀ t x, μ x ≤ s t x)
    (returned : ∀ x, (∏ t, r t x / s t x) = 1) :
    ∀ t x, r t x = μ x ∧ s t x = μ x := by
  apply price_of_log_bound μ r s positive total gross prefixCode info
  simp [returned]

/-- One anchored reference name `old` with `power_t(old) = 1` pins the global partition factor `Z = 1`
    and forces exact calibration on all names. -/
theorem anchored_audit {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s : T → X → ℝ) (power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (info : ∀ t x, μ x ≤ s t x) (next : Equiv.Perm T)
    (joined : ∀ t x, power t x = r t x ^ 2 / (s t x * s (next t) x))
    (old : X) (timely : ∀ t, power t old = 1)
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x := by
  have Zne : Z ≠ 0 := by
    intro hz
    have h := normalized old
    rw [hz, div_zero] at h
    exact (positive old).ne h
  have hz : Z = 1 := by
    have h := (div_eq_iff Zne).mp (normalized old)
    simp only [timely, Finset.prod_const_one] at h
    exact mul_left_cancel₀ (positive old).ne' h.symm
  apply every_occupied_price μ r s positive total gross prefixCode info
  intro x
  have h : ∏ t, power t x = 1 := by
    have eq := normalized x
    rw [hz, div_one] at eq
    exact mul_left_cancel₀ (positive x).ne' (by rwa [mul_one])
  have hp : 0 < ∏ t, r t x / s t x :=
    Finset.prod_pos fun t _ =>
      div_pos (gross t x) (lt_of_lt_of_le (positive x) (info t x))
  have sq : (∏ t, r t x / s t x) ^ 2 = 1 := by
    simp only [joined, Finset.prod_div_distrib, Finset.prod_mul_distrib,
      Finset.prod_pow, Equiv.prod_comp next (fun t => s t x)] at h
    rw [Finset.prod_div_distrib, div_pow, pow_two (∏ t, s t x)]
    exact h
  nlinarith

/-- Asymmetric two-end version (`s_t` at start, `u_t` at finish) via geometric-mean reduction. -/
theorem growing_return {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (old : X) (timely : ∀ t, power t old = 1)
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  let m (t : T) (x : X) := Real.sqrt (s t x * u t x)
  have square (t x) : m t x * m t x = s t x * u t x :=
    Real.mul_self_sqrt (mul_nonneg ((positive x).le.trans (start t x))
      ((positive x).le.trans (finish t x)))
  have le (t x) : μ x ≤ m t x := by
    have h := mul_le_mul (start t x) (finish t x)
      (positive x).le ((positive x).le.trans (start t x))
    rw [← square] at h
    have hn : 0 ≤ m t x := Real.sqrt_nonneg _
    nlinarith
  have all := anchored_audit μ r m power positive total gross prefixCode le
    (Equiv.refl T) (fun t x => by rw [joint, Equiv.refl_apply, square])
    old timely Z normalized
  intro t x
  obtain ⟨hr, hm⟩ := all t x
  have h := square t x
  rw [hm] at h
  have h₁ := start t x
  have h₂ := finish t x
  have h₃ := positive x
  refine ⟨hr, le_antisymm ?_ h₁, le_antisymm ?_ h₂⟩
  · exact le_of_mul_le_mul_right
      ((mul_le_mul_of_nonneg_left h₂ (h₃.le.trans h₁)).trans_eq h.symm) h₃
  · exact le_of_mul_le_mul_left
      ((mul_le_mul_of_nonneg_right h₁ (h₃.le.trans h₂)).trans_eq h.symm) h₃

/-- Ratio of consecutive prefix normalizers from a single positive reference mass `μ`. -/
theorem prefix_charge (μ a b k Z W : ℝ) (pos : 0 < μ)
    (ha : μ * a / Z = μ) (hb : μ * b / W = μ)
    (step : b = a * k) : k = W / Z := by
  have hZ : Z ≠ 0 := fun e => by
    rw [e, div_zero] at ha
    exact pos.ne ha
  have hW : W ≠ 0 := fun e => by
    rw [e, div_zero] at hb
    exact pos.ne hb
  have r := mul_left_cancel₀ pos.ne' ((div_eq_iff hZ).mp ha)
  have s := mul_left_cancel₀ pos.ne' ((div_eq_iff hW).mp hb)
  exact (eq_div_iff hZ).mpr (by rw [mul_comm, ← r, ← step, s])

/-- Closed cyclic transport of non-vanishing local amplitudes pins the product of local multipliers to `1`. -/
theorem receipt_cycle {T : Type*} [Fintype T]
    (next : Equiv.Perm T) (c x : T → ℝ)
    (nonzero : ∀ i, x i ≠ 0) (same : ∀ i, x (next i) = c i * x i) :
    (∏ i, c i) = 1 := by
  have h : (∏ i, c i) * ∏ i, x i = ∏ i, x i := by
    simp only [← Finset.prod_mul_distrib, ← same, Equiv.prod_comp next x]
  exact mul_right_cancel₀ (Finset.prod_ne_zero_iff.mpr (fun i _ => nonzero i))
    (h.trans (one_mul _).symm)

/-- **Early-Receipt Rigidity**: Reading `old` at entry while reading remaining names after final
    paid transfer pins `Z = 1` and `r_t = s_t = u_t = μ` globally. -/
theorem early_receipt {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ) (old : X)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (more : μ old < 1) (gross : ∀ t x, 0 < r t x)
    (prefixCode : ∀ t, ∑ x, r t x ≤ 1) (letter : ∀ t, r t old ≤ μ old)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x)
    (early : μ old / (μ old + (1 - μ old) * Z) ≤ μ old) :
    Z = 1 ∧ ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  classical
  have hp := positive old
  have unit (t) : 0 < power t old ∧ power t old ≤ 1 := by
    have h := gross t old
    have l := start t old
    have w := finish t old
    have hs := hp.trans_le l
    have hu := hp.trans_le w
    rw [joint]
    refine ⟨by positivity, (div_le_one (by positivity)).mpr ?_⟩
    rw [sq]
    exact mul_le_mul ((letter t).trans l) ((letter t).trans w) h.le hs.le
  have zn : Z ≠ 0 := by
    intro hz
    have h := normalized old
    rw [hz, div_zero] at h
    exact hp.ne h
  have scale := mul_left_cancel₀ hp.ne' ((div_eq_iff zn).mp (normalized old))
  have zp : 0 < Z := scale ▸ Finset.prod_pos (s := Finset.univ)
    (f := fun t => power t old) (fun t _ => (unit t).1)
  have h₁ : 1 ≤ Z := by
    have b := sub_pos.mpr more
    have h := (div_le_iff₀ (show 0 < μ old + (1 - μ old) * Z by positivity)).mp early
    apply le_of_mul_le_mul_left _ b
    have h' := le_of_mul_le_mul_left (show μ old * 1 ≤ μ old * (μ old + (1 - μ old) * Z)
      by rwa [mul_one]) hp
    linarith
  have each (t) : Z ≤ power t old := by
    have b : (∏ i ∈ Finset.univ.erase t, power i old) ≤ 1 :=
      Finset.prod_le_one (fun i _ => (unit i).1.le) (fun i _ => (unit i).2)
    rw [← scale, ← Finset.prod_erase_mul _ _ (Finset.mem_univ t)]
    simpa using mul_le_mul_of_nonneg_right b (unit t).1.le
  have exactUnit (t) := le_antisymm (unit t).2 (h₁.trans (each t))
  exact ⟨scale.symm.trans (Finset.prod_eq_one fun t _ => exactUnit t),
    growing_return μ r s u power positive total gross prefixCode start finish joint
      old exactUnit Z normalized⟩

/-- **Two-Paid-Headers Rigidity**: Two disjoint invocations of an unknown header rate `a_t ∈ (0, 1]`
    in the complementary code budget force `a_t = 1` and `r_t = s_t = u_t = μ`. -/
theorem two_paid_headers {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ) (a : T → ℝ) (old : X)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (more : μ old < 1)
    (rate : ∀ t, 0 < a t) (cap : ∀ t, a t ≤ 1)
    (header : ∀ t, r t old = μ old * a t ∧ s t old = μ old ∧ u t old = μ old)
    (twice : ∀ t, (∑ x, r t x) - r t old ≤ (1 - μ old) * a t ^ 2)
    (gross : ∀ t x, 0 < r t x)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (Z : ℝ) (normalized : ∀ x, μ x * (∏ t, power t x) / Z = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have bound (t) : (∑ x, r t x / a t) ≤ μ old + (1 - μ old) * a t := by
    rw [← Finset.sum_div, div_le_iff₀ (rate t)]
    linarith [(header t).1, twice t]
  have code (t) : (∑ x, r t x / a t) ≤ 1 :=
    (bound t).trans (by nlinarith [more, cap t])
  have test (t) : power t old / a t ^ 2 = 1 := by
    obtain ⟨grossA, startA, endA⟩ := header t
    rw [joint, grossA, startA, endA]
    have h := positive old
    have k := rate t
    field_simp
  let W := ∏ t, a t ^ 2
  have w : W ≠ 0 := (Finset.prod_pos fun t _ => pow_pos (rate t) 2).ne'
  have ret (x) : μ x * (∏ t, power t x / a t ^ 2) / (Z / W) = μ x := by
    rw [Finset.prod_div_distrib, ← mul_div_assoc, div_div_div_cancel_right₀ w]
    exact normalized x
  have all := growing_return μ (fun t x => r t x / a t) s u
    (fun t x => power t x / a t ^ 2) positive total
    (fun t x => div_pos (gross t x) (rate t)) code start finish
    (fun t x => by dsimp only; rw [joint, div_pow, div_right_comm]) old test (Z / W) ret
  intro t x
  have exactSum : (∑ y, r t y / a t) = 1 :=
    (Finset.sum_congr rfl (fun y _ => (all t y).1)).trans total
  have paid : a t = 1 := by
    have h := bound t
    rw [exactSum] at h
    by_contra ne
    nlinarith [mul_pos (sub_pos.mpr more) (sub_pos.mpr (lt_of_le_of_ne (cap t) ne))]
  simpa only [paid, div_one] using all t x

/-- Cross-ratio elimination of three unknown detector/handover normalizers `c, d, f > 0`. -/
theorem paid_power {b h R c d f w : ℝ} (hb : 0 < b) (hh : 0 < h)
    (hr : 0 < R) (hc : 0 < c) (hd : 0 < d) (hf : 0 < f)
    {q qA rA rB L LB : ℝ}
    (late : q = h / c) (lateA : qA = b / c)
    (mixA : rA = b / d) (mixB : rB = R / d)
    (whole : L = w * h / f) (wholeB : LB = R / f) :
    L * qA * rB / (q * LB * rA) = w := by
  rw [late, lateA, mixA, mixB, whole, wholeB]
  field_simp

/-- Passive delivery domination `received(x) ≤ ∏_t power_t(x)` with non-negative mean log receipt. -/
theorem passive_bill {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (received : X → ℝ) (pos : ∀ x, 0 < received x)
    (passive : ∀ x, received x ≤ ∏ t, power t x)
    (observed : 0 ≤ ∑ x, μ x * Real.log (received x)) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  let R (w : T × Bool) := r w.1
  let S (w : T × Bool) := if w.2 then s w.1 else u w.1
  have bill : ∀ w x, R w x = μ x ∧ S w x = μ x := by
    apply price_of_log_bound μ R S positive total
    · exact fun w x => gross w.1 x
    · exact fun w => prefixCode w.1
    · rintro ⟨t, _ | _⟩
      · exact finish t
      · exact start t
    · refine observed.trans (Finset.sum_le_sum fun x _ => ?_)
      rw [Fintype.prod_prod_type]
      simp only [Fintype.prod_bool, R, S, if_true, Bool.false_eq_true, if_false,
        div_mul_div_comm, ← pow_two, ← joint]
      exact mul_le_mul_of_nonneg_left
        (Real.log_le_log (pos x) (passive x)) (positive x).le
  exact fun t x => ⟨(bill (t, true) x).1, (bill (t, true) x).2, (bill (t, false) x).2⟩

/-- Same-receiver calibration via three matched offers with unknown normalizers `c, d, f`. -/
theorem price_from_same_receiver {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (A : X) (w h q L : X → ℝ) (R c d f rA rB LB : ℝ)
    (visible : ∀ x, 0 < h x) (present : 0 < R)
    (hc : 0 < c) (hd : 0 < d) (hf : 0 < f)
    (late : ∀ x, q x = h x / c)
    (mixA : rA = h A / d) (mixB : rB = R / d)
    (whole : ∀ x, L x = w x * h x / f) (wholeB : LB = R / f)
    (same : ∀ x, L x = q x) (sameA : rA = q A) (sameB : rB = LB)
    (passive : ∀ x, w x ≤ ∏ t, power t x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have unit (x) : w x = 1 := by
    rw [← paid_power (visible A) (visible x) present hc hd hf
      (late x) (late A) mixA mixB (whole x) wholeB, same, sameA, sameB]
    rw [late, late, wholeB]
    have ha := visible A
    have hx := visible x
    field_simp
  apply passive_bill μ r s u power positive total gross prefixCode start finish joint w
  · exact fun x => zero_lt_one.trans_eq (unit x).symm
  · exact passive
  · simp [unit]

/-- Variance-collapse or literal-visit closure on a stopping cut with unit mean power. -/
theorem paid_whole {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    (amplitude : X → ℝ) (paths : ∀ x, amplitude x ^ 2 = ∏ t, power t x)
    (early : 1 ≤ ∑ x, μ x * amplitude x ^ 2)
    (test : (∑ x, μ x * amplitude x ^ 2) ≤ (∑ x, μ x * amplitude x) ^ 2 ∨
      ∀ t x, r t x ≤ μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  have sat (d : X → ℝ) (hd : ∀ x, 0 ≤ d x) (h : (∑ x, μ x * d x) ≤ 0) (x : X) :
      d x = 0 := by
    have nonneg (i) (_ : i ∈ Finset.univ) := mul_nonneg (positive i).le (hd i)
    have eq := le_antisymm h (Finset.sum_nonneg nonneg)
    exact (mul_eq_zero.mp ((Finset.sum_eq_zero_iff_of_nonneg nonneg).mp eq
      x (Finset.mem_univ x))).resolve_left (positive x).ne'
  apply passive_bill μ r s u power positive total gross prefixCode start finish joint
    (fun _ => 1) (fun _ => zero_lt_one) _ (by simp)
  intro x
  rw [← paths]
  rcases test with h | visits
  · let q := ∑ i, μ i * amplitude i
    have variance : (∑ i, μ i * (amplitude i - q) ^ 2) ≤ 0 := by
      have e (z : ℝ) : ∑ i, μ i * (amplitude i - z) ^ 2 =
          (∑ i, μ i * amplitude i ^ 2) - 2 * z * (∑ i, μ i * amplitude i) +
          z ^ 2 * (∑ i, μ i) := by
        rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
        exact Finset.sum_congr rfl fun i _ => by ring
      rw [e q, total]
      unfold q
      linarith
    have eq := sat (fun i => (amplitude i - q) ^ 2) (fun i => sq_nonneg _) variance x
    rw [sub_eq_zero.mp (sq_eq_zero_iff.mp eq)]
    exact early.trans h
  · have upper (i) : 0 ≤ 1 - amplitude i ^ 2 := by
      rw [sub_nonneg, paths]
      apply Finset.prod_le_one
      · intro t _
        rw [joint]
        exact div_nonneg (sq_nonneg _) (mul_nonneg ((positive i).le.trans (start t i))
          ((positive i).le.trans (finish t i)))
      intro t _
      have hs := (visits t i).trans (start t i)
      have hu := (visits t i).trans (finish t i)
      rw [joint, div_le_one (mul_pos ((gross t i).trans_le hs) ((gross t i).trans_le hu)), sq]
      exact mul_le_mul hs hu (gross t i).le ((gross t i).le.trans hs)
    have zero : (∑ i, μ i * (1 - amplitude i ^ 2)) ≤ 0 := by
      simp only [mul_sub, mul_one, Finset.sum_sub_distrib, total, sub_nonpos]
      exact early
    exact (sub_eq_zero.mp (sat _ upper zero x)).le

/-- **Paid-Interval Rigidity**: Matching paid prefix and delivery factors (`z = f > 0`)
    forces `r_t = s_t = u_t = μ` across every stage without assumptions on internal normalizers. -/
theorem paid_interval {T X : Type*} [Fintype T] [Fintype X]
    (μ : X → ℝ) (r s u power : T → X → ℝ)
    (positive : ∀ x, 0 < μ x) (total : ∑ x, μ x = 1)
    (gross : ∀ t x, 0 < r t x) (prefixCode : ∀ t, ∑ x, r t x ≤ 1)
    (start : ∀ t x, μ x ≤ s t x) (finish : ∀ t x, μ x ≤ u t x)
    (joint : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x))
    {z f : ℝ} (pos : 0 < z) (tie : z = f)
    (normalized : ∀ x, μ x * (z * ∏ t, power t x) / f = μ x) :
    ∀ t x, r t x = μ x ∧ s t x = μ x ∧ u t x = μ x := by
  subst f
  let a (x : X) := Real.sqrt (∏ t, power t x)
  have paid (x) : ∏ t, power t x = 1 := by
    have h := mul_left_cancel₀ (positive x).ne' ((div_eq_iff pos.ne').mp (normalized x))
    exact mul_left_cancel₀ pos.ne' (h.trans (mul_one _).symm)
  have unit (x) : a x = 1 := by simp [a, paid]
  refine paid_whole μ r s u power positive total gross prefixCode start finish joint a
    ?_ ?_ ?_
  · intro x
    simp [unit, paid]
  · simp [unit, total]
  · exact Or.inl (by simp [unit, total])

end D0.Foundation.KLEarlyReceiptRigidity
