import TailFrequency

/-!
From the same tape the maximal amount that can be paid before
the old late price changes is determined, whether or not it is used.
Strict separation rules out ties even at a substituted terminal price.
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

variable {g : ℕ → ℕ}

def lastLimit (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i d : ℕ) :=
  baseline p r k (y i).1 (y (i+d)).1 d + carryDue p r k y f i

theorem past_score (same : ∀ t ≤ i, f t = g t) :
    highMark p r k y f i = highMark p r k y g i := by
  induction i with
  | zero => simp only [highMark,height,same 0 le_rfl]
  | succ i ih =>
    rw [highMark,highMark,ih (fun t le => same _ (by omega)),height,height,same _ le_rfl]

theorem terminal_score (fund : Funded y f) (i d : ℕ) :
    (endPaid f i d:ℝ) - lastLimit p r k y f i d =
    height p r k y f (i+d) - highMark p r k y f i := by
  rw [endPaid,Nat.cast_sub (funded_mono fund (Nat.le_add_right i d))]
  unfold lastLimit baseline carryDue height
  linarith [score_delta (p:=p) (r:=r) (k:=k) (y:=y) i d]

variable (h : Scale p r k) (fund : Funded y f)
include h fund

theorem prefix_limit (i d : ℕ) :
    stableSpan p r k y f i d ↔
      ∀ l, 0 < l → l ≤ d → (endPaid f i l:ℝ) < lastLimit p r k y f i l := by
  constructor
  · intro ok l nz le
    have prev := inside_span ok (le_refl i) (Nat.add_le_add_left le i)
    have gap := due_end h fund nz prev
    unfold carryDue at gap
    rw [prev] at gap
    exact sub_neg.mp ((terminal_score fund i l).trans_lt (by linarith))
  induction d with
  | zero => exact fun _ => rfl
  | succ d ih =>
    intro all
    have prev := ih (fun l nz le => all l nz (by omega))
    have fine := sub_neg.mp ((terminal_score (p:=p) (r:=r) (k:=k) fund i (d+1)).symm.trans_lt
      (sub_neg.mpr (all (d+1) (by omega) le_rfl)))
    rw [stableSpan,← Nat.add_assoc,highMark,prev,Nat.add_assoc,max_eq_left fine.le]

#print axioms D0.Origin.Path.past_score
#print axioms D0.Origin.Path.terminal_score
#print axioms D0.Origin.Path.prefix_limit
end D0.Origin.Path
