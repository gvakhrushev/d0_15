import ArchiveReadiness

/-!
The two actions and the terminal test below use finite programs only.
No real number, test depth, probability or price occurs in the comparison
interface. The tape of a program is observed separately from its syntax.
-/

namespace D0.ComparisonOrigin

open D0.Foundation D0.Condensed D0.Condensed.Records
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerifiabilityNecessity D0.Foundation.VerificationCore

/-- true encodes A, false encodes B. Leaves return their literal bit. -/
inductive Plan where
  | leaf : Bool → Plan
  | gate : Bool → Plan → Plan

open Plan

def tape : Plan → History
  | leaf false => allA
  | leaf true => allB
  | gate a t => put a (tape t)

def feed (a : Bool) : Plan → Plan
  | leaf b => leaf b
  | gate b t => if a == b then t else leaf a

/-- Complete the finite challenge by alternating the two actions.
    This recursion terminates on every finite submitted plan. -/
def probe (a : Bool) : Plan → Bool
  | leaf b => b
  | gate b t => if a == b then probe (!a) t else a

def execution : FutureExecution where
  State := Plan
  Action := Bool
  Test := Unit
  Outcome := Bool
  step := feed
  observe t _ := probe true t

def depth : Plan → ℕ
  | leaf _ => 0
  | gate _ t => depth t + 1

noncomputable section
def val (t : Plan) := z (tape t)

@[simp] theorem bottom : val (leaf false) = 0 := z_allA
@[simp] theorem top : val (leaf true) = 1 := z_allB
@[simp] theorem below (t : Plan) : val (gate true t) = r * val t := z_A _
@[simp] theorem above (t : Plan) : val (gate false t) = r + r^2 * val t := z_B _
theorem bounds (t : Plan) : 0 ≤ val t ∧ val t ≤ 1 :=
  ⟨z_nonneg _, z_le_one _⟩

/-- The two auxiliary numbers occur only in the proof. -/
def threshold (a : Bool) : ℝ := if a then 1/2 else (1+r)/2

theorem probe_spec (a : Bool) (t : Plan) :
    (probe a t = true → threshold a < val t) ∧
    (probe a t = false → val t < threshold a) := by
  induction t generalizing a with
  | leaf b =>
    cases a <;> cases b <;> simp only [probe, threshold, Bool.false_eq_true, ↓reduceIte,
      top, bottom, false_implies, true_implies,
      Bool.true_eq_false, true_and, and_true] <;> linarith [r_pos, r_lt]
  | gate b t ih =>
    have hr := r_pos
    have law := r_law
    have lo := (bounds t).1
    have hi := (bounds t).2
    have sq := sq_pos_of_pos hr
    cases a <;> cases b
    · change (probe true t = true → (1+r)/2 < val (gate false t)) ∧
        (probe true t = false → val (gate false t) < (1+r)/2)
      rw [above]
      have g := ih true
      change (probe true t = true → 1/2 < val t) ∧
        (probe true t = false → val t < 1/2) at g
      constructor
      · intro hh
        linarith [mul_lt_mul_of_pos_left (g.1 hh) sq]
      · intro hh
        linarith [mul_lt_mul_of_pos_left (g.2 hh) sq]
    · change (false = true → (1+r)/2 < val (gate true t)) ∧
        (false = false → val (gate true t) < (1+r)/2)
      rw [below]
      exact ⟨by simp, fun _ => by linarith [mul_le_mul_of_nonneg_left hi hr.le, r_lt]⟩
    · change (true = true → 1/2 < val (gate false t)) ∧
        (true = false → val (gate false t) < 1/2)
      rw [above]
      exact ⟨fun _ => by linarith [mul_nonneg sq.le lo, mul_lt_mul_of_pos_left r_lt hr], by simp⟩
    · change (probe false t = true → 1/2 < val (gate true t)) ∧
        (probe false t = false → val (gate true t) < 1/2)
      rw [below]
      have g := ih false
      change (probe false t = true → (1+r)/2 < val t) ∧
        (probe false t = false → val t < (1+r)/2) at g
      constructor
      · intro hh
        linarith [mul_lt_mul_of_pos_left (g.1 hh) hr]
      · intro hh
        linarith [mul_lt_mul_of_pos_left (g.2 hh) hr]

theorem feed_left (t : Plan) : r * val (feed true t) = min r (val t) := by
  cases t with
  | leaf b =>
    cases b
    · change r * val (leaf false) = min r (val (leaf false))
      rw [bottom, mul_zero, min_eq_right r_pos.le]
    · change r * val (leaf true) = min r (val (leaf true))
      rw [top, mul_one, min_eq_left r_lt.le]
  | gate b t =>
    cases b
    · change r * val (leaf true) = min r _
      rw [top, mul_one, above, min_eq_left]
      exact le_add_of_nonneg_right (mul_nonneg (sq_nonneg _) (bounds t).1)
    · change r * val t = min r _
      rw [below, min_eq_right]
      exact mul_le_of_le_one_right r_pos.le (bounds t).2

theorem split (t : Plan) :
    val t = r * val (feed true t) + r^2 * val (feed false t) := by
  cases t with
  | leaf b => cases b <;> simp only [feed, bottom, top] <;> linarith [r_law]
  | gate b t =>
    cases b
    · change val (gate false t) = r * val (leaf true) + r^2 * val t
      rw [above, top, mul_one]
    · change val (gate true t) = r * val t + r^2 * val (leaf false)
      rw [below, bottom, mul_zero, add_zero]

theorem feed_value (a : Bool) (s t : Plan) (h : val s = val t) :
    val (feed a s) = val (feed a t) := by
  have e : val (feed true s) = val (feed true t) :=
    mul_left_cancel₀ r_pos.ne' (by rw [feed_left, feed_left, h])
  cases a
  · apply mul_left_cancel₀ (pow_ne_zero 2 r_pos.ne')
    rw [← add_right_inj (r * val (feed true t)), ← split t, ← e, ← split s, h]
  · exact e

theorem profile_of_val (s t : Plan) (h : val s = val t) :
    execution.profile s = execution.profile t := by
  funext w obs
  change List Bool at w
  induction w generalizing s t with
  | nil =>
    change probe true s = probe true t
    rcases hs : probe true s with _ | _ <;> rcases ht : probe true t with _ | _
    · rfl
    · linarith [(probe_spec true s).2 hs, (probe_spec true t).1 ht]
    · linarith [(probe_spec true s).1 hs, (probe_spec true t).2 ht]
    · rfl
  | cons a w ih =>
    exact ih (feed a s) (feed a t) (feed_value a s t h)

/-- A test preserving distinct constants and closed under both commands
    may see *more*, but cannot identify any pair with unequal values. -/
theorem transfer (R K : Plan → Plan → Prop)
    (init : ∀ a b, R (leaf a) (leaf b) → K (leaf a) (leaf b))
    (step : ∀ s t, R s t → ∀ a, R (feed a s) (feed a t))
    (join : ∀ s t, (∀ a, K (feed a s) (feed a t)) → K s t)
    (n : ℕ) (s t : Plan) (hs : depth s ≤ n) (ht : depth t ≤ n)
    (h : R s t) : K s t := by
  induction n generalizing s t with
  | zero =>
    cases s <;> cases t <;> simp only [depth] at hs ht
    · exact init _ _ h
    all_goals omega
  | succ n ih =>
    have shrink (a : Bool) (x : Plan) (hx : depth x ≤ n+1) : depth (feed a x) ≤ n := by
      cases x with
      | leaf b => simp [feed, depth]
      | gate b x =>
        simp only [depth] at hx
        simp only [feed]
        split <;> first | exact Nat.le_of_succ_le_succ hx | exact Nat.zero_le _
    exact join s t (fun a => ih _ _ (shrink a s hs) (shrink a t ht) (step s t h a))

theorem forces_value (R : Plan → Plan → Prop)
    (init : ∀ a b, R (leaf a) (leaf b) → a = b)
    (step : ∀ s t, R s t → ∀ a, R (feed a s) (feed a t))
    (s t : Plan) : R s t → val s = val t := by
  apply transfer R (fun x y => val x = val y) _ step _
    (max (depth s) (depth t)) s t (le_max_left ..) (le_max_right ..)
  · intro a b e
    rw [init a b e]
  · intro x y e
    change ∀ a, val (feed a x) = val (feed a y) at e
    exact (split x).trans (by rw [e, e, ← split y])

/-- The class is exact. Extra one-shot distinctions are precisely
    an obstruction to the backwards implication of the second clause. -/
theorem characterize (R : Plan → Plan → Prop) :
    (∀ s t, R s t ↔ val s = val t) ↔
    (∀ a b, R (leaf a) (leaf b) ↔ a = b) ∧
    (∀ s t, R s t ↔ ∀ a, R (feed a s) (feed a t)) := by
  constructor
  · intro e
    constructor
    · intro a b
      rw [e]
      cases a <;> cases b <;> simp
    · intro s t
      simp only [e]
      exact ⟨fun h a => feed_value a s t h, fun h => (split s).trans
        (by rw [h, h, ← split t])⟩
  · rintro ⟨init, step⟩ s t
    refine ⟨forces_value R (fun a b => (init a b).mp) (fun x y => (step x y).mp) s t, ?_⟩
    apply transfer (fun x y => val x = val y) R _ _ (fun x y => (step x y).mpr)
      (max (depth s) (depth t)) s t (le_max_left ..) (le_max_right ..)
    · intro a b
      rw [init]
      cases a <;> cases b <;> simp
    · exact fun x y h a => feed_value a x y h

theorem profile_iff (s t : Plan) :
    execution.profile s = execution.profile t ↔ z (tape s) = z (tape t) := by
  refine ⟨?_, profile_of_val s t⟩
  apply forces_value (fun x y => execution.profile x = execution.profile y) _ _ s t
  · intro a b h
    exact congrFun (congrFun h []) ()
  · intro x y h a
    funext w
    exact congrFun h (a :: w)

#print axioms characterize

theorem old_comparison (E : TheoryVerification execution.futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) (s t : Plan) :
    E.protocol.compare l c (representedRecord E s) (representedRecord E t) = true ↔
    z (tape s) ≠ z (tape t) :=
  (representedComparison_iff E l c s t).trans (not_congr (profile_iff s t))

theorem finite_test (E : TheoryVerification execution.futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) (s t : Plan) :
    E.protocol.compare l c (representedRecord E s) (representedRecord E t) = true ↔
      ∃ h, ArchiveReadiness.refutes (tape s) (tape t) h :=
  (old_comparison E l c s t).trans (ArchiveReadiness.one_refutation _ _).symm

def planOf : List Bool → Bool → Plan
  | [], b => leaf b
  | a :: w, b => gate a (planOf w b)

theorem tape_plan (w : List Bool) (b : Bool) :
    tape (planOf w b) = prepend w (tape (leaf b)) := by
  induction w with
  | nil => rfl
  | cons a w ih => simp only [planOf, tape, prepend, ih]

theorem extremes (w : List Bool) :
    execution.profile (planOf w false) ≠ execution.profile (planOf w true) := by
  intro e
  have eq := (profile_iff _ _).mp e
  rw [tape_plan, tape_plan] at eq
  change lo w = hi w at eq
  rw [hi_eq] at eq
  linarith [pow_pos r_pos (D0.CondensedAnchor.weightExp w)]

theorem old_stage (x : D0Continuum) (n : ℕ) (b : Bool) :
    ∃ y : D0Continuum, archiveStageProj n y = archiveStageProj n x ∧
      beta y = tape (planOf (cut (2*n) (beta x)) b) := by
  rw [tape_plan]
  have hit := cut_prepend (2*n) (beta x) (tape (leaf b))
  obtain ⟨y, old, raw⟩ := (ArchiveReadiness.same_stage_iff x n _).mpr
    (agree_of_cut n (2*n) le_rfl hit)
  have read : ReadsAt n (archiveStageProj n) := ⟨id, fun _ => rfl⟩
  obtain ⟨f, hf⟩ := read.mono (stage_strict.id_le n)
  exact ⟨y, (hf y).symm.trans ((congrArg f old).trans (hf x)), raw⟩

/-- Keeping ANY one old archive stage and the entire other plan,
    there is still a finite plan with a different future response. -/
theorem finite_substitute (x : D0Continuum) (n : ℕ) (t : Plan) :
    ∃ (y : D0Continuum) (s : Plan), archiveStageProj n y = archiveStageProj n x ∧
      beta y = tape s ∧ execution.profile s ≠ execution.profile t := by
  let w := cut (2*n) (beta x)
  by_cases h : execution.profile (planOf w false) = execution.profile t
  · obtain ⟨y, e, raw⟩ := old_stage x n true
    exact ⟨y, _, e, raw, fun eq => extremes w (h.trans eq.symm)⟩
  · obtain ⟨y, e, raw⟩ := old_stage x n false
    exact ⟨y, _, e, raw, h⟩

/-- No uniform verdict on a finite stage of even a single accepted
    equal pair. Only correctness on finite programs is used. -/
theorem no_last_read (t : Plan) (reject : D0Continuum → ℕ → Prop)
    (correct : ∀ (x : D0Continuum) (s : Plan), beta x = tape s →
      ((∃ j, reject x j) ↔ execution.profile s ≠ execution.profile t))
    (x : D0Continuum) (s : Plan) (raw : beta x = tape s)
    (good : execution.profile s = execution.profile t) (n : ℕ) :
    ∃ y : D0Continuum, archiveStageProj n y = archiveStageProj n x ∧
      (¬ ∃ j, reject x j) ∧ ∃ j, reject y j := by
  obtain ⟨y, a, e, out, ne⟩ := finite_substitute x n t
  exact ⟨y, e, fun h => (correct x s raw).mp h good, (correct y a out).mpr ne⟩

#print axioms finite_test
#print axioms no_last_read

end
end D0.ComparisonOrigin
