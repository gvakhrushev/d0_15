import D0.Matter.DSigmaRoleTransitionGraph

/-!
# D0-DSIGMA-ROLE-CYCLE-CARRIER-CANONICAL-NOGO-001

Fix the part order A → B → C → A. Every triangle has exactly one vertex in
each part. Independent permutations of these parts preserve the orientation
and the incidence relation “in different parts”. This subgroup already acts
transitively, so a labelling by triangle orbits cannot distinguish the five
operational roles. An internal role label is extra information.
-/

namespace D0.Matter.DSigmaRoleCycleCarrierNoGo

def numRoles : ℕ := Fintype.card DSigmaRoleTransitionGraph.Role

abbrev Triangle := Fin 9 × Fin 11 × Fin 13

def triangleCount : ℕ := Fintype.card Triangle

theorem triangle_count_eq : triangleCount = 1287 := by
  simp [triangleCount, Triangle]

def primitiveOrbit (x : Triangle) : Set Triangle :=
  {y | ∃ (a : Equiv.Perm (Fin 9)) (b : Equiv.Perm (Fin 11)) (c : Equiv.Perm (Fin 13)),
    (a x.1, b x.2.1, c x.2.2) = y}

theorem primitiveOrbit_eq_univ (x : Triangle) : primitiveOrbit x = Set.univ := by
  apply Set.eq_univ_of_forall
  rintro ⟨i, j, k⟩
  exact ⟨Equiv.swap x.1 i, Equiv.swap x.2.1 j, Equiv.swap x.2.2 k, by simp⟩

noncomputable def numCanonicalPrimitiveOrbits : ℕ := by
  classical
  exact (Finset.univ.image primitiveOrbit).card

theorem one_primitive_orbit : numCanonicalPrimitiveOrbits = 1 := by
  classical
  have h : primitiveOrbit = fun _ => Set.univ := funext primitiveOrbit_eq_univ
  unfold numCanonicalPrimitiveOrbits
  rw [h, Finset.image_const Finset.univ_nonempty, Finset.card_singleton]

theorem no_canonical_rank5_injection :
    ¬ ∃ f : Fin 5 → Fin 1, Function.Injective f := by
  rintro ⟨f, hf⟩
  have h := Fintype.card_le_of_injective f hf
  simp only [Fintype.card_fin] at h
  omega

theorem dsigma_role_cycle_carrier_canonical_nogo :
    triangleCount = 1287
      ∧ numCanonicalPrimitiveOrbits < numRoles
      ∧ ¬ ∃ f : Fin numRoles → Fin numCanonicalPrimitiveOrbits, Function.Injective f := by
  rw [one_primitive_orbit, numRoles, DSigmaRoleTransitionGraph.dsigma_transition_graph_has_five_nodes]
  exact ⟨triangle_count_eq, by decide, no_canonical_rank5_injection⟩

end D0.Matter.DSigmaRoleCycleCarrierNoGo
