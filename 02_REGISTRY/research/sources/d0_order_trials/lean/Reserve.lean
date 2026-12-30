import LocalMoves
import Demo

/-!
The reserve in (58) uses the cheapest admissible offers, including
competing action lists. An observed prefix gives a different supremum.
The discrepancy is monotone on a paid trajectory. Its total possible
loss is at most two ticks. The equal-mean test concerns the observed
one-step residual only. No optimality or integrability is postulated.
-/
noncomputable section
namespace D0.Bias.Offers
open D0.Stationary D0.Far D0.ScenePrice D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter

variable {Ω : Type} {D : ProspectiveDynamics} {s : Run D Ω} {p r k : ℝ}

def reserve (s : Run D Ω) (k : ℝ) (i : ℕ) (x : Ω) :=
  ⨆ n : ℕ, k*n - (s.quote i n x : ℝ)

def slack (s : Run D Ω) (k : ℝ) (i : ℕ) (x : Ω) :=
  (s.spent i x : ℝ) - k + reserve s k i x - reserve s k (i+1) x

variable (h : Scale p r k) (replay : s.Replay)
include h replay

theorem quote_floor (i n : ℕ) (x : Ω) : k*n - 2 ≤ (s.quote i n x : ℝ) := by
  obtain ⟨w,ok,g,e⟩ := s.quoted i n x
  exact (s.receipt_floor h replay i n x w ok g).trans e.le

theorem above (i n : ℕ) (x : Ω) : k*n - (s.quote i n x : ℝ) ≤ reserve s k i x := by
  have b : BddAbove (Set.range fun n : ℕ => k*n - (s.quote i n x : ℝ)) := by
    refine ⟨2,?_⟩
    rintro _ ⟨m,rfl⟩
    linarith [quote_floor h replay i m x]
  exact le_ciSup b n

theorem upper (i : ℕ) (x : Ω) : reserve s k i x ≤ 2 := by
  apply ciSup_le
  intro n
  linarith [quote_floor h replay i n x]

theorem nonnegative (i : ℕ) (x : Ω) : 0 ≤ slack s k i x := by
  have e : reserve s k (i+1) x ≤ (s.spent i x : ℝ) - k + reserve s k i x := by
    apply ciSup_le
    intro n
    have a := above h replay i (n+1) x
    have b : (s.quote i (n+1) x : ℝ) ≤ (s.spent i x:ℝ) + (s.quote (i+1) n x:ℝ) := by
      exact_mod_cast s.join i n x
    push_cast at a
    linarith
  exact sub_nonneg.mpr e

omit h replay in
theorem account (x : Ω) (i n : ℕ) :
    (∑ j ∈ Finset.range n, slack s k (i+j) x) =
      s.priceAt x i n - k*n + reserve s k i x - reserve s k (i+n) x := by
  induction n with
  | zero =>
    simp [Run.priceAt,s.sum]
  | succ n ih =>
    rw [Finset.sum_range_succ,ih,s.chain,first,slack,Nat.cast_add,Nat.cast_one,
      ← Nat.add_assoc]
    ring

/-- Even without stationarity of offers, a terminal reserve and the
accumulated nonnegative residual strictly below one force optimality. -/
theorem paid_optimal (x : Ω) (i n : ℕ)
    (small : reserve s k (i+n) x + ∑ j ∈ Finset.range n, slack s k (i+j) x < 1) :
    s.HasRun x i n := by
  rw [account] at small
  have tight : s.priceAt x i n < (s.quote i n x:ℝ)+1 := by
    linarith [above h replay i n x]
  obtain ⟨a,paid⟩ := s.clock i x _ (s.observed i n x).1
  have le : s.priceAt x i n ≤ (s.quote i n x:ℝ) := by
    unfold Run.priceAt at tight ⊢
    rw [paid] at tight ⊢
    exact_mod_cast Nat.le_of_lt_succ (by exact_mod_cast tight : a < s.quote i n x + 1)
  exact ⟨s.actual (le.antisymm (s.covers x i n)),rfl,rfl,rfl⟩

/-- A fresh zone-c order allows 178 for 28. With a seven-tick
first step, no offer reserve at the next cut can absorb that saving. -/
theorem first_loss (x : Ω) (bill : s.spent 0 x = 7)
    (menu : s.quote 0 28 x ≤ 178) : 2/125 < slack s k 0 x := by
  have m : (s.quote 0 28 x:ℝ) ≤ 178 := by exact_mod_cast menu
  have a := above h replay 0 28 x
  have u := upper h replay 1 x
  unfold slack
  rw [bill]
  norm_num at a ⊢
  linarith [(D0.Far.bounds h).1]

open D0.Meter in
omit h replay in
theorem available :
    ∃ w, device.executable (fresh z) w ∧
      28 ≤ (device.run (fresh z) w).depth ∧ device.totalPrice (fresh z) w ≤ 178 := by
  have cell : price Zone.c 28 ≤ 178 := by
    apply minimal
    norm_num [entries,D0.Fourteen.counts]
  have path : request (walk z x) 28 := fun t _ => walks (by intro e; cases e) t
  obtain ⟨ok,b⟩ := live (begins z) (v:=walk z x) rfl path
  refine ⟨_,ok,le_of_eq b.count.symm,?_⟩
  rw [cost_fresh (q:=fresh z) (v:=walk z x) rfl path rfl rfl]
  exact_mod_cast cell

#print axioms paid_optimal
#print axioms first_loss
#print axioms available
omit replay
variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {Y : Ω → Ω} {P : VerificationProtocol}
  (v : Signal s Y μ)
include v

def extra (s : Run D Ω) (k : ℝ) (Y : Ω → Ω) (i : ℕ) (x : Ω) :=
  reserve s k i x - carry s k (Y^[i] x)

omit [IsProbabilityMeasure μ] in
theorem extra_bounds (i : ℕ) (x : Ω) : 0 ≤ extra s k Y i x ∧ extra s k Y i x ≤ 2 := by
  have lo : carry s k (Y^[i] x) ≤ reserve s k i x := by
    apply ciSup_le
    intro n
    rw [v.later]
    exact (sub_le_sub_left (s.covers x i n) _).trans (above h v.tests i n x)
  exact ⟨sub_nonneg.mpr lo, (sub_le_self _ (v.band h _).1).trans (upper h v.tests i x)⟩

variable (V : VerificationContract P) (tests : Probes s μ P r k Y)
include V tests

theorem difference : ∀ᵐ x ∂μ, ∀ i n : ℕ,
    (∑ j ∈ Finset.range n, slack s k (i+j) x) = extra s k Y i x - extra s k Y (i+n) x := by
  filter_upwards [v.all h V tests] with x e
  intro i n
  rw [account,e,extra,extra]
  ring

theorem budget : ∀ᵐ x ∂μ, ∀ i n : ℕ, (∑ j ∈ Finset.range n, slack s k (i+j) x) ≤ 2 := by
  filter_upwards [difference h v V tests] with x e
  intro i n
  rw [e]
  exact (sub_le_self _ (extra_bounds h v (i+n) x).1).trans (extra_bounds h v i x).2

/-- It suffices to keep the mean of one observable fixed. For
stationary residuals this follows once integrability is known. -/
theorem integrable (meas : ∀ i, Measurable (slack s k i)) (i : ℕ) :
    Integrable (slack s k i) μ := by
  apply Integrable.of_bound (meas i).aestronglyMeasurable 2
  filter_upwards [budget h v V tests] with x e
  rw [Real.norm_eq_abs, abs_of_nonneg (nonnegative h v.tests i x)]
  simpa using e i 1

theorem vanishes (meas : ∀ i, Measurable (slack s k i))
    (stable : ∀ i, (∫ x, slack s k i x ∂μ) = ∫ x, slack s k 0 x ∂μ) :
    ∀ᵐ x ∂μ, ∀ i, slack s k i x = 0 := by
  have bill := integrable h v V tests meas
  have bound (n : ℕ) : n * (∫ x, slack s k 0 x ∂μ) ≤ 2 := by
    have ok : ∀ j ∈ Finset.range n, Integrable (slack s k j) μ := fun j _ => bill j
    have le := integral_mono_ae (integrable_finsetSum _ ok) (integrable_const (2:ℝ))
      (show ∀ᵐ x ∂μ, (∑ j ∈ Finset.range n, slack s k j x) ≤ (2:ℝ) from by
        filter_upwards [budget h v V tests] with x a
        simpa only [zero_add] using a 0 n)
    rw [integral_finsetSum _ ok,integral_const,probReal_univ,one_smul] at le
    simpa only [stable,Finset.sum_const,Finset.card_range,nsmul_eq_mul] using le
  have top : (∫ x, slack s k 0 x ∂μ) ≤ 0 := by
    by_contra! pos
    obtain ⟨n,high⟩ := exists_nat_gt (2 / ∫ x, slack s k 0 x ∂μ)
    exact ((div_lt_iff₀ pos).mp high).not_ge (bound n)
  apply ae_all_iff.mpr
  intro i
  have le : (fun _ : Ω => (0:ℝ)) ≤ᵐ[μ] slack s k i :=
    ae_of_all _ (nonnegative h v.tests i)
  have nil : Integrable (fun _ : Ω => (0:ℝ)) μ := integrable_const _
  have eq := (integral_eq_iff_of_ae_le nil (bill i) le).mp
    (le_antisymm (integral_mono_ae nil (bill i) le)
      (by rw [stable i,integral_zero]; exact top))
  exact eq.symm

/-- Formula (59) with exactly the offer potential of (58). -/
theorem clock (meas : ∀ i, Measurable (slack s k i))
    (stable : ∀ i, (∫ x, slack s k i x ∂μ) = ∫ x, slack s k 0 x ∂μ) :
    ∀ᵐ x ∂μ, ∀ i n, s.priceAt x i n =
      k*n + reserve s k (i+n) x - reserve s k i x := by
  filter_upwards [vanishes h v V tests meas stable] with x eq
  intro i n
  have acc := account (s:=s) (k:=k) x i n
  simp only [eq,Finset.sum_const_zero] at acc
  linarith

#print axioms integrable
#print axioms vanishes
#print axioms clock
#print axioms quote_floor
#print axioms above
#print axioms nonnegative
#print axioms account
#print axioms extra_bounds
#print axioms difference
#print axioms budget
end D0.Bias.Offers
