import PathPeak

/-!
An integer saving greater than one is negligible in total for
arbitrary bounded window lengths, chosen separately at every cut.
For disjoint intervals even a bound on the lengths is unnecessary.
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

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}


def excess (x : Run D Ω) (v : Ω) (i L : ℕ) :=
  max (balance x v L i-1) 0

variable (h : Scale p r k) (old : SingleBill.retest x)
include h old

theorem disjoint_intervals (v : Ω) (a b : ℕ → ℕ)
    (time : ∀ j, a j ≤ b j) (disjoint : ∀ j, b j ≤ a (j+1)) (n : ℕ) :
    ∑ j ∈ Finset.range n, excess x v (a j) (b j) ≤
      10*(peak x v k (a n)-peak x v k (a 0)) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ]
    have more := above_one h old v (time n)
    unfold excess at *
    linarith [accumulates x v k (disjoint n)]

theorem all_lengths (v : Ω) (endAt : ℕ → ℕ) (fit : ∀ j, j ≤ endAt j ∧ endAt j ≤ j+d) (n : ℕ) :
    ∑ j ∈ Finset.range n, excess x v j (endAt j) ≤
      (10*d:ℝ)*(drift x v k (d+n)+19/10) := by
  let G (j : ℕ) := 10*(peak x v k (d+n)-peak x v k (min j (d+n)))
  have down : Antitone G := by
    intro a b le
    unfold G
    linarith [accumulates x v k (min_le_min_right (d+n) le)]
  have pos (i) : 0 ≤ G i := by
    unfold G
    linarith [accumulates x v k (min_le_right i (d+n))]
  have total : ∑ j ∈ Finset.range n, excess x v j (endAt j) ≤ d*G 0 := by
    refine le_trans (Finset.sum_le_sum ?_) (telescope down pos 0 d n)
    intro j hj
    have less := Finset.mem_range.mp hj
    unfold G excess
    rw [Nat.zero_add,min_eq_left (show j ≤ d+n by omega),min_eq_left (show j+d ≤ d+n by omega)]
    linarith [above_one h old v (fit j).1,accumulates x v k (fit j).2]
  apply total.trans
  simp only [G,Nat.zero_min,start_level,sub_zero]
  linarith [mul_le_mul_of_nonneg_left (bounded_peak h old v (d+n)) (Nat.cast_nonneg d)]

variable (V : VerificationContract P) (ready : supplies emit) (live : tests x v P emit work F c)
include V ready live

theorem one_tick (endAt : ℕ → ℕ) (fit : ∀ j, j ≤ endAt j ∧ endAt j ≤ j+d) :
    Tendsto (fun n : ℕ => (∑ j ∈ Finset.range n, excess x v j (endAt j))/(n:ℝ))
      atTop (𝓝 0) := by
  have lim := ((deviation h V ready old live d).add
    (tendsto_const_div_atTop_nhds_zero_nat (drift x v k d+19/10))).const_mul (10*(d:ℝ))
  rw [zero_add,mul_zero] at lim
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds lim
  · exact fun n => div_nonneg (Finset.sum_nonneg (fun _ _ => le_max_right _ _)) (Nat.cast_nonneg _)
  intro n
  dsimp only
  rw [← add_div,← mul_div_assoc]
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg n)
  apply (all_lengths h old v endAt fit n).trans
  unfold drift
  rw [forward,Nat.cast_add]
  exact le_of_eq (by ring)

theorem failures (d : ℕ) :
    Tendsto (fun n : ℕ => tallyIf (fun j => ∃ m ≤ d, 1 < balance x v (j+m) j) n / n)
      atTop (𝓝 0) := by
  let E (j) := ∃ m ≤ d, 1 < balance x v (j+m) j
  have pick (j) : ∃ m ≤ d, E j → 1 < balance x v (j+m) j := by
    by_cases yes : E j
    · obtain ⟨m,le,high⟩ := yes
      exact ⟨m,le,fun _ => high⟩
    exact ⟨0,Nat.zero_le _,fun hit => False.elim (yes hit)⟩
  choose m le take using pick
  let stop j := j+m j
  have fit (j) : j ≤ stop j ∧ stop j ≤ j+d :=
    ⟨Nat.le_add_right _ _,Nat.add_le_add_left (le j) j⟩
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds (one_tick h old V ready live stop fit)
  · exact fun _ => div_nonneg (tally_pos _ _) (Nat.cast_nonneg _)
  intro n
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg n)
  refine Finset.sum_le_sum fun j _ => ?_
  split
  · rename_i yes
    have more := take j yes
    have two := Work.discrete (s:=x) (x:=v) (i:=j) (n:=m j) (t:=1) (by
      rw [balance,Nat.add_sub_cancel_left] at more
      simpa using show (x.quote j (m j) v:ℝ)+1 < x.priceAt v j (m j) by linarith)
    norm_num at two
    unfold excess stop balance
    rw [Nat.add_sub_cancel_left]
    exact le_max_of_le_left (by linarith)
  exact le_max_right _ _

#print axioms D0.Origin.Path.disjoint_intervals
#print axioms D0.Origin.Path.all_lengths
#print axioms D0.Origin.Path.one_tick
#print axioms D0.Origin.Path.failures
end D0.Origin.Path
