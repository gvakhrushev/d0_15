import D0.Foundation.ObservableCompletionCanonicity

/-! Book 00 §§00.2 and 00.9. When sentences describe alternative answers,
derivability can serve as their admission predicate. The two directions
of faithful translation concern the image. To transport uniqueness we
also have to check the target answers outside it and the source fibres.
The witness fields for protocol obligations are carried as data. -/

namespace D0.Foundation.M1Universality

open D0.Foundation.ObservableCompletionCanonicity

structure DescSystem where
  Sent : Type
  derivable : Sent → Prop

/-- The three protocol-level propositions are separate from derivability. -/
structure ExogenousWitness (S : DescSystem) where
  θ : S.Sent
  mandatory : Prop
  outcomeAffecting : Prop
  notProtocol : Prop
  h_mand : mandatory
  h_out : outcomeAffecting
  h_np : notProtocol
  h_underived : ¬ S.derivable θ

structure Faithful (S₁ S₂ : DescSystem) where
  map : S₁.Sent → S₂.Sent
  iff_derivable : ∀ s, S₁.derivable s ↔ S₂.derivable (map s)

def ExogenousWitness.transport {S₁ S₂ : DescSystem} (F : Faithful S₁ S₂)
    (w : ExogenousWitness S₁) : ExogenousWitness S₂ where
  θ := F.map w.θ
  mandatory := w.mandatory
  outcomeAffecting := w.outcomeAffecting
  notProtocol := w.notProtocol
  h_mand := w.h_mand
  h_out := w.h_out
  h_np := w.h_np
  h_underived := fun h => w.h_underived ((F.iff_derivable w.θ).mpr h)

theorem faithful_preserves_derivable {S₁ S₂ : DescSystem} (F : Faithful S₁ S₂) (s : S₁.Sent)
    (h : S₁.derivable s) : S₂.derivable (F.map s) :=
  (F.iff_derivable s).mp h

theorem faithful_reflects_derivable {S₁ S₂ : DescSystem} (F : Faithful S₁ S₂) (s : S₁.Sent)
    (h : S₂.derivable (F.map s)) : S₁.derivable s :=
  (F.iff_derivable s).mpr h

theorem witness_not_manufactured {S₁ S₂ : DescSystem} (F : Faithful S₁ S₂) (s : S₁.Sent)
    (h : S₁.derivable s) : ¬ ¬ S₂.derivable (F.map s) :=
  fun hn => hn (faithful_preserves_derivable F s h)

theorem m1_grammar_functorial {S₁ S₂ : DescSystem} (F : Faithful S₁ S₂) :
    (∀ w : ExogenousWitness S₁, ¬ S₂.derivable (F.map w.θ)) ∧
    (∀ s, S₁.derivable s → S₂.derivable (F.map s)) ∧
    (∀ s, S₂.derivable (F.map s) → S₁.derivable s) :=
  ⟨fun w => (w.transport F).h_underived,
   faithful_preserves_derivable F,
   faithful_reflects_derivable F⟩

variable {S T : DescSystem}

/-- Only accepted target answers need to be reached. -/
theorem forced_image_iff (F : Faithful S T) {a : S.Sent} (ha : M1Forced S.derivable a) :
    M1Forced T.derivable (F.map a) ↔ ∀ b, T.derivable b → ∃ x, F.map x = b := by
  constructor
  · intro h b hb
    exact ⟨a, (h.unique b hb).symm⟩
  · intro h
    refine ⟨(F.iff_derivable a).mp ha.forced, fun b hb => ?_⟩
    obtain ⟨x,rfl⟩ := h b hb
    exact congrArg F.map (ha.unique x ((F.iff_derivable x).mpr hb))

/-- For the converse only the fibre over the proposed answer matters. -/
theorem forced_source_iff (F : Faithful S T) {a : S.Sent}
    (h : M1Forced T.derivable (F.map a)) :
    M1Forced S.derivable a ↔ ∀ x, F.map x = F.map a → x = a := by
  constructor
  · intro ha x hx
    exact ha.unique x ((F.iff_derivable x).mpr (hx.symm ▸ h.forced))
  · intro hf
    exact ⟨(F.iff_derivable a).mpr h.forced,
      fun x hx => hf x (h.unique _ ((F.iff_derivable x).mp hx))⟩

/-- For experiments the corresponding coverage concerns readouts.
Representatives need not match. An admitted implementation rules out vacuity. -/
theorem transfer_readout_iff {C D A B : Type} {accept : C → Prop} {targetAccept : D → Prop}
    {read : C → A} {see : D → B} (translate : A → B)
    (c : C) (hc : accept c) (d : D) (hd : targetAccept d)
    {a : A} (ha : M1Forced (CompletionForcesReadout accept read) a) :
    M1Forced (CompletionForcesReadout targetAccept see) (translate a) ↔
      ∀ y, targetAccept y → ∃ x, accept x ∧ translate (read x) = see y := by
  constructor
  · intro h y hy
    exact ⟨c,hc,by rw [ha.forced c hc, h.forced y hy]⟩
  · intro cover
    have fixed (y) (hy : targetAccept y) : see y = translate a := by
      obtain ⟨x,hx,he⟩ := cover y hy
      rw [← he, ha.forced x hx]
    rw [← fixed d hd]
    exact constant_readout_m1_forced targetAccept see d hd
      (fun y hy => (fixed y hy).trans (fixed d hd).symm)

def G₁ : DescSystem := ⟨Fin 4, fun s => s.val < 2⟩

def G₂ : DescSystem := ⟨Fin 8, fun s => s.val < 4 ∧ s.val % 2 = 0⟩

def dbl : Faithful G₁ G₂ where
  map := fun s => ⟨2 * s.val, by omega⟩
  iff_derivable := by
    intro s
    show s.val < 2 ↔ (2 * s.val < 4 ∧ 2 * s.val % 2 = 0)
    omega

theorem toy_transport :
    ¬ G₁.derivable ⟨2, by omega⟩ ∧ ¬ G₂.derivable (dbl.map ⟨2, by omega⟩) := by
  refine ⟨?_, ?_⟩
  · show ¬ ((2 : ℕ) < 2)
    omega
  · show ¬ ((2 * 2 : ℕ) < 4 ∧ (2 * 2 : ℕ) % 2 = 0)
    omega

def H₁ : DescSystem := ⟨Fin 2, fun s => s.val = 0⟩
def H₂ : DescSystem := ⟨Fin 2, fun _ => True⟩

theorem nc1_transport_fails_without_reflection :
    (∀ s : Fin 2, H₁.derivable s → H₂.derivable s) ∧
    ¬ H₁.derivable ⟨1, by omega⟩ ∧
    H₂.derivable ⟨1, by omega⟩ := by
  refine ⟨fun s _ => trivial, ?_, trivial⟩
  show ¬ ((1 : ℕ) = 0)
  omega

theorem nc2_witness_manufactured_without_preservation :
    (∀ s : Fin 2, H₁.derivable s → H₂.derivable s) ∧
    H₂.derivable ⟨1, by omega⟩ ∧
    ¬ H₁.derivable ⟨1, by omega⟩ := by
  refine ⟨fun s _ => trivial, trivial, ?_⟩
  show ¬ ((1 : ℕ) = 0)
  omega

/-- Both maps preserve and reflect admission. One misses the second answer,
the other collapses it. Neither failure is detected by faithfulness alone. -/
theorem faithful_does_not_settle_uniqueness :
    let one : DescSystem := ⟨Unit, fun _ => True⟩
    Nonempty (Faithful one H₂) ∧ Nonempty (Faithful H₂ one) ∧
    M1Forced one.derivable () ∧ ¬ ∃ a, M1Forced H₂.derivable a := by
  refine ⟨⟨⟨fun _ => (0 : Fin 2), fun _ => Iff.rfl⟩⟩, ⟨⟨fun _ => (), fun _ => Iff.rfl⟩⟩,
    ⟨trivial, fun x _ => Subsingleton.elim _ _⟩, ?_⟩
  rintro ⟨a,h⟩
  exact (show (0 : Fin 2) ≠ 1 by decide)
    ((h.unique (0 : Fin 2) trivial).trans (h.unique (1 : Fin 2) trivial).symm)

end D0.Foundation.M1Universality
