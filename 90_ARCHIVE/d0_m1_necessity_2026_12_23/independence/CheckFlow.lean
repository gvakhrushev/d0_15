import TowerFlow

/-! Check the mean length of the *same* address table on the
exchanged messages. Charging them on a reoptimized table would
make this test vacuous. No delayed mode has to be accessible. -/
namespace D0.Independent.Paths
open Finset
noncomputable section
variable {X I : Type} [Fintype X] [Fintype I]

namespace Flow
variable (p : Flow X)

def cross (q : X → ℝ) := p.log p.p - p.log q

theorem needs (q : X → ℝ) (live : ∀ x, 0 < q x) (sum : ∑ x, q x ≤ 1) :
    p.Fits (fun x => q x / p.p x) := by
  refine ⟨fun x => div_pos (live x) (p.live x),?_⟩
  have e (x : X) : p.p x * (q x / p.p x) = q x := by field_simp [(p.live x).ne']
  simp only [e]
  exact sum

theorem payable (q : X → ℝ) (live : ∀ x, 0 < q x) (sum : ∑ x, q x ≤ 1) :
    0 ≤ p.cross q := by
  have k := p.nonpos (p.needs _ live sum)
  rw [p.subtract live p.live] at k
  exact sub_nonneg.mpr (sub_nonpos.mp k)

theorem exactTest (q : X → ℝ) (live : ∀ x, 0 < q x) (sum : ∑ x, q x ≤ 1) :
    p.cross q = 0 ↔ q = p.p := by
  constructor
  · intro k
    funext x
    refine (div_eq_one_iff_eq (p.live x).ne').mp (p.one (p.needs _ live sum) ?_ _)
    rw [p.subtract live p.live]
    exact (sub_nonneg.mpr (sub_eq_zero.mp k).le)
  intro k
  rw [k,cross,sub_self]

end Flow

namespace Release
variable (r : Release I X) (p : I → Flow X)

def surcharge (m : I → ℝ) :=
  ∑ i, m i * (p i).cross ((p i).p ∘ r.swap i)

theorem swapCost (m : I → ℝ) (pos : ∀ i, 0 < m i)
    (actual : ∀ i x, (p i).p x = r.entry i x ^ 2) :
    r.surcharge p m ≤ 0 ↔ r.signal m = 0 := by
  have live (i : I) (x : X) : 0 < ((p i).p ∘ r.swap i) x := (p i).live _
  have cap (i : I) : ∑ x, ((p i).p ∘ r.swap i) x ≤ 1 :=
    (Equiv.sum_comp (r.swap i) (p i).p).trans_le (p i).total.le
  have low (i : I) : 0 ≤ m i * (p i).cross ((p i).p ∘ r.swap i) :=
    mul_nonneg (pos i).le ((p i).payable _ (live i) (cap i))
  have z : 0 ≤ r.surcharge p m := sum_nonneg (fun i _ => low i)
  have u : r.surcharge p m ≤ 0 ↔ r.surcharge p m = 0 := ⟨fun h => le_antisymm h z,Eq.le⟩
  rw [r.one m pos,u,surcharge,
    sum_eq_zero_iff_of_nonneg (fun i _ => low i)]
  constructor
  · intro h i
    have e := ((p i).exactTest _ (live i) (cap i)).mp
      ((mul_eq_zero.mp (h i (mem_univ _))).resolve_left (pos i).ne')
    funext x
    have w := congrFun e x
    simp only [Function.comp_apply,actual] at w
    exact (sq_eq_sq₀ (r.paid i _) (r.paid i _)).mp w
  intro h i _
  refine mul_eq_zero.mpr (.inr (((p i).exactTest _ (live i) (cap i)).mpr ?_))
  funext x
  simp only [Function.comp_apply,actual]
  exact congrArg (fun z : ℝ => z^2) (congrFun (h i) x)

end Release
end
end D0.Independent.Paths
