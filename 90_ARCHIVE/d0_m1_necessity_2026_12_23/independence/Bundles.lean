import Tag

/-! Do not prescribe a specific bit as the outcome of verification.
A whole product of independently repeatable preparations can be used
and the verifier can choose any nonconstant observable of that word. -/
namespace D0.Independent.Volume
open D0.Foundation.VerifiabilityNecessity
noncomputable section

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}
  (r : View p) {b : ℕ} (e : Fin v.base ↪ v.Slot × Fin b)

def realised (w : Fin v.base → Bool) (y : Fin v.base → r.E) :=
  ∀ j, ∃ s, y j ∈ r.out (e j).1 s (w j)

def distinction :=
  ∃ P : VerificationProtocol, VerificationContract P ∧
    ∃ (state : (Fin v.base → Bool) → P.State) (read : (Fin v.base → r.E) → P.Record),
      (∃ a d, state a ≠ state d) ∧ ∀ w y, realised r e w y → read y = P.record (state w)

theorem common (bad : ∀ j, (e j).1 ∈ v.blind p) :
    ∃ y, ∀ w, realised r e w y := by
  choose s t y he using fun j => r.shared (e j).1 (bad j)
  refine ⟨y,fun w j => ?_⟩
  cases w j
  · exact ⟨s j,(he j).1⟩
  exact ⟨t j,(he j).2⟩

theorem product_iff : distinction r e ↔ ∃ j, verifiable (r.out (e j).1) := by
  constructor
  · rintro ⟨P,M,q,f,⟨a,d,ne⟩,same⟩
    by_contra! bad
    obtain ⟨y,h⟩ := common r e (fun j => by
      by_contra ok
      exact bad j ((r.test _).mpr ok))
    exact ne (record_injective M ((same a y (h a)).symm.trans (same d y (h d))))
  rintro ⟨j,P,M,enc,read,ne,test⟩
  refine ⟨P,M,fun w => enc (w j),fun y => read (y j),
    ⟨fun _ => false,fun _ => true,ne⟩,fun w y k => ?_⟩
  obtain ⟨s,se⟩ := k j
  exact test s _ _ se

theorem product_cutoff (b : ℕ) :
    (∀ f : Fin v.base ↪ v.Slot × Fin b, distinction r f) ↔ (v.blind p).card*b < v.base := by
  simp_rw [product_iff]
  exact cutoff r b

/-- There is a cover by finitely many ordinary calls with distinct tags.
A growing alphabet would change the test. -/
theorem bundle (b : ℕ) :
    (∀ f : Fin v.base ↪ v.Slot × Fin b, distinction r f) ↔ stable r b :=
  (product_cutoff r b).trans (cutoff r b).symm

end
end D0.Independent.Volume
