import Half
import Far

/-!
There is a positive-measure event on which both actual first steps
fit *every* residual length, including zero. The two lines can be
arbitrarily dependent. This is for two separately measured services.
-/
noncomputable section
open MeasureTheory Filter
namespace D0.Far
open D0.Stationary D0.ScenePrice D0.Spot

variable {p r k : ℝ} (h : Scale p r k)

/- A cofinal family of lengths, with no equidistribution premise. -/
include h in
theorem marks (L : ℕ) :
    ∃ n m : ℕ, L ≤ n ∧ 5 ≤ n ∧ 10 ≤ m ∧
      (m:ℝ)+5/11 ≤ k*n ∧ k*n ≤ (m:ℝ) + 126/253 := by
  let d := 5*k-32
  have hd : 0 < d := (turn h).1
  have small : d < 1/23 := (turn h).2
  let t := ⌈((L:ℝ)+1+5/11) / d⌉₊
  have low : (L:ℝ)+1+5/11 ≤ t*d := (div_le_iff₀ hd).mp (Nat.le_ceil _)
  have g : t*d < (L:ℝ)+1+5/11+d := by
    have a : 0 ≤ ((L:ℝ)+1+5/11)/d := by positivity
    have b : (t:ℝ) < ((L:ℝ)+1+5/11)/d+1 := Nat.ceil_lt_add_one a
    have e := mul_lt_mul_of_pos_right b hd
    rwa [add_mul,div_mul_cancel₀ _ hd.ne',one_mul] at e
  have high : (L:ℝ) < t := by
    have le := mul_le_mul_of_nonneg_left (show d ≤ 1 by linarith) (Nat.cast_nonneg t)
    linarith
  have big : L < t := by exact_mod_cast high
  refine ⟨5*t,32*t+L+1,by omega,by omega,by omega,?_⟩
  unfold d at low g small
  push_cast
  constructor <;> linarith

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {C G : ℝ} (s : Bills μ k C)

def Stops (s : Bills μ k C) : Prop :=
  ∀ n x, ∃ z, Receipt (entries n z) (s.before n x)

include h in
theorem few (stop : Stops s) (L : ℕ) :
    ∑ n ∈ Finset.range L, μ.real (bad s n) ≤ 126/253 := by
  obtain ⟨N,m,t,hn,hm,a,b⟩ := marks h L
  have bill (x : Ω) : (m:ℝ) ≤ s.before N x := by
    obtain ⟨z,proof⟩ := stop N x
    exact excludes (heavy h z hn hm a) proof
  have bound := integral_mono (μ:=μ) (integrable_const (m:ℝ)) (s.startInt N) bill
  rw [integral_const,probReal_univ,one_smul] at bound
  have e := until_time s N
  unfold average at e
  have wide : ∑ n ∈ Finset.range L, μ.real (bad s n) ≤
      ∑ n ∈ Finset.range N, μ.real (bad s n) :=
    Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono t) (fun _ _ _ => measureReal_nonneg)
  linarith

include h in
theorem any_bad (stop : Stops s) : μ.real (⋃ n, bad s n) ≤ 126/253 := by
  have series : ∑' n, μ (bad s n) ≠ ⊤ := by
    have ok : Summable (fun n => μ.real (bad s n)) :=
      summable_of_sum_range_le (fun _ => measureReal_nonneg) (few h s stop)
    simpa only [measureReal_def, ENNReal.ofReal_toReal (measure_ne_top _ _)] using
      ok.tsum_ofReal_ne_top
  apply (ENNReal.toReal_mono series (measure_iUnion_le (bad s))).trans
  rw [ENNReal.tsum_toReal_eq (fun _ => measure_ne_top _ _)]
  exact Real.tsum_le_of_sum_range_le (fun _ => measureReal_nonneg) (few h s stop)

def ready (s : Bills μ k C) (x : Ω) :=
  ∀ n, s.paid x + s.after n x = s.before (n+1) x

omit [IsProbabilityMeasure μ] in
theorem certainly {x : Ω} (notBad : x ∉ ⋃ n, bad s n) : ready s x := by
  intro n
  have g : x ∉ bad s n := fun a => notBad (Set.mem_iUnion.mpr ⟨n,a⟩)
  change ¬ 1 ≤ (s.paid x : ℝ)+s.after n x-s.before (n+1) x at g
  have b : (s.paid x:ℝ)+s.after n x < s.before (n+1) x + 1 := by linarith
  have same : s.paid x+s.after n x < s.before (n+1) x+1 := by exact_mod_cast b
  exact le_antisymm (Nat.le_of_lt_succ same) (s.step n x)

include h in
theorem both (t : Bills μ k G) (one : Stops s) (two : Stops t) :
    1/253 ≤ μ.real {x | ready s x ∧ ready t x} := by
  let u := {x | ready s x ∧ ready t x}
  let v := ⋃ n, bad s n
  let w := ⋃ n, bad t n
  have e : u ∪ (v ∪ w) = Set.univ := by
    apply Set.eq_univ_of_forall
    intro x
    by_cases test : x ∈ v ∪ w
    · exact .inr test
    · exact .inl ⟨certainly s (fun g => test (.inl g)),certainly t (fun g => test (.inr g))⟩
  have join := measureReal_union_le (μ:=μ) u (v ∪ w)
  rw [e,probReal_univ] at join
  have cap : μ.real v ≤ 126/253 := any_bad h s one
  have cap' : μ.real w ≤ 126/253 := any_bad h t two
  change 1/253 ≤ μ.real u
  linarith [measureReal_union_le (μ:=μ) v w]

#print axioms marks
#print axioms few
#print axioms any_bad
#print axioms both
end D0.Far
