import Relay
import Sparse

/-!
One scheduled question for every issue, chosen from the very same full
price. Before the field and its table are known, specify the family of
permitted equal-weight preparations. An assignment rule must work for all.
-/
namespace D0.Independent
open D0.GRFinish Filter Topology
noncomputable section

namespace Relay
variable {x : ℕ → ℝ} (a : ∀ n, Pool (x n))

def survives (p : ∀ n, Order (a n).q) :=
  ∀ z : ∀ n, (a n).Group, test (fun n => (p n).gain (z n).val)

def possible := ∃ p, survives a p

theorem harsh (p : ∀ n, Order (a n).q) (h : survives a p) :
    Summable (fun n => (a n).floorLoss) := by
  choose z _ g using fun n => (a n).worst (p n)
  exact necessary (fun n => (a n).bounds.1) g ((old_question _).mp (h z))

theorem optimum (p : ∀ n, Order (a n).q) (h : ∀ n, (a n).sorted (p n))
    (s : Summable (fun n => (a n).floorLoss)) : survives a p := by
  intro z
  apply (old_question _).mpr
  apply enough (fun n => (a n).bounds.1) _ s
  intro n
  obtain ⟨k,b⟩ := (a n).sorted_optimal _ (h n) (z n)
  exact (sub_le_sub_left k _).trans_eq b.symm

theorem criterion : possible a ↔ Summable (fun n => (a n).floorLoss) := by
  constructor
  · rintro ⟨p,h⟩
    exact harsh a p h
  · intro s
    choose p h using fun n => (a n).load
    exact ⟨p,optimum a p h s⟩

end Relay

variable {F : Family} {d : Record F} {t : F.Tape}

namespace Track
variable (c : Track d t)

open scoped Classical

/-- A survey visits rows, not just points in a shared region. Each
nonempty subbox of each independent component is visited sufficiently
often. No interlevel relation between ranks or between copies is needed. -/
structure Survey where
  pick : Choice d t
  a : ∀ n, Pool ((d.stage t n).x (pick n))
  visits : ∀ k, ¬Summable (fun n =>
    if c.place n (pick n) ∈ c.box k then min (1:ℝ) ((a n).cutoff)⁻¹ else 0)

namespace Survey
variable {c : Track d t} (s : Survey c)

/-- A nonzero row forces a definite loss at every visit to some open
subbox, weighted only by the independently known comparison resolution. -/
theorem zero (ok : Relay.possible s.a) : ∀ z, c.value z = 0 := by
  intro z
  have cost := (Relay.criterion s.a).mp ok
  by_contra e
  let r := min 1 (|c.value z|/3)
  have pos : 0 < r := lt_min one_pos (by have := abs_pos.mpr e; positivity)
  have lo : r ≤ 1 := min_le_left _ _
  let U := {w | 2*r < |c.value w|}
  have op : IsOpen U := isOpen_lt continuous_const c.smooth.abs
  have here : z ∈ U := by
    have h : r ≤ |c.value z|/3 := min_le_right _ _
    change 2*r < |c.value z|
    linarith
  obtain ⟨k,_,sub⟩ := c.inside U op ⟨z,here⟩
  obtain ⟨j,hj⟩ := eventually_atTop.1 (c.tends.eventually (gt_mem_nhds pos))
  apply s.visits k
  apply (summable_nat_add_iff j).mp
  apply Summable.of_nonneg_of_le _ _ ((summable_nat_add_iff j).mpr (cost.div_const r))
  · intro n
    dsimp only
    split
    · exact le_min zero_le_one (inv_nonneg.mpr (s.a _).positive.le)
    exact le_rfl
  intro m
  let n := m+j
  change (if c.place n (s.pick n) ∈ c.box k then min (1:ℝ) ((s.a n).cutoff)⁻¹ else 0)
    ≤ (s.a n).floorLoss / r
  split
  next visit =>
    have v : 2*r < |c.value (c.place n (s.pick n))| := sub visit
    have near : c.err n < r := hj n (Nat.le_add_left _ _)
    have h : r ≤ |(d.stage t n).x (s.pick n)| := by
      linarith [c.tested_value n (s.pick n),mul_le_of_le_one_left
        (abs_nonneg ((d.stage t n).x (s.pick n))) (c.bounded n (s.pick n))]
    rw [le_div_iff₀ pos,Pool.floorLoss]
    apply le_min
    · exact (mul_le_of_le_one_left pos.le (min_le_left _ _)).trans lo
    rw [mul_comm,div_eq_mul_inv]
    exact mul_le_mul h (min_le_right _ _) (le_min zero_le_one
      (inv_nonneg.mpr (s.a n).positive.le)) (abs_nonneg _)
  exact div_nonneg (s.a n).bounds.1 pos.le

theorem stationary (ok : Relay.possible s.a) : F.stationary t := c.paid (s.zero ok)

theorem return_all (z : ∀ w, c.value w = 0)
    (budget : Summable fun n => c.err n/(s.a n).cutoff) : Relay.possible s.a := by
  apply (Relay.criterion s.a).mpr
  refine Summable.of_nonneg_of_le (fun n => (s.a n).bounds.1) (fun n => ?_) budget
  have b : |(d.stage t n).x (s.pick n)| ≤ c.err n := by
    simpa [z] using c.consistent n (s.pick n)
  exact (min_le_right _ _).trans (div_le_div_of_nonneg_right b (s.a n).positive.le)

end Survey
end Track
end
end D0.Independent
