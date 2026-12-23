import PairedFlow

/-! Permit amplitudes to add before a record is issued. The terminal
marginal multiplies the available squared amplitude, once per path. -/
namespace D0.Independent.Paths.History
open Finset
noncomputable section
open scoped Classical
variable {H V E B : Type} [Fintype H] {p : Flow H} (h : History p V E B)

def last := (h.atStep h.length).input
def ratio (w : H) := p.p w * p.p w / (p.m h.last w * h.raw w)
def allowed (z : ℝ) := ∀ w, z * p.p w * p.p w ≤ p.m h.last w * h.raw w

theorem positiveRatio (w : H) : 0 < h.ratio w :=
  div_pos (mul_pos (p.live w) (p.live w)) (mul_pos (p.pos _ _) (h.pos w))

def stored (i : ℕ) :=
  2*p.log (p.m (h.atStep i).past) - p.log (p.m (h.atStep i).input)

theorem account :
    p.log h.ratio = h.origin + ∑ i ∈ range h.length, (h.atStep i).dual := by
  have g : ∑ i ∈ range h.length, (h.atStep i).dual =
      ∑ i ∈ range h.length, (h.stored (i+1) - h.stored i - p.log (h.atStep i).power) := by
    refine sum_congr rfl fun i hi => ?_
    have u := mem_range.mp hi
    rw [stored,stored,h.next i u,h.extendAt i u]
    rfl
  rw [g,sum_sub_distrib,sum_range_sub h.stored,stored,stored,h.start,h.full,origin]
  unfold ratio
  have L (w) := mul_pos (p.live w) (p.live w)
  have R (w) := mul_pos (p.pos h.last w) (h.pos w)
  rw [p.subtract L R,p.add p.live p.live,p.add (p.pos h.last) h.pos,h.expand,last]
  ring

theorem admissible : 0 ≤ p.log h.ratio := by
  rw [h.account]
  exact add_nonneg h.first (sum_nonneg fun i _ => (h.atStep i).cost)

theorem enough (ok : h.allowed 1) (w : H) : h.ratio w ≤ 1 :=
  (div_le_one (mul_pos (p.pos _ _) (h.pos w))).mpr (by simpa using ok w)

/-- All the triangle inequalities needed in preparing an admissible
flow must be equalities. Arbitrary slack is impossible on a live name. -/
theorem saturated (ok : h.allowed 1) (w : H) :
    p.p w * p.p w = p.m h.last w * h.raw w :=
  (div_eq_one_iff_eq (mul_pos (p.pos _ _) (h.pos w)).ne').mp
    (p.one (p.small h.positiveRatio (h.enough ok)) h.admissible w)

theorem pair (ok : h.allowed 1) (i : ℕ) (hi : i < h.length) :
    (h.atStep i).Coupled := by
  have e := p.nonpos (p.small h.positiveRatio (h.enough ok))
  rw [h.account] at e
  apply (h.atStep i).coupled
  exact (single_le_sum (f := fun j => (h.atStep j).dual)
    (fun k _ => (h.atStep k).cost) (mem_range.mpr hi)).trans
      (by linarith only [e,h.first])

theorem fits (ok : h.issued 1) : h.allowed 1 := by
  intro w
  rw [one_mul]
  exact mul_le_mul (p.charge _ _) (by simpa using ok w) (p.live _).le (p.pos _ _).le

theorem separated (ok : h.allowed 1) (unique : Function.Injective h.last) : h.issued 1 := by
  intro w
  have s := ok w
  rw [p.exact _ unique w,mul_comm (p.p w) (h.raw w)] at s
  exact le_of_mul_le_mul_right s (p.live w)

theorem criterion (ok : h.allowed 1) : h.issued 1 ↔ Function.Injective h.last :=
  ⟨h.single,h.separated ok⟩

theorem initial_eq (ok : h.allowed 1) (w : H) :
    h.initial w = p.m (h.atStep 0).input w := by
  have e := p.nonpos (p.small h.positiveRatio (h.enough ok))
  rw [h.account] at e
  have a : 0 ≤ ∑ i ∈ range h.length, (h.atStep i).dual :=
    sum_nonneg (fun i _ => (h.atStep i).cost)
  apply (div_eq_one_iff_eq (p.pos (h.atStep 0).input w).ne').mp
  refine p.one (p.budget _ _ h.positive h.bound) ?_ w
  rw [p.subtract h.positive (p.pos _)]
  change 0 ≤ p.log h.initial - p.log (p.m (h.atStep 0).input)
  unfold origin at e
  linarith only [a,e]

end
end D0.Independent.Paths.History
