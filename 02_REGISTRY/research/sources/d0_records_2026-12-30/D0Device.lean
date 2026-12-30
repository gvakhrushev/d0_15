import D0Aligned

/- Algebraic -/
namespace D0.Condensed.Exchange.Device
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned
open scoped goldenRatio

section

/-- A + B r. All computations on the received data are rational. -/
structure PhiQ where
  a : ℚ
  b : ℚ
deriving Repr

namespace PhiQ
noncomputable def ev (x : PhiQ) : ℝ := x.a + x.b*r
def lift (x : ℚ) : PhiQ := ⟨x,0⟩
def ratio : PhiQ := ⟨0,1⟩
def golden : PhiQ := ⟨1,1⟩
def plus (x y : PhiQ) : PhiQ := ⟨x.a+y.a,x.b+y.b⟩
def sub (x y : PhiQ) : PhiQ := ⟨x.a-y.a,x.b-y.b⟩
def mul (x y : PhiQ) : PhiQ :=
  ⟨x.a*y.a+x.b*y.b,x.a*y.b+x.b*y.a-x.b*y.b⟩
def radius : ℕ → PhiQ
  | 0 => lift (1/2)
  | n+1 => mul ratio (radius n)

@[simp] theorem lift_ev (x : ℚ) : ev (lift x) = (x:ℝ) := by simp [ev,lift]
@[simp] theorem ratio_ev : ev ratio = r := by simp [ev,ratio]
@[simp] theorem golden_ev : ev golden = φ := by
  simp only [ev,golden,Rat.cast_one,one_mul]; linarith [r_phi]
@[simp] theorem plus_ev (x y : PhiQ) : ev (plus x y) = ev x + ev y := by
  simp only [ev,plus,Rat.cast_add]; ring
@[simp] theorem sub_ev (x y : PhiQ) : ev (sub x y) = ev x - ev y := by
  simp only [ev,sub,Rat.cast_sub]; ring
@[simp] theorem mul_ev (x y : PhiQ) : ev (mul x y) = ev x * ev y := by
  simp only [ev,mul,Rat.cast_add,Rat.cast_mul,Rat.cast_sub]
  linear_combination -((x.b:ℝ)*y.b)*r_law
@[simp] theorem radius_ev (n : ℕ) : ev (radius n) = r^n/2 := by
  induction n with
  | zero => norm_num [radius]
  | succ n ih => rw [radius,mul_ev,ratio_ev,ih,pow_succ']; ring

/-- Sign of a + b sqrt(5). We square only after checking signs. -/
def positive (a b : ℚ) :=
  if b < 0 then decide (0 < a ∧ 5*b^2 < a^2)
  else decide (0 < a ∨ a^2 < 5*b^2)

theorem positive_real (a b : ℝ) :
    0 < a + b * Real.sqrt 5 ↔
      if b < 0 then 0 < a ∧ 5*b^2 < a^2 else 0 < a ∨ a^2 < 5*b^2 := by
  have sq : (b*Real.sqrt 5)^2 = 5*b^2 := by
    rw [mul_pow,Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 5),mul_comm]
  rw [← sq]
  have gt : 0 < Real.sqrt 5 := by positivity
  split
  · rename_i low
    have minus := mul_neg_of_neg_of_pos low gt
    rw [← neg_sq (b*Real.sqrt 5)]
    constructor
    · intro p
      have h : 0 < a := by linarith
      exact ⟨h,(sq_lt_sq₀ (by linarith : 0 ≤ -(b*Real.sqrt 5)) h.le).mpr (by linarith)⟩
    · rintro ⟨h,s⟩
      have t := (sq_lt_sq₀ (by linarith : 0 ≤ -(b*Real.sqrt 5)) h.le).mp s
      linarith
  · rename_i high
    have plus := mul_nonneg (le_of_not_gt high) gt.le
    by_cases h : 0 < a
    · exact iff_of_true (by linarith) (.inl h)
    rw [or_iff_right h,← neg_sq a, sq_lt_sq₀ (by linarith : 0 ≤ -a) plus]
    constructor <;> intro <;> linarith

theorem positive_ok (a b : ℚ) : positive a b = true ↔ 0 < (a:ℝ) + (b:ℝ) * Real.sqrt 5 := by
  rw [positive_real,positive]
  split
  · rename_i e
    rw [if_pos (show (b:ℝ) < 0 by exact_mod_cast e),decide_eq_true_eq]
    exact_mod_cast Iff.rfl
  · rename_i e
    rw [if_neg (show ¬ (b:ℝ) < 0 by exact_mod_cast e),decide_eq_true_eq]
    exact_mod_cast Iff.rfl

def lt (x y : PhiQ) :=
  let z := sub y x
  positive (2*z.a-z.b) z.b

theorem lt_ok (x y : PhiQ) : lt x y = true ↔ ev x < ev y := by
  have eq : Real.sqrt 5 = 2*r+1 := by linarith [root_sum,r_phi]
  unfold lt
  rw [positive_ok,eq,← sub_pos (a:=ev y) (b:=ev x),← sub_ev]
  generalize sub y x = z
  unfold ev
  push_cast
  constructor <;> intro <;> linarith

end PhiQ

end
end D0.Condensed.Exchange.Device

/- Scan -/
namespace D0.Condensed.Exchange.Device
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned
open scoped goldenRatio

section

open PhiQ
def edgeOf (v : List Bool) (t : PhiQ) : PhiQ :=
  v.foldr (fun a x =>
    if a then ratio.mul x else ratio.plus ((ratio.mul ratio).mul x)) t

theorem edge_eval (v : List Bool) (t : PhiQ) (s : History) (h : t.ev = z s) :
    (edgeOf v t).ev = z (prepend v s) := by
  induction v with
  | nil => exact h
  | cons a v ih =>
    cases a <;> simp only [edgeOf,List.foldr_cons,Bool.false_eq_true,if_true,if_false,
      plus_ev,mul_ev,ratio_ev,prepend,z_A,z_B] at * <;> rw [ih]
    ring

def lEnd (v : List Bool) := edgeOf v (lift 0)
def rEnd (v : List Bool) := edgeOf v (lift 1)
@[simp] theorem lEnd_ev (v : List Bool) : (lEnd v).ev = lo v :=
  edge_eval _ _ allA (by simp)
@[simp] theorem rEnd_ev (v : List Bool) : (rEnd v).ev = hi v :=
  edge_eval _ _ allB (by simp)

def rest (a : Bool) (x : PhiQ) : PhiQ :=
  if a then golden.mul x else (golden.mul golden).mul (x.sub ratio)

theorem rest_ok (a : Bool) (x : PhiQ) :
    r^(cost a) * (rest a x).ev = x.ev - if a then 0 else r := by
  cases a
  · simp only [cost,rest,Bool.false_eq_true,if_false,mul_ev,golden_ev,sub_ev,ratio_ev]
    rw [← mul_assoc,← sq,← mul_pow,r_mul_phi,one_pow,one_mul]
  · simp only [cost,rest,if_true,mul_ev,golden_ev,pow_one,sub_zero,← mul_assoc,r_mul_phi,one_mul]

def scan : ℕ → PhiQ → List Bool
  | 0,_ => []
  | n+1,x =>
    let a := x.lt ratio
    a :: scan (n+1-cost a) (rest a x)
termination_by h _ => h
decreasing_by apply smaller

theorem first (a : Bool) (u : List Bool) (x : PhiQ)
    (h : x.ev ∈ Set.Ico (lo (a :: u)) (hi (a :: u))) :
    x.lt ratio = a ∧ (rest a x).ev ∈ Set.Ico (lo u) (hi u) := by
  obtain ⟨l,t⟩ := h
  have next := rest_ok a x
  have left := z_nonneg (prepend u allA)
  have right := z_le_one (prepend u allB)
  have mul := pow_pos r_pos (cost a)
  refine ⟨?_,(mul_le_mul_iff_right₀ mul).mp ?_,(mul_lt_mul_iff_right₀ mul).mp ?_⟩
  · cases a
    · rw [Bool.eq_false_iff,ne_eq,lt_ok,ratio_ev]
      rw [lo,prepend,z_B] at l
      exact not_lt.mpr (by linarith [mul_nonneg (sq_nonneg r) left])
    · rw [lt_ok,ratio_ev]
      rw [hi,prepend,z_A] at t
      linarith [mul_le_mul_of_nonneg_left right r_pos.le]
  · rw [next,lo]
    cases a <;> simp only [lo,prepend,z_A,z_B,cost,Bool.false_eq_true,if_true,if_false,
      pow_one,sub_zero] at l ⊢ <;> linarith
  · rw [next,hi]
    cases a <;> simp only [hi,prepend,z_A,z_B,cost,Bool.false_eq_true,if_true,if_false,
      pow_one,sub_zero] at t ⊢ <;> linarith

theorem scan_right (h : ℕ) (x : PhiQ) (s : History)
    (mem : x.ev ∈ Set.Ico (lo (cut h s)) (hi (cut h s))) :
    scan h x = cut h s := by
  induction h using Nat.strong_induction_on generalizing x s with
  | h h ih =>
    cases h with
    | zero => simp [scan]
    | succ n =>
      rw [cut_succ] at mem
      obtain ⟨b,y⟩ := first _ _ _ mem
      rw [scan,cut_succ]
      simp only [b]
      exact congrArg _ (ih _ (smaller _ _) _ _ y)

theorem scan_either (h : ℕ) (x : PhiQ) (s : History)
    (close : |z s - x.ev| < r^(h+1)/2) :
    scan h (x.sub (radius (h+1))) = cut h s ∨
    scan h (x.plus (radius (h+1))) = cut h s := by
  have ⟨l,u⟩ := z_mem h s
  have width := (width_bounds h s).1
  rw [abs_lt] at close
  by_cases test : lo (cut h s) ≤ x.ev - r^(h+1)/2
  · left
    apply scan_right
    rw [sub_ev,radius_ev]
    exact ⟨test,by linarith⟩
  · right
    apply scan_right
    rw [plus_ev,radius_ev]
    constructor <;> linarith

end
end D0.Condensed.Exchange.Device

/- Lifts -/
namespace D0.Condensed.Exchange.Device
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned
open scoped goldenRatio

section

open PhiQ
abbrev Reading := ℚ × ℚ
abbrev Offset := ℤ × ℤ
def Normal (t : Reading) := 0 ≤ t.1 ∧ t.1 ≤ 1 ∧ 0 ≤ t.2 ∧ t.2 ≤ 1
noncomputable def represented (t : Reading) := toTorus2 (t.1,t.2)
def offsets : List Offset := [(-1,-1),(-1,0),(-1,1),(0,-1),(0,0),(0,1),(1,-1),(1,0),(1,1)]
def zHat (t : Reading) (k : Offset) :=
  ratio.mul ((ratio.mul (lift (t.1+k.1))).plus (lift (t.2+k.2)))
def qHat (t : Reading) (k : Offset) :=
  (golden.mul (lift (t.1+k.1))).sub (lift (t.2+k.2))
noncomputable def pHat (t : Reading) (k : Offset) : ℝ :=
  r*((t.1:ℝ)+k.1) + (t.2+k.2)

theorem zHat_ev (t : Reading) (k : Offset) : (zHat t k).ev = r * pHat t k := by
  simp only [zHat,mul_ev,plus_ev,ratio_ev,lift_ev,Rat.cast_add,Rat.cast_intCast,pHat]

theorem qHat_ev (t : Reading) (k : Offset) :
    (qHat t k).ev = φ*((t.1:ℝ)+k.1) - (t.2+k.2) := by
  simp only [qHat,mul_ev,sub_ev,golden_ev,lift_ev,Rat.cast_add,Rat.cast_intCast]

theorem small_rep {w : Word} (s : Start w) :
    (codePoint w).1 ∈ Set.Icc (-(1/2:ℝ)) (3/2) ∧
    (codePoint w).2 ∈ Set.Icc (-(1/2:ℝ)) (3/2) := by
  have h : 0 < r+φ := by positivity
  obtain ⟨p,t⟩ := p_bounds w
  obtain ⟨a,b⟩ := q_short s
  have x : (r+φ)*(codePoint w).1 = posCoord w + negCoord w := by
    rw [inv_p,inv_q]; ring
  have y : (r+φ)*(codePoint w).2 = φ*posCoord w - r*negCoord w := by
    rw [inv_p,inv_q]; ring
  have lo := mul_nonneg Real.goldenRatio_pos.le p
  have hi := mul_le_mul_of_nonneg_left t Real.goldenRatio_pos.le
  have clo := mul_le_mul_of_nonneg_left a r_pos.le
  have chi := mul_le_mul_of_nonneg_left b r_pos.le
  have k : φ*φ = φ+1 := by rw [← sq,Real.goldenRatio_sq]
  refine ⟨⟨?_,?_⟩,⟨?_,?_⟩⟩ <;> apply (mul_le_mul_iff_right₀ h).mp <;>
    linarith [r_law,r_phi,r3,r_bounds]

theorem offset_range {x ε : ℝ} {a : ℚ} {m : ℤ}
    (l : 0 ≤ a) (u : a ≤ 1) (p : x ∈ Set.Icc (-(1/2:ℝ)) (3/2))
    (e : |x-a-m| ≤ ε) (small : ε < 1/2) : -1 ≤ m ∧ m ≤ 1 := by
  have l' : (0:ℝ) ≤ a := by exact_mod_cast l
  have u' : (a:ℝ) ≤ 1 := by exact_mod_cast u
  rw [abs_le] at e
  have low : (-2:ℝ) < m := by linarith [p.1]
  have high : (m:ℝ) < 2 := by linarith [p.2]
  have low' : (-2:ℤ) < m := by exact_mod_cast low
  have high' : m < 2 := by exact_mod_cast high
  omega

theorem listed {m n : ℤ} (a : -1 ≤ m ∧ m ≤ 1) (b : -1 ≤ n ∧ n ≤ 1) :
    (m,n) ∈ offsets := by
  obtain ⟨_,_⟩ := a
  obtain ⟨_,_⟩ := b
  interval_cases m <;> interval_cases n <;> decide

def Close (h : ℕ) (t : Reading) (k : Offset) (w : Word) : Prop :=
  |z (raw w)-(zHat t k).ev| < r^(h+1)/2 ∧
    |negCoord w-(qHat t k).ev| < r/2

theorem find_lift {h : ℕ} {w : Word} (hh : 4 ≤ h) (s : Start w)
    {t : Reading} (d : Normal t) {ε : ℝ} (safe : 2*ε < r^(h+1))
    (obs : Near ε (torusCode w) (represented t)) :
    ∃ k ∈ offsets, Close h t k w := by
  obtain ⟨m,n,a,b⟩ := (near_mk ε (codePoint w) (t.1,t.2)).mp obs
  have sm : ε < 1/2 := by linarith [show r^(h+1) ≤ 1 from pow_le_one₀ r_pos.le r_lt.le]
  obtain ⟨x,y⟩ := small_rep s
  refine ⟨(m,n),listed (offset_range d.1 d.2.1 x a sm)
    (offset_range d.2.2.1 d.2.2.2 y b sm),?_⟩
  let ax := (codePoint w).1-t.1-m
  let ay := (codePoint w).2-t.2-n
  have a₀ : |ax| ≤ ε := a
  have b₀ : |ay| ≤ ε := b
  rw [abs_le] at a₀ b₀
  constructor
  · rw [zHat_ev,p_raw,← mul_sub,abs_mul,abs_of_pos r_pos]
    have p : posCoord w - pHat t (m,n) = r*ax + ay := by
      rw [inv_p]; unfold ax ay pHat; dsimp; ring
    rw [p,pow_succ',mul_div_assoc]
    apply (mul_lt_mul_iff_right₀ r_pos).mpr
    have lt := (mul_lt_mul_of_pos_left safe Real.goldenRatio_pos).trans_eq (scale_p h)
    rw [show φ = 1+r by linarith [r_phi]] at lt
    rw [abs_lt]
    constructor <;> linarith [mul_le_mul_of_nonneg_left a₀.1 r_pos.le,
      mul_le_mul_of_nonneg_left a₀.2 r_pos.le]
  · rw [qHat_ev,inv_q]
    change |φ*(codePoint w).1 - (codePoint w).2 - (φ*(↑t.1 + ↑m) - (↑t.2 + ↑n))| < _
    have eq : φ*(codePoint w).1 - (codePoint w).2 - (φ*(↑t.1 + ↑m) - (↑t.2 + ↑n)) =
        φ*ax - ay := by unfold ax ay; ring
    rw [eq,abs_lt]
    have lt := (mul_lt_mul_of_pos_left safe (by positivity : 0 < φ+1)).trans_eq
      (scale_q (by omega : 0 < h))
    have power : r^(h-1) ≤ r := by
      simpa only [pow_one] using
        pow_le_pow_of_le_one r_pos.le r_lt.le (by omega : 1 ≤ h-1)
    constructor <;> linarith [mul_le_mul_of_nonneg_left a₀.1 Real.goldenRatio_pos.le,
      mul_le_mul_of_nonneg_left a₀.2 Real.goldenRatio_pos.le]

end
end D0.Condensed.Exchange.Device

/- Validity -/
namespace D0.Condensed.Exchange.Device
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned
open scoped goldenRatio

section

open PhiQ
variable {h : ℕ} {t : Reading} {k j : Offset} {w v : Word}

/-- A finite check uses a slightly larger open strip than the true error
parallelogram. The two-bit proof separates even the enlarged candidates. -/
def accepts (h : ℕ) (t : Reading) (k : Offset) (i : Fin 4) (u : V h) :=
  let x := zHat t k
  let y := qHat t k
  let d := radius (h+1)
  let e := radius 1
  let low := ratio.sub (lift 1)
  decide (Aligned.signal u = i) &&
    (x.sub d).lt (rEnd (unpack u)) && (lEnd (unpack u)).lt (x.plus d) &&
    (y.sub e).lt ratio && low.lt (y.plus e)

theorem accepts_ok (h : ℕ) (t : Reading) (k : Offset) (i : Fin 4) (u : V h) :
    accepts h t k i u = true ↔ Aligned.signal u = i ∧
      (zHat t k).ev - r^(h+1)/2 < hi (unpack u) ∧
      lo (unpack u) < (zHat t k).ev + r^(h+1)/2 ∧
      (qHat t k).ev - r/2 < r ∧
      r-1 < (qHat t k).ev + r/2 := by
  simp only [accepts,Bool.and_eq_true,decide_eq_true_eq,lt_ok,rEnd_ev,lEnd_ev,sub_ev,
    radius_ev,ratio_ev,plus_ev,lift_ev,Rat.cast_one,and_assoc,pow_one]

theorem accepted (s : Start w) (c : Close h t k w) :
    accepts h t k (Aligned.signal (block h w)) (block h w) = true := by
  rw [accepts_ok,unpack_block]
  obtain ⟨l,u⟩ := z_mem h (raw w)
  obtain ⟨a,b⟩ := q_short s
  obtain ⟨p,q⟩ := c
  rw [abs_lt] at p q
  exact ⟨rfl,by linarith,by linarith,by linarith,by linarith [r_law]⟩

theorem in_strip {l u x d : ℝ} (order : l ≤ u) (pos : 0 < d)
    (a : x-d < u) (b : l < x+d) :
    ∃ z ∈ Set.Icc l u, |z-x| < d := by
  rcases le_total x l with low|low
  · exact ⟨l,⟨le_rfl,order⟩,abs_lt.mpr ⟨by linarith,by linarith⟩⟩
  rcases le_total x u with high|high
  · exact ⟨x,⟨low,high⟩,by simpa only [sub_self,abs_zero]⟩
  exact ⟨u,⟨order,le_rfl⟩,abs_lt.mpr ⟨by linarith,by linarith⟩⟩

def Window (h : ℕ) (t : Reading) (k : Offset) (w : Word) :=
  |posCoord w - pHat t k| < r^h/2 ∧
  (qHat t k).ev - r/2 < r ∧ r-1 < (qHat t k).ev + r/2

theorem witnesses {i : Fin 4} {u : V h} (p : accepts h t k i u = true) :
    ∃ w : Word, block h w = u ∧ Aligned.signal (block h w) = i ∧ Window h t k w := by
  obtain ⟨e,a,b,c,d⟩ := (accepts_ok _ _ _ _ _).mp p
  let s := parse (TorusDecoder.extend u)
  have width : lo (unpack u) ≤ hi (unpack u) := by
    rw [hi_eq]
    exact le_add_of_nonneg_right (pow_pos r_pos _).le
  obtain ⟨z₀,mem,zclose⟩ := in_strip width (by positivity) a b
  obtain ⟨s',same,value⟩ := (cut_range h s z₀).mpr mem
  let w := fromRaw s'
  have eq : block h w = u := by
    apply unpack_inj
    rw [unpack_block,show raw w = s' from raw_fromRaw _]
    exact same
  refine ⟨w,eq,eq.symm ▸ e,?_,c,d⟩
  have z0 : z₀ = r*posCoord w := by rw [← p_raw,show raw w = s' from raw_fromRaw _,value]
  rw [z0,zHat_ev,← mul_sub,abs_mul,abs_of_pos r_pos,pow_succ',mul_div_assoc] at zclose
  exact (mul_lt_mul_iff_right₀ r_pos).mp zclose

theorem window_unique (hh : 4 ≤ h) (a : Window h t k w) (b : Window h t j v)
    (eq : Aligned.signal (block h w) = Aligned.signal (block h v)) : block h w = block h v := by
  obtain ⟨same,parity⟩ := parts eq
  have p := narrow hh same
  obtain ⟨c,d,e⟩ := a
  obtain ⟨x,y,z⟩ := b
  rw [abs_lt] at c x
  rw [abs_le] at p
  have first : |r*((k.1-j.1:ℤ):ℝ)+((k.2-j.2:ℤ):ℝ)| < 1 := by
    have power := pow_le_pow_of_le_one r_pos.le r_lt.le hh
    unfold pHat at c x
    rw [abs_lt]
    push_cast
    constructor <;> linarith
  have second : |φ*((k.1-j.1:ℤ):ℝ)-((k.2-j.2:ℤ):ℝ)| < φ := by
    rw [qHat_ev] at d e y z
    rw [abs_lt]
    push_cast
    constructor <;> linarith [r_phi]
  obtain ⟨u,g⟩ := narrow_shift first second
  have sameOffset : k = j := Prod.ext (sub_eq_zero.mp u) (sub_eq_zero.mp g)
  subst k
  by_contra ne
  apply (parity_spacing ne parity).not_gt
  rw [abs_lt]
  constructor <;> linarith

theorem unique_pass (hh : 4 ≤ h) {i : Fin 4} {u a : V h}
    (e : accepts h t k i u = true) (f : accepts h t j i a = true) : u = a := by
  obtain ⟨w,rfl,ew,x⟩ := witnesses e
  obtain ⟨v,rfl,ev,y⟩ := witnesses f
  exact window_unique hh x y (ew.trans ev.symm)

end
end D0.Condensed.Exchange.Device

/- Executable -/
namespace D0.Condensed.Exchange.Device
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned
open scoped goldenRatio

section

open PhiQ
variable {h : ℕ} {t : Reading} {w : Word} {ε : ℝ}

def make (h : ℕ) (u : List Bool) : V h := takeBits h (code (prepend u allA))

theorem make_cut (h : ℕ) (s : History) :
    make h (cut h s) = takeBits h (code s) := by
  unfold make
  apply (cut_iff _ _).mp
  rw [parse_code,parse_code,cut_prepend]

theorem make_word (h : ℕ) (w : Word) : make h (cut h (raw w)) = block h w := by
  rw [make_cut,code_raw]; rfl

def emit (h : ℕ) (u : List Bool) : Fin 4 := Aligned.signal (make h u)

theorem emit_ok (h : ℕ) (x : X) (u : List Bool) (s : History)
    (len : h ≤ u.length) (eq : beta x = prepend u s) : emit h u = send h x := by
  rw [emit,send,archiveBlock,eq]
  apply congrArg Aligned.signal
  apply (cut_iff _ _).mp
  rw [parse_code,parse_code]
  apply cut_of_agree
  intro j hj
  have prefix_same (u : List Bool) (k : ℕ) (hk : k < u.length) :
      prepend u allA k = prepend u s k := by
    induction u generalizing k with
    | nil => simp at hk
    | cons a u ih =>
      cases k with
      | zero => rfl
      | succ k => exact ih k (by simp at hk; omega)
  exact prefix_same _ _ (lt_of_lt_of_le hj len)

def inspect (h : ℕ) (t : Reading) (k : Offset) : List (Offset × V h) :=
  let z₀ := zHat t k
  let step := radius (h+1)
  [(k,make h (scan h (z₀.sub step))),(k,make h (scan h (z₀.plus step)))]

def candidates (h : ℕ) (t : Reading) := offsets.flatMap (inspect h t)

theorem eighteen (h : ℕ) (t : Reading) : (candidates h t).length = 18 := rfl

def admitted (h : ℕ) (i : Fin 4) (t : Reading) :=
  (candidates h t).filter (fun p => accepts h t p.1 i p.2)

def get (h : ℕ) (i : Fin 4) (t : Reading) : Option (List Bool) :=
  ((admitted h i t).head?).map (fun p => unpack p.2)

def respond (h : ℕ) (i : Fin 4) (t : Reading) (cmd : Commands) : Option Answer :=
  (get h i t).map (fun u => play u cmd)

theorem in_list (s : Start w) (obs : ∃ k ∈ offsets, Close h t k w) :
    ∃ k, (k,block h w) ∈ admitted h (Aligned.signal (block h w)) t := by
  obtain ⟨k,e,p⟩ := obs
  refine ⟨k,List.mem_filter.mpr ⟨List.mem_flatMap.mpr ⟨k,e,?_⟩,accepted s p⟩⟩
  rcases scan_either h _ _ p.1 with x|x <;> simp only [inspect,x,make_word] <;> simp

theorem decode (hh : 4 ≤ h) (s : Start w) (obs : ∃ k ∈ offsets, Close h t k w) :
    get h (Aligned.signal (block h w)) t = some (cut h (raw w)) := by
  obtain ⟨k,e⟩ := in_list s obs
  have hit := (List.mem_filter.mp e).2
  unfold get
  cases l : admitted h (Aligned.signal (block h w)) t with
  | nil => rw [l] at e; contradiction
  | cons p ps =>
    have first : p ∈ admitted h (Aligned.signal (block h w)) t := by rw [l]; simp
    have same := unique_pass hh (List.mem_filter.mp first).2 hit
    change p.2 = block h w at same
    simp only [List.head?_cons,Option.map_some,same,unpack_block]

theorem run {U : Act} (a : Law U) (hh : 4 ≤ h) (d : Normal t)
    (safe : 2*ε < r^(h+1)) (x : X) (obs : Near ε (readout x) (represented t))
    (cmd : Commands) : respond h (send h x) t cmd = some (ask U refFee h x cmd) := by
  rw [respond,sent,decode hh (full_start x) (find_lift hh (full_start x) d safe obs),
    all_calls a,unpack_block]
  rfl

/-- A single interface. The calibrated finite experiments force the fee
and deletion. The sender and receiver have only finite inputs. -/
theorem run_checked {k m l : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Lab.Setup k} {U : Act} {d : Charge} {f : Lab.Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (hh : 4 ≤ h) (normal : Normal t)
    (safe : 2*ε < r^(h+1)) (x : X) (obs : Near ε (readout x) (represented t))
    (u : List Bool) (s : History) (len : h ≤ u.length) (eq : beta x = prepend u s)
    (cmd : Commands) :
    respond h (emit h u) t cmd = some (ask U d h x cmd) := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol R book pass)
  rw [emit_ok h x u s len eq]
  exact run a hh normal safe x obs cmd

end
end D0.Condensed.Exchange.Device
