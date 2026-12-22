import D0.Foundation.VerificationCore
import Mathlib.NumberTheory.Real.GoldenRatio
import Mathlib.Tactic

/-! Which notion of equality can be checked before the next confirmation?
    The price normalization and the physical domain are in REPRESENTATION_RU.md. -/
noncomputable section
namespace D0.RepresentationStability
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerificationCore
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.M1ClassAdmissibility

/-- Match the two encodings on current tests and on each single action.
    The owned future quotient then gives a common canonical code. -/
theorem local_transport {F : FutureExecution} {C : Type}
    {E : TheoryVerification F.futureEmpiricalTheory} (W : SigmaWitness E)
    (left right : C → F.State) (step : F.Action → C → C)
    (read : ∀ x q, F.observe (left x) q = F.observe (right x) q)
    (ls : ∀ x a, F.step a (left x) = left (step a x))
    (rs : ∀ x a, F.step a (right x) = right (step a x))
    (x : C) : W.dmin (left x) = W.dmin (right x) := by
  apply (W.dmin_eq_iff _ _).mpr
  let R := fun s t => ∃ z, s = left z ∧ t = right z
  refine F.largest_observation_stable_relation R ?_ ?_ ⟨x, rfl, rfl⟩
  · rintro _ _ ⟨z, rfl, rfl⟩
    exact read z
  · rintro a _ _ ⟨z, rfl, rfl⟩
    exact ⟨step a z, ls z a, rs z a⟩

/-- One distinct future response disproves equality of the stored codes. -/
theorem separating_word {F : FutureExecution}
    {E : TheoryVerification F.futureEmpiricalTheory} (W : SigmaWitness E)
    (x y : F.State) (w : List F.Action) (q : F.Test)
    (h : F.observe (F.run w x) q ≠ F.observe (F.run w y) q) :
    W.dmin x ≠ W.dmin y := by
  intro e
  exact h (congrFun (congrFun ((W.dmin_eq_iff x y).mp e) w) q)

def p : ℝ := -Real.goldenConj

theorem irrational_p : Irrational p := Real.goldenConj_irrational.neg

theorem golden : p^2 + p = 1 := by
  unfold p Real.goldenConj
  nlinarith [Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 5)]

theorem p_range : 0 < p ∧ 0 < p - p^2 ∧ p - p^2 ≤ p^2 := by
  unfold p Real.goldenConj
  have h := Real.sq_sqrt (by norm_num : (0 : ℝ) ≤ 5)
  have h₁ : 2 < Real.sqrt 5 := by nlinarith [Real.sqrt_nonneg 5]
  have h₂ : Real.sqrt 5 < 7/3 := by nlinarith
  constructor
  · linarith
  constructor <;> nlinarith

theorem two_delta : p - p^2 = 2 * ((Real.sqrt 5 - 2) / 2) := by
  have h := golden
  unfold p Real.goldenConj at *
  linarith

def binary (a b : Bool) : ℝ := (if a then p else 0) + (if b then p^2 else 0)

/-- With one hidden letter, even a single binary test has a uniform
    separation, conditional on the rest of the old address. -/
theorem one_hidden (a b c d : Bool) (h : (a,b) ≠ (c,d)) :
    p - p^2 ≤ |binary a b - binary c d| := by
  obtain ⟨hp, hgap, hbound⟩ := p_range
  have hsq := sq_nonneg p
  cases a <;> cases b <;> cases c <;> cases d <;> simp only [binary, Bool.false_eq_true,
    ↓reduceIte] at * <;> first | exact (h rfl).elim | rw [le_abs]; apply Or.inl; linarith
                                      | rw [le_abs]; apply Or.inr; linarith

/-- The common factor p² was divided out of a conditional mean. -/
theorem integer_basis (a b : ℤ) (h : (a : ℝ) + p*b = 0) : a = 0 ∧ b = 0 := by
  have hb : b = 0 := by
    by_contra hn
    apply irrational_p.ne_rational (-a) b
    rw [eq_div_iff (by exact_mod_cast hn : (b : ℝ) ≠ 0)]
    push_cast
    linarith
  subst b
  simp at h
  exact ⟨h, rfl⟩

/-- x,y,z,w are differences of integer counts in AA,AB,BA,BB.
    Equal weighted responses fix the unweighted change exactly. -/
theorem quartet (x y z w : ℤ)
    (h : (x : ℝ) + p*((y : ℝ)+z) + p^2*w = 0) :
    w = -x ∧ y + z = w ∧ x + y + z + w = -x := by
  have e : ((x+w : ℤ) : ℝ) + p * ((y+z-w : ℤ) : ℝ) = 0 := by
    push_cast
    linear_combination h - (w : ℝ) * golden
  obtain ⟨h1, h2⟩ := integer_basis _ _ e
  omega

/-- The substitution works for any current report, before any price is read. -/
def mean (x y z w : ℝ) : ℝ := p^2*x + p^3*(y+z) + p^4*w

theorem transfer (u v t : ℝ) : mean u v t v = mean v u t u := by
  unfold mean
  linear_combination (v-u)*p^2 * golden

/-- Distinguishing the first A exposes a different joint event.
    This is unconditional within the quartet. -/
theorem marked : p^2 - p^3 = p^4 ∧ 0 < p^4 := by
  constructor
  · linear_combination -p^2 * golden
  · exact pow_pos p_range.1 _

/-- Extremal change over g quartets. Bounds are sharp when the two
    common programs take the extremal counts at every AA. -/
theorem sum_bound {ι : Type} [Fintype ι] (d : ι → ℤ) (k : ℤ)
    (box : ∀ i, |d i| ≤ k) :
    |∑ i, d i| ≤ Fintype.card ι * k := by
  calc
    _ ≤ ∑ i, |d i| := Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ _i : ι, k := Finset.sum_le_sum fun i _ => box i
    _ = _ := by simp

/-- Transfer the one-spacing bound of WorkOrder.old_gap to the sharp
    range on a relation. The two maxima need not occur at the same pair. -/
theorem paired_range {ι : Type*} (x y : ι → ℝ) (b : ℝ) (i j : ι)
    (hx : ∀ k, x k ≤ x i) (hy : ∀ k, y k ≤ y j)
    (err : ∀ k, |x k - y k| < b) : |x i - y j| < b := by
  rw [abs_lt]
  constructor
  · linarith [(abs_lt.mp (err j)).1, hx j]
  · linarith [(abs_lt.mp (err i)).2, hy i]

/-- Sharp cost of predicting one response from a common code.
    Every predictor gives the same answer on the two inputs. -/
theorem predictor_lower (lo hi prediction e : ℝ)
    (left : |lo - prediction| ≤ e) (right : |hi - prediction| ≤ e) :
    (hi - lo)/2 ≤ e := by
  rw [abs_le] at left right
  linarith

theorem predictor_upper (lo hi x : ℝ) (l : lo ≤ x) (r : x ≤ hi) :
    |x - (lo+hi)/2| ≤ (hi-lo)/2 := by
  rw [abs_le]
  constructor <;> linarith

/-- Recover the missing ordinary count using the AA subcount and the
    two exact rational coefficients of the observed quadratic integer. -/
theorem one_subcount (x y z w : ℤ) :
    x+y+z+w = 2*(x+w)+(y+z-w)-x := by ring

/-- Switching even one quartet gives a new threshold when the two
    extremal programs differ by at least one calibration spacing. -/
theorem distinguish_switches (s r b delta : ℤ) (hb : 0 < b)
    (hd : b ≤ delta) :
    (s+r*delta)/b < (s+(r+1)*delta)/b := by
  have h := Int.ediv_mul_le (s+r*delta) (ne_of_gt hb)
  apply Int.add_one_le_iff.mp
  rw [Int.le_ediv_iff_mul_le hb]
  linarith

#print axioms one_subcount
#print axioms distinguish_switches
#print axioms local_transport
#print axioms separating_word
#print axioms irrational_p
#print axioms golden
#print axioms p_range
#print axioms two_delta
#print axioms one_hidden
#print axioms integer_basis
#print axioms quartet
#print axioms transfer
#print axioms marked
#print axioms sum_bound
#print axioms paired_range
#print axioms predictor_lower
#print axioms predictor_upper
end D0.RepresentationStability
