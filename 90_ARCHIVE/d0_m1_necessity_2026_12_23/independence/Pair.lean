import Projection

/-! Compare only two prior preparations. Projection onto the common
readable quotient must still be defined on *every* word. Otherwise an
additional equality between different columns disappears. -/
namespace D0.Independent.Volume
open D0.Foundation.VerifiabilityNecessity
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}
  (r : View p) {R U : Type} (t : U → R → v.Slot) (a b : R → Bool)

def distinguishes :=
  ∃ P : VerificationProtocol, VerificationContract P ∧
    ∃ (state : (R → Bool) → P.State) (read : U → (R → r.E) → P.Record),
      state a ≠ state b ∧
        ∀ u w y, available r t u w y → read u y = P.record (state w)

variable [Fintype R]

theorem distinguish_iff :
    distinguishes r t a b ↔ ∃ j, a j ≠ b j ∧ ∀ u, t u j ∉ v.blind p := by
  constructor
  · rintro ⟨P,M,q,read,ne,ok⟩
    let pick := fun (w : R → Bool) i => if w i then a i else b i
    have live : ∃ s t, q (pick s) ≠ q (pick t) := by
      refine ⟨fun _ => true,fun _ => false,?_⟩
      simpa [pick] using ne
    obtain ⟨j,g,h,diff,rest⟩ := sensitive (q ∘ pick) live
    have outside (i) (hi : i ≠ j) : pick g i = pick h i := by simp [pick,rest i hi]
    refine ⟨j,fun eq => diff (congr_arg q ?_),fun u bad => ?_⟩
    · funext i
      by_cases h' : i = j
      · simp [h',pick,eq]
      exact outside i h'
    obtain ⟨y,seen,same⟩ := same_when_lost r t outside bad
    exact diff (record_injective M ((ok _ _ _ seen).symm.trans (ok _ _ _ same)))
  rintro ⟨j,ne,clear⟩
  exact ⟨binary,⟨inferInstanceAs (Nontrivial Bool),inferInstanceAs (Nontrivial Bool),
    ⟨()⟩,fun _ _ _ _ => rfl⟩,fun w => w j,takeBit r t j,ne,take_correct r t clear⟩

def differs := Finset.univ.filter fun j => a j ≠ b j

def keeps (e : v.Slot ≃ U × R) :=
  ∀ π : U → Equiv.Perm R, distinguishes r (fun u j => e.symm (u,π u j)) a b

theorem pair_iff (e : v.Slot ≃ U × R) :
    keeps r a b e ↔ (v.blind p).card < (differs a b).card := by
  rw [← cap r e,keeps,uniform]
  simp_rw [distinguish_iff,common_iff]
  refine forall_congr' fun π => ?_
  constructor
  · rintro ⟨j,ne,ok⟩
    exact ⟨⟨j,Finset.mem_filter.mpr ⟨Finset.mem_univ _,ne⟩⟩,ok⟩
  rintro ⟨j,ok⟩
  exact ⟨_,(Finset.mem_filter.mp j.property).2,ok⟩

end
end D0.Independent.Volume
