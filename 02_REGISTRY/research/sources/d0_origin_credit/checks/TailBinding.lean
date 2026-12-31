import TailWindows

/-!
A stable interval has arbitrarily late witnesses that really use the
old constraints. The last paid cut cannot tie the old maximum. Hence
those witnesses establish a sharp one-tick bound as well as minimality.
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

variable (h : Scale p r k) (fund : Funded y f)
include h fund

theorem due_end (pos : 0 < d) (ok : stableSpan p r k y f i d) :
    0 < carryDue p r k y f (i+d) := by
  obtain ⟨t,le,hit⟩ := highMark_hit (p:=p) (r:=r) (k:=k) (y:=y) (f:=f) i
  apply sub_pos.mpr
  apply lt_of_le_of_ne (highMark_top _)
  intro eq
  exact (separate_cuts h fund (show t < i+d by omega))
    (hit.trans (ok.symm.trans eq.symm))

theorem later_prices (high : 0 < carryDue p r k y f i) :
    ∃ᶠ n in atTop, joint (y i).1 n < askPrice fund i n := by
  by_contra no
  have all := not_frequently.mp no
  have up : ∀ᶠ n in atTop, diff (askPrice fund i) (joint (y i).1) n ≤ 0 := by
    filter_upwards [all] with n le
    apply sub_nonpos.mpr
    exact_mod_cast le_of_not_gt le
  have lim : Tendsto (mean (fun _ => (0:ℝ))) atTop (𝓝 0) := by
    unfold mean D0.Far.ledger
    simp
  obtain ⟨_,lo,hi⟩ := (((carry_mean h fund i).eventually
    (lt_mem_nhds (half_lt_self high))).and (below up lim (half_pos high))).exists
  exact (not_lt_of_ge hi.le) lo

theorem legal_tail (pos : 0 < d) (ok : stableSpan p r k y f i d) :
    ∃ᶠ n in atTop, joint (y (i+d)).1 n < askPrice fund (i+d) n ∧
      askPrice fund i (d+n) = endPaid f i d + askPrice fund (i+d) n ∧
      endOptimal fund i d (oneAt fund i d n) := by
  have late := same_late h fund i d ok
  refine ((later_prices h fund (due_end h fund pos ok)).and_eventually late).mono ?_
  intro n yes
  refine ⟨yes.1,?_,(single_criterion fund i n pos).mpr (Or.inr yes.2)⟩
  have eq := yes.2
  rw [closedBill,zero_add,closedBill] at eq
  have mono := funded_mono fund (Nat.le_add_right i d)
  unfold endPaid
  omega

theorem gap_on_span (pos : 0 < d) (ok : stableSpan p r k y f i d) :
    askPrice fund i d ≤ endPaid f i d ∧ endPaid f i d ≤ askPrice fund i d + 1 := by
  obtain ⟨n,big,eq,_⟩ := (legal_tail h fund pos ok).exists
  refine ⟨(actual_fits fund (accepts_one fund i d n)).1,?_⟩
  have cap := interval_cap fund i pos (y (i+d)).1 n
  omega

theorem keeps_interior (ok : stableSpan p r k y f i d) :
    servesRights fund i d := by
  rw [retained_iff]
  intro j lo hi
  have sub := inside_span ok lo (show j+1 ≤ i+d by omega)
  obtain ⟨n,_,eq,_⟩ := (legal_tail h fund (by decide : 0 < 1) sub).exists
  have cost : endPaid f j 1 = (account fund).spent j () := by
    have u := paid_nat fund j
    unfold endPaid
    omega
  have hi := saturated fund j n
  have low := (carry_prices fund (j+1) n).1
  rw [cost,Nat.add_comm 1 n] at eq
  unfold askPrice at *
  omega

#print axioms D0.Origin.Path.due_end
#print axioms D0.Origin.Path.later_prices
#print axioms D0.Origin.Path.legal_tail
#print axioms D0.Origin.Path.gap_on_span
#print axioms D0.Origin.Path.keeps_interior
end D0.Origin.Path
