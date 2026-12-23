import Columns

/-! The one inspected block may be any maximum or any block at least
as large as the mean. Only the old comparison is neutralized.
The rest of the receiver can include all side information. -/
namespace D0.Independent
open TailTransfer Filter Topology Finset D0.GRFinish
noncomputable section
open scoped Classical

namespace TailTransfer.Offer
variable {X Y : Type} (a : Offer X Y)

theorem full_bound (x : X) : a.amount x ≤ 1 := by
  apply le_trans _ (a.law.unit x).le
  apply sum_le_sum
  intro u _
  split
  · exact le_rfl
  exact a.law.pos _ _

theorem asleep (x : X) (h : ∀ u, a.radius ≤ a.score x u) : a.amount x = 0 := by
  refine sum_eq_zero fun u _ => if_neg ?_
  exact fun e => (not_lt.mpr (h u)) e.2

end TailTransfer.Offer

namespace Registers
variable {F : Family} {d : Ledger F} {r : Registers d} {t : F.Tape}
  {S : ℕ → Type} {a : Series S} {m : ℕ → ℕ}
  (c : ∀ k, (r.a t k).Columns (m k))
  (i : ∀ k, (d.p t k).I)

def largest := ∀ᶠ k in atTop, ∀ y, (c k).score y ≤ (c k).score (i k)
def paired (a : Series S) := ∀ᶠ k in atTop, (a k).radius = 1 ∧
  ∀ x u, (c k).score (i k) ≤ (a k).score x u

theorem fair (h : largest c i) :
    ∀ᶠ k in atTop, 96 * (m k:ℝ) * r.charge t k ≤ (c k).score (i k) := by
  refine h.mono fun k p => ?_
  obtain ⟨j,_,g⟩ := (c k).pick
  exact g.trans (p j)

theorem bound (h : largest c i) (p : paired c i a) :
    ∀ᶠ k in atTop, ∀ x, 0 < (a k).amount x → 96 * (m k:ℝ) * r.charge t k < 1 := by
  refine ((fair c i h).and p).mono fun k b x pos => ?_
  by_contra! bad
  exact pos.ne' ((a k).asleep x fun u =>
    (b.2.1.le.trans bad).trans (b.1.trans (b.2.2 x u)))

theorem single (h : largest c i) (p : paired c i a) (many : Tendsto m atTop atTop) :
    Budget a (r.charge t) := by
  refine ⟨r.positive_charge t,fun z hz => ?_⟩
  have large := ((tendsto_natCast_atTop_atTop (R := ℝ)).comp many).atTop_mul_const hz
  obtain ⟨n,s⟩ := eventually_atTop.mp ((bound c i h p).and (large.eventually (eventually_ge_atTop 1)))
  let e (k : ℕ) : ℝ := if k < n then 1 else 0
  have fin : Summable e := summable_of_ne_finset_zero (s := range n)
    (fun k hk => if_neg (by simpa using hk))
  refine ⟨e,fin,fun k => by unfold e; split <;> norm_num,fun k big x => ?_⟩
  unfold e
  split
  · exact (a k).full_bound _
  next late =>
    obtain ⟨q, u⟩ := s k (not_lt.mp late)
    by_contra! pos
    change (1:ℝ) ≤ (m k:ℝ)*z at u
    nlinarith only [u, q x pos, mul_le_mul_of_nonneg_left big (Nat.cast_nonneg (α := ℝ) (m k))]

variable [∀ k, Fintype (S k)]

def from_column (h : largest c i) (p : paired c i a) (many : Tendsto m atTop atTop)
    {f : Table S} (live : needed a f) : Hearing r t :=
  ⟨S,a,f,single c i h p many,live⟩

theorem column_force (h : largest c i) (p : paired c i a) (many : Tendsto m atTop atTop)
    {f : Table S} (live : essential a f) : F.stationary t :=
  r.force t ((from_column c i h p many (needed_of_essential live)).repeatable (Or.inl live))

end Registers
end
end D0.Independent
