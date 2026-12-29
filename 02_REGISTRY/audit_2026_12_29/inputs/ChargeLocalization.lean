import D0.Matter.HyperchargeBLDirectionBridge

/- A freely existential reading of the six state vectors is equivalent to the
   very neutrality it is used to infer. The converse even has one fixed
   linear charge probe and linearly independent, hence nonzero, states.
   No assertion that the states so manufactured are physically available. -/
namespace D0Audit.Charge
open D0.Spectral.DarkArchiveStructure D0.Bridge
open D0.Matter.HyperchargeBLDirectionBridge

def mark (i : Fin 6) : Fin 33 := ⟨i.val+1,by omega⟩

lemma mark_inj : Function.Injective mark := by
  intro i j eq
  have h : i.val+1 = j.val+1 := congrArg Fin.val eq
  exact Fin.ext (by omega)

lemma mark_pos (i : Fin 6) : mark i ≠ 0 := by
  intro eq
  have h : i.val+1 = 0 := congrArg Fin.val eq
  omega

lemma mark_zone (i : Fin 6) : zone (mark i) = 0 := by
  have h : (mark i).val < 9 := by unfold mark; simp; omega
  exact if_pos h

def tagged (X : Fin 6 → ℚ) (i : Fin 6) (w : Fin 33) : ℚ :=
  (if w = 0 then X i - 1 else 0) + (if w = mark i then 1 else 0)

lemma profile (X : Fin 6 → ℚ) (i : Fin 6) (z : Fin 3) :
    zoneSum (tagged X i) z = if z = 0 then X i else 0 := by
  have hz : zone 0 = 0 := rfl
  unfold zoneSum tagged
  rw [Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.sum_ite_eq']
  by_cases h : z = 0
  · simp [h,mark_zone,hz]
  · simp [h,Ne.symm h,mark_zone,hz]

lemma tagged_independent (X : Fin 6 → ℚ) : LinearIndependent ℚ (tagged X) := by
  rw [Fintype.linearIndependent_iff]
  intro c hc i
  have h := congrFun hc (mark i)
  have iff' (j : Fin 6) : mark i = mark j ↔ i = j := mark_inj.eq_iff
  simp [Finset.sum_apply,tagged,mark_pos,iff'] at h
  exact h

def realize (X : Fin 6 → ℚ) (hx : X 5 = 0) : KernelChargeLocalizationAssumption X where
  state := tagged X
  read := fun p => p 0
  zero := rfl
  represents i := by simp [profile]
  kernel := (kernel_iff_balanced _).mpr (by intro z; simp [profile,hx])

theorem has_localization_iff_neutral (X : Fin 6 → ℚ) :
    Nonempty (KernelChargeLocalizationAssumption X) ↔ X 5 = 0 := by
  constructor
  · rintro ⟨h⟩
    exact neutral_of_kernel_localization h
  · exact fun h => ⟨realize X h⟩

theorem independent_localization_iff_neutral (X : Fin 6 → ℚ) :
    (∃ R : KernelChargeLocalizationAssumption X, LinearIndependent ℚ R.state ∧
        R.read = fun p => p 0) ↔ X 5 = 0 := by
  constructor
  · rintro ⟨R,_,_⟩
    exact neutral_of_kernel_localization R
  · intro h
    exact ⟨realize X h,tagged_independent X,rfl⟩

theorem on_chosen_plane (a b : ℚ) :
    (∃ R : KernelChargeLocalizationAssumption (combo a b), LinearIndependent ℚ R.state ∧
        R.read = fun p => p 0) ↔ b = 0 := by
  rw [independent_localization_iff_neutral,nu_charge_eq_b]

#print axioms has_localization_iff_neutral
#print axioms independent_localization_iff_neutral
#print axioms on_chosen_plane
end D0Audit.Charge
