import D0.Phi

/-!
# Finite readings of the golden split

Book 01 §01.25. A bounded decision, a fresh sample inside a retained label,
and the probability of recovering a lost bit have different tests.
Book 01 also gives a fair draw that minimizes mean work without a clock limit.
Book 03 §03.28 uses integer cut inequalities to bound the cost of any grouping
of words and the last cost of a tree after three local improvements.
-/

namespace D0

/-- An event probability in any finite binary decision tree is in [0,1]. -/
theorem FiniteSplitEvent.bounds {x z : ℝ} (h : FiniteSplitEvent x z)
    (hx : 0 ≤ x) (hx' : x ≤ 1) : 0 ≤ z ∧ z ≤ 1 := by
  induction h with
  | never => exact ⟨le_rfl, zero_le_one⟩
  | always => exact ⟨zero_le_one, le_rfl⟩
  | read _ _ iu iv =>
    have hs := sub_nonneg.mpr hx'
    exact ⟨add_nonneg (mul_nonneg hx iu.1) (mul_nonneg hs iv.1),
      by linarith [mul_le_mul_of_nonneg_left iu.2 hx, mul_le_mul_of_nonneg_left iv.2 hs]⟩

private theorem p_range : 1 / 2 ≤ p ∧ p < 1 := by
  constructor
  · nlinarith [p_positive, p_unit_closure]
  · nlinarith [p_positive, p_unit_closure]

theorem FiniteSplitEvent.compl {x z : ℝ} (h : FiniteSplitEvent x z) :
    FiniteSplitEvent x (1-z) := by
  induction h with
  | never => simpa using FiniteSplitEvent.always (x := x)
  | always => simpa using FiniteSplitEvent.never (x := x)
  | read _ _ iu iv =>
    convert FiniteSplitEvent.read iu iv using 1
    ring

private theorem p_letter : FiniteSplitEvent p p := by
  simpa using FiniteSplitEvent.read (x := p) .always .never

-- Choose the less probable answer to the requested question. If its mass
-- is a+b*p ≤ 1/2, it fits entirely inside A. On A ask for (a+b)+a*p.
private theorem split_smaller (a b : ℤ)
    (hl : 0 ≤ (a : ℝ) + b*p) (hu : (a : ℝ) + b*p ≤ 1/2)
    (ih : ∀ c d : ℤ, d.natAbs < b.natAbs → 0 ≤ (c : ℝ) + d*p →
      (c : ℝ) + d*p ≤ 1 → FiniteSplitEvent p ((c : ℝ) + d*p)) :
    FiniteSplitEvent p ((a : ℝ) + b*p) := by
  have hp : 1/2 < p ∧ p < 2/3 := by
    constructor <;> nlinarith [p_unit_closure, p_positive]
  by_cases h : b.natAbs ≤ 1
  · have ha : -1 < (a : ℝ) ∧ (a : ℝ) < 2 := by
      have hb : -1 ≤ (b : ℝ) ∧ (b : ℝ) ≤ 1 := by
        exact_mod_cast (show -1 ≤ b ∧ b ≤ 1 by omega)
      constructor <;> nlinarith [p_positive]
    have ha' : -1 < a ∧ a < 2 := by exact_mod_cast ha
    rcases (show a = 0 ∨ a = 1 by omega) with rfl | rfl <;>
      rcases (show b = -1 ∨ b = 0 ∨ b = 1 by omega) with rfl | rfl | rfl <;>
      push_cast at * <;> first | linarith | simpa using FiniteSplitEvent.never (x := p)
                               | simpa [sub_eq_add_neg] using p_letter.compl
  have had : a.natAbs < b.natAbs := by
    rcases (show b ≤ -2 ∨ 2 ≤ b by omega) with hb | hb
    · have hb' : (b : ℝ) ≤ -2 := by exact_mod_cast hb
      have : (b : ℝ) < a ∧ (a : ℝ) < -b := by constructor <;> nlinarith
      have : b < a ∧ a < -b := by exact_mod_cast this
      omega
    · have hb' : (2 : ℝ) ≤ b := by exact_mod_cast hb
      have : -(b : ℝ) < a ∧ (a : ℝ) < b := by constructor <;> nlinarith
      have : -b < a ∧ a < b := by exact_mod_cast this
      omega
  have he : p * (((a+b : ℤ) : ℝ) + a*p) = a + (b : ℝ)*p := by
    push_cast
    linear_combination (a : ℝ) * p_unit_closure
  have hsub := ih (a+b) a had
    (nonneg_of_mul_nonneg_right (he.symm ▸ hl) p_positive)
    (le_of_mul_le_mul_left (by rw [he, mul_one]; linarith) p_positive)
  simpa only [mul_zero, add_zero, he] using FiniteSplitEvent.read hsub .never

/-- Binary event synthesis uses just one undecided branch at a time.
The coefficient of p decreases in absolute value until the last letter. -/
theorem finite_event_iff {z : ℝ} :
    FiniteSplitEvent p z ↔ z ∈ splitMasses p ∧ 0 ≤ z ∧ z ≤ 1 := by
  constructor
  · intro h
    exact ⟨h.mem_splitMasses ⟨1, -1, by push_cast; linarith [p_unit_closure]⟩,
      h.bounds p_positive.le p_range.2.le⟩
  · rintro ⟨⟨a, b, rfl⟩, hl, hu⟩
    induction b using WellFounded.induction (measure Int.natAbs).wf generalizing a with
    | h b ih =>
      rcases le_total ((a : ℝ) + b*p) (1/2) with hs | hs
      · exact split_smaller a b hl hs (fun c d h => ih d h c)
      have hc := split_smaller (1-a) (-b) (by push_cast; linarith) (by push_cast; linarith)
        (fun c d h => ih d (by simpa using h) c)
      convert hc.compl using 1
      push_cast
      ring

private theorem split_monic {x : ℝ} (h : x ∈ splitMasses p) :
    ∃ a b : ℤ, x ^ 2 = (a : ℝ) + b * x := by
  obtain ⟨c, d, rfl⟩ := h
  refine ⟨d^2 + c*d - c^2, 2*c - d, ?_⟩
  push_cast
  linear_combination (d : ℝ)^2 * p_unit_closure

-- If x and 1/x are signed masses, their two monic equations give both
-- directions of the original comparison test. This rules out units in (p,1).
private theorem split_unit_le {x : ℝ} (hx : x ∈ splitMasses p)
    (hi : x⁻¹ ∈ splitMasses p) (h : x < 1) : x ≤ p := by
  by_contra! hpx
  have he := mul_inv_cancel₀ (p_positive.trans hpx).ne'
  obtain ⟨a, b, ha⟩ := split_monic hx
  obtain ⟨c, d, hc⟩ := split_monic hi
  refine hpx.ne' ((heavy_branch_iff_golden (p_range.1.trans hpx.le) h).mp ?_)
  apply (split_masses_test x).mpr
  refine ⟨a, b, d, c, ha, ?_⟩
  linear_combination x^2 * hc + ((d : ℝ) * x - 1 - x * x⁻¹) * he

private theorem split_pow_mem_iff (n : ℕ) (x : ℝ) :
    p^n * x ∈ splitMasses p ↔ x ∈ splitMasses p := by
  have he := (heavy_branch_iff_golden p_range.1 p_range.2).mpr rfl
  induction n with
  | zero => simp
  | succ n ih =>
    rw [pow_succ', mul_assoc]
    refine Iff.trans ?_ ih
    constructor
    · intro h
      rw [← he] at h
      obtain ⟨y, hy, hy'⟩ := h
      exact mul_left_cancel₀ p_positive.ne' hy' ▸ hy
    · intro h
      rw [← he]
      exact ⟨_, h, rfl⟩

private theorem split_unit_pow (n : ℕ) {x : ℝ}
    (hx : x ∈ splitMasses p) (hi : x⁻¹ ∈ splitMasses p) (hl : p ^ n ≤ x) (hu : x ≤ 1) :
    ∃ j : ℕ, j ≤ n ∧ x = p ^ j := by
  induction n generalizing x with
  | zero => exact ⟨0, le_rfl, le_antisymm (by simpa using hu) hl⟩
  | succ n ih =>
    rcases hu.eq_or_lt with he | ht
    · exact ⟨0, Nat.zero_le _, by simpa using he⟩
    have hxp := split_unit_le hx hi ht
    have hy : x / p ∈ splitMasses p := by
      apply (split_pow_mem_iff 1 _).mp
      rw [pow_one, mul_div_cancel₀ _ p_positive.ne']
      exact hx
    have hyi : (x / p)⁻¹ ∈ splitMasses p := by
      rw [inv_div, div_eq_mul_inv]
      simpa using (split_pow_mem_iff 1 _).mpr hi
    have hyl : p ^ n ≤ x / p := by
      rwa [le_div_iff₀ p_positive, ← pow_succ]
    obtain ⟨j, hj, hj'⟩ := ih hy hyi hyl ((div_le_one p_positive).mpr hxp)
    exact ⟨j+1, Nat.succ_le_succ hj, by rw [pow_succ, ← hj', div_mul_cancel₀ _ p_positive.ne']⟩

/-- Inside an already retained event of mass x, a fresh bounded reading can
produce a specified absolute address mass p^n exactly when x itself is a power
p^j with j ≤ n. This concerns the law of a fresh sample. -/
theorem exact_address_iff {x : ℝ} (hx : FiniteSplitEvent p x) (n : ℕ) :
    (∃ u, FiniteSplitEvent p u ∧ x * u = p^n) ↔ ∃ j : ℕ, j ≤ n ∧ x = p^j := by
  constructor
  · rintro ⟨u, hu, he⟩
    obtain ⟨hxg, hx0, hx1⟩ := finite_event_iff.mp hx
    obtain ⟨hug, _, hu1⟩ := finite_event_iff.mp hu
    have hl : p^n ≤ x := he ▸ mul_le_of_le_one_right hx0 hu1
    apply split_unit_pow n hxg _ hl hx1
    apply (split_pow_mem_iff n _).mp
    rw [← he, mul_comm x u, mul_assoc, mul_inv_cancel₀ (lt_of_lt_of_le
      (pow_pos p_positive n) hl).ne', mul_one]
    exact hug
  · rintro ⟨j, hj, rfl⟩
    refine ⟨p^(n-j), ?_, by rw [← pow_add, Nat.add_sub_of_le hj]⟩
    generalize n-j = k
    induction k with
    | zero => simpa using FiniteSplitEvent.always (x := p)
    | succ k ih => simpa [pow_succ'] using FiniteSplitEvent.read ih .never

/-! ## Timing of a retained label

The coefficient sequence `e` is the change in internal counts when a single
label p^j is represented by a collection of words. It vanishes before j. A
unit can enter at j, later counts are bounded by the two preceding counts.
At every cut the undelivered mass p^(n+1) (e(n+1) + p e(n)) is nonnegative.
See Book 03 §03.27 for the derivation from address counts. -/

/-- Negative coefficients in a schedule require a strictly positive neighbour.
This uses the exact remainder at a finite cut and integrality. -/
private theorem split_adjacent {a b : ℤ} (hr : 0 ≤ (b : ℝ) + p * a) (hb : b < 0) :
    1 ≤ a + b := by
  have hb' : (b : ℝ) < 0 := by exact_mod_cast hb
  have ha : 0 < (a : ℝ) := pos_of_mul_pos_right (by linarith : 0 < p * a) p_positive.le
  have : (0 : ℝ) < a + (b : ℝ) := by nlinarith [p_range.2]
  have : (0 : ℤ) < a + b := by exact_mod_cast this
  omega

/-- Drop any nonadjacent set of levels. Every prefix of the remaining
coefficient changes of one label still has nonnegative sum. -/
theorem split_masked_sum (e : ℕ → ℤ) (drop : ℕ → Prop) [DecidablePred drop]
    (hsep : ∀ n, drop (n+1) → ¬ drop n)
    (h0 : 0 ≤ e 0 ∧ e 0 ≤ 1 ∧ e 1 ≤ 1)
    (hstep : ∀ n, e (n+2) ≤ max 1 (e n + e (n+1)))
    (hrem : ∀ n, 0 ≤ (e (n+1) : ℝ) + p * e n) (m : ℕ) :
    0 ≤ ∑ k ∈ Finset.range m, if drop k then 0 else e k := by
  let S (n : ℕ) := ∑ k ∈ Finset.range (n+1), if drop k then 0 else e k
  have aux (n : ℕ) : 0 ≤ S n ∧ e n ≤ S n + 1 ∧ (¬ drop n → e (n+1) ≤ S n + 1) := by
    induction n with
    | zero =>
      simp [S]
      split <;> omega
    | succ n ih =>
      have hs : S (n+1) = S n + if drop (n+1) then 0 else e (n+1) := by
        unfold S
        rw [Finset.sum_range_succ]
      by_cases hd : drop (n+1)
      · have he := ih.2.2 (hsep n hd)
        rw [if_pos hd] at hs
        exact ⟨by omega, by omega, fun hn => (hn hd).elim⟩
      · rw [if_neg hd] at hs
        have hp : 0 ≤ S (n+1) := by
          by_cases h : e (n+1) < 0
          · have := split_adjacent (hrem n) h
            omega
          · omega
        have := hstep n
        exact ⟨hp, by omega, fun _ => by change e (n+2) ≤ S (n+1) + 1; omega⟩
  cases m with
  | zero => simp
  | succ n => exact (aux n).1

/-- Among exact rearrangements of the same labels the schedule with negative
node counts replaced by zero minimizes cumulative internal counts at every cut.
`b` is the original signed count and `e i` the change for label `i`. -/
theorem address_prefix_minimum {ι : Type*} (s : Finset ι) (b : ℕ → ℤ) (e : ι → ℕ → ℤ)
    (hb : ∀ n, 0 ≤ (b (n+1) : ℝ) + p * b n)
    (h0 : ∀ i ∈ s, 0 ≤ e i 0 ∧ e i 0 ≤ 1 ∧ e i 1 ≤ 1)
    (hstep : ∀ i ∈ s, ∀ n, e i (n+2) ≤ max 1 (e i n + e i (n+1)))
    (hrem : ∀ i ∈ s, ∀ n, 0 ≤ (e i (n+1) : ℝ) + p * e i n)
    (htree : ∀ n, 0 ≤ b n + ∑ i ∈ s, e i n) (m : ℕ) :
    (∑ k ∈ Finset.range m, max (b k) 0) ≤
    ∑ k ∈ Finset.range m, (b k + ∑ i ∈ s, e i k) := by
  have hsep (n : ℕ) (h : b (n+1) < 0) : ¬ b n < 0 := by
    have := split_adjacent (hb n) h
    omega
  have hsum : 0 ≤ ∑ i ∈ s, ∑ k ∈ Finset.range m, if b k < 0 then 0 else e i k :=
    Finset.sum_nonneg fun i hi => split_masked_sum (e i) (fun k => b k < 0) hsep
      (h0 i hi) (hstep i hi) (hrem i hi) m
  rw [Finset.sum_comm] at hsum
  refine le_trans (le_add_of_nonneg_right hsum) ?_
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun k _ => ?_
  rcases lt_or_ge (b k) 0 with h | h
  · simpa [h, max_eq_right h.le] using htree k
  · simp [not_lt.mpr h, max_eq_left h]

/-- A minimum at every prefix also minimizes any decreasing nonnegative
charge per internal node, in particular the payments (p + 2p²) p^k. -/
theorem address_weighted_minimum (f g : ℕ → ℤ) (w : ℕ → ℝ)
    (hw : ∀ n, 0 ≤ w n) (hdec : Antitone w)
    (h : ∀ n, ∑ k ∈ Finset.range n, f k ≤ ∑ k ∈ Finset.range n, g k) (m : ℕ) :
    ∑ k ∈ Finset.range m, w k * f k ≤ ∑ k ∈ Finset.range m, w k * g k := by
  let S (n : ℕ) : ℝ := ∑ k ∈ Finset.range n, ((g k : ℝ) - f k)
  have hp (n : ℕ) : 0 ≤ S n := by
    unfold S
    rw [Finset.sum_sub_distrib, sub_nonneg]
    exact_mod_cast h n
  have aux : w m * S m ≤ ∑ k ∈ Finset.range m, w k * ((g k : ℝ) - f k) := by
    induction m with
    | zero => simp [S]
    | succ m ih =>
      have hs : S (m+1) = S m + ((g m : ℝ) - f m) := Finset.sum_range_succ _ _
      rw [Finset.sum_range_succ, hs]
      refine le_trans (mul_le_mul_of_nonneg_right (hdec (Nat.le_succ m)) (hp (m+1) |>.trans_eq hs)) ?_
      rw [mul_add]
      exact add_le_add_left ih _
  have hn := (mul_nonneg (hw m) (hp m)).trans aux
  simpa only [mul_sub, Finset.sum_sub_distrib, sub_nonneg] using hn

/-! ## Best approximation to a fair bit by a fixed deadline in letters

A deterministic bit on n letters is a full binary tree with a Boolean label
at each leaf. The signed mean is twice the signed bias. Flipping the sign
after every A gives parity. -/

namespace GoldenAddress

inductive BitTree : ℕ → Type
  | leaf (s : Bool) : BitTree 0
  | read {n : ℕ} (a b : BitTree n) : BitTree (n+1)

private noncomputable def sign (s : Bool) : ℝ := if s then -1 else 1

/-- Evaluate the same decision tree at either root of t+t²=1. -/
noncomputable def mean (t : ℝ) : {n : ℕ} → BitTree n → ℝ
  | _, .leaf s => sign s
  | _, .read a b => t * mean t a + t^2 * mean t b

/-- The initial Boolean value is flipped once per A. -/
def parity : (n : ℕ) → Bool → BitTree n
  | 0, s => .leaf s
  | n+1, s => .read (parity n (!s)) (parity n s)

private noncomputable def q : ℝ := -1-p

private theorem q_root : q + q^2 = 1 := by unfold q; nlinarith [p_unit_closure]

-- The mean is in 1+2 Z[p], with the same integer coefficients at both roots.
private theorem odd_coefficients {n : ℕ} (x : BitTree n) :
    ∃ a b : ℤ, ∀ t : ℝ, t+t^2=1 → mean t x = 2*a+1+2*b*t := by
  induction x with
  | leaf s =>
    cases s
    · exact ⟨0, 0, fun _ _ => by simp [mean, sign]⟩
    · exact ⟨-1, 0, fun _ _ => by norm_num [mean, sign]⟩
  | read _ _ iu iv =>
    obtain ⟨a, b, hu⟩ := iu
    obtain ⟨c, d, hv⟩ := iv
    refine ⟨c+b-d, a-c-b+2*d, fun t ht => ?_⟩
    rw [mean, hu t ht, hv t ht]
    push_cast
    linear_combination (2*(b : ℝ)+2*c-2*d+1+2*d*t) * ht

private theorem odd_norm {n : ℕ} (x : BitTree n) :
    1 ≤ |mean p x| * |mean q x| := by
  obtain ⟨a, b, h⟩ := odd_coefficients x
  let m : ℤ := 2*a^2+2*a-(2*a+1)*b-2*b^2
  have he : mean p x * mean q x = ((2*m+1 : ℤ) : ℝ) := by
    rw [h p p_unit_closure, h q q_root]
    unfold m q
    push_cast
    linear_combination -4*(b : ℝ)^2 * p_unit_closure
  rw [← abs_mul, he]
  exact_mod_cast (show 1 ≤ |2*m+1| by rw [le_abs]; omega)

-- At the other root only the parity labelling can align every sign.
private theorem conjugate_max {n : ℕ} (x : BitTree n) (s : Bool) :
    sign s * mean q x ≤ (1+p)^(3*n) ∧
    (sign s * mean q x = (1+p)^(3*n) ↔ x = parity n s) := by
  induction x generalizing s with
  | leaf t => cases t <;> cases s <;> norm_num [parity, sign, mean]
  | @read n u v iu iv =>
    obtain ⟨hu, heu⟩ := iu (!s)
    obtain ⟨hv, hev⟩ := iv s
    have hp : 0 < 1+p := by linarith [p_positive]
    have hs : sign (!s) = -sign s := by cases s <;> simp [sign]
    have he : (1+p)^(3*(n+1)) - sign s * mean q (.read u v) =
        (1+p)*((1+p)^(3*n) - sign (!s) * mean q u) +
        (1+p)^2*((1+p)^(3*n) - sign s * mean q v) := by
      rw [mean, hs, Nat.mul_succ, pow_add]
      unfold q
      linear_combination (1+p)^(3*n)*(1+p)*p_unit_closure
    have h1 := mul_nonneg hp.le (sub_nonneg.mpr hu)
    have h2 := mul_nonneg (sq_nonneg (1+p)) (sub_nonneg.mpr hv)
    refine ⟨by linarith, ?_⟩
    rw [parity, BitTree.read.injEq, ← heu, ← hev]
    constructor
    · intro h
      constructor
      · by_contra hne
        have hx := mul_pos hp (sub_pos.mpr (lt_of_le_of_ne hu hne))
        linarith
      · by_contra hne
        have hx := mul_pos (sq_pos_of_pos hp) (sub_pos.mpr (lt_of_le_of_ne hv hne))
        linarith
    · rintro ⟨h, h'⟩
      simp only [h, h', sub_self, mul_zero, add_zero] at he
      exact (sub_eq_zero.mp he).symm

private theorem parity_abs (n : ℕ) (s : Bool) : |mean p (parity n s)| = p^(3*n) := by
  have h (k : ℕ) (t : Bool) : mean p (parity k t) = sign t * (-p^3)^k := by
    induction k generalizing t with
    | zero => simp [mean, parity]
    | succ k ih =>
      have ht : sign (!t) = -sign t := by cases t <;> simp [sign]
      rw [parity, mean, ih, ih, ht, pow_succ]
      linear_combination (sign t)*(-p^3)^k*p*p_unit_closure
  rw [h, abs_mul, abs_pow, abs_neg, abs_of_pos (pow_pos p_positive 3), ← pow_mul]
  cases s <;> simp [sign]

/-- For any deterministic decision on n fresh letters, the absolute bias
is at least p^(3n)/2. Only the two parities attain it. -/
theorem parity_optimum {n : ℕ} (x : BitTree n) :
    p^(3*n) ≤ |mean p x| ∧ (|mean p x| = p^(3*n) ↔ ∃ s, x = parity n s) := by
  obtain ⟨s, hs⟩ : ∃ s : Bool, |mean q x| = sign s * mean q x := by
    rcases le_total 0 (mean q x) with h | h
    · exact ⟨false, by simp [sign, abs_of_nonneg h]⟩
    · exact ⟨true, by simp [sign, abs_of_nonpos h]⟩
  have hn := odd_norm x
  have he : p^(3*n)*(1+p)^(3*n) = 1 := by
    rw [← mul_pow, show p*(1+p) = 1 by nlinarith [p_unit_closure], one_pow]
  obtain ⟨hq, heq⟩ := conjugate_max x s
  rw [← hs] at hq heq
  constructor
  · apply le_of_mul_le_mul_right _ (pow_pos (show 0 < 1+p by linarith [p_positive]) (3*n))
    rw [he]
    exact hn.trans (mul_le_mul_of_nonneg_left hq (abs_nonneg _))
  · constructor
    · intro h
      refine ⟨s, heq.mp (le_antisymm hq ?_)⟩
      rw [h] at hn
      exact le_of_mul_le_mul_left (he.le.trans hn) (pow_pos p_positive _)
    · rintro ⟨t, rfl⟩
      exact parity_abs n t

/-! ## Fair decisions without a predetermined deadline -/

/-- Expected work up to cost 3n. B and AA pay two, AB pays three and repeats. -/
noncomputable def trialBill : ℕ → ℝ
  | 0 => 0
  | n+1 => 2 + p^3 + p^3 * trialBill n

theorem trialBill_eq (n : ℕ) : trialBill n = (2+3*p/2) * (1-(p^3)^n) := by
  induction n with
  | zero => simp [trialBill]
  | succ n ih =>
    rw [trialBill, ih, pow_succ]
    linear_combination (3*p^2/2 + 3*p/2) * p_unit_closure

/-- r k is the mass of *one* answer still undelivered just before cost k.
Every completed word at that cost removes exactly p^k. No assumption on
future termination times is needed. Add the two inequalities for a bit. -/
theorem fair_work_minimum (r : ℕ → ℝ) (hr : r 0 = 1/2) (hpos : ∀ k, 0 ≤ r k)
    (hstep : ∀ k, ∃ a : ℕ, r (k+1) + a*p^k = r k) (n : ℕ) :
    trialBill n ≤ 2 * ∑ k ∈ Finset.range (3*n), r (k+1) := by
  induction n generalizing r with
  | zero => simp [trialBill]
  | succ n ih =>
    have still (k : ℕ) (h : r k = 1/2) (hp : 1/2 < p^k) : r (k+1) = 1/2 := by
      obtain ⟨a, ha⟩ := hstep k
      by_cases hz : a = 0
      · simpa [hz, h] using ha
      have : (1 : ℝ) ≤ a := by exact_mod_cast Nat.one_le_iff_ne_zero.mpr hz
      nlinarith [hpos (k+1)]
    have h1 := still 0 hr (by norm_num)
    have h2 := still 1 h1 (by rw [pow_one]; nlinarith [p_unit_closure, p_positive])
    rw [show 3*(n+1) = 3 + 3*n by omega, Finset.sum_range_add]
    have bill : ∑ k ∈ Finset.range 3, r (k+1) = 1 + r 3 := by
      rw [Finset.sum_range_succ, Finset.sum_range_succ, Finset.sum_range_succ,
          Finset.sum_range_zero]
      linarith
    rw [bill]
    obtain ⟨a, ha⟩ := hstep 2
    have hp3 : 0 < p^3 := pow_pos p_positive 3
    by_cases hz : a = 0
    · simp only [hz, Nat.cast_zero, zero_mul, add_zero] at ha
      have hsum : 0 ≤ ∑ k ∈ Finset.range (3*n), r (3+k+1) :=
        Finset.sum_nonneg fun _ _ => hpos _
      rw [trialBill_eq]
      linarith [mul_nonneg (show 0 ≤ 2+3*p/2 by linarith [p_positive])
        (pow_nonneg hp3.le (n+1)), show p < 2/3 by nlinarith [p_positive, p_unit_closure]]
    have hone : a = 1 := by
      by_contra! hn
      have : (2 : ℝ) ≤ a := by exact_mod_cast (show 2 ≤ a by omega)
      nlinarith [hpos 3, p_positive, p_unit_closure,
        mul_le_mul_of_nonneg_right this (sq_nonneg p)]
    have h3 : r 3 = p^3/2 := by
      rw [hone, Nat.cast_one] at ha
      linarith [congrArg (fun x => (p+1)*x) p_unit_closure]
    let s (k : ℕ) := r (3+k) / p^3
    have hs (k : ℕ) : ∃ a : ℕ, s (k+1) + a*p^k = s k := by
      obtain ⟨b, hb⟩ := hstep (3+k)
      rw [pow_add] at hb
      refine ⟨b, ?_⟩
      unfold s
      rw [← Nat.add_assoc, ← hb]
      rw [add_div, mul_left_comm (b : ℝ), mul_comm (p^3), mul_div_cancel_right₀ _ hp3.ne']
    have base : s 0 = 1/2 := by
      simp only [s, add_zero, h3]
      rw [div_eq_iff hp3.ne']
      ring
    have ht := ih s base (fun k => div_nonneg (hpos _) hp3.le) hs
    simp only [s, ← Nat.add_assoc, ← Finset.sum_div] at ht
    rw [trialBill, h3]
    rw [← mul_div_assoc, le_div_iff₀ hp3] at ht
    linarith

/-! ## A sufficient deadline for least expected work

The coordinates at cost k count words of costs k−1 and k, even when the
reading decided earlier. Expanding all earlier words to this cut gives an
integer comparison between two trees without cancellation of real numbers. -/

/-- Move one cut forward by one cost unit. -/
def advance (c : ℕ × ℕ) : ℕ × ℕ := (c.1+c.2, c.1)

/-- Counts at the cut from the leaves already assigned to one label. -/
def leafCut (a : ℕ → ℕ) : ℕ → ℕ × ℕ
  | 0 => (0, a 0)
  | k+1 => ((advance (leafCut a k)).1, (leafCut a k).1 + a (k+1))

private noncomputable def weight (c : ℕ × ℕ) : ℝ := c.2 - p*c.1

private theorem advance_weight (c : ℕ × ℕ) (k : ℕ) :
    weight (advance^[k] c) = (-p)^k * weight c := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply', pow_succ, mul_comm ((-p)^k), mul_assoc, ← ih]
    generalize advance^[k] c = x
    unfold weight advance
    push_cast
    linear_combination -(x.1 : ℝ) * p_unit_closure

private theorem leaf_step (a : ℕ → ℕ) (k : ℕ) :
    weight (leafCut a (k+1)) = a (k+1) - p*weight (leafCut a k) := by
  unfold weight
  rw [leafCut]
  simp only [advance, Nat.cast_add]
  linear_combination -(↑(leafCut a k).1 : ℝ) * p_unit_closure

-- The signed sum at a cut is a contracting recurrence with digits 0,1,2.
private theorem small_digits {a : ℕ → ℕ} (ha : ∀ k, a k ≤ 2) (k : ℕ) :
    -2 < weight (leafCut a k) ∧ weight (leafCut a k) < 2+2*p := by
  induction k with
  | zero =>
    have h : (a 0 : ℝ) ≤ 2 := by exact_mod_cast ha 0
    simp only [weight, leafCut, Nat.cast_zero, mul_zero, sub_zero]
    constructor <;> linarith [Nat.cast_nonneg (α := ℝ) (a 0), p_positive]
  | succ k ih =>
    have h : (a (k+1) : ℝ) ≤ 2 := by exact_mod_cast ha (k+1)
    rw [leaf_step]
    constructor
    · nlinarith [Nat.cast_nonneg (α := ℝ) (a (k+1)), p_unit_closure,
        mul_lt_mul_of_pos_left ih.2 p_positive]
    · linarith [mul_lt_mul_of_pos_left ih.1 p_positive]

private theorem final_digit {a : ℕ → ℕ} (ha : ∀ k, a k ≤ 2) (k : ℕ)
    (h3 : a k ≤ 1) (h1 : a (k+2) = 0) (h0 : 0 < a (k+3)) :
    2*p^3 < weight (leafCut a (k+3)) := by
  have aux : weight (leafCut a k) < 1+2*p := by
    have h : (a k : ℝ) ≤ 1 := by exact_mod_cast h3
    cases k with
    | zero => simp only [weight, leafCut, Nat.cast_zero, mul_zero]; linarith [p_positive]
    | succ k =>
      rw [leaf_step]
      linarith [mul_lt_mul_of_pos_left (small_digits ha k).1 p_positive]
  have h : 1 ≤ (a (k+3) : ℝ) := by exact_mod_cast h0
  have he : 1 - p^3*(1+2*p) = 2*p^3 := by
    linear_combination (-2*p^2-p-1) * p_unit_closure
  rw [show k+3 = k+1+1+1 from rfl, leaf_step, leaf_step, leaf_step, h1, Nat.cast_zero]
  linarith only [he, h, mul_lt_mul_of_pos_left aux (pow_pos p_positive 3),
    mul_nonneg (pow_pos p_positive 2).le (Nat.cast_nonneg (α := ℝ) (a (k+1)))]

private theorem scaled_fib (n : ℕ) (hn : 2 ≤ n) : (Nat.fib n : ℝ) * p^n ≤ 2*p^3 := by
  obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le' hn
  clear hn
  induction n using Nat.twoStepInduction with
  | zero =>
    have h : 1 ≤ 2*p := by linarith [p_range.1]
    rw [show Nat.fib (0+2) = 1 by decide, Nat.cast_one, one_mul, zero_add]
    linarith only [mul_le_mul_of_nonneg_left h (sq_nonneg p)]
  | one => rw [show Nat.fib (1+2) = 2 by decide, Nat.cast_ofNat]
  | more n h0 h1 =>
    rw [Nat.fib_add_two, Nat.cast_add, pow_succ, pow_succ]
    rw [pow_succ] at h1
    linarith only [mul_le_mul_of_nonneg_right h1 p_positive.le,
      mul_le_mul_of_nonneg_right h0 (sq_nonneg p),
      congrArg (fun x : ℝ => (2*p^3)*x) p_unit_closure]

-- Any union of labels uses at most the two available counts at the early
-- deadline d. Moving these counts to a later cut contracts the signed sum.
private theorem late_cut {d k : ℕ} (hd : 3 ≤ d) (hk : 2*d ≤ k+1)
    {u v : ℕ} (hu : u ≤ Nat.fib d) (hv : v ≤ Nat.fib (d-1)) :
    |weight (advance^[k-d] (u,v))| ≤ 2*p^3 := by
  rw [advance_weight, abs_mul, abs_pow, abs_neg, abs_of_pos p_positive, weight]
  simp only
  have hu' : (u : ℝ) ≤ Nat.fib d := by exact_mod_cast hu
  have hv' : (v : ℝ) ≤ Nat.fib (d-1) := by exact_mod_cast hv
  have bound (n c r : ℕ) (hn : 2 ≤ n) (hnr : n ≤ r) (hc : (c : ℝ) ≤ Nat.fib n) :
      p^r * c ≤ 2*p^3 :=
    calc
      _ ≤ p^n * (Nat.fib n : ℝ) := mul_le_mul
        (pow_le_pow_of_le_one p_positive.le p_range.2.le hnr) hc
        (Nat.cast_nonneg _) (pow_nonneg p_positive.le _)
      _ ≤ _ := by rw [mul_comm]; exact scaled_fib n hn
  rw [← abs_of_nonneg (pow_nonneg p_positive.le (k-d)), ← abs_mul, abs_le]
  have h1 := bound d u (k-d+1) (by omega) (by omega) hu'
  have h2 := bound (d-1) v (k-d) (by omega) (by omega) hv'
  rw [pow_succ] at h1
  constructor <;> linarith only [h1, h2,
    mul_nonneg (pow_nonneg p_positive.le (k-d)) (Nat.cast_nonneg (α := ℝ) v),
    mul_nonneg (mul_nonneg (pow_nonneg p_positive.le (k-d)) p_positive.le)
      (Nat.cast_nonneg (α := ℝ) u)]

/-- For arbitrary label masses attainable by cost d, a finite schedule with
no local improvement ends by cost 2d−2. Here I counts internal nodes and
a counts leaves per label. The two cut coordinates match after refinement.
The book gives the three exchanges behind htwo, hone and hsep. -/
theorem deadline_bound {ι : Type*} (s : Finset ι) (I : ℕ → ℕ)
    (a : ι → ℕ → ℕ) (u v : ι → ℕ) (d K : ℕ) (hd : 3 ≤ d)
    (hu : ∑ i ∈ s, u i ≤ Nat.fib d) (hv : ∑ i ∈ s, v i ≤ Nat.fib (d-1))
    (hcut : d ≤ K → ∀ i ∈ s, leafCut (a i) K = advance^[K-d] (u i, v i))
    (hflow : ∀ k, (∑ i ∈ s, a i (k+2)) + I (k+2) = I k + I (k+1))
    (hlast : I K = 0 ∧ I (K-1) = 0 ∧ 0 < I (K-2))
    (htwo : ∀ i ∈ s, ∀ k, a i k ≤ 2)
    (hone : ∀ i ∈ s, ∀ k, 0 < I k → a i (k+1) ≤ 1)
    (hsep : ∀ i ∈ s, ∀ k, 0 < I k → a i (k+1) = 0 ∨ a i (k+2) = 0) :
    K ≤ 2*d-2 := by
  classical
  by_contra! h
  have hk : 2*d ≤ K+1 := by omega
  specialize hcut (by omega)
  have bound (t : Finset ι) (ht : t ⊆ s) :
      -(2*p^3) ≤ (∑ i ∈ t, weight (leafCut (a i) K)) ∧
      (∑ i ∈ t, weight (leafCut (a i) K)) ≤ 2*p^3 := by
    have hsum : ∑ i ∈ t, weight (leafCut (a i) K) =
        weight (advance^[K-d] (∑ i ∈ t, u i, ∑ i ∈ t, v i)) := by
      simp_rw [Finset.sum_congr rfl (fun i hi => congrArg weight (hcut i (ht hi)))]
      simp only [advance_weight]
      simp only [weight, Nat.cast_sum, Finset.mul_sum, Finset.sum_sub_distrib, mul_sub]
    rw [hsum]
    exact abs_le.mp (late_cut hd hk
      ((Finset.sum_le_sum_of_subset ht).trans hu) ((Finset.sum_le_sum_of_subset ht).trans hv))
  obtain ⟨k, rfl⟩ := Nat.exists_eq_add_of_le' (show 5 ≤ K by omega)
  change I (k+5) = 0 ∧ I (k+4) = 0 ∧ 0 < I (k+3) at hlast
  -- A last leaf forces a double occurrence three levels earlier.
  have last : (∑ i ∈ s, a i (k+5)) ≠ 0 := by
    have hx := hflow (k+3)
    simp only [Nat.add_assoc, Nat.reduceAdd] at hx
    omega
  obtain ⟨i, hi, hi'⟩ := Finset.exists_ne_zero_of_sum_ne_zero last
  have h4 := (hsep i hi (k+3) hlast.2.2).resolve_right hi'
  have h1 : I (k+1) = 0 := by
    by_contra! hpos
    have hb := bound {i} (by simpa using hi)
    rw [Finset.sum_singleton] at hb
    exact (final_digit (htwo i hi) (k+2)
      (hone i hi (k+1) (Nat.pos_of_ne_zero hpos)) h4 (Nat.pos_of_ne_zero hi')).not_ge hb.2
  have h2 : 0 < I (k+2) := by
    have hx := hflow (k+1)
    simp only [Nat.add_assoc, Nat.reduceAdd] at hx
    omega
  have hz : 0 < I k := by have := hflow k; omega
  -- The penultimate leaves now have two different labels. Neither can
  -- occur at the last level. Their combined signed sum is too large.
  have hsum : 2 ≤ ∑ i ∈ s, a i (k+4) := by
    have hx := hflow (k+2)
    simp only [Nat.add_assoc, Nat.reduceAdd] at hx
    omega
  obtain ⟨j, hj, hj'⟩ := Finset.exists_ne_zero_of_sum_ne_zero (show
    (∑ i ∈ s, a i (k+4)) ≠ 0 by omega)
  have more : (∑ i ∈ s.erase j, a i (k+4)) ≠ 0 := by
    rw [← Finset.add_sum_erase s (fun i => a i (k+4)) hj] at hsum
    have : a j (k+4) ≤ 1 := hone j hj (k+3) hlast.2.2
    omega
  obtain ⟨l, hl, hl'⟩ := Finset.exists_ne_zero_of_sum_ne_zero more
  obtain ⟨hne, hl⟩ := Finset.mem_erase.mp hl
  have neg (x : ι) (hx : x ∈ s) (hx' : a x (k+4) ≠ 0) :
      weight (leafCut (a x) (k+5)) < -p * (2*p^3) := by
    have he := (hsep x hx (k+3) hlast.2.2).resolve_left hx'
    have ha := (hsep x hx (k+2) h2).resolve_right hx'
    have hw := final_digit (htwo x hx) (k+1) (hone x hx k hz) ha (Nat.pos_of_ne_zero hx')
    rw [leaf_step, he, Nat.cast_zero]
    linarith only [mul_lt_mul_of_pos_left hw p_positive]
  have both := bound {l,j} (Finset.insert_subset_iff.mpr ⟨hl, Finset.singleton_subset_iff.mpr hj⟩)
  rw [Finset.sum_pair hne] at both
  linarith only [neg l hl hl', neg j hj hj', both.1,
    mul_le_mul_of_nonneg_right p_range.1 (pow_nonneg p_positive.le 3)]

/-! ## Nearest fair choice at a deadline in work

At deadline n+1 the available words have costs n and n+1. A signed count
is the number marked yes minus the number marked no in the corresponding
column. Its magnitude and parity are exactly the constraints on the marking.
-/

private def shift (z : ℤ × ℤ) : ℤ × ℤ := (z.1 + z.2, z.1)
private def back (z : ℤ × ℤ) : ℤ × ℤ := (z.2, z.1 - z.2)
private def cap (n : ℕ) := shift^[n] (1, 0)
private def sameParity (z w : ℤ × ℤ) : Prop :=
  z.1 % 2 = w.1 % 2 ∧ z.2 % 2 = w.2 % 2
private noncomputable def readPair (t : ℝ) (z : ℤ × ℤ) : ℝ := z.1 + z.2 * t

private theorem cap_step (n : ℕ) : cap (n+1) = shift (cap n) :=
  Function.iterate_succ_apply' _ _ _

private theorem cap_nat (n : ℕ) :
    cap n = ((↑(advance^[n] (1, 0)).1 : ℤ), (↑(advance^[n] (1, 0)).2 : ℤ)) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [cap_step, ih, Function.iterate_succ_apply' advance]
    simp [shift, advance]

private theorem cap_bounds (n : ℕ) :
    0 ≤ (cap n).2 ∧ (cap n).2 ≤ (cap n).1 ∧ 0 < (cap n).1 := by
  induction n with
  | zero => decide
  | succ n ih => rw [cap_step]; simp only [shift]; omega

private theorem cap_mono {m n : ℕ} (h : m ≤ n) :
    (cap m).1 ≤ (cap n).1 ∧ (cap m).2 ≤ (cap n).2 := by
  induction n, h using Nat.le_induction with
  | base => exact ⟨le_rfl, le_rfl⟩
  | succ n h ih =>
    have := cap_bounds n
    rw [cap_step]
    simp only [shift]
    omega

private theorem back_bounds (m : ℕ) :
    |(back^[m+1] (1,0)).1| ≤ (cap m).2 ∧ |(back^[m+1] (1,0)).2| ≤ (cap m).1 := by
  induction m with
  | zero => decide
  | succ m ih =>
    rw [cap_step, Function.iterate_succ_apply' back (m+1)]
    simp only [shift, back, abs_le] at *
    omega

private theorem shift_back {m n : ℕ} (h : m ≤ n) :
    shift^[n] (back^[n-m] (1,0)) = cap m := by
  rw [show n = m+(n-m) by omega, Nat.add_sub_cancel_left, Function.iterate_add_apply]
  have hb : Function.LeftInverse shift back := by
    rintro ⟨a,b⟩
    simp [shift, back]
  rw [hb.iterate (n-m) (1,0)]
  rfl

private theorem parity_iff (n : ℕ) (z w : ℤ × ℤ) :
    sameParity (shift^[n] z) (shift^[n] w) ↔ sameParity z w := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply' shift n z, Function.iterate_succ_apply' shift n w, ← ih]
    simp only [sameParity, shift]
    omega

private theorem cap_mod (n : ℕ) : sameParity (cap n) (cap (n%3)) := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    by_cases h : n < 3
    · rw [Nat.mod_eq_of_lt h]; exact ⟨rfl,rfl⟩
    obtain ⟨m,rfl⟩ : ∃ m, n = m+3 := ⟨n-3, by omega⟩
    have hx := ih m (by omega)
    rw [show (m+3)%3 = m%3 by omega, cap_step, cap_step, cap_step]
    simp only [sameParity, shift] at *
    omega

private theorem shift_read {t : ℝ} (ht : t+t^2=1) (z : ℤ × ℤ) (n : ℕ) :
    readPair t (shift^[n] z) = (1+t)^n * readPair t z := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Function.iterate_succ_apply', pow_succ', mul_assoc, ← ih]
    simp only [readPair, shift, Int.cast_add]
    linear_combination -(↑(shift^[n] z).2 : ℝ) * ht

private theorem shift_conjugate {n : ℕ} (hn : 2 ≤ n) {z : ℤ × ℤ}
    (h₁ : |z.1| ≤ (cap n).1) (h₂ : |z.2| ≤ (cap n).2) :
    |readPair q (shift^[n] z)| < 1+p := by
  have hc : ((cap n).2 : ℝ) < (cap n).1 := by
    obtain ⟨m,rfl⟩ : ∃ m, n = m+1+1 := ⟨n-2, by omega⟩
    have hx := cap_bounds m
    rw [cap_step, cap_step]
    simp only [shift]
    exact_mod_cast (show (cap m).1 + (cap m).2 <
      (cap m).1 + (cap m).2 + (cap m).1 by omega)
  have h₃ : readPair p (cap n) = (1+p)^n := by
    unfold cap
    rw [shift_read p_unit_closure]
    simp [readPair]
  have hq : |q| = 1+p := by
    unfold q
    rw [abs_of_neg (by linarith [p_positive])]
    ring
  have h₄ : |readPair q z| < (1+p) * (1+p)^n := by
    rw [← h₃]
    unfold readPair
    have ha : |(z.1 : ℝ)| ≤ (cap n).1 := by exact_mod_cast h₁
    have hb : |(z.2 : ℝ)| ≤ (cap n).2 := by exact_mod_cast h₂
    refine lt_of_le_of_lt (abs_add_le _ _) ?_
    rw [abs_mul, hq]
    have hp := mul_lt_mul_of_pos_left hc p_positive
    have hb' := mul_le_mul_of_nonneg_right hb (show 0 ≤ 1+p by linarith [p_positive])
    have hu := congrArg (fun x : ℝ => (↑(cap n).2 : ℝ)*x) p_unit_closure
    dsimp at hu
    linarith
  rw [shift_read q_root, abs_mul, abs_pow, show 1+q = -p by unfold q; ring,
    abs_neg, abs_of_pos p_positive]
  refine lt_of_lt_of_eq (mul_lt_mul_of_pos_left h₄ (pow_pos p_positive n)) ?_
  rw [mul_left_comm, ← mul_pow, show p*(1+p)=1 by nlinarith [p_unit_closure], one_pow, mul_one]

-- At this scale there are only two possible magnitudes below (1+p)^2.
private theorem small_rectangle (r : ℕ) (hr : r < 3) (z : ℤ × ℤ)
    (hm : sameParity z (cap r)) (hq : |readPair q z| < 1+p) :
    (1+p)^r ≤ |readPair p z| := by
  have hp : 1/2 < p := by nlinarith [p_positive, p_unit_closure]
  by_cases h : (1+p)^2 ≤ |readPair p z|
  · exact le_trans (pow_le_pow_right₀ (by linarith : (1:ℝ) ≤ 1+p) (by omega : r ≤ 2)) h
  obtain ⟨a,b⟩ := z
  simp only [readPair, q, abs_lt, not_le] at h hq ⊢
  have hb : -2 < (b : ℝ) ∧ (b : ℝ) < 2 := by
    constructor <;> nlinarith [p_unit_closure]
  have hb' : -2 < b ∧ b < 2 := by exact_mod_cast hb
  have h0 : cap 0 = (1,0) := rfl
  have h1 : cap 1 = (1,1) := rfl
  have h2 : cap 2 = (2,1) := rfl
  interval_cases r <;> simp only [sameParity, h0, h1, h2] at hm
  · have hzero : b = 0 := by omega
    rw [hzero, Int.cast_zero, zero_mul, add_zero, pow_zero]
    exact_mod_cast (show 1 ≤ |a| by rw [le_abs]; omega)
  · rw [le_abs, pow_one]
    rcases (show b = 1 ∨ b = -1 by omega) with h | h
    · subst b
      norm_num at hq ⊢
      have hpos : 0 < a := by exact_mod_cast (show (0:ℝ) < a by linarith)
      left
      linarith [show (1:ℝ) ≤ a by exact_mod_cast (show 1 ≤ a by omega)]
    · subst b
      norm_num at hq ⊢
      have hneg : a < 0 := by exact_mod_cast (show (a:ℝ) < 0 by linarith)
      right
      linarith [show (a:ℝ) ≤ -1 by exact_mod_cast (show a ≤ -1 by omega)]
  · exfalso
    rcases (show b = 1 ∨ b = -1 by omega) with h1 | h1
    · subst b
      norm_num at hq h
      have hpos : 0 < a := by exact_mod_cast (show (0:ℝ) < a by linarith)
      have := (show (2:ℝ) ≤ a by exact_mod_cast (show 2 ≤ a by omega))
      linarith [p_unit_closure]
    · subst b
      norm_num at hq h
      have hneg : a < 0 := by exact_mod_cast (show (a:ℝ) < 0 by linarith)
      have := (show (a:ℝ) ≤ -2 by exact_mod_cast (show a ≤ -2 by omega))
      linarith [p_unit_closure]

private theorem shifted_parity (n : ℕ) (z : ℤ × ℤ) :
    sameParity z (cap n) ↔ sameParity (shift^[n] z) (cap (2*n%3)) := by
  have h := cap_mod (2*n)
  have h' : shift^[n] (cap n) = cap (2*n) := by
    unfold cap
    rw [two_mul, Function.iterate_add_apply]
  rw [← parity_iff n z (cap n), h']
  simp only [sameParity] at *
  omega

private theorem paid_identity (n : ℕ) (z : ℤ × ℤ) :
    p^n * |readPair p z| = p^(2*n) * |readPair p (shift^[n] z)| := by
  rw [shift_read p_unit_closure, abs_mul, abs_of_pos (pow_pos (show 0 < 1+p by linarith [p_positive]) n),
    two_mul, pow_add, mul_assoc, ← mul_assoc (p^n) ((1+p)^n), ← mul_pow,
    show p*(1+p)=1 by nlinarith [p_unit_closure], one_pow, one_mul]

private theorem ideal_scale (n : ℕ) (hn : 2 ≤ n) :
    p^(2*n) * (1+p)^(2*n%3) = p^(3 * max 1 (2*n/3)) := by
  have h : 2*n = 3 * max 1 (2*n/3) + (2*n%3) := by omega
  conv_lhs => lhs; rw [h, pow_add]
  rw [mul_assoc, ← mul_pow, show p*(1+p)=1 by nlinarith [p_unit_closure], one_pow, mul_one]

/-- Minimum absolute probability difference between a Boolean event and
its complement by paid cost n+1. The signed differences a,b of the marks
in the two columns can be chosen independently within the stated bounds. -/
theorem paid_bias_minimum (n : ℕ) (hn : 1 ≤ n) :
    let c := advance^[n] (1,0)
    IsLeast {w : ℝ | ∃ a b : ℤ, |a| ≤ (c.1 : ℤ) ∧ |b| ≤ (c.2 : ℤ) ∧
      a % 2 = (c.1 : ℤ) % 2 ∧ b % 2 = (c.2 : ℤ) % 2 ∧
      w = p^n * |(a : ℝ) + b*p|} (p^(3 * max 1 (2*n/3))) := by
  let S : Set ℝ := {w | ∃ z : ℤ × ℤ, |z.1| ≤ (cap n).1 ∧ |z.2| ≤ (cap n).2 ∧
    sameParity z (cap n) ∧ w = p^n * |readPair p z|}
  suffices h : IsLeast S (p^(3 * max 1 (2*n/3))) by
    simpa only [S, cap_nat, Prod.exists, sameParity, readPair, and_assoc] using h
  rcases hn.eq_or_lt with rfl | hn
  · have hc : cap 1 = (1,1) := rfl
    have he : p*(1-p)=p^3 := by linear_combination -p * p_unit_closure
    have hp : 0 < 1-p := by linarith [p_range.2]
    change IsLeast S (p^3)
    constructor
    · refine ⟨(1,-1), by decide, by decide, ⟨by decide, by decide⟩, ?_⟩
      simpa [readPair, show 1 + -p = 1-p by ring, abs_of_pos hp] using he.symm
    · rintro w ⟨⟨a,b⟩, ha,hb,hm,rfl⟩
      simp only [hc, sameParity, abs_le, readPair, pow_one] at *
      rw [← he]
      refine mul_le_mul_of_nonneg_left ?_ p_positive.le
      have ax : a = 1 ∨ a = -1 := by omega
      have : b = 1 ∨ b = -1 := by omega
      rw [le_abs]
      rcases ax with h | h <;> rcases this with t | t <;>
        subst a <;> subst b <;> norm_num <;>
        first | linarith [p_positive] | (left; linarith [p_positive])
  let r := 2*n%3
  have hr : r < 3 := Nat.mod_lt _ (by decide)
  have hrn : r < n := by
    by_cases e : n = 2
    · subst n; decide
    · omega
  constructor
  · let z := back^[n-r] (1,0)
    have hz : shift^[n] z = cap r := shift_back hrn.le
    have he : sameParity z (cap n) := by
      rw [shifted_parity n, hz]
      exact ⟨rfl,rfl⟩
    have hb : |z.1| ≤ (cap n).1 ∧ |z.2| ≤ (cap n).2 := by
      obtain ⟨m,hm⟩ : ∃ m, n-r = m+1 := ⟨n-r-1, by omega⟩
      unfold z
      rw [hm]
      have h := back_bounds m
      have ht := cap_mono (show m+1 ≤ n by omega)
      rw [cap_step] at ht
      simp only [shift] at ht
      have := cap_bounds m
      omega
    refine ⟨z,hb.1,hb.2,he,?_⟩
    rw [paid_identity, hz, ← ideal_scale n hn]
    unfold cap
    rw [shift_read p_unit_closure]
    simp [readPair, r, abs_of_pos (pow_pos (show 0 < 1+p by linarith [p_positive]) (2*n%3))]
  · rintro w ⟨z,h₁,h₂,he,rfl⟩
    rw [paid_identity, ← ideal_scale n hn]
    exact mul_le_mul_of_nonneg_left
      (small_rectangle r hr _ ((shifted_parity n z).mp he) (shift_conjugate hn h₁ h₂))
      (pow_nonneg p_positive.le _)

end GoldenAddress

end D0
