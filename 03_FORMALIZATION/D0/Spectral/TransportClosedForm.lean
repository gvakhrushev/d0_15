import Mathlib.Tactic

/-!
# The three-zone adjacency quotient

Rows count neighbors in the destination zone. The rank-one formula gives
an eigenvector over the reals for each transport root. The rational cubic
has no rational root, so a construction restricted to rational roots
would have no instance.
-/

namespace D0.Spectral.TransportClosedForm

/-- The transport matrix in the generation basis. -/
def Q : Matrix (Fin 3) (Fin 3) ℚ := !![0, 11, 13; 9, 0, 13; 9, 11, 0]

/-- The zone sizes. -/
def n : Fin 3 → ℚ := ![9, 11, 13]

/-- The rank-one matrix `𝟙 · nᵀ`: every row is the zone-size vector. -/
def onesN : Matrix (Fin 3) (Fin 3) ℚ := Matrix.of fun _ j => n j

/-- The zone-size diagonal. -/
def Dm : Matrix (Fin 3) (Fin 3) ℚ := Matrix.diagonal n

/-- **The structural identity.** `Q` is a rank-one update of the zone-size diagonal. -/
theorem transport_rank_one : Q = onesN - Dm := by
  ext i j
  fin_cases i <;> fin_cases j <;> simp [Q, onesN, Dm, n, Matrix.diagonal]

/-- Every row of `onesN` is the same, so it has rank one. -/
theorem onesN_rows_equal (i i' j : Fin 3) : onesN i j = onesN i' j := rfl

/-- **The secular equation is the transport cubic.** Clearing denominators in
`Σ nᵢ/(nᵢ+λ) = 1` gives `λ³ − 359λ − 2574 = 0`. -/
theorem secular_eq_cubic {K : Type*} [Field K] (l : K) (h9 : 9 + l ≠ 0) (h11 : 11 + l ≠ 0) (h13 : 13 + l ≠ 0) :
    (9 / (9 + l) + 11 / (11 + l) + 13 / (13 + l) = 1) ↔ l ^ 3 - 359 * l - 2574 = 0 := by
  rw [div_add_div _ _ h9 h11, div_add_div _ _ (mul_ne_zero h9 h11) h13,
    div_eq_one_iff_eq (mul_ne_zero (mul_ne_zero h9 h11) h13)]
  constructor <;> intro h <;> linear_combination -h

noncomputable def mode (x : ℝ) : Fin 3 → ℝ :=
  ![(9+x)⁻¹, (11+x)⁻¹, (13+x)⁻¹]

noncomputable def realQ := (algebraMap ℚ ℝ).mapMatrix Q

/-- Every root supplies a nonzero eigenvector of the actual matrix. -/
theorem secular_root_gives_eigenvector (x : ℝ) (hx : x^3 - 359*x - 2574 = 0) :
    mode x ≠ 0 ∧ realQ.mulVec (mode x) = x • mode x := by
  have h₉ : 9+x ≠ 0 := by
    intro h
    rw [show x = -9 by linarith] at hx
    norm_num at hx
  have h₁₁ : 11+x ≠ 0 := by
    intro h
    rw [show x = -11 by linarith] at hx
    norm_num at hx
  have h₁₃ : 13+x ≠ 0 := by
    intro h
    rw [show x = -13 by linarith] at hx
    norm_num at hx
  have hs := (secular_eq_cubic x h₉ h₁₁ h₁₃).mpr hx
  simp only [div_eq_mul_inv] at hs
  constructor
  · intro h
    exact inv_ne_zero h₉ (congrFun h 0)
  funext i
  fin_cases i <;>
    norm_num [Matrix.mulVec, dotProduct, Fin.sum_univ_succ, realQ, Q, mode, map_ofNat] <;>
    linarith [mul_inv_cancel₀ h₉, mul_inv_cancel₀ h₁₁, mul_inv_cancel₀ h₁₃]

theorem visible_sector_closed_form :
    Q = onesN - Dm ∧ ∀ x : ℝ, x^3 - 359*x - 2574 = 0 →
      mode x ≠ 0 ∧ realQ.mulVec (mode x) = x • mode x :=
  ⟨transport_rank_one, secular_root_gives_eigenvector⟩

end D0.Spectral.TransportClosedForm
