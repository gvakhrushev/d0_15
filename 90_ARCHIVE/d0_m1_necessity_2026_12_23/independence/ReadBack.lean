import LocalMark

/-! Reversible readout on a shared, possibly occupied input.
No normal form for the implementation, initialization of the probe
or common phases of the two devices is imposed. -/
namespace D0.Independent.Echo.Mark
open Frame
noncomputable section
variable {H : Type} [NormedAddCommGroup H] [InnerProductSpace ℂ H]

def grade (P : H →ₗ[ℂ] H) (v : H) := v - (2:ℂ) • P v

theorem eigen (P : H →ₗ[ℂ] H) (x : H) (c : Bool) :
    grade P x = (sign true c : ℂ) • x ↔ P x = if c then x else 0 := by
  cases c
  · simp [grade,sign]
  simp [grade,sign]
  constructor
  · intro h
    have eq : (2:ℂ) • (P x - x) = 0 := by
      rw [smul_sub,sub_eq_zero]
      calc
        _ = x - (x - (2:ℂ) • P x) := by abel
        _ = (2:ℂ) • x := by rw [h,two_smul]; abel
    exact sub_eq_zero.mp ((smul_eq_zero.mp eq).resolve_left (by norm_num))
  · intro h
    rw [h,two_smul]
    abel

def pulse (U : H ≃ₗᵢ[ℂ] H) (P : H →ₗ[ℂ] H) (x : H) := U.symm (grade P (U x))

theorem exact_read (U : H ≃ₗᵢ[ℂ] H) (P : H →ₗ[ℂ] H) (x : H) (c : Bool) :
    pulse U P x = (sign true c : ℂ) • x ↔
    P (U x) = if c then U x else 0 := by
  rw [← U.injective.eq_iff,pulse,U.apply_symm_apply,map_smul,eigen]

theorem scalar (U : H ≃ₗᵢ[ℂ] H) (P : H →ₗ[ℂ] H) (x : H) (c : ℂ) :
    pulse U P (c • x) = c • pulse U P x := by
  unfold pulse grade
  rw [map_smul,map_smul,smul_comm (2:ℂ) c,← smul_sub,map_smul]

/-- P is the projection onto the affirmative answer. The proof
only uses its action on the occupied output vectors. -/
theorem clean (U V : H ≃ₗᵢ[ℂ] H) (P Q : H →ₗ[ℂ] H) (x : H)
    (d : Contact) (a b r : Bool)
    (before : P (U x) = if d.check a r then U x else 0)
    (after : Q (V x) = if d.check b r then V x else 0) :
    pulse V Q (pulse U P x) = (sign true (a != b) : ℂ) • x := by
  have bit : (d.check a r != d.check b r) = (a != b) := by
    change (sample d a r != sample d b r) = _
    rw [binary,binary]
    cases a <;> cases b <;> cases r <;> rfl
  rw [(exact_read _ _ _ _).mpr before,scalar,(exact_read _ _ _ _).mpr after,smul_smul,
    ← Complex.ofReal_mul,turn,bit]

end
end D0.Independent.Echo.Mark
