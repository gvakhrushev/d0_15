import D0.Foundation.ZoneConnectivity
import D0.SelfReading.RawSceneGraph

/-!
# D0-P-INVARIANT-MINIMAL-001

The graph and the list of swaps are independent inputs. Check the endpoints
of the literal list against the adjacent moves in ZoneConnectivity, then use
the connectivity proof. Iteration stops once each reachable vertex belongs
to the orbit. A classifier must separate unequal degrees for the converse.
-/

namespace D0.Foundation.InvariantMinimal

open D0.SelfReading.RawSceneGraph ZoneConnectivity

def zoneOf := lab

def adj (i j : Fin 33) : Prop := zoneOf i ≠ zoneOf j

instance : DecidableRel adj := fun i j => by unfold adj; infer_instance

def deg (i : Fin 33) : ℕ := (Finset.univ.filter (adj i)).card

theorem deg_by_part (i : Fin 33) : deg i = ![24,22,20] (zoneOf i) := by
  change deg i = ![24,22,20] (lab i)
  rw [← degree_by_part, deg, Finset.card_filter, degree]
  apply Finset.sum_congr rfl
  intro j _
  simp [adj, zoneOf, Aadj]

theorem degree_zone (i j : Fin 33) : deg i = deg j ↔ zoneOf i = zoneOf j := by
  rw [deg_by_part, deg_by_part]
  have inj : Function.Injective (![24,22,20] : Fin 3 → ℕ) := by
    intro a b
    fin_cases a <;> fin_cases b <;> decide
  exact inj.eq_iff

theorem deg_three_values : (Finset.univ.image deg).card = 3 := by
  rw [show deg = (![24,22,20] : Fin 3 → ℕ) ∘ zoneOf from funext deg_by_part,
      ← Finset.image_image]
  have h : Finset.univ.image zoneOf = Finset.univ := by decide
  rw [h]
  decide

/-- The two part boundaries are omitted explicitly, without a zone test. -/
private def endpoints : List (Fin 33 × Fin 33) :=
  [(0,1), (1,2), (2,3), (3,4), (4,5), (5,6), (6,7), (7,8),
   (9,10), (10,11), (11,12), (12,13), (13,14), (14,15), (15,16), (16,17), (17,18), (18,19),
   (20,21), (21,22), (22,23), (23,24), (24,25), (25,26),
   (26,27), (27,28), (28,29), (29,30), (30,31), (31,32)]

def gens : List (Equiv.Perm (Fin 33)) := endpoints.map fun p => Equiv.swap p.1 p.2

def step (s : Finset (Fin 33)) : Finset (Fin 33) :=
  s ∪ s.biUnion (fun x => (gens.map (fun g => g x)).toFinset)

def orbit (i : Fin 33) : Finset (Fin 33) := step^[33] {i}

theorem step_constant {α : Type*} {c : Fin 33 → α}
    (hc : ∀ g ∈ gens, ∀ x, c (g x) = c x)
    {s : Finset (Fin 33)} {v : α} (hs : ∀ x ∈ s, c x = v) :
    ∀ x ∈ step s, c x = v := by
  intro x hx
  simp only [step, Finset.mem_union, Finset.mem_biUnion, List.mem_toFinset,
    List.mem_map] at hx
  rcases hx with hx | ⟨y, hy, g, hg, rfl⟩
  · exact hs x hx
  · rw [hc g hg y]; exact hs y hy

theorem classifier_constant_on_orbits {α : Type*} {c : Fin 33 → α}
    (hc : ∀ g ∈ gens, ∀ x, c (g x) = c x) :
    ∀ i : Fin 33, ∀ j ∈ orbit i, c j = c i := by
  intro i
  have key : ∀ n : ℕ, ∀ j ∈ step^[n] ({i} : Finset (Fin 33)), c j = c i := by
    intro n
    induction n with
    | zero => intro j hj; simp only [Function.iterate_zero, id_eq,
        Finset.mem_singleton] at hj; rw [hj]
    | succ n ih =>
        intro j hj
        rw [Function.iterate_succ_apply'] at hj
        exact step_constant hc ih j hj
  simpa only [orbit] using key 33

/-- An expanding finite set either stops or gains at least one point per step. -/
private theorem stabilize {α : Type*} [Fintype α] (f : Finset α → Finset α)
    (grow : ∀ s, s ⊆ f s) (x : α) (n : ℕ) (bound : Fintype.card α ≤ n) :
    f (f^[n] {x}) = f^[n] {x} := by
  have large : ∀ k, f (f^[k] {x}) ≠ f^[k] {x} → k < (f^[k] {x}).card := by
    intro k
    induction k with
    | zero => simp
    | succ k ih =>
      rw [Function.iterate_succ_apply']
      intro h
      have prev : f (f^[k] {x}) ≠ f^[k] {x} := fun e => h (congrArg f e)
      have strict : f^[k] {x} ⊂ f (f^[k] {x}) :=
        ⟨grow _, fun back => prev (Finset.Subset.antisymm back (grow _))⟩
      exact lt_of_le_of_lt (ih prev) (Finset.card_lt_card strict)
  exact by_contra fun h => (not_lt_of_ge ((Finset.card_le_univ _).trans bound)) (large n h)

theorem swap_zone (i j : Fin 33) (h : zoneOf i = zoneOf j) (x : Fin 33) :
    zoneOf (Equiv.swap i j x) = zoneOf x := by
  by_cases hi : x = i
  · subst x
    simpa using h.symm
  by_cases hj : x = j
  · subst x
    simpa using h
  rw [Equiv.swap_apply_of_ne_of_ne hi hj]

private theorem zone_fixed : ∀ g ∈ gens, ∀ x, zoneOf (g x) = zoneOf x := by
  have ok : endpoints.all (fun p => zoneOf p.1 == zoneOf p.2) = true := by decide
  intro g hg
  obtain ⟨p, hp, rfl⟩ := List.mem_map.mp hg
  exact swap_zone _ _ (eq_of_beq (List.all_eq_true.mp ok p hp))

private theorem swap_adjacent (a b : Fin 33) (hv : b.val = a.val + 1)
    (hz : zone a = zone b) : Equiv.swap a b ∈ gens := by
  have cover : ∀ i : Fin 33, i.val + 1 < 33 → zone i = zone (i+1) →
      (i, i+1) ∈ endpoints := by decide
  have h : a.val + 1 < 33 := by omega
  have e : b = a + 1 := Fin.ext (by rw [hv, Fin.val_add, Fin.val_one, Nat.mod_eq_of_lt h])
  subst b
  exact List.mem_map.mpr ⟨_, cover a h hz, rfl⟩

attribute [irreducible] step orbit

theorem mem_orbit_iff_reach (i j : Fin 33) : j ∈ orbit i ↔ Reach i j := by
  constructor
  · exact fun h => sameZone_imp_reach i j (classifier_constant_on_orbits (c := zoneOf) zone_fixed i j h).symm
  have grow : ∀ s, s ⊆ step s := by intro s; rw [step]; exact Finset.subset_union_left
  have closed : step (orbit i) = orbit i := by
    rw [orbit]
    exact stabilize step grow i 33 (by simp)
  intro h
  induction h with
  | refl =>
    have keep : ∀ n, i ∈ step^[n] ({i} : Finset (Fin 33)) := by
      intro n
      induction n with
      | zero => simp
      | succ n ih => rw [Function.iterate_succ_apply']; exact grow _ ih
    rw [orbit]
    exact keep 33
  | @tail a b _ edge ih =>
    have swap : Equiv.swap a b ∈ gens := by
      rcases edge with ⟨hv, hz⟩ | ⟨hv, hz⟩
      · exact swap_adjacent a b hv hz
      · rw [Equiv.swap_comm]
        exact swap_adjacent b a hv hz.symm
    rw [← closed, step]
    exact Finset.mem_union_right _ (Finset.mem_biUnion.mpr
      ⟨a, ih, List.mem_toFinset.mpr (List.mem_map.mpr ⟨_, swap, Equiv.swap_apply_left _ _⟩)⟩)

theorem mem_orbit_iff_zone (i j : Fin 33) : j ∈ orbit i ↔ zoneOf i = zoneOf j :=
  (mem_orbit_iff_reach i j).trans (reach_iff_sameZone i j)

theorem deg_classifies_orbits (i j : Fin 33) : j ∈ orbit i ↔ deg i = deg j :=
  (mem_orbit_iff_zone i j).trans (degree_zone i j).symm

theorem orbit_eq_fibre (i : Fin 33) :
    orbit i = Finset.univ.filter fun j => zoneOf i = zoneOf j := by
  ext j
  simp only [Finset.mem_filter, Finset.mem_univ, true_and, mem_orbit_iff_zone]

theorem orbit_count_three : (Finset.univ.image orbit).card = 3 := by
  let fibre (z : Fin 3) := Finset.univ.filter fun j => z = zoneOf j
  rw [show orbit = fibre ∘ zoneOf from funext orbit_eq_fibre, ← Finset.image_image]
  have h : Finset.univ.image zoneOf = Finset.univ := by decide
  rw [h]
  decide

theorem invariant_minimal_meet {α : Type*} (c : Fin 33 → α)
    (hinv : ∀ g ∈ gens, ∀ x, c (g x) = c x)
    (hsep : ∀ i j : Fin 33, c i = c j → deg i = deg j) :
    ∀ i j : Fin 33, (c i = c j ↔ j ∈ orbit i) := by
  intro i j
  constructor
  · intro h
    exact (deg_classifies_orbits i j).mpr (hsep i j h)
  · intro h
    exact (classifier_constant_on_orbits hinv i j h).symm

end D0.Foundation.InvariantMinimal
