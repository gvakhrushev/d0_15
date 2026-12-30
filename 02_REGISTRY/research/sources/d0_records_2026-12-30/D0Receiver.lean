import D0Palette

/- Sweep -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

theorem onto_unit (b : Bool) {p : ℝ} (a : 0 ≤ p) (h : p ≤ 1) :
    ∃ s, u b s = p := by
  cases b
  · exact exists_z a h
  · obtain ⟨v,m,_,e⟩ := Timing.realize allB (q:=p-r^2) ⟨by linarith [r_law],by linarith [r_law]⟩
    refine ⟨backwards v,?_⟩
    rw [u,if_pos rfl,← rear (raw v),at_boundary m,e,sub_add_cancel]

def zoom (a : Bool) (d : PhiQ) :=
  if a then golden.mul d else (golden.mul golden).mul d

def center (b a : Bool) (x : PhiQ) :=
  if b && a then (lift 1).sub (Device.rest a x) else Device.rest a x

theorem zoom_rule (a : Bool) (d : PhiQ) :
    r^(cost a) * (zoom a d).ev = d.ev := by
  cases a
  · simp only [cost,zoom,Bool.false_eq_true,if_false,mul_ev,golden_ev]
    rw [← mul_assoc,← sq,← mul_pow,r_mul_phi,one_pow,one_mul]
  · simp only [cost,zoom,if_true,mul_ev,golden_ev,pow_one,← mul_assoc,r_mul_phi,one_mul]

theorem zoom_pos {d : PhiQ} (hd : 0 < d.ev) (a : Bool) : 0 < (zoom a d).ev := by
  apply (mul_pos_iff_of_pos_left (pow_pos r_pos (cost a))).mp
  rwa [zoom_rule]

theorem focus (a b : Bool) (x d : PhiQ) (s : History) :
    |u b s-(center b a x).ev| < (zoom a d).ev ↔ |u b (put a s)-x.ev| < d.ev := by
  rw [← mul_lt_mul_iff_right₀ (pow_pos r_pos (cost a)),zoom_rule,
    ← abs_of_pos (pow_pos r_pos (cost a)),← abs_mul]
  have r₀ := Device.rest_ok a x
  cases a
  · simp only [center,Bool.and_false,Bool.false_eq_true,if_false,uB,cost] at *
    rw [mul_sub,r₀,show r^2*u b s - (x.ev-r) = r+r^2*u b s-x.ev by ring]
  · simp only [center,Bool.and_true,if_true,cost,pow_one,sub_zero,uA] at *
    cases b
    · simp only [Bool.false_eq_true,if_false,mul_sub,r₀]
    · simp only [if_true,sub_ev,lift_ev,Rat.cast_one]
      rw [abs_sub_comm (r*(1-u true s)),mul_sub,mul_sub,mul_one,r₀]
      ring_nf

def possible (x d : PhiQ) :=
  (x.sub d).lt (lift 1) && (lift 0).lt (x.plus d)

theorem possible_iff (b : Bool) (x d : PhiQ) (hd : 0 < d.ev) :
    possible x d = true ↔ ∃ s, |u b s-x.ev| < d.ev := by
  simp only [possible,Bool.and_eq_true,lt_ok,sub_ev,plus_ev,lift_ev,
    Rat.cast_zero,Rat.cast_one]
  constructor
  · rintro ⟨p,q⟩
    obtain ⟨v,⟨a,h⟩,fit⟩ := in_strip (by norm_num : (0:ℝ) ≤ 1) hd p q
    obtain ⟨s,rfl⟩ := onto_unit b a h
    exact ⟨s,fit⟩
  · rintro ⟨s,k⟩
    rw [abs_lt] at k
    constructor <;> linarith [unit b s]

abbrev Words := List (List Bool)
def search (b : Bool) : ℕ → PhiQ → PhiQ → Words
  | 0,x,d => if possible x d then [[]] else []
  | j+1,x,d =>
    if possible x d then
      (search b j (center b true x) (zoom true d)).map (true :: ·) ++
      (search b (j-1) (center b false x) (zoom false d)).map (false :: ·)
    else []
termination_by h _ _ => h
decreasing_by all_goals omega

end
end D0.Condensed.Exchange.Receiver

/- ExactSweep -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

theorem found (b : Bool) (j : ℕ) (x d : PhiQ) (hd : 0 < d.ev) (w : List Bool) :
    w ∈ search b j x d ↔ ∃ s, cut j s = w ∧ |u b s-x.ev| < d.ev := by
  induction j using Nat.strong_induction_on generalizing x d w with
  | h h ih =>
    by_cases yes : possible x d = true
    · cases h with
      | zero =>
        rw [search,if_pos yes,List.mem_singleton]
        obtain ⟨s,v⟩ := (possible_iff b x d hd).mp yes
        exact ⟨fun e => ⟨s,by rw [e,cut_zero],v⟩,by rintro ⟨t,rfl,_⟩; rw [cut_zero]⟩
      | succ j =>
        rw [search,if_pos yes,List.mem_append]
        simp only [List.mem_map,ih j (by omega) _ _ (zoom_pos hd true),
          ih (j-1) (by omega) _ _ (zoom_pos hd false),focus]
        constructor
        · rintro (⟨_,⟨s,rfl,p⟩,rfl⟩|⟨_,⟨s,rfl,p⟩,rfl⟩)
          · exact ⟨put true s,by rw [cut_put]; simp [cost],p⟩
          · exact ⟨put false s,by rw [cut_put]; simp [cost],p⟩
        · rintro ⟨s,rfl,p⟩
          obtain ⟨a,t,rfl⟩ := split_history s
          rw [cut_put]
          cases a
          · exact .inr ⟨_,⟨t,rfl,p⟩,by simp [cost]⟩
          · exact .inl ⟨_,⟨t,rfl,p⟩,by simp [cost]⟩
    · have nil : search b h x d = [] := by cases h <;> rw [search,if_neg yes]
      rw [nil]
      exact iff_of_false (by simp) (fun ⟨s,_,p⟩ => yes ((possible_iff b x d hd).mpr ⟨s,p⟩))


theorem no_repeat (b : Bool) (h : ℕ) (x d : PhiQ) : (search b h x d).Nodup := by
  induction h using Nat.strong_induction_on generalizing x d with
  | h h ih =>
    cases h with
    | zero => rw [search]; split <;> simp
    | succ n =>
      rw [search]
      split
      · rw [List.nodup_append]
        refine ⟨(ih n (by omega) _ _).map (by intro a b h; simpa using h),
          (ih (n-1) (by omega) _ _).map (by intro a b h; simpa using h),?_⟩
        simp
      · simp

def options (b : Bool) (h : ℕ) (x : PhiQ) := search b h x (radius (h+1))

theorem belongs (b : Bool) (h : ℕ) (x : PhiQ) (w : List Bool) :
    w ∈ options b h x ↔ ∃ s, cut h s = w ∧ |u b s-x.ev| < r^(h+1)/2 := by
  rw [options,found _ _ _ _ (by rw [radius_ev]; positivity),radius_ev]

theorem at_most_two (b : Bool) (h : ℕ) (x : PhiQ) :
    (options b h x).length ≤ 2 := by
  let f (w : List Bool) := natural b h (finiteStream w)
  have e (s : History) : f (cut h s) = natural b h s := usual b h _ _ (cut_prepend h s allA)
  have inj : ((options b h x).map f).Nodup := by
    apply List.Nodup.map_on _ (no_repeat _ _ _ _)
    intro v hv w hw
    obtain ⟨s,rfl,q⟩ := (belongs _ _ _ _).mp hv
    obtain ⟨t,rfl,p⟩ := (belongs _ _ _ _).mp hw
    rw [e,e]
    rw [abs_lt] at p q
    exact (plain b h).same _ _ (by rw [abs_lt]; constructor <;> linarith)
  simpa only [List.length_map,Fintype.card_bool] using inj.length_le_card

end
end D0.Condensed.Exchange.Receiver

/- Effort -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

/-- Counts all tests, including rejected recursive calls. -/
def tests (b : Bool) : ℕ → PhiQ → PhiQ → ℕ
  | 0,_,_ => 1
  | j+1,x,d =>
    if possible x d then 1 +
      tests b j (center b true x) (zoom true d) +
      tests b (j-1) (center b false x) (zoom false d)
    else 1
termination_by h _ _ => h
decreasing_by all_goals omega

theorem charged (b : Bool) (h : ℕ) (x d : PhiQ) (hd : 0 < d.ev) :
    tests b h x d ≤ 1 + 2*h*(search b h x d).length := by
  induction h using Nat.strong_induction_on generalizing x d with
  | h h ih =>
    cases h with
    | zero => simp [tests]
    | succ n =>
      rw [tests]
      split
      · rename_i yes
        obtain ⟨s,p⟩ := (possible_iff b x d hd).mp yes
        have size := List.length_pos_of_mem ((found b (n+1) x d hd _).mpr ⟨s,rfl,p⟩)
        have a := ih n (by omega) (center b true x) _ (zoom_pos hd true)
        have c := (ih (n-1) (by omega) (center b false x) _ (zoom_pos hd false)).trans
          (Nat.add_le_add_left (Nat.mul_le_mul_right _ (Nat.mul_le_mul_left 2 (Nat.sub_le n 1))) 1)
        rw [search,if_pos yes,List.length_append,List.length_map,List.length_map] at size ⊢
        rw [Nat.mul_add 2 n 1,Nat.mul_one,Nat.add_mul,Nat.mul_add]
        omega
      · omega

theorem linear (b : Bool) (h : ℕ) (x : PhiQ) :
    tests b h x (radius (h+1)) ≤ 1 + 4*h :=
  (charged _ _ _ _ (by rw [radius_ev]; positivity)).trans
    ((Nat.add_le_add_left (Nat.mul_le_mul_left _ (at_most_two b h x)) _).trans_eq (by ring))

end
end D0.Condensed.Exchange.Receiver

/- Windows -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {h l k price : ℕ} {s v w y : History} {t : Reading} {i j : Offset}
variable {ε δ : ℝ} {tag : Sender} {R : Paid.Rig} {x : X}


def oldHat (t : Reading) (i : Offset) := (qHat t i).plus (ratio.mul ratio)

theorem oldHat_ev (t : Reading) (i : Offset) :
    (oldHat t i).ev = φ*((t.1:ℝ)+i.1) - (t.2+i.2) + r^2 := by
  rw [oldHat,plus_ev,mul_ev,ratio_ev,qHat_ev,sq]

def Fits (k : ℕ) (t : Reading) (i : Offset) (s v : History) :=
  |u false s-(zHat t i).ev| < r^(k-1+1)/2 ∧
  |u true v-(oldHat t i).ev| < r^(k-3+1)/2

theorem scales (hk : 3 ≤ k) : (φ+1)*r^(k-1+1) = r^(k-3+1) := by
  rw [show k-3+1=k-1-1 by omega]
  exact scale_q (by omega)

theorem inside (hk : 3 ≤ k) (norm : Normal t) (small : 2*ε < r^k)
    (obs : Near ε (report x) (represented t)) :
    ∃ i ∈ offsets, Fits k t i (beta x) (tap x) := by
  let a := join (beta x) (tap x)
  obtain ⟨m,n,A,B⟩ := (near_mk ε (codePoint a) (t.1,t.2)).mp obs
  have sm : ε < 1/2 := by linarith [show r^k ≤ 1 from pow_le_one₀ r_pos.le r_lt.le]
  obtain ⟨lo,hi⟩ := small_rep (show Start a from join_prev _ _)
  refine ⟨(m,n),listed (offset_range norm.1 norm.2.1 lo A sm)
    (offset_range norm.2.2.1 norm.2.2.2 hi B sm),?_⟩
  rw [abs_le] at A B
  have plus := mul_le_mul_of_nonneg_left A.2 Real.goldenRatio_pos.le
  have minus := mul_le_mul_of_nonneg_left A.1 Real.goldenRatio_pos.le
  have eq : k-1+1 = k := by omega
  constructor
  · change |z (beta x)-_| < _
    have p : z (beta x) = r*posCoord a := by rw [← p_raw,join_raw]
    rw [eq,p,zHat_ev,← mul_sub,abs_mul,abs_of_pos r_pos,inv_p]
    have d : 2*ε*φ < r^k*φ := mul_lt_mul_of_pos_right small Real.goldenRatio_pos
    apply (mul_lt_mul_iff_right₀ Real.goldenRatio_pos).mp
    rw [← mul_assoc,mul_comm φ r,r_mul_phi,one_mul,abs_lt]
    unfold pHat
    dsimp only
    rw [show φ = 1+r by linarith [r_phi]] at d ⊢
    constructor <;> linarith [mul_le_mul_of_nonneg_left A.1 r_pos.le,
      mul_le_mul_of_nonneg_left A.2 r_pos.le]
  · have q : u true (tap x) = negCoord a + r^2 := by rw [u,if_pos rfl,rear]
    rw [q,oldHat_ev,add_sub_add_right_eq_sub,inv_q,← scales hk,eq,abs_lt]
    have d := mul_lt_mul_of_pos_left small (by positivity : 0 < φ+1)
    dsimp only at *
    constructor <;> linarith

end
end D0.Condensed.Exchange.Receiver

/- Separate -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {h l k price : ℕ} {s v w y : History} {t : Reading} {i j : Offset}
variable {ε δ : ℝ} {tag : Sender} {R : Paid.Rig} {x : X}


theorem combined {a b x y z d : ℝ} (p : |a-x| < d/2) (q : |b-y| < d/2)
    (e : x-y = z) : |a-b-z| < d := by
  rw [abs_lt] at *
  constructor <;> linarith

theorem common_box (hk : 3 ≤ k) (a : Fits k t i s v) (b : Fits k t j w y) :
    ∃ δ < r^k, LiftClose δ s v w y := by
  let m := i.1-j.1
  let n := i.2-j.2
  have p : (zHat t i).ev-(zHat t j).ev = r*(r*m+n) := by
    rw [zHat_ev,zHat_ev]
    unfold pHat m n
    push_cast
    ring
  have q : (oldHat t i).ev-(oldHat t j).ev = φ*m-n := by
    rw [oldHat_ev,oldHat_ev]
    unfold m n
    push_cast
    ring
  have x := combined a.1 b.1 p
  have z := combined a.2 b.2 q
  have pc : 0 < φ+1 := by positivity
  rw [← scales hk] at z
  rw [show k-1+1=k by omega] at x z
  have y' := (div_lt_iff₀' pc).mpr z
  exact ⟨_,max_lt x y',m,n,le_max_left _ _,(div_le_iff₀' pc).mp (le_max_right _ _)⟩

abbrev Request := List Bool × List Bool

def panel (k : ℕ) (t : Reading) (i : Offset) : List Request :=
  (options false (k-1) (zHat t i)) ×ˢ (options true (k-3) (oldHat t i))

def pool (k : ℕ) (t : Reading) : List Request := offsets.flatMap (panel k t)

theorem within (k : ℕ) (t : Reading) : (pool k t).length ≤ 36 := by
  have bound (L : List Offset) : (L.flatMap (panel k t)).length ≤ L.length * 4 := by
    induction L with
    | nil => simp
    | cons a L ih =>
      rw [List.flatMap_cons,List.length_append,List.length_cons,add_mul,one_mul,add_comm _ 4]
      apply Nat.add_le_add _ ih
      rw [panel,List.length_product]
      exact Nat.mul_le_mul (at_most_two _ _ _) (at_most_two _ _ _)
  exact bound offsets

theorem in_pool (k : ℕ) (t : Reading) (p : Request) :
    p ∈ pool k t ↔ ∃ i ∈ offsets, ∃ s v,
      Fits k t i s v ∧ (cut (k-1) s,cut (k-3) v) = p := by
  rcases p with ⟨a,b⟩
  simp only [pool,List.mem_flatMap,panel,List.mem_product,belongs,Fits,Prod.mk.injEq]
  constructor
  · rintro ⟨i,hi,⟨s,e,p⟩,v,f,q⟩
    exact ⟨i,hi,s,v,⟨p,q⟩,e,f⟩
  · rintro ⟨i,hi,s,v,⟨p,q⟩,e,f⟩
    exact ⟨i,hi,⟨s,e,p⟩,v,f,q⟩

end
end D0.Condensed.Exchange.Receiver

/- OneAnswer -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {h l k price : ℕ} {s v w y : History} {t : Reading} {i j : Offset}
variable {ε δ : ℝ} {tag : Sender} {R : Paid.Rig} {x : X}


def matching (tag : Sender) (a : Fin 4) (p : Request) :=
  decide (number (tag (finiteStream p.1) (finiteStream p.2)) = a)

def box (tag : Sender) (k : ℕ) (a : Fin 4) (t : Reading) :=
  (pool k t).filter (matching tag a)

def simplify (price h : ℕ) (p : Request) : Paid.Receipt :=
  (h,Paid.restore h p.1,Paid.restore (h-price) p.2)

def receive (tag : Sender) (price h k : ℕ) (a : Fin 4) (t : Reading) :=
  (box tag k a t).head?.map (simplify price h)

def answer (tag : Sender) (price h k : ℕ) (a : Fin 4) (t : Reading) (p : Paid.Program) :=
  (receive tag price h k a t).bind (fun e => Paid.run price e p)

theorem test_match (dep : Depends k tag) (s v : History) (a : Fin 4) :
    matching tag a (cut (k-1) s,cut (k-3) v) = true ↔
      number (tag s v) = a := by
  simp only [matching,decide_eq_true_eq]
  unfold finiteStream
  rw [dep _ _ s v (cut_prepend _ _ _) (cut_prepend _ _ _)]

theorem readout_ok (ok : SafeAt h l k tag) (dep : Depends k tag)
    (size : requested h l ≤ k) (lo : h-price ≤ l) (hi : l ≤ h)
    (norm : Normal t) (small : 2*ε < r^k) (obs : Near ε (report x) (represented t)) :
    receive tag price h k (rawTag tag h (lower x h).val) t =
      some (Paid.store price (h,x)) := by
  unfold requested at size
  have hk : 3 ≤ k := by omega
  obtain ⟨i,hi',p⟩ := inside hk norm small obs
  rw [raw_tag ok.1 hi]
  let a := number (tag (beta x) (tap x))
  have works : (cut (k-1) (beta x),cut (k-3) (tap x)) ∈ box tag k a t := by
    exact List.mem_filter.mpr ⟨(in_pool _ _ _).mpr ⟨i,hi',_,_,p,rfl⟩,
      (test_match dep _ _ a).mpr rfl⟩
  have ne := List.ne_nil_of_mem works
  have m := List.head_mem ne
  obtain ⟨mem,e⟩ := List.mem_filter.mp m
  obtain ⟨j,_,s,v,q,eq⟩ := (in_pool _ _ _).mp mem
  rw [← eq,test_match dep] at e
  obtain ⟨δ,lt,z⟩ := common_box hk q p
  obtain ⟨first,last⟩ := ok.2 _ _ _ _ δ lt z (distinguish_tag e)
  change (box tag k a t).head?.map (simplify price h) = _
  rw [List.head?_eq_some_head ne,← eq,Option.map_some,simplify,Paid.store]
  dsimp only
  rw [Paid.truncate (by omega : h ≤ k-1),Paid.truncate (by omega : h-price ≤ k-3),
    first,coarsen lo last]

theorem live_ok (pass : Paid.Suite R price h) (ok : SafeAt h l k tag)
    (dep : Depends k tag) (size : requested h l ≤ k) (lo : h-price ≤ l) (hi : l ≤ h)
    (norm : Normal t) (small : 2*ε < r^k) (obs : Near ε (report x) (represented t)) :
    answer tag price h k (rawTag tag h (lower x h).val) t = Paid.live R h x := by
  rw [Paid.suite_iff.mp pass _ le_rfl]
  funext w
  rw [answer,readout_ok ok dep size lo hi norm small obs,Option.bind_some,Paid.model_eq]
  exact congrFun (Paid.transfer drive_first drive_second _ _ _) _

end
end D0.Condensed.Exchange.Receiver

/- Streaming -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {h l k price : ℕ} {s v w y : History} {t : Reading} {i j : Offset}
variable {ε δ : ℝ} {tag : Sender} {R : Paid.Rig} {x : X}


/-- Directly follow the observed branch. No construction of the
whole recursive colouring tree is needed. -/
def edge (h : ℕ) := decide (h%3=1)
def stripe (b : Bool) : ℕ → History → Bool
  | 0,_ => false
  | j+1,s => if s 0 then tint b (edge j) (stripe b j (drop s))
             else edge j == stripe b (j-1) (drop s)
termination_by n _ => n
decreasing_by all_goals omega

theorem stripe_eq (b : Bool) (h : ℕ) : stripe b h = natural b h := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    funext s
    cases h with
    | zero => rw [stripe,natural]
    | succ j =>
      rw [stripe,natural,stitch,ih j (by omega),ih (j-1) (by omega),edge_one]
      rfl

def custom (b : Bool) : ℕ → Bool → History → Bool
  | 0,e,s => e && !s 0
  | j+1,e,s =>
    let a := e == edge (j-1)
    if s 0 then tint b a (custom b j a (drop s)) else a == stripe b (j-1) (drop s)

theorem custom_eq (b : Bool) (h : ℕ) (e : Bool) : custom b h e = flexible b h e := by
  induction h generalizing e with
  | zero => rfl
  | succ j ih =>
    funext s
    simp only [custom,flexible,stitch,ih,stripe_eq,edge_one,edge]

def corner (b : Bool) (h : ℕ) (s : History) : Bool :=
  if edge h then stripe b h s else
    let a := edge (h-1)
    if s 0 then tint b a (stripe b (h-1) (drop s))
    else a == custom b (h-2) a (drop s)

theorem corner_eq (b : Bool) (h : ℕ) : corner b h = token b h := by
  funext s
  simp only [corner,token,opposite,edge,custom_eq,stripe_eq,edge_one]
  split <;> rfl

def quick (h l : ℕ) : Sender :=
  if (if edge h then h+1 else h+2) ≤ requested h l then
    weave false (edge l) (corner false h) (stripe true l)
  else fun s t => weave true (edge h) (corner true l) (stripe false h) t s

theorem quick_eq (h l : ℕ) : quick h l = select h l := by
  unfold quick select Palette.rearCode frontCode Palette.exponent
  simp only [corner_eq,stripe_eq,edge_one,edge]
  rfl

def scanTag (h l u : ℕ) := rawTag (quick h l) h u
def solve (price h l : ℕ) := answer (quick h l) price h (requested h l)

theorem ready (pass : Paid.Suite R price h) (hh : 4 ≤ h) (fit : FitsBudget h l)
    (low : h-price ≤ l) (high : l ≤ h)
    (norm : Normal t) (small : 2*ε < r^(requested h l)) (obs : Near ε (report x) (represented t)) :
    solve price h l (scanTag h l (lower x h).val) t = Paid.live R h x := by
  rw [solve,scanTag,quick_eq]
  exact live_ok pass (optimal hh fit) (chosen_dep hh fit) le_rfl low high norm small obs

theorem ready22 (norm : Normal t) (small : 2*ε < r^24)
    (obs : Near ε (report x) (represented t)) :
    solve 1 22 21 (scanTag 22 21 (lower x 22).val) t = Paid.live (Paid.model 1) 22 x :=
  ready (Paid.suite_iff.mpr (fun _ _ _ => rfl)) (by decide)
    (primary 22 1 (by decide)) le_rfl (by decide) norm small obs

end
end D0.Condensed.Exchange.Receiver

/- Synthetic -/
namespace D0.Condensed.Exchange.Receiver
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {h l k price : ℕ} {s v w y : History} {t : Reading} {i j : Offset}
variable {ε δ : ℝ} {tag : Sender} {R : Paid.Rig} {x : X}


theorem in_range {N : ℕ} (p : Pixel N) : Normal (onGrid p) := by
  have pos : 0 < N := Nat.zero_lt_of_lt p.1.isLt
  have lim (i : Fin N) : 0 ≤ (i.val:ℚ)/N ∧ (i.val:ℚ)/N ≤ 1 :=
    ⟨by positivity,(div_le_one (by positivity)).mpr (by exact_mod_cast i.isLt.le)⟩
  exact ⟨(lim p.1).1,(lim p.1).2,lim p.2⟩

def grid (h l : ℕ) := divisions (requested h l)
theorem grid_pos (h l : ℕ) : 0 < grid h l := divisions_pos (by unfold requested; omega)

/-- This packet codes the answer class using a representative.
Closeness to the original torus coordinate is a separate specification. -/
def proxy (h l u : ℕ) :=
  samplePixel (grid h l) (grid_pos h l) false (letters h u) (extraBits h u)

theorem proxy_ok (pass : Paid.Suite R price h) (hh : 4 ≤ h) (fit : FitsBudget h l)
    (low : h-price ≤ l) (high : l ≤ h) (x : X) :
    solve price h l (scanTag h l (lower x h).val) (onGrid (proxy h l (lower x h).val)) =
      Paid.live R h x := by
  let a := letters h (lower x h).val
  let b := extraBits h (lower x h).val
  let y := loadPair (scene (finiteStream a) (finiteStream b))
  have fst : beta y = finiteStream a := load_beta _
  have snd : tap y = finiteStream b := load_tap _
  have agree : Paid.live R h y = Paid.live R h x := by
    rw [actual_pair pass,fst,snd]
    unfold a b
    rw [letters_ok,extra_ok,cut_prefixOf]
    exact ⟨rfl,coarsen (by omega) (cut_prefixOf _ _)⟩
  have e : scanTag h l (lower y h).val = scanTag h l (lower x h).val := by
    unfold scanTag
    rw [quick_eq,raw_tag (optimal hh fit).1 high,fst,snd]
    rfl
  have near : Near (halfCell (grid h l)) (report y)
      (represented (onGrid (proxy h l (lower x h).val))) := by
    rw [Palette.report,fst,snd]
    exact pixel_close _ false _ _
  have small := (fine_iff (by unfold requested; omega : 0 < requested h l)
    (grid_pos h l)).mpr le_rfl
  rw [← agree,← e]
  exact ready pass hh fit low high (in_range _) small near

end
end D0.Condensed.Exchange.Receiver
