import D0.Foundation.ProspectiveExecution
import Mathlib.Data.Nat.Fib.Basic

/-!
A shared paid channel, a comparison chosen after the record is fixed,
and the original prospective execution on the same full state.
No global optimality, branch independence of prices, or selector in the input.
-/

noncomputable section
namespace D0.JointTest
open D0.Foundation.EndogenousActionQuantum

/-- At a leaf the whole response function to *later* questions is fixed. -/
inductive Ticket (Q : Type) where
  | stop : (Q → Prop) → Ticket Q
  | fork : Ticket Q → Ticket Q → Ticket Q

variable {A Q : Type}

def Ticket.work : Ticket Q → ℕ
  | .stop _ => 0
  | .fork l r => max (l.work + 1) (r.work + 2)

def Ticket.outputs : Ticket Q → List (Q → Prop)
  | .stop f => [f]
  | .fork l r => l.outputs ++ r.outputs

theorem Ticket.capacity (t : Ticket Q) :
    t.outputs.length ≤ Nat.fib (t.work + 1) := by
  induction t with
  | stop f => simp [work, outputs]
  | fork l r left right =>
    have h₁ : l.work + 1 ≤ (fork l r).work := le_max_left _ _
    have h₂ : r.work + 2 ≤ (fork l r).work := le_max_right _ _
    simp only [outputs, List.length_append]
    set b := (fork l r).work
    calc
      _ ≤ Nat.fib b + Nat.fib (b-1) := by
        exact Nat.add_le_add (left.trans (Nat.fib_mono h₁))
          (right.trans (Nat.fib_mono (by omega)))
      _ = Nat.fib (b + 1) := by
        conv => rhs; rw [show b + 1 = (b-1) + 2 by omega, Nat.fib_add_two]
        rw [show b-1+1 = b by omega, Nat.add_comm]

def Separates (ask : A → Q → Prop) : Prop :=
  ∀ x y, (∀ q, ask x q ↔ ask y q) → x = y

theorem late_equality : Separates (fun x y : A => x = y) := by
  intro x y h
  exact (h y).mpr rfl

def Ticket.covers (t : Ticket Q) (ask : A → Q → Prop) : Prop :=
  ∀ x, ∃ f ∈ t.outputs, ∀ q, f q ↔ ask x q

theorem Ticket.lower [Fintype A] (t : Ticket Q) {ask : A → Q → Prop}
    (sep : Separates ask) (realizes : t.covers ask) :
    Fintype.card A ≤ Nat.fib (t.work + 1) := by
  classical
  choose f hf ans using realizes
  let g : A → ↥(t.outputs.toFinset) := fun x => ⟨f x, List.mem_toFinset.mpr (hf x)⟩
  have inj : Function.Injective g := by
    intro x y h
    have same : f x = f y := congrArg Subtype.val h
    apply sep x y
    intro q
    rw [← ans x q, ← ans y q, same]
  have hsize : Fintype.card A ≤ t.outputs.toFinset.card := by
    simpa only [Fintype.card_coe] using Fintype.card_le_of_injective g inj
  exact hsize.trans (t.outputs.toFinset_card_le.trans t.capacity)

variable {D : ProspectiveDynamics} {s : D.State} {goal : D.State → Prop}
  {K m : ℕ} {ask : A → Q → Prop}

/-- Whole-family retesting at each competing price, one preparation allowance.
No deadline or chosen path in the price rule. -/
def Retest (D : ProspectiveDynamics) (s : D.State) (goal : D.State → Prop)
    (ask : A → Q → Prop) (K : ℕ) : Prop :=
  ∀ a, D.executable s a → goal (D.run s a) →
    ∃ t : Ticket Q, t.covers ask ∧ (t.work : ℝ) ≤ D.totalPrice s a + K

theorem floor_price [Fintype A] (sep : Separates ask)
    (repeatable : Retest D s goal ask K)
    (shortage : Nat.fib (m + K) < Fintype.card A)
    {a : List D.Action} (live : D.executable s a) (ends : goal (D.run s a)) :
    (m : ℝ) ≤ D.totalPrice s a := by
  by_contra! cheap
  obtain ⟨t, allInputs, paid⟩ := repeatable a live ends
  have lt : (t.work : ℝ) < (m : ℝ) + K := by linarith
  have low : t.work < m + K := by exact_mod_cast lt
  exact (not_le.mpr shortage) ((t.lower sep allInputs).trans (Nat.fib_mono low))

def forced [Fintype A] (sep : Separates ask)
    (repeatable : Retest D s goal ask K)
    (shortage : Nat.fib (m + K) < Fintype.card A)
    (chosen : List D.Action) (live : D.executable s chosen)
    (ends : goal (D.run s chosen)) (measured : D.totalPrice s chosen ≤ (m : ℝ)) :
    ProspectiveExecution D where
  initial := s
  goal := goal
  chosen := chosen
  chosen_executable := live
  chosen_goal := ends
  optimal := fun _ h e => measured.trans (floor_price sep repeatable shortage h e)

theorem late_suffix [Fintype A] (sep : Separates ask)
    (repeatable : Retest D s goal ask K)
    (shortage : Nat.fib (m + K) < Fintype.card A)
    (p t a : List D.Action)
    (live : D.executable s (p ++ t)) (ends : goal (D.run s (p ++ t)))
    (measured : D.totalPrice s (p ++ t) ≤ (m : ℝ))
    (alt : D.executable (D.run s p) a) (ok : goal (D.run (D.run s p) a)) :
    D.totalPrice (D.run s p) t ≤ D.totalPrice (D.run s p) a := by
  let e := forced sep repeatable shortage (p ++ t) live ends measured
  exact e.optimal_suffix p t a rfl ((D.executable_append s p t).mp live).1 alt ok

/-- Exact compensation through one observed future test. The proposed
alternative may take a different number of actions, use shared state or
start a different *feasible* continuation. -/
theorem delayed_balance [Fintype A] (sep : Separates ask)
    (repeatable : Retest D s goal ask K)
    (shortage : Nat.fib (m + K) < Fintype.card A)
    (p u v a b : List D.Action)
    (live : D.executable s (p ++ (u ++ v))) (ends : goal (D.run s (p ++ (u ++ v))))
    (measured : D.totalPrice s (p ++ (u ++ v)) ≤ (m : ℝ))
    (alt : D.executable (D.run s p) a)
    (tail : D.executable (D.run (D.run s p) a) b)
    (ok : goal (D.run (D.run (D.run s p) a) b)) :
    D.totalPrice (D.run s p) u - D.totalPrice (D.run s p) a ≤
    D.totalPrice (D.run (D.run s p) a) b - D.totalPrice (D.run (D.run s p) u) v := by
  have h := late_suffix sep repeatable shortage p (u ++ v) (a ++ b) live ends
    measured ((D.executable_append _ _ _).mpr ⟨alt, tail⟩)
    (by rw [D.run_append]; exact ok)
  rw [D.totalPrice_append, D.totalPrice_append] at h
  linarith

/-- The original goal g is fixed first. The one-step-to-few-step test
below need only be verified for *reachable* endpoints, and may use
different continuations there. The cost of reaching the endpoint is
absent from that test. -/
def intermediate [Fintype A] (sep : Separates ask)
    (repeatable : Retest D s goal ask K)
    (shortage : Nat.fib (m + K) < Fintype.card A)
    (p u v : List D.Action)
    (live : D.executable s (p ++ (u ++ v))) (ends : goal (D.run s (p ++ (u ++ v))))
    (measured : D.totalPrice s (p ++ (u ++ v)) ≤ (m : ℝ))
    (g : D.State → Prop) (reached : g (D.run (D.run s p) u))
    (canContinue : ∀ a, D.executable (D.run s p) a → g (D.run (D.run s p) a) →
        ∃ b, D.executable (D.run (D.run s p) a) b ∧
          goal (D.run (D.run (D.run s p) a) b) ∧
          D.totalPrice (D.run (D.run s p) a) b ≤ D.totalPrice (D.run (D.run s p) u) v) :
    ProspectiveExecution D where
  initial := D.run s p
  goal := g
  chosen := u
  chosen_executable := ((D.executable_append _ _ _).mp
    ((D.executable_append _ _ _).mp live).2).1
  chosen_goal := reached
  optimal := by
    intro a he hg
    obtain ⟨b, hel, ht, hprice⟩ := canContinue a he hg
    have h := delayed_balance sep repeatable shortage p u v a b live ends
      measured he hel ht
    linarith

/-- No hypothesis about the existence or cost of alternative continuations
is needed when a competitor reaches the same full state. -/
def same_state [Fintype A] (sep : Separates ask)
    (repeatable : Retest D s goal ask K)
    (shortage : Nat.fib (m + K) < Fintype.card A)
    (p u v : List D.Action)
    (live : D.executable s (p ++ (u ++ v))) (ends : goal (D.run s (p ++ (u ++ v))))
    (measured : D.totalPrice s (p ++ (u ++ v)) ≤ (m : ℝ)) :
    ProspectiveExecution D :=
  intermediate sep repeatable shortage p u v live ends measured
    (fun q => q = D.run (D.run s p) u) rfl (by
      intro a _ same
      rw [same]
      refine ⟨v, ?_, ?_, le_rfl⟩
      · exact ((D.executable_append _ _ _).mp
          ((D.executable_append _ _ _).mp live).2).2
      · rw [D.run_append, D.run_append] at ends
        exact ends)

#print axioms delayed_balance
#print axioms intermediate
#print axioms same_state


/-- Each ticket uses its own fixed preparation and its own late questions.
The two tickets need not be made at the same cut, or even inhabit the
same type. The rival supplies one net budget after accounting for both
observed prefixes. -/
theorem Ticket.minimum [Fintype A] (t : Ticket Q) (sep : Separates ask)
    (allInputs : t.covers ask)
    (shortage : Nat.fib (m + K) < Fintype.card A) : m + K ≤ t.work := by
  by_contra! low
  exact (not_le.mpr shortage) ((t.lower sep allInputs).trans (Nat.fib_mono low))

def two_cuts {B R : Type} [Fintype A] [Fintype B]
    {other : B → R → Prop} {k n : ℕ}
    (sep : Separates ask) (sep' : Separates other)
    (short : Nat.fib (m + K) < Fintype.card A)
    (short' : Nat.fib (n + k) < Fintype.card B)
    (prefixes : ℝ)
    (repeatable : ∀ a, D.executable s a → goal (D.run s a) →
      ∃ (t : Ticket Q) (r : Ticket R), t.covers ask ∧ r.covers other ∧
        (t.work : ℝ) + r.work ≤ D.totalPrice s a + prefixes + K + k)
    (chosen : List D.Action) (live : D.executable s chosen)
    (ends : goal (D.run s chosen))
    (measured : D.totalPrice s chosen + prefixes ≤ (m : ℝ) + n) :
    ProspectiveExecution D where
  initial := s
  goal := goal
  chosen := chosen
  chosen_executable := live
  chosen_goal := ends
  optimal := by
    intro a he hg
    obtain ⟨t, r, h₁, h₂, paid⟩ := repeatable a he hg
    have x : (m : ℝ) + K ≤ t.work := by exact_mod_cast t.minimum sep h₁ short
    have y : (n : ℝ) + k ≤ r.work := by exact_mod_cast r.minimum sep' h₂ short'
    linarith

/-- Common deadline on two otherwise unrelated lists. -/
theorem nine_of_seventeen {ι : Type} [DecidableEq ι] (L R : Finset ι)
    (size : (L ∪ R).card ≤ 17) (left : 9 ≤ L.card) (right : 9 ≤ R.card) :
    ∃ j, j ∈ L ∧ j ∈ R := by
  have h := Finset.card_union_add_card_inter L R
  have pos : 0 < (L ∩ R).card := by omega
  obtain ⟨j, hj⟩ := Finset.card_pos.mp pos
  exact ⟨j, Finset.mem_inter.mp hj⟩

/-- The receipt cap is tested only on the observed run. Debt can grow,
but by less than the interval to the next payable quantum. -/
theorem round_at_deadline {slope allowance top excess : ℝ} {m paid scale : ℕ}
    (scalePos : 0 < scale)
    (realized : (scale : ℝ) * paid = slope + excess)
    (bound : excess ≤ top) (drift : top ≤ allowance)
    (phase : slope + allowance < (scale : ℝ) * ((m : ℝ) + 1)) :
    scale * paid ≤ scale * m := by
  have h : (scale : ℝ) * paid < (scale : ℝ) * ((m : ℝ) + 1) := by linarith
  have h' := (mul_lt_mul_iff_right₀ (show (0 : ℝ) < scale by exact_mod_cast scalePos)).mp h
  have hk : paid < m + 1 := by exact_mod_cast h'
  exact Nat.mul_le_mul_left _ (by omega)

#print axioms Ticket.minimum
#print axioms two_cuts
#print axioms nine_of_seventeen
#print axioms round_at_deadline


theorem two_tests : Nat.fib (12 + 2) < 20 * 20 ∧
    Nat.fib (24 + 3) < 458 * 458 := by
  norm_num [Nat.fib_add_two, Nat.fib]

#print axioms Ticket.lower
#print axioms late_equality
#print axioms floor_price
#print axioms forced
#print axioms late_suffix
#print axioms two_tests

end D0.JointTest
