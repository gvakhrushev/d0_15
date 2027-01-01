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

theorem labels (s : Bool) : Function.Bijective (label s) := by
  cases s <;> constructor
  all_goals first | (unfold Function.Injective; decide +kernel)
                  | (unfold Function.Surjective; decide +kernel)

theorem label_axes (s : Bool) (u : Role) (e : Bool) :
    label s (u,e) = bookIndex (u,false) ∨ label s (u,e) = bookIndex (u,true) := by
  unfold label
  split <;> cases e <;> simp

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
the elementary skew map in (Sk19), before any linear extension. -/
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

/-! ## A single change detected in a subsequent proof forces all sixteen cases -/
namespace Test

/-- A word of length at most two in the four old commands. -/
abbrev Trial := Option (Fin 4) × Option (Fin 4)

def fire : Option (Fin 4) → Evidence → Evidence
  | none => id
  | some i => command i

def act (w : Trial) (x : Evidence) := fire w.1 (fire w.2 x)

def right (d : Fin 8) (x : Evidence) : Evidence := (x.1, Q8.mul x.2 d)

theorem right_act (w : Trial) (d : Fin 8) (x : Evidence) :
    act w (right d x) = right d (act w x) := by
  have one : ∀ i : Option (Fin 4), ∀ g y, fire i (right g y) = right g (fire i y) :=
    by decide +kernel
  unfold act
  rw [one,one]

/-- Every name except one can be reached within two steps. -/
theorem reaches (x z : Evidence) (ok : z ≠ reverseSign (command 0 x)) :
    ∃ w : Trial, act w x = z := by
  revert x z
  decide +kernel

/-- An even word can multiply both versions by any one old name. -/
theorem diagonal (g : Fin 8) :
    ∃ w : Trial, ∀ x, act w x = (x.1, Q8.mul g x.2) := by
  revert g
  decide +kernel

def edge (x y u v : Evidence) : Prop := (x = u ∧ y = v) ∨ (y = u ∧ x = v)

instance (x y u v : Evidence) : Decidable (edge x y u v) := by
  unfold edge
  infer_instance

/-- When the versions differ, a short extra word links each requested
pair of opposite names to one common answer on the other version. -/
theorem cross (p : Bool) (d u : Fin 8) :
    ∃ w : Trial,
    let a := act w (p,0)
    let b := act w (!p,d)
    edge a b (p,u) (reverseSign (!p,Q8.mul u d)) ∨
    edge a b (reverseSign (p,u)) (!p,Q8.mul u d) := by
  revert p d u
  decide +kernel

variable {Y : Type} {f : Evidence → Y}

def same (f : Evidence → Y) (x y : Evidence) := ∀ w : Trial, f (act w x) = f (act w y)

theorem edge_agrees {x y u v : Evidence} (e : edge x y u v) (yes : f x = f y) :
    f u = f v := by
  rcases e with ⟨rfl,rfl⟩|⟨rfl,rfl⟩
  · exact yes
  · exact yes.symm

/-- On the same version, the two terminal names differ by a fixed
right multiplication. Its first or second power reverses the sign.
Of the two possible arcs between opposite signs one avoids the
single start unavailable within two steps. -/
theorem on_side (p : Bool) (d : Fin 8) (diff : d ≠ 0)
    (test : same f (p,0) (p,d)) (z : Evidence) :
    f z = f (reverseSign z) := by
  let stop := reverseSign (command 0 (p,0))
  have first (u : Evidence) (ok : u ≠ stop) : f u = f (right d u) := by
    obtain ⟨w,rfl⟩ := reaches (p,0) u ok
    rw [← right_act]
    have a : right d (p,0) = (p,d) := (show ∀ a b, right b (a,0) = (a,b) from by decide +kernel) p d
    rw [a]
    exact test w
  have covers (x m : Evidence) (a : Fin 8) (ne : a ≠ 0) :
      (x ≠ m ∧ (right a x = reverseSign x ∨
        (right a x ≠ m ∧ right a (right a x) = reverseSign x))) ∨
      (reverseSign x ≠ m ∧ (right a (reverseSign x) = x ∨
        (right a (reverseSign x) ≠ m ∧ right a (right a (reverseSign x)) = x))) := by
    have dx := opposite_answer x
    by_cases cen : a = 1
    · have e : ∀ u, right 1 u = reverseSign u := by decide +kernel
      by_cases xm : x = m
      · exact .inr ⟨xm ▸ dx.symm, .inl (by rw [cen,e,reverse_twice])⟩
      · exact .inl ⟨xm,.inl (by rw [cen,e])⟩
    have period : ∀ b u, b ≠ 0 → b ≠ 1 → right b (right b u) = reverseSign u := by decide +kernel
    have four : ∀ b u, b ≠ 0 → b ≠ 1 →
        right b (reverseSign u) ≠ u ∧ right b u ≠ reverseSign u ∧
        right b u ≠ right b (reverseSign u) := by decide +kernel
    obtain ⟨e₁,e₂,e₃⟩ := four a x ne cen
    by_cases xm : x = m
    · subst m
      exact .inr ⟨dx.symm,.inr ⟨e₁,(period _ _ ne cen).trans (reverse_twice x)⟩⟩
    by_cases ym : right a x = m
    · subst m
      exact .inr ⟨e₂.symm,.inr ⟨e₃.symm,(period _ _ ne cen).trans (reverse_twice x)⟩⟩
    exact .inl ⟨xm,.inr ⟨ym,period _ _ ne cen⟩⟩
  rcases covers z stop d diff with ⟨ok,dir|⟨more,dir⟩⟩|⟨ok,dir|⟨more,dir⟩⟩
  · exact (first z ok).trans (congrArg f dir)
  · exact (first z ok).trans ((first _ more).trans (congrArg f dir))
  · exact ((first _ ok).trans (congrArg f dir)).symm
  · exact ((first _ ok).trans ((first _ more).trans (congrArg f dir))).symm

theorem across (p : Bool) (d : Fin 8) (test : same f (p,0) (!p,d)) (z : Evidence) :
    f z = f (reverseSign z) := by
  have both (u : Fin 8) : f (p,u) = f (!p,Q8.mul u d) := by
    obtain ⟨w,eq⟩ := diagonal u
    have e := test w
    rw [eq,eq] at e
    have unit : ∀ v, Q8.mul v 0 = v := by decide +kernel
    simpa only [unit] using e
  have flip : ∀ a b, Q8.mul (Q8.mul 1 a) b = Q8.mul 1 (Q8.mul a b) := by decide +kernel
  have one (u : Fin 8) : f (p,u) = f (reverseSign (p,u)) := by
    have other : f (reverseSign (p,u)) = f (reverseSign (!p,Q8.mul u d)) := by
      simpa only [reverseSign,flip] using both (Q8.mul 1 u)
    obtain ⟨w,h|h⟩ := cross p d u
    · exact (edge_agrees h (test w)).trans other.symm
    · exact (both u).trans (edge_agrees h (test w)).symm
  rcases z with ⟨side,g⟩
  have h : side = p ∨ side = !p := by cases side <;> cases p <;> decide
  rcases h with rfl|rfl
  · exact one _
  have onto : ∀ a b, ∃ c, Q8.mul c a = b := by decide +kernel
  obtain ⟨u,rfl⟩ := onto d g
  apply (both u).symm.trans
  apply (one u).trans
  simpa only [reverseSign,flip] using both (Q8.mul 1 u)

/-- No distribution on the starts is used. The continuation can be
chosen after any two names have been supplied. -/
theorem separate (z : Evidence) (changes : f z ≠ f (reverseSign z))
    (x y : Evidence) (different : x ≠ y) :
    ∃ w : Trial, f (act w x) ≠ f (act w y) := by
  by_contra! fails
  obtain ⟨p,g⟩ := x
  let read := f ∘ right g
  have onto : ∀ a b : Evidence, ∃ d, right a.2 (b.1,d) = b := by decide +kernel
  obtain ⟨d,ey⟩ := onto (p,g) y
  have ex : right g (p,0) = (p,g) := (show ∀ q a, right a (q,0) = (q,a) from by decide +kernel) p g
  have eq : same read (p,0) (y.1,d) := by
    intro w
    simp only [read, Function.comp_apply, ← right_act, ex]
    change right g (y.1,d) = y at ey
    rw [ey]
    exact fails w
  have all (a : Evidence) : read a = read (reverseSign a) := by
    by_cases h : y.1 = p
    · rw [h] at eq ey
      apply on_side p d _ eq
      intro e
      subst d
      exact different (ex.symm.trans ey)
    have k : y.1 = !p := by cases e : y.1 <;> cases p <;> simp_all
    rw [k] at eq
    exact across p d eq a
  obtain ⟨b,ez⟩ := onto (p,g) z
  change right g (z.1,b) = z at ez
  have flip : ∀ a u, right a (reverseSign u) = reverseSign (right a u) := by decide +kernel
  apply changes
  simpa only [read,Function.comp_apply, flip,ez] using all (z.1,b)

/-- Even a distributed record with arbitrary codes must retain all
the distinctions when it can serve the nominated continuations. -/
theorem faithful {H : Type} (z : Evidence) (changes : f z ≠ f (reverseSign z))
    (store : Evidence → H)
    (use : ∀ x y, store x = store y → same f x y) :
    Function.Injective store := by
  intro x y e
  by_contra diff
  obtain ⟨w,bad⟩ := separate z changes x y diff
  exact bad (use x y e w)

/-- The continuation may select a single location. No additive
assumption about the storage or independence of the readers. -/
theorem many {ι H : Type} [Fintype ι] [Fintype H]
    (z : ι → Evidence) (test : ι → Evidence → Y)
    (changes : ∀ i, test i (z i) ≠ test i (reverseSign (z i)))
    (store : (ι → Evidence) → H)
    (use : ∀ x y, store x = store y → ∀ i, same (test i) (x i) (y i)) :
    16 ^ Fintype.card ι ≤ Fintype.card H := by
  classical
  have inj : Function.Injective store := by
    intro x y e
    funext i
    by_contra diff
    obtain ⟨w,bad⟩ := separate (z i) (changes i) (x i) (y i) diff
    exact bad (use x y e i w)
  have size := Fintype.card_le_of_injective _ inj
  rw [Fintype.card_fun, show Fintype.card Evidence = 16 from by decide] at size
  exact size

/-- If a use differs at any point from its opposite, identifying
even one pair destroys at least one application. No soundness claim
about a particular device is needed. -/
theorem collapses (x y : Evidence) (different : x ≠ y) (indist : same f x y) :
    ∀ z, f z = f (reverseSign z) := by
  intro z
  by_contra e
  obtain ⟨w,h⟩ := separate z e x y different
  exact h (indist w)

/-- A single extra command is not a sufficient uniform length.
The question here is equality to one given old name. -/
theorem one_may_not_suffice :
    ∃ z x y : Evidence, x ≠ y ∧ reverseSign z ≠ z ∧
      ∀ i : Option (Fin 4), (fire i x = z ↔ fire i y = z) := by
  decide +kernel

end Test

/-! ## One opposite verdict fixes the form and the oriented volume

Deny the outer thesis without also changing the proof used against
it. This pure reversal has square one, unlike an evaluation of the
nested question. The latter has square equal to central opposition.
-/
namespace Point

def outside (x : Evidence) : Evidence := (!x.1,x.2)
def gamma (r : Fin 4) (x : Evidence) := if r = 0 then outside x else command r x

theorem old_word (x : Evidence) :
    outside x = command 1 (command 2 (command 3 (command 0 x))) := by
  revert x
  decide +kernel

theorem times (r : Fin 4) (x : Evidence) :
    gamma r (gamma r x) = if r = 0 then x else reverseSign x := by
  revert r x
  decide +kernel

theorem crosses (r t : Fin 4) (ne : r ≠ t) (x : Evidence) :
    gamma r (gamma t x) = reverseSign (gamma t (gamma r x)) := by
  revert r t ne x
  decide +kernel

theorem outside_all (r : Fin 4) (x : Evidence) :
    command 0 (gamma r x) = reverseSign (gamma r (command 0 x)) := by
  revert r x
  decide +kernel

def polarity (f : Evidence → ℤ) (x : Evidence) := f x - f (reverseSign x)

theorem opposite (f : Evidence → ℤ) (x : Evidence) :
    polarity f (reverseSign x) = -polarity f x := by
  simp [polarity,reverse_twice]

def form (r t : Fin 4) : ℤ := if r = t then (if r = 0 then 1 else -1) else 0

/-- The cross terms cancel before using a sum or trace over the starts. -/
theorem metric (f : Evidence → ℤ) (x : Evidence) (r t : Fin 4) :
    polarity f (gamma r (gamma t x)) + polarity f (gamma t (gamma r x))
    = 2 * form r t * polarity f x := by
  by_cases e : r = t
  · subst t
    rw [times]
    by_cases e : r = 0
    · simp [form,e,two_mul]
    · simp [form,e,opposite]; ring
  rw [crosses _ _ e, opposite]
  simp [form,e]

/-- The final operation is determined on *all* names by closing
the four distinct positive roles in their old order. -/
theorem close (x : Evidence) :
    command 0 (gamma 0 (gamma 1 (gamma 2 (gamma 3 x)))) = x := by
  revert x
  decide +kernel

theorem unique_close (u : Evidence → Evidence)
    (h : ∀ x, u (gamma 0 (gamma 1 (gamma 2 (gamma 3 x)))) = x) :
    u = command 0 := by
  funext x
  have inv : ∀ y, gamma 0 (gamma 1 (gamma 2 (gamma 3 (command 0 y)))) = y :=
    by decide +kernel
  simpa only [inv] using h (command 0 x)

def role : Fin 8 → Fin 4 := ![0,0,3,3,1,1,2,2]

def issue (a : Fin 8) (x : Evidence) : Evidence :=
  if a.val % 2 = 0 then gamma (role a) x else reverseSign (gamma (role a) x)

def allRoles (a c d b : Fin 8) : Bool :=
  (role a != role c) && (role a != role d) && (role a != role b) &&
  (role c != role d) && (role c != role b) && (role d != role b)

def word (a c d b : Fin 8) (x : Evidence) : Evidence :=
  command 0 (issue a (issue c (issue d (issue b x))))

theorem old_contrast (a c d b : Fin 8) :
    if allRoles a c d b then
      (response a c d b = 1 ∧ ∀ x, word a c d b x = x) ∨
      (response a c d b = -1 ∧ ∀ x, word a c d b x = reverseSign x)
    else response a c d b = 0 := by
  revert a c d b
  decide +kernel

def read (f : Evidence → ℤ) (x : Evidence) (a c d b : Fin 8) :=
  if allRoles a c d b then polarity f (word a c d b x) else 0

theorem first_order (f : Evidence → ℤ) (x : Evidence) (a c d b : Fin 8) :
    read f x a c d b = response a c d b * polarity f x := by
  have h := old_contrast a c d b
  unfold read
  split
  · rw [if_pos ‹_›] at h
    rcases h with ⟨e,k⟩|⟨e,k⟩ <;> simp [e,k,opposite]
  · rw [if_neg ‹_›] at h
    simp [h]

end Point

/-! ## The question with a free fourth argument and its settled answer -/
namespace Third
open Point

def pending (a c d : Fin 8) (x : Evidence) : Evidence :=
  reverseSign (command 0 (issue c (issue a (issue d x))))

def oldAnswer (y : Fin 8) (x : Evidence) : Evidence := (x.1,Q8.mul y x.2)

def row (x : Evidence) (m : Bool) : Fin 8 := withVerdict (m && x.1) x.2

def realName (g : Fin 8) := role g == 0

def otherRow (x : Evidence) : Evidence := (x.1,withVerdict x.1 x.2)

/-- Of the two possible conversions, one is the old mark at the accepted
row. The other is exchange of the two rows followed by opposition. -/
def conversion (r : Bool) (x : Evidence) :=
  if r then outside x else reverseSign (otherRow x)

theorem change_is_old (x : Evidence) :
    conversion false x = reverseSign (gamma 0 (command 0 x)) ∧
    conversion true x = gamma 0 x := by
  revert x
  decide +kernel

theorem old_name (a c d : Fin 8) :
    let y := extend a c d
    let z := extend a d c
    if y = z then ∀ x, pending a c d x = pending a d c x
    else (z = Q8.mul 1 y ∧ (∀ x, pending a c d x = issue (Q8.inv y) x) ∧
          (∀ x, pending a d c x = reverseSign (pending a c d x))) := by
  revert a c d
  decide +kernel

theorem opened (y g : Fin 8) :
    row (issue (Q8.inv y) (true,g)) false = Q8.mul y g ∧
    row (issue (Q8.inv y) (true,g)) true = Q8.mul (Q8.inv y) g := by
  revert y g
  decide +kernel

theorem settled (y g : Fin 8) :
    row (issue (Q8.inv y) (false,g)) false = Q8.mul (Q8.inv y) g ∧
    row (issue (Q8.inv y) (false,g)) true = Q8.mul 1 (Q8.mul y g) := by
  revert y g
  decide +kernel

theorem old_action (y : Fin 8) (x : Evidence) (m : Bool) :
    row (oldAnswer y x) m = Q8.mul y (row x m) := by
  revert y x m
  decide +kernel

theorem convert (y : Fin 8) (x : Evidence) :
    conversion (realName y) (issue (Q8.inv y) x) = oldAnswer y x := by
  revert y x
  decide +kernel

theorem bijective (y : Fin 8) : Function.Bijective (issue (Q8.inv y)) := by
  revert y
  simp only [Function.Bijective,Function.Injective,Function.Surjective]
  decide +kernel

theorem unique (y : Fin 8) (v : Evidence → Evidence)
    (same : ∀ x, v (issue (Q8.inv y) x) = oldAnswer y x) :
    v = conversion (realName y) := by
  funext u
  obtain ⟨x,rfl⟩ := (bijective y).2 u
  exact (same x).trans (convert y x).symm

theorem used (a c d : Fin 8) (diff : extend a c d ≠ extend a d c)
    (x : Evidence) (m : Bool) :
    row (conversion (realName (extend a c d)) (pending a c d x)) m =
      Q8.mul (extend a c d) (row x m) := by
  have h := old_name a c d
  dsimp only at h
  rw [if_neg diff] at h
  rw [h.2.1 x,convert,old_action]


/-- The sign of the judgement is not needed to choose the conversion.
Even the absolute name of the fourth supplied question suffices in
every term affecting the tally. -/
theorem missing (a c d : Fin 8) (diff : extend a c d ≠ extend a d c) :
    realName (extend a c d) = (!(realName a) && !(realName c) && !(realName d)) := by
  revert a c d diff
  decide +kernel

def scored (g b : Fin 8) : ℤ :=
  (if b = g then 1 else 0) - (if Q8.mul 1 b = g then 1 else 0)

def after (b : Fin 8) (x y : Evidence) (m : Bool) :=
  scored (row (conversion (realName b) y) m) (Q8.mul b (row x m))

theorem receiver (g b : Fin 8) (x : Evidence) (m : Bool) :
    after b x (issue (Q8.inv g) x) m = scored g b := by
  revert g b x m
  decide +kernel

theorem same_count (a c d b : Fin 8) (x : Evidence) (m : Bool) :
    (if extend a c d = extend a d c then 0 else after b x (pending a c d x) m) =
    response a c d b := by
  unfold response
  by_cases eq : extend a c d = extend a d c
  · simp only [eq, if_true]
  have h := old_name a c d
  dsimp only at h
  rw [if_neg eq] at h
  simp only [if_neg eq,h.2.1,receiver,scored]

theorem first_minus_second (a c d b : Fin 8) (x : Evidence) (m : Bool) :
    after b x (pending a c d x) m - after b x (pending a d c x) m =
      2 * response a c d b := by
  have h := old_name a c d
  dsimp only at h
  by_cases eq : extend a c d = extend a d c
  · rw [if_pos eq] at h
    rw [h x,sub_self]
    simp only [response,eq,if_true,mul_zero]
  rw [if_neg eq] at h
  have rev : ∀ g b : Fin 8, scored (Q8.mul 1 g) b = -scored g b := by decide +kernel
  have v := same_count a c d b x m
  have w := same_count a d c b x m
  rw [if_neg eq] at v
  rw [if_neg (Ne.symm eq)] at w
  rw [v,w]
  change (if extend a c d = extend a d c then 0 else scored (extend a c d) b) -
     (if extend a d c = extend a c d then 0 else scored (extend a d c) b) =
       2 * (if extend a c d = extend a d c then 0 else scored (extend a c d) b)
  rw [if_neg eq,if_neg (Ne.symm eq),h.1,rev]
  ring

/-- Only the occurrence of the unit among the three absolute names
decides how to convert, even if other records are retained. -/
theorem different (x : Evidence) : conversion true x ≠ conversion false x := by
  revert x
  decide +kernel

theorem decides {H : Type} (side : Fin 8 → H) (read : H → Evidence → Evidence)
    (use : ∀ y x, read (side y) (issue (Q8.inv y) x) = oldAnswer y x)
    (y z : Fin 8) (same : side y = side z) : realName y = realName z := by
  have eq := (unique y _ (use y)).symm.trans
    ((congrArg read same).trans (unique z _ (use z)))
  have atOne := congrFun eq (false,0)
  cases hy : realName y <;> cases hz : realName z <;>
    simp only [hy, hz] at atOne <;> first | rfl | exact (different _ atOne).elim |
      exact (different _ atOne.symm).elim

end Third

/-! ## Opening the two orders inside the old sign

A genuine use of one concluded binary answer and a use of two different
questions have different consequences under reversal. Neither the test
of the two answers nor the form of the internal history is prescribed. -/
namespace Occurrence

variable {X Y : Type*}

/-- The antisymmetric part of *any* test of a single binary answer at
two successive positions is a difference of a function at the ends. -/
def height (r : Bool → Bool → ℤ) (b : Bool) := if b then r true false - r false true else 0

theorem at_two (r : Bool → Bool → ℤ) (a b : Bool) :
    r a b - r b a = height r a - height r b := by
  cases a <;> cases b <;> simp [height]

theorem one_conclusion [Fintype X] (s : Equiv.Perm X) (p : X → Bool)
    (r : Bool → Bool → ℤ) :
    ∑ x, r (p x) (p (s x)) = ∑ x, r (p x) (p (s.symm x)) := by
  have rev := Equiv.sum_comp s (fun x => r (p x) (p (s.symm x)))
  simp only [Equiv.symm_apply_apply] at rev
  rw [← rev, ← sub_eq_zero, ← Finset.sum_sub_distrib]
  simp_rw [at_two, Finset.sum_sub_distrib, Equiv.sum_comp s (fun x => height r (p x)),
    sub_self]

/-- The two presentations of one proposed order share their starts.
The rule is allowed to be any function at all, including a test
performed by a different path. -/
structure Separates (s : Equiv.Perm X) (p q : X → Y) (test : Y → Y → Prop) : Prop where
  forward : ∀ x, test (p x) (q (s x))
  backward : ∀ x, ¬ test (p x) (q (s.symm x))

variable {s : Equiv.Perm X} {p q : X → Y} {test : Y → Y → Prop}

theorem Separates.other (h : Separates s p q test) :
    Separates s q p (fun y x => ¬ test x y) where
  forward x := by simpa using h.backward (s x)
  backward x := by simpa using h.forward (s.symm x)

/-- If the order is distinguished independently of the start, the
entry and exit must both remember the opposite cases. -/
theorem Separates.two (h : Separates s p q test) (x : X) :
    p (s (s x)) ≠ p x ∧ q (s (s x)) ≠ q x := by
  constructor
  · intro bad
    have b := h.backward (s (s x))
    rw [bad, Equiv.symm_apply_apply] at b
    exact b (h.forward x)
  · intro bad
    have b := h.forward (s x)
    rw [bad] at b
    have n := h.backward (s x)
    rw [Equiv.symm_apply_apply] at n
    exact n b

/-- A common representation, prior to selecting the two questions,
needs four different cases on each orbit of length four. -/
theorem Separates.near {a : X → Y} (h : Separates s a a test) (x : X) : a x ≠ a (s x) := by
  intro bad
  have f := h.forward x
  have b := h.backward (s x)
  rw [Equiv.symm_apply_apply, ← bad] at b
  rw [← bad] at f
  exact b f

def starts (s : Equiv.Perm X) (p : X → Y) (x : X) : Fin 4 → Y :=
  ![p x, p (s x), p (s (s x)), p (s (s (s x)))]

theorem distinct {a b c d : Y} (ab : a ≠ b) (bc : b ≠ c) (cd : c ≠ d)
    (da : d ≠ a) (ac : c ≠ a) (bd : d ≠ b) :
    Function.Injective (![a,b,c,d] : Fin 4 → Y) := by
  intro i j
  fin_cases i <;> fin_cases j <;>
    simp [ab,bc,cd,da,ac,bd,Ne.symm ab,Ne.symm bc,Ne.symm cd,Ne.symm da,Ne.symm ac,Ne.symm bd]

theorem Separates.four {a : X → Y} (h : Separates s a a test) (x : X)
    (turn : s (s (s (s x))) = x) :
    Function.Injective (starts s a x) := by
  exact distinct (h.near x) (h.near (s x)) (h.near (s (s x)))
    (by simpa only [turn] using h.near (s (s (s x)))) (h.two x).1 (h.two (s x)).1

variable {u v : X → Bool} {r : Bool → Bool → Prop}

theorem Separates.neg (h : Separates s u v r) (x : X) :
    u (s (s x)) = !u x ∧ v (s (s x)) = !v x := by
  obtain ⟨a,b⟩ := h.two x
  constructor
  · simpa using Bool.eq_not_of_ne a
  · simpa using Bool.eq_not_of_ne b

theorem Separates.only (h : Separates s u v r) (x : X) (b : Bool) :
    r (u x) b ↔ b = v (s x) := by
  have hn := (h.neg (s.symm x)).2
  simp only [Equiv.apply_symm_apply] at hn
  by_cases e : b = v (s x)
  · exact iff_of_true (e.symm ▸ h.forward x) e
  rw [hn] at e
  have f : b = v (s.symm x) := by simpa using e
  rw [hn]
  exact iff_of_false (f.symm ▸ h.backward x) e

theorem Separates.absolute (h : Separates s u v r) (x : X) (a : Bool) :
    ∃ y, u y = a ∧ v (s y) = (a ^^ (u x ^^ v (s x))) := by
  by_cases e : a = u x
  · refine ⟨x,e.symm,?_⟩
    rw [e]
    simp
  · have t : a = !u x := Bool.eq_not_of_ne e
    have eq := (h.neg x).1
    have eqq := (h.neg (s x)).2
    refine ⟨s (s x),eq.trans t.symm,?_⟩
    rw [t,eqq]
    cases u x <;> cases v (s x) <;> rfl

/-- The second question is forced up to one renaming of its answers.
There cannot be a separate choice at every occupied start. -/
theorem Separates.classify (h : Separates s u v r) (x : X) :
    ∃ e : Bool, (∀ a b, r a b ↔ b = (a ^^ e)) ∧
      (∀ z, v (s z) = (u z ^^ e)) ∧ (∀ z, u (s z) = !(v z ^^ e)) := by
  let e := u x ^^ v (s x)
  have rule : ∀ a b, r a b ↔ b = (a ^^ e) := by
    intro a b
    obtain ⟨y,uy,vy⟩ := h.absolute x a
    simpa only [uy,vy,e] using h.only y b
  have next : ∀ z, v (s z) = (u z ^^ e) := fun z => (rule _ _).mp (h.forward z)
  refine ⟨e,rule,next,?_⟩
  intro z
  have hyp := (next (s z)).symm.trans (h.neg z).2
  exact (show ∀ a b e : Bool, (a ^^ e) = !b → a = !(b ^^ e) by decide) _ _ _ hyp

def step (a : Bool × Bool) : Bool × Bool := (!a.2,a.1)

theorem separated_iff (x : X) : Separates s u v r ↔
    ∃ e : Bool, (∀ a b, r a b ↔ b = (a ^^ e)) ∧
      ∀ z, (u (s z),v (s z) ^^ e) = step (u z,v z ^^ e) := by
  constructor
  · intro h
    obtain ⟨e,rule,eq,rev⟩ := h.classify x
    exact ⟨e,rule,fun z => by simp [eq,rev,step]⟩
  · rintro ⟨e,rule,next⟩
    have a := fun z => congrArg Prod.fst (next z)
    have b := fun z => congrArg Prod.snd (next z)
    simp only [step] at a b
    constructor
    · intro z
      rw [rule, ← b z]
      simp
    · intro z
      have hz := a (s.symm z)
      rw [Equiv.apply_symm_apply] at hz
      rw [rule,hz]
      cases v (s.symm z) <;> cases e <;> decide

theorem cycle (a : Bool × Bool) :
    Function.Injective (![a,step a,step (step a),step (step (step a))] :
      Fin 4 → Bool × Bool) := by
  apply distinct <;> revert a <;> decide

/-- Both yes/no questions are independent on a single orbit. -/
theorem Separates.independent (h : Separates s u v r) (x : X) :
    ∃ e : Bool, Function.Bijective (starts s (fun z => (u z,v z ^^ e)) x) := by
  obtain ⟨e,_,next⟩ := (separated_iff x).mp h
  refine ⟨e, (Fintype.bijective_iff_injective_and_card _).mpr ⟨?_, by simp⟩⟩
  unfold starts
  simp only [next]
  exact cycle _

/-- The actual internal words of §7.7b. Read a product acting from
right to left. The central reversal belongs to the previous answer. -/
def oldCommand (i : Fin 4) : Equiv.Perm Evidence where
  toFun := command i
  invFun := fun x => reverseSign (command i x)
  left_inv := by intro x; dsimp only; rw [square, reverse_twice]
  right_inv := by intro x; rw [central, square, reverse_twice]

def middle (i j : Fin 4) : Equiv.Perm Evidence :=
  (oldCommand j).trans (oldCommand i).symm

theorem interchanged (i j : Fin 4) (x : Evidence) :
    (middle i j).symm x = command j ((oldCommand i).symm x) := (central j (command i x)).symm

theorem forward_word (i j : Fin 4) (x : Evidence) :
    command i (middle i j x) = command j x :=
  (oldCommand i).apply_symm_apply (command j x)

theorem backward_word (i j : Fin 4) (d : i ≠ j) (x : Evidence) :
    command i ((middle i j).symm x) = reverseSign (command j x) := by
  change command i (reverseSign (command j (command i x))) = _
  rw [central, switch i j d, reverse_twice, square, central]

theorem middle_twice (i j : Fin 4) (d : i ≠ j) (x : Evidence) :
    middle i j (middle i j x) = reverseSign x := by
  apply (oldCommand i).injective
  change command i _ = command i _
  rw [forward_word,central]
  change command j (reverseSign (command i (command j x))) = _
  rw [central, switch j i d.symm, reverse_twice, square, central]

theorem four_steps (i j : Fin 4) (d : i ≠ j) (x : Evidence) :
    middle i j (middle i j (middle i j (middle i j x))) = x := by
  rw [middle_twice i j d, middle_twice i j d, reverse_twice]

/-- The two readings themselves already exist inside the old proof.
The first checks the sign at the start of the whole word, the second
checks the sign at the end. No second orientation is supplied. -/
theorem available (i j : Fin 4) (d : i ≠ j) (t : Evidence → Bool)
    (proper : ∀ x, t (reverseSign x) = !t x) :
    Separates (middle i j) (t ∘ command j) (t ∘ command i) Eq := by
  constructor
  · intro x
    simp only [Function.comp_apply, forward_word]
  · intro x
    simp only [Function.comp_apply, backward_word i j d, proper]
    cases t (command j x) <;> decide

/-- The conclusion on each of the 16 old starts, with both of the
outer factors in their original positions. -/
theorem old_start (i j : Fin 4) (d : i ≠ j) (x : Evidence) :
    let y := (oldCommand j).symm x
    command i (middle i j y) = x ∧
    command i ((middle i j).symm y) = reverseSign x := by
  dsimp only
  have e : command j ((oldCommand j).symm x) = x := (oldCommand j).apply_symm_apply _
  rw [forward_word, backward_word i j d, e]
  exact ⟨rfl,rfl⟩

def same_test (s : Equiv.Perm X) (a : X → Y) (f : Y → Y → ℤ)
    (first last : ℤ) : Prop :=
  (∀ x, f (a x) (a (s x)) = first) ∧ (∀ x, f (a x) (a (s.symm x)) = last)

/-- The distinction must hold on the same starts for the same two
orders. Any representation of *both* ends by the same evidence must
therefore retain every one of the four cases. -/
theorem needs_four (s : Equiv.Perm X) (a : X → Y) (f : Y → Y → ℤ)
    {first last : ℤ} (records : same_test s a f first last) (diff : first ≠ last)
    (x : X) (turn : s (s (s (s x))) = x) : Function.Injective (starts s a x) := by
  have h : Separates s a a (fun u v => f u v = first) := by
    exact ⟨records.1,fun y eq => diff (eq.symm.trans (records.2 y))⟩
  exact h.four x turn

theorem one_value [Fintype X] [Nonempty X] (s : Equiv.Perm X)
    (a : X → Bool) (f : Bool → Bool → ℤ)
    {first last : ℤ} (records : same_test s a f first last) : first = last := by
  have h := one_conclusion s a f
  simp_rw [records.1, records.2] at h
  simpa using h

/-- The one bit deciding whether the signed order matched the old
reference, obtained without supplying an orientation. -/
def oldBit (x : Evidence) : Bool := x.2.val % 2 == 1

theorem oldBit_opposite (x : Evidence) : oldBit (reverseSign x) = !oldBit x := by
  revert x
  decide +kernel

/-- Supplying all other data once per orbit does not affect this
conclusion. A different way to use the *same* answer in either
position is included in the arbitrary final table. -/
theorem one_old (i j : Fin 4) (p : Evidence → Bool)
    (f : Bool → Bool → ℤ) {a b : ℤ} (ok : same_test (middle i j) p f a b) : a = b :=
  one_value _ _ _ ok

end Occurrence

end D0.Foundation.DirectedObjections
