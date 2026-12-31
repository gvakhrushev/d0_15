import NetTime

/-!
One real bound fixes the clock. Before assuming stationarity we already
obtain arbitrarily late actual near-minima against every admissible rival.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} [IsProbabilityMeasure ν] {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {P : VerificationProtocol} {D : ProspectiveDynamics}
  {x : Run D Ω} {Y : Ω → Ω} {p r k : ℝ} {C : ℕ → ℕ → Prop} {W : ℕ → ℕ → ℝ}

def dilutes (C : ℕ → ℕ → Prop) (W : ℕ → ℕ → ℝ) :=
  ∀ m : ℕ, ∃ d L, 0 < d ∧ 0 < L ∧ C d L ∧ (m:ℝ)*(1+W d L) < (d*steps L:ℕ)

def passes (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) (C : ℕ → ℕ → Prop) (W : ℕ → ℕ → ℝ) :=
  ∀ d L, 0 < d → 0 < L → C d L → test x H P ν draw d L (W d L)

/-- No shift on Ω. The decision may be very late and depend on the record.
The same N is good against *all* admissible replacements at that depth. -/
theorem cofinal (h : Scale p r k) (V : VerificationContract P) (old : x.Replay)
    (nn : ∀ d L, 0 ≤ W d L) (small : dilutes C W) (live : passes x H P ν draw C W) :
    ∀ᵐ y ∂μ, ∀ M : ℕ, ∀ ε : ℝ, 0 < ε → ∃ N > M, ∀ b, makes x y 0 N b →
      x.priceAt y 0 N < b + ε*N := by
  choose d L hd hl member cap using small
  have check : ∀ᵐ y ∂μ, ∀ m : ℕ, ∃ n > 0,
      x.priceAt y 0 (d m*steps (L m)*n) + 1/2 <
        (k*(d m*steps (L m):ℕ)+79/10+W (d m) (L m))*n :=
    ae_all_iff.mpr fun m => event h V old (hd m) (hl m) (live _ _ (hd m) (hl m) (member m))
  filter_upwards [check] with y each
  intro M ε positive
  obtain ⟨j,hi⟩ := exists_nat_gt (10/ε)
  let m := j+M
  let N := d m*steps (L m)
  have fee := nn (d m) (L m)
  have le : (m:ℝ) < N :=
    lt_of_le_of_lt (by nlinarith [Nat.cast_nonneg (α:=ℝ) m]) (cap m)
  obtain ⟨n,more,cheap⟩ := each m
  have ne : m < N := by exact_mod_cast le
  have long : M < N*n :=
    (show M < N by unfold m at ne; omega).trans_le (Nat.le_mul_of_pos_right _ more)
  refine ⟨N*n,long,fun b ok => ?_⟩
  have low := Competition.floor h old (Nat.lt_of_le_of_lt (Nat.zero_le _) long) ok
  have large : (10:ℝ) < ε*m := by
    have goal := (div_lt_iff₀ positive).mp hi
    rw [Nat.cast_add]; nlinarith [Nat.cast_nonneg (α:=ℝ) M]
  have room : 10*(1+W (d m) (L m)) < ε*N :=
    (mul_lt_mul_of_pos_right large (by linarith)).trans
      (by rw [mul_assoc]; exact mul_lt_mul_of_pos_left (cap m) positive)
  have bound := mul_lt_mul_of_pos_right room (Nat.cast_pos (α:=ℝ) |>.mpr more)
  have size : (1:ℝ) ≤ n := by exact_mod_cast more
  rw [Nat.cast_mul N n] at low ⊢
  change x.priceAt y 0 (N*n) + 1/2 < (k*(N:ℝ)+79/10+W (d m) (L m))*n at cheap
  linarith [mul_nonneg fee (Nat.cast_nonneg (α:=ℝ) n)]

variable [IsProbabilityMeasure μ]

theorem equality (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (nn : ∀ d L, 0 ≤ W d L) (small : dilutes C W) (live : passes x H P ν draw C W) :
    Integrable (starting x) μ ∧ (∫ y, starting x y ∂μ) = k := by
  obtain ⟨d,L,hd,hl,member,_⟩ := small 0
  obtain ⟨i,low,_⟩ := loss h V one hd hl (live _ _ hd hl member)
  refine ⟨i,le_antisymm ?_ low⟩
  by_contra! high
  let ε := (∫ y, starting x y ∂μ) - k
  have pos : 0 < ε := sub_pos.mpr high
  obtain ⟨m,large⟩ := exists_nat_gt (8/ε)
  obtain ⟨d,L,hd,hl,member,cap⟩ := small m
  have a := (loss h V one hd hl (live _ _ hd hl member)).2.2
  have b : (8:ℝ) < ε*m := by rw [mul_comm]; exact (div_lt_iff₀ pos).mp large
  have c := mul_lt_mul_of_pos_right b (show 0 < 1+W d L by linarith [nn d L])
  have e := mul_lt_mul_of_pos_left cap pos
  dsimp only [ε] at c e
  linarith [nn d L,mul_nonneg (Nat.cast_nonneg (α:=ℝ) L)
    (measureReal_nonneg (μ:=μ) (s:=OneReader.reduced (H.frame d) z L))]

theorem clock_from_carry (v : Signal x Y μ)
    (ci : Integrable (D0.Bias.carry x k) μ) (due_le : ∀ y, due x k Y y ≤ starting x y)
    (int : Integrable (starting x) μ)
    (eq : (∫ y, starting x y ∂μ) = k) : ∀ᵐ y ∂μ, Work.Clock x k Y y := by
  have iy : Integrable (fun y => D0.Bias.carry x k (Y y)) μ :=
    (v.stable.integrable_comp ci.1).mpr ci
  have j : Integrable (fun y => k+D0.Bias.carry x k (Y y)) μ := (integrable_const _).add iy
  have before : due x k Y =ᵐ[μ] starting x := by
    apply (integral_eq_iff_of_ae_le (j.sub ci) int (ae_of_all _ due_le)).mp
    rw [eq,integral_sub' j ci,integral_add (integrable_const k) iy,
      shift v.stable ci,integral_const,probReal_univ,one_smul,add_sub_cancel_right]
  have many : ∀ᵐ y ∂μ, ∀ i : ℕ, starting x (Y^[i] y) = due x k Y (Y^[i] y) :=
    ae_all_iff.mpr fun i => (v.stable.iterate i).quasiMeasurePreserving.ae before.symm
  filter_upwards [many] with y e
  intro i n
  induction n with
  | zero => simp [v.prices]
  | succ n ih =>
    rw [x.chain y i n 1,D0.Bias.first,v.sync,e,due,← Function.iterate_succ_apply' Y (i+n) y,
      ih,Nat.cast_succ,← Nat.add_assoc]
    ring

theorem clock_of_mean (h : Scale p r k) (v : Signal x Y μ) (int : Integrable (starting x) μ)
    (eq : (∫ y, starting x y ∂μ) = k) : ∀ᵐ y ∂μ, Work.Clock x k Y y :=
  clock_from_carry v (v.integral_carry h) (v.subtraction h) int eq

theorem optimal (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (nn : ∀ d L, 0 ≤ W d L) (small : dilutes C W) (live : passes x H P ν draw C W) :
    (∀ᵐ y ∂μ, Work.Clock x k Y y) ∧ Scope.efficient x μ Y ∧
      ∀ i d, (∫ a, rate x i d a ∂μ) = k*d ∧
        IsLeast (achievableMeans x μ Y i d) (∫ a, rate x i d a ∂μ) := by
  obtain ⟨int,eq⟩ := equality h V one nn small live
  have full := clock_of_mean h one.signal int eq
  exact ⟨full,fun _ _ _ => exhausted_at h one.signal full,least_at h one.signal full⟩

#print axioms D0.Origin.Debit.cofinal
#print axioms D0.Origin.Debit.equality
#print axioms D0.Origin.Debit.clock_from_carry
#print axioms D0.Origin.Debit.clock_of_mean
#print axioms D0.Origin.Debit.optimal
end D0.Origin.Debit
