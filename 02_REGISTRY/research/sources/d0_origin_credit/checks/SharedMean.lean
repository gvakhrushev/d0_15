import SharedTrial

/-!
No component tariffs. The test only sees one expenditure and does not
charge the same physical opening twice. Infer the 2*k clock from the
two independently variable orders of the post-record question.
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
variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}
variable [IsProbabilityMeasure μ]

/-- The rival may move work between the two sides and even vary
the purchased lengths. Only the common output question is retained. -/
theorem no_saving (h : Scale p r k) (old : retest x) (stable : MeasurePreserving U μ μ)
    {size : Ω → ℕ} {b : Ω → ℝ} (time : Integrable (fun y => (size y:ℝ)) μ)
    (price : Integrable b μ) (live : ∀ᵐ v ∂μ, repeats x i U size b v) :
    (2*k) * (∫ v, (size v:ℝ) ∂μ) ≤ ∫ v, b v ∂μ :=
  mean_floor (s:=x) (i:=i) stable (B:=32/11) (fun v n _ ok =>
    by linarith [low h old v i n,least ok]) time price live

variable {extra : ℕ}

theorem loss_at (h : Scale p r k) (one : Instrument x H T) (old : retest x)
    (hd : 0 < d) (hit : firstLoss x H d extra) :
    Integrable (starting x) μ ∧ 2*k ≤ (∫ v, starting x v ∂μ) ∧
    (Calendar.width d:ℝ)*((∫ v, starting x v ∂μ)-2*k) +
      2*d*μ.real (OneReader.reduced (H.frame d) z d) ≤ 79/5 + extra := by
  have bill := OneReader.integrable h hd hd (H.visible d) z
  have hi {f : Ω → ℝ} (cost : Integrable f μ) (le : f ≤ starting x) :
      (Calendar.width d:ℝ)*(∫ v, f v ∂μ) ≤ 2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ) + extra := by
    apply Pool.bound_extra one (fun v n => x.priceAt v 0 n) hit bill cost
    intro v n
    rw [one.signal.prices]
    simp only [chunk,zero_add]
    exact Finset.sum_le_sum fun _ _ => le _
  have pos : 0 < (Calendar.width d:ℝ) := Nat.cast_pos.mpr (Calendar.width_pos hd)
  have int : Integrable (starting x) μ := by
    apply from_below (B:=(2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ)+extra)/(Calendar.width d:ℝ))
      one.signal.obs (fun _ => Nat.cast_nonneg _)
    intro f i le
    rw [le_div_iff₀ pos,mul_comm]
    exact hi i le
  have total := hi int le_rfl
  have actual : ∀ᵐ v ∂μ, repeats x 0 T (fun _ => 1) (starting x) v := by
    refine ae_of_all _ (fun v => ⟨0,fun M => ⟨M,le_rfl,_,Competition.paid x v 0 _,?_⟩⟩)
    simp [one.signal.prices,chunk]
  refine ⟨int,by simpa using no_saving h old one.signal.stable (integrable_const _) int actual,?_⟩
  unfold Calendar.width at total ⊢
  linarith [OneReader.receipt h hd hd z (H.visible d)]

theorem loss (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H T)
    (old : retest x) (hd : 0 < d) (fit : Calendar.fitsAt N w d) (pass : audit x H P N w d) :
    Integrable (starting x) μ ∧ 2*k ≤ (∫ v, starting x v ∂μ) ∧
    (Calendar.width d:ℝ)*((∫ v, starting x v ∂μ)-2*k) +
      2*d*μ.real (OneReader.reduced (H.frame d) z d) ≤ 79/5 :=
  by simpa using loss_at (extra:=0) h one old hd (by simpa [firstLoss] using stops h V old hd fit pass)

theorem exact_of_losses (h : Scale p r k) (one : Instrument x H T)
    (old : retest x) (tests : manyLosses x H extra) :
    Integrable (starting x) μ ∧ (∫ v, starting x v ∂μ) = 2*k ∧ H.Fair := by
  obtain ⟨_,pos,first⟩ := tests 0
  obtain ⟨int,lo,_⟩ := loss_at h one old pos first
  obtain ⟨eq,fair⟩ := Pool.rigid_extra (extra:=extra) h (H:=H) (sub_nonneg.mpr lo) (fun m => by
    obtain ⟨_,big,hit⟩ := tests m
    exact ⟨_,big,(loss_at h one old (Nat.zero_lt_of_lt big) hit).2.2⟩)
  exact ⟨int,sub_eq_zero.mp eq,fair⟩

theorem exact_mean (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H T)
    (old : retest x) (small : Calendar.scales C W) (live : series x H P C W F) :
    Integrable (starting x) μ ∧ (∫ v, starting x v ∂μ) = 2*k ∧ H.Fair :=
  exact_of_losses h one old (losses h V old small live)

#print axioms D0.Origin.SingleBill.no_saving
#print axioms D0.Origin.SingleBill.loss_at
#print axioms D0.Origin.SingleBill.loss
#print axioms D0.Origin.SingleBill.exact_of_losses
#print axioms D0.Origin.SingleBill.exact_mean
end D0.Origin.SingleBill
