import Mathlib.Data.List.Nodup
import Mathlib.Tactic

/-!
# D0-TOTAL-EXTENSION-PRIMITIVES-INDEPENDENCE-OWNER-001 — the original eleven codes

Here `derives` and `forcedByCore` are input lists. Their emptiness is definitional.
A distinct code does not exclude a mathematical map between two entries.
The larger catalogue and its declared edges are checked in Python.
-/

namespace D0.Verification.TotalExtensionPrimitiveMinimality

/-- `(id, type-code, lane-family)` for the eleven minimal extension primitives:
1 scene-history-refinement-rule, 2 comparison-map-Ξ_n, 3 Dirac-scale-selection, 4 physical-magnitude-map,
5 physical-redshift-observable, 6 forced-smoothing-window, 7 lepton-branch-fixing-operator,
8 Perron-φ³-carrier, 9 noncommuting-triple, 10 finite-spectral-triple-rep, 11 baryon-physical-label-transfer. -/
def primSig : List (ℕ × ℕ × ℕ) :=
  [ (1, 1, 1),   -- scene-history-refinement-rule   : refinement-rule,        lane A
    (2, 2, 1),   -- comparison-map Ξ_n              : intertwiner,            lane A
    (3, 3, 1),   -- Dirac-scale-selection           : scale-cocycle,          lane A
    (4, 4, 2),   -- physical-magnitude-map          : magnitude-map,          lane B
    (5, 5, 2),   -- physical-redshift-observable     : coordinate-observable,  lane B
    (6, 6, 3),   -- forced-smoothing-window          : smoothing-functional,   lane C
    (7, 7, 4),   -- lepton-branch-fixing-operator    : branch-selector,        lane D
    (8, 8, 5),   -- Perron-φ³-carrier                : spectral-carrier,       lane E
    (9, 9, 7),   -- noncommuting-triple              : noncommuting-triple,    lane G
    (10, 10, 7), -- finite-spectral-triple-rep       : representation-module,  lane G
    (11, 11, 7)] -- baryon-physical-label-transfer   : label-transfer,         lane G

/-- Exactly eleven primitives. -/
theorem prim_count : primSig.length = 11 := by decide

/-- The eleven signatures are pairwise distinct. -/
theorem prim_signatures_distinct : primSig.Nodup := by decide

/-- The original relation has no recorded edges. -/
def derives : List (ℕ × ℕ) := []

theorem no_primitive_derives_another : ∀ p, p ∉ derives := by
  simp [derives]

/-- The input list of forced entries is empty. -/
def forcedByCore : List ℕ := []

theorem none_forced_by_core : forcedByCore = [] := rfl

/-- Counts of the three families with multiple entries. -/
theorem in_family_distinct :
    (primSig.filter (·.2.2 = 1)).length = 3 ∧
    (primSig.filter (·.2.2 = 2)).length = 2 ∧
    (primSig.filter (·.2.2 = 7)).length = 3 := by decide

/-- Length, distinct signatures and the two declared empty lists. -/
theorem total_extension_primitive_independence :
    primSig.length = 11 ∧ primSig.Nodup ∧ derives = [] ∧ forcedByCore = [] :=
  ⟨prim_count, prim_signatures_distinct, rfl, rfl⟩

end D0.Verification.TotalExtensionPrimitiveMinimality
