import Collisions

/-!
A finite law on complete charged histories. Its marginals are computed
on this one sample, including all refused attempts. No kernel for the
transition out of a state and no ignorance of its past are assumed.
-/
namespace D0.Independent.Paths
open Finset D0GRExecution
noncomputable section
open scoped Classical

structure Flow (H : Type) [Fintype H] where
  p : H → ℝ
  live : ∀ w, 0 < p w
  total : ∑ w, p w = 1

variable {H V E : Type} [Fintype H]

def names (f : H → V) := univ.image f

theorem used (f : H → V) (w : H) : f w ∈ names f :=
  mem_image_of_mem f (mem_univ _)

namespace Flow
variable (p : Flow H)

def atName (f : H → V) (x : V) := ∑ w with f w = x, p.p w

def m (f : H → V) (w : H) := p.atName f (f w)

theorem charge (f : H → V) (w : H) : p.p w ≤ p.m f w :=
  single_le_sum (fun a _ => (p.live a).le) (mem_filter.mpr ⟨mem_univ _,rfl⟩)

theorem pos (f : H → V) (w : H) : 0 < p.m f w :=
  (p.live w).trans_le (p.charge f w)

theorem seen (f : H → V) (x : V) (h : x ∈ names f) : 0 < p.atName f x := by
  obtain ⟨w,_,rfl⟩ := mem_image.mp h
  exact p.pos f w

theorem order (f : H → V) (g : H → E) (w : H)
    (h : ∀ u, f u = f w → g u = g w) : p.m f w ≤ p.m g w := by
  apply sum_le_sum_of_subset_of_nonneg
  · intro u hu
    exact mem_filter.mpr ⟨mem_univ _,h u (mem_filter.mp hu).2⟩
  exact fun a _ _ => (p.live a).le

theorem recover (f : H → V) (g : H → E) (w : H)
    (h : ∀ u, f u = f w → g u = g w) (eq : p.m f w = p.m g w)
    (u : H) (hu : g u = g w) : f u = f w := by
  by_contra ne
  let s := univ.filter (fun a => f a = f w)
  have sub : insert u s ⊆ univ.filter (fun a => g a = g w) := by
    intro a ha
    apply mem_filter.mpr
    refine ⟨mem_univ _,?_⟩
    rcases mem_insert.mp ha with rfl|k
    · exact hu
    exact h a (mem_filter.mp k).2
  have e : ∑ a ∈ insert u s, p.p a ≤ p.m g w :=
    sum_le_sum_of_subset_of_nonneg sub (fun a _ _ => (p.live a).le)
  rw [sum_insert (show u ∉ s from fun i => ne (mem_filter.mp i).2),← eq] at e
  change p.p u + p.m f w ≤ p.m f w at e
  exact not_le_of_gt (p.live u) (by linarith only [e])

theorem exact (f : H → V) (h : Function.Injective f) (w : H) : p.m f w = p.p w := by
  simp [m,atName,h.eq_iff,sum_filter]

theorem weight (f : H → V) : ∑ x ∈ names f, p.atName f x = 1 :=
  (sum_fiberwise_of_maps_to (fun w _ => used f w) p.p).trans p.total

/-- Allocate the budget of a name over its occurrences on complete paths. -/
def spread (f : H → V) (r : V → ℝ) (w : H) := p.p w * r (f w) / p.m f w

theorem all (f : H → V) (r : V → ℝ) :
    ∑ w, p.spread f r w = ∑ x ∈ names f, r x := by
  rw [← sum_fiberwise_of_maps_to (fun w _ => used f w) (p.spread f r)]
  refine sum_congr rfl fun x hx => ?_
  have b : ∀ w ∈ univ.filter (fun a => f a = x), p.spread f r w =
      p.p w * r x / p.atName f x := fun w hw => by rw [spread,m,(mem_filter.mp hw).2]
  rw [sum_congr rfl b,← sum_div,← sum_mul]
  exact mul_div_cancel_left₀ (r x) (p.seen f x hx).ne'

/-- Sum the mass of all edges out of a name, without assuming every
cartesian combination of edges and past histories is occupied. -/
theorem coarse (f : H → E) (a : E → V) (v : V) :
    ∑ e ∈ names f with a e = v, p.atName f e = p.atName (a ∘ f) v := by
  rw [sum_filter]
  have h := sum_fiberwise_of_maps_to (s := univ) (fun w _ => used f w)
    (fun w => if a (f w) = v then p.p w else 0)
  conv_rhs => rw [atName,sum_filter]
  refine Eq.trans ?_ (Eq.trans h ?_)
  case refine_2 =>
    refine sum_congr rfl fun w _ => ?_
    by_cases d : a (f w) = v <;> simp [d]
  refine sum_congr rfl fun e _ => ?_
  calc
    _ = ∑ w with f w = e, if a e = v then p.p w else 0 := by
      by_cases h : a e = v <;> simp [atName,h]
    _ = _ := sum_congr rfl fun w hw => by simp only [(mem_filter.mp hw).2]

end Flow
end
end D0.Independent.Paths
