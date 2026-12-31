import Reinvestment

/-!
A prospective optimization result for a task fixed before any replies.
Arbitrarily late successful runs sharing the stated aggregate budget
already suffice to exclude an improvement of the mean. The startup
correction, successful horizons, actions and end states may all vary.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {s : Run D Ω} {p r k : ℝ}
  {Y T : Ω → Ω} {i d : ℕ}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol}

/-- Compare against any recurrence of the quoted budgets with the same
preparation. The advertised block lengths need not be constant. Neither
independence nor integrability of the finite initial reserve is assumed. -/
def repeats (s : Run D Ω) (i : ℕ) (T : Ω → Ω) (size : Ω → ℕ) (b : Ω → ℝ) (x : Ω) :=
  ∃ K : ℝ, ∀ M : ℕ, ∃ n ≥ M, ∃ a, makes s x i (∑ j ∈ Finset.range n, size (T^[j] x)) a ∧
    a ≤ K + chunk T b n x

theorem mean_floor {B : ℝ} (stable : MeasurePreserving T μ μ)
    (base : ∀ v n a, makes s v i n a → k*n-B ≤ a)
    {size : Ω → ℕ} {b : Ω → ℝ} (time : Integrable (fun y => (size y:ℝ)) μ)
    (price : Integrable b μ) (live : ∀ᵐ x ∂μ, repeats s i T size b x) :
    k * (∫ y, (size y:ℝ) ∂μ) ≤ ∫ y, b y ∂μ := by
  by_contra! better
  let ε := (k * (∫ y, (size y:ℝ) ∂μ) - ∫ y, b y ∂μ)/2
  have pos : 0 < ε := by unfold ε; linarith
  let g := fun y => k * (size y:ℝ) - b y - ε
  have ig : Integrable g μ := ((time.const_mul k).sub price).sub (integrable_const _)
  have stop : ∀ᵐ x ∂μ, ∃ n : ℕ, ∑ j ∈ Finset.range n, g (T^[j] x) < 0 := by
    filter_upwards [live] with x ok
    obtain ⟨K,issued⟩ := ok
    obtain ⟨M,high⟩ := exists_nat_gt ((K+B)/ε)
    obtain ⟨n,le,a,success,budget⟩ := issued M
    have lo := base x _ _ success
    have hi := (div_lt_iff₀ pos).mp (high.trans_le (Nat.cast_le.mpr le))
    refine ⟨n,?_⟩
    simp only [g,Finset.sum_sub_distrib,← Finset.mul_sum,Finset.sum_const,
      Finset.card_range,nsmul_eq_mul]
    rw [Nat.cast_sum] at lo
    unfold chunk at budget
    linarith only [lo,hi,budget]
  have no := D0.Bias.exposed stable ig stop
  unfold g at no
  have ix : Integrable (fun y => k * (size y:ℝ) - b y) μ := (time.const_mul k).sub price
  rw [integral_sub ix (integrable_const ε),
    integral_const,probReal_univ,one_smul,integral_sub (time.const_mul k) price,
    integral_const_mul] at no
  unfold ε at no
  linarith

theorem no_mean_saving (h : Scale p r k) (replay : s.Replay) (stable : MeasurePreserving T μ μ)
    {size : Ω → ℕ} {b : Ω → ℝ} (time : Integrable (fun y => (size y:ℝ)) μ)
    (price : Integrable b μ) (live : ∀ᵐ x ∂μ, repeats s i T size b x) :
    k * (∫ y, (size y:ℝ) ∂μ) ≤ ∫ y, b y ∂μ :=
  mean_floor (s:=s) (i:=i) stable (B:=2) (by
    rintro x n _ ⟨w,go,win,rfl⟩
    exact s.receipt_floor h replay i n x w go win) time price live

theorem mean_from_carry (v : Signal s Y μ) (valid : Integrable (carry s k) μ)
    (clocks : ∀ᵐ x ∂μ, Work.Clock s k Y x) (i d : ℕ) :
    Integrable (rate s i d) μ ∧ (∫ y, rate s i d y ∂μ) = k*d := by
  have saved (j : ℕ) : Integrable (fun y => D0.Bias.carry s k (Y^[j] y)) μ :=
    ((v.stable.iterate j).integrable_comp valid.1).mpr valid
  have ok := ((integrable_const (k*d)).add (saved (i+d))).sub (saved i)
  have eq : rate s i d =ᵐ[μ] fun y =>
      k*d + D0.Bias.carry s k (Y^[i+d] y) - D0.Bias.carry s k (Y^[i] y) :=
    clocks.mono fun y c => c i d
  refine ⟨ok.congr eq.symm,?_⟩
  have ix : Integrable (fun y => k*d + D0.Bias.carry s k (Y^[i+d] y)) μ :=
    (integrable_const _).add (saved (i+d))
  rw [integral_congr_ae eq,integral_sub ix (saved i),
    integral_add (integrable_const _) (saved _),shift (v.stable.iterate (i+d)) valid,
    shift (v.stable.iterate i) valid,integral_const,probReal_univ,one_smul,add_sub_cancel_right]

theorem mean_at (h : Scale p r k) (v : Signal s Y μ)
    (clocks : ∀ᵐ x ∂μ, Work.Clock s k Y x) (i d : ℕ) :
    Integrable (rate s i d) μ ∧ (∫ y, rate s i d y ∂μ) = k*d :=
  mean_from_carry v (v.integral_carry h) clocks i d

theorem mean_cost (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) (i d : ℕ) :
    Integrable (rate s i d) μ ∧ (∫ y, rate s i d y ∂μ) = k*d :=
  mean_at h v (v.all h V probes) i d

def achievableMeans (s : Run D Ω) (μ : Measure Ω) (Y : Ω → Ω) (i d : ℕ) :=
  {c : ℝ | ∃ b : Ω → ℝ, Integrable b μ ∧ (∀ᵐ y ∂μ, reusable s Y i d b y) ∧
    c = ∫ y, b y ∂μ}

theorem least_from_carry {B : ℝ} (v : Signal s Y μ)
    (base : ∀ v i n a, makes s v i n a → k*n-B ≤ a) (valid : Integrable (carry s k) μ)
    (clocks : ∀ᵐ x ∂μ, Work.Clock s k Y x) (i d : ℕ) :
    (∫ y, rate s i d y ∂μ) = k*d ∧
    IsLeast (achievableMeans s μ Y i d) (∫ y, rate s i d y ∂μ) := by
  obtain ⟨valid,amount⟩ := mean_from_carry v valid clocks i d
  refine ⟨amount,⟨_,valid,ae_of_all _ (at_cost v i d),rfl⟩,?_⟩
  rintro _ ⟨b,price,works,rfl⟩
  have ok : ∀ᵐ y ∂μ, repeats s i (Y^[d]) (fun _ => d) b y := by
    simpa only [repeats,reusable,Finset.sum_const,Finset.card_range,smul_eq_mul,Nat.mul_comm] using works
  have lo := mean_floor (v.stable.iterate d) (fun u => base u i) (integrable_const _) price ok
  rw [amount]
  simpa only [integral_const,probReal_univ,one_smul] using lo

theorem least_at (h : Scale p r k) (v : Signal s Y μ)
    (clocks : ∀ᵐ x ∂μ, Work.Clock s k Y x) (i d : ℕ) :
    (∫ y, rate s i d y ∂μ) = k*d ∧
    IsLeast (achievableMeans s μ Y i d) (∫ y, rate s i d y ∂μ) :=
  least_from_carry v (B:=2) (by
    rintro x j n _ ⟨w,go,win,rfl⟩
    exact s.receipt_floor h v.tests j n x w go win) (v.integral_carry h) clocks i d

theorem best (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y) (i d : ℕ) :
    (∫ y, rate s i d y ∂μ) = k*d ∧
    IsLeast (achievableMeans s μ Y i d) (∫ y, rate s i d y ∂μ) :=
  least_at h v (v.all h V probes) i d

#print axioms D0.Origin.Competition.mean_floor
#print axioms D0.Origin.Competition.no_mean_saving
#print axioms D0.Origin.Competition.mean_from_carry
#print axioms D0.Origin.Competition.mean_at
#print axioms D0.Origin.Competition.mean_cost
#print axioms D0.Origin.Competition.least_from_carry
#print axioms D0.Origin.Competition.least_at
#print axioms D0.Origin.Competition.best
end D0.Origin.Competition
