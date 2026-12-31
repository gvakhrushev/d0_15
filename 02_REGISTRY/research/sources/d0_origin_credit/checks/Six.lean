import NativeThree
import Continuation

/-!
One actual step plus the old price of five more steps saturates the
unconditional six-step bill. Derive the cap on the observed step from
the two old types of test. No optimality of the prefix is assumed.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity D0.Bias D0.Stationary D0.Far
open MeasureTheory Filter

theorem prices (u : Zone) :
    price u 4 = 25 ∧ price u 5 = 31 ∧ price u 6 = 38 := by
  cases u <;> refine ⟨?_,?_,?_⟩ <;> apply exactly <;>
    norm_num [entries,D0.Fourteen.counts]

theorem floor (q : Tape) (j : ℕ) : price (q.zone q.depth) j ≤ later q j := by
  have a := supports_cross q.balance q.zone q.depth (le_refl _) j
  rw [Nat.sub_self,Nat.zero_add] at a
  exact Nat.le_of_add_le_add_left a

theorem recursion (q : Tape) (m : Move) (j : ℕ) :
    m.2 + later (post q m) j = max (later q (1+j)) (m.2 + price m.1.1 j) := by
  have e := update q m j
  rw [← settle,← settle,post_now] at e
  omega

/-- A jointly tight predecessor and successor price. This is a physical
identity for the list actually taken on that meter. -/
theorem six {q : Tape} {m : Move} (cap : m.2 ≤ 7) :
    m.2 + later (post q m) 5 = later q 6 := by
  have lo := floor q 6
  rw [(prices _).2.2] at lo
  rw [recursion,(prices _).2.1,show 1+5=6 by rfl]
  exact max_eq_left (by omega)

theorem two {q : Tape} {m l : Move} (cap : m.2 ≤ 7) (pair : m.2 + l.2 ≤ 13) :
    m.2 + l.2 + later (post (post q m) l) 4 = later q 6 := by
  have lo := floor q 6
  rw [(prices _).2.2] at lo
  have eq := six (q:=q) cap
  rw [add_assoc,recursion,(prices _).1,show 1+4=5 by rfl]
  omega

theorem minimum_tick {q : Tape} {m : Move} (go : permitted q m) : 5 ≤ m.2 := by
  have a := ((equivalence q m).mp go).2 q.depth le_rfl
  rw [show q.depth+1-q.depth=1 by omega] at a
  change q.now + price (q.zone q.depth) 1 ≤ q.now + m.2 at a
  exact (five _ (by decide : 0 < 1)).trans (Nat.le_of_add_le_add_left a)

theorem many (q : Tape) (w : List Move) (go : device.executable q w) :
    5*(w.length:ℝ) ≤ device.totalPrice q w := by
  induction w generalizing q with
  | nil => simp [ProspectiveDynamics.totalPrice]
  | cons a w ih =>
    have b : (5:ℝ) ≤ a.2 := by exact_mod_cast minimum_tick (q:=q) (m:=a) go.1
    have c := ih (post q a) go.2
    change 5*((a::w).length:ℝ) ≤ (a.2:ℝ) + device.totalPrice (post q a) w
    rw [List.length_cons,Nat.cast_succ]
    linarith

variable {Ω : Type} {s : Run device Ω} {p r k : ℝ} {Y : Ω → Ω}
  [MeasurableSpace Ω] {μ : Measure Ω} {P : VerificationProtocol}

omit [MeasurableSpace Ω] in
theorem single (s : Run device Ω) (y : Ω) (i : ℕ) (test : s.Replay)
    (cap : s.spent i y ≤ 7) :
    ∃ m : Move, s.step i y = [m] ∧ m.2 = s.spent i y ∧
      permitted (s.here i y) m ∧ s.here (i+1) y = post (s.here i y) m := by
  have low : 5 ≤ s.spent i y := by
    obtain ⟨z,a⟩ := s.billTest test i 1 y
    have b := (D0.Spot.excludes (edge z (by decide : 0 < 1)) a).trans (s.covers y i 1)
    rw [D0.Bias.first] at b
    exact (five z (by decide : 0 < 1)).trans (by exact_mod_cast b)
  have ok := s.live i y
  have a := many (s.here i y) (s.step i y) ok
  have b := s.paid i y
  rw [b] at a
  have len : 5*(s.step i y).length ≤ s.spent i y := by exact_mod_cast a
  have size : (s.step i y).length < 2 := by omega
  have endAt := s.endAt i y
  cases e : (s.step i y : List Move) with
  | nil =>
    rw [e] at b
    have z : (0:ℝ) = s.spent i y := b
    exact False.elim ((by exact_mod_cast low : (5:ℝ) ≤ s.spent i y).not_gt (by linarith))
  | cons m w =>
    rw [e] at b ok endAt size
    have nil : w = [] := List.length_eq_zero_iff.mp (by rw [List.length_cons] at size; omega)
    subst w
    refine ⟨m,rfl,?_,ok.1,endAt.symm⟩
    change (m.2:ℝ)+0 = (s.spent i y:ℝ) at b
    rw [add_zero] at b
    exact_mod_cast b

variable [IsProbabilityMeasure μ]

theorem observed_six (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) :
    ∀ᵐ y ∂μ, ∀ i, s.spent i y + later (s.here (i+1) y) 5 = later (s.here i y) 6 := by
  filter_upwards [v.all h V probes] with y clock
  intro i
  have hi := Work.seven h v clock i
  obtain ⟨m,_,bill,_,arrived⟩ := single s y i v.tests hi
  rw [arrived,← bill]
  exact six (bill.trans_le hi)

#print axioms D0.Origin.MeterLaw.prices
#print axioms D0.Origin.MeterLaw.floor
#print axioms D0.Origin.MeterLaw.recursion
#print axioms D0.Origin.MeterLaw.six
#print axioms D0.Origin.MeterLaw.two
#print axioms D0.Origin.MeterLaw.minimum_tick
#print axioms D0.Origin.MeterLaw.many
#print axioms D0.Origin.MeterLaw.single
#print axioms D0.Origin.MeterLaw.observed_six
end D0.Origin.MeterLaw
