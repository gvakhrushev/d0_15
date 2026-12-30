import D0.Condensed.TorusDecoderPacking

/-!
# Explicit constants in the precision bound

The lower estimate on the number of blocks suffices for the converse.
There is no need to assume that the six-colour construction minimizes
the error among all possible rules.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {h K : ℕ}

theorem fib_lower (h : ℕ) : φ^h ≤ (count h : ℝ) := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    match h with
    | 0 => simp
    | 1 =>
      rw [pow_one,show count 1 = 2 by decide]
      norm_num
      linarith [r_phi, r_lt]
    | n+2 =>
      rw [count_succ (n+1),Nat.succ_sub_one,Nat.cast_add]
      have hs : φ^(n+2) = φ^(n+1)+φ^n := by
        rw [pow_add,Real.goldenRatio_sq,pow_succ]
        ring
      rw [hs]
      exact add_le_add (ih _ (by omega)) (ih _ (by omega))

theorem scale_bound {b : V h → Fin K} {ε : ℝ} (he : 0 ≤ ε)
    (ok : ∃ d, Reads b (Error ε) d) (hk : 0 < K) (hc : K < count h) :
    ε < (φ^2*K/Real.sqrt 5)*r^h := by
  have ho : 1 < occupancy h K := by
    by_contra! le
    exact hc.not_ge (by simpa using (occupancy_le hk).mp le)
  let n := occupancy h K - 1
  have hn : 0 < n := by dsimp [n]; omega
  have hk' : (0 : ℝ) < K := by exact_mod_cast hk
  have hn' : (0 : ℝ) < n := by exact_mod_cast hn
  have root : 0 < Real.sqrt 5 := by positivity
  have cover : count h ≤ K*(2*n) :=
    ((occupancy_le hk).mp (le_refl (occupancy h K))).trans
      (Nat.mul_le_mul_left _ (by dsimp [n]; omega))
  have le : φ^h ≤ (K : ℝ)*(2*n) := (fib_lower h).trans (by exact_mod_cast cover)
  have cap : 2*ε < φ^2 / (Real.sqrt 5 * (n : ℝ)) := precision_cap ok hk ho
  rw [lt_div_iff₀ (mul_pos root hn')] at cap
  rw [show r^h = (φ^h)⁻¹ from inv_pow _ _, ← div_eq_mul_inv,
    lt_div_iff₀ (pow_pos Real.goldenRatio_pos _), lt_div_iff₀ root]
  calc
    ε * φ^h * Real.sqrt 5 ≤ ε * (K * (2*(n : ℝ))) * Real.sqrt 5 :=
      mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left le he) root.le
    _ = 2*ε * (Real.sqrt 5 * (n : ℝ)) * K := by ring
    _ < φ^2 * K := mul_lt_mul_of_pos_right cap hk'

theorem six_scale (hh : 5 ≤ h) :
    (∃ d, Reads (tag (h := h)) (Error ((r/4)*r^h)) d) ∧
    ∀ ε : ℝ, 0 ≤ ε → ∀ b : V h → Fin 6, (∃ d, Reads b (Error ε) d) →
      ε < (φ^2*6/Real.sqrt 5)*r^h := by
  constructor
  · have hp := pow_pos r_pos (h+1)
    have e : (r/4)*r^h = r^(h+1)/4 := by rw [pow_succ]; ring
    rw [e]
    exact ⟨decoder h,decode_noisy hh (by positivity) (by linarith)⟩
  · intro ε he b ok
    have hc : 6 < count h :=
      (show 6 < count 5 by decide).trans_le (Nat.fib_mono (Nat.add_le_add_right hh 2))
    simpa only [Nat.cast_ofNat] using scale_bound he ok (by decide) hc

end

end D0.Condensed.TorusDecoder
