import Mathlib.Data.Real.Basic
import Mathlib.Data.Fintype.Card
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
Scalar core of the port substitution. The finite gate angles and
the chronological handoff are validated in check_archive_port.py.
-/
namespace D0ArchivePort

-- The two rows are (1,0) and (c,s) in the frame of the first row.
theorem frame (x y c s : ℝ) (unit : c^2 + s^2 = 1)
    (lo : -(249/250 : ℝ) ≤ c) (hi : c ≤ 249/250) :
    (x^2 + y^2) / 250 ≤ x^2 + (c*x+s*y)^2 := by
  let v := c*x+s*y
  have P : 0 ≤ (249/250+c)*(x+v)^2 + (249/250-c)*(x-v)^2 :=
    add_nonneg (mul_nonneg (by linarith) (sq_nonneg _))
      (mul_nonneg (by linarith) (sq_nonneg _))
  have norm : x^2 + v^2 - 2*c*x*v = (1-c^2)*(x^2+y^2) := by
    dsimp [v]
    have h := congrArg (fun t : ℝ => t*y^2) unit
    dsimp at h
    linarith only [h]
  have bd : 0 ≤ (249/250+c)*(249/250-c)*(x^2+y^2) :=
    mul_nonneg (mul_nonneg (by linarith) (by linarith))
      (add_nonneg (sq_nonneg _) (sq_nonneg _))
  change (x^2 + y^2) / 250 ≤ x^2 + v^2
  linarith only [P, bd, norm]

-- Per law, every pair of settings obeys the frame estimate.
theorem simultaneous {n : ℕ} (K : Fin n → Fin (n+1) → ℝ) (W : Fin n → ℝ)
    (bound : ∀ i j k, j ≠ k → W i / 250 ≤ K i j + K i k) :
    ∃ j, ∀ i, W i / 500 ≤ K i j := by
  classical
  by_contra h
  have bad : ∀ j, ∃ i, K i j < W i / 500 := by
    intro j
    by_contra h'
    apply h
    refine ⟨j, fun i => le_of_not_gt (fun e => h' ⟨i, e⟩)⟩
  let f := fun j => Classical.choose (bad j)
  have spec : ∀ j, K (f j) j < W (f j) / 500 :=
    fun j => Classical.choose_spec (bad j)
  have inj : Function.Injective f := by
    intro j k eq
    by_contra ne
    have q := spec j
    rw [eq] at q
    linarith only [bound (f k) j k ne, q, spec k]
  have absurd := Fintype.card_le_of_injective f inj
  simp at absurd

-- The true return ratio for the old two-vector, not a rescaling of its norm.
theorem arch (a p x y : ℝ) (unit : a^2 + p^2 = 1) :
    (a*x + p*y)^2 + (-p*x + a*y)^2 = x^2+y^2 ∧
    p*x + a*y = 2*a*p*(a*x+p*y) + (a^2-p^2)*(-p*x+a*y) := by
  constructor
  · linarith only [congrArg (fun t : ℝ => t*(x^2+y^2)) unit]
  · linarith only [congrArg (fun t : ℝ => t*(p*x+a*y)) unit]

-- AP17 after clearing positive denominators. A is the absolute
-- contribution of branch zero, B the maximal contribution of branch one.
theorem slope (q A B u v : ℝ) (half : q ≤ 1 / 2)
    (apos : 0 < A) (bpos : 0 < B) (sign : u = A ∨ u = -A)
    (cap : v ≤ B) (live : 0 < u + v) (gap : B*(1-q) < q*A) :
    u = A ∧ v*(A+B) ≤ B*(u+v) ∧ B < q*(A+B) := by
  have large : B < A := by
    have ha := mul_le_mul_of_nonneg_right half apos.le
    have hb := mul_le_mul_of_nonneg_right half bpos.le
    linarith
  have pos : u = A := by
    rcases sign with e | e
    · exact e
    · exfalso
      linarith
  refine ⟨pos, ?_, ?_⟩
  · rw [pos]
    linarith only [mul_le_mul_of_nonneg_right cap apos.le]
  · linarith only [gap]

end D0ArchivePort
