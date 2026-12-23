import Mathlib.NumberTheory.Niven

/-! Real amplitudes on a finite D0 circuit.  A hidden sign can enter
any number of times.  Comparing the two outputs modulo twice an
algebraic integer forbids perfect deterministic calibration.  Keep
every branch, including the branches of failed calibrations. -/
namespace D0.Independent.Echo.Frame
open Finset Polynomial
noncomputable section

theorem golden (p : ℝ) (pos : 0 ≤ p) (split : p + p^2 = 1) :
    IsIntegral ℤ p ∧ IsIntegral ℤ (Real.sqrt p) := by
  have h : IsIntegral ℤ p := by
    refine ⟨X ^ (2:ℕ) + (X - C 1 : ℤ[X]),monic_X_pow_add ?_,?_⟩
    · rw [degree_X_sub_C]
      norm_num
    · change aeval p (X ^ (2:ℕ) + (X - C 1 : ℤ[X])) = 0
      simp
      linarith
  refine ⟨h,IsIntegral.of_pow (n := 2) (by decide) ?_⟩
  rwa [Real.sq_sqrt pos]

/-- Pair of coefficients obtainable for the two orientations. -/
def related (a b : ℝ) := IsIntegral ℤ a ∧ ∃ z : ℝ, IsIntegral ℤ z ∧ b = a + 2*z

namespace related
variable {a b c d : ℝ}

theorem same (ha : IsIntegral ℤ a) : related a a :=
  ⟨ha,0,isIntegral_zero,by ring⟩

theorem flipped (ha : IsIntegral ℤ a) : related a (-a) :=
  ⟨ha,-a,ha.neg,by ring⟩

theorem add (ab : related a b) (cd : related c d) : related (a+c) (b+d) := by
  obtain ⟨ha,x,hx,rfl⟩ := ab
  obtain ⟨hc,y,hy,rfl⟩ := cd
  exact ⟨ha.add hc,x+y,hx.add hy,by ring⟩

theorem mul (ab : related a b) (cd : related c d) : related (a*c) (b*d) := by
  obtain ⟨ha,x,hx,rfl⟩ := ab
  obtain ⟨hc,y,hy,rfl⟩ := cd
  exact ⟨ha.mul hc,(a*y+x*c)+(x*y+x*y),
    ((ha.mul hy).add (hx.mul hc)).add ((hx.mul hy).add (hx.mul hy)),by ring⟩

theorem sum {I : Type} (s : Finset I) {f g : I → ℝ}
    (h : ∀ i, related (f i) (g i)) :
    related (∑ i ∈ s, f i) (∑ i ∈ s, g i) := by
  classical
  induction s using Finset.induction_on with
  | empty => simp only [sum_empty]; exact same isIntegral_zero
  | @insert a s ha ih =>
    rw [sum_insert ha,sum_insert ha]
    exact (h a).add ih

theorem nonzero {x : ℝ} (r : related 1 x) : x ≠ 0 := by
  obtain ⟨_,z,hz,e⟩ := r
  intro h
  have rat : ∃ q : ℚ, z = q := by
    refine ⟨-1/2,?_⟩
    norm_num
    linarith
  obtain ⟨k,rfl⟩ := hz.exists_int_iff_exists_rat.mp rat
  have m : (1:ℤ) + 2*k = 0 := by exact_mod_cast e.symm.trans h
  omega

end related

variable {I J : Type} [Fintype I]

/-- A transition may have additional visible registers or hidden
outputs. No unitarity is needed for the congruence. -/
theorem propagate {u v : I → ℝ} {a b : J → I → ℝ}
    (ins : ∀ i, related (u i) (v i)) (op : ∀ j i, related (a j i) (b j i)) (j : J) :
    related (∑ i, a j i*u i) (∑ i, b j i*v i) :=
  related.sum univ fun i => (op j i).mul (ins i)

def common (u v : I → ℝ) := ∑ i, u i*v i

theorem overlap {u v : I → ℝ} (ins : ∀ i, related (u i) (v i))
    (unit : ∑ i, u i^2 = 1) : common u v ≠ 0 := by
  have r : related (∑ i, u i*u i) (common u v) :=
    related.sum univ fun i => (related.same (ins i).1).mul (ins i)
  simp only [← pow_two,unit] at r
  exact r.nonzero

theorem shared {u v : I → ℝ} (ins : ∀ i, related (u i) (v i))
    (unit : ∑ i, u i^2 = 1) : ∃ i, u i ≠ 0 ∧ v i ≠ 0 := by
  by_contra! h
  apply overlap ins unit
  refine sum_eq_zero fun i _ => ?_
  by_cases e : u i = 0
  · rw [e,zero_mul]
  rw [h i e,mul_zero]

/-- A finite program may also be absent. -/
structure Reference where
  I : Type
  [fin : Fintype I]
  state : Bool → I → ℝ
  unit : ∀ s, ∑ i, state s i ^ 2 = 1
  fromGates : ∀ i, related (state false i) (state true i)

attribute [instance] Reference.fin

def empty : Reference :=
  ⟨Unit,fun _ _ => 1,by simp,fun _ => related.same isIntegral_one⟩

def Reference.visibility (r : Reference) := common (r.state false) (r.state true)

theorem Reference.seen (r : Reference) : r.visibility ≠ 0 :=
  overlap r.fromGates (r.unit false)

end
end D0.Independent.Echo.Frame
