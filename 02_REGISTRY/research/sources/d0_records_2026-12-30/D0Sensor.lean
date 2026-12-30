import D0Timing

/- Truncate -/
namespace D0.Condensed.Exchange.Sensor
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing
open scoped goldenRatio

section

open PhiQ

/-- Taking only finite prefixes from the actual frame at the measurement time. -/
def prefixOf (l : ℕ) (s : History) := List.ofFn (fun i : Fin l => s i.val)
def finiteStream (u : List Bool) := prepend u allA

theorem prefix_cons (n : ℕ) (s : History) :
    prefixOf (n+1) s = s 0 :: prefixOf n (drop s) := by rw [prefixOf,List.ofFn_succ]; rfl

theorem prefix_agree (l : ℕ) (s : History) : Agree l s (finiteStream (prefixOf l s)) := by
  induction l generalizing s with
  | zero => exact agree_zero _ _
  | succ n ih =>
    intro i e
    rw [prefix_cons]
    cases i with
    | zero => rfl
    | succ i => exact ih (drop s) i (by omega)

theorem prefix_eq (l : ℕ) {s v : History} (e : Agree l s v) :
    prefixOf l s = prefixOf l v := by
  unfold prefixOf
  exact congrArg List.ofFn (funext fun i => e _ i.isLt)

theorem front_decay {l : ℕ} {s v : History} (e : Agree (l+1) s v) (t u : History) :
    |posCoord (join s t) - posCoord (join v u)| ≤ r^l := by
  apply (mul_le_mul_iff_right₀ r_pos).mp
  rw [← abs_of_pos r_pos,← abs_mul,abs_of_pos r_pos,mul_sub,← p_raw,← p_raw,
    join_raw,join_raw,← pow_succ']
  have a := z_mem (l+1) s
  exact delta_bound a (by simpa only [cut_of_agree _ e] using z_mem (l+1) v)
    (width_bounds _ _).2

theorem rear_decay {l : ℕ} {t u : History} (e : Agree l t u) : |Q t - Q u| ≤ r^l := by
  induction l generalizing t u with
  | zero =>
    have bound (v : History) : Q v ∈ Set.Icc (-(r^2)) r := q_short (join_prev _ _)
    exact delta_bound (bound t) (bound u) (by rw [pow_zero]; linarith [r_law])
  | succ l ih =>
    have p := ih (show Agree l (drop t) (drop u) from fun i h => e _ (by omega))
    have a := e 0 (by omega)
    have ut := (congrArg Q (put_drop t)).symm
    have uv := (congrArg Q (put_drop u)).symm
    rw [ut,uv,a,pow_succ']
    cases u 0
    · rw [rear_B,rear_B,← mul_sub,add_sub_add_left_eq_sub,abs_mul,abs_of_nonneg (sq_nonneg r)]
      exact mul_le_mul (pow_le_of_le_one r_pos.le r_lt.le (by decide : 2 ≠ 0)) p
        (abs_nonneg _) r_pos.le
    · rw [rear_A,rear_A,← mul_sub,abs_mul,abs_neg,abs_of_pos r_pos]
      exact mul_le_mul_of_nonneg_left p r_pos.le

theorem plane_close {w v : Word} {a : ℝ}
    (hp : |posCoord w-posCoord v| ≤ a) (hq : |negCoord w-negCoord v| ≤ a) :
    Near a (torusCode w) (torusCode v) := by
  have pos : 0 < r+φ := by positivity
  have u : 0 ≤ a := le_trans (abs_nonneg _) hp
  rw [inv_p,inv_p,abs_le] at hp
  rw [inv_q,inv_q,abs_le] at hq
  apply (near_mk a (codePoint w) (codePoint v)).mpr
  refine ⟨0,0,?_,?_⟩
  · rw [Int.cast_zero,sub_zero,abs_le]
    have slope : 2*a ≤ (r+φ)*a := by
      apply mul_le_mul_of_nonneg_right _ u
      linarith [r_phi,r_bounds]
    constructor <;> apply (mul_le_mul_iff_right₀ pos).mp <;> linarith
  · rw [Int.cast_zero,sub_zero,abs_le]
    have i := mul_le_mul_of_nonneg_left hp.1 Real.goldenRatio_pos.le
    have j := mul_le_mul_of_nonneg_left hp.2 Real.goldenRatio_pos.le
    have k := mul_le_mul_of_nonneg_left hq.1 r_pos.le
    have l := mul_le_mul_of_nonneg_left hq.2 r_pos.le
    constructor <;> apply (mul_le_mul_iff_right₀ pos).mp <;> linarith

theorem tick_close {x y : Torus2} {a : ℝ} (s : Near a x y) :
    Near (2*a) (torusCatMap x) (torusCatMap y) := by
  obtain ⟨x,rfl⟩ := rep x
  obtain ⟨y,rfl⟩ := rep y
  obtain ⟨i,j,u,v⟩ := (near_mk _ _ _).mp s
  apply (near_mk _ (catMap x) (catMap y)).mpr
  rw [abs_le] at u v
  refine ⟨j,i+j,?_,?_⟩ <;> rw [abs_le] <;> simp only [catMap,Int.cast_add] <;>
    constructor <;> linarith

end
end D0.Condensed.Exchange.Sensor

/- RoundQ -/
namespace D0.Condensed.Exchange.Sensor
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing
open scoped goldenRatio

section

open PhiQ

/-- Binary search with exact comparisons, independent of any Real instance. -/
def seek (x : PhiQ) (a b : ℕ) : ℕ :=
  if a+1 < b then
    let m := (a+b)/2
    if x.lt (lift m) then seek x a m else seek x m b
  else a
termination_by b-a
decreasing_by all_goals omega

theorem seek_bounds (x : PhiQ) (a b : ℕ) (l : (a:ℝ) ≤ x.ev) (u : x.ev < b) :
    (seek x a b:ℝ) ≤ x.ev ∧ x.ev < (seek x a b:ℝ)+1 := by
  rw [seek]
  split
  · rename_i room
    let m := (a+b)/2
    have eq : x.lt (lift m) = true ↔ x.ev < m := by rw [lt_ok,lift_ev,Rat.cast_natCast]
    change ((if x.lt (lift m) then seek x a m else seek x m b : ℕ):ℝ) ≤ x.ev ∧
      x.ev < ((if x.lt (lift m) then seek x a m else seek x m b : ℕ):ℝ)+1
    split
    · rename_i e
      exact seek_bounds x a m l (eq.mp e)
    · rename_i e
      exact seek_bounds x m b (le_of_not_gt (mt eq.mpr e)) u
  · rename_i small
    have le : b ≤ a+1 := by omega
    exact ⟨l,u.trans_le (by exact_mod_cast le)⟩
termination_by b-a
decreasing_by all_goals omega

def scaled (N : ℕ) (x : PhiQ) := ((x.plus (lift 1)).mul (lift N)).plus (lift (1/2))

def indexOf (N : ℕ) (x : PhiQ) := seek (scaled N x) 0 (5*N)

def quant (N : ℕ) (pos : 0 < N) (x : PhiQ) : Fin N :=
  ⟨indexOf N x % N,Nat.mod_lt _ pos⟩

theorem rounding (N : ℕ) (pos : 0 < N) (x : PhiQ) (l : -1 ≤ x.ev) (u : x.ev ≤ 3) :
    ∃ k : ℤ, |x.ev - ((((quant N pos x).val:ℚ)/N:ℚ):ℝ) - k| ≤ halfCell N := by
  have n : 1 ≤ (N:ℝ) := by exact_mod_cast pos
  have nn : 0 < (N:ℝ) := by positivity
  have e : (scaled N x).ev = (x.ev+1)*N+1/2 := by
    simp only [scaled,plus_ev,mul_ev,lift_ev,Rat.cast_one,Rat.cast_natCast,
      Rat.cast_div,Rat.cast_ofNat]
  have low : ((0:ℕ):ℝ) ≤ (scaled N x).ev := by
    rw [e,Nat.cast_zero]; nlinarith
  have high : (scaled N x).ev < ((5*N:ℕ):ℝ) := by
    rw [e,Nat.cast_mul,Nat.cast_ofNat]; nlinarith
  obtain ⟨a,b⟩ := seek_bounds _ _ _ low high
  change (indexOf N x:ℝ) ≤ _ at a
  change _ < (indexOf N x:ℝ)+1 at b
  rw [e] at a b
  let m := indexOf N x
  refine ⟨((m/N:ℕ):ℤ)-1,?_⟩
  have split : ((m%N:ℕ):ℝ) + (N:ℝ)*((m/N:ℕ):ℝ) = (indexOf N x:ℝ) := by
    exact_mod_cast Nat.mod_add_div m N
  rw [abs_le,halfCell]
  simp only [quant,Int.cast_sub,Int.cast_natCast,Int.cast_one,Rat.cast_div,Rat.cast_natCast]
  constructor <;> field_simp <;> unfold m at * <;> linarith

end
end D0.Condensed.Exchange.Sensor

/- Plane -/
namespace D0.Condensed.Exchange.Sensor
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing
open scoped goldenRatio

section

open PhiQ

def pastQ (u : List Bool) : PhiQ :=
  u.foldr (fun a x =>
    if a then (lift 0).sub (ratio.mul x)
    else (ratio.mul ratio).mul ((lift 1).plus x)) (lift 0)

theorem rear_zero : Q allA = 0 := by
  have t := rear_A allA
  rw [show put true allA = allA from put_drop allA] at t
  have p : 0 < 1+r := by positivity
  exact (mul_eq_zero.mp (show (1+r)*Q allA=0 by linarith)).resolve_left p.ne'

theorem past_eval (u : List Bool) : (pastQ u).ev = Q (finiteStream u) := by
  induction u with
  | nil => simpa only [pastQ,List.foldr_nil,lift_ev,Rat.cast_zero,finiteStream,prepend] using
      rear_zero.symm
  | cons a u ih =>
    cases a <;> simp only [pastQ,List.foldr_cons,Bool.false_eq_true,if_false,if_true,
      finiteStream,prepend,rear_A,rear_B,plus_ev,sub_ev,lift_ev,mul_ev,ratio_ev,
      Rat.cast_zero,Rat.cast_one] at * <;> rw [ih] <;> ring

def inverseRoot : PhiQ := ⟨1/5,2/5⟩
theorem root_inverse : Real.sqrt 5 * inverseRoot.ev = 1 := by
  rw [show Real.sqrt 5 = 1 + 2*r by linarith [r_phi,root_sum]]
  simp only [inverseRoot,ev,Rat.cast_div,Rat.cast_ofNat,Rat.cast_one]
  linear_combination (4/5)*r_law

def plane (u v : List Bool) :=
  let p := golden.mul (lEnd u)
  let q := pastQ v
  let x := (p.plus q).mul inverseRoot
  (x,p.sub (ratio.mul x))

noncomputable def toPair (x : PhiQ × PhiQ) := (x.1.ev,x.2.ev)

theorem plane_ok (u v : List Bool) :
    toPair (plane u v) = codePoint (join (finiteStream u) (finiteStream v)) := by
  let w := join (finiteStream u) (finiteStream v)
  have f : φ*lo u = posCoord w := by
    have e := p_raw w
    rw [show raw w = finiteStream u from join_raw _ _] at e
    change φ*z (finiteStream u) = _
    rw [e,← mul_assoc,mul_comm φ r,r_mul_phi,one_mul]
  have a : (plane u v).1.ev = (codePoint w).1 := by
    simp only [plane,plus_ev,mul_ev,golden_ev,lEnd_ev,past_eval,f]
    have b : Q (finiteStream v) = negCoord w := (rear _ _).symm
    rw [b]
    change _ = (_ + _) / Real.sqrt 5
    rw [eq_div_iff sqrt5_ne_zero,mul_assoc,mul_comm _ (Real.sqrt 5),root_inverse,mul_one]
  refine Prod.ext a ?_
  change ((golden.mul (lEnd u)).sub (ratio.mul (plane u v).1)).ev = (codePoint w).2
  rw [sub_ev,mul_ev,golden_ev,lEnd_ev,f,mul_ev,ratio_ev,a,inv_p]
  ring

def clockPlane (mid : Bool) (u v : List Bool) :=
  let x := plane u v
  if mid then (x.2,x.1.plus x.2) else x

def showWord (mid : Bool) (w : Word) := if mid then shift w else w

theorem clock_value (b : Bool) (u v : List Bool) :
    toTorus2 (toPair (clockPlane b u v)) =
      torusCode (showWord b (join (finiteStream u) (finiteStream v))) := by
  cases b
  · exact congrArg toTorus2 (plane_ok u v)
  · have e : toPair (clockPlane true u v) = catMap (toPair (plane u v)) :=
      Prod.ext rfl (plus_ev _ _)
    rw [e,plane_ok,showWord,if_pos rfl,← torusCatMap_torusCode]
    rfl

theorem clock_range (b : Bool) (u v : List Bool) :
    (clockPlane b u v).1.ev ∈ Set.Icc (-1:ℝ) 3 ∧
    (clockPlane b u v).2.ev ∈ Set.Icc (-1:ℝ) 3 := by
  let w := join (finiteStream u) (finiteStream v)
  have a : (plane u v).1.ev = (codePoint w).1 := congrArg Prod.fst (plane_ok _ _)
  have c : (plane u v).2.ev = (codePoint w).2 := congrArg Prod.snd (plane_ok _ _)
  have x := small_rep (show Start w from join_prev _ _)
  obtain ⟨⟨l,t⟩,⟨p,q⟩⟩ := x
  cases b <;> simp only [clockPlane,Bool.false_eq_true,if_false,if_true,plus_ev,a,c,Set.mem_Icc]
    <;> constructor <;> constructor <;> linarith

end
end D0.Condensed.Exchange.Sensor

/- Sample -/
namespace D0.Condensed.Exchange.Sensor
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing
open scoped goldenRatio

section

open PhiQ
variable {s t : History} {N h l : ℕ}

/-- A public phase is used inside the instrument only. -/
def samplePixel (N : ℕ) (pos : 0 < N) (b : Bool) (u v : List Bool) : Pixel N :=
  let x := clockPlane b u v
  (quant N pos x.1,quant N pos x.2)

theorem pixel_close (pos : 0 < N) (b : Bool) (u v : List Bool) :
    Near (halfCell N) (torusCode (showWord b (join (finiteStream u) (finiteStream v))))
      (represented (onGrid (samplePixel N pos b u v))) := by
  rw [← clock_value]
  obtain ⟨⟨x,X⟩,⟨y,Y⟩⟩ := clock_range b u v
  obtain ⟨i,a⟩ := rounding N pos _ x X
  obtain ⟨j,c⟩ := rounding N pos _ y Y
  exact (near_mk _ _ _).mpr ⟨i,j,a,c⟩

theorem truncate_close (l : ℕ) (b : Bool) (s t : History) :
    Near (2*r^l) (torusCode (showWord b (join s t)))
      (torusCode (showWord b (join (finiteStream (prefixOf (l+1) s))
        (finiteStream (prefixOf (l+1) t))))) := by
  have x := front_decay (prefix_agree (l+1) s) t (finiteStream (prefixOf (l+1) t))
  have y : |negCoord (join s t) - negCoord (join (finiteStream (prefixOf (l+1) s))
        (finiteStream (prefixOf (l+1) t)))| ≤ r^l := by
    rw [rear,rear]
    exact (rear_decay (prefix_agree (l+1) t)).trans
      (pow_le_pow_of_le_one r_pos.le r_lt.le (by omega))
  have e := plane_close x y
  cases b
  · exact e.mono (by linarith [pow_pos r_pos l])
  · simp only [showWord,if_true,← torusCatMap_torusCode]
    exact tick_close e

/-- Add room for truncation while staying within six extra binary places. -/
def bins (h : ℕ) := 6*size h/5
def lengthAt (h : ℕ) := exponent h+10

theorem bins_low (hh : 4 ≤ h) : 11*size h ≤ 10*bins h ∧ 0 < bins h := by
  have step := (scheduled hh).2.1
  have low : (6:ℝ) < (size h:ℝ) := calc
    _ < (8/5:ℝ)^4 := by norm_num
    _ ≤ φ^4 := pow_le_pow_left₀ (by norm_num) (by linarith [r_phi,r_bounds]) _
    _ ≤ φ^(exponent h) := pow_le_pow_right₀ (by linarith [r_phi,r_pos]) step
    _ < (size h:ℝ) := (rounding_up (by omega : 0 < exponent h)).1
  have seven : 6 < size h := by exact_mod_cast low
  unfold bins
  omega

theorem bins_overhead (hh : 4 ≤ h) : 4*bins h^2 ≤ 64*count h := by
  have u : 5*bins h ≤ 6*size h := Nat.mul_div_le _ _
  have v := Nat.pow_le_pow_left u 2
  rw [mul_pow,mul_pow] at v
  have := overhead _ hh
  omega

theorem margin (hh : 4 ≤ h) :
    2*(2*r^(exponent h+9) + halfCell (bins h) + r^(exponent h)/100) < r^(exponent h) := by
  have u : (11:ℝ)*size h ≤ 10*bins h := by exact_mod_cast (bins_low hh).1
  have n : (0:ℝ) < bins h := by exact_mod_cast (bins_low hh).2
  have pos := pow_pos r_pos (exponent h)
  have big := mul_lt_mul_of_pos_right
    (rounding_up (lt_of_lt_of_le (by decide : 0 < 4) (scheduled hh).2.1)).1 pos
  rw [mul_comm (φ^_),reciprocal] at big
  change 1 < (size h:ℝ) * r^(exponent h) at big
  have v := mul_le_mul_of_nonneg_right u pos.le
  have grid : 2*halfCell (bins h) < (10/11)*r^(exponent h) := by
    rw [halfCell]
    field_simp
    linarith
  have power : r^9 ≤ 3/200 :=
    (pow_le_pow_left₀ r_pos.le r_bounds.2.le 9).trans (by norm_num)
  rw [pow_add]
  linarith [mul_le_mul_of_nonneg_left power pos.le]

def sense (h : ℕ) (hh : 4 ≤ h) (b : Bool) (u v : List Bool) : Pixel (bins h) :=
  samplePixel _ (bins_low hh).2 b u v

noncomputable def sensorError (h : ℕ) := 2*r^(exponent h+9) + halfCell (bins h)

theorem sensor_bound (hh : 4 ≤ h) (b : Bool) (s t : History) :
    Near (sensorError h) (torusCode (showWord b (join s t)))
      (represented (onGrid (sense h hh b (prefixOf (lengthAt h) s) (prefixOf (lengthAt h) t)))) :=
  (truncate_close (exponent h+9) b s t).add (pixel_close _ _ _ _)

theorem guard (hh : 4 ≤ h) : 2*sensorError h < r^(exponent h) := by
  unfold sensorError
  linarith [margin hh,pow_pos r_pos (exponent h)]

end
end D0.Condensed.Exchange.Sensor

/- Instrument -/
namespace D0.Condensed.Exchange.Sensor
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing
open scoped goldenRatio

section

variable {h : ℕ} {U : Act} {d : Charge}

theorem cut_prefixOf (h : ℕ) (s : History) :
    cut h (finiteStream (prefixOf h s)) = cut h s :=
  (cut_of_agree h (prefix_agree _ _)).symm

theorem emit_prefix (h : ℕ) (x : X) : emit h (prefixOf h (beta x)) = send h x := by
  rw [emit,send,archiveBlock]
  apply congrArg Aligned.signal
  apply (cut_iff _ _).mp
  rw [parse_code,parse_code]
  exact cut_prefixOf _ _

noncomputable def stored (h : ℕ) (hh : 4 ≤ h) (b : Bool) (x : X) :=
  sense h hh b (prefixOf (lengthAt h) (beta x)) (prefixOf (lengthAt h) (Reversible.past x))

theorem finite_instrument (hh : 4 ≤ h) (b : Bool) :
    ReadsAt (stage (lengthAt h)) (stored h hh b) := by
  let l := lengthAt h
  refine ⟨fun v => stored h hh b (sample l v),fun x => ?_⟩
  have e := sample_at l (lower x l)
  have y : Agree l (Reversible.past (sample l (lower x l))) (Reversible.past x) := by
    intro j hj
    exact old_bit j (proj_back (stage_strict.monotone hj) e)
  change stored h hh b (sample l (lower x l)) = _
  rw [stored,prefix_eq _ (same_prefix e),prefix_eq _ y]
  rfl

noncomputable def recordAt (h : ℕ) (hh : 4 ≤ h) (q : Frame) :=
  stored h hh q.second q.input

theorem sensed (hh : 4 ≤ h) (q : Frame) :
    Near (sensorError h) (torusCode (view q)) (represented (onGrid (recordAt h hh q))) :=
  sensor_bound hh _ _ _

theorem instrument_read (hh : 4 ≤ h) (a : Law U) (x : X) (q : Frame)
    (e : Near (r^(exponent h)/100) (exposure (whenRead h) x) (torusCode (view q)))
    (w : Commands) :
    gridRead h (emit h (prefixOf h (beta x))) (recordAt h hh q) w = some (ask U refFee h x w) := by
  rw [emit_prefix]
  exact read_exact a hh (scheduled hh).1
    (show 2*(r^(exponent h)/100+sensorError h) < r^(h+1-whenRead h) by
      rw [add_comm _ (sensorError h)]; exact margin hh)
    x _ (e.add (sensed hh q)) w

theorem physical_run (hh : 4 ≤ h) (a : Law U) (x : X) (w : Commands) :
    gridRead h (emit h (prefixOf h (beta x)))
      (recordAt h hh (oneTick^[whenRead h] (beginAt x))) w = some (ask U refFee h x w) :=
  instrument_read hh a x _ ((near_zero.mpr (actually _ _)).mono (by positivity)) w

theorem experiment {k m l : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Lab.Setup k} {f : Lab.Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (hh : 4 ≤ h) (x : X) (w : Commands) :
    gridRead h (emit h (prefixOf h (beta x)))
      (recordAt h hh (oneTick^[whenRead h] (beginAt x))) w = some (ask U d h x w) := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol R book pass)
  exact physical_run hh a x w

/-- Same reader and budget for every initial history. Both fields are
finite-stage functions on their own frames. -/
theorem capture (hh : 4 ≤ h) (a : Law U) :
    ∃ (write : Sheet h → Fin 4) (take : Bool → Sheet (lengthAt h) → Pixel (bins h)),
    ∀ (x : X) (w : Commands),
      let q := oneTick^[whenRead h] (beginAt x)
      gridRead h (write (lower x h)) (take q.second (lower q.input (lengthAt h))) w =
        some (ask U refFee h x w) := by
  obtain ⟨f,b⟩ := send_readable h
  choose g c using fun a => finite_instrument hh a
  refine ⟨f,g,fun x w => ?_⟩
  have ok := physical_run hh a x w
  rw [emit_prefix] at ok
  simp only [lower,b,c]
  exact ok

end
end D0.Condensed.Exchange.Sensor
