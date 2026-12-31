import Reserve

/-!
Keep the existing 17-step witness, but move the comparison cut to
the paid past. On every later pair of starts there is one common
duration in every block, uniformly after 8. The prices offered for
residual tasks need not be stationary or even measurable.
-/
noncomputable section
namespace D0.Bias.LateCuts
open D0.Far D0.Stationary D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory

variable {Ω : Type} {D E : ProspectiveDynamics} {p r k : ℝ}
  {s : Run D Ω} {t : Run E Ω} {x : Ω}

/-- Paste any suffix after the actual prefix, without resetting the state. -/
theorem splice (i d n : ℕ) :
    (s.quote i (d+n) x : ℝ) ≤ s.priceAt x i d + s.quote (i+d) n x := by
  obtain ⟨w,go,goal,pay⟩ := s.quoted (i+d) n x
  obtain ⟨live,arrived,_⟩ := s.observed i d x
  have ok : D.executable (s.here i x) (s.prefixAt i d x ++ w) := by
    rw [D.executable_append,arrived]
    exact ⟨live,go⟩
  have good : s.goal (s.here i x) (d+n)
      (D.run (s.here i x) (s.prefixAt i d x ++ w)) := by
    rw [D.run_append,arrived]
    exact s.inherit_task i d n x _ goal
  have f := s.against i (d+n) x _ ok good
  rw [D.totalPrice_append,arrived,pay] at f
  exact f

theorem suffix {i d n : ℕ} (optimal : s.HasRun x i (d+n)) :
    s.HasRun x (i+d) n := by
  obtain ⟨e,init,goal,chosen⟩ := optimal
  obtain ⟨w,go,g,pay⟩ := s.quoted i (d+n) x
  have low : s.priceAt x i (d+n) ≤ (s.quote i (d+n) x:ℝ) := by
    have a := e.optimal w (by rw [init]; exact go) (by rw [init,goal]; exact g)
    rwa [init,chosen,pay] at a
  rw [s.chain] at low
  have price := (le_of_add_le_add_left (low.trans (splice _ _ _))).antisymm
    (s.covers x (i+d) n)
  exact ⟨s.actual price,rfl,rfl,rfl⟩

/-- Every admissible suffix ending at this paid endpoint is certified
with its own actual starting state, original goal and observed list. -/
def End (s : Run D Ω) (x : Ω) (a m : ℕ) :=
  ∀ i, a ≤ i → i ≤ m → s.HasRun x i (m-i)

theorem all_suffixes {a m : ℕ} (optimal : s.HasRun x a m) : End s x a (a+m) := by
  intro i ai last
  have split : s.HasRun x a ((i-a)+(a+m-i)) := by rwa [show i-a+(a+m-i)=m by omega]
  have left := suffix split
  rwa [Nat.add_sub_of_le ai] at left

theorem peak {a n : ℕ} (test : s.Replay) (cap : s.point k x 0 a)
    (cell : Run.enough k n) : End s x a (a+n) := by
  have one : s.point k x a 0 := by
    intro j
    have z := cap j
    rw [s.chain,zero_add,Nat.cast_add] at z
    simp only [zero_add,Nat.cast_zero,mul_zero,sub_zero]
    have free : s.priceAt x a 0 = 0 := by simp [Run.priceAt,s.sum]
    linarith
  have balanced : s.balance x a 0 n := by
    simp [Run.balance,s.sum]
  have ok := s.use_cut test one balanced cell
  rw [zero_add] at ok
  exact all_suffixes ok

def High (s : Run D Ω) (x : Ω) (k : ℝ) := ∀ n : ℕ, s.priceAt x 0 n ≤ k*n+2

theorem paired (h : Scale p r k)
    (xs : s.Replay) (xt : t.Replay) (hs : High s x k) (ht : High t x k) :
    ∃ a b : ℕ, ∀ i ≥ a, ∀ u ≥ b, ∀ d : ℕ, 8 ≤ d → ∃ j : ℕ, j ≤ 16 ∧
      End s x a (i+(d+j)) ∧ End t x b (u+(d+j)) := by
  obtain ⟨a,ha⟩ := s.crest x 0 2 hs
  obtain ⟨b,hb⟩ := t.crest x 0 2 ht
  refine ⟨a,b,?_⟩
  intro i ai u bu d hd
  obtain ⟨j,hj,cs,ct⟩ := D0.Far.common h (i-a+d) (u-b+d) (by omega) (by omega)
  refine ⟨j,hj,?_,?_⟩
  · rw [show i+(d+j) = a+(i-a+d+j) by omega]
    exact peak xs ha cs
  · rw [show u+(d+j) = b+(u-b+d+j) by omega]
    exact peak xt hb ct

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {Y Z : Ω → Ω} {P : VerificationProtocol} {z : D0.ScenePrice.Zone}
  {H : HistoryBook μ z}

theorem from_tests (h : Scale p r k) (V : VerificationContract P)
    (first : Instrument s H Y) (tests : LocalMoves.Sparse s H P)
    (second : Instrument t H Z) (other : Probes t μ P r k Z) :
    ∀ᵐ x ∂μ, ∃ a b : ℕ, ∀ i ≥ a, ∀ u ≥ b, ∀ d : ℕ, 8 ≤ d → ∃ j : ℕ, j ≤ 16 ∧
      End s x a (i+(d+j)) ∧ End t x b (u+(d+j)) := by
  let right : Link t (H.frame 0) μ P r k Z :=
    ⟨second.signal,other,second.identify 0,second.issued 0⟩
  filter_upwards [(LocalMoves.link h first tests 0).high h V,right.high h V] with x a b
  exact paired h first.signal.tests second.signal.tests (a 0) (b 0)

#print axioms splice
#print axioms suffix
#print axioms all_suffixes
#print axioms peak
#print axioms paired
#print axioms from_tests
end D0.Bias.LateCuts
