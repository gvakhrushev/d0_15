import Bundles

/-! Each experiment has one fixed column, globally. The same question
must be readable in every experiment, although the decoding can depend on
the column. The questions may be arbitrary functions of the whole word.
No adaptive access, simultaneous settings or extra tags are used. -/
namespace D0.Independent.Volume
open D0.Foundation.VerifiabilityNecessity
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}
  (r : View p) {J U : Type} (t : U → J → v.Slot)

def available (u : U) (w : J → Bool) (y : J → r.E) :=
  ∀ j, ∃ s, y j ∈ r.out (t u j) s (w j)

def commonFact :=
  ∃ P : VerificationProtocol, VerificationContract P ∧
    ∃ (state : (J → Bool) → P.State) (read : U → (J → r.E) → P.Record),
      (∃ a d, state a ≠ state d) ∧
        ∀ u w y, available r t u w y → read u y = P.record (state w)

theorem sensitive [Fintype J] {Y : Type} (f : (J → Bool) → Y)
    (live : ∃ a b, f a ≠ f b) :
    ∃ j a b, f a ≠ f b ∧ ∀ k ≠ j, a k = b k := by
  by_contra! no
  have step (j) (a b : J → Bool) (k : ∀ i ≠ j, a i = b i) : f a = f b := by
    by_contra n
    obtain ⟨i,h,e⟩ := no j a b n
    exact e (k i h)
  have closed (s : Finset J) : ∀ a b : J → Bool, (∀ i ∉ s, a i = b i) → f a = f b := by
    induction s using Finset.induction_on with
    | empty =>
      intro a b h
      exact congr_arg f (funext fun i => h i (by simp))
    | @insert j s _ ih =>
      intro a b h
      let c := Function.update a j (b j)
      refine (step j a c (fun i ne => by simp [c,ne])).trans (ih c b ?_)
      intro i hi
      by_cases e : i = j
      · simp [e,c]
      simpa [c,e] using h i (by simp [e,hi])
  obtain ⟨a,b,ne⟩ := live
  exact ne (closed Finset.univ a b (by simp))

theorem paired {i : v.Slot} (h : i ∈ v.blind p) (a b : Bool) :
    ∃ y, (∃ s, y ∈ r.out i s a) ∧ ∃ s, y ∈ r.out i s b := by
  obtain ⟨s,t,y,l,m⟩ := r.shared i h
  have both (c : Bool) : ∃ z, y ∈ r.out i z c := by
    cases c
    · exact ⟨s,l⟩
    exact ⟨t,m⟩
  exact ⟨y,both a,both b⟩

theorem same_when_lost {j : J} {u : U} {a b : J → Bool}
    (out : ∀ i ≠ j, a i = b i) (bad : t u j ∈ v.blind p) :
    ∃ y, available r t u a y ∧ available r t u b y := by
  have both (i) :
      ∃ y, (∃ s, y ∈ r.out (t u i) s (a i)) ∧ ∃ s, y ∈ r.out (t u i) s (b i) := by
    by_cases h : i = j
    · subst i
      exact paired r bad _ _
    rw [out i h]
    obtain ⟨y,hy⟩ := r.live (t u i) false (b i)
    exact ⟨y,⟨false,hy⟩,false,hy⟩
  choose y ye using both
  exact ⟨y,fun i => (ye i).1,fun i => (ye i).2⟩

def takeBit (j : J) (u : U) (y : J → r.E) :=
  decide (r.bit (t u j) (y j) ≠ (p (t u j).1).send (t u j).2 false false)

theorem take_correct {j : J} (h : ∀ u, t u j ∉ v.blind p)
    (u : U) (w : J → Bool) (y : J → r.E) (a : available r t u w y) :
    takeBit r t j u y = w j := by
  obtain ⟨s,ys⟩ := a j
  let i := t u j
  have clear : i.2 ∉ (p i.1).blind :=
    fun bad => h u (Finset.mem_filter.mpr ⟨Finset.mem_univ _,bad⟩)
  have good := clear
  rw [Order.blind_iff,not_not] at clear
  change decide (r.bit i (y j) ≠ (p i.1).send i.2 false false) = w j
  rw [r.keep i s (w j) (y j) ys]
  cases w j with
  | false => cases s <;> simp [clear]
  | true =>
    have ne : (p i.1).send i.2 s true ≠ (p i.1).send i.2 false false :=
      fun e => good (((p i.1).erase_iff _).mpr ⟨false,s,e.symm⟩)
    simp [ne]

theorem common_iff [Fintype J] :
    commonFact r t ↔ ∃ j, ∀ u, t u j ∉ v.blind p := by
  constructor
  · rintro ⟨P,M,f,read,live,ok⟩
    obtain ⟨j,a,b,ne,out⟩ := sensitive f live
    refine ⟨j,fun u bad => ?_⟩
    obtain ⟨y,ay,by'⟩ := same_when_lost r t out bad
    exact ne (record_injective M ((ok u a y ay).symm.trans (ok u b y by')))
  rintro ⟨j,h⟩
  exact ⟨binary,⟨inferInstanceAs (Nontrivial Bool),inferInstanceAs (Nontrivial Bool),
    ⟨()⟩,fun _ _ _ _ => rfl⟩,fun a => a j,takeBit r t j,
    ⟨fun _ => false,fun _ => true,by change false ≠ true; decide⟩,take_correct r t h⟩

end
end D0.Independent.Volume
