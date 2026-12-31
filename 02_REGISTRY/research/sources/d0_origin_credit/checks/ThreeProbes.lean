import OlderBill

/-!
Three pre-registered physical questions per cut, with no compulsory
test of the zone itself and no retrospective choice of the budgets.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open Zone

inductive Query
  | viaB
  | viaC
  | any
  deriving DecidableEq

/-- Exactly the old five-step trials on the meter, without modifying
its grammar, query set, retained past or startup allowance. -/
def ask (q : Tape) : Query → Prop
  | .viaB => request5 q b 31
  | .viaC => request5 q c 31
  | .any => Can q 32

def reply (q : Entry) : Query → Prop
  | .viaB => q.loc ≠ b ∧ q.fast
  | .viaC => q.loc ≠ c ∧ q.fast
  | .any => q.normal

def protects (q r : Entry) := ∀ h, reply q h → reply r h

theorem check {q : Tape} (ok : solventAt q) (h : Query) : ask q h ↔ reply (entry q) h := by
  cases h <;> simp only [ask,reply,entry,way ok,asks ok]

theorem offered (q : Entry) (fast : q.fast) : reply q .viaB ∨ reply q .viaC := by
  by_cases loc : q.loc = b
  · exact .inr ⟨(by rw [loc]; intro e; cases e),fast⟩
  · exact .inl ⟨loc,fast⟩

theorem cap {q r : Tape} (ok : solventAt q) (live : solventAt r)
    (keep : protects (entry q) (entry r)) : later r 5 ≤ later q 5 := by
  apply (two_questions ok live).mp
  refine ⟨fun fast => ?_,keep .any⟩
  rcases offered (entry q) fast with first|second
  · exact (keep .viaB first).2
  · exact (keep .viaC second).2

theorem constraint {q r : Tape} (ok : solventAt q) (keep : protects (entry q) (entry r))
    (low : later q 5 ≤ 31) (n : ℕ) :
    price (q.zone q.depth) n ≤ price (r.zone r.depth) n := by
  have yes := (asks ok 31).mpr low
  have noB (ne : q.zone q.depth ≠ b) : r.zone r.depth ≠ b := (keep .viaB ⟨ne,yes⟩).1
  have noC (ne : q.zone q.depth ≠ c) : r.zone r.depth ≠ c := (keep .viaC ⟨ne,yes⟩).1
  cases loc : r.zone r.depth with
  | a => exact minimal ((widest _ _).trans (fits a n))
  | b => rw [show q.zone q.depth = b from by_contra fun diff => noB diff loc]
  | c => rw [show q.zone q.depth = c from by_contra fun diff => noC diff loc]

/-- Only the still relevant deadlines need be carried through the proof. -/
def pending (q r : Tape) :=
  q.now ≤ r.now ∧ ∀ n : ℕ, target q (5+n) ≤ target r (5+n)

theorem proceed (q r : Tape) (m l : Move) (past : pending q r)
    (first : permitted q m) (second : permitted r l) (upper : m.2 ≤ 7)
    (keep : protects (entry (post q m)) (entry (post r l))) :
    pending (post q m) (post r l) := by
  have lo := cap (post_solvent first) (post_solvent second) keep
  have e := six (q:=q) upper
  have f : later r 6 ≤ l.2 + later (post r l) 5 := by
    rw [recursion]; exact le_max_left _ _
  have g : target q 6 ≤ target r 6 := past.2 1
  rw [← settle,← settle] at g
  have before : q.now+m.2 ≤ r.now+l.2 := by omega
  refine ⟨by rw [post_now,post_now]; exact before, fun n => ?_⟩
  rw [update,update]
  have previous : target q (1+(5+n)) ≤ target r (1+(5+n)) := by
    rw [show 1+(5+n)=5+(1+n) by omega]
    exact past.2 _
  refine max_le (previous.trans (le_max_left _ _)) ?_
  by_cases defer : 32 ≤ later (post q m) 5
  · rw [← post_now]
    exact (earlier defer m.1.1 n).trans (previous.trans (le_max_left _ _))
  have price := constraint (post_solvent first) keep (by omega) (5+n)
  simp only [Tape.zone,post,if_neg (Nat.not_succ_le_self _)] at price
  exact le_max_of_le_right (Nat.add_le_add before price)

theorem change {q : Tape} {w v : List Move}
    (go : device.executable q w) (alt : device.executable q v) (fee : bounded w)
    (endAt : (finish q w).depth ≤ (finish q v).depth)
    (less : device.totalPrice q v < device.totalPrice q w) :
    ∃ j, q.depth < j ∧ j ≤ (finish q w).depth ∧ ∃ h : Query,
        ask (cut (finish q w) j) h ∧ ¬ ask (cut (finish q v) j) h := by
  by_contra! none
  have each (j : ℕ) (hi : q.depth < j) (last : j ≤ (finish q w).depth) :
      protects (record (finish q w) j) (record (finish q v) j) := by
    intro h yes
    exact (check (legal_cut alt hi (last.trans endAt)) h).mp
      (none j hi last h ((check (legal_cut go hi last) h).mpr yes))
  have a := comparing protects pending (fun _ _ e => e.1) proceed q q w v rfl
    ⟨le_rfl,fun _ => le_rfl⟩ go alt fee endAt each
  have b : ((finish q w).now:ℝ) ≤ (finish q v).now := by exact_mod_cast a
  rw [D0.Meter.ledger,D0.Meter.ledger] at b
  exact less.not_ge (le_of_add_le_add_left b)

#print axioms D0.Origin.MeterLaw.check
#print axioms D0.Origin.MeterLaw.offered
#print axioms D0.Origin.MeterLaw.cap
#print axioms D0.Origin.MeterLaw.constraint
#print axioms D0.Origin.MeterLaw.proceed
#print axioms D0.Origin.MeterLaw.change
end D0.Origin.MeterLaw
