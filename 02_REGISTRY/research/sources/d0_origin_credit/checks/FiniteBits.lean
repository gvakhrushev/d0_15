import FiniteReplay

/-!
How much of a five-step offer must be protected? Two common binary
answers cannot do the job, even if they may depend on the cut number.
This lower bound concerns preservation of positive answers, not equality
of arbitrary encodings of an entire tape.
-/
noncomputable section
namespace D0.Origin.FiniteReplay
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Origin.MeterLaw
open Zone

abbrev Offer := Zone × ℕ
abbrev Bits := Bool × Bool
def lost (x y : Bits) := (x.1 = true ∧ y.1 = false) ∨ (x.2 = true ∧ y.2 = false)

instance (x y : Bits) : Decidable (lost x y) := by unfold lost; infer_instance

def see (q : Tape) (i : ℕ) : Offer := (q.zone i, later (cut q i) 5)
def stamp (t : Trace) (i : ℕ) : Offer := (t.zone i,t.offer i)
def trace (z : List Zone) (s b : List ℕ) : Trace :=
  ⟨fun i => z[i]?.getD .a,fun i => s[i]?.getD 0,fun i => b[i]?.getD 0⟩

/-- Even the restricted comparison starts on a fresh physical tape,
uses actual alternative executions and their original work, and only
requires the test to detect a strictly cheaper route of equal length. -/
def sufficient (f : ℕ → Offer → Bits) :=
  ∀ (u : Zone) (w v : List Move), let q := fresh (name u)
    device.executable q w → device.executable q v → bounded w → bounded v →
    (finish q w).depth = (finish q v).depth → (finish q w).depth ≤ 14 →
    device.totalPrice q v < device.totalPrice q w →
    ∃ j, 0 < j ∧ j ≤ (finish q w).depth ∧
      lost (f j (see (finish q w) j)) (f j (see (finish q v) j))

def witnessPair (n : ℕ) (t r : Trace) (x y : Offer) :=
  0 < n ∧ n ≤ 14 ∧ valid t n ∧ valid r n ∧ t.zone 0 = r.zone 0 ∧ r.spent n < t.spent n ∧
  stamp t 1 = x ∧ stamp r 1 = y ∧
  ∀ i : Fin n, 0 < i.val → stamp t (i.val+1) = stamp r (i.val+1)

local instance : DecidableEq Zone := by
  intro i j
  cases i <;> cases j <;> exact (by first | exact isTrue rfl | exact isFalse (by intro h; cases h))

instance (n : ℕ) (t r : Trace) (x y : Offer) : Decidable (witnessPair n t r x y) := by
  unfold witnessPair; infer_instance

theorem demand {f : ℕ → Offer → Bits} (works : sufficient f)
    {n : ℕ} {t r : Trace} {x y : Offer} (examplePair : witnessPair n t r x y) :
    lost (f 1 x) (f 1 y) := by
  obtain ⟨_,h,ok,alt,start,price,first,other,rest⟩ := examplePair
  obtain ⟨w,go,fees,left⟩ := realize h ok
  obtain ⟨v,can,cost,right⟩ := realize h alt
  have same : origin r = origin t := by unfold origin; rw [start]
  rw [same] at can right
  have lt : (finish (origin t) v).now < (finish (origin t) w).now := by
    unfold Tape.now
    rw [right.1,left.1,(right.2 n le_rfl).1,(left.2 n le_rfl).1]
    exact price
  have cmp : ((finish (origin t) v).now : ℝ) < (finish (origin t) w).now := by exact_mod_cast lt
  rw [D0.Meter.ledger,D0.Meter.ledger] at cmp
  obtain ⟨j,lo,hi,bad⟩ := works (t.zone 0) w v go can fees cost
    (left.1.trans right.1.symm) (left.1.trans_le h) (lt_of_add_lt_add_left cmp)
  have hi' : j ≤ n := hi.trans left.1.le
  have a : see (finish (origin t) w) j = stamp t j :=
    Prod.ext (readout h ok left lo hi').1 (readout h ok left lo hi').2
  have b : see (finish (origin t) v) j = stamp r j :=
    Prod.ext (readout h alt right lo hi').1 (readout h alt right lo hi').2
  change lost (f j (see (finish (origin t) w) j)) (f j (see (finish (origin t) v) j)) at bad
  rw [a,b] at bad
  by_cases one : j = 1
  · rwa [one,first,other] at bad
  have eq := rest ⟨j-1,by omega⟩ (by change 0 < j-1; omega)
  change stamp t (j-1+1) = stamp r (j-1+1) at eq
  rw [Nat.sub_add_cancel lo] at eq
  rw [eq] at bad
  rcases bad with ⟨yes,no⟩ | ⟨yes,no⟩ <;> cases (yes.symm.trans no)

theorem masks : ∀ u v w s t : Bits, ¬ (lost s t ∧ lost u s ∧ lost v s ∧ lost w s ∧
    lost u v ∧ lost u w ∧ lost v w) := by decide +kernel

/- Only the first offers differ. The last pair detects an old bill
fourteen moves later, although the intervening offers all agree. -/
set_option maxHeartbeats 1200000 in
theorem two_impossible (f : ℕ → Offer → Bits) : ¬ sufficient f := by
  intro h
  apply masks (f 1 (a,31)) (f 1 (b,31)) (f 1 (c,31)) (f 1 (a,32)) (f 1 (a,33))
  refine ⟨demand h (n:=1) (t:=trace [c,a] [0,6] [31,32])
      (r:=trace [c,a] [0,5] [31,33]) (by decide +kernel),
    demand h (n:=1) (t:=trace [c,a] [0,7] [31,31])
      (r:=trace [c,a] [0,6] [31,32]) (by decide +kernel),
    demand h (n:=1) (t:=trace [c,b] [0,7] [31,31])
      (r:=trace [c,a] [0,6] [31,32]) (by decide +kernel),
    demand h (n:=1) (t:=trace [b,c] [0,7] [31,31])
      (r:=trace [b,a] [0,6] [31,32]) (by decide +kernel),
    demand h (n:=4) (t:=trace [c,a,c,a,c] [0,7,13,19,26] [31,31,32,32,32])
      (r:=trace [c,b,c,a,c] [0,7,13,19,25] [31,31,32,32,32]) (by decide +kernel),
    demand h (n:=4) (t:=trace [b,a,b,a,b] [0,7,13,19,26] [31,31,32,32,32])
      (r:=trace [b,c,b,a,b] [0,7,13,19,25] [31,31,32,32,32]) (by decide +kernel),
    demand h (n:=14)
      (t:=trace [a,b,a,b,a,b,c,b,a,b,a,b,a,b,a]
        [0,7,13,19,26,32,39,45,51,58,64,71,77,83,90]
        [31,31,32,32,31,32,31,32,32,31,32,31,32,32,32])
      (r:=trace [a,c,a,b,a,b,c,b,a,b,a,b,a,b,a]
        [0,7,13,19,26,32,39,45,51,58,64,71,77,83,89]
        [31,31,32,32,31,32,31,32,32,31,32,31,32,32,32])
      (by decide +kernel)⟩

#print axioms D0.Origin.FiniteReplay.demand
#print axioms D0.Origin.FiniteReplay.masks
#print axioms D0.Origin.FiniteReplay.two_impossible
end D0.Origin.FiniteReplay
