import D0.Condensed.TorusDecoderRect
import D0.Condensed.TorusDecoderNear

/-!
# Integer shifts at exact and noisy readings

The list of translations is proved with slack in both coordinates. A
single exclusion lemma handles the two short repeated colours as well as
the three groups used at arbitrary larger horizons.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

theorem r_bounds : 3/5 < r ∧ r < 5/8 := by
  constructor
  · by_contra! h
    nlinarith [r_law, r_pos]
  · by_contra! h
    nlinarith [r_law]

theorem r2 : r^2 = 1-r := by linarith [r_law]
theorem r3 : r^3 = 2*r-1 := by rw [pow_succ, r2]; nlinarith [r_law]
theorem r4 : r^4 = 2-3*r := by rw [pow_succ, r3]; nlinarith [r_law]
theorem r5 : r^5 = 5*r-3 := by rw [pow_succ, r4]; nlinarith [r_law]

def Shift (u v : ℝ) : Prop :=
  (u = 0 ∧ v = 0) ∨ (u = 1 ∧ v = -1) ∨ (u = -1 ∧ v = 1) ∨
  (u = r ∧ v = φ) ∨ (u = -r ∧ v = -φ) ∨
  (u = φ ∧ v = r) ∨ (u = -φ ∧ v = -r)

/-- No extra shifts enter in the enlarged box. -/
theorem shifts (m n : ℤ) (hp : |r*m+n| ≤ φ+r^5) (hq : |φ*m-n| ≤ φ+r^4) :
    Shift (r*m+n) (φ*m-n) := by
  rw [abs_le, r5] at hp
  rw [abs_le, r4] at hq
  have hr := r_bounds
  have he := r_phi
  have hl : (-2 : ℤ) < m := by
    by_contra! e
    have t : (m : ℝ) ≤ -2 := by exact_mod_cast e
    linarith [mul_le_mul_of_nonneg_left t r_pos.le, mul_le_mul_of_nonneg_left t
      Real.goldenRatio_pos.le]
  have hu : m < 2 := by
    by_contra! e
    have t : (2 : ℝ) ≤ m := by exact_mod_cast e
    linarith [mul_le_mul_of_nonneg_left t r_pos.le, mul_le_mul_of_nonneg_left t
      Real.goldenRatio_pos.le]
  have limits : -2 < n ∧ n < 2 := by
    constructor
    · by_contra! e
      have t : (n : ℝ) ≤ -2 := by exact_mod_cast e
      interval_cases m <;> push_cast at hp hq <;> linarith
    · by_contra! e
      have t : (2 : ℝ) ≤ n := by exact_mod_cast e
      interval_cases m <;> push_cast at hp hq <;> linarith
  obtain ⟨l,u⟩ := limits
  interval_cases m <;> interval_cases n
  · right; right; right; right; right; right; constructor <;> push_cast <;> linarith
  · right; right; right; right; left; norm_num
  · exfalso; push_cast at hq; linarith
  · right; right; left; norm_num
  · left; norm_num
  · right; left; norm_num
  · exfalso; push_cast at hq; linarith
  · right; right; right; left; norm_num
  · right; right; right; right; right; left; constructor <;> push_cast <;> linarith

theorem differences (w v : Word) :
    |posCoord w - posCoord v| ≤ φ ∧ |negCoord w - negCoord v| ≤ φ := by
  have e := r_phi
  constructor
  · rw [abs_le]
    constructor <;> linarith [p_bounds w, p_bounds v]
  · rw [abs_le]
    constructor <;> linarith [q_bounds w, q_bounds v]

theorem exact_shifts {w v : Word} (e : torusCode w = torusCode v) :
    Shift (posCoord w - posCoord v) (negCoord w - negCoord v) := by
  obtain ⟨m,n,hp,hq⟩ := (lattice_iff _ _).mp e
  obtain ⟨a,b⟩ := differences w v
  rw [hp] at a ⊢
  rw [hq] at b ⊢
  exact shifts m n (a.trans (le_add_of_nonneg_right (pow_pos r_pos _).le))
    (b.trans (le_add_of_nonneg_right (pow_pos r_pos _).le))

theorem enclosing {x u ε : ℝ} (hx : |x| ≤ φ) (hd : |x-u| ≤ ε) : |u| ≤ φ+ε := by
  rw [abs_le] at hx hd ⊢
  constructor <;> linarith

theorem noisy_shifts {w v : Word} {δ : ℝ} (e : Near δ (torusCode w) (torusCode v))
    (hp : φ*δ ≤ r^5) (hq : (φ+1)*δ ≤ r^4) :
    ∃ u t, Shift u t ∧ |posCoord w - posCoord v - u| ≤ φ*δ ∧
      |negCoord w - negCoord v - t| ≤ (φ+1)*δ := by
  obtain ⟨m,n,a,b⟩ := inv_error e
  obtain ⟨p,q⟩ := differences w v
  exact ⟨_,_,shifts m n (enclosing p (a.trans hp)) (enclosing q (b.trans hq)), a,b⟩

def Inside (p q : ℝ) : Prop := |p| ≤ r-r^5 ∨ (|p| ≤ r ∧ |q| ≤ 1)

theorem inside_symm {p q : ℝ} (h : Inside p q) : Inside (-p) (-q) := by
  simpa only [Inside, abs_neg] using h

theorem inside_excludes {p q u t : ℝ} (h : Inside p q) (s : Shift u t)
    (hp : |p-u| < r^5) (hq : |q-t| ≤ r^4) : u = 0 := by
  have le : |p| ≤ r := h.elim (fun x => x.trans (sub_le_self _ (pow_pos r_pos _).le)) And.left
  have hr := r_bounds
  have he := r_phi
  rw [abs_le] at le
  rw [abs_lt, r5] at hp
  rw [abs_le, r4] at hq
  rcases s with ⟨rfl,-⟩ | ⟨rfl,-⟩ | ⟨rfl,-⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,-⟩ | ⟨rfl,-⟩
  · rfl
  · exfalso; linarith
  · exfalso; linarith
  · rcases h with h | ⟨-,h⟩
    · rw [abs_le, r5] at h; exfalso; linarith
    · rw [abs_le] at h; exfalso; linarith
  · rcases h with h | ⟨-,h⟩
    · rw [abs_le, r5] at h; exfalso; linarith
    · rw [abs_le] at h; exfalso; linarith
  · exfalso; linarith
  · exfalso; linarith

theorem separate {w v : Word} {δ t : ℝ}
    (inside : Inside (posCoord w - posCoord v) (negCoord w - negCoord v))
    (gap : t ≤ |posCoord w - posCoord v|) (small : t ≤ r^5)
    (hp : φ*δ < t) (hq : (φ+1)*δ ≤ r^4) :
    ¬ Near δ (torusCode w) (torusCode v) := by
  intro e
  obtain ⟨u,y,s,a,b⟩ := noisy_shifts e (hp.le.trans small) hq
  have hu := inside_excludes inside s ((a.trans_lt hp).trans_le small) (b.trans hq)
  rw [hu, sub_zero] at a
  exact gap.not_gt (a.trans_lt hp)

end

end D0.Condensed.TorusDecoder
