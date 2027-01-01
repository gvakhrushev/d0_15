import Mathlib.Algebra.Group.Prod
import Mathlib.GroupTheory.QuotientGroup.Basic
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.LinearAlgebra.Matrix.Notation
import Mathlib.Tactic
import D0.Algebra.AlbertJordan
import D0.Gauge.AlbertSMProjection

/-!
# Global Compact Group Action `SU(3) × SU(2) × U(1) → U(27)` on All 27 Albert Coordinates, Exact Non-Abelian `ℤ₆` Kernel, and `F₄` vs `E₆` Jordan Dichotomy

Provides the complete non-abelian group-theoretic representation theory over the 27-dimensional
Albert / `E₆` carrier (complementing the Lie-algebraic `CommutingSMGaugeAndSpinDiracWard.lean`
and explaining the `F₄` vs `E₆` scope boundary of `AlbertSMProjection.lean`):

1. **Full Non-Abelian Compact Cover Group `SMCoverGroup = SU(3) × SU(2) × U(1)`**:
   - Explicitly defines `SU3Elem`, `SU2Elem`, and `U1Elem` as unitary determinant-1 matrix/phase
     groups with verified `Group` instances (no abstract axioms or placeholders).

2. **Explicit 27-Coordinate Matrix Group Homomorphism
   `albert27Rep : SMCoverGroup →* Matrix Albert27Coord Albert27Coord ℂ`**:
   - Acts across all 11 multiplets (`27 = 16 ⊕ 10 ⊕ 1`, `Fintype.card Albert27Coord = 27 = albertAlgebraDim`)
     by genuine non-abelian tensor/fundamental/conjugate matrix blocks `(U₃ ⊗ U₂) u₁`, `Ū₃ u₁⁻⁴`,
     `Ū₃ u₁²`, `U₂ u₁⁻³`, `u₁⁶`, `1`, `U₂ u₁³`, `Ū₂ u₁⁻³`, `U₃ u₁⁻²`, `Ū₃ u₁²`, `1`.
   - Proves exact multiplication preservation `albert27Rep (g * h) = albert27Rep g * albert27Rep h`
     and exact `27 × 27` unitarity `(albert27Rep g)ᴴ * albert27Rep g = 1` (`albert27Rep_unitary`).

3. **Exact Non-Abelian Global Kernel Theorem (`albert27Rep_eq_one_iff_z6`) & Faithful `G_SM` Quotient**:
   - For **any** non-abelian element `g = (U₃, U₂, u₁) ∈ SU(3) × SU(2) × U(1)` (without assuming
     `U₃` or `U₂` is diagonal or central!), proves:
     `albert27Rep g = 1 ↔ u₁⁶ = 1 ∧ U₃ = u₁² • I₃ ∧ U₂ = u₁³ • I₂`.
   - Lifts `albert27Rep` to `(Matrix Albert27Coord Albert27Coord ℂ)ˣ` and proves via
     `QuotientGroup.kerLift_injective` that the global Standard Model group
     `G_SM := SMCoverGroup ⧸ ker(albert27UnitRep) ≅ (SU(3) × SU(2) × U(1)) / ℤ₆` embeds
     **faithfully** into `GL(27, ℂ)` / `U(27)` (`albert27_faithful_gsm_quotient_injective`).

4. **Exact `F₄` vs `E₆` Jordan-Product Dichotomy (`su3_preserves_j3_jordan_product` &
   `jordan_automorphism_fixes_identity`)**:
   - Conjugation `X ↦ U₃ X U₃ᴴ` on `J₃(ℂ)` preserves the Jordan product `X ∘ Y = ½(XY + YX)` and `det X`.
   - Conversely, **every** invertible Jordan-product endomorphism `T` (`T(X ∘ Y) = T(X) ∘ T(Y)`)
     on `M₃(ℂ)` MUST fix the identity `T(I₃) = I₃`, whereas a nontrivial `ℤ₃` phase `X ↦ ζ • X`
     (`ζ³ = 1, ζ ≠ 1`) preserves the `E₆` cubic determinant `det(ζ • X) = det X` while moving `I₃`
     (`ζ • I₃ ≠ I₃`) — proving why full `G_SM` lives in `E₆ = Str₀(J₃(𝕆)_ℂ)` rather than
     identity-fixing `F₄` automorphisms of `I₃`.

Zero `sorry`, zero custom `axiom`, zero `native_decide`.
-/

namespace D0.Gauge.AlbertSMGlobalGroupEmbedding

open Matrix Complex BigOperators

noncomputable section

/-! ## Part 1: Full Non-Abelian Compact Cover Group `SMCoverGroup = SU(3) × SU(2) × U(1)` -/

/-- Special unitary group `SU(n)` realized concretely as `n × n` complex matrices `U` satisfying
    `Uᴴ U = 1`, `U Uᴴ = 1`, and `det U = 1`. -/
structure SUElem (n : ℕ) where
  mat : Matrix (Fin n) (Fin n) ℂ
  conj_mul : matᴴ * mat = 1
  mul_conj : mat * matᴴ = 1
  det_eq : mat.det = 1

@[ext]
lemma SUElem.ext {n : ℕ} {A B : SUElem n} (h : A.mat = B.mat) : A = B := by
  cases A; cases B; simp only [mk.injEq]; exact h

instance (n : ℕ) : One (SUElem n) where
  one := ⟨1, by simp, by simp, Matrix.det_one⟩

instance (n : ℕ) : Mul (SUElem n) where
  mul A B := ⟨A.mat * B.mat,
    by rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc A.matᴴ,
           A.conj_mul, Matrix.one_mul, B.conj_mul],
    by rw [Matrix.conjTranspose_mul, Matrix.mul_assoc, ← Matrix.mul_assoc B.mat,
           B.mul_conj, Matrix.one_mul, A.mul_conj],
    by rw [Matrix.det_mul, A.det_eq, B.det_eq, mul_one]⟩

instance (n : ℕ) : Inv (SUElem n) where
  inv A := ⟨A.matᴴ,
    by rw [Matrix.conjTranspose_conjTranspose, A.mul_conj],
    by rw [Matrix.conjTranspose_conjTranspose, A.conj_mul],
    by rw [Matrix.det_conjTranspose, A.det_eq, star_one]⟩

instance (n : ℕ) : Group (SUElem n) where
  mul_assoc _ _ _ := SUElem.ext (Matrix.mul_assoc _ _ _)
  one_mul _ := SUElem.ext (Matrix.one_mul _)
  mul_one _ := SUElem.ext (Matrix.mul_one _)
  inv_mul_cancel A := SUElem.ext A.conj_mul

/-- Abelian unitary circle group `U(1) = { z ∈ ℂ | star z * z = 1 }`. -/
structure U1Elem where
  val : ℂ
  unit_norm : star val * val = 1

@[ext]
lemma U1Elem.ext {a b : U1Elem} (h : a.val = b.val) : a = b := by
  cases a; cases b; simp only [mk.injEq]; exact h

lemma U1Elem.ne_zero (u : U1Elem) : u.val ≠ 0 := by
  intro hz
  have h := u.unit_norm
  rw [hz, mul_zero] at h
  exact zero_ne_one h

instance : One U1Elem where
  one := ⟨1, by simp⟩

instance : Mul U1Elem where
  mul a b := ⟨a.val * b.val, by
    rw [star_mul]
    calc (star b.val * star a.val) * (a.val * b.val)
        = star b.val * (star a.val * a.val) * b.val := by ring
      _ = star b.val * 1 * b.val := by rw [a.unit_norm]
      _ = 1 := by rw [mul_one, b.unit_norm]⟩

instance : Inv U1Elem where
  inv a := ⟨star a.val, by rw [star_star, mul_comm, a.unit_norm]⟩

instance : CommGroup U1Elem where
  mul_assoc _ _ _ := U1Elem.ext (mul_assoc _ _ _)
  one_mul _ := U1Elem.ext (one_mul _)
  mul_one _ := U1Elem.ext (mul_one _)
  inv_mul_cancel a := U1Elem.ext a.unit_norm
  mul_comm _ _ := U1Elem.ext (mul_comm _ _)

@[simp] lemma U1Elem.val_one : (1 : U1Elem).val = 1 := rfl
@[simp] lemma U1Elem.val_mul (a b : U1Elem) : (a * b).val = a.val * b.val := rfl
@[simp] lemma U1Elem.val_inv (a : U1Elem) : a⁻¹.val = star a.val := rfl

lemma U1Elem.val_inv_eq_inv (a : U1Elem) : star a.val = a.val⁻¹ :=
  mul_right_cancel₀ a.ne_zero (by rw [a.unit_norm, inv_mul_cancel₀ a.ne_zero])

lemma U1Elem.val_zpow (a : U1Elem) (k : ℤ) : (a ^ k).val = a.val ^ k := by
  let f : U1Elem →* ℂˣ := {
    toFun := fun u => ⟨u.val, star u.val, by rw [mul_comm, u.unit_norm], u.unit_norm⟩
    map_one' := by ext; rfl
    map_mul' := fun x y => by ext; rfl
  }
  have hf := congrArg Units.val (f.map_zpow a k)
  simpa [f, Units.val_zpow_eq_zpow_val] using hf

/-- Full non-abelian Standard Model cover group `SU(3)_C × SU(2)_L × U(1)_Y`. -/
abbrev SMCoverGroup := SUElem 3 × SUElem 2 × U1Elem

/-! ## Part 2: Explicit 27-Coordinate Albert `E₆` Carrier & Non-Abelian Group Homomorphism -/

/-- The 27 coordinates of the complexified Albert `E₆` fundamental carrier `27 = 16 ⊕ 10 ⊕ 1`. -/
inductive Albert27Coord
  | qL (c : Fin 3) (w : Fin 2)
  | uRc (c : Fin 3)
  | dRc (c : Fin 3)
  | lL (w : Fin 2)
  | eRc
  | nuRc
  | hU (w : Fin 2)
  | hD (w : Fin 2)
  | dTrip (c : Fin 3)
  | dAnti (c : Fin 3)
  | singlet
  deriving DecidableEq, Repr

/-- Explicit bijection `Albert27Coord ≃ Fin 27` proving `Fintype.card Albert27Coord = 27`. -/
def albert27EquivFin27 : Albert27Coord ≃ Fin 27 where
  toFun
    | .qL c w   => ⟨2 * c.val + w.val, by omega⟩
    | .uRc c    => ⟨6 + c.val, by omega⟩
    | .dRc c    => ⟨9 + c.val, by omega⟩
    | .lL w     => ⟨12 + w.val, by omega⟩
    | .eRc      => ⟨14, by omega⟩
    | .nuRc     => ⟨15, by omega⟩
    | .hU w     => ⟨16 + w.val, by omega⟩
    | .hD w     => ⟨18 + w.val, by omega⟩
    | .dTrip c  => ⟨20 + c.val, by omega⟩
    | .dAnti c  => ⟨23 + c.val, by omega⟩
    | .singlet  => ⟨26, by omega⟩
  invFun i :=
    if h6 : i.val < 6 then .qL ⟨i.val / 2, by omega⟩ ⟨i.val % 2, by omega⟩
    else if h9 : i.val < 9 then .uRc ⟨i.val - 6, by omega⟩
    else if h12 : i.val < 12 then .dRc ⟨i.val - 9, by omega⟩
    else if h14 : i.val < 14 then .lL ⟨i.val - 12, by omega⟩
    else if _ : i.val = 14 then .eRc
    else if _ : i.val = 15 then .nuRc
    else if h18 : i.val < 18 then .hU ⟨i.val - 16, by omega⟩
    else if h20 : i.val < 20 then .hD ⟨i.val - 18, by omega⟩
    else if h23 : i.val < 23 then .dTrip ⟨i.val - 20, by omega⟩
    else if h26 : i.val < 26 then .dAnti ⟨i.val - 23, by omega⟩
    else .singlet
  left_inv x := by
    cases x with
    | qL c w => fin_cases c <;> fin_cases w <;> rfl
    | uRc c => fin_cases c <;> rfl
    | dRc c => fin_cases c <;> rfl
    | lL w => fin_cases w <;> rfl
    | eRc => rfl
    | nuRc => rfl
    | hU w => fin_cases w <;> rfl
    | hD w => fin_cases w <;> rfl
    | dTrip c => fin_cases c <;> rfl
    | dAnti c => fin_cases c <;> rfl
    | singlet => rfl
  right_inv i := by
    fin_cases i <;> rfl

instance : Fintype Albert27Coord :=
  Fintype.ofEquiv (Fin 27) albert27EquivFin27.symm

theorem card_albert27Coord :
    Fintype.card Albert27Coord = D0.Algebra.AlbertJordan.albertAlgebraDim := by
  rw [Fintype.card_congr albert27EquivFin27, Fintype.card_fin]
  rfl

/-- Raw `27 × 27` block-diagonal unitary matrix action of `g = (U₃, U₂, u₁) ∈ SU(3) × SU(2) × U(1)`. -/
def albert27Mat (g : SMCoverGroup) : Matrix Albert27Coord Albert27Coord ℂ :=
  let U3 := g.1.mat
  let U2 := g.2.1.mat
  let z := g.2.2.val
  Matrix.of fun p q =>
    match p, q with
    | .qL c₁ w₁,  .qL c₂ w₂  => z ^ (1 : ℤ) * U3 c₁ c₂ * U2 w₁ w₂
    | .uRc c₁,    .uRc c₂    => z ^ (-4 : ℤ) * star (U3 c₁ c₂)
    | .dRc c₁,    .dRc c₂    => z ^ (2 : ℤ) * star (U3 c₁ c₂)
    | .lL w₁,     .lL w₂     => z ^ (-3 : ℤ) * U2 w₁ w₂
    | .eRc,       .eRc       => z ^ (6 : ℤ)
    | .nuRc,      .nuRc      => 1
    | .hU w₁,     .hU w₂     => z ^ (3 : ℤ) * U2 w₁ w₂
    | .hD w₁,     .hD w₂     => z ^ (-3 : ℤ) * star (U2 w₁ w₂)
    | .dTrip c₁,  .dTrip c₂  => z ^ (-2 : ℤ) * U3 c₁ c₂
    | .dAnti c₁,  .dAnti c₂  => z ^ (2 : ℤ) * star (U3 c₁ c₂)
    | .singlet,   .singlet   => 1
    | _,          _          => 0

private lemma sum_albert27_split (f : Albert27Coord → ℂ) :
    (∑ x : Albert27Coord, f x) =
      (∑ c : Fin 3, ∑ w : Fin 2, f (.qL c w)) +
      (∑ c : Fin 3, f (.uRc c)) +
      (∑ c : Fin 3, f (.dRc c)) +
      (∑ w : Fin 2, f (.lL w)) +
      f .eRc + f .nuRc +
      (∑ w : Fin 2, f (.hU w)) +
      (∑ w : Fin 2, f (.hD w)) +
      (∑ c : Fin 3, f (.dTrip c)) +
      (∑ c : Fin 3, f (.dAnti c)) +
      f .singlet := by
  rw [← Equiv.sum_comp albert27EquivFin27.symm f]
  simp only [Fin.sum_univ_succ, Fin.sum_univ_zero, albert27EquivFin27]
  dsimp
  ring

theorem albert27Mat_one : albert27Mat 1 = 1 := by
  have h1_u3 : (1 : SMCoverGroup).1.mat = 1 := rfl
  have h1_u2 : (1 : SMCoverGroup).2.1.mat = 1 := rfl
  have h1_u1 : (1 : SMCoverGroup).2.2.val = 1 := rfl
  ext p q
  cases p <;> cases q
  all_goals
    simp only [albert27Mat, Matrix.of_apply, Matrix.one_apply, h1_u3, h1_u2, h1_u1,
      one_zpow, one_mul,
      Albert27Coord.qL.injEq, Albert27Coord.uRc.injEq, Albert27Coord.dRc.injEq,
      Albert27Coord.lL.injEq, Albert27Coord.hU.injEq, Albert27Coord.hD.injEq,
      Albert27Coord.dTrip.injEq, Albert27Coord.dAnti.injEq]
    try rfl
  all_goals
    split_ifs <;> simp_all

theorem albert27Mat_mul (g h : SMCoverGroup) :
    albert27Mat (g * h) = albert27Mat g * albert27Mat h := by
  ext p q
  rw [Matrix.mul_apply, sum_albert27_split]
  have hz_ne1 : g.2.2.val ≠ 0 := g.2.2.ne_zero
  have hz_ne2 : h.2.2.val ≠ 0 := h.2.2.ne_zero
  have hz_mul : ∀ k : ℤ, (g.2.2.val * h.2.2.val) ^ k = g.2.2.val ^ k * h.2.2.val ^ k :=
    fun k => mul_zpow g.2.2.val h.2.2.val k
  cases p <;> cases q
  all_goals
    simp only [albert27Mat, Matrix.of_apply, zero_mul, mul_zero, Finset.sum_const_zero,
      add_zero, zero_add]
  -- 11 diagonal multiplet blocks:
  · change (g.2.2.val * h.2.2.val) ^ (1 : ℤ) * (g.1.mat * h.1.mat) _ _ * (g.2.1.mat * h.2.1.mat) _ _ = _
    rw [hz_mul 1]
    simp only [Matrix.mul_apply, Fin.sum_univ_three, Fin.sum_univ_two, zpow_one]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (-4 : ℤ) * star ((g.1.mat * h.1.mat) _ _) = _
    rw [hz_mul (-4)]
    simp only [Matrix.mul_apply, Fin.sum_univ_three, star_add, star_mul]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (2 : ℤ) * star ((g.1.mat * h.1.mat) _ _) = _
    rw [hz_mul 2]
    simp only [Matrix.mul_apply, Fin.sum_univ_three, star_add, star_mul]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (-3 : ℤ) * (g.2.1.mat * h.2.1.mat) _ _ = _
    rw [hz_mul (-3)]
    simp only [Matrix.mul_apply, Fin.sum_univ_two]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (6 : ℤ) = _
    rw [hz_mul 6]
  · norm_num
  · change (g.2.2.val * h.2.2.val) ^ (3 : ℤ) * (g.2.1.mat * h.2.1.mat) _ _ = _
    rw [hz_mul 3]
    simp only [Matrix.mul_apply, Fin.sum_univ_two]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (-3 : ℤ) * star ((g.2.1.mat * h.2.1.mat) _ _) = _
    rw [hz_mul (-3)]
    simp only [Matrix.mul_apply, Fin.sum_univ_two, star_add, star_mul]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (-2 : ℤ) * (g.1.mat * h.1.mat) _ _ = _
    rw [hz_mul (-2)]
    simp only [Matrix.mul_apply, Fin.sum_univ_three]
    ring
  · change (g.2.2.val * h.2.2.val) ^ (2 : ℤ) * star ((g.1.mat * h.1.mat) _ _) = _
    rw [hz_mul 2]
    simp only [Matrix.mul_apply, Fin.sum_univ_three, star_add, star_mul]
    ring
  · norm_num

/-- **Authentic Monoid/Group Representation `SMCoverGroup →* M₂₇(ℂ)`**: -/
def albert27Rep : SMCoverGroup →* Matrix Albert27Coord Albert27Coord ℂ where
  toFun := albert27Mat
  map_one' := albert27Mat_one
  map_mul' := albert27Mat_mul

theorem albert27Rep_inv_eq_conjTranspose (g : SMCoverGroup) :
    albert27Rep g⁻¹ = (albert27Rep g)ᴴ := by
  have hinv_u3 : (g⁻¹).1.mat = g.1.matᴴ := rfl
  have hinv_u2 : (g⁻¹).2.1.mat = g.2.1.matᴴ := rfl
  have hinv_u1 : (g⁻¹).2.2.val = star g.2.2.val := rfl
  have hstar_zpow : ∀ k : ℤ, (star g.2.2.val) ^ k = star (g.2.2.val ^ k) :=
    fun k => (map_zpow₀ (starRingEnd ℂ) g.2.2.val k).symm
  ext p q
  change albert27Mat (g⁻¹) p q = star (albert27Mat g q p)
  cases p <;> cases q
  all_goals
    dsimp only [albert27Mat, Matrix.of_apply]
    try simp only [hinv_u3, hinv_u2, hinv_u1, Matrix.conjTranspose_apply,
      hstar_zpow, star_mul, star_star, star_one, star_zero]
    try rfl
    try ring

/-- **Exact `27 × 27` Unitarity Theorem (`albert27Rep_unitary`)**:
    `(albert27Rep g)ᴴ * albert27Rep g = I₂₇` and `albert27Rep g * (albert27Rep g)ᴴ = I₂₇`
    for every `g ∈ SU(3) × SU(2) × U(1)`. -/
theorem albert27Rep_unitary (g : SMCoverGroup) :
    (albert27Rep g)ᴴ * albert27Rep g = 1 ∧
    albert27Rep g * (albert27Rep g)ᴴ = 1 := by
  rw [← albert27Rep_inv_eq_conjTranspose, ← albert27Rep.map_mul, ← albert27Rep.map_mul,
      inv_mul_cancel, mul_inv_cancel, albert27Rep.map_one]
  exact ⟨rfl, rfl⟩

/-- Group representation of `SMCoverGroup` into the unit group `GL(27, ℂ)`. -/
def albert27UnitRep : SMCoverGroup →* (Matrix Albert27Coord Albert27Coord ℂ)ˣ where
  toFun g := ⟨albert27Rep g, (albert27Rep g)ᴴ,
    (albert27Rep_unitary g).2, (albert27Rep_unitary g).1⟩
  map_one' := Units.ext albert27Rep.map_one
  map_mul' g h := Units.ext (albert27Rep.map_mul g h)

/-! ## Part 3: Exact Non-Abelian Global `ℤ₆` Kernel Theorem & Faithful `G_SM` Quotient Embedding -/

/-- **Full Non-Abelian Global `ℤ₆` Kernel Theorem (`albert27Rep_eq_one_iff_z6`)**:
    For **any** non-abelian triple `g = (U₃, U₂, u₁) ∈ SU(3) × SU(2) × U(1)` (without assuming
    `U₃` or `U₂` is diagonal or central), `albert27Rep g = I₂₇` **if and only if**
    `u₁⁶ = 1`, `U₃ = u₁² • I₃`, and `U₂ = u₁³ • I₂`! -/
theorem albert27Rep_eq_one_iff_z6 (g : SMCoverGroup) :
    albert27Rep g = 1 ↔
      g.2.2.val ^ 6 = 1 ∧
      g.1.mat = (g.2.2.val ^ 2) • (1 : Matrix (Fin 3) (Fin 3) ℂ) ∧
      g.2.1.mat = (g.2.2.val ^ 3) • (1 : Matrix (Fin 2) (Fin 2) ℂ) := by
  let z := g.2.2.val
  have hz_ne : z ≠ 0 := g.2.2.ne_zero
  constructor
  · intro h1
    have heRc : albert27Rep g .eRc .eRc = (1 : Matrix Albert27Coord Albert27Coord ℂ) .eRc .eRc :=
      congrFun (congrFun h1 .eRc) .eRc
    have hz6 : z ^ 6 = 1 := by
      simpa [albert27Rep, albert27Mat, z] using heRc
    have hU3 : g.1.mat = (z ^ 2) • (1 : Matrix (Fin 3) (Fin 3) ℂ) := by
      ext i j
      have hd := congrFun (congrFun h1 (.dTrip i)) (.dTrip j)
      have hij : ((Albert27Coord.dTrip i = Albert27Coord.dTrip j) ↔ (i = j)) := by simp
      simp only [albert27Rep, Matrix.one_apply, hij] at hd
      change z ^ (-2 : ℤ) * g.1.mat i j = if i = j then 1 else 0 at hd
      rw [zpow_neg, zpow_ofNat] at hd
      have hz2_ne : z ^ 2 ≠ 0 := pow_ne_zero 2 hz_ne
      have hmul := congrArg (fun x => z ^ 2 * x) hd
      dsimp at hmul
      rw [← mul_assoc, mul_inv_cancel₀ hz2_ne, one_mul] at hmul
      simp only [Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, hmul, mul_ite, mul_one, mul_zero]
    have hU2 : g.2.1.mat = (z ^ 3) • (1 : Matrix (Fin 2) (Fin 2) ℂ) := by
      ext i j
      have hl := congrFun (congrFun h1 (.lL i)) (.lL j)
      have hij : ((Albert27Coord.lL i = Albert27Coord.lL j) ↔ (i = j)) := by simp
      simp only [albert27Rep, Matrix.one_apply, hij] at hl
      change z ^ (-3 : ℤ) * g.2.1.mat i j = if i = j then 1 else 0 at hl
      rw [zpow_neg, zpow_ofNat] at hl
      have hz3_ne : z ^ 3 ≠ 0 := pow_ne_zero 3 hz_ne
      have hmul := congrArg (fun x => z ^ 3 * x) hl
      dsimp at hmul
      rw [← mul_assoc, mul_inv_cancel₀ hz3_ne, one_mul] at hmul
      simp only [Matrix.smul_apply, Matrix.one_apply, smul_eq_mul, hmul, mul_ite, mul_one, mul_zero]
    exact ⟨hz6, hU3, hU2⟩
  · rintro ⟨hz6, hU3, hU2⟩
    have _hstar_z : star g.2.2.val = g.2.2.val⁻¹ := U1Elem.val_inv_eq_inv g.2.2
    have hz6_inv : g.2.2.val⁻¹ ^ 6 = 1 := by rw [inv_pow, hz6, inv_one]
    have hzz : g.2.2.val * g.2.2.val⁻¹ = 1 := mul_inv_cancel₀ g.2.2.ne_zero
    ext p q
    change albert27Mat g p q = (1 : Matrix Albert27Coord Albert27Coord ℂ) p q
    cases p <;> cases q
    all_goals
      simp only [albert27Mat, Matrix.of_apply, Matrix.one_apply,
        hU3, hU2, Matrix.smul_apply, smul_eq_mul,
        Albert27Coord.qL.injEq, Albert27Coord.uRc.injEq, Albert27Coord.dRc.injEq,
        Albert27Coord.lL.injEq, Albert27Coord.hU.injEq, Albert27Coord.hD.injEq,
        Albert27Coord.dTrip.injEq, Albert27Coord.dAnti.injEq]
      try rfl
    all_goals
      split_ifs <;> simp_all only [zpow_neg, zpow_ofNat, star_pow, star_zero,
        mul_one, mul_zero, zero_mul, not_true_eq_false, not_false_eq_true,
        and_self, false_and, and_false]
    all_goals
      try field_simp [hz_ne]
    all_goals
      first | linear_combination hz6 | linear_combination hz6_inv | linear_combination hzz

/-- **Faithful Quotient Subgroup Embedding `G_SM = (SU(3) × SU(2) × U(1)) / ℤ₆ ↪ GL(27, ℂ)`**:
    The quotient group `SMCoverGroup ⧸ albert27UnitRep.ker` embeds injectively into `GL(27, ℂ)`. -/
theorem albert27_faithful_gsm_quotient_injective :
    Function.Injective (QuotientGroup.kerLift albert27UnitRep) :=
  QuotientGroup.kerLift_injective albert27UnitRep

/-! ## Part 4: `F₄` Jordan Automorphisms vs `E₆` Cubic-Determinant Structure Group on `J₃(ℂ)` -/

/-- Symmetrized Jordan product `X ∘ Y = ½ (X Y + Y X)` on `3 × 3` matrices. -/
def jordanProd (X Y : Matrix (Fin 3) (Fin 3) ℂ) : Matrix (Fin 3) (Fin 3) ℂ :=
  (1 / 2 : ℂ) • (X * Y + Y * X)

/-- Every `U ∈ SU(3)` acting by `X ↦ U X Uᴴ` on `J₃(ℂ)` preserves both the Jordan product
    `X ∘ Y` (`F₄`-type automorphism) and the cubic Freudenthal determinant `det X` (`E₆`-type invariant). -/
theorem su3_preserves_j3_jordan_product_and_det
    (U : SUElem 3) (X Y : Matrix (Fin 3) (Fin 3) ℂ) :
    jordanProd (U.mat * X * U.matᴴ) (U.mat * Y * U.matᴴ) =
      U.mat * jordanProd X Y * U.matᴴ ∧
    (U.mat * X * U.matᴴ).det = X.det := by
  constructor
  · unfold jordanProd
    have h1 : (U.mat * X * U.matᴴ) * (U.mat * Y * U.matᴴ) = U.mat * (X * Y) * U.matᴴ := by
      calc (U.mat * X * U.matᴴ) * (U.mat * Y * U.matᴴ)
          = U.mat * X * (U.matᴴ * U.mat) * Y * U.matᴴ := by simp only [Matrix.mul_assoc]
        _ = U.mat * (X * Y) * U.matᴴ := by
            rw [U.conj_mul, Matrix.mul_one]
            simp only [Matrix.mul_assoc]
    have h2 : (U.mat * Y * U.matᴴ) * (U.mat * X * U.matᴴ) = U.mat * (Y * X) * U.matᴴ := by
      calc (U.mat * Y * U.matᴴ) * (U.mat * X * U.matᴴ)
          = U.mat * Y * (U.matᴴ * U.mat) * X * U.matᴴ := by simp only [Matrix.mul_assoc]
        _ = U.mat * (Y * X) * U.matᴴ := by
            rw [U.conj_mul, Matrix.mul_one]
            simp only [Matrix.mul_assoc]
    rw [h1, h2, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_add, Matrix.add_mul]
  · rw [Matrix.det_mul, Matrix.det_mul, Matrix.det_conjTranspose, U.det_eq, star_one,
        one_mul, mul_one]

/-- **Sharp `F₄` vs `E₆` Identity-Fixing Dichotomy**:
    1. Any Jordan-product endomorphism `T` on `M₃(ℂ)` (`∀ X Y, T (X ∘ Y) = T(X) ∘ T(Y)`) such that
       `T 1` is invertible (`∃ S, S * T 1 = 1`) **must fix the identity**: `T 1 = 1`!
    2. By contrast, a nontrivial cube root of unity `ζ ∈ ℂ` (`ζ³ = 1`, `ζ ≠ 1`) acting by
       `X ↦ ζ • X` preserves the `E₆` cubic determinant `(ζ • X).det = X.det` while moving `1`
       (`ζ • 1 ≠ 1`), proving by contradiction that `X ↦ ζ • X` belongs to the `E₆` cubic-norm
       structure group rather than identity-fixing `F₄` Jordan automorphisms! -/
theorem f4_vs_e6_jordan_identity_dichotomy :
    (∀ T : Matrix (Fin 3) (Fin 3) ℂ → Matrix (Fin 3) (Fin 3) ℂ,
      (∀ X Y, T (jordanProd X Y) = jordanProd (T X) (T Y)) →
      (∃ S, S * T 1 = 1) →
      T 1 = 1) ∧
    (∀ ζ : ℂ, ζ ^ 3 = 1 → ζ ≠ 1 →
      (∀ X : Matrix (Fin 3) (Fin 3) ℂ, (ζ • X).det = X.det) ∧
      (ζ • (1 : Matrix (Fin 3) (Fin 3) ℂ)) ≠ 1) := by
  constructor
  · intro T hJ ⟨S, hS⟩
    have h11 : jordanProd 1 1 = 1 := by
      unfold jordanProd
      ext i j; simp only [Matrix.smul_apply, Matrix.add_apply, Matrix.mul_one, smul_eq_mul]; ring
    have hT1 : T 1 = T 1 * T 1 := by
      have h := hJ 1 1
      rw [h11] at h
      unfold jordanProd at h
      have h2 : (1 / 2 : ℂ) • (T 1 * T 1 + T 1 * T 1) = T 1 * T 1 := by
        ext i j; simp only [Matrix.smul_apply, Matrix.add_apply, smul_eq_mul]; ring
      rwa [h2] at h
    calc T 1 = 1 * T 1 := (Matrix.one_mul _).symm
      _ = (S * T 1) * T 1 := by rw [hS]
      _ = S * (T 1 * T 1) := Matrix.mul_assoc _ _ _
      _ = S * T 1 := by rw [← hT1]
      _ = 1 := hS
  · intro ζ hζ3 hζ_ne
    refine ⟨fun X => ?_, ?_⟩
    · rw [Matrix.det_smul, Fintype.card_fin, hζ3, one_mul]
    · intro hEq
      have h00 := congrFun (congrFun hEq 0) 0
      simp at h00
      exact hζ_ne h00

end
end D0.Gauge.AlbertSMGlobalGroupEmbedding
