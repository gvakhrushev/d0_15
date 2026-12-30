import D0Clock

/- GoldenLine -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

/- The two bits are evaluated once on the whole raw future. -/
def Grid (x : ℝ) := ∃ a b : ℤ, x = a + b*r

theorem grid_step {x : ℝ} (h : Grid x) : Grid (r*x) := by
  obtain ⟨a,b,e⟩ := h
  refine ⟨b,a-b,?_⟩
  rw [e]
  push_cast
  linear_combination (b:ℝ) * r_law

theorem grid_add {x y : ℝ} (p : Grid x) (q : Grid y) : Grid (x+y) := by
  obtain ⟨a,b,e⟩ := p
  obtain ⟨c,d,t⟩ := q
  exact ⟨a+c,b+d,by rw [e,t]; push_cast; ring⟩

theorem root_grid : Grid r := ⟨0,1,by norm_num⟩

theorem grid_has {s : History} (h : Grid (z (drop s))) : Grid (z s) := by
  have e := (congrArg z (put_drop s)).symm
  rw [e]
  cases s 0
  · rw [z_B,sq,mul_assoc]
    exact grid_add root_grid (grid_step (grid_step h))
  · rw [z_A]
    exact grid_step h

def Reg (x : ℝ) := x = 0 ∨ x = 1 ∨ ¬ Grid x

theorem reg_drop (s : History) (ok : Reg (z s)) : Reg (z (drop s)) := by
  have e := (congrArg z (put_drop s)).symm
  rcases ok with a|b|n
  · left
    rw [a] at e
    cases h : s 0
    · rw [h,z_B] at e
      exact False.elim (by linarith [r_pos,mul_nonneg (sq_nonneg r) (z_nonneg (drop s))])
    · rw [h,z_A] at e
      exact (mul_eq_zero.mp e.symm).resolve_left r_pos.ne'
  · right; left
    rw [b] at e
    cases h : s 0
    · rw [h,z_B] at e
      apply mul_left_cancel₀ (pow_pos r_pos 2).ne'
      linarith [r_law]
    · rw [h,z_A] at e
      exact False.elim (by nlinarith [r_lt,r_pos,z_le_one (drop s)])
  · exact .inr (.inr (fun h => n (grid_has h)))

theorem zero_or_same (s t : History) (e : z s = z t) (a : s 0 = true) (b : t 0 = false) :
    z s = r := by
  have x := (congrArg z (put_drop s)).symm
  have y := (congrArg z (put_drop t)).symm
  rw [a,z_A] at x
  rw [b,z_B] at y
  linarith [mul_le_mul_of_nonneg_left (z_le_one (drop s)) r_pos.le,
    mul_nonneg (sq_nonneg r) (z_nonneg (drop t))]


theorem reg_first {s t : History} (ok : Reg (z s)) (e : z s = z t) : s 0 = t 0 := by
  have diff : z s ≠ r := by
    intro eq
    rw [eq] at ok
    rcases ok with zero|one|n
    · exact r_pos.ne' zero
    · exact r_lt.ne one
    · exact n root_grid
  cases a : s 0 <;> cases b : t 0
  · rfl
  · exact (diff (e.trans (zero_or_same _ _ e.symm b a))).elim
  · exact (diff (zero_or_same _ _ e a b)).elim
  · rfl

theorem reg_unique {s t : History} (ok : Reg (z s)) (e : z s = z t) : s = t := by
  funext j
  induction j generalizing s t with
  | zero => exact reg_first ok e
  | succ j ih =>
    have nextEq : z (drop s) = z (drop t) := by
      rw [← Records.undo_first,← Records.undo_first,reg_first ok e,e]
    exact ih (reg_drop s ok) nextEq

end
end D0.Condensed.Exchange.Four

/- TwoBits -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

open scoped Classical

def coeff (x : ℝ) : ℤ := if h : Grid x then h.choose_spec.choose else 0

theorem coeff_spec {x : ℝ} (h : Grid x) : x = (h.choose:ℝ) + coeff x*r := by
  rw [coeff,dif_pos h]
  exact h.choose_spec.choose_spec

theorem coeff_unique {a b c d : ℤ} (h : (a:ℝ) + b*r = c + d*r) : b = d := by
  by_contra ne
  apply (Real.goldenRatio_irrational.intCast_mul (sub_ne_zero.mpr ne)).ne_int (c-a+(b-d))
  rw [r_phi] at h
  push_cast
  linarith

theorem coeff_move {x y : ℝ} (a b : ℤ) (e : x-y = a + b*r) (h : Grid y) :
    Grid x ∧ coeff x = coeff y + b := by
  have t : x = ((h.choose + a : ℤ):ℝ) + ((coeff y + b : ℤ):ℝ)*r := by
    push_cast
    linarith [coeff_spec h]
  have ok : Grid x := ⟨_,_,t⟩
  exact ⟨ok,coeff_unique ((coeff_spec ok).symm.trans t)⟩

def tie (s : History) : Bool :=
  if z s = 0 then false else if z s = 1 then true else selectorBit s

def band (x : ℝ) := (decide (3*x ≤ 1),decide (3*x ≤ 2))

def bits (s : History) : Bool × Bool :=
  if Grid (z s) then (decide (coeff (z s) % 2 = 1),tie s) else band (z s)

theorem same_point {s t : History} (e : z s = z t) (same : bits s = bits t) : s = t := by
  by_cases h : Reg (z s)
  · exact reg_unique h e
  unfold Reg at h
  push Not at h
  have hit := congrArg Prod.snd same
  simp only [bits,← e,h.2.2,↓reduceIte,tie,h.1,h.2.1] at hit
  exact selector_injective (Prod.ext e hit)

theorem odd_move {s t : History} (a b : ℤ) (odd : b = 1 ∨ b = -1)
    (e : z s-z t = a + b*r) (wide : 1 < 3*(z s-z t)) : bits s ≠ bits t := by
  intro eq
  by_cases h : Grid (z t)
  · obtain ⟨u,v⟩ := coeff_move a b e h
    have he := congrArg Prod.fst eq
    simp only [bits,if_pos h,if_pos u,decide_eq_decide,v] at he
    omega
  · have notGrid : ¬ Grid (z s) := by
      intro g
      exact h (coeff_move (x:=z t) (y:=z s) (-a) (-b) (by push_cast; linarith) g).1
    have e₁ := congrArg Prod.fst eq
    have e₂ := congrArg Prod.snd eq
    simp only [bits,if_neg h,if_neg notGrid,band,decide_eq_decide] at e₁ e₂
    have x := z_le_one s
    have y := z_nonneg t
    by_cases low : 3*z t ≤ 1
    · linarith [e₁.mpr low]
    by_cases high : 3*z s ≤ 2
    · linarith
    linarith [not_imp_not.mpr e₂.mpr high]

theorem full_width {s t : History} (e : z s-z t = 1) : bits s ≠ bits t := by
  intro eq
  have one : z s = 1 := by linarith [z_le_one s,z_nonneg t]
  have zero : z t = 0 := by linarith
  have h0 : Grid 0 := ⟨0,0,by norm_num⟩
  have h1 : Grid 1 := ⟨1,0,by norm_num⟩
  have he := congrArg Prod.snd eq
  simp [bits,one,zero,h0,h1,tie] at he

theorem nearer {s t : History} (e : z s-z t = r) : bits s ≠ bits t :=
  odd_move 0 1 (.inl rfl) (by simpa using e) (by linarith [r_bounds])

theorem smaller_gap {s t : History} (e : z s-z t = r^2) : bits s ≠ bits t :=
  odd_move 1 (-1) (.inr rfl) (by push_cast; linarith [r_law]) (by linarith [r_bounds,r_law])

/-- These labels use no part of the unknown past. -/
theorem bits_force {w v : Word} (e : torusCode w = torusCode v)
    (same : bits (raw w) = bits (raw v)) : raw w = raw v := by
  have key : z (raw w)-z (raw v) = r * (posCoord w-posCoord v) := by
    rw [p_raw,p_raw,mul_sub]
  rcases exact_shifts e with ⟨p,_⟩|⟨p,_⟩|⟨p,_⟩|⟨p,_⟩|⟨p,_⟩|⟨p,_⟩|⟨p,_⟩
  · exact same_point (by rw [p,mul_zero] at key; linarith) same
  · exact (nearer (by rw [key,p,mul_one]) same).elim
  · exact (nearer (by rw [p] at key; linarith) same.symm).elim
  · exact (smaller_gap (by rw [key,p,sq]) same).elim
  · exact (smaller_gap (by rw [p] at key; linarith) same.symm).elim
  · exact (full_width (by rw [key,p,r_mul_phi]) same).elim
  · exact (full_width (by rw [p] at key; linarith [r_mul_phi]) same.symm).elim

end
end D0.Condensed.Exchange.Four

/- Corner -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

def Q (t : History) := negCoord (join allA t)
theorem rear (s t : History) : negCoord (join s t) = Q t := by
  unfold Q negCoord
  apply tsum_congr
  intro n
  have e := congrFun ((join_back s t).trans (join_back allA t).symm) n
  unfold TorusDecoder.past at e
  simp only [bit,e]

theorem rear_A (t : History) : Q (put true t) = -r*Q t := by
  rw [Q,← advance_A,negCoord_shift,bit,front_bit,put_zero,rear]
  change -r * (if (!true) = true then 1 else 0) + _ = _
  simp

theorem rear_B (t : History) : Q (put false t) = r^2*(1+Q t) := by
  have mid : (shift (join (put false allA) t)).val 0 = false := by
    have e := future_shift (join (put false allA) t)
    rw [join_front,shift_B] at e
    exact congrArg (fun u : GoldenSFT => u.val 0) e
  rw [Q,← advance_B,negCoord_shift,negCoord_shift,bit,bit,mid,front_bit,put_zero,rear]
  change -r * (if false = true then 1 else 0) +
    -r * (-r * (if (!false) = true then 1 else 0) + -r * Q t) = _
  simp only [Bool.not_false,if_true,Bool.false_eq_true,if_false]
  ring

theorem rear_all : Q allB = r := by
  have h := rear_B allB
  have e : put false allB = allB := by funext i; cases i <;> rfl
  rw [e] at h
  apply mul_left_cancel₀ r_pos.ne'
  linear_combination h + Q allB * r_law

def twin (i : Bool) := if i then put true allB else put false allA
theorem twin_letter (i : Bool) : twin i 0 = i := by cases i <;> rfl
theorem twin_equal (i : Bool) : z (twin i) = r := by cases i <;> simp [twin]

def rearTwin (i : Bool) := put i (put true allB)
theorem rear_equal (i : Bool) : Q (rearTwin i) = r^3 := by
  cases i
  · rw [rearTwin,rear_B,rear_A,rear_all]
    linear_combination -r^2*r_law
  · rw [rearTwin,rear_A,rear_A,rear_all]; ring

theorem common_rear {s t : History} (e : Q s = Q t) (a : Bool) : Q (put a s) = Q (put a t) := by
  cases a <;> simp only [rear_A,rear_B,e]

def fourFront (p : Bool × Bool) :=
  if p.1 then put true (put true (twin p.2)) else put false (twin p.2)
def fourPast (i : Bool) := if i then allB else put true allB
def corner (p : Bool × Bool) := join (fourFront p) (fourPast p.1)
theorem front_values (p : Bool × Bool) :
    posCoord (corner p) = r^2 + (if p.1 then 0 else 1) := by
  apply mul_left_cancel₀ r_pos.ne'
  rw [← p_raw,corner,join_raw,fourFront]
  cases e : p.1 <;> simp only [Bool.false_eq_true,if_false,if_true,z_A,z_B,twin_equal] <;> ring

theorem back_values (p : Bool × Bool) :
    negCoord (corner p) = r - (if p.1 then 0 else 1) := by
  rw [corner,rear,fourPast]
  cases e : p.1 <;> simp only [Bool.false_eq_true,if_false,if_true,rear_A,rear_all] <;>
    linarith [r_law]

theorem same_corner (p : Bool × Bool) :
    torusCode (corner p) = torusCode (corner (true,true)) := by
  apply (lattice_iff _ _).2
  refine ⟨0,if p.1 then 0 else 1,?_⟩
  rw [front_values,front_values,back_values,back_values]
  cases h : p.1 <;> simp

theorem cut_corner (p : Bool × Bool) :
    cut 3 (raw (corner p)) = if p.1 then [true,true,p.2] else [false,p.2] := by
  rw [corner,join_raw,fourFront]
  cases h : p.1 <;> cases k : p.2 <;> simp [cut_succ,twin_letter,cost]

theorem corner_inj {h : ℕ} (le : 3 ≤ h) : Injective (fun p => block h (corner p)) := by
  intro p q eq
  change block h (corner p) = block h (corner q) at eq
  have e : cut 3 (raw (corner p)) = cut 3 (raw (corner q)) :=
    coarsen le (by rw [← unpack_block,← unpack_block,eq])
  rw [cut_corner,cut_corner] at e
  obtain ⟨a,b⟩ := p
  obtain ⟨c,d⟩ := q
  cases a <;> cases c <;> simp_all

end
end D0.Condensed.Exchange.Four

/- AllFutures -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {U : Act} {h K : ℕ} {A : ℕ → Act} {ε : ℝ}

theorem force_distinct {J : Type} [Fintype J] (law : VisibleDeletion U h)
    (b : X → Fin K) (ok : AtBudget U h ε b) (he : 0 ≤ ε) (g : J → Word)
    (t : Torus2) (all : ∀ i, torusCode (g i) = t)
    (apart : Injective (fun i => block h (g i))) : Fintype.card J ≤ K := by
  obtain ⟨d,e⟩ := force_block law ok
  have readback (i : J) := e (g i) t
    (show Error ε (g i) t from (near_zero.mpr (all i)).mono he)
  have inj : Injective (fun i => b (embed (raw (g i)))) := by
    intro i j hit
    apply apart
    change block h (g i) = block h (g j)
    rw [← readback,← readback,show b (embed (raw (g i))) = _ from hit]
  simpa using Fintype.card_le_of_injective _ inj

theorem four_needed (law : VisibleDeletion U h) (hh : 3 ≤ h) (he : 0 ≤ ε)
    {b : X → Fin K} (ok : AtBudget U h ε b) : 4 ≤ K := by
  simpa using force_distinct law b ok he corner _ same_corner (corner_inj hh)

def twoRead (i : Bool × Bool) (y : Torus2) : History :=
  letI : Nonempty Word := ⟨fromRaw allA⟩
  raw (Function.invFun (fun w : Word => (bits (raw w),torusCode w)) (i,y))

theorem exact_two (w : Word) : twoRead (bits (raw w)) (torusCode w) = raw w := by
  letI : Nonempty Word := ⟨fromRaw allA⟩
  let f := fun v : Word => (bits (raw v),torusCode v)
  obtain ⟨a,b⟩ := Prod.mk.inj (show f (Function.invFun f (f w)) = f w from
    Function.invFun_eq ⟨w,rfl⟩)
  exact bits_force b a

theorem two_block (h : ℕ) (w : Word) :
    takeBits h (code (twoRead (bits (raw w)) (torusCode w))) = block h w := by
  rw [exact_two,code_raw]; rfl

theorem not_cont : ¬ Continuous bits := by
  intro hc
  have e : Continuous (fun s => bits (raw (fromRaw s))) := by simpa using hc
  apply no_fixed_tag (fun w => bits (raw w)) e
  exact fun h => ⟨fun i y => takeBits h (code (twoRead i y)),two_block h⟩

theorem four_fixed (law : ∀ h, VisibleDeletion (A h) h) (le : 4 ≤ K) :
    ∃ b : X → Fin K, FixedPrograms A (fun _ => 0) b := by
  let g := Fintype.equivFin (Bool × Bool)
  have size : Fintype.card (Bool × Bool) ≤ K := by simpa
  let t (u : Bool × Bool) := Fin.castLE size (g u)
  have inj : Injective t := by
    intro i j h
    exact g.injective (Fin.ext (congrArg (fun a : Fin K => a.val) h))
  refine ⟨_,fixed_to_programs law (b := t ∘ bits) ?_⟩
  intro h
  refine ⟨fun i y => takeBits h (code (twoRead (invFun t i) y)),?_⟩
  intro w y e
  rw [Error,near_zero] at e
  simp only [← e,comp_apply,leftInverse_invFun inj _]
  exact two_block h w

theorem fixed_minimum (law : ∀ h, VisibleDeletion (A h) h) (K : ℕ) :
    (∃ b : X → Fin K, FixedPrograms A (fun _ => 0) b) ↔ 4 ≤ K := by
  constructor
  · rintro ⟨b,ok⟩
    exact four_needed (law 3) le_rfl le_rfl (ok 3)
  · exact four_fixed law

end
end D0.Condensed.Exchange.Four

/- FullFiber -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

open Filter

theorem backwards_cat : Injective torusCatMap := by
  intro x y
  induction x,y using Quotient.inductionOn₂ with
  | _ p q =>
    change toTorus2 (catMap p) = toTorus2 (catMap q) → toTorus2 p = toTorus2 q
    rw [toTorus2_eq_iff,toTorus2_eq_iff]
    rintro ⟨m,n,a,b⟩
    simp only [catMap] at a b
    exact ⟨n-m,m,by push_cast; linarith,a⟩

theorem pullback {w v : Word} (e : torusCode w = torusCode v) (n : ℕ) :
    torusCode (shiftInv^[n] w) = torusCode (shiftInv^[n] v) := by
  induction n with
  | zero => exact e
  | succ n ih =>
    apply backwards_cat
    rw [iterate_succ_apply',iterate_succ_apply',torusCatMap_torusCode,
      torusCatMap_torusCode,shift_shiftInv,shift_shiftInv]
    exact ih

theorem rewind_index (w : Word) (k : ℤ) (n : ℕ) :
    (shiftInv^[n] w).val k = w.val (k - n) := by
  induction n generalizing k with
  | zero => simp
  | succ n ih =>
    rw [iterate_succ_apply']
    change (shiftInv^[n] w).val (k-1) = _
    rw [ih]
    exact congrArg _ (by omega)

theorem rewind_separates (w v : Word) :
    ∀ᶠ n : ℕ in atTop, raw (shiftInv^[n] w) = raw (shiftInv^[n] v) → w = v := by
  by_cases e : w = v
  · exact Eventually.of_forall fun _ _ => e
  have some : ∃ k, w.val k ≠ v.val k := by
    by_contra! bad
    exact e (Subtype.ext (funext bad))
  obtain ⟨k,ne⟩ := some
  filter_upwards [eventually_ge_atTop (-k).toNat] with n hn
  intro eq
  have same := congrArg code eq
  rw [code_raw,code_raw] at same
  have hit := congrArg (fun u : GoldenSFT => u.val (k+n).toNat) same
  change (shiftInv^[n] w).val _ = (shiftInv^[n] v).val _ at hit
  rw [rewind_index,rewind_index,show ((k+n).toNat:ℤ)-n = k by omega] at hit
  exact (ne hit).elim

/-- Move any finite set of disagreements to nonnegative indices simultaneously. -/
theorem fiber_bound {I : Type} [Fintype I] (g : I → Word) (inj : Injective g)
    (same : ∀ i j, torusCode (g i) = torusCode (g j)) : Fintype.card I ≤ 4 := by
  have all : ∀ᶠ n : ℕ in atTop, ∀ i j, raw (shiftInv^[n] (g i)) = raw (shiftInv^[n] (g j)) →
      g i = g j := by
    simp only [eventually_all]
    exact fun i j => rewind_separates _ _
  obtain ⟨n,h⟩ := all.exists
  have codeInj : Injective (fun i => bits (raw (shiftInv^[n] (g i)))) := by
    intro i j eq
    exact inj (h i j (bits_force (pullback (same i j) n) eq))
  simpa using Fintype.card_le_of_injective _ codeInj

abbrev Fiber (t : Torus2) := { w : Word // torusCode w = t }

theorem finite_fiber (t : Torus2) : Finite (Fiber t) := by
  by_contra inf
  letI : Infinite (Fiber t) := ⟨inf⟩
  let e := Infinite.natEmbedding (Fiber t)
  have inj : Injective (fun i : Fin 5 => (e i.val).val) :=
    Subtype.val_injective.comp (e.injective.comp Fin.val_injective)
  have bound := fiber_bound _ inj (fun i j => (e i.val).property.trans (e j.val).property.symm)
  simp at bound

def orderFiber (t : Torus2) : Fiber t ↪ Fin 4 :=
  letI : Finite (Fiber t) := finite_fiber t
  letI := Fintype.ofFinite (Fiber t)
  let f := Fintype.equivFin (Fiber t)
  have le : Fintype.card (Fiber t) ≤ 4 :=
    fiber_bound Subtype.val Subtype.val_injective (fun i j => i.property.trans j.property.symm)
  ⟨fun w => Fin.castLE le (f w), fun _ _ e => f.injective (Fin.ext (congrArg (fun i : Fin 4 => i.val) e))⟩

def lost (w : Word) : Fin 4 := orderFiber (torusCode w) ⟨w,rfl⟩

theorem identifies {w v : Word} (h : torusCode w = torusCode v) (e : lost w = lost v) :
    w = v := by
  have back (v : Word) (y : Torus2) (e : torusCode v = y) :
      lost v = orderFiber y ⟨v,e⟩ := by subst y; rfl
  rw [back w _ h,back v _ rfl] at e
  exact congrArg Subtype.val ((orderFiber _).injective e)

end
end D0.Condensed.Exchange.Four

/- ArchiveFiber -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {I T J : Type} {K : ℕ} {f : I → T}

def Reconstruct (f : I → T) (K : ℕ) := ∃ (b : I → Fin K) (d : Fin K → T → I),
  ∀ i, d (b i) (f i) = i

theorem necessary [Fintype J] (ok : Reconstruct f K) (v : J → I) (inj : Injective v)
    (common : ∀ j l, f (v j) = f (v l)) : Fintype.card J ≤ K := by
  obtain ⟨b,d,e⟩ := ok
  have h : Injective (b ∘ v) := by
    intro j l eq
    exact inj ((e _).symm.trans (by rw [common j l,show b (v j) = b (v l) from eq,e]))
  simpa using Fintype.card_le_of_injective _ h

theorem sufficient [Nonempty I] [Fintype J] (b : I → J)
    (key : ∀ i l, f i = f l → b i = b l → i = l) (le : Fintype.card J ≤ K) :
    Reconstruct f K := by
  let u := Fintype.equivFin J
  let label (i : I) := Fin.castLE le (u (b i))
  let g (i : I) := (label i,f i)
  have h : Injective g := by
    intro i l eq
    have p := Prod.mk.inj eq
    exact key _ _ p.2 (u.injective (Fin.ext (congrArg (fun z : Fin K => z.val) p.1)))
  exact ⟨label,fun j y => invFun g (j,y),leftInverse_invFun h⟩

theorem corner_injective : Injective corner := by
  intro j l eq
  exact corner_inj (le_refl 3) (congrArg (block 3) eq)

theorem full_word (K : ℕ) : Reconstruct torusCode K ↔ 4 ≤ K := by
  letI : Nonempty Word := ⟨fromRaw allA⟩
  constructor
  · intro e
    simpa using necessary e corner corner_injective
      (fun j l => (same_corner j).trans (same_corner l).symm)
  · intro le
    exact sufficient lost (fun _ _ => identifies) (by simpa)

def readout (x : X) := torusCode (full x)
def receipt (x : X) := (mark x,lost (full x))
theorem receipt_ok (x y : X) (e : readout x = readout y) (p : receipt x = receipt y) :
    x = y := by
  obtain ⟨a,b⟩ := Prod.mk.inj p
  obtain ⟨u,v⟩ := join_unique (identifies e b)
  exact (assemble x).symm.trans (by rw [a,u,v,assemble])

abbrev Index := Sheet 0 × Bool × Bool
theorem index_size : Fintype.card Index = 1024 := by
  change Fintype.card (Fin 256 × Bool × Bool) = _
  simp

def fourPoint (j : Index) := point (j.1,fourFront j.2,fourPast j.2.1)

theorem corner_full (j : Index) : full (fourPoint j) = corner j.2 := by
  rw [full,fourPoint,beta_point,past_point]; rfl

theorem four_distinct : Injective fourPoint := by
  intro i j e
  have h := congrArg mark e
  simp only [fourPoint,mark_point] at h
  exact Prod.ext h (corner_injective ((corner_full _).symm.trans
    ((congrArg full e).trans (corner_full _))))

theorem same_projection (i j : Index) : readout (fourPoint i) = readout (fourPoint j) := by
  rw [readout,readout,corner_full,corner_full,same_corner i.2,same_corner j.2]

theorem exact_initial (K : ℕ) : Reconstruct readout K ↔ 1024 ≤ K := by
  letI : Nonempty X := ⟨embed allA⟩
  constructor
  · intro e
    rw [← index_size]
    exact necessary e _ four_distinct same_projection
  · intro le
    exact sufficient receipt receipt_ok (by change Fintype.card (Fin 256 × Fin 4) ≤ K; simpa)

theorem exact_frame (K : ℕ) : Reconstruct (fun q => torusCode (view q)) K ↔ 1024 ≤ K := by
  letI : Nonempty Frame := ⟨beginAt (embed allA)⟩
  constructor
  · intro e
    rw [← index_size]
    exact necessary e (beginAt ∘ fourPoint)
      ((show Injective beginAt from fun _ _ h => congrArg Frame.input h).comp four_distinct)
      same_projection
  · intro le
    refine sufficient (fun q => (mark q.input,lost (view q))) ?_ ?_
    · intro p q a b
      exact frame_unique (Prod.mk.inj b).1 (identifies a (Prod.mk.inj b).2)
    · change Fintype.card (Fin 256 × Fin 4) ≤ K
      simpa

end
end D0.Condensed.Exchange.Four

/- Stopped -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

def post (U : Act) (h : ℕ) (x : X) := readout (endpoint U h x)
abbrev move := save false
theorem move_inj : Injective move := (motion false).injective

theorem post_upper {U : Act} {h L K : ℕ} (ok : Capacity U h L) (large : 1024 * L ≤ K) :
    Reconstruct (post U h) K := by
  letI : Nonempty X := ⟨embed allA⟩
  obtain ⟨b,r⟩ := ok
  refine sufficient (fun x => (receipt (endpoint U h x),b x)) ?_ ?_
  · intro i j a t
    obtain ⟨p,q⟩ := Prod.mk.inj t
    exact rebuild_iff.mp r _ _ (receipt_ok _ _ a p) q
  · change Fintype.card ((Fin 256 × Fin 4) × Fin L) ≤ K
    simpa

theorem preimage_if_early (h : ℕ) (small : h < 2) : Surjective (endpoint move h) := by
  intro y
  match h with
  | 0 =>
    refine ⟨y,?_⟩
    rw [endpoint,steps,cut_zero]; rfl
  | 1 =>
    let x := Reversible.rewind false y
    refine ⟨x,?_⟩
    have := cost_bounds (beta x 0)
    rw [endpoint,steps,cut_succ,show 0+1-cost (beta x 0) = 0 by omega,cut_zero]
    exact save_undo _ _
  | _+2 => omega

theorem early_bound {K h : ℕ} (small : h < 2) (ok : Reconstruct (post move h) K) :
    1024 ≤ K := by
  letI : Nonempty X := ⟨embed allA⟩
  apply (exact_initial K).mp
  obtain ⟨b,d,e⟩ := ok
  let f := endpoint move h
  have q := rightInverse_invFun (show Surjective f from preimage_if_early h small)
  refine ⟨b ∘ invFun f,fun i y => f (d i y),fun x => ?_⟩
  have h₁ := e (invFun f x)
  change d _ (readout (f (invFun f x))) = _ at h₁
  rw [q x] at h₁
  exact (congrArg f h₁).trans (q x)

theorem pad_tail (n : ℕ) (t : History) : padA n (put true t) = padA (n+1) t := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg (put true) ih

theorem pad_inj (n : ℕ) : Injective (padA n) := by
  induction n with
  | zero => exact injective_id
  | succ n ih => exact fun _ _ e => ih (congrArg drop e)

theorem pad_rear {s t : History} (n : ℕ) (e : Q s = Q t) : Q (padA n s) = Q (padA n t) := by
  induction n with
  | zero => exact e
  | succ n ih => exact common_rear ih true

theorem first_at (n : ℕ) (s : History) : FirstB (padA n (put false s)) n := by
  induction n with
  | zero => exact ⟨rfl,fun _ h => False.elim (by omega)⟩
  | succ n ih =>
    refine ⟨ih.1,fun i h => ?_⟩
    cases i with
    | zero => rfl
    | succ i => exact ih.2 i (by omega)

theorem moved (z : Sheet 0) (s t : History) (n : ℕ) :
    move^[n+1] (point (z,padA n (put false s),t)) =
      point (z,s,put false (padA n t)) := by
  induction n generalizing t with
  | zero => simp [move,save,padA,stash,beta_point]
  | succ n ih =>
    rw [iterate_succ_apply]
    have h : move (point (z,padA (n+1) (put false s),t)) =
        point (z,padA n (put false s),put true t) := by
      simp [move,save,padA,stash,beta_point]
    rw [h,ih,pad_tail]

def before (n : ℕ) (j : Index) :=
  point (j.1,padA (n+1) (put false (twin j.2.1)),rearTwin j.2.2)
def after (n : ℕ) (j : Index) :=
  point (j.1,twin j.2.1,put false (padA (n+1) (rearTwin j.2.2)))

theorem after_injective (n : ℕ) : Injective (after n) := by
  intro i j e
  obtain ⟨a,b,c⟩ := (show i.1 = j.1 ∧ twin i.2.1 = twin j.2.1 ∧
      put false (padA (n+1) (rearTwin i.2.2)) =
      put false (padA (n+1) (rearTwin j.2.2)) by
    simpa only [Prod.mk.injEq] using point_injective e)
  apply Prod.ext a
  apply Prod.ext
  · simpa only [twin_letter] using congrFun b 0
  · exact congrFun (pad_inj _ (congrArg drop c)) 0

theorem same_after (n : ℕ) (i j : Index) : readout (after n i) = readout (after n j) := by
  apply (lattice_iff _ _).mpr
  refine ⟨0,0,?_,?_⟩
  · simp only [Int.cast_zero,mul_zero,add_zero,sub_eq_zero]
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw,← p_raw]
    simp only [full,after,join_raw,beta_point,twin_equal]
  · simp only [Int.cast_zero,mul_zero,sub_zero,sub_eq_zero,full,after,rear,past_point]
    exact common_rear (pad_rear _ ((rear_equal _).trans (rear_equal _).symm)) false

def pair (n : ℕ) (u : Index × Bool) :=
  if u.2 then before n u.1 else move (before n u.1)

theorem initial_B (n : ℕ) (j : Index) : FirstB (beta (before n j)) (n+1) := by
  rw [before,beta_point]
  exact first_at _ _

theorem common_end (n : ℕ) (u : Index × Bool) :
    endpoint move (n+2) (pair n u) = after n u.1 := by
  have p : endpoint move (n+2) (before n u.1) = after n u.1 := by
    rw [endpoint,steps,(two_lengths (initial_B n u.1)).1]
    exact moved _ _ _ _
  unfold pair
  split
  · exact p
  · exact (meet (visible false) _ _ (initial_B n u.1)).2.symm.trans p

theorem pairs_distinct (n : ℕ) : Injective (pair n) := by
  rintro ⟨i,a⟩ ⟨j,b⟩ e
  have h := congrArg (endpoint move (n+2)) e
  rw [common_end,common_end] at h
  have same : i = j := after_injective _ h
  subst j
  have ne := (meet (visible false) _ _ (initial_B n i)).1
  cases a <;> cases b <;> simp [pair,move,ne,Ne.symm ne] at e ⊢

/-- Counts all initial archives, not merely distinct visible replies. -/
theorem stopped_minimum (h K : ℕ) :
    Reconstruct (post move h) K ↔ (if h < 2 then 1024 else 2048) ≤ K := by
  constructor
  · intro ok
    match h with
    | 0 => exact early_bound (by decide) ok
    | 1 => exact early_bound (by decide) ok
    | n+2 =>
      have e := necessary ok _ (pairs_distinct n) (fun i j => by
        rw [post,post,common_end,common_end,same_after n i.1 j.1])
      rw [Fintype.card_prod,index_size,Fintype.card_bool] at e
      exact e
  · intro le
    apply post_upper ((budget_minimum (visible false) move_inj h _).mpr le_rfl)
    split_ifs at * <;> exact le

end
end D0.Condensed.Exchange.Four

/- Erased -/
namespace D0.Condensed.Exchange.Four
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

def attach (h : ℕ) (u : Fin (count h)) (x : X) :=
  point (mark x,prepend ((cutEquiv h).symm u).val (beta x),Reversible.past x)

theorem attach_cut (h : ℕ) (u : Fin (count h)) (x : X) :
    cut h (beta (attach h u x)) = ((cutEquiv h).symm u).val := by
  rw [attach,beta_point]
  change cut h (prepend _ _) = _
  generalize (cutEquiv h).symm u = v
  obtain ⟨_,s,rfl⟩ := v
  exact cut_prepend _ _ _

theorem attach_end (h : ℕ) (u : Fin (count h)) (x : X) :
    endpoint erase h (attach h u x) = x := by
  rw [endpoint,steps,attach_cut,attach,erasing,assemble]

theorem attached (h : ℕ) :
    Injective (fun p : Index × Fin (count h) => attach h p.2 (fourPoint p.1)) := by
  intro i j e
  change attach h i.2 (fourPoint i.1) = attach h j.2 (fourPoint j.1) at e
  have ix := congrArg (endpoint erase h) e
  rw [attach_end,attach_end] at ix
  apply Prod.ext (four_distinct ix)
  apply (cutEquiv h).symm.injective
  apply Subtype.ext
  rw [← attach_cut h i.2 (fourPoint i.1),e,attach_cut]

theorem lost_minimum (h K : ℕ) :
    Reconstruct (post erase h) K ↔ 1024 * Nat.fib (h+2) ≤ K := by
  constructor
  · intro ok
    have e := necessary ok _ (attached h) (fun i j => by
      simp only [post,attach_end]; exact same_projection _ _)
    rw [Fintype.card_prod,index_size,Fintype.card_fin] at e
    exact e
  · exact post_upper ((erase_minimum _ _).mpr le_rfl)

/-- Same tariffs and same original program answers. The evidence needed
for reconstruction from the stopped torus can grow apart without bound. -/
theorem same_observations (K : ℕ) :
    ∃ h, (∀ x w, Live.ask move refFee h x w = Live.ask erase refFee h x w) ∧
      Reconstruct (post move h) 2048 ∧ ¬ Reconstruct (post erase h) K := by
  refine ⟨K+2,fun x w => indistinguishable (visible false) loss _ _ _,
    (stopped_minimum _ _).mpr ?_,?_⟩
  · simp
  · rw [lost_minimum]
    have e := count_lower (K+2)
    unfold count at e
    omega

end
end D0.Condensed.Exchange.Four
