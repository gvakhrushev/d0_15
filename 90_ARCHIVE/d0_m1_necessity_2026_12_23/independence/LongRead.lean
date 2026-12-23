import Positive

/-! Negative control on the same comparison. A row can hold the truth
table of a question about the entire old input. Every pair of different
old states produces different letters on exactly half the rows. -/
namespace D0.Independent.LongRead
open Volume
noncomputable section
open scoped Classical

variable {D W : Type}

abbrev Rows (D W : Type) := (D → Bool) × W

def code (a : D) (r : Rows D W) := r.1 a

def invert (a : D) (r : Rows D W) : Rows D W :=
  (fun j => if j = a then !r.1 j else r.1 j, r.2)

theorem twice (a : D) : Function.Involutive (invert a (W := W)) := by
  intro r
  apply Prod.ext
  · funext j
    by_cases h : j = a <;> simp [invert,h]
  rfl

variable [Fintype D] [Fintype W]

theorem half (a b : D) (ne : a ≠ b) :
    2 * (differs (code a (W := W)) (code b)).card = Fintype.card (Rows D W) := by
  let z := differs (code a (W := W)) (code b)
  let f := invert a (W := W)
  have inv : Function.Involutive f := twice a
  have test (j : Rows D W) : f j ∈ z ↔ j ∉ z := by
    simp [f,z,invert,differs,code,Ne.symm ne]
  have image : z.image f = Finset.univ \ z := by
    ext i
    constructor
    · intro h
      obtain ⟨j,k,eq⟩ := Finset.mem_image.mp h
      subst i
      exact Finset.mem_sdiff.mpr ⟨Finset.mem_univ _,fun e => (test _).mp e k⟩
    intro h
    exact Finset.mem_image.mpr ⟨f i,(test i).mpr (Finset.mem_sdiff.mp h).2,inv i⟩
  have n := congr_arg Finset.card image
  rw [Finset.card_image_of_injective _ inv.injective,
    Finset.card_sdiff_of_subset (Finset.subset_univ z),Finset.card_univ] at n
  have k := Finset.card_le_univ z
  change 2 * z.card = _
  omega

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}

theorem passes {U : Type} (r : View p) (e : v.Slot ≃ U × Rows D W)
    (few : 2 * (v.blind p).card < Fintype.card (Rows D W)) (a : D) :
    confirms r e (code a) (fun j : {b // a ≠ b} => code j.val) := by
  rw [receipt]
  intro j
  rw [← half a j.val j.property] at few
  omega

/-- A detector with two settings. At u only the u-th position can be
verified. Recovery of the old repeated message still works. No common
decision on all finer inputs can extend it. -/
theorem repetition_only :
    (∀ u b : Bool, (fun _ : Bool => b) u = b) ∧
    ¬ ∃ (q : (Bool → Bool) → Bool) (d : Bool → Bool → Bool),
      q (fun _ => false) ≠ q (fun _ => true) ∧ ∀ u w, d u (w u) = q w := by
  refine ⟨fun _ _ => rfl,?_⟩
  rintro ⟨q,d,k,h⟩
  exact k ((h false (fun _ => false)).symm.trans ((h false id).trans
    ((h true id).symm.trans (h true (fun _ => true)))))

end
end D0.Independent.LongRead
