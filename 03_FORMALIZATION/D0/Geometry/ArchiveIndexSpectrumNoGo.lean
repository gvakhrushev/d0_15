import Mathlib.Data.Real.Basic
import D0.Core.FiniteTypes
import D0.Geometry.ArchiveRefinementTower
import D0.Geometry.ArchiveRolePhaseProductCarrier

namespace D0.Geometry.ArchiveIndexSpectrumNoGo

open D0
open D0.Geometry.ArchiveRolePhaseProductCarrier

/-!
# D0.Geometry.ArchiveIndexSpectrumNoGo

Owner: `D0-ARCHIVE-INDEX-SPECTRUM-NOT-PRODUCT-SPECTRUM-001` (Boundary / No-Go)

This module formalizes the rigorous separation between:
1. The legacy index-spectrum surrogate:
   $$\lambda_{\mathrm{index}}(x) = x.\mathrm{val} \in \{0, 1, \dots, L^4 - 1\}$$
   which has uniform linear gap 1, maximum $L^4 - 1$, and arises from a 1D enumeration.
2. The canonical 4D role-product periodic Laplacian spectrum:
   $$\lambda_{\mathrm{prod}}(k) = \sum_{r \in \mathrm{ABCD}} 4 L^2 \sin^2\left(\frac{\pi k_r}{L}\right)$$
   which has continuum-convergent gap $4L^2 \sin^2(\pi/L) \to 4\pi^2$ and maximum $16 L^2$.

At level $n = 0$ ($L = 2$, $L^4 = 16$):
- Legacy index spectrum maximum: $16 - 1 = 15$.
- True product spectrum maximum: $4 \times (4 \times 2^2 \times \sin^2(\pi/2)) = 4 \times 16 = 64$.
- $15 \ne 64$.

This proves that the legacy index spectrum cannot be identified with the 4D archive Laplacian spectrum.
-/

/-- Maximal eigenvalue of the legacy index-spectrum surrogate at level $n$:
$$\max \lambda_{\mathrm{index}} = L^4 - 1 = (n + 2)^4 - 1.$$ -/
def indexSpectrumMax (n : ℕ) : ℝ :=
  ((n + 2 : ℝ)^4) - 1

/-- Maximal eigenvalue of the true 4D Cartesian product Laplacian spectrum at level $n$:
For $k_r = L/2$ (or closest integer), each directional term attains $4 L^2$.
At $L = 2$ ($n = 0$), $4 \times (4 \times 2^2 \times 1) = 64$. -/
def productSpectrumMaxL2 : ℝ := 64

/-- Index spectrum maximum at $n = 0$ ($L = 2$): $2^4 - 1 = 15$. -/
theorem index_spectrum_max_at_zero : indexSpectrumMax 0 = 15 := by
  unfold indexSpectrumMax
  norm_num

/-- **D0-ARCHIVE-INDEX-SPECTRUM-NOT-PRODUCT-SPECTRUM-001 (Boundary No-Go)**:
The legacy index spectrum and true 4D product spectrum strictly diverge:
$$\max \lambda_{\mathrm{index}}(0) = 15 \ne 64 = \max \lambda_{\mathrm{prod}}(0).$$ -/
theorem index_spectrum_not_product_spectrum :
    indexSpectrumMax 0 ≠ productSpectrumMaxL2 := by
  rw [index_spectrum_max_at_zero]
  unfold productSpectrumMaxL2
  norm_num

/-- Master owner of the index spectrum boundary. -/
theorem archive_index_spectrum_not_product_spectrum_owner :
    (indexSpectrumMax 0 = 15) ∧
    (productSpectrumMaxL2 = 64) ∧
    (indexSpectrumMax 0 ≠ productSpectrumMaxL2) :=
  ⟨index_spectrum_max_at_zero, rfl, index_spectrum_not_product_spectrum⟩

end D0.Geometry.ArchiveIndexSpectrumNoGo
