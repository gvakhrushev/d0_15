import D0.Foundation.ProspectiveExecution

/-!
# Identification of step prices by comparisons of successful paths

All comparisons start at the same full state and may end at different states
satisfying the same goal. The theorem concerns additive step prices. It does
not assume that an optimum exists or that any particular price is physical.
-/

namespace D0PriceIdentification

open D0.Foundation.EndogenousActionQuantum

variable (D : ProspectiveDynamics) (c' : D.State → D.Action → ℝ)
    (goal : D.State → Prop)

/-- Change only the step price. Both machines admit exactly the same paths. -/
def withPrice : ProspectiveDynamics := { D with price := c' }

theorem run_eq (s : D.State) (w : List D.Action) :
    (withPrice D c').run s w = D.run s w := by
  induction w generalizing s with
  | nil => rfl
  | cons a w ih => exact ih (D.step s a)

theorem executable_iff (s : D.State) (w : List D.Action) :
    (withPrice D c').executable s w ↔ D.executable s w := by
  induction w generalizing s with
  | nil => exact Iff.rfl
  | cons a w ih => exact and_congr_right (fun _ => ih (D.step s a))

def Finishes (s : D.State) (w : List D.Action) : Prop :=
  D.executable s w ∧ goal (D.run s w)

def PreservesGaps : Prop :=
  ∀ (s : D.State) (u v : List D.Action), Finishes D goal s u → Finishes D goal s v →
    (withPrice D c').totalPrice s u - (withPrice D c').totalPrice s v =
      D.totalPrice s u - D.totalPrice s v

def Potential (V : D.State → ℝ) : Prop :=
  (∀ s, goal s → V s = 0) ∧
  ∀ s a, D.allowed s a → c' s a - D.price s a = V s - V (D.step s a)

variable {D c' goal} {V : D.State → ℝ}

/-- The potential telescopes even along an unfinished executable prefix. -/
theorem telescope (hV : Potential D c' goal V) (s : D.State) (w : List D.Action)
    (hw : D.executable s w) :
    (withPrice D c').totalPrice s w - D.totalPrice s w = V s - V (D.run s w) := by
  induction w generalizing s with
  | nil => simp [ProspectiveDynamics.totalPrice, ProspectiveDynamics.run]
  | cons a w ih =>
      change D.allowed s a ∧ D.executable (D.step s a) w at hw
      change (c' s a + (withPrice D c').totalPrice (D.step s a) w) -
        (D.price s a + D.totalPrice (D.step s a) w) =
          V s - V (D.run (D.step s a) w)
      linarith only [hV.2 s a hw.1, ih (D.step s a) hw.2]

theorem completion_shift (hV : Potential D c' goal V)
    {s : D.State} {w : List D.Action} (hw : Finishes D goal s w) :
    (withPrice D c').totalPrice s w - D.totalPrice s w = V s := by
  rw [telescope hV s w hw.1, hV.1 _ hw.2, sub_zero]

/-- A comparison across different initial states retains the boundary term. -/
theorem cross_input_gap (hV : Potential D c' goal V)
    {s t : D.State} {u v : List D.Action}
    (hu : Finishes D goal s u) (hv : Finishes D goal t v) :
    (withPrice D c').totalPrice s u - (withPrice D c').totalPrice t v =
      (D.totalPrice s u - D.totalPrice t v) + (V s - V t) := by
  linarith only [completion_shift hV hu, completion_shift hV hv]

/-- A successful suffix from the target of any allowed arrow makes that
arrow observable in a comparison. A goal state has the empty completion. -/
theorem preservesGaps_iff_potential
    (complete : ∀ s, ∃ w, Finishes D goal s w) :
    PreservesGaps D c' goal ↔ ∃ V, Potential D c' goal V := by
  constructor
  · intro gaps
    let path := fun s => Classical.choose (complete s)
    have ok (s : D.State) : Finishes D goal s (path s) :=
      Classical.choose_spec (complete s)
    let V := fun s => (withPrice D c').totalPrice s (path s) - D.totalPrice s (path s)
    have shift (s : D.State) (w : List D.Action) (hw : Finishes D goal s w) :
        (withPrice D c').totalPrice s w - D.totalPrice s w = V s := by
      unfold V
      linarith only [gaps s w (path s) hw (ok s)]
    refine ⟨V, ?_, ?_⟩
    · intro s hs
      simpa [ProspectiveDynamics.totalPrice] using (shift s [] ⟨trivial, hs⟩).symm
    · intro s a ha
      let t := D.step s a
      have hw : Finishes D goal s (a :: path t) := ⟨⟨ha, (ok t).1⟩, (ok t).2⟩
      have h := shift s (a :: path t) hw
      change (c' s a + (withPrice D c').totalPrice t (path t)) -
        (D.price s a + D.totalPrice t (path t)) = V s at h
      change c' s a - D.price s a = V s - V t
      linarith only [h, shift t (path t) (ok t)]
  · rintro ⟨V, hV⟩ s u v hu hv
    simpa using cross_input_gap hV hu hv

/-- Every state with a completion determines its potential uniquely. -/
theorem potential_unique (complete : ∀ s, ∃ w, Finishes D goal s w)
    {W : D.State → ℝ} (hV : Potential D c' goal V) (hW : Potential D c' goal W) :
    V = W := by
  funext s
  obtain ⟨w, hw⟩ := complete s
  exact (completion_shift hV hw).symm.trans (completion_shift hW hw)

/-- Keep the actual chosen word, full initial state, goal and all alternatives.
No completion assumption is needed outside this execution. -/
def transport (E : ProspectiveExecution D) (gaps : PreservesGaps D c' E.goal) :
    ProspectiveExecution (withPrice D c') where
  initial := E.initial
  goal := E.goal
  chosen := E.chosen
  chosen_executable := (executable_iff D c' _ _).2 E.chosen_executable
  chosen_goal := by rw [run_eq]; exact E.chosen_goal
  optimal := by
    intro v hv hg
    have h := (executable_iff D c' _ _).1 hv
    rw [run_eq] at hg
    have eq := gaps E.initial E.chosen v ⟨E.chosen_executable, E.chosen_goal⟩ ⟨h, hg⟩
    linarith only [eq, E.optimal v h hg]

end D0PriceIdentification
