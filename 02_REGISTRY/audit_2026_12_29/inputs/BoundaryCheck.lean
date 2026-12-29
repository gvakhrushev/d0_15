import D0.Condensed.TorusMeasureUniqueness

/- An independent check on the *words*, not just the quotient representatives.
   This uses precisely the coding map from the project. -/
namespace D0Audit
open D0.Condensed D0.Condensed.TwoSidedGoldenSFT
open scoped goldenRatio

def first : TwoSidedGoldenSFT :=
  ⟨fun k => decide (k = -2 ∨ k = 2), by
    intro k h
    simp at h ⊢
    omega⟩

def second : TwoSidedGoldenSFT :=
  ⟨fun k => decide (k = -2 ∨ (3 ≤ k ∧ k % 2 = 1)), by
    intro k h
    simp at h ⊢
    omega⟩

theorem different : first ≠ second := by
  intro h
  have hh := congrArg (fun w : TwoSidedGoldenSFT => w.val 2) h
  norm_num [first, second] at hh

theorem p_first : posCoord first = (φ⁻¹) ^ 2 := by
  unfold posCoord
  rw [tsum_eq_single (2 : ℕ)]
  · norm_num [bit, first]
  · intro n hn
    have ha : (n : ℤ) ≠ -2 := by omega
    have hb : (n : ℤ) ≠ 2 := by omega
    simp [bit, first, ha, hb]

theorem n_both : negCoord first = (φ⁻¹) ^ 2 ∧ negCoord second = (φ⁻¹) ^ 2 := by
  constructor
  · unfold negCoord
    rw [tsum_eq_single (1 : ℕ)]
    · norm_num [bit, first]
    · intro n hn
      have h : bit first (-(n + 1 : ℤ)) = 0 := by
        simp [bit, first]
        omega
      rw [h, zero_mul]
  · unfold negCoord
    rw [tsum_eq_single (1 : ℕ)]
    · norm_num [bit, second]
    · intro n hn
      have h : bit second (-(n + 1 : ℤ)) = 0 := by
        simp [bit, second]
        omega
      rw [h, zero_mul]

theorem p_second : posCoord second = (φ⁻¹) ^ 2 := by
  let t := shift (shift second)
  have periodic : posCoord (shift (shift t)) = posCoord t := by
    unfold posCoord
    apply tsum_congr
    intro n
    have e : (shift (shift t)).val (n : ℤ) = t.val (n : ℤ) := by
      apply Bool.eq_iff_iff.mpr
      simp only [t, shift, second, decide_eq_true_eq]
      omega
    simp only [bit, e]
  have z : bit t 0 = 0 := by norm_num [bit,t,shift,second]
  have u : bit (shift t) 0 = 1 := by norm_num [bit,t,shift,second]
  have e := posCoord_shift (shift t)
  have et := posCoord_shift t
  rw [z, sub_zero] at et
  rw [periodic, et, u] at e
  have p : posCoord t = 1 := by
    have d : φ * (posCoord t - 1) = 0 := by
      linear_combination -e - posCoord t * Real.goldenRatio_sq
    exact sub_eq_zero.mp ((mul_eq_zero.mp d).resolve_left Real.goldenRatio_pos.ne')
  rw [posCoord_eq_add_shift second, posCoord_eq_add_shift (shift second)]
  rw [show posCoord (shift (shift second)) = 1 from p]
  norm_num [bit, second, shift, pow_two]

noncomputable def xy : ℝ × ℝ :=
  (2 * (φ⁻¹) ^ 2 / Real.sqrt 5, (φ⁻¹) ^ 2 / Real.sqrt 5)

theorem equal_points : codePoint first = xy ∧ codePoint second = xy := by
  have d : φ - φ⁻¹ = 1 := by rw [phi_inv_eq_sub_one]; ring
  have w : φ * (φ⁻¹) ^ 2 - φ⁻¹ * (φ⁻¹) ^ 2 = (φ⁻¹) ^ 2 := by
    rw [← sub_mul, d, one_mul]
  simp only [codePoint, p_first, n_both.1, p_second, n_both.2, w, xy, ← two_mul]
  exact ⟨trivial, trivial⟩

theorem equal_code : torusCode first = torusCode second :=
  congrArg toTorus2 (equal_points.1.trans equal_points.2.symm)

theorem interior_and_strips :
    xy.1 ∈ Set.Ioo (0:ℝ) 1 ∧ xy.2 ∈ Set.Ioo (0:ℝ) 1 ∧
    (φ * xy.1 - xy.2) ∈ Set.Ioo (0:ℝ) 1 ∧
    (xy.1 + φ * xy.2) ∈ Set.Ioo (0:ℝ) 1 := by
  have hr := phi_inv_pos
  have hr1 := phi_inv_lt_one
  have hlow : 0 < (φ⁻¹ : ℝ) ^ 2 := by positivity
  have hu : (φ⁻¹ : ℝ) ^ 2 < 1 := by nlinarith
  have s : 0 < Real.sqrt 5 := by positivity
  have hs : 2 < Real.sqrt 5 := by nlinarith [Real.sq_sqrt (by norm_num : (5:ℝ) ≥ 0)]
  have m : φ * xy.1 - xy.2 = (φ⁻¹) ^ 2 := by
    simp only [xy]
    field_simp
    rw [sqrt5_eq_two_phi_sub_one]
    ring
  have k : xy.1 + φ * xy.2 = φ⁻¹ := by
    simp only [xy]
    have hp := Real.goldenRatio_pos
    field_simp
    rw [sqrt5_eq_two_phi_sub_one]
    nlinarith [Real.goldenRatio_sq]
  rw [m,k]
  refine ⟨?_,?_,⟨hlow,hu⟩,⟨hr,hr1⟩⟩
  · exact ⟨by unfold xy; dsimp; positivity, (div_lt_one s).mpr (by linarith)⟩
  · exact ⟨by unfold xy; dsimp; positivity, (div_lt_one s).mpr (by linarith)⟩

#print axioms different
#print axioms equal_code
#print axioms interior_and_strips
end D0Audit

/- Append this file to TorusCollision.lean after replacing the import by
   D0.Condensed.TorusMeasureUniqueness. This part only uses a refactor-branch definition. -/
namespace D0Audit
open D0.Condensed
open scoped goldenRatio

private theorem no_int {a : ℝ} (ha : a ∈ Set.Ioo (0:ℝ) 1) (m : ℤ) : a ≠ (m : ℝ) := by
  intro h
  have h₀ : (0 : ℝ) < (m : ℝ) := h ▸ ha.1
  have h₁ : (m : ℝ) < (1 : ℝ) := h ▸ ha.2
  norm_cast at h₀ h₁
  omega

theorem misses_listed_lines : xy ∉ adlerWeissBoundaryLines := by
  obtain ⟨hx,hy,hb,hc⟩ := interior_and_strips
  simp only [adlerWeissBoundaryLines, Set.mem_union, Set.mem_iUnion,
    affineLine, Set.mem_setOf_eq, one_mul, zero_mul, add_zero, zero_add,
    neg_one_mul, ← sub_eq_add_neg]
  rintro (((⟨m,hm⟩ | ⟨m,hm⟩) | ⟨m,hm⟩) | ⟨m,hm⟩)
  · exact no_int hx m hm
  · exact no_int hy m hm
  · exact no_int hb m hm
  · exact no_int hc m hm

theorem collision_outside_lines :
    ∃ w v : TwoSidedGoldenSFT, w ≠ v ∧ torusCode w = torusCode v ∧
    w.codePoint = v.codePoint ∧ w.codePoint ∉ adlerWeissBoundaryLines :=
  ⟨first,second,different,equal_code,equal_points.1.trans equal_points.2.symm,
    by rw [equal_points.1]; exact misses_listed_lines⟩

#print axioms collision_outside_lines
end D0Audit
