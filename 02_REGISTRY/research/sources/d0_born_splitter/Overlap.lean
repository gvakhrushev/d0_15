import Blind
import Parity

/-! A comparison gets one independent label from each preparation.
The overlap is a lower bound on the sum of the two errors for every
comparator, including one using a relabelling of the raw register. -/
set_option autoImplicit false
noncomputable section
open Finset
namespace D0Audit.Splitter.Board
variable {H : Type} {D : Device Addr H} {t p : ℝ}

abbrev Test := Addr → Addr → Bool

def error (D : Device Addr H) (f : Test) (h g : H) (answer : Bool) :=
  ∑ i, D.out h i * ∑ j, if f i j = answer then 0 else D.out g j

def shared (D : Device Addr H) (h g : H) :=
  ∑ j, min (D.out h j) (D.out g j)

theorem overlap (D : Device Addr H) (f : Test) (r h g : H) :
    shared D h g ≤ error D f r h false + error D f r g true := by
  calc
    shared D h g = ∑ i, D.out r i * shared D h g := by rw [← sum_mul,D.one,one_mul]
    _ ≤ _ := by
      unfold error
      rw [← sum_add_distrib]
      refine sum_le_sum fun i _ => ?_
      rw [← mul_add,← sum_add_distrib]
      apply mul_le_mul_of_nonneg_left _ (D.prob r i).1
      refine sum_le_sum fun j _ => ?_
      cases f i j <;> simp

theorem exact_collision (D : Device Addr H) (f : Test) (r h g : H) {k : Addr}
    (yh : 0 < D.out h k) (yg : 0 < D.out g k) :
    0 < error D f r h false + error D f r g true := by
  refine lt_of_lt_of_le (lt_of_lt_of_le (lt_min yh yg) ?_) (overlap D f r h g)
  exact single_le_sum (f := fun j => min (D.out h j) (D.out g j))
    (fun j _ => le_min (D.prob _ j).1 (D.prob _ j).1) (mem_univ k)

/-- All admitted inputs have finite histories from the same blank,
with the two-real-component slice restored before counting labels. -/
def FromBlank (D : Device Addr H) (t p : ℝ) : Prop :=
  ∀ h, ∃ w, play t p w (slice start) = slice (D.amp h)

def commonMass (D : Device Addr H) (h g : H) :=
  ∑ i, min (sq (D.amp h i)) (sq (D.amp g i))

theorem commonMass_bounds (D : Device Addr H) (h g : H) :
    0 ≤ commonMass D h g ∧ commonMass D h g ≤ 1 := by
  constructor
  · exact sum_nonneg fun j _ => le_min (sq_nonnegative _) (sq_nonnegative _)
  exact (sum_le_sum fun j _ => min_le_left _ _).trans_eq (D.unit h)

theorem min_formula (a b : ℝ) : min a b = (a+b-|a-b|)/2 := by
  rcases le_total a b with h | h
  · rw [min_eq_left h,abs_of_nonpos (sub_nonpos.mpr h)]
    ring
  rw [min_eq_right h,abs_of_nonneg (sub_nonneg.mpr h)]
  ring

theorem mass_formula (f g : Addr → ℝ) (a : ∑ i, f i = 1) (b : ∑ i, g i = 1) :
    (∑ i, min (f i) (g i)) = 1 - (∑ i, |f i - g i|)/2 := by
  simp_rw [min_formula]
  rw [← sum_div,sum_sub_distrib,sum_add_distrib,a,b]
  ring

namespace BoardControl
variable (B : BoardControl D t p) {s : H}

def offset (s : H) (i : Addr) := if i = 0 then D.out s 0 - B.gain s else D.out s i

theorem offset_sum (s : H) : ∑ i, B.offset s i = 1-B.gain s := by
  have e := D.one s
  rw [Fin.sum_univ_four] at e
  simp +decide [offset,Fin.sum_univ_four]
  linarith

theorem first_floor (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) : 0 ≤ D.out s 0 - B.gain s := by
  have a := (B.moves initial atStart mid).1.down ((D.actual (B.mixed s)).wire 0)
    (by rw [(B.shares initial).1])
  rw [(B.shares initial).1,sub_self] at a
  have b := a.bounds.2.1
  rwa [B.first initial atStart mid a,mul_zero,add_zero] at b

theorem at_other (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) {i : Addr} (ne : i ≠ 0) : 0 ≤ D.out s i + B.gain s := by
  let v : Vector := fun j => if j = i then 1 else 0
  let keep : Addr := if i = 1 then 2 else 1
  have ki : keep ≠ i := by
    unfold keep
    split
    · next e => rw [e]; decide
    next e => exact Ne.symm e
  have ko : keep ≠ 0 := by unfold keep; split <;> decide
  have ready : v keep = D.amp s keep := by simp [v,ki,basis initial,ko]
  have unit : energy univ v = 1 := by
    have e (j : Addr) : sq (v j) = if j = i then 1 else 0 := by
      by_cases h : j = i <;> simp [v,h]
    simp [energy,e]
  obtain ⟨q,f,_⟩ := B.hold (D.actual s) keep v ready unit
  have value := B.hold.from_first (by decide) atStart (basis initial)
    (B.first initial atStart mid) f i
  have zero := (f.bound i).1
  rw [value] at zero
  simpa [ne,v] using zero

theorem gain_bounds (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) : -(1/3) ≤ B.gain s ∧ B.gain s ≤ 1 := by
  have e := D.one s
  rw [Fin.sum_univ_four] at e
  constructor
  · have h {i : Addr} (ne : i ≠ 0) := B.at_other initial atStart mid ne
    linarith [(D.prob s 0).1,h (i:=1) (by decide),h (i:=2) (by decide),h (i:=3) (by decide)]
  linarith [(D.prob s 0).2,B.first_floor initial atStart mid]

theorem overlap_identity (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) (h g : H) :
    shared D h g = 1 - |B.gain s| * (1 - commonMass D h g) := by
  have diff (j : Addr) : |D.out h j - D.out g j| =
      |B.gain s| * |sq (D.amp h j) - sq (D.amp g j)| := by
    rw [B.affine initial atStart mid h j,B.affine initial atStart mid g j,
      add_sub_add_left_eq_sub,← mul_sub,abs_mul]
  rw [shared,commonMass,mass_formula _ _ (D.one h) (D.one g),
    mass_formula (fun i => sq (D.amp h i)) (fun i => sq (D.amp g i)) (D.unit h) (D.unit g)]
  simp_rw [diff]
  rw [← mul_sum]
  ring

theorem gap (initial : D.amp s = start) (atStart : D.Reads s) (mid : D.Reads (B.mixed s))
    (h g : H) : 1 - |B.gain s| ≤ shared D h g := by
  rw [B.overlap_identity initial atStart mid]
  linarith [mul_nonneg (abs_nonneg (B.gain s)) (commonMass_bounds D h g).1]

theorem no_better (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) (h g : H) : commonMass D h g ≤ shared D h g := by
  rw [B.overlap_identity initial atStart mid]
  obtain ⟨lo,hi⟩ := B.gain_bounds initial atStart mid
  have mono : |B.gain s| ≤ 1 := abs_le.mpr ⟨by linarith,hi⟩
  linarith [mul_nonneg (sub_nonneg.mpr mono) (sub_nonneg.mpr (commonMass_bounds D h g).2)]

theorem square_of_gain (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) (gain : 1 ≤ B.gain s) (u : H) (i : Addr) :
    D.out u i = ‖D.amp u i‖ ^ 2 := by
  have one := le_antisymm (B.gain_bounds initial atStart mid).2 gain
  have certain : D.out s 0 = 1 := by
    linarith [B.first_floor initial atStart mid,(D.prob s 0).2]
  rw [B.affine initial atStart mid,one,certain]
  by_cases ne : i = 0
  · simp [ne,sq]
  have bound := sum_le_sum_of_subset_of_nonneg (subset_univ ({i,0} : Finset Addr))
    (f := D.out s) (fun k _ _ => (D.prob _ k).1)
  rw [D.one,sum_pair ne,certain] at bound
  have dark : D.out s i = 0 := by linarith [(D.prob s i).1]
  simp [ne,dark,sq]

theorem single_difference (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s)) :
    D.out (B.mixed s) 1 + D.out (B.mixed s) 3 - D.out (B.mixed s) 0 -
    (D.out s 1 + D.out s 3 + (1-D.out s 0)) = B.gain s - 1 := by
  have val := B.affine initial atStart mid
  have mass := congrArg (fun x => B.gain s*x) (B.shares initial).2.1
  rw [val _ 0,val _ 1,val _ 3,(B.shares initial).1,if_pos rfl,
    if_neg (by decide : (1:Addr) ≠ 0),if_neg (by decide : (3:Addr) ≠ 0)]
  dsimp at mass
  linarith

/-- No prescribed numerical calibration if even one binary distinction
can be verified arbitrarily well from a pair of single labels. -/
theorem by_comparison (initial : D.amp s = start) (atStart : D.Reads s)
    (mid : D.Reads (B.mixed s))
    (task : ∀ ε : ℝ, 0 < ε → ∃ f r h g, error D f r h false + error D f r g true ≤ ε)
    (u : H) (i : Addr) : D.out u i = ‖D.amp u i‖ ^ 2 := by
  apply B.square_of_gain initial atStart mid _ u i
  by_contra! loss
  have bound := (B.gain_bounds initial atStart mid).1
  have pos : 0 < 1 - |B.gain s| :=
    sub_pos.mpr (abs_lt.mpr ⟨by linarith,loss⟩)
  obtain ⟨f,r,h,g,cheap⟩ := task _ (half_pos pos)
  have issue := (B.gap initial atStart mid h g).trans ((overlap D f r h g).trans cheap)
  linarith

end BoardControl
end D0Audit.Splitter.Board
