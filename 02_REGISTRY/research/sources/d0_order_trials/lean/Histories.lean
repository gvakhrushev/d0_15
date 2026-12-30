import Backward

/-! Agreement of the retained records at consecutive depths. Every
named word is the disjoint union of its ordinary one-edge extensions.
No independence or normalization of accepted events is postulated. -/
noncomputable section
namespace D0.Bias
open D0.ScenePrice Zone D0.Stationary MeasureTheory
open D0.Far (amp amp_pos)

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s : Zone} {p r k : ℝ}

structure HistoryBook (μ : Measure Ω) (s : Zone) where
  frame : (d : ℕ) → Stream d Ω
  visible : ∀ d, (frame d).Published μ
  same : ∀ d, (frame (d+1)).atZone s = (frame d).atZone s
  extend : ∀ d (u : Orders d s), (frame d).named s u =
    ⋃ e : Orders 1 (arriving d s u), (frame (d+1)).named s (attach d s u e)

namespace HistoryBook
variable (H : HistoryBook μ s)

def value (d : ℕ) (u : Orders d s) := μ.real ((H.frame d).named s u)

theorem partition {A : Type} [Fintype A] (d : ℕ) (f : A → Orders d s)
    (inj : Function.Injective f) :
    μ.real (⋃ u, (H.frame d).named s (f u)) = ∑ u, H.value d (f u) := by
  have dis : Set.PairwiseDisjoint (↑(Finset.univ : Finset A))
      (fun u => (H.frame d).named s (f u)) := by
    intro x _ y _ ne
    refine Set.disjoint_left.mpr (fun z a b => ne (inj ?_))
    have eq : (⟨s,f x⟩ : Item d) = ⟨s,f y⟩ := Eq.trans (Eq.symm a) b
    simpa using eq
  have meas (x : A) : MeasurableSet ((H.frame d).named s (f x)) :=
    (H.visible d).localSet 1 (fun t a => (⟨t,a.1⟩ : Item d) = ⟨s,f x⟩)
  simpa [value] using measureReal_biUnion_finset (μ:=μ) dis (fun u _ => meas u)

theorem actual_sum (d : ℕ) :
    (∑ u, H.value d u) = μ.real ((H.frame d).atZone s) := by
  have cover : (⋃ u, (H.frame d).named s u) = (H.frame d).atZone s := by
    ext y
    rw [Set.mem_iUnion]
    constructor
    · rintro ⟨u,e⟩
      exact congrArg Sigma.fst e
    · intro h
      have e : (H.frame d).loc y = s := h
      let x : Item d := ⟨(H.frame d).loc y,(H.frame d).run y⟩
      have helper (a : Item d) (g : a.1=s) : ∃ u, a=⟨s,u⟩ := by
        rcases a with ⟨t,z⟩
        change t=s at g
        subst t
        exact ⟨z,rfl⟩
      exact helper x e
  rw [← cover]
  exact (H.partition d id Function.injective_id).symm

theorem longer (d : ℕ) (u : Orders d s) :
    H.value d u = ∑ e, H.value (d+1) (attach d s u e) := by
  rw [value,H.extend,H.partition _ _ (different _ _ _)]

def chosen (n : ℕ) (t : Zone) : Orders (n+2) s := (available n s t).choose

def per (n : ℕ) (t : Zone) := H.value (n+2) (chosen n t)

def Fair : Prop :=
  ∀ n (u v : Orders (n+2) s), arriving (n+2) s u = arriving (n+2) s v →
    H.value (n+2) u = H.value (n+2) v

omit [IsProbabilityMeasure μ] in
theorem from_end (eq : H.Fair) (n : ℕ) (u : Orders (n+2) s) :
    H.value (n+2) u = H.per n (arriving (n+2) s u) :=
  eq n u _ (available n s _).choose_spec.symm

theorem recurrence (eq : H.Fair) (n : ℕ) (t : Zone) :
    H.per n t = push (H.per (n+1)) t := by
  let u := chosen (s:=s) n t
  have last : arriving (n+2) s u = t := (available n s t).choose_spec
  change H.value (n+2) u = _
  rw [H.longer]
  calc
    _ = ∑ e, H.per (n+1) (arriving 1 (arriving (n+2) s u) e) := by
      refine Finset.sum_congr rfl ?_
      intro e _
      exact (H.from_end eq (n+1) (attach (n+2) s u e)).trans
        (congrArg (H.per (n+1)) (complete (n+2) s u e))
    _ = _ := by rw [next,last]

#print axioms partition
#print axioms actual_sum
#print axioms longer
#print axioms recurrence

end HistoryBook
end D0.Bias
