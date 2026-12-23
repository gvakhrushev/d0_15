import D0.Core.Phi

namespace D0

noncomputable abbrev φ : ℝ := phi
noncomputable abbrev p : ℝ := phi⁻¹

theorem p_unit_closure : p + p^2 = 1 := phi_inv_satisfies_primitive

theorem p_positive : 0 < p := by
  unfold p phi
  positivity

theorem p_unique_positive :
    ∀ x : ℝ, 0 < x → x + x^2 = 1 → x = p := by
  intro x hx hclosure
  rw [show p = primitiveRoot by exact phi_inv_eq_primitiveRoot]
  exact primitive_quadratic_unique_pos_root hx (by nlinarith [hclosure]) hclosure

/-- Signed comparisons between finite counts of the two answers of masses
`x` and `1-x`. The full reading and the first answer generate the same group. -/
def splitMasses (x : ℝ) : Set ℝ := {z | ∃ a b : ℤ, z = (a : ℝ) + b * x}

/-- To compare all signed masses before and after extending an address by `x`,
it suffices to transport the two generators in each direction. -/
theorem split_masses_test (x : ℝ) :
    (fun z => x * z) '' splitMasses x = splitMasses x ↔
    ∃ a b c d : ℤ, x ^ 2 = (a : ℝ) + b * x ∧ 1 = x * ((c : ℝ) + d * x) := by
  constructor
  · intro h
    have hs : x ^ 2 ∈ splitMasses x := by
      rw [← h]
      exact ⟨x, ⟨0, 1, by simp⟩, by ring⟩
    have ho : (1 : ℝ) ∈ (fun z => x * z) '' splitMasses x := by
      rw [h]
      exact ⟨1, 0, by simp⟩
    obtain ⟨a, b, hab⟩ := hs
    obtain ⟨z, ⟨c, d, rfl⟩, hz⟩ := ho
    exact ⟨a, b, c, d, hab, hz.symm⟩
  · rintro ⟨a, b, c, d, hs, ho⟩
    apply Set.Subset.antisymm
    · rintro _ ⟨_, ⟨m, n, rfl⟩, rfl⟩
      refine ⟨n * a, m + n * b, ?_⟩
      push_cast
      linear_combination (n : ℝ) * hs
    · rintro _ ⟨m, n, rfl⟩
      refine ⟨_, ⟨m * c + n, m * d, rfl⟩, ?_⟩
      push_cast
      linear_combination -(m : ℝ) * ho

-- A rational root of this monic quadratic cannot lie strictly between 0 and 1.
-- From k x = m we get a smaller nonzero denominator m.
private theorem split_no_denominator {x : ℝ} (hx : 0 < x) (hx' : x < 1)
    {a b : ℤ} (hs : x ^ 2 = (a : ℝ) + b * x) (k m : ℤ)
    (hk : 0 < k) (hkm : (k : ℝ) * x = m) : False := by
  have hk' : (0 : ℝ) < k := by exact_mod_cast hk
  have hm : 0 < m := by exact_mod_cast hkm ▸ mul_pos hk' hx
  have hmk : m < k := by
    have : (m : ℝ) < k := hkm ▸ mul_lt_of_lt_one_right hk' hx'
    exact_mod_cast this
  refine split_no_denominator hx hx' hs m (k * a + b * m) hm ?_
  push_cast
  rw [← hkm]
  linear_combination (k : ℝ) * hs
termination_by k.toNat
decreasing_by omega

/-- Quantitative test when the two integer translations are certified inverses.
In the basis `1,x` multiplication by `x` has columns `(0,1)` and `(a,b)`.
The threshold must be strict. `a = -1, b = 2` attains it for every `x`. -/
theorem heavy_branch_error {x : ℝ} (hx : 1 / 2 ≤ x) (hx' : x < 1)
    {a b : ℤ} (ha : a = 1 ∨ a = -1)
    (herr : |x ^ 2 - ((a : ℝ) + b * x)| < (1 - x) ^ 2) :
    a = 1 ∧ b = -1 ∧ |x - p| * (1 + x + p) = |x ^ 2 - ((a : ℝ) + b * x)| := by
  have hpos : 0 < x := by linarith
  obtain ⟨hlo, hhi⟩ := abs_lt.mp herr
  rcases ha with rfl | rfl
  · have hb : b = -1 := by
      by_contra bad
      rcases (show b ≤ -2 ∨ 0 ≤ b by omega) with h | h
      · have : (b : ℝ) ≤ -2 := by exact_mod_cast h
        push_cast at hhi
        nlinarith [mul_le_mul_of_nonneg_right this hpos.le]
      · have : (0 : ℝ) ≤ b := by exact_mod_cast h
        push_cast at hlo
        nlinarith [mul_nonneg this hpos.le, mul_pos hpos (sub_pos.mpr hx')]
    refine ⟨rfl, hb, ?_⟩
    rw [hb, ← abs_of_pos (show 0 < 1 + x + p by linarith [p_positive]), ← abs_mul]
    congr 1
    push_cast
    nlinarith [p_unit_closure]
  · push_cast at hlo hhi
    rcases (show b ≤ 2 ∨ 3 ≤ b by omega) with h | h
    · have : (b : ℝ) ≤ 2 := by exact_mod_cast h
      nlinarith [mul_le_mul_of_nonneg_right this hpos.le]
    · have : (3 : ℝ) ≤ b := by exact_mod_cast h
      nlinarith [mul_le_mul_of_nonneg_right this hpos.le,
        mul_nonneg (show 0 ≤ 2 * x - 1 by linarith) (show 0 ≤ 2 - x by linarith)]

/-- A repeatable split preserves its signed comparisons inside the more
probable branch exactly at the golden weights. No return length is assumed.
The equality of the two groups is an extra operational hypothesis. -/
theorem heavy_branch_iff_golden {x : ℝ} (hx : 1 / 2 ≤ x) (hx' : x < 1) :
    (fun z => x * z) '' splitMasses x = splitMasses x ↔ x = p := by
  rw [split_masses_test]
  have hpos : 0 < x := by linarith
  constructor
  · rintro ⟨a, b, c, d, hs, ho⟩
    have hc : ((c + d * b : ℤ) : ℝ) * x = ((1 - d * a : ℤ) : ℝ) := by
      push_cast
      linear_combination -ho - (d : ℝ) * hs
    have hzero : c + d * b = 0 := by
      rcases lt_trichotomy (c + d * b) 0 with h | h | h
      · refine (split_no_denominator hpos hx' hs (-(c+d*b)) (-(1-d*a)) (by omega) ?_).elim
        rw [Int.cast_neg, Int.cast_neg, neg_mul, hc]
      · exact h
      · exact (split_no_denominator hpos hx' hs _ _ h hc).elim
    rw [hzero, Int.cast_zero, zero_mul] at hc
    have had : a * d = 1 := by
      have : (0 : ℤ) = 1 - d * a := by exact_mod_cast hc
      rw [mul_comm]
      omega
    have ha : a = 1 ∨ a = -1 := Int.isUnit_iff.mp (isUnit_of_dvd_one ⟨d, had.symm⟩)
    have hsmall : |x ^ 2 - ((a : ℝ) + b * x)| < (1 - x) ^ 2 := by
      rw [hs, sub_self, abs_zero]
      exact sq_pos_of_pos (sub_pos.mpr hx')
    obtain ⟨rfl, rfl, _⟩ := heavy_branch_error hx hx' ha hsmall
    apply p_unique_positive _ hpos
    push_cast at hs
    linarith
  · rintro rfl
    refine ⟨1, -1, 1, 1, ?_, ?_⟩ <;> push_cast <;> nlinarith [p_unit_closure]

/-- Probabilities of deterministic yes/no tests of a finite number of fresh
letters. Different branches may stop at different depths. -/
inductive FiniteSplitEvent (x : ℝ) : ℝ → Prop
  | never : FiniteSplitEvent x 0
  | always : FiniteSplitEvent x 1
  | read {u v : ℝ} : FiniteSplitEvent x u → FiniteSplitEvent x v →
      FiniteSplitEvent x (x * u + (1 - x) * v)

/-- One two-letter comparison suffices to put every finite event in the
original signed group. The witness addresses still need a permitted test. -/
theorem FiniteSplitEvent.mem_splitMasses {x z : ℝ} (h : FiniteSplitEvent x z)
    (hs : x ^ 2 ∈ splitMasses x) : z ∈ splitMasses x := by
  obtain ⟨a, b, hs⟩ := hs
  induction h with
  | never => exact ⟨0, 0, by simp⟩
  | always => exact ⟨1, 0, by simp⟩
  | read _ _ iu iv =>
    obtain ⟨m, n, rfl⟩ := iu
    obtain ⟨s, t, rfl⟩ := iv
    refine ⟨s + (n-t) * a, t + m - s + (n-t) * b, ?_⟩
    push_cast
    linear_combination ((n : ℝ) - t) * hs

/-- A finite test inside the larger branch can reproduce the smaller mass.
No specified word, length, or inverse translation is part of this test. -/
theorem finite_split_iff_golden {x : ℝ} (hx : 1 / 2 ≤ x) (hx' : x < 1) :
    (x ^ 2 ∈ splitMasses x ∧ ∃ u, FiniteSplitEvent x u ∧ x * u = 1 - x) ↔ x = p := by
  constructor
  · rintro ⟨hs, u, hu, ht⟩
    obtain ⟨c, d, rfl⟩ := hu.mem_splitMasses hs
    obtain ⟨a, b, hs⟩ := hs
    apply (heavy_branch_iff_golden hx hx').mp
    apply (split_masses_test x).mpr
    refine ⟨a, b, 1+c, d, hs, ?_⟩
    push_cast
    linear_combination -ht
  · rintro rfl
    refine ⟨⟨1, -1, ?_⟩, p, ?_, ?_⟩
    · push_cast
      linarith [p_unit_closure]
    · simpa using FiniteSplitEvent.read (x := p) .always .never
    · nlinarith [p_unit_closure]

/-- The same local test on every crossing fixes the product without a
uniformity assumption. The list of crossings and product rule are inputs. -/
theorem heavy_branch_product {ι : Type*} (s : Finset ι) (w : ι → ℝ)
    (hx : ∀ i ∈ s, 1 / 2 ≤ w i ∧ w i < 1)
    (hreuse : ∀ i ∈ s, (fun z => w i * z) '' splitMasses (w i) = splitMasses (w i)) :
    ∏ i ∈ s, w i = p ^ s.card := by
  have he : ∀ i ∈ s, w i = p := fun i hi =>
    (heavy_branch_iff_golden (hx i hi).1 (hx i hi).2).mp (hreuse i hi)
  rw [Finset.prod_congr rfl he, Finset.prod_const]

end D0
