import SignedPairs

/-! A finite channel may recode all occupied places jointly at each step.
An upper envelope avoids assuming a particular optimal decoder. -/
namespace D0.Independent.Guess
open scoped BigOperators
noncomputable section

structure Law (X Y : Type) [Fintype Y] where
  p : X → Y → ℝ
  pos : ∀ x y, 0 ≤ p x y
  unit : ∀ x, ∑ y, p x y = 1

namespace Law
variable {X Y Z : Type} [Fintype Y] [Fintype Z]

def chain (A : Law X Y) (B : Law Y Z) : Law X Z where
  p x z := ∑ y, A.p x y * B.p y z
  pos x z := Finset.sum_nonneg fun y _ => mul_nonneg (A.pos _ _) (B.pos _ _)
  unit x := by
    rw [Finset.sum_comm]
    simp_rw [← Finset.mul_sum,B.unit,mul_one,A.unit]

def blend (q : ℝ) (l : 0 ≤ q) (u : q ≤ 1) (A B : Law X Y) : Law X Y where
  p x y := q * A.p x y + (1-q) * B.p x y
  pos x y := add_nonneg (mul_nonneg l (A.pos _ _)) (mul_nonneg (sub_nonneg.mpr u) (B.pos _ _))
  unit x := by
    rw [Finset.sum_add_distrib,← Finset.mul_sum,← Finset.mul_sum,A.unit,B.unit]
    ring

def bound (A : Law X Y) (s : ℝ) :=
  ∃ v : Y → ℝ, (∀ x y, A.p x y ≤ v y) ∧ (∑ y, v y) ≤ s

variable (A : Law X Y) (B : Law Y Z) {s t : ℝ}

theorem input [Fintype X] : A.bound (Fintype.card X) := by
  refine ⟨fun y => ∑ x, A.p x y,fun x y => ?_,?_⟩
  · exact Finset.single_le_sum (f := fun i => A.p i y) (fun i _ => A.pos _ _) (Finset.mem_univ x)
  rw [Finset.sum_comm]
  simp [A.unit]

theorem output : A.bound (Fintype.card Y) := by
  refine ⟨fun _ => 1,fun x y => ?_,by simp⟩
  rw [← A.unit x]
  exact Finset.single_le_sum (f := A.p x) (fun i _ => A.pos _ _) (Finset.mem_univ y)

theorem bound.mono {A : Law X Y} (a : A.bound s) (h : s ≤ t) : A.bound t := by
  obtain ⟨v,w,p⟩ := a
  exact ⟨v,w,p.trans h⟩

theorem post (a : A.bound s) : (A.chain B).bound s := by
  obtain ⟨v,h,b⟩ := a
  refine ⟨fun z => ∑ y, v y * B.p y z,fun x z => ?_,?_⟩
  · exact Finset.sum_le_sum fun y _ => mul_le_mul_of_nonneg_right (h x y) (B.pos _ _)
  rw [Finset.sum_comm]
  simpa only [← Finset.mul_sum, B.unit, mul_one] using b

theorem pre (b : B.bound t) : (A.chain B).bound t := by
  obtain ⟨v,h,w⟩ := b
  refine ⟨v,fun x z => ?_,w⟩
  have j := Finset.sum_le_sum (s := Finset.univ) fun y _ =>
    mul_le_mul_of_nonneg_left (h y z) (A.pos x y)
  rw [← Finset.sum_mul,A.unit,one_mul] at j
  exact j

theorem factor (m : ℝ) (count : (Fintype.card Y:ℝ) ≤ m) :
    (A.chain B).bound m :=
  (A.post B A.output).mono count

theorem lottery (q : ℝ) (l : 0 ≤ q) (u : q ≤ 1)
    (U V : Law Y Z) (h : A.bound s) (w : V.bound t) :
    (A.chain (blend q l u U V)).bound (q*s+(1-q)*t) := by
  obtain ⟨a,k,f⟩ := A.post U h
  obtain ⟨b,d,g⟩ := A.pre V w
  refine ⟨fun z => q*a z + (1-q)*b z,fun x z => ?_,?_⟩
  · have eq : (A.chain (blend q l u U V)).p x z =
        q*(A.chain U).p x z + (1-q)*(A.chain V).p x z := by
      simp only [chain,blend,Finset.mul_sum,← Finset.sum_add_distrib]
      exact Finset.sum_congr rfl fun i _ => by ring
    rw [eq]
    exact add_le_add (mul_le_mul_of_nonneg_left (k _ _) l)
      (mul_le_mul_of_nonneg_left (d _ _) (sub_nonneg.mpr u))
  rw [Finset.sum_add_distrib,← Finset.mul_sum,← Finset.mul_sum]
  exact add_le_add (mul_le_mul_of_nonneg_left f l)
    (mul_le_mul_of_nonneg_left g (sub_nonneg.mpr u))

theorem score (D : Law Y Y) (h : D.bound s) : (∑ i, D.p i i) ≤ s := by
  obtain ⟨v,k,w⟩ := h
  exact le_trans (Finset.sum_le_sum fun i _ => k _ _) w

end Law
end
end D0.Independent.Guess
