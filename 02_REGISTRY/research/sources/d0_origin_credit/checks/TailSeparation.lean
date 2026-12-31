import TailScore

/-!
A strict order of earlier rows before rounding. No tie is possible
between two different cuts, even when the starting zones differ.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

abbrev baseline (p r k : ℝ) (s u : Zone) (l : ℕ) :=
  2*(k*l + potential p r s u)

theorem separation_log (h : Scale p r k) (s u : Zone) (l : ℕ) (pos : 0 < l) (j : ℕ) :
    baseline p r k s u l ≠ (j:ℝ) := by
  intro eq
  have pp : 0 < p := by linarith [h.lo]
  have rp : 0 < r := by linarith [h.left]
  have hp : 1 < p := by linarith [h.lo]
  have log : Real.logb p r = k := by rw [← h.rate,Real.logb_rpow pp hp.ne']
  have sl : Real.logb p p = 1 := by
    simpa only [Real.rpow_one] using (Real.logb_rpow (x:=1) pp hp.ne')
  have target : (factor r s u l)^2 = p^j := by
    have val : Real.logb p ((factor r s u l)^2) = Real.logb p (p^j) := by
      rw [Real.logb_pow,Real.logb_pow,sl,factor,
        Real.logb_div (mul_ne_zero (pow_ne_zero _ rp.ne') (amp_pos h s).ne') (amp_pos h u).ne',
        Real.logb_mul (pow_ne_zero _ rp.ne') (amp_pos h s).ne',Real.logb_pow,log]
      unfold baseline at eq
      rw [← D0.Far.normalized h] at eq
      push_cast
      linarith
    have a := factor_positive h s u l
    rcases lt_trichotomy ((factor r s u l)^2) (p^j) with less|same|more
    · exact (ne_of_lt (Real.logb_lt_logb hp (by positivity) less) val).elim
    · exact same
    · exact (ne_of_lt (Real.logb_lt_logb hp (by positivity) more) val.symm).elim
  have line : factor r s u l * (r+size s) = r^l * (r+size u) := by
    rw [factor,div_mul_eq_mul_div,mul_assoc,common_constant h s u]
    field_simp [(amp_pos h u).ne']
  apply no_equal_ratio h s u pos j
  rw [← line,mul_pow,target]

theorem funded_mono (fund : Funded y f) : Monotone f := by
  intro i j le
  have v := fund.old j i le
  exact le_trans (Nat.le_add_right _ _) v

theorem separate_cuts (h : Scale p r k) (fund : Funded y f) (lt : i < j) :
    height p r k y f i ≠ height p r k y f j := by
  intro eq
  obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le lt.le
  have pos : 0 < l := by omega
  apply separation_log h (y i).1 (y (i+l)).1 l pos (f (i+l)-f i)
  rw [Nat.cast_sub (funded_mono fund lt.le)]
  unfold height at eq
  unfold baseline
  linarith [score_delta (y:=y) (p:=p) (r:=r) (k:=k) i l]

theorem only_one_high (h : Scale p r k) (fund : Funded y f)
    (a : height p r k y f t = highMark p r k y f i)
    (le : j ≤ i) (other : j ≠ t) : height p r k y f j < height p r k y f t := by
  apply lt_of_le_of_ne ((highMark_top j).trans ((highMark_mono le).trans_eq a.symm))
  rcases lt_or_gt_of_ne other with ll|rr
  · exact separate_cuts h fund ll
  · exact (separate_cuts h fund rr).symm

theorem unequal_at_step (h : Scale p r k) (fund : Funded y f) (i : ℕ) :
    highMark p r k y f i ≠ height p r k y f (i+1) := by
  obtain ⟨j,le,eq⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  rw [← eq]
  exact separate_cuts h fund (by omega)

#print axioms D0.Origin.Path.separation_log
#print axioms D0.Origin.Path.funded_mono
#print axioms D0.Origin.Path.separate_cuts
#print axioms D0.Origin.Path.only_one_high
#print axioms D0.Origin.Path.unequal_at_step
end D0.Origin.Path
