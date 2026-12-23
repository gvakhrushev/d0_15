import Presence

/-! The rank-one obstruction can be read before calibrating the price.
On a fixed old name all complete inputs reach the same ray, with
arbitrary nonzero coefficients. A true subevent cannot respond on the
kernel of the total old measurement. No unitary time law is postulated. -/
namespace D0.Independent
open D0.GRFinish
noncomputable section

namespace Joint
variable {X E B 𝕜 : Type} [RCLike 𝕜] [NormedAddCommGroup E] [NormedSpace 𝕜 E]
    [NormedAddCommGroup B] [NormedSpace 𝕜 B]

/-- Only the two-term combinations cancelling the old response are used.
A domination hypothesis on every vector implies this by restriction. -/
theorem ray {u : X → 𝕜} (positive : ∀ i, u i ≠ 0) (b : B) (h : X → E)
    (below : ∀ i j, ‖u j • h i - u i • h j‖ ≤
      ‖u j • (u i • b) - u i • (u j • b)‖)
    (once : ∃ i, h i ≠ 0) : ∀ i, h i ≠ 0 := by
  obtain ⟨i,hi⟩ := once
  intro j lost
  have k := below i j
  rw [lost,smul_zero,sub_zero,smul_smul,smul_smul,mul_comm (u j) (u i),
    sub_self,norm_zero] at k
  exact (smul_ne_zero (positive j) hi) (norm_le_zero_iff.mp k)

end Joint

namespace Block
variable {I : Type} {q : I → Reading} (d : Block q)
variable {E B 𝕜 : Type} [RCLike 𝕜] [NormedAddCommGroup E] [NormedSpace 𝕜 E]
    [NormedAddCommGroup B] [NormedSpace 𝕜 B]

/-- u need not be the square root of the Golden mass. The witness is
converted to a Mark on the reference port only after constancy is proved. -/
theorem before_price (p : ∀ j, Order (q j)) {u : d.X → 𝕜}
    (live : ∀ i, u i ≠ 0) (b : B) (h : d.X → E)
    (below : ∀ i j, ‖u j • h i - u i • h j‖ ≤
      ‖u j • (u i • b) - u i • (u j • b)‖)
    (once : ∃ i, h i ≠ 0) (answer : Bool) (correct : ∀ i, h i ≠ 0 →
      d.current p i = answer) : ∀ j, (p j).good := by
  apply (d.on_record p).mp
  apply (Mark.iff_constant _ _).mpr
  exact ⟨answer,fun i => correct i (Joint.ray live b h below once i)⟩

end Block
end
end D0.Independent
