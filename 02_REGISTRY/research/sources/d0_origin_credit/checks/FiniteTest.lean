import LateBudget

/-!
A single physical comparison controls the untruncated mean price.
No infinite family of experiments or integrable clock is assumed here.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {s : Run D Ω} {p r k : ℝ}
  {Y : Ω → Ω} {d L : ℕ} {a : Stream d Ω} {c : Ω → ℝ}
  [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {P : VerificationProtocol}

theorem from_below {f : Ω → ℝ} {B : ℝ} (meas : Measurable f) (pos : ∀ x, 0 ≤ f x)
    (all : ∀ w, Integrable w μ → w ≤ f → (∫ y, w y ∂μ) ≤ B) : Integrable f μ := by
  let g (n : ℕ) (y : Ω) := min (f y) (n:ℝ)
  have m (n : ℕ) : Measurable (g n) := meas.min measurable_const
  have nn (n : ℕ) (y : Ω) : 0 ≤ g n y := le_min (pos y) (Nat.cast_nonneg _)
  have i (n : ℕ) : Integrable (g n) μ := by
    apply Integrable.of_bound (m n).aestronglyMeasurable n
    exact ae_of_all _ (fun y => by rw [Real.norm_eq_abs,abs_of_nonneg (nn n y)]; exact min_le_right _ _)
  let u (n : ℕ) (y : Ω) := ENNReal.ofReal (g n y)
  have up : Monotone u := by
    intro n l le x
    exact ENNReal.ofReal_le_ofReal (min_le_min le_rfl (Nat.cast_le.mpr le))
  have sup : (fun y => ENNReal.ofReal (f y)) = fun y => ⨆ n, u n y := by
    funext y
    obtain ⟨n,big⟩ := exists_nat_gt (f y)
    apply le_antisymm
    · apply le_iSup_of_le n
      simp only [u,g,min_eq_left big.le,le_refl]
    · exact iSup_le fun j => ENNReal.ofReal_le_ofReal (min_le_left _ _)
  refine ⟨meas.aestronglyMeasurable,(hasFiniteIntegral_iff_ofReal (ae_of_all μ pos)).mpr ?_⟩
  rw [sup,lintegral_iSup (f:=u) (fun n => (m n).ennreal_ofReal) up]
  refine lt_of_le_of_lt (iSup_le fun n => ?_) (ENNReal.ofReal_lt_top (r:=B))
  unfold u
  rw [← ofReal_integral_eq_lintegral_ofReal (i n) (ae_of_all _ (nn n))]
  exact ENNReal.ofReal_le_ofReal (all _ (i n) (fun _ => min_le_left _ _))

theorem by_stops (h : Scale p r k)
    (v : Signal s Y μ) (same : a.jump = Y^[d]) (hd : 0 < d) (hi : 0 < L)
    (stops : ∀ᵐ x ∂μ, ∃ n > 0, s.priceAt x 0 (d*steps L*n) + 1/2 <
      chunk (Y^[d*steps L]) (delayed a c L) n x) (int : Integrable c μ) :
    Integrable (starting s) μ ∧ k ≤ (∫ y, starting s y ∂μ) ∧
      (d*steps L:ℕ) * (∫ y, starting s y ∂μ) ≤ ∫ y, c y ∂μ := by
  let N := d*steps L
  let T := Y^[N]
  let b := delayed a c L
  have time : (a.send L).T = T := by
    unfold Stream.send T N
    simp only [same,Function.iterate_mul]
  have stable : MeasurePreserving T μ μ := v.stable.iterate _
  have bi : Integrable b μ := by
    unfold b delayed
    rw [time]
    exact ((stable.iterate 2).integrable_comp int.1).mpr int
  have sameMean : (∫ y, b y ∂μ) = ∫ y, c y ∂μ := by
    unfold b delayed
    rw [time]
    exact shift (stable.iterate 2) int
  have bound (w : Ω → ℝ) (wi : Integrable w μ) (low : w ≤ starting s) :
      (N:ℝ) * (∫ y, w y ∂μ) ≤ ∫ y, c y ∂μ := by
    obtain ⟨integral,eq⟩ := chunk_int v.stable wi N
    let f := fun y => chunk Y w N y - b y
    have stops : ∀ᵐ y ∂μ, ∃ l, chunk T f l y < 0 := by
      filter_upwards [stops] with y event
      obtain ⟨n,_,pay⟩ := event
      have used : chunk Y w (N*n) y ≤ s.priceAt y 0 (N*n) := by
        rw [v.prices]
        simp only [zero_add,chunk]
        exact Finset.sum_le_sum fun j _ => low _
      refine ⟨n,?_⟩
      change (∑ j ∈ Finset.range n, (chunk Y w N (T^[j] y) - b (T^[j] y))) < 0
      unfold T
      rw [Finset.sum_sub_distrib,D0.Bias.concatenate]
      change s.priceAt y 0 (N*n) + 1/2 < ∑ j ∈ Finset.range n, b (T^[j] y) at pay
      linarith
    have result := exposed stable (integral.sub bi) stops
    rw [integral_sub' integral bi,eq,sameMean] at result
    exact sub_nonpos.mp result
  have ni : 0 < (N:ℝ) := Nat.cast_pos.mpr (hi.trans_le (blocks hd hi))
  have paid : Integrable (starting s) μ :=
    from_below (B:=(∫ y, c y ∂μ)/N) v.obs (fun _ => Nat.cast_nonneg _)
      (fun w wi low => (le_div_iff₀ ni).mpr (by rw [mul_comm]; exact bound w wi low))
  have yes : ∀ᵐ x ∂μ, repeats s 0 Y (fun _ => 1) (starting s) x := by
    refine ae_of_all _ (fun x => ⟨0,fun M => ⟨M,le_rfl,_,Competition.paid s x 0 _,?_⟩⟩)
    simp [v.prices,chunk]
  have lower := no_mean_saving h v.tests v.stable (integrable_const _) paid yes
  exact ⟨paid,by simpa using lower,bound _ paid le_rfl⟩

theorem single_test (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (same : a.jump = Y^[d]) (hd : 0 < d) (hi : 0 < L)
    (ok : usable s a μ P k c L) (int : Integrable c μ) :
    Integrable (starting s) μ ∧ k ≤ (∫ y, starting s y ∂μ) ∧
      (d*steps L:ℕ) * (∫ y, starting s y ∂μ) ≤ ∫ y, c y ∂μ :=
  by_stops h v same hd hi (breaks h V v same hd hi ok) int

#print axioms D0.Origin.Competition.from_below
#print axioms D0.Origin.Competition.by_stops
#print axioms D0.Origin.Competition.single_test
end D0.Origin.Competition
