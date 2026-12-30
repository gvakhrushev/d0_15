import Envelope

/-!
An order names every destination, not just its zone. The equality
challenge is issued after the stop. One finite decoder covers all
orders; padding and a free mode flag are unnecessary.
-/
noncomputable section
namespace D0.ScenePrice
open D0.JointTest
open Zone

def Orders : ℕ → Zone → Type
  | 0, _ => Unit
  | n+1, a => (Fin 11 × Orders n b) ⊕ (Fin 13 × Orders n c)
  | n+1, b => (Fin 9 × Orders n a) ⊕ (Fin 13 × Orders n c)
  | n+1, c => (Fin 9 × Orders n a) ⊕ (Fin 11 × Orders n b)

def tag {m n : ℕ} {Q : Type} (e : Q ≃ Fin n) :
    (Fin m × Q) ≃ Fin (m*n) :=
  (Equiv.prodCongr (Equiv.refl _) e).trans finProdFinEquiv

def addr {m n : ℕ} {L R : Type} (l : L ≃ Fin m) (r : R ≃ Fin n) :
    (L ⊕ R) ≃ Fin (m+n) := (Equiv.sumCongr l r).trans finSumFinEquiv

def number : (n : ℕ) → (s : Zone) → Orders n s ≃ Fin (entries n s)
  | 0, a => Fintype.equivFin Unit
  | 0, b => Fintype.equivFin Unit
  | 0, c => Fintype.equivFin Unit
  | n+1, a => addr (tag (number n b)) (tag (number n c))
  | n+1, b => addr (tag (number n a)) (tag (number n c))
  | n+1, c => addr (tag (number n a)) (tag (number n b))

theorem full_tree {Q : Type} (w : ℕ) (f : ℕ → Q → Prop) :
    ∃ T : Ticket Q, T.work ≤ w ∧ ∀ i < Nat.fib (w+1), f i ∈ T.outputs := by
  induction w using Nat.twoStepInduction generalizing f with
  | zero =>
    refine ⟨.stop (f 0), le_refl _, ?_⟩
    intro i hi
    norm_num at hi
    simp [Ticket.outputs, hi]
  | one =>
    refine ⟨.stop (f 0), Nat.zero_le _, ?_⟩
    intro i hi
    norm_num at hi
    simp [Ticket.outputs, hi]
  | more w h g =>
    obtain ⟨l, cl, coverL⟩ := g f
    obtain ⟨r, cr, coverR⟩ := h (fun i => f (Nat.fib (w+2)+i))
    refine ⟨.fork l r, ?_, ?_⟩
    · simp only [Ticket.work, max_le_iff]
      omega
    · intro i hi
      rw [Ticket.outputs, List.mem_append]
      by_cases small : i < Nat.fib (w+2)
      · exact .inl (coverL i small)
      · rw [show w+2+1 = w+1+2 by omega, Nat.fib_add_two, show w+1+1 = w+2 by omega] at hi
        right
        simpa only [Nat.add_sub_of_le (Nat.le_of_not_lt small)] using
          coverR (i-Nat.fib (w+2)) (by omega)

def CanSend (s : Zone) (n w : ℕ) : Prop :=
  ∃ T : Ticket (Orders n s), T.work ≤ w ∧ T.covers (fun x y => x = y)

theorem slots {s : Zone} {n w : ℕ} :
    CanSend s n w ↔ entries n s ≤ Nat.fib (w+1) := by
  constructor
  · rintro ⟨T, cost, answers⟩
    letI : Fintype (Orders n s) := Fintype.ofEquiv _ (number n s).symm
    have h := (T.lower late_equality answers).trans (Nat.fib_mono (Nat.succ_le_succ cost))
    rwa [Fintype.card_congr (number n s), Fintype.card_fin] at h
  · intro fitsAll
    obtain ⟨T,cost,all⟩ := full_tree w (fun i x => i = (number n s x).val)
    refine ⟨T,cost,?_⟩
    intro x
    refine ⟨_, all (number n s x).val (lt_of_lt_of_le (Fin.isLt _) fitsAll), ?_⟩
    intro y
    exact ⟨fun h => (number n s).injective (Fin.ext h), fun h => by rw [h]⟩

theorem enough (s : Zone) (n : ℕ) : CanSend s n (price s n + 2) :=
  slots.mpr (fits s n)

theorem actual_bill {s : Zone} {n w : ℕ} (hn : 0 < n) (h : CanSend s n w) :
    price s n + 2 ≤ w := by
  by_contra! cheap
  have hk := Nat.fib_mono (show w+1 ≤ price s n+2 by omega)
  exact (edge s hn).not_ge ((slots.mp h).trans hk)

theorem upgrade {s : Zone} {n w : ℕ} (h : price s n + 2 ≤ w) : CanSend s n w :=
  slots.mpr ((fits s n).trans (Nat.fib_mono (by omega)))

#print axioms number
#print axioms full_tree
#print axioms slots
#print axioms enough
#print axioms actual_bill

end D0.ScenePrice
