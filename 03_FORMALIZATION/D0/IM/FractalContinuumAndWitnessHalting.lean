import D0.IM.FractalContinuumPredictions
import D0.Core.FiniteTypes

/-!
# D0-IM-005 — one transfer and two finite cardinalities

Book 06 uses the transfer in D0-IM-003. Book 01 counts the signed roles
and the separate witness. These identities place no requirement on when
a particular process halts.
-/

namespace D0.IM

open D0

noncomputable def fcwActive := ladderAmount
noncomputable def fcwArchive := ladderComplement

theorem fcw_rate_eq_primitiveRoot : phi⁻¹ = primitiveRoot := ladder_rate_eq_primitiveRoot

theorem fcw_substrate_conserved (n : ℕ) : fcwActive n + fcwArchive n = 1 :=
  ladder_substrate_conserved n

theorem fcw_archive_strictly_grows (n : ℕ) : fcwArchive n < fcwArchive (n + 1) :=
  sub_pos.mp ((pred_increment_eq n).symm ▸ pred_increment_pos n :
    0 < ladderComplement (n + 1) - ladderComplement n)

/-- The witness state space: `|Ω₈| = 8`, `|V₉| = 9` (reused from `D0.Core.FiniteTypes`). -/
theorem fcw_witness_card : Fintype.card Omega8 = 8 ∧ Fintype.card V9 = 9 :=
  ⟨card_omega8, card_v9⟩

/-- **D0-IM-005.** `q = primitiveRoot`; substrate conserved and archive strictly growing for every `n`;
and the finite witness state space has `|Ω₈| = 8`, `|V₉| = 9`. -/
theorem fractal_continuum_witness_halting_corrected :
    phi⁻¹ = primitiveRoot ∧
    (∀ n : ℕ, fcwActive n + fcwArchive n = 1) ∧
    (∀ n : ℕ, fcwArchive n < fcwArchive (n + 1)) ∧
    Fintype.card Omega8 = 8 ∧ Fintype.card V9 = 9 :=
  ⟨fcw_rate_eq_primitiveRoot, fcw_substrate_conserved, fcw_archive_strictly_grows,
   card_omega8, card_v9⟩

end D0.IM
