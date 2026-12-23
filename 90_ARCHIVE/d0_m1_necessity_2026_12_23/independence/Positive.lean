import Delivery

/-! One old affirmative answer per presentation scheme suffices.
No obligation to distinguish the negative preparations from each other.
Refusal may count as no. Its occurrence cannot turn a positive *decision*
into a nondecision on another setting of that same physical question. -/
namespace D0.Independent.Volume
open D0.Foundation.VerifiabilityNecessity
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}
  (r : View p) {R U D : Type} (e : v.Slot ≃ U × R)
  (a : R → Bool) (opp : D → R → Bool)

/-- The reference need not be the only true input. A single protocol
reports its Boolean decision on *all* submitted words. -/
def confirms :=
  ∀ π : U → Equiv.Perm R, ∃ (q : (R → Bool) → Bool) (read : U → (R → r.E) → Bool),
    q a = true ∧ (∀ j, q (opp j) = false) ∧
      ∀ u w y, available r (fun u i => e.symm (u,π u i)) u w y → read u y = q w

variable [Fintype R]

theorem confirms_iff :
    confirms r e a opp ↔ ∀ j, keeps r a (opp j) e := by
  constructor
  · intro h j π
    obtain ⟨q,read,t,f,l⟩ := h π
    exact ⟨binary,⟨inferInstanceAs (Nontrivial Bool),inferInstanceAs (Nontrivial Bool),
      ⟨()⟩,fun _ _ _ _ => rfl⟩,q,read,by change q a ≠ q (opp j); simp [t,f],l⟩
  intro h π
  let t := fun u i => e.symm (u,π u i)
  let clear := fun i => ∀ u, t u i ∉ v.blind p
  let q := fun w : R → Bool => decide (∀ i, clear i → w i = a i)
  let read := fun (u : U) (y : R → r.E) => q (fun i => takeBit r t i u y)
  refine ⟨q,read,by simp [q],fun j => ?_,fun u w y g => ?_⟩
  · obtain ⟨i,ne,ok⟩ := (distinguish_iff r t a (opp j)).mp (h j π)
    exact decide_eq_false fun yes => ne (yes i ok).symm
  have eq : (∀ i, clear i → takeBit r t i u y = a i) ↔ (∀ i, clear i → w i = a i) := by
    refine forall_congr' fun i => ?_
    by_cases ok : clear i
    · rw [take_correct r t ok u w y g]
    simp [ok]
  exact decide_eq_decide.mpr eq

theorem receipt :
    confirms r e a opp ↔ ∀ j, (v.blind p).card < (differs a (opp j)).card := by
  rw [confirms_iff]
  exact forall_congr' fun j => pair_iff r _ _ e

end
end D0.Independent.Volume

namespace D0.Independent.History
open Filter Topology
noncomputable section

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {a : ∀ n, Volume (J n) (y n)} (f : ∀ n, History (a n))

def affirmative := ∀ b : ℕ, ∀ᶠ n in atTop, ∀ i,
  Volume.confirms ((f n).view.partAt i) ((f n).index i)
    (Ask.data ((f n).query i) (f n).start)
    (fun j : Fin b => Ask.data ((f n).query i) (Ask.change (f n).start j.val))

theorem only_yes : affirmative f ↔ retained f := by
  unfold affirmative
  simp_rw [Volume.confirms_iff]
  constructor
  · intro ok j
    exact (ok (j+1)).mono fun _ good i => good i ⟨j,Nat.lt_succ_self _⟩
  intro h b
  have all : ∀ᶠ n in atTop, ∀ j ∈ Finset.range b, ∀ i, (f n).compare i j :=
    (Filter.eventually_all_finset _).mpr (fun j _ => h j)
  exact all.mono fun _ good i j => good _ (Finset.mem_range.mpr j.isLt) i

end
end D0.Independent.History
