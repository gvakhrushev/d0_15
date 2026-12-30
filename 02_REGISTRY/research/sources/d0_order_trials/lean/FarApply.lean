import FarTrace
import D0.Foundation.ProspectiveExecution

/-!
The observed actions need not have been chosen by the minimum rule.
Measure the set of all available prices for each request. The *quote*
is its least element. The conclusion substitutes the actually observed
prefix into the original optimization problem for sufficiently long orders.
-/
noncomputable section
open MeasureTheory Filter
namespace D0.Far
open D0.Foundation.EndogenousActionQuantum

variable {D : ProspectiveDynamics} {Ω : Type}

/-- The complete state includes all relevant history and clocks.
At each cut, a request is fixed independent of how a rival fulfils it. -/
structure Run (D : ProspectiveDynamics) (Ω : Type) where
  goal : D.State → ℕ → D.State → Prop
  here : ℕ → Ω → D.State
  step : ℕ → Ω → List D.Action
  live : ∀ i x, D.executable (here i x) (step i x)
  endAt : ∀ i x, D.run (here i x) (step i x) = here (i+1) x
  blank : ∀ i x, goal (here i x) 0 (here i x)
  carry : ∀ i x n r, goal (here (i+1) x) n r → goal (here i x) (n+1) r
  clock : ∀ i x w, D.executable (here i x) w → ∃ t : ℕ, D.totalPrice (here i x) w = t

namespace Run
variable (s : Run D Ω)

def prefixAt (i d : ℕ) (x : Ω) : List D.Action :=
  match d with
  | 0 => []
  | d+1 => s.step i x ++ prefixAt (i+1) d x

theorem observed (i d : ℕ) (x : Ω) :
    D.executable (s.here i x) (s.prefixAt i d x) ∧
    D.run (s.here i x) (s.prefixAt i d x) = s.here (i+d) x ∧
    s.goal (s.here i x) d (s.here (i+d) x) := by
  induction d generalizing i with
  | zero => exact ⟨trivial,rfl,s.blank i x⟩
  | succ d ih =>
    obtain ⟨go,ends,g⟩ := ih (i+1)
    rw [prefixAt,D.executable_append,D.run_append,s.endAt,
      show i+d.succ=i+1+d by omega]
    exact ⟨⟨s.live i x,go⟩,ends,s.carry i x _ _ g⟩

theorem inherit_task (i d n : ℕ) (x : Ω) (r : D.State)
    (h : s.goal (s.here (i+d) x) n r) : s.goal (s.here i x) (d+n) r := by
  induction d generalizing i with
  | zero => simpa using h
  | succ d ih =>
    rw [show i+d.succ = i+1+d by omega] at h
    rw [Nat.succ_add]
    exact s.carry i x _ _ (ih (i+1) h)

def possible (i n : ℕ) (x : Ω) (t : ℕ) :=
  ∃ w, D.executable (s.here i x) w ∧ s.goal (s.here i x) n (D.run (s.here i x) w) ∧
    D.totalPrice (s.here i x) w = (t : ℝ)

theorem inhabited (i n : ℕ) (x : Ω) : ∃ t, s.possible i n x t := by
  obtain ⟨go,ends,g⟩ := s.observed i n x
  obtain ⟨t,c⟩ := s.clock i x _ go
  exact ⟨t,_,go,by rw [ends]; exact g,c⟩

open Classical in
def quote (i n : ℕ) (x : Ω) := Nat.find (s.inhabited i n x)

open Classical in
theorem quoted (i n : ℕ) (x : Ω) : s.possible i n x (s.quote i n x) :=
  Nat.find_spec (s.inhabited i n x)

theorem against (i n : ℕ) (x : Ω) (w : List D.Action)
    (ok : D.executable (s.here i x) w)
    (goal : s.goal (s.here i x) n (D.run (s.here i x) w)) :
    (s.quote i n x : ℝ) ≤ D.totalPrice (s.here i x) w := by
  classical
  obtain ⟨t,e⟩ := s.clock i x w ok
  have h : s.quote i n x ≤ t := Nat.find_min' (s.inhabited i n x) ⟨w,ok,goal,e⟩
  rw [e]
  exact_mod_cast h

def spent (i : ℕ) (x : Ω) := (s.clock i x _ (s.live i x)).choose

theorem paid (i : ℕ) (x : Ω) : D.totalPrice (s.here i x) (s.step i x) = s.spent i x :=
  (s.clock i x _ (s.live i x)).choose_spec

theorem join (i n : ℕ) (x : Ω) : s.quote i (n+1) x ≤ s.spent i x + s.quote (i+1) n x := by
  obtain ⟨v,ok,good,price⟩ := s.quoted (i+1) n x
  have h := s.against i (n+1) x (s.step i x ++ v)
    (by rw [D.executable_append,s.endAt]; exact ⟨s.live i x,ok⟩)
    (by rw [D.run_append,s.endAt]; exact s.carry i x _ _ good)
  rw [D.totalPrice_append,s.endAt,price,s.paid] at h
  exact_mod_cast h

theorem sum (i d : ℕ) (x : Ω) :
    D.totalPrice (s.here i x) (s.prefixAt i d x) =
    ((∑ t ∈ Finset.range d, s.spent (i+t) x : ℕ):ℝ) := by
  induction d generalizing i with
  | zero => simp [prefixAt, ProspectiveDynamics.totalPrice]
  | succ d ih =>
    rw [prefixAt,D.totalPrice_append,s.endAt,s.paid,ih,Finset.sum_range_succ']
    have e : (∑ t ∈ Finset.range d, s.spent (i+(t+1)) x) =
        ∑ t ∈ Finset.range d, s.spent (i+1+t) x :=
      Finset.sum_congr rfl (by intro t _; rw [show i+(t+1)=i+1+t by omega])
    rw [e,Nat.cast_add,add_comm]
    rfl

variable [MeasurableSpace Ω] {k C : ℝ} {μ : Measure Ω} [IsProbabilityMeasure μ]

/-- The sole assumptions on readings are a common mean per step,
a common mean price for each request, the lower bound for all rivals
and an upper bound for observed totals. -/
structure Evidence (s : Run D Ω) (μ : Measure Ω) (k C : ℝ) : Prop where
  floor : ∀ i n x w, D.executable (s.here i x) w →
    s.goal (s.here i x) n (D.run (s.here i x) w) →
      k*n-C ≤ D.totalPrice (s.here i x) w
  ints : ∀ i, Integrable (fun x => (s.spent i x : ℝ)) μ
  intq : ∀ i n, Integrable (fun x => (s.quote i n x : ℝ)) μ
  same : ∀ i j, (∫ x, (s.spent i x : ℝ) ∂μ) = ∫ x, (s.spent j x : ℝ) ∂μ
  stable : ∀ i n, (∫ x, (s.quote (i+1) n x : ℝ) ∂μ) = ∫ x, (s.quote i n x : ℝ) ∂μ
  upper : ∃ H : ℝ, ∀ n : ℕ, ∀ᵐ x ∂μ,
    D.totalPrice (s.here 0 x) (s.prefixAt 0 n x) ≤ k*n+H

def data (law : Evidence s μ k C) : History μ k C where
  cost := s.spent
  quote := s.quote
  blank := by
    intro i x
    have e := s.against i 0 x [] trivial (s.blank i x)
    simpa [ProspectiveDynamics.totalPrice] using e
  step := s.join
  lower := by
    intro i n x
    obtain ⟨v,ok,answer,price⟩ := s.quoted i n x
    rw [← price]
    exact law.floor i n x v ok answer
  costInt := law.ints
  quoteInt := law.intq
  same := law.same
  stable := law.stable
  upper := by
    obtain ⟨H,h⟩ := law.upper
    refine ⟨H,fun n => ?_⟩
    filter_upwards [h n] with x hx
    simpa only [s.sum,zero_add,Nat.cast_sum] using hx

theorem settle (law : Evidence s μ k C) :
    ∀ᵐ x ∂μ, ∀ i d, ∀ᶠ n in atTop,
    D.totalPrice (s.here i x) (s.prefixAt i d x) + s.quote (i+d) n x =
      (s.quote i (d+n) x : ℝ) := by
  filter_upwards [every_cut (s.data law)] with x good
  intro i d
  filter_upwards [good i d] with n eq
  rw [s.sum, ← Nat.cast_add]
  exact congrArg Nat.cast eq

#print axioms observed
#print axioms quoted
#print axioms against
#print axioms join
#print axioms sum
#print axioms data
#print axioms settle
end Run
end D0.Far
