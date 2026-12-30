import D0.Condensed.TorusDecoderDescent

/-!
# A finite search with at most two live prefixes per lift

Check the nine possible lifts of a representative in [0,1)². At each
positive depth the outer interval test has at most two surviving prefixes
per lift, even before testing q or the tag. Outer boxes can contain
extraneous points but never another answer at the advertised precision.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {h k : ℕ} {ε : ℝ}

def Calibrated (h : ℕ) (ε : ℝ) : Prop :=
  0 ≤ ε ∧ 2*ε < r^(h+1) ∧ (ε = 0 ∨ 5 ≤ h)

theorem exact_calibration (h : ℕ) : Calibrated h 0 :=
  ⟨le_rfl,by rw [mul_zero]; exact pow_pos r_pos _,Or.inl rfl⟩

theorem Calibrated.small (hc : Calibrated h ε) : ε < 1/4 := by
  rcases hc.2.2 with e | le
  · rw [e]; norm_num
  · have p := pow_le_pow_of_le_one r_pos.le r_lt.le (show 2 ≤ h+1 by omega)
    linarith [hc.2.1, r2, r_bounds]

theorem Calibrated.width (hc : Calibrated h ε) (hk : k ≤ h) : 2*(φ*ε) < r^k := by
  have a := (mul_lt_mul_of_pos_left hc.2.1 Real.goldenRatio_pos).trans_eq (scale_p h)
  have b := pow_le_pow_of_le_one r_pos.le r_lt.le hk
  linarith

def Expanded (a b d x : ℝ) : Prop := a-d ≤ x ∧ x ≤ b+d

theorem expanded_iff {a b d x : ℝ} (le : a ≤ b) (hd : 0 ≤ d) :
    Expanded a b d x ↔ ∃ p ∈ Set.Icc a b, |p-x| ≤ d := by
  constructor
  · rintro ⟨u,v⟩
    refine ⟨max a (x-d), ⟨le_max_left _ _, max_le le (by linarith)⟩, ?_⟩
    have t : max a (x-d) ≤ x+d := max_le (by linarith) (by linarith)
    rw [abs_le]
    constructor <;> linarith [le_max_right a (x-d)]
  · rintro ⟨p,⟨u,v⟩,e⟩
    rw [abs_le] at e
    constructor <;> linarith

def Active (k : ℕ) (ε x : ℝ) :=
  {v : V k // Expanded (leftP v) (rightP v) (φ*ε) x}

theorem active_word {x : ℝ} (hk : 0 < k) (he : 0 ≤ ε) (v : Active k ε x) :
    ∃ w, block k w = v.val ∧ |posCoord w - x| ≤ φ*ε := by
  have t := box_nonempty v.val
  obtain ⟨p,hp,hx⟩ := (expanded_iff t.1 (mul_nonneg Real.goldenRatio_pos.le he)).mp v.property
  obtain ⟨w,hw,eq,-⟩ := (rect_iff hk v.val p _).mpr ⟨hp,le_rfl,t.2⟩
  exact ⟨w,hw,by rwa [eq]⟩

theorem two_prefixes (hc : Calibrated h ε) (hk : 0 < k) (le : k ≤ h) (x : ℝ) :
    Nat.card (Active k ε x) ≤ 2 := by
  let f : Active k ε x → Fin 2 := fun v => ⟨idx v.val % 2,Nat.mod_lt _ (by decide)⟩
  have inj : Function.Injective f := by
    intro u v e
    obtain ⟨w,hw,aw⟩ := active_word hk hc.1 u
    obtain ⟨s,hs,as'⟩ := active_word hk hc.1 v
    have same : idx (block k w) % 2 = idx (block k s) % 2 := by
      rw [hw,hs]; exact congrArg Fin.val e
    apply Subtype.ext
    rw [← hw,← hs]
    by_contra ne
    have a := parity_spacing ne same
    have t := hc.width le
    rw [abs_le] at aw as'
    have b : |posCoord w - posCoord s| < r^k := by
      rw [abs_lt]; constructor <;> linarith
    exact a.not_gt b
  simpa only [Nat.card_eq_fintype_card (α := Fin 2), Fintype.card_fin] using
    Nat.card_le_card_of_injective f inj

def UnitSquare (a : ℝ × ℝ) : Prop := a.1 ∈ Set.Ico 0 1 ∧ a.2 ∈ Set.Ico 0 1

theorem plane_bounds (w : Word) :
    (codePoint w).1 ∈ Set.Icc (-(2/3)) (5/3) ∧
    (codePoint w).2 ∈ Set.Icc (-(2/3)) (5/3) := by
  have hd : 0 < Real.sqrt 5 := by positivity
  have hp := p_bounds w
  have hq := q_bounds w
  have a := mul_le_mul_of_nonneg_left hp.2 Real.goldenRatio_pos.le
  have b := mul_le_mul_of_nonneg_left hq.1 r_pos.le
  have c := mul_le_mul_of_nonneg_left hq.2 r_pos.le
  have d := mul_nonneg Real.goldenRatio_pos.le hp.1
  simp only [codePoint, Set.mem_Icc, le_div_iff₀ hd, div_le_iff₀ hd]
  constructor <;> constructor <;>
    linarith [root_sum, r_phi, r_bounds, r2, Real.goldenRatio_sq]

theorem lift_bound {x y : ℝ} {m : ℤ} (hx : x ∈ Set.Icc (-(2/3)) (5/3))
    (hy : y ∈ Set.Ico 0 1) (e : |x-y-m| ≤ ε) (lt : ε < 1/4) :
    m ∈ Set.Icc (-1 : ℤ) 1 := by
  rw [abs_le] at e
  have a : (-2 : ℤ) < m := by
    exact_mod_cast (show (-2 : ℝ) < m by linarith [hx.1,hy.2])
  have b : m < 2 := by
    exact_mod_cast (show (m : ℝ) < 2 by linarith [hx.2,hy.1])
  exact ⟨by omega,by omega⟩

def liftP (a : ℝ × ℝ) (m n : ℤ) := r*(a.1+m)+(a.2+n)
def liftQ (a : ℝ × ℝ) (m n : ℤ) := φ*(a.1+m)-(a.2+n)

def Test (ε : ℝ) (a : ℝ × ℝ) (m n : ℤ) (v : V k) : Prop :=
  Expanded (leftP v) (rightP v) (φ*ε) (liftP a m n) ∧
  Expanded (leftQ (firstBit v)) r ((φ+1)*ε) (liftQ a m n)

def Nine (m n : ℤ) : Prop := m ∈ Set.Icc (-1 : ℤ) 1 ∧ n ∈ Set.Icc (-1 : ℤ) 1

def Fit (ε : ℝ) (a : ℝ × ℝ) (m n : ℤ) (w : Word) : Prop :=
  |posCoord w - liftP a m n| ≤ φ*ε ∧ |negCoord w - liftQ a m n| ≤ (φ+1)*ε

theorem test_iff (hk : 0 < k) (he : 0 ≤ ε) (a : ℝ × ℝ) (m n : ℤ) (v : V k) :
    Test ε a m n v ↔ ∃ w, block k w = v ∧ Fit ε a m n w := by
  have t := box_nonempty v
  rw [Test, expanded_iff t.1 (mul_nonneg Real.goldenRatio_pos.le he),
    expanded_iff t.2 (mul_nonneg (by positivity) he)]
  constructor
  · rintro ⟨⟨p,hp,ep⟩,⟨q,hq,eq⟩⟩
    obtain ⟨w,hw,rfl,rfl⟩ := (rect_iff hk v _ _).mpr ⟨hp,hq⟩
    exact ⟨w,hw,ep,eq⟩
  · rintro ⟨w,rfl,hp,hq⟩
    exact ⟨⟨_,(box_mem hk w).1,hp⟩,⟨_,(box_mem hk w).2,hq⟩⟩

/-- At least one of the nine lifts retains the true path at every depth. -/
theorem keep_path (hc : Calibrated h ε) {a : ℝ × ℝ} (ha : UnitSquare a) {w : Word}
    (he : Near ε (torusCode w) (toTorus2 a)) :
    ∃ m n, Nine m n ∧ ∀ k, 0 < k → k ≤ h → Test ε a m n (block k w) := by
  obtain ⟨m,n,x,y⟩ := (near_mk ε (codePoint w) a).mp he
  refine ⟨m,n,⟨lift_bound (plane_bounds w).1 ha.1 x hc.small,
    lift_bound (plane_bounds w).2 ha.2 y hc.small⟩, ?_⟩
  intro k hk _
  apply (test_iff hk hc.1 _ _ _ _).mpr
  refine ⟨w,rfl,?_,?_⟩
  · rw [inv_p, liftP, show r*(codePoint w).1 + (codePoint w).2 -
      (r*(a.1+m)+(a.2+n)) =
      r*((codePoint w).1-a.1-m) + ((codePoint w).2-a.2-n) by ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_pos r_pos, show φ*ε = r*ε+ε by rw [r_phi]; ring]
    exact add_le_add (mul_le_mul_of_nonneg_left x r_pos.le) y
  · rw [inv_q, liftQ, show φ*(codePoint w).1 - (codePoint w).2 -
      (φ*(a.1+m)-(a.2+n)) =
      φ*((codePoint w).1-a.1-m) + -((codePoint w).2-a.2-n) by ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul, abs_of_pos Real.goldenRatio_pos, abs_neg, add_mul, one_mul]
    exact add_le_add (mul_le_mul_of_nonneg_left x Real.goldenRatio_pos.le) y

theorem fit_unique {a : ℝ × ℝ} {m n i j : ℤ} {w v : Word} (hc : Calibrated h ε)
    (hw : Fit ε a m n w) (hv : Fit ε a i j v) (eq : tag (block h w) = tag (block h v)) :
    block h w = block h v := by
  have hp : |posCoord w - posCoord v - (r*((m-i : ℤ) : ℝ)+((n-j : ℤ) : ℝ))| ≤ φ*(2*ε) := by
    have x := abs_le.mp hw.1
    have y := abs_le.mp hv.1
    unfold liftP at x y
    push_cast
    rw [abs_le]; constructor <;> linarith
  have hq : |negCoord w - negCoord v - (φ*((m-i : ℤ) : ℝ)-((n-j : ℤ) : ℝ))| ≤ (φ+1)*(2*ε) := by
    have x := abs_le.mp hw.2
    have y := abs_le.mp hv.2
    unfold liftQ at x y
    push_cast
    rw [abs_le]; constructor <;> linarith
  rcases hc.2.2 with e | hh
  · rw [e, mul_zero, mul_zero, abs_nonpos_iff, sub_eq_zero] at hp hq
    have he := (lattice_iff w v).mpr ⟨m-i,n-j,hp,hq⟩
    exact (exact_iff.mp ⟨_,exact_reads h⟩) _ _ ⟨w,v,rfl,rfl,he⟩ eq
  · have p := hp.trans_lt ((mul_lt_mul_of_pos_left hc.2.1 Real.goldenRatio_pos).trans_eq
      (scale_p h))
    have q := hq.trans_lt ((mul_lt_mul_of_pos_left hc.2.1 (by positivity : 0 < φ+1)).trans_eq
      (scale_q (by omega : 0 < h)))
    have p' := p.trans_le (pow_le_pow_of_le_one r_pos.le r_lt.le hh)
    have q' := q.trans_le (pow_le_pow_of_le_one r_pos.le r_lt.le (show 4 ≤ h-1 by omega))
    obtain ⟨dp,dq⟩ := differences w v
    have s := shifts (m-i) (n-j) (enclosing dp p'.le) (enclosing dq q'.le)
    have ht := congrArg Fin.val eq
    rw [large_tag hh, large_tag hh] at ht
    have e := inside_excludes (same_group hh (w := w) (v := v) (by omega)) s p' q'.le
    rw [e, sub_zero] at p
    by_contra ne
    exact (parity_spacing ne (by omega)).not_gt p

theorem finite_readout (hh : 0 < h) (hc : Calibrated h ε)
    {a : ℝ × ℝ} (ha : UnitSquare a) {w : Word} (he : Near ε (torusCode w) (toTorus2 a))
    (u : V h) :
    (tag u = tag (block h w) ∧ ∃ m n, Nine m n ∧ Test ε a m n u) ↔ u = block h w := by
  obtain ⟨m,n,mn,path⟩ := keep_path hc ha he
  constructor
  · rintro ⟨eq,i,j,-,test⟩
    obtain ⟨v,rfl,hv⟩ := (test_iff hh hc.1 _ _ _ _).mp test
    obtain ⟨t,et,ht⟩ := (test_iff hh hc.1 _ _ _ _).mp (path h hh le_rfl)
    rw [← et] at eq ⊢
    exact fit_unique hc hv ht eq
  · rintro rfl
    exact ⟨rfl,m,n,mn,path h hh le_rfl⟩

end

end D0.Condensed.TorusDecoder
