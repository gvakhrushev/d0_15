import FarLaw
import Seventeen

/-! The replacement tail is dispensed with. Apply the optimum to an
actual complete history stopped in a common window of seventeen. -/
noncomputable section
open MeasureTheory Filter
namespace D0.Far.Run
open D0.Foundation.EndogenousActionQuantum D0.ScenePrice D0.Spot D0.Stationary

variable {D : ProspectiveDynamics} {Ω : Type} (s : Run D Ω)

def priceAt (x : Ω) (i d : ℕ) :=
  D.totalPrice (s.here i x) (s.prefixAt i d x)

theorem chain (x : Ω) (i d n : ℕ) :
    s.priceAt x i (d+n) = s.priceAt x i d + s.priceAt x (i+d) n := by
  unfold priceAt
  rw [s.sum,s.sum,s.sum,Finset.sum_range_add,Nat.cast_add]
  simp only [Nat.add_assoc]

theorem covers (x : Ω) (i d : ℕ) :
    (s.quote i d x:ℝ) ≤ s.priceAt x i d :=
  s.against i d x _ (s.observed i d x).1
    (by rw [(s.observed i d x).2.1]; exact (s.observed i d x).2.2)

def actual {x : Ω} {i d : ℕ} (h : s.priceAt x i d = (s.quote i d x:ℝ)) :
    ProspectiveExecution D where
  initial := s.here i x
  goal := s.goal (s.here i x) d
  chosen := s.prefixAt i d x
  chosen_executable := (s.observed i d x).1
  chosen_goal := by rw [(s.observed i d x).2.1]; exact (s.observed i d x).2.2
  optimal := fun w go g => h.le.trans (s.against i d x w go g)

def HasRun (x : Ω) (i d : ℕ) : Prop :=
  ∃ E : ProspectiveExecution D, E.initial = s.here i x ∧
    E.goal = s.goal (s.here i x) d ∧ E.chosen = s.prefixAt i d x

/-- Real stopping rights for all competitors; changing the advertised
clock does not remove the late observer. -/
def Replay : Prop :=
  ∀ i n x, ∃ z, Audited D (s.here i x) (s.goal (s.here i x) n) (entries n z)

theorem billTest (all : s.Replay) (i n : ℕ) (x : Ω) :
    ∃ z, Receipt (entries n z) (s.quote i n x) := by
  obtain ⟨z,test⟩ := all i n x
  obtain ⟨v,ok,g,price⟩ := s.quoted i n x
  rw [← price]
  exact ⟨z,test v ok g⟩

variable {k : ℝ}

def enough (k : ℝ) (n : ℕ) : Prop :=
  ∃ m : ℕ, (∀ z, Nat.fib (m+2) < entries n z) ∧ k*n+1/2000 < (m:ℝ)+1

def point (k : ℝ) (x : Ω) (i t : ℕ) : Prop :=
  ∀ n, s.priceAt x i (t+n) - k*((t+n:ℕ):ℝ) ≤ s.priceAt x i t - k*t + 1/2000

theorem crest (x : Ω) (i : ℕ) (H : ℝ)
    (upper : ∀ n, s.priceAt x 0 n ≤ k*n+H) :
    ∃ t, s.point k x i t := by
  let f : ℕ → ℝ := fun d => s.priceAt x i d - k*d
  have bound : BddAbove (Set.range f) := by
    refine ⟨k*i+H-s.priceAt x 0 i,?_⟩
    rintro _ ⟨n,rfl⟩
    have h := upper (i+n)
    rw [s.chain,zero_add,Nat.cast_add] at h
    unfold f
    linarith
  let M := sSup (Set.range f)
  obtain ⟨_,⟨t,rfl⟩,ht⟩ := exists_lt_of_lt_csSup (Set.range_nonempty f)
    (show M-1/2000 < M by linarith)
  refine ⟨t,fun n => ?_⟩
  have peak : f (t+n) ≤ M := le_csSup bound ⟨t+n,rfl⟩
  change f (t+n) ≤ f t + 1/2000
  linarith

/-- An earlier cut t, the actual price and a late test suffice.
No equality of the initial and terminal clocks of two competitors. -/
theorem use_cut (all : s.Replay) {x : Ω} {i t n : ℕ}
    (peak : s.point k x i t) (settled : s.balance x i t n)
    (priced : enough k n) : s.HasRun x i (t+n) := by
  obtain ⟨m,short,limit⟩ := priced
  obtain ⟨z,pass⟩ := s.billTest all (i+t) n x
  have lower := excludes (short z) pass
  have high : s.priceAt x (i+t) n < m+1 := by
    have h := peak n
    rw [s.chain,Nat.cast_add] at h
    linarith
  have ceil : s.priceAt x (i+t) n ≤ m := by
    obtain ⟨a,time⟩ := s.clock (i+t) x _ (s.observed (i+t) n x).1
    unfold priceAt at high ⊢
    rw [time] at high ⊢
    have l : a < m+1 := by exact_mod_cast high
    exact_mod_cast (Nat.le_of_lt_succ l)
  have cost : s.priceAt x i (t+n) = (s.quote i (t+n) x : ℝ) := by
    rw [s.chain]
    have e := s.covers x (i+t) n
    change s.priceAt x i t + _ = _ at settled
    linarith
  exact ⟨s.actual (x:=x) (i:=i) (d:=t+n) cost,rfl,rfl,rfl⟩

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {C : ℝ}

theorem onward (law : Evidence s μ k C) (all : s.Replay) :
    ∀ᵐ x ∂μ, ∀ i, ∃ t T : ℕ, ∀ n ≥ T, enough k n → s.HasRun x i (t+n) := by
  obtain ⟨H,high⟩ := law.upper
  filter_upwards [s.settle law,ae_all_iff.mpr high] with x offered cap
  intro i
  obtain ⟨t,ok⟩ := s.crest (k:=k) x i H cap
  obtain ⟨T,h⟩ := eventually_atTop.1 (offered i t)
  exact ⟨t,T,fun n hn yes => s.use_cut all ok (h n hn) yes⟩

/-- Two separately charged lines of the same experiment. The observed
paths and the cuts can differ. On a common duration in every sufficiently
late block of seventeen, both *unchanged* lists are optimal. -/
theorem synchronized {D' : ProspectiveDynamics} (t : Run D' Ω)
    {p r C' : ℝ} (h : Scale p r k)
    (law : Evidence s μ k C) (all : s.Replay)
    (law' : Evidence t μ k C') (all' : t.Replay) :
    ∀ᵐ x ∂μ, ∀ i u : ℕ, ∀ᶠ d in atTop, ∃ j : ℕ, j ≤ 16 ∧
      s.HasRun x i (d+j) ∧ t.HasRun x u (d+j) := by
  filter_upwards [s.onward law all,t.onward law' all'] with x one two
  intro i u
  obtain ⟨a,A,ha⟩ := one i
  obtain ⟨b,B,hb⟩ := two u
  filter_upwards [eventually_ge_atTop (a+A+b+B+8)] with d hd
  obtain ⟨j,hj,f,g⟩ := common h (d-a) (d-b) (by omega) (by omega)
  refine ⟨j,hj,?_,?_⟩
  · rw [show d+j=a+(d-a+j) by omega]
    exact ha _ (by omega) f
  · rw [show d+j=b+(d-b+j) by omega]
    exact hb _ (by omega) g

#print axioms chain
#print axioms actual
#print axioms billTest
#print axioms crest
#print axioms use_cut
#print axioms onward
#print axioms synchronized
end D0.Far.Run
