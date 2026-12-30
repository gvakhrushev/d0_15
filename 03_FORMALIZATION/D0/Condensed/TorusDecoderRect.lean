import D0.Condensed.TorusDecoderFuture

/-!
# Joint cylinder images including the seam

The geometric upper and lower sums bound the alternating series without any
assumptions on a probability measure. For the converse we keep the chosen
future and splice an independently obtained admissible past at (-1,0).
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

theorem abs_geom :
    HasSum (fun n : ℕ => r ^ (n+1)) φ := by
  have e : r * (1-r)⁻¹ = φ := by
    rw [← div_eq_mul_inv, div_eq_iff (sub_pos.mpr r_lt).ne']
    linarith [r_phi, r_mul_phi]
  simpa only [pow_succ', e] using (hasSum_geometric_of_lt_one r_pos.le r_lt).mul_left r

theorem signed_geom :
    HasSum (fun n : ℕ => (-r) ^ (n+1)) (-(r^2)) := by
  have h : ‖-r‖ < 1 := by rw [norm_neg, Real.norm_eq_abs, abs_of_pos r_pos]; exact r_lt
  have e : -r * (1- -r)⁻¹ = -(r^2) := by
    rw [← div_eq_mul_inv, div_eq_iff (by linarith [r_pos] : 1- -r ≠ 0)]
    linear_combination r * r_law
  simpa only [pow_succ', e] using (hasSum_geometric_of_norm_lt_one h).mul_left (-r)

/-- For each alternating term t and bit b, 2bt lies between t-|t| and t+|t|. -/
theorem q_bounds (w : Word) : -1 ≤ negCoord w ∧ negCoord w ≤ r := by
  have hq := (summable_negTerm w).hasSum.mul_left (2 : ℝ)
  have bound (n : ℕ) :
      (-r)^(n+1) - r^(n+1) ≤ 2 * (bit w (-(n+1 : ℤ)) * (-r)^(n+1)) ∧
      2 * (bit w (-(n+1 : ℤ)) * (-r)^(n+1)) ≤ (-r)^(n+1) + r^(n+1) := by
    have ha : |(-r)^(n+1)| = r^(n+1) := by rw [abs_pow, abs_neg, abs_of_pos r_pos]
    have ht := abs_le.mp ha.le
    unfold bit
    split <;> constructor <;> linarith
  have low := hasSum_le (fun n => (bound n).1) (signed_geom.sub abs_geom) hq
  have high := hasSum_le (fun n => (bound n).2) hq (signed_geom.add abs_geom)
  change -(r^2) - φ ≤ 2 * negCoord w at low
  change 2 * negCoord w ≤ -(r^2) + φ at high
  constructor <;> linarith [r_phi, r_law]

theorem prev_zero (w : Word) (hw : w.val 0 = true) : w.val (-1) = false := by
  cases e : w.val (-1) with
  | false => rfl
  | true =>
    have hz : w.val 0 = false := by simpa using w.property (-1) e
    exact (Bool.false_ne_true (hz.symm.trans hw)).elim

def leftQ (a : Bool) : ℝ := if a then -(r^2) else -1

theorem q_mem (w : Word) : negCoord w ∈ Set.Icc (leftQ (w.val 0)) r := by
  refine ⟨?_, (q_bounds w).2⟩
  unfold leftQ
  split
  · next hw =>
    have hb : bit (shiftInv w) 0 = 0 := by simp [bit, shiftInv, prev_zero w hw]
    have eq := negCoord_shift (shiftInv w)
    rw [shift_shiftInv, hb, mul_zero, zero_add] at eq
    rw [eq]
    nlinarith [mul_le_mul_of_nonneg_left (q_bounds (shiftInv w)).2 r_pos.le]
  · exact (q_bounds w).1

def past (w : Word) (n : ℕ) : Bool := w.val (-(n+1 : ℤ))

theorem past_admissible (w : Word) : IsGoldenWord (past w) := by
  intro n hn
  cases e : past w (n+1) with
  | false => rfl
  | true =>
    have hc := w.property _ e
    change w.val (-((n+1 : ℕ) + 1 : ℤ) + 1) = false at hc
    rw [show -((n+1 : ℕ) + 1 : ℤ) + 1 = -(n+1 : ℤ) by omega] at hc
    exact (Bool.false_ne_true (hc.symm.trans hn)).elim

def splice (u : GoldenSFT) (w : Word) (ok : past w 0 = true → u.val 0 = false) : Word :=
  mkTwoSided u.val (past w) u.property (past_admissible w) ok

theorem splice_future (u : GoldenSFT) (w : Word) (ok) : future (splice u w ok) = u := by
  apply Subtype.ext
  funext i
  simp [splice, future, mkTwoSided]

theorem splice_q (u : GoldenSFT) (w : Word) (ok) : negCoord (splice u w ok) = negCoord w := by
  unfold negCoord
  refine tsum_congr fun n => ?_
  have hn : ¬ (0 : ℤ) ≤ -(↑n+1) := by omega
  have he : (-(-(↑n+1) : ℤ)-1).toNat = n := by omega
  simp only [bit, splice, mkTwoSided, hn, if_false, he, past]

/-- A genuine zero past, used also in the packing obstruction. -/
def zeroPast (u : GoldenSFT) : Word :=
  mkTwoSided u.val (fun _ => false) u.property (fun _ _ => rfl) (by simp)

@[simp] theorem zeroPast_future (u : GoldenSFT) : future (zeroPast u) = u := by
  apply Subtype.ext
  funext i
  simp [zeroPast, future, mkTwoSided]

@[simp] theorem zeroPast_q (u : GoldenSFT) : negCoord (zeroPast u) = 0 := by
  unfold negCoord
  calc
    _ = ∑' _ : ℕ, (0 : ℝ) := by
      refine tsum_congr fun n => ?_
      have hn : ¬ (0 : ℤ) ≤ -(↑n+1) := by omega
      simp only [bit, zeroPast, mkTwoSided, hn, if_false, Bool.false_eq_true, zero_mul]
    _ = 0 := tsum_zero

theorem realize_past (u : GoldenSFT) (q : ℝ) (hq : q ∈ Set.Icc (leftQ (u.val 0)) r) :
    ∃ w : Word, future w = u ∧ negCoord w = q := by
  have hs : ∃ w : Word, (past w 0 = true → u.val 0 = false) ∧ negCoord w = q := by
    cases e : u.val 0 with
    | false =>
      rw [e] at hq
      obtain ⟨w, -, hw⟩ := exists_word_of_rect0 (le_refl 0) zero_le_one hq.1 hq.2
      exact ⟨w, fun _ => rfl, hw⟩
    | true =>
      rw [e] at hq
      have lt : 1 < φ := by linarith [r_pos, r_phi]
      obtain ⟨w, hp, hw⟩ := exists_word_of_rect1 lt.le le_rfl hq.1 hq.2
      have one : w.val 0 = true := by
        cases hb : w.val 0 with
        | true => rfl
        | false => exact (lt.not_ge (hp ▸ p_le_one w hb)).elim
      refine ⟨w, ?_, hw⟩
      intro hb
      have he : w.val (-1) = true := by simpa [past] using hb
      exact (Bool.false_ne_true ((prev_zero w one).symm.trans he)).elim
  obtain ⟨w, ok, hw⟩ := hs
  exact ⟨splice u w ok, splice_future u w ok, (splice_q u w ok).trans hw⟩

variable {h : ℕ}

def Box (v : V h) (p q : ℝ) : Prop :=
  p ∈ Set.Icc (leftP v) (rightP v) ∧ q ∈ Set.Icc (leftQ (firstBit v)) r

theorem box_mem (hh : 0 < h) (w : Word) : Box (block h w) (posCoord w) (negCoord w) :=
  ⟨p_mem hh w, by rw [first_block hh]; exact q_mem w⟩

/-- Exact cylinder image on the *original* two-sided word space. -/
theorem rect_iff (hh : 0 < h) (v : V h) (p q : ℝ) :
    (∃ w, block h w = v ∧ posCoord w = p ∧ negCoord w = q) ↔ Box v p q := by
  constructor
  · rintro ⟨w, rfl, rfl, rfl⟩
    exact box_mem hh _
  · rintro ⟨hp,hq⟩
    obtain ⟨s, rfl, hs⟩ := (p_range hh v p).mpr hp
    have hf : firstBit (takeBits h (code s)) = (code s).val 0 := by
      simp [firstBit, extend, hh, takeBits]
    rw [hf] at hq
    obtain ⟨w, he, hw⟩ := realize_past (code s) q hq
    refine ⟨w, by rw [block, he], ?_, hw⟩
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw, raw, he, parse_code, hs]

end

end D0.Condensed.TorusDecoder
