import RecordCheck

/-! A finite-depth lower bound using the *other* root of x²+x=1.
This is an arithmetic estimate, not a second detector law. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Board
namespace Cost
open Real
variable {p t x y u v K : ℝ}

def Twin (p x y : ℝ) : Prop :=
  ∃ a b : ℤ, x = a + b*p ∧ y = a - b*(1+p)

theorem Twin.neg (h : Twin p x y) : Twin p (-x) (-y) := by
  obtain ⟨a,b,rfl,rfl⟩ := h
  exact ⟨-a,-b,by push_cast; ring,by push_cast; ring⟩

theorem Twin.add (h : Twin p x y) (g : Twin p u v) : Twin p (x+u) (y+v) := by
  obtain ⟨a,b,rfl,rfl⟩ := h
  obtain ⟨c,d,rfl,rfl⟩ := g
  exact ⟨a+c,b+d,by push_cast; ring,by push_cast; ring⟩

theorem Twin.sub (h : Twin p x y) (g : Twin p u v) : Twin p (x-u) (y-v) := by
  simpa [sub_eq_add_neg] using h.add g.neg

theorem Twin.mulP (h : Twin p x y) (root : p+p^2=1) :
    Twin p (p*x) (-(1+p)*y) := by
  obtain ⟨a,b,rfl,rfl⟩ := h
  refine ⟨b,a-b,?_,?_⟩ <;> push_cast <;> linear_combination (b:ℝ)*root

theorem Twin.lower (h : Twin p x y) (hp : 0 < p) (root : p+p^2=1) (nz : x ≠ 0) :
    1 ≤ |x| * |y| := by
  obtain ⟨a,b,rfl,rfl⟩ := h
  have ny : (a:ℝ) - b*(1+p) ≠ 0 := by
    intro e
    by_cases z : b = 0
    · simp [z] at e
      simp [z,e] at nz
    apply Device.irrational_share hp root
    refine ⟨2-(a:ℚ)/b,?_⟩
    push_cast
    have ratio : (a:ℝ)/b = 1+p := (div_eq_iff (by exact_mod_cast z : (b:ℝ) ≠ 0)).mpr
      (by linarith)
    linarith
  let m := a^2-a*b-b^2
  have norm : ((a:ℝ)+b*p) * ((a:ℝ)-b*(1+p)) = m := by
    unfold m
    push_cast
    linear_combination -(b:ℝ)^2 * root
  have live : (m:ℝ) ≠ 0 := norm ▸ mul_ne_zero nz ny
  have hi : (1:ℤ) ≤ |m| := by
    have m0 : m ≠ 0 := by exact_mod_cast live
    have mpos := abs_pos.mpr m0
    omega
  rw [← abs_mul,norm]
  exact_mod_cast hi

def rate (p : ℝ) := 1+p+√(1+p)

def Even (p K x : ℝ) := ∃ y, Twin p x y ∧ |y| ≤ K

def Odd (t p K x : ℝ) := ∃ u v, x=t*u ∧ Twin p u v ∧ √(1+p)*|v| ≤ K

theorem Even.lower (h : Even p K x) (hp : 0 < p) (root : p+p^2=1) (nz : x ≠ 0) :
    1 ≤ |x| * K := by
  obtain ⟨y,g,small⟩ := h
  exact (g.lower hp root nz).trans (mul_le_mul_of_nonneg_left small (abs_nonneg _))

theorem Odd.lower (h : Odd t p K x) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2=1) (sqT : t^2=p) (nz : x ≠ 0) : 1 ≤ |x| * K := by
  obtain ⟨u,v,rfl,g,small⟩ := h
  have live : u ≠ 0 := fun e => nz (by rw [e,mul_zero])
  have norm : t*√(1+p)=1 := by
    have eq : (t*√(1+p))^2 = 1 := by
      rw [mul_pow,sqT,Real.sq_sqrt (by positivity)]
      linarith
    nlinarith [show 0 < t*√(1+p) by positivity]
  have eq : |t*u| * (√(1+p)*|v|) = |u| * |v| := by
    rw [abs_mul,abs_of_pos ht]
    linear_combination |u| * |v| * norm
  have l := g.lower hp root live
  rw [← eq] at l
  exact l.trans (mul_le_mul_of_nonneg_left small (abs_nonneg _))

theorem Even.neg (h : Even p K x) : Even p K (-x) := by
  obtain ⟨v,g,small⟩ := h
  exact ⟨-v,g.neg,by simpa⟩

theorem Odd.neg (h : Odd t p K x) : Odd t p K (-x) := by
  obtain ⟨u,v,rfl,g,small⟩ := h
  exact ⟨-u,-v,by ring,g.neg,by simpa⟩

theorem forward (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    (a : Even p K x) (b : Odd t p K y) :
    Odd t p (rate p*K) (t*x-p*y) ∧ Even p (rate p*K) (p*x+t*y) := by
  obtain ⟨c,hx,ex⟩ := a
  obtain ⟨u,d,rfl,hu,ey⟩ := b
  have plus : 0 < 1+p := by positivity
  have rs : 0 < √(1+p) := by positivity
  have square : √(1+p)*√(1+p) = 1+p := Real.mul_self_sqrt plus.le
  constructor
  · refine ⟨x-p*u,c-(-(1+p)*d),by ring,hx.sub (hu.mulP root),?_⟩
    apply le_trans (mul_le_mul_of_nonneg_left (abs_sub _ _) rs.le)
    rw [abs_mul,abs_neg,abs_of_pos plus]
    unfold rate
    linear_combination √(1+p)*ex + (1+p)*ey
  refine ⟨-(1+p)*(c+d),?_,?_⟩
  · rw [show p*x+t*(t*u) = p*(x+u) by linear_combination u*sqT]
    exact (hx.add hu).mulP root
  rw [abs_mul,abs_neg,abs_of_pos plus]
  apply le_trans (mul_le_mul_of_nonneg_left (abs_add_le c d) plus.le)
  unfold rate
  linear_combination (1+p)*ex + √(1+p)*ey - |d| * square

theorem reverse (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    (a : Odd t p K x) (b : Even p K y) :
    Even p (rate p*K) (t*x-p*y) ∧ Odd t p (rate p*K) (p*x+t*y) := by
  obtain ⟨one,two⟩ := forward hp root sqT b a.neg
  rw [show t*x-p*y = -(p*y+t*(-x)) by ring, show p*x+t*y = t*y-p*(-x) by ring]
  exact ⟨two.neg,one⟩

def Band (t p K : ℝ) (b : Bool) (x : ℝ) :=
  if b then Odd t p K x else Even p K x

variable {b : Bool}

theorem Band.neg (h : Band t p K b x) : Band t p K b (-x) := by
  cases b
  · exact Even.neg h
  exact Odd.neg h

theorem Band.low (h : Band t p K b x) (ht : 0 < t) (hp : 0 < p)
    (root : p+p^2=1) (sqT : t^2=p) (nz : x ≠ 0) : 1 ≤ |x| * K := by
  cases b
  · exact Even.lower h hp root nz
  exact Odd.lower h ht hp root sqT nz

theorem Band.mix (hp : 0 < p) (root : p+p^2=1) (sqT : t^2=p)
    (a : Band t p K b x) (c : Band t p K (!b) y) :
    Band t p (rate p*K) (!b) (t*x-p*y) ∧ Band t p (rate p*K) b (p*x+t*y) := by
  cases b
  · exact forward hp root sqT a c
  exact reverse hp root sqT a c

end Cost
end D0Audit.Splitter.Board
