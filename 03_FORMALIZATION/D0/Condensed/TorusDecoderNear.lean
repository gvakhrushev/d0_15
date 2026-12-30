import D0.Condensed.TorusDecoderBlock

/-!
# Closed coordinate error on the actual quotient torus

Integer translations are existential witnesses. They are never extra
arguments to the observer. The midpoint lemma includes equality at the
error bound. No choice of representative is needed for decoding.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

def Planar (δ : ℝ) (a b : ℝ × ℝ) : Prop :=
  ∃ m n : ℤ, |a.1 - b.1 - m| ≤ δ ∧ |a.2 - b.2 - n| ≤ δ

theorem planar_move {δ : ℝ} {a b c d : ℝ × ℝ}
    (ha : torusRel a c) (hb : torusRel b d) (e : Planar δ a b) : Planar δ c d := by
  obtain ⟨i,j,hx,hy⟩ := ha
  obtain ⟨k,l,hs,ht⟩ := hb
  obtain ⟨m,n,hm,hn⟩ := e
  refine ⟨m-i+k, n-j+l, ?_, ?_⟩
  · push_cast
    rwa [show c.1-d.1-(m-i+k : ℝ) = a.1-b.1-m by linarith]
  · push_cast
    rwa [show c.2-d.2-(n-j+l : ℝ) = a.2-b.2-n by linarith]

def Near (δ : ℝ) : Torus2 → Torus2 → Prop :=
  Quotient.lift₂ (s₁ := torusSetoid) (s₂ := torusSetoid) (Planar δ) (by
    intro a b c d ha hb
    exact propext ⟨planar_move ha hb,
      planar_move (torusRel_equivalence.symm ha) (torusRel_equivalence.symm hb)⟩)

theorem near_mk (δ : ℝ) (a b : ℝ × ℝ) :
    Near δ (toTorus2 a) (toTorus2 b) ↔ Planar δ a b := Iff.rfl

theorem rep (x : Torus2) : ∃ a, toTorus2 a = x :=
  Quotient.exists_rep (s := torusSetoid) x

variable {x y z' : Torus2} {δ ε : ℝ}

theorem near_zero : Near 0 x y ↔ x = y := by
  obtain ⟨a,rfl⟩ := rep x
  obtain ⟨b,rfl⟩ := rep y
  simp only [near_mk, Planar, abs_nonpos_iff, sub_eq_zero, toTorus2_eq_iff]

theorem Near.mono (e : Near δ x y) (le : δ ≤ ε) : Near ε x y := by
  obtain ⟨a,rfl⟩ := rep x
  obtain ⟨b,rfl⟩ := rep y
  obtain ⟨m,n,h,k⟩ := (near_mk _ _ _).mp e
  exact (near_mk _ _ _).mpr ⟨m,n,h.trans le,k.trans le⟩

theorem Near.symm (e : Near δ x y) : Near δ y x := by
  obtain ⟨a,rfl⟩ := rep x
  obtain ⟨b,rfl⟩ := rep y
  obtain ⟨m,n,h,k⟩ := (near_mk _ _ _).mp e
  apply (near_mk _ _ _).mpr
  refine ⟨-m,-n,?_,?_⟩ <;> push_cast <;> rw [abs_le] <;>
    constructor <;> linarith [(abs_le.mp h).1, (abs_le.mp h).2, (abs_le.mp k).1, (abs_le.mp k).2]

theorem Near.add (e : Near δ x y) (e' : Near ε y z') : Near (δ+ε) x z' := by
  obtain ⟨a,rfl⟩ := rep x
  obtain ⟨b,rfl⟩ := rep y
  obtain ⟨c,rfl⟩ := rep z'
  obtain ⟨m,n,h,k⟩ := (near_mk _ _ _).mp e
  obtain ⟨i,j,s,t⟩ := (near_mk _ _ _).mp e'
  apply (near_mk _ _ _).mpr
  refine ⟨m+i,n+j,?_,?_⟩
  · push_cast
    rw [show a.1-c.1-(m+i : ℝ) = (a.1-b.1-m)+(b.1-c.1-i) by ring]
    exact (abs_add_le _ _).trans (add_le_add h s)
  · push_cast
    rw [show a.2-c.2-(n+j : ℝ) = (a.2-b.2-n)+(b.2-c.2-j) by ring]
    exact (abs_add_le _ _).trans (add_le_add k t)

theorem midpoint_iff : Near (2*ε) x y ↔ ∃ t, Near ε x t ∧ Near ε y t := by
  constructor
  · obtain ⟨a,rfl⟩ := rep x
    obtain ⟨b,rfl⟩ := rep y
    intro e
    obtain ⟨m,n,h,k⟩ := (near_mk _ _ _).mp e
    rw [abs_le] at h k
    refine ⟨toTorus2 ((a.1+b.1+m)/2, (a.2+b.2+n)/2), ?_, ?_⟩
    · apply (near_mk _ _ _).mpr
      refine ⟨0,0,?_,?_⟩ <;> simp only [Int.cast_zero, abs_le] <;> constructor <;> linarith
    · apply (near_mk _ _ _).mpr
      refine ⟨-m,-n,?_,?_⟩ <;> simp only [Int.cast_neg, abs_le] <;> constructor <;> linarith
  · rintro ⟨t,h,k⟩
    rw [two_mul]
    exact h.add k.symm

theorem root_sum : Real.sqrt 5 = r + φ := by
  rw [sqrt5_eq_two_phi_sub_one, r_phi]
  ring

theorem inv_p (w : Word) : posCoord w = r * (codePoint w).1 + (codePoint w).2 := by
  simp only [codePoint]
  rw [← mul_div_assoc, ← add_div, eq_div_iff sqrt5_ne_zero, root_sum]
  ring

theorem inv_q (w : Word) : negCoord w = φ * (codePoint w).1 - (codePoint w).2 := by
  simp only [codePoint]
  rw [← mul_div_assoc, ← sub_div, eq_div_iff sqrt5_ne_zero, root_sum]
  ring

theorem lattice_iff (w v : Word) :
    torusCode w = torusCode v ↔
      ∃ m n : ℤ, posCoord w - posCoord v = r*m+n ∧ negCoord w - negCoord v = φ*m-n := by
  rw [torusCode_eq_iff, inv_p w, inv_p v, inv_q w, inv_q v]
  constructor
  · rintro ⟨m,n,h,k⟩
    refine ⟨m,n,?_,?_⟩
    · linear_combination r*h + k
    · linear_combination φ*h - k
  · rintro ⟨m,n,h,k⟩
    have hx : (codePoint w).1 - (codePoint v).1 = m := by
      apply mul_left_cancel₀ (show r + φ ≠ 0 by rw [← root_sum]; exact sqrt5_ne_zero)
      linear_combination h + k
    exact ⟨m,n,hx,by linear_combination h - r*hx⟩

theorem inv_error {w v : Word} (e : Near δ (torusCode w) (torusCode v)) :
    ∃ m n : ℤ, |posCoord w - posCoord v - (r*m+n)| ≤ φ*δ ∧
      |negCoord w - negCoord v - (φ*m-n)| ≤ (φ+1)*δ := by
  obtain ⟨m,n,h,k⟩ := (near_mk δ (codePoint w) (codePoint v)).mp e
  let X := (codePoint w).1 - (codePoint v).1 - m
  let Y := (codePoint w).2 - (codePoint v).2 - n
  refine ⟨m,n,?_,?_⟩
  · rw [inv_p w, inv_p v]
    rw [show r * (codePoint w).1 + (codePoint w).2 - (r * (codePoint v).1 + (codePoint v).2)
        - (r*m+n) = r*X + Y by unfold X Y; ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_pos r_pos, show φ*δ = r*δ+δ by rw [r_phi]; ring]
    exact add_le_add (mul_le_mul_of_nonneg_left h r_pos.le) k
  · rw [inv_q w, inv_q v]
    rw [show φ * (codePoint w).1 - (codePoint w).2 - (φ * (codePoint v).1 - (codePoint v).2)
        - (φ*m-n) = φ*X + -Y by unfold X Y; ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_pos Real.goldenRatio_pos, abs_neg, add_mul, one_mul]
    exact add_le_add (mul_le_mul_of_nonneg_left h Real.goldenRatio_pos.le) k

end

end D0.Condensed.TorusDecoder
