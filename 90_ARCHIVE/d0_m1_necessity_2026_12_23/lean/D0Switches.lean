import D0FirstReturn

/-!
Exact readdressing power needed for unrestricted first-return questions.
Two independent relays, with polarities chosen before either submission.
Every subset of the given size must be reachable. Arbitrary permutations
are unnecessary. A single layer of disjoint exchanges on each side suffices.
-/

namespace D0.Physical
open D0.GRFinish D0GRExecution

abbrev Relays (n : ℕ) := Equiv.Perm (Fin n) → Prop

def reaches {n : ℕ} (P : Relays n) :=
  ∀ A B : Finset (Fin n), A.card = B.card → ∃ p, P p ∧ A.image p = B

def universal {n : ℕ} (P Q : Relays n) :=
  ∀ A B Z : Finset (Fin n), registersBefore A B Z →
    ∃ w : Plan ⟨n,A,B,Z⟩, P w.1 ∧ Q w.2.1 ∧ safe _ w

theorem same_outside (r : Reading) (w : Plan r) (ok : safe r w)
    (x : Fin r.size) (hx : x ∉ r.last) :
    x ∈ r.left.image w.1 ↔ x ∈ r.right.image w.2.1 := by
  obtain ⟨a,b⟩ := ok x hx false
  have e := ((returnsLetter_iff _ _).mp a).trans ((returnsLetter_iff _ _).mp b).symm
  by_cases l : x ∈ r.left.image w.1 <;> by_cases u : x ∈ r.right.image w.2.1 <;>
    simp [delivered,l,u] at e ⊢

theorem remap (r : Reading) (P Q : Relays r.size) (left : reaches P) (right : reaches Q)
    (ready : r.possible) : ∃ w : Plan r, P w.1 ∧ Q w.2.1 ∧ safe r w := by
  obtain ⟨p,q,o,ok⟩ := (early_iff_old _ _ _).mp ready
  obtain ⟨a,pa,ha⟩ := left r.left _ (Finset.card_image_of_injective _ p.injective).symm
  obtain ⟨b,qb,hb⟩ := right r.right _ (Finset.card_image_of_injective _ q.injective).symm
  refine ⟨(a,b,o),pa,qb,?_⟩
  simp only [safe,ha,hb]
  exact ok

/-- With an empty second table every positive position in the first
table has to be sent into the late set. If their sizes agree it must
hit exactly this set. Reversing the roles tests the second relay. -/
theorem relays_iff {n : ℕ} (P Q : Relays n) :
    universal P Q ↔ reaches P ∧ reaches Q := by
  constructor
  · intro h
    constructor
    · intro A Z size
      have ok := (first_reading_iff A ∅ Z).mpr (by simp [size])
      obtain ⟨w,p,_,s⟩ := h A ∅ Z ok
      refine ⟨w.1,p,Finset.eq_of_subset_of_card_le ?_ ?_⟩
      · intro x mem
        by_contra z
        have hit := (same_outside ⟨n,A,∅,Z⟩ w s x z).mp mem
        simp at hit
      · rw [Finset.card_image_of_injective A w.1.injective,size]
    · intro A Z size
      have ok := (first_reading_iff ∅ A Z).mpr (by simp [size])
      obtain ⟨w,_,q,s⟩ := h ∅ A Z ok
      refine ⟨w.2.1,q,Finset.eq_of_subset_of_card_le ?_ ?_⟩
      · intro x mem
        by_contra z
        have hit := (same_outside ⟨n,∅,A,Z⟩ w s x z).mpr mem
        simp at hit
      · rw [Finset.card_image_of_injective A w.2.1.injective,size]
  · rintro ⟨l,r⟩ A B Z ready
    exact remap ⟨n,A,B,Z⟩ P Q l r ready

/-- Exchange precisely the two set differences. All common positions stay
fixed. The proof works for any bijection between the differences. -/
theorem supported_exchange {n : ℕ} (A B : Finset (Fin n)) (same : A.card = B.card) :
    ∃ p : Equiv.Perm (Fin n), Function.Involutive p ∧ A.image p = B ∧
      ∀ x, x ∉ A → x ∉ B → p x = x := by
  let D := A \ B
  let E := B \ A
  obtain ⟨p,h⟩ := (exact_same_ranks D E).mpr (Finset.card_sdiff_comm same)
  have toE (x : Fin n) (hx : x ∈ D) : p x ∈ E :=
    h ▸ Finset.mem_image_of_mem p hx
  have toD (x : Fin n) (hx : x ∈ E) : p.symm x ∈ D := by
    rw [← h] at hx
    obtain ⟨y,hy,rfl⟩ := Finset.mem_image.mp hx
    simpa using hy
  have dis (x : Fin n) (hx : x ∈ E) : x ∉ D := by
    exact fun u => (Finset.mem_sdiff.mp hx).2 (Finset.mem_sdiff.mp u).1
  let f := fun x : Fin n => if x ∈ D then p x else if x ∈ E then p.symm x else x
  have invol : Function.Involutive f := by
    intro x
    by_cases d : x ∈ D
    · have en := toE x d
      simp [f,d,dis _ en,en]
    by_cases e : x ∈ E
    · simp [f,d,e,toD x e]
    simp [f,d,e]
  refine ⟨invol.toPerm f,invol,Finset.eq_of_subset_of_card_le ?_ ?_,?_⟩
  · intro y hit
    obtain ⟨x,hx,rfl⟩ := Finset.mem_image.mp hit
    change f x ∈ B
    by_cases d : x ∈ D
    · simpa [f,d] using (Finset.mem_sdiff.mp (toE x d)).1
    have a : x ∈ B := by
      by_contra neg
      exact d (Finset.mem_sdiff.mpr ⟨hx,neg⟩)
    have b : x ∉ E := fun t => (Finset.mem_sdiff.mp t).2 hx
    simpa [f,d,b] using a
  · rw [Finset.card_image_of_injective _ (invol.toPerm f).injective,same]

  · intro x ha hb
    change f x = x
    simp [f,D,E,ha,hb]

theorem one_layer (n : ℕ) :
    reaches (n := n) (fun p => Function.Involutive p) := by
  intro A B same
  obtain ⟨p,h,e,_⟩ := supported_exchange A B same
  exact ⟨p,h,e⟩

def exchanges (r : Reading) (w : Plan r) :=
  Function.Involutive w.1 ∧ Function.Involutive w.2.1

theorem exchange_plan (r : Reading) (p : r.possible) :
    ∃ w : Plan r, exchanges r w ∧ safe r w := by
  obtain ⟨w,a,b,h⟩ := remap r _ _ (one_layer _) (one_layer _) p
  exact ⟨w,⟨a,b⟩,h⟩

end D0.Physical
