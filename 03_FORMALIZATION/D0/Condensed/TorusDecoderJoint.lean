import D0.Condensed.TorusDecoderPacking
import Mathlib.Data.Fintype.EquivFin
import Mathlib.Data.Fintype.Prod

/-!
# A second independent answer at the critical horizon

In the two-receiver experiment the first recipient sees a torus point.
The second sees the digital message alone. All auxiliary words must be
possible for every block and every past. The sender cannot adapt the
message to the representative, past, continuation or exact point.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

noncomputable section

variable {S A Z : Type}

/-- The command may depend on a public first sign and on the expense word. -/
def Joint (cmd : S → V 4 → A → Z) (K : ℕ) : Prop :=
  ∃ (send : S → V 4 → A → Fin K) (one : S → Torus2 → Fin K → Z) (two : Fin K → A),
    ∀ s w a, one s (torusCode w) (send s (block 4 w) a) = cmd s (block 4 w) a ∧
      two (send s (block 4 w) a) = a

theorem joint_iff [Fintype A] [Nonempty A] (cmd : S → V 4 → A → Z)
    (ident : ∃ s, ∀ a, Function.Injective (fun u => cmd s u a)) (K : ℕ) :
    Joint cmd K ↔ 6 * Fintype.card A ≤ K := by
  classical
  constructor
  · rintro ⟨send,one,two,ok⟩
    obtain ⟨s,hs⟩ := ident
    let f : Fin 6 × A → Fin K := fun x => send s (clique x.1) x.2
    have second (i : Fin 6) (a : A) : two (send s (clique i) a) = a := by
      simpa using (ok s (canonical (clique i)) a).2
    have inj : Function.Injective f := by
      rintro ⟨i,a⟩ ⟨j,b⟩ eq
      change send s (clique i) a = send s (clique j) b at eq
      have ab := (second i a).symm.trans ((congrArg two eq).trans (second j b))
      subst b
      by_cases ij : i = j
      · subst j; rfl
      obtain ⟨w,v,hw,hv,e⟩ := clique_pair ij
      have x := (ok s w a).1
      have y := (ok s v a).1
      rw [hw,e,eq] at x
      rw [hv] at y
      exact (ij (clique_inj (hs a (x.symm.trans y)))).elim
    simpa only [Fintype.card_prod,Fintype.card_fin] using Fintype.card_le_of_injective f inj
  · intro le
    have existsPack : Nonempty (Fin 6 × A ↪ Fin K) := by
      apply Function.Embedding.nonempty_of_card_le
      simpa using le
    let pack := Classical.choice existsPack
    let input : Fin K → Fin 6 × A := Function.invFun pack
    have left : Function.LeftInverse input pack := Function.leftInverse_invFun pack.injective
    refine ⟨fun _ u a => pack (tag u,a),
      fun s y i => cmd s (decoder 4 (input i).1 y) (input i).2, fun i => (input i).2, ?_⟩
    intro s w a
    simp only [left _, decode_exact, and_self]

theorem joint_bits {n : ℕ} (cmd : S → V 4 → (Fin n → Bool) → Z)
    (ident : ∃ s, ∀ a, Function.Injective (fun u => cmd s u a)) (K : ℕ) :
    Joint cmd K ↔ 6 * 2^n ≤ K := by
  simpa using joint_iff cmd ident K

end

end D0.Condensed.TorusDecoder
