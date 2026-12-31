import EveryCut

/-!
The zone need not be an extra datum in the task. Three named first
destinations and three budgets for the same five-step request suffice
to determine every required positive continuation answer.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open Zone

def name : Zone → Vertex
  | a => x
  | b => y
  | c => z

theorem loc (u : Zone) : (name u).1 = u := by cases u <;> rfl

/-- A question about executable old actions, without any price formula. -/
def request5 (q : Tape) (u : Zone) (b : ℕ) :=
  ∃ fee : ℕ, ∃ tail : List Move,
    let w := (name u,fee) :: tail
    device.executable q w ∧ q.depth+5 ≤ (finish q w).depth ∧ device.totalPrice q w ≤ b

theorem way {q : Tape} (paid : solventAt q) (u : Zone) (b : ℕ) :
    request5 q u b ↔ q.zone q.depth ≠ u ∧ later q 5 ≤ b := by
  constructor
  · rintro ⟨fee,l,go,done,amount⟩
    refine ⟨?_,(asks paid b).mp ⟨_,go,done,amount⟩⟩
    have h : permitted q (name u,fee) := go.1
    rw [← loc u]; exact h.1
  · rintro ⟨diff,budget⟩
    let v := walk (q.point q.depth) (name u)
    have start : q.point q.depth = v 0 := rfl
    have edge : (q.point q.depth).1 ≠ (name u).1 := by rw [loc]; exact diff
    have path : request v 5 := fun i _ => walks edge i
    obtain ⟨go,done⟩ := live paid start path
    have cost := attained paid start path
    refine ⟨(offer q v 0).2,[offer q v 1,offer q v 2,offer q v 3,offer q v 4],
      go,done.count.ge,cost.le.trans ?_⟩
    exact_mod_cast budget

def grants (q r : Tape) :=
  ∀ u, ∀ b ∈ ({31,32,33} : Finset ℕ), request5 q u b → request5 r u b

theorem criterion {q r : Tape} (paid : solventAt q) (ready : solventAt r) :
    grants q r ↔ q.zone q.depth = r.zone r.depth ∧ later r 5 ≤ later q 5 := by
  constructor
  · intro keep
    have fits := range q paid
    have present : later q 5 ∈ ({31,32,33} : Finset ℕ) := by simp; omega
    have need (u) (diff : q.zone q.depth ≠ u) :=
      (way ready u _).mp (keep u _ present ((way paid _ _).mpr ⟨diff,le_rfl⟩))
    constructor
    · by_contra changed
      exact (need _ changed).1 rfl
    · obtain ⟨u,diff⟩ : ∃ u, q.zone q.depth ≠ u := by
        cases h : q.zone q.depth with
        | a => exact ⟨b,by intro e; cases e⟩
        | b => exact ⟨a,by intro e; cases e⟩
        | c => exact ⟨a,by intro e; cases e⟩
      exact (need u diff).2
  · rintro ⟨same,le⟩ u b _ yes
    obtain ⟨edge,amount⟩ := (way paid u b).mp yes
    exact (way ready u b).mpr ⟨same ▸ edge,le.trans amount⟩

theorem independent {q r : Tape} (paid : solventAt q) (ready : solventAt r) :
    grants q r ↔ honors (entry q) (entry r) := by
  rw [criterion paid ready,← two_questions paid ready]
  rfl

/-- Each earlier prefix is a legal state of the original meter.
The initial state need not be priced by this assertion. -/
theorem legal_cut {q : Tape} {w : List Move} (go : device.executable q w)
    {j : ℕ} (pos : q.depth < j) (last : j ≤ (finish q w).depth) :
    solventAt (cut (finish q w) j) := by
  induction w generalizing q with
  | nil => rw [begin_here] at last; omega
  | cons m w ih =>
    rcases (show (post q m).depth ≤ j from pos).eq_or_lt with eq|lt
    · rw [D0.Meter.forward,← eq]
      exact (preserved (post_solvent (q:=q) (m:=m) go.1) w).1
    · exact ih go.2 lt last

/-- A physical test for any purported reduction, including rivals of
greater depth or with completely different intermediate names. -/
theorem question {q : Tape} {w v : List Move}
    (go : device.executable q w) (alt : device.executable q v) (cap : bounded w)
    (endAt : (finish q w).depth ≤ (finish q v).depth)
    (less : device.totalPrice q v < device.totalPrice q w) :
    ∃ j, q.depth < j ∧ j ≤ (finish q w).depth ∧ ∃ u,
      ∃ b ∈ ({31,32,33} : Finset ℕ),
        request5 (cut (finish q w) j) u b ∧ ¬ request5 (cut (finish q v) j) u b := by
  by_contra! none
  have yes : keeps q.depth (finish q w).depth (finish q w) (finish q v) := by
    intro j hj last
    exact (independent (legal_cut go hj last) (legal_cut alt hj (last.trans endAt))).mp
      (none j hj last)
  have a := compare q q w v rfl ⟨le_rfl,fun _ => le_rfl⟩ go alt cap endAt yes
  have b : ((finish q w).now:ℝ) ≤ (finish q v).now := by exact_mod_cast a
  rw [D0.Meter.ledger,D0.Meter.ledger] at b
  exact less.not_ge (le_of_add_le_add_left b)

#print axioms D0.Origin.MeterLaw.loc
#print axioms D0.Origin.MeterLaw.way
#print axioms D0.Origin.MeterLaw.criterion
#print axioms D0.Origin.MeterLaw.independent
#print axioms D0.Origin.MeterLaw.legal_cut
#print axioms D0.Origin.MeterLaw.question
end D0.Origin.MeterLaw
