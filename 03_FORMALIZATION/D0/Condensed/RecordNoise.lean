import D0.Condensed.RecordTower

/-!
# One bit with closed measurement error

The upper bound searches the finite set of cut values, using only the
reading and its error bound. The negative direction even allows an arbitrary
bit on the full history. No probability-zero exceptions are removed.
-/

namespace D0.Condensed.Records

open Function D0.CondensedAnchor

noncomputable section

def Correct (h : ℕ) (ε : ℝ) (b : History → Bool) (D : Bool → ℝ → List Bool) : Prop :=
  ∀ s y, |y - z s| ≤ ε → D (b s) y = cut h s

def Compatible (h : ℕ) (ε : ℝ) (b : Bool) (y : ℝ) (u : List Bool) : Prop :=
  u ∈ Set.range (cut h) ∧ decide (rank h u % 2 = 1) = b ∧
    lo u - ε ≤ y ∧ y ≤ hi u + ε

theorem compatible_actual {h : ℕ} {ε y : ℝ} {s : History} (he : |y - z s| ≤ ε) :
    Compatible h ε (label h s) y (cut h s) := by
  have hz := z_mem h s
  obtain ⟨hl, hu⟩ := abs_le.mp he
  exact ⟨⟨s, rfl⟩, rfl, by linarith [hz.1], by linarith [hz.2]⟩

/-- Every candidate, even one using a shared endpoint, can actually produce
the reading. -/
theorem compatible_iff {h : ℕ} {ε y : ℝ} (he : 0 ≤ ε) (b : Bool) (u : List Bool) :
    Compatible h ε b y u ↔ ∃ s, cut h s = u ∧ label h s = b ∧ |y - z s| ≤ ε := by
  constructor
  · rintro ⟨⟨s, rfl⟩, hb, hl, hu⟩
    let p := max (lo (cut h s)) (y - ε)
    have hp : p ∈ Set.Icc (lo (cut h s)) (hi (cut h s)) :=
      ⟨le_max_left _ _, max_le ((z_mem h s).1.trans (z_mem h s).2) (by linarith)⟩
    obtain ⟨t, ht, hz⟩ := (cut_range h s p).mpr hp
    have le : p ≤ y + ε := max_le (by linarith) (by linarith)
    have ge : y - ε ≤ p := le_max_right _ _
    exact ⟨t, ht, (label_eq _ ht).trans hb, abs_le.mpr ⟨by linarith, by linarith⟩⟩
  · rintro ⟨s, rfl, rfl, hs⟩
    exact compatible_actual hs

open scoped Classical in
def noisyRead (h : ℕ) (ε : ℝ) (b : Bool) (y : ℝ) : List Bool :=
  if ex : ∃ u, Compatible h ε b y u then ex.choose else []

theorem common_reading {s t : History} {y ε : ℝ} (hs : |y - z s| ≤ ε)
    (ht : |y - z t| ≤ ε) : |z s - z t| ≤ 2 * ε := by
  obtain ⟨hs1, hs2⟩ := abs_le.mp hs
  obtain ⟨ht1, ht2⟩ := abs_le.mp ht
  exact abs_le.mpr ⟨by linarith, by linarith⟩

theorem noisy_correct {h : ℕ} {ε : ℝ} (safe : 2 * ε < r ^ (h+1)) :
    Correct h ε (label h) (noisyRead h ε) := by
  intro s y hs
  have hex : ∃ u, Compatible h ε (label h s) y u := ⟨_, compatible_actual hs⟩
  rw [noisyRead, dif_pos hex]
  obtain ⟨t, ht, hb, hy⟩ :=
    (compatible_iff ((abs_nonneg _).trans hs) _ _).mp hex.choose_spec
  rw [← ht]
  by_contra hn
  exact safe.not_ge ((label_separation hb hn).trans (common_reading hy hs))

/-- Three distinct actual cuts at one reading. For n=0 the words are
AA, AB and B, and the common input is 1/2. -/
theorem threshold_three (n : ℕ) :
    let h := 2+n
    let y := r ^ n / 2
    ∃ s t u, index h s = 0 ∧ index h t = 1 ∧ index h u = 2 ∧
      |y - z s| = r ^ (h+1) / 2 ∧ |y - z t| = r ^ (h+1) / 2 ∧
      |y - z u| = r ^ (h+1) / 2 := by
  dsimp only
  refine ⟨padA n (put true (put true allB)), padA n (put true (put false allA)),
    padA n (put false allA), ?_, ?_, ?_, ?_⟩
  · rw [index_padA, index_A 1, index_A 0]; simp [index, rank]
  · rw [index_padA, index_A 1, index_B 0]; simp [index, rank]
  · rw [index_padA, index_B 1]; simp [index, rank, count]; decide
  have he : r ^ 3 = 2 * r - 1 := by nlinarith [r_law, congrArg (fun x => r*x) r_law]
  have hw : r ^ (2+n+1) = r ^ n * (2*r - 1) := by
    rw [show 2+n+1 = n+3 by omega, pow_add, he]
  have hp := pow_pos r_pos (2+n+1)
  have hleft : r ^ n / 2 - r ^ n * (r * r) = r ^ (2+n+1) / 2 := by
    rw [hw]; nlinarith only [congrArg (fun x => r ^ n*x) r_law]
  have hright : r ^ n / 2 - r ^ n * r = -(r ^ (2+n+1) / 2) := by rw [hw]; ring
  simp only [z_padA, z_A, z_B, z_allA, z_allB, mul_zero, add_zero, mul_one,
    hleft, hright, abs_neg, abs_of_pos (half_pos hp), and_self]

theorem necessary_noise {h : ℕ} (hh : 2 ≤ h) {ε : ℝ} {b : History → Bool}
    {D : Bool → ℝ → List Bool} (ok : Correct h ε b D) : 2 * ε < r ^ (h+1) := by
  obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le hh
  by_contra! bad
  obtain ⟨s,t,u,hs,ht,hu,es,et,eu⟩ := threshold_three n
  have impossible (p q : History) (ep : |r ^ n / 2 - z p| = r ^ (2+n+1) / 2)
      (eq : |r ^ n / 2 - z q| = r ^ (2+n+1) / 2)
      (ne : index (2+n) p ≠ index (2+n) q) : b p ≠ b q := by
    intro e
    apply ne
    apply (index_eq_iff _ _ _).mpr
    rw [← ok p (r ^ n / 2) (by linarith), ← ok q (r ^ n / 2) (by linarith), e]
  have e1 := impossible s t es et (by omega)
  have e2 := impossible t u et eu (by omega)
  have e3 := impossible s u es eu (by omega)
  revert e1 e2 e3
  cases b s <;> cases b t <;> cases b u <;> decide

theorem sharp_bit (h : ℕ) (hh : 2 ≤ h) (ε : ℝ) :
    (∃ b D, Correct h ε b D) ↔ 2 * ε < r ^ (h+1) := by
  constructor
  · rintro ⟨b, D, ok⟩
    exact necessary_noise hh ok
  · intro safe
    exact ⟨label h, noisyRead h ε, noisy_correct safe⟩

theorem budget_one (ε : ℝ) :
    Correct 1 ε (fun s => s 0) (fun a _ => [a]) := by
  intro s _ _
  rw [cut_succ 0, show 0+1-cost (s 0) = 0 by have := cost_bounds (s 0); omega, cut_zero]

theorem budget_zero (ε : ℝ) : Correct 0 ε (fun _ => false) (fun _ _ => []) :=
  fun s _ _ => (cut_zero s).symm

theorem coordinate_alone_fails (n : ℕ) :
    ¬ ∃ D : ℝ → List Bool, ∀ s, D (z s) = cut (n+1) s := by
  rintro ⟨D, h⟩
  have he := (h (put true allB)).symm.trans
    ((congrArg D (show z (put true allB) = z (put false allA) by simp)).trans
      (h (put false allA)))
  simp [cut_put] at he

/-- Worst-case coordinate estimation from the cut alone. Both endpoint
histories over A^m are allowed. -/
theorem minimax (m : ℕ) (ε : ℝ) :
    (∃ g : List Bool → ℝ, ∀ s, |g (cut m s) - z s| ≤ ε) ↔ r ^ m ≤ 2 * ε := by
  constructor
  · rintro ⟨g, hg⟩
    have hl := hg (padA m allA)
    have hr := hg (padA m allB)
    rw [same_cut_padA m allB allA] at hr
    have he := common_reading hl hr
    simpa only [z_padA, z_allA, z_allB, mul_zero, mul_one, zero_sub, abs_neg,
      abs_of_pos (pow_pos r_pos m)] using he
  · intro he
    refine ⟨fun u => (lo u + hi u)/2, fun s => ?_⟩
    have hl := (z_mem m s).1
    have hu := (z_mem m s).2
    have hw := (width_bounds m s).2
    exact abs_le.mpr ⟨by linarith, by linarith⟩

end
end D0.Condensed.Records
