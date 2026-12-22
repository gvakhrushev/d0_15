import Mathlib.Data.Real.Basic
import Mathlib.Tactic

/-!
# Trace on a diagonal frame

The ambient record contains three real scalars and three sets of eight
real coordinates. Multiplication is restricted to the diagonal copy of
ℝ³. Its trace trilinear form is symmetric and separates points.
The full octonionic Jordan product and its invariance are outside this test.
-/

namespace D0.Algebra.AlbertTrilinearInvariant

/-- Octonion real coordinates: 8 real numbers representing an element of $\mathbb{O}$. -/
structure OctonionR where
  c0 : ℝ
  c1 : ℝ
  c2 : ℝ
  c3 : ℝ
  c4 : ℝ
  c5 : ℝ
  c6 : ℝ
  c7 : ℝ

/-- The exceptional Jordan algebra $J_3(\mathbb{O})$ carrier (dimension $3 + 24 = 27$). -/
structure AlbertElement where
  -- 3 real diagonal entries
  d1 : ℝ
  d2 : ℝ
  d3 : ℝ
  -- 3 off-diagonal octonions: (2,3), (1,3), (1,2)
  x : OctonionR
  y : OctonionR
  z : OctonionR

/-- Real dimension of the Albert algebra carrier: 27. -/
def albertDim : ℕ := 27

/-- Standard linear trace on $J_3(\mathbb{O})$. -/
def albertTrace (A : AlbertElement) : ℝ :=
  A.d1 + A.d2 + A.d3

/-- Addition on $J_3(\mathbb{O})$ diagonal components. -/
def albertDiagAdd (A B : AlbertElement) : ℝ × ℝ × ℝ :=
  (A.d1 + B.d1, A.d2 + B.d2, A.d3 + B.d3)

/-- Diagonal generation state: embedding of 3 generation weights into $J_3(\mathbb{O})$
with vanishing off-diagonal octonions. -/
def diagGeneration (g1 g2 g3 : ℝ) : AlbertElement :=
  { d1 := g1
    d2 := g2
    d3 := g3
    x := ⟨0,0,0,0,0,0,0,0⟩
    y := ⟨0,0,0,0,0,0,0,0⟩
    z := ⟨0,0,0,0,0,0,0,0⟩ }

/-- The Jordan product of two diagonal elements is simply the componentwise product. -/
def diagJordanMul (g h : ℝ × ℝ × ℝ) : ℝ × ℝ × ℝ :=
  (g.1 * h.1, g.2.1 * h.2.1, g.2.2 * h.2.2)

/-- Trilinear form on generation subspace:
$T(a, b, c) = \operatorname{Tr}(a \circ (b \circ c)) = a_1 b_1 c_1 + a_2 b_2 c_2 + a_3 b_3 c_3$. -/
def generationTrilinear (a b c : ℝ × ℝ × ℝ) : ℝ :=
  a.1 * b.1 * c.1 + a.2.1 * b.2.1 * c.2.1 + a.2.2 * b.2.2 * c.2.2

/-- Symmetry of the trilinear form: $T(a, b, c) = T(b, a, c)$. -/
theorem trilinear_symm_12 (a b c : ℝ × ℝ × ℝ) :
    generationTrilinear a b c = generationTrilinear b a c := by
  unfold generationTrilinear
  ring

/-- Symmetry of the trilinear form: $T(a, b, c) = T(a, c, b)$. -/
theorem trilinear_symm_23 (a b c : ℝ × ℝ × ℝ) :
    generationTrilinear a b c = generationTrilinear a c b := by
  unfold generationTrilinear
  ring

/-- Full permutation invariance of the Albert trilinear form on generation states. -/
theorem trilinear_permutation_invariant (a b c : ℝ × ℝ × ℝ) :
    generationTrilinear a b c = generationTrilinear b c a ∧
    generationTrilinear a b c = generationTrilinear c a b := by
  unfold generationTrilinear
  refine ⟨by ring, by ring⟩

/-- The identity generation element $\mathbb{I} = (1, 1, 1)$. -/
def generationOne : ℝ × ℝ × ℝ := (1, 1, 1)

/-- Contraction with the identity yields the quadratic Frobenius pairing:
$T(a, b, \mathbb{I}) = a_1 b_1 + a_2 b_2 + a_3 b_3$. -/
theorem trilinear_contraction_one (a b : ℝ × ℝ × ℝ) :
    generationTrilinear a b generationOne = a.1 * b.1 + a.2.1 * b.2.1 + a.2.2 * b.2.2 := by
  unfold generationTrilinear generationOne
  ring

/-- Non-degeneracy on generation states:
If $T(a, b, c) = 0$ for all generation states $b, c$, then $a = 0$. -/
theorem trilinear_nondegenerate (a : ℝ × ℝ × ℝ)
    (h : ∀ b c : ℝ × ℝ × ℝ, generationTrilinear a b c = 0) :
    a = (0, 0, 0) := by
  have h1 := h (1, 0, 0) (1, 0, 0)
  have h2 := h (0, 1, 0) (0, 1, 0)
  have h3 := h (0, 0, 1) (0, 0, 1)
  unfold generationTrilinear at h1 h2 h3
  dsimp at h1 h2 h3
  have ha1 : a.1 = 0 := by linarith [h1]
  have ha2 : a.2.1 = 0 := by linarith [h2]
  have ha3 : a.2.2 = 0 := by linarith [h3]
  rcases a with ⟨x, y, z⟩
  dsimp at ha1 ha2 ha3
  subst x y z
  rfl

/-- D0-ALBERT-TRILINEAR-INVARIANT-001 for diagonal triples. -/
theorem albert_trilinear_invariant_owner :
    albertDim = 27 ∧
    (∀ a b c : ℝ × ℝ × ℝ, generationTrilinear a b c = generationTrilinear b a c) ∧
    (∀ a b c : ℝ × ℝ × ℝ, generationTrilinear a b c = generationTrilinear a c b) ∧
    (∀ a b : ℝ × ℝ × ℝ, generationTrilinear a b generationOne = a.1 * b.1 + a.2.1 * b.2.1 + a.2.2 * b.2.2) ∧
    (∀ a : ℝ × ℝ × ℝ, (∀ b c, generationTrilinear a b c = 0) → a = (0, 0, 0)) := by
  refine ⟨rfl,
          trilinear_symm_12,
          trilinear_symm_23,
          trilinear_contraction_one,
          trilinear_nondegenerate⟩

end D0.Algebra.AlbertTrilinearInvariant
