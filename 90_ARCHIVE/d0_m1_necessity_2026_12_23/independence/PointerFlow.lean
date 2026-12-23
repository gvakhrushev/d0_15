import Interfere
import Mathlib.Analysis.InnerProductSpace.Basic

/-!
The pointer need not identify the path exactly. Any two paths sharing a
final name and making different positive rays cannot both be present
in a complete experiment with the stated credits.
-/
namespace D0.Independent.Paths.History
open Finset
open scoped Classical RealInnerProductSpace
noncomputable section
variable {H V E B X : Type} [Fintype H] {p : Flow H}
  [NormedAddCommGroup X] [InnerProductSpace ℝ X] (h : History p V E B)

def result (a : H → X) (y : V) := ∑ w with h.last w = y, a w

structure Pointer (a : H → X) : Prop where
  pass : ∀ w, ‖a w‖^2 ≤ h.raw w
  measured : ∀ y ∈ names h.last, ‖h.result a y‖^2 = p.atName h.last y

theorem aligned {a : H → X} (d : h.Pointer a) (ok : h.allowed 1) (w : H) :
    a w = (p.p w / p.m h.last w) • h.result a (h.last w) := by
  let v := h.result a (h.last w)
  let S := univ.filter (fun i => h.last i = h.last w)
  have n : ‖v‖^2 = p.m h.last w := d.measured _ (used _ w)
  have bound (j : H) (e : j ∈ S) : ⟪a j,v⟫ ≤ p.p j := by
    have r : p.m h.last j = p.m h.last w := by rw [Flow.m,Flow.m,(mem_filter.mp e).2]
    have g := h.saturated ok j
    rw [r] at g
    apply (real_inner_le_norm _ _).trans
    apply le_of_sq_le_sq _ (p.live j).le
    rw [mul_pow,n,pow_two (p.p j),g,mul_comm]
    exact mul_le_mul_of_nonneg_left (d.pass j) (p.pos _ _).le
  have hit : ∑ i ∈ S, ⟪a i,v⟫ = ∑ i ∈ S, p.p i := by
    rw [← sum_inner]
    exact (real_inner_self_eq_norm_sq v).trans n
  have f := (sum_eq_sum_iff_of_le bound).mp hit w (mem_filter.mpr ⟨mem_univ _,rfl⟩)
  have z : ‖a w - (p.p w/p.m h.last w) • v‖^2 ≤ 0 := by
    rw [norm_sub_sq_real,real_inner_smul_right,f,norm_smul,Real.norm_eq_abs,
      mul_pow,sq_abs,n]
    have l := p.pos h.last w
    have a' := mul_le_mul_of_nonneg_left (d.pass w) l.le
    rw [← h.saturated ok w] at a'
    field_simp
    nlinarith only [a']
  exact sub_eq_zero.mp (norm_eq_zero.mp (sq_eq_zero_iff.mp (le_antisymm z (sq_nonneg _))))

def distinguishes (a : H → X) :=
  ∀ v w, h.last v = h.last w → ∀ r : ℝ, 0 < r → a v = r • a w → v = w

theorem readable {a : H → X} (d : h.Pointer a) (ok : h.allowed 1)
    (see : h.distinguishes a) : h.issued 1 := by
  apply h.separated ok
  intro v w e
  refine see v w e (p.p v/p.p w) (div_pos (p.live _) (p.live _)) ?_
  have r : p.m h.last v = p.m h.last w := by rw [Flow.m,Flow.m,e]
  rw [h.aligned d ok v,h.aligned d ok w,e,r,smul_smul]
  congr 1
  field_simp [(p.live w).ne']

end
end D0.Independent.Paths.History
