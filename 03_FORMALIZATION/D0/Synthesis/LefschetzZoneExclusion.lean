import D0.Dynamics.TraceHeatLucasCore
import Mathlib.Tactic

/-!
# Book 01 §01.22a. Periodic and antiperiodic determinants

The signed Lucas trace supplies both families on the same operator T.
Neither gives 13 directly. Under the two-term sum rule for NFermion,
13 requires the values 4 and 9. Different indices can give the same value.
No identification of these numbers with physical degrees is assumed.
See D0-TRACE-HEAT-CAPACITY-GRAVITY-001 and D0-TORAL-LUCAS-PERIODIC-SEED-OWNER-001.
-/

namespace D0.Synthesis.LefschetzZoneExclusion

open D0.Dynamics

/-! ## Compatibility names for the shared trace and determinant laws -/

theorem det_add_one_fin_two (A : Matrix (Fin 2) (Fin 2) ℤ) :
    Matrix.det (A + 1) = Matrix.det A + Matrix.trace A + 1 :=
  toral_det_add_one A

theorem detT_clean : Matrix.det T = -1 := det_T

theorem Tsq_clean : T ^ 2 = 1 - T := T_squared_eq_identity_minus_T

theorem trace_rec_clean (n : ℕ) :
    Matrix.trace (T ^ (n + 2)) = Matrix.trace (T ^ n) - Matrix.trace (T ^ (n + 1)) :=
  trace_recurrence n

theorem trace_T_pow_clean : ∀ n, Matrix.trace (T ^ n) = signedLucasTrace n :=
  trace_T_pow_eq_signed_lucas

theorem nfermion_closed_form (n : ℕ) :
    NFermionInt n = 1 + signedLucasTrace n + (-1) ^ n :=
  antiperiodic_formula n

/-! ## Lucas growth -/

theorem lucas_nonneg : ∀ n, 0 ≤ lucas n := lucas_nonnegative

theorem lucas_step (n : ℕ) : lucas (n + 1) ≤ lucas (n + 2) :=
  lucas_mono_from_one (by omega) (by omega)

theorem lucas_lower_six : ∀ n, 6 ≤ n → 18 ≤ lucas n :=
  fun _ h => (show 18 ≤ lucas 6 by decide).trans (lucas_mono_from_one (by decide) h)

theorem lucas_lower_seven : ∀ n, 7 ≤ n → 29 ≤ lucas n :=
  fun _ h => (show 29 ≤ lucas 7 by decide).trans (lucas_mono_from_one (by decide) h)

/-- 13 is not a Lucas number: `L₅ = 11 < 13 < 18 = L₆`. -/
theorem thirteen_not_lucas (n : ℕ) : lucas n ≠ 13 := by
  by_cases h : n ≤ 5
  · interval_cases n <;> decide
  · have := lucas_lower_six n (by omega)
    omega

/-- 11 is a Lucas number only at the odd index 5: no even index carries it. -/
theorem eleven_not_even_lucas (n : ℕ) (he : n % 2 = 0) : lucas n ≠ 11 := by
  by_cases h : n ≤ 5
  · interval_cases n <;> first | (exact absurd he (by decide)) | decide
  · have := lucas_lower_six n (by omega)
    omega

/-! ## The exclusion -/

/-- **13 has no direct anti-periodic address**: `NFermion n ≠ 13` for every `n`. Together with
`thirteen_no_periodic_address`, the owned composite reading is forced at value level (the value
pair `{4, 9}` — the INDEX pair `(3, 4)` is not unique, see `composite_address_value_unique`). -/
theorem thirteen_no_direct_address (n : ℕ) : NFermion n ≠ 13 := by
  unfold NFermion
  intro h
  have habs := Int.natAbs_eq_iff.mp h
  rw [nfermion_closed_form] at habs
  rcases Nat.even_or_odd n with he | ho
  · have hs : signedLucasTrace n = lucas n := by
      unfold signedLucasTrace
      rw [he.neg_one_pow, one_mul]
    rw [he.neg_one_pow, hs] at habs
    have hnn := lucas_nonneg n
    have h11 := eleven_not_even_lucas n (Nat.even_iff.mp he)
    omega
  · have hs : signedLucasTrace n = -lucas n := by
      unfold signedLucasTrace
      rw [ho.neg_one_pow, neg_one_mul]
    rw [ho.neg_one_pow, hs] at habs
    have h13 := thirteen_not_lucas n
    have hnn := lucas_nonneg n
    omega

/-! ## The periodic family -/

/-- Generic 2×2: `det(A − 1) = det A − tr A + 1`. -/
theorem det_sub_one_fin_two (A : Matrix (Fin 2) (Fin 2) ℤ) :
    Matrix.det (A - 1) = Matrix.det A - Matrix.trace A + 1 := by
  rw [Matrix.det_fin_two, Matrix.det_fin_two, Matrix.trace_fin_two]
  simp only [Matrix.sub_apply, Matrix.one_apply]
  norm_num
  ring

/-- The periodic (fixed-point) counterpart: `det(Tⁿ − 1) = (−1)ⁿ − (−1)ⁿLₙ + 1`. -/
theorem periodic_closed_form (n : ℕ) :
    Matrix.det (T ^ n - 1) = (-1) ^ n - signedLucasTrace n + 1 := by
  rw [det_sub_one_fin_two, Matrix.det_pow, detT_clean, trace_T_pow_clean]

/-- For an integer unimodular matrix, counts one at the first two
returns characterize the determinant and absolute trace, without a box. -/
theorem unit_returns_iff (A : Matrix (Fin 2) (Fin 2) ℤ) (hu : A.det.natAbs = 1) :
    ((A - 1).det.natAbs = 1 ∧ (A^2 - 1).det.natAbs = 1) ↔
    A.det = -1 ∧ A.trace.natAbs = 1 := by
  rw [show A^2 - 1 = (A-1)*(A+1) by noncomm_ring, Matrix.det_mul, Int.natAbs_mul,
    det_sub_one_fin_two, det_add_one_fin_two]
  constructor
  · rintro ⟨h, h'⟩
    rw [h, one_mul] at h'
    omega
  · rintro ⟨hd, ht⟩
    have h : (A.det - A.trace + 1).natAbs = 1 := by omega
    rw [h, one_mul]
    omega

/-- The signed formula gives these absolute counts for every positive n.
The case n=0 happens to satisfy the determinant identity as well. -/
theorem periodic_counts (n : ℕ) :
    ((T^n - 1).det.natAbs : ℤ) = if Even n then lucas n - 2 else lucas n := by
  rw [periodic_closed_form, signedLucasTrace]
  rcases Nat.even_or_odd n with he | ho
  · rw [if_pos he, he.neg_one_pow, one_mul]
    by_cases h : n = 0
    · subst n
      decide
    have h₂ : 2 ≤ n := by obtain ⟨m, hm⟩ := he; omega
    have h₃ : 3 ≤ lucas n := lucas_mono_from_one (m := 2) (by decide) h₂
    omega
  · rw [if_neg (Nat.not_even_iff_odd.mpr ho), ho.neg_one_pow, neg_one_mul]
    have := lucas_nonneg n
    omega

theorem fifteen_not_lucas (n : ℕ) : lucas n ≠ 15 := by
  by_cases h : n ≤ 5
  · interval_cases n <;> decide
  · have := lucas_lower_six n (by omega)
    omega

/-- **13 has no direct periodic address either**: `|det(Tⁿ − 1)| ≠ 13` for every `n` — odd `n`
would need `Lₙ = 13`, even `n` would need `Lₙ = 15`, and neither is a Lucas number. -/
theorem thirteen_no_periodic_address (n : ℕ) : (Matrix.det (T ^ n - 1)).natAbs ≠ 13 := by
  intro h
  have habs := Int.natAbs_eq_iff.mp h
  rw [periodic_closed_form] at habs
  rcases Nat.even_or_odd n with he | ho
  · have hs : signedLucasTrace n = lucas n := by
      unfold signedLucasTrace
      rw [he.neg_one_pow, one_mul]
    rw [he.neg_one_pow, hs] at habs
    have hnn := lucas_nonneg n
    have h15 := fifteen_not_lucas n
    omega
  · have hs : signedLucasTrace n = -lucas n := by
      unfold signedLucasTrace
      rw [ho.neg_one_pow, neg_one_mul]
    rw [ho.neg_one_pow, hs] at habs
    have h13 := thirteen_not_lucas n
    have hnn := lucas_nonneg n
    omega

/-- The periodic family owns 11 at the fifth return: `|det(T⁵ − 1)| = 11 = #Fix₅`. -/
theorem periodic_five : (Matrix.det (T ^ 5 - 1)).natAbs = 11 := by
  rw [periodic_closed_form]
  decide

/-! ## Values and uniqueness -/

theorem nfermion_small :
    NFermion 0 = 4 ∧ NFermion 1 = 1 ∧ NFermion 2 = 5 ∧ NFermion 3 = 4 ∧
    NFermion 4 = 9 ∧ NFermion 5 = 11 ∧ NFermion 6 = 20 := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;>
    · unfold NFermion
      rw [nfermion_closed_form]
      decide

/-- The family leaves `[1, 13]` for good after index 5. -/
theorem nfermion_large (k : ℕ) (hk : 6 ≤ k) : 20 ≤ NFermion k := by
  unfold NFermion
  have hcf := nfermion_closed_form k
  rcases Nat.even_or_odd k with he | ho
  · have hs : signedLucasTrace k = lucas k := by
      unfold signedLucasTrace
      rw [he.neg_one_pow, one_mul]
    rw [hs, he.neg_one_pow] at hcf
    have h18 := lucas_lower_six k hk
    omega
  · have hs : signedLucasTrace k = -lucas k := by
      unfold signedLucasTrace
      rw [ho.neg_one_pow, neg_one_mul]
    rw [hs, ho.neg_one_pow] at hcf
    have h29 := lucas_lower_seven k (by
      rcases Nat.odd_iff.mp ho with h1
      omega)
    omega

/-- **Value uniqueness of the composite address**: any two-term family sum landing on 13 uses
the value pair `{4, 9}` — exactly the owned reading. -/
theorem composite_address_value_unique (m n : ℕ) (h : NFermion m + NFermion n = 13) :
    (NFermion m = 4 ∧ NFermion n = 9) ∨ (NFermion m = 9 ∧ NFermion n = 4) := by
  have hm : m ≤ 5 := by
    by_contra hc
    have := nfermion_large m (by omega)
    omega
  have hn : n ≤ 5 := by
    by_contra hc
    have := nfermion_large n (by omega)
    omega
  obtain ⟨v0, v1, v2, v3, v4, v5, v6⟩ := nfermion_small
  interval_cases m <;> interval_cases n <;> omega

/-- The Lucas recurrence inside the family and the scene degree identity share the arithmetic
`20 = 9 + 11`. Two owned facts, one equation — no binding minted. -/
theorem lucas_recurrence_shares_degree_arithmetic :
    (NFermion 6 = NFermion 4 + NFermion 5) ∧ (9 + 11 + 13 = 33) ∧ (33 - 13 = 9 + 11) := by
  obtain ⟨v0, v1, v2, v3, v4, v5, v6⟩ := nfermion_small
  refine ⟨by omega, by omega, by omega⟩

/-- **Assembled**: both closed forms; the double exclusion (13 outside BOTH owned families);
value-level necessity of the composite reading; the shared recurrence/degree equation. -/
theorem lefschetz_zone_exclusion :
    (∀ n, NFermionInt n = 1 + signedLucasTrace n + (-1) ^ n) ∧
    (∀ n, NFermion n ≠ 13) ∧
    (∀ n, (Matrix.det (T ^ n - 1)).natAbs ≠ 13) ∧
    (∀ m n, NFermion m + NFermion n = 13 →
      (NFermion m = 4 ∧ NFermion n = 9) ∨ (NFermion m = 9 ∧ NFermion n = 4)) ∧
    (NFermion 6 = NFermion 4 + NFermion 5) :=
  ⟨nfermion_closed_form, thirteen_no_direct_address, thirteen_no_periodic_address,
   composite_address_value_unique, lucas_recurrence_shares_degree_arithmetic.1⟩

end D0.Synthesis.LefschetzZoneExclusion
