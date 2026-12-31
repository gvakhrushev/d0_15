import PathReverse

/-!
Each occurrence at the next cut comes from an actual incoming edge.
The shift of one cut has vanishing normalized boundary cost.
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

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

variable {U : Ultrafilter ℕ}

theorem incoming {l : ℕ} {a : Orders q z}
    {f : Fin l → Orders (q+1) s} {g : Fin l → Orders (q+1) z'}
    (rec : Record F) (later : (U : Filter ℕ) ≤ atTop)
    (read : ∀ y : Item (q+1), (if strip q y = ⟨z,a⟩ then (1:ℝ) else 0) =
      (∑ j, if y = ⟨s,f j⟩ then 1 else 0) + ∑ j, if y = ⟨z',g j⟩ then 1 else 0) :
    value F U z a = (∑ j, value F U s (f j)) + ∑ j, value F U z' (g j) := by
  have one (i) : occurs F z a (i+1) =
      (∑ j, occurs F s (f j) i) + ∑ j, occurs F z' (g j) i := by
    simp only [occurs,← rec.next i,read]
  have adj := (shift_limit (f:=occurs F z a) (fun i =>
    by unfold occurs; split <;> norm_num) 1).mono_left later
  have both := (tendsto_finsetSum Finset.univ (fun j _ => follows F U (f j))).add
    (tendsto_finsetSum Finset.univ (fun j _ => follows F U (g j)))
  have lim := adj.add (follows F U a)
  rw [zero_add] at lim
  apply tendsto_nhds_unique lim
  apply both.congr'
  refine Eventually.of_forall (fun n => ?_)
  simp only [empirical,sub_div,sub_add_cancel,← Finset.sum_div,one,Finset.sum_add_distrib,add_div]
  rw [Finset.sum_comm (s:=Finset.range n),Finset.sum_comm (s:=Finset.range n)]

theorem into_a (rec : Record F) (later : (U : Filter ℕ) ≤ atTop) (a : Orders q .a) :
    value F U .a a =
      (∑ j : Fin 9, value F U .b (q:=q+1) (.inl (j,a))) +
      ∑ j : Fin 9, value F U .c (q:=q+1) (.inl (j,a)) := by
  apply incoming rec later
  rintro ⟨s,u⟩
  cases s <;> cases u with
  | inl u =>
    rcases u with ⟨j,w⟩
    simp [strip,D0.Origin.separate,arriving,Orders] <;>
      by_cases eq : w = a <;> simp [eq,Finset.filter_eq]
  | inr u =>
    rcases u with ⟨j,w⟩
    simp [strip,D0.Origin.separate,arriving,Orders]

theorem into_b (rec : Record F) (later : (U : Filter ℕ) ≤ atTop) (a : Orders q .b) :
    value F U .b a =
      (∑ j : Fin 11, value F U .a (q:=q+1) (.inl (j,a))) +
      ∑ j : Fin 11, value F U .c (q:=q+1) (.inr (j,a)) := by
  apply incoming rec later
  rintro ⟨s,u⟩
  cases s <;> cases u with
  | inl u =>
    rcases u with ⟨j,w⟩
    simp [strip,D0.Origin.separate,arriving,Orders] <;>
      by_cases eq : w = a <;> simp [eq,Finset.filter_eq]
  | inr u =>
    rcases u with ⟨j,w⟩
    simp [strip,D0.Origin.separate,arriving,Orders] <;>
      by_cases eq : w = a <;> simp [eq,Finset.filter_eq]

theorem into_c (rec : Record F) (later : (U : Filter ℕ) ≤ atTop) (a : Orders q .c) :
    value F U .c a =
      (∑ j : Fin 13, value F U .a (q:=q+1) (.inr (j,a))) +
      ∑ j : Fin 13, value F U .b (q:=q+1) (.inr (j,a)) := by
  apply incoming rec later
  rintro ⟨s,u⟩
  cases s <;> cases u with
  | inl u =>
    rcases u with ⟨j,w⟩
    simp [strip,D0.Origin.separate,arriving,Orders]
  | inr u =>
    rcases u with ⟨j,w⟩
    simp [strip,D0.Origin.separate,arriving,Orders] <;>
      by_cases eq : w = a <;> simp [eq,Finset.filter_eq]

#print axioms D0.Origin.Path.incoming
#print axioms D0.Origin.Path.into_a
#print axioms D0.Origin.Path.into_b
#print axioms D0.Origin.Path.into_c
end D0.Origin.Path
