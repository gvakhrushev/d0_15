import D0Gauge

/- Atlas -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


theorem constants : 618/1000 < r ∧ r < 619/1000 := by
  constructor
  · by_contra! e
    linarith [mul_le_mul_of_nonneg_left e r_pos.le,r_law]
  · by_contra! e
    linarith [mul_le_mul_of_nonneg_left e r_pos.le,r_law]

/-- The two unknown normalized displacements lie in [-1/2,1/2].
Multiply physical displacements by sqrt(5)/r^h. -/
def Shape (x y : ℝ) := ∃ u v : ℝ, |u| ≤ 1/2 ∧ |v| ≤ 1/2 ∧
  x = φ*u+v ∧ y = φ^2*u-r*v

theorem mirror (p : Shape x y) : Shape (-x) (-y) := by
  obtain ⟨u,v,a,b,rfl,rfl⟩ := p
  exact ⟨-u,-v,by rwa [abs_neg],by rwa [abs_neg],by ring,by ring⟩

theorem edges (p : Shape x y) :
    -(131/100) ≤ x ∧ -(162/100) ≤ y ∧ 0 ≤ 131/100+x + φ*(1+y) ∧
    0 ≤ 131/100+x - r*(1+y) ∧ 131/100+x - r*(1+y) ≤ 1384/1000 := by
  obtain ⟨u,v,a,b,rfl,rfl⟩ := p
  rw [abs_le] at a b
  have e := mul_le_mul_of_nonneg_left a.1 Real.goldenRatio_pos.le
  have f := mul_le_mul_of_nonneg_left a.1 (sq_nonneg φ)
  have z := mul_le_mul_of_nonneg_left b.2 r_pos.le
  have s : (φ*u+v) + φ*(φ^2*u-r*v) = (φ+φ^3)*u := by
    linear_combination -v*r_mul_phi
  have w : (φ*u+v) - r*(φ^2*u-r*v) = (1+r^2)*v := by
    linear_combination -φ*u*r_mul_phi
  have k := mul_le_mul_of_nonneg_left a.1 (by positivity : 0 ≤ φ+φ^3)
  have l := mul_le_mul_of_nonneg_left b.1 (by positivity : 0 ≤ 1+r^2)
  have m := mul_le_mul_of_nonneg_left b.2 (by positivity : 0 ≤ 1+r^2)
  have t : φ^3 = 2*φ+1 := by linear_combination (φ+1)*Real.goldenRatio_sq
  refine ⟨?_,?_,?_,?_,?_⟩ <;> linarith [constants,r_law,Real.goldenRatio_sq,r_phi]

end
end D0.Condensed.Exchange.Advice

/- Panels -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


/-- Sufficient linear inequalities on the lower half. -/
theorem strips (p : Shape x y) (neg : y ≤ 0) :
    -(131/100) ≤ x ∧ -(162/100) ≤ y ∧ x ≤ 1 ∧
    (y < -(142/100) → -(67/100) ≤ x) ∧
    (-(57/100) ≤ y → -(105/100) ≤ x) ∧
    (y < -(85/100) → x ≤ 18/100) ∧
    (y < -(8/100) → x ≤ 65/100) := by
  obtain ⟨l,u,a,b,c⟩ := edges p
  have low := constants.1
  have high := constants.2
  refine ⟨l,u,?_,?_,?_,?_,?_⟩
  · linarith [mul_nonpos_of_nonneg_of_nonpos r_pos.le neg]
  · intro h
    linarith [mul_lt_mul_of_pos_left h Real.goldenRatio_pos,r_phi]
  · intro h
    linarith [mul_le_mul_of_nonneg_left h r_pos.le]
  · intro h
    linarith [mul_lt_mul_of_pos_left h r_pos]
  · intro h
    linarith [mul_lt_mul_of_pos_left h r_pos]

abbrev Eight := Bool × Bool × Bool

def point8 : Bool × Bool → ℚ × ℚ
  | (false,false) => (-885/1000,-995/1000)
  | (false,true) => (-625/1000,-345/1000)
  | (true,false) => (-225/1000,425/1000)
  | (true,true) => (245/1000,1195/1000)

def offset (i : Eight) :=
  let c := point8 i.2
  if i.1 then (-c.1,-c.2) else c

def Contains (i : Eight) (x y : ℝ) :=
  |x-(offset i).1| ≤ 17/40 ∧ |y-(offset i).2| ≤ 17/40

theorem inverted {i : Eight} (p : Contains i (-x) (-y)) : Contains (!i.1,i.2) x y := by
  rcases i with ⟨_|_,v⟩ <;>
    simp only [Contains,offset,if_true,Bool.false_eq_true,if_false,Bool.not_false,Bool.not_true,
      Rat.cast_neg,abs_le] at * <;> constructor <;> constructor <;> linarith

theorem lower_half (p : Shape x y) (neg : y ≤ 0) : ∃ i, Contains i x y := by
  obtain ⟨a,b,c,d,e,f,g⟩ := strips p neg
  by_cases h : y < -(142/100)
  · refine ⟨(true,true,true),?_⟩
    norm_num [Contains,offset,point8,abs_le]
    constructor <;> constructor <;> linarith [d h,f (by linarith)]
  by_cases l : x ≤ -(46/100) ∧ y ≤ -(57/100)
  · refine ⟨(false,false,false),?_⟩
    norm_num [Contains,offset,point8,abs_le]
    constructor <;> constructor <;> linarith
  by_cases m : -(77/100) ≤ y
  · by_cases n : x ≤ -(20/100)
    · have q : -(57/100) ≤ y ∨ -(46/100) ≤ x := by grind
      refine ⟨(false,false,true),?_⟩
      norm_num [Contains,offset,point8,abs_le]
      rcases q with q|q
      · constructor <;> constructor <;> linarith [e q]
      · constructor <;> constructor <;> linarith
    by_cases t : x ≤ 65/100
    · refine ⟨(true,true,false),?_⟩
      norm_num [Contains,offset,point8,abs_le]
      constructor <;> constructor <;> linarith
    · have t' : -(8/100) ≤ y := le_of_not_gt (mt g t)
      refine ⟨(true,false,true),?_⟩
      norm_num [Contains,offset,point8,abs_le]
      constructor <;> constructor <;> linarith
  · have low : -(46/100) < x := lt_of_not_ge (fun w => l ⟨w,by linarith⟩)
    by_cases n : x ≤ 18/100
    · refine ⟨(true,true,true),?_⟩
      norm_num [Contains,offset,point8,abs_le]
      constructor <;> constructor <;> linarith
    · have t : -(85/100) ≤ y := le_of_not_gt (mt f n)
      refine ⟨(true,true,false),?_⟩
      norm_num [Contains,offset,point8,abs_le]
      constructor <;> constructor <;> linarith [g (by linarith)]

theorem cover (p : Shape x y) : ∃ i, Contains i x y := by
  rcases le_total y 0 with l|l
  · exact lower_half p l
  obtain ⟨i,e⟩ := lower_half (mirror p) (neg_nonpos.mpr l)
  exact ⟨_,inverted e⟩

end
end D0.Condensed.Exchange.Advice

/- Locality -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


theorem unwrap {i : ℤ} (tiny : |a| < 1/2) (p : |a-i| ≤ ε) : |a| ≤ ε := by
  rcases le_total 0 a with l|l
  · rw [abs_of_nonneg l] at tiny ⊢
    exact wrap tiny p
  · rw [abs_of_nonpos l] at tiny ⊢
    exact wrap (i:=-i) tiny (by rw [Int.cast_neg,← neg_sub',abs_neg]; exact p)

theorem local_bound (h3 : 3 ≤ h) (p : |u false s-u false v| ≤ r^h)
    (q : |u true t-u true w| ≤ r^h) (close : Near ε (tor s t) (tor v w)) :
    |(atPlane s t).1-(atPlane v w).1| ≤ ε ∧ |(atPlane s t).2-(atPlane v w).2| ≤ ε := by
  obtain ⟨i,j,a,b⟩ := (near_mk _ (atPlane s t) (atPlane v w)).mp close
  rw [abs_le] at p q
  have l := widths h h
  have z := (mul_lt_mul_iff_right₀ denom).mpr (tiny h3 (le_refl h))
  have m : φ*r^h+r^h ≤ (φ+r)*breadth h h := by
    rw [l,Real.goldenRatio_sq]
    linarith [mul_pos r_pos (pow_pos r_pos h)]
  refine ⟨unwrap ?_ a,unwrap ?_ b⟩
  · rw [abs_lt]
    constructor <;> apply (mul_lt_mul_iff_right₀ denom).mp <;>
      linarith [fwd s t,fwd v w,mul_le_mul_of_nonneg_left p.1 Real.goldenRatio_pos.le,
        mul_le_mul_of_nonneg_left p.2 Real.goldenRatio_pos.le]
  · rw [abs_lt]
    constructor <;> apply (mul_lt_mul_iff_right₀ denom).mp <;>
      linarith [rev s t,rev v w,mul_le_mul_of_nonneg_left p.1 (sq_nonneg φ),
        mul_le_mul_of_nonneg_left p.2 (sq_nonneg φ),
        mul_le_mul_of_nonneg_left q.1 r_pos.le,mul_le_mul_of_nonneg_left q.2 r_pos.le]

theorem square_gap : 3*((φ+r)*r^2) < φ^2 := by
  have e : (φ+r)*r^2 = 3*r-1 := by
    linear_combination r*r_mul_phi + (r-1)*r_law
  linarith [r_phi,constants,Real.goldenRatio_sq]

theorem distinguish8 (h3 : 3 ≤ h) (sm : ε < r^(h+2))
    (p : |u false s-u false v| ≤ r^h) (q : |u true t-u true w| ≤ r^h)
    (close : Near ε (tor s t) (tor v w)) :
    |u true t-u true w| < r^h ∧ (u true t = u true w → 3*|u false s-u false v| < r^h) := by
  obtain ⟨a,b⟩ := local_bound h3 p q close
  rw [abs_le] at a b
  have e : u true t-u true w =
      φ*((atPlane s t).1-(atPlane v w).1) - ((atPlane s t).2-(atPlane v w).2) := by
    rw [u,u,if_pos rfl,if_pos rfl,add_sub_add_right_eq_sub,← rear s,← rear v,inv_q,inv_q,
      atPlane,atPlane]
    ring
  have l : |u true t-u true w| < r^h := by
    rw [e,abs_lt]
    constructor <;> linarith [Palette.scale h sm,mul_le_mul_of_nonneg_left a.1 Real.goldenRatio_pos.le,
      mul_le_mul_of_nonneg_left a.2 Real.goldenRatio_pos.le]
  refine ⟨l,?_⟩
  intro same
  rw [← abs_of_pos (by norm_num : (0:ℝ) < 3),← abs_mul,abs_lt]
  have h₀ := rev s t
  rw [same] at h₀
  have lim := mul_lt_mul_of_pos_left sm denom
  rw [pow_add] at lim
  constructor <;> apply (mul_lt_mul_iff_right₀ (pow_pos Real.goldenRatio_pos 2)).mp <;>
    linarith [rev v w,mul_le_mul_of_nonneg_left b.1 denom.le,
      mul_le_mul_of_nonneg_left b.2 denom.le,mul_lt_mul_of_pos_right square_gap (pow_pos r_pos h)]

end
end D0.Condensed.Exchange.Advice

/- Packing8 -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


def Assisted (h K : ℕ) (ε : ℝ) :=
  ∃ (msg : X → Fin K) (read : Sheet h → Fin K → Torus2),
    ∀ x, Near ε (Palette.report x) (read (lower x h) (msg x))

abbrev Pin := Fin 4 × Fin 2

theorem trials (h : ℕ) :
    ∃ S T : Pin → History, ∀ i j,
      lower (Gauge.prep (S i) (T i)) h = lower (Gauge.prep (S j) (T j)) h ∧
      u false (S i)-u false (S j) = r^h*((i.1.val:ℝ)/3 - j.1.val/3) ∧
      u true (T i)-u true (T j) = r^h*((i.2.val:ℝ) - j.2.val) := by
  obtain ⟨s,a⟩ := segment false false h
  obtain ⟨t,b⟩ := segment true false h
  have p (i : Pin) : (i.1.val:ℝ)/3 ∈ Set.Icc (0:ℝ) 1 := by
    have d : (i.1.val:ℝ) ≤ 3 := by exact_mod_cast (show i.1.val ≤ 3 by omega)
    exact ⟨by positivity,by linarith⟩
  have q (i : Pin) : (i.2.val:ℝ) ∈ Set.Icc (0:ℝ) 1 :=
    ⟨by positivity,by exact_mod_cast (show i.2.val ≤ 1 by omega)⟩
  choose S sfix ps using fun i => a _ (p i)
  choose T tfix pt using fun i => b _ (q i)
  simp only [Bool.false_eq_true,if_false] at ps pt
  refine ⟨S,T,?_⟩
  intro i j
  refine ⟨?_,?_,?_⟩
  · exact (identical (opened h) (sfix i) (tfix i)).trans
      (identical (opened h) (sfix j) (tfix j)).symm
  · linear_combination ps i - ps j
  · linear_combination pt i - pt j

theorem apart (h3 : 3 ≤ h) (sm : ε < r^(h+2)) {i j : Pin}
    (p : u false s-u false v = r^h*((i.1.val:ℝ)/3-j.1.val/3))
    (q : u true t-u true w = r^h*((i.2.val:ℝ)-j.2.val))
    (near : Near ε (tor s t) (tor v w)) : i = j := by
  have pos := pow_pos r_pos h
  have f (i j : Fin 4) : |(i.val:ℝ)/3-j.val/3| ≤ 1 := by
    fin_cases i <;> fin_cases j <;> norm_num
  have g (i j : Fin 2) : |(i.val:ℝ)-j.val| ≤ 1 := by
    fin_cases i <;> fin_cases j <;> norm_num
  have a : |u false s-u false v| ≤ r^h := by
    rw [p,abs_mul,abs_of_pos pos]; simpa only [mul_one] using mul_le_mul_of_nonneg_left (f i.1 j.1) pos.le
  have b : |u true t-u true w| ≤ r^h := by
    rw [q,abs_mul,abs_of_pos pos]; simpa only [mul_one] using mul_le_mul_of_nonneg_left (g i.2 j.2) pos.le
  obtain ⟨k,z⟩ := distinguish8 h3 sm a b near
  rw [q,abs_mul,abs_of_pos pos] at k
  have e : |(i.2.val:ℝ)-j.2.val| < 1 := (mul_lt_mul_iff_right₀ pos).mp (by rwa [mul_one])
  have d : i.2 = j.2 := by
    rw [abs_lt] at e
    have a : i.2.val < j.2.val+1 := by
      exact_mod_cast (show (i.2.val:ℝ) < j.2.val+1 by linarith)
    have b : j.2.val < i.2.val+1 := by
      exact_mod_cast (show (j.2.val:ℝ) < i.2.val+1 by linarith)
    omega
  rw [d,sub_self,mul_zero] at q
  specialize z (sub_eq_zero.mp q)
  rw [p,abs_mul,abs_of_pos pos,mul_left_comm] at z
  have n : 3*|(i.1.val:ℝ)/3-j.1.val/3| < 1 :=
    (mul_lt_mul_iff_right₀ pos).mp (by rwa [mul_one])
  refine Prod.ext ?_ d
  have z' : |(i.1.val:ℝ)/3-j.1.val/3| < 1/3 := by linarith
  rw [abs_lt] at z'
  have a : i.1.val < j.1.val+1 := by
    exact_mod_cast (show (i.1.val:ℝ) < j.1.val+1 by linarith)
  have b : j.1.val < i.1.val+1 := by
    exact_mod_cast (show (j.1.val:ℝ) < i.1.val+1 by linarith)
  omega

theorem at_least_eight (h3 : 3 ≤ h) (sm : 2*ε < r^(h+2)) (ok : Assisted h K ε) :
    8 ≤ K := by
  obtain ⟨S,T,fit⟩ := trials h
  obtain ⟨a,g,e⟩ := ok
  let x (i : Pin) := Gauge.prep (S i) (T i)
  have inj : Injective (a ∘ x) := by
    intro i j t
    obtain ⟨d,p,q⟩ := fit i j
    have k := e (x i)
    rw [show lower (x i) h = lower (x j) h from d,show a (x i) = a (x j) from t] at k
    have c := k.add (e (x j)).symm
    unfold x at c
    rw [prep_view,prep_view,← two_mul] at c
    exact apart h3 sm p q c
  simpa only [Pin,Fintype.card_prod,Fintype.card_fin] using Fintype.card_le_of_injective _ inj

end
end D0.Condensed.Exchange.Advice

/- Centred -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


abbrev Plane := PhiQ × PhiQ

theorem extended (s v : History) (l : ℕ) : Agree l s (prepend (prefixOf l s) v) := by
  induction l generalizing s with
  | zero => exact agree_zero _ _
  | succ n ih =>
    rw [prefix_cons,prepend]
    intro i p
    cases i with
    | zero => rfl
    | succ i => exact ih (drop s) _ (by omega)

theorem nested (b : Bool) (s : History) (le : h ≤ j) :
    |(midValue b (prefixOf j s)).ev-(midValue b (prefixOf h s)).ev| ≤ r^h/2 := by
  obtain ⟨v,p⟩ := onto_unit b (p:=1/2) (by norm_num) (by norm_num)
  let t := prepend (prefixOf j s) v
  have f : Agree h s t := fun i low => extended s v j i (low.trans_le le)
  have a := halfway b t h
  rw [← prefix_eq h f] at a
  rwa [middle_eval b _ p]

theorem display_eq (x : X) (h : ℕ) :
    ∃ s t, toPair (quickDial h (lower x h).val) = atPlane s t ∧
      u false s = (midValue false (prefixOf h (beta x))).ev ∧
      u true t = (midValue true (prefixOf h (tap x))).ev := by
  rw [quickDial_ok,dial,letters_ok,extra_ok]
  exact centre_eq _ _

theorem frame (p : |u false s-u false v| ≤ r^h/2)
    (q : |u true t-u true w| ≤ r^h/2) :
    Shape ((φ+r)*((atPlane s t).1-(atPlane v w).1)/r^h)
          ((φ+r)*((atPlane s t).2-(atPlane v w).2)/r^h) := by
  have pos := pow_pos r_pos h
  refine ⟨(u false s-u false v)/r^h,(u true t-u true w)/r^h,?_,?_,?_,?_⟩
  · rw [abs_div,abs_of_pos pos,div_le_iff₀ pos]; linarith
  · rw [abs_div,abs_of_pos pos,div_le_iff₀ pos]; linarith
  · rw [mul_sub,fwd,fwd]
    ring
  · rw [mul_sub,rev,rev]
    ring

theorem shaped (x : X) (le : h ≤ j) :
    let p := toPair (quickDial j (lower x j).val)
    let q := toPair (quickDial h (lower x h).val)
    Shape ((φ+r)*(p.1-q.1)/r^h) ((φ+r)*(p.2-q.2)/r^h) := by
  obtain ⟨s,t,a,b,c⟩ := display_eq x j
  obtain ⟨v,w,d,e,f⟩ := display_eq x h
  dsimp only
  rw [a,d]
  apply frame
  · rw [b,e]; exact nested _ _ le
  · rw [c,f]; exact nested _ _ le

end
end D0.Condensed.Exchange.Advice

/- Seats -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


def bits8 (i : Fin 8) : Eight :=
  (decide (4 ≤ i.val),decide (i.val%4 ≥ 2),decide (i.val%2 = 1))

theorem code_exists : Surjective bits8 := by
  rintro ⟨_|_,_|_,_|_⟩ <;> unfold bits8 <;> decide

def factor (h : ℕ) : PhiQ := ((radius h).mul (lift 2)).mul inverseRoot
def predict (h : ℕ) (a : Plane) (i : Fin 8) : Plane :=
  let c := offset (bits8 i)
  (a.1.plus ((factor h).mul (lift c.1)),a.2.plus ((factor h).mul (lift c.2)))

theorem factor_ok (h : ℕ) : (φ+r)*(factor h).ev = r^h := by
  rw [factor,mul_ev,mul_ev,radius_ev,lift_ev,Rat.cast_ofNat,show φ+r=Real.sqrt 5 by linarith [root_sum]]
  linear_combination r^h*root_inverse

def narrow (h : ℕ) : PhiQ := (factor h).mul (lift (17/40))
theorem narrow_ok (h : ℕ) : (φ+r)*(narrow h).ev = (17/40)*r^h := by
  rw [narrow,mul_ev,lift_ev,Rat.cast_div,Rat.cast_ofNat,Rat.cast_ofNat,← mul_assoc,factor_ok,mul_comm]

def agree (d : PhiQ) (a b : PhiQ) :=
  !(d.lt (a.sub b)) && !(d.lt (b.sub a))

theorem agree_iff (d a b : PhiQ) :
    agree d a b = true ↔ |a.ev-b.ev| ≤ d.ev := by
  rw [agree,Bool.and_eq_true,Bool.not_eq_true',Bool.not_eq_true',Bool.eq_false_iff,
    Bool.eq_false_iff,ne_eq,ne_eq,lt_ok,lt_ok,sub_ev,sub_ev,abs_le]
  constructor <;> rintro ⟨x,y⟩ <;> constructor <;> linarith

def valid (h : ℕ) (p q : Plane) (i : Fin 8) :=
  let y := predict h q i
  agree (narrow h) p.1 y.1 && agree (narrow h) p.2 y.2

theorem axis (h : ℕ) (p q : PhiQ) (z : ℚ)
    (a : |(φ+r)*(p.ev-q.ev)/r^h-z| ≤ 17/40) :
    agree (narrow h) p (q.plus ((factor h).mul (lift z))) = true := by
  have pos := pow_pos r_pos h
  rw [show (φ+r)*(p.ev-q.ev)/r^h-z = ((φ+r)*(p.ev-q.ev)-z*r^h)/r^h by field_simp,abs_div,abs_of_pos pos,div_le_iff₀ pos,abs_le] at a
  rw [agree_iff,plus_ev,mul_ev,lift_ev,abs_le]
  have e := narrow_ok h
  have g := congrArg (fun w : ℝ => w*(z:ℝ)) (factor_ok h)
  dsimp only at g
  constructor <;> apply (mul_le_mul_iff_right₀ denom).mp <;> linarith

def pick (h : ℕ) (p q : Plane) : Fin 8 :=
  ((List.finRange 8).filter (valid h p q)).head?.getD 0

theorem picked {p q : Plane} (a :
    Shape ((φ+r)*(p.1.ev-q.1.ev)/r^h) ((φ+r)*(p.2.ev-q.2.ev)/r^h)) :
    valid h p q (pick h p q) = true := by
  obtain ⟨i,x,y⟩ := cover a
  obtain ⟨j,rfl⟩ := code_exists i
  have good : valid h p q j = true := by
    unfold valid
    rw [Bool.and_eq_true]
    exact ⟨axis _ _ _ _ x,axis _ _ _ _ y⟩
  have mem := List.mem_filter.mpr ⟨List.mem_finRange j,good⟩
  have v := List.ne_nil_of_mem mem
  have t := (List.mem_filter.mp (List.head_mem v)).2
  rw [pick,List.head?_eq_some_head v]
  exact t

end
end D0.Condensed.Exchange.Advice

/- Slack -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


def bins8 (h : ℕ) := 2000*divisions h
theorem positive_bins (p : 0 < h) : 0 < bins8 h := Nat.mul_pos (by decide) (divisions_pos p)

noncomputable def error8 (h : ℕ) := breadth (h+16) (h+16)/2 +
    ((narrow h).ev + halfCell (bins8 h))

theorem slack (h : ℕ) : (narrow h).ev < (1901/10000)*r^h := by
  have e : 17/40 < (φ+r)*(1901/10000) := by linarith [constants,r_phi]
  apply (mul_lt_mul_iff_right₀ denom).mp
  rw [narrow_ok,← mul_assoc]
  exact mul_lt_mul_of_pos_right e (pow_pos r_pos _)

theorem safe8 (p : 0 < h) : 2*error8 h < r^(h+2) := by
  have n : (0:ℝ) < divisions h := by exact_mod_cast divisions_pos p
  have u : 2000*halfCell (bins8 h) = halfCell (divisions h) := by
    simp only [halfCell,bins8,Nat.cast_mul,Nat.cast_ofNat]
    field_simp
  have a := Gauge.below (n:=h+15)
  rw [pow_add r h 15] at a
  have k : r^15 ≤ 8/10000 :=
    (pow_le_pow_left₀ r_pos.le constants.2.le 15).trans (by norm_num)
  have q : 3819/10000 < r^2 :=
    lt_of_lt_of_le (by norm_num) (pow_le_pow_left₀ (by norm_num) constants.1.le 2)
  have t := pow_pos r_pos h
  rw [error8,pow_add r h 2]
  linarith [slack h,mul_le_mul_of_nonneg_left k t.le,
    mul_lt_mul_of_pos_left q t,(fine_iff p (divisions_pos p)).mpr le_rfl]

def emit8 (h v : ℕ) : Fin 8 :=
  pick h (quickDial (h+16) v) (quickDial h (trimAt h v))

def report8 (h : ℕ) (p : 0 < h) (z : ℕ) (i : Fin 8) : Pixel (bins8 h) :=
  let a := predict h (quickDial h z) i
  (quant _ (positive_bins p) a.1,quant _ (positive_bins p) a.2)

theorem emitted (h : ℕ) (x : X) :
    valid h (quickDial (h+16) (lower x (h+16)).val) (quickDial h (lower x h).val)
      (emit8 h (lower x (h+16)).val) = true := by
  have e : trimAt h (lower x (h+16)).val = (lower x h).val := by
    rw [trimAt_eq]
    exact residue_ok (stage_strict.monotone (by omega : h ≤ h+16)) x
  rw [emit8,e]
  exact picked (shaped x (by omega))

end
end D0.Condensed.Exchange.Advice

/- ReadEight -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


theorem one_axis (p : 0 < h) (a z : PhiQ)
    (mem : a.ev ∈ Set.Icc (-(1/2:ℝ)) (3/2)) (e : agree (narrow h) a z = true) :
    ∃ k : ℤ, |a.ev-((((quant _ (positive_bins p) z).val:ℚ)/bins8 h:ℚ):ℝ)-k| ≤
      (narrow h).ev + halfCell (bins8 h) := by
  rw [agree_iff,abs_le] at e
  have sm : (narrow h).ev < 1/2 := by
    linarith [slack h,show r^h ≤ 1 by exact pow_le_one₀ r_pos.le r_lt.le]
  obtain ⟨j,b⟩ := rounding _ (positive_bins p) z (by linarith [mem.1]) (by linarith [mem.2])
  rw [abs_le] at b
  exact ⟨j,by rw [abs_le]; constructor <;> linarith⟩

theorem physical_eight (p : 0 < h) (x : X) :
    Near (error8 h) (Palette.report x)
      (represented (onGrid (report8 h p (lower x h).val (emit8 h (lower x (h+16)).val)))) := by
  have a := midpoint (opened (h+16)) x
  have eq : display (h+16) (h+16) (lower x (h+16)).val =
      toTorus2 (toPair (quickDial (h+16) (lower x (h+16)).val)) := by
    rw [quickDial_ok,display]
  change Near _ _ (display _ _ (lower x (h+16)).val) at a
  rw [eq] at a
  apply a.add
  have e := emitted h x
  simp only [valid,Bool.and_eq_true] at e
  obtain ⟨s,t,k,_,_⟩ := display_eq x (h+16)
  have bounds := small_rep (show Start (join s t) from join_prev _ _)
  rw [← show toPair _ = codePoint (join s t) from k] at bounds
  obtain ⟨i,hi⟩ := one_axis p _ _ bounds.1 e.1
  obtain ⟨j,hj⟩ := one_axis p _ _ bounds.2 e.2
  exact (near_mk _ _ _).mpr ⟨i,j,hi,hj⟩

theorem eight (p : 0 < h) : Assisted h 8 (error8 h) :=
  ⟨fun x => emit8 h (lower x (h+16)).val,
    fun z i => represented (onGrid (report8 h p z.val i)),physical_eight p⟩

theorem price8 (h3 : 3 ≤ h) :
    (∃ ε, 2*ε < r^(h+2) ∧ Assisted h K ε) ↔ 8 ≤ K := by
  constructor
  · rintro ⟨_,sm,yes⟩
    exact at_least_eight h3 sm yes
  · intro big
    have p : 0 < h := by omega
    refine ⟨error8 h,safe8 p,fun x => Fin.castLE big (emit8 h (lower x (h+16)).val),
      fun z i => represented (onGrid (report8 h p z.val (if a : i.val < 8 then
        ⟨i.val,a⟩ else 0))),?_⟩
    intro x
    dsimp only [Fin.val_castLE]
    rw [dif_pos (Fin.isLt _)]
    exact physical_eight p x

def decode (h : ℕ) (p : 0 < h) (v : ℕ) (i : Fin 8) :=
  solve 1 h (h-1) (quickTag h (h-1) v) (onGrid (report8 h p v i))

theorem applied (pass : Paid.Suite R 1 h) (hh : 4 ≤ h) (x : X) :
    decode h (by omega) (lower x h).val (emit8 h (lower x (h+16)).val) = Paid.live R h x := by
  have p : 0 < h := by omega
  have sm : 2*error8 h < r^(requested h (h-1)) := by
    rw [show requested h (h-1) = h+2 by unfold requested; omega]
    exact safe8 p
  have same : ∀ z, quickTag h (h-1) z = scanTag h (h-1) z := by
    intro z
    simp only [quickTag,sparse_ok,Bool.false_eq_true,if_false,if_true]; rfl
  rw [decode,same]
  exact ready pass hh (primary h 1 le_rfl) le_rfl (by omega) (in_range _) sm (physical_eight p x)

end
end D0.Condensed.Exchange.Advice

/- JointPrice -/
namespace D0.Condensed.Exchange.Advice
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open Device.PhiQ
open scoped goldenRatio

section

variable {u₁ u₂ x y a b ε : ℝ} {s t v w : History} {h j k l K price : ℕ}
variable {R : Paid.Rig}


/-- Arbitrary maps for both channels cannot reduce the extra source
alphabet below eight. The two-bit tag is derived from the lower level. -/
theorem joint_eight (pass : Paid.Suite R 1 h) (hh : 4 ≤ h) :
    (∃ ε, 0 ≤ ε ∧ Assisted h K ε ∧ Answers R h (stage h) ε 4) ↔ 8 ≤ K := by
  have e : h-1+3=h+2 := by omega
  have law (ε : ℝ) (he : 0 ≤ ε) : Answers R h (stage h) ε 4 ↔ 2*ε < r^(h+2) := by
    rw [fast_turn pass hh he le_rfl,e,and_iff_right le_rfl]
  rw [← price8 (by omega : 3 ≤ h)]
  constructor
  · rintro ⟨_,he,a,b⟩
    exact ⟨_,(law _ he).mp b,a⟩
  · rintro ⟨ε,small,d⟩
    have he : 0 ≤ ε := by
      obtain ⟨m,y,a⟩ := d
      let c := Gauge.prep allA allA
      have t := a c
      obtain ⟨p,eq⟩ := rep (y (lower c h) (m c))
      rw [← eq] at t
      have z := (near_mk _ (atPlane (beta c) (tap c)) p).mp t
      obtain ⟨_,_,l,_⟩ := z
      exact (abs_nonneg _).trans l
    exact ⟨_,he,d,(law _ he).mpr small⟩

theorem close22 (pass : Paid.Suite R 1 22) :
    (¬ ∃ ε, 0 ≤ ε ∧ Assisted 22 7 ε ∧ Answers R 22 (stage 22) ε 4) ∧
    (∀ x, decode 22 (by decide) (lower x 22).val (emit8 22 (lower x 38).val) =
        Paid.live R 22 x) :=
  ⟨fun c => (by decide : ¬8 ≤ 7) ((joint_eight pass (by decide)).mp c),applied pass (by decide)⟩

end
end D0.Condensed.Exchange.Advice
