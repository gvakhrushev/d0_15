import PathCharge

/-! Prefixes are analyst's names. No register storing a copy of the
entire past is postulated. Only the raw completed law, not an instrument
normalization at each intermediate site, enters the estimate. -/
namespace D0.Independent.Paths
open Finset
noncomputable section
open scoped Classical

variable {H V E B : Type} [Fintype H]

structure History (p : Flow H) (V E B : Type) where
  length : ℕ
  atStep : ℕ → Paid p V E B
  openAt : ∀ v w, (atStep 0).past v = (atStep 0).past w ↔ (atStep 0).input v = (atStep 0).input w
  next : ∀ i < length, (atStep (i+1)).input = (atStep i).output
  extend : ∀ i < length, ∀ v w, (atStep (i+1)).past v = (atStep (i+1)).past w ↔
    (atStep i).pair v = (atStep i).pair w
  complete : Function.Injective (atStep length).past
  launch : V → ℝ
  positive : ∀ w, 0 < launch ((atStep 0).input w)
  bound : ∑ i ∈ names (atStep 0).input, launch i ≤ 1

namespace History
variable {p : Flow H} (h : History p V E B)

def initial (w : H) := h.launch ((h.atStep 0).input w)
def raw (w : H) := h.initial w * ∏ i ∈ range h.length, (h.atStep i).power w
def issued (z : ℝ) := ∀ w, z * p.p w ≤ h.raw w

theorem pos (w : H) : 0 < h.raw w :=
  mul_pos (h.positive w) (prod_pos fun i _ => (h.atStep i).pos w)

theorem start : p.m (h.atStep 0).past = p.m (h.atStep 0).input := by
  funext w
  exact le_antisymm (p.order _ _ w (fun u => (h.openAt u w).mp))
    (p.order _ _ w (fun u => (h.openAt u w).mpr))

theorem extendAt (i : ℕ) (hi : i < h.length) :
    p.m (h.atStep (i+1)).past = p.m (h.atStep i).pair := by
  funext w
  exact le_antisymm (p.order _ _ w (fun u => (h.extend i hi u w).mp))
    (p.order _ _ w (fun u => (h.extend i hi u w).mpr))

theorem full : p.m (h.atStep h.length).past = p.p :=
  funext (p.exact _ h.complete)

theorem expand :
    p.log h.raw = p.log h.initial + ∑ i ∈ range h.length, p.log (h.atStep i).power := by
  unfold raw
  rw [p.add (f := h.initial) (g := fun w => ∏ i ∈ range h.length, (h.atStep i).power w)
    h.positive (fun w => prod_pos fun i _ => (h.atStep i).pos w)]
  apply congrArg (p.log h.initial + ·)
  unfold Flow.log
  rw [sum_comm]
  refine sum_congr rfl fun w _ => ?_
  rw [Real.log_prod (fun i _ => ((h.atStep i).pos w).ne'),mul_sum]

def origin := p.log (p.m (h.atStep 0).input) - p.log h.initial
def deficit := p.log p.p - p.log h.raw

theorem first : 0 ≤ h.origin := by
  have q := p.nonpos (p.budget _ _ h.positive h.bound)
  rw [p.subtract h.positive (p.pos _)] at q
  exact sub_nonneg.mpr (sub_nonpos.mp q)

theorem total : h.deficit = h.origin + ∑ i ∈ range h.length, (h.atStep i).loss := by
  have eq : ∑ i ∈ range h.length, (h.atStep i).loss =
      ∑ i ∈ range h.length,
        (p.log (p.m (h.atStep (i+1)).past) - p.log (p.m (h.atStep i).past) -
          p.log (h.atStep i).power) := by
    refine sum_congr rfl fun i hi => ?_
    rw [h.extendAt i (mem_range.mp hi)]
    rfl
  rw [eq,sum_sub_distrib,sum_range_sub (fun i => p.log (p.m (h.atStep i).past)),
    h.start,h.full,origin,deficit,h.expand]
  ring

theorem nonneg : 0 ≤ h.deficit := by
  rw [h.total]
  exact add_nonneg h.first (sum_nonneg fun i _ => (h.atStep i).nonneg)

theorem floor {z : ℝ} (pos : 0 < z) (obs : h.issued z) :
    h.deficit ≤ -Real.log z := by
  have b : p.log (fun w => z * p.p w) ≤ p.log h.raw :=
    sum_le_sum (fun w _ => mul_le_mul_of_nonneg_left
      (Real.log_le_log (mul_pos pos (p.live w)) (obs w)) (p.live w).le)
  rw [p.add (fun _ => pos) p.live] at b
  have eq : p.log (fun _ => z) = Real.log z := by
    rw [Flow.log,← sum_mul,p.total,one_mul]
  rw [eq] at b
  unfold deficit
  linarith only [b]

theorem back {z : ℝ} (pos : 0 < z) (obs : h.issued z) :
    ∑ i ∈ range h.length, (h.atStep i).back ≤ -Real.log z := by
  apply le_trans _ (h.floor pos obs)
  rw [h.total]
  exact le_add_of_nonneg_of_le h.first (sum_le_sum fun i _ => (h.atStep i).lower)

theorem closed (obs : h.issued 1) (i : ℕ) (hi : i < h.length) :
    (h.atStep i).Calibrated := by
  have e := h.floor one_pos obs
  rw [Real.log_one,neg_zero,h.total] at e
  exact (h.atStep i).minimal
    ((single_le_sum (f := fun i => (h.atStep i).loss)
      (fun k _ => (h.atStep k).nonneg) (mem_range.mpr hi)).trans
        (by linarith only [e,h.first]))

/-- Every actual receipt recovers its own prefix, even if no such
decoding property was imposed at any intermediate site. -/
theorem remembers (obs : h.issued 1) (i : ℕ) (hi : i ≤ h.length)
    {v w : H} (eq : (h.atStep i).input v = (h.atStep i).input w) :
    (h.atStep i).past v = (h.atStep i).past w := by
  induction i with
  | zero => exact (h.openAt _ _).mpr eq
  | succ i ih =>
    have b : i < h.length := hi
    rw [h.next i b] at eq
    obtain ⟨a,c⟩ := (h.atStep i).determined (h.closed obs i b) eq
    exact (h.extend i b _ _).mpr (Prod.ext (ih (by omega) c) a)

theorem single (obs : h.issued 1) : Function.Injective (h.atStep h.length).input :=
  fun _ _ e => h.complete (h.remembers obs _ le_rfl e)

end History
end
end D0.Independent.Paths
