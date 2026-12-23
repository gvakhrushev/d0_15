import D0Transfer

/-!
Book 01, two rates on one issuance. No equality with a prescribed
nonzero rate is used. The premise that a real disagreement remains
detectable in the untagged later preparation is explicitly retained.
-/
namespace D0.Response.Access.Origin
open D0GRExecution D0.GRFinish

/-- E and B are the later yes probabilities on e and Omega after the
exact first answer. The phi case has q = p^2, so q / p = p. -/
theorem floor (p q u v : ℝ) (order : q ≤ p) (pos : 0 < q) (hu : 0 ≤ u) :
    q * (q*u + p*v) ≤ p * (p*u + q*v) := by
  nlinarith [mul_nonneg (mul_nonneg (sub_nonneg.mpr order) (show 0 ≤ p+q by linarith)) hu]

/-- A strict relative false alarm bound suffices. Equality cannot be
used, even when the second question is just a binary warning. -/
theorem sharp (p q : ℝ) (pos : 0 < p) :
    ∃ u v : ℝ, 0 ≤ u ∧ u ≤ 1 ∧ 0 ≤ v ∧ v ≤ 1 ∧
      0 < q*u+p*v ∧ q * (q*u+p*v) = p * (p*u+q*v) :=
  ⟨0,1,le_rfl,zero_le_one,zero_le_one,le_rfl,by simpa,by ring⟩

/-- The witness is one *actual* matching. Positive sensitivity need
not be uniform. The false alarm condition concerns the same instrument.
No claim here that the warning is compulsory in the kernel. -/
def warns (a : Reading) (s : Mask) (g : Layout) (p q c : ℝ) :=
  ∃ l r w, fits a s g l r w ∧ ∃ u v : ℝ,
    (0 ≤ u ∧ u ≤ 1) ∧ (0 ≤ v ∧ v ≤ 1) ∧
    p*u + q*v ≤ c * (q*u + p*v) ∧
    ((changed a l r).Nonempty → 0 < q*u + p*v)

/-- The exact same count, without any connectivity requirement. -/
theorem warning_iff (a : Reading) (s : Mask) (g : Layout) (p q c : ℝ)
    (order : q ≤ p) (pos : 0 < q) (strict : p*c < q) :
    warns a s g p q c ↔ a.bound := by
  have eq : excess a = 0 ↔ a.bound := by unfold excess Reading.bound; omega
  constructor
  · rintro ⟨l,r,_,_,u,v,⟨hu,_⟩,_,err,detect⟩
    have empty : changed a l r = ∅ := by
      by_contra ne
      have yes := detect (Finset.nonempty_iff_ne_empty.mpr ne)
      have bad := mul_lt_mul_of_pos_right strict yes
      have ok := (floor p q u v order pos hu).trans (mul_le_mul_of_nonneg_left err
        (show 0 ≤ p by linarith))
      linarith
    have count := must_change a l r
    rw [empty,Finset.card_empty] at count
    exact eq.mp (Nat.eq_zero_of_le_zero count)
  · intro ok
    have can : offers a s g := (exact_capacity _ _ _).mpr (by rw [eq.mpr ok]; exact Nat.zero_le _)
    obtain ⟨l,r,w,h,size⟩ := attained _ _ _ can
    have empty := Finset.card_eq_zero.mp (size.trans (eq.mpr ok))
    exact ⟨l,r,w,h,0,0,⟨le_rfl,zero_le_one⟩,⟨le_rfl,zero_le_one⟩,by simp,by simp [empty]⟩

/-- An alternate conditional branch of the same consumer. No equality
of calculated frequencies, and no need to mix the two submissions. -/
theorem finish_warning (F : Family) (s : Mask) (g : Layout) (p q c : ℝ)
    (order : q ≤ p) (pos : 0 < q) (strict : p*c < q)
    (limits : F.Limits) (work : F.Work)
    (required : ∀ t, F.issued t → F.tests t (fun a => warns a s g p q c))
    (allowed : ∀ t, F.liftCandidate t → F.tests t (fun a => warns a s g p q c) →
      F.issued t) : F.Conclusion := by
  refine F.sameFamily limits ⟨?_,?_⟩ work
  · intro t h
    exact (F.capacity t).mpr fun n k i z =>
      (warning_iff _ s g p q c order pos strict).mp (required t h n k i z)
  · intro t candidate count
    exact allowed t candidate fun n k i z =>
      (warning_iff _ s g p q c order pos strict).mpr ((F.capacity t).mp count n k i z)

end D0.Response.Access.Origin
