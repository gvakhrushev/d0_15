import ScenePrice
import Mathlib.Data.Finset.Lattice.Fold

/-!
Stop at any cut. Recover the least future bill from the paid prefix.
No stochastic or asymptotic hypotheses are used. The final substitution
uses the original action prices, not the constructed schedule as an assumption.
-/
noncomputable section
namespace D0.ScenePrice
open D0.JointTest
open D0.Foundation.EndogenousActionQuantum

variable (A : ℕ → ℕ) (z : ℕ → Zone) (d : ℕ)

/-- Every original window that ends at the cut remains affordable. -/
def Solvent : Prop := ∀ t ≤ d, A t + price (z t) (d-t) ≤ A d

def required (n : ℕ) : ℕ :=
  (Finset.range (d+1)).sup (fun t => A t + price (z t) (d-t+n))

theorem from_cut {t : ℕ} (ht : t ≤ d) (n : ℕ) :
    A t + price (z t) (d-t+n) ≤ required A z d n := by
  exact Finset.le_sup (f := fun r => A r + price (z r) (d-r+n))
    (Finset.mem_range.mpr (show t < d+1 by omega))

theorem witness (n : ℕ) : ∃ t ≤ d,
    required A z d n = A t + price (z t) (d-t+n) := by
  obtain ⟨t, ht, hx⟩ := Finset.exists_mem_eq_sup (Finset.range (d+1))
    (by exact ⟨0, Finset.mem_range.mpr (by omega)⟩)
    (fun t => A t + price (z t) (d-t+n))
  exact ⟨t, Nat.le_of_lt_succ (Finset.mem_range.mp ht), hx⟩

theorem no_refund (n : ℕ) : A d ≤ required A z d n :=
  le_trans (Nat.le_add_right _ _) (from_cut A z d (le_refl d) n)

theorem at_cut (paid : Solvent A z d) : required A z d 0 = A d := by
  apply le_antisymm _ (no_refund A z d 0)
  obtain ⟨t,ht,e⟩ := witness A z d 0
  rw [e]
  exact paid t ht

/-- Any origin at a later time. No future observation is used to set bills. -/
theorem supports_later {i : ℕ} (hi : 0 < i) (j : ℕ) (u : Zone) :
    required A z d i + price u j ≤ required A z d (i+j) := by
  obtain ⟨t,ht,e⟩ := witness A z d i
  rw [e,add_assoc]
  have x := join (i := d-t+i) (j := j) (z t) u (by omega)
  rw [add_assoc] at x
  exact (Nat.add_le_add_left x _).trans (from_cut A z d ht _)

def bill (n : ℕ) : ℕ := required A z d n - A d

theorem account (n : ℕ) : A d + bill A z d n = required A z d n :=
  Nat.add_sub_of_le (no_refund A z d n)

theorem first_bill (paid : Solvent A z d) : bill A z d 0 = 0 := by
  rw [bill, at_cut A z d paid, Nat.sub_self]

theorem supports_cross {t : ℕ} (ht : t ≤ d) (n : ℕ) :
    A t + price (z t) (d-t+n) ≤ A d + bill A z d n := by
  rw [account]
  exact from_cut A z d ht n

theorem supports_future (paid : Solvent A z d) (i j : ℕ) (u : Zone)
    (origin : i = 0 → u = z d) :
    bill A z d i + price u j ≤ bill A z d (i+j) := by
  by_cases hi : i = 0
  · subst i
    rw [origin rfl, first_bill A z d paid, zero_add, zero_add]
    have h := supports_cross A z d (le_refl d) j
    simpa using h
  · have h := supports_later A z d (Nat.pos_of_ne_zero hi) j u
    rw [← account, ← account] at h
    omega

theorem actual_path (s : Zone) (init : z 0 = s) :
    Solvent (price s) z d := by
  intro t ht
  by_cases hz : t = 0
  · simp [hz, init]
  · simpa only [Nat.add_sub_of_le ht] using
      join (i := t) (j := d-t) s (z t) (Nat.pos_of_ne_zero hz)

theorem no_reset (s : Zone) (init : z 0 = s) (n : ℕ) :
    required (price s) z d n = price s (d+n) := by
  apply le_antisymm
  · obtain ⟨t,ht,e⟩ := witness (price s) z d n
    rw [e]
    by_cases hz : t = 0
    · simp [hz, init]
    · simpa only [← add_assoc, Nat.add_sub_of_le ht] using
        join (i := t) (j := d-t+n) s (z t) (Nat.pos_of_ne_zero hz)
  · simpa [init] using from_cut (price s) z d (Nat.zero_le d) n

/-- Use a single cross-cut trial at its original budget. The old paid
prefix contributes exactly A d − A t, and the prepared units only once.
No branch is required to have a uniform actual duration. -/
def CrossTrial (D : ProspectiveDynamics) (s : D.State) (goal : D.State → Prop)
    (t n : ℕ) : Prop :=
  ∀ a, D.executable s a → goal (D.run s a) →
    ∃ T : Ticket (Fin (entries (d-t+n) (z t))),
      T.covers (fun x y => x = y) ∧
      (A t : ℝ) + T.work ≤ (A d : ℝ) + D.totalPrice s a + 2

variable {D : ProspectiveDynamics} {s : D.State} {goal : D.State → Prop}
  {t n : ℕ}

theorem cut_lower (hn : 0 < n)
    (test : CrossTrial A z d D s goal t n)
    {a : List D.Action} (live : D.executable s a) (ok : goal (D.run s a)) :
    (A t : ℝ) + price (z t) (d-t+n) ≤ (A d : ℝ) + D.totalPrice s a := by
  obtain ⟨T, covered, cost⟩ := test a live ok
  have size := T.lower late_equality covered
  rw [Fintype.card_fin] at size
  have short := edge (n := d-t+n) (z t) (by omega)
  have bound : price (z t) (d-t+n) + 2 ≤ T.work := by
    by_contra! cheap
    have := Nat.fib_mono (show T.work + 1 ≤ price (z t) (d-t+n) + 2 by omega)
    omega
  have bound' : (price (z t) (d-t+n) : ℝ) + 2 ≤ (T.work : ℝ) := by exact_mod_cast bound
  linarith

theorem bill_lower (hn : 0 < n)
    (binding : required A z d n = A t + price (z t) (d-t+n))
    (test : CrossTrial A z d D s goal t n)
    {a : List D.Action} (live : D.executable s a) (ok : goal (D.run s a)) :
    (bill A z d n : ℝ) ≤ D.totalPrice s a := by
  have eq := (account A z d n).trans binding
  have eq' : (A d : ℝ) + bill A z d n = (A t : ℝ) + price (z t) (d-t+n) := by
    exact_mod_cast eq
  linarith [cut_lower A z d hn test live ok]

/-- Consumes only a trial at a maximizing cut and a measured upper bound.
For the equality from a fresh schedule take t=0 by no_reset. -/
def execution (hn : 0 < n) (_ht : t ≤ d)
    (binding : required A z d n = A t + price (z t) (d-t+n))
    (test : CrossTrial A z d D s goal t n)
    (path : List D.Action) (live : D.executable s path) (ok : goal (D.run s path))
    (meter : D.totalPrice s path ≤ (bill A z d n : ℝ)) :
    ProspectiveExecution D where
  initial := s
  goal := goal
  chosen := path
  chosen_executable := live
  chosen_goal := ok
  optimal := fun _ h e => meter.trans (bill_lower A z d hn binding test h e)

#print axioms witness
#print axioms supports_cross
#print axioms supports_future
#print axioms actual_path
#print axioms no_reset
#print axioms cut_lower
#print axioms execution

end D0.ScenePrice
