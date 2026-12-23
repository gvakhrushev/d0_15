import Reversible

/-! For simultaneous changes on distinct slots the whole table only
needs two settings, even when there are many blinded positions. -/
namespace D0.Independent
open scoped BigOperators Classical
noncomputable section

structure Two where
  W : Type
  a : Batch W
  second : a.S
  apart : ∀ r, ¬ a.clear r → ∀ x, a.run r a.initial x ≠ a.run r second x

namespace Two
variable (A B : Two)

def command (s : Bool) := if s then A.second else A.a.initial

def both : Batch A.W where
  R := A.a.R
  S := Bool
  initial := false
  prob := A.a.prob
  pos := A.a.pos
  unit := A.a.unit
  run r s := A.a.run r (A.command s)
  clear := A.a.clear
  fixed r h _ _ x := A.a.fixed r h _ _ x
  moves r k s x := by
    cases s
    · exact ⟨true,A.apart r k x⟩
    exact ⟨false,(A.apart r k x).symm⟩

theorem full : A.both.chance = A.a.chance := rfl

def parallel : Batch (A.W × B.W) where
  R := A.a.R × B.a.R
  S := Bool
  initial := false
  prob r := A.a.prob r.1 * B.a.prob r.2
  pos _ := mul_nonneg (A.a.pos _) (B.a.pos _)
  unit := by
    rw [Fintype.sum_prod_type]
    simp_rw [← Finset.mul_sum,B.a.unit,mul_one,A.a.unit]
  run r s := Equiv.prodCongr (A.both.run r.1 s) (B.both.run r.2 s)
  clear r := A.a.clear r.1 ∧ B.a.clear r.2
  fixed r h s t x := Prod.ext (A.both.fixed _ h.1 s t x.1) (B.both.fixed _ h.2 s t x.2)
  moves r k s x := by
    refine ⟨!s,fun e => ?_⟩
    have p := congrArg Prod.fst e
    have q := congrArg Prod.snd e
    apply k
    constructor
    · by_contra h
      cases s
      · exact A.apart r.1 h x.1 p
      exact A.apart r.1 h x.1 p.symm
    by_contra h
    cases s
    · exact B.apart r.2 h x.2 q
    exact B.apart r.2 h x.2 q.symm

def combine : Two where
  W := A.W × B.W
  a := A.parallel B
  second := true
  apart r h x e := h ⟨by
      by_contra k
      exact A.apart r.1 k x.1 (congrArg Prod.fst e),by
      by_contra k
      exact B.apart r.2 k x.2 (congrArg Prod.snd e)⟩

theorem multiply : (A.combine B).a.chance = A.a.chance*B.a.chance := by
  change (∑ r : A.a.R × B.a.R, if (A.parallel B).clear r then (A.parallel B).prob r
      else 0) = A.a.chance * B.a.chance
  rw [Fintype.sum_prod_type]
  unfold Batch.chance
  rw [Finset.sum_mul]
  refine Finset.sum_congr rfl fun a _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun b _ => ?_
  by_cases h : A.a.clear a <;> by_cases k : B.a.clear b <;> simp [parallel,h,k]

end Two

namespace Layout
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x}
  (b : Layout v) (p : v.Plan)

def simultaneous (Y : Type) : Two where
  W := b.Result × Y
  a := b.test p Y
  second := fun _ => true
  apart r h w e := by
    change ¬ b.free p r at h
    unfold free at h
    push Not at h
    obtain ⟨u,bad⟩ := h
    let i := b.slot u (r u)
    have d : i.2 ∈ (p i.1).blind := (Finset.mem_filter.mp bad).2
    exact (p i.1).changed i.2 d false (w.1 u) (congrFun (congrArg Prod.fst e) u)

theorem winning (Y : Type) : (b.simultaneous p Y).both.chance = b.available p :=
  (b.odds p Y)

end Layout
end
end D0.Independent
