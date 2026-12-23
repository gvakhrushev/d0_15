import D0.Phi

/-!
# Finite readings of the golden split

Book 01 §01.25. A bounded decision, a fresh sample inside a retained label,
and the probability of recovering a lost bit have different tests.
Book 03 §03.27. Integer cut inequalities give a lower bound for the cost of
any grouping of words. The book constructs a matching finite tree.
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

end GoldenAddress

end D0
