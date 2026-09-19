import Mathlib.Algebra.Star.Basic
import Mathlib.Algebra.Ring.Defs
import Mathlib.Tactic

/-!
# D0.Algebra.CayleyDickson — genuine Cayley–Dickson doubling

`CD R` is the Cayley–Dickson double of a (non-associative) ring with involution `R`:

  (a, b) · (c, d) = (a c − d* b,  d a + b c*),      (a, b)* = (a*, −b).

Iterating over `ℤ` (trivial star) gives the integral tower
`ℤ → ℤ[i] → Lipschitz ℍ → integral 𝕆 → integral 𝕊`.
-/

namespace D0.Algebra

/-- Cayley–Dickson double of `R`. -/
@[ext]
structure CD (R : Type*) where
  re : R
  im : R
  deriving DecidableEq

namespace CD

variable {R : Type*}

section instances

set_option linter.unusedSectionVars false

variable [NonAssocRing R] [StarRing R]

instance : Zero (CD R) := ⟨⟨0, 0⟩⟩
instance : One (CD R) := ⟨⟨1, 0⟩⟩
instance : Add (CD R) := ⟨fun x y => ⟨x.re + y.re, x.im + y.im⟩⟩
instance : Neg (CD R) := ⟨fun x => ⟨-x.re, -x.im⟩⟩
instance : Sub (CD R) := ⟨fun x y => ⟨x.re - y.re, x.im - y.im⟩⟩
instance : Mul (CD R) :=
  ⟨fun x y => ⟨x.re * y.re - star y.im * x.im, y.im * x.re + x.im * star y.re⟩⟩
instance : Star (CD R) := ⟨fun x => ⟨star x.re, -x.im⟩⟩

@[simp] theorem zero_re : (0 : CD R).re = 0 := rfl
@[simp] theorem zero_im : (0 : CD R).im = 0 := rfl
@[simp] theorem one_re : (1 : CD R).re = 1 := rfl
@[simp] theorem one_im : (1 : CD R).im = 0 := rfl
@[simp] theorem add_re (x y : CD R) : (x + y).re = x.re + y.re := rfl
@[simp] theorem add_im (x y : CD R) : (x + y).im = x.im + y.im := rfl
@[simp] theorem neg_re (x : CD R) : (-x).re = -x.re := rfl
@[simp] theorem neg_im (x : CD R) : (-x).im = -x.im := rfl
@[simp] theorem sub_re (x y : CD R) : (x - y).re = x.re - y.re := rfl
@[simp] theorem sub_im (x y : CD R) : (x - y).im = x.im - y.im := rfl
@[simp] theorem mul_re (x y : CD R) : (x * y).re = x.re * y.re - star y.im * x.im := rfl
@[simp] theorem mul_im (x y : CD R) : (x * y).im = y.im * x.re + x.im * star y.re := rfl
@[simp] theorem star_re (x : CD R) : (star x).re = star x.re := rfl
@[simp] theorem star_im (x : CD R) : (star x).im = -x.im := rfl

instance : NonAssocRing (CD R) where
  add_assoc _ _ _ := by ext <;> simp [add_assoc]
  zero_add _ := by ext <;> simp
  add_zero _ := by ext <;> simp
  add_comm _ _ := by ext <;> simp [add_comm]
  neg_add_cancel _ := by ext <;> simp
  sub_eq_add_neg _ _ := by ext <;> simp [sub_eq_add_neg]
  nsmul := nsmulRec
  zsmul := zsmulRec
  left_distrib _ _ _ := by ext <;> simp [mul_add, add_mul] <;> abel
  right_distrib _ _ _ := by ext <;> simp [mul_add, add_mul] <;> abel
  zero_mul _ := by ext <;> simp
  mul_zero _ := by ext <;> simp
  one_mul _ := by ext <;> simp
  mul_one _ := by ext <;> simp

instance : StarRing (CD R) where
  star_involutive _ := by ext <;> simp
  star_mul x y := by
    ext
    · simp [sub_eq_add_neg]
    · simp
  star_add _ _ := by ext <;> simp <;> abel

end instances

end CD

/-! ## The integral Cayley–Dickson tower -/

/-- Gaussian integers as `CD ℤ`. -/
abbrev ZC := CD ℤ
/-- Lipschitz quaternions. -/
abbrev ZH := CD ZC
/-- Integral octonions (Cayley–Dickson basis form). -/
abbrev ZO := CD ZH
/-- Integral sedenions. -/
abbrev ZS := CD ZO

end D0.Algebra
