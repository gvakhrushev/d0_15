import TwoTicks

/-!
One actual ending for a menu (possibly infinite) of follow-up services.
A rival may stop later, use another path, and answer with any actions.
An extra advance, when necessary, is forced by one finite question.
-/
noncomputable section
namespace D0.Meter
open D0.ScenePrice D0.Foundation.EndogenousActionQuantum
open Classical

abbrev Menu := ℕ → ℕ → Prop

def deficit (q : Tape) (n j b : ℕ) :=
  later q (n+j) - (later q n + b)

def due (q : Tape) (n : ℕ) (R : Menu) (k : ℕ) : Prop :=
  ∃ j b, R j b ∧ deficit q n j b = k

def extra (q : Tape) (n : ℕ) (R : Menu) : ℕ :=
  if due q n R 2 then 2 else if due q n R 1 then 1 else 0

def possible (u : Zone) (R : Menu) : Prop := ∀ j b, R j b → price u j ≤ b

/-- Only one of the promised continuations is requested in a given trial. -/
def service (q : Tape) (n : ℕ) (R : Menu) (r : Tape) : Prop :=
  q.depth+n ≤ r.depth ∧ ∀ j b, R j b →
    ∃ l : List Move, device.executable r l ∧ q.depth+n+j ≤ (finish r l).depth ∧
      device.totalPrice r l ≤ (b:ℝ)

variable {q : Tape} {n i : ℕ} {R : Menu} {v : ℕ → Vertex} {u : Zone}

theorem extent (q : Tape) (n : ℕ) (R : Menu) :
    extra q n R ≤ 2 ∧ (0 < extra q n R → due q n R (extra q n R)) := by
  unfold extra
  split
  · exact ⟨by decide,fun _ => by assumption⟩
  · split
    · exact ⟨by decide,fun _ => by assumption⟩
    · simp

theorem pays (q : Tape) (n : ℕ) (valid : possible u R)
    {j b : ℕ} (ask : R j b) : later q (n+j) ≤ later q n + extra q n R + b := by
  have two := every_restart q u n j
  have h := valid j b ask
  have high (k : ℕ) : later q (n+j) - (later q n + b) = k → due q n R k :=
    fun e => ⟨j,b,ask,e⟩
  unfold extra
  split
  · omega
  · next no =>
    have e := mt (high 2) no
    split
    · omega
    · next no' =>
      have := mt (high 1) no'
      omega

theorem rival {w : List Move} (paid : solventAt q) (ok : device.executable q w)
    (ready : service q n R (finish q w)) :
    ((later q n + extra q n R : ℕ) : ℝ) ≤ device.totalPrice q w := by
  by_cases h : extra q n R = 0
  · rw [h,add_zero]
    exact lower (l := w) paid ok ready.1
  obtain ⟨j,b,ask,need⟩ := (extent q n R).2 (by omega)
  obtain ⟨l,can,done,small⟩ := ready.2 j b ask
  have tail : q.depth+(n+j) ≤ (finish q (w++l)).depth := by
    rw [show finish q (w++l) = finish (finish q w) l from device.run_append q w l,← add_assoc]
    exact done
  have combined := lower (l := w++l) paid
    ((device.executable_append q w l).mpr ⟨ok,can⟩) tail
  rw [show device.totalPrice q (w++l) = device.totalPrice q w + device.totalPrice (finish q w) l
      from device.totalPrice_append q w l] at combined
  change ((later q (n+j)) : ℝ) ≤ device.totalPrice q w +
    device.totalPrice (finish q w) l at combined
  unfold deficit at need
  have e : later q (n+j) = later q n + extra q n R + b := by omega
  rw [e,Nat.cast_add] at combined
  linarith

def promised (q : Tape) (v : ℕ → Vertex) (i : ℕ) (R : Menu) :=
  reserved q v i (extra q (i+1) R)

/-- From the chosen stop, every named legal next path works on the
same original plan, including orders not known at the first stop. -/
theorem requested (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : request v (i+1)) (valid : possible (v (i+1)).1 R)
    {j b : ℕ} (ask : R j b) (w : ℕ → Vertex) (start : w 0 = v (i+1))
    (next : request w j) :
    let r := finish q (promised q v i R)
    device.executable r (plan r w j) ∧ (finish r (plan r w j)).depth = q.depth+(i+1)+j ∧
      (∀ t ≤ j, (finish r (plan r w j)).point (r.depth+t) = w t) ∧
      device.totalPrice r (plan r w j) ≤ (b:ℝ) := by
  let r := finish q (promised q v i R)
  obtain ⟨ok,time,seen,_,h⟩ := reserve paid root path (extra q (i+1) R)
  have enough : solventAt r := solvent _ paid ok
  have origin : r.point r.depth = w 0 := by
    rw [show r.depth = _ from time,start]
    exact seen _ le_rfl
  obtain ⟨go,run⟩ := live enough origin next
  refine ⟨go, run.count.trans (congrArg (· + j) time),
          fun t ht => (run.added t ht).2, ?_⟩
  rw [attained enough origin next]
  have a := pays q (i+1) valid ask
  have c := valid _ _ ask
  have z := h j
  have raw : later (finish q (reserved q v i (extra q (i+1) R))) j ≤ b := by omega
  exact_mod_cast raw

def appointment (paid : solventAt q) (root : q.point q.depth = v 0)
    (path : ∀ t, (v t).1 ≠ (v (t+1)).1) (i : ℕ)
    (valid : possible (v (i+1)).1 R) : ProspectiveExecution device where
  initial := q
  goal := service q (i+1) R
  chosen := promised q v i R
  chosen_executable := (reserve paid root (i:=i) (fun t _ => path t) _).1
  chosen_goal := by
    refine ⟨(reserve paid root (i:=i) (fun t _ => path t) (extra q (i+1) R)).2.1.ge,?_⟩
    intro j b ask
    let w := fun t => v (i+1+t)
    have h : request w j := fun t _ => path (i+1+t)
    obtain ⟨ok,time,_,work⟩ := requested paid root (fun t _ => path t) valid ask w rfl h
    exact ⟨_,ok,time.ge,work⟩
  optimal := by
    intro l ok test
    have h := (reserve paid root (i:=i) (fun t _ => path t) (extra q (i+1) R)).2.2.2.1
    exact h.le.trans (rival (w:=l) paid ok test)

#print axioms extent
#print axioms pays
#print axioms rival
#print axioms requested
#print axioms appointment
end D0.Meter
