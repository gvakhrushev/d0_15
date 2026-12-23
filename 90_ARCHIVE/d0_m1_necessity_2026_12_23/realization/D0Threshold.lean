import D0Full

/-! The explicit support for the two pp-wave tests, starting at n=1024.
The uniform analytic error and one witness row are inputs. The discrete
threshold, including all finite prefixes, is proved with no limits. -/
namespace D0.Response
open D0.GRFinish
noncomputable section
variable {F : Family} {s : Mask}

def steps (k : ℕ) : ℕ := 2^(5+k)

def allowance (k : ℕ) : ℝ := 9/(8*(steps k : ℝ))

def remainder (k : ℕ) : ℝ :=
  let v := (steps k : ℝ)
  1/(16*v^2) + 11000000/v^8

theorem steps_ge (k : ℕ) : 32 ≤ (steps k : ℝ) := by
  have h : 32 ≤ steps k := by
    rw [steps, pow_add]
    have one : 1 ≤ (2:ℕ)^k := by exact Nat.one_le_iff_ne_zero.mpr (by positivity)
    norm_num
    omega
  exact_mod_cast h

theorem remainder_lt (k : ℕ) : (steps k : ℝ) * remainder k < 1/256 := by
  have hp := steps_ge k
  let v : ℝ := steps k
  have pos : 0 < v := by linarith
  change v * (1/(16*v^2) + 11000000/v^8) < 1/256
  calc
    _ = 1/(16*v) + 11000000/v^7 := by field_simp
    _ ≤ 1/(16*32) + 11000000/(32:ℝ)^7 := by gcongr
    _ < 1/256 := by norm_num

theorem no_tie (k b : ℕ) : steps k ≠ 36*b := by
  intro h
  have f : 3 ∣ 2^(5+k) := by
    change 3 ∣ steps k
    rw [h]
    exact dvd_mul_of_dvd_left (by decide) _
  have bad := Nat.prime_three.dvd_of_dvd_pow f
  exact (by decide : ¬ 3 ∣ 2) bad

theorem min_cover (k : ℕ) : (steps k + 35) / 36 ≤ 2^k := by
  rw [steps, pow_add]
  norm_num
  omega

theorem nominal (k : ℕ) (u : ℝ) (h : |u| ≤ remainder k) :
    |u| < allowance k := by
  have p : (0:ℝ) < steps k := by linarith [steps_ge k]
  rw [allowance, lt_div_iff₀ (by positivity)]
  nlinarith [remainder_lt k]

/-- If one row is large while all rows are bounded above, there is
no optimization over fields or outputs in choosing the contacts. -/
theorem threshold (P : Schedule F s) (t : F.Tape) (k : ℕ)
    (size : P.base k = allowance k)
    (upper : P.within t k (1/32 + remainder k))
    (lower : ∃ c i sign, 1/32 - remainder k ≤ |(P.read t k c i sign).response|) :
    (∀ c i sign, (wired (F.question t k c i sign) s).returns) ↔
      (steps k + 35) / 36 ≤ P.blocks k := by
  have p : (0:ℝ) < steps k := by linarith [steps_ge k]
  have price : P.band k * (steps k : ℝ) = P.blocks k * (9/8:ℝ) := by
    rw [Schedule.band, size, allowance]
    field_simp
  have tol := remainder_lt k
  rw [P.test]
  constructor
  · intro ok
    obtain ⟨c,i,sign,w⟩ := lower
    by_contra! no
    have small : 36*P.blocks k + 1 ≤ steps k := by omega
    have realSmall : 36*(P.blocks k : ℝ)+1 ≤ (steps k : ℝ) := by exact_mod_cast small
    have h := mul_le_mul_of_nonneg_right (w.trans (ok c i sign)) p.le
    linarith
  · intro cover
    have big : steps k + 1 ≤ 36*P.blocks k := by
      have := no_tie k (P.blocks k)
      omega
    have realBig : (steps k : ℝ)+1 ≤ 36*(P.blocks k : ℝ) := by exact_mod_cast big
    apply P.relax t k _ upper
    apply le_of_mul_le_mul_right _ p
    linarith

/-- The higher response is an actual saving with the sign of the full
bill. Even the vacuum (d=0) has a positive integer contrast at this step. -/
theorem saving (r gamma q bill : ℝ) (k : ℕ) (pos : 0 < gamma) (mult : 1 ≤ q)
    (signal : 6/(steps k : ℝ)^4 ≤ r)
    (payment : bill = -gamma * (16*q*(steps k : ℝ)^84*r)) :
    bill ≤ -gamma * (96*(steps k : ℝ)^80) ∧ bill < 0 := by
  have p : (0:ℝ) < steps k := by linarith [steps_ge k]
  have bound : 96*(steps k : ℝ)^80 ≤ 16*q*(steps k : ℝ)^84*r := by
    calc
      _ = 16*1*(steps k : ℝ)^84*(6/(steps k : ℝ)^4) := by field_simp; ring
      _ ≤ _ := by gcongr
  have h := mul_le_mul_of_nonpos_left bound (neg_nonpos.mpr pos.le)
  rw [payment]
  exact ⟨h, h.trans_lt (mul_neg_of_neg_of_pos (neg_neg_of_pos pos) (by positivity))⟩

end
end D0.Response
