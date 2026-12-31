import TailSpacing

/-!
Count changes, including arbitrarily small ones. A new maximum
uses either d elapsed steps or a positive amount of height. Charge
both quantities only from the preceding maximizing cut.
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

def riseFlag (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i : ℕ) : ℝ :=
  if highMark p r k y f i < highMark p r k y f (i+1) then 1 else 0

def changes (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (n : ℕ) :=
  ∑ i ∈ Finset.range n, riseFlag p r k y f i

theorem riseFlag_nonneg (i : ℕ) : 0 ≤ riseFlag p r k y f i := by
  unfold riseFlag
  split <;> norm_num

theorem changes_mono : Monotone (changes p r k y f) := by
  apply monotone_nat_of_le_succ
  intro i
  unfold changes
  rw [Finset.sum_range_succ]
  exact le_add_of_nonneg_right (riseFlag_nonneg i)

variable (fund : Funded y f)
include fund

theorem count_mark {ε : ℝ} (gap : separatesAdvances p r k d ε) (n : ℕ) :
    ∃ t ≤ n, height p r k y f t = highMark p r k y f n ∧
      ε*d*changes p r k y f n ≤ ε*t + d*highMark p r k y f n := by
  induction n with
  | zero =>
    refine ⟨0,le_rfl,rfl,?_⟩
    rw [(drift_zero (p:=p) (r:=r) (k:=k) fund).1]
    simp [changes]
  | succ n prev =>
    obtain ⟨t,le,hit,cost⟩ := prev
    have eq : changes p r k y f (n+1) = changes p r k y f n + riseFlag p r k y f n :=
      Finset.sum_range_succ _ _
    by_cases push : highMark p r k y f n < highMark p r k y f (n+1)
    · have new : highMark p r k y f (n+1) = height p r k y f (n+1) := by
        rw [highMark] at push ⊢
        exact max_eq_right (le_of_not_ge (fun le => (not_lt_of_ge (max_le le_rfl le)) push))
      refine ⟨n+1,le_rfl,new.symm,?_⟩
      rw [eq,riseFlag,if_pos push]
      by_cases near : n+1 ≤ t+d
      · have more := one_advance fund gap (show t ≤ n+1 by omega) near
          (show height p r k y f t < height p r k y f (n+1) by rwa [hit,← new])
        rw [hit,← new] at more
        have time : (t:ℝ) ≤ ((n+1:ℕ):ℝ) := by exact_mod_cast le.step
        linarith only [cost,mul_le_mul_of_nonneg_left time gap.1.le,
          mul_le_mul_of_nonneg_left more (Nat.cast_nonneg (α:=ℝ) d)]
      have time : (t:ℝ)+d ≤ ((n+1:ℕ):ℝ) := by exact_mod_cast (show t+d ≤ n+1 by omega)
      linarith only [cost,mul_le_mul_of_nonneg_left time gap.1.le,
        mul_le_mul_of_nonneg_left push.le (Nat.cast_nonneg (α:=ℝ) d)]
    · have same := le_antisymm (le_of_not_gt push) (highMark_mono (Nat.le_succ n))
      refine ⟨t,le.step,hit.trans same.symm,?_⟩
      rwa [eq,riseFlag,if_neg push,add_zero,same]

theorem count_bound {ε : ℝ} (gap : separatesAdvances p r k d ε) (n : ℕ) :
    ε*d*changes p r k y f n ≤ ε*n + d*highMark p r k y f n := by
  obtain ⟨t,le,_,cost⟩ := count_mark fund gap n
  exact cost.trans (add_le_add (mul_le_mul_of_nonneg_left (Nat.cast_le.mpr le) gap.1.le) le_rfl)

#print axioms D0.Origin.Path.riseFlag_nonneg
#print axioms D0.Origin.Path.changes_mono
#print axioms D0.Origin.Path.count_mark
#print axioms D0.Origin.Path.count_bound
end D0.Origin.Path
