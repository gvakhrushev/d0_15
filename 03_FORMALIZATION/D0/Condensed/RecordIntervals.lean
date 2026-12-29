import D0.Condensed.RecordCoordinate

/-!
# Exact closed intervals and separated labels

All endpoints are attained by actual histories. Order follows from the
lexicographic recursion, independently of any separation assumption.
-/

namespace D0.Condensed.Records

open D0.CondensedAnchor

noncomputable section

def lo (u : List Bool) := z (prepend u allA)
def hi (u : List Bool) := z (prepend u allB)

theorem cylinder_affine (u : List Bool) (s : History) :
    z (prepend u s) = lo u + r ^ weightExp u * z s := by
  unfold lo
  induction u with
  | nil => simp [prepend, weightExp]
  | cons a u ih =>
    cases a <;> simp only [prepend, z_A, z_B, weight_cons, cost, Bool.false_eq_true,
      if_true, if_false, pow_add, pow_one] <;> rw [ih] <;> ring

theorem hi_eq (u : List Bool) : hi u = lo u + r ^ weightExp u := by
  rw [hi, cylinder_affine, z_allB, mul_one]

theorem width (u : List Bool) : hi u - lo u = cylWeight u := by
  rw [hi_eq, cylWeight_eq_pow, add_sub_cancel_left]

theorem cylinder_range (u : List Bool) :
    Set.range (fun s => z (prepend u s)) = Set.Icc (lo u) (hi u) := by
  ext p
  have hp := pow_pos r_pos (weightExp u)
  rw [Set.mem_Icc, hi_eq]
  constructor
  · rintro ⟨s, rfl⟩
    dsimp only
    rw [cylinder_affine]
    constructor
    · exact le_add_of_nonneg_right (mul_nonneg hp.le (z_nonneg s))
    · exact add_le_add le_rfl (mul_le_of_le_one_right hp.le (z_le_one s))
  · rintro ⟨hl, hr⟩
    have h0 : 0 ≤ (p - lo u) / r ^ weightExp u := div_nonneg (sub_nonneg.mpr hl) hp.le
    have h1 : (p - lo u) / r ^ weightExp u ≤ 1 := (div_le_iff₀ hp).mpr (by linarith)
    obtain ⟨s, hs⟩ := exists_z h0 h1
    exact ⟨s, by dsimp only; rw [cylinder_affine, hs, mul_div_cancel₀ _ hp.ne']; ring⟩

/-- Exact interval for a given answer, not just an enclosing box. -/
theorem cut_range (h : ℕ) (s : History) (p : ℝ) :
    (∃ t, cut h t = cut h s ∧ z t = p) ↔ p ∈ Set.Icc (lo (cut h s)) (hi (cut h s)) := by
  rw [← cylinder_range]
  constructor
  · rintro ⟨t, he, rfl⟩
    obtain ⟨u, hu⟩ := cut_prefix h t
    exact ⟨u, by dsimp only; rw [← he, ← hu]⟩
  · rintro ⟨u, rfl⟩
    exact ⟨_, cut_prepend h s u, rfl⟩

theorem z_mem (h : ℕ) (s : History) : z s ∈ Set.Icc (lo (cut h s)) (hi (cut h s)) :=
  (cut_range h s _).mp ⟨s, rfl, rfl⟩

theorem width_bounds (h : ℕ) (s : History) :
    r ^ (h+1) ≤ hi (cut h s) - lo (cut h s) ∧ hi (cut h s) - lo (cut h s) ≤ r ^ h := by
  rw [hi_eq, add_sub_cancel_left]
  exact ⟨pow_le_pow_of_le_one r_pos.le r_lt.le (cut_weight h s).2,
    pow_le_pow_of_le_one r_pos.le r_lt.le (cut_weight h s).1⟩

theorem z_order {h : ℕ} {s t : History} (e : index h s < index h t) : z s ≤ z t := by
  induction h using Nat.strong_induction_on generalizing s t with
  | h h ih =>
    cases h with
    | zero => simp [index, rank] at e
    | succ n =>
      obtain ⟨a, u, rfl⟩ := split_history s
      obtain ⟨b, v, rfl⟩ := split_history t
      cases a <;> cases b
      · rw [index_B, index_B, Nat.add_lt_add_iff_left] at e
        rw [z_B, z_B]
        exact add_le_add le_rfl
          (mul_le_mul_of_nonneg_left (ih (n-1) (by omega) e) (sq_nonneg r))
      · rw [index_B, index_A] at e
        have := index_lt n v
        omega
      · rw [z_A, z_B]
        exact (mul_le_of_le_one_right r_pos.le (z_le_one u)).trans
          (le_add_of_nonneg_right (mul_nonneg (sq_nonneg r) (z_nonneg v)))
      · rw [index_A, index_A] at e
        rw [z_A, z_A]
        exact mul_le_mul_of_nonneg_left (ih n (by omega) e) r_pos.le

theorem ordered {h : ℕ} {s t : History} (e : index h s < index h t) :
    hi (cut h s) ≤ lo (cut h t) := by
  apply z_order (h := h)
  rw [(index_eq_iff _ _ _).mpr (cut_prepend h s allB),
      (index_eq_iff _ _ _).mpr (cut_prepend h t allA)]
  exact e

theorem ordered_right {h : ℕ} {s t : History} (e : index h s ≤ index h t) :
    z s ≤ hi (cut h t) := by
  rcases e.eq_or_lt with e | e
  · rw [← (index_eq_iff _ _ _).mp e]
    exact (z_mem h s).2
  · exact (z_mem h s).2.trans ((ordered e).trans ((z_mem h t).1.trans (z_mem h t).2))

theorem ordered_left {h : ℕ} {s t : History} (e : index h s ≤ index h t) :
    lo (cut h s) ≤ z t := by
  rcases e.eq_or_lt with e | e
  · rw [(index_eq_iff _ _ _).mp e]
    exact (z_mem h t).1
  · exact ((z_mem h s).1.trans (z_mem h s).2).trans ((ordered e).trans (z_mem h t).1)

/-- No adjacent gap can be omitted from the range of z. -/
theorem adjacent {h : ℕ} {s t : History} (e : index h s + 1 = index h t) :
    hi (cut h s) = lo (cut h t) := by
  have he := ordered (show index h s < index h t by omega)
  apply le_antisymm he
  let p := (hi (cut h s) + lo (cut h t)) / 2
  obtain ⟨u, hu⟩ := exists_z (p := p)
    (by unfold p; linarith [show 0 ≤ hi (cut h s) from z_nonneg _])
    (by unfold p; linarith [show lo (cut h t) ≤ 1 from z_le_one _])
  unfold p at hu
  rcases le_or_gt (index h u) (index h s) with hm | hm
  · linarith [ordered_right hm]
  · linarith [ordered_left (show index h t ≤ index h u by omega)]

/-- The middle cylinder gives a quantitative gap even if both endpoint
histories are chosen adversarially. -/
theorem index_gap {h : ℕ} {s t : History} (e : index h s + 2 ≤ index h t) :
    z s + r ^ (h+1) ≤ z t := by
  obtain ⟨u, hu⟩ := index_onto h (index h s + 1) (by have := index_lt h t; omega)
  have h1 := ordered (show index h s < index h u by omega)
  have h2 := ordered (show index h u < index h t by omega)
  linarith [(width_bounds h u).1, (z_mem h s).2, (z_mem h t).1]

theorem label_separation {h : ℕ} {s t : History} (b : label h s = label h t)
    (ne : cut h s ≠ cut h t) : r ^ (h + 1) ≤ |z s - z t| := by
  rcases lt_or_gt_of_ne (mt (index_eq_iff h s t).mp ne) with lt | lt
  · linarith [index_gap (parity_gap h b lt), neg_le_abs (z s - z t)]
  · linarith [index_gap (parity_gap h b.symm lt), le_abs_self (z s - z t)]

theorem exact_cut {h : ℕ} {s t : History} (e : z s = z t) (b : label h s = label h t) :
    cut h s = cut h t := by
  by_contra hn
  have hh := label_separation b hn
  rw [e, sub_self, abs_zero] at hh
  exact (pow_pos r_pos _).not_ge hh

end
end D0.Condensed.Records
