import D0.Condensed.TorusDecoderLattice

/-!
# Three groups and rank parity

Only the first five symbols determine the group. The rank is computed on
the entire block. Separation for the zero shift uses the existing proof
of a full intermediate cylinder, including the case of a pending zero.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

variable {h : ℕ}

theorem index_zero (s : History) : index 0 s = 0 := by simp [index, rank]

theorem index_allA (h : ℕ) : index h allA = 0 := by
  induction h with
  | zero => exact index_zero _
  | succ n ih =>
    have ha : put true allA = allA := by funext i; cases i <;> rfl
    exact (congrArg (index (n+1)) ha.symm).trans ((index_A n allA).trans ih)

def rank5 (v : V h) := idx (takeBits 5 (extend v))

theorem rank5_block (hh : 5 ≤ h) (w : Word) :
    rank5 (block h w) = index 5 (raw w) := by
  rw [rank5, idx_take, raw]
  apply (index_eq_iff _ _ _).mpr
  exact coarsen hh ((cut_iff _ _).mpr (take_extend _))

/-- 00101 with zero extension and 10000 with zero extension, in raw letters. -/
def splitL : History := put true (put true (put false (put false allA)))
def splitR : History := put false allA

noncomputable def L : ℝ := r^2 + r^4

theorem markers :
    index 5 splitL = 4 ∧ index 5 splitR = 8 ∧
    lo (cut 5 splitL) = r*L ∧ lo (cut 5 splitR) = r*1 := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · unfold splitL
    rw [index_A, index_A, index_B, index_B, index_allA]
    decide
  · unfold splitR
    rw [index_B, index_allA]
    decide
  · unfold splitL lo L
    rw [cut_put, show 4+1-cost true = 4 by decide,
        cut_put, show 3+1-cost true = 3 by decide,
        cut_put, show 2+1-cost false = 1 by decide,
        cut_put, show 0+1-cost false = 0 by decide, cut_zero]
    simp only [prepend, z_A, z_B, z_allA]
    ring
  · unfold splitR lo
    rw [cut_put, show 4+1-cost false = 3 by decide]
    have e : z (prepend (cut 3 allA) allA) = 0 :=
      le_antisymm ((z_mem 3 allA).1.trans_eq z_allA) (z_nonneg _)
    rw [prepend, z_B, e]; ring

theorem rank5_high (w : Word) : 8 ≤ index 5 (raw w) ↔ w.val 0 = true := by
  have he : tape (raw w) 0 = w.val 0 := by rw [raw, tape_parse]; rfl
  rw [← he]
  obtain ⟨a,s,e⟩ := split_history (raw w)
  rw [e]
  cases a with
  | false =>
    rw [index_B, tape_B, put_zero, show count 4 = 8 by decide]
    simp
  | true =>
    rw [index_A, tape_A, put_zero]
    have hl := index_lt 4 s
    rw [show count 4 = 8 by decide] at hl
    simp [hl.not_ge]

theorem compare_marker (w : Word) (s : History) (p : ℝ) (hs : lo (cut 5 s) = r*p) :
    (index 5 (raw w) < index 5 s → posCoord w ≤ p) ∧
    (index 5 s ≤ index 5 (raw w) → p ≤ posCoord w) := by
  constructor
  · intro lt
    apply (mul_le_mul_iff_right₀ r_pos).mp
    rw [← hs, ← p_raw]
    exact (z_mem _ _).2.trans (ordered lt)
  · intro le
    apply (mul_le_mul_iff_right₀ r_pos).mp
    rw [← hs, ← p_raw]
    exact ordered_left le

def group (v : V h) : ℕ := if rank5 v < 4 then 0 else if rank5 v < 8 then 1 else 2

theorem group_bounds (hh : 5 ≤ h) (w : Word) :
    (group (block h w) = 0 → posCoord w ∈ Set.Icc 0 L) ∧
    (group (block h w) = 1 → posCoord w ∈ Set.Icc L 1) ∧
    (group (block h w) = 2 → posCoord w ∈ Set.Icc 1 φ ∧
      negCoord w ∈ Set.Icc (-(r^2)) r) := by
  obtain ⟨hl,hr,pl,pr⟩ := markers
  obtain ⟨a,b⟩ := compare_marker w splitL L pl
  obtain ⟨c,d⟩ := compare_marker w splitR 1 pr
  rw [hl] at a b
  rw [hr] at c d
  simp only [group, rank5_block hh]
  refine ⟨fun g => ⟨(p_bounds w).1,a (by split_ifs at g; omega)⟩,
    fun g => ⟨b (by split_ifs at g <;> omega), c (by split_ifs at g <;> omega)⟩, ?_⟩
  intro g
  have high : 8 ≤ index 5 (raw w) := by split_ifs at g <;> omega
  have hq := q_mem w
  rw [(rank5_high w).mp high] at hq
  exact ⟨⟨d high,(p_bounds w).2⟩, hq⟩

theorem delta_bound {a b x y t : ℝ} (hx : x ∈ Set.Icc a b) (hy : y ∈ Set.Icc a b)
    (le : b-a ≤ t) : |x-y| ≤ t := by
  rw [abs_le]
  constructor <;> linarith [hx.1, hx.2, hy.1, hy.2]

theorem same_group (hh : 5 ≤ h) {w v : Word} (e : group (block h w) = group (block h v)) :
    Inside (posCoord w - posCoord v) (negCoord w - negCoord v) := by
  obtain ⟨a,b,c⟩ := group_bounds hh w
  obtain ⟨a',b',c'⟩ := group_bounds hh v
  rw [← e] at a' b' c'
  have hr := r_bounds
  have cases : group (block h w) = 0 ∨ group (block h w) = 1 ∨ group (block h w) = 2 := by
    unfold group; split_ifs <;> simp
  rcases cases with g | g | g
  · left
    exact delta_bound (a g) (a' g) (by unfold L; linarith [r2,r4,r5])
  · left
    exact delta_bound (b g) (b' g) (by unfold L; linarith [r2,r4,r5])
  · right
    exact ⟨delta_bound (c g).1 (c' g).1 (by linarith [r_phi]),
      delta_bound (c g).2 (c' g).2 (by linarith [r_law])⟩

def tagNat (v : V h) : ℕ :=
  if h < 4 then idx v else if h = 4 then
    (if idx v < 6 then idx v else idx v - 2)
  else 2 * group v + idx v % 2

theorem tagNat_lt (v : V h) : tagNat v < 6 := by
  have lt := idx_lt v
  unfold tagNat
  split
  · next hh =>
    have : count h ≤ 5 := by interval_cases h <;> decide
    omega
  · split
    · next hh =>
      rw [show count h = 8 by rw [hh]; decide] at lt
      split <;> omega
    · unfold group; split_ifs <;> omega

def tag (v : V h) : Fin 6 := ⟨tagNat v, tagNat_lt v⟩

theorem large_tag (hh : 5 ≤ h) (v : V h) :
    (tag v).val = 2*group v + idx v % 2 := by
  simp only [tag, tagNat, if_neg (show ¬ h < 4 by omega), if_neg (show h ≠ 4 by omega)]

theorem parity_spacing {w v : Word} (ne : block h w ≠ block h v)
    (e : idx (block h w) % 2 = idx (block h v) % 2) :
    r^h ≤ |posCoord w - posCoord v| := by
  rw [idx_block, idx_block] at e
  have he : label h (raw w) = label h (raw v) := by simp only [label, e]
  have gap := label_separation he (mt (block_iff w v).mpr ne)
  rw [p_raw, p_raw, ← mul_sub, abs_mul, abs_of_pos r_pos, pow_succ'] at gap
  exact (mul_le_mul_iff_right₀ r_pos).mp gap

theorem scale_p (h : ℕ) : φ*r^(h+1) = r^h := by
  rw [pow_succ', ← mul_assoc, mul_comm φ r, r_mul_phi, one_mul]

theorem scale_q {h : ℕ} (hh : 0 < h) : (φ+1)*r^(h+1) = r^(h-1) := by
  rw [← Real.goldenRatio_sq, pow_two, mul_assoc, scale_p]
  cases h with
  | zero => omega
  | succ k => exact scale_p k

/-- Separation by the actual torus error predicate, with all integer lifts allowed. -/
theorem large_separation {w v : Word} (hh : 5 ≤ h)
    (eq : tag (block h w) = tag (block h v)) (ne : block h w ≠ block h v)
    {δ : ℝ} (small : δ < r^(h+1)) : ¬ Near δ (torusCode w) (torusCode v) := by
  have ht := congrArg Fin.val eq
  rw [large_tag hh, large_tag hh] at ht
  have hg : group (block h w) = group (block h v) := by omega
  have hp := (mul_lt_mul_of_pos_left small Real.goldenRatio_pos).trans_eq (scale_p h)
  have hq := (mul_lt_mul_of_pos_left small (by positivity : 0 < φ+1)).trans_eq
    (scale_q (by omega : 0 < h))
  exact separate (same_group hh hg) (parity_spacing ne (by omega))
    (pow_le_pow_of_le_one r_pos.le r_lt.le hh) hp
    (hq.le.trans (pow_le_pow_of_le_one r_pos.le r_lt.le (by omega)))


end D0.Condensed.TorusDecoder
