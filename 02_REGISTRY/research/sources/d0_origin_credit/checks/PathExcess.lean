import PathGap

/-!
An interval over the ultimate floor by more than its one-time slack
forces an irreversible rise of the future lower envelope. This is an
estimate on the path, not a memory or a new input of the observer.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

def drift (x : Run D Ω) (v : Ω) (k : ℝ) (i : ℕ) := x.priceAt v 0 i - 2*k*i

def lowWater (x : Run D Ω) (v : Ω) (k : ℝ) (i : ℕ) :=
  ⨅ j : ℕ, drift x v k (i+j)

variable (h : Scale p r k) (old : SingleBill.retest x)
include h old

theorem within (v : Ω) (i : ℕ) :
    drift x v k i - 32/11 ≤ lowWater x v k i ∧ lowWater x v k i ≤ drift x v k i := by
  have lower (j) : drift x v k i - 32/11 ≤ drift x v k (i+j) := by
    rw [drift,drift,forward,Nat.cast_add]
    linarith [SingleBill.payment h old v i j]
  have bdd : BddBelow (Set.range (fun j => drift x v k (i+j))) :=
    ⟨drift x v k i - 32/11,by rintro _ ⟨t,rfl⟩; exact lower t⟩
  exact ⟨le_ciInf lower,ciInf_le bdd 0⟩

theorem grows (v : Ω) : Monotone (lowWater x v k) := by
  intro i j le
  have lower (t) : drift x v k i - 32/11 ≤ drift x v k (i+t) := by
    rw [drift,drift,forward,Nat.cast_add]
    linarith [SingleBill.payment h old v i t]
  have bdd : BddBelow (Set.range (fun j => drift x v k (i+j))) :=
    ⟨drift x v k i - 32/11,by rintro _ ⟨t,rfl⟩; exact lower t⟩
  obtain ⟨a,rfl⟩ := Nat.exists_eq_add_of_le le
  apply le_ciInf
  intro t
  exact (ciInf_le bdd (a+t)).trans (by rw [Nat.add_assoc])

theorem finite_excess (v : Ω) (i d n : ℕ) (f : ℕ → ℝ)
    (gain : ∀ j < n, f j ≤ 0 ∨ 2*k*d+32/11+f j ≤ x.priceAt v (i+j) d) :
    ∑ j ∈ Finset.range n, f j ≤ d*(drift x v k (i+n+d)+32/11) := by
  let L := i+n+d
  let G (j) := drift x v k L - lowWater x v k (min j L)
  have down : Antitone G := by
    intro j b less
    exact sub_le_sub_left (grows h old v (min_le_min_right _ less)) _
  have pos (j) : 0 ≤ G j :=
    sub_nonneg.mpr ((grows h old v (min_le_right _ L)).trans (within h old v L).2)
  have start : G 0 ≤ drift x v k L + 32/11 := by
    have first := (within h old v 0).1
    have zero : drift x v k 0 = 0 := by simp [drift,Run.priceAt,Run.sum]
    rw [zero] at first
    rw [show G 0 = drift x v k L - lowWater x v k 0 by simp [G]]
    linarith
  apply le_trans _ (mul_le_mul_of_nonneg_left start (Nat.cast_nonneg d))
  refine le_trans (Finset.sum_le_sum ?_) (telescope down pos i d n)
  intro j hj
  have hi := Finset.mem_range.mp hj
  rcases gain j hi with nonpos | paid
  · exact nonpos.trans (sub_nonneg.mpr (down (by omega)))
  have diff : drift x v k (i+j+d) = drift x v k (i+j) + x.priceAt v (i+j) d - 2*k*d := by
    rw [drift,drift,forward,Nat.cast_add]
    ring
  unfold G
  rw [min_eq_left (show i+j ≤ L by unfold L; omega),
    min_eq_left (show i+j+d ≤ L by unfold L; omega)]
  linarith [(within h old v (i+j+d)).1,(within h old v (i+j)).2]

#print axioms D0.Origin.Path.within
#print axioms D0.Origin.Path.grows
#print axioms D0.Origin.Path.finite_excess
end D0.Origin.Path
