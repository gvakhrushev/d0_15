import FiveNeeded
import PricesOnly

/-!
Two questions with fixed budgets. A later ledger still contains
their answers for every earlier cut. The condition on an alternative
uses only the old yes answers. No knowledge of a future request.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum

/-- Observable via a finite search or the old constructive plan. -/
def Can (q : Tape) (b : ℕ) : Prop :=
  ∃ l : List Move, device.executable q l ∧ q.depth+5 ≤ (finish q l).depth ∧
    device.totalPrice q l ≤ (b:ℝ)

theorem asks {q : Tape} (paid : solventAt q) (b : ℕ) :
    Can q b ↔ later q 5 ≤ b := by
  constructor
  · rintro ⟨l,ok,go,amount⟩
    exact_mod_cast ((lower (l:=l) paid ok go).trans amount)
  · intro enough
    obtain ⟨v,start,walk⟩ := path q 5
    obtain ⟨ok,arrive⟩ := live paid start walk
    exact ⟨_,ok,arrive.count.ge,(attained paid start walk).le.trans (by exact_mod_cast enough)⟩

/-- At any solvent cut the two fixed questions completely determine
the five-step threshold. Neither a new reserve nor a new clock. -/
theorem two_questions {q r : Tape} (live : solventAt q) (other : solventAt r) :
    ((Can q 31 → Can r 31) ∧ (Can q 32 → Can r 32)) ↔ later r 5 ≤ later q 5 := by
  simp only [asks live,asks other]
  have a := range q live
  have b := range r other
  omega

/-- Zero external time index is supplied to the device. This is a
restriction of a terminal ledger to an earlier, retained entry. -/
def cut (r : Tape) (j : ℕ) : Tape := ⟨j,r.balance,r.point⟩

theorem recalled (q : Tape) (w : List Move) (n : ℕ) :
    target (cut (finish q w) q.depth) n = target q n := by
  unfold target required
  exact Finset.sup_congr rfl fun i hi => by
    obtain ⟨b,z⟩ := old q w (show i ≤ q.depth from
      Nat.le_of_lt_succ (Finset.mem_range.mp hi))
    change (finish q w).balance i + price ((finish q w).zone i) (q.depth-i+n) = _
    rw [b,z]

theorem preserved {q : Tape} (ok : solventAt q) (w : List Move) :
    solventAt (cut (finish q w) q.depth) ∧
    ∀ b, Can (cut (finish q w) q.depth) b ↔ Can q b := by
  have a : solventAt (cut (finish q w) q.depth) := by
    intro t ht
    change (finish q w).balance t + price ((finish q w).zone t) (q.depth-t) ≤
      (finish q w).balance q.depth
    rw [(old q w ht).1,(old q w ht).2,(old q w le_rfl).1]
    exact ok t ht
  refine ⟨a,fun b => ?_⟩
  have now : (cut (finish q w) q.depth).now = q.now := (old q w le_rfl).1
  have cost := settle (cut (finish q w) q.depth) 5
  rw [recalled,← settle q,now] at cost
  rw [asks a,asks ok,Nat.add_left_cancel cost]

/-- A commitment to the reported zone and the two announced queries. -/
structure Entry where
  loc : Zone
  fast : Prop
  normal : Prop

def entry (q : Tape) : Entry := ⟨q.zone q.depth,Can q 31,Can q 32⟩

def record (r : Tape) (i : ℕ) := entry (cut r i)

def honors (a b : Entry) : Prop :=
  a.loc = b.loc ∧ (a.fast → b.fast) ∧ (a.normal → b.normal)

theorem recovered {q : Tape} (paid : solventAt q) (w : List Move) :
    record (finish q w) q.depth = entry q := by
  have a := (preserved paid w).2
  have e : (cut (finish q w) q.depth).zone (cut (finish q w) q.depth).depth =
      q.zone q.depth := (old q w le_rfl).2
  simp only [record,entry,e,a]

/-- Monotone comparison of the two accumulated work ledgers.
Only the initial states coincide. The subsequent ticks can differ. -/
def ahead (q r : Tape) : Prop := q.now ≤ r.now ∧ ∀ n, target q n ≤ target r n

theorem advances {q r : Tape} {m l : Move} (past : ahead q r)
    (first : permitted q m) (second : permitted r l) (cap : m.2 ≤ 7)
    (rights : honors (entry (post q m)) (entry (post r l))) :
    ahead (post q m) (post r l) := by
  have same : m.1.1 = l.1.1 := by
    have eq := rights.1
    simpa [entry,post,Tape.zone] using eq
  have follow := (two_questions (post_solvent first) (post_solvent second)).mp rights.2
  have a := six (q:=q) cap
  have b : later r 6 ≤ l.2 + later (post r l) 5 := by
    rw [recursion]
    exact le_max_left _ _
  have c := past.2 6
  rw [← settle,← settle] at c
  have le : q.now + m.2 ≤ r.now + l.2 := by omega
  refine ⟨by rw [post_now,post_now]; exact le,fun n => ?_⟩
  rw [update,update,same]
  exact max_le_max (past.2 _) (Nat.add_le_add_right le _)

/-- Both answers are needed on this same initial state, even if all
the shorter requests are available in the comparison of 7 against 6. -/
theorem cannot_drop :
    (Can (atOne 7) 31 ∧ ¬ Can (atOne 6) 31 ∧ Can (atOne 7) 32 ∧ Can (atOne 6) 32) ∧
    (Can (atOne 6) 32 ∧ ¬ Can (atOne 5) 32 ∧ ¬ Can (atOne 6) 31 ∧ ¬ Can (atOne 5) 31) := by
  have a : solventAt (atOne 7) := post_solvent (q:=begin) (m:=(x,7)) paths.1.1
  have b : solventAt (atOne 6) := post_solvent (q:=begin) (m:=(x,6)) paths.2.1.1
  have c : solventAt (atOne 5) := post_solvent (q:=begin) (m:=(x,5)) paths.2.2.1
  have p := six (q:=begin) (m:=(x,5)) (by decide)
  rw [tests.2.2.1] at p
  have f : later (atOne 5) 5 = 33 :=
    Nat.add_left_cancel (show 5+later (atOne 5) 5 = 5+33 from p)
  simp only [asks a,asks b,asks c,first_difference.1,first_difference.2,f]
  decide

#print axioms D0.Origin.MeterLaw.asks
#print axioms D0.Origin.MeterLaw.two_questions
#print axioms D0.Origin.MeterLaw.recalled
#print axioms D0.Origin.MeterLaw.preserved
#print axioms D0.Origin.MeterLaw.recovered
#print axioms D0.Origin.MeterLaw.advances
#print axioms D0.Origin.MeterLaw.cannot_drop
end D0.Origin.MeterLaw
