import D0.Geometry.ToralIntegralConjugacy
import D0.Dynamics.ToralSFTConjugacyNoGo

/-! First return in §01.14 and §06.30a.1. The determinant checks are
independent of the classification of points on the torus below. -/

namespace D0.Geometry.ToralLucasPeriodicSeed

open D0.Geometry.ToralIntegralConjugacy Matrix

/-- Signed determinant. The count uses its absolute value. -/
def numFix (n : ℕ) : ℤ := (T ^ n - 1).det

theorem fixed_point_count_det_formula (n : ℕ) : numFix n = (T ^ n - 1).det := rfl

theorem fix_one_card_eq_one : numFix 1 = 1 := by decide +kernel

theorem fix_two_card_eq_one : (numFix 2).natAbs = 1 := by decide +kernel

theorem fix_three_card_eq_four : numFix 3 = 4 := by decide +kernel

theorem fixed_point_counts_one_to_five :
    numFix 1 = 1 ∧ numFix 2 = -1 ∧ numFix 3 = 4 ∧ numFix 4 = -5 ∧ numFix 5 = 11 := by
  refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> decide +kernel

/-- Exact range of strict thresholds at which the fifth return qualifies
first. Neither 8 nor 9 is determined by the resulting count 11. -/
theorem fifth_return_threshold (b : ℕ) :
    ((∀ n : ℕ, 1 ≤ n → n < 5 → (numFix n).natAbs ≤ b) ∧ b < (numFix 5).natAbs)
      ↔ 5 ≤ b ∧ b ≤ 10 := by
  obtain ⟨h₁, h₂, h₃, h₄, h₅⟩ := fixed_point_counts_one_to_five
  constructor
  · rintro ⟨h, h'⟩
    have := h 4 (by decide) (by decide)
    omega
  · intro h
    refine ⟨?_, by omega⟩
    intro n hn hk
    interval_cases n <;> omega

theorem primitive_period_three_card_eq_three : (numFix 3).natAbs - (numFix 1).natAbs = 3 := by
  decide +kernel

/-- Numerical conditions. The actual orbit is given by primitive_third_orbit and seed_cycle. -/
theorem primitive_period_three_is_single_orbit :
    (numFix 3).natAbs - (numFix 1).natAbs = 3 ∧ Nat.Prime 3 ∧ (numFix 1).natAbs = 1 := by
  refine ⟨primitive_period_three_card_eq_three, by norm_num, ?_⟩
  decide +kernel

def seedCard : ℕ := (numFix 3).natAbs - (numFix 1).natAbs

theorem lucas_periodic_seed_defined :
    seedCard = 3
      ∧ numFix 1 = 1 ∧ numFix 3 = 4
      ∧ (numFix 3).natAbs - (numFix 1).natAbs = seedCard := by
  refine ⟨primitive_period_three_card_eq_three, fix_one_card_eq_one, fix_three_card_eq_four, ?_⟩
  decide +kernel
open D0.Dynamics.ToralSFTConjugacyNoGo (Torus2)

noncomputable section

abbrev Circle1 := AddCircle (1 : ℝ)
def half : Circle1 := ((1 / 2 : ℝ) : Circle1)

/-- The same integer matrix acts by repeated addition on the two-torus. -/
def act (p : Torus2) : Torus2 := ![p 1, p 0 - p 1]

theorem act_matrix (p : Torus2) (i : Fin 2) :
    act p i = ∑ j, T i j • p j := by
  fin_cases i <;> simp [act, T, D0.Dynamics.T, Fin.sum_univ_two, sub_eq_add_neg]

private theorem two_torsion (x : Circle1) : x + x = 0 ↔ x = 0 ∨ x = half := by
  rw [← two_nsmul, AddCircle.nsmul_eq_zero_iff (by decide : 0 < 2)]
  constructor
  · rintro ⟨m, hm, rfl⟩
    interval_cases m <;> norm_num [half]
  · rintro (rfl|rfl)
    · exact ⟨0, by decide, by simp⟩
    · exact ⟨1, by decide, by norm_num [half]⟩

theorem half_nonzero : half ≠ 0 := by
  intro h
  have hx : (1/2 : ℝ) ∈ Set.Ico 0 (0 + 1) := by norm_num
  have hz : (0 : ℝ) ∈ Set.Ico 0 (0 + 1) := by norm_num
  have he := (AddCircle.coe_eq_coe_iff_of_mem_Ico (p := (1 : ℝ)) hx hz).mp
    (by simpa only [AddCircle.coe_zero] using h)
  norm_num at he

theorem third_fixed_iff (p : Torus2) :
    act (act (act p)) = p ↔ (p 0 = 0 ∨ p 0 = half) ∧ (p 1 = 0 ∨ p 1 = half) := by
  rw [← two_torsion, ← two_torsion]
  have inj : Function.Injective act := by
    intro x y h
    have h₁ : x 1 = y 1 := congrFun h 0
    have h₀ : x 0 - x 1 = y 0 - y 1 := congrFun h 1
    rw [h₁] at h₀
    funext i
    fin_cases i
    · exact (sub_left_inj.mp h₀)
    · exact h₁
  have h : act (act (p+p)) = p - act (act (act p)) := by
    funext i
    fin_cases i <;> simp [act] <;> abel
  have z : act 0 = 0 := by funext i; fin_cases i <;> simp [act]
  have h0 : p+p = 0 ↔ p 0 + p 0 = 0 ∧ p 1 + p 1 = 0 := by
    rw [funext_iff, Fin.forall_fin_two]
    rfl
  rw [← h0]
  conv_rhs => rw [← inj.eq_iff, ← inj.eq_iff, h, z, z, sub_eq_zero, eq_comm]

theorem primitive_third_orbit (p : Torus2) :
    act (act (act p)) = p ∧ act p ≠ p ↔
      p = ![0,half] ∨ p = ![half,half] ∨ p = ![half,0] := by
  rw [third_fixed_iff]
  constructor
  · rintro ⟨⟨h|h,k|k⟩,ne⟩
    · exact (ne (by funext i; fin_cases i <;> simp [act, h, k])).elim
    · left; funext i; fin_cases i <;> simp [h, k]
    · right; right; funext i; fin_cases i <;> simp [h, k]
    · right; left; funext i; fin_cases i <;> simp [h, k]
  · rintro (rfl|rfl|rfl) <;> simp [act, funext_iff, Fin.forall_fin_two, half_nonzero,
      Ne.symm half_nonzero]

theorem seed_cycle :
    act ![0,half] = ![half,half] ∧ act ![half,half] = ![half,0] ∧ act ![half,0] = ![0,half] := by
  have ha : -half = half := (eq_neg_of_add_eq_zero_left ((two_torsion half).mpr (.inr rfl))).symm
  simp [act, ha]

def seed : Set Torus2 := {p | act (act (act p)) = p ∧ act p ≠ p}

theorem seed_size : seed.ncard = seedCard := by
  rw [lucas_periodic_seed_defined.1]
  have h : seed = {![0,half], ![half,half], ![half,0]} := by
    ext p
    exact primitive_third_orbit p
  rw [h, Set.ncard_insert_of_notMem, Set.ncard_insert_of_notMem] <;>
    simp [funext_iff, Fin.forall_fin_two, half_nonzero, Ne.symm half_nonzero]

theorem seed_invariant : act '' seed = seed := by
  have stable (p) (hp : p ∈ seed) : act p ∈ seed := by
    obtain ⟨h,ne⟩ := hp
    refine ⟨congrArg act h, fun he => ne ?_⟩
    exact ((congrArg act he).trans he).symm.trans h
  ext p
  constructor
  · rintro ⟨q,hq,rfl⟩
    exact stable q hq
  · intro hp
    exact ⟨_,stable _ (stable p hp),hp.1⟩

/-- No equivariant rule can mark one of these three points from the set alone. -/
theorem no_equivariant_mark (m : Set Torus2 → Torus2) (hm : m seed ∈ seed) :
    m (act '' seed) ≠ act (m seed) := by
  rw [seed_invariant]
  exact Ne.symm hm.2

end

end D0.Geometry.ToralLucasPeriodicSeed
