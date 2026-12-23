import Volume

/-! Freeze the physical permutation and the records. A recoding names old
requests by already present ranks plus a finite, input-independent tag.
One surviving address suffices. No probability, density or equation of
motion occurs in the test. -/
namespace D0.Independent
open D0.Foundation.VerifiabilityNecessity
noncomputable section
open scoped Classical

/-- Every realised record is used, including a refusal or a late branch.
The two line labels in the kernel do not prove physical independence. -/
def verifiable {E : Type} (out : Bool → Bool → Set E) : Prop :=
  ∃ (P : VerificationProtocol), VerificationContract P ∧
    ∃ (encode : Bool → P.State) (read : E → P.Record),
      encode false ≠ encode true ∧ ∀ s m y, y ∈ out s m → read y = P.record (encode m)

theorem clash {E : Type} {out : Bool → Bool → Set E} (ok : verifiable out)
    {s t : Bool} {y : E} (a : y ∈ out s false) (b : y ∈ out t true) : False := by
  obtain ⟨_,h,_,_,ne,e⟩ := ok
  exact ne (record_injective h ((e _ _ _ a).symm.trans (e _ _ _ b)))

def binary : VerificationProtocol where
  State := Bool
  Record := Bool
  Line := Bool
  Catalogue := Unit
  record := id
  compare _ _ x y := decide (x ≠ y)

theorem decoded {E : Type} {out : Bool → Bool → Set E} (read : E → Bool)
    (h : ∀ s m y, y ∈ out s m → read y = m) : verifiable out := by
  refine ⟨binary,⟨?_,?_,?_,fun _ _ _ _ => ?_⟩,id,read,by change false ≠ true; decide,h⟩
  · exact inferInstanceAs (Nontrivial Bool)
  · exact inferInstanceAs (Nontrivial Bool)
  · exact ⟨()⟩
  rfl

namespace Volume
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}

/-- A later test can have as much extra information as desired. It has
to include B and one common *possible* receipt on an erased pair. -/
structure View {v : Volume I x} (p : v.Plan) where
  E : Type
  out : v.Slot → Bool → Bool → Set E
  bit : v.Slot → E → Bool
  keep : ∀ i s m y, y ∈ out i s m → bit i y = (p i.1).send i.2 s m
  live : ∀ i s m, (out i s m).Nonempty
  shared : ∀ i ∈ v.blind p, ∃ s t y, y ∈ out i s false ∧ y ∈ out i t true

def direct (p : v.Plan) : View p where
  E := Bool
  out i s m := {(p i.1).send i.2 s m}
  bit _ := id
  keep _ _ _ _ h := h
  live _ _ _ := Set.singleton_nonempty _
  shared i h := by
    obtain ⟨s,t,e⟩ := ((p i.1).erase_iff _).mp (Finset.mem_filter.mp h).2
    exact ⟨s,t,_,rfl,e⟩

theorem View.test (r : View p) (i : v.Slot) :
    verifiable (r.out i) ↔ i ∉ v.blind p := by
  constructor
  · intro ok bad
    obtain ⟨_,_,_,a,b⟩ := r.shared i bad
    exact clash ok a b
  intro good
  have ne (s t : Bool) : (p i.1).send i.2 s false ≠ (p i.1).send i.2 t true :=
    fun e => good (Finset.mem_filter.mpr
      ⟨Finset.mem_univ i,((p i.1).erase_iff _).mpr ⟨s,t,e⟩⟩)
  apply decoded (fun y => decide (r.bit i y ≠ (p i.1).send i.2 false false))
  intro s m y hy
  have el : i.2 ∉ (p i.1).blind := fun h =>
    good (Finset.mem_filter.mpr ⟨Finset.mem_univ i,h⟩)
  rw [Order.blind_iff,not_not] at el
  rw [r.keep _ _ _ _ hy]
  cases m with
  | false => cases s <;> simp [el]
  | true => simp [(ne false s).symm]

/-- Only one mark must still be repeatable in the image of the old register.
The recoding, tag and the chosen address are fixed before preparing either
bit or choosing either implementation of the answer. -/
def stable (r : View p) (b : ℕ) :=
  ∀ e : Fin v.base ↪ v.Slot × Fin b, ∃ j, verifiable (r.out (e j).1)

theorem cutoff (r : View p) (b : ℕ) :
    stable r b ↔ (v.blind p).card * b < v.base := by
  have c : Fintype.card (↥(v.blind p) × Fin b) = (v.blind p).card * b := by simp
  constructor
  · intro h
    by_contra! bad
    obtain ⟨e⟩ := Function.Embedding.nonempty_of_card_le
      (α := Fin v.base) (β := ↥(v.blind p) × Fin b) (by simpa only [Fintype.card_fin,c] using bad)
    let f : Fin v.base ↪ v.Slot × Fin b :=
      ⟨fun i => ((e i).1.val, (e i).2), fun i j eq =>
        e.injective (Prod.ext (Subtype.ext (Prod.mk.inj eq).1) (Prod.mk.inj eq).2)⟩
    obtain ⟨i,k⟩ := h f
    exact (r.test _).mp k (e i).1.property
  intro h e
  by_contra! bad
  have erased (j) : (e j).1 ∈ v.blind p := by
    by_contra hn
    exact bad j ((r.test _).mpr hn)
  let f : Fin v.base ↪ ↥(v.blind p) × Fin b :=
    ⟨fun i => (⟨(e i).1,erased i⟩, (e i).2), fun _ _ eq =>
      e.injective (Prod.ext (congr_arg Subtype.val (Prod.mk.inj eq).1) (Prod.mk.inj eq).2)⟩
  have g := Fintype.card_le_of_embedding f
  rw [c,Fintype.card_fin] at g
  exact (not_le.mpr h) g

end Volume
end
end D0.Independent
