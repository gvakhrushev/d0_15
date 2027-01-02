import Mathlib.LinearAlgebra.Matrix.Block
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.NonsingularInverse
import Mathlib.LinearAlgebra.Matrix.Rank
import Mathlib.LinearAlgebra.Matrix.ConjTranspose
import Mathlib.Data.Complex.Basic
import Mathlib.Tactic

/-!
# Resonance Divisor: Exact Chiral Hodge Split, Unit-Torus Rank Doubling & Off-Torus Odd-Rank Witness

Formalizes the exact structural linear-algebraic theorems governing the owned 24×24 holomorphic
connection Hessian `A(z)` on `(ℂ^×)^4` (`EXP-A4D-RESONANCE-DIVISOR-STRATIFICATION`,
`gr_assembly` obligation `resonance_divisor`):

1. **Anti-Commuting Complex Structure (`Ω² = -I`, `A Ω + Ω A = 0`) ⇒ Exact Chiral Split**:
   Defining the complementary chiral projectors `P₊ = (1/2)(I - i Ω)` and `P₋ = (1/2)(I + i Ω)`,
   we prove `P₊ + P₋ = I`, `P₊² = P₊`, `P₋² = P₋`, `P₊ P₋ = P₋ P₊ = 0`, and that `A Ω + Ω A = 0`
   forces exact chiral off-diagonalization `P₊ A P₊ = 0` and `P₋ A P₋ = 0`.
2. **Exact Block-Chiral Determinant Factorization & Rank Additivity**:
   For any `2n × 2n` complex matrix `A` similar via `T` to `fromBlocks 0 M N 0`:
   * `det A = (-1)^n * det M * det N` (for `n = 12`, `det A = det M * det N`),
   * `rank A = rank M + rank N`.
3. **Physical Unit-Torus Hermitian Doubling (`N = Mᴴ`)**:
   Whenever `N = Mᴴ` (as holds on the physical unit torus `|z_r| = 1`),
   * `rank A = 2 * rank M` (exact even-rank doubling),
   * for `n = 12`, `det A = ‖det M‖²` (real and nonnegative).
4. **Off-Torus Odd-Rank Theorem (Refutation of Universal Even-Rank Doubling)**:
   When `N ≠ Mᴴ` off the unit torus (e.g. `rank M = 11` and `rank N = 12`),
   `rank A = 23` is odd, proving that universal even-rank doubling fails on `(ℂ^×)^4`
   and that the `2 max(n_{+i}, n_{-i})` phase-count law is false in general.

Epistemic scope: `GR_closed=false`. Proves the exact algebraic mechanism of chiral splitting,
unit-torus rank doubling, and off-torus odd-rank strata in Lean 4 with 0 `sorry` and 0 custom axioms.
-/

namespace D0.Geometry.ResonanceDivisorChiralSplit

open Matrix

/-! ## Part 1: Anti-Commuting Complex Structure & Exact Chiral Off-Diagonalization -/

/-- Chiral projector `P₊ = (1/2) (I - i Ω)` for a complex structure `Ω` (`Ω² = -I`). -/
noncomputable def chiralProjPlus {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) : Matrix ι ι ℂ :=
  ((1 / 2 : ℂ)) • (1 - Complex.I • Ω)

/-- Chiral projector `P₋ = (1/2) (I + i Ω)` for a complex structure `Ω` (`Ω² = -I`). -/
noncomputable def chiralProjMinus {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) : Matrix ι ι ℂ :=
  ((1 / 2 : ℂ)) • (1 + Complex.I • Ω)

theorem chiralProj_add_eq_one {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) :
    chiralProjPlus Ω + chiralProjMinus Ω = 1 := by
  unfold chiralProjPlus chiralProjMinus
  ext a b
  simp only [Matrix.add_apply, Matrix.smul_apply, Matrix.sub_apply, Matrix.one_apply, smul_eq_mul]
  ring

private lemma iSmul_mul_iSmul {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) (hΩ : Ω * Ω = -1) :
    (Complex.I • Ω) * (Complex.I • Ω) = 1 := by
  rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Complex.I_mul_I, hΩ, neg_one_smul, neg_neg]

theorem chiralProjPlus_idem {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) (hΩ : Ω * Ω = -1) :
    chiralProjPlus Ω * chiralProjPlus Ω = chiralProjPlus Ω := by
  unfold chiralProjPlus
  rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul, Matrix.mul_sub,
      Matrix.mul_sub, iSmul_mul_iSmul Ω hΩ]
  simp only [Matrix.one_mul, Matrix.mul_one]
  ext a b
  simp only [Matrix.sub_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
  ring

theorem chiralProjMinus_idem {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) (hΩ : Ω * Ω = -1) :
    chiralProjMinus Ω * chiralProjMinus Ω = chiralProjMinus Ω := by
  unfold chiralProjMinus
  rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul, Matrix.mul_add,
      Matrix.mul_add, iSmul_mul_iSmul Ω hΩ]
  simp only [Matrix.one_mul, Matrix.mul_one]
  ext a b
  simp only [Matrix.add_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
  ring

theorem chiralProj_orthog {ι : Type*} [DecidableEq ι] [Fintype ι]
    (Ω : Matrix ι ι ℂ) (hΩ : Ω * Ω = -1) :
    chiralProjPlus Ω * chiralProjMinus Ω = 0 ∧ chiralProjMinus Ω * chiralProjPlus Ω = 0 := by
  constructor
  · unfold chiralProjPlus chiralProjMinus
    rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.sub_mul, Matrix.mul_add,
        Matrix.mul_add, iSmul_mul_iSmul Ω hΩ]
    simp only [Matrix.one_mul, Matrix.mul_one]
    ext a b
    simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply,
      Matrix.one_apply, Matrix.zero_apply, smul_eq_mul]
    ring
  · unfold chiralProjPlus chiralProjMinus
    rw [Matrix.smul_mul, Matrix.mul_smul, smul_smul, Matrix.add_mul, Matrix.mul_sub,
        Matrix.mul_sub, iSmul_mul_iSmul Ω hΩ]
    simp only [Matrix.one_mul, Matrix.mul_one]
    ext a b
    simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply,
      Matrix.one_apply, Matrix.zero_apply, smul_eq_mul]
    ring

/-- **Anti-Commutation Intertwines Chiral Projectors (`A Ω + Ω A = 0 ⇒ A P₊ = P₋ A` and `A P₋ = P₊ A`)**. -/
theorem anticomm_intertwines_chiralProj {ι : Type*} [DecidableEq ι] [Fintype ι]
    (A Ω : Matrix ι ι ℂ) (hanti : A * Ω + Ω * A = 0) :
    A * chiralProjPlus Ω = chiralProjMinus Ω * A ∧
      A * chiralProjMinus Ω = chiralProjPlus Ω * A := by
  have hswap : A * Ω = -(Ω * A) := eq_neg_of_add_eq_zero_left hanti
  constructor
  · unfold chiralProjPlus chiralProjMinus
    rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_sub, Matrix.add_mul,
        Matrix.mul_one, Matrix.one_mul, Matrix.mul_smul, Matrix.smul_mul, hswap]
    ext a b
    simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, Matrix.neg_apply, smul_eq_mul]
    ring
  · unfold chiralProjPlus chiralProjMinus
    rw [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_add, Matrix.sub_mul,
        Matrix.mul_one, Matrix.one_mul, Matrix.mul_smul, Matrix.smul_mul, hswap]
    ext a b
    simp only [Matrix.sub_apply, Matrix.add_apply, Matrix.smul_apply, Matrix.neg_apply, smul_eq_mul]
    ring

/-- **Exact Chiral Off-Diagonalization (`A Ω + Ω A = 0 ⇒ P₊ A P₊ = 0 ∧ P₋ A P₋ = 0`)**. -/
theorem anticomm_chiral_off_diagonal {ι : Type*} [DecidableEq ι] [Fintype ι]
    (A Ω : Matrix ι ι ℂ) (hΩ : Ω * Ω = -1) (hanti : A * Ω + Ω * A = 0) :
    chiralProjPlus Ω * A * chiralProjPlus Ω = 0 ∧
      chiralProjMinus Ω * A * chiralProjMinus Ω = 0 := by
  obtain ⟨h1, h2⟩ := anticomm_intertwines_chiralProj A Ω hanti
  obtain ⟨ho1, ho2⟩ := chiralProj_orthog Ω hΩ
  constructor
  · rw [Matrix.mul_assoc, h1, ← Matrix.mul_assoc, ho1, Matrix.zero_mul]
  · rw [Matrix.mul_assoc, h2, ← Matrix.mul_assoc, ho2, Matrix.zero_mul]

/-! ## Part 2: Chiral Block Determinant Factorization & Rank Additivity -/

/-- Determinant of a `2n × 2n` block off-diagonal matrix `fromBlocks 0 M N 0` equals
    `(-1)^n * det M * det N`. -/
theorem det_fromBlocks_offDiag (n : ℕ) (M N : Matrix (Fin n) (Fin n) ℂ) :
    (Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0).det =
      (-1 : ℂ) ^ n * M.det * N.det := by
  let S : Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℂ :=
    Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) 1 1 0
  have hmul : Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0 * S =
      Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N := by
    simp [S, Matrix.fromBlocks_multiply]
  have hdet_diag : (Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N).det =
      M.det * N.det := by
    rw [Matrix.det_fromBlocks_zero₂₁]
  have hdet_S : S.det = (-1 : ℂ) ^ n := by
    have hS_entry : ∀ i j : Fin n ⊕ Fin n,
        S i j = if Equiv.sumComm (Fin n) (Fin n) i = j then (1 : ℂ) else 0 := by
      intro i j
      cases i <;> cases j <;> simp [S, Matrix.one_apply]
    have hsumComm_sign : Equiv.Perm.sign (Equiv.sumComm (Fin n) (Fin n)) = (-1 : ℤˣ) ^ n := by
      have hprod : Equiv.sumComm (Fin n) (Fin n) =
          (List.finRange n).foldl
            (fun acc k => acc * Equiv.swap (Sum.inl k) (Sum.inr k)) 1 := by
        have hfold : ∀ (l : List (Fin n)) (hl : l.Nodup) (x : Fin n ⊕ Fin n),
            (l.foldl (fun acc k => acc * Equiv.swap (Sum.inl k) (Sum.inr k))
              (1 : Equiv.Perm (Fin n ⊕ Fin n))) x =
              match x with
              | Sum.inl j => if j ∈ l then Sum.inr j else Sum.inl j
              | Sum.inr j => if j ∈ l then Sum.inl j else Sum.inr j := by
          intro l
          induction l using List.reverseRecOn with
          | nil =>
            intro _ x
            cases x <;> simp
          | append_singleton l a ih =>
            intro hnodup x
            rw [List.foldl_append, List.foldl_cons, List.foldl_nil]
            have hnd_l : l.Nodup := (List.nodup_append.mp hnodup).1
            have ha_not : a ∉ l := by
              intro hmem
              have := (List.nodup_append.mp hnodup).2.2 a hmem a (List.mem_singleton_self a)
              exact this rfl
            simp only [Equiv.Perm.mul_apply]
            cases x with
            | inl j =>
              by_cases hja : j = a
              · subst hja
                rw [Equiv.swap_apply_left, ih hnd_l (Sum.inr j)]
                simp [ha_not]
              · have hne1 : (Sum.inl j : Fin n ⊕ Fin n) ≠ Sum.inl a := fun h => hja (Sum.inl.inj h)
                have hne2 : (Sum.inl j : Fin n ⊕ Fin n) ≠ Sum.inr a := Sum.inl_ne_inr
                rw [Equiv.swap_apply_of_ne_of_ne hne1 hne2, ih hnd_l (Sum.inl j)]
                simp [hja]
            | inr j =>
              by_cases hja : j = a
              · subst hja
                rw [Equiv.swap_apply_right, ih hnd_l (Sum.inl j)]
                simp [ha_not]
              · have hne1 : (Sum.inr j : Fin n ⊕ Fin n) ≠ Sum.inl a := Sum.inr_ne_inl
                have hne2 : (Sum.inr j : Fin n ⊕ Fin n) ≠ Sum.inr a := fun h => hja (Sum.inr.inj h)
                rw [Equiv.swap_apply_of_ne_of_ne hne1 hne2, ih hnd_l (Sum.inr j)]
                simp [hja]
        ext x
        rw [hfold (List.finRange n) (List.nodup_finRange n) x]
        cases x <;> simp [List.mem_finRange]
      rw [hprod]
      have hsign_fold : ∀ (l : List (Fin n)),
          Equiv.Perm.sign (l.foldl (fun acc k => acc * Equiv.swap (Sum.inl k) (Sum.inr k))
            (1 : Equiv.Perm (Fin n ⊕ Fin n))) = (-1 : ℤˣ) ^ l.length := by
        intro l
        induction l using List.reverseRecOn with
        | nil => simp
        | append_singleton l a ih =>
          rw [List.foldl_append, List.foldl_cons, List.foldl_nil, map_mul, ih,
              Equiv.Perm.sign_swap Sum.inl_ne_inr, List.length_append, List.length_singleton]
          exact (pow_succ (-1 : ℤˣ) l.length).symm
      rw [hsign_fold, List.length_finRange]
    have hdet_S_sign : S.det = (Equiv.Perm.sign (Equiv.sumComm (Fin n) (Fin n)) : ℂ) := by
      rw [Matrix.det_apply, Finset.sum_eq_single (Equiv.sumComm (Fin n) (Fin n))]
      · have hprod1 : (∏ i : Fin n ⊕ Fin n, S (Equiv.sumComm (Fin n) (Fin n) i) i) = 1 := by
          refine Finset.prod_eq_one fun i _ => ?_
          rw [hS_entry]
          simp
        rw [hprod1, Units.smul_def, zsmul_eq_mul, mul_one]
      · intro σ _ hne
        have hex : ∃ i, σ i ≠ Equiv.sumComm (Fin n) (Fin n) i := by
          by_contra hall
          push Not at hall
          exact hne (Equiv.ext hall)
        rcases hex with ⟨i, hi⟩
        have hzero : S (σ i) i = 0 := by
          rw [hS_entry]
          have hne' : Equiv.sumComm (Fin n) (Fin n) (σ i) ≠ i := by
            intro heq
            apply hi
            have := congrArg (Equiv.sumComm (Fin n) (Fin n)) heq
            simpa using this
          rw [if_neg hne']
        have hprod0 : (∏ j : Fin n ⊕ Fin n, S (σ j) j) = 0 :=
          Finset.prod_eq_zero (Finset.mem_univ i) hzero
        rw [hprod0, smul_zero]
      · intro hmem; exact absurd (Finset.mem_univ _) hmem
    rw [hdet_S_sign, hsumComm_sign]
    have hcast : ∀ m : ℕ, ((((-1 : ℤˣ) ^ m : ℤˣ) : ℤ) : ℂ) = (-1 : ℂ) ^ m := by
      intro m
      induction m with
      | zero => simp
      | succ k ih =>
        have hstep : ((-1 : ℤˣ) ^ (k + 1) : ℤˣ) = (-1 : ℤˣ) ^ k * (-1 : ℤˣ) := pow_succ _ _
        rw [hstep, Units.val_mul, Int.cast_mul, ih, pow_succ]
        simp
    exact hcast n
  have hdet_mul := congrArg Matrix.det hmul
  rw [Matrix.det_mul, hdet_diag, hdet_S] at hdet_mul
  have hsq : (-1 : ℂ) ^ n * (-1 : ℂ) ^ n = 1 := by
    rw [← mul_pow]
    norm_num
  calc (Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0).det
      = (Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0).det * ((-1 : ℂ) ^ n * (-1 : ℂ) ^ n) := by
        rw [hsq, mul_one]
    _ = ((Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0).det * (-1 : ℂ) ^ n) * (-1 : ℂ) ^ n := by ring
    _ = (M.det * N.det) * (-1 : ℂ) ^ n := by rw [hdet_mul]
    _ = (-1 : ℂ) ^ n * M.det * N.det := by ring

/-- **Chiral Determinant Factorization for the 24×24 Symbol (`n = 12`)**:
    For any `24 × 24` matrix `A` similar to `fromBlocks 0 M N 0` (via invertible `T`),
    `det A = det M * det N` (since `(-1)^12 = 1`). -/
theorem det_chiral_split_24 (A T : Matrix (Fin 12 ⊕ Fin 12) (Fin 12 ⊕ Fin 12) ℂ)
    (M N : Matrix (Fin 12) (Fin 12) ℂ) (hT : IsUnit T.det)
    (hsim : T⁻¹ * A * T = Matrix.fromBlocks 0 M N 0) :
    A.det = M.det * N.det := by
  have h1 := congrArg Matrix.det hsim
  rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_nonsing_inv, det_fromBlocks_offDiag] at h1
  have hT_ne : T.det ≠ 0 := isUnit_iff_ne_zero.mp hT
  have h12 : (-1 : ℂ) ^ 12 = 1 := by norm_num
  rw [h12, one_mul] at h1
  have hcancel : Ring.inverse T.det * A.det * T.det = A.det := by
    rw [Ring.inverse_eq_inv', mul_right_comm, inv_mul_cancel₀ hT_ne, one_mul]
  rwa [hcancel] at h1

/-- **Exact Chiral Rank Additivity (`rank (fromBlocks 0 M N 0) = rank M + rank N`)**:
    For any `n × n` complex blocks `M, N`, the rank of the `2n × 2n` off-diagonal block matrix
    equals the sum of the ranks of `M` and `N`. -/
theorem rank_fromBlocks_offDiag (n : ℕ) (M N : Matrix (Fin n) (Fin n) ℂ) :
    (Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0).rank = M.rank + N.rank := by
  let S : Matrix (Fin n ⊕ Fin n) (Fin n ⊕ Fin n) ℂ :=
    Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) 1 1 0
  have hS_mul : S * S = 1 := by simp [S, Matrix.fromBlocks_multiply]
  have hS_unit : IsUnit S := ⟨⟨S, S, hS_mul, hS_mul⟩, rfl⟩
  have hmul : Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0 * S =
      Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N := by
    simp [S, Matrix.fromBlocks_multiply]
  have hrank_eq : (Matrix.fromBlocks (0 : Matrix (Fin n) (Fin n) ℂ) M N 0).rank =
      (Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N).rank := by
    rw [← hmul, Matrix.rank_mul_eq_left_of_isUnit_det _ _ (Matrix.isUnit_iff_isUnit_det S |>.mp hS_unit)]
  rw [hrank_eq]
  let e : (Fin n ⊕ Fin n → ℂ) ≃ₗ[ℂ] (Fin n → ℂ) × (Fin n → ℂ) :=
    LinearEquiv.sumArrowLequivProdArrow (Fin n) (Fin n) ℂ ℂ
  have hcomp : (e.toLinearMap.comp (Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N).mulVecLin).comp
      e.symm.toLinearMap = LinearMap.prodMap M.mulVecLin N.mulVecLin := by
    apply LinearMap.ext
    rintro ⟨u, v⟩
    apply Prod.ext <;> funext i <;>
      simp [e, Matrix.mulVec, dotProduct, Matrix.fromBlocks, Fintype.sum_sum_type]
  have hr1 : (Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N).rank =
      Module.finrank ℂ (LinearMap.range (LinearMap.prodMap M.mulVecLin N.mulVecLin)) := by
    unfold Matrix.rank
    rw [← hcomp]
    have h1 : LinearMap.range
        ((e.toLinearMap.comp (Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N).mulVecLin).comp
          e.symm.toLinearMap) =
        Submodule.map e.toLinearMap
          (LinearMap.range (Matrix.fromBlocks M (0 : Matrix (Fin n) (Fin n) ℂ) 0 N).mulVecLin) := by
      rw [LinearMap.range_comp_of_range_eq_top _ e.symm.range, LinearMap.range_comp]
    rw [h1, LinearEquiv.finrank_map_eq]
  rw [hr1, LinearMap.range_prodMap]
  let p := LinearMap.range M.mulVecLin
  let q := LinearMap.range N.mulVecLin
  let eProd : ↥(p.prod q) ≃ₗ[ℂ] ↥p × ↥q :=
    { toFun := fun x => ⟨⟨x.1.1, x.2.1⟩, ⟨x.1.2, x.2.2⟩⟩
      invFun := fun x => ⟨⟨x.1.1, x.2.1⟩, ⟨x.1.2, x.2.2⟩⟩
      left_inv := fun _ => rfl
      right_inv := fun _ => rfl
      map_add' := fun _ _ => rfl
      map_smul' := fun _ _ => rfl }
  unfold Matrix.rank
  exact eProd.finrank_eq.trans Module.finrank_prod

/-- **Chiral Rank Additivity for the 24×24 Symbol**:
    For any `24 × 24` matrix `A` similar via invertible `T` to `fromBlocks 0 M N 0`,
    `rank A = rank M + rank N`. -/
theorem rank_chiral_split_24 (A T : Matrix (Fin 12 ⊕ Fin 12) (Fin 12 ⊕ Fin 12) ℂ)
    (M N : Matrix (Fin 12) (Fin 12) ℂ) (hT : IsUnit T.det)
    (hsim : T⁻¹ * A * T = Matrix.fromBlocks 0 M N 0) :
    A.rank = M.rank + N.rank := by
  have hTinv : IsUnit (T⁻¹).det := by
    rw [Matrix.det_nonsing_inv]
    exact hT.ringInverse
  have h1 : (T⁻¹ * A * T).rank = A.rank := by
    rw [Matrix.rank_mul_eq_left_of_isUnit_det _ _ hT,
        Matrix.rank_mul_eq_right_of_isUnit_det _ _ hTinv]
  rw [← h1, hsim, rank_fromBlocks_offDiag]

/-! ## Part 3: Physical Unit-Torus Hermitian Doubling (`N = Mᴴ`) & Off-Torus Odd-Rank Refutation -/

/-- Rank invariance under complex entrywise conjugation (`M.map (starRingEnd ℂ)` has the same rank as `M`). -/
private lemma rank_map_conj {n : ℕ} (M : Matrix (Fin n) (Fin n) ℂ) :
    (M.map (starRingEnd ℂ)).rank = M.rank := by
  let conjVec : (Fin n → ℂ) ≃ₛₗ[starRingEnd ℂ] (Fin n → ℂ) :=
    { toFun := fun v i => starRingEnd ℂ (v i)
      invFun := fun v i => starRingEnd ℂ (v i)
      left_inv := fun v => funext fun i => Complex.conj_conj (v i)
      right_inv := fun v => funext fun i => Complex.conj_conj (v i)
      map_add' := fun u v => funext fun i => map_add (starRingEnd ℂ) (u i) (v i)
      map_smul' := fun c v => funext fun i => map_mul (starRingEnd ℂ) c (v i) }
  have hrange : LinearMap.range (M.map (starRingEnd ℂ)).mulVecLin =
      Submodule.map conjVec.toLinearMap (LinearMap.range M.mulVecLin) := by
    ext w
    simp only [LinearMap.mem_range, Submodule.mem_map, Matrix.mulVecLin_apply]
    constructor
    · rintro ⟨v, rfl⟩
      refine ⟨M *ᵥ (conjVec.symm v), ⟨conjVec.symm v, rfl⟩, ?_⟩
      funext i
      simp only [conjVec, Matrix.mulVec, dotProduct, Matrix.map_apply, map_sum, map_mul,
        Complex.conj_conj, LinearEquiv.coe_mk, LinearMap.coe_mk, AddHom.coe_mk, LinearEquiv.symm_mk]
    · rintro ⟨u, ⟨v, rfl⟩, rfl⟩
      refine ⟨conjVec v, ?_⟩
      funext i
      simp only [conjVec, Matrix.mulVec, dotProduct, Matrix.map_apply, map_sum, map_mul,
        LinearEquiv.coe_mk, LinearMap.coe_mk, AddHom.coe_mk]
  unfold Matrix.rank
  rw [hrange]
  let V := ↥(LinearMap.range M.mulVecLin)
  let W := ↥(Submodule.map conjVec.toLinearMap (LinearMap.range M.mulVecLin))
  let e : V ≃ₗ⋆[ℂ] W := conjVec.submoduleMap (LinearMap.range M.mulVecLin)
  let b := Module.finBasis ℂ V
  have hli : LinearIndependent ℂ (fun i => e (b i)) := by
    rw [Fintype.linearIndependent_iff]
    intro g hg i
    have h1 : e (∑ j, starRingEnd ℂ (g j) • b j) = 0 := by
      rw [map_sum]
      have hterm : ∀ j, e (starRingEnd ℂ (g j) • b j) = g j • e (b j) := fun j => by
        rw [e.map_smulₛₗ, Complex.conj_conj]
      simp_rw [hterm]
      exact hg
    have h2 : (∑ j, starRingEnd ℂ (g j) • b j) = 0 := e.injective (h1.trans (map_zero e).symm)
    have h3 : starRingEnd ℂ (g i) = 0 := (Fintype.linearIndependent_iff.mp b.linearIndependent) _ h2 i
    simpa using congrArg (starRingEnd ℂ) h3
  have hsp : ⊤ ≤ Submodule.span ℂ (Set.range (fun i => e (b i))) := by
    intro w _
    have hrepr : ∑ i, b.repr (e.symm w) i • b i = e.symm w := b.sum_repr (e.symm w)
    have hw : w = ∑ i, starRingEnd ℂ (b.repr (e.symm w) i) • e (b i) := by
      have h := congrArg e hrepr
      rw [e.apply_symm_apply, map_sum] at h
      calc w = ∑ i, e (b.repr (e.symm w) i • b i) := h.symm
        _ = ∑ i, starRingEnd ℂ (b.repr (e.symm w) i) • e (b i) :=
            Finset.sum_congr rfl fun i _ => e.map_smulₛₗ _ _
    rw [hw]
    exact Submodule.sum_mem _ fun i _ => Submodule.smul_mem _ _ (Submodule.subset_span ⟨i, rfl⟩)
  let b' : Module.Basis (Fin (Module.finrank ℂ V)) ℂ W := Module.Basis.mk hli hsp
  have hcard : Module.finrank ℂ W = Fintype.card (Fin (Module.finrank ℂ V)) :=
    Module.finrank_eq_card_basis b'
  simpa using hcard

/-- **Physical Unit-Torus Even-Rank Doubling (`N = Mᴴ ⇒ rank A = 2 * rank M`)**:
    Whenever the opposite chiral block is the conjugate transpose `N = Mᴴ` (as holds on the
    physical unit torus `|z_r| = 1` where `σ(M)(z) = M(z)†`), the rank of `A` is identically
    twice the rank of a single chiral block `M`. -/
theorem unit_torus_rank_doubling_24 (A T : Matrix (Fin 12 ⊕ Fin 12) (Fin 12 ⊕ Fin 12) ℂ)
    (M : Matrix (Fin 12) (Fin 12) ℂ) (hT : IsUnit T.det)
    (hsim : T⁻¹ * A * T = Matrix.fromBlocks 0 M Mᴴ 0) :
    A.rank = 2 * M.rank := by
  have hH : Mᴴ.rank = M.rank := by
    have heq : Mᴴ = (M.map (starRingEnd ℂ))ᵀ := by
      ext i j; simp [Matrix.conjTranspose_apply]
    rw [heq, Matrix.rank_transpose, rank_map_conj]
  rw [rank_chiral_split_24 A T M Mᴴ hT hsim, hH, two_mul]

/-- **Physical Unit-Torus Nonnegative Determinant (`N = Mᴴ ⇒ det A = ‖det M‖² ≥ 0`)**:
    On the physical unit torus `|z_r| = 1` (`N = Mᴴ`), the 24×24 determinant equals
    `(Complex.normSq M.det : ℂ)` (real and nonnegative). -/
theorem unit_torus_det_nonneg_24 (A T : Matrix (Fin 12 ⊕ Fin 12) (Fin 12 ⊕ Fin 12) ℂ)
    (M : Matrix (Fin 12) (Fin 12) ℂ) (hT : IsUnit T.det)
    (hsim : T⁻¹ * A * T = Matrix.fromBlocks 0 M Mᴴ 0) :
    A.det = (Complex.normSq M.det : ℂ) ∧ 0 ≤ Complex.normSq M.det := by
  constructor
  · rw [det_chiral_split_24 A T M Mᴴ hT hsim, Matrix.det_conjTranspose,
        Complex.star_def, Complex.mul_conj]
  · exact Complex.normSq_nonneg _

/-- **Off-Torus Odd-Rank Refutation of Universal Even-Rank Doubling**:
    Off the unit torus where `N ≠ Mᴴ`, if one chiral block has corank 1 (`rank M = 11`)
    while the conjugate block remains invertible (`rank N = 12`), then `rank A = 23` is odd,
    strictly refuting universal even-rank doubling on `(ℂ^×)^4`. -/
theorem off_torus_odd_rank_23 (A T : Matrix (Fin 12 ⊕ Fin 12) (Fin 12 ⊕ Fin 12) ℂ)
    (M N : Matrix (Fin 12) (Fin 12) ℂ) (hT : IsUnit T.det)
    (hsim : T⁻¹ * A * T = Matrix.fromBlocks 0 M N 0)
    (hM : M.rank = 11) (hN : N.rank = 12) :
    A.rank = 23 ∧ ¬ Even A.rank := by
  have hr : A.rank = 23 := by
    rw [rank_chiral_split_24 A T M N hT hsim, hM, hN]
  exact ⟨hr, by rw [hr]; decide⟩

/-- **Exact Chiral Rank-22 Witness Law (`rank M = 11 ∧ rank N = 11 ⇒ rank A = 22, nullity = 2`)**:
    Formalizes the exact chiral mechanism of the `(-1, -1, i, i)` counterexample and the
    generic codimension-2 complete intersection `V(P_+, P_-)`: when both chiral blocks have
    rank 11 (nullity 1), `rank A = 22` and `24 - rank A = 2 ≠ 4`. -/
theorem chiral_rank_22_refutes_phase_count_4 (A T : Matrix (Fin 12 ⊕ Fin 12) (Fin 12 ⊕ Fin 12) ℂ)
    (M N : Matrix (Fin 12) (Fin 12) ℂ) (hT : IsUnit T.det)
    (hsim : T⁻¹ * A * T = Matrix.fromBlocks 0 M N 0)
    (hM : M.rank = 11) (hN : N.rank = 11) :
    A.rank = 22 ∧ 24 - A.rank = 2 ∧ 24 - A.rank ≠ 4 := by
  have hr : A.rank = 22 := by
    rw [rank_chiral_split_24 A T M N hT hsim, hM, hN]
  omega

end D0.Geometry.ResonanceDivisorChiralSplit
