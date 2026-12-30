import OneReader

/-! Remove the numerical population premise for a fixed address.
Each grid line has 24 possible neighbours, split into 11 and 13.
Only pairs with both unilateral rivals enter the count. -/
noncomputable section
namespace D0.Addressed

open D0.Fourteen D0.OneReader D0.JointTest

abbrev Nbr := Fin 11 ⊕ Fin 13
abbrev Cell := Nbr × Nbr

def load : Nbr → ℕ
  | .inl _ => (counts 13).2.1
  | .inr _ => (counts 13).2.2

def choices (e : Cell) := load e.1 * load e.2

theorem total :
    (∑ e : Cell, choices e) = allOrders := by
  have h : (∑ v : Nbr, load v) = (counts 14).1 := by
    rw [Fintype.sum_sum_type]
    simp only [load, Finset.sum_const, Finset.card_univ, Fintype.card_fin, smul_eq_mul]
    rfl
  rw [Fintype.sum_prod_type]
  simp only [choices, ← Finset.mul_sum, ← Finset.sum_mul, h, allOrders, pow_two]

theorem each (e : Cell) : choices e ≤ maxCell := by
  have h : ∀ i, load i ≤ (counts 13).2.1 := by
    rintro (i|i)
    · exact le_rfl
    · exact sizes.2.2.1
  unfold choices maxCell
  rw [pow_two]
  exact Nat.mul_le_mul (h _) (h _)

open scoped Classical

def alone (G : Finset Cell) (f : Cell → Nbr) : Finset Cell :=
  G.filter (fun e => ∀ z ∈ G, f e = f z → e = z)

theorem few (G : Finset Cell) (large : 489 ≤ G.card) (f : Cell → Nbr)
    (back : Cell → Cell) (ident : ∀ x i, f (back (x,i)) = x)
    (inj : Function.Injective back) : (alone G f).card ≤ 3 := by
  let R := alone G f
  let domain := R ×ˢ (Finset.univ : Finset Nbr)
  let gen : Cell × Nbr → Cell := fun p => back (f p.1, p.2)
  have sing : ∀ e ∈ R, e ∈ G ∧ ∀ z ∈ G, f e = f z → e = z := by
    intro e h
    exact Finset.mem_filter.mp h
  have one : Set.InjOn gen ↑domain := by
    rintro ⟨x,i⟩ hx ⟨y,j⟩ hy same
    have he : (f x,i) = (f y,j) := inj same
    have eq := (sing x (Finset.mem_product.mp hx).1).2 y
      (sing y (Finset.mem_product.mp hy).1).1 (congrArg Prod.fst he)
    have hij : i = j := congrArg (fun z : Cell => z.2) he
    exact Prod.ext eq hij
  have sub : domain.image gen ⊆ Gᶜ ∪ R := by
    intro z hz
    obtain ⟨⟨e,i⟩, he, hz⟩ := Finset.mem_image.mp hz
    have er := (Finset.mem_product.mp he).1
    by_cases inG : z ∈ G
    · have h : f e = f z := by rw [← hz]; exact (ident (f e) i).symm
      have eq := (sing e er).2 z inG h
      exact Finset.mem_union_right _ (eq ▸ er)
    · exact Finset.mem_union_left _ (Finset.mem_compl.mpr inG)
  have count := (Finset.card_le_card sub).trans (Finset.card_union_le _ _)
  rw [Finset.card_image_of_injOn one, Finset.card_compl] at count
  simp only [domain, Finset.card_product, Finset.card_univ, Cell, Nbr, Fintype.card_prod,
    Fintype.card_sum, Fintype.card_fin] at count
  change R.card ≤ 3
  omega

def live (G : Finset Cell) :=
  G \ (alone G Prod.fst ∪ alone G Prod.snd)

theorem occupancy (G : Finset Cell) (large : 503 ≤ G.card) :
    497 ≤ (live G).card := by
  have h := few G (by omega) Prod.fst id (fun _ _ => rfl) Function.injective_id
  have k := few G (by omega) Prod.snd Prod.swap (fun _ _ => rfl) Prod.swap_injective
  have both := Finset.card_union_le (alone G Prod.fst) (alone G Prod.snd)
  have loss := Finset.le_card_sdiff (t := G)
    (s := alone G Prod.fst ∪ alone G Prod.snd)
  unfold live
  omega

theorem enough (G : Finset Cell) (large : 503 ≤ G.card) :
    allOrders ≤ (∑ e ∈ live G, choices e) + 79*maxCell := by
  have small : (live G)ᶜ.card ≤ 79 := by
    have h := occupancy G large
    rw [Finset.card_compl]
    simp only [Cell, Nbr, Fintype.card_prod, Fintype.card_sum, Fintype.card_fin]
    omega
  have bound := Finset.sum_le_card_nsmul (live G)ᶜ choices maxCell (fun e _ => each e)
  rw [smul_eq_mul] at bound
  calc
    _ = ∑ e : Cell, choices e := total.symm
    _ = _ := (Finset.sum_add_sum_compl (live G) choices).symm
    _ ≤ _ := Nat.add_le_add_left (bound.trans (Nat.mul_le_mul_right _ small)) _

theorem rival (G : Finset Cell) {e : Cell} (eg : e ∈ G)
    (f : Cell → Nbr) (notSingle : e ∉ alone G f) :
    ∃ z ∈ G, f e = f z ∧ e ≠ z := by
  by_contra! none
  exact notSingle (Finset.mem_filter.mpr ⟨eg, none⟩)

theorem both_rivals (G : Finset Cell) (e : ↥(live G)) :
    (∃ z ∈ G, e.val.1 = z.1 ∧ e.val ≠ z) ∧
    (∃ z ∈ G, e.val.2 = z.2 ∧ e.val ≠ z) := by
  obtain ⟨mem, exclusion⟩ := Finset.mem_sdiff.mp e.property
  exact ⟨rival G mem Prod.fst (fun h => exclusion (Finset.mem_union_left _ h)),
    rival G mem Prod.snd (fun h => exclusion (Finset.mem_union_right _ h))⟩

/-- Coordinates are just ranks within each allowed continuation set,
not a preferred physical coding. -/
abbrev Orders (G : Finset Cell) :=
  Σ e : ↥(live G), Fin (load e.val.1) × Fin (load e.val.2)

theorem orders_card (G : Finset Cell) :
    Fintype.card (Orders G) = ∑ e ∈ live G, choices e := by
  rw [Fintype.card_sigma]
  simp only [Fintype.card_prod, Fintype.card_fin]
  change (∑ e : ↥(live G), choices (e : Cell)) = _
  simpa using (Finset.sum_attach (live G) choices)

open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.ArchiveTest

theorem forced_at_one_address
    {F : FutureExecution} {E : TheoryVerification F.futureEmpiricalTheory}
    {I : Type} {S : Set (I → F.Outcome)} [Fintype ↥S]
    (W : SigmaWitness E) (history : ↥S → List (F.State × E.protocol.Line))
    (position : I → ℕ) {exp : I → List F.Action} {obs : I → F.Test}
    (reads : Reads history position exp obs)
    (G : Finset Cell) (large : 503 ≤ G.card)
    (embed : Orders G → ↥S) (distinct : Function.Injective embed)
    (reader : Ticket (I × ↥S)) :
    ∃ e : Orders G, Hard reader (probe W history position (embed e)) 181 := by
  let ask := fun e => probe W history position (embed e)
  have sep : Separates ask := by
    intro x y h
    exact distinct (separates W history position reads _ _ h)
  have h := enough G large
  rw [← orders_card] at h
  exact witness (b := 180) reader sep (populous h)

#print axioms both_rivals
#print axioms orders_card
#print axioms forced_at_one_address


#print axioms total
#print axioms few
#print axioms occupancy
#print axioms enough

end D0.Addressed
