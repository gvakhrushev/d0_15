import StartCost

/-!
When legal transitions are specified, restrict density to actual finite
continuations of the stop in question. An implementation need only supply
one usable command of each type at each reachable history.
-/
set_option autoImplicit false
noncomputable section
open Relation MeasureTheory
namespace D0Audit.Splitter.Device

variable {I H Ω : Type} [Fintype I] [DecidableEq I] {D : Device I H}
    {t p : ℝ} {s : H} {next : H → H → Prop}

abbrev Future (next : H → H → Prop) (s : H) := {h : H // ReflTransGen next s h}

def onFuture (D : Device I H) (next : H → H → Prop) (s : H) : Device I (Future next s) where
  amp := fun w => D.amp w.val
  out := fun w => D.out w.val
  unit := fun w => D.unit w.val
  prob := fun w => D.prob w.val
  one := fun w => D.one w.val

def Available (D : Device I H) (next : H → H → Prop) (s : H) (f : ℂ × ℂ → ℂ × ℂ) : Prop :=
  ∀ w, ReflTransGen next s w → ∀ a b : I, a ≠ b → ∃ u,
    next w u ∧ D.amp u = act a b f (D.amp w) ∧
      ∀ i, i ≠ a → i ≠ b → D.out u i = D.out w i

theorem Available.command {f : ℂ × ℂ → ℂ × ℂ} (access : D.Available next s f) :
    (D.onFuture next s).Command f := by
  intro w a b ab
  obtain ⟨u,step,amp,keep⟩ := access w.val w.property a b ab
  exact ⟨⟨u,w.property.tail step⟩,amp,keep⟩

theorem finite_refutation (G : D.Golden t p)
    (gate : D.Available next s (mix t p)) (phase : D.Available next s J₂)
    (law : ∀ w j, D.out w j = ‖D.amp w j‖ ^ 2)
    (room : 2 ≤ Fintype.card I) {n : ℕ} (cell : InCell n (D.amp s) (D.amp s))
    {i : I} {u : ℝ} (large : guaranteed n (D.amp s) i < u) :
    ∃ w, ReflTransGen next s w ∧ record n (D.amp w) = record n (D.amp s) ∧ D.out w i < u := by
  have live : (D.onFuture next s).Golden t p :=
    ⟨G.ht,G.hp,G.root,G.square,gate.command,phase.command⟩
  let first : Future next s := ⟨s,.refl⟩
  obtain ⟨w,eq,low⟩ := live.localControl.refute (s := first) room
    (fun w j => law w.val j) cell large
  exact ⟨w.val,w.property,eq,low⟩

namespace Protocol
variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  (P : D.Protocol μ) (r : D.Routing t p)

/-- The supremal count is characterized by a physical test on all legal
finite continuations with the same digits. The converse is witnessed by
a finite continuation from the very input being tested. -/
theorem finite_test (G : D.Golden t p) (start : P.Finishes r.start) (mid : P.Finishes r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (gate : D.Available next s (mix t p)) (phase : D.Available next s J₂)
    {n : ℕ} (cell : InCell n (D.amp s) (D.amp s)) (i : I) (u : ℝ) :
    u ≤ paid (optimal I) n (D.amp s) i ↔
      ∀ w, ReflTransGen next s w → record n (D.amp w) = record n (D.amp s) →
        u ≤ D.out w i := by
  have law := P.square r G start mid yes order
  constructor
  · intro h w _ eq
    have ok := optimum_supported law w n i
    unfold paid at ok
    rw [eq] at ok
    exact h.trans ok
  intro h
  rw [optimal_formula]
  by_contra! high
  obtain ⟨w,hw,eq,low⟩ :=
    finite_refutation G gate phase law (le_trans (by decide) r.room) cell high
  exact low.not_ge (h w hw eq)

end Protocol
end D0Audit.Splitter.Device
