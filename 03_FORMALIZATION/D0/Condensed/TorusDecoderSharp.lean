import D0.Condensed.TorusDecoderDescent

/-!
# Sharpness for the displayed colouring

The right endpoint of rank 0 and the left endpoint of rank 2 have a
common tag. The stable direction can be chosen to make their planar
difference diagonal. The argument does not optimize over other tags.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {h : ℕ}

theorem raw_exists (s : History) {q : ℝ} (hq : 0 ≤ q) (le : q ≤ r) :
    ∃ w, raw w = s ∧ negCoord w = q := by
  have hq' : leftQ ((code s).val 0) ≤ q := by
    unfold leftQ
    split <;> linarith [sq_nonneg r]
  obtain ⟨w,hw,e⟩ := realize_past (code s) q ⟨hq',le⟩
  exact ⟨w,by rw [raw, hw, parse_code],e⟩

theorem tag_zero (hh : 5 ≤ h) {w : Word} (p : posCoord w < L)
    (k : idx (block h w) % 2 = 0) : (tag (block h w)).val = 0 := by
  have e : rank5 (block h w) < 4 := by
    rw [rank5_block hh, ← markers.1]
    exact lt_of_not_ge (fun ge => p.not_ge ((compare_marker w splitL L markers.2.2.1).2 ge))
  rw [large_tag hh, group, if_pos e, k]

theorem diagonal {w v : Word} {t : ℝ} (ht : 0 ≤ t)
    (hp : posCoord v - posCoord w = (r+1)*t)
    (hq : negCoord v - negCoord w = (φ-1)*t) : Near t (torusCode v) (torusCode w) := by
  rw [inv_p v, inv_p w] at hp
  rw [inv_q v, inv_q w] at hq
  have hx : (codePoint v).1 - (codePoint w).1 = t := by
    apply mul_left_cancel₀ (show r + φ ≠ 0 by rw [← root_sum]; exact sqrt5_ne_zero)
    linear_combination hp + hq
  have hy : (codePoint v).2 - (codePoint w).2 = t := by linear_combination hp - r*hx
  exact (near_mk _ (codePoint v) (codePoint w)).mpr
    ⟨0,0,by rw [hx, Int.cast_zero, sub_zero, abs_of_nonneg ht],
      by rw [hy, Int.cast_zero, sub_zero, abs_of_nonneg ht]⟩

theorem sharp_pair (hh : 5 ≤ h) :
    ∃ w v, idx (block h w) = 0 ∧ idx (block h v) = 2 ∧
      tag (block h w) = tag (block h v) ∧ Near (r^(h+1)) (torusCode w) (torusCode v) := by
  obtain ⟨w,hw,hqw⟩ := raw_exists (padA h allB) le_rfl r_pos.le
  obtain ⟨v,hv,hqv⟩ := raw_exists (padA (h-2) splitR) (pow_pos r_pos (h+2)).le
    (by simpa only [pow_one] using
      pow_le_pow_of_le_one r_pos.le r_lt.le (show 1 ≤ h+2 by omega))
  have iw : idx (block h w) = 0 := by
    rw [idx_block, hw]
    simpa only [zero_add, index_zero] using index_padA h 0 allB
  have iv : idx (block h v) = 2 := by
    rw [idx_block, hv]
    have e := index_padA (h-2) 2 splitR
    rw [show 2+(h-2) = h by omega, splitR, index_B, index_allA] at e
    rw [splitR, e]
    decide
  have pw : posCoord w = r^(h-1) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw, hw, z_padA, z_allB, mul_one, ← pow_succ', Nat.sub_add_cancel (by omega)]
  have pv : posCoord v = r^(h-2) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw, hv, z_padA, splitR, z_B, z_allA]
    ring
  have pvw : posCoord v - posCoord w = r^h := by
    rw [pv, pw, show h-1 = h-2+1 by omega, pow_succ]
    conv => rhs; rw [show h = h-2+2 by omega, pow_add]
    linear_combination -(r^(h-2)) * r_law
  have vl : posCoord v < L := by
    rw [pv]
    have e := pow_le_pow_of_le_one r_pos.le r_lt.le (show 3 ≤ h-2 by omega)
    unfold L
    linarith [r2,r3,r4,r_bounds]
  have wl : posCoord w < L := by linarith [pow_pos r_pos h]
  refine ⟨w,v,iw,iv,Fin.ext ((tag_zero hh wl (by rw [iw])).trans
    (tag_zero hh vl (by rw [iv])).symm), ?_⟩
  apply Near.symm
  apply diagonal (pow_pos r_pos _).le
  · rw [pvw, show r+1 = φ by linarith [r_phi], scale_p]
  · rw [hqv, hqw, sub_zero, ← r_phi]
    exact pow_succ' _ _

theorem sharp_for_tag (hh : 5 ≤ h) {ε : ℝ} (he : 0 ≤ ε) :
    (∃ d, Reads (tag (h := h)) (Error ε) d) ↔ 2*ε < r^(h+1) := by
  constructor
  · intro ok
    obtain ⟨w,v,iw,iv,eq,near⟩ := sharp_pair hh
    by_contra! ge
    have hb := (robust_iff ε).mp ok w v eq (near.mono ge)
    rw [hb, iv] at iw
    contradiction
  · exact fun lt => ⟨decoder h,decode_noisy hh he lt⟩

end

end D0.Condensed.TorusDecoder
