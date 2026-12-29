import D0.Condensed.RecordTransfer

/-!
A single question on the fixed public cut r+h, including cuts
inside a two-tick letter. See READINESS_RU.md. The input is the same archive
on which the old program is run. Build via replay_bridge.py.
-/

namespace D0.ContinuationArchive

open D0.Foundation D0.Condensed.Records D0.CondensedAnchor
open D0.Foundation.VerifiabilityNecessity D0.Foundation.VerificationCore

theorem join (y : List Bool) (h : ℕ) (s : History) :
    cut (weightExp y + h) (prepend y s) = y ++ cut h s := by
  induction y with
  | nil => simp [weightExp, prepend]
  | cons a y ih =>
    rw [weight_cons, prepend]
    have low := cost_bounds a
    obtain ⟨n, hn⟩ := Nat.exists_eq_succ_of_ne_zero
      (show cost a + weightExp y + h ≠ 0 by omega)
    rw [hn, cut_put, show n+1-cost a = weightExp y+h by omega, ih]
    rfl

/-- Every pair of the early word and any late input occurs on one archive. -/
theorem realize (y : List Bool) (s : History) :
    ∃ x : D0Continuum, beta x = prepend y s :=
  ⟨embed (prepend y s), beta_embed _⟩

theorem old_cut {r : ℕ} (h : ℕ) (x : D0Continuum) (y : List Bool) (s : History)
    (size : weightExp y = r) (input : beta x = prepend y s) :
    cut (r+h) (beta x) = y ++ cut h s := by
  rw [input, ← size, join]

/-- Equality of all the old answers identifies both parts. -/
theorem distinguish {r : ℕ} (h : ℕ) (x z : D0Continuum) (y u : List Bool)
    (s t : History) (sy : weightExp y = r) (su : weightExp u = r)
    (ex : beta x = prepend y s) (ez : beta z = prepend u t) :
    (∀ w : Commands, (archiveSource liftDrop).profile (r+h,x) w () =
      (archiveSource liftDrop).profile (r+h,z) w ()) ↔
      y = u ∧ cut h s = cut h t := by
  simp only [archive_source_profile liftDrop liftDrop_law, source_play]
  constructor
  · intro same
    have full : cut (r+h) (beta x) = cut (r+h) (beta z) :=
      play_injective (funext same)
    have first := coarsen (Nat.le_add_right r h) full
    have left := old_cut 0 x y s sy ex
    have right := old_cut 0 z u t su ez
    simp only [Nat.add_zero, cut_zero, List.append_nil] at left right
    have eq := left.symm.trans (first.trans right)
    rw [old_cut h x y s sy ex, old_cut h z u t su ez, eq] at full
    exact ⟨eq, List.append_cancel_left full⟩
  · rintro ⟨eq, tail⟩ w
    rw [old_cut h x y s sy ex, old_cut h z u t su ez, eq, tail]

/-- The controller may know the whole early word. An independent
correctness check using only the present one-step profile suffices. -/
theorem current_choice (choose : History → Bool)
    (ok : (Commands → Answer) → Bool → Bool)
    (valid : History → Prop)
    (exact : ∀ s, valid s → ∀ b, ok (fun q => source.profile (1,s) q ()) b = true ↔ b = choose s)
    (s t : History) (hs : valid s) (ht : valid t) (head : s 0 = t 0) :
    choose s = choose t := by
  have small (u : History) : cut 1 u = [u 0] := by
    have bounds := cost_bounds (u 0)
    rw [cut_succ, show 0+1-cost (u 0) = 0 by omega, cut_zero]
  have same : source.profile (1,s) = source.profile (1,t) := by
    apply (profile_eq_iff 1 s t).mpr
    rw [small, small, head]
  have yes := (exact s hs (choose s)).mpr rfl
  rw [same] at yes
  exact (exact t ht _).mp yes

/-- One letter at a time. The all-B case ends with no residual word. -/
def issue : List Bool → ℕ × List Bool
  | [] => (0, [])
  | true :: w => (0, w)
  | false :: w => ((issue w).1+1, (issue w).2)

/-- A full old cut may straddle the tick where the holder was changed. -/
def rebuild (r j : ℕ) (w : List Bool) : List Bool :=
  List.replicate j false ++ (if r ≤ 2*j then [] else true :: w)

def extra (r j : ℕ) : ℕ := if r ≤ 2*j then 1 else 0

theorem rebuild_step (r j : ℕ) (w : List Bool) :
    rebuild r (j+1) w = false :: rebuild (r-2) j w := by
  simp only [rebuild, List.replicate_succ, List.cons_append,
    show r ≤ 2*(j+1) ↔ r-2 ≤ 2*j by omega]

/-- The remainder can be stopped by the reader before the late content.
Its stopping budget uses only r and the time address. -/
theorem decode (r : ℕ) (s : History) :
    let y := cut r s
    let j := (issue y).1
    let w := (issue y).2
    rebuild r j w = y ∧ ∃ t, w = cut (r-(2*j+1)) t := by
  induction r using Nat.strong_induction_on generalizing s with
  | h r ih =>
    cases r with
    | zero => exact ⟨by simp [issue, rebuild], s, by simp [issue]⟩
    | succ n =>
      dsimp only
      rw [cut_succ]
      cases head : s 0 with
      | true =>
        refine ⟨?_, drop s, ?_⟩ <;> simp [issue, rebuild, cost]
      | false =>
        have step := ih (n+1-2) (by omega) (drop s)
        dsimp only at step
        obtain ⟨word, t, remain⟩ := step
        simp only [issue, show cost false = 2 by rfl, rebuild_step, word]
        refine ⟨trivial, t, ?_⟩
        rw [remain]
        congr 1
        omega

theorem leading_B (j : ℕ) (w : List Bool) :
    weightExp (List.replicate j false ++ w) = 2*j+weightExp w := by
  induction j with
  | zero => simp
  | succ j ih =>
    rw [List.replicate_succ, List.cons_append, weight_cons, ih, show cost false = 2 by rfl]
    omega

theorem saving (r : ℕ) (s : History) :
    let y := cut r s
    let j := (issue y).1
    let w := (issue y).2
    weightExp y + extra r j = 2*j+1+weightExp w ∧
    (r ≤ 2*j → weightExp y = 2*j) := by
  obtain ⟨word, t, rest⟩ := decode r s
  let y := cut r s
  let j := (issue y).1
  let w := (issue y).2
  have calcCost : weightExp y = 2*j + weightExp (if r ≤ 2*j then [] else true :: w) :=
    (congrArg weightExp word.symm).trans (leading_B _ _)
  change weightExp y + extra r j = 2*j+1+weightExp w ∧ (r ≤ 2*j → weightExp y = 2*j)
  by_cases stop : r ≤ 2*j
  · have empty : w = [] := rest.trans (by rw [show r-(2*j+1) = 0 by omega, cut_zero])
    simp only [if_pos stop, show weightExp [] = 0 by rfl] at calcCost
    simp [extra, stop, empty, weightExp, calcCost]
  · simp only [if_neg stop, weight_cons, show cost true = 1 by rfl] at calcCost
    simp only [extra, if_neg stop]
    omega

/-- No auxiliary input. This is a statement for all old archives at one
public depth, including a B straddling r and a prefix containing no A. -/
theorem full_receipt (r h : ℕ) (odd : r % 2 = 1) (hh : 1 ≤ h) (x : D0Continuum) :
    let y := cut r (beta x)
    let j := (issue y).1
    let w := (issue y).2
    ∃ s : History, beta x = prepend y s ∧
      let v := cut (r+h-weightExp y) s
      (∀ q : Commands, (archiveSource liftDrop).profile (r+h,x) q () =
        play (rebuild r j w ++ v) q) ∧
      2*(j+2+weightExp v)+weightExp w =
        weightExp y+weightExp v+(weightExp v+3+extra r j) ∧
      2*(j+2+weightExp v)+weightExp w ≤ 2*(h+1)+r+3 := by
  obtain ⟨s, hs⟩ := cut_prefix r (beta x)
  obtain ⟨a,b⟩ := cut_weight r (beta x)
  obtain ⟨word, rest⟩ := decode r (beta x)
  obtain ⟨charge, stop⟩ := saving r (beta x)
  dsimp only
  refine ⟨s, hs, ?_⟩
  dsimp only
  refine ⟨?_, ?_, ?_⟩
  · intro q
    rw [archive_source_profile liftDrop liftDrop_law, source_play, word]
    have old := old_cut (r+h-weightExp (cut r (beta x))) x _ s rfl hs
    rw [show weightExp (cut r (beta x)) + (r+h-weightExp (cut r (beta x))) = r+h by omega] at old
    rw [old]
  · omega
  · have tail := cut_weight (r+h-weightExp (cut r (beta x))) s
    unfold extra at charge
    split at charge <;> omega

/-- No new output variable has to be invented. At any positive old
depth, the existing public comparison has both verdicts on every row.
The competing input may be kept on the same archive interface. -/
theorem both_verdicts (n : ℕ) (x : D0Continuum)
    (E : TheoryVerification (archiveSource liftDrop).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) :
    ∃ z : D0Continuum, ∀ b : Bool,
      E.protocol.compare l c (representedRecord E (n+1,x))
        (representedRecord E (n+1,if b then z else x)) = b := by
  let z := embed (put (!(beta x 0)) (drop (beta x)))
  have different : cut (n+1) (beta x) ≠ cut (n+1) (beta z) := by
    intro h
    simp only [z, beta_embed, cut_succ, put_zero, List.cons.injEq] at h
    have nope := h.1
    cases eq : beta x 0 <;> simp [eq] at nope
  refine ⟨z, ?_⟩
  intro b
  cases b with
  | false =>
    apply Bool.eq_false_iff.mpr
    intro yes
    exact ((representedComparison_iff E l c (n+1,x) (n+1,x)).mp yes) rfl
  | true =>
    apply (representedComparison_iff E l c (n+1,x) (n+1,z)).mpr
    intro same
    apply different
    exact (archive_verified liftDrop_law E (n+1) x z).mp
      ((representedRecord_eq_iff E (n+1,x) (n+1,z)).mpr same)

/-- Given the two possible answers, a prefix word costing less than two
on both would be empty or a single A. They are comparable. -/
theorem return_price (word : Bool → List Bool) (reader : List Bool → Bool)
    (correct : ∀ b, reader (word b) = b)
    (stop : ∀ a b tail, word a ++ tail = word b → a = b) :
    (∃ b, 2 ≤ weightExp (word b)) ∧ word false ≠ word true := by
  have diff : word false ≠ word true := by
    intro eq
    have := correct false
    rw [eq, correct] at this
    cases this
  refine ⟨?_, diff⟩
  by_contra! small
  have short (b : Bool) : word b = [] ∨ word b = [true] := by
    have s := small b
    cases e : word b with
    | nil => exact Or.inl rfl
    | cons a w =>
      rw [e, weight_cons] at s
      have low := cost_bounds a
      cases w with
      | nil =>
        cases a
        · norm_num [cost, weightExp] at s
        · exact Or.inr rfl
      | cons d u =>
        rw [weight_cons] at s
        have := cost_bounds d
        omega
  rcases short false with a|a
  · have := stop false true (word true) (by rw [a, List.nil_append])
    cases this
  rcases short true with b|b
  · have := stop true false (word false) (by rw [b, List.nil_append])
    cases this
  exact diff (a.trans b.symm)

/-- Pointwise comparison with a literal immediate opening. Waiting
costs two ticks per step but replaces the old initial B's and the A.
Only the record containing no A lacks the one-tick surplus. -/
theorem one_tick (r : ℕ) (s : History) (v : ℕ) :
    let y := cut r s
    let j := (issue y).1
    let w := (issue y).2
    2*(j+2+v)+weightExp w+1 = (2*(2+v)+weightExp y) + extra r j := by
  obtain ⟨charge, _⟩ := saving r s
  dsimp only
  omega

#print axioms current_choice
#print axioms full_receipt
#print axioms both_verdicts
#print axioms return_price
#print axioms one_tick

end D0.ContinuationArchive
