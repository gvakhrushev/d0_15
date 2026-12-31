import Shortage

/-!
A different continuation at *one* earlier cut is tested at its real
cost. Repeating the work segment after that very same prefix supplies
an upper price for every ordered request in the prescribed window.
-/
noncomputable section
namespace D0.Spot
open D0.ScenePrice D0.Stationary D0.JointTest
open D0.Foundation.EndogenousActionQuantum

/-- Measure the paid tree for one test. Its true job can have many
different executions. Only the cited observation is used. -/
def Receipt (pop : ℕ) (total : ℝ) : Prop :=
  ∃ T : Ticket (Fin pop), T.covers (fun x y => x = y) ∧ (T.work : ℝ) ≤ total + 2

theorem excludes {pop price : ℕ} {a : ℝ}
    (lack : Nat.fib (price+2) < pop) (r : Receipt pop a) : (price : ℝ) ≤ a := by
  obtain ⟨T,cover,pay⟩ := r
  have lower := T.lower late_equality cover
  rw [Fintype.card_fin] at lower
  have rare : price+2 ≤ T.work := by
    by_contra! fail
    exact lack.not_ge (lower.trans (Nat.fib_mono (by omega)))
  have b : (price : ℝ)+2 ≤ T.work := by exact_mod_cast rare
  linarith

/-- A complete k-prefix, a stop with one N-replacement, and a
separate continuation from the same prefix. No statement about
optimality or a bound on the isolated d-prefix is required. -/
theorem revisit {pop fee base warm ceiling budget : ℕ} {prior quote actual : ℝ}
    (floor : Nat.fib (fee+2) < pop)
    (gap : base+warm ≤ fee)
    (small : quote ≤ (base : ℝ))
    (packed : Receipt pop (prior+quote))
    (timed : prior+actual ≤ (ceiling : ℝ))
    (alignment : ceiling ≤ warm+budget) :
    (warm : ℝ) ≤ prior ∧ actual ≤ (budget : ℝ) := by
  have h := excludes floor packed
  have a : (base : ℝ)+warm ≤ fee := by exact_mod_cast gap
  have b : (ceiling : ℝ) ≤ (warm : ℝ)+budget := by exact_mod_cast alignment
  constructor <;> linarith

/-- Six steps from any zone cost at least 38. Thus one actual previous
step + a 31-unit alternative of length five excludes a next step above
six as soon as every actual pair has price at most thirteen. -/
theorem one_before (s : Zone) {prior quote actual : ℝ}
    (small : quote ≤ 31) (packed : Receipt (entries 6 s) (prior+quote))
    (timed : prior+actual ≤ 13) :
    7 ≤ prior ∧ actual ≤ 6 := by
  have f : Nat.fib (38+2) < entries 6 s := by
    cases s <;> norm_num [entries,D0.Fourteen.counts]
  have n := excludes f packed
  norm_num at n
  constructor <;> linarith

theorem twenty {prior quote actual : ℝ} {m : ℕ}
    (small : quote ≤ 127)
    (packed : Receipt (entries 25 .a) (prior+quote))
    (timed : prior+actual ≤ 33+(m:ℝ)) :
    33 ≤ prior ∧ actual ≤ m := by
  have f : Nat.fib (160+2) < entries 25 .a := by
    have x0 : entries 0 .a = 1 := rfl
    have x1 : entries 1 .a = 24 := rfl
    have x2 : entries 2 .a = 502 := rfl
    have calcstep {i a b : ℕ} (v : entries i .a = a) (w : entries (i+1) .a = b) :
        entries (i+3) .a = 359*b+2574*a := by rw [step_three,w,v]
    have x3 := calcstep x0 x1
    norm_num at x3
    have x4 := calcstep x1 x2
    norm_num at x4
    have x5 := calcstep x2 x3
    norm_num at x5
    have x6 := calcstep x3 x4
    norm_num at x6
    have x7 := calcstep x4 x5
    norm_num at x7
    have x8 := calcstep x5 x6
    norm_num at x8
    have x9 := calcstep x6 x7
    norm_num at x9
    have x10 := calcstep x7 x8
    norm_num at x10
    have x11 := calcstep x8 x9
    norm_num at x11
    have x12 := calcstep x9 x10
    norm_num at x12
    have x13 := calcstep x10 x11
    norm_num at x13
    have x14 := calcstep x11 x12
    norm_num at x14
    have x15 := calcstep x12 x13
    norm_num at x15
    have x16 := calcstep x13 x14
    norm_num at x16
    have x17 := calcstep x14 x15
    norm_num at x17
    have x18 := calcstep x15 x16
    norm_num at x18
    have x19 := calcstep x16 x17
    norm_num at x19
    have x20 := calcstep x17 x18
    norm_num at x20
    have x21 := calcstep x18 x19
    norm_num at x21
    have x22 := calcstep x19 x20
    norm_num at x22
    have x23 := calcstep x20 x21
    norm_num at x23
    have x25 := calcstep x22 x23
    norm_num at x25
    rw [x25]
    norm_num
  have n := excludes f packed
  norm_num at n
  constructor <;> linarith

/- If the warm-start experiment is measured at two adjacent prices,
one comparison suffices. The actual goal is never replaced by equality of
complete terminal states. -/
variable {D : ProspectiveDynamics} {s : D.State} {goal finish : D.State → Prop}

def Audited (D : ProspectiveDynamics) (s : D.State) (goal : D.State → Prop)
    (pop : ℕ) : Prop :=
  ∀ w, D.executable s w → goal (D.run s w) → Receipt pop (D.totalPrice s w)

theorem alternative {p n q m t a b : ℕ}
    (first : Nat.fib (a+2)<p)
    (next : Nat.fib (b+2)<q)
    (tight : a < m → n ≤ m+t ∧ m+t ≤ b)
    (stop : Audited D s goal p) (long : Audited D s finish q)
    (u v : List D.Action)
    (at_m : D.totalPrice s u ≤ (m : ℝ))
    (at_n : D.totalPrice s (u++v) ≤ (n : ℝ))
    (w : List D.Action) (live : D.executable s w) (done : goal (D.run s w))
    (cheaper : D.totalPrice s w < D.totalPrice s u) :
    ∀ r, D.executable (D.run s w) r → finish (D.run (D.run s w) r) →
      D.totalPrice (D.run s u) v < D.totalPrice (D.run s w) r := by
  have low := excludes first (stop w live done)
  have gap : a < m := by exact_mod_cast (show (a:ℝ) < (m:ℝ) by linarith)
  have pair := tight gap
  have limit : (n:ℝ) ≤ b := by exact_mod_cast pair.1.trans pair.2
  intro r ok ends
  have full := (D.executable_append s w r).mpr ⟨live,ok⟩
  have goal' : finish (D.run s (w++r)) := by rw [D.run_append]; exact ends
  have large := excludes next (long _ full goal')
  rw [D.totalPrice_append] at at_n large
  linarith

/-- Same original short request, if one independently established
continuation is available from every reachable successful endpoint.
The clock and intermediate steps of rivals remain unconstrained. -/
def original {p n q m t a b : ℕ}
    (first : Nat.fib (a+2)<p)
    (next : Nat.fib (b+2)<q)
    (tight : a < m → n ≤ m+t ∧ m+t ≤ b)
    (stop : Audited D s goal p) (long : Audited D s finish q)
    (u v : List D.Action) (live : D.executable s u) (done : goal (D.run s u))
    (at_m : D.totalPrice s u ≤ (m : ℝ))
    (at_n : D.totalPrice s (u++v) ≤ (n : ℝ))
    (retained : a < m → ∀ w, D.executable s w → goal (D.run s w) →
      ∃ r, D.executable (D.run s w) r ∧ finish (D.run (D.run s w) r) ∧
        D.totalPrice (D.run s w) r ≤ D.totalPrice (D.run s u) v) :
    ProspectiveExecution D where
  initial := s
  goal := goal
  chosen := u
  chosen_executable := live
  chosen_goal := done
  optimal := by
    intro w go ok
    by_contra! lower
    have low := excludes first (stop w go ok)
    have miss : a < m := by exact_mod_cast (show (a:ℝ) < m by linarith)
    obtain ⟨r,hr,e,cap⟩ := retained miss w go ok
    exact (alternative first next tight stop long u v at_m at_n w go ok lower r hr e).not_ge cap

#print axioms excludes
#print axioms revisit
#print axioms one_before
#print axioms twenty
#print axioms alternative
#print axioms original
end D0.Spot
