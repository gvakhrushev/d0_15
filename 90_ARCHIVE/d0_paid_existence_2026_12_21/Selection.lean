import Mathlib.Tactic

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
