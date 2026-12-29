import D0.GRClosure.CompactCurvedFamily
import D0.GRClosure.RealizationPrototype
import D0.GRClosure.M1RealizationBoundary
import D0.Condensed.TorusSpectralPropinquity

/- Independent checks of the refactor snapshot 3f81a30f9.
   This file lives outside the project. No replacement definitions for the objects under test. -/
namespace D0Audit
open Filter Topology D0.GRClosure D0.Condensed

-- Every single question already asks the admission predicate.
theorem all_questions_are_admission (t : CurvedTape42) (n : ℕ)
    (i : Fin 74) (sign : Bool) :
    curved4DFamily.question t n 0 i sign ↔ curved4DFamily.issued t := Iff.rfl

theorem varying_questions_are_admission (t : VaryingCurvedTape42) (n : ℕ)
    (i : Fin 74) (sign : Bool) :
    compactCurved4DFamily.question t n 0 i sign ↔ compactCurved4DFamily.issued t := Iff.rfl

-- No price, right inverse, admission proof or variation is needed here.
theorem issued_iff_zero_given_limit (t : CurvedTape42) (x : CurvedField42)
    (h : curved4DFamily.tends t x) :
    curved4DFamily.issued t ↔ curved4DFamily.solves x := by
  change Tendsto t.seq atTop (𝓝 x.1) ∧ t.curv = x.2 at h
  change Tendsto t.seq atTop (𝓝 0) ↔ ∀ i, x.1 i = 0
  constructor
  · intro e i
    exact congrFun (tendsto_nhds_unique h.1 e) i
  · intro e
    have hzero : x.1 = 0 := funext e
    exact hzero ▸ h.1

theorem compact_issued_iff_zero_given_limit (t : VaryingCurvedTape42) (x : CurvedField42)
    (h : compactCurved4DFamily.tends t x) :
    compactCurved4DFamily.issued t ↔ compactCurved4DFamily.solves x := by
  exact issued_iff_zero_given_limit ⟨t.seq, t.curv⟩ x h

-- The curvature label alone can change while the complete Stage stays identical.
theorem invisible_curvature (s : ℕ → Fin 42 → ℝ) (n : ℕ) :
    curved4DStage ⟨s, 0⟩ n = curved4DStage ⟨s, 1⟩ n ∧
    ¬ curved4DFamily.curved ((0 : Fin 42 → ℝ), 0) ∧
    curved4DFamily.curved ((0 : Fin 42 → ℝ), 1) :=
  ⟨rfl, fun h => h rfl, one_ne_zero⟩

theorem compact_invisible_curvature (s : ℕ → Fin 42 → ℝ)
    (p : ℕ → BrinkmannChart) (n : ℕ) :
    compactCurved4DStage ⟨s, p, 0⟩ n = compactCurved4DStage ⟨s, p, 1⟩ n := rfl

theorem same_reader : finiteDissipativeM1.v1 = finiteDissipativeM1.v2 := rfl

-- An allowed upper bound is not a seminorm. In particular the converse of the
-- implication named lip_zero_iff_const fails for the supplied structure.
def zeroWithSlack : TorusLipFn where
  toFun := fun _ => 0
  lipConst := 1
  lip_nonneg := zero_le_one
  lip_bound := by intro x y; simp [dist_nonneg]
  supBound := 0
  sup_nonneg := le_rfl
  sup_le := by intro x; simp

theorem constant_with_nonzero_bound :
    (∀ x y : Fin 4 → ℝ, zeroWithSlack.toFun (torus4Point x) =
        zeroWithSlack.toFun (torus4Point y)) ∧ zeroWithSlack.lipConst ≠ 0 :=
  ⟨fun _ _ => rfl, one_ne_zero⟩
#print axioms issued_iff_zero_given_limit
#print axioms compact_issued_iff_zero_given_limit
#print axioms invisible_curvature
#print axioms constant_with_nonzero_bound
end D0Audit
