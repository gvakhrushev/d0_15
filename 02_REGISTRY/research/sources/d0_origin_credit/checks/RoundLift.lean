import RoundLaw

/-!
In the absence of any new maximum, the entire loss against
the plain task is a single endpoint digit. This digit is not
a sum of separate payments.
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

theorem plain_iff (fund : Funded y f) (i d : ℕ) :
    (account fund).HasRun () i d ↔ endPaid f i d = askPrice fund i d := by
  rw [policy,← quote_nat fund i d]
  unfold askPrice endPaid
  have le := funded_mono fund (Nat.le_add_right i d)
  omega

variable (h : Scale p r k) (sharp : SharpPrices p r k) (fund : Funded y f)
include h sharp fund

theorem single_digit (pos : 0 < d) (ok : stableSpan p r k y f i d) :
    endPaid f i d = askPrice fund i d + ⌊stock p r k y f (i+d)⌋₊ ∧
    stock p r k y f (i+d) ≠ 1 := by
  have eq := plain_saving h sharp fund i pos
  have lo := plain_lower fund i d
  have room := plain_room h sharp fund i pos
  rw [increase,ok,sub_self,zero_add] at eq room
  refine ⟨by omega,?_⟩
  intro bad
  rw [bad] at eq
  norm_num at eq
  have one : endPaid f i d = askPrice fund i d + 1 := by omega
  rw [one,Nat.cast_add,Nat.cast_one] at room
  linarith [room.1]

theorem cut_iff (pos : 0 < d) (ok : stableSpan p r k y f i d) :
    (account fund).HasRun () i d ↔ stock p r k y f (i+d) < 1 := by
  have eq := (single_digit h sharp fund pos ok).1
  rw [plain_iff,eq,Nat.add_eq_left,Nat.floor_eq_zero]

theorem common_end (ok : stableSpan p r k y f i d) (pos : 0 < d)
    {j l : ℕ} (le : i ≤ j) (hi : j+l=i+d) (late : 0 < l) :
    (account fund).HasRun () i d ↔ (account fund).HasRun () j l := by
  rw [cut_iff h sharp fund pos ok,cut_iff h sharp fund late (inside_span ok le hi.le),hi]

theorem small_stock (i : ℕ) :
    (account fund).HasRun () i 1 ↔ stock p r k y f (i+1) < 1 := by
  by_cases ok : stableSpan p r k y f i 1
  · exact cut_iff h sharp fund (by decide : 0 < 1) ok
  have high : 0 < rise p r k y f i := lt_of_le_of_ne (rise_nonneg i)
    (fun eq => ok (sub_eq_zero.mp eq.symm))
  have full : 1 < stock p r k y f (i+1) := by
    rw [stock,advance_clears high,sub_zero]
    linarith [(sharp.size (y (i+1)).1).2]
  rw [plain_iff]
  refine ⟨fun eq => ?_,fun less => (less.not_ge full.le).elim⟩
  apply False.elim
  apply ok
  apply (prefix_limit h fund i 1).mpr
  intro l nz le
  rw [show l=1 by omega,eq]
  exact (initial_limit h fund i (by decide : 0 < 1)).1

#print axioms D0.Origin.Path.plain_iff
#print axioms D0.Origin.Path.single_digit
#print axioms D0.Origin.Path.cut_iff
#print axioms D0.Origin.Path.common_end
#print axioms D0.Origin.Path.small_stock
end D0.Origin.Path
