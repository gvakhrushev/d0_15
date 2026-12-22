import Mathlib.Tactic
import Mathlib.Combinatorics.SetFamily.LYM

/-! Finite estimates for a law on actually issued settings. No price,
    Euler equation, or independence across releases is assumed in the
    counting lemma. Its application is specified in SELECTION_RU.md. -/

namespace D0.Selection
open Finset

-- For a fixed history before this release, every source in E has
-- a set of distinct competing issued records outside E.
theorem mass_bound {I J : Type} [DecidableEq I]
    (U E : Finset I) (choices : I → Finset J)
    (f : (Σ _ : I, J) → I) (p : I → ℝ) (r t : ℝ)
    (nonneg : ∀ x, 0 ≤ p x) (sub : E ⊆ U)
    (distinct : Set.InjOn f ↑(E.sigma choices))
    (outside : ∀ z ∈ E.sigma choices, f z ∈ U ∧ f z ∉ E)
    (odds : ∀ x ∈ E, ∀ j ∈ choices x, r * p x ≤ p (f ⟨x, j⟩))
    (many : ∀ x ∈ E, t ≤ (choices x).card * r) :
    (1 + t) * ∑ x ∈ E, p x ≤ ∑ x ∈ U, p x := by
  let V := (E.sigma choices).image f
  have hv : V ⊆ U \ E := by
    intro y hy
    obtain ⟨z, hz, rfl⟩ := mem_image.mp hy
    exact mem_sdiff.mpr (outside z hz)
  have h : t * ∑ x ∈ E, p x ≤ ∑ y ∈ V, p y := by
    unfold V
    rw [sum_image distinct, sum_sigma, mul_sum]
    refine sum_le_sum fun x hx => ?_
    calc
      _ ≤ (choices x).card * r * p x :=
        mul_le_mul_of_nonneg_right (many x hx) (nonneg x)
      _ = ∑ _j ∈ choices x, r * p x := by simp [mul_assoc]
      _ ≤ _ := sum_le_sum (odds x hx)
  have he := sum_le_sum_of_subset_of_nonneg (f := p) hv (fun i _ _ => nonneg i)
  have ht := sum_sdiff sub (f := p)
  rw [add_mul, one_mul]
  linarith only [h, he, ht]

-- A single shifted reading contributes its entire signed shift to a
-- sixth difference taken along a direction avoiding the other site.
theorem distinguish {a b u v R : ℝ}
    (ha : |a| ≤ R) (hb : |b| ≤ R) (h : 2 * R < |u - v|) :
    a + u ≠ b + v := by
  intro he
  obtain ⟨ha₁, ha₂⟩ := abs_le.mp ha
  obtain ⟨hb₁, hb₂⟩ := abs_le.mp hb
  exact (not_le.mpr h) (abs_le.mpr ⟨by linarith, by linarith⟩)

-- A fixed nonzero density eventually pays for one reference test even
-- after all the threshold errors in a simultaneous change.
theorem beats_reference {x err step δ : ℝ}
    (hx : x ≥ δ) (he : |err| ≤ δ / 2) (hs : 0 ≤ step)
    (hl : 3 / 16 ≤ step * (δ / 2)) :
    3 / 16 ≤ step * (x + err) := by
  apply hl.trans
  apply mul_le_mul_of_nonneg_left _ hs
  linarith [(abs_le.mp he).1]

-- s n is the mass staying in the bad event for n consecutive releases.
-- The recurrence comes from conditioning on the ENTIRE past.
theorem survival (s t : ℕ → ℝ) (hs : ∀ n, 0 ≤ s n) (ht : ∀ n, 0 ≤ t n)
    (step : ∀ n, (1 + t n) * s (n + 1) ≤ s n) (n : ℕ) :
    (1 + ∑ i ∈ range n, t i) * s n ≤ s 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ]
    have h : 0 ≤ ∑ i ∈ range n, t i := sum_nonneg fun i _ => ht i
    calc
      _ ≤ (1 + ∑ i ∈ range n, t i) * (1 + t n) * s (n + 1) := by
        apply mul_le_mul_of_nonneg_right _ (hs _)
        nlinarith [mul_nonneg h (ht n)]
      _ ≤ (1 + ∑ i ∈ range n, t i) * s n := by
        rw [mul_assoc]
        exact mul_le_mul_of_nonneg_left (step n) (by linarith)
      _ ≤ _ := ih

theorem no_persistent_mass (s t : ℕ → ℝ) (hs : ∀ n, 0 ≤ s n) (ht : ∀ n, 0 ≤ t n)
    (step : ∀ n, (1 + t n) * s (n + 1) ≤ s n)
    (large : ∀ b : ℝ, ∃ n, b < ∑ i ∈ range n, t i)
    (z : ℝ) (persist : ∀ n, z ≤ s n) : z ≤ 0 := by
  by_contra! hz
  obtain ⟨n, hn⟩ := large (s 0 / z)
  have h : 0 ≤ ∑ i ∈ range n, t i := sum_nonneg fun i _ => ht i
  have h₁ := mul_le_mul_of_nonneg_left (persist n)
    (show 0 ≤ 1 + ∑ i ∈ range n, t i by linarith)
  have h₂ := survival s t hs ht step n
  linarith [(div_lt_iff₀ hz).mp hn]

-- Sharpness: if only a summable tail of trials remains, the probability
-- of no trial on that entire tail may be positive.
theorem quiet_tail (q : ℕ → ℝ) (hq : ∀ n, q n ∈ Set.Icc (0 : ℝ) 1) (n : ℕ) :
    1 - ∑ i ∈ range n, q i ≤ ∏ i ∈ range n, (1 - q i) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ, prod_range_succ]
    have h : 0 ≤ ∑ i ∈ range n, q i := sum_nonneg fun i _ => (hq i).1
    have hm := mul_le_mul_of_nonneg_right ih (sub_nonneg.mpr (hq n).2)
    nlinarith [mul_nonneg h (hq n).1]

-- If a trial can be triggered by a finite fresh prefix at EACH limiting
-- state, the mass bound is uniform. Stage-by-stage positivity alone is weaker.
theorem common_floor {S I : Type} [TopologicalSpace S] [CompactSpace S]
    (U : I → Set S) (ho : ∀ i, IsOpen (U i)) (cover : ∀ x, ∃ i, x ∈ U i)
    (mass : I → ℝ) (hp : ∀ i, 0 < mass i) :
    ∃ c : ℝ, 0 < c ∧ ∀ x, ∃ i, x ∈ U i ∧ c ≤ mass i := by
  classical
  have hc : (Set.univ : Set S) ⊆ ⋃ i, U i := fun x _ => Set.mem_iUnion.mpr (cover x)
  obtain ⟨t, ht⟩ := isCompact_univ.elim_finite_subcover U ho hc
  let V := insert (1 : ℝ) (t.image mass)
  have hn : V.Nonempty := ⟨1, mem_insert_self _ _⟩
  refine ⟨V.min' hn, ?_, ?_⟩
  · have h := V.min'_mem hn
    rcases mem_insert.mp h with h1 | h2
    · rw [h1]
      norm_num
    · obtain ⟨i, _, hi⟩ := mem_image.mp h2
      rw [← hi]
      exact hp i
  · intro x
    have hx := ht (Set.mem_univ x)
    simp only [Set.mem_iUnion] at hx
    obtain ⟨i, hi, hu⟩ := hx
    exact ⟨i, hu, min'_le V _ (mem_insert_of_mem (mem_image_of_mem mass hi))⟩

-- A batch of N independent or adaptively bounded trials is enough for a
-- summable estimate. s j is the probability of missing every first j trial.
theorem batch (s : ℕ → ℝ) (q : ℝ) (hs : ∀ n, 0 ≤ s n) (hq : 0 ≤ q)
    (h : ∀ n, s (n+1) ≤ (1-q)*s n) (n : ℕ) :
    (1 + n*q) * s n ≤ s 0 := by
  have step (j : ℕ) : (1+q)*s (j+1) ≤ s j := by
    have m := mul_le_mul_of_nonneg_left (h j) (show 0 ≤ 1+q by linarith)
    nlinarith [mul_nonneg (sq_nonneg q) (hs j)]
  simpa using survival s (fun _ => q) hs (fun _ => hq) step n

-- Finite improvement for any sequence of successful reviews. No search
-- for an optimum is used. R denotes an actual allowed change.
theorem changes_bound (v : ℕ → ℕ) (b cap : ℕ)
    (bound : ∀ i, v i ≤ cap) (n : ℕ)
    (step : ∀ i < n, v i + b ≤ v (i+1)) :
    n*b + v 0 ≤ v n ∧ v n ≤ cap := by
  refine ⟨?_, bound n⟩
  induction n with
  | zero => simp
  | succ n ih =>
    have h := step n (by omega)
    have e := ih (fun i hi => step i (by omega))
    rw [Nat.succ_mul]
    omega

theorem terminal {I : Type} (v : I → ℕ) (cap : ℕ) (R : I → I → Prop)
    (bound : ∀ i, v i ≤ cap) (inc : ∀ x y, R x y → v x < v y) (x : I) :
    ∃ z, Relation.ReflTransGen R x z ∧ ∀ u, ¬ R z u := by
  by_cases e : ∃ y, R x y
  · obtain ⟨y, hy⟩ := e
    obtain ⟨z, h, hz⟩ := terminal v cap R bound inc y
    exact ⟨z, Relation.ReflTransGen.head hy h, hz⟩
  · exact ⟨x, .refl, fun u h => e ⟨u, h⟩⟩
termination_by cap - v x
decreasing_by
  have := inc x y hy
  have := bound y
  omega

theorem two_failures {d f ep em r : ℝ} (hd : 0 < d)
    (hp : |ep| ≤ r) (hm : |em| ≤ r)
    (plus : d * (f + ep) < 3/16) (minus : d * (-f + em) < 3/16) :
    |f| ≤ 3 / (16*d) + r := by
  have a : f + ep < 3 / (16*d) := by
    rw [lt_div_iff₀ (by positivity : 0 < 16*d)]
    nlinarith
  have b : -f + em < 3 / (16*d) := by
    rw [lt_div_iff₀ (by positivity : 0 < 16*d)]
    nlinarith
  exact abs_le.mpr ⟨by linarith [(abs_le.mp hm).1], by linarith [(abs_le.mp hp).1]⟩

-- Each release uses a fresh finite question. Even pointwise settling
-- after ONE finite prefix forces a uniform answer on all later choices.
theorem fresh (U : ℕ → Type) (read : ∀ n, U n → Bool)
    (equal : ∀ n, U n) (he : ∀ n, read n (equal n) = false)
    (old : ∀ n, U n) (k : ℕ)
    (settles : ∀ w : ∀ n, U n, (∀ n < k, w n = old n) →
      ∃ b N, ∀ n ≥ N, read n (w n) = b) :
    ∃ N, ∀ n ≥ N, ∀ u, read n u = false := by
  classical
  by_contra! bad
  have often : ∀ N, ∃ n > N, ∃ u, read n u ≠ false := by
    intro N
    obtain ⟨n, hn, u, hu⟩ := bad (N+1)
    exact ⟨n, hn, u, by simp [hu]⟩
  obtain ⟨f, hf, good⟩ := Nat.exists_strictMono_subsequence often
  let use (n : ℕ) := ∃ i, f (2*i) = n
  have hit (n : ℕ) (h : use n) : ∃ u, read n u ≠ false := by
    obtain ⟨i, rfl⟩ := h
    exact good _
  let w (n : ℕ) := if n < k then old n else
    if h : use n then (hit n h).choose else equal n
  obtain ⟨b, N, limit⟩ := settles w (by intro n hn; simp [w, hn])
  let j := k + N
  have even : 2*j ≤ f (2*j) := hf.id_le _
  have odd : 2*j+1 ≤ f (2*j+1) := hf.id_le _
  have yes : use (f (2*j)) := ⟨j, rfl⟩
  have no : ¬use (f (2*j+1)) := by
    rintro ⟨i, hi⟩
    have := hf.injective hi
    omega
  have lo : k ≤ j := Nat.le_add_right _ _
  have hi : N ≤ j := Nat.le_add_left _ _
  have h₀ := limit (f (2*j+1)) (by omega)
  have h₁ := limit (f (2*j)) (by omega)
  rw [show w (f (2*j+1)) = equal _ by
        simp only [w, if_neg (show ¬ f (2*j+1) < k by omega), dif_neg no],
      he] at h₀
  rw [← h₀] at h₁
  unfold w at h₁
  rw [if_neg (show ¬ f (2*j) < k by omega), dif_pos yes] at h₁
  exact (hit _ yes).choose_spec h₁

-- The target here is just distinguishability of two old messages.
theorem survives (U : ℕ → Type) (distinguishes : ∀ n, U n → Prop)
    (old : ∀ n, U n) (k : ℕ)
    (seen : ∀ w : ∀ n, U n, (∀ n < k, w n = old n) →
      ∃ N, ∀ n ≥ N, distinguishes n (w n)) :
    ∃ N, ∀ n ≥ N, ∀ u, distinguishes n u := by
  classical
  by_contra! bad
  let w (n : ℕ) := if n < k then old n else
    if h : ∃ u, ¬distinguishes n u then h.choose else old n
  obtain ⟨N, limit⟩ := seen w (by intro n hn; simp [w, hn])
  obtain ⟨n, hn, failed⟩ := bad (k+N)
  have h := limit n (by omega)
  unfold w at h
  rw [if_neg (show ¬ n < k by omega), dif_pos failed] at h
  exact failed.choose_spec h

-- One monotone anonymous question. The smaller standard is refused
-- even on the high count, the larger accepted even on the low count.
theorem readout_span (accept : ℤ → Prop)
    (more : ∀ x y, x ≤ y → accept x → accept y)
    {small large high low : ℤ}
    (reject : ¬accept (high + small)) (grant : accept (low + large)) :
    high - low < large - small := by
  by_contra! h
  exact reject (more _ _ (by omega) grant)

-- The same reader at a lifted solution recovers both messages.
theorem midpoint {small large v w : ℤ} (h : 2*|v-w| < large-small) :
    2*(v+small) < 2*w+large+small ∧ 2*w+large+small ≤ 2*(v+large) := by
  have := le_abs_self (v-w)
  have := neg_le_abs (v-w)
  omega

-- L different side messages for m+1 successive reversals. Even a
-- non-monotone encoding identifies two settings at distance floor(m/L).
theorem repeated_label (m L : ℕ) (tag : ℕ → Fin L) :
    ∃ i j : ℕ, i + m / L ≤ j ∧ j ≤ m ∧ tag i = tag j := by
  let d := m / L
  obtain ⟨p, q, hne, same⟩ := Fintype.exists_ne_map_eq_of_card_lt
    (fun k : Fin (L+1) => tag (k.val*d)) (by simp)
  have step (i j : Fin (L+1)) (h : i < j) :
      i.val*d + d ≤ j.val*d ∧ j.val*d ≤ m := by
    constructor
    · rw [← Nat.succ_mul]
      exact Nat.mul_le_mul_right d h
    · exact (Nat.mul_le_mul_right d (Nat.le_of_lt_succ j.isLt)).trans
        (Nat.mul_div_le m L)
  rcases lt_or_gt_of_ne hne with h|h
  · exact ⟨_, _, (step p q h).1, (step p q h).2, same⟩
  · exact ⟨_, _, (step q p h).1, (step q p h).2, same.symm⟩

-- A tag computed from the record, independent of the extra message.
-- The floor argument works for negative changes to the count too.
theorem correction_tag {v w small large : ℤ} (h : small < large) :
    let b := large-small
    let z := (v-w) / b
    v + small < w + small + (z+1)*b ∧ w + small + (z+1)*b ≤ v + large := by
  let b := large-small
  have hb : 0 < b := sub_pos.mpr h
  have r := Int.emod_add_mul_ediv (v-w) b
  have lo := Int.emod_nonneg (v-w) hb.ne'
  have hi := Int.emod_lt_of_pos (v-w) hb
  change v + small < w + small + ((v-w)/b+1)*b ∧
    w + small + ((v-w)/b+1)*b ≤ v + large
  rw [add_mul, one_mul, mul_comm _ b]
  omega

-- The two opposite settings bound the sum of absolute values,
-- before averaging over subsets of addresses. B = 1 for one standard.
theorem block_sum {a ep em r B : ℝ} (hp : |ep| ≤ r) (hm : |em| ≤ r)
    (refusal : (16/3)*a + ep - (-(16/3)*a + em) < B) :
    a < 3/32 * (B+2*r) := by
  linarith [(abs_le.mp hp).1, (abs_le.mp hm).2]

-- Two runs of the same unmodified injection comparison. Swapping the
-- standards can change its one bit only on this half-open interval.
theorem swapped {v w k₀ k₁ : ℤ} (hk : k₁ < k₀) :
    ((if w + k₁ ≤ v + k₀ then (1 : ℤ) else 0) -
      (if w + k₀ ≤ v + k₁ then (1 : ℤ) else 0)) =
    if -(k₀-k₁) ≤ v-w ∧ v-w < k₀-k₁ then 1 else 0 := by
  split_ifs <;> omega

-- A nonlinear integer counter is allowed. If nested sets of signs are
-- separated, a single bin contains at most one middle layer's worth.
theorem window_count {r : ℕ} (v : Finset (Fin r) → ℝ)
    (a d : ℝ) (hd : 0 < d) (L : ℕ) (S : Finset (Finset (Fin r)))
    (inside : ∀ x ∈ S, a ≤ v x ∧ v x < a + L * d)
    (gap : ∀ x y : Finset (Fin r), x ⊆ y → x ≠ y → v x + d ≤ v y) :
    S.card ≤ L * r.choose (r / 2) := by
  let bin (x : Finset (Fin r)) := ⌊(v x - a) / d⌋₊
  have hbin : Set.MapsTo bin ↑S ↑(range L) := by
    intro x hx
    obtain ⟨lo, hi⟩ := inside x hx
    exact mem_range.mpr ((Nat.floor_lt (div_nonneg (sub_nonneg.mpr lo) hd.le)).mpr
      ((div_lt_iff₀ hd).mpr (by linarith)))
  rw [card_eq_sum_card_fiberwise hbin]
  calc
    _ ≤ ∑ _j ∈ range L, r.choose (r / 2) := by
      refine sum_le_sum fun j _ => ?_
      have ant : IsAntichain (· ⊆ ·)
          (SetLike.coe (S.filter (fun x => bin x = j))) := by
        intro x hx y hy hne hsub
        obtain ⟨xs, bx⟩ := mem_filter.mp hx
        obtain ⟨_, by'⟩ := mem_filter.mp hy
        have h₁ : (v y - a) / d < (bin y : ℝ) + 1 := Nat.lt_floor_add_one _
        have h₂ : (bin x : ℝ) ≤ (v x - a) / d :=
          Nat.floor_le (div_nonneg (sub_nonneg.mpr (inside x xs).1) hd.le)
        rw [by'] at h₁
        rw [bx] at h₂
        linarith [(div_lt_iff₀ hd).mp h₁, (le_div_iff₀ hd).mp h₂, gap x y hsub hne]
      simpa only [Fintype.card_fin] using ant.sperner
    _ = _ := by simp

-- Bound for the middle layer of even dimension, in squared form.
theorem middle_square (j : ℕ) :
    ((j : ℝ) + 1) * (j.centralBinom : ℝ)^2 ≤ (4^j : ℝ)^2 := by
  induction j with
  | zero => norm_num [Nat.centralBinom]
  | succ j ih =>
    have h : ((j : ℝ)+1) * ((j+1).centralBinom : ℝ) =
        2 * (2*(j : ℝ)+1) * (j.centralBinom : ℝ) := by
      exact_mod_cast Nat.succ_mul_centralBinom_succ j
    rw [Nat.cast_succ, pow_succ]
    apply le_of_mul_le_mul_left _ (show 0 < ((j : ℝ)+1)^2 by positivity)
    calc
      _ = ((j : ℝ)+1+1) * (((j : ℝ)+1) * ((j+1).centralBinom : ℝ))^2 := by ring
      _ ≤ 16 * ((j : ℝ)+1)^2 * (((j : ℝ)+1) * (j.centralBinom : ℝ)^2) := by
        rw [h]
        linarith only [show 0 ≤ (12 * (j : ℝ) + 8) * (j.centralBinom : ℝ)^2 by positivity]
      _ ≤ 16 * ((j : ℝ)+1)^2 * (4^j : ℝ)^2 := by gcongr
      _ = _ := by ring

section FirstReturn

-- Keep the same positive early receipt. On the later arm any individual
-- transmission bounds the whole product of contractions from above.
theorem stopped_release {e old new g : ℝ} (he : 0 < e) (ho : 0 < old)
    (hn : 0 ≤ new) (unit : g ≤ 1) (step : new ≤ old*g)
    (same : old/(e+old) ≤ new/(e+new)) : g = 1 := by
  have c := (div_le_div_iff₀ (by positivity : 0 < e+old)
    (by positivity : 0 < e+new)).mp same
  have h : old ≤ new := (mul_le_mul_iff_right₀ he).mp (by linarith)
  exact le_antisymm unit ((mul_le_mul_iff_right₀ ho).mp
    (show old*1 ≤ old*g by simpa using h.trans step))

-- The s-th A receipt is immediate. A fraction q of B starts must
-- traverse at least one further transition of power g.
theorem ordinal_bound {p q u g answer : ℝ} (parts : p+q = 1)
    (hq : 0 ≤ q) (ha : 0 ≤ answer) (wait : u ≤ 1-q*(1-g))
    (law : answer*(p+q*u) = p) :
    answer*q^2*(1-g) ≤ answer-p := by
  have step := mul_le_mul_of_nonneg_left wait (mul_nonneg ha hq)
  linarith only [step, law, congrArg (answer * ·) parts]

-- Common normalization cancels in the odds of one active and one
-- pending name at the very same physical step. No absolute power meter.
theorem waiting_odds {a q g r : ℝ} (ha : 0 < a) (hq : 0 < q) (hg : 0 < g)
    (odds : (a*g*r)*q = (q*g)*a) : r = 1 := by
  apply mul_left_cancel₀ (show a*q*g ≠ 0 by positivity)
  linarith

-- The substantial freedom in each of the two tables is a single
-- unknown scalar. At two successive births only, check active vs pending.
-- q is the fraction of B starts requiring at least one extra step.
theorem first_return_charge {I : Type} (i₀ i₁ : I) (g r : I → ℝ)
    (gain : ∀ i, 0 < g i ∧ g i ≤ 1) (retain : ∀ i, r i ≤ 1)
    (a q : ℝ) (delay : 0 < q)
    (old : ∀ i, g i * r i = a)
    (early : r i₀ = 1) (next : r i₁ = 1)
    (late : a ≤ g i₀ * (1 - q + q * g i₁)) :
    a = 1 ∧ ∀ i, g i = 1 ∧ r i = 1 := by
  have e₀ : g i₀ = a := by simpa [early] using old i₀
  have e₁ : g i₁ = a := by simpa [next] using old i₁
  have h : g i₀ ≤ g i₀ * (1 - q + q * g i₁) := e₀.le.trans late
  have h' := (mul_le_mul_iff_right₀ (gain i₀).1).mp
    (show g i₀ * 1 ≤ g i₀ * (1 - q + q * g i₁) by simpa using h)
  have ge : 1 ≤ g i₁ := (mul_le_mul_iff_right₀ delay).mp (by linarith)
  have one : a = 1 := e₁.symm.trans (le_antisymm (gain i₁).2 ge)
  refine ⟨one, fun i => ?_⟩
  have eq := (old i).trans one
  have gi : g i = 1 := le_antisymm (gain i).2 (by
    nlinarith [mul_le_mul_of_nonneg_left (retain i) (gain i).1.le])
  exact ⟨gi, by simpa [gi] using eq⟩

-- A one-sided quantitative audit. Relative conditional acceptance
-- at the two fixed cuts is sufficient even when their sensitivities differ.
theorem charge_floor {a q g₀ g₁ r₀ r₁ t : ℝ}
    (hg : 0 < g₀) (hq : 0 < q) (hu : 0 ≤ r₁)
    (first : g₀*r₀ = a) (second : g₁*r₁ = a)
    (late : a ≤ g₀ * (1 - q + q*g₁)) (other : a ≤ t) :
    r₁ * (1 - (1-r₀)/q) ≤ t := by
  have x := (mul_le_mul_iff_right₀ hg).mp (first.le.trans late)
  have y : 1 - (1-r₀)/q ≤ g₁ := by
    rw [sub_le_comm, le_div_iff₀ hq]
    linarith
  calc
    _ ≤ r₁*g₁ := mul_le_mul_of_nonneg_left y hu
    _ = a := (mul_comm _ _).trans second
    _ ≤ t := other

-- If the final detector itself is uncalibrated, divide out its short
-- experiment. The intermediate receiver is still allowed to filter.
theorem joined_mass {Y : Type} (s : Finset Y) (k r endMass : Y → ℝ)
    {c d : ℝ} (hc : 0 < c) (short : ∀ y ∈ s, endMass y = c)
    (long : ∑ y ∈ s, k y * r y * endMass y = d) :
    ∑ y ∈ s, k y * r y = d / c := by
  rw [eq_div_iff hc.ne', sum_mul, ← long]
  exact sum_congr rfl (fun y hy => by rw [short y hy])

end FirstReturn

section Retained
open Filter Topology

-- The outer norm sums the independently accessible blocks. A is the
-- actual gain of a release, and d its own normalized dual norm.
noncomputable def retained (A d : ℕ → ℝ) (k : ℕ) : ℝ :=
  (∑ r ∈ range (k+1), A r * d r) / A k

theorem retained_nonneg {A d : ℕ → ℝ} (ha : ∀ r, 0 < A r)
    (hd : ∀ r, 0 ≤ d r) (k : ℕ) : 0 ≤ retained A d k :=
  div_nonneg (sum_nonneg fun r _ => mul_nonneg (ha r).le (hd r)) (ha k).le

theorem retained_compare {A d e : ℕ → ℝ} {C : ℝ}
    (ha : ∀ r, 0 < A r) (bound : ∀ r, d r ≤ C * e r) (k : ℕ) :
    retained A d k ≤ C * retained A e k := by
  unfold retained
  rw [← mul_div_assoc, mul_sum]
  apply div_le_div_of_nonneg_right _ (ha k).le
  apply sum_le_sum
  intro r _
  rw [mul_left_comm C]
  exact mul_le_mul_of_nonneg_left (bound r) (ha r).le

-- No regularity, growth or monotonicity of the actual gains is used.
-- Instantiate f with sqrt(h), X with the admissible histories. The
-- lower estimate comes from a single actual history (not a supremum).
theorem gain_criterion {X : Type} (A f : ℕ → ℝ) (d : X → ℕ → ℝ)
    (ha : ∀ r, 0 < A r) (hf : ∀ r, 0 ≤ f r) (hd : ∀ x r, 0 ≤ d x r)
    (upper : ∀ x, ∃ C : ℝ, ∀ r, d x r ≤ C * f r)
    (witness : ∃ x, ∃ D : ℝ, ∀ r, f r ≤ D * d x r) :
    (∀ x, Tendsto (retained A (d x)) atTop (𝓝 0)) ↔
      Tendsto (retained A f) atTop (𝓝 0) := by
  constructor
  · intro h
    obtain ⟨x, D, hb⟩ := witness
    have t := (h x).const_mul D
    rw [mul_zero] at t
    exact squeeze_zero (retained_nonneg ha hf) (retained_compare ha hb) t
  · intro h x
    obtain ⟨C, hb⟩ := upper x
    have t := h.const_mul C
    rw [mul_zero] at t
    exact squeeze_zero (retained_nonneg ha (hd x)) (retained_compare ha hb) t

theorem old_gain_floor {A d : ℕ → ℝ} (ha : ∀ r, 0 < A r)
    (hd : ∀ r, 0 ≤ d r) {i k : ℕ} (hik : i ≤ k) :
    A i * d i / A k ≤ retained A d k := by
  apply div_le_div_of_nonneg_right _ (ha k).le
  exact single_le_sum (f := fun r => A r * d r)
    (fun r _ => mul_nonneg (ha r).le (hd r)) (mem_range.mpr (Nat.lt_succ_of_le hik))

end Retained

#print axioms retained_nonneg
#print axioms retained_compare
#print axioms gain_criterion
#print axioms old_gain_floor
#print axioms stopped_release
#print axioms ordinal_bound
#print axioms waiting_odds
#print axioms first_return_charge
#print axioms charge_floor
#print axioms joined_mass
#print axioms fresh
#print axioms survives
#print axioms readout_span
#print axioms midpoint
#print axioms repeated_label
#print axioms correction_tag
#print axioms block_sum
#print axioms swapped
#print axioms window_count
#print axioms middle_square
#print axioms changes_bound
#print axioms terminal
#print axioms two_failures
#print axioms batch
#print axioms common_floor
#print axioms mass_bound
#print axioms distinguish
#print axioms beats_reference
#print axioms no_persistent_mass
#print axioms quiet_tail
end D0.Selection
