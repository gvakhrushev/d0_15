import TailRare

/-!
Every fixed length, including windows with overlapping starts.
A single exceptional set controls all subwindows and all sufficiently
late questions. Its natural density is zero.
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

theorem has_change (i d : ℕ) (high : highMark p r k y f i < highMark p r k y f (i+d)) :
    changes p r k y f i + 1 ≤ changes p r k y f (i+d) := by
  induction d with
  | zero => exact (lt_irrefl _ high).elim
  | succ d ih =>
    by_cases yes : highMark p r k y f (i+d) < highMark p r k y f (i+d+1)
    · rw [← Nat.add_assoc,show changes p r k y f (i+d+1) = ∑ j ∈ Finset.range (i+d+1), riseFlag p r k y f j from rfl,Finset.sum_range_succ,riseFlag,if_pos yes]
      exact add_le_add (changes_mono (Nat.le_add_right i d)) le_rfl
    have less := high.trans_le (le_of_not_gt yes)
    exact (ih less).trans (changes_mono (by omega))

def stableSpan (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (i d : ℕ) :=
  highMark p r k y f (i+d) = highMark p r k y f i

theorem inside_span (yes : stableSpan p r k y f i d)
    {j l : ℕ} (lo : i ≤ j) (hi : j+l ≤ i+d) : stableSpan p r k y f j l :=
  le_antisymm ((highMark_mono hi).trans (yes.le.trans (highMark_mono lo)))
    (highMark_mono (by omega))

theorem count_windows (p r k : ℝ) (y : ℕ → Vertex) (f : ℕ → ℕ) (d n : ℕ) :
    tallyIf (fun i => ¬ stableSpan p r k y f i d) n ≤ d * changes p r k y f (d+n) := by
  let A := changes p r k y f
  let G (j : ℕ) := A (d+n) - A (min j (d+n))
  have am : Monotone A := changes_mono
  have down : Antitone G := fun a b le => sub_le_sub_left (am (min_le_min_right _ le)) _
  have pos (j : ℕ) : 0 ≤ G j := sub_nonneg.mpr (am (min_le_right j (d+n)))
  have bill := telescope down pos 0 d n
  have zero : G 0 = A (d+n) := by simp [G,A,changes]
  rw [zero] at bill
  refine le_trans (Finset.sum_le_sum ?_) bill
  intro j hj
  have before := Finset.mem_range.mp hj
  unfold G
  rw [Nat.zero_add,min_eq_left (show j ≤ d+n by omega),min_eq_left (show j+d ≤ d+n by omega)]
  split
  · rename_i bad
    have high := lt_of_le_of_ne (highMark_mono (p:=p) (r:=r) (k:=k) (y:=y) (f:=f)
      (Nat.le_add_right j d)) (Ne.symm bad)
    have strict : A j + 1 ≤ A (j+d) := has_change j d high
    linarith
  linarith [am (Nat.le_add_right j d)]

theorem nearly_every (h : Scale p r k) (fund : Funded y f)
    (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (d : ℕ)
    {good : ℕ → Prop} (yes : ∀ i, stableSpan p r k y f i d → good i) :
    Tendsto (fun n : ℕ => tallyIf (fun i => ¬ good i) n / n) atTop (𝓝 0) := by
  have limit := (changes_rare h fund V ready live d).const_mul (d:ℝ)
  rw [mul_zero] at limit
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds limit
  · exact fun n => div_nonneg (tally_pos _ n) (Nat.cast_nonneg n)
  intro n
  dsimp only
  rw [← mul_div_assoc]
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg n)
  exact (tally_le (fun i a b => a (yes i b)) n).trans (count_windows p r k y f d n)

#print axioms D0.Origin.Path.has_change
#print axioms D0.Origin.Path.inside_span
#print axioms D0.Origin.Path.count_windows
#print axioms D0.Origin.Path.nearly_every
end D0.Origin.Path
