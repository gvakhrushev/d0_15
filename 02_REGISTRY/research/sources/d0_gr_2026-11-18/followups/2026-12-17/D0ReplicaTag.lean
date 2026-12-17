import Mathlib.Analysis.InnerProductSpace.Adjoint
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Scalar core of the two-run admission test over the real spin carrier.
x is a unit column, y its marked image after admission. The coefficients
of the raw bit are a,b. No inverse of the pass probability is taken.
-/

namespace D0ReplicaTag

open scoped InnerProductSpace

variable {H : Type*} [NormedAddCommGroup H] [InnerProductSpace ℝ H]

theorem residual (x y : H) (hx : ‖x‖ = 1) :
    ‖y - ⟪y, x⟫_ℝ • x‖ ^ 2 = ‖y‖ ^ 2 - ⟪y, x⟫_ℝ ^ 2 := by
  rw [norm_sub_sq_real, real_inner_smul_right, norm_smul, hx,
    Real.norm_eq_abs, mul_one, sq_abs]
  ring

/-- Wrong tag mass on the two admitted copies, before conditioning. -/
def wrong (a b B C : ℝ) : ℝ :=
  b^2 * (a^2 * B) - 2*a*b * (a*b*C) + a^2 * (b^2 * B)

theorem mass (a b B C : ℝ) : wrong a b B C = 2*a^2*b^2*(B-C) := by
  unfold wrong
  ring

theorem tag_iff (a b : ℝ) (ha : a ≠ 0) (hb : b ≠ 0)
    (x y : H) (hx : ‖x‖ = 1) :
    wrong a b (‖y‖ ^ 2) (⟪y, x⟫_ℝ ^ 2) = 0 ↔
      y = ⟪y, x⟫_ℝ • x := by
  rw [mass, ← residual x y hx]
  simp [mul_eq_zero, ha, hb, sub_eq_zero]

/-- The nonzero support obstruction for the optimal local reader.
The left hand side is Tr(rho_v rho_w) for the two label states. -/
theorem overlap (a b B C : ℝ) :
    (a^2*B)*(b^2*B) - 2*(a*b*C)^2 + (b^2*B)*(a^2*B) =
      wrong a b B C * (B+C) := by
  rw [mass]
  ring

theorem orthogonal_iff (a b B C : ℝ) (ha : a ≠ 0) (hb : b ≠ 0)
    (hC : 0 ≤ C) (hBC : C ≤ B) :
    wrong a b B C * (B+C) = 0 ↔ B = C := by
  rw [mass]
  have h : 2*a^2*b^2 ≠ 0 := mul_ne_zero (mul_ne_zero (by norm_num)
    (pow_ne_zero _ ha)) (pow_ne_zero _ hb)
  constructor
  · intro h0
    rcases mul_eq_zero.mp h0 with k|k
    · exact sub_eq_zero.mp ((mul_eq_zero.mp k).resolve_left h)
    · linarith
  · rintro rfl
    ring

/-- The row (B v^T - v^T D), evaluated on v.
Already this single diagonal comparison suffices. -/
theorem raw_gap (a b B C : ℝ) (hs : a^2 + b^2 = 1) :
    B - (a*(a^2*B*a + a*b*C*b) + b*(a*b*C*a + b^2*B*b)) =
      wrong a b B C := by
  rw [mass]
  have h := congrArg (fun r : ℝ => r^2*B) hs
  dsimp at h
  linarith

/-- A sharp unconditioned outcome of intermediate mass cannot itself
intertwine along the raw birth isometry restricted to one old column. -/
theorem sharp_gap (x y : H) (hx : ‖x‖ = 1) (q : ℝ) (hy : ‖y‖^2 = q)
    (hxy : ⟪y,x⟫_ℝ = q) :
    ‖y - q • x‖ ^ 2 = q*(1-q) := by
  have h := residual x y hx
  rw [hxy, hy] at h
  rw [h]
  ring

/-- The measured excess is a sum, with both partial errors visible. -/
theorem excess (full old intrinsic xLoss oldLoss : ℝ)
    (hX : full = old + xLoss) (hE : intrinsic = old + oldLoss)
    (h₁ : 0 ≤ xLoss) (h₂ : 0 ≤ oldLoss) :
    full + intrinsic - 2*old = 0 ↔ xLoss = 0 ∧ oldLoss = 0 := by
  constructor
  · intro h
    constructor <;> linarith
  · rintro ⟨h, k⟩
    linarith

/-- Two zero blocks imply the whole commutator vanishes. -/
theorem split_iff (P E R X : H →L[ℝ] H) (defX : ∀ u, X u = P u - E u)
    (hP : ∀ u, P (X u) = X u) (hE : ∀ u, E (X u) = 0)
    (saX : ∀ u v, ⟪X u, v⟫_ℝ = ⟪u, X v⟫_ℝ)
    (saR : ∀ u v, ⟪R u, v⟫_ℝ = ⟪u, R v⟫_ℝ) :
    (∀ u, P (R (X u)) = R (X u) ∧ E (R (X u)) = 0) ↔
      ∀ u, X (R u) = R (X u) := by
  constructor
  · intro h
    have reduce (u : H) : X (R (X u)) = R (X u) := by
      rw [defX (R (X u)), (h u).1, (h u).2, sub_zero]
    intro u
    apply ext_inner_right ℝ
    intro v
    calc
      _ = ⟪u, R (X v)⟫_ℝ := by rw [saX, saR]
      _ = ⟪u, X (R (X v))⟫_ℝ := by rw [reduce]
      _ = ⟪R (X u), v⟫_ℝ := by
        rw [← saX, ← saR, ← saX, reduce]
  · intro h u
    rw [← h u]
    exact ⟨hP _, hE _⟩

end D0ReplicaTag
