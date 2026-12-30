import D0.Foundation.ProspectiveExecution

/-!
Separate proposed application. No assumption on prospective optimality.
Price = actual new supply, with no second charge for a carried unit.
The bound for all competitors uses only local solvency.
-/

noncomputable section
namespace D0.CarryTest
open D0.Foundation.EndogenousActionQuantum

/-- If a raw payment lands in [0,1] for either of two paired bills,
it identifies the bill. The comparison does not define a selector. -/
theorem two_bills {x a b : ℤ} (ha : 0 ≤ x - 2*a ∧ x - 2*a ≤ 1)
    (hb : 0 ≤ x - 2*b ∧ x - 2*b ≤ 1) : a = b := by
  omega

theorem block_count {N H tail bad extra n V : ℤ}
    (U : ℤ) (hn : 0 ≤ n)
    (cover : N ≤ H + tail + bad + n * (U + V))
    (fund : U ≤ extra + 1 + 15*V) :
    N ≤ H + tail + bad + n * (extra + 1) + (16*n) * V := by
  calc
    _ ≤ _ := cover
    _ ≤ H + tail + bad + n * (extra + 1 + 15*V + V) := by gcongr
    _ = _ := by ring

/-- Local meter on an arbitrary set of states and actions. An operation
can serve several requests or none. Losses are allowed. -/
structure Meter (D : ProspectiveDynamics) where
  done : D.State → ℕ
  held : D.State → ℝ
  due : ℕ → ℝ
  increasing : Monotone due
  solvent : ∀ s, 0 ≤ held s
  local_pay : ∀ s a, D.allowed s a →
    due (done (D.step s a)) + held (D.step s a) ≤
    due (done s) + held s + D.price s a

theorem Meter.control {D : ProspectiveDynamics} (m : Meter D)
    (s : D.State) (l : List D.Action) (e : D.executable s l) :
    m.due (m.done (D.run s l)) + m.held (D.run s l) ≤
    m.due (m.done s) + m.held s + D.totalPrice s l := by
  induction l generalizing s with
  | nil => simp [ProspectiveDynamics.run, ProspectiveDynamics.totalPrice]
  | cons a l ih =>
    have h := m.local_pay s a e.1
    have k := ih (D.step s a) e.2
    simp only [ProspectiveDynamics.run, ProspectiveDynamics.totalPrice]
    linarith

/-- At a measured lossless, exhausted cut, a cheaper execution cannot
complete n services. Competitors can end with any nonnegative balance. -/
def Meter.atCut {D : ProspectiveDynamics} (m : Meter D)
    (s : D.State) (l : List D.Action) (n : ℕ)
    (ok : D.executable s l) (hit : m.done (D.run s l) = n)
    (empty : m.held (D.run s l) = 0)
    (reconcile : m.due (m.done (D.run s l)) + m.held (D.run s l) =
      m.due (m.done s) + m.held s + D.totalPrice s l) : ProspectiveExecution D where
  initial := s
  chosen := l
  chosen_executable := ok
  goal := fun t => n ≤ m.done t
  chosen_goal := hit.ge
  optimal := by
    intro alt valid delivered
    have pay := m.control s alt valid
    have stock := m.solvent (D.run s alt)
    have bound : m.due n ≤ m.due (m.done (D.run s alt)) := m.increasing delivered
    rw [hit, empty] at reconcile
    linarith

/-- A two-unit deficit on any observed segment forces exhaustion and
zero loss on that segment. Only the initial usable reserve is bounded. -/
theorem Meter.exhaust {D : ProspectiveDynamics} (m : Meter D)
    (s : D.State) (l : List D.Action)
    (ok : D.executable s l) (cap : m.held s ≤ 2)
    (draw : 2 ≤ m.due (m.done (D.run s l)) - m.due (m.done s) - D.totalPrice s l) :
    m.held s = 2 ∧ m.held (D.run s l) = 0 ∧
    m.due (m.done (D.run s l)) + m.held (D.run s l) =
      m.due (m.done s) + m.held s + D.totalPrice s l := by
  have h := m.control s l ok
  have u := m.solvent (D.run s l)
  constructor
  · linarith
  constructor <;> linarith

/-- Every measured segment crossing the threshold gives an actual instance.
The goal constrains the service count alone. No optimality hypothesis. -/
def Meter.forced {D : ProspectiveDynamics} (m : Meter D)
    (s : D.State) (l : List D.Action)
    (ok : D.executable s l) (cap : m.held s ≤ 2)
    (draw : 2 ≤ m.due (m.done (D.run s l)) - m.due (m.done s) - D.totalPrice s l) :
    ProspectiveExecution D :=
  let proof := m.exhaust s l ok cap draw
  m.atCut s l (m.done (D.run s l)) ok rfl proof.2.1 proof.2.2

/-- This certificate allows a different duration, endpoint and reserve. -/
theorem Meter.forced_le {D : ProspectiveDynamics} (m : Meter D)
    (s : D.State) (l : List D.Action)
    (ok : D.executable s l) (cap : m.held s ≤ 2)
    (draw : 2 ≤ m.due (m.done (D.run s l)) - m.due (m.done s) - D.totalPrice s l)
    (alt : List D.Action) (valid : D.executable s alt)
    (delivered : m.done (D.run s l) ≤ m.done (D.run s alt)) :
    D.totalPrice s l ≤ D.totalPrice s alt :=
  (m.forced s l ok cap draw).optimal alt valid delivered

/-- A different earlier cut can reuse the endpoint, provided the intervening
actions conserve the measured resource. The deficit witness ending there
need not be a subsegment of this order. -/
theorem Meter.fixed_order {D : ProspectiveDynamics} (m : Meter D)
    (s t : D.State) (l witness : List D.Action)
    (ok : D.executable s l) (ok' : D.executable t witness)
    (cap : m.held t ≤ 2)
    (draw : 2 ≤ m.due (m.done (D.run t witness)) - m.due (m.done t) -
      D.totalPrice t witness)
    (same : D.run t witness = D.run s l)
    (lossless : ∀ p a q, l = p ++ a :: q →
      m.due (m.done (D.step (D.run s p) a)) + m.held (D.step (D.run s p) a) =
      m.due (m.done (D.run s p)) + m.held (D.run s p) + D.price (D.run s p) a)
    (alt : List D.Action) (valid : D.executable s alt)
    (delivery : m.done (D.run s l) ≤ m.done (D.run s alt)) :
    D.totalPrice s l ≤ D.totalPrice s alt := by
  have empty := (m.exhaust t witness ok' cap draw).2.1
  rw [same] at empty
  suffices h : m.due (m.done (D.run s l)) + m.held (D.run s l) =
      m.due (m.done s) + m.held s + D.totalPrice s l from
    (m.atCut s l _ ok rfl empty h).optimal alt valid delivery
  clear ok same valid delivery empty
  induction l generalizing s with
  | nil => simp [ProspectiveDynamics.run, ProspectiveDynamics.totalPrice]
  | cons a l ih =>
    have head := lossless [] a l rfl
    simp only [ProspectiveDynamics.run] at head
    have rest := ih (D.step s a) (by
      intro p b q split
      have eq := lossless (a :: p) b q (by simp [split])
      exact eq)
    simp only [ProspectiveDynamics.run, ProspectiveDynamics.totalPrice]
    linarith

/-- A single machine for arbitrary deposits. The price is new supply.
W counts the due work on the current service, before the next step. -/
abbrev Acc := ℕ × ℕ

abbrev machine (W : ℕ → ℕ) : ProspectiveDynamics where
  State := Acc
  Action := ℕ
  allowed s a := W s.1 ≤ s.2 + a
  step s a := (s.1 + 1, s.2 + a - W s.1)
  price _ a := (a : ℝ)

def billed (W : ℕ → ℕ) : ℕ → ℝ
  | 0 => 0
  | k+1 => billed W k + W k

def bank (W : ℕ → ℕ) : Meter (machine W) where
  done := fun s : Acc => s.1
  held := fun s : Acc => (s.2 : ℝ)
  due := billed W
  increasing := monotone_nat_of_le_succ (fun i => by rw [billed]; simp)
  solvent := by intro s; exact Nat.cast_nonneg _
  local_pay := by
    intro s a ok
    change ℕ at a
    change Acc at s
    change W s.1 ≤ s.2 + a at ok
    change billed W (s.1 + 1) + ((s.2 + a - W s.1 : ℕ) : ℝ) ≤
      billed W s.1 + (s.2 : ℝ) + (a : ℝ)
    rw [billed, Nat.cast_sub ok, Nat.cast_add]
    linarith

/-- Lag one plus two prepaid units. The receipt precedes the demand. -/
def lastBill (W : ℕ → ℕ) : ℕ → ℕ
  | 0 => 12
  | i+1 => W i

def paid (W : ℕ → ℕ) (n : ℕ) := (List.range n).map (lastBill W)

def start : Acc := (0,2)

theorem lag_one (W : ℕ → ℕ) (hw : ∀ i, W i ≤ 14) (n : ℕ) :
    (machine W).executable start (paid W n) ∧
    (machine W).run start (paid W n) = ((n, 14 - lastBill W n) : Acc) ∧
    billed W n + ((14-lastBill W n : ℕ) : ℝ) =
      2 + (machine W).totalPrice start (paid W n) := by
  induction n with
  | zero => simp [paid, start, lastBill, billed, ProspectiveDynamics.run,
                  ProspectiveDynamics.executable, ProspectiveDynamics.totalPrice]
  | succ n ih =>
    obtain ⟨ok, state, eq⟩ := ih
    have hb : lastBill W n ≤ 14 := by cases n with
      | zero => simp [lastBill]
      | succ k => exact hw k
    have h : paid W (n+1) = paid W n ++ [lastBill W n] := by
      simp [paid, List.range_succ]
    erw [h, (machine W).executable_append start (paid W n) [lastBill W n], (machine W).run_append start (paid W n) [lastBill W n],
        (machine W).totalPrice_append start (paid W n) [lastBill W n], state]
    have cover := Nat.sub_add_cancel hb
    refine ⟨⟨ok, ?_⟩, ?_, ?_⟩
    · exact ⟨by change W n ≤ 14 - lastBill W n + lastBill W n; rw [cover]; exact hw n,
             trivial⟩
    · change (n+1,14-lastBill W n+lastBill W n-W n) = ((n+1,14-W n) : Acc)
      rw [cover]
    · change billed W (n+1) + ((14-W n : ℕ) : ℝ) =
          2 + ((machine W).totalPrice start (paid W n) + ((lastBill W n : ℝ) + 0))
      rw [billed, Nat.cast_sub (hw n)]
      rw [Nat.cast_sub hb] at eq
      norm_num at eq ⊢
      linarith



/-- No price in the goal. If the last paired bill was 14, lag one
draws as little new supply as ANY solvent plan completing at least n bills. -/
def lagOpt (W : ℕ → ℕ) (hw : ∀ i, W i ≤ 14) (n : ℕ)
    (full : lastBill W n = 14) : ProspectiveExecution (machine W) :=
  let core := lag_one W hw n
  (bank W).atCut start (paid W n) n core.1
    (by rw [core.2.1]; rfl)
    (by rw [core.2.1, full]; change ((14-14 : ℕ) : ℝ) = 0; norm_num)
    (by rw [core.2.1]
        change billed W n + ((14 - lastBill W n : ℕ) : ℝ) =
          billed W 0 + ((2:ℕ) : ℝ) + (machine W).totalPrice start (paid W n)
        rw [billed, zero_add]
        exact core.2.2)

/-- The same-start comparator may have an arbitrary final clock and balance. -/
theorem allPlans (W : ℕ → ℕ) (hw : ∀ i, W i ≤ 14) (n : ℕ)
    (full : lastBill W n = 14) (other : List ℕ)
    (valid : (machine W).executable start other)
    (met : n ≤ ((machine W).run start other).1) :
    (machine W).totalPrice start (paid W n) ≤
    (machine W).totalPrice start other :=
  (lagOpt W hw n full).optimal other valid met

/-- Waiting is infeasible on a positive service order even when deposits of zero
are allowed. The list with no operations serves zero periods. -/
theorem empty_loses (W : ℕ → ℕ) (n : ℕ) (h : 0 < n) :
    ¬ n ≤ ((machine W).run start []).1 := by
  exact Nat.not_le.mpr h

/-- A prefix with the two first six-tick placeholders, then lag two.
After two requests the stock equals 26 minus the last pair of bills. -/
def beforeLast (W : ℕ → ℕ) : ℕ → ℕ
  | 0 => 12
  | k+1 => lastBill W k

def paidTwo (W : ℕ → ℕ) (n : ℕ) := (List.range n).map (beforeLast W)

theorem lag_two (W : ℕ → ℕ) (pair : ∀ k, lastBill W k + W k ≤ 26) (n : ℕ) :
    (machine W).executable start (paidTwo W n) ∧
    (machine W).run start (paidTwo W n) =
      ((n,26 - (beforeLast W n + lastBill W n)) : Acc) := by
  induction n with
  | zero => simp [paidTwo, start, beforeLast, lastBill, ProspectiveDynamics.run,
                  ProspectiveDynamics.executable]
  | succ n ih =>
    obtain ⟨ok, state⟩ := ih
    have h : paidTwo W (n+1) = paidTwo W n ++ [beforeLast W n] := by
      simp [paidTwo, List.range_succ]
    erw [h, (machine W).executable_append start (paidTwo W n) [beforeLast W n],
         (machine W).run_append start (paidTwo W n) [beforeLast W n], state]
    have bound : beforeLast W n + lastBill W n ≤ 26 := by
      cases n with
      | zero => simp [beforeLast, lastBill]
      | succ k => exact pair k
    have next := pair n
    refine ⟨⟨ok, ?_⟩, ?_⟩
    · exact ⟨by change W n ≤ 26 - (beforeLast W n + lastBill W n) + beforeLast W n
                omega, trivial⟩
    · change (n+1, 26-(beforeLast W n + lastBill W n)+beforeLast W n-W n) =
        ((n+1, 26-(lastBill W n + W n)) : Acc)
      exact Prod.ext rfl (by dsimp; omega)

/-- These first three bills occur at theta = 43/100 on the paired scene.
The result applies to every continuation satisfying the bounds. -/
theorem cheaper_live_alternative (W : ℕ → ℕ)
    (hw : ∀ i, W i ≤ 14) (pair : ∀ k, lastBill W k + W k ≤ 26)
    (a : W 0 = 12) (b : W 1 = 14) (c : W 2 = 12) :
    (∀ n, (machine W).executable start (paid W n)) ∧
    (∀ n, (machine W).executable start (paidTwo W n)) ∧
    (machine W).run start (paid W 3) = ((3,2) : Acc) ∧
    (machine W).run start (paidTwo W 3) = ((3,0) : Acc) ∧
    (machine W).totalPrice start (paidTwo W 3) <
    (machine W).totalPrice start (paid W 3) := by
  refine ⟨fun n => (lag_one W hw n).1, fun n => (lag_two W pair n).1, ?_, ?_, ?_⟩
  · rw [(lag_one W hw 3).2.1]
    simp [lastBill, c]
  · rw [(lag_two W pair 3).2]
    simp [beforeLast, lastBill, c, b]
  · have lag1 : paid W 3 = [12, W 0, W 1] := rfl
    have lag2 : paidTwo W 3 = [12, 12, W 0] := rfl
    rw [lag1, lag2, a, b]
    norm_num [ProspectiveDynamics.totalPrice, machine]

#print axioms two_bills
#print axioms block_count
#print axioms Meter.control
#print axioms Meter.forced_le
#print axioms Meter.fixed_order
#print axioms allPlans
#print axioms empty_loses
#print axioms lag_two
#print axioms cheaper_live_alternative
end D0.CarryTest
