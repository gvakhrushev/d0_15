import Mechanical

/-!
Independent control for Shipping.Trial.replace. Even the first cut
includes one real, tagged, readable packet. The old clock may fit it
without being able to change a pair of internal marks.
-/
noncomputable section
namespace D0.Bias.FixedMarks
open D0.Foundation.VerifiabilityNecessity D0.ScenePrice D0.Stationary

def apparatus : VerificationProtocol where
  State := Bool
  Record := Bool × Bool
  Line := Bool
  Catalogue := Bool
  record := fun b => (b, !b)
  compare := fun l _ x y => if l then decide (x.2 ≠ y.2) else decide (x.1 ≠ y.1)

theorem verified : VerificationContract apparatus where
  state_nontrivial := inferInstanceAs (Nontrivial Bool)
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := inferInstanceAs (Nonempty Bool)
  correct := by
    intro l c x y
    change Bool at l x y
    cases l <;> cases x <;> cases y <;> rfl

def view (x y : Bool) := ((x,!x), (y,!y))

def check (v : (Bool × Bool) × (Bool × Bool)) : Option Bool :=
  some (decide (v.1.1 ≠ v.2.1))

theorem sound (x y b : Bool) (e : check (view x y) = some b) :
    ∀ l c, apparatus.compare l c (apparatus.record x) (apparatus.record y) = b := by
  intro l c
  rw [verified.correct]
  exact Option.some.inj e

theorem ends (x : Bool) : check (view x x) = some false := by simp [check,view]

variable {d L : ℕ} {Ω : Type} {r : ℝ} {f : Feature d}
  {t : Dictionary d L} (a : Shipping d L Ω)

theorem first (ok : ∀ s, Reader r f L s (t s)) (y : Ω) (slots : ℕ → ℝ)
    (enough : ∀ s, (ceiling d L s : ℝ) + 2 ≤ slots 0) :
    a.Replay t y 0 slots := by
  obtain ⟨w,size,read⟩ := address (ok _) (a.issue (a.turn y 0))
  refine ⟨fun _ => w,fun i hi => ?_⟩
  obtain rfl : i = 0 := Nat.eq_zero_of_le_zero hi
  refine ⟨?_,read⟩
  have le := size.trans (charge_le _)
  rw [tape_length]
  simp only [Finset.sum_range_succ,Finset.range_zero,Finset.sum_empty,zero_add]
  apply le_trans _ (enough (a.loc (a.turn y 0)))
  exact_mod_cast le

theorem no_replace (ok : ∀ s, Reader r f L s (t s)) (y : Ω) (slots : ℕ → ℝ)
    (enough : ∀ s, (ceiling d L s : ℝ) + 2 ≤ slots 0) (x : Bool) :
    ¬ (∀ n, a.Replay t y n slots → ∃ u v, view u v = view x x ∧ u ≠ v) := by
  intro replace
  obtain ⟨u,v,e,neq⟩ := replace 0 (first a ok y slots enough)
  have l := congrArg (fun z => z.1.1) e
  have b := congrArg (fun z => z.2.1) e
  exact neq (l.trans b.symm)

theorem four (s : Zone) : price s 4 = 25 := by
  have cell : Nat.fib 27 < entries 4 s ∧ entries 4 s ≤ Nat.fib 28 := by
    norm_num
    cases s <;> decide
  have upper : price s 4 ≤ 25 := minimal cell.2
  by_contra h
  exact cell.1.not_ge ((fits s 4).trans (Nat.fib_mono (by omega)))

theorem seven (b : Shipping 2 1 Ω) {table : Dictionary 2 1} {g : Feature 2}
    (ok : ∀ s, Reader r g 1 s (table s)) (y : Ω) (x : Bool) :
    ¬ (∀ n, b.Replay table y n (fun i => 7 * 4 * (i + 2 : ℕ) - 1) →
      ∃ u v, view u v = view x x ∧ u ≠ v) := by
  apply no_replace b ok y
  intro s
  change ((price s 4 + 6 : ℕ) : ℝ) + 2 ≤ _
  rw [four]
  norm_num

#print axioms four
#print axioms seven
#print axioms verified
#print axioms sound
#print axioms ends
#print axioms first
#print axioms no_replace
end D0.Bias.FixedMarks
