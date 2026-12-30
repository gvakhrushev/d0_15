import Promise
import Exchange

/-! A single, executable choice of a preparation and a path.
The menu is announced before the first move. -/
noncomputable section
namespace D0.Meter
open D0.ScenePrice D0.Exchange
open Zone

def fresh (x : Vertex) : Tape := ⟨0, fun _ => 0, fun _ => x⟩

theorem begins (x : Vertex) : solventAt (fresh x) := by
  intro t ht
  have : t = 0 := Nat.eq_zero_of_le_zero ht
  simp [fresh,this]

theorem initial_price (x : Vertex) (n : ℕ) : later (fresh x) n = price x.1 n := by
  simp [later,bill,required,fresh,Tape.zone]

def single (len cap : ℕ) : Menu := fun j b => j = len ∧ b = cap

theorem amount (q : Tape) (n j b : ℕ) (u : Zone) (valid : price u j ≤ b) :
    later q n + extra q n (single j b) = max (later q n) (later q (n+j) - b) := by
  have low := pays q n (R:=single j b) (u:=u)
    (by rintro _ _ ⟨rfl,rfl⟩; exact valid) (j:=j) (b:=b) ⟨rfl,rfl⟩
  by_cases empty : extra q n (single j b) = 0
  · omega
  obtain ⟨_,_,⟨rfl,rfl⟩,eq⟩ := (extent q n (single j b)).2 (by omega)
  unfold deficit at eq
  omega

def x : Vertex := ⟨a,⟨0,by decide⟩⟩
def y : Vertex := ⟨b,⟨0,by decide⟩⟩
def z : Vertex := ⟨c,⟨0,by decide⟩⟩

def walk (s t : Vertex) (i : ℕ) : Vertex := if i%2=0 then s else t

theorem walks {s t : Vertex} (h : s.1 ≠ t.1) (i : ℕ) :
    (walk s t i).1 ≠ (walk s t (i+1)).1 := by
  by_cases first : i%2=0
  · simpa [walk,first,show (i+1)%2 ≠ 0 by omega] using h
  · simpa [walk,first,show (i+1)%2 = 0 by omega] using h.symm

def readySix := appointment (begins x) (v:=walk x y) rfl
  (walks (by intro e; cases e)) 4 (R:=single 1 6)
  (by rintro _ _ ⟨rfl,rfl⟩; exact first.2.1.le)

theorem five_six : later (fresh x) 5 = 31 ∧ later (fresh x) (5+1) = 38 := by
  rw [initial_price,initial_price]
  change price a 5 = 31 ∧ price a (5+1) = 38
  rw [next_price (by decide) step_five,fifth]
  decide

theorem five_demo :
    let q := fresh x
    let initial := plan q (walk x y) 5
    let ready := promised q (walk x y) 4 (single 1 6)
    device.executable q initial ∧ device.totalPrice q initial = 31 ∧
    ¬ service q 5 (single 1 6) (finish q initial) ∧
    device.executable q ready ∧ device.totalPrice q ready = 32 ∧
    service q 5 (single 1 6) (finish q ready) ∧
    (∀ t ≤ 5, (finish q initial).point t = (finish q ready).point t) ∧
    later (finish q initial) 1 = 7 ∧ later (finish q ready) 1 = 6 := by
  have path : request (walk x y) 5 := fun t _ => walks (by intro e; cases e) t
  obtain ⟨ok,h⟩ := live (begins x) (v:=walk x y) rfl path
  have bill0 := attained (begins x) (v:=walk x y) rfl path
  change _ = (later (fresh x) 5:ℝ) at bill0
  have need := amount (fresh x) 5 1 6 b first.2.1.le
  have cash : later (fresh x) 5 + extra (fresh x) 5 (single 1 6) = 32 := by
    rw [need,five_six.1,five_six.2]
    decide
  obtain ⟨liveR,_,same,cost,more⟩ :=
    reserve (begins x) (v:=walk x y) rfl (i:=4) path (extra (fresh x) 5 (single 1 6))
  have laterI := h.receipt 1
  change later (fresh x) 5 + later _ 1 = later (fresh x) (5+1) at laterI
  have laterR := more 1
  change later (fresh x) 5 + extra (fresh x) 5 (single 1 6) + later _ 1 =
    max (later (fresh x) (5+1)) (later (fresh x) 5 + extra (fresh x) 5 (single 1 6) + price b 1)
    at laterR
  rw [five_six.1] at bill0
  rw [five_six.1,five_six.2] at laterI
  rw [cash,five_six.2,first.2.1] at laterR
  dsimp only
  refine ⟨ok,by exact_mod_cast bill0, ?_, liveR,?_,readySix.chosen_goal,?_,?_,?_⟩
  · intro early
    have bad := rival (begins x) ok early
    rw [cash,bill0] at bad
    norm_num at bad
  · change _ = ((later (fresh x) 5 + extra (fresh x) 5 (single 1 6) : ℕ):ℝ) at cost
    rw [cash] at cost
    exact_mod_cast cost
  · intro t ht
    have seen := (h.added t ht).2.trans (same t ht).symm
    simpa only [show (fresh x).depth=0 by rfl,zero_add] using seen
  · change 31 + _ = 31+7 at laterI
    exact Nat.add_left_cancel laterI
  · change 32 + _ = 32+6 at laterR
    exact Nat.add_left_cancel laterR

theorem tight :
    extra (fresh z) 1 (single 5 31) = 2 := by
  have hi : price c (1+5) ≤ 38 := minimal (by norm_num [entries,D0.Fourteen.counts])
  have lo : 38 ≤ price c (1+5) := by
    by_contra! small
    have h := (fits c (1+5)).trans (Nat.fib_mono (show price c (1+5)+3 ≤ 40 by omega))
    norm_num [entries,D0.Fourteen.counts] at h
  have need := amount (fresh z) 1 5 31 a fifth.le
  rw [initial_price,initial_price] at need
  change price c 1 + _ = max (price c 1) (price c (1+5) - 31) at need
  rw [first.2.2] at need
  omega

def fullTwo := appointment (begins z) (v:=walk z x) rfl
  (walks (by intro e; cases e)) 0 (R:=single 5 31)
  (by rintro _ _ ⟨rfl,rfl⟩; exact fifth.le)

#print axioms initial_price
#print axioms amount
#print axioms readySix
#print axioms five_demo
#print axioms tight
#print axioms fullTwo
end D0.Meter
