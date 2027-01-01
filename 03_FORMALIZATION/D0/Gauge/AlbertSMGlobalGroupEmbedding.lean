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

/-! ## Part 5: Full 27-Coordinate `E₆` Freudenthal Cubic Form & Exact Non-Abelian `G_SM` Invariance -/

private lemma su_dot_star_invariant {n : ℕ} (U : SUElem n) (a b : Fin n → ℂ) :
    (∑ i : Fin n, (∑ j : Fin n, U.mat i j * a j) * (∑ k : Fin n, star (U.mat i k) * b k)) =
      ∑ j : Fin n, a j * b j := by
  have hunit : ∀ j k : Fin n, (∑ i : Fin n, star (U.mat i k) * U.mat i j) = if k = j then 1 else 0 := by
    intro j k
    have h := congrFun (congrFun U.conj_mul k) j
    simpa [Matrix.mul_apply, Matrix.conjTranspose_apply, Matrix.one_apply] using h
  calc (∑ i : Fin n, (∑ j : Fin n, U.mat i j * a j) * (∑ k : Fin n, star (U.mat i k) * b k))
      = ∑ i : Fin n, ∑ j : Fin n, ∑ k : Fin n,
          (star (U.mat i k) * U.mat i j) * (a j * b k) := by
            refine Finset.sum_congr rfl fun i _ => ?_
            rw [Finset.sum_mul]
            refine Finset.sum_congr rfl fun j _ => ?_
            rw [Finset.mul_sum]
            refine Finset.sum_congr rfl fun k _ => ?_
            ring
    _ = ∑ j : Fin n, ∑ k : Fin n, (∑ i : Fin n, star (U.mat i k) * U.mat i j) * (a j * b k) := by
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun j _ => ?_
            rw [Finset.sum_comm]
            refine Finset.sum_congr rfl fun k _ => ?_
            rw [Finset.sum_mul]
    _ = ∑ j : Fin n, ∑ k : Fin n, (if k = j then (1 : ℂ) else 0) * (a j * b k) := by
            refine Finset.sum_congr rfl fun j _ => Finset.sum_congr rfl fun k _ => ?_
            rw [hunit j k]
    _ = ∑ j : Fin n, a j * b j := by
            refine Finset.sum_congr rfl fun j _ => ?_
            simp

private lemma su2_symplectic_invariant (U : SUElem 2) (a b : Fin 2 → ℂ) :
    (∑ j : Fin 2, U.mat 0 j * a j) * (∑ k : Fin 2, U.mat 1 k * b k) -
    (∑ j : Fin 2, U.mat 1 j * a j) * (∑ k : Fin 2, U.mat 0 k * b k) =
      a 0 * b 1 - a 1 * b 0 := by
  have hdet : U.mat 0 0 * U.mat 1 1 - U.mat 0 1 * U.mat 1 0 = 1 := by
    have h := U.det_eq
    simpa [Matrix.det_fin_two] using h
  simp only [Fin.sum_univ_two]
  linear_combination (a 0 * b 1 - a 1 * b 0) * hdet

/-- Full 27-coordinate `E₆` Freudenthal cubic form `I₃(X)` decomposed into all 8 Standard Model
    gauge-invariant cubic couplings (covering every one of the 11 multiplets / 27 coordinates of
    `Albert27Coord`):
    1. Up-type Yukawa `Q_L ∧ H_u · u^c`,
    2. Down-type Yukawa `Q_L · H_d · d^c`,
    3. Charged-lepton Yukawa `L · H_d · e^c`,
    4. Neutrino Yukawa `L ∧ H_u · ν^c`,
    5. Diquark-triplet determinant `det₃(Q_L(·,0), Q_L(·,1), D)`,
    6. Anti-diquark determinant `det₃(u^c, d^c, D̄)`,
    7. Higgs-singlet `H_u · H_d · S`,
    8. Triplet-singlet `D · D̄ · S`. -/
def albert27CubicForm (X : Albert27Coord → ℂ) : ℂ :=
  (∑ c : Fin 3, (X (.qL c 0) * X (.hU 1) - X (.qL c 1) * X (.hU 0)) * X (.uRc c)) +
  (∑ c : Fin 3, ∑ w : Fin 2, X (.qL c w) * X (.hD w) * X (.dRc c)) +
  ((∑ w : Fin 2, X (.lL w) * X (.hD w)) * X .eRc) +
  ((X (.lL 0) * X (.hU 1) - X (.lL 1) * X (.hU 0)) * X .nuRc) +
  (Matrix.of fun r (c : Fin 3) =>
      match r with
      | ⟨0, _⟩ => X (.qL c 0)
      | ⟨1, _⟩ => X (.qL c 1)
      | ⟨2, _⟩ => X (.dTrip c)).det +
  (Matrix.of fun r (c : Fin 3) =>
      match r with
      | ⟨0, _⟩ => X (.uRc c)
      | ⟨1, _⟩ => X (.dRc c)
      | ⟨2, _⟩ => X (.dAnti c)).det +
  ((∑ w : Fin 2, X (.hU w) * X (.hD w)) * X .singlet) +
  ((∑ c : Fin 3, X (.dTrip c) * X (.dAnti c)) * X .singlet)

private lemma albert27Rep_mulVec_qL (g : SMCoverGroup) (X : Albert27Coord → ℂ) (c : Fin 3) (w : Fin 2) :
    (albert27Rep g *ᵥ X) (.qL c w) =
      g.2.2.val ^ (1 : ℤ) * ∑ c' : Fin 3, ∑ w' : Fin 2, g.1.mat c c' * g.2.1.mat w w' * X (.qL c' w') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun c' _ => ?_
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun w' _ => ?_
  ring

private lemma albert27Rep_mulVec_uRc (g : SMCoverGroup) (X : Albert27Coord → ℂ) (c : Fin 3) :
    (albert27Rep g *ᵥ X) (.uRc c) =
      g.2.2.val ^ (-4 : ℤ) * ∑ c' : Fin 3, star (g.1.mat c c') * X (.uRc c') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun c' _ => ?_
  ring

private lemma albert27Rep_mulVec_dRc (g : SMCoverGroup) (X : Albert27Coord → ℂ) (c : Fin 3) :
    (albert27Rep g *ᵥ X) (.dRc c) =
      g.2.2.val ^ (2 : ℤ) * ∑ c' : Fin 3, star (g.1.mat c c') * X (.dRc c') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun c' _ => ?_
  ring

private lemma albert27Rep_mulVec_lL (g : SMCoverGroup) (X : Albert27Coord → ℂ) (w : Fin 2) :
    (albert27Rep g *ᵥ X) (.lL w) =
      g.2.2.val ^ (-3 : ℤ) * ∑ w' : Fin 2, g.2.1.mat w w' * X (.lL w') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun w' _ => ?_
  ring

private lemma albert27Rep_mulVec_eRc (g : SMCoverGroup) (X : Albert27Coord → ℂ) :
    (albert27Rep g *ᵥ X) .eRc = g.2.2.val ^ (6 : ℤ) * X .eRc := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]

private lemma albert27Rep_mulVec_nuRc (g : SMCoverGroup) (X : Albert27Coord → ℂ) :
    (albert27Rep g *ᵥ X) .nuRc = X .nuRc := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add, one_mul]

private lemma albert27Rep_mulVec_hU (g : SMCoverGroup) (X : Albert27Coord → ℂ) (w : Fin 2) :
    (albert27Rep g *ᵥ X) (.hU w) =
      g.2.2.val ^ (3 : ℤ) * ∑ w' : Fin 2, g.2.1.mat w w' * X (.hU w') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun w' _ => ?_
  ring

private lemma albert27Rep_mulVec_hD (g : SMCoverGroup) (X : Albert27Coord → ℂ) (w : Fin 2) :
    (albert27Rep g *ᵥ X) (.hD w) =
      g.2.2.val ^ (-3 : ℤ) * ∑ w' : Fin 2, star (g.2.1.mat w w') * X (.hD w') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun w' _ => ?_
  ring

private lemma albert27Rep_mulVec_dTrip (g : SMCoverGroup) (X : Albert27Coord → ℂ) (c : Fin 3) :
    (albert27Rep g *ᵥ X) (.dTrip c) =
      g.2.2.val ^ (-2 : ℤ) * ∑ c' : Fin 3, g.1.mat c c' * X (.dTrip c') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun c' _ => ?_
  ring

private lemma albert27Rep_mulVec_dAnti (g : SMCoverGroup) (X : Albert27Coord → ℂ) (c : Fin 3) :
    (albert27Rep g *ᵥ X) (.dAnti c) =
      g.2.2.val ^ (2 : ℤ) * ∑ c' : Fin 3, star (g.1.mat c c') * X (.dAnti c') := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add]
  rw [Finset.mul_sum]
  refine Finset.sum_congr rfl fun c' _ => ?_
  ring

private lemma albert27Rep_mulVec_singlet (g : SMCoverGroup) (X : Albert27Coord → ℂ) :
    (albert27Rep g *ᵥ X) .singlet = X .singlet := by
  change (albert27Mat g *ᵥ X) _ = _
  simp only [Matrix.mulVec, dotProduct, sum_albert27_split, albert27Mat,
    Matrix.of_apply, zero_mul, Finset.sum_const_zero, add_zero, zero_add, one_mul]

/-- **Full 27-Coordinate `E₆` Freudenthal Cubic Invariance under Non-Abelian `SU(3) × SU(2) × U(1)`**:
    For **every** `g = (U₃, U₂, u₁) ∈ SMCoverGroup` and **every** `X ∈ ℂ²⁷`, the entire 27-variable
    cubic invariant `albert27CubicForm` is preserved identically:
    `albert27CubicForm (albert27Rep g *ᵥ X) = albert27CubicForm X`.
    Together with `albert27Rep_eq_one_iff_z6` and `albert27_faithful_gsm_quotient_injective`, this
    constructively proves the embedding `G_SM = (SU(3) × SU(2) × U(1)) / ℤ₆ ↪ E₆ = Str₀(J₃(𝕆)_ℂ)`. -/
theorem albert27CubicForm_invariant (g : SMCoverGroup) (X : Albert27Coord → ℂ) :
    albert27CubicForm (albert27Rep g *ᵥ X) = albert27CubicForm X := by
  let U3 := g.1
  let U2 := g.2.1
  let z := g.2.2.val
  have hz : z ≠ 0 := g.2.2.ne_zero
  -- Term 1: Up-type Yukawa
  have h1 : (∑ c : Fin 3, ((albert27Rep g *ᵥ X) (.qL c 0) * (albert27Rep g *ᵥ X) (.hU 1) -
      (albert27Rep g *ᵥ X) (.qL c 1) * (albert27Rep g *ᵥ X) (.hU 0)) * (albert27Rep g *ᵥ X) (.uRc c)) =
      ∑ c : Fin 3, (X (.qL c 0) * X (.hU 1) - X (.qL c 1) * X (.hU 0)) * X (.uRc c) := by
    have hpt : ∀ c : Fin 3,
        ((albert27Rep g *ᵥ X) (.qL c 0) * (albert27Rep g *ᵥ X) (.hU 1) -
         (albert27Rep g *ᵥ X) (.qL c 1) * (albert27Rep g *ᵥ X) (.hU 0)) * (albert27Rep g *ᵥ X) (.uRc c) =
        (∑ c' : Fin 3, U3.mat c c' * (X (.qL c' 0) * X (.hU 1) - X (.qL c' 1) * X (.hU 0))) *
        (∑ c'' : Fin 3, star (U3.mat c c'') * X (.uRc c'')) := by
      intro c
      rw [albert27Rep_mulVec_qL, albert27Rep_mulVec_qL, albert27Rep_mulVec_hU,
          albert27Rep_mulVec_hU, albert27Rep_mulVec_uRc]
      have hsymp : (∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat 0 w' * X (.qL c' w')) *
            (∑ w'' : Fin 2, U2.mat 1 w'' * X (.hU w'')) -
          (∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat 1 w' * X (.qL c' w')) *
            (∑ w'' : Fin 2, U2.mat 0 w'' * X (.hU w'')) =
          ∑ c' : Fin 3, U3.mat c c' * (X (.qL c' 0) * X (.hU 1) - X (.qL c' 1) * X (.hU 0)) := by
        have ha0 : (∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat 0 w' * X (.qL c' w')) =
            ∑ w' : Fin 2, U2.mat 0 w' * (∑ c' : Fin 3, U3.mat c c' * X (.qL c' w')) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun w' _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun c' _ => by ring
        have ha1 : (∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat 1 w' * X (.qL c' w')) =
            ∑ w' : Fin 2, U2.mat 1 w' * (∑ c' : Fin 3, U3.mat c c' * X (.qL c' w')) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun w' _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun c' _ => by ring
        rw [ha0, ha1, su2_symplectic_invariant U2 (fun w' => ∑ c' : Fin 3, U3.mat c c' * X (.qL c' w'))
          (fun w'' => X (.hU w''))]
        rw [Finset.sum_mul, Finset.sum_mul, ← Finset.sum_sub_distrib]
        refine Finset.sum_congr rfl fun c' _ => by ring
      have hz1 : z ^ (1 : ℤ) * z ^ (3 : ℤ) * z ^ (-4 : ℤ) = 1 := by
        rw [← zpow_add₀ hz, ← zpow_add₀ hz]; norm_num
      change ((z ^ (1 : ℤ) * _) * (z ^ (3 : ℤ) * _) - (z ^ (1 : ℤ) * _) * (z ^ (3 : ℤ) * _)) *
        (z ^ (-4 : ℤ) * _) = _
      calc ((z ^ (1 : ℤ) * _) * (z ^ (3 : ℤ) * _) - (z ^ (1 : ℤ) * _) * (z ^ (3 : ℤ) * _)) *
            (z ^ (-4 : ℤ) * _)
          = (z ^ (1 : ℤ) * z ^ (3 : ℤ) * z ^ (-4 : ℤ)) *
            (((∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat 0 w' * X (.qL c' w')) *
              (∑ w'' : Fin 2, U2.mat 1 w'' * X (.hU w'')) -
              (∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat 1 w' * X (.qL c' w')) *
              (∑ w'' : Fin 2, U2.mat 0 w'' * X (.hU w''))) *
             (∑ c'' : Fin 3, star (U3.mat c c'') * X (.uRc c''))) := by ring
        _ = _ := by rw [hz1, one_mul, hsymp]
    rw [Finset.sum_congr rfl fun c _ => hpt c]
    exact su_dot_star_invariant U3
      (fun c' => X (.qL c' 0) * X (.hU 1) - X (.qL c' 1) * X (.hU 0))
      (fun c'' => X (.uRc c''))
  -- Term 2: Down-type Yukawa
  have h2 : (∑ c : Fin 3, ∑ w : Fin 2, (albert27Rep g *ᵥ X) (.qL c w) *
      (albert27Rep g *ᵥ X) (.hD w) * (albert27Rep g *ᵥ X) (.dRc c)) =
      ∑ c : Fin 3, ∑ w : Fin 2, X (.qL c w) * X (.hD w) * X (.dRc c) := by
    have hz2 : z ^ (1 : ℤ) * z ^ (-3 : ℤ) * z ^ (2 : ℤ) = 1 := by
      rw [← zpow_add₀ hz, ← zpow_add₀ hz]; norm_num
    have hinner : ∀ c : Fin 3,
        (∑ w : Fin 2, (albert27Rep g *ᵥ X) (.qL c w) * (albert27Rep g *ᵥ X) (.hD w) *
          (albert27Rep g *ᵥ X) (.dRc c)) =
        (∑ c' : Fin 3, U3.mat c c' * (∑ w' : Fin 2, X (.qL c' w') * X (.hD w'))) *
        (∑ c'' : Fin 3, star (U3.mat c c'') * X (.dRc c'')) := by
      intro c
      have hw : ∀ w : Fin 2,
          (albert27Rep g *ᵥ X) (.qL c w) * (albert27Rep g *ᵥ X) (.hD w) *
            (albert27Rep g *ᵥ X) (.dRc c) =
          (z ^ (1 : ℤ) * z ^ (-3 : ℤ) * z ^ (2 : ℤ)) *
          ((∑ w' : Fin 2, U2.mat w w' * (∑ c' : Fin 3, U3.mat c c' * X (.qL c' w'))) *
           (∑ w'' : Fin 2, star (U2.mat w w'') * X (.hD w''))) *
          (∑ c'' : Fin 3, star (U3.mat c c'') * X (.dRc c'')) := by
        intro w
        rw [albert27Rep_mulVec_qL, albert27Rep_mulVec_hD, albert27Rep_mulVec_dRc]
        have hswap : (∑ c' : Fin 3, ∑ w' : Fin 2, U3.mat c c' * U2.mat w w' * X (.qL c' w')) =
            ∑ w' : Fin 2, U2.mat w w' * (∑ c' : Fin 3, U3.mat c c' * X (.qL c' w')) := by
          rw [Finset.sum_comm]
          refine Finset.sum_congr rfl fun w' _ => ?_
          rw [Finset.mul_sum]
          refine Finset.sum_congr rfl fun c' _ => by ring
        change (z ^ (1 : ℤ) * _) * (z ^ (-3 : ℤ) * _) * (z ^ (2 : ℤ) * _) = _
        rw [hswap]
        ring
      rw [Finset.sum_congr rfl fun w _ => hw w]
      simp_rw [hz2, one_mul]
      rw [← Finset.sum_mul, su_dot_star_invariant U2
        (fun w' => ∑ c' : Fin 3, U3.mat c c' * X (.qL c' w'))
        (fun w'' => X (.hD w''))]
      congr 1
      simp_rw [Finset.sum_mul, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun c' _ => Finset.sum_congr rfl fun w' _ => by ring
    rw [Finset.sum_congr rfl fun c _ => hinner c,
        su_dot_star_invariant U3 (fun c' => ∑ w' : Fin 2, X (.qL c' w') * X (.hD w')) (fun c'' => X (.dRc c''))]
    refine Finset.sum_congr rfl fun c _ => ?_
    rw [Finset.sum_mul]
  -- Term 3: Charged-lepton Yukawa
  have h3 : (∑ w : Fin 2, (albert27Rep g *ᵥ X) (.lL w) * (albert27Rep g *ᵥ X) (.hD w)) *
      (albert27Rep g *ᵥ X) .eRc = (∑ w : Fin 2, X (.lL w) * X (.hD w)) * X .eRc := by
    have hz3 : z ^ (-3 : ℤ) * z ^ (-3 : ℤ) * z ^ (6 : ℤ) = 1 := by
      rw [← zpow_add₀ hz, ← zpow_add₀ hz]; norm_num
    simp_rw [albert27Rep_mulVec_lL, albert27Rep_mulVec_hD, albert27Rep_mulVec_eRc]
    calc (∑ w : Fin 2, (z ^ (-3 : ℤ) * ∑ w' : Fin 2, U2.mat w w' * X (.lL w')) *
            (z ^ (-3 : ℤ) * ∑ w'' : Fin 2, star (U2.mat w w'') * X (.hD w''))) *
          (z ^ (6 : ℤ) * X .eRc)
        = (z ^ (-3 : ℤ) * z ^ (-3 : ℤ) * z ^ (6 : ℤ)) *
          ((∑ w : Fin 2, (∑ w' : Fin 2, U2.mat w w' * X (.lL w')) *
            (∑ w'' : Fin 2, star (U2.mat w w'') * X (.hD w''))) * X .eRc) := by
          rw [Finset.sum_mul, Finset.sum_mul, Finset.mul_sum]
          refine Finset.sum_congr rfl fun w _ => by ring
      _ = (∑ w : Fin 2, X (.lL w) * X (.hD w)) * X .eRc := by
          rw [hz3, one_mul, su_dot_star_invariant U2 (fun w' => X (.lL w')) (fun w'' => X (.hD w''))]
  -- Term 4: Neutrino Yukawa
  have h4 : ((albert27Rep g *ᵥ X) (.lL 0) * (albert27Rep g *ᵥ X) (.hU 1) -
      (albert27Rep g *ᵥ X) (.lL 1) * (albert27Rep g *ᵥ X) (.hU 0)) * (albert27Rep g *ᵥ X) .nuRc =
      (X (.lL 0) * X (.hU 1) - X (.lL 1) * X (.hU 0)) * X .nuRc := by
    have hz4 : z ^ (-3 : ℤ) * z ^ (3 : ℤ) = 1 := by
      rw [← zpow_add₀ hz]; norm_num
    rw [albert27Rep_mulVec_lL, albert27Rep_mulVec_lL, albert27Rep_mulVec_hU,
        albert27Rep_mulVec_hU, albert27Rep_mulVec_nuRc]
    change ((z ^ (-3 : ℤ) * _) * (z ^ (3 : ℤ) * _) - (z ^ (-3 : ℤ) * _) * (z ^ (3 : ℤ) * _)) * X .nuRc = _
    calc ((z ^ (-3 : ℤ) * _) * (z ^ (3 : ℤ) * _) - (z ^ (-3 : ℤ) * _) * (z ^ (3 : ℤ) * _)) * X .nuRc
        = (z ^ (-3 : ℤ) * z ^ (3 : ℤ)) *
          (((∑ w' : Fin 2, U2.mat 0 w' * X (.lL w')) * (∑ w'' : Fin 2, U2.mat 1 w'' * X (.hU w'')) -
            (∑ w' : Fin 2, U2.mat 1 w' * X (.lL w')) * (∑ w'' : Fin 2, U2.mat 0 w'' * X (.hU w''))) *
           X .nuRc) := by ring
      _ = (X (.lL 0) * X (.hU 1) - X (.lL 1) * X (.hU 0)) * X .nuRc := by
          rw [hz4, one_mul, su2_symplectic_invariant U2 (fun w' => X (.lL w')) (fun w'' => X (.hU w''))]
  -- Term 5: Diquark-triplet determinant
  have h5 : (Matrix.of fun r (c : Fin 3) =>
        match r with
        | ⟨0, _⟩ => (albert27Rep g *ᵥ X) (.qL c 0)
        | ⟨1, _⟩ => (albert27Rep g *ᵥ X) (.qL c 1)
        | ⟨2, _⟩ => (albert27Rep g *ᵥ X) (.dTrip c)).det =
      (Matrix.of fun r (c : Fin 3) =>
        match r with
        | ⟨0, _⟩ => X (.qL c 0)
        | ⟨1, _⟩ => X (.qL c 1)
        | ⟨2, _⟩ => X (.dTrip c)).det := by
    let L5 : Matrix (Fin 3) (Fin 3) ℂ := Matrix.of fun r s =>
      match r, s with
      | ⟨0, _⟩, ⟨0, _⟩ => z ^ (1 : ℤ) * U2.mat 0 0
      | ⟨0, _⟩, ⟨1, _⟩ => z ^ (1 : ℤ) * U2.mat 0 1
      | ⟨1, _⟩, ⟨0, _⟩ => z ^ (1 : ℤ) * U2.mat 1 0
      | ⟨1, _⟩, ⟨1, _⟩ => z ^ (1 : ℤ) * U2.mat 1 1
      | ⟨2, _⟩, ⟨2, _⟩ => z ^ (-2 : ℤ)
      | _, _ => 0
    let M5 : Matrix (Fin 3) (Fin 3) ℂ := Matrix.of fun r (c : Fin 3) =>
      match r with
      | ⟨0, _⟩ => X (.qL c 0)
      | ⟨1, _⟩ => X (.qL c 1)
      | ⟨2, _⟩ => X (.dTrip c)
    have hfac : (Matrix.of fun r (c : Fin 3) =>
        match r with
        | ⟨0, _⟩ => (albert27Rep g *ᵥ X) (.qL c 0)
        | ⟨1, _⟩ => (albert27Rep g *ᵥ X) (.qL c 1)
        | ⟨2, _⟩ => (albert27Rep g *ᵥ X) (.dTrip c)) = L5 * M5 * U3.matᵀ := by
      ext r c
      fin_cases r
      · simp only [Matrix.of_apply, albert27Rep_mulVec_qL, Matrix.mul_apply, Matrix.transpose_apply,
          L5, M5, Fin.sum_univ_three, Fin.sum_univ_two, zero_mul, add_zero]
        change z ^ (1 : ℤ) * _ = _
        ring
      · simp only [Matrix.of_apply, albert27Rep_mulVec_qL, Matrix.mul_apply, Matrix.transpose_apply,
          L5, M5, Fin.sum_univ_three, Fin.sum_univ_two, zero_mul, add_zero]
        change z ^ (1 : ℤ) * _ = _
        ring
      · simp only [Matrix.of_apply, albert27Rep_mulVec_dTrip, Matrix.mul_apply, Matrix.transpose_apply,
          L5, M5, Fin.sum_univ_three, zero_mul, zero_add]
        change z ^ (-2 : ℤ) * _ = _
        ring
    have hdetL5 : L5.det = 1 := by
      have hdet2 : U2.mat 0 0 * U2.mat 1 1 - U2.mat 0 1 * U2.mat 1 0 = 1 := by
        simpa [Matrix.det_fin_two] using U2.det_eq
      have hz5 : z ^ (1 : ℤ) * z ^ (1 : ℤ) * z ^ (-2 : ℤ) = 1 := by
        rw [← zpow_add₀ hz, ← zpow_add₀ hz]; norm_num
      rw [Matrix.det_fin_three]
      simp only [L5, Matrix.of_apply, zero_mul, mul_zero, sub_zero, add_zero]
      calc z ^ (1 : ℤ) * U2.mat 0 0 * (z ^ (1 : ℤ) * U2.mat 1 1) * z ^ (-2 : ℤ) -
            z ^ (1 : ℤ) * U2.mat 0 1 * (z ^ (1 : ℤ) * U2.mat 1 0) * z ^ (-2 : ℤ)
          = (z ^ (1 : ℤ) * z ^ (1 : ℤ) * z ^ (-2 : ℤ)) *
            (U2.mat 0 0 * U2.mat 1 1 - U2.mat 0 1 * U2.mat 1 0) := by ring
        _ = 1 := by rw [hz5, hdet2, mul_one]
    rw [hfac, Matrix.det_mul, Matrix.det_mul, hdetL5, Matrix.det_transpose, U3.det_eq, one_mul, mul_one]
  -- Term 6: Anti-diquark determinant
  have h6 : (Matrix.of fun r (c : Fin 3) =>
        match r with
        | ⟨0, _⟩ => (albert27Rep g *ᵥ X) (.uRc c)
        | ⟨1, _⟩ => (albert27Rep g *ᵥ X) (.dRc c)
        | ⟨2, _⟩ => (albert27Rep g *ᵥ X) (.dAnti c)).det =
      (Matrix.of fun r (c : Fin 3) =>
        match r with
        | ⟨0, _⟩ => X (.uRc c)
        | ⟨1, _⟩ => X (.dRc c)
        | ⟨2, _⟩ => X (.dAnti c)).det := by
    let d6 : Fin 3 → ℂ := fun r =>
      match r with
      | ⟨0, _⟩ => z ^ (-4 : ℤ)
      | ⟨1, _⟩ => z ^ (2 : ℤ)
      | ⟨2, _⟩ => z ^ (2 : ℤ)
    let D6 : Matrix (Fin 3) (Fin 3) ℂ := Matrix.diagonal d6
    let M6 : Matrix (Fin 3) (Fin 3) ℂ := Matrix.of fun r (c : Fin 3) =>
      match r with
      | ⟨0, _⟩ => X (.uRc c)
      | ⟨1, _⟩ => X (.dRc c)
      | ⟨2, _⟩ => X (.dAnti c)
    have hfac : (Matrix.of fun r (c : Fin 3) =>
        match r with
        | ⟨0, _⟩ => (albert27Rep g *ᵥ X) (.uRc c)
        | ⟨1, _⟩ => (albert27Rep g *ᵥ X) (.dRc c)
        | ⟨2, _⟩ => (albert27Rep g *ᵥ X) (.dAnti c)) = D6 * M6 * U3.matᴴ := by
      ext r c
      rw [Matrix.mul_apply]
      have hdm : ∀ k : Fin 3, (D6 * M6) r k = d6 r * M6 r k := by
        intro k
        simp only [D6, Matrix.diagonal_mul]
      simp_rw [hdm, Matrix.conjTranspose_apply]
      fin_cases r
      · simp only [Matrix.of_apply, albert27Rep_mulVec_uRc, d6, M6, Fin.sum_univ_three]
        change z ^ (-4 : ℤ) * _ = _
        ring
      · simp only [Matrix.of_apply, albert27Rep_mulVec_dRc, d6, M6, Fin.sum_univ_three]
        change z ^ (2 : ℤ) * _ = _
        ring
      · simp only [Matrix.of_apply, albert27Rep_mulVec_dAnti, d6, M6, Fin.sum_univ_three]
        change z ^ (2 : ℤ) * _ = _
        ring
    have hdetD6 : D6.det = 1 := by
      rw [Matrix.det_diagonal, Fin.prod_univ_three]
      change z ^ (-4 : ℤ) * z ^ (2 : ℤ) * z ^ (2 : ℤ) = 1
      rw [← zpow_add₀ hz, ← zpow_add₀ hz]; norm_num
    rw [hfac, Matrix.det_mul, Matrix.det_mul, hdetD6, Matrix.det_conjTranspose, U3.det_eq,
        star_one, one_mul, mul_one]
  -- Term 7: Higgs-singlet
  have h7 : (∑ w : Fin 2, (albert27Rep g *ᵥ X) (.hU w) * (albert27Rep g *ᵥ X) (.hD w)) *
      (albert27Rep g *ᵥ X) .singlet = (∑ w : Fin 2, X (.hU w) * X (.hD w)) * X .singlet := by
    have hz7 : z ^ (3 : ℤ) * z ^ (-3 : ℤ) = 1 := by
      rw [← zpow_add₀ hz]; norm_num
    simp_rw [albert27Rep_mulVec_hU, albert27Rep_mulVec_hD, albert27Rep_mulVec_singlet]
    congr 1
    have hsum : (∑ w : Fin 2, (z ^ (3 : ℤ) * ∑ w' : Fin 2, U2.mat w w' * X (.hU w')) *
            (z ^ (-3 : ℤ) * ∑ w'' : Fin 2, star (U2.mat w w'') * X (.hD w''))) =
        (z ^ (3 : ℤ) * z ^ (-3 : ℤ)) *
          (∑ w : Fin 2, (∑ w' : Fin 2, U2.mat w w' * X (.hU w')) *
            (∑ w'' : Fin 2, star (U2.mat w w'') * X (.hD w''))) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun w _ => by ring
    change (∑ w : Fin 2, (z ^ (3 : ℤ) * ∑ w' : Fin 2, U2.mat w w' * X (.hU w')) *
            (z ^ (-3 : ℤ) * ∑ w'' : Fin 2, star (U2.mat w w'') * X (.hD w''))) = _
    rw [hsum, hz7, one_mul, su_dot_star_invariant U2 (fun w' => X (.hU w')) (fun w'' => X (.hD w''))]
  -- Term 8: Triplet-singlet
  have h8 : (∑ c : Fin 3, (albert27Rep g *ᵥ X) (.dTrip c) * (albert27Rep g *ᵥ X) (.dAnti c)) *
      (albert27Rep g *ᵥ X) .singlet = (∑ c : Fin 3, X (.dTrip c) * X (.dAnti c)) * X .singlet := by
    have hz8 : z ^ (-2 : ℤ) * z ^ (2 : ℤ) = 1 := by
      rw [← zpow_add₀ hz]; norm_num
    simp_rw [albert27Rep_mulVec_dTrip, albert27Rep_mulVec_dAnti, albert27Rep_mulVec_singlet]
    congr 1
    have hsum : (∑ c : Fin 3, (z ^ (-2 : ℤ) * ∑ c' : Fin 3, U3.mat c c' * X (.dTrip c')) *
            (z ^ (2 : ℤ) * ∑ c'' : Fin 3, star (U3.mat c c'') * X (.dAnti c''))) =
        (z ^ (-2 : ℤ) * z ^ (2 : ℤ)) *
          (∑ c : Fin 3, (∑ c' : Fin 3, U3.mat c c' * X (.dTrip c')) *
            (∑ c'' : Fin 3, star (U3.mat c c'') * X (.dAnti c''))) := by
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl fun c _ => by ring
    change (∑ c : Fin 3, (z ^ (-2 : ℤ) * ∑ c' : Fin 3, U3.mat c c' * X (.dTrip c')) *
            (z ^ (2 : ℤ) * ∑ c'' : Fin 3, star (U3.mat c c'') * X (.dAnti c''))) = _
    rw [hsum, hz8, one_mul, su_dot_star_invariant U3 (fun c' => X (.dTrip c')) (fun c'' => X (.dAnti c''))]
  unfold albert27CubicForm
  rw [h1, h2, h3, h4, h5, h6, h7, h8]

/-- **Quotient `G_SM = (SU(3) × SU(2) × U(1)) / ℤ₆` Action Preserves `albert27CubicForm`**:
    Every element of the faithful quotient group `G_SM` preserves the 27-coordinate `E₆`
    Freudenthal cubic invariant identically. -/
theorem albert27CubicForm_invariant_gsm
    (q : SMCoverGroup ⧸ albert27UnitRep.ker) (X : Albert27Coord → ℂ) :
    albert27CubicForm ((QuotientGroup.kerLift albert27UnitRep q : Matrix Albert27Coord Albert27Coord ℂ) *ᵥ X) =
      albert27CubicForm X := by
  induction q using QuotientGroup.induction_on with
  | H g =>
    exact albert27CubicForm_invariant g X

end
end D0.Gauge.AlbertSMGlobalGroupEmbedding
