import D0.Condensed.TorusDecoderRefinement
import D0.Condensed.TorusDecoderSharp

/-!
# What still cannot be read after refinement

There is no rule for manufacturing the next block from the current level.
Even the point together with the complete future can forget the last past bit.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

theorem no_upgrade (h : ℕ) :
    ¬ ∃ up : Level h → V (h+1), ∀ w, up (level h w) = block (h+1) w := by
  rintro ⟨up,hu⟩
  obtain ⟨e,ne⟩ := shared_endpoint h
  obtain ⟨hz,hc⟩ := (record_eq_iff _ _ _).mp e
  have hb : block h (fromRaw (leftEnd h)) = block h (fromRaw (rightEnd h)) :=
    (block_iff _ _).mpr (by rw [raw_fromRaw,raw_fromRaw]; exact hc)
  have eq : level h (fromRaw (leftEnd h)) = level h (fromRaw (rightEnd h)) :=
    Subtype.ext (Prod.ext (congrArg tag hb) (congrArg toTorus2 (equal_plane hz)))
  have next := (hu _).symm.trans ((congrArg up eq).trans (hu _))
  have he := (block_iff _ _).mp next
  rw [raw_fromRaw,raw_fromRaw] at he
  exact ne (label_eq _ he)

theorem future_shift (w : Word) : future (shift w) = (future w).shift := by
  apply Subtype.ext
  funext n
  simp [future,shift,GoldenSFT.shift]

theorem code_raw (w : Word) : code (raw w) = future w := code_parse _

/-- The q-boundary at -r² is attainable with previous bit 0 and with previous
bit 1. Both have all-zero future and coincide already on the plane. -/
theorem past_ambiguity :
    ∃ w v, w.val (-1) = false ∧ v.val (-1) = true ∧
      codePoint w = codePoint v ∧ ∀ h, level h w = level h v := by
  obtain ⟨a,ha,qa⟩ := raw_exists allA r_pos.le le_rfl
  obtain ⟨b,hb,qb⟩ := raw_exists (put true (put false allA)) r_pos.le le_rfl
  have A : put true allA = allA := by funext n; cases n <;> rfl
  have fa : future a = code allA := by rw [← code_raw a, ha]
  have fb : future b = code (put true (put false allA)) := by rw [← code_raw b, hb]
  have a0 : a.val 0 = false := congrArg (fun u : GoldenSFT => u.val 0) fa
  have b0 : b.val 0 = false := congrArg (fun u : GoldenSFT => u.val 0) fb
  have b1 : (shift b).val 0 = true := by
    have e : future (shift b) = code (put false allA) := by rw [future_shift,fb,shift_A]
    exact congrArg (fun u : GoldenSFT => u.val 0) e
  have same : future (shift a) = future (shift (shift b)) := by
    rw [future_shift, future_shift, future_shift, fa, fb, shift_A, shift_B, A]
    exact (congrArg GoldenSFT.shift (congrArg code A.symm)).trans (shift_A allA)
  have q : negCoord (shift a) = negCoord (shift (shift b)) := by
    rw [negCoord_shift a, negCoord_shift (shift b), negCoord_shift b, qa, qb]
    simp only [bit,a0,b0,b1,if_true,Bool.false_eq_true,if_false]
    linear_combination -(r) * r_law
  have p : posCoord (shift a) = posCoord (shift (shift b)) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw, ← p_raw, raw, raw, same]
  have pt : codePoint (shift a) = codePoint (shift (shift b)) := by
    simp only [codePoint,p,q]
  refine ⟨shift a,shift (shift b),?_,?_,pt,(levels_iff _ _).mpr
    ⟨congrArg toTorus2 pt,same⟩⟩
  · simpa [shift] using a0
  · simpa [shift] using b1

end

end D0.Condensed.TorusDecoder
