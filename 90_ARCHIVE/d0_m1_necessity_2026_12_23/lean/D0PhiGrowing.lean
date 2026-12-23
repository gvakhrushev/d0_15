import D0PhiBill

/-!
One implication model on the growing price records themselves.
The two signs on all 74 channels, including the equal-price channels,
have occupied positive pulse counts. This is a countermodel to logical
necessity, not a construction of the geometric part of Book III.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test Filter Topology
open D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility
noncomputable section

theorem upper_limit (x : Path) : Tendsto (upper x) atTop (𝓝 (priceFraction x)) := by
  have top := (lower_limit x).add (tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num))
  rw [add_zero] at top
  exact top.congr fun n => (by linarith [width_exact x n])

theorem actual_gap (k : ℕ) : priceFraction (after k) = (1/2:ℝ)^bits k := by
  have frontEq : front (bits k) (after k) = front (bits k) (fun _ => false) := by
    funext i
    simp [front,after,i.isLt.not_ge]
  have zero (n : ℕ) : digits (fun _ => false) n = 0 := by
    induction n with
    | zero => rfl
    | succ n ih => simp [digits,ih]
  have h : ∀ n ≥ bits k, upper (after k) n = (1/2:ℝ)^bits k := by
    intro n g
    induction n, g using Nat.le_induction with
    | base =>
      rw [upper,digits_agree _ _ _ frontEq,zero]
      simp
    | succ n e ih =>
      have step : (after k) n = true := by simp [after,e]
      rw [← ih,upper,upper,digits,step,pow_succ]
      simp only [Bool.toNat_true,Nat.cast_add,Nat.cast_one,Nat.cast_mul,Nat.cast_ofNat]
      field_simp
      ring
  exact tendsto_nhds_unique (upper_limit (after k))
    (tendsto_const_nhds.congr' ((eventually_atTop.mpr ⟨bits k,h⟩).mono fun _ g => g.symm))

/-- The exact diameter, computed using only the true raw payment. -/
theorem exact_diameter (k : ℕ) :
    (∀ x y, readPaper x k (0,0,false) = readPaper y k (0,0,false) →
      dist (priceFraction x) (priceFraction y) ≤ (1/2:ℝ)^bits k) ∧
    (∃ x y, readPaper x k (0,0,false) = readPaper y k (0,0,false) ∧
      dist (priceFraction x) (priceFraction y) = (1/2:ℝ)^bits k) := by
  refine ⟨fun x y e => true_width k x y ((same_registration k x y).mp e),
    ⟨fun _ => false,after k,(same_registration _ _ _).mpr (never_perfect k).1,?_⟩⟩
  rw [Real.dist_eq,(all_zero _).mpr (fun _ => rfl),actual_gap,zero_sub,abs_neg,
    abs_of_nonneg (by positivity)]

def growing : Family where
  Tape := Path
  Field := ℝ
  issued x := ∀ k i sign, safe (measureAt x k i sign) (meterPlan x k i sign)
  liftCandidate _ := True
  tends x d := Tendsto (fun k => lower x (bits k)) atTop (𝓝 d)
  curved _ := mixed (false,false) ≠ 0
  equation d i := component (-d) (Pi.single i 1) = 0
  extraCopies _ k := k
  question x k _ i sign := measureAt x k i sign
  stage := billStage

theorem converges (x : Path) : growing.tends x (priceFraction x) :=
  (lower_limit x).comp ruler_grows

theorem always_returns (x : Path) : growing.issued x := every_return x

theorem always_charged : growing.Work := by
  refine ⟨fun _ k => mul_pos (by exact_mod_cast copies_positive k) (gain_pos k),
    fun _ k => right k,?_⟩
  intro x
  change Tendsto (fun k => (1+‖(billStage x k).lift‖) *
    ‖(billStage x k).normalized - (billStage x k).pull‖) atTop (𝓝 0)
  simpa only [calibrated_meter,sub_self,norm_zero,mul_zero] using
    (show Tendsto (fun _ : ℕ => (0:ℝ)) atTop (𝓝 0) from tendsto_const_nhds)

theorem admitted : growing.Admission :=
  ⟨fun x _ k _ i sign => every_possible x k i sign,fun x _ _ => always_returns x⟩

theorem zero_equations (z : ℝ) : growing.solves z ↔ z = 0 := by
  constructor
  · intro h
    have g : component (-z) (Pi.single 0 1) = 0 := h 0
    simpa using g
  · rintro rfl i
    change component (-(0:ℝ)) (Pi.single i 1) = 0
    simp

theorem exactly_stationary (x : Path) :
    growing.stationary x ↔ ∀ n, x n = false := by
  constructor
  · intro st
    have small := growing.recoverSource always_charged x st
    have eval : Tendsto (fun k => |lower x (bits k)|) atTop (𝓝 0) := by
      apply squeeze_zero (fun _ => abs_nonneg _) _ small
      intro k
      let unit : Chart := fun _ => 1
      have bound := (component (-lower x (bits k))).le_opNorm unit
      change _ ≤ ‖component (-lower x (bits k))‖
      simpa [unit] using bound
    have lim := ((lower_limit x).comp ruler_grows).abs
    exact (all_zero x).mp (abs_eq_zero.mp (tendsto_nhds_unique lim eval))
  · intro h
    have z (n : ℕ) : digits x n = 0 := by
      induction n with
      | zero => rfl
      | succ n ih => simp [digits,ih,h]
    have e (k : ℕ) : (billStage x k).normalized = 0 := by
      rw [calibrated_meter,Stage.pull]
      change (component (-lower x (bits k))).comp (D0.M1Test.project k) = 0
      rw [(component_zero _).mpr (by simp [lower,z])]
      rfl
    change Tendsto (fun k => (1 + ‖(billStage x k).lift‖) *
      ‖(billStage x k).normalized‖) atTop (𝓝 0)
    simp only [e,norm_zero,mul_zero]
    exact tendsto_const_nhds

theorem growing_failure :
    VerificationContract protocol ∧
    (∀ line, M1ClassAdmissible (verificationCatalogueSystem protocol) line) ∧
    separates readAll ∧ resolved readAll priceFraction ∧
    (∀ k, ∃ x y, readPaper x k (0,0,false) = readPaper y k (0,0,false) ∧
      dist (priceFraction x) (priceFraction y) = (1/2:ℝ)^bits k) ∧
    growing.Admission ∧ growing.Work ∧
    (∀ x, growing.issued x) ∧ ¬growing.Limits ∧ ¬growing.Conclusion := by
  let t := after 0
  have wrong : ¬growing.solves (priceFraction t) := by
    rw [zero_equations,show t = after 0 from rfl,actual_gap]; positivity
  have bad : ¬growing.Conclusion := fun g =>
    compulsory_refusal g admitted.allowed t _ trivial (converges t) wrong
      (admitted.required t (always_returns t))
  exact ⟨valid,m1_as_verifiability_necessity valid,read_all,actual_resolution,
    fun k => (exact_diameter k).2,admitted,always_charged,always_returns,
    fun lim => bad (growing.sameFamily lim admitted always_charged),bad⟩

end
end D0.PhiTest
