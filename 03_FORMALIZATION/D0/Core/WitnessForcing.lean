import D0.Core.FiniteTypes
import D0.Tower.NoExtensionBoundary
import Mathlib.Tactic

/-!
# D0-GAP-W. When does the signed octet need one more address?

There are two different questions. A physical record might store an invariant
of a circulating orbit without selecting any individual address. If an
individual address is required, can it be selected uniquely without using
either a phase of the cycle or a label on interchangeable marks?

Model the address space by `Fin 8 ⊕ Fin m`. The last theorem gives an exact
answer to the second question. It leaves the physical obligation in the first
one explicit. The legacy cardinality statements below remain available.
-/

namespace D0.Core.WitnessForcing

open D0

/-- **OB-W0 (OWNED reuse): pointed-shell arithmetic — `|V₉| = |Ω₈| + 1`.**
Reuses `card_v9` (`FiniteTypes.lean:27`) and `card_omega8` (`:24`, = `omega8_cardinality`,
D0-OMEGA8-001). -/
theorem base_card_arith : Fintype.card V9 = Fintype.card Omega8 + 1 := by
  rw [card_v9, card_omega8]

/-- **OB-W1 (NEW, decidable — computable half of the 8-kill): no stationary element inside
Ω₈.** The full signed-role cycle (translation `+k`, `k ≠ 0`) is fixed-point-free on the 8
signed roles — nothing inside Ω₈ is stationary under any nontrivial circulation step.
Owned circulation model: `WitnessHalting.shiftMat` (translation) + `BOOK_01:1996`
(full-cycle traversal). Mirrors checks 3-4 of `gap_w_witness_check.py`. -/
theorem no_stationary_in_omega8 : ∀ k : Fin 8, k ≠ 0 → ∀ x : Fin 8, x + k ≠ x := by
  decide

/-- **OB-W2 (OWNED reuse — no-overfire at m = 1):** the single adjoined witness needs no
catalogue — the copy-kill does not fire at m = 1, `|S₁| = 1`. Reuses
`D0.Tower.first_instance_canonical` (`NoExtension.lean:52`). -/
theorem no_overfire_at_one : Fintype.card (Equiv.Perm (Fin 1)) = 1 :=
  D0.Tower.first_instance_canonical

/-- **OB-W3 arithmetic input:** two identical marks carry a nontrivial copy-symmetry
`1 < |S₂|`. The theorem immediately below supplies the missing M1/invariance argument; this
cardinality fact alone is not credited with the catalogue conclusion. -/
theorem copy_kill_arith : 1 < Fintype.card (Equiv.Perm (Fin 2)) :=
  D0.Tower.repeat_has_nontrivial_copy_symmetry

/-- **OB-W3 semantic closure.** An M1-forced mark under a constraint invariant under all
relabellings of the `m` indistinguishable marks forces `m < 2`. Unlike `copy_kill_arith`, this
proves the catalogue no-go itself rather than only counting `S₂`. -/
theorem copy_kill_m1
    (m : ℕ) (Forced : Fin m → Prop)
    (hInvariant : D0.Tower.NoExtensionBoundary.CopyRelabellingInvariant Forced)
    (hForced : ∃ a, D0.Foundation.M1Forced Forced a) :
    m < 2 :=
  D0.Tower.NoExtensionBoundary.m1_forced_copy_family_has_card_lt_two
    m Forced hInvariant hForced

/-- **Conditional capstone (honest form).** GIVEN the joints as hypotheses on the number
`m` of adjoined stationary marks — `1 ≤ m` (re-detection realization, **W-BRIDGE-1′**) and
`m < 2` (copy/bit kills, **W-T1** + **W-BIT**) — the base cardinal is forced:
`|Ω₈| + m = 9`. The arithmetic is trivial by design; all forcing content is in the named
hypotheses. This is the BRIDGE-ASSUMPTIONS-EXPLICIT statement, not a core closure. -/
theorem card_base_forced_conditional (m : ℕ)
    (h_halt : 1 ≤ m)      -- W-BRIDGE-1′: at least one stationary mark (8-kill)
    (h_nocopy : m < 2) :  -- W-T1 + W-BIT: at most one (10-kill)
    Fintype.card Omega8 + m = 9 := by
  rw [card_omega8]; omega

/-- Legacy spelling. A selected element of `Fin m` already implies `1 ≤ m`.
The next result starts with a choice on the entire address space. -/
theorem card_base_forced_from_m1_copy_invariance
    (m : ℕ) (h_halt : 1 ≤ m)
    (Forced : Fin m → Prop)
    (hInvariant : D0.Tower.NoExtensionBoundary.CopyRelabellingInvariant Forced)
    (hForced : ∃ a, D0.Foundation.M1Forced Forced a) :
    Fintype.card Omega8 + m = 9 :=
  card_base_forced_conditional m h_halt
    (copy_kill_m1 m Forced hInvariant hForced)

/-- **Sanity corollary:** the forced base IS the owned V₉ count. -/
theorem forced_base_is_v9 (m : ℕ) (h1 : 1 ≤ m) (h2 : m < 2) :
    Fintype.card Omega8 + m = Fintype.card V9 := by
  rw [card_base_forced_conditional m h1 h2, card_v9]

/-- An address must be unique under a nonzero phase shift of the octet and
all permutations of extra marks. It is not assumed to be an extra mark. -/
def HasInvariantAddress (m : ℕ) : Prop :=
  ∃ test : Fin 8 ⊕ Fin m → Prop,
    (∀ x : Fin 8, test (.inl x) → test (.inl (x + 1))) ∧
    D0.Tower.NoExtensionBoundary.CopyRelabellingInvariant (fun i => test (.inr i)) ∧
    ∃ a, D0.Foundation.M1Forced test a

/-- Selection is possible exactly for one mark. The rotation rules out the
octet. Existence in the other summand gives the lower bound and invariance
under relabelling gives the upper bound. -/
theorem invariant_address_iff (m : ℕ) : HasInvariantAddress m ↔ m = 1 := by
  constructor
  · rintro ⟨test, rotate, relabel, x | i, hx⟩
    · have heq := hx.unique _ (rotate x hx.forced)
      exact (no_stationary_in_omega8 1 (by decide) x (Sum.inl.inj heq)).elim
    · have hi : D0.Foundation.M1Forced (fun j => test (.inr j)) i :=
        ⟨hx.forced, fun j hj => Sum.inr.inj (hx.unique _ hj)⟩
      have hlt := copy_kill_m1 m _ relabel ⟨i, hi⟩
      exact Nat.le_antisymm (Nat.le_of_lt_succ hlt) (Nat.lt_of_le_of_lt (Nat.zero_le i.val) i.isLt)
  · rintro rfl
    refine ⟨fun x => x = .inr 0, ?_, ?_, .inr 0, rfl, ?_⟩
    · intro x h
      cases h
    · intro σ i
      simp [Subsingleton.elim i 0, Subsingleton.elim (σ 0) 0]
    · exact fun _ h => h

end D0.Core.WitnessForcing
