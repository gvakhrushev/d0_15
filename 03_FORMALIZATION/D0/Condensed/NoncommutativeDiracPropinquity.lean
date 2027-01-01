import Mathlib.Topology.MetricSpace.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic
import D0.Bridge.GromovHausdorff
import D0.Condensed.GenuineLatremolierePropinquity

/-!
# Track 39: Curved Noncommutative Dirac-Fiber Latrémolière Quantum Propinquity

Extends `D0.Condensed.GenuineLatremolierePropinquity` (Track 38, commutative 4-torus)
to the **curved noncommutative Dirac-fiber stage tower**
$A_N^{\mathrm{NC}} = C((\mathrm{Fin}\,4 \to \mathrm{Fin}\,N), M_2(\mathbb{R}))$:

1. **Noncommutative Matrix Fiber $M_2(\mathbb{R})$ & Exact Leibniz Commutator Lip-Norm**:
   - Unital associative noncommutative real matrix algebra `Mat2` with explicit
     noncommutativity witness (`mat2_noncommutative`: $[\sigma_z, \sigma_x] \ne 0$).
   - Induced $\ell^\infty$-operator norm $\|A\|_\infty = \max(|a_{00}| + |a_{01}|, |a_{10}| + |a_{11}|)$:
     proved positive definite, homogeneous, subadditive, normalized ($\|I\|_\infty = 1$),
     and **strictly submultiplicative** ($\|A B\|_\infty \le \|A\|_\infty \|B\|_\infty$).
   - Internal Dirac-fiber Lip-norm $L_F(A) = \max(\|[\sigma_z, A]\|_\infty, \|[\sigma_x, A]\|_\infty)$:
     proved **exact scalar kernel** ($L_F(A) = 0 \iff A = c \cdot I$), subadditive, homogeneous,
     **exact Leibniz inequality** ($L_F(AB) \le \|A\|_\infty L_F(B) + L_F(A) \|B\|_\infty$),
     and sharp fiber diameter bound $\|A - \frac{a_{00}+a_{11}}{2} I\|_\infty \le L_F(A)$.
   - **Negative control**: dropping $\sigma_x$ (using only $[\sigma_z, \cdot]$) breaks the
     exact scalar kernel because $L_{\sigma_z\text{-only}}(\sigma_z) = 0$ while $\sigma_z \notin \mathbb{R} I$.
2. **Curved Anisotropic 4-Torus Metric $d_w$ & Noncommutative Stage Lip-Norm $L_N^{\mathrm{NC}}$**:
   - Curved anisotropic $\ell^1$-torus metric $d_w(u, v) = \sum_{\mu=0}^3 w_\mu d_{\mathbb{T}^1}(u_\mu, v_\mu)$
     with arbitrary positive lapse/spatial metric weights $w_\mu > 0$ (total weight $W = \sum_\mu w_\mu$).
   - Noncommutative stage Lip-norm
     $$L_N^{\mathrm{NC}}(F) = \max\left(\sup_{x \ne y} \frac{\|F(x) - F(y)\|_\infty}{d_w(\iota_N(x), \iota_N(y))},
       \; \gamma \sup_x L_F(F(x))\right)$$
     for any positive fiber Dirac scale $\gamma > 0$: proved **noncommutative**, **exact scalar kernel**
     ($L_N^{\mathrm{NC}}(F) = 0 \iff F \equiv c \cdot I$), subadditive, homogeneous, and **exact Leibniz**.
3. **Full Noncommutative State Space & Monge–Kantorovich Metricization**:
   - Full Banach-algebraic state space $\mathcal{S}(A_N^{\mathrm{NC}}) = \{\varphi \in (A_N^{\mathrm{NC}})^* :
     \varphi(1) = 1,\; |\varphi(F)| \le \|F\|_\infty\}$ with explicit pure-like fiber states
     $\varphi_{x,0}, \varphi_{x,1}, \varphi_{x,+}, \varphi_{x,-}$.
   - Monge–Kantorovich metric $mk_{L_N^{\mathrm{NC}}}(\varphi, \psi)$: proved uniformly bounded
     by $W + 2/\gamma$, symmetric, triangle-inequality-preserving, and **separating all states**
     with explicit lower metricization bound.
4. **Noncommutative UCP Multilinear Interpolation Tunnels & Latrémolière Propinquity**:
   - Since lattice McShane–Whitney fails on noncommutative matrix algebras, we construct the
     **unital completely positive (UCP) 4D periodic multilinear interpolation** $\mathcal{I}_N(F)$,
     proved to be **exact 1-Lipschitz in $d_w$**, **exact fiber-Lip-contractive** ($L_F(\mathcal{I}_N(F)) \le 1$),
     and exact on $X_N$.
   - Constructs genuine `NCAdmissibleTunnel` between $(A_N^{\mathrm{NC}}, L_N^{\mathrm{NC}})$ and
     $(A_M^{\mathrm{NC}}, L_M^{\mathrm{NC}})$ with exact Leibniz tunnel Lip-norm, exact quotient
     Lip-norm lifting in both directions via $\mathcal{I}_N$ and $\mathcal{I}_M$, and extent
     $\chi(\tau_{N,M}^\varepsilon) \le \max(\frac{W}{2N}, \frac{W}{2M}) + \varepsilon$.
   - Proves the infimum-over-tunnels propinquity bound
     $$\Lambda^{\mathrm{NC}}(A_N^{\mathrm{NC}}, A_M^{\mathrm{NC}}) \le \max\left(\frac{W}{2N}, \frac{W}{2M}\right),$$
     golden-step Cauchy convergence on $N_k = 10^k$, and constructs a **genuine noncommutative
     curved Dirac-fiber inhabitant** of `D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget`.

Scope note: This module establishes genuine quantum-metric and Latrémolière propinquity
convergence for the curved anisotropic 4-torus with noncommutative $M_2(\mathbb{R})$ Dirac fibers;
physical apparatus identification and external scientific review remain separate (`GR_closed=false`).

Zero `sorry`, zero custom axioms, zero `native_decide`.
-/

namespace D0.Condensed.NoncommutativeDiracPropinquity

open Finset D0.Condensed.GenuinePropinquity

noncomputable section

private lemma gridSite_nonempty {N : ℕ} (hN : 0 < N) : Nonempty (GridSite N) :=
  ⟨fun _ => ⟨0, hN⟩⟩

private lemma embedGrid_nonneg {N : ℕ} (x : GridSite N) (μ : Fin 4) :
    0 ≤ embedGrid N x μ :=
  (embedGrid_bounds N x μ).1

private lemma embedGrid_lt_one {N : ℕ} (_hN : 0 < N) (x : GridSite N) (μ : Fin 4) :
    embedGrid N x μ < 1 :=
  (embedGrid_bounds N x μ).2

private lemma torusDist_pos_of_ne_grid {N : ℕ} (_hN : 0 < N) {x y : GridSite N} (hxy : x ≠ y) :
    0 < torusDist (embedGrid N x) (embedGrid N y) := by
  have hne : embedGrid N x ≠ embedGrid N y := fun h => hxy (embedGrid_injective h)
  have hnn : 0 ≤ torusDist (embedGrid N x) (embedGrid N y) :=
    torusDist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)
  refine lt_of_le_of_ne hnn ?_
  intro h0
  exact hne ((torusDist_eq_zero_iff (embedGrid_bounds N x) (embedGrid_bounds N y)).mp h0.symm)

private lemma exists_nearest_grid_1d {N : ℕ} (hN : 0 < N) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    ∃ j : Fin N, circleDist u ((j.1 : ℝ) / (N : ℝ)) ≤ 1 / (2 * (N : ℝ)) := by
  obtain ⟨j, hj⟩ := exists_gridCoord_close N hN u hu0 hu1
  exact ⟨j, by simpa [gridCoord] using hj⟩

/-! ### 1. Noncommutative Matrix Fiber `Mat2` and Induced `ℓ∞`-Operator Norm -/

/-- Explicit `2 × 2` real matrix fiber `M₂(ℝ)`. -/
@[ext]
structure Mat2 where
  a00 : ℝ
  a01 : ℝ
  a10 : ℝ
  a11 : ℝ

namespace Mat2

def zero : Mat2 := ⟨0, 0, 0, 0⟩
def one : Mat2 := ⟨1, 0, 0, 1⟩
def smul (c : ℝ) (A : Mat2) : Mat2 := ⟨c * A.a00, c * A.a01, c * A.a10, c * A.a11⟩
def scalar (c : ℝ) : Mat2 := ⟨c, 0, 0, c⟩
def add (A B : Mat2) : Mat2 := ⟨A.a00 + B.a00, A.a01 + B.a01, A.a10 + B.a10, A.a11 + B.a11⟩
def neg (A : Mat2) : Mat2 := ⟨-A.a00, -A.a01, -A.a10, -A.a11⟩
def sub (A B : Mat2) : Mat2 := ⟨A.a00 - B.a00, A.a01 - B.a01, A.a10 - B.a10, A.a11 - B.a11⟩
def mul (A B : Mat2) : Mat2 :=
  ⟨A.a00 * B.a00 + A.a01 * B.a10, A.a00 * B.a01 + A.a01 * B.a11,
   A.a10 * B.a00 + A.a11 * B.a10, A.a10 * B.a01 + A.a11 * B.a11⟩

instance : Zero Mat2 := ⟨zero⟩
instance : One Mat2 := ⟨one⟩
instance : Add Mat2 := ⟨add⟩
instance : Neg Mat2 := ⟨neg⟩
instance : Sub Mat2 := ⟨sub⟩
instance : Mul Mat2 := ⟨mul⟩
instance : SMul ℝ Mat2 := ⟨smul⟩

@[simp] lemma zero_a00 : (0 : Mat2).a00 = 0 := rfl
@[simp] lemma zero_a01 : (0 : Mat2).a01 = 0 := rfl
@[simp] lemma zero_a10 : (0 : Mat2).a10 = 0 := rfl
@[simp] lemma zero_a11 : (0 : Mat2).a11 = 0 := rfl
@[simp] lemma one_a00 : (1 : Mat2).a00 = 1 := rfl
@[simp] lemma one_a01 : (1 : Mat2).a01 = 0 := rfl
@[simp] lemma one_a10 : (1 : Mat2).a10 = 0 := rfl
@[simp] lemma one_a11 : (1 : Mat2).a11 = 1 := rfl
@[simp] lemma add_a00 (A B : Mat2) : (A + B).a00 = A.a00 + B.a00 := rfl
@[simp] lemma add_a01 (A B : Mat2) : (A + B).a01 = A.a01 + B.a01 := rfl
@[simp] lemma add_a10 (A B : Mat2) : (A + B).a10 = A.a10 + B.a10 := rfl
@[simp] lemma add_a11 (A B : Mat2) : (A + B).a11 = A.a11 + B.a11 := rfl
@[simp] lemma sub_a00 (A B : Mat2) : (A - B).a00 = A.a00 - B.a00 := rfl
@[simp] lemma sub_a01 (A B : Mat2) : (A - B).a01 = A.a01 - B.a01 := rfl
@[simp] lemma sub_a10 (A B : Mat2) : (A - B).a10 = A.a10 - B.a10 := rfl
@[simp] lemma sub_a11 (A B : Mat2) : (A - B).a11 = A.a11 - B.a11 := rfl
@[simp] lemma neg_a00 (A : Mat2) : (-A).a00 = -A.a00 := rfl
@[simp] lemma neg_a01 (A : Mat2) : (-A).a01 = -A.a01 := rfl
@[simp] lemma neg_a10 (A : Mat2) : (-A).a10 = -A.a10 := rfl
@[simp] lemma neg_a11 (A : Mat2) : (-A).a11 = -A.a11 := rfl
@[simp] lemma smul_a00 (c : ℝ) (A : Mat2) : (c • A).a00 = c * A.a00 := rfl
@[simp] lemma smul_a01 (c : ℝ) (A : Mat2) : (c • A).a01 = c * A.a01 := rfl
@[simp] lemma smul_a10 (c : ℝ) (A : Mat2) : (c • A).a10 = c * A.a10 := rfl
@[simp] lemma smul_a11 (c : ℝ) (A : Mat2) : (c • A).a11 = c * A.a11 := rfl
@[simp] lemma mul_a00 (A B : Mat2) : (A * B).a00 = A.a00 * B.a00 + A.a01 * B.a10 := rfl
@[simp] lemma mul_a01 (A B : Mat2) : (A * B).a01 = A.a00 * B.a01 + A.a01 * B.a11 := rfl
@[simp] lemma mul_a10 (A B : Mat2) : (A * B).a10 = A.a10 * B.a00 + A.a11 * B.a10 := rfl
@[simp] lemma mul_a11 (A B : Mat2) : (A * B).a11 = A.a10 * B.a01 + A.a11 * B.a11 := rfl

/-- Pauli-`z` internal Dirac generator `σ_z = diag(1, -1)`. -/
def sigmaZ : Mat2 := ⟨1, 0, 0, -1⟩

/-- Pauli-`x` internal Dirac generator `σ_x = [[0, 1], [1, 0]]`. -/
def sigmaX : Mat2 := ⟨0, 1, 1, 0⟩

/-- Matrix commutator `[D, A] = D * A - A * D`. -/
def comm (D A : Mat2) : Mat2 := D * A - A * D

/-- Explicit noncommutativity witness: `σ_z * σ_x ≠ σ_x * σ_z`. -/
theorem mat2_noncommutative : sigmaZ * sigmaX ≠ sigmaX * sigmaZ := by
  intro h
  have h01 := congrArg Mat2.a01 h
  norm_num [sigmaZ, sigmaX] at h01

/-- Exact algebraic commutator Leibniz identity `[D, A * B] = [D, A] * B + A * [D, B]`. -/
theorem comm_mul (D A B : Mat2) : comm D (A * B) = comm D A * B + A * comm D B := by
  ext <;> simp [comm] <;> ring

theorem comm_add (D A B : Mat2) : comm D (A + B) = comm D A + comm D B := by
  ext <;> simp [comm] <;> ring

theorem comm_smul (D : Mat2) (c : ℝ) (A : Mat2) : comm D (c • A) = c • comm D A := by
  ext <;> simp [comm] <;> ring

theorem comm_scalar (D : Mat2) (c : ℝ) : comm D (scalar c) = 0 := by
  ext <;> simp [comm, scalar] <;> ring

/-- Induced `ℓ∞`-operator norm on `M₂(ℝ)`: `‖A‖_∞ = max(|a00| + |a01|, |a10| + |a11|)`. -/
def opNorm (A : Mat2) : ℝ := max (|A.a00| + |A.a01|) (|A.a10| + |A.a11|)

theorem opNorm_nonneg (A : Mat2) : 0 ≤ opNorm A := by
  unfold opNorm
  exact le_max_of_le_left (add_nonneg (abs_nonneg _) (abs_nonneg _))

theorem opNorm_zero : opNorm 0 = 0 := by
  unfold opNorm
  simp

theorem opNorm_one : opNorm 1 = 1 := by
  unfold opNorm
  norm_num

theorem opNorm_scalar (c : ℝ) : opNorm (scalar c) = |c| := by
  unfold opNorm scalar
  simp

theorem opNorm_eq_zero_iff (A : Mat2) : opNorm A = 0 ↔ A = 0 := by
  constructor
  · intro h
    have h0 : |A.a00| + |A.a01| ≤ 0 := (le_max_left _ _).trans h.le
    have h1 : |A.a10| + |A.a11| ≤ 0 := (le_max_right _ _).trans h.le
    have ha00 : A.a00 = 0 := abs_eq_zero.mp (by linarith [abs_nonneg A.a00, abs_nonneg A.a01])
    have ha01 : A.a01 = 0 := abs_eq_zero.mp (by linarith [abs_nonneg A.a00, abs_nonneg A.a01])
    have ha10 : A.a10 = 0 := abs_eq_zero.mp (by linarith [abs_nonneg A.a10, abs_nonneg A.a11])
    have ha11 : A.a11 = 0 := abs_eq_zero.mp (by linarith [abs_nonneg A.a10, abs_nonneg A.a11])
    ext <;> assumption
  · rintro rfl
    exact opNorm_zero

theorem opNorm_neg (A : Mat2) : opNorm (-A) = opNorm A := by
  unfold opNorm
  simp [abs_neg]

theorem opNorm_sub_comm (A B : Mat2) : opNorm (A - B) = opNorm (B - A) := by
  unfold opNorm
  simp [abs_sub_comm]

theorem opNorm_smul (c : ℝ) (A : Mat2) : opNorm (c • A) = |c| * opNorm A := by
  unfold opNorm
  simp only [smul_a00, smul_a01, smul_a10, smul_a11, abs_mul, ← mul_add]
  rw [mul_max_of_nonneg _ _ (abs_nonneg c)]

theorem opNorm_add_le (A B : Mat2) : opNorm (A + B) ≤ opNorm A + opNorm B := by
  unfold opNorm
  refine max_le ?_ ?_
  · calc |A.a00 + B.a00| + |A.a01 + B.a01|
        ≤ (|A.a00| + |B.a00|) + (|A.a01| + |B.a01|) :=
          add_le_add (abs_add_le _ _) (abs_add_le _ _)
      _ = (|A.a00| + |A.a01|) + (|B.a00| + |B.a01|) := by ring
      _ ≤ max (|A.a00| + |A.a01|) (|A.a10| + |A.a11|) +
          max (|B.a00| + |B.a01|) (|B.a10| + |B.a11|) :=
          add_le_add (le_max_left _ _) (le_max_left _ _)
  · calc |A.a10 + B.a10| + |A.a11 + B.a11|
        ≤ (|A.a10| + |B.a10|) + (|A.a11| + |B.a11|) :=
          add_le_add (abs_add_le _ _) (abs_add_le _ _)
      _ = (|A.a10| + |A.a11|) + (|B.a10| + |B.a11|) := by ring
      _ ≤ max (|A.a00| + |A.a01|) (|A.a10| + |A.a11|) +
          max (|B.a00| + |B.a01|) (|B.a10| + |B.a11|) :=
          add_le_add (le_max_right _ _) (le_max_right _ _)

theorem opNorm_sub_le (A B C : Mat2) : opNorm (A - C) ≤ opNorm (A - B) + opNorm (B - C) := by
  have h : A - C = (A - B) + (B - C) := by ext <;> simp
  rw [h]
  exact opNorm_add_le _ _

/-- **Exact submultiplicativity** of `opNorm`: `‖A * B‖_∞ ≤ ‖A‖_∞ * ‖B‖_∞`. -/
theorem opNorm_mul_le (A B : Mat2) : opNorm (A * B) ≤ opNorm A * opNorm B := by
  have hB0 : |B.a00| + |B.a01| ≤ opNorm B := le_max_left _ _
  have hB1 : |B.a10| + |B.a11| ≤ opNorm B := le_max_right _ _
  have hA0 : |A.a00| + |A.a01| ≤ opNorm A := le_max_left _ _
  have hA1 : |A.a10| + |A.a11| ≤ opNorm A := le_max_right _ _
  have hBn : 0 ≤ opNorm B := opNorm_nonneg B
  unfold opNorm
  refine max_le ?_ ?_
  · calc |A.a00 * B.a00 + A.a01 * B.a10| + |A.a00 * B.a01 + A.a01 * B.a11|
        ≤ (|A.a00 * B.a00| + |A.a01 * B.a10|) + (|A.a00 * B.a01| + |A.a01 * B.a11|) :=
          add_le_add (abs_add_le _ _) (abs_add_le _ _)
      _ = |A.a00| * (|B.a00| + |B.a01|) + |A.a01| * (|B.a10| + |B.a11|) := by
          simp only [abs_mul]; ring
      _ ≤ |A.a00| * opNorm B + |A.a01| * opNorm B :=
          add_le_add (mul_le_mul_of_nonneg_left hB0 (abs_nonneg _))
            (mul_le_mul_of_nonneg_left hB1 (abs_nonneg _))
      _ = (|A.a00| + |A.a01|) * opNorm B := by ring
      _ ≤ opNorm A * opNorm B := mul_le_mul_of_nonneg_right hA0 hBn
  · calc |A.a10 * B.a00 + A.a11 * B.a10| + |A.a10 * B.a01 + A.a11 * B.a11|
        ≤ (|A.a10 * B.a00| + |A.a11 * B.a10|) + (|A.a10 * B.a01| + |A.a11 * B.a11|) :=
          add_le_add (abs_add_le _ _) (abs_add_le _ _)
      _ = |A.a10| * (|B.a00| + |B.a01|) + |A.a11| * (|B.a10| + |B.a11|) := by
          simp only [abs_mul]; ring
      _ ≤ |A.a10| * opNorm B + |A.a11| * opNorm B :=
          add_le_add (mul_le_mul_of_nonneg_left hB0 (abs_nonneg _))
            (mul_le_mul_of_nonneg_left hB1 (abs_nonneg _))
      _ = (|A.a10| + |A.a11|) * opNorm B := by ring
      _ ≤ opNorm A * opNorm B := mul_le_mul_of_nonneg_right hA1 hBn

/-- Internal Dirac-fiber Lip-norm: `L_F(A) = max(‖[σ_z, A]‖_∞, ‖[σ_x, A]‖_∞)`. -/
def fiberLip (A : Mat2) : ℝ := max (opNorm (comm sigmaZ A)) (opNorm (comm sigmaX A))

theorem fiberLip_nonneg (A : Mat2) : 0 ≤ fiberLip A :=
  le_max_of_le_left (opNorm_nonneg _)

theorem fiberLip_scalar (c : ℝ) : fiberLip (scalar c) = 0 := by
  unfold fiberLip
  simp [comm_scalar, opNorm_zero]

/-- **Exact scalar kernel** of the internal Dirac-fiber Lip-norm:
`L_F(A) = 0 ↔ ∃ c, A = c · I`. -/
theorem fiberLip_eq_zero_iff (A : Mat2) : fiberLip A = 0 ↔ ∃ c : ℝ, A = scalar c := by
  constructor
  · intro h
    have hz : opNorm (comm sigmaZ A) = 0 :=
      le_antisymm ((le_max_left _ _).trans h.le) (opNorm_nonneg _)
    have hx : opNorm (comm sigmaX A) = 0 :=
      le_antisymm ((le_max_right _ _).trans h.le) (opNorm_nonneg _)
    have hcz : comm sigmaZ A = 0 := (opNorm_eq_zero_iff _).mp hz
    have hcx : comm sigmaX A = 0 := (opNorm_eq_zero_iff _).mp hx
    have h01 : A.a01 = 0 := by
      have := congrArg Mat2.a01 hcz
      simp [comm, sigmaZ] at this
      linarith
    have h10 : A.a10 = 0 := by
      have := congrArg Mat2.a10 hcz
      simp [comm, sigmaZ] at this
      linarith
    have hdiag : A.a00 = A.a11 := by
      have := congrArg Mat2.a01 hcx
      simp [comm, sigmaX] at this
      linarith
    refine ⟨A.a00, ?_⟩
    ext <;> simp [scalar, h01, h10, hdiag]
  · rintro ⟨c, rfl⟩
    exact fiberLip_scalar c

/-- **Negative control**: dropping `σ_x` (using only `[σ_z, ·]`) breaks the exact scalar kernel,
because `σ_z` is non-scalar yet commutes with itself. -/
theorem single_generator_kernel_negative_control :
    opNorm (comm sigmaZ sigmaZ) = 0 ∧ ¬∃ c : ℝ, sigmaZ = scalar c := by
  constructor
  · have h : comm sigmaZ sigmaZ = 0 := by ext <;> simp [comm, sigmaZ]
    rw [h, opNorm_zero]
  · rintro ⟨c, hc⟩
    have h00 := congrArg Mat2.a00 hc
    have h11 := congrArg Mat2.a11 hc
    simp [sigmaZ, scalar] at h00 h11
    linarith

theorem fiberLip_add_le (A B : Mat2) : fiberLip (A + B) ≤ fiberLip A + fiberLip B := by
  unfold fiberLip
  refine max_le ?_ ?_
  · rw [comm_add]
    exact (opNorm_add_le _ _).trans (add_le_add (le_max_left _ _) (le_max_left _ _))
  · rw [comm_add]
    exact (opNorm_add_le _ _).trans (add_le_add (le_max_right _ _) (le_max_right _ _))

theorem fiberLip_smul (c : ℝ) (A : Mat2) : fiberLip (c • A) = |c| * fiberLip A := by
  unfold fiberLip
  rw [comm_smul, comm_smul, opNorm_smul, opNorm_smul, mul_max_of_nonneg _ _ (abs_nonneg c)]

/-- **Exact Leibniz inequality** for the noncommutative fiber Dirac Lip-norm:
`L_F(A * B) ≤ ‖A‖_∞ L_F(B) + L_F(A) ‖B‖_∞`. -/
theorem fiberLip_mul_le (A B : Mat2) :
    fiberLip (A * B) ≤ opNorm A * fiberLip B + fiberLip A * opNorm B := by
  unfold fiberLip
  refine max_le ?_ ?_
  · rw [comm_mul]
    calc opNorm (comm sigmaZ A * B + A * comm sigmaZ B)
        ≤ opNorm (comm sigmaZ A * B) + opNorm (A * comm sigmaZ B) := opNorm_add_le _ _
      _ ≤ opNorm (comm sigmaZ A) * opNorm B + opNorm A * opNorm (comm sigmaZ B) :=
          add_le_add (opNorm_mul_le _ _) (opNorm_mul_le _ _)
      _ ≤ max (opNorm (comm sigmaZ A)) (opNorm (comm sigmaX A)) * opNorm B +
          opNorm A * max (opNorm (comm sigmaZ B)) (opNorm (comm sigmaX B)) :=
          add_le_add (mul_le_mul_of_nonneg_right (le_max_left _ _) (opNorm_nonneg B))
            (mul_le_mul_of_nonneg_left (le_max_left _ _) (opNorm_nonneg A))
      _ = opNorm A * max (opNorm (comm sigmaZ B)) (opNorm (comm sigmaX B)) +
          max (opNorm (comm sigmaZ A)) (opNorm (comm sigmaX A)) * opNorm B := by ring
  · rw [comm_mul]
    calc opNorm (comm sigmaX A * B + A * comm sigmaX B)
        ≤ opNorm (comm sigmaX A * B) + opNorm (A * comm sigmaX B) := opNorm_add_le _ _
      _ ≤ opNorm (comm sigmaX A) * opNorm B + opNorm A * opNorm (comm sigmaX B) :=
          add_le_add (opNorm_mul_le _ _) (opNorm_mul_le _ _)
      _ ≤ max (opNorm (comm sigmaZ A)) (opNorm (comm sigmaX A)) * opNorm B +
          opNorm A * max (opNorm (comm sigmaZ B)) (opNorm (comm sigmaX B)) :=
          add_le_add (mul_le_mul_of_nonneg_right (le_max_right _ _) (opNorm_nonneg B))
            (mul_le_mul_of_nonneg_left (le_max_right _ _) (opNorm_nonneg A))
      _ = opNorm A * max (opNorm (comm sigmaZ B)) (opNorm (comm sigmaX B)) +
          max (opNorm (comm sigmaZ A)) (opNorm (comm sigmaX A)) * opNorm B := by ring

/-- **Sharp fiber diameter bound**: every `A ∈ M₂(ℝ)` lies within `L_F(A)` of the scalar
multiple `((a00 + a11) / 2) · I` in `opNorm`. -/
theorem fiber_radius_le_fiberLip (A : Mat2) :
    opNorm (A - scalar ((A.a00 + A.a11) / 2)) ≤ fiberLip A := by
  have hz01 : |2 * A.a01| ≤ fiberLip A := by
    have h1 : |2 * A.a01| ≤ |(comm sigmaZ A).a00| + |(comm sigmaZ A).a01| := by
      have hc00 : (comm sigmaZ A).a00 = 0 := by simp [comm, sigmaZ]
      have hc01 : (comm sigmaZ A).a01 = 2 * A.a01 := by simp [comm, sigmaZ]; ring
      rw [hc00, hc01, abs_zero, zero_add]
    exact (h1.trans (le_max_left _ _)).trans (le_max_left _ _)
  have hz10 : |2 * A.a10| ≤ fiberLip A := by
    have h1 : |2 * A.a10| ≤ |(comm sigmaZ A).a10| + |(comm sigmaZ A).a11| := by
      have hc10 : (comm sigmaZ A).a10 = -(2 * A.a10) := by simp [comm, sigmaZ]; ring
      have hc11 : (comm sigmaZ A).a11 = 0 := by simp [comm, sigmaZ]
      rw [hc10, hc11, abs_neg, abs_zero, add_zero]
    exact (h1.trans (le_max_right _ _)).trans (le_max_left _ _)
  have hx01 : |A.a11 - A.a00| ≤ fiberLip A := by
    have h1 : |A.a11 - A.a00| ≤ |(comm sigmaX A).a00| + |(comm sigmaX A).a01| := by
      have hc01 : (comm sigmaX A).a01 = A.a11 - A.a00 := by simp [comm, sigmaX]
      rw [← hc01]
      linarith [abs_nonneg (comm sigmaX A).a00]
    exact (h1.trans (le_max_left _ _)).trans (le_max_right _ _)
  have ha01 : |A.a01| ≤ fiberLip A / 2 := by
    rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)] at hz01
    linarith
  have ha10 : |A.a10| ≤ fiberLip A / 2 := by
    rw [abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 2)] at hz10
    linarith
  have hdiag : |(A.a00 - A.a11) / 2| ≤ fiberLip A / 2 := by
    rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2), abs_sub_comm]
    linarith
  unfold opNorm scalar
  simp only [sub_a00, sub_a01, sub_a10, sub_a11, sub_zero]
  have hr0 : A.a00 - (A.a00 + A.a11) / 2 = (A.a00 - A.a11) / 2 := by ring
  have hr1 : A.a11 - (A.a00 + A.a11) / 2 = -((A.a00 - A.a11) / 2) := by ring
  rw [hr0, hr1, abs_neg]
  exact max_le (by linarith) (by linarith)

/-- Upper bound `L_F(A) ≤ 2 ‖A‖_∞` for any `A ∈ M₂(ℝ)`. -/
theorem fiberLip_le_two_opNorm (A : Mat2) : fiberLip A ≤ 2 * opNorm A := by
  have hsz : opNorm sigmaZ = 1 := by unfold opNorm sigmaZ; norm_num
  have hsx : opNorm sigmaX = 1 := by unfold opNorm sigmaX; norm_num
  unfold fiberLip comm
  refine max_le ?_ ?_
  · calc opNorm (sigmaZ * A - A * sigmaZ)
        = opNorm (sigmaZ * A + -(A * sigmaZ)) := by congr 1
      _ ≤ opNorm (sigmaZ * A) + opNorm (-(A * sigmaZ)) := opNorm_add_le _ _
      _ = opNorm (sigmaZ * A) + opNorm (A * sigmaZ) := by rw [opNorm_neg]
      _ ≤ opNorm sigmaZ * opNorm A + opNorm A * opNorm sigmaZ :=
          add_le_add (opNorm_mul_le _ _) (opNorm_mul_le _ _)
      _ = 2 * opNorm A := by rw [hsz]; ring
  · calc opNorm (sigmaX * A - A * sigmaX)
        = opNorm (sigmaX * A + -(A * sigmaX)) := by congr 1
      _ ≤ opNorm (sigmaX * A) + opNorm (-(A * sigmaX)) := opNorm_add_le _ _
      _ = opNorm (sigmaX * A) + opNorm (A * sigmaX) := by rw [opNorm_neg]
      _ ≤ opNorm sigmaX * opNorm A + opNorm A * opNorm sigmaX :=
          add_le_add (opNorm_mul_le _ _) (opNorm_mul_le _ _)
      _ = 2 * opNorm A := by rw [hsx]; ring

end Mat2

/-! ### 2. Curved Anisotropic 4-Torus Metric `d_w` -/

/-- Positive anisotropic curved metric weights `(w_0, w_1, w_2, w_3)` on the 4-torus
(modeling lapse and spatial scale factors) plus positive internal Dirac fiber scale `γ`. -/
structure CurvedFiberGeometry where
  w : Fin 4 → ℝ
  w_pos : ∀ μ, 0 < w μ
  gamma : ℝ
  gamma_pos : 0 < gamma

namespace CurvedFiberGeometry

/-- Total metric weight `W = ∑_μ w_μ > 0`. -/
def totalWeight (G : CurvedFiberGeometry) : ℝ := ∑ μ : Fin 4, G.w μ

theorem totalWeight_pos (G : CurvedFiberGeometry) : 0 < G.totalWeight :=
  Finset.sum_pos (fun μ _ => G.w_pos μ) Finset.univ_nonempty

/-- Minimum metric weight `w_min = inf_μ w_μ > 0`. -/
def minWeight (G : CurvedFiberGeometry) : ℝ :=
  Finset.univ.inf' Finset.univ_nonempty G.w

theorem minWeight_pos (G : CurvedFiberGeometry) : 0 < G.minWeight := by
  unfold minWeight
  rw [Finset.lt_inf'_iff]
  exact fun μ _ => G.w_pos μ

theorem minWeight_le (G : CurvedFiberGeometry) (μ : Fin 4) : G.minWeight ≤ G.w μ :=
  Finset.inf'_le _ (Finset.mem_univ μ)

/-- Curved anisotropic `ℓ¹`-torus distance `d_w(u, v) = ∑_μ w_μ d_{T¹}(u_μ, v_μ)`. -/
def curvedDist (G : CurvedFiberGeometry) (u v : Fin 4 → ℝ) : ℝ :=
  ∑ μ : Fin 4, G.w μ * circleDist (u μ) (v μ)

theorem curvedDist_nonneg (G : CurvedFiberGeometry) {u v : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ ≤ 1)
    (hv0 : ∀ μ, 0 ≤ v μ) (hv1 : ∀ μ, v μ ≤ 1) :
    0 ≤ G.curvedDist u v :=
  Finset.sum_nonneg fun μ _ =>
    mul_nonneg (G.w_pos μ).le (circleDist_nonneg (hu0 μ) (hu1 μ) (hv0 μ) (hv1 μ))

theorem curvedDist_le_half_totalWeight (G : CurvedFiberGeometry) (u v : Fin 4 → ℝ) :
    G.curvedDist u v ≤ G.totalWeight / 2 := by
  unfold curvedDist totalWeight
  calc ∑ μ : Fin 4, G.w μ * circleDist (u μ) (v μ)
      ≤ ∑ μ : Fin 4, G.w μ * (1 / 2) :=
        Finset.sum_le_sum fun μ _ =>
          mul_le_mul_of_nonneg_left (circleDist_le_half _ _) (G.w_pos μ).le
    _ = (∑ μ : Fin 4, G.w μ) * (1 / 2) := by rw [← Finset.sum_mul]
    _ = (∑ μ : Fin 4, G.w μ) / 2 := by ring

theorem curvedDist_self (G : CurvedFiberGeometry) (u : Fin 4 → ℝ) :
    G.curvedDist u u = 0 := by
  unfold curvedDist
  simp [circleDist_self]

theorem curvedDist_symm (G : CurvedFiberGeometry) (u v : Fin 4 → ℝ) :
    G.curvedDist u v = G.curvedDist v u := by
  unfold curvedDist
  congr 1; funext μ; rw [circleDist_symm]

theorem curvedDist_triangle (G : CurvedFiberGeometry) {u v z : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ ≤ 1)
    (hv0 : ∀ μ, 0 ≤ v μ) (hv1 : ∀ μ, v μ ≤ 1)
    (hz0 : ∀ μ, 0 ≤ z μ) (hz1 : ∀ μ, z μ ≤ 1) :
    G.curvedDist u z ≤ G.curvedDist u v + G.curvedDist v z := by
  unfold curvedDist
  rw [← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun μ _ => ?_
  rw [← mul_add]
  exact mul_le_mul_of_nonneg_left
    (circleDist_triangle (hu0 μ) (hu1 μ) (hv0 μ) (hv1 μ) (hz0 μ) (hz1 μ)) (G.w_pos μ).le

/-- Bi-Lipschitz equivalence with the flat 4-torus sup-metric `torusDist`:
`w_min * torusDist u v ≤ d_w(u, v) ≤ W * torusDist u v`. -/
theorem curvedDist_ge_minWeight_torusDist (G : CurvedFiberGeometry) {u v : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ ≤ 1)
    (hv0 : ∀ μ, 0 ≤ v μ) (hv1 : ∀ μ, v μ ≤ 1) :
    G.minWeight * torusDist u v ≤ G.curvedDist u v := by
  unfold torusDist curvedDist
  have hle : ∀ μ : Fin 4, G.minWeight * circleDist (u μ) (v μ) ≤
      ∑ ν : Fin 4, G.w ν * circleDist (u ν) (v ν) := by
    intro μ
    calc G.minWeight * circleDist (u μ) (v μ)
        ≤ G.w μ * circleDist (u μ) (v μ) :=
          mul_le_mul_of_nonneg_right (G.minWeight_le μ)
            (circleDist_nonneg (hu0 μ) (hu1 μ) (hv0 μ) (hv1 μ))
      _ ≤ ∑ ν : Fin 4, G.w ν * circleDist (u ν) (v ν) :=
          Finset.single_le_sum (fun ν _ =>
            mul_nonneg (G.w_pos ν).le (circleDist_nonneg (hu0 ν) (hu1 ν) (hv0 ν) (hv1 ν)))
            (Finset.mem_univ μ)
  have hsup : Finset.univ.sup' Finset.univ_nonempty (fun μ => circleDist (u μ) (v μ)) ≤
      (∑ ν : Fin 4, G.w ν * circleDist (u ν) (v ν)) / G.minWeight := by
    rw [Finset.sup'_le_iff]
    intro μ _
    exact (le_div_iff₀ G.minWeight_pos).mpr (by rw [mul_comm]; exact hle μ)
  have := (le_div_iff₀ G.minWeight_pos).mp hsup
  linarith

theorem curvedDist_pos_of_ne_grid (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {x y : GridSite N} (hxy : x ≠ y) :
    0 < G.curvedDist (embedGrid N x) (embedGrid N y) := by
  have htd : 0 < torusDist (embedGrid N x) (embedGrid N y) :=
    torusDist_pos_of_ne_grid hN hxy
  have hle := G.curvedDist_ge_minWeight_torusDist
    (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
    (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hN y μ).le)
  have hm : 0 < G.minWeight * torusDist (embedGrid N x) (embedGrid N y) :=
    mul_pos G.minWeight_pos htd
  linarith

/-- Explicit curved Kottler-inspired anisotropic 4-torus geometry with distinct lapse
(`w_0 = 1/2`) and spatial weights (`w_1 = 3/4, w_2 = 1/2, w_3 = 1/4`, total `W = 2`)
and fiber Dirac scale `γ = 1`. -/
def kottlerCurvedGeometry : CurvedFiberGeometry where
  w := ![1 / 2, 3 / 4, 1 / 2, 1 / 4]
  w_pos μ := by fin_cases μ <;> norm_num
  gamma := 1
  gamma_pos := by norm_num

theorem kottlerCurvedGeometry_totalWeight : kottlerCurvedGeometry.totalWeight = 2 := by
  unfold totalWeight kottlerCurvedGeometry
  simp [Fin.sum_univ_four]
  norm_num

end CurvedFiberGeometry

/-! ### 3. Noncommutative Stage Algebra `A_N^NC = C(X_N, M₂(ℝ))` and Exact Leibniz Lip-Norm -/

/-- Noncommutative stage algebra `A_N^NC = C(GridSite N, M₂(ℝ))`. -/
abbrev NCStageAlg (N : ℕ) := GridSite N → Mat2

/-- Pointwise noncommutative sup-operator norm on `A_N^NC`. -/
def ncSupNorm {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) : ℝ :=
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  Finset.univ.sup' Finset.univ_nonempty (fun x => Mat2.opNorm (F x))

theorem ncSupNorm_nonneg {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) : 0 ≤ ncSupNorm hN F := by
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  obtain ⟨x0⟩ := gridSite_nonempty hN
  exact (Mat2.opNorm_nonneg (F x0)).trans
    (Finset.le_sup' (fun x => Mat2.opNorm (F x)) (Finset.mem_univ x0))

theorem opNorm_le_ncSupNorm {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) (x : GridSite N) :
    Mat2.opNorm (F x) ≤ ncSupNorm hN F := by
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  exact Finset.le_sup' (fun y => Mat2.opNorm (F y)) (Finset.mem_univ x)

theorem ncSupNorm_le_iff {N : ℕ} (hN : 0 < N) {F : NCStageAlg N} {M : ℝ} :
    ncSupNorm hN F ≤ M ↔ ∀ x, Mat2.opNorm (F x) ≤ M := by
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  unfold ncSupNorm
  rw [Finset.sup'_le_iff]
  simp

theorem ncSupNorm_one {N : ℕ} (hN : 0 < N) : ncSupNorm hN (fun _ => (1 : Mat2)) = 1 := by
  apply le_antisymm
  · rw [ncSupNorm_le_iff]
    intro _; simp [Mat2.opNorm_one]
  · obtain ⟨x0⟩ := gridSite_nonempty hN
    simpa [Mat2.opNorm_one] using opNorm_le_ncSupNorm hN (fun _ => (1 : Mat2)) x0

/-- Explicit noncommutativity of `A_N^NC` for every `N > 0`. -/
theorem ncStage_noncommutative {N : ℕ} (hN : 0 < N) :
    ∃ F G : NCStageAlg N, (fun x => F x * G x) ≠ (fun x => G x * F x) := by
  refine ⟨fun _ => Mat2.sigmaZ, fun _ => Mat2.sigmaX, ?_⟩
  intro h
  obtain ⟨x0⟩ := gridSite_nonempty hN
  exact Mat2.mat2_noncommutative (congrFun h x0)

/-- Pairwise base difference quotient on `X_N` for `A_N^NC`. -/
def ncPairSlope (G : CurvedFiberGeometry) {N : ℕ} (F : NCStageAlg N)
    (p : GridSite N × GridSite N) : ℝ :=
  if p.1 = p.2 then 0
  else Mat2.opNorm (F p.1 - F p.2) / G.curvedDist (embedGrid N p.1) (embedGrid N p.2)

/-- Horizontal (base) Lipschitz seminorm `L_{base, N}(F)`. -/
def ncBaseLipNorm (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) : ℝ :=
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  Finset.univ.sup' Finset.univ_nonempty (ncPairSlope G F)

/-- Vertical (internal Dirac-fiber) Lip-norm `γ · sup_x L_F(F(x))`. -/
def ncFiberLipNorm (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) : ℝ :=
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  Finset.univ.sup' Finset.univ_nonempty (fun x => G.gamma * Mat2.fiberLip (F x))

/-- **Genuine Curved Noncommutative Dirac-Fiber Rieffel Lip-Norm** on `A_N^NC`:
`L_N^NC(F) = max(L_{base, N}(F), γ · sup_x L_F(F(x)))`. -/
def ncStageLipNorm (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) : ℝ :=
  max (ncBaseLipNorm G hN F) (ncFiberLipNorm G hN F)

theorem ncBaseLipNorm_nonneg (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) :
    0 ≤ ncBaseLipNorm G hN F := by
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  obtain ⟨x0⟩ := gridSite_nonempty hN
  have h0 : ncPairSlope G F (x0, x0) = 0 := by simp [ncPairSlope]
  rw [← h0]
  exact Finset.le_sup' (ncPairSlope G F) (Finset.mem_univ (x0, x0))

theorem ncFiberLipNorm_nonneg (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) :
    0 ≤ ncFiberLipNorm G hN F := by
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  obtain ⟨x0⟩ := gridSite_nonempty hN
  exact (mul_nonneg G.gamma_pos.le (Mat2.fiberLip_nonneg (F x0))).trans
    (Finset.le_sup' (fun x => G.gamma * Mat2.fiberLip (F x)) (Finset.mem_univ x0))

theorem ncStageLipNorm_nonneg (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) :
    0 ≤ ncStageLipNorm G hN F :=
  le_max_of_le_left (ncBaseLipNorm_nonneg G hN F)

theorem ncStageLipNorm_diff_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (F : NCStageAlg N) (x y : GridSite N) :
    Mat2.opNorm (F x - F y) ≤
      ncStageLipNorm G hN F * G.curvedDist (embedGrid N x) (embedGrid N y) := by
  by_cases hxy : x = y
  · subst hxy
    have h0 : F x - F x = 0 := by ext <;> simp
    rw [h0, Mat2.opNorm_zero, G.curvedDist_self, mul_zero]
  · have hpos : 0 < G.curvedDist (embedGrid N x) (embedGrid N y) :=
      G.curvedDist_pos_of_ne_grid hN hxy
    haveI : Nonempty (GridSite N) := gridSite_nonempty hN
    have hslope : Mat2.opNorm (F x - F y) / G.curvedDist (embedGrid N x) (embedGrid N y) ≤
        ncStageLipNorm G hN F := by
      have h1 : ncPairSlope G F (x, y) ≤ ncBaseLipNorm G hN F :=
        Finset.le_sup' (ncPairSlope G F) (Finset.mem_univ (x, y))
      simp only [ncPairSlope, hxy, ↓reduceIte] at h1
      exact h1.trans (le_max_left _ _)
    exact (div_le_iff₀ hpos).mp hslope

theorem ncStageLipNorm_fiber_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (F : NCStageAlg N) (x : GridSite N) :
    G.gamma * Mat2.fiberLip (F x) ≤ ncStageLipNorm G hN F := by
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  exact (Finset.le_sup' (fun y => G.gamma * Mat2.fiberLip (F y)) (Finset.mem_univ x)).trans
    (le_max_right _ _)

theorem ncStageLipNorm_le_iff (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {F : NCStageAlg N} {M : ℝ} (hM : 0 ≤ M) :
    ncStageLipNorm G hN F ≤ M ↔
      (∀ x y, Mat2.opNorm (F x - F y) ≤ M * G.curvedDist (embedGrid N x) (embedGrid N y)) ∧
      (∀ x, G.gamma * Mat2.fiberLip (F x) ≤ M) := by
  constructor
  · intro h
    refine ⟨fun x y => (ncStageLipNorm_diff_le G hN F x y).trans ?_,
            fun x => (ncStageLipNorm_fiber_le G hN F x).trans h⟩
    exact mul_le_mul_of_nonneg_right h (G.curvedDist_nonneg
      (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
      (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hN y μ).le))
  · rintro ⟨hbase, hfib⟩
    haveI : Nonempty (GridSite N) := gridSite_nonempty hN
    refine max_le ?_ ?_
    · unfold ncBaseLipNorm
      rw [Finset.sup'_le_iff]
      intro ⟨x, y⟩ _
      by_cases hxy : x = y
      · simp [ncPairSlope, hxy, hM]
      · simp only [ncPairSlope, hxy, ↓reduceIte]
        exact (div_le_iff₀ (G.curvedDist_pos_of_ne_grid hN hxy)).mpr (hbase x y)
    · unfold ncFiberLipNorm
      rw [Finset.sup'_le_iff]
      exact fun x _ => hfib x

/-- **Exact scalar kernel** of `ncStageLipNorm`: `L_N^NC(F) = 0 ↔ ∃ c, ∀ x, F x = c · I`. -/
theorem ncStageLipNorm_eq_zero_iff (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (F : NCStageAlg N) :
    ncStageLipNorm G hN F = 0 ↔ ∃ c : ℝ, ∀ x, F x = Mat2.scalar c := by
  constructor
  · intro h
    obtain ⟨x0⟩ := gridSite_nonempty hN
    have hf0 : G.gamma * Mat2.fiberLip (F x0) ≤ 0 := by
      simpa [h] using ncStageLipNorm_fiber_le G hN F x0
    have hfl0 : Mat2.fiberLip (F x0) = 0 := by
      apply le_antisymm _ (Mat2.fiberLip_nonneg _)
      nlinarith [G.gamma_pos]
    obtain ⟨c, hc⟩ := (Mat2.fiberLip_eq_zero_iff (F x0)).mp hfl0
    refine ⟨c, fun x => ?_⟩
    have hdiff : Mat2.opNorm (F x - F x0) ≤ 0 := by
      simpa [h] using ncStageLipNorm_diff_le G hN F x x0
    have hzero : F x - F x0 = 0 :=
      (Mat2.opNorm_eq_zero_iff _).mp (le_antisymm hdiff (Mat2.opNorm_nonneg _))
    have heq : F x = F x0 := by
      have h00 : (F x).a00 - (F x0).a00 = 0 := congrArg Mat2.a00 hzero
      have h01 : (F x).a01 - (F x0).a01 = 0 := congrArg Mat2.a01 hzero
      have h10 : (F x).a10 - (F x0).a10 = 0 := congrArg Mat2.a10 hzero
      have h11 : (F x).a11 - (F x0).a11 = 0 := congrArg Mat2.a11 hzero
      ext <;> linarith
    rw [heq, hc]
  · rintro ⟨c, hc⟩
    apply le_antisymm _ (ncStageLipNorm_nonneg G hN F)
    rw [ncStageLipNorm_le_iff G hN le_rfl]
    refine ⟨fun x y => ?_, fun x => ?_⟩
    · rw [hc x, hc y]
      have h0 : Mat2.scalar c - Mat2.scalar c = 0 := by ext <;> simp [Mat2.scalar]
      rw [h0, Mat2.opNorm_zero, zero_mul]
    · rw [hc x, Mat2.fiberLip_scalar, mul_zero]

/-- Subadditivity of `ncStageLipNorm`. -/
theorem ncStageLipNorm_add_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (F H : NCStageAlg N) :
    ncStageLipNorm G hN (fun x => F x + H x) ≤
      ncStageLipNorm G hN F + ncStageLipNorm G hN H := by
  rw [ncStageLipNorm_le_iff G hN
    (add_nonneg (ncStageLipNorm_nonneg G hN F) (ncStageLipNorm_nonneg G hN H))]
  refine ⟨fun x y => ?_, fun x => ?_⟩
  · have hsub : (F x + H x) - (F y + H y) = (F x - F y) + (H x - H y) := by
      ext <;> simp <;> ring
    rw [hsub, add_mul]
    exact (Mat2.opNorm_add_le _ _).trans
      (add_le_add (ncStageLipNorm_diff_le G hN F x y) (ncStageLipNorm_diff_le G hN H x y))
  · calc G.gamma * Mat2.fiberLip (F x + H x)
        ≤ G.gamma * (Mat2.fiberLip (F x) + Mat2.fiberLip (H x)) :=
          mul_le_mul_of_nonneg_left (Mat2.fiberLip_add_le _ _) G.gamma_pos.le
      _ = G.gamma * Mat2.fiberLip (F x) + G.gamma * Mat2.fiberLip (H x) := by ring
      _ ≤ ncStageLipNorm G hN F + ncStageLipNorm G hN H :=
          add_le_add (ncStageLipNorm_fiber_le G hN F x) (ncStageLipNorm_fiber_le G hN H x)

/-- Absolute homogeneity of `ncStageLipNorm`. -/
theorem ncStageLipNorm_smul (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (c : ℝ) (F : NCStageAlg N) :
    ncStageLipNorm G hN (fun x => c • F x) = |c| * ncStageLipNorm G hN F := by
  by_cases hc : c = 0
  · subst hc
    rw [abs_zero, zero_mul]
    exact (ncStageLipNorm_eq_zero_iff G hN _).mpr ⟨0, fun _ => by ext <;> simp [Mat2.scalar]⟩
  · apply le_antisymm
    · rw [ncStageLipNorm_le_iff G hN (mul_nonneg (abs_nonneg c) (ncStageLipNorm_nonneg G hN F))]
      refine ⟨fun x y => ?_, fun x => ?_⟩
      · have hsub : c • F x - c • F y = c • (F x - F y) := by ext <;> simp <;> ring
        rw [hsub, Mat2.opNorm_smul, mul_assoc]
        exact mul_le_mul_of_nonneg_left (ncStageLipNorm_diff_le G hN F x y) (abs_nonneg c)
      · rw [Mat2.fiberLip_smul]
        calc G.gamma * (|c| * Mat2.fiberLip (F x))
            = |c| * (G.gamma * Mat2.fiberLip (F x)) := by ring
          _ ≤ |c| * ncStageLipNorm G hN F :=
              mul_le_mul_of_nonneg_left (ncStageLipNorm_fiber_le G hN F x) (abs_nonneg c)
    · have hinv : (fun x => c⁻¹ • (c • F x)) = F := by
        funext x; ext <;> simp [inv_mul_cancel_left₀ hc]
      have h1 : ncStageLipNorm G hN F ≤ |c⁻¹| * ncStageLipNorm G hN (fun x => c • F x) := by
        conv_lhs => rw [← hinv]
        rw [ncStageLipNorm_le_iff G hN
          (mul_nonneg (abs_nonneg c⁻¹) (ncStageLipNorm_nonneg G hN _))]
        refine ⟨fun x y => ?_, fun x => ?_⟩
        · have hsub : c⁻¹ • (c • F x) - c⁻¹ • (c • F y) = c⁻¹ • (c • F x - c • F y) := by
            ext <;> simp <;> ring
          rw [hsub, Mat2.opNorm_smul, mul_assoc]
          exact mul_le_mul_of_nonneg_left
            (ncStageLipNorm_diff_le G hN (fun z => c • F z) x y) (abs_nonneg c⁻¹)
        · rw [Mat2.fiberLip_smul]
          calc G.gamma * (|c⁻¹| * Mat2.fiberLip (c • F x))
              = |c⁻¹| * (G.gamma * Mat2.fiberLip (c • F x)) := by ring
            _ ≤ |c⁻¹| * ncStageLipNorm G hN (fun z => c • F z) :=
                mul_le_mul_of_nonneg_left
                  (ncStageLipNorm_fiber_le G hN (fun z => c • F z) x) (abs_nonneg c⁻¹)
      have hcp : 0 < |c| := abs_pos.mpr hc
      rw [abs_inv] at h1
      calc |c| * ncStageLipNorm G hN F
          ≤ |c| * (|c|⁻¹ * ncStageLipNorm G hN (fun x => c • F x)) :=
            mul_le_mul_of_nonneg_left h1 hcp.le
        _ = ncStageLipNorm G hN (fun x => c • F x) := by
            rw [← mul_assoc, mul_inv_cancel₀ hcp.ne', one_mul]

/-- **Exact Leibniz inequality** for the curved noncommutative Dirac-fiber Lip-norm:
`L_N^NC(F · H) ≤ ‖F‖_∞ L_N^NC(H) + L_N^NC(F) ‖H‖_∞`. -/
theorem ncStageLipNorm_mul_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (F H : NCStageAlg N) :
    ncStageLipNorm G hN (fun x => F x * H x) ≤
      ncSupNorm hN F * ncStageLipNorm G hN H + ncStageLipNorm G hN F * ncSupNorm hN H := by
  have hM : 0 ≤ ncSupNorm hN F * ncStageLipNorm G hN H +
      ncStageLipNorm G hN F * ncSupNorm hN H :=
    add_nonneg (mul_nonneg (ncSupNorm_nonneg hN F) (ncStageLipNorm_nonneg G hN H))
      (mul_nonneg (ncStageLipNorm_nonneg G hN F) (ncSupNorm_nonneg hN H))
  rw [ncStageLipNorm_le_iff G hN hM]
  refine ⟨fun x y => ?_, fun x => ?_⟩
  · have hsplit : F x * H x - F y * H y = F x * (H x - H y) + (F x - F y) * H y := by
      ext <;> simp <;> ring
    rw [hsplit, add_mul]
    calc Mat2.opNorm (F x * (H x - H y) + (F x - F y) * H y)
        ≤ Mat2.opNorm (F x * (H x - H y)) + Mat2.opNorm ((F x - F y) * H y) :=
          Mat2.opNorm_add_le _ _
      _ ≤ Mat2.opNorm (F x) * Mat2.opNorm (H x - H y) +
          Mat2.opNorm (F x - F y) * Mat2.opNorm (H y) :=
          add_le_add (Mat2.opNorm_mul_le _ _) (Mat2.opNorm_mul_le _ _)
      _ ≤ ncSupNorm hN F * (ncStageLipNorm G hN H * G.curvedDist (embedGrid N x) (embedGrid N y)) +
          (ncStageLipNorm G hN F * G.curvedDist (embedGrid N x) (embedGrid N y)) *
            ncSupNorm hN H :=
          add_le_add
            (mul_le_mul (opNorm_le_ncSupNorm hN F x) (ncStageLipNorm_diff_le G hN H x y)
              (Mat2.opNorm_nonneg _) (ncSupNorm_nonneg hN F))
            (mul_le_mul (ncStageLipNorm_diff_le G hN F x y) (opNorm_le_ncSupNorm hN H y)
              (Mat2.opNorm_nonneg _)
              (mul_nonneg (ncStageLipNorm_nonneg G hN F) (G.curvedDist_nonneg
                (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
                (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hN y μ).le))))
      _ = ncSupNorm hN F * ncStageLipNorm G hN H * G.curvedDist (embedGrid N x) (embedGrid N y) +
          ncStageLipNorm G hN F * ncSupNorm hN H * G.curvedDist (embedGrid N x) (embedGrid N y) := by
          ring
  · calc G.gamma * Mat2.fiberLip (F x * H x)
        ≤ G.gamma * (Mat2.opNorm (F x) * Mat2.fiberLip (H x) +
            Mat2.fiberLip (F x) * Mat2.opNorm (H x)) :=
          mul_le_mul_of_nonneg_left (Mat2.fiberLip_mul_le _ _) G.gamma_pos.le
      _ = Mat2.opNorm (F x) * (G.gamma * Mat2.fiberLip (H x)) +
          (G.gamma * Mat2.fiberLip (F x)) * Mat2.opNorm (H x) := by ring
      _ ≤ ncSupNorm hN F * ncStageLipNorm G hN H + ncStageLipNorm G hN F * ncSupNorm hN H :=
          add_le_add
            (mul_le_mul (opNorm_le_ncSupNorm hN F x) (ncStageLipNorm_fiber_le G hN H x)
              (mul_nonneg G.gamma_pos.le (Mat2.fiberLip_nonneg _)) (ncSupNorm_nonneg hN F))
            (mul_le_mul (ncStageLipNorm_fiber_le G hN F x) (opNorm_le_ncSupNorm hN H x)
              (Mat2.opNorm_nonneg _) (ncStageLipNorm_nonneg G hN F))

/-- **Global radius bound**: every `F ∈ A_N^NC` with `L_N^NC(F) ≤ 1` lies within
`W / 2 + 1 / γ` of a scalar multiple of the identity. -/
theorem nc_radius_le_of_lip_le_one (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {F : NCStageAlg N} (hF : ncStageLipNorm G hN F ≤ 1) :
    ∃ c : ℝ, ∀ x : GridSite N,
      Mat2.opNorm (F x - Mat2.scalar c) ≤ G.totalWeight / 2 + 1 / G.gamma := by
  obtain ⟨x0⟩ := gridSite_nonempty hN
  refine ⟨((F x0).a00 + (F x0).a11) / 2, fun x => ?_⟩
  have h1 : Mat2.opNorm (F x - F x0) ≤ G.totalWeight / 2 := by
    calc Mat2.opNorm (F x - F x0)
        ≤ ncStageLipNorm G hN F * G.curvedDist (embedGrid N x) (embedGrid N x0) :=
          ncStageLipNorm_diff_le G hN F x x0
      _ ≤ 1 * G.curvedDist (embedGrid N x) (embedGrid N x0) :=
          mul_le_mul_of_nonneg_right hF (G.curvedDist_nonneg
            (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
            (embedGrid_nonneg x0) (fun μ => (embedGrid_lt_one hN x0 μ).le))
      _ = G.curvedDist (embedGrid N x) (embedGrid N x0) := one_mul _
      _ ≤ G.totalWeight / 2 := G.curvedDist_le_half_totalWeight _ _
  have h2 : Mat2.opNorm (F x0 - Mat2.scalar (((F x0).a00 + (F x0).a11) / 2)) ≤ 1 / G.gamma := by
    have hfl : G.gamma * Mat2.fiberLip (F x0) ≤ 1 :=
      (ncStageLipNorm_fiber_le G hN F x0).trans hF
    have hfl' : Mat2.fiberLip (F x0) ≤ 1 / G.gamma :=
      (le_div_iff₀ G.gamma_pos).mpr (by linarith)
    exact (Mat2.fiber_radius_le_fiberLip (F x0)).trans hfl'
  exact (Mat2.opNorm_sub_le (F x) (F x0) _).trans (add_le_add h1 h2)

/-! ### 4. Full Noncommutative State Space `𝒮(A_N^NC)` and Monge–Kantorovich Metricization -/

/-- Full Banach-algebraic state space `𝒮(A_N^NC)`: normalized linear functionals
`φ : A_N^NC → ℝ` with `φ(1) = 1` and `|φ(F)| ≤ ‖F‖_∞`. -/
@[ext]
structure NCState {N : ℕ} (hN : 0 < N) where
  eval : NCStageAlg N → ℝ
  eval_add : ∀ F H, eval (fun x => F x + H x) = eval F + eval H
  eval_smul : ∀ c F, eval (fun x => c • F x) = c * eval F
  eval_one : eval (fun _ => (1 : Mat2)) = 1
  eval_bound : ∀ F, |eval F| ≤ ncSupNorm hN F

namespace NCState

theorem eval_sub {N : ℕ} {hN : 0 < N} (φ : NCState hN) (F H : NCStageAlg N) :
    φ.eval (fun x => F x - H x) = φ.eval F - φ.eval H := by
  have h : (fun x => F x - H x) = (fun x => F x + (-1 : ℝ) • H x) := by
    funext x; ext <;> simp <;> ring
  rw [h, φ.eval_add, φ.eval_smul]
  ring

theorem eval_scalar {N : ℕ} {hN : 0 < N} (φ : NCState hN) (c : ℝ) :
    φ.eval (fun _ => Mat2.scalar c) = c := by
  have h : (fun _ : GridSite N => Mat2.scalar c) = (fun _ => c • (1 : Mat2)) := by
    funext _; ext <;> simp [Mat2.scalar]
  rw [h, φ.eval_smul, φ.eval_one, mul_one]

/-- Pure-like diagonal fiber state `φ_{x, 0}(F) = F(x)_{00}`. -/
def siteDiag0 {N : ℕ} (hN : 0 < N) (x : GridSite N) : NCState hN where
  eval F := (F x).a00
  eval_add _ _ := rfl
  eval_smul _ _ := rfl
  eval_one := rfl
  eval_bound F := by
    have h1 : |(F x).a00| ≤ |(F x).a00| + |(F x).a01| := by linarith [abs_nonneg (F x).a01]
    exact (h1.trans (le_max_left _ _)).trans (opNorm_le_ncSupNorm hN F x)

/-- Coherent fiber superposition state `φ_{x, +}(F) = (F_{00} + F_{01} + F_{10} + F_{11}) / 2`. -/
def sitePlus {N : ℕ} (hN : 0 < N) (x : GridSite N) : NCState hN where
  eval F := ((F x).a00 + (F x).a01 + (F x).a10 + (F x).a11) / 2
  eval_add F H := by simp; ring
  eval_smul c F := by simp; ring
  eval_one := by norm_num
  eval_bound F := by
    have h0 : |(F x).a00| + |(F x).a01| ≤ Mat2.opNorm (F x) := le_max_left _ _
    have h1 : |(F x).a10| + |(F x).a11| ≤ Mat2.opNorm (F x) := le_max_right _ _
    have habs : |((F x).a00 + (F x).a01 + (F x).a10 + (F x).a11) / 2| ≤ Mat2.opNorm (F x) := by
      rw [abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
      have htri : |(F x).a00 + (F x).a01 + (F x).a10 + (F x).a11| ≤
          (|(F x).a00| + |(F x).a01|) + (|(F x).a10| + |(F x).a11|) := by
        have h1 := abs_add_le ((F x).a00 + (F x).a01 + (F x).a10) (F x).a11
        have h2 := abs_add_le ((F x).a00 + (F x).a01) (F x).a10
        have h3 := abs_add_le (F x).a00 (F x).a01
        linarith
      linarith
    exact habs.trans (opNorm_le_ncSupNorm hN F x)

end NCState

/-- Rieffel's Monge–Kantorovich metric on `𝒮(A_N^NC)`:
`mk(φ, ψ) = sup { |φ(F) - ψ(F)| : L_N^NC(F) ≤ 1 }`. -/
def ncMkDist (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) : ℝ :=
  sSup {r : ℝ | ∃ F : NCStageAlg N, ncStageLipNorm G hN F ≤ 1 ∧ r = |φ.eval F - ψ.eval F|}

theorem ncMkDist_set_bddAbove (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) :
    BddAbove {r : ℝ | ∃ F : NCStageAlg N, ncStageLipNorm G hN F ≤ 1 ∧ r = |φ.eval F - ψ.eval F|} := by
  refine ⟨G.totalWeight + 2 / G.gamma, ?_⟩
  rintro r ⟨F, hF, rfl⟩
  obtain ⟨c, hc⟩ := nc_radius_le_of_lip_le_one G hN hF
  have hsub : φ.eval F - ψ.eval F =
      φ.eval (fun x => F x - Mat2.scalar c) - ψ.eval (fun x => F x - Mat2.scalar c) := by
    rw [φ.eval_sub, ψ.eval_sub, φ.eval_scalar, ψ.eval_scalar]
    ring
  rw [hsub]
  have hnorm : ncSupNorm hN (fun x => F x - Mat2.scalar c) ≤ G.totalWeight / 2 + 1 / G.gamma :=
    (ncSupNorm_le_iff hN).mpr hc
  calc |φ.eval (fun x => F x - Mat2.scalar c) - ψ.eval (fun x => F x - Mat2.scalar c)|
      ≤ |φ.eval (fun x => F x - Mat2.scalar c)| + |ψ.eval (fun x => F x - Mat2.scalar c)| :=
        abs_sub _ _
    _ ≤ ncSupNorm hN (fun x => F x - Mat2.scalar c) +
        ncSupNorm hN (fun x => F x - Mat2.scalar c) :=
        add_le_add (φ.eval_bound _) (ψ.eval_bound _)
    _ ≤ (G.totalWeight / 2 + 1 / G.gamma) + (G.totalWeight / 2 + 1 / G.gamma) :=
        add_le_add hnorm hnorm
    _ = G.totalWeight + 2 / G.gamma := by ring

theorem ncMkDist_set_nonempty (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) :
    {r : ℝ | ∃ F : NCStageAlg N, ncStageLipNorm G hN F ≤ 1 ∧ r = |φ.eval F - ψ.eval F|}.Nonempty := by
  refine ⟨0, fun _ => (0 : Mat2), ?_, ?_⟩
  · have h0 : ncStageLipNorm G hN (fun _ => (0 : Mat2)) = 0 :=
      (ncStageLipNorm_eq_zero_iff G hN _).mpr ⟨0, fun _ => by ext <;> simp [Mat2.scalar]⟩
    linarith
  · have h0 : (fun _ : GridSite N => (0 : Mat2)) = (fun _ => Mat2.scalar 0) := by
      funext _; ext <;> simp [Mat2.scalar]
    rw [h0, φ.eval_scalar, ψ.eval_scalar, sub_self, abs_zero]

theorem ncMkDist_nonneg (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) :
    0 ≤ ncMkDist G hN φ ψ := by
  have h0 : (0 : ℝ) ∈
      {r : ℝ | ∃ F : NCStageAlg N, ncStageLipNorm G hN F ≤ 1 ∧ r = |φ.eval F - ψ.eval F|} := by
    refine ⟨fun _ => (0 : Mat2), ?_, ?_⟩
    · have h0 : ncStageLipNorm G hN (fun _ => (0 : Mat2)) = 0 :=
        (ncStageLipNorm_eq_zero_iff G hN _).mpr ⟨0, fun _ => by ext <;> simp [Mat2.scalar]⟩
      linarith
    · have h0 : (fun _ : GridSite N => (0 : Mat2)) = (fun _ => Mat2.scalar 0) := by
        funext _; ext <;> simp [Mat2.scalar]
      rw [h0, φ.eval_scalar, ψ.eval_scalar, sub_self, abs_zero]
  exact le_csSup (ncMkDist_set_bddAbove G hN φ ψ) h0

theorem ncMkDist_le_diameter (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) :
    ncMkDist G hN φ ψ ≤ G.totalWeight + 2 / G.gamma := by
  refine csSup_le (ncMkDist_set_nonempty G hN φ ψ) ?_
  rintro r ⟨F, hF, rfl⟩
  obtain ⟨c, hc⟩ := nc_radius_le_of_lip_le_one G hN hF
  have hsub : φ.eval F - ψ.eval F =
      φ.eval (fun x => F x - Mat2.scalar c) - ψ.eval (fun x => F x - Mat2.scalar c) := by
    rw [φ.eval_sub, ψ.eval_sub, φ.eval_scalar, ψ.eval_scalar]; ring
  rw [hsub]
  have hnorm : ncSupNorm hN (fun x => F x - Mat2.scalar c) ≤ G.totalWeight / 2 + 1 / G.gamma :=
    (ncSupNorm_le_iff hN).mpr hc
  calc |φ.eval (fun x => F x - Mat2.scalar c) - ψ.eval (fun x => F x - Mat2.scalar c)|
      ≤ |φ.eval (fun x => F x - Mat2.scalar c)| + |ψ.eval (fun x => F x - Mat2.scalar c)| :=
        abs_sub _ _
    _ ≤ ncSupNorm hN (fun x => F x - Mat2.scalar c) +
        ncSupNorm hN (fun x => F x - Mat2.scalar c) :=
        add_le_add (φ.eval_bound _) (ψ.eval_bound _)
    _ ≤ (G.totalWeight / 2 + 1 / G.gamma) + (G.totalWeight / 2 + 1 / G.gamma) :=
        add_le_add hnorm hnorm
    _ = G.totalWeight + 2 / G.gamma := by ring

theorem ncMkDist_symm (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) :
    ncMkDist G hN φ ψ = ncMkDist G hN ψ φ := by
  unfold ncMkDist
  congr 1; ext r; simp [abs_sub_comm]

theorem ncMkDist_triangle (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ η : NCState hN) :
    ncMkDist G hN φ η ≤ ncMkDist G hN φ ψ + ncMkDist G hN ψ η := by
  refine csSup_le (ncMkDist_set_nonempty G hN φ η) ?_
  rintro r ⟨F, hF, rfl⟩
  have h1 : |φ.eval F - ψ.eval F| ≤ ncMkDist G hN φ ψ :=
    le_csSup (ncMkDist_set_bddAbove G hN φ ψ) ⟨F, hF, rfl⟩
  have h2 : |ψ.eval F - η.eval F| ≤ ncMkDist G hN ψ η :=
    le_csSup (ncMkDist_set_bddAbove G hN ψ η) ⟨F, hF, rfl⟩
  exact (abs_sub_le (φ.eval F) (ψ.eval F) (η.eval F)).trans (add_le_add h1 h2)

/-- **State separation & weak-* metricization**: `mk(φ, ψ) = 0 ↔ φ = ψ`, with explicit
evaluation bound `|φ(F) - ψ(F)| ≤ L_N^NC(F) · mk(φ, ψ)` for every `F ∈ A_N^NC`. -/
theorem ncMkDist_eval_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (φ ψ : NCState hN) (F : NCStageAlg N) :
    |φ.eval F - ψ.eval F| ≤ ncStageLipNorm G hN F * ncMkDist G hN φ ψ := by
  by_cases hL : ncStageLipNorm G hN F = 0
  · obtain ⟨c, hc⟩ := (ncStageLipNorm_eq_zero_iff G hN F).mp hL
    have hF : F = fun _ => Mat2.scalar c := funext hc
    rw [hL, zero_mul, hF, φ.eval_scalar, ψ.eval_scalar, sub_self, abs_zero]
  · have hLp : 0 < ncStageLipNorm G hN F :=
      lt_of_le_of_ne (ncStageLipNorm_nonneg G hN F) (Ne.symm hL)
    let c := (ncStageLipNorm G hN F)⁻¹
    let F' : NCStageAlg N := fun x => c • F x
    have hF' : ncStageLipNorm G hN F' ≤ 1 := by
      rw [ncStageLipNorm_smul G hN c F, abs_of_pos (inv_pos.mpr hLp), inv_mul_cancel₀ hLp.ne']
    have hmk : |φ.eval F' - ψ.eval F'| ≤ ncMkDist G hN φ ψ :=
      le_csSup (ncMkDist_set_bddAbove G hN φ ψ) ⟨F', hF', rfl⟩
    have hsc : |φ.eval F' - ψ.eval F'| = c * |φ.eval F - ψ.eval F| := by
      rw [φ.eval_smul, ψ.eval_smul, ← mul_sub, abs_mul, abs_of_pos (inv_pos.mpr hLp)]
    rw [hsc] at hmk
    calc |φ.eval F - ψ.eval F|
        = ncStageLipNorm G hN F * (c * |φ.eval F - ψ.eval F|) := by
          dsimp [c]; rw [← mul_assoc, mul_inv_cancel₀ hLp.ne', one_mul]
      _ ≤ ncStageLipNorm G hN F * ncMkDist G hN φ ψ :=
          mul_le_mul_of_nonneg_left hmk hLp.le

theorem ncMkDist_eq_zero_iff (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N) (φ ψ : NCState hN) :
    ncMkDist G hN φ ψ = 0 ↔ φ = ψ := by
  constructor
  · intro h
    ext F
    have hle := ncMkDist_eval_le G hN φ ψ F
    rw [h, mul_zero] at hle
    exact sub_eq_zero.mp (abs_eq_zero.mp (le_antisymm hle (abs_nonneg _)))
  · rintro rfl
    apply le_antisymm _ (ncMkDist_nonneg G hN φ φ)
    refine csSup_le (ncMkDist_set_nonempty G hN φ φ) ?_
    rintro r ⟨_, _, rfl⟩
    simp

/-! ### 5. UCP 4D Periodic Multilinear Interpolation `ℐ_N` for Matrix-Valued Functions -/

/-- Auxiliary 1D periodic index `(k + 1) mod N` as `Fin N`. -/
def nextMod {N : ℕ} (hN : 0 < N) (k : Fin N) : Fin N :=
  ⟨(k.1 + 1) % N, Nat.mod_lt _ hN⟩

/-- Grid cell index `⌊N * u⌋` clamped into `Fin N` for `u ∈ [0, 1)`. -/
def cellIdx {N : ℕ} (hN : 0 < N) (u : ℝ) : Fin N :=
  if h : Nat.floor ((N : ℝ) * u) < N then ⟨Nat.floor ((N : ℝ) * u), h⟩ else ⟨0, hN⟩

theorem cellIdx_val {N : ℕ} (hN : 0 < N) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    (cellIdx hN u).1 = Nat.floor ((N : ℝ) * u) := by
  have hlt : Nat.floor ((N : ℝ) * u) < N := by
    rw [Nat.floor_lt (mul_nonneg (Nat.cast_nonneg N) hu0)]
    have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
    nlinarith
  simp [cellIdx, hlt]

/-- Local fractional coordinate `t = N * u - k ∈ [0, 1)` inside cell `k = cellIdx hN u`. -/
def cellFrac {N : ℕ} (hN : 0 < N) (u : ℝ) : ℝ :=
  (N : ℝ) * u - ((cellIdx hN u).1 : ℝ)

theorem cellFrac_nonneg {N : ℕ} (hN : 0 < N) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    0 ≤ cellFrac hN u := by
  unfold cellFrac
  rw [cellIdx_val hN hu0 hu1]
  linarith [Nat.floor_le (mul_nonneg (Nat.cast_nonneg N) hu0)]

theorem cellFrac_lt_one {N : ℕ} (hN : 0 < N) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    cellFrac hN u < 1 := by
  unfold cellFrac
  rw [cellIdx_val hN hu0 hu1]
  linarith [Nat.lt_floor_add_one ((N : ℝ) * u)]

/-- 1D periodic linear interpolation of `h : Fin N → Mat2` at `u ∈ [0, 1)`. -/
def interp1D {N : ℕ} (hN : 0 < N) (h : Fin N → Mat2) (u : ℝ) : Mat2 :=
  let k := cellIdx hN u
  let t := cellFrac hN u
  (1 - t) • h k + t • h (nextMod hN k)

/-- Exactness of `interp1D` at grid points `j / N`. -/
theorem interp1D_grid {N : ℕ} (hN : 0 < N) (h : Fin N → Mat2) (j : Fin N) :
    interp1D hN h ((j.1 : ℝ) / (N : ℝ)) = h j := by
  have hNp : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr hN.ne'
  have hmul : (N : ℝ) * ((j.1 : ℝ) / (N : ℝ)) = (j.1 : ℝ) := mul_div_cancel₀ _ hNp
  have hu0 : 0 ≤ (j.1 : ℝ) / (N : ℝ) := div_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _)
  have hu1 : (j.1 : ℝ) / (N : ℝ) < 1 :=
    (div_lt_one (Nat.cast_pos.mpr hN)).mpr (Nat.cast_lt.mpr j.2)
  have hk : cellIdx hN ((j.1 : ℝ) / (N : ℝ)) = j := by
    ext
    rw [cellIdx_val hN hu0 hu1, hmul, Nat.floor_natCast]
  have ht : cellFrac hN ((j.1 : ℝ) / (N : ℝ)) = 0 := by
    unfold cellFrac
    rw [hk, hmul, sub_self]
  unfold interp1D
  rw [hk, ht]
  ext <;> simp

/-- Convexity of `interp1D` preserves `Mat2.fiberLip`. -/
theorem fiberLip_interp1D_le {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {C : ℝ}
    (hC : ∀ j, Mat2.fiberLip (h j) ≤ C) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    Mat2.fiberLip (interp1D hN h u) ≤ C := by
  unfold interp1D
  have ht0 : 0 ≤ cellFrac hN u := cellFrac_nonneg hN hu0 hu1
  have ht1 : 0 ≤ 1 - cellFrac hN u := by linarith [cellFrac_lt_one hN hu0 hu1]
  calc Mat2.fiberLip ((1 - cellFrac hN u) • h (cellIdx hN u) +
        cellFrac hN u • h (nextMod hN (cellIdx hN u)))
      ≤ Mat2.fiberLip ((1 - cellFrac hN u) • h (cellIdx hN u)) +
        Mat2.fiberLip (cellFrac hN u • h (nextMod hN (cellIdx hN u))) :=
        Mat2.fiberLip_add_le _ _
    _ = (1 - cellFrac hN u) * Mat2.fiberLip (h (cellIdx hN u)) +
        cellFrac hN u * Mat2.fiberLip (h (nextMod hN (cellIdx hN u))) := by
        rw [Mat2.fiberLip_smul, Mat2.fiberLip_smul, abs_of_nonneg ht1, abs_of_nonneg ht0]
    _ ≤ (1 - cellFrac hN u) * C + cellFrac hN u * C :=
        add_le_add (mul_le_mul_of_nonneg_left (hC _) ht1) (mul_le_mul_of_nonneg_left (hC _) ht0)
    _ = C := by ring

/-- Pointwise difference bound for `interp1D` on two functions `h₁, h₂ : Fin N → Mat2`. -/
theorem opNorm_interp1D_sub_le {N : ℕ} (hN : 0 < N) (h₁ h₂ : Fin N → Mat2) {M : ℝ}
    (hM : ∀ j, Mat2.opNorm (h₁ j - h₂ j) ≤ M) {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    Mat2.opNorm (interp1D hN h₁ u - interp1D hN h₂ u) ≤ M := by
  unfold interp1D
  have ht0 : 0 ≤ cellFrac hN u := cellFrac_nonneg hN hu0 hu1
  have ht1 : 0 ≤ 1 - cellFrac hN u := by linarith [cellFrac_lt_one hN hu0 hu1]
  have hrew : ((1 - cellFrac hN u) • h₁ (cellIdx hN u) +
        cellFrac hN u • h₁ (nextMod hN (cellIdx hN u))) -
      ((1 - cellFrac hN u) • h₂ (cellIdx hN u) +
        cellFrac hN u • h₂ (nextMod hN (cellIdx hN u))) =
      (1 - cellFrac hN u) • (h₁ (cellIdx hN u) - h₂ (cellIdx hN u)) +
      cellFrac hN u • (h₁ (nextMod hN (cellIdx hN u)) - h₂ (nextMod hN (cellIdx hN u))) := by
    ext <;> simp <;> ring
  rw [hrew]
  calc Mat2.opNorm _
      ≤ Mat2.opNorm ((1 - cellFrac hN u) • (h₁ (cellIdx hN u) - h₂ (cellIdx hN u))) +
        Mat2.opNorm (cellFrac hN u • (h₁ (nextMod hN (cellIdx hN u)) -
          h₂ (nextMod hN (cellIdx hN u)))) := Mat2.opNorm_add_le _ _
    _ = (1 - cellFrac hN u) * Mat2.opNorm (h₁ (cellIdx hN u) - h₂ (cellIdx hN u)) +
        cellFrac hN u * Mat2.opNorm (h₁ (nextMod hN (cellIdx hN u)) -
          h₂ (nextMod hN (cellIdx hN u))) := by
        rw [Mat2.opNorm_smul, Mat2.opNorm_smul, abs_of_nonneg ht1, abs_of_nonneg ht0]
    _ ≤ (1 - cellFrac hN u) * M + cellFrac hN u * M :=
        add_le_add (mul_le_mul_of_nonneg_left (hM _) ht1) (mul_le_mul_of_nonneg_left (hM _) ht0)
    _ = M := by ring

/-- Distance from `interp1D hN h u` to its left grid endpoint `h (cellIdx hN u)`. -/
theorem opNorm_interp1D_sub_left {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (_hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    Mat2.opNorm (interp1D hN h u - h (cellIdx hN u)) ≤
      w * (u - ((cellIdx hN u).1 : ℝ) / (N : ℝ)) := by
  unfold interp1D
  have ht0 : 0 ≤ cellFrac hN u := cellFrac_nonneg hN hu0 hu1
  have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hrew : ((1 - cellFrac hN u) • h (cellIdx hN u) +
      cellFrac hN u • h (nextMod hN (cellIdx hN u))) - h (cellIdx hN u) =
      cellFrac hN u • (h (nextMod hN (cellIdx hN u)) - h (cellIdx hN u)) := by
    ext <;> simp <;> ring
  rw [hrew, Mat2.opNorm_smul, abs_of_nonneg ht0]
  calc cellFrac hN u * Mat2.opNorm (h (nextMod hN (cellIdx hN u)) - h (cellIdx hN u))
      ≤ cellFrac hN u * (w / (N : ℝ)) := mul_le_mul_of_nonneg_left (hstep _) ht0
    _ = w * (u - ((cellIdx hN u).1 : ℝ) / (N : ℝ)) := by
        unfold cellFrac; field_simp [hNp.ne']

/-- Distance from `interp1D hN h u` to its right grid endpoint `h (nextMod hN (cellIdx hN u))`. -/
theorem opNorm_interp1D_sub_right {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (_hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    {u : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) :
    Mat2.opNorm (h (nextMod hN (cellIdx hN u)) - interp1D hN h u) ≤
      w * (((cellIdx hN u).1 + 1 : ℝ) / (N : ℝ) - u) := by
  unfold interp1D
  have ht1 : 0 ≤ 1 - cellFrac hN u := by linarith [cellFrac_lt_one hN hu0 hu1]
  have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hrew : h (nextMod hN (cellIdx hN u)) - ((1 - cellFrac hN u) • h (cellIdx hN u) +
      cellFrac hN u • h (nextMod hN (cellIdx hN u))) =
      (1 - cellFrac hN u) • (h (nextMod hN (cellIdx hN u)) - h (cellIdx hN u)) := by
    ext <;> simp <;> ring
  rw [hrew, Mat2.opNorm_smul, abs_of_nonneg ht1]
  calc (1 - cellFrac hN u) * Mat2.opNorm (h (nextMod hN (cellIdx hN u)) - h (cellIdx hN u))
      ≤ (1 - cellFrac hN u) * (w / (N : ℝ)) := mul_le_mul_of_nonneg_left (hstep _) ht1
    _ = w * (((cellIdx hN u).1 + 1 : ℝ) / (N : ℝ) - u) := by
        unfold cellFrac; field_simp [hNp.ne']; ring

/-- Telescoping bound along grid indices `a ≤ b` in `Fin N`:
`‖h(b) - h(a)‖_∞ ≤ ((b - a) / N) * w`. -/
theorem opNorm_grid_chain_le {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (_hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    (a b : Fin N) (hab : a.1 ≤ b.1) :
    Mat2.opNorm (h b - h a) ≤ w * (((b.1 : ℝ) - (a.1 : ℝ)) / (N : ℝ)) := by
  obtain ⟨d, hd⟩ := Nat.exists_eq_add_of_le hab
  induction d generalizing b with
  | zero =>
    have hba : b = a := Fin.ext (by omega)
    rw [hba]
    have h0 : h a - h a = 0 := by ext <;> simp
    rw [h0, Mat2.opNorm_zero, sub_self, zero_div, mul_zero]
  | succ m ih =>
    have hprev_lt : a.1 + m < N := by omega
    let prev : Fin N := ⟨a.1 + m, hprev_lt⟩
    have hnext : nextMod hN prev = b := by
      ext
      dsimp [nextMod, prev]
      have hlt : a.1 + m + 1 < N := by omega
      rw [Nat.mod_eq_of_lt hlt]
      omega
    have hrec := ih prev (by dsimp [prev]; omega) rfl
    have h1 := hstep prev
    rw [hnext] at h1
    calc Mat2.opNorm (h b - h a)
        ≤ Mat2.opNorm (h b - h prev) + Mat2.opNorm (h prev - h a) :=
          Mat2.opNorm_sub_le _ _ _
      _ ≤ w / (N : ℝ) + w * (((prev.1 : ℝ) - (a.1 : ℝ)) / (N : ℝ)) := add_le_add h1 hrec
      _ = w * (((b.1 : ℝ) - (a.1 : ℝ)) / (N : ℝ)) := by
          have hbval : (b.1 : ℝ) = (prev.1 : ℝ) + 1 := by
            dsimp [prev]; exact_mod_cast (by omega : b.1 = a.1 + m + 1)
          rw [hbval]; ring

/-- Wrap-around telescoping bound from any `a : Fin N` up to `N ≡ 0`:
`‖h(0) - h(a)‖_∞ ≤ w * ((N - a) / N)`. -/
theorem opNorm_grid_wrap_le {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    (a : Fin N) :
    Mat2.opNorm (h ⟨0, hN⟩ - h a) ≤ w * (((N : ℝ) - (a.1 : ℝ)) / (N : ℝ)) := by
  let last : Fin N := ⟨N - 1, Nat.sub_lt hN Nat.one_pos⟩
  have hnext : nextMod hN last = ⟨0, hN⟩ := by
    ext; dsimp [nextMod, last]
    have : N - 1 + 1 = N := Nat.sub_add_cancel hN
    rw [this, Nat.mod_self]
  have h1 := hstep last
  rw [hnext] at h1
  have h2 := opNorm_grid_chain_le hN hw hstep a last (by dsimp [last]; omega)
  calc Mat2.opNorm (h ⟨0, hN⟩ - h a)
      ≤ Mat2.opNorm (h ⟨0, hN⟩ - h last) + Mat2.opNorm (h last - h a) :=
        Mat2.opNorm_sub_le _ _ _
    _ ≤ w / (N : ℝ) + w * (((last.1 : ℝ) - (a.1 : ℝ)) / (N : ℝ)) := add_le_add h1 h2
    _ = w * (((N : ℝ) - (a.1 : ℝ)) / (N : ℝ)) := by
        have hl : (last.1 : ℝ) + 1 = (N : ℝ) := by
          dsimp [last]; exact_mod_cast Nat.sub_add_cancel hN
        rw [← hl]; ring

/-- Non-periodic linear Lipschitz bound for `interp1D`: for `0 ≤ u ≤ v < 1`,
`‖interp1D h u - interp1D h v‖_∞ ≤ w * (v - u)`. -/
theorem opNorm_interp1D_sub_linear {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    {u v : ℝ} (hu0 : 0 ≤ u) (huv : u ≤ v) (hv1 : v < 1) :
    Mat2.opNorm (interp1D hN h u - interp1D hN h v) ≤ w * (v - u) := by
  have hu1 : u < 1 := lt_of_le_of_lt huv hv1
  have hv0 : 0 ≤ v := le_trans hu0 huv
  have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hkle : (cellIdx hN u).1 ≤ (cellIdx hN v).1 := by
    rw [cellIdx_val hN hu0 hu1, cellIdx_val hN hv0 hv1]
    exact Nat.floor_mono (mul_le_mul_of_nonneg_left huv (Nat.cast_nonneg N))
  by_cases heq : cellIdx hN u = cellIdx hN v
  · unfold interp1D
    rw [heq]
    have hrew : ((1 - cellFrac hN u) • h (cellIdx hN v) +
          cellFrac hN u • h (nextMod hN (cellIdx hN v))) -
        ((1 - cellFrac hN v) • h (cellIdx hN v) +
          cellFrac hN v • h (nextMod hN (cellIdx hN v))) =
        (cellFrac hN u - cellFrac hN v) •
          (h (nextMod hN (cellIdx hN v)) - h (cellIdx hN v)) := by
      ext <;> simp <;> ring
    rw [hrew, Mat2.opNorm_smul]
    have hdiff : cellFrac hN u - cellFrac hN v = -((N : ℝ) * (v - u)) := by
      unfold cellFrac; rw [heq]; ring
    rw [hdiff, abs_neg, abs_of_nonneg (mul_nonneg hNp.le (by linarith))]
    calc (N : ℝ) * (v - u) * Mat2.opNorm (h (nextMod hN (cellIdx hN v)) - h (cellIdx hN v))
        ≤ (N : ℝ) * (v - u) * (w / (N : ℝ)) :=
          mul_le_mul_of_nonneg_left (hstep _) (mul_nonneg hNp.le (by linarith))
      _ = w * (v - u) := by field_simp [hNp.ne']
  · have hklt : (cellIdx hN u).1 + 1 ≤ (cellIdx hN v).1 := by
      have hne : (cellIdx hN u).1 ≠ (cellIdx hN v).1 := fun h => heq (Fin.ext h)
      omega
    have hnext_val : (nextMod hN (cellIdx hN u)).1 = (cellIdx hN u).1 + 1 := by
      dsimp [nextMod]
      exact Nat.mod_eq_of_lt (lt_of_le_of_lt hklt (cellIdx hN v).2)
    have h1 := opNorm_interp1D_sub_right hN hw hstep hu0 hu1
    have h2 := opNorm_grid_chain_le hN hw hstep (nextMod hN (cellIdx hN u)) (cellIdx hN v)
      (by rw [hnext_val]; exact hklt)
    have h3 := opNorm_interp1D_sub_left hN hw hstep hv0 hv1
    rw [Mat2.opNorm_sub_comm] at h1
    rw [Mat2.opNorm_sub_comm] at h2
    rw [Mat2.opNorm_sub_comm] at h3
    have ht1 := Mat2.opNorm_sub_le (interp1D hN h u) (h (nextMod hN (cellIdx hN u))) (interp1D hN h v)
    have ht2 := Mat2.opNorm_sub_le (h (nextMod hN (cellIdx hN u))) (h (cellIdx hN v)) (interp1D hN h v)
    have halg : w * (((cellIdx hN u).1 + 1 : ℝ) / (N : ℝ) - u) +
        w * ((((cellIdx hN v).1 : ℝ) - ((nextMod hN (cellIdx hN u)).1 : ℝ)) / (N : ℝ)) +
        w * (v - ((cellIdx hN v).1 : ℝ) / (N : ℝ)) = w * (v - u) := by
      rw [hnext_val]; push_cast; ring
    linarith

/-- Wrap-around Lipschitz bound for `interp1D`: for `0 ≤ u ≤ v < 1`,
`‖interp1D h u - interp1D h v‖_∞ ≤ w * (1 - (v - u))`. -/
theorem opNorm_interp1D_sub_wrap {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    {u v : ℝ} (hu0 : 0 ≤ u) (huv : u ≤ v) (hv1 : v < 1) :
    Mat2.opNorm (interp1D hN h u - interp1D hN h v) ≤ w * (1 - (v - u)) := by
  have hu1 : u < 1 := lt_of_le_of_lt huv hv1
  have hv0 : 0 ≤ v := le_trans hu0 huv
  have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  -- Step 1: ‖interp1D u - h(0)‖ ≤ w * u
  have h0u : Mat2.opNorm (interp1D hN h u - h ⟨0, hN⟩) ≤ w * u := by
    have hgrid0 : interp1D hN h 0 = h ⟨0, hN⟩ := by
      simpa [zero_div] using interp1D_grid hN h ⟨0, hN⟩
    rw [← hgrid0, Mat2.opNorm_sub_comm]
    simpa [sub_zero] using opNorm_interp1D_sub_linear hN hw hstep le_rfl hu0 hu1
  -- Step 2: ‖h(0) - interp1D v‖ ≤ w * (1 - v)
  have hv0' : Mat2.opNorm (h ⟨0, hN⟩ - interp1D hN h v) ≤ w * (1 - v) := by
    by_cases hlast : (cellIdx hN v).1 + 1 = N
    · have hnext0 : nextMod hN (cellIdx hN v) = ⟨0, hN⟩ := by
        ext; dsimp [nextMod]; rw [hlast, Nat.mod_self]
      have h1 := opNorm_interp1D_sub_right hN hw hstep hv0 hv1
      rw [hnext0] at h1
      have hcast : (((cellIdx hN v).1 : ℝ) + 1) / (N : ℝ) = 1 := by
        have : ((cellIdx hN v).1 : ℝ) + 1 = (N : ℝ) := by exact_mod_cast hlast
        rw [this, div_self hNp.ne']
      simpa [hcast] using h1
    · have hlt : (cellIdx hN v).1 + 1 < N := by
        have := (cellIdx hN v).2; omega
      have hnext_val : (nextMod hN (cellIdx hN v)).1 = (cellIdx hN v).1 + 1 := by
        dsimp [nextMod]; exact Nat.mod_eq_of_lt hlt
      have h1 := opNorm_grid_wrap_le hN hw hstep (nextMod hN (cellIdx hN v))
      have h2 := opNorm_interp1D_sub_right hN hw hstep hv0 hv1
      calc Mat2.opNorm (h ⟨0, hN⟩ - interp1D hN h v)
          ≤ Mat2.opNorm (h ⟨0, hN⟩ - h (nextMod hN (cellIdx hN v))) +
            Mat2.opNorm (h (nextMod hN (cellIdx hN v)) - interp1D hN h v) :=
            Mat2.opNorm_sub_le _ _ _
        _ ≤ w * (((N : ℝ) - ((nextMod hN (cellIdx hN v)).1 : ℝ)) / (N : ℝ)) +
            w * (((cellIdx hN v).1 + 1 : ℝ) / (N : ℝ) - v) := add_le_add h1 h2
        _ = w * (1 - v) := by
            rw [hnext_val]; push_cast; field_simp [hNp.ne']; ring
  calc Mat2.opNorm (interp1D hN h u - interp1D hN h v)
      ≤ Mat2.opNorm (interp1D hN h u - h ⟨0, hN⟩) +
        Mat2.opNorm (h ⟨0, hN⟩ - interp1D hN h v) := Mat2.opNorm_sub_le _ _ _
    _ ≤ w * u + w * (1 - v) := add_le_add h0u hv0'
    _ = w * (1 - (v - u)) := by ring

/-- **Exact 1D periodic Lipschitz preservation**: for ALL `u, v ∈ [0, 1)`,
`‖interp1D h u - interp1D h v‖_∞ ≤ w * circleDist u v`. -/
theorem opNorm_interp1D_lip {N : ℕ} (hN : 0 < N) {h : Fin N → Mat2} {w : ℝ}
    (hw : 0 ≤ w) (hstep : ∀ j, Mat2.opNorm (h (nextMod hN j) - h j) ≤ w / (N : ℝ))
    {u v : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) (hv0 : 0 ≤ v) (hv1 : v < 1) :
    Mat2.opNorm (interp1D hN h u - interp1D hN h v) ≤ w * circleDist u v := by
  unfold circleDist
  rw [mul_min_of_nonneg _ _ hw]
  rcases le_total u v with huv | hvu
  · have habs : |u - v| = v - u := by rw [abs_sub_comm, abs_of_nonneg (by linarith)]
    rw [habs]
    exact le_min (opNorm_interp1D_sub_linear hN hw hstep hu0 huv hv1)
      (opNorm_interp1D_sub_wrap hN hw hstep hu0 huv hv1)
  · have habs : |u - v| = u - v := abs_of_nonneg (by linarith)
    rw [habs, Mat2.opNorm_sub_comm]
    exact le_min (opNorm_interp1D_sub_linear hN hw hstep hv0 hvu hu1)
      (opNorm_interp1D_sub_wrap hN hw hstep hv0 hvu hu1)

/-- 4D periodic multilinear interpolation `ℐ_N(F)(u)` by iterating `interp1D` along axes 3, 2, 1, 0. -/
def interpAxis3 {N : ℕ} (hN : 0 < N) (F : NCStageAlg N)
    (i0 i1 i2 : Fin N) (u3 : ℝ) : Mat2 :=
  interp1D hN (fun i3 => F ![i0, i1, i2, i3]) u3

def interpAxis2 {N : ℕ} (hN : 0 < N) (F : NCStageAlg N)
    (i0 i1 : Fin N) (u2 u3 : ℝ) : Mat2 :=
  interp1D hN (fun i2 => interpAxis3 hN F i0 i1 i2 u3) u2

def interpAxis1 {N : ℕ} (hN : 0 < N) (F : NCStageAlg N)
    (i0 : Fin N) (u1 u2 u3 : ℝ) : Mat2 :=
  interp1D hN (fun i1 => interpAxis2 hN F i0 i1 u2 u3) u1

def interp4D {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) (u : Fin 4 → ℝ) : Mat2 :=
  interp1D hN (fun i0 => interpAxis1 hN F i0 (u 1) (u 2) (u 3)) (u 0)

/-- Exact interpolation of `interp4D` on grid points `embedGrid N x`. -/
theorem interp4D_grid {N : ℕ} (hN : 0 < N) (F : NCStageAlg N) (x : GridSite N) :
    interp4D hN F (embedGrid N x) = F x := by
  unfold interp4D interpAxis1 interpAxis2 interpAxis3 embedGrid gridCoord
  rw [interp1D_grid, interp1D_grid, interp1D_grid, interp1D_grid]
  congr 1
  funext μ
  fin_cases μ <;> rfl

/-- Exact fiber-Lip contractivity of `interp4D`: `L_F(ℐ_N(F)(u)) ≤ C`. -/
theorem fiberLip_interp4D_le {N : ℕ} (hN : 0 < N) {F : NCStageAlg N} {C : ℝ}
    (hC : ∀ x, Mat2.fiberLip (F x) ≤ C) {u : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ < 1) :
    Mat2.fiberLip (interp4D hN F u) ≤ C := by
  unfold interp4D interpAxis1 interpAxis2 interpAxis3
  refine fiberLip_interp1D_le hN (fun i0 => ?_) (hu0 0) (hu1 0)
  refine fiberLip_interp1D_le hN (fun i1 => ?_) (hu0 1) (hu1 1)
  refine fiberLip_interp1D_le hN (fun i2 => ?_) (hu0 2) (hu1 2)
  exact fiberLip_interp1D_le hN (fun i3 => hC _) (hu0 3) (hu1 3)

/-- Grid-step bound in `d_w`: incrementing coordinate `μ` by `1 mod N` changes `embedGrid`
by at most `w_μ / N` in `d_w`. -/
theorem curvedDist_step_le (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (x : GridSite N) (μ : Fin 4) :
    G.curvedDist (embedGrid N (Function.update x μ (nextMod hN (x μ)))) (embedGrid N x) ≤
      G.w μ / (N : ℝ) := by
  unfold CurvedFiberGeometry.curvedDist
  have hsingle : ∀ ν : Fin 4, ν ≠ μ →
      G.w ν * circleDist (embedGrid N (Function.update x μ (nextMod hN (x μ))) ν)
        (embedGrid N x ν) = 0 := by
    intro ν hν
    simp [embedGrid, Function.update_of_ne hν, circleDist_self]
  rw [Finset.sum_eq_single μ (fun ν _ hν => hsingle ν hν) (fun h => absurd (Finset.mem_univ μ) h)]
  have hcd : circleDist (embedGrid N (Function.update x μ (nextMod hN (x μ))) μ)
      (embedGrid N x μ) ≤ 1 / (N : ℝ) := by
    simp only [embedGrid, gridCoord, Function.update_self]
    have hNp : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
    by_cases hlast : (x μ).1 + 1 < N
    · have hm : (nextMod hN (x μ)).1 = (x μ).1 + 1 := Nat.mod_eq_of_lt hlast
      rw [hm]
      unfold circleDist
      refine (min_le_left _ _).trans ?_
      have hdiff : (((x μ).1 + 1 : ℕ) : ℝ) / (N : ℝ) - ((x μ).1 : ℝ) / (N : ℝ) = 1 / (N : ℝ) := by
        push_cast; ring
      rw [hdiff, abs_of_pos (by positivity)]
    · have heq : (x μ).1 + 1 = N := by have := (x μ).2; omega
      have hm : (nextMod hN (x μ)).1 = 0 := by dsimp [nextMod]; rw [heq, Nat.mod_self]
      rw [hm]
      unfold circleDist
      refine (min_le_right _ _).trans ?_
      have hdiff : |(0 : ℕ) / (N : ℝ) - ((x μ).1 : ℝ) / (N : ℝ)| = ((x μ).1 : ℝ) / (N : ℝ) := by
        simp [abs_of_nonneg (div_nonneg (Nat.cast_nonneg _) hNp.le)]
      rw [hdiff]
      have hx : ((x μ).1 : ℝ) + 1 = (N : ℝ) := by exact_mod_cast heq
      have : 1 - ((x μ).1 : ℝ) / (N : ℝ) = 1 / (N : ℝ) := by
        field_simp [hNp.ne']; linarith
      linarith
  calc G.w μ * circleDist _ _
      ≤ G.w μ * (1 / (N : ℝ)) := mul_le_mul_of_nonneg_left hcd (G.w_pos μ).le
    _ = G.w μ / (N : ℝ) := by ring

/-- **Main 4D Noncommutative Interpolation Theorem**: if `L_N^NC(F) ≤ 1`, then
`ℐ_N(F)` is **exact 1-Lipschitz** on ALL of `[0, 1)⁴` with respect to `d_w`. -/
theorem opNorm_interp4D_lip (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    {F : NCStageAlg N} (hF : ncStageLipNorm G hN F ≤ 1)
    {u v : Fin 4 → ℝ}
    (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ < 1)
    (hv0 : ∀ μ, 0 ≤ v μ) (hv1 : ∀ μ, v μ < 1) :
    Mat2.opNorm (interp4D hN F u - interp4D hN F v) ≤ G.curvedDist u v := by
  have hstep : ∀ (x : GridSite N) (μ : Fin 4),
      Mat2.opNorm (F (Function.update x μ (nextMod hN (x μ))) - F x) ≤ G.w μ / (N : ℝ) := by
    intro x μ
    calc Mat2.opNorm (F (Function.update x μ (nextMod hN (x μ))) - F x)
        ≤ ncStageLipNorm G hN F *
          G.curvedDist (embedGrid N (Function.update x μ (nextMod hN (x μ)))) (embedGrid N x) :=
          ncStageLipNorm_diff_le G hN F _ _
      _ ≤ 1 * G.curvedDist (embedGrid N (Function.update x μ (nextMod hN (x μ)))) (embedGrid N x) :=
          mul_le_mul_of_nonneg_right hF (G.curvedDist_nonneg
            (embedGrid_nonneg _) (fun ν => (embedGrid_lt_one hN _ ν).le)
            (embedGrid_nonneg _) (fun ν => (embedGrid_lt_one hN _ ν).le))
      _ ≤ G.w μ / (N : ℝ) := by rw [one_mul]; exact curvedDist_step_le G hN x μ
  -- Coordinate-0 change: (u0, u1, u2, u3) -> (v0, u1, u2, u3)
  have h0 : Mat2.opNorm (interp4D hN F ![u 0, u 1, u 2, u 3] -
      interp4D hN F ![v 0, u 1, u 2, u 3]) ≤ G.w 0 * circleDist (u 0) (v 0) := by
    unfold interp4D
    refine opNorm_interp1D_lip hN (G.w_pos 0).le (fun i0 => ?_) (hu0 0) (hu1 0) (hv0 0) (hv1 0)
    unfold interpAxis1
    refine opNorm_interp1D_sub_le hN _ _ (fun i1 => ?_) (hu0 1) (hu1 1)
    unfold interpAxis2
    refine opNorm_interp1D_sub_le hN _ _ (fun i2 => ?_) (hu0 2) (hu1 2)
    unfold interpAxis3
    refine opNorm_interp1D_sub_le hN _ _ (fun i3 => ?_) (hu0 3) (hu1 3)
    have hupd : Function.update ![i0, i1, i2, i3] 0 (nextMod hN i0) =
        ![nextMod hN i0, i1, i2, i3] := by funext μ; fin_cases μ <;> rfl
    simpa [hupd] using hstep ![i0, i1, i2, i3] 0
  -- Coordinate-1 change: (v0, u1, u2, u3) -> (v0, v1, u2, u3)
  have h1 : Mat2.opNorm (interp4D hN F ![v 0, u 1, u 2, u 3] -
      interp4D hN F ![v 0, v 1, u 2, u 3]) ≤ G.w 1 * circleDist (u 1) (v 1) := by
    unfold interp4D
    refine opNorm_interp1D_sub_le hN _ _ (fun i0 => ?_) (hv0 0) (hv1 0)
    unfold interpAxis1
    refine opNorm_interp1D_lip hN (G.w_pos 1).le (fun i1 => ?_) (hu0 1) (hu1 1) (hv0 1) (hv1 1)
    unfold interpAxis2
    refine opNorm_interp1D_sub_le hN _ _ (fun i2 => ?_) (hu0 2) (hu1 2)
    unfold interpAxis3
    refine opNorm_interp1D_sub_le hN _ _ (fun i3 => ?_) (hu0 3) (hu1 3)
    have hupd : Function.update ![i0, i1, i2, i3] 1 (nextMod hN i1) =
        ![i0, nextMod hN i1, i2, i3] := by funext μ; fin_cases μ <;> rfl
    simpa [hupd] using hstep ![i0, i1, i2, i3] 1
  -- Coordinate-2 change: (v0, v1, u2, u3) -> (v0, v1, v2, u3)
  have h2 : Mat2.opNorm (interp4D hN F ![v 0, v 1, u 2, u 3] -
      interp4D hN F ![v 0, v 1, v 2, u 3]) ≤ G.w 2 * circleDist (u 2) (v 2) := by
    unfold interp4D
    refine opNorm_interp1D_sub_le hN _ _ (fun i0 => ?_) (hv0 0) (hv1 0)
    unfold interpAxis1
    refine opNorm_interp1D_sub_le hN _ _ (fun i1 => ?_) (hv0 1) (hv1 1)
    unfold interpAxis2
    refine opNorm_interp1D_lip hN (G.w_pos 2).le (fun i2 => ?_) (hu0 2) (hu1 2) (hv0 2) (hv1 2)
    unfold interpAxis3
    refine opNorm_interp1D_sub_le hN _ _ (fun i3 => ?_) (hu0 3) (hu1 3)
    have hupd : Function.update ![i0, i1, i2, i3] 2 (nextMod hN i2) =
        ![i0, i1, nextMod hN i2, i3] := by funext μ; fin_cases μ <;> rfl
    simpa [hupd] using hstep ![i0, i1, i2, i3] 2
  -- Coordinate-3 change: (v0, v1, v2, u3) -> (v0, v1, v2, v3)
  have h3 : Mat2.opNorm (interp4D hN F ![v 0, v 1, v 2, u 3] -
      interp4D hN F ![v 0, v 1, v 2, v 3]) ≤ G.w 3 * circleDist (u 3) (v 3) := by
    unfold interp4D
    refine opNorm_interp1D_sub_le hN _ _ (fun i0 => ?_) (hv0 0) (hv1 0)
    unfold interpAxis1
    refine opNorm_interp1D_sub_le hN _ _ (fun i1 => ?_) (hv0 1) (hv1 1)
    unfold interpAxis2
    refine opNorm_interp1D_sub_le hN _ _ (fun i2 => ?_) (hv0 2) (hv1 2)
    unfold interpAxis3
    refine opNorm_interp1D_lip hN (G.w_pos 3).le (fun i3 => ?_) (hu0 3) (hu1 3) (hv0 3) (hv1 3)
    have hupd : Function.update ![i0, i1, i2, i3] 3 (nextMod hN i3) =
        ![i0, i1, i2, nextMod hN i3] := by funext μ; fin_cases μ <;> rfl
    simpa [hupd] using hstep ![i0, i1, i2, i3] 3
  have hu_eq : u = ![u 0, u 1, u 2, u 3] := by funext μ; fin_cases μ <;> rfl
  have hv_eq : v = ![v 0, v 1, v 2, v 3] := by funext μ; fin_cases μ <;> rfl
  rw [hu_eq, hv_eq]
  have hsum : G.curvedDist ![u 0, u 1, u 2, u 3] ![v 0, v 1, v 2, v 3] =
      G.w 0 * circleDist (u 0) (v 0) + G.w 1 * circleDist (u 1) (v 1) +
      G.w 2 * circleDist (u 2) (v 2) + G.w 3 * circleDist (u 3) (v 3) := by
    unfold CurvedFiberGeometry.curvedDist
    simp [Fin.sum_univ_four]
  rw [hsum]
  have ht1 := Mat2.opNorm_sub_le (interp4D hN F ![u 0, u 1, u 2, u 3])
    (interp4D hN F ![v 0, u 1, u 2, u 3]) (interp4D hN F ![v 0, v 1, v 2, v 3])
  have ht2 := Mat2.opNorm_sub_le (interp4D hN F ![v 0, u 1, u 2, u 3])
    (interp4D hN F ![v 0, v 1, u 2, u 3]) (interp4D hN F ![v 0, v 1, v 2, v 3])
  have ht3 := Mat2.opNorm_sub_le (interp4D hN F ![v 0, v 1, u 2, u 3])
    (interp4D hN F ![v 0, v 1, v 2, u 3]) (interp4D hN F ![v 0, v 1, v 2, v 3])
  linarith

/-! ### 6. Genuine Noncommutative Latrémolière Tunnels and Infimum Propinquity -/

/-- State on the noncommutative product tunnel algebra `D = A_N^NC × A_M^NC`. -/
structure NCTunnelState {N M : ℕ} (hN : 0 < N) (hM : 0 < M) where
  eval : NCStageAlg N → NCStageAlg M → ℝ
  eval_add : ∀ F₁ F₂ H₁ H₂,
    eval (fun x => F₁ x + F₂ x) (fun y => H₁ y + H₂ y) = eval F₁ H₁ + eval F₂ H₂
  eval_smul : ∀ c F H, eval (fun x => c • F x) (fun y => c • H y) = c * eval F H
  eval_one : eval (fun _ => 1) (fun _ => 1) = 1
  eval_bound : ∀ F H, |eval F H| ≤ max (ncSupNorm hN F) (ncSupNorm hM H)

namespace NCTunnelState

theorem eval_sub {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (ρ : NCTunnelState hN hM)
    (F₁ F₂ : NCStageAlg N) (H₁ H₂ : NCStageAlg M) :
    ρ.eval (fun x => F₁ x - F₂ x) (fun y => H₁ y - H₂ y) = ρ.eval F₁ H₁ - ρ.eval F₂ H₂ := by
  have h1 : (fun x => F₁ x - F₂ x) = (fun x => F₁ x + (-1 : ℝ) • F₂ x) := by
    funext x; ext <;> simp <;> ring
  have h2 : (fun y => H₁ y - H₂ y) = (fun y => H₁ y + (-1 : ℝ) • H₂ y) := by
    funext y; ext <;> simp <;> ring
  rw [h1, h2, ρ.eval_add, ρ.eval_smul]
  ring

end NCTunnelState

/-- Genuine **noncommutative Latrémolière admissible tunnel** between
`(A_N^NC, L_N^NC)` and `(A_M^NC, L_M^NC)` on `D = A_N^NC × A_M^NC`. -/
structure NCAdmissibleTunnel (G : CurvedFiberGeometry) {N M : ℕ} (hN : 0 < N) (hM : 0 < M) where
  L_D : NCStageAlg N → NCStageAlg M → ℝ
  L_D_nonneg : ∀ F H, 0 ≤ L_D F H
  L_D_leibniz : ∀ F₁ F₂ H₁ H₂,
    L_D (fun x => F₁ x * F₂ x) (fun y => H₁ y * H₂ y) ≤
      max (ncSupNorm hN F₁) (ncSupNorm hM H₁) * L_D F₂ H₂ +
      L_D F₁ H₁ * max (ncSupNorm hN F₂) (ncSupNorm hM H₂)
  /-- Exact quotient Lip-norm property for `π₁ : D → A_N^NC`. -/
  quotient_left_le : ∀ F H, ncStageLipNorm G hN F ≤ L_D F H
  quotient_left_lift : ∀ F, ncStageLipNorm G hN F ≤ 1 → ∃ H, L_D F H ≤ 1
  /-- Exact quotient Lip-norm property for `π₂ : D → A_M^NC`. -/
  quotient_right_le : ∀ F H, ncStageLipNorm G hM H ≤ L_D F H
  quotient_right_lift : ∀ H, ncStageLipNorm G hM H ≤ 1 → ∃ F, L_D F H ≤ 1
  /-- Tunnel extent `χ(τ) ≥ 0`: Hausdorff distance in `𝒮(D)` from `π₁*(𝒮(A_N^NC))` and
  `π₂*(𝒮(A_M^NC))` to all of `𝒮(D)`. -/
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  extent_left : ∀ ρ : NCTunnelState hN hM, ∃ φ : NCState hN,
    ∀ F H, L_D F H ≤ 1 → |ρ.eval F H - φ.eval F| ≤ extent
  extent_right : ∀ ρ : NCTunnelState hN hM, ∃ ψ : NCState hM,
    ∀ F H, L_D F H ≤ 1 → |ρ.eval F H - ψ.eval H| ≤ extent

/-- Cross-stage slope for the noncommutative tunnel Lip-norm `L_D^ε`. -/
def ncCrossSlope (G : CurvedFiberGeometry) {N M : ℕ} (ε : ℝ)
    (F : NCStageAlg N) (H : NCStageAlg M) (p : GridSite N × GridSite M) : ℝ :=
  Mat2.opNorm (F p.1 - H p.2) / (G.curvedDist (embedGrid N p.1) (embedGrid M p.2) + ε)

/-- Explicit noncommutative tunnel Lip-norm `L_D^ε(F, H)`. -/
def ncTunnelLipNorm (G : CurvedFiberGeometry) {N M : ℕ} (hN : 0 < N) (hM : 0 < M)
    (ε : ℝ) (F : NCStageAlg N) (H : NCStageAlg M) : ℝ :=
  haveI : Nonempty (GridSite N) := gridSite_nonempty hN
  haveI : Nonempty (GridSite M) := gridSite_nonempty hM
  max (max (ncStageLipNorm G hN F) (ncStageLipNorm G hM H))
    (Finset.univ.sup' Finset.univ_nonempty (ncCrossSlope G ε F H))

/-- Nearest grid site in `GridSite N` to any point `u ∈ [0, 1)⁴` in `d_w`, within `W / (2 N)`. -/
theorem exists_nearest_grid_curved (G : CurvedFiberGeometry) {N : ℕ} (hN : 0 < N)
    (u : Fin 4 → ℝ) (hu0 : ∀ μ, 0 ≤ u μ) (hu1 : ∀ μ, u μ < 1) :
    ∃ x : GridSite N, G.curvedDist (embedGrid N x) u ≤ G.totalWeight / (2 * (N : ℝ)) := by
  have h1d : ∀ μ : Fin 4, ∃ j : Fin N, circleDist ((j.1 : ℝ) / (N : ℝ)) (u μ) ≤ 1 / (2 * (N : ℝ)) := by
    intro μ
    have h := exists_nearest_grid_1d hN (hu0 μ) (hu1 μ)
    rcases h with ⟨j, hj⟩
    exact ⟨j, by rw [circleDist_symm]; exact hj⟩
  choose x hx using h1d
  refine ⟨x, ?_⟩
  unfold CurvedFiberGeometry.curvedDist CurvedFiberGeometry.totalWeight embedGrid
  calc ∑ μ : Fin 4, G.w μ * circleDist ((x μ).1 / (N : ℝ)) (u μ)
      ≤ ∑ μ : Fin 4, G.w μ * (1 / (2 * (N : ℝ))) :=
        Finset.sum_le_sum fun μ _ => mul_le_mul_of_nonneg_left (hx μ) (G.w_pos μ).le
    _ = (∑ μ : Fin 4, G.w μ) * (1 / (2 * (N : ℝ))) := by rw [← Finset.sum_mul]
    _ = (∑ μ : Fin 4, G.w μ) / (2 * (N : ℝ)) := by ring

/-- **Explicit Noncommutative Latrémolière Tunnel Construction** for any `N, M > 0` and `ε > 0`,
with extent `max(W / (2 N), W / (2 M)) + ε`. -/
def constructNCTunnel (G : CurvedFiberGeometry) {N M : ℕ} (hN : 0 < N) (hM : 0 < M)
    (ε : ℝ) (hε : 0 < ε) : NCAdmissibleTunnel G hN hM where
  L_D := ncTunnelLipNorm G hN hM ε
  L_D_nonneg F H :=
    le_max_of_le_left (le_max_of_le_left (ncStageLipNorm_nonneg G hN F))
  L_D_leibniz F₁ F₂ H₁ H₂ := by
    haveI : Nonempty (GridSite N) := gridSite_nonempty hN
    haveI : Nonempty (GridSite M) := gridSite_nonempty hM
    set M1 := max (ncSupNorm hN F₁) (ncSupNorm hM H₁)
    set M2 := max (ncSupNorm hN F₂) (ncSupNorm hM H₂)
    set L1 := ncTunnelLipNorm G hN hM ε F₁ H₁
    set L2 := ncTunnelLipNorm G hN hM ε F₂ H₂
    have hM1_nonneg : 0 ≤ M1 := le_max_of_le_left (ncSupNorm_nonneg hN F₁)
    have hM2_nonneg : 0 ≤ M2 := le_max_of_le_left (ncSupNorm_nonneg hN F₂)
    have hL1_nonneg : 0 ≤ L1 :=
      le_max_of_le_left (le_max_of_le_left (ncStageLipNorm_nonneg G hN F₁))
    have hL2_nonneg : 0 ≤ L2 :=
      le_max_of_le_left (le_max_of_le_left (ncStageLipNorm_nonneg G hN F₂))
    unfold ncTunnelLipNorm
    refine max_le (max_le ?_ ?_) ?_
    · calc ncStageLipNorm G hN (fun x => F₁ x * F₂ x)
          ≤ ncSupNorm hN F₁ * ncStageLipNorm G hN F₂ +
            ncStageLipNorm G hN F₁ * ncSupNorm hN F₂ := ncStageLipNorm_mul_le G hN F₁ F₂
        _ ≤ M1 * L2 + L1 * M2 :=
            add_le_add
              (mul_le_mul (le_max_left _ _)
                ((le_max_left _ _).trans (le_max_left _ _))
                (ncStageLipNorm_nonneg G hN F₂) hM1_nonneg)
              (mul_le_mul ((le_max_left _ _).trans (le_max_left _ _))
                (le_max_left _ _) (ncSupNorm_nonneg hN F₂) hL1_nonneg)
    · calc ncStageLipNorm G hM (fun y => H₁ y * H₂ y)
          ≤ ncSupNorm hM H₁ * ncStageLipNorm G hM H₂ +
            ncStageLipNorm G hM H₁ * ncSupNorm hM H₂ := ncStageLipNorm_mul_le G hM H₁ H₂
        _ ≤ M1 * L2 + L1 * M2 :=
            add_le_add
              (mul_le_mul (le_max_right _ _)
                ((le_max_right _ _).trans (le_max_left _ _))
                (ncStageLipNorm_nonneg G hM H₂) hM1_nonneg)
              (mul_le_mul ((le_max_right _ _).trans (le_max_left _ _))
                (le_max_right _ _) (ncSupNorm_nonneg hM H₂) hL1_nonneg)
    · rw [Finset.sup'_le_iff]
      intro ⟨x, y⟩ _
      unfold ncCrossSlope
      have hden : 0 < G.curvedDist (embedGrid N x) (embedGrid M y) + ε := by
        have hd := G.curvedDist_nonneg
          (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
          (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hM y μ).le)
        linarith
      rw [div_le_iff₀ hden]
      have hsplit : F₁ x * F₂ x - H₁ y * H₂ y =
          F₁ x * (F₂ x - H₂ y) + (F₁ x - H₁ y) * H₂ y := by
        ext <;> simp <;> ring
      have hc1 : Mat2.opNorm (F₁ x - H₁ y) ≤
          L1 * (G.curvedDist (embedGrid N x) (embedGrid M y) + ε) :=
        (div_le_iff₀ hden).mp ((Finset.le_sup' (ncCrossSlope G ε F₁ H₁)
          (Finset.mem_univ (x, y))).trans (le_max_right _ _))
      have hc2 : Mat2.opNorm (F₂ x - H₂ y) ≤
          L2 * (G.curvedDist (embedGrid N x) (embedGrid M y) + ε) :=
        (div_le_iff₀ hden).mp ((Finset.le_sup' (ncCrossSlope G ε F₂ H₂)
          (Finset.mem_univ (x, y))).trans (le_max_right _ _))
      rw [hsplit]
      calc Mat2.opNorm (F₁ x * (F₂ x - H₂ y) + (F₁ x - H₁ y) * H₂ y)
          ≤ Mat2.opNorm (F₁ x * (F₂ x - H₂ y)) + Mat2.opNorm ((F₁ x - H₁ y) * H₂ y) :=
            Mat2.opNorm_add_le _ _
        _ ≤ Mat2.opNorm (F₁ x) * Mat2.opNorm (F₂ x - H₂ y) +
            Mat2.opNorm (F₁ x - H₁ y) * Mat2.opNorm (H₂ y) :=
            add_le_add (Mat2.opNorm_mul_le _ _) (Mat2.opNorm_mul_le _ _)
        _ ≤ M1 * (L2 * (G.curvedDist (embedGrid N x) (embedGrid M y) + ε)) +
            (L1 * (G.curvedDist (embedGrid N x) (embedGrid M y) + ε)) * M2 :=
            add_le_add
              (mul_le_mul ((opNorm_le_ncSupNorm hN F₁ x).trans (le_max_left _ _)) hc2
                (Mat2.opNorm_nonneg _) hM1_nonneg)
              (mul_le_mul hc1 ((opNorm_le_ncSupNorm hM H₂ y).trans (le_max_right _ _))
                (Mat2.opNorm_nonneg _) (mul_nonneg hL1_nonneg hden.le))
        _ = (M1 * L2 + L1 * M2) * (G.curvedDist (embedGrid N x) (embedGrid M y) + ε) := by ring
  quotient_left_le F H := (le_max_left _ _).trans (le_max_left _ _)
  quotient_left_lift F hF := by
    -- Lift `F ∈ A_N^NC` to `H(y) := ℐ_N(F)(ι_M(y)) ∈ A_M^NC` via UCP 4D multilinear interpolation!
    let H : NCStageAlg M := fun y => interp4D hN F (embedGrid M y)
    refine ⟨H, ?_⟩
    haveI : Nonempty (GridSite N) := gridSite_nonempty hN
    haveI : Nonempty (GridSite M) := gridSite_nonempty hM
    unfold ncTunnelLipNorm
    refine max_le (max_le hF ?_) ?_
    · rw [ncStageLipNorm_le_iff G hM zero_le_one]
      refine ⟨fun y₁ y₂ => ?_, fun y => ?_⟩
      · rw [one_mul]
        exact opNorm_interp4D_lip G hN hF
          (embedGrid_nonneg y₁) (embedGrid_lt_one hM y₁)
          (embedGrid_nonneg y₂) (embedGrid_lt_one hM y₂)
      · have hfib : ∀ x, Mat2.fiberLip (F x) ≤ 1 / G.gamma := fun x =>
          (le_div_iff₀ G.gamma_pos).mpr (by linarith [ncStageLipNorm_fiber_le G hN F x])
        have hle := fiberLip_interp4D_le hN hfib (embedGrid_nonneg y) (embedGrid_lt_one hM y)
        exact (le_div_iff₀ G.gamma_pos).mp hle |> fun h => by linarith
    · rw [Finset.sup'_le_iff]
      intro ⟨x, y⟩ _
      unfold ncCrossSlope
      have hden : 0 < G.curvedDist (embedGrid N x) (embedGrid M y) + ε := by
        have hd := G.curvedDist_nonneg
          (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
          (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hM y μ).le)
        linarith
      rw [div_le_iff₀ hden, one_mul]
      have hfx : F x = interp4D hN F (embedGrid N x) := (interp4D_grid hN F x).symm
      rw [hfx]
      have hlip := opNorm_interp4D_lip G hN hF
        (embedGrid_nonneg x) (embedGrid_lt_one hN x)
        (embedGrid_nonneg y) (embedGrid_lt_one hM y)
      linarith
  quotient_right_le F H := (le_max_right _ _).trans (le_max_left _ _)
  quotient_right_lift H hH := by
    -- Symmetric UCP 4D multilinear lift `F(x) := ℐ_M(H)(ι_N(x)) ∈ A_N^NC`!
    let F : NCStageAlg N := fun x => interp4D hM H (embedGrid N x)
    refine ⟨F, ?_⟩
    haveI : Nonempty (GridSite N) := gridSite_nonempty hN
    haveI : Nonempty (GridSite M) := gridSite_nonempty hM
    unfold ncTunnelLipNorm
    refine max_le (max_le ?_ hH) ?_
    · rw [ncStageLipNorm_le_iff G hN zero_le_one]
      refine ⟨fun x₁ x₂ => ?_, fun x => ?_⟩
      · rw [one_mul]
        exact opNorm_interp4D_lip G hM hH
          (embedGrid_nonneg x₁) (embedGrid_lt_one hN x₁)
          (embedGrid_nonneg x₂) (embedGrid_lt_one hN x₂)
      · have hfib : ∀ y, Mat2.fiberLip (H y) ≤ 1 / G.gamma := fun y =>
          (le_div_iff₀ G.gamma_pos).mpr (by linarith [ncStageLipNorm_fiber_le G hM H y])
        have hle := fiberLip_interp4D_le hM hfib (embedGrid_nonneg x) (embedGrid_lt_one hN x)
        exact (le_div_iff₀ G.gamma_pos).mp hle |> fun h => by linarith
    · rw [Finset.sup'_le_iff]
      intro ⟨x, y⟩ _
      unfold ncCrossSlope
      have hden : 0 < G.curvedDist (embedGrid N x) (embedGrid M y) + ε := by
        have hd := G.curvedDist_nonneg
          (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
          (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hM y μ).le)
        linarith
      rw [div_le_iff₀ hden, one_mul]
      have hhy : H y = interp4D hM H (embedGrid M y) := (interp4D_grid hM H y).symm
      rw [hhy]
      have hlip := opNorm_interp4D_lip G hM hH
        (embedGrid_nonneg x) (embedGrid_lt_one hN x)
        (embedGrid_nonneg y) (embedGrid_lt_one hM y)
      linarith
  extent := max (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ))) + ε
  extent_nonneg := by
    have h1 : 0 ≤ G.totalWeight / (2 * (N : ℝ)) :=
      div_nonneg G.totalWeight_pos.le (by positivity)
    linarith [le_max_left (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ)))]
  extent_left ρ := by
    -- Pullback matrix state `φ(F) := ρ(F, F ∘ p)` where `p : X_M → X_N` is nearest neighbor.
    have hp_ex : ∀ y : GridSite M, ∃ x : GridSite N,
        G.curvedDist (embedGrid N x) (embedGrid M y) ≤ G.totalWeight / (2 * (N : ℝ)) :=
      fun y => exists_nearest_grid_curved G hN (embedGrid M y)
        (embedGrid_nonneg y) (embedGrid_lt_one hM y)
    choose p hp using hp_ex
    let φ : NCState hN := {
      eval := fun F => ρ.eval F (fun y => F (p y))
      eval_add := fun F₁ F₂ => ρ.eval_add F₁ F₂ (fun y => F₁ (p y)) (fun y => F₂ (p y))
      eval_smul := fun c F => ρ.eval_smul c F (fun y => F (p y))
      eval_one := ρ.eval_one
      eval_bound := fun F => by
        have hcomp : ncSupNorm hM (fun y => F (p y)) ≤ ncSupNorm hN F :=
          (ncSupNorm_le_iff hM).mpr fun y => opNorm_le_ncSupNorm hN F (p y)
        exact (ρ.eval_bound F (fun y => F (p y))).trans (max_le le_rfl hcomp)
    }
    refine ⟨φ, fun F H hFH => ?_⟩
    have hsub : ρ.eval F H - φ.eval F =
        ρ.eval (fun _ => 0) (fun y => H y - F (p y)) := by
      have h1 : (fun x : GridSite N => F x - F x) = (fun _ => (0 : Mat2)) := by
        funext x; ext <;> simp
      have h := ρ.eval_sub F F H (fun y => F (p y))
      rw [h1] at h
      exact h.symm
    rw [hsub]
    have h0 : ncSupNorm hN (fun _ => (0 : Mat2)) = 0 := by
      apply le_antisymm _ (ncSupNorm_nonneg hN _)
      rw [ncSupNorm_le_iff hN]; intro _; simp [Mat2.opNorm_zero]
    have hbound : ncSupNorm hM (fun y => H y - F (p y)) ≤ G.totalWeight / (2 * (N : ℝ)) + ε := by
      rw [ncSupNorm_le_iff hM]
      intro y
      haveI : Nonempty (GridSite N) := gridSite_nonempty hN
      haveI : Nonempty (GridSite M) := gridSite_nonempty hM
      have hden : 0 < G.curvedDist (embedGrid N (p y)) (embedGrid M y) + ε := by
        have hd := G.curvedDist_nonneg
          (embedGrid_nonneg (p y)) (fun μ => (embedGrid_lt_one hN (p y) μ).le)
          (embedGrid_nonneg y) (fun μ => (embedGrid_lt_one hM y μ).le)
        linarith
      have hcs : ncCrossSlope G ε F H (p y, y) ≤ 1 :=
        ((Finset.le_sup' (ncCrossSlope G ε F H) (Finset.mem_univ (p y, y))).trans
          (le_max_right _ _)).trans hFH
      have hdiff : Mat2.opNorm (F (p y) - H y) ≤
          G.curvedDist (embedGrid N (p y)) (embedGrid M y) + ε := by
        have := (div_le_iff₀ hden).mp hcs
        linarith
      rw [Mat2.opNorm_sub_comm] at hdiff
      linarith [hp y]
    calc |ρ.eval (fun _ => 0) (fun y => H y - F (p y))|
        ≤ max (ncSupNorm hN (fun _ => 0)) (ncSupNorm hM (fun y => H y - F (p y))) :=
          ρ.eval_bound _ _
      _ = ncSupNorm hM (fun y => H y - F (p y)) := by
          rw [h0, max_eq_right (ncSupNorm_nonneg hM _)]
      _ ≤ G.totalWeight / (2 * (N : ℝ)) + ε := hbound
      _ ≤ max (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ))) + ε := by
          linarith [le_max_left (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ)))]
  extent_right ρ := by
    have hq_ex : ∀ x : GridSite N, ∃ y : GridSite M,
        G.curvedDist (embedGrid M y) (embedGrid N x) ≤ G.totalWeight / (2 * (M : ℝ)) :=
      fun x => exists_nearest_grid_curved G hM (embedGrid N x)
        (embedGrid_nonneg x) (embedGrid_lt_one hN x)
    choose q hq using hq_ex
    let ψ : NCState hM := {
      eval := fun H => ρ.eval (fun x => H (q x)) H
      eval_add := fun H₁ H₂ => ρ.eval_add (fun x => H₁ (q x)) (fun x => H₂ (q x)) H₁ H₂
      eval_smul := fun c H => ρ.eval_smul c (fun x => H (q x)) H
      eval_one := ρ.eval_one
      eval_bound := fun H => by
        have hcomp : ncSupNorm hN (fun x => H (q x)) ≤ ncSupNorm hM H :=
          (ncSupNorm_le_iff hN).mpr fun x => opNorm_le_ncSupNorm hM H (q x)
        exact (ρ.eval_bound (fun x => H (q x)) H).trans (max_le hcomp le_rfl)
    }
    refine ⟨ψ, fun F H hFH => ?_⟩
    have hsub : ρ.eval F H - ψ.eval H =
        ρ.eval (fun x => F x - H (q x)) (fun _ => 0) := by
      have h1 : (fun y : GridSite M => H y - H y) = (fun _ => (0 : Mat2)) := by
        funext y; ext <;> simp
      have h := ρ.eval_sub F (fun x => H (q x)) H H
      rw [h1] at h
      exact h.symm
    rw [hsub]
    have h0 : ncSupNorm hM (fun _ => (0 : Mat2)) = 0 := by
      apply le_antisymm _ (ncSupNorm_nonneg hM _)
      rw [ncSupNorm_le_iff hM]; intro _; simp [Mat2.opNorm_zero]
    have hbound : ncSupNorm hN (fun x => F x - H (q x)) ≤ G.totalWeight / (2 * (M : ℝ)) + ε := by
      rw [ncSupNorm_le_iff hN]
      intro x
      haveI : Nonempty (GridSite N) := gridSite_nonempty hN
      haveI : Nonempty (GridSite M) := gridSite_nonempty hM
      have hden : 0 < G.curvedDist (embedGrid N x) (embedGrid M (q x)) + ε := by
        have hd := G.curvedDist_nonneg
          (embedGrid_nonneg x) (fun μ => (embedGrid_lt_one hN x μ).le)
          (embedGrid_nonneg (q x)) (fun μ => (embedGrid_lt_one hM (q x) μ).le)
        linarith
      have hcs : ncCrossSlope G ε F H (x, q x) ≤ 1 :=
        ((Finset.le_sup' (ncCrossSlope G ε F H) (Finset.mem_univ (x, q x))).trans
          (le_max_right _ _)).trans hFH
      have hdiff : Mat2.opNorm (F x - H (q x)) ≤
          G.curvedDist (embedGrid N x) (embedGrid M (q x)) + ε := by
        have := (div_le_iff₀ hden).mp hcs
        linarith
      rw [G.curvedDist_symm] at hdiff
      linarith [hq x]
    calc |ρ.eval (fun x => F x - H (q x)) (fun _ => 0)|
        ≤ max (ncSupNorm hN (fun x => F x - H (q x))) (ncSupNorm hM (fun _ => 0)) :=
          ρ.eval_bound _ _
      _ = ncSupNorm hN (fun x => F x - H (q x)) := by
          rw [h0, max_eq_left (ncSupNorm_nonneg hN _)]
      _ ≤ G.totalWeight / (2 * (M : ℝ)) + ε := hbound
      _ ≤ max (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ))) + ε := by
          linarith [le_max_right (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ)))]

/-- **Genuine Infimum-over-Tunnels Noncommutative Latrémolière Propinquity**:
`Λ^NC(A_N^NC, A_M^NC) := inf { χ(τ) : τ an admissible noncommutative tunnel }`. -/
def ncLatremolierePropinquity (G : CurvedFiberGeometry) {N M : ℕ}
    (hN : 0 < N) (hM : 0 < M) : ℝ :=
  sInf {r : ℝ | ∃ τ : NCAdmissibleTunnel G hN hM, r = τ.extent}

theorem ncLatremolierePropinquity_nonneg (G : CurvedFiberGeometry) {N M : ℕ}
    (hN : 0 < N) (hM : 0 < M) :
    0 ≤ ncLatremolierePropinquity G hN hM := by
  refine Real.sInf_nonneg ?_
  rintro r ⟨τ, rfl⟩
  exact τ.extent_nonneg

theorem ncLatremolierePropinquity_le_of_tunnel (G : CurvedFiberGeometry) {N M : ℕ}
    (hN : 0 < N) (hM : 0 < M) (τ : NCAdmissibleTunnel G hN hM) :
    ncLatremolierePropinquity G hN hM ≤ τ.extent := by
  refine csInf_le ⟨0, ?_⟩ ⟨τ, rfl⟩
  rintro r ⟨τ', rfl⟩
  exact τ'.extent_nonneg

/-- **Main Noncommutative Curved Dirac-Fiber Propinquity Theorem**:
`Λ^NC(A_N^NC, A_M^NC) ≤ max(W / (2 N), W / (2 M))`. -/
theorem nc_latremoliere_propinquity_le (G : CurvedFiberGeometry) {N M : ℕ}
    (hN : 0 < N) (hM : 0 < M) :
    ncLatremolierePropinquity G hN hM ≤
      max (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ))) := by
  by_contra hlt
  push Not at hlt
  let B := max (G.totalWeight / (2 * (N : ℝ))) (G.totalWeight / (2 * (M : ℝ)))
  let ε := (ncLatremolierePropinquity G hN hM - B) / 2
  have hε : 0 < ε := by dsimp [ε, B]; linarith
  have hτ := ncLatremolierePropinquity_le_of_tunnel G hN hM (constructNCTunnel G hN hM ε hε)
  dsimp only [constructNCTunnel, ε, B] at hτ
  linarith

/-- Golden-step Cauchy propinquity bound on the `N_k = 10^k` curved noncommutative tower:
`Λ^NC(A_{10^k}^NC, A_{10^{k+1}}^NC) ≤ goldenMetricStep (W / 2) k = (W / 2) δ₀^k`. -/
theorem nc_tower_10_golden_step (G : CurvedFiberGeometry) (k : ℕ) :
    ncLatremolierePropinquity G (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1)) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep (G.totalWeight / 2) k := by
  have hle := nc_latremoliere_propinquity_le G
    (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1))
  have hpow : (10 : ℝ) ^ k ≤ (10 : ℝ) ^ (k + 1) := by
    have : (10 : ℝ) ^ (k + 1) = (10 : ℝ) ^ k * 10 := pow_succ _ _
    have hpos : (0 : ℝ) < (10 : ℝ) ^ k := by positivity
    linarith
  have hmax : max (G.totalWeight / (2 * ((10 ^ k : ℕ) : ℝ)))
      (G.totalWeight / (2 * ((10 ^ (k + 1) : ℕ) : ℝ))) =
      G.totalWeight / (2 * ((10 ^ k : ℕ) : ℝ)) := by
    refine max_eq_left ?_
    push_cast
    exact div_le_div_of_nonneg_left G.totalWeight_pos.le (by positivity) (by linarith)
  rw [hmax] at hle
  refine hle.trans ?_
  unfold D0.Bridge.GromovHausdorff.goldenMetricStep
  have hdelta : (1 / 10 : ℝ) ≤ D0.delta0 := by
    rw [D0.delta_phi_cubed]
    have hsqrt : Real.sqrt 5 ≤ 2.24 :=
      Real.sqrt_le_iff.mpr ⟨by norm_num, by norm_num⟩
    have hphi_le : D0.phi ≤ 1.62 := by unfold D0.phi; linarith
    have hphi_pos : (0 : ℝ) < D0.phi := by unfold D0.phi; positivity
    have hcube : 2 * D0.phi ^ 3 ≤ 10 := by nlinarith [sq_nonneg D0.phi]
    exact one_div_le_one_div_of_le (by positivity) hcube
  have hpow_le : (1 / 10 : ℝ) ^ k ≤ D0.delta0 ^ k :=
    pow_le_pow_left₀ (by norm_num) hdelta k
  have hrew : G.totalWeight / (2 * ((10 ^ k : ℕ) : ℝ)) =
      (G.totalWeight / 2) * (1 / 10 : ℝ) ^ k := by
    push_cast; rw [one_div_pow]; ring
  rw [hrew]
  exact mul_le_mul_of_nonneg_left hpow_le (by linarith [G.totalWeight_pos])

/-- **Genuine Noncommutative Curved Dirac-Fiber Inhabitant of
`D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget`** for any curved
anisotropic 4-torus geometry `G` (including `kottlerCurvedGeometry`). -/
def genuineNCDiracPropinquityTarget (G : CurvedFiberGeometry) :
    D0.Bridge.GromovHausdorff.LatremoliereQuantumPropinquityTarget where
  Stage n := NCStageAlg (10 ^ n)
  LipNorm n := ncStageLipNorm G (by positivity : 0 < 10 ^ n)
  lip_nonneg n := ncStageLipNorm_nonneg G (by positivity : 0 < 10 ^ n)
  isRieffelLipNorm :=
    ∀ n : ℕ,
      (∃ F H : NCStageAlg (10 ^ n), (fun x => F x * H x) ≠ (fun x => H x * F x)) ∧
      (∀ F, ncStageLipNorm G (by positivity : 0 < 10 ^ n) F = 0 ↔
        ∃ c, ∀ x, F x = Mat2.scalar c) ∧
      (∀ F H, ncStageLipNorm G (by positivity : 0 < 10 ^ n) (fun x => F x * H x) ≤
        ncSupNorm (by positivity : 0 < 10 ^ n) F *
          ncStageLipNorm G (by positivity : 0 < 10 ^ n) H +
        ncStageLipNorm G (by positivity : 0 < 10 ^ n) F *
          ncSupNorm (by positivity : 0 < 10 ^ n) H) ∧
      (∀ φ ψ : NCState (by positivity : 0 < 10 ^ n),
        ncMkDist G (by positivity : 0 < 10 ^ n) φ ψ = 0 ↔ φ = ψ)
  StateSpace n := NCState (by positivity : 0 < 10 ^ n)
  propinquity m n :=
    ncLatremolierePropinquity G (by positivity : 0 < 10 ^ m) (by positivity : 0 < 10 ^ n)
  propinquity_nonneg m n :=
    ncLatremolierePropinquity_nonneg G (by positivity : 0 < 10 ^ m) (by positivity : 0 < 10 ^ n)
  isActualQuantumPropinquity :=
    ∀ m n : ℕ,
      ncLatremolierePropinquity G (by positivity : 0 < 10 ^ m) (by positivity : 0 < 10 ^ n) ≤
        max (G.totalWeight / (2 * ((10 ^ m : ℕ) : ℝ)))
            (G.totalWeight / (2 * ((10 ^ n : ℕ) : ℝ)))
  stage_step_estimate := ⟨G.totalWeight / 2, nc_tower_10_golden_step G⟩

/-- Proof that the noncommutative curved Dirac-fiber `isRieffelLipNorm` and
`isActualQuantumPropinquity` predicates hold unconditionally for every `G`. -/
theorem genuineNCDiracPropinquityTarget_verified (G : CurvedFiberGeometry) :
    (genuineNCDiracPropinquityTarget G).isRieffelLipNorm ∧
      (genuineNCDiracPropinquityTarget G).isActualQuantumPropinquity := by
  refine ⟨fun n => ⟨ncStage_noncommutative (by positivity : 0 < 10 ^ n),
    ncStageLipNorm_eq_zero_iff G (by positivity : 0 < 10 ^ n),
    ncStageLipNorm_mul_le G (by positivity : 0 < 10 ^ n),
    ncMkDist_eq_zero_iff G (by positivity : 0 < 10 ^ n)⟩,
    fun m n => nc_latremoliere_propinquity_le G
      (by positivity : 0 < 10 ^ m) (by positivity : 0 < 10 ^ n)⟩

/-- Concrete Kottler-inspired curved noncommutative Dirac-fiber propinquity package (`W = 2`). -/
theorem kottler_nc_dirac_propinquity_closed :
    (genuineNCDiracPropinquityTarget CurvedFiberGeometry.kottlerCurvedGeometry).isRieffelLipNorm ∧
    (genuineNCDiracPropinquityTarget CurvedFiberGeometry.kottlerCurvedGeometry).isActualQuantumPropinquity ∧
    (∀ k : ℕ,
      ncLatremolierePropinquity CurvedFiberGeometry.kottlerCurvedGeometry
        (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1)) ≤
        D0.Bridge.GromovHausdorff.goldenMetricStep 1 k) ∧
    (Mat2.opNorm (Mat2.comm Mat2.sigmaZ Mat2.sigmaZ) = 0 ∧ ¬∃ c : ℝ, Mat2.sigmaZ = Mat2.scalar c) := by
  refine ⟨(genuineNCDiracPropinquityTarget_verified _).1,
    (genuineNCDiracPropinquityTarget_verified _).2,
    fun k => ?_,
    Mat2.single_generator_kernel_negative_control⟩
  have h := nc_tower_10_golden_step CurvedFiberGeometry.kottlerCurvedGeometry k
  rw [CurvedFiberGeometry.kottlerCurvedGeometry_totalWeight] at h
  norm_num at h
  exact h

end

end D0.Condensed.NoncommutativeDiracPropinquity
