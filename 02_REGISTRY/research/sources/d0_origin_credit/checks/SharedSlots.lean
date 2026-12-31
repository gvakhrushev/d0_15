import SharedWitness

/-!
Physical ticks are paired online. The remainder is zero or one for the
whole history. No new allowance or reset is introduced at a deadline.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}

def slots (x : Run D Ω) (N w : ℕ) (v : Ω) (j : ℕ) :=
  ⌊room x N w v j / 2⌋₊

theorem growing (h : Scale p r k) (old : retest x) (hd : 0 < d)
    (fit : Calendar.fitsAt N w d) (v : Ω) (j : ℕ) :
    2*(N:ℝ)*(j+1:ℕ) ≤ room x N w v j ∧ room x N w v j + 2 ≤ room x N w v (j+1) := by
  have allowed := Calendar.afford fit hd
  have pos : 0 < N := by omega
  have weak : (w:ℝ) ≤ N := by exact_mod_cast allowed.2.1
  have base := payment h old v 0 (N*(j+2))
  have step := payment h old v (N*(j+2)) N
  have cap := D0.Shared.joint_rate h pos Zone.a
  have size : (2:ℝ) ≤ N := by exact_mod_cast allowed.2.2
  have bound : 6*(N:ℝ) ≤ k*N := by nlinarith [(D0.Far.bounds h).1]
  have slope := mul_le_mul_of_nonneg_right bound (Nat.cast_nonneg (α:=ℝ) j)
  have tax := mul_le_mul_of_nonneg_right weak (Nat.cast_nonneg (α:=ℝ) j)
  unfold room
  rw [show N*(j+1+2)=N*(j+2)+N by ring,x.chain,zero_add]
  push_cast at base ⊢
  constructor <;> linarith [mul_nonneg (Nat.cast_nonneg (α:=ℝ) N) (Nat.cast_nonneg (α:=ℝ) j)]

theorem pairs (h : Scale p r k) (old : retest x) (hd : 0 < d)
    (fit : Calendar.fitsAt N w d) (v : Ω) (j : ℕ) :
    ∃ e : ℕ, e ≤ 1 ∧ room x N w v j = 2*(slots x N w v j:ℝ)+e := by
  have enough := (growing h old hd fit v j).1
  have nn : 0 ≤ room x N w v j := le_trans (by positivity) enough
  have int : ∃ n : ℕ, room x N w v j = n := by
    let t := ∑ l ∈ Finset.range (N*(j+2)), x.spent (0+l) v
    let c := D0.Shared.joint .a N + 2*w*(j+1)
    have eq : room x N w v j + (c:ℝ) = ((t+2:ℕ):ℝ) := by
      unfold room Run.priceAt
      rw [x.sum]
      unfold t c
      push_cast
      ring
    have le : c ≤ t+2 := by
      exact_mod_cast (show (c:ℝ) ≤ ((t+2:ℕ):ℝ) by linarith)
    refine ⟨t+2-c,?_⟩
    rw [Nat.cast_sub le]
    linarith
  obtain ⟨n,eq⟩ := int
  have lo := Nat.floor_le (show 0 ≤ room x N w v j / 2 by positivity)
  have hi := Nat.lt_floor_add_one (room x N w v j / 2)
  have le : 2*slots x N w v j ≤ n := by
    change 2*⌊room x N w v j/2⌋₊ ≤ n
    exact_mod_cast (show 2*(⌊room x N w v j/2⌋₊:ℝ) ≤ n by linarith)
  have lt : n < 2*slots x N w v j+2 := by
    change n < 2*⌊room x N w v j/2⌋₊+2
    exact_mod_cast (show (n:ℝ) < 2*(⌊room x N w v j/2⌋₊:ℝ)+2 by linarith)
  refine ⟨n-2*slots x N w v j,by omega,?_⟩
  rw [eq]
  exact_mod_cast (show n = 2*slots x N w v j + (n-2*slots x N w v j) by omega)

theorem advance (h : Scale p r k) (old : retest x) (hd : 0 < d)
    (fit : Calendar.fitsAt N w d) (v : Ω) (j : ℕ) :
    N*(j+1) ≤ slots x N w v j ∧ slots x N w v j < slots x N w v (j+1) := by
  obtain ⟨lo,more⟩ := growing h old hd fit v j
  obtain ⟨e,first,ini⟩ := pairs h old hd fit v j
  obtain ⟨f,last,fin⟩ := pairs h old hd fit v (j+1)
  have lim : (f:ℝ) ≤ 1 := by exact_mod_cast last
  constructor
  · apply Nat.le_floor
    rw [Nat.cast_mul]
    linarith
  · exact_mod_cast (show (slots x N w v j:ℝ) < slots x N w v (j+1) by
      linarith [Nat.cast_nonneg (α:=ℝ) e])

#print axioms D0.Origin.SingleBill.growing
#print axioms D0.Origin.SingleBill.pairs
#print axioms D0.Origin.SingleBill.advance
end D0.Origin.SingleBill
