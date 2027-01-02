import Mathlib.Analysis.InnerProductSpace.Basic
import Mathlib.Tactic

/-!
# Inductive Spectral Triple Tower & Isometric Transfer-Operator Power Dilation (`U J = J P`)

Directly attacks two `OPEN` `PROOF-TARGET` claims in `02_REGISTRY/OPEN_PROOF_TARGETS_AUDIT.md`:
- `D0-INDUCTIVE-SPECTRAL-TRIPLE-OWNER-001` (`BOOK_07/02 §02.15.2`)
- `D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001` (`BOOK_02 §02.15.5`)

Constructs and proves:
1. **Isometric Intertwining Spectral Tower (`InductiveDiracTower`)**:
   A sequence of complex inner-product spaces `(H n, D n)` linked by isometric linear embeddings
   `J n : H n →ₗ[ℂ] H (n + 1)` intertwining the Dirac operators `D (n + 1) (J n x) = J n (D n x)`.
   Proves that multi-step composite embeddings `towerEmbed T n k : H n →ₗ[ℂ] H (n + k)` are exact
   isometries (`towerEmbed_inner`, `towerEmbed_norm`) intertwining `D` (`towerEmbed_intertwines_dirac`).

2. **Exact Inductive Spectral & Commutator Lip-Norm Preservation**:
   - Proves that every eigenvalue `λ` of `D n` persists identically at all finer stages `n + k`
     (`tower_preserves_eigenvalue`).
   - Proves **exact commutator intertwining** (`inductive_commutator_intertwining`) and **exact
     norm preservation** (`inductive_commutator_norm_preserved`) for lifted observables
     `A' = J A J*`: `‖[D_{n+1}, J A J*](J x)‖ = ‖[D_n, A] x‖`.

3. **Exact Transfer-Operator Power Dilation (`U J = J P`)**:
   Given a physical transfer operator `P : H₀ →ₗ[ℂ] H₀`, lifted evolution `U : H →ₗ[ℂ] H`, and
   isometric embedding `J : H₀ →ₗ[ℂ] H` with left-inverse adjoint `J*` (`J* ∘ J = id`) satisfying
   `U ∘ J = J ∘ P`, proves for ALL `k : ℕ`:
   - `U^[k] (J x) = J (P^[k] x)` (`transfer_lift_iterate_intertwine`),
   - `P^[k] x = J* (U^[k] (J x))` (`transfer_lift_power_dilation`),
   - exact observable expectation preservation `⟨J x, (J O J*) (U^[k] (J y))⟩ = ⟨x, O (P^[k] y)⟩`
     (`transfer_lift_observable_expectation_preserved`).

Epistemic boundary: `GR_closed=false`. This module proves the general Hilbert-space inductive
tower and transfer-lift theorems; constructing the concrete physical D0 transfer operator `P` from
the native two-tick history law remains an open physical bridge.
-/

namespace D0.Spectral.InductiveSpectralTripleLift

/-!
## Part 1: Isometric Intertwining Inductive Dirac Tower
-/

/-- An inductive tower of complex Hilbert-space stages `(H n, D n)` connected by isometric
    linear embeddings `J n : H n →ₗ[ℂ] H (n + 1)` intertwining the Dirac operators `D n`. -/
structure InductiveDiracTower where
  /-- Stage Hilbert spaces `H_n`. -/
  H : ℕ → Type*
  [instAdd : ∀ n, NormedAddCommGroup (H n)]
  [instInner : ∀ n, InnerProductSpace ℂ (H n)]
  /-- Stage Dirac operators `D_n : H_n →ₗ[ℂ] H_n`. -/
  D : ∀ n, H n →ₗ[ℂ] H n
  /-- Formal self-adjointness of `D_n`. -/
  D_selfAdjoint : ∀ n (x y : H n), inner ℂ (D n x) y = inner ℂ x (D n y)
  /-- Stage-to-stage embedding `J_n : H_n →ₗ[ℂ] H_{n+1}`. -/
  J : ∀ n, H n →ₗ[ℂ] H (n + 1)
  /-- `J_n` is an exact isometry preserving the inner product. -/
  J_isometry : ∀ n (x y : H n), inner ℂ (J n x) (J n y) = inner ℂ x y
  /-- `J_n` intertwines `D_n` and `D_{n+1}`: `D_{n+1} (J_n x) = J_n (D_n x)`. -/
  J_intertwines : ∀ n (x : H n), D (n + 1) (J n x) = J n (D n x)

attribute [instance] InductiveDiracTower.instAdd InductiveDiracTower.instInner

/-- Multi-step composite embedding `J_{n, n+k} : H n →ₗ[ℂ] H (n + k)`. -/
def towerEmbed (T : InductiveDiracTower) (n : ℕ) : (k : ℕ) → T.H n →ₗ[ℂ] T.H (n + k)
  | 0 => LinearMap.id
  | k + 1 => (T.J (n + k)).comp (towerEmbed T n k)

/-- Every composite embedding `towerEmbed T n k` preserves the inner product exactly. -/
theorem towerEmbed_inner (T : InductiveDiracTower) (n k : ℕ) (x y : T.H n) :
    inner ℂ (towerEmbed T n k x) (towerEmbed T n k y) = inner ℂ x y := by
  induction k with
  | zero => rfl
  | succ k ih =>
    simp only [towerEmbed, LinearMap.comp_apply]
    rw [T.J_isometry, ih]

/-- Every composite embedding `towerEmbed T n k` preserves norms exactly (`‖J_{n,n+k} x‖ = ‖x‖`). -/
theorem towerEmbed_norm (T : InductiveDiracTower) (n k : ℕ) (x : T.H n) :
    ‖towerEmbed T n k x‖ = ‖x‖ := by
  have hsq : ‖towerEmbed T n k x‖ ^ 2 = ‖x‖ ^ 2 := by
    have h1 := congr_arg RCLike.re (towerEmbed_inner T n k x x)
    rw [inner_self_eq_norm_sq, inner_self_eq_norm_sq] at h1
    exact h1
  nlinarith [norm_nonneg (towerEmbed T n k x), norm_nonneg x]

/-- Every composite embedding `towerEmbed T n k` is injective. -/
theorem towerEmbed_injective (T : InductiveDiracTower) (n k : ℕ) :
    Function.Injective (towerEmbed T n k) := by
  intro x y hxy
  have hsub : towerEmbed T n k (x - y) = 0 := by rw [map_sub, hxy, sub_self]
  have hnorm : ‖x - y‖ = 0 := by
    rw [← towerEmbed_norm T n k (x - y), hsub, norm_zero]
  exact sub_eq_zero.mp (norm_eq_zero.mp hnorm)

/-- **Multi-Step Dirac Intertwining**: `D_{n+k} (J_{n,n+k} x) = J_{n,n+k} (D_n x)`. -/
theorem towerEmbed_intertwines_dirac (T : InductiveDiracTower) (n k : ℕ) (x : T.H n) :
    T.D (n + k) (towerEmbed T n k x) = towerEmbed T n k (T.D n x) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    simp only [towerEmbed, LinearMap.comp_apply]
    exact (T.J_intertwines (n + k) (towerEmbed T n k x)).trans (congrArg (T.J (n + k)) ih)

/-- **Exact Inductive Eigenvalue Persistence**:
    Every eigenvalue `λ ∈ ℂ` of `D_n` with nonzero eigenvector `v` persists as an exact eigenvalue
    of `D_{n+k}` with nonzero eigenvector `J_{n,n+k} v` of identical norm. -/
theorem tower_preserves_eigenvalue (T : InductiveDiracTower) (n k : ℕ)
    (lam : ℂ) (v : T.H n) (hv : v ≠ 0) (heig : T.D n v = lam • v) :
    towerEmbed T n k v ≠ 0 ∧
    ‖towerEmbed T n k v‖ = ‖v‖ ∧
    T.D (n + k) (towerEmbed T n k v) = lam • towerEmbed T n k v := by
  refine ⟨?_, towerEmbed_norm T n k v, ?_⟩
  · intro h0
    apply hv
    exact towerEmbed_injective T n k (by rw [h0, map_zero])
  · rw [towerEmbed_intertwines_dirac, heig, map_smul]

/-!
## Part 2: Exact Commutator Intertwining & Lip-Norm Preservation Across Stages
-/

/-- Linear commutator `[D, A] x = D (A x) - A (D x)` on a complex vector space. -/
def linComm {H : Type*} [AddCommGroup H] [Module ℂ H]
    (D A : H →ₗ[ℂ] H) : H →ₗ[ℂ] H :=
  D.comp A - A.comp D

/-- **Exact Inductive Commutator Intertwining**:
    If `J : H₀ →ₗ[ℂ] H₁` has left-inverse `Jstar : H₁ →ₗ[ℂ] H₀` (`Jstar ∘ J = id`) and
    intertwines `D₀` with `D₁` (`D₁ ∘ J = J ∘ D₀`), then for every observable `A : H₀ →ₗ[ℂ] H₀`,
    its lifted observable `A₁ = J ∘ A ∘ Jstar` satisfies
    `[D₁, A₁](J x) = J ([D₀, A] x)`. -/
theorem inductive_commutator_intertwining
    {H₀ H₁ : Type*} [AddCommGroup H₀] [Module ℂ H₀] [AddCommGroup H₁] [Module ℂ H₁]
    (D₀ : H₀ →ₗ[ℂ] H₀) (D₁ : H₁ →ₗ[ℂ] H₁)
    (J : H₀ →ₗ[ℂ] H₁) (Jstar : H₁ →ₗ[ℂ] H₀)
    (hleft : ∀ x, Jstar (J x) = x)
    (hinter : ∀ x, D₁ (J x) = J (D₀ x))
    (A : H₀ →ₗ[ℂ] H₀) (x : H₀) :
    linComm D₁ (J.comp (A.comp Jstar)) (J x) = J (linComm D₀ A x) := by
  simp only [linComm, LinearMap.sub_apply, LinearMap.comp_apply, hleft, hinter, map_sub]

/-- **Exact Inductive Commutator Norm Preservation**:
    Under the same hypotheses with isometric `J` (`‖J y‖ = ‖y‖`), the commutator norm on the
    embedded subspace is preserved identically: `‖[D₁, J A J*] (J x)‖ = ‖[D₀, A] x‖`. -/
theorem inductive_commutator_norm_preserved
    {H₀ H₁ : Type*} [NormedAddCommGroup H₀] [InnerProductSpace ℂ H₀]
    [NormedAddCommGroup H₁] [InnerProductSpace ℂ H₁]
    (D₀ : H₀ →ₗ[ℂ] H₀) (D₁ : H₁ →ₗ[ℂ] H₁)
    (J : H₀ →ₗ[ℂ] H₁) (Jstar : H₁ →ₗ[ℂ] H₀)
    (hnorm : ∀ y, ‖J y‖ = ‖y‖)
    (hleft : ∀ x, Jstar (J x) = x)
    (hinter : ∀ x, D₁ (J x) = J (D₀ x))
    (A : H₀ →ₗ[ℂ] H₀) (x : H₀) :
    ‖linComm D₁ (J.comp (A.comp Jstar)) (J x)‖ = ‖linComm D₀ A x‖ := by
  rw [inductive_commutator_intertwining D₀ D₁ J Jstar hleft hinter A x, hnorm]

/-!
## Part 3: Transfer-Operator Power Dilation (`U J = J P`) & Observable Preservation
-/

/-- **Transfer-Operator Iterate Intertwining (`U J = J P ⟹ U^k J = J P^k`)**:
    Directly formalizes the `D0-VNEXT2-SCENE-SPECTRAL-LIFT-OWNER-001` intertwining law across
    arbitrary discrete evolution steps `k : ℕ`. -/
theorem transfer_lift_iterate_intertwine
    {H₀ H : Type*} (P : H₀ → H₀) (U : H → H) (J : H₀ → H)
    (hUJ : ∀ x, U (J x) = J (P x)) :
    ∀ (k : ℕ) (x : H₀), U^[k] (J x) = J (P^[k] x) := by
  intro k
  induction k with
  | zero => intro x; rfl
  | succ k ih =>
    intro x
    rw [Function.iterate_succ_apply', Function.iterate_succ_apply', ih, hUJ]

/-- **Exact Power Dilation (`P^k = J* U^k J`)**:
    When `J` has left inverse `J*` (`J* (J x) = x`), the compressed powers of the lifted
    operator `U` reproduce all powers `P^k` of the physical transfer operator exactly. -/
theorem transfer_lift_power_dilation
    {H₀ H : Type*} (P : H₀ → H₀) (U : H → H) (J : H₀ → H) (Jstar : H → H₀)
    (hleft : ∀ x, Jstar (J x) = x)
    (hUJ : ∀ x, U (J x) = J (P x))
    (k : ℕ) (x : H₀) :
    Jstar (U^[k] (J x)) = P^[k] x := by
  rw [transfer_lift_iterate_intertwine P U J hUJ k x, hleft]

/-- **Exact Observable Expectation Preservation Under Spectral Lift**:
    For every observable `O : H₀ → H₀` lifted to `O_lift = J ∘ O ∘ J*`, every time step `k : ℕ`,
    and all states `x, y ∈ H₀`,
    `⟨J x, O_lift (U^k (J y))⟩ = ⟨x, O (P^k y)⟩`. -/
theorem transfer_lift_observable_expectation_preserved
    {H₀ H : Type*} [NormedAddCommGroup H₀] [InnerProductSpace ℂ H₀]
    [NormedAddCommGroup H] [InnerProductSpace ℂ H]
    (P : H₀ → H₀) (U : H → H) (J : H₀ → H) (Jstar : H → H₀)
    (hiso : ∀ a b, inner ℂ (J a) (J b) = inner ℂ a b)
    (hleft : ∀ a, Jstar (J a) = a)
    (hUJ : ∀ a, U (J a) = J (P a))
    (O : H₀ → H₀) (k : ℕ) (x y : H₀) :
    inner ℂ (J x) (J (O (Jstar (U^[k] (J y))))) = inner ℂ x (O (P^[k] y)) := by
  rw [transfer_lift_power_dilation P U J Jstar hleft hUJ k y, hiso]

end D0.Spectral.InductiveSpectralTripleLift
