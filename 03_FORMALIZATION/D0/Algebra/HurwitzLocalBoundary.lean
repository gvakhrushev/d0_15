import D0.Algebra.D0InternalDimensionSelector

/-!
# The scope of the dimension theorem

A local witness is an actual level of the integer tower with its multiplication
and regularity theorem. The universal statement below quantifies over all
unital bilinear multiplications on real Euclidean spaces and is external.
-/

namespace D0.Algebra

open Doubling

abbrev d0AdmissibleInternalDimension := D0AdmissibleDimension

theorem dim_one_admissible : d0AdmissibleInternalDimension 1 :=
  (d0_admissible_dimension_iff 1).mpr (by decide)

theorem dim_two_admissible : d0AdmissibleInternalDimension 2 :=
  (d0_admissible_dimension_iff 2).mpr (by decide)

theorem dim_four_admissible : d0AdmissibleInternalDimension 4 :=
  (d0_admissible_dimension_iff 4).mpr (by decide)

theorem dim_eight_admissible : d0AdmissibleInternalDimension 8 :=
  (d0_admissible_dimension_iff 8).mpr (by decide)

def LocalFiniteHurwitzWitness (n : ℕ) :=
  {k : ℕ // (level k).rank = n ∧ Regular (level k)}

theorem local_witness_iff (n : ℕ) :
    Nonempty (LocalFiniteHurwitzWitness n) ↔ D0AdmissibleDimension n := by
  constructor
  · rintro ⟨k, hk, h⟩
    exact ⟨⟨k, (regular_iff k).mp h⟩, hk⟩
  · rintro ⟨⟨k, c⟩, hk⟩
    exact ⟨⟨k, hk, regular_of_composes c⟩⟩

theorem dim_one_has_local_finite_witness : Nonempty (LocalFiniteHurwitzWitness 1) :=
  (local_witness_iff 1).mpr dim_one_admissible

theorem dim_two_has_local_finite_witness : Nonempty (LocalFiniteHurwitzWitness 2) :=
  (local_witness_iff 2).mpr dim_two_admissible

theorem dim_four_has_local_finite_witness : Nonempty (LocalFiniteHurwitzWitness 4) :=
  (local_witness_iff 4).mpr dim_four_admissible

theorem dim_eight_has_local_finite_witness : Nonempty (LocalFiniteHurwitzWitness 8) :=
  (local_witness_iff 8).mpr dim_eight_admissible

theorem hurwitz_local_boundary_split (n : ℕ) :
    Nonempty (LocalFiniteHurwitzWitness n) ↔ n ∈ ({1, 2, 4, 8} : Finset ℕ) :=
  (local_witness_iff n).trans (d0_admissible_internal_dimension_iff n)

/-- External scope. Every product must be bilinear, unital and compose
the Euclidean square. The zero-dimensional space is excluded. -/
def GlobalHurwitzDivisionDimension (n : ℕ) : Prop :=
  0 < n ∧ ∃ (B : (Fin n → ℝ) →ₗ[ℝ] (Fin n → ℝ) →ₗ[ℝ] (Fin n → ℝ)) (e : Fin n → ℝ),
    (∀ x, B e x = x ∧ B x e = x) ∧
    ∀ x y, (∑ i, (B x y i) ^ 2) = (∑ i, x i ^ 2) * (∑ i, y i ^ 2)

def globalHurwitzLagrangeClassificationStatement : Prop :=
  ∀ n, GlobalHurwitzDivisionDimension n → D0AdmissibleDimension n

/-- Reformulating the external classification proves neither side. -/
theorem remaining_hurwitz_open_is_single_precise_statement :
    globalHurwitzLagrangeClassificationStatement ↔
      ∀ n, GlobalHurwitzDivisionDimension n → n ∈ ({1, 2, 4, 8} : Finset ℕ) := by
  simp only [globalHurwitzLagrangeClassificationStatement, d0_admissible_internal_dimension_iff]

end D0.Algebra
