import Adaptive

/-!
No independence, ergodicity or convergence axiom. First take a
countable family of slopes, then all tolerances on each good record.
The exceptional set may depend on the announced plan.
-/
noncomputable section
namespace D0.Origin.Sequence.Plan
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s : Zone} {H : HistoryBook μ s} {p r k t : ℝ}
  {P : VerificationProtocol} {D : ProspectiveDynamics} {x : Run D Ω} {Y : Ω → Ω}
  (m : Plan s)

def biased (H : HistoryBook μ s) (r ε n : ℝ) (d : ℕ) (u : Orders d s) :=
  {y | y ∈ (H.frame d).named s u ∧ ∃ j ≥ d, ∃ w, y ∈ (H.frame j).named s w ∧
    n ≤ m.calls j w - m.calls d u ∧
    ε*(m.calls j w - m.calls d u) ≤ |m.difference r j w - m.difference r d u|}

theorem confidence (h : Scale p r k) (fair : H.Fair) {ε : ℝ}
    (pos : 0 < ε) (small : ε ≤ 2) (n : ℝ) (d : ℕ) (u : Orders d s) :
    Real.exp (ε^2*n/4)*μ.real (m.biased H r ε n d u) ≤ 2*H.value d u := by
  let B := ε^2*n/4
  have range : |ε/2| ≤ 1 := abs_le.mpr (by constructor <;> linarith)
  have neg : |-(ε/2)| ≤ 1 := by rwa [abs_neg]
  let f := m.exceeded H r (ε/2) B d u
  let g := m.exceeded H r (-(ε/2)) B d u
  have cover : m.biased H r ε n d u ⊆ f ∪ g := by
    rintro y ⟨hit,j,lo,w,seen,many,large⟩
    have cost := mul_le_mul_of_nonneg_left many (sq_nonneg ε)
    rcases le_total 0 (m.difference r j w - m.difference r d u) with plus | minus
    · rw [abs_of_nonneg plus] at large
      left
      exact ⟨hit,j,lo,w,seen,by unfold B; linarith only [cost,mul_le_mul_of_nonneg_left large pos.le]⟩
    · rw [abs_of_nonpos minus] at large
      right
      exact ⟨hit,j,lo,w,seen,by unfold B; linarith only [cost,mul_le_mul_of_nonneg_left large pos.le]⟩
  have upper := (measureReal_mono (μ:=μ) cover).trans (measureReal_union_le f g)
  refine (mul_le_mul_of_nonneg_left upper (Real.exp_pos _).le).trans ?_
  rw [mul_add,two_mul]
  exact add_le_add (m.optional h fair range _ _ _) (m.optional h fair neg _ _ _)

theorem linear (h : Scale p r k) (fair : H.Fair) (small : |t| ≤ 1) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () → ∃ B : ℝ,
      ∀ j w, y ∈ (H.frame j).named s w →
        t*|m.difference r j w| ≤ B + t^2*m.calls j w := by
  have neg : |-t| ≤ 1 := by rwa [abs_neg]
  filter_upwards [bounded h fair (m.enough h small) 0 (),bounded h fair (m.enough h neg) 0 ()]
    with y hp hn
  intro start
  obtain ⟨B,up⟩ := hp start
  obtain ⟨C,down⟩ := hn start
  refine ⟨max B C,fun j w yes => ?_⟩
  have left := (Real.add_one_le_exp _).trans (up j (Nat.zero_le _) w yes)
  have right := (Real.add_one_le_exp _).trans (down j (Nat.zero_le _) w yes)
  rcases le_total 0 (m.difference r j w) with pos | minus
  · rw [abs_of_nonneg pos]
    linarith [le_max_left B C]
  · rw [abs_of_nonpos minus]
    linarith [le_max_right B C]

def agrees (H : HistoryBook μ s) (r : ℝ) (y : Ω) :=
  ∀ ε : ℝ, 0 < ε → ∃ M : ℕ, 0 < M ∧ ∀ j w, y ∈ (H.frame j).named s w →
    (M:ℝ) ≤ m.calls j w → |m.actual j w - m.forecast r j w| ≤ ε*m.calls j w

theorem strong (h : Scale p r k) (fair : H.Fair) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () → m.agrees H r y := by
  let t (i : ℕ) := 1/((i:ℝ)+1)
  have positive (i : ℕ) : 0 < t i := by unfold t; positivity
  have small (i : ℕ) : |t i| ≤ 1 := by
    rw [abs_of_pos (positive i)]
    exact div_le_self (by norm_num) (by simp)
  filter_upwards [ae_all_iff.mpr fun i => m.linear h fair (small i)] with y all
  intro start ε pos
  obtain ⟨i,large⟩ := exists_nat_gt (2/ε)
  have ti := positive i
  have tiny : 2 * t i ≤ ε := by
    unfold t
    rw [← mul_div_assoc,div_le_iff₀ (by positivity : (0:ℝ) < i+1)]
    linarith [(div_lt_iff₀ pos).mp large]
  obtain ⟨B,bound⟩ := all i start
  obtain ⟨M,huge⟩ := exists_nat_gt (B/(t i)^2)
  refine ⟨M+1,by omega,fun j w seen many => ?_⟩
  have nonneg := (Nat.cast_nonneg _).trans many
  have check : B ≤ t i^2*m.calls j w := by
    have low : B/t i^2 ≤ m.calls j w :=
      (huge.le.trans (Nat.cast_le.mpr (Nat.le_succ _))).trans many
    exact (div_le_iff₀' (by positivity : 0 < t i^2)).mp low
  apply le_of_mul_le_mul_left _ ti
  change t i * |m.difference r j w| ≤ _
  linarith only [bound j w seen,check,mul_le_mul_of_nonneg_left tiny (mul_nonneg ti.le nonneg)]

#print axioms D0.Origin.Sequence.Plan.confidence
#print axioms D0.Origin.Sequence.Plan.linear
#print axioms D0.Origin.Sequence.Plan.strong
end D0.Origin.Sequence.Plan
