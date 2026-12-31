import PricesOnly

/-!
On the unchanged device, lower certificates for all old windows do
not force the use of a saving. A constant bill of eight and the
cheaper bill of seven can leave every future option available at
every cut. The submitted lists are ordinary, legal, named moves.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Stationary
open D0.Foundation.EndogenousActionQuantum

variable {p r k : ℝ}

def ready (q : Tape) := ∀ n, later q n = price (q.zone q.depth) n

theorem initial (v : Vertex) : ready (fresh v) := by
  intro n
  have h := settle (fresh v) n
  simpa [target,required,fresh,Tape.zone,Tape.now] using h

theorem upper (h : Scale p r k) (s t : Zone) (n : ℕ) :
    price s (1+n) ≤ 7 + price t n := by
  have all : k*n ≤ (price t n:ℝ) + 16/11 := by
    by_cases zero : n = 0
    · rw [zero,Nat.cast_zero,mul_zero]; positivity
    exact (Work.margin h t (Nat.pos_of_ne_zero zero)).le
  have a := (strict_gap h s (1+n) (by omega)).1
  rw [Nat.cast_add,Nat.cast_one] at a
  have small : (price s (1+n):ℝ) < 8 + (price t n:ℝ) := by
    linarith [(D0.Far.bounds h).2]
  have nat : price s (1+n) < 8 + price t n := by exact_mod_cast small
  omega

theorem again (h : Scale p r k) {q : Tape} (start : ready q)
    {v : Vertex} (edge : q.zone q.depth ≠ v.1) {m : ℕ} (paid : 7 ≤ m) :
    permitted q (v,m) ∧ ready (post q (v,m)) := by
  have lo : price (q.zone q.depth) 1 ≤ 7 := by
    have a := (strict_gap h (q.zone q.depth) 1 (by decide)).1
    rw [Nat.cast_one,mul_one] at a
    exact_mod_cast (show (price (q.zone q.depth) 1:ℝ) ≤ 7 by linarith [(D0.Far.bounds h).2])
  constructor
  · rw [next_test,← settle,start]
    exact ⟨edge,Nat.add_le_add_left (lo.trans paid) _⟩
  · intro n
    have eq := recursion q (v,m) n
    have high := upper h (q.zone q.depth) v.1 n
    rw [start,max_eq_right (high.trans (Nat.add_le_add_right paid _))] at eq
    have dest : (post q (v,m)).zone (post q (v,m)).depth = v.1 := by simp [post,Tape.zone]
    rw [dest]
    exact Nat.add_left_cancel eq

def neighbours : Zone → List Vertex → Prop
  | _,[] => True
  | z,v::w => z ≠ v.1 ∧ neighbours v.1 w

def atPrice (m : ℕ) (w : List Vertex) : List Move := w.map (fun v => (v,m))

theorem travel (h : Scale p r k) (q : Tape) (start : ready q)
    (w : List Vertex) (path : neighbours (q.zone q.depth) w) {m : ℕ} (paid : 7 ≤ m) :
    device.executable q (atPrice m w) ∧
    device.totalPrice q (atPrice m w) = (m:ℝ)*w.length ∧
    ready (finish q (atPrice m w)) := by
  induction w generalizing q with
  | nil => exact ⟨trivial,by simp [atPrice,ProspectiveDynamics.totalPrice],start⟩
  | cons v w ih =>
    obtain ⟨go,next⟩ := again h start path.1 paid
    have dest : (post q (v,m)).zone (post q (v,m)).depth = v.1 := by simp [post,Tape.zone]
    obtain ⟨rest,cost,full⟩ := ih _ next (by rw [dest]; exact path.2)
    refine ⟨⟨go,rest⟩,?_,full⟩
    change (m:ℝ) + device.totalPrice (post q (v,m)) (atPrice m w) = _
    rw [cost,List.length_cons,Nat.cast_succ]
    ring

theorem savings (h : Scale p r k) {q r : Tape} {K : ℕ} (match0 : Match q r K)
    (a : ready q) (b : ready r) (w : List Vertex) (path : neighbours (q.zone q.depth) w) :
    Match (finish q (atPrice 8 w)) (finish r (atPrice 7 w)) (K+w.length) := by
  induction w generalizing q r K with
  | nil => exact match0
  | cons v w ih =>
    have dep := match0.depth
    have record := match0.record
    have zone : q.zone q.depth = r.zone r.depth := by rw [Tape.zone,Tape.zone,dep,record]
    have l := (again h a path.1 (show 7 ≤ 8 by decide)).2
    have m := (again h b (v:=v) (by rw [← zone]; exact path.1) (show 7 ≤ 7 by decide)).2
    have pay : (post q (v,8)).now = (post r (v,7)).now + (K+1) := by
      simp only [post_now,match0.paid]; omega
    have single : Match (post q (v,8)) (post r (v,7)) (K+1) := by
      refine ⟨by simp [post,dep],fun i => by simp only [post,dep,record],pay,fun n => ?_⟩
      rw [← settle,← settle,l,m,pay]
      have u (s : Tape) (i : ℕ) : (post s (v,i)).zone (post s (v,i)).depth = v.1 :=
        by simp [post,Tape.zone]
      rw [u,u]
      omega
    have later := ih single l m (by simpa [post,Tape.zone] using path.2)
    rw [List.length_cons,show K+w.length.succ=K+1+w.length by omega]
    exact later

theorem twin (h : Scale p r k) (v : Vertex) (w : List Vertex) (link : neighbours v.1 w) :
    let q := fresh v
    device.executable q (atPrice 8 w) ∧ device.executable q (atPrice 7 w) ∧
    device.totalPrice q (atPrice 8 w) = device.totalPrice q (atPrice 7 w) + w.length ∧
    ∀ l : List Move, let left := finish q (atPrice 8 w)
                     let right := finish q (atPrice 7 w)
                     (device.executable left l ↔ device.executable right l) ∧
                     device.totalPrice left l = device.totalPrice right l ∧
                     Match (finish left l) (finish right l) w.length := by
  have same : Match (fresh v) (fresh v) 0 := ⟨rfl,fun _ => rfl,rfl,fun _ => rfl⟩
  have kept := savings h same (initial v) (initial v) w link
  rw [zero_add] at kept
  have high := travel h (fresh v) (initial v) w link (show 7 ≤ 8 by decide)
  have low := travel h (fresh v) (initial v) w link (show 7 ≤ 7 by decide)
  refine ⟨high.1,low.1,?_,all_lists kept⟩
  rw [high.2.1,low.2.1]
  push_cast
  ring

/-- Even one old, fully affordable five-step right after a move
implies at least seven ticks paid on that move. -/
theorem costs_seven {q : Tape} {m : Move} (full : later (post q m) 5 ≤ 31) : 7 ≤ m.2 := by
  have a := recursion q m 5
  have b := floor q 6
  rw [(prices _).2.2] at b
  rw [show 1+5=6 by rfl] at a
  omega

theorem all_five {q : Tape} {m : Move} (go : permitted q m) (pre : ready q) (h : Scale p r k) :
    ready (post q m) ↔ later (post q m) 5 ≤ 31 := by
  constructor
  · intro full
    rw [full,(prices _).2.1]
  · intro cheap
    exact (again h pre go.1 (costs_seven cheap)).2

#print axioms D0.Origin.MeterLaw.initial
#print axioms D0.Origin.MeterLaw.upper
#print axioms D0.Origin.MeterLaw.again
#print axioms D0.Origin.MeterLaw.travel
#print axioms D0.Origin.MeterLaw.savings
#print axioms D0.Origin.MeterLaw.twin
#print axioms D0.Origin.MeterLaw.costs_seven
#print axioms D0.Origin.MeterLaw.all_five
end D0.Origin.MeterLaw
