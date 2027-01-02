import D0.Geometry.NoncommutativeContinuumConvergence

/-!
# Direct Convergence `C(X_N) ⊗ M_4(ℂ) → C_Lip(T⁴) ⊗ M_4(ℂ)` in Noncommutative Propinquity

Advances `NoncommutativeContinuumConvergence.lean` (which established Cauchy convergence of
the finite tower `C(X_{10^k}) ⊗ M_4(ℂ)`) by constructing the **explicit continuum
noncommutative quantum metric space** `(ContMatAlg, contFullLipNorm)` on the 4-torus
`T⁴ = [0, 1)⁴` and proving **two-sided sharp convergence directly to the continuum limit**:

  `1 / (4 * (N + 1)) ≤ Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ)) ≤ 1 / N → 0`.

## Main Proved Results (`0 sorry`, `0 custom axiom`, `0 native_decide`)
1. **Explicit Continuum Noncommutative Quantum Metric Space (`ContMatAlg`, `contFullLipNorm`)**:
   - Subtype of bounded, `torusL1Dist`-Lipschitz matrix fields `Torus4Pt → Matrix (Fin 4) (Fin 4) ℂ`.
   - Proves submultiplicativity of `contSupFrobNorm`, **exact noncommutative continuum Leibniz
     inequality** (`contFullLipNorm_leibniz`), and **exact continuum Rieffel scalar-kernel axiom**
     (`contFullLipNorm_eq_zero_iff_scalar`: `L_∞^{NC}(A) = 0 ↔ ∃ c : ℂ, ∀ u, A(u) = c • 1`,
     via Schur's Lemma `euclidGamma_commutant_is_scalar`).
2. **Exact Constant-1 Stage-to-Continuum Lift & Restriction (`liftToCont`, `restrictMat`)**:
   - `liftToCont hN A` lifts any `A ∈ C(X_N) ⊗ M_4(ℂ)` to `ContMatAlg` via `interp4D` with
     `contFullLipNorm (liftToCont hN A) ≤ ncL1FullLipNorm hN A` and exact grid recovery.
   - `restrictMat A` restricts any `A ∈ ContMatAlg` to `C(X_N) ⊗ M_4(ℂ)` with
     `ncL1FullLipNorm hN (restrictMat A) ≤ contFullLipNorm A`.
3. **Constructive Stage-to-Continuum Noncommutative Leibniz Tunnel (`constructStageToContNCTunnel`)**:
   - Admissible Leibniz tunnel between `C(X_N) ⊗ M_4(ℂ)` and `ContMatAlg` with exact left and
     right quotient lifts and extent `1 / N + ε / 2`.
4. **Two-Sided Direct Continuum Convergence**:
   - **Sharp Upper Bound (`stageToContNCPropinquity_le_inv`)**:
     `Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ)) ≤ 1 / N` for all `N > 0`.
   - **Continuum Limit (`stageToContNCPropinquity_tendsto_zero`)**:
     `∀ ε > 0, ∃ N₀ > 0, ∀ N ≥ N₀, Λ^{NC}(N, ∞) < ε`, plus golden-step bound `≤ δ₀^k`.
   - **Strict Non-Degeneracy Lower Bound (`stageToContNCPropinquity_lower_bound`)**:
     `1 / (4 * (N + 1)) ≤ Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ))` for every finite `N > 0`
     (via `X_{N+1} ↪ T⁴` and `fixed_readout_error`), proving finite stages never trivially
     collapse to zero distance from the continuum!

Epistemic boundary: `GR_closed=false`.
Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Geometry.NoncommutativeContinuumTarget

open Complex Matrix Finset
open D0.Geometry.NoncommutativeDiracPropinquity
open D0.Geometry.NoncommutativeMatrixPropinquity
open D0.Geometry.NoncommutativeContinuumConvergence
open D0.Condensed.GenuinePropinquity

noncomputable section

/-! ## Part 1: Continuum 4-Torus `Torus4Pt` & Noncommutative Algebra `ContMatAlg` -/

/-- A point of the continuum 4-torus `T⁴ = [0, 1)⁴`. -/
abbrev Torus4Pt := { u : Fin 4 → ℝ // ∀ r : Fin 4, 0 ≤ u r ∧ u r < 1 }

/-- Canonical origin `0 ∈ T⁴`. -/
def torusOrigin : Torus4Pt := ⟨fun _ => 0, fun _ => ⟨le_rfl, zero_lt_one⟩⟩

/-- Canonical embedding of a finite grid site `x : GridSite N` into `Torus4Pt`. -/
def embedPt (N : ℕ) (x : GridSite N) : Torus4Pt :=
  ⟨embedGrid N x, embedGrid_bounds N x⟩

lemma torus4Pt_bounds_le (u : Torus4Pt) (r : Fin 4) : 0 ≤ u.1 r ∧ u.1 r ≤ 1 :=
  ⟨(u.2 r).1, (u.2 r).2.le⟩

lemma torusL1Dist_pt_nonneg (u v : Torus4Pt) : 0 ≤ torusL1Dist u.1 v.1 :=
  torusL1Dist_nonneg (torus4Pt_bounds_le u) (torus4Pt_bounds_le v)

lemma torusL1Dist_pt_eq_zero_iff (u v : Torus4Pt) : torusL1Dist u.1 v.1 = 0 ↔ u = v := by
  constructor
  · intro h
    exact Subtype.ext ((torusL1Dist_eq_zero_iff u.2 v.2).mp h)
  · rintro rfl
    exact torusL1Dist_self u.1

/-- **Continuum Noncommutative Matrix Algebra `C_Lip(T⁴) ⊗ M_4(ℂ)`**:
    bounded, `torusL1Dist`-Lipschitz matrix fields `Torus4Pt → Matrix (Fin 4) (Fin 4) ℂ`. -/
structure ContMatAlg where
  val : Torus4Pt → Matrix (Fin 4) (Fin 4) ℂ
  hasSup : ∃ M : ℝ, 0 ≤ M ∧ ∀ u : Torus4Pt, frobNorm (val u) ≤ M
  hasLip : ∃ L : ℝ, 0 ≤ L ∧ ∀ u v : Torus4Pt, frobNorm (val u - val v) ≤ L * torusL1Dist u.1 v.1

/-- Pointwise noncommutative matrix product on `ContMatAlg`. -/
def contMul (A B : ContMatAlg) : ContMatAlg where
  val u := A.val u * B.val u
  hasSup := by
    obtain ⟨MA, hMA_nn, hMA⟩ := A.hasSup
    obtain ⟨MB, hMB_nn, hMB⟩ := B.hasSup
    refine ⟨MA * MB, mul_nonneg hMA_nn hMB_nn, fun u => ?_⟩
    exact (frobNorm_mul_le _ _).trans (mul_le_mul (hMA u) (hMB u) (frobNorm_nonneg _) hMA_nn)
  hasLip := by
    obtain ⟨MA, hMA_nn, hMA⟩ := A.hasSup
    obtain ⟨MB, hMB_nn, hMB⟩ := B.hasSup
    obtain ⟨LA, hLA_nn, hLA⟩ := A.hasLip
    obtain ⟨LB, hLB_nn, hLB⟩ := B.hasLip
    refine ⟨MA * LB + LA * MB, add_nonneg (mul_nonneg hMA_nn hLB_nn) (mul_nonneg hLA_nn hMB_nn),
      fun u v => ?_⟩
    have hsplit : A.val u * B.val u - A.val v * B.val v =
        A.val u * (B.val u - B.val v) + (A.val u - A.val v) * B.val v := by noncomm_ring
    rw [hsplit]
    have h1 : frobNorm (A.val u * (B.val u - B.val v)) ≤ MA * (LB * torusL1Dist u.1 v.1) :=
      (frobNorm_mul_le _ _).trans (mul_le_mul (hMA u) (hLB u v) (frobNorm_nonneg _) hMA_nn)
    have h2 : frobNorm ((A.val u - A.val v) * B.val v) ≤ (LA * torusL1Dist u.1 v.1) * MB :=
      (frobNorm_mul_le _ _).trans
        (mul_le_mul (hLA u v) (hMB v) (frobNorm_nonneg _)
          (mul_nonneg hLA_nn (torusL1Dist_pt_nonneg u v)))
    exact (frobNorm_add_le _ _).trans (by linarith)

/-- Continuum Frobenius sup-norm `‖A‖_{∞,F}` on `ContMatAlg`. -/
def contSupFrobNorm (A : ContMatAlg) : ℝ :=
  sInf { M : ℝ | 0 ≤ M ∧ ∀ u : Torus4Pt, frobNorm (A.val u) ≤ M }

theorem contSupFrobNorm_nonneg (A : ContMatAlg) : 0 ≤ contSupFrobNorm A :=
  Real.sInf_nonneg (by rintro M ⟨hM, _⟩; exact hM)

theorem frobNorm_le_contSupFrobNorm (A : ContMatAlg) (u : Torus4Pt) :
    frobNorm (A.val u) ≤ contSupFrobNorm A :=
  le_csInf A.hasSup (by rintro M ⟨_, hM⟩; exact hM u)

theorem contSupFrobNorm_le_of_bound (A : ContMatAlg) {M : ℝ} (hM : 0 ≤ M)
    (h : ∀ u : Torus4Pt, frobNorm (A.val u) ≤ M) : contSupFrobNorm A ≤ M :=
  csInf_le ⟨0, by rintro m ⟨hm, _⟩; exact hm⟩ ⟨hM, h⟩

theorem contSupFrobNorm_mul_le (A B : ContMatAlg) :
    contSupFrobNorm (contMul A B) ≤ contSupFrobNorm A * contSupFrobNorm B :=
  contSupFrobNorm_le_of_bound (contMul A B)
    (mul_nonneg (contSupFrobNorm_nonneg A) (contSupFrobNorm_nonneg B)) fun u =>
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_contSupFrobNorm A u) (frobNorm_le_contSupFrobNorm B u)
        (frobNorm_nonneg _) (contSupFrobNorm_nonneg A))

/-- Continuum `ℓ¹`-base Lipschitz seminorm `L_∞^{base, ℓ¹}(A)` on `ContMatAlg`. -/
def contBaseLipNorm (A : ContMatAlg) : ℝ :=
  sInf { L : ℝ | 0 ≤ L ∧ ∀ u v : Torus4Pt, frobNorm (A.val u - A.val v) ≤ L * torusL1Dist u.1 v.1 }

theorem contBaseLipNorm_nonneg (A : ContMatAlg) : 0 ≤ contBaseLipNorm A :=
  Real.sInf_nonneg (by rintro L ⟨hL, _⟩; exact hL)

theorem contBaseLipNorm_le_of_bound (A : ContMatAlg) {L : ℝ} (hL : 0 ≤ L)
    (h : ∀ u v : Torus4Pt, frobNorm (A.val u - A.val v) ≤ L * torusL1Dist u.1 v.1) :
    contBaseLipNorm A ≤ L :=
  csInf_le ⟨0, by rintro l ⟨hl, _⟩; exact hl⟩ ⟨hL, h⟩

theorem frobNorm_sub_le_contBaseLipNorm (A : ContMatAlg) (u v : Torus4Pt) :
    frobNorm (A.val u - A.val v) ≤ contBaseLipNorm A * torusL1Dist u.1 v.1 := by
  by_cases huv : u = v
  · subst huv; simp [frobNorm_zero, torusL1Dist_self]
  · have hpos : 0 < torusL1Dist u.1 v.1 :=
      lt_of_le_of_ne (torusL1Dist_pt_nonneg u v)
        (Ne.symm fun hz => huv ((torusL1Dist_pt_eq_zero_iff u v).mp hz))
    rw [← div_le_iff₀ hpos]
    refine le_csInf A.hasLip ?_
    rintro L ⟨_, hL⟩
    exact (div_le_iff₀ hpos).mpr (hL u v)

/-- **Exact Continuum Noncommutative Base Leibniz Inequality**. -/
theorem contBaseLipNorm_leibniz (A B : ContMatAlg) :
    contBaseLipNorm (contMul A B) ≤
      contSupFrobNorm A * contBaseLipNorm B + contBaseLipNorm A * contSupFrobNorm B := by
  refine contBaseLipNorm_le_of_bound (contMul A B)
    (add_nonneg (mul_nonneg (contSupFrobNorm_nonneg A) (contBaseLipNorm_nonneg B))
      (mul_nonneg (contBaseLipNorm_nonneg A) (contSupFrobNorm_nonneg B))) fun u v => ?_
  have hsplit : A.val u * B.val u - A.val v * B.val v =
      A.val u * (B.val u - B.val v) + (A.val u - A.val v) * B.val v := by noncomm_ring
  change frobNorm (A.val u * B.val u - A.val v * B.val v) ≤ _
  rw [hsplit]
  have h1 : frobNorm (A.val u * (B.val u - B.val v)) ≤
      contSupFrobNorm A * (contBaseLipNorm B * torusL1Dist u.1 v.1) :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_contSupFrobNorm A u) (frobNorm_sub_le_contBaseLipNorm B u v)
        (frobNorm_nonneg _) (contSupFrobNorm_nonneg A))
  have h2 : frobNorm ((A.val u - A.val v) * B.val v) ≤
      (contBaseLipNorm A * torusL1Dist u.1 v.1) * contSupFrobNorm B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_sub_le_contBaseLipNorm A u v) (frobNorm_le_contSupFrobNorm B v)
        (frobNorm_nonneg _) (mul_nonneg (contBaseLipNorm_nonneg A) (torusL1Dist_pt_nonneg u v)))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Continuum 4-gamma fiber commutator Lip-norm `sup_{u, μ} ‖[γ_μ, A(u)]‖_F`. -/
def contFullGammaLipNorm (A : ContMatAlg) : ℝ :=
  sInf { G : ℝ | 0 ≤ G ∧ ∀ (u : Torus4Pt) (μ : Fin 4), frobNorm (matComm (euclidGamma μ) (A.val u)) ≤ G }

lemma contFullGammaLipNorm_nonempty (A : ContMatAlg) :
    { G : ℝ | 0 ≤ G ∧ ∀ (u : Torus4Pt) (μ : Fin 4),
      frobNorm (matComm (euclidGamma μ) (A.val u)) ≤ G }.Nonempty := by
  obtain ⟨M, hM_nn, hM⟩ := A.hasSup
  refine ⟨4 * M, by positivity, fun u μ => ?_⟩
  unfold matComm
  have hsub : ∀ P Q : Matrix (Fin 4) (Fin 4) ℂ, frobNorm (P - Q) ≤ frobNorm P + frobNorm Q := by
    intro P Q
    have hneg : frobNorm (-Q) = frobNorm Q := by
      unfold frobNorm; congr 1
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by simp
    rw [sub_eq_add_neg]; exact (frobNorm_add_le P (-Q)).trans (by rw [hneg])
  refine (hsub _ _).trans ?_
  have h1 := (frobNorm_mul_le (euclidGamma μ) (A.val u)).trans
    (by rw [frobNorm_euclidGamma]; linarith [hM u])
  have h2 := (frobNorm_mul_le (A.val u) (euclidGamma μ)).trans
    (by rw [frobNorm_euclidGamma]; linarith [hM u])
  linarith

theorem contFullGammaLipNorm_nonneg (A : ContMatAlg) : 0 ≤ contFullGammaLipNorm A :=
  Real.sInf_nonneg (by rintro G ⟨hG, _⟩; exact hG)

theorem contFullGammaLipNorm_le_of_bound (A : ContMatAlg) {G : ℝ} (hG : 0 ≤ G)
    (h : ∀ (u : Torus4Pt) (μ : Fin 4), frobNorm (matComm (euclidGamma μ) (A.val u)) ≤ G) :
    contFullGammaLipNorm A ≤ G :=
  csInf_le ⟨0, by rintro g ⟨hg, _⟩; exact hg⟩ ⟨hG, h⟩

theorem frobNorm_comm_le_contFullGammaLipNorm (A : ContMatAlg) (u : Torus4Pt) (μ : Fin 4) :
    frobNorm (matComm (euclidGamma μ) (A.val u)) ≤ contFullGammaLipNorm A :=
  le_csInf (contFullGammaLipNorm_nonempty A) (by rintro G ⟨_, hG⟩; exact hG u μ)

theorem contFullGammaLipNorm_leibniz (A B : ContMatAlg) :
    contFullGammaLipNorm (contMul A B) ≤
      contSupFrobNorm A * contFullGammaLipNorm B + contFullGammaLipNorm A * contSupFrobNorm B := by
  refine contFullGammaLipNorm_le_of_bound (contMul A B)
    (add_nonneg (mul_nonneg (contSupFrobNorm_nonneg A) (contFullGammaLipNorm_nonneg B))
      (mul_nonneg (contFullGammaLipNorm_nonneg A) (contSupFrobNorm_nonneg B))) fun u μ => ?_
  change frobNorm (matComm (euclidGamma μ) (A.val u * B.val u)) ≤ _
  rw [matComm_leibniz_identity]
  have h1 : frobNorm (matComm (euclidGamma μ) (A.val u) * B.val u) ≤
      contFullGammaLipNorm A * contSupFrobNorm B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_comm_le_contFullGammaLipNorm A u μ) (frobNorm_le_contSupFrobNorm B u)
        (frobNorm_nonneg _) (contFullGammaLipNorm_nonneg A))
  have h2 : frobNorm (A.val u * matComm (euclidGamma μ) (B.val u)) ≤
      contSupFrobNorm A * contFullGammaLipNorm B :=
    (frobNorm_mul_le _ _).trans
      (mul_le_mul (frobNorm_le_contSupFrobNorm A u) (frobNorm_comm_le_contFullGammaLipNorm B u μ)
        (frobNorm_nonneg _) (contSupFrobNorm_nonneg A))
  exact (frobNorm_add_le _ _).trans (by linarith)

/-- Canonical continuum noncommutative Lip-norm `L_∞^{NC, ℓ¹}` on `C_Lip(T⁴) ⊗ M_4(ℂ)`. -/
def contFullLipNorm (A : ContMatAlg) : ℝ :=
  max (contBaseLipNorm A) (contFullGammaLipNorm A)

theorem contFullLipNorm_nonneg (A : ContMatAlg) : 0 ≤ contFullLipNorm A :=
  (contBaseLipNorm_nonneg A).trans (le_max_left _ _)

/-- **Exact Continuum Noncommutative Leibniz Inequality** on `C_Lip(T⁴) ⊗ M_4(ℂ)`. -/
theorem contFullLipNorm_leibniz (A B : ContMatAlg) :
    contFullLipNorm (contMul A B) ≤
      contSupFrobNorm A * contFullLipNorm B + contFullLipNorm A * contSupFrobNorm B := by
  unfold contFullLipNorm
  refine max_le ?_ ?_
  · exact (contBaseLipNorm_leibniz A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_left _ _) (contSupFrobNorm_nonneg A))
        (mul_le_mul_of_nonneg_right (le_max_left _ _) (contSupFrobNorm_nonneg B)))
  · exact (contFullGammaLipNorm_leibniz A B).trans
      (add_le_add
        (mul_le_mul_of_nonneg_left (le_max_right _ _) (contSupFrobNorm_nonneg A))
        (mul_le_mul_of_nonneg_right (le_max_right _ _) (contSupFrobNorm_nonneg B)))

private lemma frobNorm_zero_iff_eq {ι : Type*} [Fintype ι] (M : Matrix ι ι ℂ) :
    frobNorm M = 0 ↔ M = 0 := by
  constructor
  · intro h0
    have hnn : 0 ≤ ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 :=
      Finset.sum_nonneg fun _ _ => Finset.sum_nonneg fun _ _ => sq_nonneg _
    have hsum : ∑ i : ι, ∑ j : ι, ‖M i j‖ ^ 2 = 0 := by
      have := congr_arg (fun t => t ^ 2) h0
      simp only [frobNorm, Real.sq_sqrt hnn, ne_eq, OfNat.ofNat_ne_zero, not_false_eq_true,
        zero_pow] at this
      exact this
    ext i j
    have hi := (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ =>
      Finset.sum_nonneg fun _ _ => sq_nonneg _)).mp hsum i (Finset.mem_univ i)
    have hij := (Finset.sum_eq_zero_iff_of_nonneg (fun _ _ => sq_nonneg _)).mp hi j (Finset.mem_univ j)
    exact norm_eq_zero.mp (sq_eq_zero_iff.mp hij)
  · rintro rfl; exact frobNorm_zero

/-- **Exact Continuum Rieffel Scalar-Kernel Axiom (via Schur's Lemma)**:
    `contFullLipNorm A = 0 ↔ ∃ c : ℂ, ∀ u : Torus4Pt, A.val u = c • 1`. -/
theorem contFullLipNorm_eq_zero_iff_scalar (A : ContMatAlg) :
    contFullLipNorm A = 0 ↔ ∃ c : ℂ, ∀ u : Torus4Pt, A.val u = c • (1 : Matrix (Fin 4) (Fin 4) ℂ) := by
  constructor
  · intro h0
    have hbase : contBaseLipNorm A = 0 :=
      le_antisymm ((le_max_left _ _).trans h0.le) (contBaseLipNorm_nonneg A)
    have hgam : contFullGammaLipNorm A = 0 :=
      le_antisymm ((le_max_right _ _).trans h0.le) (contFullGammaLipNorm_nonneg A)
    have hconst : ∀ u : Torus4Pt, A.val u = A.val torusOrigin := by
      intro u
      have hle := frobNorm_sub_le_contBaseLipNorm A u torusOrigin
      rw [hbase, zero_mul] at hle
      exact sub_eq_zero.mp ((frobNorm_zero_iff_eq _).mp (le_antisymm hle (frobNorm_nonneg _)))
    have hcomm : ∀ μ : Fin 4, matComm (euclidGamma μ) (A.val torusOrigin) = 0 := by
      intro μ
      have hle := frobNorm_comm_le_contFullGammaLipNorm A torusOrigin μ
      rw [hgam] at hle
      exact (frobNorm_zero_iff_eq _).mp (le_antisymm hle (frobNorm_nonneg _))
    obtain ⟨c, hc⟩ := (euclidGamma_commutant_is_scalar (A.val torusOrigin)).mp hcomm
    exact ⟨c, fun u => (hconst u).trans hc⟩
  · rintro ⟨c, hc⟩
    apply le_antisymm _ (contFullLipNorm_nonneg A)
    refine max_le ?_ ?_
    · refine contBaseLipNorm_le_of_bound A le_rfl fun u v => ?_
      rw [hc u, hc v, sub_self, frobNorm_zero, zero_mul]
    · refine contFullGammaLipNorm_le_of_bound A le_rfl fun u μ => ?_
      rw [hc u, (euclidGamma_commutant_is_scalar _).mpr ⟨c, rfl⟩ μ, frobNorm_zero]

/-! ## Part 2: Exact Constant-1 Stage-to-Continuum Lift & Restriction -/

/-- Exact restriction `C_Lip(T⁴) ⊗ M_4(ℂ) → C(X_N) ⊗ M_4(ℂ)`. -/
def restrictMat {N : ℕ} (B : ContMatAlg) : MatStageAlg N :=
  fun x => B.val (embedPt N x)

theorem ncL1FullLipNorm_restrictMat_le {N : ℕ} (hN : 0 < N) (B : ContMatAlg) :
    ncL1FullLipNorm hN (restrictMat B) ≤ contFullLipNorm B := by
  refine max_le ?_ ?_
  · refine (matL1LipNorm_le_of_bound hN (restrictMat B) (contBaseLipNorm_nonneg B) fun x y => ?_).trans
      (le_max_left _ _)
    exact frobNorm_sub_le_contBaseLipNorm B (embedPt N x) (embedPt N y)
  · refine le_trans ?_ (le_max_right _ _)
    unfold fullGammaLipNorm
    rw [Finset.sup'_le_iff]
    rintro ⟨x, μ⟩ _
    exact frobNorm_comm_le_contFullGammaLipNorm B (embedPt N x) μ

/-- Exact 4D multilinear lift `C(X_N) ⊗ M_4(ℂ) → C_Lip(T⁴) ⊗ M_4(ℂ)`. -/
def liftToCont {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) : ContMatAlg where
  val u := interp4D hN A u.1
  hasSup := by
    refine ⟨matSupFrobNorm hN A, matSupFrobNorm_nonneg hN A, fun u => ?_⟩
    have hzero : interp4D hN (fun _ => (0 : Matrix (Fin 4) (Fin 4) ℂ)) u.1 = 0 := by
      have h1 : ∀ (v : ℝ), interp1D hN (fun _ => (0 : Matrix (Fin 4) (Fin 4) ℂ)) v = 0 := by
        intro v; unfold interp1D; simp
      unfold interp4D
      simp only [h1]
    have hsub : interp4D hN A u.1 = interp4D hN A u.1 -
        interp4D hN (fun _ => (0 : Matrix (Fin 4) (Fin 4) ℂ)) u.1 := by rw [hzero, sub_zero]
    rw [hsub]
    unfold interp4D
    exact interp1D_sub_le hN _ _ (u.2 0).1 fun k0 =>
      interp1D_sub_le hN _ _ (u.2 1).1 fun k1 =>
        interp1D_sub_le hN _ _ (u.2 2).1 fun k2 =>
          interp1D_sub_le hN _ _ (u.2 3).1 fun k3 => by
            simpa only [sub_zero] using frobNorm_le_matSupFrobNorm hN A
              (fun r => match r with | 0 => k0 | 1 => k1 | 2 => k2 | 3 => k3)
  hasLip := ⟨matL1LipNorm hN A, matL1LipNorm_nonneg hN A, fun u v =>
    interp4D_lip hN A u.2 v.2⟩

theorem contFullLipNorm_liftToCont_le {N : ℕ} (hN : 0 < N) (A : MatStageAlg N) :
    contFullLipNorm (liftToCont hN A) ≤ ncL1FullLipNorm hN A := by
  refine max_le ?_ ?_
  · refine (contBaseLipNorm_le_of_bound (liftToCont hN A) (matL1LipNorm_nonneg hN A)
      fun u v => interp4D_lip hN A u.2 v.2).trans (le_max_left _ _)
  · refine (contFullGammaLipNorm_le_of_bound (liftToCont hN A) (fullGammaLipNorm_nonneg hN A)
      fun u μ => interp4D_comm_le hN (euclidGamma μ) A (fun r => (u.2 r).1) fun x =>
        Finset.le_sup' (fun p : GridSite N × Fin 4 =>
          frobNorm (matComm (euclidGamma p.2) (A p.1))) (Finset.mem_univ (x, μ))).trans
      (le_max_right _ _)

/-! ## Part 3: Continuum States, Stage-to-Continuum Leibniz Tunnels & Two-Sided Convergence -/

/-- Finitely supported probability state on `Torus4Pt`. -/
structure ContState where
  supp : Finset Torus4Pt
  w : Torus4Pt → ℝ
  w_nonneg : ∀ u ∈ supp, 0 ≤ w u
  sum_w : ∑ u ∈ supp, w u = 1

/-- Trace-normalized pairing of a continuum state with `B ∈ ContMatAlg`. -/
def contTrPair (ν : ContState) (B : ContMatAlg) : ℝ :=
  ∑ u ∈ ν.supp, ν.w u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)

/-- Joint tunnel state on `MatStageAlg N × ContMatAlg`. -/
structure StageContTunnelState (N : ℕ) where
  w1 : GridSite N → ℝ
  supp2 : Finset Torus4Pt
  w2 : Torus4Pt → ℝ
  w1_nonneg : ∀ x, 0 ≤ w1 x
  w2_nonneg : ∀ u ∈ supp2, 0 ≤ w2 u
  sum_eq_one : (∑ x : GridSite N, w1 x) + (∑ u ∈ supp2, w2 u) = 1

def stageContTunnelPair {N : ℕ} (ρ : StageContTunnelState N)
    (A : MatStageAlg N) (B : ContMatAlg) : ℝ :=
  (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
  (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re))

def scPullbackLeft {N : ℕ} (μ : ScalarState N) : StageContTunnelState N where
  w1 := μ.w
  supp2 := ∅
  w2 := fun _ => 0
  w1_nonneg := μ.w_nonneg
  w2_nonneg := fun _ h => absurd h (Finset.notMem_empty _)
  sum_eq_one := by simp [μ.sum_w]

def scPullbackRight {N : ℕ} (ν : ContState) : StageContTunnelState N where
  w1 := fun _ => 0
  supp2 := ν.supp
  w2 := ν.w
  w1_nonneg := fun _ => le_rfl
  w2_nonneg := ν.w_nonneg
  sum_eq_one := by simp [ν.sum_w]

/-- **Admissible Stage-to-Continuum Noncommutative Leibniz Tunnel** between
    `(C(X_N) ⊗ M_4(ℂ), L_N^{NC, ℓ¹})` and `(C_Lip(T⁴) ⊗ M_4(ℂ), L_∞^{NC, ℓ¹})`. -/
structure AdmissibleStageToContNCTunnel {N : ℕ} (hN : 0 < N) where
  lipD : MatStageAlg N → ContMatAlg → ℝ
  lipD_nonneg : ∀ A B, 0 ≤ lipD A B
  lipD_leibniz : ∀ A1 B1 A2 B2,
    lipD (matMul A1 A2) (contMul B1 B2) ≤
      max (matSupFrobNorm hN A1) (contSupFrobNorm B1) * lipD A2 B2 +
      lipD A1 B1 * max (matSupFrobNorm hN A2) (contSupFrobNorm B2)
  quotient_left_ge : ∀ A B, ncL1FullLipNorm hN A ≤ lipD A B
  quotient_right_ge : ∀ A B, contFullLipNorm B ≤ lipD A B
  quotient_left_lift : ∀ A : MatStageAlg N, ∃ B : ContMatAlg, lipD A B = ncL1FullLipNorm hN A
  quotient_right_lift : ∀ B : ContMatAlg, ∃ A : MatStageAlg N, lipD A B = contFullLipNorm B
  extent : ℝ
  extent_nonneg : 0 ≤ extent
  reach_left : ∀ ρ : StageContTunnelState N, ∃ μ : ScalarState N,
    ∀ A B, lipD A B ≤ 1 →
      |stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackLeft μ) A B| ≤ extent
  reach_right : ∀ ρ : StageContTunnelState N, ∃ ν : ContState,
    ∀ A B, lipD A B ≤ 1 →
      |stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackRight ν) A B| ≤ extent

/-- Continuum cross-stage seminorm `inf { C ≥ 0 | ∀ x u, ‖A x - B u‖_F ≤ C (d_{ℓ¹}(ι_N x, u) + ε) }`. -/
def scCrossNorm {N : ℕ} (ε : ℝ) (A : MatStageAlg N) (B : ContMatAlg) : ℝ :=
  sInf { C : ℝ | 0 ≤ C ∧ ∀ (x : GridSite N) (u : Torus4Pt),
    frobNorm (A x - B.val u) ≤ C * (torusL1Dist (embedGrid N x) u.1 + ε) }

lemma scCrossNorm_nonempty {N : ℕ} (hN : 0 < N) {ε : ℝ} (hε : 0 < ε)
    (A : MatStageAlg N) (B : ContMatAlg) :
    { C : ℝ | 0 ≤ C ∧ ∀ (x : GridSite N) (u : Torus4Pt),
      frobNorm (A x - B.val u) ≤ C * (torusL1Dist (embedGrid N x) u.1 + ε) }.Nonempty := by
  let K := (matSupFrobNorm hN A + contSupFrobNorm B) / ε
  refine ⟨K, div_nonneg (add_nonneg (matSupFrobNorm_nonneg hN A) (contSupFrobNorm_nonneg B)) hε.le,
    fun x u => ?_⟩
  have hsub : frobNorm (A x - B.val u) ≤ matSupFrobNorm hN A + contSupFrobNorm B := by
    have hneg : frobNorm (-B.val u) = frobNorm (B.val u) := by
      unfold frobNorm; congr 1
      refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => by simp
    rw [sub_eq_add_neg]
    exact (frobNorm_add_le _ _).trans (by
      rw [hneg]; exact add_le_add (frobNorm_le_matSupFrobNorm hN A x) (frobNorm_le_contSupFrobNorm B u))
  have hdnn : 0 ≤ torusL1Dist (embedGrid N x) u.1 :=
    torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)
  have hK_nn : 0 ≤ K := div_nonneg
    (add_nonneg (matSupFrobNorm_nonneg hN A) (contSupFrobNorm_nonneg B)) hε.le
  have hKe : K * ε = matSupFrobNorm hN A + contSupFrobNorm B := by
    dsimp only [K]; field_simp [ne_of_gt hε]
  nlinarith

lemma frobNorm_sub_le_scCrossNorm {N : ℕ} (hN : 0 < N) {ε : ℝ} (hε : 0 < ε)
    (A : MatStageAlg N) (B : ContMatAlg) (x : GridSite N) (u : Torus4Pt) :
    frobNorm (A x - B.val u) ≤ scCrossNorm ε A B * (torusL1Dist (embedGrid N x) u.1 + ε) := by
  have hden : 0 < torusL1Dist (embedGrid N x) u.1 + ε :=
    add_pos_of_nonneg_of_pos
      (torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)) hε
  rw [← div_le_iff₀ hden]
  refine le_csInf (scCrossNorm_nonempty hN hε A B) ?_
  rintro C ⟨_, hC⟩
  exact (div_le_iff₀ hden).mpr (hC x u)

def scSharpLip {N : ℕ} (hN : 0 < N) (ε : ℝ) (A : MatStageAlg N) (B : ContMatAlg) : ℝ :=
  max (max (ncL1FullLipNorm hN A) (contFullLipNorm B)) (scCrossNorm ε A B)

/-- **Constructive Stage-to-Continuum Noncommutative Leibniz Tunnel** between
    `C(X_N) ⊗ M_4(ℂ)` and `C_Lip(T⁴) ⊗ M_4(ℂ)` with extent `1 / N + ε / 2`! -/
def constructStageToContNCTunnel {N : ℕ} (hN : 0 < N) (ε : ℝ) (hε : 0 < ε) :
    AdmissibleStageToContNCTunnel hN where
  lipD := scSharpLip hN ε
  lipD_nonneg A B := (ncL1FullLipNorm_nonneg hN A).trans ((le_max_left _ _).trans (le_max_left _ _))
  lipD_leibniz A1 B1 A2 B2 := by
    let M1 := max (matSupFrobNorm hN A1) (contSupFrobNorm B1)
    let M2 := max (matSupFrobNorm hN A2) (contSupFrobNorm B2)
    have hM1_nn : 0 ≤ M1 := (matSupFrobNorm_nonneg hN A1).trans (le_max_left _ _)
    have hL1_nn : 0 ≤ scSharpLip hN ε A1 B1 :=
      (ncL1FullLipNorm_nonneg hN A1).trans ((le_max_left _ _).trans (le_max_left _ _))
    have hL2_nn : 0 ≤ scSharpLip hN ε A2 B2 :=
      (ncL1FullLipNorm_nonneg hN A2).trans ((le_max_left _ _).trans (le_max_left _ _))
    unfold scSharpLip
    refine max_le (max_le ?_ ?_) ?_
    · exact (ncL1FullLipNorm_leibniz hN A1 A2).trans
        (add_le_add
          (mul_le_mul (le_max_left _ _) ((le_max_left _ _).trans (le_max_left _ _))
            (ncL1FullLipNorm_nonneg hN A2) hM1_nn)
          (mul_le_mul ((le_max_left _ _).trans (le_max_left _ _)) (le_max_left _ _)
            (matSupFrobNorm_nonneg hN A2) hL1_nn))
    · exact (contFullLipNorm_leibniz B1 B2).trans
        (add_le_add
          (mul_le_mul (le_max_right _ _) ((le_max_right _ _).trans (le_max_left _ _))
            (contFullLipNorm_nonneg B2) hM1_nn)
          (mul_le_mul ((le_max_right _ _).trans (le_max_left _ _)) (le_max_right _ _)
            (contSupFrobNorm_nonneg B2) hL1_nn))
    · refine csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩
        ⟨add_nonneg (mul_nonneg hM1_nn hL2_nn) (mul_nonneg hL1_nn
          ((matSupFrobNorm_nonneg hN A2).trans (le_max_left _ _))), fun x u => ?_⟩
      unfold matMul contMul
      change frobNorm (A1 x * A2 x - B1.val u * B2.val u) ≤ _
      have hsplit : A1 x * A2 x - B1.val u * B2.val u =
          A1 x * (A2 x - B2.val u) + (A1 x - B1.val u) * B2.val u := by noncomm_ring
      rw [hsplit]
      have hden_nn : 0 ≤ torusL1Dist (embedGrid N x) u.1 + ε :=
        add_nonneg (torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)) hε.le
      have hc1 : frobNorm (A1 x - B1.val u) ≤
          scSharpLip hN ε A1 B1 * (torusL1Dist (embedGrid N x) u.1 + ε) :=
        (frobNorm_sub_le_scCrossNorm hN hε A1 B1 x u).trans
          (mul_le_mul_of_nonneg_right (le_max_right _ _) hden_nn)
      have hc2 : frobNorm (A2 x - B2.val u) ≤
          scSharpLip hN ε A2 B2 * (torusL1Dist (embedGrid N x) u.1 + ε) :=
        (frobNorm_sub_le_scCrossNorm hN hε A2 B2 x u).trans
          (mul_le_mul_of_nonneg_right (le_max_right _ _) hden_nn)
      have h1 : frobNorm (A1 x * (A2 x - B2.val u)) ≤
          M1 * (scSharpLip hN ε A2 B2 * (torusL1Dist (embedGrid N x) u.1 + ε)) :=
        (frobNorm_mul_le _ _).trans
          (mul_le_mul ((frobNorm_le_matSupFrobNorm hN A1 x).trans (le_max_left _ _)) hc2
            (frobNorm_nonneg _) hM1_nn)
      have h2 : frobNorm ((A1 x - B1.val u) * B2.val u) ≤
          (scSharpLip hN ε A1 B1 * (torusL1Dist (embedGrid N x) u.1 + ε)) * M2 :=
        (frobNorm_mul_le _ _).trans
          (mul_le_mul hc1 ((frobNorm_le_contSupFrobNorm B2 u).trans (le_max_right _ _))
            (frobNorm_nonneg _) (mul_nonneg hL1_nn hden_nn))
      exact (frobNorm_add_le _ _).trans (by linarith)
  quotient_left_ge A B := (le_max_left _ _).trans (le_max_left _ _)
  quotient_right_ge A B := (le_max_right _ _).trans (le_max_left _ _)
  quotient_left_lift A := by
    refine ⟨liftToCont hN A, le_antisymm ?_ ((le_max_left _ _).trans (le_max_left _ _))⟩
    unfold scSharpLip
    refine max_le (max_le le_rfl (contFullLipNorm_liftToCont_le hN A)) ?_
    refine csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩ ⟨ncL1FullLipNorm_nonneg hN A, fun x u => ?_⟩
    change frobNorm (A x - interp4D hN A u.1) ≤ _
    rw [← interp4D_embedGrid hN A x]
    have hlip := interp4D_lip hN A (embedGrid_bounds N x) u.2
    have hbase : matL1LipNorm hN A ≤ ncL1FullLipNorm hN A := le_max_left _ _
    have hdnn : 0 ≤ torusL1Dist (embedGrid N x) u.1 :=
      torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)
    nlinarith [matL1LipNorm_nonneg hN A, ncL1FullLipNorm_nonneg hN A]
  quotient_right_lift B := by
    refine ⟨restrictMat B, le_antisymm ?_ ((le_max_right _ _).trans (le_max_left _ _))⟩
    unfold scSharpLip
    refine max_le (max_le (ncL1FullLipNorm_restrictMat_le hN B) le_rfl) ?_
    refine csInf_le ⟨0, by rintro c ⟨hc, _⟩; exact hc⟩ ⟨contFullLipNorm_nonneg B, fun x u => ?_⟩
    have hlip := frobNorm_sub_le_contBaseLipNorm B (embedPt N x) u
    have hbase : contBaseLipNorm B ≤ contFullLipNorm B := le_max_left _ _
    have hdnn : 0 ≤ torusL1Dist (embedGrid N x) u.1 :=
      torusL1Dist_nonneg (embedGrid_bounds_le N x) (torus4Pt_bounds_le u)
    nlinarith [contBaseLipNorm_nonneg B, contFullLipNorm_nonneg B]
  extent := 1 / (N : ℝ) + ε / 2
  extent_nonneg := by positivity
  reach_left ρ := by
    choose p hp using fun u : Torus4Pt => exists_gridSite_close_l1 N hN u.1 u.2
    let μ : ScalarState N :=
      { w := fun x => ρ.w1 x + ∑ u ∈ ρ.supp2, if p u = x then ρ.w2 u else 0
        w_nonneg := fun x => add_nonneg (ρ.w1_nonneg x)
          (Finset.sum_nonneg fun u hu => by split_ifs; exacts [ρ.w2_nonneg u hu, le_rfl])
        sum_w := by rw [Finset.sum_add_distrib, Finset.sum_comm]; simp [ρ.sum_eq_one] }
    refine ⟨μ, fun A B hAB => ?_⟩
    have hdiff : stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackLeft μ) A B =
        ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u - A (p u))).re) := by
      unfold stageContTunnelPair scPullbackLeft
      simp only [μ, Finset.sum_empty, add_zero, add_mul, Finset.sum_add_distrib]
      have hswap : ∑ x : GridSite N, (∑ u ∈ ρ.supp2, if p u = x then ρ.w2 u else 0) *
            ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) =
          ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (A (p u))).re) := by
        simp_rw [Finset.sum_mul, ite_mul, zero_mul]; rw [Finset.sum_comm]; simp
      rw [hswap]
      have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) -
          ((∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          ∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (A (p u))).re)) =
          ∑ u ∈ ρ.supp2, (ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re) -
            ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (A (p u))).re)) := by
        rw [Finset.sum_sub_distrib]; ring
      rw [this]
      refine Finset.sum_congr rfl fun u _ => ?_
      rw [Matrix.trace_sub, Complex.sub_re]; ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw2_sum : ∑ u ∈ ρ.supp2, ρ.w2 u ≤ 1 := by
      have hw1_nn : 0 ≤ ∑ x : GridSite N, ρ.w1 x := Finset.sum_nonneg fun x _ => ρ.w1_nonneg x
      linarith [ρ.sum_eq_one]
    calc ∑ u ∈ ρ.supp2, |ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u - A (p u))).re)|
        ≤ ∑ u ∈ ρ.supp2, ρ.w2 u * (1 / (N : ℝ) + ε / 2) := by
          refine Finset.sum_le_sum fun u hu => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w2_nonneg u hu)]
          have hcs : scCrossNorm ε A B ≤ 1 := (le_max_right _ _).trans hAB
          have hfrob : frobNorm (B.val u - A (p u)) ≤ 2 / (N : ℝ) + ε := by
            have hsym : frobNorm (B.val u - A (p u)) = frobNorm (A (p u) - B.val u) := by
              unfold frobNorm; congr 1
              refine Finset.sum_congr rfl fun i _ => Finset.sum_congr rfl fun j _ => ?_
              simp [norm_sub_rev]
            rw [hsym]
            have h1 := frobNorm_sub_le_scCrossNorm hN hε A B (p u) u
            have h2 := hp u
            rw [torusL1Dist_symm] at h2
            have hden_nn : 0 ≤ torusL1Dist (embedGrid N (p u)) u.1 + ε :=
              add_nonneg (torusL1Dist_nonneg (embedGrid_bounds_le N (p u)) (torus4Pt_bounds_le u))
                hε.le
            nlinarith
          have htr := (abs_quarter_re_trace_le_half_frobNorm (B.val u - A (p u))).trans (by linarith)
          exact mul_le_mul_of_nonneg_left htr (ρ.w2_nonneg u hu)
      _ = (∑ u ∈ ρ.supp2, ρ.w2 u) * (1 / (N : ℝ) + ε / 2) := by rw [← Finset.sum_mul]
      _ ≤ 1 * (1 / (N : ℝ) + ε / 2) := mul_le_mul_of_nonneg_right hw2_sum (by positivity)
      _ = 1 / (N : ℝ) + ε / 2 := one_mul _
  reach_right ρ := by
    let S_grid : Finset Torus4Pt := Finset.univ.image (embedPt N)
    let suppν : Finset Torus4Pt := ρ.supp2 ∪ S_grid
    let wν : Torus4Pt → ℝ := fun u =>
      (if u ∈ ρ.supp2 then ρ.w2 u else 0) +
      ∑ x : GridSite N, if embedPt N x = u then ρ.w1 x else 0
    have hwν_nn : ∀ u ∈ suppν, 0 ≤ wν u := fun u _ =>
      add_nonneg (by split_ifs with h; exacts [ρ.w2_nonneg u h, le_rfl])
        (Finset.sum_nonneg fun x _ => by split_ifs; exacts [ρ.w1_nonneg x, le_rfl])
    have hwν_sum : ∑ u ∈ suppν, wν u = 1 := by
      dsimp only [wν]
      rw [Finset.sum_add_distrib]
      have h1 : ∑ u ∈ suppν, (if u ∈ ρ.supp2 then ρ.w2 u else 0) = ∑ u ∈ ρ.supp2, ρ.w2 u := by
        rw [← Finset.sum_filter]
        congr 1; ext u; simp [suppν]
      have h2 : ∑ u ∈ suppν, ∑ x : GridSite N, (if embedPt N x = u then ρ.w1 x else 0) =
          ∑ x : GridSite N, ρ.w1 x := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun x _ => ?_
        have hmem : embedPt N x ∈ suppν :=
          Finset.mem_union_right _ (Finset.mem_image.mpr ⟨x, Finset.mem_univ x, rfl⟩)
        simp [hmem]
      rw [h1, h2, add_comm]
      exact ρ.sum_eq_one
    let ν : ContState := ⟨suppν, wν, hwν_nn, hwν_sum⟩
    refine ⟨ν, fun A B hAB => ?_⟩
    have hdiff : stageContTunnelPair ρ A B - stageContTunnelPair (scPullbackRight ν) A B =
        ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B.val (embedPt N x))).re) := by
      unfold stageContTunnelPair scPullbackRight
      simp only [ν, zero_mul, Finset.sum_const_zero, zero_add]
      have hsplitν : ∑ u ∈ suppν, wν u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re) =
          (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) +
          (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B.val (embedPt N x))).re)) := by
        dsimp only [wν]
        simp_rw [add_mul, Finset.sum_add_distrib]
        congr 1
        · simp_rw [ite_mul, zero_mul]
          rw [← Finset.sum_filter]
          congr 1; ext u; simp [suppν]
        · simp_rw [Finset.sum_mul, ite_mul, zero_mul]
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun x _ => ?_
          have hmem : embedPt N x ∈ suppν :=
            Finset.mem_union_right _ (Finset.mem_image.mpr ⟨x, Finset.mem_univ x, rfl⟩)
          simp [hmem]
      rw [hsplitν]
      have : (∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re)) +
          (∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) -
          ((∑ u ∈ ρ.supp2, ρ.w2 u * ((1 / 4 : ℝ) * (Matrix.trace (B.val u)).re)) +
          ∑ x : GridSite N, ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B.val (embedPt N x))).re)) =
          ∑ x : GridSite N, (ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x)).re) -
            ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (B.val (embedPt N x))).re)) := by
        rw [Finset.sum_sub_distrib]; ring
      rw [this]
      refine Finset.sum_congr rfl fun x _ => ?_
      rw [Matrix.trace_sub, Complex.sub_re]; ring
    rw [hdiff]
    refine (Finset.abs_sum_le_sum_abs _ _).trans ?_
    have hw1_sum : ∑ x : GridSite N, ρ.w1 x ≤ 1 := by
      have hw2_nn : 0 ≤ ∑ u ∈ ρ.supp2, ρ.w2 u := Finset.sum_nonneg fun u hu => ρ.w2_nonneg u hu
      linarith [ρ.sum_eq_one]
    calc ∑ x : GridSite N, |ρ.w1 x * ((1 / 4 : ℝ) * (Matrix.trace (A x - B.val (embedPt N x))).re)|
        ≤ ∑ x : GridSite N, ρ.w1 x * (ε / 2) := by
          refine Finset.sum_le_sum fun x _ => ?_
          rw [abs_mul, abs_of_nonneg (ρ.w1_nonneg x)]
          have hcs : scCrossNorm ε A B ≤ 1 := (le_max_right _ _).trans hAB
          have hfrob : frobNorm (A x - B.val (embedPt N x)) ≤ ε := by
            have h1 := frobNorm_sub_le_scCrossNorm hN hε A B x (embedPt N x)
            have h0 : torusL1Dist (embedGrid N x) (embedPt N x).1 = 0 := torusL1Dist_self _
            rw [h0, zero_add] at h1
            nlinarith
          have htr := (abs_quarter_re_trace_le_half_frobNorm (A x - B.val (embedPt N x))).trans
            (by linarith)
          exact mul_le_mul_of_nonneg_left htr (ρ.w1_nonneg x)
      _ = (∑ x : GridSite N, ρ.w1 x) * (ε / 2) := by rw [← Finset.sum_mul]
      _ ≤ 1 * (ε / 2) := mul_le_mul_of_nonneg_right hw1_sum (by positivity)
      _ ≤ 1 / (N : ℝ) + ε / 2 := by rw [one_mul]; linarith [show (0 : ℝ) ≤ 1 / (N : ℝ) by positivity]

/-- **Stage-to-Continuum Noncommutative Quantum Propinquity**:
    `Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ)) = inf { τ.extent | τ : AdmissibleStageToContNCTunnel hN }`. -/
def stageToContNCPropinquity {N : ℕ} (hN : 0 < N) : ℝ :=
  sInf { r : ℝ | ∃ τ : AdmissibleStageToContNCTunnel hN, r = τ.extent }

theorem stageToContNCPropinquity_nonneg {N : ℕ} (hN : 0 < N) :
    0 ≤ stageToContNCPropinquity hN :=
  Real.sInf_nonneg (by rintro r ⟨τ, rfl⟩; exact τ.extent_nonneg)

theorem stageToContNCPropinquity_le_of_tunnel {N : ℕ} {hN : 0 < N}
    (τ : AdmissibleStageToContNCTunnel hN) :
    stageToContNCPropinquity hN ≤ τ.extent :=
  csInf_le ⟨0, by rintro r ⟨σ, rfl⟩; exact σ.extent_nonneg⟩ ⟨τ, rfl⟩

/-- **Sharp Direct Continuum Upper Bound**:
    `Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ)) ≤ 1 / N` for every `N > 0`! -/
theorem stageToContNCPropinquity_le_inv {N : ℕ} (hN : 0 < N) :
    stageToContNCPropinquity hN ≤ 1 / (N : ℝ) := by
  by_contra! h
  let ε := stageToContNCPropinquity hN - 1 / (N : ℝ)
  have hε : 0 < ε := sub_pos.mpr h
  have hle := stageToContNCPropinquity_le_of_tunnel (constructStageToContNCTunnel hN ε hε)
  change stageToContNCPropinquity hN ≤ 1 / (N : ℝ) + ε / 2 at hle
  dsimp only [ε] at hle
  linarith

/-- **Direct Continuum Convergence Theorem**:
    For every `ε > 0`, there is `N₀ > 0` such that for all `N ≥ N₀`,
    `Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ)) < ε`. -/
theorem stageToContNCPropinquity_tendsto_zero :
    ∀ ε > 0, ∃ N₀ : ℕ, 0 < N₀ ∧ ∀ (N : ℕ) (hN : 0 < N), N₀ ≤ N →
      stageToContNCPropinquity hN < ε := by
  intro ε hε
  obtain ⟨K, hK⟩ := exists_nat_gt (1 / ε)
  refine ⟨max K 1, by omega, fun N hN hge => ?_⟩
  have hle := stageToContNCPropinquity_le_inv hN
  have hNpos : (0 : ℝ) < (N : ℝ) := Nat.cast_pos.mpr hN
  have hNK : (K : ℝ) ≤ (N : ℝ) := Nat.cast_le.mpr (le_trans (le_max_left K 1) hge)
  have h1 : 1 / (N : ℝ) < ε := by
    rw [div_lt_iff₀ hNpos]
    have hK' : 1 / ε < (N : ℝ) := lt_of_lt_of_le hK hNK
    have := (div_lt_iff₀ hε).mp hK'
    linarith
  exact lt_of_le_of_lt hle h1

/-- **Golden-Tower Direct Continuum Bound**:
    `Λ^{NC}(C(X_{10^k}) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ)) ≤ 1 / 10^k ≤ δ₀^k` for all `k : ℕ`. -/
theorem stageToContNCPropinquity_tower_10_golden (k : ℕ) :
    stageToContNCPropinquity (by positivity : 0 < 10 ^ k) ≤
      D0.Bridge.GromovHausdorff.goldenMetricStep 1 k := by
  refine (stageToContNCPropinquity_le_inv _).trans ?_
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

/-- Point-mass continuum state at `u₀ ∈ Torus4Pt`. -/
def contPointMass (u₀ : Torus4Pt) : ContState where
  supp := {u₀}
  w := fun u => if u = u₀ then 1 else 0
  w_nonneg := fun u _ => by split_ifs <;> norm_num
  sum_w := by simp

/-- **Strict Non-Degeneracy Lower Bound Against the Continuum**:
    For every finite stage `N > 0`,
      `1 / (4 * (N + 1)) ≤ Λ^{NC}(C(X_N) ⊗ M_4(ℂ), C_Lip(T⁴) ⊗ M_4(ℂ))`!
    In particular, no finite matrix stage ever collapses to distance `0` from the continuum
    `C_Lip(T⁴) ⊗ M_4(ℂ)`. -/
theorem stageToContNCPropinquity_lower_bound {N : ℕ} (hN : 0 < N) :
    1 / (4 * ((N + 1 : ℕ) : ℝ)) ≤ stageToContNCPropinquity hN := by
  let T := constructStageToContNCTunnel hN 1 one_pos
  refine le_csInf ⟨T.extent, T, rfl⟩ ?_
  rintro r ⟨τ, rfl⟩
  have hN1 : 0 < N + 1 := Nat.succ_pos N
  choose v hv using fun x : GridSite (N + 1) =>
    τ.reach_left (scPullbackRight (contPointMass (embedPt (N + 1) x)))
  have h2 : 1 / (2 * ((N + 1 : ℕ) : ℝ)) ≤ 2 * τ.extent := by
    refine fixed_readout_error hN1 (Nat.lt_succ_self N) v (2 * τ.extent) fun f hf => ?_
    let B : ContMatAlg := liftToCont hN1 (scalarMat f)
    have hB_lip : contFullLipNorm B ≤ 1 :=
      (contFullLipNorm_liftToCont_le hN1 (scalarMat f)).trans
        ((ncL1FullLipNorm_scalarMat_le hN1 f).trans hf)
    obtain ⟨A, hA_lip⟩ := τ.quotient_right_lift B
    let g : StageAlg N := fun y => (1 / 2 : ℝ) * (Matrix.trace (A y)).re
    refine ⟨g, fun x => ?_⟩
    have hx := hv x A B (hA_lip.trans_le hB_lip)
    have h1 : stageContTunnelPair (scPullbackRight (contPointMass (embedPt (N + 1) x))) A B =
        (1 / 2 : ℝ) * f x := by
      unfold stageContTunnelPair scPullbackRight contPointMass
      simp only [zero_mul, Finset.sum_const_zero, zero_add, Finset.sum_singleton, ↓reduceIte,
        one_mul]
      change (1 / 4 : ℝ) * (Matrix.trace (interp4D hN1 (scalarMat f) (embedGrid (N + 1) x))).re = _
      rw [interp4D_embedGrid]
      have htr : (Matrix.trace (scalarMat f x)).re = 2 * f x := by
        unfold scalarMat; simp [Matrix.trace, Matrix.diag, Fin.sum_univ_four]; ring
      rw [htr]; ring
    have h2_eq : stageContTunnelPair (scPullbackLeft (v x)) A B = (1 / 2 : ℝ) * statePair (v x) g := by
      unfold stageContTunnelPair scPullbackLeft statePair g
      simp only [Finset.sum_empty, add_zero]
      rw [Finset.mul_sum]; refine Finset.sum_congr rfl fun y _ => by ring
    rw [h1, h2_eq] at hx
    have hhalf : |(1 / 2 : ℝ) * f x - (1 / 2 : ℝ) * statePair (v x) g| =
        (1 / 2 : ℝ) * |f x - statePair (v x) g| := by
      rw [← mul_sub, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
    rw [hhalf] at hx
    linarith
  have hN1_pos : (0 : ℝ) < ((N + 1 : ℕ) : ℝ) := by exact_mod_cast hN1
  have hdiv : 1 / (4 * ((N + 1 : ℕ) : ℝ)) = (1 / (2 * ((N + 1 : ℕ) : ℝ))) / 2 := by
    field_simp; ring
  linarith

end

end D0.Geometry.NoncommutativeContinuumTarget
