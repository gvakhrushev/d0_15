import D0.Representation.OrderMemoryReadout
import D0.Representation.TypedRepresentationFunctor
import D0.Extensions.RepresentationReadoutExtension

/-!
# The three terminal sectors and their grading counts

Take the trace of each Fourier projector against the eight squared
translations, with multiplicities retained. This gives one sign per
sector. Reading a negative sign as the negative grading is an extra
convention. These calculations do not classify representation functors.
-/

namespace D0.Representation.TypedRepresentationFunctorClassification

open D0.Claims (Q8)
open D0.Representation.OrderMemoryReadout
open D0.UnifiedFiniteCore.Q8Terminal

abbrev ncCount := D0.Extensions.RepresentationReadoutExtension.ncCount
theorem nc_30 : ncCount 3 0 = 12 := D0.Extensions.RepresentationReadoutExtension.nc_signature_30
theorem nc_21 : ncCount 2 1 = 8 := D0.Extensions.RepresentationReadoutExtension.nc_signature_21
theorem two_signature_classes : ncCount 3 0 ≠ ncCount 2 1 := by rw [nc_30, nc_21]; decide

/-- The projectors list positive units first. The group table uses adjacent pairs. -/
def sectorIndex : Fin 8 → Fin 8 := ![0, 4, 1, 5, 2, 6, 3, 7]

theorem orders_match :
    Function.LeftInverse sectorIndex terminalOrder ∧
    Function.LeftInverse terminalOrder sectorIndex := by
  constructor <;> unfold Function.LeftInverse <;> decide

def sectorTrace (P : M8) (g : Fin 8) : ℚ :=
  ∑ x, P (sectorIndex x) (sectorIndex (Q8.mul g x))

theorem sectorTrace_eq (P : M8) (g : Fin 8) :
    sectorTrace P g = Matrix.trace (P.submatrix sectorIndex sectorIndex * regular g) := by
  simp [sectorTrace, Matrix.trace, Matrix.diag_apply, Matrix.mul_apply, regular]

def squareMean (P : M8) : ℚ := (∑ g, sectorTrace P (Q8.mul g g)) / 8

theorem mean_formula (P : M8) :
    squareMean P = (2 * sectorTrace P 0 + 6 * sectorTrace P 1) / 8 := by
  have sq : ∀ g, Q8.mul g g = ![0,0,1,1,1,1,1,1] g := by decide
  simp [squareMean, sq, Fin.sum_univ_succ]
  ring

theorem terminal_means :
    [squareMean E0, squareMean E4, squareMean E3] = [1, -2, 3] := by
  have h : sectorTrace E0 0 = 1 ∧ sectorTrace E0 1 = 1 ∧
           sectorTrace E4 0 = 4 ∧ sectorTrace E4 1 = -4 ∧
           sectorTrace E3 0 = 3 ∧ sectorTrace E3 1 = 3 := by
    simp only [sectorTrace, Fin.sum_univ_succ]
    decide +kernel
  obtain ⟨a,b,c,d,e,f⟩ := h
  norm_num [mean_formula,a,b,c,d,e,f]

def counts (xs : List ℚ) : ℕ × ℕ :=
  ((xs.filter (0 < ·)).length, (xs.filter (· < 0)).length)

def q8FSsignature := counts [squareMean E0, squareMean E4, squareMean E3]

theorem q8FS_is_2_1 : q8FSsignature = (2, 1) := by
  rw [q8FSsignature, terminal_means]
  decide

end D0.Representation.TypedRepresentationFunctorClassification
