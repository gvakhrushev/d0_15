import Mathlib.Data.Real.Basic
import Mathlib.Data.List.Perm.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Abel
import Mathlib.Algebra.Module.LinearMap.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.SplitIfs
import Mathlib.Algebra.BigOperators.Group.Finset.Piecewise

namespace D0OrderWitness

theorem first_inversion {ι : Type*} (r s : List ι) (p : r.Perm s) (ne : r ≠ s) :
    ∃ (l : List ι) (i j : ι) (x y : List ι),
      r = l ++ i :: x ∧ s = l ++ j :: y ∧ i ≠ j ∧ j ∈ x ∧ i ∈ y := by
  induction r generalizing s with
  | nil => exact False.elim (ne (List.eq_nil_of_length_eq_zero p.length_eq.symm).symm)
  | cons i x ih =>
    cases s with
    | nil => exact False.elim (ne (List.eq_nil_of_length_eq_zero p.length_eq))
    | cons j y =>
      by_cases h : i = j
      · subst j
        have q : x.Perm y := List.Perm.cons_inv p
        have m : x ≠ y := fun h => ne (congrArg (List.cons i) h)
        obtain ⟨l, a, b, v, w, h1, h2, h3⟩ := ih y q m
        exact ⟨i :: l, a, b, v, w, congrArg (List.cons i) h1,
          congrArg (List.cons i) h2, h3⟩
      · have hx := (p.mem_iff).mpr (List.mem_cons_self (a := j) (l := y))
        have hy := (p.mem_iff).mp (List.mem_cons_self (a := i) (l := x))
        exact ⟨[], i, j, x, y, rfl, rfl, h, (List.mem_cons.mp hx).resolve_left (Ne.symm h),
          (List.mem_cons.mp hy).resolve_left h⟩

section
variable {R : Type*} [Ring R]

def pairSum {ι : Type*} (f : ι → ι → R) : List ι → R
  | [] => 0
  | i :: xs => (xs.map (f i)).sum + pairSum f xs

theorem adjacent {ι : Type*} (f : ι → ι → R) (i j : ι) (xs : List ι) :
    pairSum f (i :: j :: xs) - pairSum f (j :: i :: xs) = f i j - f j i := by
  simp only [pairSum, List.map_cons, List.sum_cons]
  abel_nf

theorem swap_under_prefix {ι : Type*} (f : ι → ι → R) (i j : ι) (l xs : List ι) :
    pairSum f (l ++ i :: j :: xs) - pairSum f (l ++ j :: i :: xs) = f i j - f j i := by
  induction l with
  | nil => exact adjacent f i j xs
  | cons a l ih =>
    rw [List.cons_append, List.cons_append, pairSum, pairSum,
      List.map_append, List.map_append, List.sum_append, List.sum_append]
    simp only [List.map_cons, List.sum_cons]
    rw [← ih]
    abel_nf

theorem open_swap (early late ai aj di dj owni ownj : R) :
    (early+owni+ownj+di+ai*aj+late) - (early+ownj+owni+dj+aj*ai+late) =
      di-dj + (ai*aj-aj*ai) := by abel_nf

end

def signed (s t r x y z w : ℝ) : ℝ := s*t*(s*t*x+t*r*y+s*r*z+r*r*w)

theorem signed_form (s t r x y z w : ℝ) (hs : s*s = 1) (ht : t*t = 1)
    (hr : r*r = 1) : signed s t r x y z w = x+s*r*y+t*r*z+s*t*w := by
  unfold signed
  linear_combination (t*t*x + t*r*z)*hs + (x+s*r*y)*ht + s*t*w*hr

theorem charge_four (x y z w r : ℝ) :
    (signed 1 1 r x y z w + signed 1 (-1) r x y z w +
      signed (-1) 1 r x y z w + signed (-1) (-1) r x y z w)/4 = x := by
  unfold signed
  ring

theorem equal_pairs (a b c d : ℝ) :
    a+b-c-d = 0 ∧ a-b+c-d = 0 ∧ a-b-c+d = 0 ↔ a=b ∧ a=c ∧ a=d := by
  constructor
  · rintro ⟨h,k,j⟩
    exact ⟨by linarith, by linarith, by linarith⟩
  · rintro ⟨h,k,j⟩
    exact ⟨by linarith, by linarith, by linarith⟩

theorem adverse_order (x : ℝ) (s t : ℝ) :
    s*t*(s*t*x+s*(-t)*x) = 0 := by ring

theorem loss_mismatch (a b r s : ℝ) :
    (1+r)*a-(1+s)*b = (a-b) + r*(a-b) + (r-s)*b := by ring

theorem ratio_shift (g z D t : ℝ) (hg : g ≠ 0) (hd : D ≠ 0)
    (h : D-z^2*t*(g+t) ≠ 0) :
    ((g+2*t)/(D-z^2*t*(g+t))) / (g/D) =
    (1+2*t/g)/(1-z^2*t*(g+t)/D) := by
  have h1 : 1-z^2*t*(g+t)/D ≠ 0 := by
    rw [← div_self hd, div_sub_div_same]
    exact div_ne_zero h hd
  field_simp

theorem gain (n t b u k z h : ℝ) (hn : n ≠ 0) (ht : t ≠ 0) (hb : b ≠ 0)
    (hk : k ≠ 0) (hz : z ≠ 0) (hh : h ≠ 0) :
    (n*t*b*k*z*u)/(4*n*t*b*k*z/h^2) = h^2*u/4 := by
  field_simp

theorem restore_order (h r b u v : ℝ) :
    let d := r+h*b+h^2*u
    let f := r+h/2*b+(h/2)^2*v
    d-2*(d-f) = r + h^2*(v/2-u) := by
  dsimp
  ring

section
variable {ι : Type*} [DecidableEq ι]

def dir (i j k : ι) (s t : ℝ) : ℝ :=
  if k = i then s else if k = j then t else 1

def readPair (i j k l : ι) (f : ι → ι → ℝ) (s t : ℝ) : ℝ :=
  dir i j k s t * dir i j l s t * f k l

theorem one_pair (i j k l : ι) (f : ι → ι → ℝ) (diff : i ≠ j) :
    readPair i j k l f 1 1 - readPair i j k l f 1 (-1)
      - readPair i j k l f (-1) 1 + readPair i j k l f (-1) (-1)
    = (if k = i then (if l = j then 4*f i j else 0) else 0)
      + (if k = j then (if l = i then 4*f j i else 0) else 0) := by
  unfold readPair dir
  split_ifs <;> subst_vars <;> first | contradiction | ring

def allPairs (s : Finset ι) (i j : ι) (f : ι → ι → ℝ) (u v : ℝ) : ℝ :=
  ∑ k ∈ s, ∑ l ∈ s, readPair i j k l f u v

theorem order_filter (s : Finset ι) (i j : ι) (hi : i ∈ s) (hj : j ∈ s)
    (diff : i ≠ j) (f g : ι → ι → ℝ)
    (first : f i j = g i j) (second : f j i = -g j i) :
    (allPairs s i j f 1 1 - allPairs s i j f 1 (-1)
      - allPairs s i j f (-1) 1 + allPairs s i j f (-1) (-1))/4 = g i j - g j i := by
  unfold allPairs
  simp only [← Finset.sum_sub_distrib, ← Finset.sum_add_distrib]
  simp only [one_pair i j _ _ f diff, Finset.sum_add_distrib]
  simp [hi, hj, first, second, Finset.sum_ite_irrel]
  ring

end

section
variable {R : Type*} [Ring R]

def jet (a b c d : R) : R × R := (a+c, b+d+a*c)

theorem jet_associative (a b c d x y : R) :
    jet (jet a b c d).1 (jet a b c d).2 x y =
      jet a b (jet c d x y).1 (jet c d x y).2 := by
  unfold jet
  simp only [add_mul, mul_add]
  exact Prod.ext (by abel_nf) (by abel_nf)

theorem equal_open_ends (a b u v w x y : R) :
    (jet (jet a b u v).1 (jet a b u v).2 x y).2 -
      (jet (jet a b u w).1 (jet a b u w).2 x y).2 = v-w := by
  unfold jet
  dsimp
  abel_nf

theorem exchange_step (a b x y i j : R) :
    (jet a x b (y+i)).2 - (jet b y a (x+j)).2 =
        i-j + (a*b-b*a) := by
  unfold jet
  dsimp
  abel_nf

end

section
variable {V : Type*} [AddCommGroup V] [Module ℝ V]

theorem correct_raw (H L : V →ₗ[ℝ] V) (right : ∀ x, H (L x) = x)
    (d f : V) :
    d + H ((-2:ℝ) • L (d-f)) = f + (f-d) := by
  rw [map_smul, right, neg_smul, two_smul]
  abel_nf

theorem paired_centers (d e r : V) (h : ℝ)
    (law : d = r + h • e) :
    (d + (r - h • e)) = r+r := by
  rw [law]
  abel_nf

end

end D0OrderWitness
