import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Fintype.Card
import D0.Core.FiniteTypes
import D0.Core.DyadABCD
import D0.Geometry.ArchiveCARFockCarrier

namespace D0.Geometry

open D0

/-!
# D0.Geometry.ArchiveCubicalCochainCarrier

Owner: `D0-ARCHIVE-CUBICAL-COCHAIN-CARRIER-001`.

Finite label layer for the four-role cubical carrier. This module proves the
cardinality of the role-subset labels, their scalar Betti-count sum, and a
label-type equivalence with `ArchiveFockState`. It does not construct the
grid-indexed cochain complex, its phase-space `ℓ²` factor, or a cochain/Fock
isomorphism for that full carrier.
-/

/-- Cubical cell label: subset of active role directions S ⊆ Role. -/
abbrev CubicalCellType : Type := Role → Bool

/-- Form degree of a cell type: number of active directions |S|. -/
def cellDegree (S : CubicalCellType) : ℕ :=
  (Finset.filter (fun r : Role => S r = true) Finset.univ).card

/-- Betti numbers for the 4-dimensional cubical torus:
b_0 = 1, b_1 = 4, b_2 = 6, b_3 = 4, b_4 = 1. -/
def betti0 : ℕ := 1
def betti1 : ℕ := 4
def betti2 : ℕ := 6
def betti3 : ℕ := 4
def betti4 : ℕ := 1

/-- Total sum of Betti numbers on the 4-torus: 1 + 4 + 6 + 4 + 1 = 16. -/
theorem total_betti_sum : betti0 + betti1 + betti2 + betti3 + betti4 = 16 := rfl

/-- The finite role-subset label type has 16 elements. This is the fiber-label
count; it is not the dimension of the full grid-indexed cochain space. -/
theorem card_cubical_cochain_carrier : Fintype.card CubicalCellType = 16 :=
  card_archive_fock_state

/-- The prescribed scalar Betti-count entries sum to 16. This arithmetic
identity does not construct a cochain complex or derive its homology. -/
theorem cubical_betti_sum_eq_sixteen :
    betti0 + betti1 + betti2 + betti3 + betti4 = 16 :=
  total_betti_sum

/-- Equivalence between the cubical cell types and the CAR Fock states:
CubicalCellType is definitionally equal to ArchiveFockState! -/
def cubicalCellToFockEquiv : CubicalCellType ≃ ArchiveFockState :=
  Equiv.refl _

/-- **D0-ARCHIVE-CUBICAL-COCHAIN-CARRIER-001 (Owner, finite label scope)**:
Collects the role-subset label count, scalar Betti-count identity, and role
count. The full grid-indexed cochain-carrier identification remains open. -/
theorem archive_cubical_cochain_carrier_owner :
    (Fintype.card CubicalCellType = 16) ∧
    (betti0 + betti1 + betti2 + betti3 + betti4 = 16) ∧
    (Fintype.card Role = 4) :=
  ⟨card_cubical_cochain_carrier, cubical_betti_sum_eq_sixteen, card_role⟩

end D0.Geometry
