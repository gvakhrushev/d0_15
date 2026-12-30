import Repack
import Readout

/-!
One old reference, arbitrary independently loadable pairs of slots.
A reader is fixed for each pair BEFORE the late reference is selected.
The price is the worst supplemental work; both slots are already paid.
-/
noncomputable section
namespace D0.Far
open D0.JointTest D0.ScenePrice

def Addressable (A U : Type) (w : ℕ) : Prop :=
  ∃ T : U → Ticket A, (∀ j, (T j).work ≤ w) ∧
    ∀ a : A, ∃ j, ∃ f ∈ (T j).outputs, ∀ q, f q ↔ a = q

theorem equivalent {A U : Type} {m u : ℕ} (e : A ≃ Fin m) (g : U ≃ Fin u)
    (pos : 0 < u) (w : ℕ) :
    Addressable A U w ↔ m ≤ Nat.fib (w+1)*u := by
  classical
  constructor
  · rintro ⟨T, cap, all⟩
    choose j f hf ex using all
    have occ (a : A) := List.mem_iff_get.mp (hf a)
    choose idx read using occ
    let key : A → Fin (Nat.fib (w+1)) × Fin u := fun a =>
      (⟨(idx a).val, lt_of_lt_of_le (idx a).isLt ((T (j a)).capacity.trans
        (Nat.fib_mono (Nat.succ_le_succ (cap (j a)))))⟩, g (j a))
    have inj : Function.Injective key := by
      intro a b same
      have x : (idx a).val = (idx b).val := congrArg (fun p => p.1.val) same
      have y : j a = j b := g.injective (congrArg Prod.snd same)
      have z := read a
      rw [List.get_eq_getElem] at z
      have zz := read b
      rw [List.get_eq_getElem] at zz
      have eqv : f a = f b := by
        rw [← z, ← zz]
        exact getElem_congr (by rw [y]) x _
      exact (ex a b).mp (by rw [eqv]; exact (ex b b).mpr rfl)
    simpa only [Fintype.card_fin,Fintype.card_prod] using
      Fintype.card_le_of_injective (key ∘ e.symm) (inj.comp e.symm.injective)
  · intro cap
    choose T hT full using fun j : U => full_tree w (fun i a => i*u+(g j).val = (e a).val)
    refine ⟨T,hT,?_⟩
    intro a
    let j := g.symm ⟨(e a).val % u,Nat.mod_lt _ pos⟩
    have x : (e a).val / u < Nat.fib (w+1) :=
      (Nat.div_lt_iff_lt_mul pos).mpr (lt_of_lt_of_le (e a).isLt cap)
    refine ⟨j,_,full j _ x,?_⟩
    intro q
    have y : (g j).val = (e a).val % u := by simp [j]
    rw [y, Nat.div_add_mod']
    exact ⟨fun h => e.injective (Fin.ext h), fun h => by rw [h]⟩

def paired (x : Zone) (n : ℕ) :
    (Orders n x × Orders n x) ≃ Fin (places x n) := by
  unfold places
  rw [pow_two]
  exact (Equiv.prodCongr (number n x) (number n x)).trans finProdFinEquiv

theorem old_work (s x : Zone) (T n w : ℕ) :
    Addressable (Orders (3*n+T) s) (Orders n x × Orders n x) w ↔ old s x T n ≤ w := by
  rw [equivalent (number (3*n+T) s) (paired x n) (room x n),old,subdivision]
  rfl

#print axioms equivalent
#print axioms paired
#print axioms old_work

end D0.Far
