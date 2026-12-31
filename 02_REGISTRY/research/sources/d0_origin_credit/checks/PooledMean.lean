import PooledTrial

/-!
The two physical outlays need not agree, and their integrability is
not an input. Apply the old stopping argument to a lower approximation
to the *sum* and use the two old order floors only after that.
-/
noncomputable section
namespace D0.Origin.Pool
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω : Type} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {p r k : ℝ} {N K w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}

variable [IsProbabilityMeasure μ]

theorem bound_extra {extra : ℕ} (one : Instrument x H T) (paid : Ω → ℕ → ℝ)
    (hit : ∀ᵐ v ∂μ, ∃ n > 0, paid v (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted (H.frame d) z d
        (((H.frame d).send d).turn v j) + (extra:ℝ)*n)
    (bill : Integrable (OneReader.posted (H.frame d) z d) μ)
    {f : Ω → ℝ} (int : Integrable f μ)
    (le : ∀ v n, chunk T f n v ≤ paid v n) :
    (Calendar.width d:ℝ)*(∫ v, f v ∂μ) ≤ 2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ) + extra := by
  let a := H.frame d
  let K := Calendar.width d
  let A := T^[K]
  let c := OneReader.posted a z d
  let b := delayed a c d
  have t : (a.send d).T = A := by
    unfold a Stream.send A K Calendar.width
    simp only [one.time,Function.iterate_mul]
  have stable : MeasurePreserving A μ μ := one.signal.stable.iterate _
  have bi : Integrable b μ := by
    unfold b delayed
    rw [t]
    exact ((stable.iterate 2).integrable_comp bill.1).mpr bill
  have same : (∫ v, b v ∂μ) = ∫ v, c v ∂μ := by
    unfold b delayed
    rw [t]
    exact shift (stable.iterate 2) bill
  obtain ⟨i,eq⟩ := chunk_int one.signal.stable int K
  let loss := fun v => chunk T f K v - 2*b v - (extra:ℝ)
  have negative : ∀ᵐ v ∂μ, ∃ n : ℕ, chunk A loss n v < 0 := by
    filter_upwards [hit] with v q
    obtain ⟨n,_,small⟩ := q
    have spent := le v (K*n)
    have prices : (∑ i ∈ Finset.range n, b (A^[i] v)) =
        ∑ i ∈ Finset.range n, c ((a.send d).turn v i) := by
      rw [← t]
      exact Finset.sum_congr rfl fun j _ => strip a c d j v
    refine ⟨n,?_⟩
    change (∑ j ∈ Finset.range n, (chunk T f K (A^[j] v) - 2*b (A^[j] v) - (extra:ℝ))) < 0
    rw [Finset.sum_sub_distrib,Finset.sum_sub_distrib,← Finset.mul_sum,prices,
      Finset.sum_const,Finset.card_range,nsmul_eq_mul]
    unfold A
    rw [D0.Bias.concatenate]
    change paid v (K*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, c ((a.send d).turn v j) + (extra:ℝ)*n at small
    linarith
  have ci : Integrable (fun _ : Ω => (extra:ℝ)) μ := integrable_const _
  have total := D0.Bias.exposed stable ((i.sub (bi.const_mul 2)).sub ci) negative
  rw [integral_sub' (i.sub (bi.const_mul 2)) ci,integral_sub' i (bi.const_mul 2),
    integral_const_mul,same,eq,integral_const] at total
  simp only [probReal_univ,one_smul] at total
  linarith

theorem bound (one : Instrument x H T) (paid : Ω → ℕ → ℝ)
    (hit : ∀ᵐ v ∂μ, ∃ n > 0, paid v (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted (H.frame d) z d
        (((H.frame d).send d).turn v j))
    (bill : Integrable (OneReader.posted (H.frame d) z d) μ)
    {f : Ω → ℝ} (int : Integrable f μ)
    (le : ∀ v n, chunk T f n v ≤ paid v n) :
    (Calendar.width d:ℝ)*(∫ v, f v ∂μ) ≤ 2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ) := by
  have many := bound_extra (extra:=0) (d:=d) one paid (by simpa using hit) bill int le
  simpa using many


theorem bottom (h : Scale p r k) (v : Signal x T μ) (i : Integrable (starting x) μ) :
    k ≤ ∫ u, starting x u ∂μ := by
  have yes : ∀ᵐ u ∂μ, repeats x 0 T (fun _ => 1) (starting x) u := by
    refine ae_of_all _ (fun u => ⟨0,fun M => ⟨M,le_rfl,_,Competition.paid x u 0 _,?_⟩⟩)
    simp [v.prices,chunk]
  simpa using no_mean_saving h v.tests v.stable (integrable_const _) i yes

theorem loss (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H T) (two : Instrument y H T)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d) (pass : audit x y H P N w d) :
    Integrable (starting x) μ ∧ Integrable (starting y) μ ∧
    k ≤ (∫ v, starting x v ∂μ) ∧ k ≤ (∫ v, starting y v ∂μ) ∧
    (Calendar.width d:ℝ)*((∫ v, starting x v ∂μ)+(∫ v, starting y v ∂μ)-2*k) +
      2*d*μ.real (OneReader.reduced (H.frame d) z d) ≤ 79/5 := by
  have hit := stops h V one.signal.tests two.signal.tests hd fit pass
  have bill := OneReader.integrable h hd hd (H.visible d) z
  have hi {f : Ω → ℝ} (i : Integrable f μ) (le : ∀ v, f v ≤ starting x v + starting y v) :
      (Calendar.width d:ℝ)*(∫ v, f v ∂μ) ≤ 2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ) := by
    apply bound one (fun v n => x.priceAt v 0 n + y.priceAt v 0 n) hit bill i
    intro v n
    rw [one.signal.prices,two.signal.prices,← Finset.sum_add_distrib]
    simp only [chunk,zero_add]
    exact Finset.sum_le_sum fun _ _ => le _
  have pos : 0 < (Calendar.width d:ℝ) := Nat.cast_pos.mpr (Calendar.width_pos hd)
  have ix : Integrable (starting x) μ := by
    apply from_below (B:=2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ)/(Calendar.width d:ℝ))
      one.signal.obs (fun _ => Nat.cast_nonneg _)
    intro f i le
    rw [le_div_iff₀ pos,mul_comm]
    exact hi i fun v => (le v).trans (le_add_of_nonneg_right (Nat.cast_nonneg _))
  have iy : Integrable (starting y) μ := by
    apply from_below (B:=2*(∫ v, OneReader.posted (H.frame d) z d v ∂μ)/(Calendar.width d:ℝ))
      two.signal.obs (fun _ => Nat.cast_nonneg _)
    intro f i le
    rw [le_div_iff₀ pos,mul_comm]
    exact hi i fun v => (le v).trans (le_add_of_nonneg_left (Nat.cast_nonneg _))
  have total := hi (ix.add iy) fun _ => le_rfl
  rw [integral_add' ix iy] at total
  refine ⟨ix,iy,bottom h one.signal ix,bottom h two.signal iy,?_⟩
  unfold Calendar.width at total ⊢
  linarith [OneReader.receipt h hd hd z (H.visible d)]

#print axioms D0.Origin.Pool.bound_extra
#print axioms D0.Origin.Pool.bound
#print axioms D0.Origin.Pool.bottom
#print axioms D0.Origin.Pool.loss
end D0.Origin.Pool
