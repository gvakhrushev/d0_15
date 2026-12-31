import PathLimit

/-!
Freeze one final order at a common terminal date. The option to take
the actual first action makes the remaining possible savings monotone.
Different rivals need not be executable together.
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

def balance (x : Run D Ω) (v : Ω) (L i : ℕ) :=
  x.priceAt v i (L-i) - (x.quote i (L-i) v : ℝ)

theorem available_balance (x : Run D Ω) (v : Ω) (L i : ℕ) :
    0 ≤ balance x v L i := sub_nonneg.mpr (x.covers _ _ _)

theorem exhausted (x : Run D Ω) (v : Ω) (endAt : L ≤ i) : balance x v L i = 0 := by
  have low := available_balance x v L i
  unfold balance at *
  rw [Nat.sub_eq_zero_of_le endAt] at *
  have empty : x.priceAt v i 0 = 0 := by simp [Run.priceAt,Run.sum]
  linarith [Nat.cast_nonneg (α:=ℝ) (x.quote i 0 v)]

theorem decreasing (x : Run D Ω) (v : Ω) (L : ℕ) : Antitone (balance x v L) := by
  apply antitone_nat_of_succ_le
  intro i
  by_cases beyond : L ≤ i
  · rw [exhausted _ _ (show L ≤ i+1 by omega),exhausted _ _ beyond]
  let n := L-(i+1)
  have step : (x.quote i (n+1) v:ℝ) ≤ (x.spent i v:ℝ)+x.quote (i+1) n v := by
    exact_mod_cast x.join i n v
  have eq : x.priceAt v i (n+1) = (x.spent i v:ℝ)+x.priceAt v (i+1) n := by
    rw [Nat.add_comm,x.chain,D0.Bias.first]
  change x.priceAt v (i+1) n - (x.quote (i+1) n v : ℝ) ≤ _
  rw [balance,show L-i=n+1 by unfold n; omega]
  linarith

/-- The original continuation price need only be met once, at the
chosen terminal date. The continuation itself may be different. -/
def offer (x : Run D Ω) (v : Ω) (i d n : ℕ) (δ : ℝ) :=
  ∃ w, D.executable (x.here i v) w ∧
    D.totalPrice (x.here i v) w + δ ≤ x.priceAt v i d ∧
    Work.Comes x v i d n (D.run (x.here i v) w) (x.quote (i+d) n v)

theorem take_back {δ : ℝ} (ok : offer x v i d n δ) (endAt : i+d+n=L) :
    δ ≤ balance x v L i - balance x v L (i+d) := by
  obtain ⟨w,go,less,l,yes,g,cost⟩ := ok
  have step := Work.concatenate (s:=x) (x:=v) (i:=i) (d:=d) (n:=n) go yes g
  unfold balance
  rw [show L-i=d+n by omega,show L-(i+d)=n by omega,x.chain]
  linarith

theorem telescope {f : ℕ → ℝ} (down : Antitone f) (low : ∀ i, 0 ≤ f i) (i d n : ℕ) :
    ∑ j ∈ Finset.range n, (f (i+j)-f (i+j+d)) ≤ (d:ℝ)*f 0 := by
  let g (j) := f (i+j)
  have a := Finset.sum_range_add g n d
  have b := Finset.sum_range_add g d n
  rw [Nat.add_comm d n,a] at b
  have upper : (∑ j ∈ Finset.range d, g j) ≤ (d:ℝ)*f 0 := by
    refine (Finset.sum_le_sum (s:=Finset.range d) (fun j _ => down (Nat.zero_le (i+j)))).trans ?_
    rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul]
  have lower : 0 ≤ ∑ j ∈ Finset.range d, g (n+j) := Finset.sum_nonneg (fun _ _ => low _)
  have eq (j) : f (i+j+d) = g (d+j) := by unfold g; congr 1; omega
  simp only [eq,Finset.sum_sub_distrib]
  change (∑ j ∈ Finset.range n, g j) - (∑ j ∈ Finset.range n, g (d+j)) ≤ _
  linarith

/-- A single-date upper bound on the sum of overlapping offers, without
a disjoint sub-selection or a global plan for using the offers. -/
theorem aggregate (f : ℕ → ℝ) (i d n L : ℕ)
    (localOffer : ∀ j < n, f j ≤ 0 ∨ ∃ m ≤ d, ∃ s, i+j+m+s=L ∧ offer x v (i+j) m s (f j)) :
    ∑ j ∈ Finset.range n, f j ≤ (d:ℝ)*balance x v L 0 := by
  have down := decreasing x v L
  refine le_trans (Finset.sum_le_sum ?_) (telescope down (available_balance _ _ _) i d n)
  intro j hj
  rcases localOffer j (Finset.mem_range.mp hj) with cheap | ⟨m,small,s,atEnd,ok⟩
  · exact cheap.trans (sub_nonneg.mpr (down (by omega)))
  exact (take_back ok atEnd).trans (sub_le_sub_left (down (by omega)) _)

#print axioms D0.Origin.Path.available_balance
#print axioms D0.Origin.Path.exhausted
#print axioms D0.Origin.Path.decreasing
#print axioms D0.Origin.Path.take_back
#print axioms D0.Origin.Path.telescope
#print axioms D0.Origin.Path.aggregate
end D0.Origin.Path
