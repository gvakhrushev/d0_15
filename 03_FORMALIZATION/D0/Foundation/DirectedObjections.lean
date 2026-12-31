import D0.Representation.OrientationZoneDescentNoGo

/-!
# Directed objections to a binary claim

The old answer a, submitted polarity c, and refutation d = a XOR c
give three partitions of four semantic cases into two pairs.
Hold one of these three answers fixed and ask a question distinguishing
the two cases in that pair. The sign of the answer is retained while
the other case becomes the argument of the next question.

The order effect and the quaternion operations below are derived on
these logical cases. This makes no assumption that spacetime has the
dimension of the case table, or that a particular physical process
implements all the commands simultaneously.
-/

namespace D0.Foundation.DirectedObjections

open D0 D0.Claims D0.Representation.PointedShell

def old (x : Role) := x.1 == 1
def claim (x : Role) := x.2 == 1
def refuted (x : Role) := old x ^^ claim x

/-- Signed composition is a two-sided binary comparison. -/
theorem signed_rule (combine : Bool → Bool → Bool)
    (unit : combine false false = false)
    (flip₁ : ∀ a b, combine (!a) b ≠ combine a b)
    (flip₂ : ∀ a b, combine a (!b) ≠ combine a b) :
    ∀ a b, combine a b = (a ^^ b) := by
  have h₁ := flip₁ false false
  have h₂ := flip₂ false false
  have h₃ := flip₁ false true
  simp only [Bool.not_false, unit, Bool.not_eq_false] at h₁ h₂ h₃
  cases ha : combine false true <;> cases hb : combine true false <;>
    cases hc : combine true true <;> simp_all

/-- The three nonzero changes hold d, a and c respectively. -/
theorem three_pairs (x : Role) :
    (old (x + B) = !old x ∧ claim (x + B) = !claim x ∧ refuted (x + B) = refuted x) ∧
    (old (x + C) = old x ∧ claim (x + C) = !claim x ∧ refuted (x + C) = !refuted x) ∧
    (old (x + D) = !old x ∧ claim (x + D) = claim x ∧ refuted (x + D) = !refuted x) := by
  revert x
  decide +kernel

/-- A directed question distinguishes the two endpoints of each
pair. No compatibility across directions or even pairs is assumed. -/
def distinguishes (u : Role) (ask : Role → Bool) : Prop :=
  ∀ x, ask (x + u) ≠ ask x

/-- This is the signed substitution of one further question, not
the translation of an unchanged assertion into another language. -/
def step (u : Role) (ask : Role → Bool) (x : Omega8) : Omega8 :=
  (x.1 + u, x.2 ^^ ask x.1)

/-- Given one of the three old answers, what remains undecided?
There is precisely one other case with that same answer. -/
def held (u x : Role) :=
  if u = B then refuted x else if u = C then old x else claim x

theorem other_case (u : Role) (hu : u ≠ A) (x y : Role) :
    (y ≠ x ∧ held u y = held u x) ↔ y = x + u := by
  revert u x y
  decide +kernel

/-- The experiment is specified by the allegation to be refuted.
Any history, space and time of evaluation may be used. -/
theorem forced_step {H : Type*} {u : Role} (hu : u ≠ A)
    (ask : Role → Bool) (read : H → Omega8) (h k : H)
    (alternative : (read k).1 ≠ (read h).1)
    (fixed : held u (read k).1 = held u (read h).1)
    (refutation : (read k).2 = true ↔ (read h).2 ≠ ask (read h).1) :
    read k = step u ask (read h) := by
  apply Prod.ext
  · exact (other_case u hu _ _).mp ⟨alternative, fixed⟩
  · change (read k).2 = ((read h).2 ^^ ask (read h).1)
    revert refutation
    cases (read k).2 <;> cases (read h).2 <;> cases ask (read h).1 <;> decide

def negate (x : Omega8) : Omega8 := (x.1, !x.2)

theorem twice {u : Role} {f : Role → Bool} (h : distinguishes u f) (x : Omega8) :
    step u f (step u f x) = negate x := by
  have h₀ : ∀ a v : Role, a + v + v = a := by decide +kernel
  have hf := h x.1
  simp only [step, negate, h₀, Prod.mk.injEq, true_and]
  revert hf
  cases f (x.1 + u) <;> cases f x.1 <;> cases x.2 <;> decide

/-- A pair can be oriented by either of the two bits which change.
The two cyclic choices are defined before using a group table. -/
def cyclic (side : Bool) (u : Role) (x : Role) : Bool :=
  if u = B then (if side then claim x else old x)
  else if u = C then (if side then refuted x else claim x)
  else if u = D then (if side then old x else refuted x)
  else false

def next (u : Role) : Role := if u = B then C else if u = C then D else B

theorem signs (u : Role) (hu : u ≠ A) :
    (∀ s, distinguishes u (cyclic s u)) ∧
    (∀ s, cyclic s u A = false) ∧
    cyclic false u (next u) ≠ cyclic true u (next u) ∧
    (∀ x, x = A ∨ x = next u ∨ x = A + u ∨ x = next u + u) := by
  unfold distinguishes
  revert u
  decide +kernel

private theorem change_sign {u : Role} {f : Role → Bool} (h : distinguishes u f)
    (x : Role) : f (x + u) = !f x := by
  have H := h x
  revert H
  cases f (x + u) <;> cases f x <;> decide

/-- The first pair fixes the polarity, the second fixes which of the
two changing questions was used. No enumeration of protocols. -/
theorem classify {u : Role} (hu : u ≠ A) (f : Role → Bool) (h : distinguishes u f) :
    ∃ s, ∀ x, f x = (f A ^^ cyclic s u x) := by
  obtain ⟨both, base, diff, cover⟩ := signs u hu
  have select : ∃ s, f (next u) = (f A ^^ cyclic s u (next u)) := by
    by_cases eq : f (next u) = (f A ^^ cyclic false u (next u))
    · exact ⟨false, eq⟩
    · refine ⟨true, ?_⟩
      revert eq diff
      cases f (next u) <;> cases f A <;>
        cases cyclic false u (next u) <;> cases cyclic true u (next u) <;> decide
  obtain ⟨s, hs⟩ := select
  have advance (x : Role) (hx : f x = (f A ^^ cyclic s u x)) :
      f (x + u) = (f A ^^ cyclic s u (x + u)) := by
    rw [change_sign h, change_sign (both s), hx]
    cases f A <;> cases cyclic s u x <;> decide
  have ha : f A = (f A ^^ cyclic s u A) := by simp [base]
  refine ⟨s, ?_⟩
  intro x
  rcases cover x with rfl | rfl | rfl | rfl
  · exact ha
  · exact hs
  · exact advance _ ha
  · exact advance _ hs

/-- Choosing oppositely directed comparisons changes the common name
of a signed state by quaternion conjugation. This is the sole change
of frame needed below, in the book ordering A,B,C,D = 1,i,j,k. -/
def label (side : Bool) (x : Omega8) : Fin 8 :=
  bookIndex (x.1, if side && (x.1 != A) then !x.2 else x.2)

set_option maxHeartbeats 800000 in
theorem labels (s : Bool) : Function.Bijective (label s) := by
  cases s <;> constructor
  all_goals first | (unfold Function.Injective; decide +kernel)
                  | (unfold Function.Surjective; decide +kernel)

theorem label_axes (s : Bool) (u : Role) (e : Bool) :
    label s (u,e) = bookIndex (u,false) ∨ label s (u,e) = bookIndex (u,true) := by
  unfold label
  split <;> cases e <;> simp

set_option maxHeartbeats 1400000 in
theorem directed_product (s : Bool) (u : Role) (e : Bool) (x : Omega8) :
    label s (step u (fun y => e ^^ cyclic s u y) x) =
      Q8.mul (label s (u,e)) (label s x) := by
  revert s u e x
  decide +kernel

/-- One binary question for each direction. -/
abbrev Questions := Role → Role → Bool

def run (ask : Questions) : List Role → Omega8 → Omega8
  | [], x => x
  | u::w, x => step u (ask u) (run ask w x)

theorem run_append (ask : Questions) (a b : List Role) (x : Omega8) :
    run ask (a ++ b) x = run ask a (run ask b x) := by
  induction a with
  | nil => rfl
  | cons u w ih => simp only [List.cons_append, run, ih]

/-- The generated command is an actual word in the three given tests.
There is no primitive quaternion operation in run. -/
def produces (ask : Questions) (s : Bool) (a : Fin 8) : Prop :=
  ∃ w : List Role, (∀ u ∈ w, u ≠ A) ∧
    ∀ x, label s (run ask w x) = Q8.mul a (label s x)

set_option maxHeartbeats 1400000 in
private theorem associative (a b c : Fin 8) :
    Q8.mul a (Q8.mul b c) = Q8.mul (Q8.mul a b) c := by
  revert a b c
  decide +kernel

theorem produces.mul {ask : Questions} {s : Bool} {a b : Fin 8}
    (ha : produces ask s a) (hb : produces ask s b) : produces ask s (Q8.mul a b) := by
  obtain ⟨v, hv, first⟩ := ha
  obtain ⟨w, hw, second⟩ := hb
  refine ⟨v ++ w, ?_, ?_⟩
  · intro u mem
    exact (List.mem_append.mp mem).elim (hv u) (hw u)
  · intro x
    rw [run_append, first, second, associative]

private theorem signs_of_axis (u : Role) (hu : u ≠ A) (e : Bool) :
    Q8.mul (bookIndex (u,e)) (bookIndex (u,e)) = 1 ∧
    Q8.mul 1 (bookIndex (u,e)) = bookIndex (u,!e) := by
  revert u e
  decide +kernel

def axis (ask : Questions) (s : Bool) (u : Role) : Prop :=
  ∀ e, produces ask s (bookIndex (u,e))

theorem axis_of_one {ask : Questions} {s : Bool} {u : Role}
    (hu : u ≠ A) {e : Bool} (h : produces ask s (bookIndex (u,e))) :
    axis ask s u := by
  have hneg := (h.mul h).mul h
  obtain ⟨square, opposite⟩ := signs_of_axis u hu e
  rw [square, opposite] at hneg
  intro t
  cases e <;> cases t <;> first | exact h | exact hneg

theorem one_side (ask : Questions) (u : Role) (hu : u ≠ A) (h : distinguishes u (ask u)) :
    ∃ s, axis ask s u := by
  obtain ⟨s, align⟩ := classify hu (ask u) h
  have p : produces ask s (label s (u, ask u A)) := by
    refine ⟨[u], by simpa, ?_⟩
    intro x
    change label s (step u (ask u) x) = _
    have eq := directed_product s u (ask u A) x
    exact (congrArg (fun a => label s (step u a x)) (funext align)).trans eq
  refine ⟨s, ?_⟩
  rcases label_axes s u (ask u A) with hp | hp <;> rw [hp] at p <;> exact axis_of_one hu p

/-- No prescribed orientation of the three questions, invariance
under permutations of them or assumed failure of commutativity. -/
theorem three_axes (ask : Questions)
    (h : ∀ u, u ≠ A → distinguishes u (ask u)) :
    ∃ s, axis ask s B ∧ axis ask s C ∧ axis ask s D := by
  obtain ⟨b, hb⟩ := one_side ask B (by decide) (h B (by decide))
  obtain ⟨c, hc⟩ := one_side ask C (by decide) (h C (by decide))
  obtain ⟨d, hd⟩ := one_side ask D (by decide) (h D (by decide))
  have same : b = c ∨ c = d ∨ d = b := by
    cases b <;> cases c <;> cases d <;> decide
  rcases same with hbc | hcd | hdb
  · subst c
    exact ⟨b, hb, hc, axis_of_one (u := D) (e := false) (by decide)
      ((hb false).mul (hc false))⟩
  · subst d
    exact ⟨c, axis_of_one (u := B) (e := false) (by decide)
      ((hc false).mul (hd false)), hc, hd⟩
  · subst b
    exact ⟨d, hb, axis_of_one (u := C) (e := false) (by decide)
      ((hd false).mul (hb false)), hd⟩

/-- Every system of separating questions generates a copy of the
same eight operations on the eight signed roles. Other words may
contain more information. -/
theorem all_eight (ask : Questions) (h : ∀ u, u ≠ A → distinguishes u (ask u)) :
    ∃ s, Function.Bijective (label s) ∧ ∀ a : Fin 8, produces ask s a := by
  obtain ⟨s, b, c, d⟩ := three_axes ask h
  refine ⟨s, labels s, ?_⟩
  intro a
  fin_cases a
  · exact (b false).mul (b true)
  · exact (b false).mul (b false)
  · exact b false
  · exact b true
  · exact c false
  · exact c true
  · exact d false
  · exact d true

/-! ## What can be inferred from a single old comparison? -/

def allowed (w : List Role) : Prop := ∀ u ∈ w, u ≠ A

/-- A word may have a long derivation. Can its effect be inferred from
what it did on this one old start, even on another argument? -/
def identified (ask : Questions) (a c d : Omega8) : Prop :=
  ∀ v w, allowed v → allowed w → run ask v a = c → run ask w a = c →
    run ask v d = run ask w d

def extend (a c d : Fin 8) : Fin 8 := Q8.mul (Q8.mul c (Q8.inv a)) d

theorem extend_base (a c : Fin 8) : extend a c a = c := by
  revert a c
  decide +kernel

set_option maxHeartbeats 1200000 in
theorem extend_word (z a d : Fin 8) : extend a (Q8.mul z a) d = Q8.mul z d := by
  revert z a d
  decide +kernel

theorem other_start {ask : Questions} {s : Bool}
    (gen : ∀ g, produces ask s g) (a c : Omega8) :
    ∃ w, allowed w ∧ run ask w a = c ∧
      ∀ d, label s (run ask w d) = extend (label s a) (label s c) (label s d) := by
  obtain ⟨w, hw, acts⟩ := gen (Q8.mul (label s c) (Q8.inv (label s a)))
  refine ⟨w, hw, (labels s).1 ?_, acts⟩
  exact (acts a).trans (extend_base _ _)

/-- If two surviving accounts agree at the old start and disagree at a
second start, the first observation does not answer the question. For
every other case the continuation is forced. Neither equivariance nor
a group law for all the comparison words is an input. -/
theorem identified_iff {ask : Questions} {s : Bool}
    (gen : ∀ g, produces ask s g) (a c d : Omega8) :
    identified ask a c d ↔
      ∀ w, allowed w → run ask w a = c →
        label s (run ask w d) = extend (label s a) (label s c) (label s d) := by
  constructor
  · intro h w hw wc
    obtain ⟨v, hv, vc, other⟩ := other_start gen a c
    rw [h w v hw hv wc vc]
    exact other d
  · intro h v w hv hw vc wc
    exact (labels s).1 ((h v hv vc).trans (h w hw wc).symm)

/-- It even suffices to check the identity of the resulting answer
at one fixed reference, for the three single substitutions. -/
def fromReference (ask : Questions) (a : Omega8) :=
  ∀ u, u ≠ A → ∀ d, identified ask a (step u (ask u) a) d

theorem extends_all {ask : Questions} {s : Bool}
    (gen : ∀ g, produces ask s g) {a : Omega8} (ha : fromReference ask a)
    {w : List Role} (hw : allowed w) :
    ∃ z, ∀ d, label s (run ask w d) = Q8.mul z (label s d) := by
  induction w with
  | nil =>
    exact ⟨0, fun d => (show ∀ g : Fin 8, g = Q8.mul 0 g by decide +kernel) (label s d)⟩
  | cons u w ih =>
    have hu := hw u (List.mem_cons_self ..)
    obtain ⟨z, hz⟩ := ih (fun v hv => hw v (List.mem_cons_of_mem _ hv))
    let p := Q8.mul (label s (step u (ask u) a)) (Q8.inv (label s a))
    refine ⟨Q8.mul p z, ?_⟩
    intro d
    have one := (identified_iff gen _ _ _).mp (ha u hu (run ask w d)) [u]
      (by simpa [allowed]) rfl
    change label s (run ask (u :: w) d) = Q8.mul p (label s (run ask w d)) at one
    rw [one, hz, associative]

theorem all_from_reference {ask : Questions}
    (h : ∀ u, u ≠ A → distinguishes u (ask u)) (a : Omega8) :
    fromReference ask a ↔ ∀ b c d, identified ask b c d := by
  obtain ⟨s, _, gen⟩ := all_eight ask h
  refine ⟨?_, fun h _ _ d => h _ _ d⟩
  intro ha b c d
  apply (identified_iff gen b c d).mpr
  intro w hw wc
  obtain ⟨z, hz⟩ := extends_all gen ha hw
  rw [← wc, hz, hz, extend_word]


/-- A word on the old signs specifies the question at the fourth place
when this can be done using just the two issues at the first place. -/
def response (a c d b : Fin 8) : ℤ :=
  let u := extend a c d
  let v := extend a d c
  if u = v then 0 else (if b = u then 1 else 0) - (if Q8.mul 1 b = u then 1 else 0)

/-- Read the answer without any group table. First and second are the
two actual orders of the substitutions, applied to the same old case. -/
def contrast (first second b : Omega8) : ℤ :=
  if first = second then 0 else
    (if b = first then 1 else 0) - (if negate b = first then 1 else 0)

theorem label_negate (s : Bool) (b : Omega8) :
    label s (negate b) = Q8.mul 1 (label s b) := by
  revert s b
  decide +kernel

theorem read_contrast {s : Bool} {p q : Omega8} {a c d : Fin 8}
    (hp : label s p = extend a c d) (hq : label s q = extend a d c) (b : Omega8) :
    contrast p q b = response a c d (label s b) := by
  unfold contrast response
  simp only [← hp, ← hq, ← label_negate, (labels s).1.eq_iff]

/-- The two words can have any lengths. A discrepancy can only occur
if at least one of their effects is not determined by its old issue. -/
theorem order_or_unidentified {ask : Questions} {s : Bool}
    (gen : ∀ g, produces ask s g) {v w : List Role} (hv : allowed v) (hw : allowed w)
    {a c d : Omega8} (hc : run ask v a = c) (hd : run ask w a = d) (b : Omega8) :
    contrast (run ask v d) (run ask w c) b =
      response (label s a) (label s c) (label s d) (label s b) ∨
      ¬ identified ask a c d ∨ ¬ identified ask a d c := by
  by_cases h : identified ask a c d
  · by_cases h' : identified ask a d c
    · exact Or.inl (read_contrast ((identified_iff gen _ _ _).mp h v hv hc)
        ((identified_iff gen _ _ _).mp h' w hw hd) b)
    · exact Or.inr (Or.inr h')
  · exact Or.inr (Or.inl h)


/-! ## The two polarities of an objection -/

/-- The asserted polarity is a question in its own right. An objection
to the assertion and one to its negation have opposite verdicts. -/
abbrev Evidence := Bool × Fin 8

def reverseSign (x : Evidence) : Evidence := (x.1, Q8.mul 1 x.2)

def withVerdict (p : Bool) (g : Fin 8) : Fin 8 := if p then Q8.mul 1 g else g

/-- Order 1,j,k,i used by the four issue holders in the execution. -/
def mark : Fin 4 → Fin 8 := ![0,4,6,2]

def command (r : Fin 4) (x : Evidence) : Evidence :=
  (if r = 0 then !x.1 else x.1, withVerdict x.1 (Q8.mul (mark r) x.2))

def actual (s : Bool) (p : Bool) (x : Omega8) : Evidence := (p, label s x)

def report (p : Bool) (x : Omega8) : Omega8 := (x.1, x.2 ^^ p)

theorem verdict_sign (s p : Bool) (x : Omega8) :
    label s (report p x) = withVerdict p (label s x) := by
  revert s p x
  decide +kernel

theorem command_zero (s p : Bool) (x : Omega8) :
    actual s (!p) (report p x) = command 0 (actual s p x) := by
  revert s p x
  decide +kernel

/-- The other three questions are words of the old calculus, followed
by ONE decision whether the reported assertion agrees with the result. -/
theorem command_word {s : Bool} {ask : Questions} (gen : ∀ g, produces ask s g)
    (r : Fin 4) (hr : r ≠ 0) :
    ∃ w, allowed w ∧ ∀ p x,
      actual s p (report p (run ask w x)) = command r (actual s p x) := by
  obtain ⟨w, hw, act⟩ := gen (mark r)
  refine ⟨w, hw, ?_⟩
  intro p x
  simp only [actual, command, hr, if_false, verdict_sign, act]

theorem square (r : Fin 4) (x : Evidence) :
    command r (command r x) = reverseSign x := by
  revert r x
  decide +kernel

theorem central (r : Fin 4) (x : Evidence) :
    command r (reverseSign x) = reverseSign (command r x) := by
  revert r x
  decide +kernel

theorem reverse_twice (x : Evidence) : reverseSign (reverseSign x) = x := by
  revert x
  decide +kernel

theorem opposite_answer (x : Evidence) : x ≠ reverseSign x := by
  revert x
  decide +kernel

set_option maxHeartbeats 2000000 in
theorem switch (r t : Fin 4) (h : r ≠ t) (x : Evidence) :
    command r (command t x) = reverseSign (command t (command r x)) := by
  revert r t x
  decide +kernel

theorem recover (r t : Fin 4) (x : Evidence) (h : r ≠ t) :
    command r x ≠ command t x ∧ command r x ≠ reverseSign (command t x) := by
  revert r t x
  decide +kernel

/-- The two chronologies give the same signed issue off the chosen
pair, and exactly opposite issues on it. This is the full action of
the elementary skew map in (Ск19), before any linear extension. -/
theorem chronology (r t i : Fin 4) (x : Evidence) :
    let first := command r (command t (command i x))
    let last := command i (command r (command t x))
    if r = t ∨ (i ≠ r ∧ i ≠ t) then first = last
    else first = reverseSign last ∧
      (if i = r then first = command t x else first = reverseSign (command r x)) := by
  dsimp only
  by_cases rt : r = t
  · subst t
    rw [if_pos (Or.inl rfl), square, square, central]
  by_cases ir : i = r
  · subst i
    rw [if_neg (by simp [rt]), if_pos rfl, square, reverse_twice,
        switch r t rt (command r x), square, central, reverse_twice]
    exact ⟨rfl, rfl⟩
  by_cases it : i = t
  · subst i
    rw [if_neg (by simp [rt]), if_neg ir, square, switch t r ir (command t x),
        square, central, reverse_twice]
    exact ⟨rfl, rfl⟩
  rw [if_pos (Or.inr ⟨ir, it⟩), switch i r ir, switch i t it, central, reverse_twice]


/-! ## Recognizing the return of an unchanged question -/

/-- Identity preserves the argument and sign. Central negation preserves
the argument with the other sign. The remaining operations ask about a
different case. -/
def returned (g : Fin 8) : ℤ :=
  (if g = 0 then 1 else 0) - (if g = 1 then 1 else 0)

theorem return_at (g x : Fin 8) :
    returned g = (if Q8.mul g x = x then 1 else 0) -
      (if Q8.mul g x = Q8.mul 1 x then 1 else 0) := by
  revert g x
  decide +kernel

theorem return_of_proof {ask : Questions} {s : Bool}
    {g : Fin 8} {w : List Role}
    (hw : ∀ x, label s (run ask w x) = Q8.mul g (label s x)) (x : Omega8) :
    returned g = (if run ask w x = x then 1 else 0) -
      (if run ask w x = negate x then 1 else 0) := by
  rw [return_at g (label s x), ← hw, ← label_negate]
  simp only [(labels s).1.eq_iff]

theorem opposite_product (g : Fin 8) (hg : g ≠ 0 ∧ g ≠ 1) :
    ∃ u v, Q8.mul u v = g ∧ Q8.mul v u = Q8.mul 1 g := by
  revert g
  decide +kernel

/-- Uniqueness on single issues. No bilinear extension or continuity
is used. Neither the cut nor the beginning of the cyclic word is marked. -/
theorem cyclic_score (score : Fin 8 → Fin 8 → ℤ)
    (cut : ∀ a b c, score (Q8.mul a b) c = score a (Q8.mul b c))
    (cycle : ∀ a b, score a b = score b a)
    (sign : ∀ a, score (Q8.mul 1 a) 0 = -score a 0)
    (a b : Fin 8) : score a b = score 0 0 * returned (Q8.mul a b) := by
  have move (x y) : score (Q8.mul x y) 0 = score x y := by
    rw [cut, show Q8.mul y 0 = y from (show ∀ i : Fin 8, Q8.mul i 0 = i by decide +kernel) y]
  rw [← move]
  generalize Q8.mul a b = g
  by_cases p : g = 0
  · subst g
    simp [returned]
  by_cases q : g = 1
  · subst g
    rw [show score 1 0 = -score 0 0 from sign 0]
    simp [returned]
  obtain ⟨x, y, xy, yx⟩ := opposite_product g ⟨p, q⟩
  have neg : score g 0 = -score g 0 := by
    calc
      _ = score x y := by rw [← xy, move]
      _ = score y x := cycle _ _
      _ = score (Q8.mul y x) 0 := (move _ _).symm
      _ = -score g 0 := by rw [yx, sign]
  simp [returned, p, q]
  omega

theorem signature (r t : Fin 4) :
    returned (Q8.mul (mark r) (mark t)) =
      if r = t then (if r = 0 then 1 else -1) else 0 := by
  revert r t
  decide +kernel


/-- Either orientation of the original three truth questions supplies
a calculus in which one old issue determines an action at every start.
This is a construction before invoking any claim of uniqueness. -/
theorem truth_questions (s : Bool) :
    (∀ u, u ≠ A → distinguishes u (cyclic s u)) ∧
    ∀ a c d, identified (cyclic s) a c d := by
  have regular (w : List Role) :
      ∃ z, ∀ x, label s (run (cyclic s) w x) = Q8.mul z (label s x) := by
    induction w with
    | nil =>
      exact ⟨0, fun x => (show ∀ g : Fin 8, g = Q8.mul 0 g by decide +kernel) (label s x)⟩
    | cons u w ih =>
      obtain ⟨z, hz⟩ := ih
      refine ⟨Q8.mul (label s (u,false)) z, ?_⟩
      intro x
      have dir := directed_product s u false (run (cyclic s) w x)
      simp only [Bool.false_xor] at dir
      rw [run, dir, hz, associative]
  refine ⟨fun u hu => (signs u hu).1 s, ?_⟩
  intro a c d v w _ _ vc wc
  obtain ⟨x, hx⟩ := regular v
  obtain ⟨y, hy⟩ := regular w
  apply (labels s).1
  calc
    _ = extend (label s a) (label s (run (cyclic s) v a)) (label s d) := by
      rw [hx, hx, extend_word]
    _ = extend (label s a) (label s (run (cyclic s) w a)) (label s d) := by rw [vc, wc]
    _ = _ := by rw [hy, hy, extend_word]

end D0.Foundation.DirectedObjections
