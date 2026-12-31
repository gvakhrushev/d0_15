import PathWindows

/-!
Match the counts in the finite decisions to the ordinary empirical
counts used by the continuation law. The displacement q is exact.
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

open D0.Origin.Sequence
variable {s : Zone} {q : ℕ} {plans : ℕ → Plan s} {a : ∀ n : ℕ, Orders n s}

theorem too_early (b : Orders q z) (u : Orders n s) (le : n ≤ q) :
    seen s z b n u = 0 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    obtain ⟨x,e,rfl⟩ := SameRun.detach _ _ u
    have no : ¬ matchesEnd s z q b n x := fun yes =>
      (not_lt_of_ge (fit_length b x yes)) le
    unfold seen at *
    rw [Sequence.push,if_neg no,add_zero,ih x (by omega)]

theorem written_count (flow : followsAt a) (b : Orders q z) (n : ℕ) :
    ∑ i ∈ Finset.range n, occurs (written flow) z b i = seen s z b (n+q) (a (n+q)) := by
  induction n with
  | zero =>
    rw [Nat.zero_add,too_early b _ le_rfl]
    simp
  | succ n ih =>
    obtain ⟨e,step⟩ := flow (n+q)
    have eq : item (written flow) q n = ⟨z,b⟩ ↔ matchesEnd s z q b (n+q) (a (n+q)) := by
      change window a n q = _ ↔ _
      refine ⟨fun yes => ?_,fun yes => last_unique (reads_end a n q) yes⟩
      have id := reads_end a n q
      rw [yes] at id
      exact id
    rw [Finset.sum_range_succ,ih,show n+1+q = n+q+1 by omega,step,occurs,if_congr eq rfl rfl]
    exact (Sequence.push _ _ _ _).symm

theorem ratio_step (h : Scale p r k) (b : Orders q z) (e : Orders 1 (arriving q z b)) :
    D0.Bias.weight r (q+1) z (D0.Bias.attach q z b e) =
      D0.Bias.weight r 1 (arriving q z b) e * D0.Bias.weight r q z b := by
  have rp : 0 < r := by linarith [h.left]
  have az := amp_pos h z
  have ax := amp_pos h (arriving q z b)
  unfold D0.Bias.weight
  rw [D0.Bias.complete,pow_succ,pow_one]
  field_simp

theorem zero_cap (s z : Zone) (n : ℕ) (u : Orders n s) :
    seen s z (l:=0) () n u ≤ n := by
  revert n u
  apply Sequence.chain
  · simp [seen,readSum]
  intro i x e le
  unfold seen at *
  rw [Sequence.push,Nat.cast_succ]
  split <;> linarith

#print axioms D0.Origin.Path.too_early
#print axioms D0.Origin.Path.written_count
#print axioms D0.Origin.Path.ratio_step
#print axioms D0.Origin.Path.zero_cap
end D0.Origin.Path
