import D0.Foundation.M1Predicate
import D0.Condensed.PalatiniLovelock4D
import D0.Condensed.QuadraticMetricNullCone
import Mathlib.Tactic

/-!
# 4D Levi-Civita Connection, Geodesic Equation, Bianchi Identities, and TT Waves

Refactored pointwise 4D differential-geometry library extracted from Tracks 44–45:
1. Koszul existence and uniqueness of the 4D torsion-free metric-compatible connection.
2. Algebraic equivalence between the expanded Euler–Lagrange equation and the geodesic equation.
3. 4D Riemann curvature symmetries, First Bianchi, Second Bianchi, and Contracted Bianchi
   in Riemann normal coordinates, with an explicit witness forcing the Einstein trace
   coefficient `c = -1/2`.
4. Static weak-field geodesic Newtonian free-fall (`a⁰ = 0, aⁱ = -∂_i Φ`) and exact
   characterization of 4D TT gravitational-wave perturbations as `Span(e_+, e_×)`.
-/

namespace D0.Condensed.LeviCivitaGeodesicBianchi

open D0.Foundation

/-! ## Pillar 2: Universal Levi-Civita Connection Uniqueness (Fundamental Theorem) -/

/-- A 4D affine connection `Γ : Fin 4 → Fin 4 → Fin 4 → ℝ` (indices `Γ^α_{μν}`)
    is **torsion-free** if it is symmetric in its lower indices `μ, ν`. -/
def IsTorsionFree (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ) : Prop :=
  ∀ α μ ν : Fin 4, Γ α μ ν = Γ α ν μ

/-- A 4D affine connection `Γ` is **metric-compatible** (`∇_λ g_{μν} = 0`) with
    metric `g` and partial derivatives `dg λ μ ν = ∂_λ g_{μν}` iff
    `∂_λ g_{μν} = ∑_α g_{αν} Γ^α_{λμ} + ∑_α g_{μα} Γ^α_{λν}`. -/
def IsMetricCompatible (g : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ) (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ) : Prop :=
  ∀ l m n : Fin 4,
    dg l m n = (∑ a : Fin 4, g a n * Γ a l m) + (∑ a : Fin 4, g m a * Γ a l n)

/-- The explicit 4D Levi-Civita connection `Γ^{LC,σ}_{μν}` constructed from
    inverse metric `ginv` and partial derivatives `dg`:
    `Γ^{LC,σ}_{μν} = (1/2) * ∑_λ ginv^{σλ} * (dg μ ν λ + dg ν μ λ - dg λ μ ν)`. -/
noncomputable def leviCivita (ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ) (s m n : Fin 4) : ℝ :=
  (1 / 2 : ℝ) * ∑ l : Fin 4, ginv s l * (dg m n l + dg n m l - dg l m n)

/-- `leviCivita` is torsion-free whenever `dg` is symmetric in its metric indices. -/
theorem leviCivita_torsion_free (ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hdgSym : ∀ l m n, dg l m n = dg l n m) :
    IsTorsionFree (leviCivita ginv dg) := by
  intro s m n
  unfold leviCivita
  congr 1
  apply Finset.sum_congr rfl
  intro l _
  rw [hdgSym l m n]
  ring

/-- `leviCivita` is metric-compatible (`∇_λ g_{μν} = 0`) for *every* symmetric
    invertible metric `(g, ginv)` and symmetric derivatives `dg`. -/
theorem leviCivita_metric_compatible
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hSym : ∀ i j, g i j = g j i)
    (hInvRight : ∀ a c : Fin 4, ∑ b : Fin 4, g a b * ginv b c = if a = c then 1 else 0)
    (hdgSym : ∀ l m n, dg l m n = dg l n m) :
    IsMetricCompatible g dg (leviCivita ginv dg) := by
  have hlower : ∀ p q r : Fin 4,
      ∑ a : Fin 4, g r a * leviCivita ginv dg a p q =
        (1 / 2 : ℝ) * (dg p q r + dg q p r - dg r p q) := by
    intro p q r
    unfold leviCivita
    calc ∑ a : Fin 4, g r a * ((1 / 2 : ℝ) * ∑ l : Fin 4, ginv a l * (dg p q l + dg q p l - dg l p q))
        = (1 / 2 : ℝ) * ∑ a : Fin 4, ∑ l : Fin 4,
            (g r a * ginv a l) * (dg p q l + dg q p l - dg l p q) := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro a _
          rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro l _; ring
      _ = (1 / 2 : ℝ) * ∑ l : Fin 4,
            (∑ a : Fin 4, g r a * ginv a l) * (dg p q l + dg q p l - dg l p q) := by
          congr 1
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl
          intro l _
          rw [Finset.sum_mul]
      _ = (1 / 2 : ℝ) * ∑ l : Fin 4,
            (if r = l then (1 : ℝ) else 0) * (dg p q l + dg q p l - dg l p q) := by
          congr 1
          apply Finset.sum_congr rfl
          intro l _
          rw [hInvRight r l]
      _ = (1 / 2 : ℝ) * (dg p q r + dg q p r - dg r p q) := by
          simp
  intro l m n
  have h1 : ∑ a : Fin 4, g a n * leviCivita ginv dg a l m =
      (1 / 2 : ℝ) * (dg l m n + dg m l n - dg n l m) := by
    have heq : (∑ a : Fin 4, g a n * leviCivita ginv dg a l m) =
        ∑ a : Fin 4, g n a * leviCivita ginv dg a l m := by
      apply Finset.sum_congr rfl; intro a _; rw [hSym a n]
    rw [heq, hlower l m n]
  have h2 : ∑ a : Fin 4, g m a * leviCivita ginv dg a l n =
      (1 / 2 : ℝ) * (dg l n m + dg n l m - dg m l n) := hlower l n m
  rw [h1, h2, hdgSym l n m]
  ring

/-- **Koszul Uniqueness:** Any torsion-free, metric-compatible connection `Γ`
    equals `leviCivita ginv dg` identically. -/
theorem leviCivita_unique
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hSym : ∀ i j, g i j = g j i)
    (hInvLeft : ∀ a c : Fin 4, ∑ b : Fin 4, ginv a b * g b c = if a = c then 1 else 0)
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hTF : IsTorsionFree Γ)
    (hMC : IsMetricCompatible g dg Γ) :
    Γ = leviCivita ginv dg := by
  -- Define lowered Christoffel symbol `G l m n = ∑ a, g l a * Γ a m n`
  have hkoszul : ∀ l m n : Fin 4,
      dg m n l + dg n m l - dg l m n = 2 * ∑ a : Fin 4, g l a * Γ a m n := by
    intro l m n
    have hm := hMC m n l
    have hn := hMC n m l
    have hl := hMC l m n
    have hs1 : ∑ a : Fin 4, g a l * Γ a m n = ∑ a : Fin 4, g l a * Γ a m n :=
      Finset.sum_congr rfl (fun a _ => by rw [hSym a l])
    have hs2 : ∑ a : Fin 4, g a l * Γ a n m = ∑ a : Fin 4, g l a * Γ a m n :=
      Finset.sum_congr rfl (fun a _ => by rw [hSym a l, hTF a n m])
    have hs3 : ∑ a : Fin 4, g n a * Γ a m l = ∑ a : Fin 4, g a n * Γ a l m :=
      Finset.sum_congr rfl (fun a _ => by rw [hSym n a, hTF a m l])
    have hs4 : ∑ a : Fin 4, g m a * Γ a n l = ∑ a : Fin 4, g m a * Γ a l n :=
      Finset.sum_congr rfl (fun a _ => by rw [hTF a n l])
    linarith
  funext s m n
  unfold leviCivita
  have hsum : ∑ l : Fin 4, ginv s l * (dg m n l + dg n m l - dg l m n) =
      2 * Γ s m n := by
    calc ∑ l : Fin 4, ginv s l * (dg m n l + dg n m l - dg l m n)
        = ∑ l : Fin 4, ginv s l * (2 * ∑ a : Fin 4, g l a * Γ a m n) := by
          apply Finset.sum_congr rfl; intro l _; rw [hkoszul l m n]
      _ = 2 * ∑ l : Fin 4, ∑ a : Fin 4, (ginv s l * g l a) * Γ a m n := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl; intro l _
          rw [Finset.mul_sum, Finset.mul_sum, Finset.mul_sum]
          apply Finset.sum_congr rfl; intro a _; ring
      _ = 2 * ∑ a : Fin 4, (∑ l : Fin 4, ginv s l * g l a) * Γ a m n := by
          congr 1
          rw [Finset.sum_comm]
          apply Finset.sum_congr rfl; intro a _
          rw [Finset.sum_mul]
      _ = 2 * ∑ a : Fin 4, (if s = a then (1 : ℝ) else 0) * Γ a m n := by
          congr 1
          apply Finset.sum_congr rfl; intro a _
          rw [hInvLeft s a]
      _ = 2 * Γ s m n := by simp
  rw [hsum]
  ring

/-- **Universal Reductio 2A (`M1Forced` Fundamental Theorem of Pseudo-Riemannian Geometry):**
    For *every* symmetric invertible 4D metric `(g, ginv)` and symmetric derivatives `dg`,
    the Levi-Civita connection is uniquely `M1Forced` by torsion-freeness and
    metric-compatibility. -/
theorem levi_civita_m1_forced
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hSym : ∀ i j, g i j = g j i)
    (hInvLeft : ∀ a c : Fin 4, ∑ b : Fin 4, ginv a b * g b c = if a = c then 1 else 0)
    (hInvRight : ∀ a c : Fin 4, ∑ b : Fin 4, g a b * ginv b c = if a = c then 1 else 0)
    (hdgSym : ∀ l m n, dg l m n = dg l n m) :
    M1Forced (fun Γ => IsTorsionFree Γ ∧ IsMetricCompatible g dg Γ) (leviCivita ginv dg) where
  forced := ⟨leviCivita_torsion_free ginv dg hdgSym,
    leviCivita_metric_compatible g ginv dg hSym hInvRight hdgSym⟩
  unique := fun Γ ⟨hTF, hMC⟩ => leviCivita_unique g ginv dg hSym hInvLeft Γ hTF hMC

/-- **Universal Reductio 2B:** Any non-Levi-Civita connection (nonzero torsion or
    non-metricity) provably `RequiresExternalCatalogue`. -/
theorem non_levi_civita_connection_needs_catalogue
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hSym : ∀ i j, g i j = g j i)
    (hInvLeft : ∀ a c : Fin 4, ∑ b : Fin 4, ginv a b * g b c = if a = c then 1 else 0)
    (hInvRight : ∀ a c : Fin 4, ∑ b : Fin 4, g a b * ginv b c = if a = c then 1 else 0)
    (hdgSym : ∀ l m n, dg l m n = dg l n m)
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ) (hne : Γ ≠ leviCivita ginv dg) :
    RequiresExternalCatalogue (fun C => IsTorsionFree C ∧ IsMetricCompatible g dg C) Γ :=
  m1_alternative_needs_catalogue
    (levi_civita_m1_forced g ginv dg hSym hInvLeft hInvRight hdgSym) Γ hne

/-! ## Pillar 3: Universal Geodesic Equation from Stationary Operational Action -/

/-- Euler–Lagrange stationarity of the quadratic proper-time Lagrangian
    `L = (1/2) g_{μν} v^μ v^ν` for a free verifier with velocity `v` and acceleration `a`:
    `∑_ν g_{λν} a^ν + ∑_{μ,ν} ∂_μ g_{λν} v^μ v^ν - (1/2) ∑_{μ,ν} ∂_λ g_{μν} v^μ v^ν = 0`. -/
def IsStationaryFreeMotion (g : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ) (v a : Fin 4 → ℝ) : Prop :=
  ∀ l : Fin 4,
    (∑ n : Fin 4, g l n * a n) +
    (∑ m : Fin 4, ∑ n : Fin 4, dg m l n * v m * v n) -
    (1 / 2 : ℝ) * (∑ m : Fin 4, ∑ n : Fin 4, dg l m n * v m * v n) = 0

/-- The exact geodesic acceleration `a_geo^σ = - ∑_{μ,ν} Γ^{LC,σ}_{μν} v^μ v^ν`. -/
noncomputable def geodesicAccel (ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ) (v : Fin 4 → ℝ) (s : Fin 4) : ℝ :=
  -(∑ m : Fin 4, ∑ n : Fin 4, leviCivita ginv dg s m n * v m * v n)

/-- Symmetrization identity for the velocity quadratic form:
    `∑_{m,n} dg m l n * v m * v n = (1/2) ∑_{m,n} (dg m n l + dg n m l) * v m * v n`. -/
lemma velocity_dg_symmetrize (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hdgSym : ∀ l m n, dg l m n = dg l n m) (v : Fin 4 → ℝ) (l : Fin 4) :
    ∑ m : Fin 4, ∑ n : Fin 4, dg m l n * v m * v n =
      (1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4, (dg m n l + dg n m l) * v m * v n := by
  have hswap : ∑ m : Fin 4, ∑ n : Fin 4, dg n m l * v m * v n =
      ∑ m : Fin 4, ∑ n : Fin 4, dg m n l * v m * v n := by
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro m _
    apply Finset.sum_congr rfl; intro n _
    ring
  have hsym_eq : ∑ m : Fin 4, ∑ n : Fin 4, dg m l n * v m * v n =
      ∑ m : Fin 4, ∑ n : Fin 4, dg m n l * v m * v n := by
    apply Finset.sum_congr rfl; intro m _
    apply Finset.sum_congr rfl; intro n _
    rw [hdgSym m l n]
  have hsplit : ∑ m : Fin 4, ∑ n : Fin 4, (dg m n l + dg n m l) * v m * v n =
      (∑ m : Fin 4, ∑ n : Fin 4, dg m n l * v m * v n) +
      (∑ m : Fin 4, ∑ n : Fin 4, dg n m l * v m * v n) := by
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro m _
    rw [← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro n _
    ring
  rw [hsplit, hswap, hsym_eq]
  ring

/-- **Universal Reductio 3A (Euler–Lagrange Stationarity ⇔ Geodesic Equation):**
    For *every* symmetric invertible metric `(g, ginv)`, symmetric derivatives `dg`,
    velocity `v`, and acceleration `a`, Euler–Lagrange stationarity holds iff
    `a = geodesicAccel ginv dg v`. -/
theorem euler_lagrange_iff_geodesic_equation
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hInvLeft : ∀ a c : Fin 4, ∑ b : Fin 4, ginv a b * g b c = if a = c then 1 else 0)
    (hInvRight : ∀ a c : Fin 4, ∑ b : Fin 4, g a b * ginv b c = if a = c then 1 else 0)
    (hdgSym : ∀ l m n, dg l m n = dg l n m)
    (v a : Fin 4 → ℝ) :
    IsStationaryFreeMotion g dg v a ↔ a = geodesicAccel ginv dg v := by
  have hrew : ∀ l : Fin 4,
      (∑ m : Fin 4, ∑ n : Fin 4, dg m l n * v m * v n) -
      (1 / 2 : ℝ) * (∑ m : Fin 4, ∑ n : Fin 4, dg l m n * v m * v n) =
      (1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
        (dg m n l + dg n m l - dg l m n) * v m * v n := by
    intro l
    rw [velocity_dg_symmetrize dg hdgSym v l]
    rw [← mul_sub, ← Finset.sum_sub_distrib]
    congr 1
    apply Finset.sum_congr rfl; intro m _
    rw [← Finset.sum_sub_distrib]
    apply Finset.sum_congr rfl; intro n _
    ring
  constructor
  · intro hStat
    funext s
    have hcontract : ∑ l : Fin 4, ginv s l *
        ((∑ n : Fin 4, g l n * a n) +
         (1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
           (dg m n l + dg n m l - dg l m n) * v m * v n) = 0 := by
      apply Finset.sum_eq_zero
      intro l _
      have hl := hStat l
      have hr := hrew l
      have hzero : (∑ n : Fin 4, g l n * a n) +
          (1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
            (dg m n l + dg n m l - dg l m n) * v m * v n = 0 := by linarith
      rw [hzero, mul_zero]
    have hterm1 : ∑ l : Fin 4, ginv s l * (∑ n : Fin 4, g l n * a n) = a s := by
      calc ∑ l : Fin 4, ginv s l * (∑ n : Fin 4, g l n * a n)
          = ∑ l : Fin 4, ∑ n : Fin 4, (ginv s l * g l n) * a n := by
            apply Finset.sum_congr rfl; intro l _
            rw [Finset.mul_sum]
            apply Finset.sum_congr rfl; intro n _; ring
        _ = ∑ n : Fin 4, (∑ l : Fin 4, ginv s l * g l n) * a n := by
            rw [Finset.sum_comm]
            apply Finset.sum_congr rfl; intro n _
            rw [Finset.sum_mul]
        _ = ∑ n : Fin 4, (if s = n then (1 : ℝ) else 0) * a n := by
            apply Finset.sum_congr rfl; intro n _; rw [hInvLeft s n]
        _ = a s := by simp
    have hterm2 : ∑ l : Fin 4, ginv s l *
        ((1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
          (dg m n l + dg n m l - dg l m n) * v m * v n) =
        ∑ m : Fin 4, ∑ n : Fin 4, leviCivita ginv dg s m n * v m * v n := by
      unfold leviCivita
      calc ∑ l : Fin 4, ginv s l *
            ((1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
              (dg m n l + dg n m l - dg l m n) * v m * v n)
          = ∑ l : Fin 4, ∑ m : Fin 4, ∑ n : Fin 4,
              ((1 / 2 : ℝ) * (ginv s l * (dg m n l + dg n m l - dg l m n))) * v m * v n := by
            apply Finset.sum_congr rfl; intro l _
            rw [Finset.mul_sum, Finset.mul_sum]
            apply Finset.sum_congr rfl; intro m _
            rw [Finset.mul_sum, Finset.mul_sum]
            apply Finset.sum_congr rfl; intro n _; ring
        _ = ∑ m : Fin 4, ∑ l : Fin 4, ∑ n : Fin 4,
              ((1 / 2 : ℝ) * (ginv s l * (dg m n l + dg n m l - dg l m n))) * v m * v n := by
            rw [Finset.sum_comm]
        _ = ∑ m : Fin 4, ∑ n : Fin 4, ∑ l : Fin 4,
              ((1 / 2 : ℝ) * (ginv s l * (dg m n l + dg n m l - dg l m n))) * v m * v n := by
            apply Finset.sum_congr rfl; intro m _
            rw [Finset.sum_comm]
        _ = ∑ m : Fin 4, ∑ n : Fin 4,
              ((1 / 2 : ℝ) * ∑ l : Fin 4, ginv s l * (dg m n l + dg n m l - dg l m n)) *
                v m * v n := by
            apply Finset.sum_congr rfl; intro m _
            apply Finset.sum_congr rfl; intro n _
            rw [Finset.mul_sum, Finset.sum_mul, Finset.sum_mul]
    have hsplit : ∑ l : Fin 4, ginv s l *
        ((∑ n : Fin 4, g l n * a n) +
         (1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
           (dg m n l + dg n m l - dg l m n) * v m * v n) =
        (∑ l : Fin 4, ginv s l * (∑ n : Fin 4, g l n * a n)) +
        (∑ l : Fin 4, ginv s l *
          ((1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
            (dg m n l + dg n m l - dg l m n) * v m * v n)) := by
      rw [← Finset.sum_add_distrib]
      apply Finset.sum_congr rfl; intro l _; ring
    rw [hsplit, hterm1, hterm2] at hcontract
    unfold geodesicAccel
    linarith
  · intro ha
    subst ha
    intro l
    have hr := hrew l
    have hga : ∑ s : Fin 4, g l s * geodesicAccel ginv dg v s =
        -((1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
          (dg m n l + dg n m l - dg l m n) * v m * v n) := by
      unfold geodesicAccel leviCivita
      calc ∑ s : Fin 4, g l s *
            (-(∑ m : Fin 4, ∑ n : Fin 4,
              ((1 / 2 : ℝ) * ∑ k : Fin 4, ginv s k * (dg m n k + dg n m k - dg k m n)) *
                v m * v n))
          = -(∑ m : Fin 4, ∑ n : Fin 4, ∑ k : Fin 4,
              ((1 / 2 : ℝ) * ((∑ s : Fin 4, g l s * ginv s k) *
                (dg m n k + dg n m k - dg k m n))) * v m * v n) := by
            rw [← Finset.sum_neg_distrib]
            have hpush : ∀ s : Fin 4,
                g l s * -(∑ m : Fin 4, ∑ n : Fin 4,
                  ((1 / 2 : ℝ) * ∑ k : Fin 4, ginv s k * (dg m n k + dg n m k - dg k m n)) *
                    v m * v n) =
                -(∑ m : Fin 4, ∑ n : Fin 4, ∑ k : Fin 4,
                  ((1 / 2 : ℝ) * ((g l s * ginv s k) *
                    (dg m n k + dg n m k - dg k m n))) * v m * v n) := by
              intro s
              rw [mul_neg]
              congr 1
              rw [Finset.mul_sum]
              apply Finset.sum_congr rfl; intro m _
              rw [Finset.mul_sum]
              apply Finset.sum_congr rfl; intro n _
              rw [Finset.mul_sum, Finset.sum_mul, Finset.sum_mul, Finset.mul_sum]
              apply Finset.sum_congr rfl; intro k _; ring
            simp_rw [hpush, Finset.sum_neg_distrib]
            congr 1
            rw [Finset.sum_comm]
            apply Finset.sum_congr rfl; intro m _
            rw [Finset.sum_comm]
            apply Finset.sum_congr rfl; intro n _
            rw [Finset.sum_comm]
            apply Finset.sum_congr rfl; intro k _
            rw [Finset.sum_mul, Finset.mul_sum, Finset.sum_mul, Finset.sum_mul]
        _ = -((1 / 2 : ℝ) * ∑ m : Fin 4, ∑ n : Fin 4,
              (dg m n l + dg n m l - dg l m n) * v m * v n) := by
            congr 1
            rw [Finset.mul_sum]
            apply Finset.sum_congr rfl; intro m _
            rw [Finset.mul_sum]
            apply Finset.sum_congr rfl; intro n _
            have hk : ∑ k : Fin 4,
                ((1 / 2 : ℝ) * ((∑ s : Fin 4, g l s * ginv s k) *
                  (dg m n k + dg n m k - dg k m n))) * v m * v n =
                (1 / 2 : ℝ) * ((dg m n l + dg n m l - dg l m n) * v m * v n) := by
              have hinv_rw : ∀ k : Fin 4,
                  ((1 / 2 : ℝ) * ((∑ s : Fin 4, g l s * ginv s k) *
                    (dg m n k + dg n m k - dg k m n))) * v m * v n =
                  if l = k then (1 / 2 : ℝ) * ((dg m n k + dg n m k - dg k m n) * v m * v n)
                  else 0 := by
                intro k
                rw [hInvRight l k]
                split_ifs <;> ring
              simp_rw [hinv_rw]
              simp
            exact hk
    linarith

/-- **Universal Reductio 3B (`M1Forced` Geodesic Motion):**
    Stationarity of operational proper time uniquely forces geodesic motion.
    Any non-geodesic free acceleration `a ≠ geodesicAccel ginv dg v` provably
    `RequiresExternalCatalogue`. -/
theorem geodesic_acceleration_m1_forced
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hInvLeft : ∀ a c : Fin 4, ∑ b : Fin 4, ginv a b * g b c = if a = c then 1 else 0)
    (hInvRight : ∀ a c : Fin 4, ∑ b : Fin 4, g a b * ginv b c = if a = c then 1 else 0)
    (hdgSym : ∀ l m n, dg l m n = dg l n m)
    (v : Fin 4 → ℝ) :
    M1Forced (IsStationaryFreeMotion g dg v) (geodesicAccel ginv dg v) where
  forced := (euler_lagrange_iff_geodesic_equation g ginv dg hInvLeft hInvRight hdgSym v _).mpr rfl
  unique := fun a h => (euler_lagrange_iff_geodesic_equation g ginv dg hInvLeft hInvRight hdgSym v a).mp h

theorem non_geodesic_free_motion_needs_catalogue
    (g ginv : Matrix (Fin 4) (Fin 4) ℝ)
    (dg : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hInvLeft : ∀ a c : Fin 4, ∑ b : Fin 4, ginv a b * g b c = if a = c then 1 else 0)
    (hInvRight : ∀ a c : Fin 4, ∑ b : Fin 4, g a b * ginv b c = if a = c then 1 else 0)
    (hdgSym : ∀ l m n, dg l m n = dg l n m)
    (v a : Fin 4 → ℝ) (hne : a ≠ geodesicAccel ginv dg v) :
    RequiresExternalCatalogue (IsStationaryFreeMotion g dg v) a :=
  m1_alternative_needs_catalogue
    (geodesic_acceleration_m1_forced g ginv dg hInvLeft hInvRight hdgSym v) a hne

/-- Minkowski diagonal sign vector `η = diag(-1, 1, 1, 1)` (self-inverse). -/
def etaSign (i : Fin 4) : ℝ :=
  if i = 0 then -1 else 1

@[simp] lemma etaSign_zero : etaSign 0 = -1 := rfl
@[simp] lemma etaSign_one : etaSign 1 = 1 := rfl
@[simp] lemma etaSign_two : etaSign 2 = 1 := rfl
@[simp] lemma etaSign_three : etaSign 3 = 1 := rfl

lemma etaSign_mul_self (i : Fin 4) : etaSign i * etaSign i = 1 := by
  fin_cases i <;> simp [etaSign]

/-! ## Pillar 1: 4D Riemann Curvature Tensor & First (Algebraic) Bianchi Identity -/

/-- Full 4D Riemann curvature tensor `R^r_{s m n}` from connection `Γ^r_{a b}` and
    its partial derivatives `dΓ m r a b = ∂_m Γ^r_{a b}`:
    `R^r_{s m n} = ∂_m Γ^r_{n s} - ∂_n Γ^r_{m s} + ∑_l (Γ^r_{m l} Γ^l_{n s} - Γ^r_{n l} Γ^l_{m s})`. -/
def riemann (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (r s m n : Fin 4) : ℝ :=
  dΓ m r n s - dΓ n r m s +
  ∑ l : Fin 4, (Γ r m l * Γ l n s - Γ r n l * Γ l m s)

/-- Universal antisymmetry of the Riemann tensor in its last two indices `(m, n)`. -/
theorem riemann_antisymm_last (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (r s m n : Fin 4) :
    riemann Γ dΓ r s m n = -riemann Γ dΓ r s n m := by
  unfold riemann
  have hsum : ∑ l : Fin 4, (Γ r m l * Γ l n s - Γ r n l * Γ l m s) =
      -(∑ l : Fin 4, (Γ r n l * Γ l m s - Γ r m l * Γ l n s)) := by
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl
    intro l _; ring
  rw [hsum]; ring

/-- Cyclic First Bianchi residual `R^r_{s m n} + R^r_{m n s} + R^r_{n s m}`. -/
def firstBianchiResidual (R : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (r s m n : Fin 4) : ℝ :=
  R r s m n + R r m n s + R r n s m

/-- **Universal Theorem 1A (First / Algebraic Bianchi Identity):**
    For *every* torsion-free 4D connection `Γ` and torsion-free derivatives `dΓ`,
    the Riemann curvature tensor satisfies `R^r_{s m n} + R^r_{m n s} + R^r_{n s m} = 0`. -/
theorem riemann_first_bianchi
    (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ)
    (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hTF : IsTorsionFree Γ)
    (hdTF : ∀ k r a b, dΓ k r a b = dΓ k r b a)
    (r s m n : Fin 4) :
    firstBianchiResidual (riemann Γ dΓ) r s m n = 0 := by
  unfold firstBianchiResidual riemann
  have h1 : dΓ m r n s = dΓ m r s n := hdTF m r n s
  have h2 : dΓ n r s m = dΓ n r m s := hdTF n r s m
  have h3 : dΓ s r m n = dΓ s r n m := hdTF s r m n
  have hsum :
      (∑ l : Fin 4, (Γ r m l * Γ l n s - Γ r n l * Γ l m s)) +
      (∑ l : Fin 4, (Γ r n l * Γ l s m - Γ r s l * Γ l n m)) +
      (∑ l : Fin 4, (Γ r s l * Γ l m n - Γ r m l * Γ l s n)) = 0 := by
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_eq_zero
    intro l _
    rw [hTF l n s, hTF l s m, hTF l m n]
    ring
  linarith

/-- **Universal Reductio 1B (`M1Forced` Vanishing of First Bianchi Residual):**
    Any curvature tensor arising from a torsion-free Levi-Civita connection has
    identically zero First Bianchi residual. Any nonzero residual `res ≠ 0`
    provably `RequiresExternalCatalogue`. -/
def IsFirstBianchiAdmissible (res : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) : Prop :=
  ∃ (Γ : Fin 4 → Fin 4 → Fin 4 → ℝ) (dΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ),
    IsTorsionFree Γ ∧ (∀ k r a b, dΓ k r a b = dΓ k r b a) ∧
    res = firstBianchiResidual (riemann Γ dΓ)

theorem first_bianchi_m1_forced :
    M1Forced IsFirstBianchiAdmissible (fun _ _ _ _ => (0 : ℝ)) where
  forced := by
    refine ⟨fun _ _ _ => 0, fun _ _ _ _ => 0, fun _ _ _ => rfl, fun _ _ _ _ => rfl, ?_⟩
    funext r s m n
    simp [firstBianchiResidual, riemann]
  unique := by
    rintro res ⟨Γ, dΓ, hTF, hdTF, rfl⟩
    funext r s m n
    exact riemann_first_bianchi Γ dΓ hTF hdTF r s m n

theorem non_bianchi_curvature_needs_catalogue
    (res : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hne : res ≠ fun _ _ _ _ => 0) :
    RequiresExternalCatalogue IsFirstBianchiAdmissible res :=
  m1_alternative_needs_catalogue first_bianchi_m1_forced res hne

/-! ## Pillar 2: Second Bianchi Identity & Contracted Bianchi Uniqueness of `-1/2` -/

/-- Covariant derivative of Riemann curvature in local inertial (Riemann normal)
    coordinates where `Γ(p) = 0` and `ddΓ a b r m n = ∂_a ∂_b Γ^r_{m n}`:
    `∇_l R^r_{s m n} = ∂_l ∂_m Γ^r_{n s} - ∂_l ∂_n Γ^r_{m s}`. -/
def nablaRiemannNormal (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l r s m n : Fin 4) : ℝ :=
  ddΓ l m r n s - ddΓ l n r m s

/-- **Universal Theorem 2A (Differential Second Bianchi Identity in Normal Coords):**
    For *every* array `ddΓ` with commuting partial derivatives (`ddΓ a b = ddΓ b a`),
    `∇_l R^r_{s m n} + ∇_m R^r_{s n l} + ∇_n R^r_{s l m} = 0`. -/
theorem riemann_second_bianchi_normal
    (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hComm : ∀ a b r m n, ddΓ a b r m n = ddΓ b a r m n)
    (l r s m n : Fin 4) :
    nablaRiemannNormal ddΓ l r s m n +
    nablaRiemannNormal ddΓ m r s n l +
    nablaRiemannNormal ddΓ n r s l m = 0 := by
  unfold nablaRiemannNormal
  have h1 := hComm l m r n s
  have h2 := hComm m n r l s
  have h3 := hComm n l r m s
  linarith

/-- Normal-coordinate covariant derivative of the Ricci tensor `∇_l R_{s n} = ∑_r ∇_l R^r_{s r n}`. -/
def nablaRicciNormal (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l s n : Fin 4) : ℝ :=
  ∑ r : Fin 4, nablaRiemannNormal ddΓ l r s r n

/-- Normal-coordinate covariant derivative of the Ricci scalar `∇_l R = ∑_a η^{aa} ∇_l R_{a a}`. -/
def nablaScalarNormal (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (l : Fin 4) : ℝ :=
  ∑ a : Fin 4, etaSign a * nablaRicciNormal ddΓ l a a

/-- Metric compatibility of second derivatives of a Levi-Civita connection in
    normal coordinates implies `∇_l R_{s m n} = η_{r r} ∇_l R^r_{s m n}` is
    antisymmetric in its first two lowered indices `(r, s)`:
    `η_{r r} ∇_l R^r_{s m n} = - η_{s s} ∇_l R^s_{r m n}`. -/
def IsMetricNormalDerivs (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) : Prop :=
  (∀ a b r m n, ddΓ a b r m n = ddΓ b a r m n) ∧
  (∀ l r s m n, etaSign r * nablaRiemannNormal ddΓ l r s m n =
    -(etaSign s * nablaRiemannNormal ddΓ l s r m n))

/-- **Universal Theorem 2B (Contracted Bianchi Identity `∇^μ G_{μν} = 0`):**
    From the Differential Second Bianchi identity and metric-antisymmetry of
    `∇_l R_{r s m n}`, the divergence of the Ricci tensor equals half the
    gradient of the Ricci scalar:
    `∑_m η^{m m} ∇_m R_{m n} - (1/2) ∇_n R = 0`. -/
theorem contracted_bianchi_normal_coords
    (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ)
    (hMet : IsMetricNormalDerivs ddΓ) (n : Fin 4) :
    (∑ m : Fin 4, etaSign m * nablaRicciNormal ddΓ m m n) -
    (1 / 2 : ℝ) * nablaScalarNormal ddΓ n = 0 := by
  rcases hMet with ⟨hComm, hAnti⟩
  -- Sum `η^{s s} (∇_r R^r_{s m n} + ∇_m R^r_{s n r} + ∇_n R^r_{s r m}) = 0` over `r, s` with `m = s`.
  have hsum_zero :
      ∑ r : Fin 4, ∑ s : Fin 4, etaSign s *
        (nablaRiemannNormal ddΓ r r s s n +
         nablaRiemannNormal ddΓ s r s n r +
         nablaRiemannNormal ddΓ n r s r s) = 0 := by
    apply Finset.sum_eq_zero; intro r _
    apply Finset.sum_eq_zero; intro s _
    have hsb := riemann_second_bianchi_normal ddΓ hComm r r s s n
    rw [hsb, mul_zero]
  -- Evaluate each of the 3 double sums:
  -- Term 3: `∑_r ∑_s η_s ∇_n R^r_{s r s} = ∑_s η_s ∇_n R_{s s} = ∇_n R`.
  have hT3 : ∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ n r s r s =
      nablaScalarNormal ddΓ n := by
    unfold nablaScalarNormal nablaRicciNormal
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl; intro s _
    rw [Finset.mul_sum]
  -- Term 2: `∇_s R^r_{s n r} = - ∇_s R^r_{s r n}`, so `∑_r ∑_s η_s ∇_s R^r_{s n r} = - ∑_s η_s ∇_s R_{s n}`.
  have hT2 : ∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ s r s n r =
      -(∑ s : Fin 4, etaSign s * nablaRicciNormal ddΓ s s n) := by
    unfold nablaRicciNormal
    rw [Finset.sum_comm, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro s _
    rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro r _
    unfold nablaRiemannNormal; ring
  -- Term 1: using `η_r ∇_r R^r_{s s n} = - η_s ∇_r R^s_{r s n}`, i.e.
  -- `η_s ∇_r R^r_{s s n} = - η_r ∇_r R^s_{r s n}` (since `η_r^2 = η_s^2 = 1`).
  have hT1 : ∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ r r s s n =
      -(∑ r : Fin 4, etaSign r * nablaRicciNormal ddΓ r r n) := by
    unfold nablaRicciNormal
    rw [← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro r _
    rw [Finset.mul_sum, ← Finset.sum_neg_distrib]
    apply Finset.sum_congr rfl; intro s _
    have ha := hAnti r r s s n
    have hmul : etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n) =
        etaSign s * (-(etaSign s * nablaRiemannNormal ddΓ r s r s n)) := congrArg (etaSign s * ·) ha
    have hr1 : etaSign r * (etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n)) =
        etaSign s * nablaRiemannNormal ddΓ r r s s n := by
      have hrr := etaSign_mul_self r
      calc etaSign r * (etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n))
          = (etaSign r * etaSign r) * (etaSign s * nablaRiemannNormal ddΓ r r s s n) := by ring
        _ = etaSign s * nablaRiemannNormal ddΓ r r s s n := by rw [hrr, one_mul]
    have hs1 : etaSign r * (etaSign s * (-(etaSign s * nablaRiemannNormal ddΓ r s r s n))) =
        -(etaSign r * nablaRiemannNormal ddΓ r s r s n) := by
      have hss := etaSign_mul_self s
      calc etaSign r * (etaSign s * (-(etaSign s * nablaRiemannNormal ddΓ r s r s n)))
          = -((etaSign s * etaSign s) * (etaSign r * nablaRiemannNormal ddΓ r s r s n)) := by ring
        _ = -(etaSign r * nablaRiemannNormal ddΓ r s r s n) := by rw [hss, one_mul]
    have hfinal : etaSign r * (etaSign s * (etaSign r * nablaRiemannNormal ddΓ r r s s n)) =
        etaSign r * (etaSign s * -(etaSign s * nablaRiemannNormal ddΓ r s r s n)) :=
      congrArg (etaSign r * ·) hmul
    rw [hr1, hs1] at hfinal
    exact hfinal
  -- Split `hsum_zero` into `T1 + T2 + T3 = 0`
  have hsplit :
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s *
        (nablaRiemannNormal ddΓ r r s s n +
         nablaRiemannNormal ddΓ s r s n r +
         nablaRiemannNormal ddΓ n r s r s)) =
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ r r s s n) +
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ s r s n r) +
      (∑ r : Fin 4, ∑ s : Fin 4, etaSign s * nablaRiemannNormal ddΓ n r s r s) := by
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro r _
    rw [← Finset.sum_add_distrib, ← Finset.sum_add_distrib]
    apply Finset.sum_congr rfl; intro s _
    ring
  rw [hsplit, hT1, hT2, hT3] at hsum_zero
  linarith

/-- Third-derivative witness `∂_a ∂_b ∂_c g_{m n}` for the exact metric
    `g_{22} = 1 + x^0 (x^1)^2` (symmetric in `(a, b, c)` and `(m, n)`). -/
def d3hWitness (a b c m n : Fin 4) : ℝ :=
  if m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  then 1 else 0

lemma d3hWitness_comm_ab (a b c m n : Fin 4) :
    d3hWitness a b c m n = d3hWitness b a c m n := by
  unfold d3hWitness
  by_cases h : m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  · have h' : m = 2 ∧ n = 2 ∧
      ((b = 0 ∧ a = 1 ∧ c = 1) ∨ (b = 1 ∧ a = 0 ∧ c = 1) ∨ (b = 1 ∧ a = 1 ∧ c = 0)) := by tauto
    rw [if_pos h, if_pos h']
  · have h' : ¬(m = 2 ∧ n = 2 ∧
      ((b = 0 ∧ a = 1 ∧ c = 1) ∨ (b = 1 ∧ a = 0 ∧ c = 1) ∨ (b = 1 ∧ a = 1 ∧ c = 0))) := by tauto
    rw [if_neg h, if_neg h']

lemma d3hWitness_comm_bc (a b c m n : Fin 4) :
    d3hWitness a b c m n = d3hWitness a c b m n := by
  unfold d3hWitness
  by_cases h : m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  · have h' : m = 2 ∧ n = 2 ∧
      ((a = 0 ∧ c = 1 ∧ b = 1) ∨ (a = 1 ∧ c = 0 ∧ b = 1) ∨ (a = 1 ∧ c = 1 ∧ b = 0)) := by tauto
    rw [if_pos h, if_pos h']
  · have h' : ¬(m = 2 ∧ n = 2 ∧
      ((a = 0 ∧ c = 1 ∧ b = 1) ∨ (a = 1 ∧ c = 0 ∧ b = 1) ∨ (a = 1 ∧ c = 1 ∧ b = 0))) := by tauto
    rw [if_neg h, if_neg h']

lemma d3hWitness_sym_mn (a b c m n : Fin 4) :
    d3hWitness a b c m n = d3hWitness a b c n m := by
  unfold d3hWitness
  by_cases h : m = 2 ∧ n = 2 ∧
    ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))
  · have h' : n = 2 ∧ m = 2 ∧
      ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0)) := by tauto
    rw [if_pos h, if_pos h']
  · have h' : ¬(n = 2 ∧ m = 2 ∧
      ((a = 0 ∧ b = 1 ∧ c = 1) ∨ (a = 1 ∧ b = 0 ∧ c = 1) ∨ (a = 1 ∧ b = 1 ∧ c = 0))) := by tauto
    rw [if_neg h, if_neg h']

/-- Explicit metric-compatible normal-coordinate witness `ddΓ` generated by
    `g_{22} = 1 + x^0 (x^1)^2`, yielding `∇_0 R = -2 ≠ 0` (proving non-degeneracy
    of the Bianchi uniqueness test). -/
def nonZeroScalarGradDDG (a b r m n : Fin 4) : ℝ :=
  etaSign r * (d3hWitness a b m n r + d3hWitness a b n m r - d3hWitness a b r m n)

lemma nonZeroScalarGradDDG_metric : IsMetricNormalDerivs nonZeroScalarGradDDG := by
  constructor
  · intro a b r m n
    unfold nonZeroScalarGradDDG
    rw [d3hWitness_comm_ab a b m n r, d3hWitness_comm_ab a b n m r, d3hWitness_comm_ab a b r m n]
  · intro l r s m n
    unfold nablaRiemannNormal nonZeroScalarGradDDG
    have hrr := etaSign_mul_self r
    have hss := etaSign_mul_self s
    have h1 : d3hWitness l m n s r = d3hWitness l m n r s := d3hWitness_sym_mn l m n s r
    have h2 : d3hWitness l n m s r = d3hWitness l n m r s := d3hWitness_sym_mn l n m s r
    have hc1 : d3hWitness l m n r s = d3hWitness l n m r s := d3hWitness_comm_bc l m n r s
    calc etaSign r * (etaSign r * (d3hWitness l m n s r + d3hWitness l m s n r - d3hWitness l m r n s) -
            etaSign r * (d3hWitness l n m s r + d3hWitness l n s m r - d3hWitness l n r m s))
        = (etaSign r * etaSign r) * (d3hWitness l m n s r + d3hWitness l m s n r - d3hWitness l m r n s -
            (d3hWitness l n m s r + d3hWitness l n s m r - d3hWitness l n r m s)) := by ring
      _ = d3hWitness l m n s r + d3hWitness l m s n r - d3hWitness l m r n s -
            (d3hWitness l n m s r + d3hWitness l n s m r - d3hWitness l n r m s) := by rw [hrr, one_mul]
      _ = -(d3hWitness l m n r s + d3hWitness l m r n s - d3hWitness l m s n r -
            (d3hWitness l n m r s + d3hWitness l n r m s - d3hWitness l n s m r)) := by
            rw [h1, h2, hc1]; ring
      _ = -((etaSign s * etaSign s) * (d3hWitness l m n r s + d3hWitness l m r n s - d3hWitness l m s n r -
            (d3hWitness l n m r s + d3hWitness l n r m s - d3hWitness l n s m r))) := by rw [hss, one_mul]
      _ = -(etaSign s * (etaSign s * (d3hWitness l m n r s + d3hWitness l m r n s - d3hWitness l m s n r) -
            etaSign s * (d3hWitness l n m r s + d3hWitness l n r m s - d3hWitness l n s m r))) := by ring

lemma nonZeroScalarGradDDG_nablaScalar_ne_zero :
    nablaScalarNormal nonZeroScalarGradDDG 0 ≠ 0 := by
  unfold nablaScalarNormal nablaRicciNormal nablaRiemannNormal
  simp [Fin.sum_univ_four, nonZeroScalarGradDDG, d3hWitness, etaSign]

/-- Admissibility of a trace coefficient `c` in `E^{(c)}_{μν} = R_{μν} + c η_{μν} R`:
    its contracted covariant divergence vanishes for *every* metric-compatible `ddΓ`. -/
def IsBianchiConservedTraceCoeff (c : ℝ) : Prop :=
  ∀ (ddΓ : Fin 4 → Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ),
    IsMetricNormalDerivs ddΓ →
    ∀ n : Fin 4,
      (∑ m : Fin 4, etaSign m * nablaRicciNormal ddΓ m m n) +
      c * nablaScalarNormal ddΓ n = 0

/-- **Universal Reductio 2C (`M1Forced` Einstein Trace Coefficient `c = -1/2` from Bianchi):**
    Among all linear combinations `R_{μν} + c η_{μν} R`, exact covariant conservation
    across all metric-compatible curvatures uniquely forces `c = -1/2`. -/
theorem einstein_trace_coeff_m1_forced_by_bianchi :
    M1Forced IsBianchiConservedTraceCoeff (-1 / 2 : ℝ) where
  forced := by
    intro ddΓ hMet n
    have hcb := contracted_bianchi_normal_coords ddΓ hMet n
    linarith
  unique := by
    intro c hc
    have h0 := hc nonZeroScalarGradDDG nonZeroScalarGradDDG_metric 0
    have hcb := contracted_bianchi_normal_coords nonZeroScalarGradDDG nonZeroScalarGradDDG_metric 0
    have hne := nonZeroScalarGradDDG_nablaScalar_ne_zero
    have hmul : (c + 1 / 2) * nablaScalarNormal nonZeroScalarGradDDG 0 = 0 := by linarith
    rcases mul_eq_zero.mp hmul with hzero | hsc
    · linarith
    · exact absurd hsc hne

/-- **Universal Theorem 3D (Newtonian Free-Fall `a^i = -∂_i Φ` from Track 44 Geodesic):**
    For a static weak-field metric (`dg 0 = 0`, `dg k 0 0 = -2 ∂_k Φ`, `ginv = diag(-1,1,1,1)`)
    and a slow test particle (`v = (1, 0, 0, 0)`), Track 44's `geodesicAccel` gives
    exact Newtonian acceleration `a^0 = 0`, `a^i = -∂_i Φ` for `i = 1, 2, 3`. -/
def weakStaticMetricInv : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.diagonal etaSign

def weakStaticDG (gradΦ : Fin 4 → ℝ) (l m n : Fin 4) : ℝ :=
  if l ≠ 0 ∧ m = 0 ∧ n = 0 then -2 * gradΦ l else 0

theorem newtonian_freefall_from_geodesic (gradΦ : Fin 4 → ℝ) :
    let v : Fin 4 → ℝ := fun i => if i = 0 then 1 else 0
    geodesicAccel weakStaticMetricInv (weakStaticDG gradΦ) v 0 = 0 ∧
    ∀ i : Fin 4, i ≠ 0 →
      geodesicAccel weakStaticMetricInv (weakStaticDG gradΦ) v i = -gradΦ i := by
  intro v
  constructor
  · unfold geodesicAccel leviCivita weakStaticMetricInv weakStaticDG
    simp [v, Fin.sum_univ_four, etaSign]
  · intro i hi
    unfold geodesicAccel leviCivita weakStaticMetricInv weakStaticDG
    fin_cases i
    · exact absurd rfl hi
    · simp [v, Fin.sum_univ_four, etaSign]
    · simp [v, Fin.sum_univ_four, etaSign]
    · simp [v, Fin.sum_univ_four, etaSign]


/-! ## Pillar 4: Exact 4D Gravitational-Wave TT Polarizations (`e_+`, `e_×`, `D(D-3)/2 = 2`) -/

/-- A symmetric `4 × 4` metric perturbation `h` satisfies the Transverse-Traceless
    (TT) gravitational-wave conditions for null wavevector `k = (1, 0, 0, 1)` iff:
    1. Symmetric: `h i j = h j i`,
    2. Spatial gauge: `h 0 j = 0`,
    3. Transverse to `k = (1, 0, 0, 1)`: `∑_m η^{mm} h_{i m} k_m = 0` (reducing to `h i 3 = 0`),
    4. Traceless: `∑_m η^{mm} h_{m m} = 0`. -/
def IsTTGravitationalWave (h : Matrix (Fin 4) (Fin 4) ℝ) : Prop :=
  (∀ i j, h i j = h j i) ∧
  (∀ j, h 0 j = 0) ∧
  (∀ i, -h i 0 + h i 3 = 0) ∧
  (∑ m : Fin 4, etaSign m * h m m = 0)

/-- The canonical `+` polarization basis matrix `e_+ = diag(0, 1, -1, 0)`. -/
def gwPlusBasis : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j =>
    if i = 1 ∧ j = 1 then 1
    else if i = 2 ∧ j = 2 then -1
    else 0

/-- The canonical `×` polarization basis matrix `e_×` (1 at `(1,2)` and `(2,1)`). -/
def gwCrossBasis : Matrix (Fin 4) (Fin 4) ℝ :=
  Matrix.of fun i j =>
    if (i = 1 ∧ j = 2) ∨ (i = 2 ∧ j = 1) then 1 else 0

/-- Linear combination `h_+ e_+ + h_× e_×`. -/
def gwWaveOfAmplitudes (p : ℝ × ℝ) : Matrix (Fin 4) (Fin 4) ℝ :=
  p.1 • gwPlusBasis + p.2 • gwCrossBasis

/-- **Universal Theorem 4A (Exact 2-Polarization Characterization `TT ⇔ Span(e_+, e_×)`):**
    A `4 × 4` perturbation `h` satisfies `IsTTGravitationalWave h` if and only if
    there exists a unique pair `(h_+, h_×) : ℝ × ℝ` with `h = h_+ e_+ + h_× e_×`. -/
theorem tt_wave_iff_plus_cross (h : Matrix (Fin 4) (Fin 4) ℝ) :
    IsTTGravitationalWave h ↔ ∃ p : ℝ × ℝ, h = gwWaveOfAmplitudes p := by
  constructor
  · rintro ⟨hSym, h0, hTrans, hTr⟩
    refine ⟨(h 1 1, h 1 2), ?_⟩
    have h3 : ∀ i : Fin 4, h i 3 = 0 := by
      intro i
      have ht := hTrans i
      have hi0 : h i 0 = 0 := by rw [hSym i 0]; exact h0 i
      linarith
    have h22 : h 2 2 = -h 1 1 := by
      simp [Fin.sum_univ_four, etaSign, h0 0, h3 3] at hTr
      linarith
    ext i j
    fin_cases i <;> fin_cases j <;>
      simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis,
        Fin.zero_eta, Fin.mk_one, Fin.reduceFinMk]
    · exact h0 0
    · exact h0 1
    · exact h0 2
    · exact h0 3
    · rw [hSym 1 0]; exact h0 1
    · exact h3 1
    · rw [hSym 2 0]; exact h0 2
    · exact hSym 2 1
    · exact h22
    · exact h3 2
    · rw [hSym 3 0]; exact h0 3
    · rw [hSym 3 1]; exact h3 1
    · rw [hSym 3 2]; exact h3 2
    · exact h3 3
  · rintro ⟨⟨a, b⟩, rfl⟩
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro i j
      fin_cases i <;> fin_cases j <;>
        simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    · intro j
      fin_cases j <;>
        simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    · intro i
      fin_cases i <;>
        simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    · simp [Fin.sum_univ_four, etaSign, gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]

/-- Linear independence of the two gravitational-wave polarizations `e_+` and `e_×`. -/
theorem tt_polarizations_linearly_independent (a b : ℝ)
    (h0 : gwWaveOfAmplitudes (a, b) = 0) : a = 0 ∧ b = 0 := by
  have h11 : gwWaveOfAmplitudes (a, b) 1 1 = 0 := by rw [h0]; rfl
  have h12 : gwWaveOfAmplitudes (a, b) 1 2 = 0 := by rw [h0]; rfl
  simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis] at h11 h12
  exact ⟨h11, h12⟩

/-- **Universal Reductio 4B (`M1Forced` Unique `(h_+, h_×)` Amplitude Decomposition):**
    Every TT gravitational wave `h` uniquely determines its `(h_+, h_×)` amplitude pair. -/
theorem tt_wave_decomposition_m1_forced (h : Matrix (Fin 4) (Fin 4) ℝ)
    (hTT : IsTTGravitationalWave h) :
    M1Forced (fun p : ℝ × ℝ => h = gwWaveOfAmplitudes p) (h 1 1, h 1 2) where
  forced := by
    rcases (tt_wave_iff_plus_cross h).mp hTT with ⟨⟨a, b⟩, hab⟩
    have ha : h 1 1 = a := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    have hb : h 1 2 = b := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    rw [ha, hb]; exact hab
  unique := by
    rintro ⟨a, b⟩ hab
    have ha : h 1 1 = a := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    have hb : h 1 2 = b := by
      rw [hab]; simp [gwWaveOfAmplitudes, gwPlusBasis, gwCrossBasis]
    ext <;> simp [ha, hb]

/-- Number of propagating massless helicity-2 gravitational-wave polarizations
    in `D` spacetime dimensions: `D * (D - 3) / 2`. -/
def gwPolarizations (D : ℕ) : ℕ := D * (D - 3) / 2

lemma gwPolarizations_3 : gwPolarizations 3 = 0 := rfl
lemma gwPolarizations_4 : gwPolarizations 4 = 2 := rfl

end D0.Condensed.LeviCivitaGeodesicBianchi
