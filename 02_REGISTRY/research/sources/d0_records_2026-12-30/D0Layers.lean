import D0Trial

/- Heights -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

noncomputable def level (x : X) (i : ℕ) := (archiveStageProj i x).val
def Rise (x : X) (i : ℕ) : Prop := radix i ≤ level x (i+1)

variable {x y : X} {i j k l : ℕ}

theorem bound (x : X) (i : ℕ) : level x i < radix i := (archiveStageProj i x).isLt
theorem mod_step (x : X) (i : ℕ) : level x (i+1) % radix i = level x i :=
  congrArg Fin.val (archiveStageProj_compat i x)

theorem growing (x : X) : Monotone (level x) :=
  monotone_nat_of_le_succ fun i => (mod_step x i) ▸ Nat.mod_le _ _

theorem size_step {i : ℕ} (low : 4 ≤ i) : radix (i+1) ≤ 2*radix i := by
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le low
  unfold radix
  ring_nf
  omega

theorem flat (h : ¬ Rise x i) : level x (i+1) = level x i :=
  (Nat.mod_eq_of_lt (Nat.lt_of_not_ge h)).symm.trans (mod_step x i)

theorem jump (low : 4 ≤ i) (h : Rise x i) :
    level x (i+1) = level x i + radix i := by
  have z := (bound x (i+1)).trans_le (size_step low)
  unfold Rise at h
  have b := mod_step x i
  rw [Nat.mod_eq_sub_mod h,Nat.mod_eq_of_lt (by omega)] at b
  omega

theorem step_by (low : 4 ≤ i) (x : X) :
    level x (i+1) = level x i ∨ level x (i+1) = level x i + radix i := by
  by_cases h : Rise x i
  · exact Or.inr (jump low h)
  · exact Or.inl (flat h)

theorem is_rise : Rise x i ↔ level x i < level x (i+1) := by
  refine ⟨fun e => (bound x i).trans_le e,fun e => ?_⟩
  by_contra h
  exact e.ne (flat h).symm

theorem beta_rise (x : X) (i : ℕ) : beta x i = false ↔ Rise x (threshold i) := by
  rw [beta_at,stage_succ,decide_eq_false_iff_not,not_lt]; rfl
theorem tap_rise (x : X) (i : ℕ) : tap x i = false ↔ Rise x (inside i) := by
  rw [tap,decide_eq_false_iff_not,not_lt]; rfl

theorem span (u : Rise x i) (v : Rise x j) (a : i < j) : (i+2)^4 < 15*(j+2)^3 := by
  have lo : radix i ≤ level x j := u.trans (growing x a)
  have big := bound x (j+1)
  have step := mod_step x j
  unfold Rise at v
  rw [Nat.mod_eq_sub_mod v] at step
  have h := Nat.mod_le (level x (j+1)-radix j) (radix j)
  rw [step] at h
  have area : radix (j+1) ≤ radix j + 15*(j+2)^3 := by unfold radix; ring_nf; omega
  change radix i < _
  omega

end
end D0.Condensed.Exchange.Layers

/- Spacing -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {x : X} {i j k l : ℕ}

theorem twice_gap (u : Rise x i) (v : Rise x j) (z : Rise x k) (p : i < j) (q : j < k) :
    (i+2)^16 < 15^7*(k+2)^9 := by
  calc
    _ = ((i+2)^4)^4 := by ring
    _ < (15*(j+2)^3)^4 := Nat.pow_lt_pow_left (span u v p) (by decide)
    _ = 15^4*((j+2)^4)^3 := by ring
    _ ≤ 15^4*(15*(k+2)^3)^3 := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (span v z q).le _)
    _ = _ := by ring

theorem quiet_gap (big : 4096 ≤ i+2) (short : (k+2)^2 ≤ (i+2)^3)
    (u : Rise x i) (z : Rise x k) (p : i < j) (q : j < k) : ¬ Rise x j := by
  intro v
  have low : 15^14 ≤ (i+2)^5 := (by decide : 15^14 ≤ (4096:ℕ)^5).trans (Nat.pow_le_pow_left big 5)
  have impossible : (i+2)^32 < (i+2)^32 := calc
    _ = ((i+2)^16)^2 := by ring
    _ < (15^7*(k+2)^9)^2 := Nat.pow_lt_pow_left (twice_gap u v z p q) (by decide)
    _ = 15^14*((k+2)^2)^9 := by ring
    _ ≤ (i+2)^5*((i+2)^3)^9 := Nat.mul_le_mul low (Nat.pow_le_pow_left short _)
    _ = _ := by ring
  exact lt_irrefl _ impossible

theorem one_gap (big : 262144 ≤ i+2) (short : l+2 ≤ 2*(i+2)^2)
    (u : Rise x i) (z : Rise x l) (p : i < j) (q : j < k) (s : k < l)
    (a : Rise x j) : ¬ Rise x k := by
  intro b
  have low : 15^37*2^27 ≤ (i+2)^10 :=
    (by decide : 15^37*2^27 ≤ (262144:ℕ)^10).trans (Nat.pow_le_pow_left big 10)
  have impossible : (i+2)^64 < (i+2)^64 := calc
    _ = ((i+2)^16)^4 := by ring
    _ < (15^7*(k+2)^9)^4 := Nat.pow_lt_pow_left (twice_gap u a b p q) (by decide)
    _ = 15^28*((k+2)^4)^9 := by ring
    _ ≤ 15^28*(15*(l+2)^3)^9 := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (span b z s).le _)
    _ = 15^37*(l+2)^27 := by ring
    _ ≤ 15^37*(2*(i+2)^2)^27 := Nat.mul_le_mul_left _ (Nat.pow_le_pow_left short _)
    _ = (15^37*2^27)*(i+2)^54 := by ring
    _ ≤ (i+2)^10*(i+2)^54 := Nat.mul_le_mul_right _ low
    _ = _ := by ring
  exact lt_irrefl _ impossible

end
end D0.Condensed.Exchange.Layers

/- Ladder -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

/-- All the observed jump sites in increasing order, starting with the
first future bit. The earlier reverse bit is below the common cut. -/
def site (p : ℕ) :=
  if p%2 = 0 then threshold (p/2) else inside (p/2+1)

@[simp] theorem even (n : ℕ) : site (2*n) = threshold n := by
  unfold site
  rw [if_pos (by omega),show 2*n/2 = n by omega]
@[simp] theorem odd (n : ℕ) : site (2*n+1) = inside (n+1) := by
  unfold site
  rw [if_neg (by omega),show (2*n+1)/2 = n by omega]

theorem parity (p : ℕ) : ∃ n, p = 2*n ∨ p = 2*n+1 := ⟨p/2,by omega⟩

theorem sites (p : ℕ) :
    site p < site (p+1) ∧
    (site (p+1)+2)^2 ≤ (site p+2)^3 ∧
    site (p+2)+2 ≤ 2*(site p+2)^2 := by
  obtain ⟨n,rfl|rfl⟩ := parity p
  · rw [show 2*n+2 = 2*(n+1) by omega,even,even,odd,inside,threshold,threshold,stage]
    have low : 2 ≤ stage n := stage_strict.monotone (Nat.zero_le n)
    obtain ⟨s,e⟩ := Nat.exists_eq_add_of_le low
    rw [e]
    constructor
    · ring_nf; omega
    constructor <;> ring_nf <;> omega
  · rw [show 2*n+1+1 = 2*(n+1) by omega,show 2*n+1+2 = 2*(n+1)+1 by omega,odd,odd,even,
      threshold,inside,inside,stage]
    have low : 2 ≤ stage n := stage_strict.monotone (Nat.zero_le n)
    obtain ⟨s,e⟩ := Nat.exists_eq_add_of_le low
    rw [e]
    constructor
    · ring_nf; omega
    constructor <;> ring_nf <;> omega

theorem increasing : StrictMono site := strictMono_nat_of_lt_succ fun n => (sites n).1
theorem huge {p : ℕ} (from6 : 6 ≤ p) : 262144 ≤ site p :=
  (by decide : 262144 ≤ site 6).trans (increasing.monotone from6)

def Sound (x : X) := ∀ p, Rise x (site p)
def Hole (x : X) (j : ℕ) := ∀ p, Rise x (site p) ↔ p ≠ j

theorem no_jump {x : X} {p i : ℕ} (stable : 6 ≤ p) (a : Rise x (site p))
    (b : Rise x (site (p+1))) (l : site p < i) (u : i < site (p+1)) : ¬ Rise x i := by
  have := huge stable
  exact quiet_gap (by omega) (sites p).2.1 a b l u

end
end D0.Condensed.Exchange.Layers

/- GapKey -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {x y : X} {p i j c : ℕ}

def Thin (c : ℕ) (x : X) (j : ℕ) := ∀ z, c ≤ z → z ≠ j → Rise x (site z)

def Skipped (x : X) (p i : ℕ) := site p < i ∧ i < site (p+2) ∧ Rise x i

theorem single (s : 6 ≤ c) (t : c ≤ p) (h : Thin c x (p+1)) (e : Skipped x p i) (f : Skipped x p j) :
    i = j := by
  have big := huge (s.trans t)
  have l := h p t (by omega)
  have u := h (p+2) (by omega) (by omega)
  have uniq {a b : ℕ} := one_gap (j:=a) (k:=b) (by omega : 262144 ≤ site p+2) (sites p).2.2 l u
  rcases lt_trichotomy i j with b|b|b
  · exact (uniq e.1 b f.2.1 e.2.2 f.2.2).elim
  · exact b
  · exact (uniq f.1 b e.2.1 f.2.2 e.2.2).elim

noncomputable def pointer (x : X) (p : ℕ) : Fin (site (p+2)+1) := by
  classical
  exact if h : ∃ i, Skipped x p i then
    ⟨h.choose, Nat.lt_succ_of_lt h.choose_spec.2.1⟩ else Fin.last _

theorem at_pointer (s : 6 ≤ c) (t : c ≤ p) (h : Thin c x (p+1))
    (l : site p < i) (u : i < site (p+2)) : Rise x i ↔ (pointer x p).val = i := by
  classical
  by_cases e : ∃ i, Skipped x p i
  · rw [pointer,dif_pos e]
    exact ⟨fun r => single s t h e.choose_spec ⟨l,u,r⟩,fun b => b ▸ e.choose_spec.2.2⟩
  · rw [pointer,dif_neg e]
    exact ⟨fun r => (e ⟨i,l,u,r⟩).elim,fun b => (u.ne (Eq.symm b)).elim⟩

theorem surround (low : site c ≤ i) : ∃ t, c ≤ t ∧ site t ≤ i ∧ i < site (t+1) := by
  have ex : ∃ n, i < site n := ⟨i+1,increasing.id_le (i+1)⟩
  have u := Nat.find_spec ex
  have big : c < Nat.find ex := increasing.lt_iff_lt.mp (low.trans_lt u)
  refine ⟨Nat.find ex-1,by omega,?_,by rwa [Nat.sub_add_cancel (by omega)]⟩
  exact le_of_not_gt (Nat.find_min ex (by omega))

theorem agree_above (s : 6 ≤ c) (w : c ≤ p) (hx : Thin c x (p+1)) (hy : Thin c y (p+1))
    (equal : pointer x p = pointer y p) (l : site c ≤ i) : Rise x i ↔ Rise y i := by
  obtain ⟨t,st,b,f⟩ := surround l
  by_cases hole : site p < i ∧ i < site (p+2)
  · rw [at_pointer s w hx hole.1 hole.2,at_pointer s w hy hole.1 hole.2,equal]
  rcases b.eq_or_lt with rfl|lt
  · have n : t ≠ p+1 := by
      intro eq
      rw [eq] at hole
      exact hole ⟨(sites p).1,(sites (p+1)).1⟩
    exact iff_of_true (hx _ st n) (hy _ st n)
  · have j : t ≠ p+1 := by
      rintro rfl
      exact hole ⟨(sites p).1.trans lt,f⟩
    have k : t+1 ≠ p+1 := by
      intro eq
      have : t = p := by omega
      subst t
      exact hole ⟨lt,f.trans (sites (p+1)).1⟩
    have a := no_jump (s.trans st) (hx t st j) (hx (t+1) (by omega) k) lt f
    have b := no_jump (s.trans st) (hy t st j) (hy (t+1) (by omega) k) lt f
    exact iff_of_false a b

abbrev Keys (c p : ℕ) := Fin (radix (site c)) × Fin (site (p+2)+1)
noncomputable def key (c p : ℕ) (x : X) : Keys c p :=
  (⟨level x (site c),bound x _⟩,pointer x p)

theorem determined (s : 6 ≤ c) (w : c ≤ p) (hx : Thin c x (p+1)) (hy : Thin c y (p+1))
    (e : key c p x = key c p y) : x = y := by
  have first : level x (site c) = level y (site c) := congrArg (fun z => z.1.val) e
  have agree : ∀ i, site c ≤ i → level x i = level y i := by
    intro i h
    induction h with
    | refl => exact first
    | @step i h ih =>
      have t := agree_above s w hx hy (congrArg Prod.snd e) h
      have low : 4 ≤ i := (by have := huge s; omega : 4 ≤ site c).trans h
      by_cases r : Rise x i
      · rw [jump low r,jump low (t.mp r),ih]
      · rw [flat r,flat (mt t.mpr r),ih]
  apply archiveHomeomorph.injective
  apply Subtype.ext
  funext i
  exact proj_back (le_max_right (site c) i) (x:=x) (y:=y)
    (Fin.ext (agree _ (le_max_left _ _)))

end
end D0.Condensed.Exchange.Layers

/- ShiftJump -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {x : X} {i j k : ℕ}

/-- Move one increase at k to an earlier unused level j. -/
structure Free (x : X) (j k : ℕ) : Prop where
  low : 4 ≤ j
  lt : j < k
  final : Rise x k
  vacant : ∀ i, j ≤ i → i < k → ¬ Rise x i
  room : level x j + radix j < radix (j+1)

theorem no_change {a b : ℕ} (mono : a ≤ b) (h : ∀ i, a ≤ i → i < b → ¬ Rise x i) :
    level x a = level x b := by
  induction mono with
  | refl => rfl
  | @step i u ih =>
    rw [flat (h i u (by omega)),ih (fun j f g => h j f (by omega))]

noncomputable def altered (x : X) (j k i : ℕ) : ℕ :=
  if i ≤ j then level x i else
  if i ≤ k then level x j + radix j else level x i + radix j - radix k

theorem above (h : Free x j k) (hi : k < i) : radix k ≤ level x i :=
  h.final.trans (growing x hi)

theorem altered_bound (h : Free x j k) (i : ℕ) : altered x j k i < radix i := by
  rw [altered]
  split
  · exact bound _ _
  · rename_i gt
    split
    · exact h.room.trans_le (more_slots.monotone (show j+1 ≤ i by omega))
    · have smaller : radix j < radix k := more_slots h.lt
      have := bound x i
      omega

theorem switch_step (h : Free x j k) (i : ℕ) :
    altered x j k (i+1) % radix i = altered x j k i ∧
    (radix i ≤ altered x j k (i+1) ↔ i = j ∨ (i ≠ k ∧ Rise x i)) := by
  have lo := h.low
  have lt := h.lt
  have cur := altered_bound h i
  have stay (f : altered x j k (i+1) = altered x j k i) :
      altered x j k (i+1) % radix i = altered x j k i ∧
      ¬ radix i ≤ altered x j k (i+1) := by rw [f]; exact ⟨Nat.mod_eq_of_lt cur,cur.not_ge⟩
  have rise (f : altered x j k (i+1) = altered x j k i + radix i) :
      altered x j k (i+1) % radix i = altered x j k i ∧ radix i ≤ altered x j k (i+1) := by
    rw [f,Nat.add_mod_right,Nat.mod_eq_of_lt cur]
    exact ⟨rfl,Nat.le_add_left _ _⟩
  rcases lt_trichotomy i j with b|rfl|b
  · rw [altered,altered,if_pos (Nat.succ_le_of_lt b),if_pos b.le]
    simp [mod_step,b.ne,(b.trans lt).ne,Rise]
  · have up := rise (by simp only [altered,if_pos (Nat.succ_le_of_lt lt),if_pos le_rfl,if_neg (Nat.not_succ_le_self _)])
    exact ⟨up.1,iff_of_true up.2 (Or.inl rfl)⟩
  · rcases lt_trichotomy i k with d|rfl|d
    · have same := stay (by simp only [altered,if_neg (by omega : ¬ i+1 ≤ j),if_neg b.not_ge,
        if_pos (Nat.succ_le_of_lt d),if_pos d.le])
      exact ⟨same.1,iff_of_false same.2 (by simp [b.ne',h.vacant i b.le d])⟩
    · have e := no_change lt.le h.vacant
      have same := stay (by
        simp only [altered,if_neg (by omega : ¬ i+1 ≤ j),if_neg b.not_ge,if_pos le_rfl,
          if_neg (Nat.not_succ_le_self _),jump (by omega) h.final,e]
        omega)
      exact ⟨same.1,iff_of_false same.2 (by simp [b.ne'])⟩
    · have high := above h d
      have f : altered x j k (i+1) = level x (i+1) + radix j - radix k := by
        simp [altered,show ¬ i+1 ≤ j by omega,show ¬ i+1 ≤ k by omega]
      have g : altered x j k i = level x i + radix j - radix k := by
        simp [altered,b.not_ge,d.not_ge]
      by_cases r : Rise x i
      · have up := rise (by rw [f,g,jump (by omega) r]; omega)
        exact ⟨up.1,iff_of_true up.2 (Or.inr ⟨d.ne',r⟩)⟩
      · have same := stay (by rw [f,g,flat r])
        exact ⟨same.1,iff_of_false same.2 (by simp [b.ne',r])⟩

end
end D0.Condensed.Exchange.Layers

/- Landing -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {x : X} {j k p : ℕ}

noncomputable def moveJump (h : Free x j k) : X :=
  archiveHomeomorph.symm ⟨fun i => ⟨altered x j k i,altered_bound h i⟩,
    fun i => Fin.ext (switch_step h i).1⟩

theorem moved (h : Free x j k) (i : ℕ) :
    Rise (moveJump h) i ↔ i = j ∨ (i ≠ k ∧ Rise x i) := by
  have eq : level (moveJump h) (i+1) = altered x j k (i+1) := by
    change ((archiveHomeomorph (moveJump h)).val (i+1)).val = _
    rw [moveJump,archiveHomeomorph.apply_symm_apply]
  rw [Rise,eq]
  exact (switch_step h i).2

theorem below_cube (p : ℕ) : (site p + 3)^4 ≤ (site (p+1)+2)^3 := by
  obtain ⟨n,rfl|rfl⟩ := parity p
  · rw [even,odd,threshold,inside]
    have low : 2 ≤ stage n := stage_strict.monotone (Nat.zero_le n)
    obtain ⟨s,e⟩ := Nat.exists_eq_add_of_le low
    rw [e]
    ring_nf
    omega
  · rw [show 2*n+1+1 = 2*(n+1) by omega,odd,even,threshold,inside,stage]
    have low : 2 ≤ stage n := stage_strict.monotone (Nat.zero_le n)
    obtain ⟨s,e⟩ := Nat.exists_eq_add_of_le low
    rw [e]
    ring_nf
    omega

theorem room (a b : ℕ) (large : 3*(b+2) ≤ 4*(a+2)) :
    (b+2)^3 + radix a ≤ radix (a+1) := by
  have z := Nat.pow_le_pow_left large 3
  rw [mul_pow,mul_pow] at z
  have gap : 4*(a+2)^3 + radix a ≤ radix (a+1) := by unfold radix; ring_nf; omega
  omega

structure ChoiceAt (p j : ℕ) : Prop where
  above : site p < j
  below : j < site (p+1)
  close : 3*(site (p+1)+2) ≤ 4*(j+2)

theorem unused (stable : 6 ≤ p) (a : Sound x) (e : ChoiceAt p j) : Free x j (site (p+1)) := by
  have := huge stable
  have v (i : ℕ) (l : site p < i) (u : i < site (p+1)) :=
    no_jump stable (a p) (a (p+1)) l u
  refine ⟨(by have := e.above; omega),e.below,a _,fun i b => v i (e.above.trans_le b),?_⟩
  have eq : level x (site p + 1) = level x j :=
    no_change e.above (fun i l t => v i l (t.trans e.below))
  rw [← eq]
  have upper : level x (site p+1) < (site p+3)^4 := bound _ _
  exact (Nat.add_lt_add_right (upper.trans_le (below_cube p)) _).trans_le (room _ _ e.close)

/-- The baseline with both streams constantly B. -/
noncomputable def baseline := loadPair (⟨0,by decide⟩,allB,allB)
theorem sound : Sound baseline := by
  intro p
  obtain ⟨n,rfl|rfl⟩ := parity p
  · rw [even,← beta_rise,baseline,load_beta]; rfl
  · rw [odd,← tap_rise,baseline,load_tap]; rfl

noncomputable def fillGap (s : 6 ≤ p) (e : ChoiceAt p j) := moveJump (unused s sound e)

theorem shifted (s : 6 ≤ p) (e : ChoiceAt p j) :
    Hole (fillGap s e) (p+1) ∧ Rise (fillGap s e) (inside 0) := by
  constructor
  · intro z
    have ne : site z ≠ j := by
      rcases le_or_gt z p with b|b
      · exact ((increasing.monotone b).trans_lt e.above).ne
      · exact (e.below.trans_le (increasing.monotone b)).ne'
    rw [fillGap,moved]
    simp [ne,sound z,increasing.injective.eq_iff]
  · rw [fillGap,moved]
    refine Or.inr ⟨?_,?_⟩
    · have := huge (show 6 ≤ p+1 by omega)
      rw [inside]
      omega
    rw [← tap_rise,baseline,load_tap]; rfl

theorem distinguish (s : 6 ≤ p) {l : ℕ} (e : ChoiceAt p j) (f : ChoiceAt p l)
    (eq : fillGap s e = fillGap s f) : j = l := by
  have hit : Rise (fillGap s e) j := (moved _ _).mpr (Or.inl rfl)
  rw [eq,fillGap,moved] at hit
  exact hit.resolve_right (fun h => (unused s sound e).vacant _ le_rfl e.below h.2)

end
end D0.Condensed.Exchange.Layers

/- Amplify -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {p d : ℕ}

theorem growth (p : ℕ) : p*(site p+1) ≤ 4*site (p+1) := by
  obtain ⟨n,rfl|rfl⟩ := parity p
  · rw [even,odd,threshold,inside]
    apply le_trans (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 2 (stage_strict.id_le n)))
    ring_nf
    omega
  · rw [show 2*n+1+1 = 2*(n+1) by omega,odd,even,threshold,inside,stage]
    have h : 2*n+1 ≤ 2*stage n+1 := Nat.add_le_add_right (Nat.mul_le_mul_left 2 (stage_strict.id_le n)) _
    apply le_trans (Nat.mul_le_mul_right _ h)
    ring_nf
    omega

theorem interval (wide : 16*(d+1) ≤ p) :
    4*(d+1)*(site p+1) ≤ site (p+1) := by
  have e := (Nat.mul_le_mul_right (site p+1) wide).trans (growth p)
  rw [show 16*(d+1)*(site p+1) = 4*(4*(d+1)*(site p+1)) by ring] at e
  omega

def position (p : ℕ) (i : ℕ) := site (p+1) - (i+1)

theorem place_ok (wide : 4*(d+1)*(site p+1) ≤ site (p+1)) (i : Fin (d*(site p+1))) :
    ChoiceAt p (position p i.val) := by
  have h := wide
  rw [show 4*(d+1)*(site p+1) = 4*(d*(site p+1)) + 4*(site p+1) by ring] at h
  unfold position
  constructor <;> omega

def Prepared (p : ℕ) (x : X) := ∃ j, ∃ s : 6 ≤ p, ∃ e : ChoiceAt p j, x = fillGap s e

theorem common {x : X} (made : Prepared p x) :
    archiveStageProj (site p) x = archiveStageProj (site p) baseline := by
  obtain ⟨j,s,e,rfl⟩ := made
  apply Fin.ext
  change ((archiveHomeomorph (fillGap s e)).val (site p)).val = level baseline _
  rw [fillGap,moveJump,archiveHomeomorph.apply_symm_apply]
  change altered baseline j (site (p+1)) (site p) = _
  rw [altered,if_pos e.above.le]

theorem finite_witness {x y : X} (a : Prepared p x) (b : Prepared p y)
    (eq : archiveStageProj (site (p+1)) x = archiveStageProj (site (p+1)) y) : x = y := by
  obtain ⟨j,s,e,rfl⟩ := a
  obtain ⟨l,_,f,rfl⟩ := b
  have below (u : ℕ) (h : u ≤ site (p+1)) :
      level (fillGap s e) u = level (fillGap s f) u := congrArg Fin.val (proj_back h eq)
  have t : Rise (fillGap s e) j := (moved _ _).mpr (Or.inl rfl)
  rw [Rise,below _ e.below] at t
  have r : Rise (fillGap s f) j := t
  rw [fillGap,moved] at r
  have h := r.resolve_right (fun g => (unused s sound e).vacant _ le_rfl e.below g.2)
  subst l
  rfl

theorem many (s : 6 ≤ p) (wide : 4*(d+1)*(site p+1) ≤ site (p+1)) :
    ∃ f : Fin (d*(site p+1)) → X, Injective f ∧
      ∀ i, (Hole (f i) (p+1) ∧ Rise (f i) (inside 0)) ∧ Prepared p (f i) := by
  refine ⟨fun i => fillGap s (place_ok wide i),?_,fun i => ⟨shifted _ _,_,s,place_ok wide i,rfl⟩⟩
  intro i j e
  have eq := distinguish s (place_ok wide i) (place_ok wide j) e
  have low := (place_ok wide i).above
  have high := (place_ok wide j).above
  unfold position at *
  exact Fin.ext (by omega)

abbrev Enough (c d p : ℕ) := 4*(d*radix (site c)+1)*(site (p+2)+1) ≤ site (p+3)

theorem large_class {c : ℕ} (s : 6 ≤ p) (wide : Enough c d p) :
    ∃ f : Fin d × Keys c p → X, Injective f ∧
      ∀ i, (Hole (f i) (p+3) ∧ Rise (f i) (inside 0)) ∧ Prepared (p+2) (f i) := by
  obtain ⟨f,inj,many⟩ := many (show 6 ≤ p+2 by omega) wide
  let e : (Fin d × Keys c p) ≃ Fin (d*radix (site c)*(site (p+2)+1)) :=
    Fintype.equivFinOfCardEq (by simp [Keys,mul_assoc])
  exact ⟨f ∘ e,inj.comp e.injective,fun i => many (e i)⟩

end
end D0.Condensed.Exchange.Layers

/- Motion -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {U : Act} {x y : X}

theorem future (x : X) (n : ℕ) : Rise x (site (2*n)) ↔ beta x n = false := by
  rw [even,beta_rise]
theorem older (x : X) (n : ℕ) : Rise x (site (2*n+1)) ↔ tap x (n+1) = false := by
  rw [odd,tap_rise]

/-- One-sided retention of B only, everywhere beyond an arbitrary
finite margin. No initial orientation, no condition on A or on the
lower archive, no clock or continuity assumption. -/
def KeepB (U : Act) (c : ℕ) :=
  (∀ x i, c ≤ i → beta x (i+1) = false → beta (U x) i = false) ∧
  (∀ x i, c ≤ i → tap x i = false → tap (U x) (i+1) = false)

def ReflectB (U : Act) (c : ℕ) :=
  (∀ x i, c ≤ i → beta (U x) i = false → beta x (i+1) = false) ∧
  (∀ x i, c ≤ i → tap (U x) (i+1) = false → tap x i = false)

theorem down {c : ℕ} (a : KeepB U c) (n : ℕ)
    (h : Hole x (2*n+1+3)) : Thin (2*c+6) (U x) (2*n+1+1) := by
  intro p low ne
  obtain ⟨j,rfl|rfl⟩ := parity p
  · rw [future]
    apply a.1 _ _ (by omega)
    rw [← future,h]
    omega
  · rw [older]
    apply a.2 _ _ (by omega)
    cases j with
    | zero => omega
    | succ j => rw [← older,h]; omega

theorem up {c : ℕ} (a : ReflectB U c) (n : ℕ)
    (h : Hole (U x) (2*n+3)) : Thin (2*c+6) x (2*n+1) := by
  intro p low ne
  obtain ⟨j,rfl|rfl⟩ := parity p
  · rw [future]
    cases j with
    | zero => omega
    | succ j =>
      apply a.1 _ _ (by omega)
      rw [← future,h]
      omega
  · rw [older]
    apply a.2 _ _ (by omega)
    rw [← older,h]
    omega

theorem from_returns (a : Law U) (o : Returns U refFee) (c : ℕ) :
    KeepB U c ∧ ReflectB U c := by
  have keep := (restore_iff a).mp o
  have b (x : X) (i : ℕ) : tap (U x) (i+1) = tap x i := congrFun (keep x) i
  simp [KeepB,ReflectB,a _,b,drop]

theorem same_stream {p : ℕ} (hx : Hole x p) (hy : Hole y p)
    (lx : Rise x (inside 0)) (ly : Rise y (inside 0)) :
    beta x = beta y ∧ tap x = tap y := by
  have boolean {u v : Bool} : (u = false ↔ v = false) → u = v := by
    cases u <;> cases v <;> simp
  constructor
  · funext i
    apply boolean
    rw [← future,← future,hx,hy]
  · funext i
    cases i with
    | zero => exact ((tap_rise _ _).mpr lx).trans ((tap_rise _ _).mpr ly).symm
    | succ i =>
      apply boolean
      rw [← older,← older,hx,hy]

end
end D0.Condensed.Exchange.Layers

/- Crowd -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

section
variable {A B : Type} [Fintype A] [Fintype B] [Nonempty B]

theorem crowd {d : ℕ} (f : A → B) (size : d*Fintype.card B ≤ Fintype.card A) :
    ∃ g : Fin d → A, Injective g ∧ ∀ i j, f (g i) = f (g j) := by
  classical
  have big : ∃ b, d ≤ Fintype.card {x : A // f x = b} := by
    by_contra! small
    have e := Fintype.card_congr (Equiv.sigmaFiberEquiv f)
    rw [Fintype.card_sigma] at e
    have less : ∑ b, Fintype.card {x : A // f x = b} < ∑ _b : B, d :=
      Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty (fun b _ => small b)
    rw [e,Finset.sum_const,Finset.card_univ,smul_eq_mul,mul_comm] at less
    exact less.not_ge size
  obtain ⟨b,hb⟩ := big
  obtain ⟨u⟩ := Embedding.nonempty_of_card_le (α:=Fin d) (by rwa [Fintype.card_fin] : _ ≤
      Fintype.card {x : A // f x = b})
  exact ⟨Subtype.val ∘ u,Subtype.val_injective.comp u.injective,
    fun i j => (u i).property.trans (u j).property.symm⟩

/-- If at most one representative survives per key, many values from
the prepared set do not occur in the image. -/
theorem misses {d : ℕ} (f : A → X) (r : Injective f) (U : Act) (label : X → B)
    (collide : ∀ x y a b, U x = f a → U y = f b → label x = label y → x = y)
    (size : (d+1)*Fintype.card B ≤ Fintype.card A) :
    ∃ g : Fin d → A, Injective g ∧ ∀ i, f (g i) ∉ Set.range U := by
  classical
  let inside := fun i => f i ∈ Set.range U
  have old : Fintype.card {i // inside i} ≤ Fintype.card B := by
    have ex (i : {a // inside a}) : ∃ x, U x = f i.val := i.property
    choose h e using ex
    have inj : Injective (label ∘ h) := by
      intro i j hit
      apply Subtype.ext
      apply r
      rw [← e i,← e j,collide _ _ _ _ (e i) (e j) hit]
    exact Fintype.card_le_of_injective _ inj
  have left : Fintype.card (Fin d) ≤ Fintype.card {i // ¬ inside i} := by
    rw [Fintype.card_fin,Fintype.card_subtype_compl]
    have pos := Fintype.card_pos (α:=B)
    have := Nat.le_mul_of_pos_right d pos
    rw [Nat.add_mul,one_mul] at size
    omega
  obtain ⟨g⟩ := Embedding.nonempty_of_card_le left
  exact ⟨Subtype.val ∘ g,Subtype.val_injective.comp g.injective,fun i => (g i).property⟩
end

end
end D0.Condensed.Exchange.Layers

/- Loss -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {U : Act}

def OneProfile (s : ℕ) (f : Fin s → X) :=
  ∀ i j, beta (f i) = beta (f j) ∧ tap (f i) = tap (f j)

theorem collapse_at {c : ℕ} (a : KeepB U c) (d n : ℕ) (cut : 2*c+6 ≤ 2*n+1)
    (wide : Enough (2*c+6) d (2*n+1)) :
    ∃ f : Fin d → X, Injective f ∧ OneProfile d f ∧
      (∀ i, (Hole (f i) (2*n+1+3) ∧ Rise (f i) (inside 0)) ∧ Prepared (2*n+1+2) (f i)) ∧ ∀ i j, U (f i) = U (f j) := by
  obtain ⟨u,inj,h⟩ := large_class (by omega) wide
  have one : Nonempty (Keys (2*c+6) (2*n+1)) := ⟨key _ _ baseline⟩
  obtain ⟨g,ig,eq⟩ := crowd (d:=d) (fun i => key (2*c+6) (2*n+1) (U (u i))) (by simp)
  refine ⟨u ∘ g,inj.comp ig,?_,fun i => h _,?_⟩
  · exact fun i j => same_stream (h (g i)).1.1 (h (g j)).1.1 (h _).1.2 (h _).1.2
  · have next (i) := down a n (h i).1.1
    exact fun i j => determined (by omega) cut (next _) (next _) (eq i j)

theorem missing_at {c : ℕ} (a : ReflectB U c) (d n : ℕ) (cut : 2*c+6 ≤ 2*n)
    (wide : Enough (2*c+6) (d+1) (2*n)) :
    ∃ f : Fin d → X, Injective f ∧ OneProfile d f ∧
      (∀ i, (Hole (f i) (2*n+3) ∧ Rise (f i) (inside 0)) ∧ Prepared (2*n+2) (f i)) ∧ ∀ i, f i ∉ Set.range U := by
  obtain ⟨u,inj,h⟩ := large_class (by omega) wide
  have one : Nonempty (Keys (2*c+6) (2*n)) := ⟨key _ _ baseline⟩
  have small (x : X) (i) (e : U x = u i) : Thin (2*c+6) x (2*n+1) :=
    up a n (by rw [e]; exact (h i).1.1)
  obtain ⟨g,ig,away⟩ := misses (d:=d) u inj U (key (2*c+6) (2*n))
    (fun x y i j f t => determined (by omega) cut (small x i f) (small y j t)) (by simp)
  refine ⟨u ∘ g,inj.comp ig,?_,fun i => h _,away⟩
  exact fun i j => same_stream (h (g i)).1.1 (h (g j)).1.1 (h _).1.2 (h _).1.2


theorem many_starts {c : ℕ} (a : KeepB U c) (d : ℕ) :
    ∃ f : Fin d → X, Injective f ∧ OneProfile d f ∧ ∀ i j, U (f i) = U (f j) := by
  let n := 16*(d*radix (site (2*c+6))+1)
  obtain ⟨f,r,h,_,same⟩ := collapse_at a d (n+c+3) (by omega) (interval (show n ≤ 2*(n+c+3)+1+2 by omega))
  exact ⟨f,r,h,same⟩

theorem many_absent {c : ℕ} (a : ReflectB U c) (d : ℕ) :
    ∃ f : Fin d → X, Injective f ∧ OneProfile d f ∧ ∀ i, f i ∉ Set.range U := by
  let m := 16*((d+1)*radix (site (2*c+6))+1)
  obtain ⟨g,t,j,_,miss⟩ := missing_at a d (m+c+3) (by omega) (interval (show m ≤ 2*(m+c+3)+2 by omega))
  exact ⟨g,t,j,miss⟩

/-- The same one-command law has arbitrarily large exact collisions and
arbitrarily many unavailable endpoints, without any continuity hypothesis. -/
theorem unbounded (a : Law U) (o : Returns U refFee) (d : ℕ) :
    (∃ f : Fin d → X, Injective f ∧ OneProfile d f ∧ ∀ i j, U (f i) = U (f j)) ∧
    (∃ g : Fin d → X, Injective g ∧ OneProfile d g ∧ ∀ i, g i ∉ Set.range U) := by
  obtain ⟨keep,reflect⟩ := from_returns a o 0
  exact ⟨many_starts keep d,many_absent reflect d⟩

end
end D0.Condensed.Exchange.Layers

/- NoBackup -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {U : Act}

theorem hidden_collision {Z : Type} [Fintype Z] {c : ℕ} (a : KeepB U c) (tag : X → Z) :
    ∃ x y, x ≠ y ∧ tag x = tag y ∧ beta x = beta y ∧ tap x = tap y ∧ U x = U y := by
  obtain ⟨f,inj,same,eq⟩ := many_starts a (Fintype.card Z + 1)
  have no : ¬ Injective (tag ∘ f) := by
    intro hi
    have := Fintype.card_le_of_injective _ hi
    rw [Fintype.card_fin] at this
    omega
  unfold Injective at no
  push Not at no
  obtain ⟨i,j,e,ne⟩ := no
  exact ⟨f i,f j,mt (@inj i j) ne,e,(same i j).1,(same i j).2,eq i j⟩

theorem continuous_collision {Z : Type} [TopologicalSpace Z] [DiscreteTopology Z]
    {c : ℕ} (a : KeepB U c) (tag : X → Z) (cont : Continuous tag) :
    ∃ x y, x ≠ y ∧ tag x = tag y ∧ beta x = beta y ∧ tap x = tap y ∧ U x = U y := by
  letI := (isCompact_range cont).finite_of_discrete.fintype
  obtain ⟨x,y,ne,e,a,b,u⟩ := hidden_collision a (Set.rangeFactorization tag)
  exact ⟨x,y,ne,congrArg Subtype.val e,a,b,u⟩

theorem readings {x y : X} (f : beta x = beta y) (t : tap x = tap y)
    (u : U x = U y) : (fun n => sight U n x) = (fun n => sight U n y) := by
  let linked := fun q v : Frame => q.second = v.second ∧ beta q.input = beta v.input ∧
    tap q.input = tap v.input ∧ U q.input = U v.input
  have step (q v : Frame) (h : linked q v) : linked (Port.tick U q) (Port.tick U v) := by
    obtain ⟨p,b,s,m⟩ := h
    by_cases g : beta q.input 0 = false
    · have r : beta v.input 0 = false := b ▸ g
      cases z : v.second <;>
        simp [linked,Port.tick,g,r,p,z,b,s,m]
    · have r : beta v.input 0 ≠ false := by rwa [← b]
      simp [linked,Port.tick,g,r,m]
  have moves (n : ℕ) : linked ((Port.tick U)^[n] (beginAt x)) ((Port.tick U)^[n] (beginAt y)) := by
    induction n with
    | zero => exact ⟨rfl,f,t,u⟩
    | succ n ih => rw [iterate_succ_apply',iterate_succ_apply']; exact step _ _ ih
  funext n
  obtain ⟨p,b,s,_⟩ := moves n
  simp only [sight,view,liftFrame,full,image_first,image_second,p,b,s]

/-- Supply the *entire* successor, side data on any chosen initial
level, both full streams, all exact torus observations and a finite tag
from an arbitrary encoder. The initial archive still cannot be recovered. -/
theorem no_backup {c : ℕ} (a : KeepB U c) (K l : ℕ)
    (tag : X → Fin K)
    (decode : X → ArchivePoints l → History → History → (ℕ → Torus2) → Fin K → X) :
    ¬ ∀ x, decode (U x) (archiveStageProj l x) (beta x) (tap x) (fun n => sight U n x) (tag x) = x := by
  intro ok
  obtain ⟨x,y,ne,eq,f,t,u⟩ := hidden_collision a (fun x => (archiveStageProj l x,tag x))
  have same := readings f t u
  have ex := ok x
  obtain ⟨p,q⟩ := Prod.mk.inj eq
  rw [u,p,f,t,same,q,ok] at ex
  exact ne ex.symm


theorem no_injection {c : ℕ} (a : KeepB U c) : ¬ Injective U := by
  obtain ⟨x,y,e,_,_,_,u⟩ := hidden_collision a (fun _ => ())
  exact fun inj => e (inj u)

theorem no_surjection {c : ℕ} (a : ReflectB U c) : ¬ Surjective U := by
  obtain ⟨g,_,_,away⟩ := many_absent a 1
  exact fun onto => away 0 (onto _)

/-- Keep all public first-port replies. A reversible operation must
then corrupt the second port arbitrarily late, in both directions. -/
theorem forced_flips (a : Law U) (e : Bijective U) (c : ℕ) :
    (∃ x i, c ≤ i ∧ tap x i = false ∧ tap (U x) (i+1) = true) ∧
    (∃ y j, c ≤ j ∧ tap y j = true ∧ tap (U y) (j+1) = false) := by
  constructor
  · by_contra! bad
    refine no_injection (c:=c) (U:=U) ⟨?_,?_⟩ e.1
    · intro x i _ h
      rw [a]; exact h
    · intro x i l h
      exact Bool.eq_false_of_not_eq_true (bad x i l h)
  · by_contra! bad
    refine no_surjection (c:=c) (U:=U) ⟨?_,?_⟩ e.2
    · intro x i _ h
      rw [a] at h; exact h
    · intro x i l h
      exact Bool.eq_false_of_not_eq_true (fun t => bad x i l t h)

theorem alternatives (a : Law U) (o : Returns U refFee) :
    ¬ Injective U ∧ ¬ Surjective U ∧
      (∀ x h w, ask U refFee h x w = ask (save false) refFee h x w) ∧
      Bijective (save false) ∧ ¬ Returns (save false) refFee := by
  have ⟨k,r⟩ := from_returns a o 0
  exact ⟨no_injection k,no_surjection r,indistinguishable a (visible false),
    (motion false).bijective,fun keep =>
      no_injection (from_returns (visible false) keep 0).1 (motion false).injective⟩

end
end D0.Condensed.Exchange.Layers

/- TowerRate -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

/-- The lower bound at displacement s exceeds 2^(136·2^s)
possible initial coordinates for a single successor. -/
def limit (s : ℕ) := 2^(136*2^s)
def factor (n : ℕ) := 5*((n+1)*radix (site 6)+1)

theorem factor_lower (s : ℕ) : factor (limit s) ≤ stage (7+s)+2 := by
  induction s with
  | zero => decide
  | succ s ih =>
    rw [show 7+(s+1) = (7+s)+1 by omega,stage]
    have next : limit (s+1) = (limit s)^2 := by
      rw [limit,pow_succ (2:ℕ) s,← mul_assoc,limit,pow_mul]
    have small (a b : ℕ) : 5*((a^2+1)*(b+1)+1) ≤ (5*((a+1)*(b+1)+1))^2 := by
      ring_nf; omega
    have t : factor (limit s ^ 2) ≤ (factor (limit s))^2 := by
      rw [factor,factor]
      have z : 0 < radix (site 6) := by decide
      obtain ⟨v,e⟩ := Nat.exists_eq_add_of_le (show 1 ≤ radix (site 6) from z)
      rw [e,add_comm 1 v]
      exact small _ _
    rw [next]
    exact (t.trans (Nat.pow_le_pow_left ih 2)).trans (by omega)

theorem two_ratios (s : ℕ) :
    Enough 6 (limit s+1) (2*(6+s)+1) ∧ Enough 6 (limit s+1) (2*(6+s)) := by
  let x := stage (7+s)+2
  let b := (limit s+1)*radix (site 6)+1
  have l : 5*b ≤ x := factor_lower s
  have big : 4 ≤ x := by
    unfold x
    have h : 7+s ≤ stage (7+s) := stage_strict.id_le _
    omega
  have e : site (2*(6+s)+1+2) = x^3 := by
    rw [show 2*(6+s)+1+2=2*(7+s)+1 by omega,odd,inside]
  have f : site (2*(6+s)+1+3) = (x^2+4)^2+1 := by
    rw [show 2*(6+s)+1+3=2*((7+s)+1) by omega,even,threshold,stage]
  have g : site (2*(6+s)+2) = x^2+1 := by
    rw [show 2*(6+s)+2=2*(7+s) by omega,even,threshold]
  have small : 4*b ≤ 5*b := by omega
  constructor
  · unfold Enough
    rw [e,f]
    apply (Nat.mul_le_mul_right (x^3+1) (small.trans l)).trans
    have sq : x ≤ x^2 := by nlinarith
    ring_nf; omega
  · unfold Enough
    rw [g,show 2*(6+s)+3 = 2*(6+s)+1+2 by omega,e]
    have fit : 4*(x^2+1+1) ≤ 5*x^2 := by
      have : 4^2 ≤ x^2 := Nat.pow_le_pow_left big _
      omega
    have t := Nat.mul_le_mul_left b fit
    have v := Nat.mul_le_mul_right (x^2) l
    change 4*b*(x^2+1+1) ≤ x^3
    nlinarith

end
end D0.Condensed.Exchange.Layers

/- Spike -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {U : Act}

def spike (n : ℕ) : History := fun i => decide (i=n)

theorem single_letter {x : X} {n : ℕ} (h : Hole x (2*n)) (low : Rise x (inside 0)) :
    beta x = spike n ∧ tap x = allB := by
  constructor
  · funext i
    have z := (future x i).symm.trans (h _)
    by_cases e : i = n
    · have f : beta x i ≠ false := fun h => z.mp h (by omega)
      rw [Bool.eq_true_of_not_eq_false f]; simp [spike,e]
    · rw [z.mpr (by omega)]
      simp [spike,e]
  · funext i
    cases i with
    | zero => exact (tap_rise _ _).mpr low
    | succ i => exact (older _ _).mp ((h _).mpr (by omega))

theorem single_old {x : X} {n : ℕ} (h : Hole x (2*n+1)) (low : Rise x (inside 0)) :
    beta x = allB ∧ tap x = spike (n+1) := by
  constructor
  · funext i
    exact (future _ _).mp ((h _).mpr (by omega))
  · funext i
    cases i with
    | zero => simp [spike,(tap_rise _ _).mpr low]
    | succ i =>
      have z := (older x i).symm.trans (h _)
      by_cases e : i = n
      · have f : tap x (i+1) ≠ false := fun h => z.mp h (by omega)
        rw [Bool.eq_true_of_not_eq_false f]; simp [spike,e]
      · rw [z.mpr (by omega)]
        simp [spike,e]

/-- The erased distinction occurs at a specific finite original level.
Every lower level up through the preceding tap agrees. -/
theorem loss_rate (a : KeepB U 0) (s : ℕ) :
    ∃ f : Fin (limit s+1) → X,
      Injective (fun i => archiveStageProj (threshold (8+s)) (f i)) ∧
      (∀ i, archiveStageProj (inside (8+s)) (f i) = archiveStageProj (inside (8+s)) baseline) ∧
      (∀ i, beta (f i) = spike (8+s) ∧ tap (f i) = allB) ∧
      ∀ i j, U (f i) = U (f j) := by
  obtain ⟨f,r,_,h,u⟩ := collapse_at a (limit s+1) (6+s) (by omega) (two_ratios s).1
  have pos : 2*(6+s)+1+2 = 2*(7+s)+1 := by omega
  have last : 2*(6+s)+1+3 = 2*(8+s) := by omega
  refine ⟨f,?_,?_,?_,u⟩
  · intro i j e
    apply r
    apply finite_witness (h i).2 (h j).2
    rw [show 2*(6+s)+1+2+1 = 2*(8+s) by omega,even]
    exact e
  · intro i
    have e := common (h i).2
    rw [pos,odd,show 7+s+1=8+s by omega] at e
    exact e
  · intro i
    have k := (h i).1
    rw [last] at k
    exact single_letter k.1 k.2

theorem omission_rate (a : ReflectB U 0) (s : ℕ) :
    ∃ g : Fin (limit s) → X, Injective (fun i => archiveStageProj (inside (8+s)) (g i)) ∧
      (∀ i, beta (g i) = allB ∧ tap (g i) = spike (8+s)) ∧
      ∀ i, g i ∉ Set.range U := by
  obtain ⟨g,r,_,h,u⟩ := missing_at a (limit s) (6+s) (by omega) (two_ratios s).2
  refine ⟨g,?_,?_,u⟩
  · intro i j e
    apply r
    apply finite_witness (h i).2 (h j).2
    rw [show 2*(6+s)+2+1 = 2*(7+s)+1 by omega,odd,show 7+s+1=8+s by omega]
    exact e
  · intro i
    have k := (h i).1
    rw [show 2*(6+s)+3 = 2*(7+s)+1 by omega] at k
    have f := single_old k.1 k.2
    rwa [show 7+s+1=8+s by omega] at f

end
end D0.Condensed.Exchange.Layers

/- PriceOfLoss -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {U : Act}

/-- A bounded backup fails already for ONE finite initial coordinate.
The grader receives both infinite answer streams, the entire final
archive, the preceding tap level, and all exact measured torus points. -/
theorem finite_loss (a : KeepB U 0) (s : ℕ) (tag : X → Fin (limit s))
    (read : X → History → History → ArchivePoints (inside (8+s)) →
      (ℕ → Torus2) → Fin (limit s) → ArchivePoints (threshold (8+s))) :
    ∃ x, beta x = spike (8+s) ∧ tap x = allB ∧
      read (U x) (beta x) (tap x) (archiveStageProj (inside (8+s)) x)
        (fun n => sight U n x) (tag x) ≠ archiveStageProj (threshold (8+s)) x := by
  obtain ⟨f,dist,low,obs,finish⟩ := loss_rate a s
  have no : ¬ Injective (tag ∘ f) := by
    intro e
    have := Fintype.card_le_of_injective _ e
    simp only [Fintype.card_fin] at this
    omega
  unfold Injective at no
  push Not at no
  obtain ⟨i,j,e,ne⟩ := no
  have t : tag (f i) = tag (f j) := e
  have u := (obs i).1.trans (obs j).1.symm
  have v := (obs i).2.trans (obs j).2.symm
  have lower := (low i).trans (low j).symm
  have same := readings u v (finish i j)
  by_contra! bad
  have both := bad (f i) (obs i).1 (obs i).2
  rw [finish i j,u,v,lower,same,t,bad (f j) (obs j).1 (obs j).2] at both
  exact ne (dist both.symm)

/-- The finite packet recovers the forward answers despite irreversible
loss of a hidden coordinate in the very same experiment. -/
theorem simultaneous (a : Law U) (t : RoundTrip U refFee) (s : ℕ) :
    ∃ f : Fin (limit s+1) → X,
      Injective (fun i => archiveStageProj (threshold (8+s)) (f i)) ∧
      (∀ i j, U (f i) = U (f j)) ∧
      (∀ i j, Same U refFee (f i) (f j) ∧ Same U refFee (turn (f i)) (turn (f j))) ∧
      (∀ i j n, sight U n (f i) = sight U n (f j)) ∧
      ∀ i h (hh : 4 ≤ h) (w : Commands),
        let q := (Port.tick U)^[whenRead h] (beginAt (f i))
        gridRead h (give h (lower (f i) h).val)
          (gauge h hh q.second (lower q.input (lengthAt h)).val) w =
          some (ask U refFee h (f i) w) := by
  obtain ⟨f,dist,_,obs,finish⟩ := loss_rate (from_returns a t.1 0).1 s
  have A (i j) := (obs i).1.trans (obs j).1.symm
  have B (i j) := (obs i).2.trans (obs j).2.symm
  refine ⟨f,dist,finish,?_,fun i j n => congrFun (readings (A i j) (B i j) (finish i j)) n,
    fun i _ hh => raw_read hh a (force_transfer a t) (f i)⟩
  intro i j
  rw [same_iff a,same_iff a,first_turn,first_turn]
  exact ⟨A i j,B i j⟩

theorem from_finite_checks
    {k m w k' m' l : ℕ} {C : Trial.Board k m} {G : Trial.Outputs k m w}
    {A : Wire.Board k' m'} {B : Wire.Gates k' m' l} {d : Charge}
    {S : Lab.Setup k'} {b : Lab.Instrument k'} {P : List (Wire.Visit k')}
    {L : List (Trial.Row k)} {f : Trial.Log k w}
    (front : Wire.Runs S A B U d) (first : Wire.Packet S U d l P b)
    (win : Wire.judge A l P b = true) (back : Trial.Fits C G U)
    (second : Trial.Evidence C U d L f) (pass : Trial.check C L f = true) (s : ℕ) :
    (∃ g : Fin (limit s+1) → X,
      Injective (fun i => archiveStageProj (threshold (8+s)) (g i)) ∧
      ∀ i j, U (g i) = U (g j)) ∧ ¬ Surjective U := by
  obtain ⟨rfl,a,t⟩ := Trial.two_checks front first win back second pass
  obtain ⟨g,z,u,_⟩ := simultaneous a t s
  exact ⟨⟨g,z,u⟩,(alternatives a t.1).2.1⟩

theorem at_eight :
    ∃ f : Fin (2^136 + 1) → X,
      Injective (fun i => archiveStageProj (threshold 8) (f i)) ∧
      (∀ i, beta (f i) = spike 8 ∧ tap (f i) = allB) ∧
      ∀ i j, drive (f i) = drive (f j) := by
  have back := (comparisons_iff drive_first).mpr drive_second
  obtain ⟨f,z,_,q,u⟩ := loss_rate (from_returns drive_first back.1 0).1 0
  exact ⟨f,z,q,u⟩

end
end D0.Condensed.Exchange.Layers

/- TwoIntegers -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

/-- Two concrete archives. After index 18 repeat the same integer. -/
def firstNumber : Sheet 1 := ⟨87617,by decide⟩
def otherNumber : Sheet 1 := ⟨109072,by decide⟩

theorem quiet_tap (v : Sheet 1) (i : ℕ) (e : 1 ≤ i) :
    tap (sample 1 v) i = true := by
  have low := (stage_strict.monotone e).trans (space i).1
  rw [tap,sample_proj,decide_eq_true_eq]
  simp only [project,dif_pos (low.trans (Nat.le_succ _))]
  exact lt_of_lt_of_le v.isLt (more_slots.monotone low)

theorem at_number (v : Sheet 1) (j : ℕ) (width : 7 ≤ j) (lt : j < 17)
    (sum : v.val = 4096 + radix j) (small : v.val < radix (j+1)) :
    mark (sample 1 v) = ⟨0,by decide⟩ ∧ beta (sample 1 v) = allA ∧
      tap (sample 1 v) = put false allA := by
  let x := sample 1 v
  have start : level x 18 = v.val := congrArg Fin.val (sample_at 1 v)
  have high : level x (j+1) = v.val :=
    quiet (x:=x) (show j+1 ≤ 18 by omega) small start
  have enough : 4096 < radix j := lt_of_lt_of_le (by decide : 4096 < radix 7)
    (more_slots.monotone width)
  have at_j := mod_step x j
  rw [high,sum,Nat.add_mod_right,Nat.mod_eq_of_lt enough] at at_j
  have old : level x 7 = 4096 := quiet (x:=x) width (by decide : 4096 < radix 7) at_j.symm
  have zero := mod_step x 6
  rw [old] at zero
  have z : level x 6 = 0 := zero.symm
  refine ⟨Fin.ext (quiet (x:=x) (show stage 0 ≤ 6 by decide) (by decide : 0 < slots (stage 0)) z),?_,?_⟩
  · funext i
    cases i with
    | zero =>
      rw [beta_at,sample_at]
      exact decide_eq_true (small.trans_le (more_slots.monotone (show j+1 ≤ threshold 0 from lt)))
    | succ i => exact sample_tail 1 v _ (by omega)
  · funext i
    cases i with
    | zero => exact (tap_rise _ _).mpr (show radix 6 ≤ level x 7 by rw [old]; decide)
    | succ i => exact quiet_tap v _ (by omega)

theorem explicit_pair :
    let x := sample 1 firstNumber
    let y := sample 1 otherNumber
    archiveStageProj 18 x ≠ archiveStageProj 18 y ∧
    beta x = beta y ∧ tap x = tap y ∧ drive x = drive y ∧
    (archiveStageProj (stage 2) (drive x)).val = 18974736 := by
  obtain ⟨a,b,c⟩ := at_number firstNumber 15 (by decide) (by decide) rfl (by decide)
  obtain ⟨i,j,k⟩ := at_number otherNumber 16 (by decide) (by decide) rfl (by decide)
  refine ⟨?_,b.trans j.symm,c.trans k.symm,?_,?_⟩
  · intro eq
    change archiveStageProj (stage 1) _ = archiveStageProj (stage 1) _ at eq
    rw [sample_at,sample_at] at eq
    exact (by decide : firstNumber ≠ otherNumber) eq
  · simp only [drive,a,b,c,i,j,k]
  · change (lower (drive (sample 1 firstNumber)) 2).val = _
    rw [drive,a,b,c,load_level,← raw_ok]
    rfl

end
end D0.Condensed.Exchange.Layers

/- Approximate -/
namespace D0.Condensed.Exchange.Layers
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

/-- Arbitrarily accurate finite tests do not force a common reversible
realization. Use a complete archive code only for this existence proof. -/
noncomputable def bitsOf (x : X) (i : ℕ) :=
  decide (level x (Nat.unpair i).1 = (Nat.unpair i).2)

theorem coded : Injective bitsOf := by
  intro x y e
  apply archiveHomeomorph.injective
  apply Subtype.ext
  funext j
  apply Fin.ext
  have t := congrFun e (Nat.pair j (level y j))
  simpa [bitsOf] using t

noncomputable def carry (n : ℕ) (s : History) (x : X) :=
  prepend (prefixOf n s) (bitsOf x)

theorem retained (n : ℕ) (s : History) (x : X) : Agree n (carry n s x) s := by
  induction n generalizing s with
  | zero => exact agree_zero _ _
  | succ k ih =>
    rw [carry,prefix_cons,prepend]
    intro i h
    cases i with
    | zero => rfl
    | succ i => exact ih (drop s) i (by omega)

theorem embedded {n : ℕ} {s t : History} {x y : X} (h : carry n s x = carry n t y) : x = y := by
  have e (s : History) (x : X) (i : ℕ) : carry n s x (n+i) = bitsOf x i := by
    simpa only [prefixOf,List.length_ofFn,carry] using Lab.at_prefix (prefixOf n s) (bitsOf x) i
  apply coded
  funext i
  rw [← e s x i,h,e]

/-- All first-port replies are exact. Any fixed initial part of the
second-port transfer can also be kept by a set-theoretic bijection. -/
theorem first_exact (n : ℕ) :
    ∃ V : Act, Bijective V ∧ Law V ∧ ∀ x, Agree (n+1) (tap (V x)) (put (beta x 0) (tap x)) := by
  let f (x : X) := loadPair (mark x,drop (beta x),put (beta x 0) (carry n (tap x) x))
  let g (y : X) := loadPair (mark y,put (tap y 0) (beta y),carry n (drop (tap y)) y)
  have inj : Injective f := by
    intro x y e
    have t := congrArg (fun z => drop (tap z)) e
    simp only [f,load_tap,drop_put] at t
    exact embedded t
  have other : Injective g := by
    intro x y e
    have t := congrArg tap e
    simp only [g,load_tap] at t
    exact embedded t
  let R (x y : X) := beta y = drop (beta x) ∧ tap y 0 = beta x 0 ∧ Agree n (drop (tap y)) (tap x)
  have one (x : X) : R x (f x) := by
    simp only [R,f,load_beta,load_tap,drop_put,put_zero,true_and]
    exact retained _ _ _
  have two (y : X) : R (g y) y := by
    simp only [R,g,load_beta,load_tap,drop_put,put_zero,true_and]
    exact fun i h => (retained _ _ _ i h).symm
  obtain ⟨V,b,p⟩ := Embedding.schroeder_bernstein_of_rel inj other R one two
  refine ⟨V,b,fun x => (p x).1,?_⟩
  intro x i le
  cases i with
  | zero => exact (p x).2.1
  | succ i => exact (p x).2.2 i (by omega)

/-- Similarly, exact transfer into the second port can coexist with
every original first-port program up to any fixed finite budget. -/
theorem second_exact (n : ℕ) :
    ∃ V : Act, Bijective V ∧ Forward V ∧ ∀ h ≤ n+1, SameAnswers V h := by
  let f (x : X) := loadPair (mark x,carry n (drop (beta x)) x,put (beta x 0) (tap x))
  let g (y : X) := loadPair (mark y,put (tap y 0) (carry n (beta y) y),drop (tap y))
  have inj : Injective f := by
    intro x y e
    have t := congrArg beta e
    simp only [f,load_beta] at t
    exact embedded t
  have other : Injective g := by
    intro x y e
    have t := congrArg (fun z => drop (beta z)) e
    simp only [g,load_beta,drop_put] at t
    exact embedded t
  let R (x y : X) := tap y = put (beta x 0) (tap x) ∧ Agree n (beta y) (drop (beta x))
  have one (x : X) : R x (f x) := by
    simp only [R,f,load_beta,load_tap,true_and]
    exact retained _ _ _
  have two (y : X) : R (g y) y := by
    simp only [R,g,load_beta,load_tap,put_zero,put_drop,drop_put,true_and]
    exact fun i h => (retained _ _ _ i h).symm
  obtain ⟨V,b,p⟩ := Embedding.schroeder_bernstein_of_rel inj other R one two
  refine ⟨V,b,fun x => (p x).1,?_⟩
  intro h le
  apply (sameAnswers_iff _ _).mpr
  intro x
  apply cut_of_agree
  intro i hi
  have := cost_bounds (beta x 0)
  exact (p x).2 i (by omega)

end
end D0.Condensed.Exchange.Layers
