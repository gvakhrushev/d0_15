import AnyCalibration
import D0.Foundation.ProspectiveExecution
import D0.Foundation.ObservableCompletionCanonicity

/- The input AnyCalibration.lean is the archived proof, built in a temporary
   directory by replay.py. All prices below are in quarter units. -/
namespace D0Audit.JointPrice
open D0Audit.Calibration
open D0.Foundation
open D0.Foundation.VerifiabilityNecessity
open D0.Foundation.EndogenousActionQuantum
open D0.Foundation.ObservableCompletionCanonicity

variable {k : ℕ}

/-- The observers get the same full state. Neither line uses the catalogue. -/
def protocol (k : ℕ) : VerificationProtocol where
  State := State k
  Record := State k
  Line := Bool
  Catalogue := Bool
  record := id
  compare := fun _ _ a b => decide (a ≠ b)

theorem verified (k : ℕ) : VerificationContract (protocol k) where
  state_nontrivial := inferInstanceAs (Nontrivial (State k))
  line_nontrivial := inferInstanceAs (Nontrivial Bool)
  catalogue_nonempty := ⟨false⟩
  correct := by intro _ _ _ _; rfl

theorem repeatable (c c' : Bool) (x y : State k) :
    (protocol k).compare false c x y = (protocol k).compare true c' x y :=
  verification_lines_agree (verified k) false true c c' x y

/-- A mask can also be reconstructed from successive retained states. -/
theorem recover (x : State k) (s : Mask k) :
    Finset.univ.filter (fun i => x i ≠ Calibration.flip x s i) = s := by
  ext i
  by_cases h : i ∈ s <;> cases x i <;> simp [Calibration.flip, h]

def charge (k : ℕ) (discount : Bool) (d : ℕ) : ℕ :=
  if discount then low k d else 4*d

def meter (k : ℕ) (discount : Bool) : ActionProtocol (protocol k) where
  action x y := (charge k discount (hammingDist (x : State k) (y : State k)) : ℝ)
  action_refl := by intro x; simp [charge, low]
  action_nontrivial := by
    intro x y h
    have hd : 1 ≤ hammingDist (x : State k) (y : State k) := hammingDist_pos.mpr h
    have hc : 1 ≤ charge k discount (hammingDist (x : State k) (y : State k)) := by
      unfold charge low
      split <;> omega
    exact_mod_cast hc

theorem calibrated (x y : State k) (h : hammingDist x y ≤ k) :
    (meter k false).action x y = (meter k true).action x y := by
  change ((4 * hammingDist x y : ℕ) : ℝ) = (low k (hammingDist x y) : ℝ)
  rw [(metricLaws k _ 0 0).2.2.2 h]

def system (k : ℕ) (discount : Bool) : ProspectiveDynamics where
  State := State k
  Action := Mask k
  step := Calibration.flip
  allowed := fun _ s => 1 ≤ s.card ∧ (s.card ≤ k ∨ s.card = 2*k+1)
  price := fun x s => (meter k discount).action x (Calibration.flip x s)

def bill (b : Bool) (w : List (Mask k)) : ℕ := if b then cheap w else 4*Calibration.dist w

theorem bill_cons (b : Bool) (s : Mask k) (w : List (Mask k)) :
    bill b (s::w) = charge k b s.card + bill b w := by
  cases b <;> simp [bill, Calibration.dist, cheap, charge, Nat.mul_add]

theorem same_run (b : Bool) (x : State k) (w : List (Mask k)) :
    (system k b).run x w = run x w := by
  induction w generalizing x with
  | nil => rfl
  | cons s w ih => exact ih (Calibration.flip x s)

theorem same_words (b : Bool) (x : State k) (w : List (Mask k)) :
    (system k b).executable x w ↔ ok w := by
  induction w generalizing x with
  | nil => simp [ProspectiveDynamics.executable, ok]
  | cons s w ih =>
    change ((1 ≤ s.card ∧ (s.card ≤ k ∨ s.card = 2*k+1)) ∧
      (system k b).executable (Calibration.flip x s) w) ↔ _
    rw [ih]
    simp [ok]

theorem same_bill (b : Bool) (x : State k) (w : List (Mask k)) :
    (system k b).totalPrice x w = (bill b w : ℝ) := by
  induction w generalizing x with
  | nil => simp [ProspectiveDynamics.totalPrice, bill, cheap, Calibration.dist]
  | cons s w ih =>
    change (charge k b (hammingDist x (Calibration.flip x s)) : ℝ) +
      (system k b).totalPrice (Calibration.flip x s) w = _
    rw [delta, ih, bill_cons, Nat.cast_add]

def choice (k : ℕ) (b : Bool) := if b then B k else A k
def priceMin (k : ℕ) (b : Bool) : ℕ := if b then 5*k+5 else 8*k

theorem chosen_paths (hk : 2 ≤ k) (b : Bool) :
    ok (choice k b) ∧ run (start k) (choice k b) = goal k ∧
    (choice k b).length = 2 ∧ bill b (choice k b) = priceMin k b := by
  obtain ⟨ha,hb,ea,eb,fa,_,_,gb⟩ := paths hk
  cases b
  · exact ⟨ha, ea, rfl, fa⟩
  · exact ⟨hb, eb, rfl, gb⟩

/-- Both objects inhabit the original type. The field optimal is proved
    independently for each declared price, for every executable word. -/
def optimum (hk : 2 ≤ k) (b : Bool) : ProspectiveExecution (system k b) where
  initial := start k
  goal := fun x => x = goal k
  chosen := choice k b
  chosen_executable := (same_words b _ _).2 (chosen_paths hk b).1
  chosen_goal := (same_run b _ _).trans (chosen_paths hk b).2.1
  optimal := by
    intro w hw endpt
    have reached : run (start k) w = goal k := (same_run b _ _).symm.trans endpt
    obtain ⟨_,hl,hd,_⟩ := separation hk w ((same_words b _ _).1 hw) reached
    have hi : priceMin k b ≤ bill b w := by cases b; exact hl; exact hd
    change (system k b).totalPrice (start k) (choice k b) ≤
      (system k b).totalPrice (start k) w
    rw [same_bill, same_bill, (chosen_paths hk b).2.2.2]
    exact_mod_cast hi


/-- A common restriction on the compared words. In particular this can
    specify the same two-tick duration without changing the state type. -/
def Feasible (cut : List (Mask k) → Prop) (w : List (Mask k)) : Prop :=
  ok w ∧ run (start k) w = goal k ∧ cut w

def Best (b : Bool) (cut : List (Mask k) → Prop) (w : List (Mask k)) : Prop :=
  Feasible cut w ∧ ∀ v, Feasible cut v →
    (system k b).totalPrice (start k) w ≤ (system k b).totalPrice (start k) v

theorem best_of_execution (b : Bool) (e : ProspectiveExecution (system k b))
    (initial : e.initial = start k) (target : e.goal = fun x => x = goal k)
    {cut : List (Mask k) → Prop} (retain : cut e.chosen) : Best b cut e.chosen := by
  have he := e.chosen_executable
  have hg := e.chosen_goal
  rw [initial, same_words] at he
  rw [target, initial, same_run] at hg
  refine ⟨⟨he, hg, retain⟩, ?_⟩
  rintro v ⟨hv, gv, _⟩
  have opt := e.optimal v
  rw [initial, target, same_words, same_run] at opt
  exact opt hv gv

theorem attained (hk : 2 ≤ k) (b : Bool) {cut : List (Mask k) → Prop}
    (h : cut (choice k b)) : Best b cut (choice k b) :=
  best_of_execution b (optimum hk b) rfl rfl h

theorem optimal_bound (hk : 2 ≤ k) {b : Bool} {cut : List (Mask k) → Prop}
    {w : List (Mask k)} (h : Best b cut w) (hc : cut (choice k b)) :
    bill b w ≤ priceMin k b := by
  have hle := h.2 _ (attained hk b hc).1
  rw [same_bill, same_bill, (chosen_paths hk b).2.2.2] at hle
  exact_mod_cast hle

theorem no_shared (hk : 2 ≤ k) {cut : List (Mask k) → Prop}
    (ha : cut (A k)) (hb : cut (B k)) :
    ¬ ∃ w, Best false cut w ∧ Best true cut w := by
  rintro ⟨w, f, g⟩
  have hf : 4 * Calibration.dist w ≤ 8*k := optimal_bound hk f ha
  have hg : cheap w ≤ 5*k+5 := optimal_bound hk g hb
  have strict := (separation hk w f.1.1 f.1.2.1).2.2.2
  omega

theorem all_and_two (hk : 2 ≤ k) :
    (¬ ∃ w : List (Mask k), Best false (fun _ => True) w ∧ Best true (fun _ => True) w) ∧
    (¬ ∃ w : List (Mask k), Best false (fun v => v.length = 2) w ∧
      Best true (fun v => v.length = 2) w) :=
  ⟨no_shared hk trivial trivial, no_shared hk rfl rfl⟩

/-- This tests the history, independently of the price and of the order of bit labels. -/
def Full (w : List (Mask k)) : Prop := ∃ s ∈ w, s.card = 2*k+1

theorem full_iff (w : List (Mask k)) (hw : ok w) :
    cheap w ≤ 4 * Calibration.dist w ∧
    (Full w ↔ cheap w < 4 * Calibration.dist w) := by
  induction w with
  | nil => simp [Full, cheap, Calibration.dist]
  | cons s w ih =>
    have hs := hw s (by simp)
    obtain ⟨hcost, hf⟩ := ih (fun t ht => hw t (List.mem_cons_of_mem _ ht))
    have hcons : Full (s::w) ↔ s.card = 2*k+1 ∨ Full w := by simp [Full]
    rw [hcons, hf, show cheap (s::w) = low k s.card + cheap w by simp [cheap],
        show Calibration.dist (s::w) = s.card + Calibration.dist w by simp [Calibration.dist]]
    unfold low
    omega

/-- Even arbitrary tie-breaking cannot change this observable. -/
theorem identifies (hk : 2 ≤ k) {b : Bool} {cut : List (Mask k) → Prop}
    {w : List (Mask k)} (h : Best b cut w) (hc : cut (choice k b)) :
    (Full w ↔ b = true) ∧ (b = true → w.length = 2) := by
  have bound := optimal_bound hk h hc
  obtain ⟨hw, hg, _⟩ := h.1
  obtain ⟨hn, hd, _, _⟩ := separation hk w hw hg
  have hinv := (invariant hk w hw).2.2
  rw [(full_iff w hw).2]
  cases b
  · change 4 * Calibration.dist w ≤ 8*k at bound
    exact ⟨iff_of_false (by omega) Bool.false_ne_true, fun h => (Bool.false_ne_true h).elim⟩
  · change cheap w ≤ 5*k+5 at bound
    exact ⟨iff_of_true (by omega) rfl, fun _ => by omega⟩

/-- One streaming bit suffices given access to successive records.
    The final record alone is the same goal for both histories. -/
def sawFull (x : State k) : List (Mask k) → Bool
  | [] => false
  | s::w =>
    let y := Calibration.flip x s
    let changed := Finset.univ.filter (fun i => x i ≠ y i)
    decide (changed.card = 2*k+1) || sawFull y w

theorem read_from_records (x : State k) (w : List (Mask k)) :
    sawFull x w = true ↔ Full w := by
  induction w generalizing x with
  | nil => simp [sawFull, Full]
  | cons s w ih =>
    simp only [sawFull, recover, Bool.or_eq_true, decide_eq_true_eq, ih]
    simp [Full]

/-- No single verified value of the full-step flag is forced on a class
    containing even one selected optimum of each tariff. -/
theorem not_forced (hk : 2 ≤ k) {cut : List (Mask k) → Prop}
    (ha : cut (A k)) (hb : cut (B k))
    (admit : List (Mask k) → Prop)
    (cover : ∀ b, ∃ w, Best b cut w ∧ admit w) :
    ¬ ∃ value, M1Forced (CompletionForcesReadout admit Full) value := by
  obtain ⟨u, f, au⟩ := cover false
  obtain ⟨v, g, av⟩ := cover true
  apply distinct_readouts_no_m1_forced admit Full au av
  intro eq
  have h := (identifies hk g hb).1.mpr rfl
  rw [← eq] at h
  exact Bool.false_ne_true ((identifies hk f ha).1.mp h)


/-- At k = 2 the strict sign is already present: 16 vs 24 and 16 vs 15. -/
theorem five_bits :
    bill false (A 2) = 16 ∧ bill false (B 2) = 24 ∧
    bill true (A 2) = 16 ∧ bill true (B 2) = 15 := by
  obtain ⟨_, _, _, _, h, i, j, l⟩ := paths (k := 2) le_rfl
  exact ⟨h, j, i, l⟩

/-- All executables cost at least four quarter units per step at k = 1. -/
private theorem unit_floor (b : Bool) (w : List (Mask 1)) (hw : ok w) :
    4 * w.length ≤ bill b w := by
  induction w with
  | nil => simp
  | cons s w ih =>
    have ht := ih (fun t ht => hw t (List.mem_cons_of_mem _ ht))
    have hs := hw s (by simp)
    rw [bill_cons, List.length_cons]
    unfold charge low
    split <;> omega

theorem boundary (b : Bool) :
    Best b (fun _ => True) (A 1) ∧ Best b (fun v => v.length = 2) (A 1) := by
  have ha : ok (A 1) := by simp [ok, A, half]
  have endA : run (start 1) (A 1) = goal 1 := by
    funext i
    match i with
    | none => simp [A, run, Calibration.flip, start, goal, half]
    | some (x, j) => fin_cases j; cases x <;> simp [A, run, Calibration.flip, start, goal, half]
  have costA : bill b (A 1) = 8 := by cases b <;> decide
  have optimal (w : List (Mask 1)) (hw : ok w) (hg : run (start 1) w = goal 1) :
      (system 1 b).totalPrice (start 1) (A 1) ≤ (system 1 b).totalPrice (start 1) w := by
    have n : 2 ≤ w.length := by
      have hd : hammingDist (start 1) (goal 1) = 2 := by decide
      rw [← hg] at hd
      cases w with
      | nil => simp [run] at hd
      | cons s w =>
        cases w with
        | nil =>
          have hs := hw s (by simp)
          change hammingDist (start 1) (Calibration.flip (start 1) s) = 2 at hd
          rw [delta] at hd
          omega
        | cons => simp
    rw [same_bill, same_bill, costA]
    exact_mod_cast (show 8 ≤ bill b w from (Nat.mul_le_mul_left 4 n).trans (unit_floor b w hw))
  exact ⟨⟨⟨ha, endA, trivial⟩, fun w h => optimal w h.1 h.2.1⟩,
         ⟨⟨ha, endA, rfl⟩, fun w h => optimal w h.1 h.2.1⟩⟩


/-- If the full operation is omitted, no new price comparison is needed. -/
theorem small_only (hk : 2 ≤ k) (b : Bool) :
    Best b (fun w => ¬ Full w) (A k) := by
  have f := attained hk false (cut := fun _ => True) trivial
  have hA : ¬ Full (A k) := fun h => Bool.false_ne_true ((identifies hk f trivial).1.mp h)
  have agree (w : List (Mask k)) (h : ok w) (hn : ¬ Full w) :
      bill b w = 4 * Calibration.dist w := by
    obtain ⟨le, strict⟩ := full_iff w h
    have eq := le_antisymm le (le_of_not_gt (fun hlt => hn (strict.mpr hlt)))
    cases b
    · rfl
    · exact eq
  refine ⟨⟨f.1.1, f.1.2.1, hA⟩, ?_⟩
  rintro v ⟨hv, hg, hn⟩
  rw [same_bill, same_bill, agree (A k) f.1.1 hA, agree _ hv hn]
  have le := f.2 v ⟨hv, hg, trivial⟩
  rw [same_bill, same_bill] at le
  exact le

#print axioms verified
#print axioms calibrated
#print axioms recover
#print axioms optimum
#print axioms best_of_execution
#print axioms all_and_two
#print axioms identifies
#print axioms read_from_records
#print axioms not_forced
#print axioms five_bits
#print axioms boundary
#print axioms small_only

end D0Audit.JointPrice
