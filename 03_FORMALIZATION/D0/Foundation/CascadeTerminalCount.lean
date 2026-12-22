import Mathlib.Tactic
import D0.Foundation.CascadeFloorShellClosure

/-!
# D0-CASCADE-TERMINAL-COUNT-001 — the least reflection-closed set

Two supplied radii generate exactly three under reflection about the
central radius. A larger invariant set can contain additional radii.
The sizes on `TorusShell` are a separate table. For an arbitrary scene
see `SceneCountReduction` and `M1CascadeSceneNoGo`.
-/

namespace D0.Foundation

open D0.Geometry

/-- The interior (defect + circulation) pair has exactly two elements, for every admissible
parameter — the strict radial order separates them. -/
theorem interior_card_two (T : TorusParameter) :
    ({T.inner, T.core} : Finset ℚ).card = 2 := by
  have h := (torusShell_radius_strictMono T).1
  rw [torusShell_radius_inner, torusShell_radius_core] at h
  rw [Finset.card_eq_two]
  exact ⟨T.inner, T.core, ne_of_lt h, rfl⟩

/-- **The closure forces a third element**: any reflection-closed superset of the interior
pair contains the outer radius. -/
theorem closed_superset_contains_outer (T : TorusParameter) (S : Set ℚ)
    (hsub : ({T.inner, T.core} : Set ℚ) ⊆ S)
    (hclosed : ∀ x ∈ S, shellReflection T x ∈ S) :
    T.outer ∈ S := by
  have hi : T.inner ∈ S := hsub (by simp)
  have hstep := hclosed T.inner hi
  have heq : shellReflection T T.inner = T.outer := by
    show (2 : ℚ) * T.core - T.inner = T.outer
    show (2 : ℚ) * ((T.a + 1) / 2) - 1 = T.a
    ring
  rwa [heq] at hstep

/-- **The three-shell set is the least reflection-closed completion of the interior pair.**
(Its own closedness is owned at `shells_reflection_closed`.) -/
theorem three_shells_least_closed (T : TorusParameter) (S : Set ℚ)
    (hsub : ({T.inner, T.core} : Set ℚ) ⊆ S)
    (hclosed : ∀ x ∈ S, shellReflection T x ∈ S) :
    ({T.inner, T.core, T.outer} : Set ℚ) ⊆ S := by
  intro x hx
  rcases hx with h | h | h
  · exact h ▸ hsub (by simp)
  · exact h ▸ hsub (by simp)
  · exact h ▸ closed_superset_contains_outer T S hsub hclosed

/-- **The completion has exactly three elements** — the orbit closes at three, for every
admissible parameter. -/
theorem closure_card_three (T : TorusParameter) :
    ({T.inner, T.core, T.outer} : Finset ℚ).card = 3 := by
  have h1 := (torusShell_radius_strictMono T).1
  have h2 := (torusShell_radius_strictMono T).2
  rw [torusShell_radius_inner, torusShell_radius_core] at h1
  rw [torusShell_radius_core, torusShell_radius_outer] at h2
  have h13 : T.inner < T.outer := lt_trans h1 h2
  rw [Finset.card_eq_three]
  exact ⟨T.inner, T.core, T.outer, ne_of_lt h1, ne_of_lt h13, ne_of_lt h2, rfl⟩

/-- The three-element completion carrier is the OWNED zone-attachment carrier. The carrier
count is NOT new here: `Fintype.card TorusShell = 3` is owned at
`D0-TORUS-CORE13-GEOMETRY-001` (`D0.Geometry.torus_shell_card_eq_three`) and is CITED, with
the zone sizes 9/11/13 read off the owned attachment (`torusShellEquivShell3`,
`TorusShell.zoneSize`). -/
theorem carrier_card_three :
    Fintype.card TorusShell = 3
      ∧ TorusShell.zoneSize .innerD9 = 9
      ∧ TorusShell.zoneSize .coreD11 = 11
      ∧ TorusShell.zoneSize .outerD13 = 13 :=
  ⟨torus_shell_card_eq_three, rfl, rfl, rfl⟩

/-- **The terminal count at proxy grade** (assembly): two interior layers, the closure
forces the third, the least completion has exactly three elements and is itself closed, and
the three-element carrier is the owned zone-attachment carrier. The zone sizes and the
topological closure reading remain with their own owners; the three dead count-routes are
untouched (different carriers, see module docstring). -/
theorem cascade_terminal_count (T : TorusParameter) :
    ({T.inner, T.core} : Finset ℚ).card = 2
      ∧ (∀ S : Set ℚ, ({T.inner, T.core} : Set ℚ) ⊆ S →
          (∀ x ∈ S, shellReflection T x ∈ S) →
          ({T.inner, T.core, T.outer} : Set ℚ) ⊆ S)
      ∧ ({T.inner, T.core, T.outer} : Finset ℚ).card = 3
      ∧ (∀ x ∈ ({T.inner, T.core, T.outer} : Set ℚ),
          shellReflection T x ∈ ({T.inner, T.core, T.outer} : Set ℚ))
      ∧ Fintype.card TorusShell = 3 :=
  ⟨interior_card_two T, three_shells_least_closed T, closure_card_three T,
    shells_reflection_closed T, carrier_card_three.1⟩

end D0.Foundation
