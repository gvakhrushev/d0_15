import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic

/- Audit of the 5% diagnostic in vp_pdg_strict_passport.py, independent of observed masses.
   Only kappa = 1 is used, and only integer exponents between −16 and 16.
   This is an exact-real statement about the decision rule. -/
open scoped goldenRatio
namespace D0Audit.PDG
noncomputable section

def val (n k : ℤ) : ℝ := (2:ℝ)^n * φ^k
def c : ℝ := 103/100

private theorem bounds : 1618/1000 < φ ∧ φ < 16181/10000 := by
  have h1 := Real.one_lt_goldenRatio
  have h2 := Real.goldenRatio_sq
  constructor
  · by_contra! h
    nlinarith [mul_nonneg (show 0 ≤ 1618/1000 - φ by linarith) (show 0 ≤ φ + 618/1000 by linarith)]
  · by_contra! h
    nlinarith [mul_nonneg (show 0 ≤ φ - 16181/10000 by linarith) (show 0 ≤ φ + 6181/10000 by linarith)]

private theorem easy (n k : ℤ) (h : 1/4 < val n k) (hk : k ≤ 12) : -14 ≤ n := by
  by_contra! hn
  have h₂ := zpow_le_zpow_right₀ (show (1:ℝ) ≤ 2 by norm_num) (show n ≤ -15 by omega)
  have hφ := (zpow_le_zpow_right₀ Real.one_lt_goldenRatio.le hk).trans
    (zpow_le_zpow_left₀ (by decide : (0:ℤ) ≤ 12) Real.goldenRatio_pos.le bounds.2.le)
  have z := h.trans_le (mul_le_mul h₂ hφ (zpow_nonneg Real.goldenRatio_pos.le _) (by positivity))
  norm_num at z

private theorem high (n k : ℤ) (h : val n k ≤ 200000) (hk : 13 ≤ k) : n ≤ 9 := by
  by_contra! hn
  have h₂ := zpow_le_zpow_right₀ (show (1:ℝ) ≤ 2 by norm_num) (show 10 ≤ n by omega)
  have hφ := (zpow_le_zpow_left₀ (by decide : (0:ℤ) ≤ 13) (by norm_num) bounds.1.le).trans
    (zpow_le_zpow_right₀ Real.one_lt_goldenRatio.le hk)
  have z := (mul_le_mul h₂ hφ (by positivity) (by positivity)).trans h
  norm_num at z

private theorem step_small : 1 < val (-2) 3 ∧ val (-2) 3 < c^2 := by
  have lo := zpow_le_zpow_left₀ (by decide : (0:ℤ) ≤ 3) (by norm_num) bounds.1.le
  have hi := zpow_le_zpow_left₀ (by decide : (0:ℤ) ≤ 3) Real.goldenRatio_pos.le bounds.2.le
  norm_num [val, c] at lo hi ⊢
  constructor <;> linarith

private theorem step_large : 1 < val 7 (-10) ∧ val 7 (-10) < c^2 := by
  have lo := pow_le_pow_left₀ (by norm_num) bounds.1.le 10
  have hi := pow_le_pow_left₀ Real.goldenRatio_pos.le bounds.2.le 10
  have hp := Real.goldenRatio_pos
  norm_num [val, c] at lo hi ⊢
  have ok : (1:ℝ) < 128 / φ^10 ∧ 128 / φ^10 < 10609/10000 := by
    have h10 := pow_pos hp 10
    constructor
    · apply (lt_div_iff₀ h10).mpr
      rw [one_mul]
      exact lt_of_le_of_lt hi (by norm_num)
    · apply (div_lt_iff₀ h10).mpr
      exact lt_of_lt_of_le (by norm_num) (mul_le_mul_of_nonneg_left lo (by norm_num : (0 : ℝ) ≤ 10609 / 10000))
  simpa [div_eq_mul_inv] using ok

private theorem val_mul (a b n k : ℤ) : val (n+a) (k+b) = val n k * val a b := by
  unfold val
  rw [zpow_add₀ (by norm_num : (2:ℝ) ≠ 0), zpow_add₀ Real.goldenRatio_pos.ne']
  ring

private theorem base : 1/4 < val (-4) 3 ∧ val (-4) 3 ≤ 1/2 := by
  have h := step_small
  norm_num [val,c] at h ⊢
  constructor <;> linarith

def box : Finset (ℤ × ℤ) := Finset.Icc (-16) 16 ×ˢ Finset.Icc 3 15

private theorem member (n k : ℤ) :
    (n,k) ∈ box ↔ (-16 ≤ n ∧ n ≤ 16) ∧ (3 ≤ k ∧ k ≤ 15) := by
  simp [box]

private theorem next (n k : ℤ) (hn : (n,k) ∈ box)
    (hlo : 1/4 < val n k) (hhi : val n k ≤ 200000) :
    ∃ i j, (i,j) ∈ box ∧ val n k < val i j ∧ val i j < val n k * c^2 := by
  have pos : 0 < val n k := by linarith
  have hb := (member n k).mp hn
  by_cases h : k ≤ 12
  · have := easy n k hlo h
    refine ⟨n+(-2),k+3, (member _ _).mpr (by omega), ?_⟩
    rw [val_mul]
    exact ⟨by simpa only [mul_one] using mul_lt_mul_of_pos_left step_small.1 pos,
           mul_lt_mul_of_pos_left step_small.2 pos⟩
  · have := high n k hhi (by omega)
    refine ⟨n+7,k+(-10), (member _ _).mpr (by omega), ?_⟩
    rw [val_mul]
    exact ⟨by simpa only [mul_one] using mul_lt_mul_of_pos_left step_large.1 pos,
           mul_lt_mul_of_pos_left step_large.2 pos⟩

theorem cover {m : ℝ} (hm : 1/2 ≤ m) (ht : m ≤ 200000) :
    ∃ n k, (n,k) ∈ box ∧ val n k < c*m ∧ m < c*val n k := by
  let s := box.filter (fun p => val p.1 p.2 ≤ m)
  have hb : ((-4:ℤ),(3:ℤ)) ∈ s :=
    Finset.mem_filter.mpr ⟨(member _ _).mpr (by decide),base.2.trans hm⟩
  obtain ⟨⟨n,k⟩,hmem,hmax⟩ := s.exists_max_image (fun p => val p.1 p.2) ⟨_,hb⟩
  obtain ⟨hin,hle⟩ := Finset.mem_filter.mp hmem
  change val n k ≤ m at hle
  have hlow : 1/4 < val n k := base.1.trans_le (hmax _ hb)
  obtain ⟨i,j,hij,hgt,hclose⟩ := next n k hin hlow (hle.trans ht)
  have above : m < val i j := by
    by_contra! h
    exact (not_le.mpr hgt) (hmax _ (Finset.mem_filter.mpr ⟨hij,h⟩))
  by_cases h : m < c * val n k
  · exact ⟨n,k,hin,by unfold c; linarith,h⟩
  · exact ⟨i,j,hij,by unfold c at *; linarith, by unfold c; linarith⟩

theorem nearest {m y : ℝ} (hm : 1/2 ≤ m) (ht : m ≤ 200000) (hy : 0 < y)
    (h : ∀ n k, (n,k) ∈ box →
        |Real.log y - Real.log m| ≤ |Real.log (val n k) - Real.log m|) :
    |y - m| / m < 3/100 := by
  have pos : 0 < m := by linarith
  have hc : 0 < c := by norm_num [c]
  obtain ⟨n,k,hin,hu,hl⟩ := cover hm ht
  have hv : 0 < val n k :=
    mul_pos (zpow_pos (by norm_num : (0:ℝ) < 2) _) (zpow_pos Real.goldenRatio_pos _)
  have u := Real.log_lt_log hv hu
  have l := Real.log_lt_log pos hl
  rw [Real.log_mul hc.ne' pos.ne'] at u
  rw [Real.log_mul hc.ne' hv.ne'] at l
  have hlog : |Real.log y - Real.log m| < Real.log c :=
    lt_of_le_of_lt (h n k hin) (abs_lt.mpr ⟨by linarith, by linarith⟩)
  obtain ⟨a,b⟩ := abs_lt.mp hlog
  have top : y < c * m := by
    apply (Real.log_lt_log_iff hy (mul_pos hc pos)).mp
    rw [Real.log_mul hc.ne' pos.ne']
    linarith
  have bottom : m < c * y := by
    apply (Real.log_lt_log_iff pos (mul_pos hc hy)).mp
    rw [Real.log_mul hc.ne' hy.ne']
    linarith
  unfold c at top bottom
  exact (div_lt_iff₀ pos).mpr (abs_lt.mpr ⟨by linarith,by linarith⟩)

#print axioms cover
#print axioms nearest
end
end D0Audit.PDG
