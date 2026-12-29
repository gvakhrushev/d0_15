import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Fintype.EquivFin
import Mathlib.Data.Fintype.Prod

/- An information audit of the finite comparison in D8/M1 (57)-(59), (77).
   All command words and all expense words are realizable. Only the first
   receiver knows the first signs and the retained tag. Both answers have
   to be recoverable at each site after the message is written.
   No probability model, physical timing, or implementation is inferred. -/
set_option autoImplicit false
noncomputable section
namespace Audit.TwoAnswers

abbrev Bits (n : ℕ) := Fin n → Bool
variable {S U Z : Type} {n : ℕ}

def possible (tag : U → Z) (cmd : S → U → Bits n → Bits n) (k : ℕ) : Prop :=
  ∃ (encode : S → U → Bits n → Fin k)
    (first : S → Z → Fin k → Bits n) (second : Fin k → Bits n),
    ∀ s u y, first s (tag u) (encode s u y) = cmd s u y ∧ second (encode s u y) = y

theorem size (n : ℕ) : Fintype.card (Bits n) = 2^n := by
  simp [Bits]

theorem budget_iff [Fintype U] [DecidableEq Z]
    (tag : U → Z) (cmd : S → U → Bits n → Bits n)
    (ident : ∃ s, ∀ y, Function.Injective (fun u => cmd s u y)) (k : ℕ) :
    possible tag cmd k ↔ ∀ z, Fintype.card {u // tag u = z} * 2^n ≤ k := by
  constructor
  · rintro ⟨send,d₁,d₂,ok⟩ z
    obtain ⟨s,hs⟩ := ident
    let f : {u // tag u = z} × Bits n → Fin k := fun w => send s w.1.val w.2
    have hi : Function.Injective f := by
      rintro ⟨⟨u,hu⟩,y⟩ ⟨⟨v,hv⟩,w⟩ he
      change send s u y = send s v w at he
      have eqy : y = w := (ok s u y).2.symm.trans ((congrArg d₂ he).trans (ok s v w).2)
      subst w
      have eqz : tag u = tag v := hu.trans hv.symm
      have eqc : cmd s u y = cmd s v y := by
        rw [← (ok s u y).1, ← (ok s v y).1, he, eqz]
      have eq : u = v := hs y eqc
      subst v
      rfl
    simpa only [Fintype.card_prod, size, Fintype.card_fin] using Fintype.card_le_of_injective f hi
  · intro h
    let m := k / (2^n)
    have pos : 0 < (2:ℕ)^n := Nat.pow_pos (by decide)
    have hx : ∀ z, Nonempty ({u // tag u = z} ↪ Fin m) := by
      intro z
      apply Function.Embedding.nonempty_of_card_le
      rw [Fintype.card_fin]
      exact (Nat.le_div_iff_mul_le pos).mpr (h z)
    let idx (z : Z) := Classical.choice (hx z)
    have hy : Nonempty (Fin m × Bits n ↪ Fin k) := by
      apply Function.Embedding.nonempty_of_card_le
      rw [Fintype.card_prod, size, Fintype.card_fin, Fintype.card_fin]
      exact Nat.div_mul_le_self k (2^n)
    let pack := Classical.choice hy
    let fill : Bits n := fun _ => false
    let recover (s : S) (z : Z) (w : Fin m × Bits n) : Bits n :=
      Function.extend (idx z) (fun u => cmd s u.val w.2) (fun _ => fill) w.1
    refine ⟨fun _ u y => pack (idx (tag u) ⟨u,rfl⟩,y),
      fun s z => Function.extend pack (recover s z) (fun _ => fill),
      Function.extend pack Prod.snd (fun _ => fill), ?_⟩
    intro s u y
    simp only [pack.injective.extend_apply, recover, (idx (tag u)).injective.extend_apply, and_self]

/-- Formula (59) in bits. A negative sign is false. -/
def command (label : U → Bits n) (s : Bits n) (u : U) (y : Bits n) : Bits n :=
  fun i => (s i ^^ label u i) ^^ y i

/-- Formula (77) on the negative first sign. On a positive first sign
the old-break example does not switch the rule. -/
def oldCommand (label : U → Bits n) (s : Bits n) (u : U) (y : Bits n) : Bits n :=
  fun i => (s i ^^ (if s i then false else label u i)) ^^ y i

theorem both_cases [Fintype U] [DecidableEq Z] (tag : U → Z)
    (label : U ↪ Bits n) (k : ℕ) :
    (possible tag (command label) k ∧ possible tag (oldCommand label) k) ↔
       ∀ z, Fintype.card {u // tag u = z} * 2^n ≤ k := by
  have cancel (x z b : Bool) (he : (x ^^ b) = (z ^^ b)) : x = z := by
    cases b <;> cases x <;> cases z <;> trivial
  have hi : ∃ s, ∀ y, Function.Injective (fun u => command label s u y) := by
    refine ⟨fun _ => false, ?_⟩
    intro y u v h
    apply label.injective
    funext i
    apply cancel _ _ (y i)
    simpa [command] using congrFun h i
  have hj : ∃ s, ∀ y, Function.Injective (fun u => oldCommand label s u y) := by
    refine ⟨fun _ => false, ?_⟩
    intro y u v h
    apply label.injective
    funext i
    apply cancel _ _ (y i)
    simpa [oldCommand] using congrFun h i
  rw [budget_iff tag _ hi,budget_iff tag _ hj, and_self]
#print axioms budget_iff
#print axioms both_cases
end Audit.TwoAnswers
