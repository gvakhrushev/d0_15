import D0Depth

/- UnitLine -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

noncomputable def u (b : Bool) (s : History) := if b then Q s+r^2 else z s

theorem unit (b : Bool) (s : History) : 0 ≤ u b s ∧ u b s ≤ 1 := by
  cases b with
  | false => exact ⟨z_nonneg _,z_le_one _⟩
  | true =>
    obtain ⟨p,q⟩ := q_short (join_prev allA s)
    rw [u,if_pos rfl,Q]
    constructor <;> linarith [r_law]

theorem uA (b : Bool) (s : History) :
    u b (put true s) = r*(if b then 1-u b s else u b s) := by
  cases b
  · exact z_A s
  · simp only [u,if_true,rear_A]
    linear_combination r*r_law

theorem uB (b : Bool) (s : History) :
    u b (put false s) = r+r^2*u b s := by
  cases b
  · exact z_B s
  · simp only [u,if_true,rear_B]
    linear_combination (r-r^2)*r_law

theorem left (b : Bool) (s : History) : u b (put true s) ≤ r := by
  rw [uA]
  split <;> nlinarith [r_pos,(unit b s).1,(unit b s).2]

theorem right (b : Bool) (s : History) : r ≤ u b (put false s) := by
  rw [uB]
  exact le_add_of_nonneg_right (mul_nonneg (sq_nonneg _) (unit b s).1)

/-- At a common budget the left child reverses orientation on
the old stream. The right child never reverses. -/
structure Good (b : Bool) (h : ℕ) (d : ℝ) (f : History → Bool) (last : Bool) : Prop where
  low : ∀ s, u b s < d → f s = false
  high : ∀ s, 1-u b s < d → f s = last
  same : ∀ s t, |u b s-u b t| < d → f s = f t → cut h s = cut h t

def tint (b a c : Bool) := if b then (a != c) else c
def stitch (b a : Bool) (f g : History → Bool) (s : History) : Bool :=
  if s 0 then tint b a (f (drop s)) else (a == g (drop s))

@[simp] theorem stitch_A (b a : Bool) (f g : History → Bool) (s : History) :
    stitch b a f g (put true s) = tint b a (f s) := by simp [stitch]
@[simp] theorem stitch_B (b a : Bool) (f g : History → Bool) (s : History) :
    stitch b a f g (put false s) = (a == g s) := by simp [stitch]

theorem gapA (b : Bool) (s t : History) :
    |u b (put true s)-u b (put true t)| = r*|u b s-u b t| := by
  rw [uA,uA,← mul_sub,abs_mul,abs_of_pos r_pos]
  cases b
  · rfl
  · simp only [if_true,sub_sub_sub_cancel_left,abs_sub_comm]

theorem gapB (b : Bool) (s t : History) :
    |u b (put false s)-u b (put false t)| = r^2*|u b s-u b t| := by
  rw [uB,uB,add_sub_add_left_eq_sub,← mul_sub,abs_mul,abs_of_pos (pow_pos r_pos _)]

end
end D0.Condensed.Exchange.Palette

/- Stitch -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {b a c : Bool} {j h : ℕ} {f g : History → Bool} {d l t : ℝ}


theorem cross (fa : Good b j l f a) (gb : Good b (j-1) t g c)
    (x y : History) (dl : d ≤ r*l) (dt : d ≤ r^2*t)
    (near : |u b (put true x)-u b (put false y)| < d) :
    stitch b a f g (put true x) ≠ stitch b a f g (put false y) := by
  rw [abs_lt] at near
  have lo : u b y < t := by
    apply (mul_lt_mul_iff_right₀ (pow_pos r_pos 2)).mp
    rw [uB] at near
    linarith [left b x]
  have hi : tint b a (f x) = a := by
    have e : r-u b (put true x) < r*l := by linarith [right b y]
    rw [uA] at e
    cases b with
    | false =>
      exact fa.high x ((mul_lt_mul_iff_right₀ r_pos).mp (by simpa [mul_sub] using e))
    | true =>
      have k := fa.low x ((mul_lt_mul_iff_right₀ r_pos).mp (by simp only [if_true] at e; linarith))
      cases a <;> simp [tint,k]
  rw [stitch_A,stitch_B,gb.low y lo,hi]
  cases a <;> decide

theorem glue (fa : Good b j l f a) (gb : Good b (j-1) t g c)
    (low : d ≤ r^2) (dl : d ≤ r*l) (dt : d ≤ r^2*t) :
    Good b (j+1) d (stitch b a f g) (a == c) := by
  have le : d ≤ r := low.trans (by linarith [r_law,r_bounds])
  constructor
  · intro s h
    obtain ⟨b',x,rfl⟩ := split_history s
    cases b' with
    | false => exact (not_lt.mpr (le.trans (right b x)) h).elim
    | true =>
      rw [stitch_A]
      rw [uA] at h
      have ok := (mul_lt_mul_iff_right₀ r_pos).mp (h.trans_le dl)
      cases b with
      | false => exact fa.low x ok
      | true => simp [tint,fa.high x ok]
  · intro s h
    obtain ⟨b',x,rfl⟩ := split_history s
    cases b' with
    | true => linarith [left b x,r_law]
    | false =>
      have ok : 1-u b x < t := by
        rw [uB] at h
        apply (mul_lt_mul_iff_right₀ (pow_pos r_pos 2)).mp
        linarith [r_law]
      rw [stitch_B,gb.high _ ok]
  · intro s y near eq
    obtain ⟨p,x,rfl⟩ := split_history s
    obtain ⟨q,y,rfl⟩ := split_history y
    cases p <;> cases q
    · rw [gapB] at near
      rw [stitch_B,stitch_B] at eq
      have gg : g x = g y := by cases a <;> simpa using eq
      have same := gb.same _ _ ((mul_lt_mul_iff_right₀ (pow_pos r_pos 2)).mp (near.trans_le dt)) gg
      rw [cut_put,cut_put,show j+1-cost false=j-1 by simp [cost],same]
    · exact (cross fa gb y x dl dt (by rwa [abs_sub_comm]) eq.symm).elim
    · exact (cross fa gb x y dl dt near eq).elim
    · rw [gapA] at near
      rw [stitch_A,stitch_A] at eq
      have ff : f x = f y := by cases b <;> cases a <;> simpa [tint] using eq
      have same := fa.same _ _ ((mul_lt_mul_iff_right₀ r_pos).mp (near.trans_le dl)) ff
      rw [cut_put,cut_put,show j+1-cost true=j by simp [cost],same]

end
end D0.Condensed.Exchange.Palette

/- Colors -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {b a c : Bool} {j h : ℕ} {f g : History → Bool} {d l t : ℝ}


def endBit : ℕ → Bool
  | 0 => false
  | j+1 => endBit j == endBit (j-1)
termination_by h => h

def natural (b : Bool) : ℕ → History → Bool
  | 0 => fun _ => false
  | j+1 => stitch b (endBit j) (natural b j) (natural b (j-1))
termination_by h => h

theorem power {d e : ℕ} (a : e ≤ d) : r^d ≤ r^e :=
  pow_le_pow_of_le_one r_pos.le r_lt.le a

theorem fewer (fa : Good b j l f a) (h : d ≤ l) : Good b j d f a :=
  ⟨fun s u => fa.low s (u.trans_le h),fun s u => fa.high s (u.trans_le h),
    fun s t u => fa.same s t (u.trans_le h)⟩

theorem empty (b : Bool) (d : ℝ) : Good b 0 d (fun _ => false) false :=
  ⟨fun _ _ => rfl,fun _ _ => rfl,fun _ _ _ _ => by rw [cut_zero,cut_zero]⟩

theorem plain (b : Bool) (h : ℕ) : Good b h (r^(h+1)) (natural b h) (endBit h) := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    cases h with
    | zero => rw [natural,endBit]; exact empty _ _
    | succ j =>
      rw [natural,endBit]
      have x := ih j (by omega)
      have le : r^(j+1+1) ≤ r*r^(j+1) := by rw [pow_succ']
      cases j with
      | zero =>
        rw [Nat.zero_sub,natural,endBit]
        rw [natural,endBit] at x
        exact glue x (empty b 1) le_rfl le (by rw [mul_one])
      | succ n =>
        exact glue x (ih (n+1-1) (by omega)) (power (by omega)) le
          (by rw [← pow_add,show 2+(n+1-1+1)=n+1+1+1 by omega])

/-- With one extra digit of slack, prescribe either colour at the far end.
A split inside a long cell changes the end colour without changing its answer. -/
def flexible (b : Bool) : ℕ → Bool → History → Bool
  | 0, e => fun s => e && !s 0
  | j+1, e =>
    let a := e == endBit (j-1)
    stitch b a (flexible b j a) (natural b (j-1))

theorem choose_edge (b : Bool) (h : ℕ) (e : Bool) :
    Good b h (r^(h+2)) (flexible b h e) e := by
  induction h generalizing e with
  | zero =>
    rw [flexible,Nat.zero_add]
    constructor
    · intro s u
      obtain ⟨p,t,rfl⟩ := split_history s
      cases p with
      | true => simp
      | false => exfalso; linarith [right b t,r_law,r_bounds]
    · intro s u
      obtain ⟨p,t,rfl⟩ := split_history s
      cases p with
      | false => simp
      | true => exfalso; linarith [left b t,r_law]
    · intro s t _ _
      rw [cut_zero,cut_zero]
  | succ j ih =>
    have v := glue (ih (e == endBit (j-1))) (plain b (j-1))
      (power (by omega : 2 ≤ j+1+2)) (by rw [← pow_succ',show j+1+2=j+2+1 by omega])
      (by rw [← pow_add]; exact power (by omega))
    rw [show ((e == endBit (j-1)) == endBit (j-1)) = e by cases e <;> cases endBit (j-1) <;> rfl] at v
    exact v

end
end D0.Condensed.Exchange.Palette

/- Marking -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {b a c : Bool} {j h : ℕ} {f g : History → Bool} {d l t : ℝ}


def aware (h : ℕ) (f : History → Bool) := ∀ s t, Agree h s t → f s = f t

theorem inc (fa : aware j f) (big : j ≤ h) : aware h f :=
  fun s t e => fa s t (fun i p => e i (p.trans_le big))

theorem aware_step (fa : aware j f) (gb : aware j g) :
    aware (j+1) (stitch b a f g) := by
  intro x y h
  have p : Agree j (drop x) (drop y) := fun i hi => h (i+1) (by omega)
  rw [stitch,stitch,h 0 (by omega),fa _ _ p,gb _ _ p]

theorem seen (b : Bool) (h : ℕ) : aware h (natural b h) := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    cases h with
    | zero => rw [natural]; exact fun _ _ _ => rfl
    | succ j =>
      rw [natural]
      exact aware_step (ih j (by omega)) (inc (ih (j-1) (by omega)) (Nat.sub_le _ _))

theorem flex_seen (b : Bool) (h : ℕ) (e : Bool) : aware (h+1) (flexible b h e) := by
  induction h generalizing e with
  | zero =>
    intro s t p
    simp only [flexible,p 0 (by omega)]
  | succ j ih =>
    exact aware_step (ih _) (inc (seen b (j-1)) (by omega))

/-- The extra digit is used only behind B. It never requires
reading one more input coordinate than the original h letters. -/
def opposite (b : Bool) (h : ℕ) : History → Bool :=
  stitch b (endBit (h-1)) (natural b (h-1)) (flexible b (h-2) (endBit (h-1)))

theorem alt (b : Bool) {h : ℕ} (big : 2 ≤ h) :
    Good b h (r^(h+2)) (opposite b h) true ∧ aware h (opposite b h) := by
  obtain ⟨j,e⟩ := Nat.exists_eq_add_of_le big
  rw [add_comm] at e
  subst h
  rw [opposite,show j+2-1=j+1 by omega,Nat.add_sub_cancel]
  have z := glue (plain b (j+1)) (choose_edge b (j+1-1) (endBit (j+1)))
    (power (by omega : 2 ≤ j+2+2))
    (by rw [← pow_succ']; exact power (by omega)) (by rw [← pow_add]; exact power (by omega))
  rw [Nat.add_sub_cancel,beq_self_eq_true] at z
  exact ⟨z,aware_step (seen b (j+1)) (flex_seen b j _)⟩

theorem edge_period (h : ℕ) : endBit (h+3) = endBit h := by
  rw [endBit,endBit]
  rw [Nat.add_sub_cancel,show h+2-1=h+1 by omega]
  cases endBit (h+1) <;> cases endBit h <;> rfl

theorem edge_one (h : ℕ) : endBit h = decide (h%3=1) := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    by_cases lt : h < 3
    · interval_cases h <;> norm_num [endBit]
    obtain ⟨j,e⟩ := Nat.exists_eq_add_of_le (le_of_not_gt lt)
    rw [add_comm] at e
    subst h
    rw [edge_period,ih j (by omega),Nat.add_mod_right]

end
end D0.Condensed.Exchange.Palette

/- Bands -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {b a c : Bool} {j h : ℕ} {f g : History → Bool} {d l t : ℝ}


def region (b : Bool) (s : History) := s 0 && ((s 1 != b) || s 2)

theorem region_seen (b : Bool) (big : 3 ≤ h) : aware h (region b) := by
  intro s t k
  unfold region
  rw [k 0 (by omega),k 1 (by omega),k 2 (by omega)]

theorem fixed_region {s t : History} (big : 4 ≤ h) (k : cut h s = cut h t) :
    region b s = region b t := by
  have e := coarsen big k
  rw [cut_succ,cut_succ,List.cons.injEq] at e
  obtain ⟨a,c⟩ := e
  rw [region,region,a]
  rw [a] at c
  cases p : t 0 with
  | false => rfl
  | true =>
    rw [p,show 3+1-cost true=3 by rfl] at c
    have d : s 1 = t 1 := Depth.last_visible (i:=0) (by decide) c
    have f : s 2 = t 2 := Depth.last_visible (i:=1) (by decide) c
    rw [d,f]

theorem under (b : Bool) (s : History) (p : s 0 = true) : u b s ≤ r := by
  obtain ⟨a,t,rfl⟩ := split_history s
  rw [put_zero] at p
  subst a
  exact left _ _

theorem above_first (b : Bool) (s : History) (p : s 0 = false) : r ≤ u b s := by
  obtain ⟨a,t,rfl⟩ := split_history s
  rw [put_zero] at p
  subst a
  exact right _ _

theorem near_middle (b : Bool) (t : History) :
    (u b t ≤ r → u b (put true (put b t)) ≤ r-r^5) ∧
    (r ≤ u b t → 1-(r-r^5) ≤ u b (put true (put b t))) := by
  cases b
  · rw [uA,uB,if_neg (by decide)]
    constructor
    · intro h
      linarith [mul_le_mul_of_nonneg_left h (pow_pos r_pos 3).le,r2,r4,r5]
    · intro h
      linarith [mul_le_mul_of_nonneg_left h (pow_pos r_pos 3).le,r2,r4,r5,r_bounds]
  · rw [uA,uA,if_pos rfl,if_pos rfl]
    constructor
    · intro h
      linarith [mul_le_mul_of_nonneg_left h (pow_pos r_pos 2).le,r2,r3,r5,r_bounds]
    · intro h
      linarith [mul_le_mul_of_nonneg_left h (pow_pos r_pos 2).le,r2,r3,r5]

theorem band (b : Bool) (s : History) :
    if region b s then u b s ≤ r-r^5 else 1-(r-r^5) ≤ u b s := by
  obtain ⟨a,x,rfl⟩ := split_history s
  cases a with
  | false =>
    change 1-(r-r^5) ≤ u b (put false x)
    linarith [right b x,r5,r_bounds]
  | true =>
    obtain ⟨c,t,rfl⟩ := split_history x
    change (if (true && ((c != b) || t 0)) then _ else _)
    by_cases h : c = b
    · subst c
      cases p : t 0 with
      | false => simpa only [bne_self_eq_false,Bool.false_or,Bool.true_and,
          Bool.false_eq_true,if_false] using (near_middle b t).2 (above_first b t p)
      | true => simpa only [Bool.or_true,Bool.true_and,if_true] using
          (near_middle b t).1 (under b t p)
    · have pos : (true && ((c != b) || t 0)) = true := by simp [h]
      rw [if_pos pos,uA]
      cases b <;> cases c
      · contradiction
      · simp only [Bool.false_eq_true,if_false]
        linarith [mul_le_mul_of_nonneg_left (left false t) r_pos.le,r2,r_bounds,r5]
      · simp only [if_true]
        linarith [mul_le_mul_of_nonneg_left (right true t) r_pos.le,r2,r_bounds,r5]
      · contradiction

theorem band_size {s t : History} (e : region b s = region b t) :
    |u b s-u b t| ≤ r-r^5 := by
  have a := band b s
  have c := band b t
  rw [e] at a
  split at a <;> split at c <;> rw [abs_le] <;> constructor <;>
    first | contradiction | linarith [unit b s,unit b t]

end
end D0.Condensed.Exchange.Palette

/- Deck -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {s t v w : History} {d e δ : ℝ}


def Routes (d e x y : ℝ) :=
  (|x| < d ∧ |y| < e) ∨
  (1-d < |x| ∧ r-e < |y|) ∨
  (1-e < |y| ∧ r-d < |x|)

theorem swap_routes {x y : ℝ} (a : Routes d e x y) : Routes e d y x := by
  unfold Routes at *
  tauto

theorem limited {i j : ℤ} (a : |r*i+j| < 2) (b : |φ*i-j| < φ) :
    (i=0 ∧ j=0) ∨ (i=0 ∧ j=1) ∨ (i=0 ∧ j= -1) ∨
    (i=1 ∧ j=1) ∨ (i= -1 ∧ j= -1) := by
  rw [abs_lt] at a b
  have k : |i| < 2 := by
    have k' : |(i:ℝ)| < 2 := by
      rw [abs_lt]
      constructor <;> apply (mul_lt_mul_iff_right₀ (show 0 < r+φ by positivity)).mp <;>
        linarith [r_bounds,r_phi]
    exact_mod_cast k'
  rw [abs_lt] at k
  obtain ⟨ki,kj⟩ := k
  interval_cases i
  · have e : -2 < j ∧ j < 0 := by
      have : (-2:ℝ) < j ∧ (j:ℝ) < 0 := by push_cast at *; constructor <;> linarith [r_pos]
      exact_mod_cast this
    omega
  · have e : -2 < j ∧ j < 2 := by
      have : (-2:ℝ) < j ∧ (j:ℝ) < 2 := by push_cast at *; constructor <;> linarith
      exact_mod_cast this
    omega
  · have e : 0 < j ∧ j < 2 := by
      have : 0 < (j:ℝ) ∧ (j:ℝ) < 2 := by push_cast at *; constructor <;> linarith [r_pos]
      exact_mod_cast this
    omega

noncomputable def tor (s t : History) := torusCode (join s t)

def LiftClose (δ : ℝ) (s t v w : History) :=
  ∃ i j : ℤ, |u false s-u false v-r*(r*i+j)| ≤ δ ∧
    |u true t-u true w-(φ*i-j)| ≤ (φ+1)*δ

theorem outward (a : Near δ (tor s t) (tor v w)) : LiftClose δ s t v w := by
  obtain ⟨i,j,x,y⟩ := inv_error a
  refine ⟨i,j,?_,?_⟩
  · have c := mul_le_mul_of_nonneg_left x r_pos.le
    rw [← abs_of_pos r_pos,← abs_mul,abs_of_pos r_pos,← mul_assoc,r_mul_phi,one_mul] at c
    rw [mul_sub,mul_sub,← p_raw,← p_raw,join_raw,join_raw] at c
    exact c
  · simp only [u,if_true,add_sub_add_right_eq_sub]
    rw [rear,rear] at y
    exact y

theorem directions (a : LiftClose δ s t v w) (dp : δ < d) (dq : (φ+1)*δ < e)
    (p : d ≤ r^3) (q : e ≤ r) :
    Routes d e (u false s-u false v) (u true t-u true w) := by
  obtain ⟨i,j,x,y⟩ := a
  have a' := x.trans_lt dp
  have b' := y.trans_lt dq
  have l : |r*i+j| < 2 := by
    rw [abs_lt]
    rw [abs_lt] at a'
    constructor <;> apply (mul_lt_mul_iff_right₀ r_pos).mp <;>
      linarith [unit false s,unit false v,r3]
  have k : |φ*i-j| < φ := by
    rw [abs_lt]
    rw [abs_lt] at b'
    constructor <;> linarith [unit true t,unit true w,r_phi]
  rcases limited l k with ⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact Or.inl (by simpa only [Int.cast_zero,mul_zero,add_zero,sub_zero] using And.intro a' b')
  all_goals
    rw [abs_lt] at a' b'
    simp only [Int.cast_one,Int.cast_zero,Int.cast_neg,mul_zero,mul_one,mul_neg] at a' b'
  · right; right; constructor <;> rw [lt_abs] <;> first | left; linarith | right; linarith
  · right; right; constructor <;> rw [lt_abs] <;> first | left; linarith | right; linarith
  · right; left; constructor <;> rw [lt_abs] <;> left <;> linarith [r_phi,r_law]
  · right; left; constructor <;> rw [lt_abs] <;> right <;> linarith [r_phi,r_law]

end
end D0.Condensed.Exchange.Palette

/- Weave -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {b a c : Bool} {j h : ℕ} {f g : History → Bool} {d l t : ℝ}
variable {s t v w : History} {e δ : ℝ}

theorem seam (ok : Good b h d f a) (hit : 1-d < |u b s-u b v|) :
    (f s = a ∧ f v = false) ∨ (f v = a ∧ f s = false) := by
  rw [lt_abs] at hit
  rcases hit with p|p
  · exact Or.inl ⟨ok.high _ (by linarith [unit b v]),ok.low _ (by linarith [unit b s])⟩
  · exact Or.inr ⟨ok.high _ (by linarith [unit b s]),ok.low _ (by linarith [unit b v])⟩

def twist (a i x : Bool) := if a then x else (i != x)

theorem twist_cancel {i x y : Bool} (h : twist a i x = twist a i y) : x = y := by
  cases a <;> cases i <;> simpa [twist] using h

theorem untied {i k x y : Bool} (h : i ≠ k)
    (p : (x=a ∧ y=false) ∨ (y=a ∧ x=false)) : twist a i x ≠ twist a k y := by
  rcases p with ⟨rfl,rfl⟩|⟨rfl,rfl⟩ <;> cases i <;> cases k <;>
    first | contradiction | cases x <;> decide | cases y <;> decide

abbrev Pair := Bool × Bool
abbrev Sender := History → History → Pair

def weave (b a : Bool) (f g : History → Bool) (s t : History) : Pair :=
  (f s,twist a (region b s) (g t))

theorem intact (hh : 4 ≤ h) (fa : Good b h d f true) (gb : Good (!b) j e g a)
    (p : d ≤ r^5) (hit : Routes d e (u b s-u b v) (u (!b) t-u (!b) w))
    (eq : weave b a f g s t = weave b a f g v w) :
    cut h s = cut h v ∧ cut j t = cut j w := by
  obtain ⟨one,two⟩ := Prod.mk.inj eq
  rcases hit with ⟨x,y⟩|⟨x,_⟩|⟨x,y⟩
  · have k := fa.same _ _ x one
    rw [fixed_region (b:=b) hh k] at two
    exact ⟨k,gb.same _ _ y (twist_cancel two)⟩
  · have k := seam fa x
    rcases k with ⟨m,n⟩|⟨m,n⟩
    · exact (Bool.false_ne_true (n.symm.trans (one.symm.trans m))).elim
    · exact (Bool.false_ne_true (n.symm.trans (one.trans m))).elim
  · have apart : region b s ≠ region b v := fun e => by linarith [band_size e]
    exact (untied apart (seam gb x) two).elim

def FiniteAt (h : ℕ) (j : ℕ) (label : Sender) :=
  ∀ s t v w, Agree h s v → Agree j t w → label s t = label v w

theorem cost_split (hh : 4 ≤ h) (fa : aware h f) (gb : aware j g) :
    FiniteAt h j (weave b a f g) := by
  intro s t v w k n
  rw [weave,weave,fa _ _ k,gb _ _ n,region_seen b (by omega : 3 ≤ h) _ _ k]

def token (b : Bool) (h : ℕ) :=
  if endBit h then natural b h else opposite b h

def exponent (h : ℕ) := if endBit h then h+1 else h+2

theorem token_ok (b : Bool) (hh : 4 ≤ h) :
    Good b h (r^(exponent h)) (token b h) true ∧ aware h (token b h) := by
  rw [token,exponent]
  split
  · rename_i k
    have p := plain b h
    rw [k] at p
    exact ⟨p,seen _ _⟩
  · exact alt b (by omega)

theorem exp_lo (h : ℕ) : h+1 ≤ exponent h := by unfold exponent; split <;> omega
theorem exp_hi (h : ℕ) : exponent h ≤ h+2 := by unfold exponent; split <;> omega

end
end D0.Condensed.Exchange.Palette

/- TwoSignals -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {h j k l : ℕ} {s t v w : History} {δ ε : ℝ}


def frontCode (h l : ℕ) := weave false (endBit l) (token false h) (natural true l)
def rearCode (h l : ℕ) : Sender := fun s t =>
  weave true (endBit h) (token true l) (natural false h) t s

def SafeAt (h l k : ℕ) (tag : Sender) :=
  FiniteAt h l tag ∧
    ∀ s t v w δ, δ < r^k → LiftClose δ s t v w → tag s t = tag v w →
      cut h s = cut h v ∧ cut l t = cut l w

theorem scale (k : ℕ) (small : δ < r^(k+2)) : (φ+1)*δ < r^k := by
  have p := mul_lt_mul_of_pos_left small (show 0 < φ+1 by positivity)
  have e := scale_q (show 0 < k+1 by omega)
  rw [Nat.add_sub_cancel] at e
  exact p.trans_eq e

theorem forward (hh : 4 ≤ h) (l : ℕ) :
    SafeAt h l (max (exponent h) (l+3)) (frontCode h l) := by
  obtain ⟨ok,f⟩ := token_ok false hh
  refine ⟨cost_split hh f (seen true l),?_⟩
  intro s t v w δ a b eq
  have small := a.trans_le (power (le_max_left _ _))
  have old := scale (l+1) (a.trans_le (power (le_max_right _ _)))
  have low := exp_lo h
  exact intact hh ok (plain true l) (power (by omega))
    (directions b small old (power (by omega)) (by
      simpa only [pow_one] using power (by omega : 1 ≤ l+1))) eq

theorem backward (hh : 4 ≤ h) (hl : 4 ≤ l) :
    SafeAt h l (max (h+1) (exponent l+2)) (rearCode h l) := by
  obtain ⟨ok,f⟩ := token_ok true hl
  refine ⟨fun s t v w a b => cost_split hl f (seen false h) t s w v b a,?_⟩
  intro s t v w δ a b eq
  have small := a.trans_le (power (le_max_left _ _))
  have old := scale (exponent l) (a.trans_le (power (le_max_right _ _)))
  have low := exp_lo l
  exact (intact hl ok (plain false h) (power (by omega))
    (swap_routes (directions b small old (power (by omega)) (by
      simpa only [pow_one] using power (by omega : 1 ≤ exponent l)))) eq).symm

/-- k is the stricter exponent of the two observed directions. -/
def requested (h l : ℕ) := max (h+1) (l+3)
def select (h l : ℕ) :=
  if exponent h ≤ requested h l then frontCode h l else rearCode h l

def FitsBudget (h l : ℕ) :=
  exponent h ≤ requested h l ∨ (4 ≤ l ∧ exponent l+2 ≤ requested h l)

theorem optimal (hh : 4 ≤ h) (ready : FitsBudget h l) :
    SafeAt h l (requested h l) (select h l) := by
  rw [select]
  split
  · rename_i e
    have := exp_lo h
    unfold requested at *
    rw [show max (h+1) (l+3) = max (exponent h) (l+3) by omega]
    exact forward hh _
  · rename_i ne
    obtain ⟨hl,le⟩ := ready.resolve_left ne
    have := exp_lo l
    unfold requested at *
    rw [show max (h+1) (l+3) = max (h+1) (exponent l+2) by omega]
    exact backward hh hl

theorem cases_of_price {price : ℕ} (hh : 6 ≤ h) :
    FitsBudget h (max 4 (h-price)) ↔ price ≠ 2 ∨ h%3 ≠ 2 := by
  unfold FitsBudget requested exponent
  simp only [edge_one,decide_eq_true_eq]
  split_ifs <;> omega

theorem primary (h : ℕ) (price : ℕ) (small : price ≤ 1) : FitsBudget h (h-price) := by
  exact Or.inl ((exp_hi h).trans (by unfold requested; omega))

end
end D0.Condensed.Exchange.Palette

/- BackLimit -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

theorem anti {v w : Word} {t : ℝ}
    (p : posCoord v - posCoord w = (r-1)*t)
    (q : negCoord v - negCoord w = (φ+1)*t) :
    Near |t| (torusCode v) (torusCode w) := by
  rw [inv_p v,inv_p w] at p
  rw [inv_q v,inv_q w] at q
  have x : (codePoint v).1 - (codePoint w).1 = t := by
    apply mul_left_cancel₀ (show r+φ ≠ 0 by positivity)
    linear_combination p+q
  have y : (codePoint v).2 - (codePoint w).2 = -t := by linear_combination p-r*x
  exact (near_mk _ (codePoint v) (codePoint w)).mpr
    ⟨0,0,by rw [x,Int.cast_zero,sub_zero],by rw [y,Int.cast_zero,sub_zero,abs_neg]⟩

theorem unscaled (s t : History) : r*posCoord (join s t) = z s := by
  rw [← p_raw,join_raw]

theorem pivot (b : Bool) (t : History) : posCoord (join (twin b) t) = 1 := by
  apply mul_left_cancel₀ r_pos.ne'
  rw [unscaled,twin_equal,mul_one]

theorem old_pad (n : ℕ) (t : History) : Q (padA n t) = (-r)^n * Q t := by
  induction n with
  | zero => rw [padA,pow_zero,one_mul]
  | succ n ih => rw [padA,rear_A,ih,pow_succ',mul_assoc]

def nearPast (n : ℕ) (b : Bool) := padA n (rearTwin b)
def farPast (n : ℕ) := padA n (put true (put true (rearTwin true)))
noncomputable def dy (n : ℕ) := -((-r)^n * r^6)

theorem named_size (n : ℕ) : |dy n| = r^(n+6) := by
  rw [dy,abs_neg,abs_mul,abs_pow,abs_neg,abs_of_pos r_pos,abs_of_pos (pow_pos r_pos _),pow_add]

theorem old_step (n : ℕ) (b : Bool) :
    Q (farPast n) - Q (nearPast n b) = (φ+1)*dy n := by
  rw [farPast,nearPast,old_pad,old_pad,rear_A,rear_A,rear_equal,rear_equal,dy]
  linear_combination (-r)^n * (r^5 * r_mul_phi + r^3 * (r+1) * r_law)

theorem tilted (n : ℕ) :
    ∃ s, ∀ a b, Near (r^(n+6)) (tor s (farPast n)) (tor (twin a) (nearPast n b)) := by
  have d : |dy n| ≤ 1 := (named_size n).le.trans (pow_le_one₀ r_pos.le r_lt.le)
  have ctrl : |(r-1)*dy n| ≤ 1-r := by
    rw [abs_mul,abs_of_nonpos (by linarith [r_lt] : r-1 ≤ 0)]
    nlinarith [r_lt]
  rw [abs_le] at ctrl
  have p : 0 ≤ r*(1+(r-1)*dy n) := mul_nonneg r_pos.le (by linarith [r_pos])
  have q : r*(1+(r-1)*dy n) ≤ 1 := by nlinarith [r_law,r_bounds]
  obtain ⟨s,e⟩ := exists_z p q
  refine ⟨s,fun a b => ?_⟩
  rw [← named_size]
  apply anti
  · rw [pivot]
    apply mul_left_cancel₀ r_pos.ne'
    rw [mul_sub,unscaled,e]
    ring
  · rw [rear,rear,old_step]

theorem coincident (n : ℕ) (a b : Bool) :
    tor (twin a) (nearPast n b) = tor (twin true) (nearPast n true) := by
  have m : Near |(0:ℝ)| (tor (twin a) (nearPast n b)) (tor (twin true) (nearPast n true)) :=
    anti (by rw [pivot,pivot,sub_self,mul_zero])
      (by rw [rear,rear,nearPast,nearPast,old_pad,old_pad,rear_equal,rear_equal,sub_self,mul_zero])
  rw [abs_zero] at m
  exact near_zero.mp m

end
end D0.Condensed.Exchange.Palette

/- FiveOld -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {h j k l : ℕ} {s t v w : History} {δ ε : ℝ}


theorem peel (n : ℕ) (s t : History)
    (e : cut (n+3) (padA n s) = cut (n+3) (padA n t)) :
    cut 3 s = cut 3 t := by
  induction n with
  | zero => exact e
  | succ n ih =>
    rw [padA,padA,cut_put,cut_put,show n+1+2+1-cost true=n+3 by simp [cost]] at e
    exact ih (List.cons.inj e).2

theorem old_three (n : ℕ) (a : Bool) :
    cut (n+3) (farPast n) ≠ cut (n+3) (nearPast n a) := by
  intro same
  have f := peel n _ _ same
  cases a <;> simp [rearTwin,cut_succ,put_zero,drop_put,cost,allB] at f

def scene (s t : History) : Triple := (⟨0,by decide⟩,s,t)

noncomputable def viewFive (n : ℕ) (s : History) : Five → X
  | none => loadPair (scene s (farPast n))
  | some i => loadPair (scene (twin i.1) (nearPast n i.2))

theorem distinguish (n : ℕ) (s : History) (pos : 0 < h) (i j : Five)
    (p : cut h (beta (viewFive n s i)) = cut h (beta (viewFive n s j)))
    (q : cut (n+3) (tap (viewFive n s i)) = cut (n+3) (tap (viewFive n s j))) :
    i = j := by
  cases i <;> cases j <;> simp only [viewFive,scene,load_beta,load_tap] at p q
  · rfl
  · exact (old_three _ _ q).elim
  · exact (old_three _ _ q.symm).elim
  · apply congrArg some
    apply Prod.ext
    · have e := Depth.last_visible (by omega : 2*0 < h) p
      rwa [twin_letter,twin_letter] at e
    · have e := peel n _ _ q
      exact Depth.last_visible (i:=0) (by decide) e

noncomputable def report (x : X) := tor (beta x) (tap x)

theorem same_report (hh : 0 < h) (hl : 3 ≤ l) (wide : r^(l+3) ≤ 2*ε) :
    ∃ (f : Five → X) (y : Torus2), (∀ i, Near ε (report (f i)) y) ∧
      ∀ i j, cut h (beta (f i)) = cut h (beta (f j)) →
        cut l (tap (f i)) = cut l (tap (f j)) → i = j := by
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le hl
  rw [add_comm 3 n] at wide ⊢
  obtain ⟨s,ok⟩ := tilted n
  obtain ⟨y,a,b⟩ := midpoint_iff.mp ((ok true true).mono wide)
  refine ⟨viewFive n s,y,?_,distinguish _ _ hh⟩
  rintro (_|i)
  · simp only [report,viewFive,scene,load_beta,load_tap]
    exact a
  · simp only [report,viewFive,scene,load_beta,load_tap]
    rw [coincident]
    exact b

end
end D0.Condensed.Exchange.Palette

/- Channel -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Paid.Rig} {h l j k price K : ℕ} {ε : ℝ}


def Answers (R : Paid.Rig) (h j : ℕ) (ε : ℝ) (K : ℕ) :=
  ∃ (name : X → Fin K) (read : Fin K → Torus2 → Paid.Program → Answer),
    ReadsAt j name ∧ ∀ x y, Near ε (report x) y → read (name x) y = Paid.live R h x

theorem actual_pair (pass : Paid.Suite R price h) (x y : X) :
    Paid.live R h x = Paid.live R h y ↔
      cut h (beta x) = cut h (beta y) ∧ cut (h-price) (tap x) = cut (h-price) (tap y) := by
  have same (z : X) : Paid.live R h z = Paid.reply drive refFee price h z :=
    (Paid.suite_iff.mp pass _ le_rfl _).trans (funext (Paid.model_eq _ _ _))
  rw [same,same,Paid.exact_pair drive_first drive_second]

theorem to_forward (pass : Paid.Suite R price h) (ok : Answers R h j ε K) :
    AtDepth drive refFee j h 0 ε K := by
  obtain ⟨n,d,a,b⟩ := ok
  refine ⟨n,fun i y w => d i y (Paid.straight w),a,?_⟩
  intro x y e
  have view : sight drive 0 x = report x := by
    rw [sight,← Port.measured drive_first drive_second]
    change readout (imageOf x) = _
    rw [readout,full,image_first,image_second]
    rfl
  rw [view] at e
  funext w
  dsimp only
  rw [b _ _ e,Paid.suite_iff.mp pass _ le_rfl,Paid.model_eq,Paid.push_button]

theorem at_least (pass : Paid.Suite R price h) (hh : 3 ≤ h) (he : 0 ≤ ε)
    (ok : Answers R h j ε K) : 4 ≤ K :=
  two_bits_needed drive_first ((comparisons_iff drive_first).mpr drive_second)
    hh he (to_forward pass ok)

theorem rear_five (pass : Paid.Suite R price h) (hl : 3 ≤ h-price)
    (wide : r^(h-price+3) ≤ 2*ε) (ok : Answers R h j ε K) : 5 ≤ K := by
  obtain ⟨x,y,insideY,dist⟩ := same_report (h:=h) (by omega) hl wide
  obtain ⟨n,d,_,b⟩ := ok
  have inj : Injective (n ∘ x) := by
    intro i g e
    have eq : Paid.live R h (x i) = Paid.live R h (x g) := by
      rw [← b _ _ (insideY i),← b _ _ (insideY g),show n (x i) = n (x g) from e]
    obtain ⟨u,v⟩ := (actual_pair pass _ _).mp eq
    exact dist _ _ u v
  simpa [Five] using Fintype.card_le_of_injective _ inj

theorem required (pass : Paid.Suite R price h) (hh : 4 ≤ h) (he : 0 ≤ ε)
    (ok : Answers R h j ε 4) : stage h ≤ j ∧ 2*ε < r^(requested h (h-price)) := by
  obtain ⟨a,b⟩ := (joint drive_first ((comparisons_iff drive_first).mpr drive_second)
    hh (by omega : 2*0+2 ≤ h) he).mp (to_forward pass ok)
  rw [Nat.sub_zero] at b
  refine ⟨a,?_⟩
  unfold requested
  by_cases high : h-price+3 ≤ h+1
  · rw [max_eq_left high]; exact b
  · rw [max_eq_right (by omega)]
    by_contra! tooBig
    have := rear_five pass (by omega) tooBig ok
    omega

def number (p : Pair) : Fin 4 :=
  ⟨2*p.1.toNat+p.2.toNat,by rcases p with ⟨_|_,_|_⟩ <;> decide⟩

theorem distinguish_tag : Injective number := by
  rintro ⟨_|_,_|_⟩ ⟨_|_,_|_⟩ <;> decide

def rawTag (tag : Sender) (h v : ℕ) :=
  number (tag (finiteStream (letters h v)) (finiteStream (extraBits h v)))

theorem raw_tag {tag : Sender} (ok : FiniteAt h l tag) (le : l ≤ h) (x : X) :
    rawTag tag h (lower x h).val = number (tag (beta x) (tap x)) := by
  rw [rawTag,letters_ok,extra_ok]
  exact congrArg number (ok _ _ _ _ (prefix_agree _ _) (fun i p => prefix_agree _ _ _ (p.trans_le le))).symm

end
end D0.Condensed.Exchange.Palette

/- Optimum -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Paid.Rig} {h l j k price K : ℕ} {ε : ℝ}


theorem sufficient (pass : Paid.Suite R price h) {tag : Sender}
    (good : SafeAt h l k tag) (lo : h-price ≤ l) (hi : l ≤ h)
    (level : stage h ≤ j) (small : 2*ε < r^k) : Answers R h j ε 4 := by
  classical
  let n := fun x : X => rawTag tag h (lower x h).val
  let test (i : Fin 4) (y : Torus2) := ∃ x, n x = i ∧ Near ε (report x) y
  let receiver (i : Fin 4) (y : Torus2) : Paid.Program → Answer :=
    if p : test i y then Paid.live R h p.choose else fun _ => none
  refine ⟨n,receiver,ReadsAt.mono (n:=stage h)
    ⟨fun a => rawTag tag h a.val,fun _ => rfl⟩ level,?_⟩
  intro x y hit
  have p : test (n x) y := ⟨x,rfl,hit⟩
  rw [show receiver (n x) y = _ from dif_pos p]
  obtain ⟨e,v⟩ := p.choose_spec
  have canon (v : X) : n v = number (tag (beta v) (tap v)) := raw_tag good.1 hi _
  have e' := (canon p.choose).symm.trans (e.trans (canon x))
  have q := good.2 _ _ _ _ (ε+ε) (by linarith) (outward (v.add hit.symm)) (distinguish_tag e')
  exact (actual_pair pass _ _).mpr ⟨q.1,coarsen lo q.2⟩

theorem resolved (pass : Paid.Suite R price h) (hh : 4 ≤ h) (he : 0 ≤ ε)
    (ready : FitsBudget h (h-price)) :
    Answers R h j ε 4 ↔ stage h ≤ j ∧ 2*ε < r^(requested h (h-price)) :=
  ⟨required pass hh he,fun ⟨a,b⟩ => sufficient pass (optimal hh ready) le_rfl
    (Nat.sub_le _ _) a b⟩

theorem fast_turn (pass : Paid.Suite R price h) (hh : 4 ≤ h) (he : 0 ≤ ε)
    (p : price ≤ 1) :
    Answers R h j ε 4 ↔ stage h ≤ j ∧ 2*ε < r^(h-price+3) := by
  rw [resolved pass hh he (primary _ _ p),requested,max_eq_right (by omega)]

theorem full_price (pass : Paid.Suite R price h) (hh : 6 ≤ h) (he : 0 ≤ ε)
    (ok : price ≠ 2 ∨ h%3 ≠ 2) :
    Answers R h j ε 4 ↔ stage h ≤ j ∧ 2*ε < r^(requested h (h-price)) := by
  refine ⟨required pass (by omega) he,fun ⟨a,b⟩ => ?_⟩
  have f := (cases_of_price (price:=price) hh).mpr ok
  apply sufficient pass (optimal (by omega) f) (by omega) (by omega) a
  rw [show requested h (max 4 (h-price)) = requested h (h-price) by unfold requested; omega]
  exact b

theorem guarantee (pass : Paid.Suite R price h) (hh : 4 ≤ h) (a : stage h ≤ j)
    (b : 2*ε < r^(max (h+2) (h-price+3))) : Answers R h j ε 4 :=
  sufficient pass (forward hh (h-price)) le_rfl (Nat.sub_le _ _) a
    (b.trans_le (power (max_le_max (exp_hi h) le_rfl)))

theorem example22 (he : 0 ≤ ε) :
    Answers (Paid.model 1) 22 j ε 4 ↔ stage 22 ≤ j ∧ 2*ε < r^24 :=
  fast_turn (Paid.suite_iff.mpr (fun _ _ _ => rfl)) (by decide) he (by decide)

end
end D0.Condensed.Exchange.Palette

/- Determined -/
namespace D0.Condensed.Exchange.Palette
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {b a c : Bool} {j h : ℕ} {f g : History → Bool} {d l t : ℝ}


def Uses (h : ℕ) (f : History → Bool) :=
  ∀ s t, cut h s = cut h t → f s = f t

theorem more (ok : Uses j f) (le : j ≤ h) : Uses h f :=
  fun _ _ e => ok _ _ (coarsen le e)

theorem uses_glue (fa : Uses j f) (gb : Uses (j-1) g) :
    Uses (j+1) (stitch b a f g) := by
  intro s v h
  rw [cut_succ,cut_succ,List.cons.injEq] at h
  obtain ⟨p,k⟩ := h
  rw [p] at k
  rw [stitch,stitch,p]
  cases e : v 0
  · rw [e,show j+1-cost false = j-1 by simp [cost]] at k
    simp only [Bool.false_eq_true,if_false,gb _ _ k]
  · rw [e,show j+1-cost true = j by simp [cost]] at k
    simp only [if_true,fa _ _ k]

theorem usual (b : Bool) (h : ℕ) : Uses h (natural b h) := by
  induction h using Nat.strong_induction_on with
  | h h ih =>
    cases h with
    | zero => rw [natural]; exact fun _ _ _ => rfl
    | succ j => rw [natural]; exact uses_glue (ih j (by omega)) (ih (j-1) (by omega))

theorem flex_uses (b : Bool) (h : ℕ) (e : Bool) : Uses (h+1) (flexible b h e) := by
  induction h generalizing e with
  | zero =>
    intro s t eq
    have k : s 0 = t 0 := Depth.last_visible (by decide : 2*0<1) eq
    simp only [flexible,k]
  | succ j ih =>
    exact uses_glue (ih _) (more (usual b (j-1)) (by omega))

theorem token_uses (b : Bool) (hh : 4 ≤ h) : Uses (exponent h - 1) (token b h) := by
  rw [token,exponent]
  split
  · rw [Nat.add_sub_cancel]
    exact usual _ _
  · rw [opposite,show h+2-1=h+1 by omega]
    apply uses_glue (more (usual _ _) (by omega))
    rw [show h-1=(h-2)+1 by omega]
    exact flex_uses _ _ _

def Depends (k : ℕ) (send : Sender) :=
  ∀ s t v w, cut (k-1) s = cut (k-1) v → cut (k-3) t = cut (k-3) w → send s t = send v w

theorem front_dep (hh : 4 ≤ h) (l : ℕ) :
    Depends (max (exponent h) (l+3)) (frontCode h l) := by
  intro s t v w x y
  have := exp_lo h
  rw [frontCode,weave,weave,more (token_uses false hh) (by omega) _ _ x,
    fixed_region (b:=false) hh (coarsen (by omega) x),
    more (usual true l) (by omega) _ _ y]

theorem rear_dep {l : ℕ} (h : ℕ) (hl : 4 ≤ l) :
    Depends (max (h+1) (exponent l+2)) (rearCode h l) := by
  intro s t v w x y
  have := exp_lo l
  rw [rearCode,rearCode,weave,weave,more (token_uses true hl) (by omega) _ _ y,
    fixed_region (b:=true) hl (coarsen (by omega) y),
    more (usual false h) (by omega) _ _ x]

theorem chosen_dep {l : ℕ} (hh : 4 ≤ h) (ready : FitsBudget h l) :
    Depends (requested h l) (select h l) := by
  rw [select]
  split
  · rename_i e
    have := exp_lo h
    unfold requested at *
    rw [show max (h+1) (l+3) = max (exponent h) (l+3) by omega]
    exact front_dep hh _
  · rename_i ne
    obtain ⟨hl,le⟩ := ready.resolve_left ne
    have := exp_lo l
    unfold requested at *
    rw [show max (h+1) (l+3) = max (h+1) (exponent l+2) by omega]
    exact rear_dep _ hl

end
end D0.Condensed.Exchange.Palette
