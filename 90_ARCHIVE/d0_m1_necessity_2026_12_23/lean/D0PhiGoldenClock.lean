import D0PhiGoldenBill

/-!
Classify the clock that measures the golden coordinate itself, on
the complete unconditioned binary tower. The counter and its aperture
are fixed before the input. Passing the probes does not involve the
equations. The equation here is the one-component implication test.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test Filter Topology
noncomputable section

def goldenClock : Family where
  Tape := Path
  Field := ℝ
  issued x := ∀ k i sign, safe (measureAt (inputAt x k) k i sign)
    (meterPlan (inputAt x k) k i sign)
  liftCandidate _ := True
  tends x d := Tendsto (stamped x) atTop (𝓝 d)
  curved := growing.curved
  equation := growing.equation
  extraCopies _ k := k
  question x k _ i s := measureAt (inputAt x k) k i s
  stage x k := billStage (inputAt x k) k

theorem golden_returns (x : Path) : goldenClock.issued x :=
  fun k i s => every_return _ k i s

theorem golden_admission : goldenClock.Admission :=
  ⟨fun _ _ k _ i s => every_possible _ k i s,fun x _ _ => golden_returns x⟩

theorem golden_work : goldenClock.Work := by
  refine ⟨fun x k => always_charged.positive (inputAt x k) k,
    fun x k => always_charged.right (inputAt x k) k,?_⟩
  intro x
  change Tendsto (fun k => (1+‖(billStage (inputAt x k) k).lift‖) *
    ‖(billStage (inputAt x k) k).normalized - (billStage (inputAt x k) k).pull‖)
    atTop (𝓝 0)
  simpa only [calibrated_meter,sub_self,norm_zero,mul_zero] using
    (show Tendsto (fun _ : ℕ => (0:ℝ)) atTop (𝓝 0) from tendsto_const_nhds)

theorem gold_forward (x : Path) (d : ℝ) (tx : goldenClock.tends x d)
    (small : Tendsto (fun k => ‖(goldenClock.stage x k).source‖) atTop (𝓝 0)) :
    goldenClock.solves d := by
  have v : Tendsto (fun k => |stamped x k|) atTop (𝓝 0) := by
    apply squeeze_zero (fun _ => abs_nonneg _) _ small
    intro k
    change _ ≤ ‖component (-lower (inputAt x k) (bits k))‖
    rw [input_exact]
    simpa using (component (-stamped x k)).le_opNorm (fun _ => 1)
  change Tendsto (stamped x) atTop (𝓝 d) at tx
  exact (zero_equations d).mpr (abs_eq_zero.mp (tendsto_nhds_unique tx.abs v))

theorem gold_stationary (x : Path) :
    goldenClock.stationary x ↔ goldPrice x = 0 := by
  constructor
  · intro h
    exact (zero_equations _).mp (gold_forward x _ (stamped_limit x)
      (goldenClock.recoverSource golden_work x h))
  · intro h
    have z (k : ℕ) : stamped x k = 0 :=
      le_antisymm ((stamp_estimate _ _).2.1.trans h.le) (stamp_estimate _ _).1
    have e (k : ℕ) : (billStage (inputAt x k) k).normalized = 0 := by
      rw [golden_calibration,z,neg_zero,(component_zero _).mpr rfl]
      rfl
    change Tendsto (fun k => (1 + ‖(billStage (inputAt x k) k).lift‖) *
      ‖(billStage (inputAt x k) k).normalized‖) atTop (𝓝 0)
    simp only [e,norm_zero,mul_zero]
    exact tendsto_const_nhds

variable (b : Grouping)

def goldenGuards : Blocks goldenClock where
  zone _ k _ := b.zone k
  near x k i := group_local b (inputAt x k) k i.2.1 i.2.2

def goldTest := atOrigin (goldenGuards b)

theorem golden_permission (x : Path) :
    (goldTest b).issued x ↔ ∀ k, stamp x k ≤ roomLeft b k := by
  constructor
  · intro h k
    rw [← input_count]
    exact (room_test b _ k 0 true).mp (h k (0,0,true)) rfl
  · intro h k i
    exact (room_test b _ k i.2.1 i.2.2).mpr (fun _ => (input_count _ _).le.trans (h k))

theorem low_accepted (x : Path) (low : ∀ k, goldPrice x < aperture b k) :
    (goldTest b).issued x := by
  apply (golden_permission _ _).mpr
  intro k
  have e := (stamp_estimate x k).2.1.trans_lt (low k)
  rw [aperture,stamped,div_lt_div_iff_of_pos_right
    (show (0:ℝ) < copies k by exact_mod_cast copies_positive k)] at e
  exact Nat.le_of_lt_succ (by exact_mod_cast e)

theorem gold_test_iff :
    (∀ x, (goldTest b).issued x → (goldTest b).stationary x) ↔ fine b := by
  constructor
  · intro stable
    by_contra bad
    unfold fine at bad
    push Not at bad
    obtain ⟨ε,pos,bound⟩ := bad
    obtain ⟨r,h⟩ := ((tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2).eventually
      (gt_mem_nhds pos)).exists
    have ok := low_accepted b (goldenTail r) (fun k => by
      rw [late_value]
      exact h.trans_le (bound k))
    have impossible := (gold_stationary _).mp (stable _ ok)
    rw [late_value] at impossible
    exact (pow_pos p_pos r).ne' impossible
  · intro limit x ok
    apply (gold_stationary _).mpr
    apply le_antisymm _ ((stamp_estimate x 0).1.trans (stamp_estimate x 0).2.1)
    by_contra! pos
    obtain ⟨n,start⟩ := eventually_atTop.mp
      ((stamped_limit x).eventually (lt_mem_nhds (show goldPrice x/2 < goldPrice x by linarith)))
    obtain ⟨k,late,u⟩ := (arb_late b).mp limit n _ (half_pos pos)
    have small : stamped x k ≤ aperture b k := by
      rw [stamped,aperture]
      exact div_le_div_of_nonneg_right
        (le_add_of_le_of_nonneg (by exact_mod_cast (golden_permission b x).mp ok k) (by norm_num))
        (by positivity)
    exact (start k late).not_ge (small.trans u.le)

theorem golden_classification :
    (goldTest b).Admission ∧ (goldTest b).Work ∧
    ((goldTest b).Limits ↔ fine b) ∧ ((goldTest b).Conclusion ↔ fine b) := by
  have a := origin_admission (goldenGuards b)
  have w : (goldTest b).Work :=
    ⟨golden_work.positive,golden_work.right,golden_work.residual⟩
  have necessary : (goldTest b).Conclusion → fine b :=
    fun g => (gold_test_iff b).mp g.2.1
  have forward (l : (goldTest b).Limits) := (goldTest b).sameFamily l a w
  have enough (h : fine b) : (goldTest b).Limits := by
    refine ⟨⟨(0:ℝ),mixed_ne (false,false),(zero_equations 0).mpr rfl⟩,?_,?_,gold_forward,?_⟩
    · refine ⟨goldenTail 0,goldPrice (goldenTail 0),stamped_limit _,?_⟩
      change ¬growing.solves (goldPrice (goldenTail 0))
      rw [zero_equations,late_value]
      simp
    · intro x bound
      have ok := ((goldTest b).capacity x).mpr bound
      exact ((goldTest b).transfer w x).mp
        ((gold_test_iff b).mpr h x (a.allowed x trivial ok))
    · intro d sol
      have e := (zero_equations d).mp sol
      have ok := low_accepted b plainPath (fun k => all_plain.trans_lt (aperture_pos b k))
      refine ⟨plainPath,trivial,?_,((goldTest b).capacity _).mp (a.required _ ok)⟩
      have hit : goldPrice plainPath = d := all_plain.trans e.symm
      rw [← hit]
      exact stamped_limit _
  exact ⟨a,w,⟨necessary ∘ forward,enough⟩,⟨necessary,forward ∘ enough⟩⟩

end
end D0.PhiTest
