import Mathlib.Tactic
import Mathlib.GroupTheory.Perm.Basic
import Mathlib.GroupTheory.SpecificGroups.Quaternion

/-!
# D0-CASCADE-FLOOR-ORDER-MEMORY-001 — a pair sensitive to order

`OrderEncoded` asks for two elements with distinct forward and reverse
products. It supplies no decoder for arbitrary words. The additive
two-counter example is treated directly in `CascadeFloorOneLoop`.
-/

namespace D0.Foundation

/-- **The obligation.** A carrier encodes operation order when some pair of operations composes
differently in the two orders — otherwise the record of `a then b` is literally the record of
`b then a`, and the order left no trace. -/
def OrderEncoded (G : Type*) [Mul G] : Prop := ∃ a b : G, a * b ≠ b * a

/-- **The floor fails, for every abelian carrier.** Stated at full generality, so the failure is a
property of commutativity itself and not an accident of `ℤ × ℤ`. -/
theorem abelian_not_orderEncoded (G : Type*) [CommMonoid G] : ¬ OrderEncoded G := by
  rintro ⟨a, b, hab⟩
  exact hab (mul_comm a b)

/-- **`insufficient` — the two-loop torus carrier cannot encode order.** `π₁(T²) = ℤ × ℤ` is
abelian, so "write then read" and "read then write" land in the same class. -/
theorem torus_insufficient : ¬ OrderEncoded (Multiplicative (ℤ × ℤ)) :=
  abelian_not_orderEncoded _

/-- Two permutations of `Fin 3` that do not commute: the transpositions `(0 1)` and `(1 2)`. -/
def s01 : Equiv.Perm (Fin 3) := Equiv.swap 0 1
def s12 : Equiv.Perm (Fin 3) := Equiv.swap 1 2

/-- **`control` — the obligation is satisfiable, so the insufficiency is not vacuous.** In the
symmetric group on three letters the two transpositions compose differently in the two orders, so
order *is* recoverable from the record there. -/
theorem control_orderEncoded : OrderEncoded (Equiv.Perm (Fin 3)) := by
  refine ⟨s01, s12, ?_⟩
  unfold s01 s12
  decide

/-- **`control` (second witness, the corpus's own role algebra).** `Q₈` also encodes order —
`i * j ≠ j * i` — so the minimal non-commutative repair is realized by the object BOOK_01 already
forces as the role group, not by an arbitrary group. -/
theorem control_quaternion_orderEncoded : OrderEncoded (QuaternionGroup 2) := by
  refine ⟨QuaternionGroup.a 1, QuaternionGroup.xa 0, ?_⟩
  decide

/-- **`minimal` — commutativity alone decides the floor.** Any repair of the torus floor must be
non-commutative: a commutative carrier fails the obligation whatever else is added to it, so the
minimal admissible fix is exactly an injection of non-commutativity. -/
theorem repair_must_be_noncommutative (G : Type*) [CommMonoid G] :
    ¬ OrderEncoded G := abelian_not_orderEncoded G

/-- **D0-CASCADE-FLOOR-ORDER-MEMORY-001.** The torus floor of the cascade, complete: the obligation
fails on every abelian carrier and in particular on `π₁(T²) = ℤ × ℤ`; it is satisfiable, witnessed
twice (`S₃` and `Q₈`), so the failure is a real obstruction and not a vacuous demand; and any repair
must be non-commutative. This is the first floor of `D0-CASCADE-INSUFFICIENCY-CHAIN-001` carried in
the shape the chain claim fixes. -/
theorem cascade_floor_order_memory :
    (¬ OrderEncoded (Multiplicative (ℤ × ℤ))) ∧
    OrderEncoded (Equiv.Perm (Fin 3)) ∧
    OrderEncoded (QuaternionGroup 2) ∧
    (∀ G : Type, ∀ _ : CommMonoid G, ¬ OrderEncoded G) :=
  ⟨torus_insufficient, control_orderEncoded, control_quaternion_orderEncoded,
   fun G _ => abelian_not_orderEncoded G⟩

end D0.Foundation
