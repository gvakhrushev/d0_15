import PathEnergy

/-!
At least one legal next edge achieves the finite average bound.
Use the first such edge in the existing numbering. No tail of an
infinite target sequence is an input to the choice.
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
variable {s : Zone} {q : ℕ} {a : ∀ n : ℕ, Orders n s}

variable (plans : ℕ → Plan s) (h : Scale p r k)
include h

theorem average_energy (n : ℕ) (u : Orders n s) :
    ∑ e, D0.Bias.weight r 1 (arriving n s u) e *
      energy plans r (n+1) (D0.Bias.attach n s u e) ≤ energy plans r n u + 3 := by
  let w := D0.Bias.weight r 1 (arriving n s u)
  calc
    _ ≤ ∑ j ∈ Finset.range (n+1), stake j * (((plans j).difference r n u)^2+1) := by
      simp only [energy,Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_le_sum fun j _ => ?_
      apply le_trans _ (mul_le_mul_of_nonneg_left (square_step (plans j) h n u)
        (show 0 ≤ stake j by unfold stake; positivity))
      rw [Finset.mul_sum]
      exact le_of_eq (Finset.sum_congr rfl (fun _ _ => mul_left_comm _ _ _))
    _ ≤ _ := by
      simp only [mul_add,mul_one,Finset.sum_add_distrib]
      rw [Finset.sum_range_succ]
      have paid : ∑ j ∈ Finset.range (n+1), stake j ≤ 2 :=
        (le_add_of_nonneg_right (by positivity)).trans (invested (n+1))
      unfold energy
      linarith only [opened (plans n) h n u,paid]

theorem has_edge (n : ℕ) (u : Orders n s) :
    ∃ e, energy plans r (n+1) (D0.Bias.attach n s u e) ≤ energy plans r n u + 3 := by
  by_contra! bad
  let z := arriving n s u
  let w := D0.Bias.weight r 1 z
  have live : (Finset.univ : Finset (Orders 1 z)).Nonempty :=
    ⟨(number 1 z).symm ⟨0,D0.ScenePrice.nonempty 1 z⟩,Finset.mem_univ _⟩
  have strict := Finset.sum_lt_sum_of_nonempty live (fun e _ =>
    mul_lt_mul_of_pos_left (bad e) (show 0 < w e from weight_pos h 1 _ _))
  rw [← Finset.sum_mul,show (∑ e, w e) = 1 from weight_sum h _ _,one_mul] at strict
  exact (not_lt_of_ge (average_energy plans h n u)) strict

omit h in
def affordable (plans : ℕ → Plan s) (r : ℝ) (n : ℕ) (u : Orders n s) :=
  (Finset.univ : Finset (Fin (entries 1 (arriving n s u)))).filter fun i =>
    energy plans r (n+1) (D0.Bias.attach n s u ((number 1 _).symm i)) ≤ energy plans r n u + 3

theorem nonempty_choices (n : ℕ) (u : Orders n s) :
    (affordable plans r n u).Nonempty := by
  obtain ⟨e,le⟩ := has_edge plans h n u
  exact ⟨number 1 _ e,Finset.mem_filter.mpr ⟨Finset.mem_univ _,by simpa using le⟩⟩

def selectEdge (plans : ℕ → Plan s) (h : Scale p r k) (n : ℕ) (u : Orders n s) :=
  (number 1 (arriving n s u)).symm
    ((affordable plans r n u).min' (nonempty_choices plans h n u))

def build (plans : ℕ → Plan s) (h : Scale p r k) : ∀ n : ℕ, Orders n s
  | 0 => ()
  | n+1 => let u := build plans h n
           D0.Bias.attach n s u (selectEdge plans h n u)

theorem finite_prefix (n : ℕ) :
    energy plans r n (build plans h n) ≤ 3*n := by
  induction n with
  | zero => simp [energy]
  | succ n ih =>
    have take := (Finset.mem_filter.mp (Finset.min'_mem _
      (nonempty_choices plans h n (build plans h n)))).2
    rw [build,Nat.cast_succ]
    exact le_trans take (by linarith)

#print axioms D0.Origin.Path.average_energy
#print axioms D0.Origin.Path.has_edge
#print axioms D0.Origin.Path.nonempty_choices
#print axioms D0.Origin.Path.finite_prefix
end D0.Origin.Path
