import Names

/-! The entire previous payload. A total readout must be defined for
arbitrary finer records. It must restore all previous answers on literal
repetitions. No choice of basis, linear projection or local decoder is
assumed. -/
namespace D0.Independent.Volume
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}
  (r : View p) {R U D : Type} (t : U → R → v.Slot) (z : R → D)

def projects :=
  ∃ (q : (R → Bool) → D → Bool) (read : U → (R → r.E) → D → Bool),
    (∀ a, q (a ∘ z) = a) ∧ ∀ u w y, available r t u w y → read u y = q w

variable [Fintype R]

theorem projects_iff :
    projects r t z ↔ ∀ d, ∃ j, z j = d ∧ ∀ u, t u j ∉ v.blind p := by
  constructor
  · rintro ⟨q,read,idle,ok⟩ d
    let write := fun (w : R → Bool) i => if z i = d then w i else false
    let test := fun (w : R → Bool) => q (write w) d
    have live : ∃ a b, test a ≠ test b := by
      refine ⟨fun _ => false,fun _ => true,?_⟩
      have e (b : Bool) : write (fun _ => b) =
          (fun i => if i = d then b else false) ∘ z := by rfl
      simp only [test,e,idle,if_true]
      decide
    obtain ⟨j,a,b,ne,diff⟩ := sensitive test live
    have outside (i) (hi : i ≠ j) : write a i = write b i := by
      simp only [write,diff i hi]
    have key : z j = d := by
      by_contra n
      have e : write a = write b := by
        funext i
        by_cases h : i = j
        · simp [write,h,n]
        exact outside i h
      exact ne (congr_arg (fun w => q w d) e)
    refine ⟨j,key,fun u bad => ?_⟩
    obtain ⟨y,c,k⟩ := same_when_lost r t outside bad
    exact ne (congrFun ((ok _ _ _ c).symm.trans (ok _ _ _ k)) d)
  intro h
  choose j good using h
  refine ⟨fun w d => w (j d),fun u y d => takeBit r t (j d) u y,
    fun a => funext fun d => congr_arg a (good d).1,fun u w y g => funext fun d => ?_⟩
  exact take_correct r t (good d).2 u w y g

variable (e : v.Slot ≃ U × R)

def restores :=
  ∀ π : U → Equiv.Perm R, projects r (fun u j => e.symm (u,π u j)) z

def group (d : D) := Finset.univ.filter fun j => z j = d

theorem restores_iff :
    restores r z e ↔ ∀ d, (v.blind p).card < (group z d).card := by
  have k (d) : uniform r e (group z d) ↔
      ∀ π : U → Equiv.Perm R, ∃ j, z j = d ∧ ∀ u, e.symm (u,π u j) ∉ v.blind p := by
    unfold uniform
    simp_rw [common_iff]
    refine forall_congr' fun π => ?_
    constructor
    · rintro ⟨j,h⟩
      exact ⟨_,(Finset.mem_filter.mp j.property).2,h⟩
    rintro ⟨j,l,h⟩
    exact ⟨⟨j,Finset.mem_filter.mpr ⟨Finset.mem_univ _,l⟩⟩,h⟩
  unfold restores
  simp_rw [projects_iff]
  rw [forall_comm]
  exact forall_congr' fun d => (k d).symm.trans (cap r e _)

/-- Any old alphabet suffices. Each old name has the same number of
distinct refinements, never re-used as another name's witness. -/
theorem replicated {b : ℕ} [Nonempty D] (n : (Fintype.card R) = v.base)
    (even : ∀ d, (group z d).card * b = Fintype.card R) (pos : 0 < b) :
    restores r z e ↔ stable r b := by
  rw [restores_iff,cutoff]
  have step (d) : (v.blind p).card < (group z d).card ↔ (v.blind p).card*b < v.base := by
    rw [← Nat.mul_lt_mul_right pos,even,n]
  simp_rw [step]
  simp

end
end D0.Independent.Volume
