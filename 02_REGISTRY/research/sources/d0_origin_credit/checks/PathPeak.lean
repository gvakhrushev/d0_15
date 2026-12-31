import PathMeasure

/-!
The previous maximum of the payment excess is sublinear. Any
individual order costing two ticks above its feasible minimum forces
a permanent rise of that maximum, regardless of later permissions.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}


def peak (x : Run D Ω) (v : Ω) (k : ℝ) (n : ℕ) :=
  (Finset.range (n+1)).sup' (by simp) (drift x v k)

theorem latest (x : Run D Ω) (v : Ω) (k : ℝ) (n : ℕ) :
    drift x v k n ≤ peak x v k n :=
  Finset.le_sup' (f:=drift x v k) (Finset.mem_range.mpr (Nat.lt_succ_self _))

theorem highest (x : Run D Ω) (v : Ω) (k : ℝ) (n : ℕ) :
    ∃ t ≤ n, peak x v k n = drift x v k t := by
  obtain ⟨t,le,eq⟩ := Finset.exists_mem_eq_sup' (show (Finset.range (n+1)).Nonempty by simp) (drift x v k)
  exact ⟨t,Nat.le_of_lt_succ (Finset.mem_range.mp le),eq⟩

theorem accumulates (x : Run D Ω) (v : Ω) (k : ℝ) : Monotone (peak x v k) := by
  intro i j le
  obtain ⟨t,less,eq⟩ := highest x v k i
  rw [eq]
  exact Finset.le_sup' (f:=drift x v k) (Finset.mem_range.mpr (by omega))

theorem start_level (x : Run D Ω) (v : Ω) (k : ℝ) : peak x v k 0 = 0 := by
  obtain ⟨t,le,eq⟩ := highest x v k 0
  rw [eq,Nat.eq_zero_of_le_zero le]
  simp [drift,Run.priceAt,Run.sum]

variable (h : Scale p r k) (old : SingleBill.retest x)
include h old

theorem from_peak (v : Ω) (le : i ≤ L) :
    balance x v L i + peak x v k i ≤ drift x v k L + 19/10 := by
  obtain ⟨t,less,eq⟩ := highest x v k i
  obtain ⟨a,len⟩ := Nat.exists_eq_add_of_le (less.trans le)
  have due : 2*k*a ≤ (x.quote t a v:ℝ) + 19/10 := by
    by_cases zero : a=0
    · rw [zero,Nat.cast_zero,mul_zero]; positivity
    obtain ⟨z,b⟩ := SingleBill.quoted old v t a
    exact (margin h (Nat.pos_of_ne_zero zero) z).le.trans
      (add_le_add_left (Nat.cast_le.mpr b) _)
  have earlier := decreasing x v L less
  unfold balance at earlier ⊢
  rw [len,Nat.add_sub_cancel_left] at earlier
  rw [eq,drift,len,drift,forward,Nat.cast_add]
  linarith

theorem bounded_peak (v : Ω) (L : ℕ) : peak x v k L ≤ drift x v k L+19/10 := by
  linarith [from_peak h old v (i:=L) (le_refl L),available_balance x v L L]

theorem above_one (v : Ω) (le : i ≤ L) :
    max (balance x v L i-1) 0 ≤ 10*(peak x v k L - peak x v k i) := by
  have inc := accumulates x v k le
  by_cases high : 1 < balance x v L i
  · have two : 2 ≤ balance x v L i := by
      rw [balance] at high ⊢
      obtain ⟨a,eq⟩ := price_tick x v i (L-i)
      rw [eq] at high ⊢
      have lt : x.quote i (L-i) v+1 < a :=
        by exact_mod_cast (show (x.quote i (L-i) v:ℝ)+1 < a by linarith)
      have cap : (x.quote i (L-i) v:ℝ)+2 ≤ a := by
        exact_mod_cast (show x.quote i (L-i) v+2 ≤ a by omega)
      linarith
    exact max_le (by linarith [from_peak h old v le,latest x v k L]) (by linarith)
  exact max_le (by linarith) (by linarith)

#print axioms D0.Origin.Path.latest
#print axioms D0.Origin.Path.highest
#print axioms D0.Origin.Path.accumulates
#print axioms D0.Origin.Path.start_level
#print axioms D0.Origin.Path.from_peak
#print axioms D0.Origin.Path.bounded_peak
#print axioms D0.Origin.Path.above_one
end D0.Origin.Path
