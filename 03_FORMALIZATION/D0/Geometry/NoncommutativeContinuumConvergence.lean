import D0.Geometry.NoncommutativeMatrixPropinquity

/-!
# Continuum Cauchy Convergence of Noncommutative Curved Matrix Algebras `C(X_N) ⊗ M_4(ℂ)`

Advances `NoncommutativeMatrixPropinquity.lean` from fixed-radius tunnels (`extent ~ 1/4`)
to **sharp `O(1 / min(N, M))` continuum Cauchy convergence** of the noncommutative matrix
algebra tower `C(X_{10^k}) ⊗ M_4(ℂ)` in the genuine Latrémolière dual trek quantum
propinquity metric `Λ*_{NC, ℓ¹}`:

1. **4-Torus `ℓ¹` Metric `torusL1Dist` & Exact Equivalence to `torusDist`**:
   - `torusL1Dist x y = ∑ r : Fin 4, circleDist (x r) (y r)`, satisfying all metric axioms
     plus `torusDist x y ≤ torusL1Dist x y ≤ 4 * torusDist x y` and covering radius `2 / N`.

2. **Exact 1D & Iterated 4D Periodic Multilinear Interpolation on `Matrix (Fin 4) (Fin 4) ℂ`**:
   - `interp1D` and `interp4D` extend any matrix-valued grid function `A : X_N → M_4(ℂ)` to
     all of `[0, 1)⁴` as a convex combination of grid values, satisfying:
     - **Exact grid interpolation (`interp4D_embedGrid`)**: `interp4D hN A (embedGrid N x) = A x`.
     - **Exact constant-1 `ℓ¹`-Lipschitz preservation (`interp4D_lip`)**:
       `‖interp4D hN A u - interp4D hN A v‖_F ≤ L_{N, ℓ¹}(A) · torusL1Dist u v`.
     - **Exact constant-1 commutator preservation (`interp4D_comm_le`)**:
       `‖[γ_μ, interp4D hN A u]‖_F ≤ fullGammaLipNorm hN A`.

3. **Sharp Noncommutative Multilinear Tunnels, All 4 Metric Axioms & Golden Cauchy Tower**:
   - Using `interp4D` for both `quotient_left_lift` and `quotient_right_lift`, we construct
     `constructSharpNCTunnel hN hM ε hε` with extent `max (1 / N) (1 / M) + ε / 2`.
   - Proves all 4 metric axioms for `ncL1TrekPropinquity` (nonnegativity, reflexivity,
     symmetry, **exact triangle inequality**, and **exact definiteness** `= 0 ↔ N = M`),
     together with the **two-sided sharp bounds**:
       `1 / (4 * max(N, M)) ≤ Λ*_{NC, ℓ¹}(N, M) ≤ max(1 / N, 1 / M)` (for `N ≠ M`).
   - Proves **exact Cauchy convergence** of the noncommutative `10^k` matrix tower:
       `Λ*_{NC, ℓ¹}(10^k, 10^m) ≤ 1 / 10^k` for all `k ≤ m`,
     and the **golden-step bound** `Λ*_{NC, ℓ¹}(10^k, 10^{k+1}) ≤ goldenMetricStep 1 k = δ₀^k`.

4. **Quantitative Curved-Coframe Stability (`curvedDiracLipNorm_sub_le`)**:
   - Perturbing a spatially varying curved coframe `e₁ → e₂` by `‖e₁ x μ - e₂ x μ‖ ≤ δ`
     changes `curvedDiracLipNorm` by at most `16 · δ · ‖A‖_{∞,F}`.

Epistemic boundary: `GR_closed=false`.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Geometry.NoncommutativeContinuumConvergence

open Complex Matrix Finset
open D0.Geometry.NoncommutativeDiracPropinquity
open D0.Geometry.NoncommutativeMatrixPropinquity
open D0.Condensed.GenuinePropinquity

noncomputable section

/-! ## Part 1: 4-Torus `ℓ¹` Metric `torusL1Dist` & Metric Equivalence -/

/-- Periodic `ℓ¹` (Manhattan) metric on the 4-torus `[0, 1)⁴`:
    `torusL1Dist x y = ∑ r : Fin 4, circleDist (x r) (y r)`. -/
def torusL1Dist (x y : Fin 4 → ℝ) : ℝ :=
  ∑ r : Fin 4, circleDist (x r) (y r)

theorem torusL1Dist_nonneg {x y : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r ≤ 1) (hy : ∀ r, 0 ≤ y r ∧ y r ≤ 1) :
    0 ≤ torusL1Dist x y :=
  Finset.sum_nonneg fun r _ => circleDist_nonneg (hx r).1 (hx r).2 (hy r).1 (hy r).2

theorem torusL1Dist_self (x : Fin 4 → ℝ) : torusL1Dist x x = 0 := by
  simp [torusL1Dist, circleDist_self]

theorem torusL1Dist_symm (x y : Fin 4 → ℝ) : torusL1Dist x y = torusL1Dist y x :=
  Finset.sum_congr rfl fun r _ => circleDist_symm (x r) (y r)

theorem torusL1Dist_triangle {x y z : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r ≤ 1)
    (hy : ∀ r, 0 ≤ y r ∧ y r ≤ 1)
    (hz : ∀ r, 0 ≤ z r ∧ z r ≤ 1) :
    torusL1Dist x z ≤ torusL1Dist x y + torusL1Dist y z := by
  unfold torusL1Dist
  rw [← Finset.sum_add_distrib]
  exact Finset.sum_le_sum fun r _ =>
    circleDist_triangle (hx r).1 (hx r).2 (hy r).1 (hy r).2 (hz r).1 (hz r).2

theorem torusDist_le_torusL1Dist {x y : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r ≤ 1) (hy : ∀ r, 0 ≤ y r ∧ y r ≤ 1) :
    torusDist x y ≤ torusL1Dist x y := by
  rw [torusDist_le_iff]
  intro r
  exact Finset.single_le_sum (f := fun s : Fin 4 => circleDist (x s) (y s))
    (fun s _ => circleDist_nonneg (hx s).1 (hx s).2 (hy s).1 (hy s).2) (Finset.mem_univ r)

theorem torusL1Dist_le_four_torusDist (x y : Fin 4 → ℝ) :
    torusL1Dist x y ≤ 4 * torusDist x y := by
  unfold torusL1Dist
  calc ∑ r : Fin 4, circleDist (x r) (y r)
      ≤ ∑ _r : Fin 4, torusDist x y := Finset.sum_le_sum fun r _ => circleDist_le_torusDist x y r
    _ = 4 * torusDist x y := by simp

theorem torusL1Dist_eq_zero_iff {x y : Fin 4 → ℝ}
    (hx : ∀ r, 0 ≤ x r ∧ x r < 1) (hy : ∀ r, 0 ≤ y r ∧ y r < 1) :
    torusL1Dist x y = 0 ↔ x = y := by
  constructor
  · intro h
    have hsup : torusDist x y = 0 := le_antisymm
      (h ▸ torusDist_le_torusL1Dist (fun r => ⟨(hx r).1, (hx r).2.le⟩)
        (fun r => ⟨(hy r).1, (hy r).2.le⟩))
      (torusDist_nonneg (fun r => ⟨(hx r).1, (hx r).2.le⟩) (fun r => ⟨(hy r).1, (hy r).2.le⟩))
    exact (torusDist_eq_zero_iff hx hy).mp hsup
  · rintro rfl
    exact torusL1Dist_self x

theorem exists_gridSite_close_l1 (N : ℕ) (hN : 0 < N) (x : Fin 4 → ℝ)
    (hx : ∀ r, 0 ≤ x r ∧ x r < 1) :
    ∃ k : GridSite N, torusL1Dist x (embedGrid N k) ≤ 2 / (N : ℝ) := by
  obtain ⟨k, hk⟩ := exists_gridSite_close N hN x hx
  refine ⟨k, (torusL1Dist_le_four_torusDist x (embedGrid N k)).trans ?_⟩
  have h4 : 4 * (1 / (2 * (N : ℝ))) = 2 / (N : ℝ) := by ring
  linarith

/-! ## Part 2: Exact 1D & Iterated 4D Periodic Multilinear Interpolation on `M_4(ℂ)` -/

theorem frobNorm_smul_real {ι : Type*} [Fintype ι] (r : ℝ) (M : Matrix ι ι ℂ) :
    frobNorm (((r : ℂ)) • M) = |r| * frobNorm M := by
  unfold frobNorm
  have hsum : (∑ i : ι, ∑ j : ι, ‖((r : ℂ) • M) i j‖ ^ 2) =
      |r| ^ 2 * ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    simp only [Matrix.smul_apply, smul_eq_mul, norm_mul, Complex.norm_real, Real.norm_eq_abs, mul_pow]
  rw [hsum, Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq (abs_nonneg _)]

/-- 1D periodic linear interpolation of `f : Fin N → Matrix (Fin 4) (Fin 4) ℂ` at `u ∈ [0, 1)`. -/
def interp1D {N : ℕ} (hN : 0 < N) (f : Fin N → Matrix (Fin 4) (Fin 4) ℂ) (u : ℝ) :
    Matrix (Fin 4) (Fin 4) ℂ :=
  let q : ℕ := Nat.floor ((N : ℝ) * u)
  let t : ℝ := (N : ℝ) * u - (q : ℝ)
  let i0 : Fin N := ⟨q % N, Nat.mod_lt q hN⟩
  let i1 : Fin N := ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩
  (((1 - t : ℝ) : ℂ)) • f i0 + ((t : ℂ)) • f i1

/-- Exact grid-point recovery for `interp1D`: `interp1D hN f (k / N) = f k`. -/
theorem interp1D_gridCoord {N : ℕ} (hN : 0 < N) (f : Fin N → Matrix (Fin 4) (Fin 4) ℂ) (k : Fin N) :
    interp1D hN f (gridCoord N k) = f k := by
  unfold interp1D gridCoord
  have hNr : (N : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr (Nat.pos_iff_ne_zero.mp hN)
  have hNu : (N : ℝ) * ((k.val : ℝ) / (N : ℝ)) = (k.val : ℝ) := by field_simp [hNr]
  have hfl : Nat.floor ((N : ℝ) * ((k.val : ℝ) / (N : ℝ))) = k.val := by
    rw [hNu, Nat.floor_natCast]
  simp only [hfl, hNu, sub_self, sub_zero, Nat.mod_eq_of_lt k.isLt, Complex.ofReal_one,
    Complex.ofReal_zero, one_smul, zero_smul, add_zero]
  rfl

/-- Convexity of `interp1D` in Frobenius distance: if `‖f k - g k‖_F ≤ C` for all `k`,
    then `‖interp1D hN f u - interp1D hN g u‖_F ≤ C` for all `u ∈ [0, 1)`. -/
theorem interp1D_sub_le {N : ℕ} (hN : 0 < N) (f g : Fin N → Matrix (Fin 4) (Fin 4) ℂ)
    {u : ℝ} (hu0 : 0 ≤ u) {C : ℝ} (hfg : ∀ k : Fin N, frobNorm (f k - g k) ≤ C) :
    frobNorm (interp1D hN f u - interp1D hN g u) ≤ C := by
  unfold interp1D
  set q := Nat.floor ((N : ℝ) * u)
  set t := (N : ℝ) * u - (q : ℝ)
  have hNu_nn : 0 ≤ (N : ℝ) * u := by positivity
  have ht0 : 0 ≤ t := sub_nonneg.mpr (Nat.floor_le hNu_nn)
  have ht1 : t ≤ 1 := by
    have := Nat.lt_floor_add_one ((N : ℝ) * u)
    linarith
  have h1t : 0 ≤ 1 - t := by linarith
  have hdiff : ((((1 - t : ℝ) : ℂ)) • f ⟨q % N, Nat.mod_lt q hN⟩ +
        ((t : ℂ)) • f ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) -
      ((((1 - t : ℝ) : ℂ)) • g ⟨q % N, Nat.mod_lt q hN⟩ +
        ((t : ℂ)) • g ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) =
      (((1 - t : ℝ) : ℂ)) • (f ⟨q % N, Nat.mod_lt q hN⟩ - g ⟨q % N, Nat.mod_lt q hN⟩) +
      ((t : ℂ)) • (f ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩ - g ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) := by
    ext i j; simp [smul_sub]; ring
  rw [hdiff]
  refine (frobNorm_add_le _ _).trans ?_
  rw [frobNorm_smul_real, frobNorm_smul_real, abs_of_nonneg h1t, abs_of_nonneg ht0]
  have h1 := mul_le_mul_of_nonneg_left (hfg ⟨q % N, Nat.mod_lt q hN⟩) h1t
  have h2 := mul_le_mul_of_nonneg_left (hfg ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) ht0
  linarith

/-- Convexity of `interp1D` for matrix commutators `[D, ·]`:
    if `‖[D, f k]‖_F ≤ C` for all `k`, then `‖[D, interp1D hN f u]‖_F ≤ C`. -/
theorem interp1D_comm_le {N : ℕ} (hN : 0 < N) (D : Matrix (Fin 4) (Fin 4) ℂ)
    (f : Fin N → Matrix (Fin 4) (Fin 4) ℂ) {u : ℝ} (hu0 : 0 ≤ u) {C : ℝ}
    (hf : ∀ k : Fin N, frobNorm (matComm D (f k)) ≤ C) :
    frobNorm (matComm D (interp1D hN f u)) ≤ C := by
  unfold interp1D
  set q := Nat.floor ((N : ℝ) * u)
  set t := (N : ℝ) * u - (q : ℝ)
  have hNu_nn : 0 ≤ (N : ℝ) * u := by positivity
  have ht0 : 0 ≤ t := sub_nonneg.mpr (Nat.floor_le hNu_nn)
  have ht1 : t ≤ 1 := by linarith [Nat.lt_floor_add_one ((N : ℝ) * u)]
  have h1t : 0 ≤ 1 - t := by linarith
  have hlin : matComm D ((((1 - t : ℝ) : ℂ)) • f ⟨q % N, Nat.mod_lt q hN⟩ +
        ((t : ℂ)) • f ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) =
      (((1 - t : ℝ) : ℂ)) • matComm D (f ⟨q % N, Nat.mod_lt q hN⟩) +
      ((t : ℂ)) • matComm D (f ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) := by
    unfold matComm
    simp [Matrix.mul_add, Matrix.add_mul, Matrix.mul_smul, Matrix.smul_mul]
    abel
  rw [hlin]
  refine (frobNorm_add_le _ _).trans ?_
  rw [frobNorm_smul_real, frobNorm_smul_real, abs_of_nonneg h1t, abs_of_nonneg ht0]
  have h1 := mul_le_mul_of_nonneg_left (hf ⟨q % N, Nat.mod_lt q hN⟩) h1t
  have h2 := mul_le_mul_of_nonneg_left (hf ⟨(q + 1) % N, Nat.mod_lt (q + 1) hN⟩) ht0
  linarith

private lemma circleDist_step_le {N : ℕ} (hN : 0 < N) (j : ℕ) :
    circleDist (gridCoord N ⟨j % N, Nat.mod_lt j hN⟩)
      (gridCoord N ⟨(j + 1) % N, Nat.mod_lt (j + 1) hN⟩) ≤ 1 / (N : ℝ) := by
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  unfold circleDist gridCoord
  by_cases hwrap : j % N + 1 < N
  · have hmod : (j + 1) % N = j % N + 1 := by omega
    rw [hmod]
    refine (min_le_left _ _).trans ?_
    have hsub : ((j % N : ℕ) : ℝ) / (N : ℝ) - (((j % N + 1 : ℕ) : ℝ) / (N : ℝ)) = -(1 / (N : ℝ)) := by
      push_cast; field_simp; ring
    rw [hsub, abs_neg, abs_of_pos (div_pos one_pos hNr)]
  · have hlast : j % N = N - 1 := by omega
    have hnext : (j + 1) % N = 0 := by omega
    rw [hlast, hnext]
    by_cases hN1 : N = 1
    · subst hN1; simp
    · refine (min_le_right _ _).trans ?_
      have hge1 : 1 ≤ N := hN
      have hsub : (((N - 1 : ℕ) : ℝ) / (N : ℝ) - ((0 : ℕ) : ℝ) / (N : ℝ)) = 1 - 1 / (N : ℝ) := by
        rw [Nat.cast_sub hge1]; push_cast; field_simp; ring
      rw [hsub, abs_of_nonneg (by
        have h1 : (1 : ℝ) ≤ (N : ℝ) := by exact_mod_cast hN
        have hdiv : 1 / (N : ℝ) ≤ 1 := (div_le_one hNr).mpr h1
        linarith)]
      linarith

private lemma frobNorm_chain_le {N : ℕ} (hN : 0 < N) (f : Fin N → Matrix (Fin 4) (Fin 4) ℂ)
    {L : ℝ} (hL : 0 ≤ L)
    (hstep : ∀ j : ℕ, frobNorm (f ⟨(j + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨j % N, Nat.mod_lt _ hN⟩) ≤ L / (N : ℝ))
    (a k : ℕ) :
    frobNorm (f ⟨(a + k) % N, Nat.mod_lt _ hN⟩ - f ⟨a % N, Nat.mod_lt _ hN⟩) ≤ (k : ℝ) * (L / (N : ℝ)) := by
  induction k with
  | zero => simp [frobNorm_zero]
  | succ m ih =>
    have hsplit : f ⟨(a + (m + 1)) % N, Nat.mod_lt _ hN⟩ - f ⟨a % N, Nat.mod_lt _ hN⟩ =
        (f ⟨((a + m) + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨(a + m) % N, Nat.mod_lt _ hN⟩) +
        (f ⟨(a + m) % N, Nat.mod_lt _ hN⟩ - f ⟨a % N, Nat.mod_lt _ hN⟩) := by
      have hidx : (⟨(a + (m + 1)) % N, Nat.mod_lt _ hN⟩ : Fin N) =
          ⟨((a + m) + 1) % N, Nat.mod_lt _ hN⟩ := by
        simp [Nat.add_assoc]
      rw [hidx]
      abel
    rw [hsplit]
    refine (frobNorm_add_le _ _).trans ?_
    have hs := hstep (a + m)
    push_cast
    linarith

private lemma interp1D_lip_ordered {N : ℕ} (hN : 0 < N) (f : Fin N → Matrix (Fin 4) (Fin 4) ℂ)
    {L : ℝ} (hL : 0 ≤ L)
    (hstep : ∀ j : ℕ, frobNorm (f ⟨(j + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨j % N, Nat.mod_lt _ hN⟩) ≤ L / (N : ℝ))
    {u v : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) (hv0 : 0 ≤ v) (hv1 : v < 1) (huv : u ≤ v) :
    frobNorm (interp1D hN f v - interp1D hN f u) ≤ L * circleDist u v := by
  have hNr : (0 : ℝ) < (N : ℝ) := by exact_mod_cast hN
  set qu := Nat.floor ((N : ℝ) * u)
  set qv := Nat.floor ((N : ℝ) * v)
  set tu := (N : ℝ) * u - (qu : ℝ)
  set tv := (N : ℝ) * v - (qv : ℝ)
  have hqu_lt : qu < N := (Nat.floor_lt (by positivity)).mpr (by nlinarith)
  have hqv_lt : qv < N := (Nat.floor_lt (by positivity)).mpr (by nlinarith)
  have hqu_le_qv : qu ≤ qv := Nat.floor_mono (mul_le_mul_of_nonneg_left huv hNr.le)
  have htu0 : 0 ≤ tu := sub_nonneg.mpr (Nat.floor_le (by positivity))
  have htu1 : tu ≤ 1 := by linarith [Nat.lt_floor_add_one ((N : ℝ) * u)]
  have htv0 : 0 ≤ tv := sub_nonneg.mpr (Nat.floor_le (by positivity))
  have htv1 : tv ≤ 1 := by linarith [Nat.lt_floor_add_one ((N : ℝ) * v)]
  have h1tu : 0 ≤ 1 - tu := by linarith
  have h1tv : 0 ≤ 1 - tv := by linarith
  have hdirect : frobNorm (interp1D hN f v - interp1D hN f u) ≤ L * (v - u) := by
    by_cases heq : qu = qv
    · have hsub : interp1D hN f v - interp1D hN f u =
          (((tv - tu : ℝ) : ℂ)) • (f ⟨(qu + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨qu % N, Nat.mod_lt _ hN⟩) := by
        unfold interp1D
        change ((((1 - tv : ℝ) : ℂ)) • f ⟨qv % N, _⟩ + ((tv : ℂ)) • f ⟨(qv + 1) % N, _⟩) -
          ((((1 - tu : ℝ) : ℂ)) • f ⟨qu % N, _⟩ + ((tu : ℂ)) • f ⟨(qu + 1) % N, _⟩) = _
        rw [← heq]
        ext i j; simp; push_cast; ring
      rw [hsub, frobNorm_smul_real]
      have htvu : tv - tu = (N : ℝ) * (v - u) := by
        have hqeq : (qv : ℝ) = (qu : ℝ) := by exact_mod_cast heq.symm
        dsimp only [tv, tu]; linarith
      rw [htvu, abs_of_nonneg (mul_nonneg hNr.le (sub_nonneg.mpr huv))]
      calc (N : ℝ) * (v - u) * frobNorm (f ⟨(qu + 1) % N, _⟩ - f ⟨qu % N, _⟩)
          ≤ (N : ℝ) * (v - u) * (L / (N : ℝ)) :=
            mul_le_mul_of_nonneg_left (hstep qu) (mul_nonneg hNr.le (sub_nonneg.mpr huv))
        _ = L * (v - u) := by field_simp [ne_of_gt hNr]
    · have hlt : qu + 1 ≤ qv := by omega
      let d := qv - (qu + 1)
      have hqv_eq : qu + 1 + d = qv := by omega
      have hsplit : interp1D hN f v - interp1D hN f u =
          ((tv : ℂ)) • (f ⟨(qv + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨qv % N, Nat.mod_lt _ hN⟩) +
          (f ⟨(qu + 1 + d) % N, Nat.mod_lt _ hN⟩ - f ⟨(qu + 1) % N, Nat.mod_lt _ hN⟩) +
          (((1 - tu : ℝ) : ℂ)) • (f ⟨(qu + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨qu % N, Nat.mod_lt _ hN⟩) := by
        unfold interp1D
        change ((((1 - tv : ℝ) : ℂ)) • f ⟨qv % N, _⟩ + ((tv : ℂ)) • f ⟨(qv + 1) % N, _⟩) -
          ((((1 - tu : ℝ) : ℂ)) • f ⟨qu % N, _⟩ + ((tu : ℂ)) • f ⟨(qu + 1) % N, _⟩) = _
        have hidx : (⟨(qu + 1 + d) % N, Nat.mod_lt _ hN⟩ : Fin N) = ⟨qv % N, Nat.mod_lt _ hN⟩ := by
          simp [hqv_eq]
        rw [hidx]
        ext i j; simp; push_cast; ring
      rw [hsplit]
      have h1 := (frobNorm_add_le _ _).trans (add_le_add (frobNorm_add_le _ _) le_rfl)
      rw [frobNorm_smul_real, frobNorm_smul_real, abs_of_nonneg htv0, abs_of_nonneg h1tu] at h1
      have hA := mul_le_mul_of_nonneg_left (hstep qv) htv0
      have hB := frobNorm_chain_le hN f hL hstep (qu + 1) d
      have hC := mul_le_mul_of_nonneg_left (hstep qu) h1tu
      have hlen : tv + (d : ℝ) + (1 - tu) = (N : ℝ) * (v - u) := by
        have hd : (d : ℝ) = (qv : ℝ) - ((qu : ℝ) + 1) := by
          have : (qu + 1 + d : ℝ) = (qv : ℝ) := by exact_mod_cast hqv_eq
          linarith
        dsimp only [tv, tu]; linarith
      have hsum : (tv + (d : ℝ) + (1 - tu)) * (L / (N : ℝ)) = L * (v - u) := by
        rw [hlen]; field_simp [ne_of_gt hNr]
      nlinarith
  have hwrap : frobNorm (interp1D hN f v - interp1D hN f u) ≤ L * (1 - (v - u)) := by
    let d := (N - 1 - qv) + qu
    have hmod_eq : (qv + 1 + d) % N = qu % N := by
      have : qv + 1 + d = N + qu := by omega
      rw [this, Nat.add_mod_left]
    have hsplit : interp1D hN f u - interp1D hN f v =
        ((tu : ℂ)) • (f ⟨(qu + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨qu % N, Nat.mod_lt _ hN⟩) +
        (f ⟨(qv + 1 + d) % N, Nat.mod_lt _ hN⟩ - f ⟨(qv + 1) % N, Nat.mod_lt _ hN⟩) +
        (((1 - tv : ℝ) : ℂ)) • (f ⟨(qv + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨qv % N, Nat.mod_lt _ hN⟩) := by
      unfold interp1D
      change ((((1 - tu : ℝ) : ℂ)) • f ⟨qu % N, _⟩ + ((tu : ℂ)) • f ⟨(qu + 1) % N, _⟩) -
        ((((1 - tv : ℝ) : ℂ)) • f ⟨qv % N, _⟩ + ((tv : ℂ)) • f ⟨(qv + 1) % N, _⟩) = _
      have hidx : (⟨(qv + 1 + d) % N, Nat.mod_lt _ hN⟩ : Fin N) = ⟨qu % N, Nat.mod_lt _ hN⟩ := by
        exact Fin.ext hmod_eq
      rw [hidx]
      ext i j; simp; push_cast; ring
    have hsym : frobNorm (interp1D hN f v - interp1D hN f u) =
        frobNorm (interp1D hN f u - interp1D hN f v) := by
      unfold frobNorm; congr 1
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      simp [norm_sub_rev]
    rw [hsym, hsplit]
    have h1 := (frobNorm_add_le _ _).trans (add_le_add (frobNorm_add_le _ _) le_rfl)
    rw [frobNorm_smul_real, frobNorm_smul_real, abs_of_nonneg htu0, abs_of_nonneg h1tv] at h1
    have hA := mul_le_mul_of_nonneg_left (hstep qu) htu0
    have hB := frobNorm_chain_le hN f hL hstep (qv + 1) d
    have hC := mul_le_mul_of_nonneg_left (hstep qv) h1tv
    have hlen : tu + (d : ℝ) + (1 - tv) = (N : ℝ) * (1 - (v - u)) := by
      have hd : (d : ℝ) = (N : ℝ) - 1 - (qv : ℝ) + (qu : ℝ) := by
        have h1 : qv + 1 + d = N + qu := by omega
        have h2 : (qv : ℝ) + 1 + (d : ℝ) = (N : ℝ) + (qu : ℝ) := by exact_mod_cast h1
        linarith
      dsimp only [tu, tv]; linarith
    have hsum : (tu + (d : ℝ) + (1 - tv)) * (L / (N : ℝ)) = L * (1 - (v - u)) := by
      rw [hlen]; field_simp [ne_of_gt hNr]
    nlinarith
  unfold circleDist
  rw [abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr huv)]
  rcases min_choice (v - u) (1 - (v - u)) with hm | hm
  · rw [hm]; exact hdirect
  · rw [hm]; exact hwrap

/-- **Exact Constant-1 1D Periodic Interpolation Lipschitz Theorem**:
    If `‖f a - f b‖_F ≤ L · circleDist (a/N) (b/N)` for all `a, b : Fin N`, then
    `‖interp1D hN f u - interp1D hN f v‖_F ≤ L · circleDist u v` for all `u, v ∈ [0, 1)`. -/
theorem interp1D_lip {N : ℕ} (hN : 0 < N) (f : Fin N → Matrix (Fin 4) (Fin 4) ℂ)
    {L : ℝ} (hL : 0 ≤ L)
    (hf : ∀ a b : Fin N, frobNorm (f a - f b) ≤ L * circleDist (gridCoord N a) (gridCoord N b))
    {u v : ℝ} (hu0 : 0 ≤ u) (hu1 : u < 1) (hv0 : 0 ≤ v) (hv1 : v < 1) :
    frobNorm (interp1D hN f u - interp1D hN f v) ≤ L * circleDist u v := by
  have hstep : ∀ j : ℕ, frobNorm (f ⟨(j + 1) % N, Nat.mod_lt _ hN⟩ - f ⟨j % N, Nat.mod_lt _ hN⟩) ≤
      L / (N : ℝ) := by
    intro j
    have h1 := hf ⟨(j + 1) % N, Nat.mod_lt _ hN⟩ ⟨j % N, Nat.mod_lt _ hN⟩
    rw [circleDist_symm] at h1
    exact h1.trans (by
      have := mul_le_mul_of_nonneg_left (circleDist_step_le hN j) hL
      rwa [mul_one_div] at this)
  rcases le_total u v with huv | hvu
  · have hsym : frobNorm (interp1D hN f u - interp1D hN f v) =
        frobNorm (interp1D hN f v - interp1D hN f u) := by
      unfold frobNorm; congr 1
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
      simp [norm_sub_rev]
    rw [hsym]
    exact interp1D_lip_ordered hN f hL hstep hu0 hu1 hv0 hv1 huv
  · rw [circleDist_symm]
    exact interp1D_lip_ordered hN f hL hstep hv0 hv1 hu0 hu1 hvu

/-- Iterated 4D periodic multilinear interpolation of `A : MatStageAlg N` to `[0, 1)⁴`. -/
def interp4D {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) (u : Fin 4 → ℝ) :
    Matrix (Fin 4) (Fin 4) ℂ :=
  interp1D hN (fun k0 =>
    interp1D hN (fun k1 =>
      interp1D hN (fun k2 =>
        interp1D hN (fun k3 =>
          A (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => k3))
          (u 3))
        (u 2))
      (u 1))
    (u 0)

/-- **Exact 4D Grid Recovery**: `interp4D hN A (embedGrid N x) = A x` identically! -/
theorem interp4D_embedGrid {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) (x : GridSite N) :
    interp4D hN A (embedGrid N x) = A x := by
  unfold interp4D embedGrid
  rw [interp1D_gridCoord, interp1D_gridCoord, interp1D_gridCoord, interp1D_gridCoord]
  congr 1
  funext r
  fin_cases r <;> rfl

/-- **Exact Constant-1 Commutator Preservation under 4D Multilinear Interpolation**:
    `‖[D, interp4D hN A u]‖_F ≤ C` whenever `∀ x, ‖[D, A x]‖_F ≤ C`. -/
theorem interp4D_comm_le {N : ℕ} (hN : 0 < N) (D : Matrix (Fin 4) (Fin 4) ℂ)
    (A : MatStageAlg N) {u : Fin 4 → ℝ} (hu : ∀ r, 0 ≤ u r) {C : ℝ}
    (hA : ∀ x : GridSite N, frobNorm (matComm D (A x)) ≤ C) :
    frobNorm (matComm D (interp4D hN A u)) ≤ C := by
  unfold interp4D
  exact interp1D_comm_le hN D _ (hu 0) fun k0 =>
    interp1D_comm_le hN D _ (hu 1) fun k1 =>
      interp1D_comm_le hN D _ (hu 2) fun k2 =>
        interp1D_comm_le hN D _ (hu 3) fun k3 =>
          hA (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => k3)

/-! ## Part 3: Noncommutative `ℓ¹`-Torus Lip-Norm `ncL1FullLipNorm` & Exact Interpolation Bound -/

/-- `ℓ¹`-torus pairwise Frobenius slope on `MatStageAlg N`. -/
def matL1GridSlope {N : ℕ} (A : MatStageAlg N) (p : GridSite N × GridSite N) : ℝ :=
  if p.1 = p.2 then 0 else frobNorm (A p.1 - A p.2) / torusL1Dist (embedGrid N p.1) (embedGrid N p.2)

/-- `ℓ¹`-torus base Lipschitz seminorm `L_N^{base, ℓ¹}(A)` on `MatStageAlg N`. -/
def matL1LipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ℝ :=
  Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩), Finset.mem_univ _⟩ (matL1GridSlope A)

theorem matL1LipNorm_nonneg {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    0 ≤ matL1LipNorm hN A := by
  let p₀ : GridSite N × GridSite N := (fun _ => ⟨0, hN⟩, fun _ => ⟨0, hN⟩)
  exact (by simp [matL1GridSlope] : 0 ≤ matL1GridSlope A p₀).trans
    (Finset.le_sup' (matL1GridSlope A) (Finset.mem_univ p₀))

theorem frobNorm_sub_le_matL1LipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) (x y : GridSite N) :
    frobNorm (A x - A y) ≤ matL1LipNorm hN A * torusL1Dist (embedGrid N x) (embedGrid N y) := by
  by_cases hxy : x = y
  · subst hxy; simp [frobNorm_zero, torusL1Dist_self]
  · have hpos : 0 < torusL1Dist (embedGrid N x) (embedGrid N y) := by
      have hne : torusL1Dist (embedGrid N x) (embedGrid N y) ≠ 0 := fun hz =>
        hxy (embedGrid_injective ((torusL1Dist_eq_zero_iff (embedGrid_bounds N x)
          (embedGrid_bounds N y)).mp hz))
      exact lt_of_le_of_ne
        (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)) (Ne.symm hne)
    have hle : matL1GridSlope A (x, y) ≤ matL1LipNorm hN A :=
      Finset.le_sup' (matL1GridSlope A) (Finset.mem_univ (x, y))
    unfold matL1GridSlope at hle
    simp only [hxy, ↓reduceIte] at hle
    exact (div_le_iff₀ hpos).mp hle

theorem matL1LipNorm_le_of_bound {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) {K : ℝ} (hK : 0 ≤ K)
    (h : ∀ x y : GridSite N, frobNorm (A x - A y) ≤ K * torusL1Dist (embedGrid N x) (embedGrid N y)) :
    matL1LipNorm hN A ≤ K := by
  unfold matL1LipNorm
  rw [Finset.sup'_le_iff]
  rintro ⟨x, y⟩ _
  unfold matL1GridSlope
  split_ifs with hxy
  · exact hK
  · have hpos : 0 < torusL1Dist (embedGrid N x) (embedGrid N y) := by
      have hne : torusL1Dist (embedGrid N x) (embedGrid N y) ≠ 0 := fun hz =>
        hxy (embedGrid_injective ((torusL1Dist_eq_zero_iff (embedGrid_bounds N x)
          (embedGrid_bounds N y)).mp hz))
      exact lt_of_le_of_ne
        (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y)) (Ne.symm hne)
    exact (div_le_iff₀ hpos).mpr (h x y)

/-- **Exact Noncommutative `ℓ¹`-Base Leibniz Inequality**. -/
theorem matL1LipNorm_leibniz {N : ℕ} (hN : 0 < N) (A B : MatStageAlg N) :
    matL1LipNorm hN (matMul A B) ≤
      matSupFrobNorm hN A * matL1LipNorm hN B + matL1LipNorm hN A * matSupFrobNorm hN B := by
  refine matL1LipNorm_le_of_bound hN _
    (add_nonneg (mul_nonneg (matSupFrobNorm_nonneg hN A) (matL1LipNorm_nonneg hN B))
      (mul_nonneg (matL1LipNorm_nonneg hN A) (matSupFrobNorm_nonneg hN B))) fun x y => ?_
  have hsplit : A x * B x - A y * B y = A x * (B x - B y) + (A x - A y) * B y := by noncomm_ring
  unfold matMul
  rw [hsplit]
  have h1 : frobNorm (A x * (B x - B y)) ≤
      matSupFrobNorm hN A * (matL1LipNorm hN B * torusL1Dist (embedGrid N x) (embedGrid N y)) :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) (frobNorm_sub_le_matL1LipNorm hN B x y)
        (frobNorm_nonneg _) (matSupFrobNorm_nonneg hN A))
  have h2 : frobNorm ((A x - A y) * B y) ≤
      (matL1LipNorm hN A * torusL1Dist (embedGrid N x) (embedGrid N y)) * matSupFrobNorm hN B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_sub_le_matL1LipNorm hN A x y) (frobNorm_le_matSupFrobNorm hN B y)
        (frobNorm_nonneg _)
        (mul_nonneg (matL1LipNorm_nonneg hN A)
          (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le N y))))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- **Exact Constant-1 4D Periodic Multilinear Interpolation Lipschitz Theorem**:
    `‖interp4D hN A u - interp4D hN A v‖_F ≤ matL1LipNorm hN A · torusL1Dist u v`
    for **all** `u, v ∈ [0, 1)⁴` and **any** matrix field `A : C(X_N) ⊗ M_4(ℂ)`! -/
theorem interp4D_lip {N : ℕ} (hN : 0 < N) (A : MatStageAlg N)
    {u v : Fin 4 → ℝ} (hu : ∀ r, 0 ≤ u r ∧ u r < 1) (hv : ∀ r, 0 ≤ v r ∧ v r < 1) :
    frobNorm (interp4D hN A u - interp4D hN A v) ≤ matL1LipNorm hN A * torusL1Dist u v := by
  let L := matL1LipNorm hN A
  have hL : 0 ≤ L := matL1LipNorm_nonneg hN A
  -- Single-coordinate grid bounds from `matL1LipNorm`:
  have hg0 : ∀ (a b k1 k2 k3 : Fin N),
      frobNorm (A (fun r => match r with | 0 => a | 1 => k1 | 2 => k2 | 3 => k3) -
        A (fun r => match r with | 0 => b | 1 => k1 | 2 => k2 | 3 => k3)) ≤
        L * circleDist (gridCoord N a) (gridCoord N b) := by
    intro a b k1 k2 k3
    have h := frobNorm_sub_le_matL1LipNorm hN A
      (fun r => match r with | 0 => a | 1 => k1 | 2 => k2 | 3 => k3)
      (fun r => match r with | 0 => b | 1 => k1 | 2 => k2 | 3 => k3)
    simpa [torusL1Dist, embedGrid, Fin.sum_univ_four, circleDist_self] using h
  have hg1 : ∀ (k0 a b k2 k3 : Fin N),
      frobNorm (A (fun r => match r with | 0 => k0 | 1 => a | 2 => k2 | 3 => k3) -
        A (fun r => match r with | 0 => k0 | 1 => b | 2 => k2 | 3 => k3)) ≤
        L * circleDist (gridCoord N a) (gridCoord N b) := by
    intro k0 a b k2 k3
    have h := frobNorm_sub_le_matL1LipNorm hN A
      (fun r => match r with | 0 => k0 | 1 => a | 2 => k2 | 3 => k3)
      (fun r => match r with | 0 => k0 | 1 => b | 2 => k2 | 3 => k3)
    simpa [torusL1Dist, embedGrid, Fin.sum_univ_four, circleDist_self] using h
  have hg2 : ∀ (k0 k1 a b k3 : Fin N),
      frobNorm (A (fun r => match r with | 0 => k0 | 1 => k1 | 2 => a | 3 => k3) -
        A (fun r => match r with | 0 => k0 | 1 => k1 | 2 => b | 3 => k3)) ≤
        L * circleDist (gridCoord N a) (gridCoord N b) := by
    intro k0 k1 a b k3
    have h := frobNorm_sub_le_matL1LipNorm hN A
      (fun r => match r with | 0 => k0 | 1 => k1 | 2 => a | 3 => k3)
      (fun r => match r with | 0 => k0 | 1 => k1 | 2 => b | 3 => k3)
    simpa [torusL1Dist, embedGrid, Fin.sum_univ_four, circleDist_self] using h
  have hg3 : ∀ (k0 k1 k2 a b : Fin N),
      frobNorm (A (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => a) -
        A (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => b)) ≤
        L * circleDist (gridCoord N a) (gridCoord N b) := by
    intro k0 k1 k2 a b
    have h := frobNorm_sub_le_matL1LipNorm hN A
      (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => a)
      (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => b)
    simpa [torusL1Dist, embedGrid, Fin.sum_univ_four, circleDist_self] using h
  -- Step-by-step coordinate replacement `u = z0 → z1 → z2 → z3 → z4 = v`:
  let z1 : Fin 4 → ℝ := fun r => match r with | 0 => v 0 | 1 => u 1 | 2 => u 2 | 3 => u 3
  let z2 : Fin 4 → ℝ := fun r => match r with | 0 => v 0 | 1 => v 1 | 2 => u 2 | 3 => u 3
  let z3 : Fin 4 → ℝ := fun r => match r with | 0 => v 0 | 1 => v 1 | 2 => v 2 | 3 => u 3
  have hs0 : frobNorm (interp4D hN A u - interp4D hN A z1) ≤ L * circleDist (u 0) (v 0) := by
    unfold interp4D
    refine interp1D_lip hN _ hL (fun a b => ?_) (hu 0).1 (hu 0).2 (hv 0).1 (hv 0).2
    exact interp1D_sub_le hN _ _ (hu 1).1 fun k1 =>
      interp1D_sub_le hN _ _ (hu 2).1 fun k2 =>
        interp1D_sub_le hN _ _ (hu 3).1 fun k3 => hg0 a b k1 k2 k3
  have hs1 : frobNorm (interp4D hN A z1 - interp4D hN A z2) ≤ L * circleDist (u 1) (v 1) := by
    unfold interp4D
    refine interp1D_sub_le hN _ _ (hv 0).1 fun k0 => ?_
    refine interp1D_lip hN _ hL (fun a b => ?_) (hu 1).1 (hu 1).2 (hv 1).1 (hv 1).2
    exact interp1D_sub_le hN _ _ (hu 2).1 fun k2 =>
      interp1D_sub_le hN _ _ (hu 3).1 fun k3 => hg1 k0 a b k2 k3
  have hs2 : frobNorm (interp4D hN A z2 - interp4D hN A z3) ≤ L * circleDist (u 2) (v 2) := by
    unfold interp4D
    refine interp1D_sub_le hN _ _ (hv 0).1 fun k0 =>
      interp1D_sub_le hN _ _ (hv 1).1 fun k1 => ?_
    refine interp1D_lip hN _ hL (fun a b => ?_) (hu 2).1 (hu 2).2 (hv 2).1 (hv 2).2
    exact interp1D_sub_le hN _ _ (hu 3).1 fun k3 => hg2 k0 k1 a b k3
  have hs3 : frobNorm (interp4D hN A z3 - interp4D hN A v) ≤ L * circleDist (u 3) (v 3) := by
    unfold interp4D
    refine interp1D_sub_le hN _ _ (hv 0).1 fun k0 =>
      interp1D_sub_le hN _ _ (hv 1).1 fun k1 =>
        interp1D_sub_le hN _ _ (hv 2).1 fun k2 => ?_
    exact interp1D_lip hN _ hL (fun a b => hg3 k0 k1 k2 a b) (hu 3).1 (hu 3).2 (hv 3).1 (hv 3).2
  have htele : interp4D hN A u - interp4D hN A v =
      (interp4D hN A u - interp4D hN A z1) + (interp4D hN A z1 - interp4D hN A z2) +
      (interp4D hN A z2 - interp4D hN A z3) + (interp4D hN A z3 - interp4D hN A v) := by abel
  rw [htele]
  have htri := (frobNorm_add_le _ _).trans
    (add_le_add ((frobNorm_add_le _ _).trans (add_le_add (frobNorm_add_le _ _) le_rfl)) le_rfl)
  have hsum : L * torusL1Dist u v =
      L * circleDist (u 0) (v 0) + L * circleDist (u 1) (v 1) +
      L * circleDist (u 2) (v 2) + L * circleDist (u 3) (v 3) := by
    unfold torusL1Dist; simp only [Fin.sum_univ_four]; ring
  linarith

/-- Full noncommutative `ℓ¹`-torus Lip-norm on `C(X_N) ⊗ M_4(ℂ)`:
    `ncL1FullLipNorm hN A = max (matL1LipNorm hN A) (fullGammaLipNorm hN A)`. -/
def ncL1FullLipNorm {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ℝ :=
  max (matL1LipNorm hN A) (fullGammaLipNorm hN A)

theorem ncL1FullLipNorm_nonneg {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    0 ≤ ncL1FullLipNorm hN A :=
  (matL1LipNorm_nonneg hN A).trans (le_max_left _ _)

theorem ncL1FullLipNorm_leibniz {N : ℕ} (hN : 0 < N) (A B : MatStageAlg N) :
    ncL1FullLipNorm hN (matMul A B) ≤
      matSupFrobNorm hN A * ncL1FullLipNorm hN B +
      ncL1FullLipNorm hN A * matSupFrobNorm hN B := by
  unfold ncL1FullLipNorm
  refine max_le ?_ ?_
  · exact (matL1LipNorm_leibniz hN A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_left _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_left _ _) (matSupFrobNorm_nonneg hN B)))
  · exact (fullGammaLipNorm_leibniz hN A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_right _ _) (matSupFrobNorm_nonneg hN A))
        (mul_le_mul_of_nonneg_right (le_max_right _ _) (matSupFrobNorm_nonneg hN B)))

/-- `ncL1FullLipNorm hN (scalarMat f) ≤ stageLipNorm hN f` (since `torusDist ≤ torusL1Dist`). -/
theorem ncL1FullLipNorm_scalarMat_le {N : ℕ} (hN : 0 < N) (f : StageAlg N) :
    ncL1FullLipNorm hN (scalarMat f) ≤ stageLipNorm hN f := by
  refine max_le ?_ ?_
  · refine matL1LipNorm_le_of_bound hN (scalarMat f) (stageLipNorm_nonneg hN f) fun x y => ?_
    have hsub : scalarMat f x - scalarMat f y =
        ((((f x - f y) / 2 : ℝ) : ℂ)) • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
      unfold scalarMat; ext i j
      simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
      push_cast; ring
    rw [hsub, frobNorm_smul_one_fin4, abs_div, abs_of_pos (by norm_num : (0 : ℝ) < 2)]
    have h2 : 2 * (|f x - f y| / 2) = |f x - f y| := by ring
    rw [h2]
    exact (abs_sub_le_stageLipNorm hN f x y).trans
      (mul_le_mul_of_nonneg_left
        (torusDist_le_torusL1Dist (embedGrid_bounds_le N x) (embedGrid_bounds_le N y))
        (stageLipNorm_nonneg hN f))
  · unfold fullGammaLipNorm
    rw [Finset.sup'_le_iff]
    rintro ⟨x, μ⟩ _
    rw [scalarMat, (euclidGamma_commutant_is_scalar _).mpr ⟨((f x / 2 : ℝ) : ℂ), rfl⟩ μ, frobNorm_zero]
    exact stageLipNorm_nonneg hN f

/-- Grid-to-grid multilinear lift `liftMat hN hM A y := interp4D hN A (embedGrid M y)`. -/
def liftMat {N M : ℕ} (hN : 0 < N) (A : MatStageAlg N) : MatStageAlg M :=
  fun y => interp4D hN A (embedGrid M y)

theorem ncL1FullLipNorm_liftMat_le {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (A : MatStageAlg N) :
    ncL1FullLipNorm hM (liftMat hN A) ≤ ncL1FullLipNorm hN A := by
  refine max_le ?_ ?_
  · refine (matL1LipNorm_le_of_bound hM _ (matL1LipNorm_nonneg hN A) fun y1 y2 => ?_).trans
      (le_max_left _ _)
    exact interp4D_lip hN A (embedGrid_bounds M y1) (embedGrid_bounds M y2)
  · refine le_trans ?_ (le_max_right _ _)
    unfold fullGammaLipNorm
    rw [Finset.sup'_le_iff]
    rintro ⟨y, μ⟩ _
    exact interp4D_comm_le hN (euclidGamma μ) A (fun r => (embedGrid_bounds M y r).1) fun x =>
      Finset.le_sup' (fun p : GridSite N × Fin 4 =>
        frobNorm (matComm (euclidGamma p.2) (A p.1))) (Finset.mem_univ (x, μ))

/-! ## Part 4: Sharp Noncommutative Multilinear Tunnels, All 4 Metric Axioms & Golden Cauchy Tower -/

/-- **Admissible Noncommutative `ℓ¹`-Leibniz Tunnel** between `(C(X_N) ⊗ M_4(ℂ), L_N^{NC, ℓ¹})`
    and `(C(X_M) ⊗ M_4(ℂ), L_M^{NC, ℓ¹})`. -/
structure AdmissibleNCL1Tunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M) where
  lipD : MatStageAlg N → MatStageAlg M → ℝ
  lipD_nonneg : ∀ A B, 0 ≤ lipD A B
  lipD_leibniz : ∀ A1 B1 A2 B2,
    lipD (matMul A1 A2) (matMul B1 B2) ≤
      max (matSupFrobNorm hN A1) (matSupFrobNorm hM B1) * lipD A2 B2 +
      lipD A1 B1 * max (matSupFrobNorm hN A2) (matSupFrobNorm hM B2)
  quotient_left_ge : ∀ A B, ncL1FullLipNorm hN A ≤ lipD A B
  quotient_right_ge : ∀ A B, ncL1FullLipNorm hM B ≤ lipD A B
  quotient_left_lift : ∀ A : MatStageAlg N, ∃ B : MatStageAlg M, lipD A B = ncL1FullLipNorm hN A
  quotient_right_lift : ∀ B : MatStageAlg M, ∃ A : MatStageAlg N, lipD A B = ncL1FullLipNorm hM B
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  reach_left : ∀ ρ : TunnelState N M, ∃ μ : ScalarState N,
    ∀ A B, lipD A B ≤ 1 → |ncTunnelPair ρ A B - ncTunnelPair (pullbackLeft μ) A B| ≤ extent
  reach_right : ∀ ρ : TunnelState N M, ∃ ν : ScalarState M,
    ∀ A B, lipD A B ≤ 1 → |ncTunnelPair ρ A B - ncTunnelPair (pullbackRight ν) A B| ≤ extent

/-- Sharp cross-stage Frobenius `ℓ¹`-slope `(‖A x - B y‖_F) / (torusL1Dist (ι_N x) (ι_M y) + ε)`. -/
def ncSharpLip {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ)
    (A : MatStageAlg N) (B : MatStageAlg M) : ℝ :=
  max (max (ncL1FullLipNorm hN A) (ncL1FullLipNorm hM B))
    (Finset.univ.sup' ⟨(fun _ => ⟨0, hN⟩, fun _ => ⟨0, hM⟩), Finset.mem_univ _⟩
      (fun p : GridSite N × GridSite M =>
        frobNorm (A p.1 - B p.2) / (torusL1Dist (embedGrid N p.1) (embedGrid M p.2) + ε)))

/-- **Sharp Constructive Noncommutative Multilinear Tunnel** between `C(X_N) ⊗ M_4(ℂ)` and
    `C(X_M) ⊗ M_4(ℂ)` for all `N, M > 0` and `ε > 0`, with extent `max (1 / N) (1 / M) + ε / 2`! -/
def constructSharpNCTunnel {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (ε : ℝ) (hε : 0 < ε) :
    AdmissibleNCL1Tunnel hN hM where
  lipD := ncSharpLip hN hM ε
  lipD_nonneg A B := (ncL1FullLipNorm_nonneg hN A).trans ((le_max_left _ _).trans (le_max_left _ _))
  lipD_leibniz A1 B1 A2 B2 := by
    let M1 := max (matSupFrobNorm hN A1) (matSupFrobNorm hM B1)
    let M2 := max (matSupFrobNorm hN A2) (matSupFrobNorm hM B2)
    have hM1_nn : 0 ≤ M1 := (matSupFrobNorm_nonneg hN A1).trans (le_max_left _ _)
    have hL1_nn : 0 ≤ ncSharpLip hN hM ε A1 B1 :=
      (ncL1FullLipNorm_nonneg hN A1).trans ((le_max_left _ _).trans (le_max_left _ _))
    unfold ncSharpLip
    refine max_le (max_le ?_ ?_) ?_
    · exact (ncL1FullLipNorm_leibniz hN A1 A2).trans
        (add_le_add
          (mul_le_mul (le_max_left _ _) ((le_max_left _ _).trans (le_max_left _ _))
            (ncL1FullLipNorm_nonneg hN A2) hM1_nn)
          (mul_le_mul ((le_max_left _ _).trans (le_max_left _ _)) (le_max_left _ _)
            (matSupFrobNorm_nonneg hN A2) hL1_nn))
    · exact (ncL1FullLipNorm_leibniz hM B1 B2).trans
        (add_le_add
          (mul_le_mul (le_max_right _ _) ((le_max_right _ _).trans (le_max_left _ _))
            (ncL1FullLipNorm_nonneg hM B2) hM1_nn)
          (mul_le_mul ((le_max_right _ _).trans (le_max_left _ _)) (le_max_right _ _)
            (matSupFrobNorm_nonneg hM B2) hL1_nn))
    · rw [Finset.sup'_le_iff]
      rintro ⟨x, y⟩ _
      have hden : 0 < torusL1Dist (embedGrid N x) (embedGrid M y) + ε :=
        add_pos_of_nonneg_of_pos
          (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
      rw [div_le_iff₀ hden]
      unfold matMul
      have hsplit : A1 x * A2 x - B1 y * B2 y = A1 x * (A2 x - B2 y) + (A1 x - B1 y) * B2 y := by
        noncomm_ring
      rw [hsplit]
      have hc1 : frobNorm (A1 x - B1 y) ≤
          ncSharpLip hN hM ε A1 B1 * (torusL1Dist (embedGrid N x) (embedGrid M y) + ε) := by
        have hle : frobNorm (A1 x - B1 y) / (torusL1Dist (embedGrid N x) (embedGrid M y) + ε) ≤
            ncSharpLip hN hM ε A1 B1 :=
          (Finset.le_sup' (fun p : GridSite N × GridSite M =>
            frobNorm (A1 p.1 - B1 p.2) / (torusL1Dist (embedGrid N p.1) (embedGrid M p.2) + ε))
            (Finset.mem_univ (x, y))).trans (le_max_right _ _)
        exact (div_le_iff₀ hden).mp hle
      have hc2 : frobNorm (A2 x - B2 y) ≤
          ncSharpLip hN hM ε A2 B2 * (torusL1Dist (embedGrid N x) (embedGrid M y) + ε) := by
        have hle : frobNorm (A2 x - B2 y) / (torusL1Dist (embedGrid N x) (embedGrid M y) + ε) ≤
            ncSharpLip hN hM ε A2 B2 :=
          (Finset.le_sup' (fun p : GridSite N × GridSite M =>
            frobNorm (A2 p.1 - B2 p.2) / (torusL1Dist (embedGrid N p.1) (embedGrid M p.2) + ε))
            (Finset.mem_univ (x, y))).trans (le_max_right _ _)
        exact (div_le_iff₀ hden).mp hle
      have h1 : frobNorm (A1 x * (A2 x - B2 y)) ≤
          M1 * (ncSharpLip hN hM ε A2 B2 * (torusL1Dist (embedGrid N x) (embedGrid M y) + ε)) :=
        (frobNorm_mul_le _ _).trans
          (mul_le_mul ((frobNorm_le_matSupFrobNorm hN A1 x).trans (le_max_left _ _)) hc2
            (frobNorm_nonneg _) hM1_nn)
      have h2 : frobNorm ((A1 x - B1 y) * B2 y) ≤
          (ncSharpLip hN hM ε A1 B1 * (torusL1Dist (embedGrid N x) (embedGrid M y) + ε)) * M2 :=
        (frobNorm_mul_le _ _).trans
          (mul_le_mul hc1 ((frobNorm_le_matSupFrobNorm hM B2 y).trans (le_max_right _ _))
            (frobNorm_nonneg _) (mul_nonneg hL1_nn hden.le))
      exact (frobNorm_add_le _ _).trans (by linarith)
  quotient_left_ge A B := (le_max_left _ _).trans (le_max_left _ _)
  quotient_right_ge A B := (le_max_right _ _).trans (le_max_left _ _)
  quotient_left_lift A := by
    refine ⟨liftMat hN A, le_antisymm ?_ ((le_max_left _ _).trans (le_max_left _ _))⟩
    unfold ncSharpLip
    refine max_le (max_le le_rfl (ncL1FullLipNorm_liftMat_le hN hM A)) ?_
    rw [Finset.sup'_le_iff]
    rintro ⟨x, y⟩ _
    have hden : 0 < torusL1Dist (embedGrid N x) (embedGrid M y) + ε :=
      add_pos_of_nonneg_of_pos
        (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
    rw [div_le_iff₀ hden]
    have hgrid : A x = interp4D hN A (embedGrid N x) := (interp4D_embedGrid hN A x).symm
    rw [hgrid]
    have hlip := interp4D_lip hN A (embedGrid_bounds N x) (embedGrid_bounds M y)
    have hbase : matL1LipNorm hN A ≤ ncL1FullLipNorm hN A := le_max_left _ _
    have hdnn := torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)
    nlinarith [matL1LipNorm_nonneg hN A, ncL1FullLipNorm_nonneg hN A]
  quotient_right_lift B := by
    refine ⟨liftMat hM B, le_antisymm ?_ ((le_max_right _ _).trans (le_max_left _ _))⟩
    unfold ncSharpLip
    refine max_le (max_le (ncL1FullLipNorm_liftMat_le hM hN B) le_rfl) ?_
    rw [Finset.sup'_le_iff]
    rintro ⟨x, y⟩ _
    have hden : 0 < torusL1Dist (embedGrid N x) (embedGrid M y) + ε :=
      add_pos_of_nonneg_of_pos
        (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)) hε
    rw [div_le_iff₀ hden]
    have hgrid : B y = interp4D hM B (embedGrid M y) := (interp4D_embedGrid hM B y).symm
    rw [hgrid]
    have hlip := interp4D_lip hM B (embedGrid_bounds N x) (embedGrid_bounds M y)
    have hbase : matL1LipNorm hM B ≤ ncL1FullLipNorm hM B := le_max_left _ _
    have hdnn := torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M y)
    nlinarith [matL1LipNorm_nonneg hM B, ncL1FullLipNorm_nonneg hM B]
  extent := max (1 / (N : ℝ)) (1 / (M : ℝ)) + ε / 2
  extent_nonneg := by positivity
  reach_left ρ := by
    choose p hp using fun y : GridSite M =>
      exists_gridSite_close_l1 N hN (embedGrid M y) (embedGrid_bounds M y)
    let μ : ScalarState N :=
      { w := fun x => ρ.w1 x + ∑ y : GridSite M, if p y = x then ρ.w2 y else 0
        w_nonneg := fun x => add_nonneg (ρ.w1_nonneg x)
          (Finset.sum_nonneg fun y _ => by split_ifs; exacts [ρ.w2_nonneg y, le_rfl])
        sum_w := by rw [Finset.sum_add_distrib, Finset.sum_comm]; simp [ρ.sum_eq_one] }
    refine ⟨μ, fun A B hAB => ?_⟩
    have hdiff : ncTunnelPair ρ A B - ncTunnelPair (pullbackLeft μ) A B =
        ∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y - A (p y))).re) := by
      unfold ncTunnelPair pullbackLeft
      simp only [μ, zero_mul, Finset.sum_const_zero, add_zero, add_mul, Finset.sum_add_distrib]
      have hswap : ∑ x : GridSite N, (∑ y : GridSite M, if p y = x then ρ.w2 y else 0) *
            ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) =
          ∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (A (p y))).re) := by
        simp_rw [Finset.sum_mul, ite_mul, zero_mul]; rw [Finset.sum_comm]; simp
      rw [hswap]
      have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          (∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re)) -
          ((∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          ∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (A (p y))).re)) =
          ∑ y : GridSite M, (ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re) -
            ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (A (p y))).re)) := by
        rw [Finset.sum_sub_distrib]; ring
      rw [this]
      refine Finset.sum_congr rfl fun y _ => ?_
      rw [Matrix.trace_sub, Complex.sub_re]; ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw2_sum : ∑ y : GridSite M, ρ.w2 y ≤ 1 := by
      have hw1_nn : 0 ≤ ∑ x : GridSite N, ρ.w1 x := Finset.sum_nonneg fun x _ => ρ.w1_nonneg x
      linarith [ρ.sum_eq_one]
    calc ∑ y : GridSite M, |ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y - A (p y))).re)|
        ≤ ∑ y : GridSite M, ρ.w2 y * (1 / (N : ℝ) + ε / 2) := by
          refine Finset.sum_le_sum fun y _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w2_nonneg y)]
          have hden : 0 < torusL1Dist (embedGrid N (p y)) (embedGrid M y) + ε :=
            add_pos_of_nonneg_of_pos
              (torusL1Dist_nonneg (embedGrid_bounds_le N (p y)) (embedGrid_bounds_le M y)) hε
          have hcs : frobNorm (A (p y) - B y) /
              (torusL1Dist (embedGrid N (p y)) (embedGrid M y) + ε) ≤ 1 :=
            ((Finset.le_sup' (fun p : GridSite N × GridSite M =>
              frobNorm (A p.1 - B p.2) / (torusL1Dist (embedGrid N p.1) (embedGrid M p.2) + ε))
              (Finset.mem_univ (p y, y))).trans (le_max_right _ _)).trans hAB
          have hfrob : frobNorm (B y - A (p y)) ≤ 2 / (N : ℝ) + ε := by
            have hsym : frobNorm (B y - A (p y)) = frobNorm (A (p y) - B y) := by
              unfold frobNorm; congr 1
              refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
              simp [norm_sub_rev]
            rw [hsym]
            have h1 := (div_le_iff₀ hden).mp hcs
            have h2 := hp y
            rw [torusL1Dist_symm] at h2
            linarith
          have htr := (abs_quarter_re_trace_le_half_frobNorm (B y - A (p y))).trans (by linarith)
          exact mul_le_mul_of_nonneg_left htr (ρ.w2_nonneg y)
      _ = (∑ y : GridSite M, ρ.w2 y) * (1 / (N : ℝ) + ε / 2) := by rw [← Finset.sum_mul]
      _ ≤ 1 * (1 / (N : ℝ) + ε / 2) := mul_le_mul_of_nonneg_right hw2_sum (by positivity)
      _ ≤ max (1 / (N : ℝ)) (1 / (M : ℝ)) + ε / 2 := by
          rw [one_mul]; linarith [le_max_left (1 / (N : ℝ)) (1 / (M : ℝ))]
  reach_right ρ := by
    choose q hq using fun x : GridSite N =>
      exists_gridSite_close_l1 M hM (embedGrid N x) (embedGrid_bounds N x)
    let ν : ScalarState M :=
      { w := fun y => ρ.w2 y + ∑ x : GridSite N, if q x = y then ρ.w1 x else 0
        w_nonneg := fun y => add_nonneg (ρ.w2_nonneg y)
          (Finset.sum_nonneg fun x _ => by split_ifs; exacts [ρ.w1_nonneg x, le_rfl])
        sum_w := by rw [Finset.sum_add_distrib, Finset.sum_comm]; simp [add_comm, ρ.sum_eq_one] }
    refine ⟨ν, fun A B hAB => ?_⟩
    have hdiff : ncTunnelPair ρ A B - ncTunnelPair (pullbackRight ν) A B =
        ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B (q x))).re) := by
      unfold ncTunnelPair pullbackRight
      simp only [ν, zero_mul, Finset.sum_const_zero, zero_add, add_mul, Finset.sum_add_distrib]
      have hswap : ∑ y : GridSite M, (∑ x : GridSite N, if q x = y then ρ.w1 x else 0) *
            ((1 / 4 : ℝ) * (Matrix.trace (B y)).re) =
          ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B (q x))).re) := by
        simp_rw [Finset.sum_mul, ite_mul, zero_mul]; rw [Finset.sum_comm]; simp
      rw [hswap]
      have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          (∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re)) -
          ((∑ y : GridSite M, ρ.w2 y * ((1 / 4 : ℝ) * (Matrix.trace (B y)).re)) +
          ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B (q x))).re)) =
          ∑ x : GridSite N, (ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) -
            ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B (q x))).re)) := by
        rw [Finset.sum_sub_distrib]; ring
      rw [this]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [Matrix.trace_sub, Complex.sub_re]; ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw1_sum : ∑ x : GridSite N, ρ.w1 x ≤ 1 := by
      have hw2_nn : 0 ≤ ∑ y : GridSite M, ρ.w2 y := Finset.sum_nonneg fun y _ => ρ.w2_nonneg y
      linarith [ρ.sum_eq_one]
    calc ∑ x : GridSite N, |ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B (q x))).re)|
        ≤ ∑ x : GridSite N, ρ.w1 x * (1 / (M : ℝ) + ε / 2) := by
          refine Finset.sum_le_sum fun x _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w1_nonneg x)]
          have hden : 0 < torusL1Dist (embedGrid N x) (embedGrid M (q x)) + ε :=
            add_pos_of_nonneg_of_pos
              (torusL1Dist_nonneg (embedGrid_bounds_le N x) (embedGrid_bounds_le M (q x))) hε
          have hcs : frobNorm (A x - B (q x)) /
              (torusL1Dist (embedGrid N x) (embedGrid M (q x)) + ε) ≤ 1 :=
            ((Finset.le_sup' (fun p : GridSite N × GridSite M =>
              frobNorm (A p.1 - B p.2) / (torusL1Dist (embedGrid N p.1) (embedGrid M p.2) + ε))
              (Finset.mem_univ (x, q x))).trans (le_max_right _ _)).trans hAB
          have hfrob : frobNorm (A x - B (q x)) ≤ 2 / (M : ℝ) + ε := by
            have h1 := (div_le_iff₀ hden).mp hcs
            have h2 := hq x
            linarith
          have htr := (abs_quarter_re_trace_le_half_frobNorm (A x - B (q x))).trans (by linarith)
          exact mul_le_mul_of_nonneg_left htr (ρ.w1_nonneg x)
      _ = (∑ x : GridSite N, ρ.w1 x) * (1 / (M : ℝ) + ε / 2) := by rw [← Finset.sum_mul]
      _ ≤ 1 * (1 / (M : ℝ) + ε / 2) := mul_le_mul_of_nonneg_right hw1_sum (by positivity)
      _ ≤ max (1 / (N : ℝ)) (1 / (M : ℝ)) + ε / 2 := by
          rw [one_mul]; linarith [le_max_right (1 / (N : ℝ)) (1 / (M : ℝ))]

def reverseNCL1Tunnel {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCL1Tunnel hN hM) : AdmissibleNCL1Tunnel hM hN where
  lipD B A := τ.lipD A B
  lipD_nonneg B A := τ.lipD_nonneg A B
  lipD_leibniz B1 A1 B2 A2 := by
    simpa only [max_comm] using τ.lipD_leibniz A1 B1 A2 B2
  quotient_left_ge B A := τ.quotient_right_ge A B
  quotient_right_ge B A := τ.quotient_left_ge A B
  quotient_left_lift B := τ.quotient_right_lift B
  quotient_right_lift A := τ.quotient_left_lift A
  extent := τ.extent
  extent_nonneg := τ.extent_nonneg
  reach_left ρ := by
    obtain ⟨ν, hν⟩ := τ.reach_right (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ)
    refine ⟨ν, fun B A hBA => ?_⟩
    have h := hν A B hBA
    have h1 : ncTunnelPair (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ) A B =
        ncTunnelPair ρ B A := by
      unfold ncTunnelPair D0.Condensed.LatremoliereTrekMetric.swapTunnelState; ring
    have h2 : ncTunnelPair (pullbackRight ν) A B = ncTunnelPair (pullbackLeft ν) B A := by
      unfold ncTunnelPair pullbackRight pullbackLeft; ring
    rw [h1, h2] at h; exact h
  reach_right ρ := by
    obtain ⟨μ, hμ⟩ := τ.reach_left (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ)
    refine ⟨μ, fun B A hBA => ?_⟩
    have h := hμ A B hBA
    have h1 : ncTunnelPair (D0.Condensed.LatremoliereTrekMetric.swapTunnelState ρ) A B =
        ncTunnelPair ρ B A := by
      unfold ncTunnelPair D0.Condensed.LatremoliereTrekMetric.swapTunnelState; ring
    have h2 : ncTunnelPair (pullbackLeft μ) A B = ncTunnelPair (pullbackRight μ) B A := by
      unfold ncTunnelPair pullbackLeft pullbackRight; ring
    rw [h1, h2] at h; exact h

def ncL1StepStateRight {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCL1Tunnel hN hM) (μ : ScalarState N) : ScalarState M :=
  Classical.choose (τ.reach_right (pullbackLeft μ))

theorem ncL1StepStateRight_error {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCL1Tunnel hN hM) (μ : ScalarState N)
    (A : MatStageAlg N) (B : MatStageAlg M) (hAB : τ.lipD A B ≤ 1) :
    |ncTrPair μ A - ncTrPair (ncL1StepStateRight τ μ) B| ≤ τ.extent := by
  have h := Classical.choose_spec (τ.reach_right (pullbackLeft μ)) A B hAB
  have h1 : ncTunnelPair (pullbackLeft μ) A B = ncTrPair μ A := by
    unfold ncTunnelPair pullbackLeft ncTrPair; simp
  have h2 : ncTunnelPair (pullbackRight (ncL1StepStateRight τ μ)) A B =
      ncTrPair (ncL1StepStateRight τ μ) B := by
    unfold ncTunnelPair pullbackRight ncTrPair; simp
  rw [h1, h2] at h; exact h

inductive AdmissibleNCL1Trek : ∀ {N M : ℕ}, 0 < N → 0 < M → Type
  | refl {N : ℕ} (hN : 0 < N) : AdmissibleNCL1Trek hN hN
  | cons {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M}
      (τ : AdmissibleNCL1Tunnel hN hK)
      (rest : AdmissibleNCL1Trek hK hM) : AdmissibleNCL1Trek hN hM

def AdmissibleNCL1Trek.totalExtent :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M}, AdmissibleNCL1Trek hN hM → ℝ
  | _, _, _, _, .refl _ => 0
  | _, _, _, _, .cons τ rest => τ.extent + rest.totalExtent

theorem AdmissibleNCL1Trek.totalExtent_nonneg :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleNCL1Trek hN hM),
      0 ≤ Γ.totalExtent
  | _, _, _, _, .refl _ => le_rfl
  | _, _, _, _, .cons τ rest => add_nonneg τ.extent_nonneg rest.totalExtent_nonneg

def AdmissibleNCL1Trek.single {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCL1Tunnel hN hM) : AdmissibleNCL1Trek hN hM :=
  .cons τ (.refl hM)

theorem AdmissibleNCL1Trek.totalExtent_single {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (τ : AdmissibleNCL1Tunnel hN hM) :
    (AdmissibleNCL1Trek.single τ).totalExtent = τ.extent := by
  simp [AdmissibleNCL1Trek.single, AdmissibleNCL1Trek.totalExtent]

def AdmissibleNCL1Trek.append :
    ∀ {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M},
      AdmissibleNCL1Trek hN hK → AdmissibleNCL1Trek hK hM → AdmissibleNCL1Trek hN hM
  | _, _, _, _, _, _, .refl _, Γ₂ => Γ₂
  | _, _, _, _, _, _, .cons τ rest, Γ₂ => .cons τ (rest.append Γ₂)

theorem AdmissibleNCL1Trek.totalExtent_append :
    ∀ {N K M : ℕ} {hN : 0 < N} {hK : 0 < K} {hM : 0 < M}
      (Γ₁ : AdmissibleNCL1Trek hN hK) (Γ₂ : AdmissibleNCL1Trek hK hM),
      (Γ₁.append Γ₂).totalExtent = Γ₁.totalExtent + Γ₂.totalExtent
  | _, _, _, _, _, _, .refl _, Γ₂ => by
      simp [AdmissibleNCL1Trek.append, AdmissibleNCL1Trek.totalExtent]
  | _, _, _, _, _, _, .cons τ rest, Γ₂ => by
      simp [AdmissibleNCL1Trek.append, AdmissibleNCL1Trek.totalExtent,
        AdmissibleNCL1Trek.totalExtent_append rest Γ₂, add_assoc]

def AdmissibleNCL1Trek.rev :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M}, AdmissibleNCL1Trek hN hM → AdmissibleNCL1Trek hM hN
  | _, _, _, _, .refl hN => .refl hN
  | _, _, _, _, .cons τ rest => rest.rev.append (AdmissibleNCL1Trek.single (reverseNCL1Tunnel τ))

theorem AdmissibleNCL1Trek.totalExtent_rev :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleNCL1Trek hN hM),
      Γ.rev.totalExtent = Γ.totalExtent
  | _, _, _, _, .refl _ => rfl
  | _, _, _, _, .cons τ rest => by
      rw [AdmissibleNCL1Trek.rev, AdmissibleNCL1Trek.totalExtent_append,
        AdmissibleNCL1Trek.totalExtent_single, AdmissibleNCL1Trek.totalExtent_rev rest]
      change rest.totalExtent + τ.extent = τ.extent + rest.totalExtent
      ring

def AdmissibleNCL1Trek.pushState :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M},
      AdmissibleNCL1Trek hN hM → ScalarState N → ScalarState M
  | _, _, _, _, .refl _, μ => μ
  | _, _, _, _, .cons τ rest, μ => rest.pushState (ncL1StepStateRight τ μ)

theorem AdmissibleNCL1Trek.lift_and_telescope :
    ∀ {N M : ℕ} {hN : 0 < N} {hM : 0 < M} (Γ : AdmissibleNCL1Trek hN hM)
      (A : MatStageAlg N), ncL1FullLipNorm hN A ≤ 1 →
      ∃ B : MatStageAlg M, ncL1FullLipNorm hM B ≤ 1 ∧
        ∀ μ : ScalarState N, |ncTrPair μ A - ncTrPair (Γ.pushState μ) B| ≤ Γ.totalExtent
  | _, _, _, _, .refl _, A, hA =>
      ⟨A, hA, fun μ => by simp [AdmissibleNCL1Trek.pushState, AdmissibleNCL1Trek.totalExtent]⟩
  | _, _, _, _, .cons τ rest, A, hA => by
      obtain ⟨A₁, hA₁_lip⟩ := τ.quotient_left_lift A
      have hA₁_le : ncL1FullLipNorm _ A₁ ≤ 1 :=
        (τ.quotient_right_ge A A₁).trans (hA₁_lip.trans_le hA)
      obtain ⟨B, hB_le, hrest⟩ := rest.lift_and_telescope A₁ hA₁_le
      refine ⟨B, hB_le, fun μ => ?_⟩
      have hstep := ncL1StepStateRight_error τ μ A A₁ (hA₁_lip.trans_le hA)
      have htail := hrest (ncL1StepStateRight τ μ)
      exact (abs_sub_le _ _ _).trans (add_le_add hstep htail)

/-- **Noncommutative `ℓ¹` Dual Trek Quantum Propinquity** `Λ*_{NC, ℓ¹}(N, M)`. -/
def ncL1TrekPropinquity {N M : ℕ} (hN : 0 < N) (hM : 0 < M) : ℝ :=
  sInf { r : ℝ | ∃ Γ : AdmissibleNCL1Trek hN hM, r = Γ.totalExtent }

theorem ncL1TrekPropinquity_bddBelow {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    BddBelow { r : ℝ | ∃ Γ : AdmissibleNCL1Trek hN hM, r = Γ.totalExtent } :=
  ⟨0, by rintro r ⟨Γ, rfl⟩; exact Γ.totalExtent_nonneg⟩

theorem ncL1TrekPropinquity_nonempty {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    { r : ℝ | ∃ Γ : AdmissibleNCL1Trek hN hM, r = Γ.totalExtent }.Nonempty :=
  ⟨(AdmissibleNCL1Trek.single (constructSharpNCTunnel hN hM 1 one_pos)).totalExtent,
   AdmissibleNCL1Trek.single (constructSharpNCTunnel hN hM 1 one_pos), rfl⟩

theorem ncL1TrekPropinquity_nonneg {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    0 ≤ ncL1TrekPropinquity hN hM :=
  Real.sInf_nonneg (by rintro r ⟨Γ, rfl⟩; exact Γ.totalExtent_nonneg)

theorem ncL1TrekPropinquity_le_of_trek {N M : ℕ} {hN : 0 < N} {hM : 0 < M}
    (Γ : AdmissibleNCL1Trek hN hM) :
    ncL1TrekPropinquity hN hM ≤ Γ.totalExtent :=
  csInf_le (ncL1TrekPropinquity_bddBelow hN hM) ⟨Γ, rfl⟩

theorem ncL1TrekPropinquity_self {N : ℕ} (hN : 0 < N) :
    ncL1TrekPropinquity hN hN = 0 :=
  le_antisymm (ncL1TrekPropinquity_le_of_trek (.refl hN)) (ncL1TrekPropinquity_nonneg hN hN)

theorem ncL1TrekPropinquity_symm {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    ncL1TrekPropinquity hN hM = ncL1TrekPropinquity hM hN := by
  apply le_antisymm
  · refine le_csInf (ncL1TrekPropinquity_nonempty hM hN) ?_
    rintro r ⟨Γ, rfl⟩
    have h := ncL1TrekPropinquity_le_of_trek Γ.rev
    rwa [AdmissibleNCL1Trek.totalExtent_rev] at h
  · refine le_csInf (ncL1TrekPropinquity_nonempty hN hM) ?_
    rintro r ⟨Γ, rfl⟩
    have h := ncL1TrekPropinquity_le_of_trek Γ.rev
    rwa [AdmissibleNCL1Trek.totalExtent_rev] at h

/-- **Exact Triangle Inequality for `Λ*_{NC, ℓ¹}`**. -/
theorem ncL1TrekPropinquity_triangle {N M K : ℕ} (hN : 0 < N) (hM : 0 < M) (hK : 0 < K) :
    ncL1TrekPropinquity hN hK ≤ ncL1TrekPropinquity hN hM + ncL1TrekPropinquity hM hK := by
  have hpair : ∀ (Γ₁ : AdmissibleNCL1Trek hN hM) (Γ₂ : AdmissibleNCL1Trek hM hK),
      ncL1TrekPropinquity hN hK - Γ₂.totalExtent ≤ Γ₁.totalExtent := by
    intro Γ₁ Γ₂
    have h := ncL1TrekPropinquity_le_of_trek (Γ₁.append Γ₂)
    rw [AdmissibleNCL1Trek.totalExtent_append] at h
    linarith
  have hleft : ∀ Γ₂ : AdmissibleNCL1Trek hM hK,
      ncL1TrekPropinquity hN hK - ncL1TrekPropinquity hN hM ≤ Γ₂.totalExtent := by
    intro Γ₂
    have hle : ncL1TrekPropinquity hN hK - Γ₂.totalExtent ≤ ncL1TrekPropinquity hN hM :=
      le_csInf (ncL1TrekPropinquity_nonempty hN hM) (by rintro r ⟨Γ₁, rfl⟩; exact hpair Γ₁ Γ₂)
    linarith
  have hfinal : ncL1TrekPropinquity hN hK - ncL1TrekPropinquity hN hM ≤
      ncL1TrekPropinquity hM hK :=
    le_csInf (ncL1TrekPropinquity_nonempty hM hK) (by rintro r ⟨Γ₂, rfl⟩; exact hleft Γ₂)
  linarith

/-- **Multi-Step Non-Degeneracy Lower Bound**:
    `1 / (4 * max(N, M)) ≤ Λ*_{NC, ℓ¹}(N, M)` for all `N ≠ M`. -/
theorem ncL1TrekPropinquity_lower_bound {N M : ℕ} (hN : 0 < N) (hM : 0 < M) (hne : N ≠ M) :
    1 / (4 * (max N M : ℕ) : ℝ) ≤ ncL1TrekPropinquity hN hM := by
  have hgt_case : ∀ {A B : ℕ} (hA : 0 < A) (hB : 0 < B), B < A →
      1 / (4 * (A : ℝ)) ≤ ncL1TrekPropinquity hA hB := by
    intro A B hA hB hBA
    refine le_csInf (ncL1TrekPropinquity_nonempty hA hB) ?_
    rintro r ⟨Γ, rfl⟩
    let v : GridSite A → ScalarState B := fun x => Γ.pushState (pointMass x)
    have h2 : 1 / (2 * (A : ℝ)) ≤ 2 * Γ.totalExtent := by
      refine fixed_readout_error hA hBA v (2 * Γ.totalExtent) fun f hf => ?_
      have hA_lip : ncL1FullLipNorm hA (scalarMat f) ≤ 1 :=
        (ncL1FullLipNorm_scalarMat_le hA f).trans hf
      obtain ⟨G, _, htele⟩ := Γ.lift_and_telescope (scalarMat f) hA_lip
      let g : StageAlg B := fun y => (1 / 2 : ℝ) * (Matrix.trace (G y)).re
      refine ⟨g, fun x => ?_⟩
      have hx := htele (pointMass x)
      have h1 : ncTrPair (pointMass x) (scalarMat f) = (1 / 2 : ℝ) * f x := by
        rw [ncTrPair_scalarMat]; simp [statePair, pointMass]
      have h2_eq : ncTrPair (v x) G = (1 / 2 : ℝ) * statePair (v x) g := by
        unfold ncTrPair statePair g
        rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun y _ => by ring
      rw [h1, h2_eq] at hx
      have hhalf : |(1 / 2 : ℝ) * f x - (1 / 2 : ℝ) * statePair (v x) g| =
          (1 / 2 : ℝ) * |f x - statePair (v x) g| := by
        rw [← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
      rw [hhalf] at hx
      linarith
    have hA_pos : (0 : ℝ) < (A : ℝ) := by exact_mod_cast hA
    have hdiv : 1 / (4 * (A : ℝ)) = (1 / (2 * (A : ℝ))) / 2 := by field_simp; ring
    linarith
  rcases lt_or_gt_of_ne hne with hlt | hgt
  · rw [max_eq_right hlt.le, ncL1TrekPropinquity_symm hN hM]
    exact hgt_case hM hN hlt
  · rw [max_eq_left hgt.le]
    exact hgt_case hN hM hgt

/-- **Exact Definiteness**: `Λ*_{NC, ℓ¹}(N, M) = 0 ↔ N = M`. -/
theorem ncL1TrekPropinquity_eq_zero_iff {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    ncL1TrekPropinquity hN hM = 0 ↔ N = M := by
  constructor
  · intro h0
    by_contra hne
    have hlo := ncL1TrekPropinquity_lower_bound hN hM hne
    rw [h0] at hlo
    have hmax_pos : (0 : ℝ) < (max N M : ℕ) := by
      exact_mod_cast lt_of_lt_of_le hN (le_max_left N M)
    have hpos : (0 : ℝ) < 1 / (4 * (max N M : ℕ) : ℝ) := by positivity
    linarith
  · rintro rfl
    exact ncL1TrekPropinquity_self hN

/-- **Sharp `O(1 / min(N, M))` Upper Bound on Noncommutative Matrix Algebras**:
    `Λ*_{NC, ℓ¹}(C(X_N) ⊗ M_4(ℂ), C(X_M) ⊗ M_4(ℂ)) ≤ max (1 / N) (1 / M)` for all `N, M > 0`! -/
theorem ncL1TrekPropinquity_le_inv_min {N M : ℕ} (hN : 0 < N) (hM : 0 < M) :
    ncL1TrekPropinquity hN hM ≤ max (1 / (N : ℝ)) (1 / (M : ℝ)) := by
  by_contra! h
  let ε := ncL1TrekPropinquity hN hM - max (1 / (N : ℝ)) (1 / (M : ℝ))
  have hε : 0 < ε := sub_pos.mpr h
  have hle := ncL1TrekPropinquity_le_of_trek
    (AdmissibleNCL1Trek.single (constructSharpNCTunnel hN hM ε hε))
  rw [AdmissibleNCL1Trek.totalExtent_single] at hle
  change ncL1TrekPropinquity hN hM ≤ max (1 / (N : ℝ)) (1 / (M : ℝ)) + ε / 2 at hle
  dsimp only [ε] at hle
  linarith

/-- **EXACT CONTINUUM CAUCHY CONVERGENCE OF THE NONCOMMUTATIVE MATRIX TOWER**:
    For all `k ≤ m`,
      `Λ*_{NC, ℓ¹}(C(X_{10^k}) ⊗ M_4(ℂ), C(X_{10^m}) ⊗ M_4(ℂ)) ≤ 1 / 10^k`! -/
theorem ncL1TrekPropinquity_tower_10_cauchy {k m : ℕ} (hkm : k ≤ m) :
    ncL1TrekPropinquity (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ m) ≤
      1 / ((10 ^ k : ℕ) : ℝ) := by
  have hle := ncL1TrekPropinquity_le_inv_min
    (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ m)
  have hpow : ((10 ^ k : ℕ) : ℝ) ≤ ((10 ^ m : ℕ) : ℝ) := by
    exact_mod_cast Nat.pow_le_pow_right (by norm_num : 1 ≤ 10) hkm
  have hmax : max (1 / ((10 ^ k : ℕ) : ℝ)) (1 / ((10 ^ m : ℕ) : ℝ)) =
      1 / ((10 ^ k : ℕ) : ℝ) :=
    max_eq_left (one_div_le_one_div_of_le (by positivity) hpow)
  rwa [hmax] at hle

/-- **Golden-Step Convergence of the Noncommutative Matrix Tower**:
    `Λ*_{NC, ℓ¹}(10^k, 10^{k+1}) ≤ goldenMetricStep 1 k = δ₀^k` for all `k : ℕ`! -/
theorem ncL1TrekPropinquity_tower_10_golden_step (k : ℕ) :
    ncL1TrekPropinquity (by positivity : 0 < 10 ^ k) (by positivity : 0 < 10 ^ (k + 1)) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep 1 k := by
  have hle := ncL1TrekPropinquity_tower_10_cauchy (Nat.le_succ k)
  refine hle.trans ?_
  unfold D0.Bridge.GromovHausdorff.goldenMetricStep
  rw [one_mul]
  have hdelta : (1 / 10 : ℝ) ≤ D0.delta0 := by
    rw [D0.delta_phi_cubed]
    have hsqrt : Real.sqrt 5 ≤ 2.24 := Real.sqrt_le_iff.mpr ⟨by norm_num, by norm_num⟩
    have hphi_pos : (0 : ℝ) < D0.phi := by unfold D0.phi; positivity
    have hphi_le : D0.phi ≤ 1.62 := by unfold D0.phi; linarith
    have hcube : 2 * D0.phi ^ 3 ≤ 10 := by nlinarith [sq_nonneg D0.phi]
    exact one_div_le_one_div_of_le (by positivity) hcube
  have hinv : 1 / ((10 ^ k : ℕ) : ℝ) = (1 / 10 : ℝ) ^ k := by
    push_cast; rw [one_div_pow]
  rw [hinv]
  exact pow_le_pow_left₀ (by norm_num) hdelta k

/-! ## Part 5: Quantitative Curved-Coframe Stability for `curvedDiracLipNorm` -/

theorem frobNorm_euclidGamma (μ : Fin 4) : frobNorm (euclidGamma μ) = 2 := by
  unfold frobNorm
  have h4 : (∑ i : Fin 4, ∑ j : Fin 4, ‖euclidGamma μ i j‖ ^ 2) = 4 := by
    fin_cases μ <;> simp [euclidGamma, Fin.sum_univ_four] <;> norm_num
  rw [h4]; norm_num

theorem frobNorm_smul_complex {ι : Type*} [Fintype ι] (c : ℂ) (M : Matrix ι ι ℂ) :
    frobNorm (c • M) = ‖c‖ * frobNorm M := by
  unfold frobNorm
  have hsum : (∑ i : ι, ∑ j : ι, ‖(c • M) i j‖ ^ 2) =
      ‖c‖ ^ 2 * ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    simp only [Matrix.smul_apply, smul_eq_mul, norm_mul, mul_pow]
  rw [hsum, Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq (norm_nonneg _)]

/-- **Quantitative Curved-Coframe Perturbation Bound**:
    If two spatially varying curved coframes `e₁, e₂ : (Fin 4 → ℝ) → Fin 4 → ℂ` differ by
    `‖e₁ x μ - e₂ x μ‖ ≤ δ` everywhere on `X_N`, then for every `A ∈ C(X_N) ⊗ M_4(ℂ)`:
      `|curvedDiracLipNorm hN e₁ A - curvedDiracLipNorm hN e₂ A| ≤ 16 · δ · matSupFrobNorm hN A`. -/
theorem curvedDiracLipNorm_sub_le {N : ℕ} (hN : 0 < N)
    (e₁ e₂ : (Fin 4 → ℝ) → Fin 4 → ℂ) (δ : ℝ) (hδ : 0 ≤ δ)
    (he : ∀ (x : GridSite N) (μ : Fin 4), ‖e₁ (embedGrid N x) μ - e₂ (embedGrid N x) μ‖ ≤ δ)
    (A : MatStageAlg N) :
    |curvedDiracLipNorm hN e₁ A - curvedDiracLipNorm hN e₂ A| ≤
      16 * δ * matSupFrobNorm hN A := by
  have hpt : ∀ (a b : (Fin 4 → ℝ) → Fin 4 → ℂ),
      (∀ (x : GridSite N) (μ : Fin 4), ‖a (embedGrid N x) μ - b (embedGrid N x) μ‖ ≤ δ) →
      curvedDiracLipNorm hN a A ≤ curvedDiracLipNorm hN b A + 16 * δ * matSupFrobNorm hN A := by
    intro a b hab
    unfold curvedDiracLipNorm
    rw [Finset.sup'_le_iff]
    intro x _
    have hcomm_split : matComm (curvedDiracOp a (embedGrid N x)) (A x) =
        matComm (curvedDiracOp b (embedGrid N x)) (A x) +
        matComm (curvedDiracOp a (embedGrid N x) - curvedDiracOp b (embedGrid N x)) (A x) := by
      unfold matComm; noncomm_ring
    rw [hcomm_split]
    have hdiff_op : frobNorm (curvedDiracOp a (embedGrid N x) - curvedDiracOp b (embedGrid N x)) ≤
        8 * δ := by
      unfold curvedDiracOp
      rw [← Finset.sum_sub_distrib]
      have hsum_le : ∀ (s : Finset (Fin 4)) (g : Fin 4 → Matrix (Fin 4) (Fin 4) ℂ),
          frobNorm (∑ μ ∈ s, g μ) ≤ ∑ μ ∈ s, frobNorm (g μ) := by
        intro s g
        induction s using Finset.cons_induction with
        | empty => simp [frobNorm_zero]
        | cons μ s' hμ ih =>
          rw [Finset.sum_cons, Finset.sum_cons]
          exact (frobNorm_add_le _ _).trans (add_le_add le_rfl ih)
      refine (hsum_le Finset.univ _).trans ?_
      calc ∑ μ : Fin 4, frobNorm (a (embedGrid N x) μ • euclidGamma μ -
              b (embedGrid N x) μ • euclidGamma μ)
          ≤ ∑ _μ : Fin 4, (2 * δ) := by
            refine Finset.sum_le_sum fun μ _ => ?_
            rw [← sub_smul, frobNorm_smul_complex, frobNorm_euclidGamma]
            have := hab x μ
            linarith
        _ = 8 * δ := by simp; ring
    have hcomm_diff : frobNorm (matComm (curvedDiracOp a (embedGrid N x) -
          curvedDiracOp b (embedGrid N x)) (A x)) ≤ 16 * δ * matSupFrobNorm hN A := by
      unfold matComm
      have hsub_add : ∀ P Q : Matrix (Fin 4) (Fin 4) ℂ, frobNorm (P - Q) ≤ frobNorm P + frobNorm Q := by
        intro P Q
        have hneg : frobNorm (-Q) = frobNorm Q := by
          unfold frobNorm; congr 1
          refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by simp
        rw [sub_eq_add_neg]
        exact (frobNorm_add_le P (-Q)).trans (by rw [hneg])
      refine (hsub_add _ _).trans ?_
      have h1 := (frobNorm_mul_le _ _).trans
        (mul_le_mul hdiff_op (frobNorm_le_matSupFrobNorm hN A x) (frobNorm_nonneg _) (by positivity))
      have h2 := (frobNorm_mul_le _ _).trans
        (mul_le_mul (frobNorm_le_matSupFrobNorm hN A x) hdiff_op (frobNorm_nonneg _)
          (matSupFrobNorm_nonneg hN A))
      linarith
    have hbase : frobNorm (matComm (curvedDiracOp b (embedGrid N x)) (A x)) ≤
        curvedDiracLipNorm hN b A :=
      Finset.le_sup' (fun y => frobNorm (matComm (curvedDiracOp b (embedGrid N y)) (A y)))
        (Finset.mem_univ x)
    exact (frobNorm_add_le _ _).trans (add_le_add hbase hcomm_diff)
  rw [abs_le]
  constructor
  · have h2 := hpt e₂ e₁ (fun x μ => by rw [norm_sub_rev]; exact he x μ)
    linarith
  · have h1 := hpt e₁ e₂ he
    linarith

end

end D0.Geometry.NoncommutativeContinuumConvergence
