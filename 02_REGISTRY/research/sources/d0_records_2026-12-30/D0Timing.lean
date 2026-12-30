import D0Device

/- Delay -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

variable {w : Word} {t : Reading} {p q ε : ℝ}

/-- Error estimates in the eigen-coordinates, with the same integer lift. -/
def Fits (w : Word) (t : Reading) (p q : ℝ) :=
  ∃ k : Offset, |posCoord w - pHat t k| ≤ p ∧ |negCoord w - (qHat t k).ev| ≤ q

theorem begin_fit (e : Near ε (torusCode w) (represented t)) :
    Fits w t (φ*ε) ((φ+1)*ε) := by
  obtain ⟨m,n,h,k⟩ := (near_mk ε (codePoint w) (t.1,t.2)).mp e
  let a := (codePoint w).1 - t.1 - m
  let b := (codePoint w).2 - t.2 - n
  have x : |a| ≤ ε := h
  have y : |b| ≤ ε := k
  refine ⟨(m,n),?_,?_⟩
  · rw [show posCoord w - pHat t (m,n) = r*a+b by rw [inv_p]; unfold pHat a b; dsimp; ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul,abs_of_pos r_pos,show φ*ε = r*ε+ε by rw [r_phi]; ring]
    exact add_le_add (mul_le_mul_of_nonneg_left x r_pos.le) y
  · rw [show negCoord w - (qHat t (m,n)).ev = φ*a + -b by
        rw [inv_q,qHat_ev]; unfold a b; dsimp; ring]
    refine (abs_add_le _ _).trans ?_
    rw [abs_mul,abs_of_pos Real.goldenRatio_pos,abs_neg,add_mul,one_mul]
    exact add_le_add (mul_le_mul_of_nonneg_left x Real.goldenRatio_pos.le) y

def back (t : Reading) : Reading := (t.2-t.1,t.1)
def slide (k : Offset) (b : Bool) : Offset := (k.2-k.1,k.1+b.toNat)

theorem shift_p (w : Word) (t : Reading) (k : Offset) :
    pHat (back t) (slide k (w.val 0)) = bit w 0 + r * pHat t k := by
  unfold pHat back slide bit
  cases eq : w.val 0 <;> simp only [Bool.toNat_false,Bool.toNat_true,Nat.cast_zero,
    Nat.cast_one,Int.cast_zero,Int.cast_one,Int.cast_add,Int.cast_sub,Rat.cast_sub,if_true,
    Bool.false_eq_true,if_false] <;> linear_combination -((t.1:ℝ) + k.1) * r_law

theorem shift_q (w : Word) (t : Reading) (k : Offset) :
    (qHat (back t) (slide k (w.val 0))).ev =
      -(bit w 0) - φ * (qHat t k).ev := by
  rw [qHat_ev,qHat_ev]
  unfold back slide bit
  cases eq : w.val 0 <;> simp only [Bool.toNat_false,Bool.toNat_true,Nat.cast_zero,
    Nat.cast_one,Int.cast_zero,Int.cast_one,Int.cast_add,Int.cast_sub,Rat.cast_sub,if_true,
    Bool.false_eq_true,if_false] <;> linear_combination ((t.1:ℝ) + k.1) * Real.goldenRatio_sq

theorem at_previous (h : Fits (shift w) t p q) : Fits w (back t) (r*p) (φ*q) := by
  obtain ⟨k,a,b⟩ := h
  refine ⟨slide k (w.val 0),?_,?_⟩
  · rw [shift_p,posCoord_eq_add_shift,add_sub_add_left_eq_sub,← mul_sub,abs_mul,abs_of_pos r_pos]
    exact mul_le_mul_of_nonneg_left a r_pos.le
  · have j : negCoord w = -(bit w 0) - φ*negCoord (shift w) := by
      rw [negCoord_shift]
      change _ = -bit w 0 - φ * (-r * bit w 0 + -r * negCoord w)
      linear_combination -(bit w 0 + negCoord w) * r_mul_phi
    rw [shift_q,j,sub_sub_sub_cancel_left,← mul_sub,abs_mul,abs_of_pos Real.goldenRatio_pos,
      abs_sub_comm]
    exact mul_le_mul_of_nonneg_left b Real.goldenRatio_pos.le

theorem unwind (n : ℕ) (e : Fits (shift^[n] w) t p q) :
    Fits w (back^[n] t) (r^n*p) (φ^n*q) := by
  induction n generalizing w with
  | zero => simpa only [iterate_zero_apply,pow_zero,one_mul] using e
  | succ n ih =>
    rw [iterate_succ_apply] at e
    rw [iterate_succ_apply',pow_succ',pow_succ' φ,mul_assoc,mul_assoc]
    exact at_previous (ih e)

end
end D0.Condensed.Exchange.Timing

/- Reduction -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

variable {w : Word} {t : Reading} {p q ε : ℝ} {h n : ℕ}

def trim (t : Reading) : Reading := (Int.fract t.1,Int.fract t.2)
def foldBack (t : Reading) (k : Offset) : Offset := (⌊t.1⌋+k.1,⌊t.2⌋+k.2)

theorem trim_normal (t : Reading) : Normal (trim t) :=
  ⟨Int.fract_nonneg _,(Int.fract_lt_one _).le,Int.fract_nonneg _,(Int.fract_lt_one _).le⟩

theorem trim_fit (e : Fits w t p q) : Fits w (trim t) p q := by
  obtain ⟨i,a,b⟩ := e
  have move (x : ℚ) (m : ℤ) :
      ((Int.fract x:ℚ):ℝ)+((⌊x⌋+m : ℤ):ℝ) = (x:ℝ)+m := by
    have j : ((Int.fract x:ℚ):ℝ) + ((⌊x⌋ : ℤ):ℝ) = (x:ℝ) := by
      exact_mod_cast Int.fract_add_floor x
    rw [Int.cast_add,← add_assoc,j]
  refine ⟨foldBack t i,?_,?_⟩
  · simpa only [foldBack,trim,pHat,move] using a
  · simpa only [foldBack,trim,qHat_ev,move] using b

theorem half_bounds {i : Offset} (a : |posCoord w - pHat t i| < 1/2)
    (b : |negCoord w - (qHat t i).ev| < 1/2) :
    |(codePoint w).1-t.1-i.1| < 1/2 ∧ |(codePoint w).2-t.2-i.2| < 1/2 := by
  rw [inv_p,abs_lt] at a
  rw [inv_q,qHat_ev,abs_lt] at b
  unfold pHat at a
  have j : 0 < r+φ := by positivity
  constructor
  · rw [abs_lt]
    constructor <;> apply (mul_lt_mul_iff_right₀ j).mp <;> linarith [r_phi,r_bounds]
  · rw [abs_lt]
    have e := mul_lt_mul_of_pos_left a.1 Real.goldenRatio_pos
    have f := mul_lt_mul_of_pos_left a.2 Real.goldenRatio_pos
    have g := mul_lt_mul_of_pos_left b.1 r_pos
    have l := mul_lt_mul_of_pos_left b.2 r_pos
    constructor <;> apply (mul_lt_mul_iff_right₀ j).mp <;> linarith

theorem reduce (s : Start w) (d : Normal t) (e : Fits w t p q) (hp : 2*p < r^h)
    (hq : 2*q < r) : ∃ i ∈ offsets, Close h t i w := by
  obtain ⟨i,a,b⟩ := e
  have low : |posCoord w - pHat t i| < 1/2 := by
    linarith [show r^h ≤ 1 from pow_le_one₀ r_pos.le r_lt.le]
  have high : |negCoord w - (qHat t i).ev| < 1/2 := by linarith [r_lt]
  obtain ⟨x,y⟩ := small_rep s
  obtain ⟨m,l⟩ := half_bounds low high
  refine ⟨i,listed (offset_range d.1 d.2.1 x le_rfl m)
    (offset_range d.2.2.1 d.2.2.2 y le_rfl l),?_,by linarith⟩
  rw [zHat_ev,p_raw,← mul_sub,abs_mul,abs_of_pos r_pos,pow_succ',mul_div_assoc]
  exact mul_lt_mul_of_pos_left (by linarith) r_pos

theorem reciprocal (n : ℕ) : r^n * φ^n = 1 := by rw [← mul_pow,r_mul_phi,one_pow]

/-- The permitted error is enlarged by φ^n while the past still fits
the second coordinate. No exact real data are furnished to the reader. -/
theorem pull_scale (delay : 2*n+2 ≤ h) (sm : 2*ε < r^(h+1-n)) :
    2*(r^n*(φ*ε)) < r^h ∧ 2*(φ^n*((φ+1)*ε)) < r := by
  constructor
  · have eq : r^n*φ*r^(h+1-n) = r^h := by
      rw [mul_comm (r^n),mul_assoc,← pow_add,show n+(h+1-n)=h+1 by omega,scale_p]
    have pos : 0 < r^n * φ := by positivity
    linarith [mul_lt_mul_of_pos_left sm pos]
  · have sm' : 2*ε < r^(n+3) := sm.trans_le
      (pow_le_pow_of_le_one r_pos.le r_lt.le (by omega))
    have eq : φ^n*(φ+1)*r^(n+3) = r := by
      rw [← Real.goldenRatio_sq,← pow_add,show n+3=n+2+1 by omega,pow_succ r,
        ← mul_assoc,mul_comm (φ^(n+2)),reciprocal,one_mul]
    have pos : 0 < φ^n * (φ+1) := by positivity
    linarith [mul_lt_mul_of_pos_left sm' pos]

def rewindReading (n : ℕ) (t : Reading) := trim (back^[n] t)

theorem shifted (delay : 2*n+2 ≤ h) (s : Start w) (sm : 2*ε < r^(h+1-n))
    (obs : Near ε (torusCode (shift^[n] w)) (represented t)) :
    ∃ i ∈ offsets, Close h (rewindReading n t) i w := by
  obtain ⟨u,v⟩ := pull_scale delay sm
  exact reduce s (trim_normal _) (trim_fit (unwind n (begin_fit obs))) u v

end
end D0.Condensed.Exchange.Timing

/- Report -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

open PhiQ
variable {n h K : ℕ} {ε : ℝ} {U : Act} {d : Charge}

noncomputable def exposure (n : ℕ) (x : X) := torusCatMap^[n] (readout x)

theorem projected (n : ℕ) (x : X) :
    exposure n x = torusCode (shift^[n] (full x)) := by
  unfold exposure readout
  induction n with
  | zero => rfl
  | succ n ih => rw [iterate_succ_apply',iterate_succ_apply',ih,torusCatMap_torusCode]

theorem actually (n : ℕ) (x : X) :
    exposure n x = torusCode (view (oneTick^[n] (beginAt x))) := by
  rw [real_time]
  rfl

/-- The timer and h are public. The phase and the earlier point are not read. -/
def readAt (h n : ℕ) (i : Fin 4) (t : Reading) := respond h i (rewindReading n t)

theorem read_exact (a : Law U) (hh : 4 ≤ h) (delay : 2*n+2 ≤ h)
    (safe : 2*ε < r^(h+1-n)) (x : X) (t : Reading)
    (obs : Near ε (exposure n x) (represented t)) (w : Commands) :
    readAt h n (send h x) t w = some (ask U refFee h x w) := by
  rw [projected] at obs
  have step := shifted delay (full_start x) safe obs
  rw [readAt,respond,sent,decode hh (full_start x) step,all_calls a,unpack_block]
  rfl

theorem read_experiment {k m l : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Lab.Setup k} {f : Lab.Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (hh : 4 ≤ h) (delay : 2*n+2 ≤ h)
    (safe : 2*ε < r^(h+1-n)) (x : X) (t : Reading)
    (obs : Near ε (torusCode (view (oneTick^[n] (beginAt x)))) (represented t))
    (u : List Bool) (s : History) (len : h ≤ u.length) (eq : beta x = prepend u s)
    (w : Commands) : readAt h n (emit h u) t w = some (ask U d h x w) := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol R book pass)
  rw [emit_ok h x u s len eq]
  exact read_exact a hh delay safe x t (by rwa [actually]) w

def Timed (U : Act) (d : Charge) (h n : ℕ) (ε : ℝ) (K : ℕ) :=
  ∃ (b : X → Fin K) (read : Fin K → Torus2 → Commands → Answer),
    ∀ x y, Near ε (exposure n x) y → ∀ w, read (b x) y w = ask U d h x w

theorem rational_near (ε : ℝ) (pos : 0 < ε) (y : Torus2) :
    ∃ t, Near ε y (represented t) := by
  obtain ⟨p,rfl⟩ := rep y
  obtain ⟨a,x,z⟩ := exists_rat_btwn (by linarith : p.1 - ε < p.1 + ε)
  obtain ⟨b,u,v⟩ := exists_rat_btwn (by linarith : p.2 - ε < p.2 + ε)
  refine ⟨(a,b),(near_mk ε p (a,b)).mpr ⟨0,0,?_,?_⟩⟩ <;>
    simp only [abs_le,Int.cast_zero] <;> constructor <;> linarith

theorem timed_upper (a : Law U) (hh : 4 ≤ h) (delay : 2*n+2 ≤ h)
    (safe : 2*ε < r^(h+1-n)) (le : 4 ≤ K) : Timed U refFee h n ε K := by
  let extra := (r^(h+1-n)-2*ε)/4
  have pos : 0 < extra := by unfold extra; linarith
  have small : 2*(ε + extra) < r^(h+1-n) := by unfold extra; linarith
  choose g e using rational_near extra pos
  let z := Fin.castLE le
  have inj : Injective z := fun _ _ b => Fin.ext (congrArg (fun v : Fin K => v.val) b)
  refine ⟨z ∘ send h,fun i y w => (readAt h n (invFun z i) (g y) w).getD none,?_⟩
  intro x y t w
  simp only [comp_apply,leftInverse_invFun inj _,read_exact a hh delay small x _ (t.add (e y)) w]
  rfl

theorem timed_lower {J : Type} [Fintype J] (a : Law U) (ok : Timed U refFee h n ε K)
    (f : J → Word) (y : Torus2) (boundary : ∀ i, Start (f i))
    (reports : ∀ i, Near ε (torusCode (shift^[n] (f i))) y)
    (inj : Injective (fun i => block h (f i))) : Fintype.card J ≤ K := by
  obtain ⟨b,k,p⟩ := ok
  let x (i : J) := place ⟨0,by decide⟩ (f i)
  have recover (i : J) : k (b (x i)) y = play (unpack (block h (f i))) := by
    have e : full (x i) = f i := Aligned.prepared _ _ (boundary i)
    have hit : Near ε (exposure n (x i)) y := by rw [projected,e]; exact reports i
    exact (funext (p _ _ hit)).trans ((all_calls a h _).trans (by rw [e]))
  have apart : Injective (fun i => b (x i)) := by
    intro i j e
    apply inj
    apply unpack_inj
    apply play_injective
    change play (unpack (block h (f i))) = play (unpack (block h (f j)))
    rw [← recover,← recover,show b (x i) = b (x j) from e]
  simpa using Fintype.card_le_of_injective _ apart

theorem forward_equal {w v : Word} (e : torusCode w = torusCode v) (n : ℕ) :
    torusCode (shift^[n] w) = torusCode (shift^[n] v) := by
  induction n with
  | zero => exact e
  | succ n ih =>
    rw [iterate_succ_apply',iterate_succ_apply',← torusCatMap_torusCode,
      ← torusCatMap_torusCode,ih]

theorem need_four (a : Law U) (hh : 3 ≤ h) (he : 0 ≤ ε) (ok : Timed U refFee h n ε K) :
    4 ≤ K := by
  simpa using timed_lower a ok corner _ (fun _ => join_prev _ _)
    (fun i => (near_zero.mpr (forward_equal (same_corner i) n)).mono he) (corner_inj hh)

end
end D0.Condensed.Exchange.Timing

/- Translate -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

/-- A common torus lift keeps integer corrections paired under iteration. -/
theorem iterate_lattice (w v : Word) (n : ℕ) : ∃ a b : ℤ,
    posCoord (shift^[n] w) - posCoord (shift^[n] v) =
      φ^n*(posCoord w - posCoord v) + (r*a+b) ∧
    negCoord (shift^[n] w) - negCoord (shift^[n] v) =
      (-r)^n*(negCoord w - negCoord v) + (φ*a-b) := by
  induction n with
  | zero => exact ⟨0,0,by simp⟩
  | succ n ih =>
    obtain ⟨a,b,p,q⟩ := ih
    have bits (u : Word) : bit u 0 = ((u.val 0).toNat : ℝ) := by
      unfold bit; cases u.val 0 <;> simp
    let d : ℤ := ((shift^[n] w).val 0).toNat - ((shift^[n] v).val 0).toNat
    have diff : bit (shift^[n] w) 0 - bit (shift^[n] v) 0 = (d:ℝ) := by
      rw [bits,bits]; unfold d; push_cast; rfl
    refine ⟨b-d,a+b-d,?_,?_⟩
    · rw [iterate_succ_apply',iterate_succ_apply',posCoord_shift,posCoord_shift,pow_succ']
      push_cast
      linear_combination φ*p - φ*diff + (a:ℝ)*r_mul_phi + ((d:ℝ)-b)*r_phi
    · rw [iterate_succ_apply',iterate_succ_apply',negCoord_shift,negCoord_shift,pow_succ']
      push_cast
      change -r * bit _ _ + -r*negCoord _ - (-r * bit _ _ + -r*negCoord _) = _
      linear_combination -r*q - r*diff - (a:ℝ)*r_mul_phi + ((b:ℝ)-d)*r_phi

theorem translated {w v : Word} {t : ℝ} (ht : 0 ≤ t) (a b : ℤ)
    (p : posCoord w - posCoord v = (r+1)*t + (r*a+b))
    (q : negCoord w - negCoord v = (φ-1)*t + (φ*a-b)) :
    Near t (torusCode w) (torusCode v) := by
  rw [inv_p w,inv_p v] at p
  rw [inv_q w,inv_q v] at q
  have x : (codePoint w).1 - (codePoint v).1 - a = t := by
    apply mul_left_cancel₀ (show r+φ ≠ 0 by rw [← root_sum]; exact sqrt5_ne_zero)
    linear_combination p+q
  have y : (codePoint w).2 - (codePoint v).2 - b = t := by linear_combination p-r*x
  exact (near_mk _ (codePoint w) (codePoint v)).mpr
    ⟨a,b,by rw [x,abs_of_nonneg ht],by rw [y,abs_of_nonneg ht]⟩

theorem signed_scale {h n : ℕ} (hn : 2*n ≤ h+2) :
    (-r)^n * ((-1:ℝ)^n * r^(h+2-2*n)) = r^(h+2-n) := by
  rw [← mul_assoc,← mul_pow,neg_mul_neg,mul_one,← pow_add,show n+(h+2-2*n) = h+2-n by omega]

theorem timed_diagonal {h n : ℕ} (hn : 2*n ≤ h+2) (le : n ≤ h) {w v : Word}
    (p : posCoord w - posCoord v = r^h)
    (q : negCoord w - negCoord v = (-1:ℝ)^n * r^(h+2-2*n)) :
    Near (r^(h+1-n)) (torusCode (shift^[n] w)) (torusCode (shift^[n] v)) := by
  obtain ⟨a,b,x,y⟩ := iterate_lattice w v n
  apply translated (pow_pos r_pos _).le a b
  · have e : φ^n*r^h = r^(h-n) := by
      conv => lhs; rw [← Nat.add_sub_of_le le,pow_add]
      rw [← mul_assoc,mul_comm (φ^n),reciprocal,one_mul]
    rw [x,p,e,show r+1=φ by linarith [r_phi],show h+1-n=h-n+1 by omega,scale_p]
  · rw [y,q,signed_scale hn,← r_phi,← pow_succ',show h+1-n+1=h+2-n by omega]

end
end D0.Condensed.Exchange.Timing

/- TimedLimit -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

theorem realize (s : History) {q : ℝ} (hq : q ∈ Set.Icc (r-1) r) :
    ∃ w : Word, Start w ∧ raw w = s ∧ negCoord w = q := by
  have cond : q ∈ Set.Icc (leftQ ((code allB).val 0)) r := by
    change q ∈ Set.Icc (-(r^2)) r
    rw [show -(r^2) = r-1 by linarith [r_law]]
    exact hq
  obtain ⟨w,e,h⟩ := realize_past _ q cond
  have prev : w.val (-1) = false :=
    prev_zero w (congrArg (fun u : GoldenSFT => u.val 0) e)
  have ok : TorusDecoder.past w 0 = true → (code s).val 0 = false := by
    intro bad
    have t : w.val (-1) = true := by simpa [TorusDecoder.past] using bad
    exact (Bool.false_ne_true (prev.symm.trans t)).elim
  refine ⟨splice (code s) w ok,?_,by rw [raw,splice_future,parse_code],
    (splice_q _ _ _).trans h⟩
  simpa [Start,splice,mkTwoSided,TorusDecoder.past] using prev

def extraFront (k : ℕ) (a : Bool) := flank a (padA k splitR)

theorem far_p (k : ℕ) (a : Bool) {w : Word} (f : raw w = extraFront k a) :
    posCoord w - posCoord (cornerAt (k+1) (a,true)) = r^(k+4) := by
  have e : posCoord w = r^(k+2) + if a then 0 else 1 := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw,f,extraFront,flank,pow_add]
    cases a <;> simp only [Bool.false_eq_true,if_true,if_false,z_A,z_B,z_padA,
      splitR,z_allA] <;> ring
  rw [e,low_p]
  change r^(k+2) + _ - (r^(k+3) + if a then 0 else 1) = _
  rw [add_sub_add_right_eq_sub,pow_succ r (k+2),pow_add r (k+2) 2]
  linear_combination -(r^(k+2))*r_law

theorem new_block (k : ℕ) (a : Bool) {w : Word} (f : raw w = extraFront k a)
    (i : Bool × Bool) : block (k+4) w ≠ block (k+4) (cornerAt (k+1) i) := by
  cases a
  · exact distinct_fifth k f i
  · intro eq
    have e := congrArg idx eq
    have hit := index_padA k 2 splitR
    rw [add_comm,splitR,index_B,index_allA] at hit
    rw [idx_block,f,extraFront,flank,if_pos rfl,index_A,index_A,splitR,hit,
      low_index (k+1) i,show count 1 = 2 by decide] at e
    have := count_lower (k+1+2)
    split_ifs at e <;> omega

theorem outer_timed (k n : ℕ) :
    ∃ w : Word, Start w ∧
      (∀ i, block (k+4) w ≠ block (k+4) (cornerAt (k+1) i)) ∧
      ∃ a, posCoord w - posCoord (cornerAt (k+1) (a,true)) = r^(k+4) ∧
        negCoord w - negCoord (cornerAt (k+1) (a,true)) = (-1:ℝ)^n * r^(k+6-2*n) := by
  have pos := pow_pos r_pos (k+6-2*n)
  have small : r^(k+6-2*n) ≤ 1 := pow_le_one₀ r_pos.le r_lt.le
  rcases neg_one_pow_eq_or ℝ n with side|side
  · obtain ⟨w,b,u,e⟩ := realize (extraFront k false)
      (show r-1+r^(k+6-2*n) ∈ Set.Icc (r-1) r from ⟨by linarith,by linarith⟩)
    refine ⟨w,b,new_block k false u,false,far_p _ _ u,?_⟩
    rw [e,low_q,side]; simp
  · obtain ⟨w,b,u,e⟩ := realize (extraFront k true)
      (show r-r^(k+6-2*n) ∈ Set.Icc (r-1) r from ⟨by linarith,by linarith⟩)
    refine ⟨w,b,new_block k true u,true,far_p _ _ u,?_⟩
    rw [e,low_q,side]; simp

theorem five_shift {h n : ℕ} (hh : 4 ≤ h) (timing : 2*n ≤ h+2)
    {ε : ℝ} (wide : r^(h+1-n) ≤ 2*ε) :
    ∃ (g : Five → Word) (y : Torus2), (∀ i, Start (g i)) ∧
      (∀ i, Near ε (torusCode (shift^[n] (g i))) y) ∧
      Injective (fun i => block h (g i)) := by
  obtain ⟨k,e⟩ := Nat.exists_eq_add_of_le hh
  rw [add_comm] at e
  subst h
  obtain ⟨w,b,apart,a,p,q⟩ := outer_timed k n
  have touch := timed_diagonal timing (by omega) p q
  obtain ⟨y,l,r⟩ := midpoint_iff.mp (touch.mono wide)
  refine ⟨family k w,y,?_,?_,?_⟩
  · rintro (_|i)
    · exact b
    · exact low_visible _ _
  · rintro (_|i)
    · exact l
    · have same := (low_equal (k+1) i).trans (low_equal (k+1) (a,true)).symm
      change Near ε (torusCode (shift^[n] (cornerAt (k+1) i))) y
      rw [forward_equal same n]
      exact r
  · intro i j hit
    cases i <;> cases j
    · rfl
    · exact (apart _ hit).elim
    · exact (apart _ hit.symm).elim
    · exact congrArg some (low_distinct (k+1) hit)

theorem five_required {h n K : ℕ} {ε : ℝ} {U : Act} (a : Law U) (hh : 4 ≤ h)
    (timing : 2*n ≤ h+2) (wide : r^(h+1-n) ≤ 2*ε)
    (ok : Timed U refFee h n ε K) : 5 ≤ K := by
  obtain ⟨f,y,b,e,i⟩ := five_shift hh timing wide
  simpa [Five] using timed_lower a ok f y b e i

theorem timing_limit {h n : ℕ} {ε : ℝ} {U : Act} (a : Law U) (hh : 4 ≤ h)
    (delay : 2*n+2 ≤ h) :
    Timed U refFee h n ε 4 ↔ 2*ε < r^(h+1-n) := by
  refine ⟨fun ok => ?_,fun safe => timed_upper a hh delay safe le_rfl⟩
  by_contra! wide
  exact absurd (five_required a hh (by omega) wide ok) (by decide)

end
end D0.Condensed.Exchange.Timing

/- Resolution -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

/-- Computing the grid size needs no real-number oracle. -/
def pairLucas : ℕ → ℕ × ℕ
  | 0 => (2,1)
  | k+1 => let t := pairLucas k; (t.2,t.1+t.2)
def lucas (k : ℕ) := (pairLucas k).1
def divisions (k : ℕ) := lucas k + k % 2
def whenRead (h : ℕ) := (h-2)/2
def exponent (h : ℕ) := h+1-whenRead h
def size (h : ℕ) := divisions (exponent h)

theorem lucas_formula (k : ℕ) : (lucas k : ℝ) = φ^k + (-r)^k := by
  induction k using Nat.strong_induction_on with
  | h k ih =>
    match k with
    | 0 => norm_num [lucas,pairLucas]
    | 1 => rw [show lucas 1 = 1 by rfl,Nat.cast_one,pow_one,pow_one]; linarith [r_phi]
    | k+2 =>
      rw [show lucas (k+2) = lucas k + lucas (k+1) from rfl,Nat.cast_add,
        ih k (by omega),ih (k+1) (by omega),pow_add φ k 2,pow_add (-r) k 2,
        Real.goldenRatio_sq,neg_sq,r2,pow_succ,pow_succ]
      ring

theorem rounding_up {k : ℕ} (hk : 0 < k) :
    φ^k < (divisions k : ℝ) ∧ (divisions k : ℝ) < φ^k + 1 := by
  rw [divisions,Nat.cast_add,lucas_formula,show (-r)^k = (-1:ℝ)^k*r^k by rw [← mul_pow]; simp,
    neg_one_pow_eq_ite]
  have pos := pow_pos r_pos k
  have sm := pow_lt_one₀ r_pos.le r_lt hk.ne'
  split
  · rename_i e
    rw [Nat.even_iff.mp e,Nat.cast_zero]
    constructor <;> linarith
  · rename_i e
    have ne := mt Nat.even_iff.mpr e
    rw [show k%2 = 1 by omega,Nat.cast_one]
    constructor <;> linarith

theorem divisions_pos {k : ℕ} (hk : 0 < k) : 0 < divisions k := by
  have e := (pow_pos Real.goldenRatio_pos k).trans (rounding_up hk).1
  exact_mod_cast e

noncomputable def halfCell (N : ℕ) := (1:ℝ)/(2*N)

theorem fine_iff {k N : ℕ} (hk : 0 < k) (hN : 0 < N) :
    2*halfCell N < r^k ↔ divisions k ≤ N := by
  have n : (0:ℝ) < N := by exact_mod_cast hN
  have eq : 2*halfCell N = (1:ℝ)/N := by unfold halfCell; field_simp
  rw [eq,div_lt_iff₀ n,← mul_lt_mul_iff_right₀ (pow_pos Real.goldenRatio_pos k),
    ← mul_assoc,mul_comm (φ^k) (r^k),reciprocal,one_mul,mul_one]
  obtain ⟨a,b⟩ := rounding_up hk
  constructor
  · intro e
    have t : (divisions k:ℝ) < (N:ℝ) + 1 := by linarith
    have u : divisions k < N+1 := by exact_mod_cast t
    omega
  · intro e
    exact a.trans_le (by exact_mod_cast e)

theorem real_resolution {h n N : ℕ} {U : Act} (a : Law U) (hh : 4 ≤ h)
    (late : 2*n+2 ≤ h) (pos : 0 < N) :
    Timed U refFee h n (halfCell N) 4 ↔ divisions (h+1-n) ≤ N := by
  rw [timing_limit a hh late,fine_iff (by omega) pos]

theorem scheduled {h : ℕ} (hh : 4 ≤ h) :
    2*whenRead h+2 ≤ h ∧ 4 ≤ exponent h ∧ 2*exponent h ≤ h+5 := by
  unfold exponent whenRead
  omega

end
end D0.Condensed.Exchange.Timing

/- FiniteGrid -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

variable {h n K N : ℕ} {U : Act} {d : Charge} {ε : ℝ}

abbrev Pixel (N : ℕ) := Fin N × Fin N
def onGrid (p : Pixel N) : Reading := ((p.1.val:ℚ)/N,(p.2.val:ℚ)/N)

theorem round_axis (hN : 0 < N) (x : ℝ) : ∃ i : Fin N, ∃ j : ℤ,
    |x - ((((i.val:ℚ)/N):ℚ):ℝ) - j| ≤ halfCell N := by
  let m := ⌊x*N+1/2⌋
  have pos : (0:ℤ) < N := by exact_mod_cast hN
  have n : (0:ℝ) < N := by exact_mod_cast hN
  have rem := Int.emod_nonneg m pos.ne'
  have low := Int.emod_lt_of_pos m pos
  let i : Fin N := ⟨(m%N).toNat,by omega⟩
  let j := m / (N:ℤ)
  have split : (i.val:ℤ) + N*j = m := by
    change ((m%N).toNat:ℤ) + N*j = m
    rw [Int.toNat_of_nonneg rem]
    exact Int.emod_add_mul_ediv m _
  have splitR : (i.val:ℝ) + N*j = (m:ℝ) := by exact_mod_cast split
  have a : (m:ℝ) ≤ x*N+1/2 := Int.floor_le _
  have b : x*N+1/2 < (m:ℝ)+1 := Int.lt_floor_add_one _
  refine ⟨i,j,?_⟩
  rw [abs_le,halfCell]
  push_cast
  constructor <;> field_simp <;> linarith

theorem round_torus (hN : 0 < N) (y : Torus2) :
    ∃ p : Pixel N, Near (halfCell N) y (represented (onGrid p)) := by
  obtain ⟨x,rfl⟩ := rep y
  obtain ⟨i,m,a⟩ := round_axis hN x.1
  obtain ⟨j,n,b⟩ := round_axis hN x.2
  exact ⟨(i,j),(near_mk _ x _).mpr ⟨m,n,a,b⟩⟩

def FiniteUse (U : Act) (d : Charge) (h K N : ℕ) :=
  ∃ (b : X → Fin K) (p : X → Pixel N) (read : Fin K → Pixel N → Commands → Answer),
    ∀ x w, read (b x) (p x) w = ask U d h x w

/-- No hypotheses on how the two finite instruments are implemented. -/
theorem finite_floor (pass : Passed U d) (e : FiniteUse U d h K N) :
    count h ≤ K*N^2 := by
  obtain ⟨b,p,g,ok⟩ := e
  let T := Fin K × Pixel N
  let c := Fintype.equivFin T
  have low : count h ≤ Fintype.card T := by
    apply (memory pass h _).mp
    refine ⟨fun x => c (b x,p x),fun i => g (c.symm i).1 (c.symm i).2,?_⟩
    intro x w
    simp only [Equiv.symm_apply_apply]
    exact ok x w
  simpa only [T,Pixel,Fintype.card_prod,Fintype.card_fin,sq] using low

/-- If an arbitrary noisily measured torus sensor worked, the grid
approximation would also work without asking for the true point. -/
theorem packing_all (pass : Passed U d) (hN : 0 < N) (wide : halfCell N ≤ ε)
    (v : X → Torus2) (b : X → Fin K) (g : Fin K → Torus2 → Commands → Answer)
    (ok : ∀ x y, Near ε (v x) y → ∀ w, g (b x) y w = ask U d h x w) :
    count h ≤ K*N^2 := by
  choose p a using fun x => round_torus hN (v x)
  exact finite_floor pass ⟨b,p,fun i j => g i (represented (onGrid j)),
    fun x => ok x _ ((a x).mono wide)⟩

theorem cannot (pass : Passed U d) (hN : 0 < N) (small : K*N^2 < count h)
    (w : Timed U d h n ε K) : ε < halfCell N := by
  obtain ⟨b,g,e⟩ := w
  by_contra! wide
  exact small.not_ge (packing_all pass hN wide _ b g e)

def gridRead (h : ℕ) (i : Fin 4) (p : Pixel N) := readAt h (whenRead h) i (onGrid p)

theorem nearest (hh : 4 ≤ h) (a : Law U) (x : X) (p : Pixel (size h))
    (obs : Near (halfCell (size h)) (exposure (whenRead h) x) (represented (onGrid p)))
    (w : Commands) : gridRead h (send h x) p w = some (ask U refFee h x w) := by
  have step := scheduled hh
  have pos : 0 < exponent h := lt_of_lt_of_le (by decide : 0 < 4) step.2.1
  have exactGrid := (fine_iff pos (divisions_pos pos)).mpr le_rfl
  exact read_exact a hh step.1 exactGrid _ _ obs _

theorem available (hh : 4 ≤ h) (pass : Passed U d) : FiniteUse U d h 4 (size h) := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp pass
  have pos : 0 < size h := divisions_pos (lt_of_lt_of_le (by decide : 0 < 4) (scheduled hh).2.1)
  choose p e using fun x => round_torus pos (exposure (whenRead h) x)
  refine ⟨send h,p,fun i j w => (gridRead h i j w).getD none,?_⟩
  intro x w
  change (gridRead h (send h x) (p x) w).getD none = _
  rw [nearest hh a _ _ (e x)]
  rfl

end
end D0.Condensed.Exchange.Timing

/- Overhead -/
namespace D0.Condensed.Exchange.Timing
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device
open scoped goldenRatio

section

theorem many (h : ℕ) (hh : 2 ≤ h) : (9:ℝ)/8 * φ^h ≤ count h := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    have u : φ < 13/8 := by linarith [r_bounds,r_phi]
    match h with
    | 0 | 1 => omega
    | 2 =>
      rw [Real.goldenRatio_sq,show count 2 = 3 by decide]
      norm_cast
      linarith
    | 3 =>
      rw [pow_succ,Real.goldenRatio_sq,show count 3 = 5 by decide]
      norm_cast
      nlinarith [Real.goldenRatio_sq]
    | n+4 =>
      rw [count_succ (n+3),show n+3-1=n+2 by omega,Nat.cast_add]
      have hs : φ^(n+4) = φ^(n+3)+φ^(n+2) := by
        rw [pow_add φ (n+2) 2,Real.goldenRatio_sq,pow_succ φ (n+2)]
        ring
      rw [hs,mul_add]
      exact add_le_add (ih _ (by omega) (by omega)) (ih _ (by omega) (by omega))

theorem size_bound {h : ℕ} (hh : 9 ≤ h) :
    (size h:ℝ) ≤ (26/25)*φ^(exponent h) := by
  have hk : 7 ≤ exponent h := by unfold exponent whenRead; omega
  have lo := (rounding_up (lt_of_lt_of_le (by decide : 0 < 7) hk)).2
  have u : r^(exponent h) ≤ (1:ℝ)/25 :=
    calc r^(exponent h)
      _ ≤ r^7 := pow_le_pow_of_le_one r_pos.le r_lt.le hk
      _ ≤ (5/8:ℝ)^7 := pow_le_pow_left₀ r_pos.le r_bounds.2.le _
      _ ≤ 1/25 := by norm_num
  have q := mul_le_mul_of_nonneg_right u (pow_pos Real.goldenRatio_pos (exponent h)).le
  rw [reciprocal] at q
  unfold size
  linarith

theorem overhead (h : ℕ) (hh : 4 ≤ h) : 13 * (4 * size h ^ 2) ≤ 576 * count h := by
  by_cases small : h < 9
  · interval_cases h <;> decide
  have sq_le := pow_le_pow_left₀ (Nat.cast_nonneg (size h) : (0:ℝ) ≤ size h)
    (size_bound (Nat.le_of_not_lt small)) 2
  rw [mul_pow,← pow_mul,mul_comm (exponent h)] at sq_le
  have t := pow_le_pow_right₀ (by linarith [r_phi,r_pos] : 1 ≤ φ) (scheduled hh).2.2
  rw [pow_add] at t
  have u := pow_le_pow_left₀ Real.goldenRatio_pos.le
    (by linarith [r_phi,r_bounds] : φ ≤ 13/8) 5
  have v := t.trans (mul_le_mul_of_nonneg_left u (pow_pos Real.goldenRatio_pos h).le)
  have total := sq_le.trans (mul_le_mul_of_nonneg_left v (sq_nonneg _))
  have big := many h (by omega)
  have answer : (13:ℝ)*(4*(size h:ℝ)^2) ≤ 576*count h := by linarith [pow_pos Real.goldenRatio_pos h]
  exact_mod_cast answer

theorem sharp_factor : 13*(4*size 5^2) = 576*count 5 := by decide

/-- Six extra binary positions cover the entire schedule including h=5.
Five are insufficient at that horizon for this fixed-length packet. -/
theorem packet_bits (h : ℕ) (hh : 4 ≤ h) (b : ℕ) (room : count h ≤ 2^b) :
    4*size h^2 ≤ 2^(b+6) := by
  rw [pow_add]
  have := overhead h hh
  omega

theorem packet_witness : count 5 ≤ 2^4 ∧ 2^(4+5) < 4*size 5^2 := by decide

theorem reader_closed {k m l h : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Lab.Setup k} {U : Act} {d : Charge} {f : Lab.Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (hh : 4 ≤ h) :
    (∀ N, 0 < N → (Timed U d h (whenRead h) (halfCell N) 4 ↔ size h ≤ N)) ∧
    (∀ K N, FiniteUse U d h K N → count h ≤ K*N^2) ∧
    FiniteUse U d h 4 (size h) ∧ 13*(4*size h^2) ≤ 576*count h := by
  have p := Wire.protocol R book pass
  obtain ⟨rfl,a⟩ := (criterion U d).mp p
  exact ⟨fun _ pos => real_resolution a hh (scheduled hh).1 pos,
    fun _ _ => finite_floor p,available hh p,overhead h hh⟩

end
end D0.Condensed.Exchange.Timing
