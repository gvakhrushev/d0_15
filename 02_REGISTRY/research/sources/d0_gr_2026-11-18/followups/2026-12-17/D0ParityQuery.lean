import Mathlib.Algebra.Algebra.Basic
import Mathlib.Algebra.Star.Basic
import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NoncommRing

/-!
Parity queries on two projections. The inverse and commutation identities
need no choice of basis. The crossing argument only uses the action on D.
-/

namespace D0ParityQuery

variable {A : Type*} [Ring A]

def S (P H : A) : A := (1 - 2 * P) * (1 - 2 * H)
def T (P H : A) : A := (1 - 2 * H) * (1 - 2 * P)

def query (R X Y : A) : A :=
  (1 + Y) * R * (1 + X) + (1 - Y) * R * (1 - X)

theorem adjoint_pair [StarRing A] {P H : A} (hp : star P = P) (hh : star H = H) :
    star (S P H) = T P H := by
  simp only [S, T, star_mul, star_sub, star_one, star_ofNat, hp, hh]
  noncomm_ring

theorem reflection {P : A} (hp : P * P = P) :
    (1 - 2 * P) * (1 - 2 * P) = 1 := by
  noncomm_ring [hp]

theorem inverses {P H : A} (hp : P * P = P) (hh : H * H = H) :
    T P H * S P H = 1 ∧ S P H * T P H = 1 := by
  unfold T S
  constructor
  · rw [mul_assoc, ← mul_assoc (1 - 2 * P), reflection hp, one_mul, reflection hh]
  · rw [mul_assoc, ← mul_assoc (1 - 2 * H), reflection hh, one_mul, reflection hp]

theorem commutes_inverse {X Y R : A} (hyx : Y * X = 1) (hxy : X * Y = 1)
    (hc : R * X = X * R) : R * Y = Y * R := by
  calc
    R * Y = Y * (X * R) * Y := by rw [← mul_assoc, hyx, one_mul]
    _ = Y * (R * X) * Y := by rw [hc]
    _ = Y * R := by rw [mul_assoc, mul_assoc, hxy, mul_one]

variable [Algebra ℝ A]

theorem scalar_cancel {a : ℝ} (ha : a ≠ 0) (x y : A) :
    a • x = a • y ↔ x = y := by
  constructor
  · intro h
    have hh := congrArg (fun z : A => a⁻¹ • z) h
    simpa only [smul_smul, inv_mul_cancel₀ ha, one_smul] using hh
  · intro h
    rw [h]

theorem double_cancel (x y : A) : 2 * x = 2 * y ↔ x = y := by
  rw [two_mul, two_mul, ← two_smul ℝ, ← two_smul ℝ]
  exact scalar_cancel (two_ne_zero : (2 : ℝ) ≠ 0) x y

theorem query_iff {X Y : A} (R : A) (hyx : Y * X = 1) (hxy : X * Y = 1) :
    query R X Y = 4 * R ↔ R * X = X * R := by
  have he : query R X Y = 2 * R + 2 * (Y * R * X) := by
    unfold query
    noncomm_ring
  have hf : 4 * R = 2 * R + 2 * R := by noncomm_ring
  rw [he, hf, add_right_inj, double_cancel]
  constructor
  · intro h
    calc
      R * X = X * (Y * R * X) := by rw [← mul_assoc, ← mul_assoc, hxy, one_mul]
      _ = X * R := by rw [h]
  · intro h
    rw [mul_assoc, h, ← mul_assoc, hyx, one_mul]

theorem parity_iff {P H : A} (R : A) (hp : P * P = P) (hh : H * H = H) :
    query R (S P H) (T P H) = 4 * R ↔ R * S P H = S P H * R :=
  query_iff R (inverses hp hh).1 (inverses hp hh).2

omit [Algebra ℝ A] in
theorem nested_product {P H : A} (hph : P * H = H) :
    S P H = 1 - 2 * (P - H) := by
  unfold S
  noncomm_ring [hph]

theorem nested_iff {P H : A} (R : A) (hph : P * H = H) :
    R * S P H = S P H * R ↔ R * (P - H) = (P - H) * R := by
  have h₁ : R * (1 - 2 * (P - H)) = R - 2 * (R * (P - H)) := by noncomm_ring
  have h₂ : (1 - 2 * (P - H)) * R = R - 2 * ((P - H) * R) := by noncomm_ring
  rw [nested_product hph, h₁, h₂, sub_right_inj, double_cancel]

/-- The inverse query acts on D by D - 2 H D whenever P D vanishes.
Commutation therefore makes R kill H D as well as D. -/
theorem crossing_image {P H R D : A} (hp : P * P = P) (hh : H * H = H)
    (hc : R * S P H = S P H * R) (hpd : P * D = 0) (hrd : R * D = 0) :
    R * (H * D) = 0 := by
  obtain ⟨hyx, hxy⟩ := inverses hp hh
  have ht := commutes_inverse hyx hxy hc
  have htd : T P H * D = D - 2 * (H * D) := by
    unfold T
    noncomm_ring [hpd]
  have hz : R * (T P H * D) = 0 := by rw [← mul_assoc, ht, mul_assoc, hrd, mul_zero]
  rw [htd, mul_sub, hrd, zero_sub, neg_eq_zero, two_mul, mul_add] at hz
  apply (double_cancel _ _).mp
  rw [two_mul, hz, mul_zero]

/-- Nonzero coupling suffices. No restriction on q or on P L is needed. -/
theorem crossing {P H R D L : A} {a q : ℝ} (hp : P * P = P) (hh : H * H = H)
    (hc : R * S P H = S P H * R) (hpd : P * D = 0) (hrd : R * D = 0)
    (hd : H * D = a • L + q • D) (ha : a ≠ 0) : R * L = 0 := by
  have h := crossing_image hp hh hc hpd hrd
  rw [hd, mul_add, mul_smul_comm, mul_smul_comm, hrd, smul_zero, add_zero] at h
  apply (scalar_cancel ha _ _).mp
  rw [h, smul_zero]

omit [Algebra ℝ A] in
/-- The same conclusion for columns or rectangular maps, with left
action by the operator algebra and commuting real scalar multiplication. -/
theorem crossing_module {V : Type*} [AddCommGroup V] [Module ℝ V] [Module A V]
    [SMulCommClass A ℝ V] {P H R : A} {D L : V} {a q : ℝ}
    (hp : P * P = P) (hh : H * H = H) (hc : R * S P H = S P H * R)
    (hpd : P • D = 0) (hrd : R • D = 0) (hd : H • D = a • L + q • D)
    (ha : a ≠ 0) : R • L = 0 := by
  obtain ⟨hyx, hxy⟩ := inverses hp hh
  have ht := commutes_inverse hyx hxy hc
  have hz : R • (T P H • D) = 0 := by rw [← mul_smul, ht, mul_smul, hrd, smul_zero]
  have htd : T P H • D = D - ((H • D) + (H • D)) := by
    rw [T, mul_smul]
    simp only [sub_smul, one_smul, two_mul, add_smul, hpd, add_zero, sub_zero]
  rw [htd, smul_sub, hrd, zero_sub, neg_eq_zero, smul_add, hd,
    smul_add, smul_comm R a, smul_comm R q, hrd, smul_zero, add_zero,
    ← two_smul ℝ, smul_smul] at hz
  have hz' := congrArg (fun z : V => (2 * a)⁻¹ • z) hz
  simpa only [smul_smul, inv_mul_cancel₀ (mul_ne_zero two_ne_zero ha), one_smul,
    smul_zero] using hz'

end D0ParityQuery
