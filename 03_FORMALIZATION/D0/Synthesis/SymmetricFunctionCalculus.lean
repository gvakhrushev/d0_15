import D0.Combinatorics.TripartiteVieta

/-!
# Raw transport and normalized active spectrum

The cubic of the adjacency quotient uses `E,T`. Degree normalization
introduces `V` through the product `VE−T`. We keep the customary names
`e1,e2,e3` for the three coefficients of the common zone polynomial.
-/

namespace D0.Synthesis.SymmetricFunctionCalculus

open D0.Combinatorics.TripartiteVieta

variable (a b c : ℚ)

def e1 : ℚ := tripartiteV a b c
def e2 : ℚ := tripartiteE a b c
def e3 : ℚ := tripartiteT a b c

/-- **The degree-product identity.** The degrees of a complete tripartite scene are `N − nᵢ`, and
their product is `N·e₂ − e₃`. Valid for any three sizes. -/
theorem degree_product :
    (e1 a b c - a) * (e1 a b c - b) * (e1 a b c - c) = e1 a b c * e2 a b c - e3 a b c := by
  unfold e1 e2 e3 tripartiteV tripartiteE tripartiteT
  ring

/-- **The transport coefficients.** For `Q = 𝟙nᵀ − diag n` the trace vanishes, the principal
`2×2` minors sum to `−e₂`, and the determinant is `2e₃`; so the cubic is `λ³ − e₂λ − 2e₃`. -/
theorem transport_coefficients :
    (0 * 0 - b * a) + (0 * 0 - c * a) + (0 * 0 - c * b) = -(e2 a b c) ∧
    (0 * (0 * 0 - c * b) - b * (a * 0 - c * a) + c * (a * b - 0 * a)) = 2 * e3 a b c := by
  simp only [e2, e3, tripartiteE, tripartiteT]
  constructor <;> ring

/-- **The active-eigenvalue product.** `2 + det S` with `det S = 2e₃/(N e₂ − e₃)`. -/
theorem active_product (h : e1 a b c * e2 a b c - e3 a b c ≠ 0) :
    2 + 2 * e3 a b c / (e1 a b c * e2 a b c - e3 a b c)
      = 2 * e1 a b c * e2 a b c / (e1 a b c * e2 a b c - e3 a b c) := by
  field_simp
  ring

/-! ## Instantiation at the scene -/

theorem scene_e : e1 9 11 13 = 33 ∧ e2 9 11 13 = 359 ∧ e3 9 11 13 = 1287 := by
  norm_num [e1, e2, e3, tripartiteV, tripartiteE, tripartiteT]

theorem scene_degree_product : (33 - 9) * (33 - 11) * (33 - 13) = 33 * 359 - 1287 := by norm_num

/-- The pairwise degree products of the source row are exactly `deg·deg`. -/
theorem degree_pairs :
    24 * 22 = 528 ∧ 22 * 20 = 440 ∧ 24 * 20 = 480 ∧ 24 * 22 * 20 = 10560 := by
  refine ⟨by norm_num, by norm_num, by norm_num, by norm_num⟩

/-- `det S = 2e₃ / (N e₂ − e₃) = 2574/10560 = 39/160`, the source row's value. -/
theorem scene_detS : (2 * 1287 : ℚ) / 10560 = 39 / 160 := by norm_num

/-- The active product at the scene: `2 · 33 · 359 / 10560 = 359/160`. -/
theorem scene_active_product : (2 * 33 * 359 : ℚ) / 10560 = 359 / 160 := by norm_num

theorem one_calculus :
    ((33 : ℚ) - 9) * (33 - 11) * (33 - 13) = 33 * 359 - 1287 ∧
    (24 * 22 * 20 = 10560) ∧
    ((2 * 1287 : ℚ) / 10560 = 39 / 160) ∧
    ((2 * 33 * 359 : ℚ) / 10560 = 359 / 160) :=
  ⟨by norm_num, degree_pairs.2.2.2, scene_detS, scene_active_product⟩

end D0.Synthesis.SymmetricFunctionCalculus
