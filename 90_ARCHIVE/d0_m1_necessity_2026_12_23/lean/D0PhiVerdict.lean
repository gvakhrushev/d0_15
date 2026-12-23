import D0PhiAperture

/-!
Exact classification by the terminal capacities for the monotone binary
counter. Both directions use the same normalized price, including the
gain and the entire original record. Only the physical retention question
varies. Neither the geometric clock nor all microscopic laws are classified.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test Filter Topology
noncomputable section

variable (b : Grouping)

theorem guarded_data : (guarded b).Admission ∧ (guarded b).Work :=
  ⟨origin_admission (guards b),
    ⟨always_charged.positive,always_charged.right,always_charged.residual⟩⟩

theorem zero_from_source (x : Path) {d : ℝ} (tx : growing.tends x d)
    (small : Tendsto (fun k => ‖(growing.stage x k).source‖) atTop (𝓝 0)) :
    growing.solves d := by
  have v : Tendsto (fun k => |lower x (bits k)|) atTop (𝓝 0) := by
    apply squeeze_zero (fun _ => abs_nonneg _) _ small
    intro k
    change _ ≤ ‖component (-lower x (bits k))‖
    simpa using (component (-lower x (bits k))).le_opNorm (fun _ => 1)
  change Tendsto (fun k => lower x (bits k)) atTop (𝓝 d) at tx
  exact (zero_equations d).mpr (abs_eq_zero.mp (tendsto_nhds_unique tx.abs v))

theorem guarded_limits (h : fine b) : (guarded b).Limits := by
  obtain ⟨a,w⟩ := guarded_data b
  refine ⟨⟨(0:ℝ),mixed_ne (false,false),(zero_equations 0).mpr rfl⟩,?_,?_,?_,?_⟩
  · refine ⟨after 0,priceFraction (after 0),converges _,?_⟩
    change ¬growing.solves (priceFraction (after 0))
    rw [zero_equations,actual_gap]
    positivity
  · intro x bound
    have ok := ((guarded b).capacity x).mpr bound
    exact ((guarded b).transfer w x).mp
      ((fine_iff_stationary b).mp h x (a.allowed x trivial ok))
  · intro x d tx small
    exact zero_from_source x tx small
  · intro d sol
    have e := (zero_equations d).mp sol
    let x : Path := fun _ => false
    have live := can_stay b x (fun k => by
      rw [(all_zero x).mpr (fun _ => rfl)]
      exact aperture_pos b k)
    refine ⟨x,trivial,?_,((guarded b).capacity x).mp (a.required x live)⟩
    have eq : priceFraction x = d := ((all_zero x).mpr (fun _ => rfl)).trans e.symm
    rw [← eq]
    exact converges x

theorem full_classification :
    (guarded b).Admission ∧ (guarded b).Work ∧
    ((guarded b).Limits ↔ fine b) ∧ ((guarded b).Conclusion ↔ fine b) := by
  obtain ⟨a,w⟩ := guarded_data b
  have necessary : (guarded b).Conclusion → fine b :=
    fun c => (fine_iff_stationary b).mpr c.2.1
  have forward (l : (guarded b).Limits) := (guarded b).sameFamily l a w
  exact ⟨a,w,⟨necessary ∘ forward,guarded_limits b⟩,⟨necessary,forward ∘ guarded_limits b⟩⟩

theorem arb_late :
    fine b ↔ ∀ n, ∀ ε : ℝ, 0 < ε → ∃ k ≥ n, aperture b k < ε := by
  constructor
  · intro h n
    induction n with
    | zero =>
      intro ε pos
      obtain ⟨k,u⟩ := h ε pos
      exact ⟨k,Nat.zero_le k,u⟩
    | succ n ih =>
      intro ε pos
      obtain ⟨k,hk,e⟩ := ih (min ε (aperture b n)) (lt_min pos (aperture_pos b n))
      have ne : k ≠ n := fun eq => (lt_irrefl _) (eq ▸ (lt_min_iff.mp e).2)
      exact ⟨k,by omega,(lt_min_iff.mp e).1⟩
  · intro h ε pos
    obtain ⟨k,_,e⟩ := h 0 ε pos
    exact ⟨k,e⟩

/-- The same sequence of price measurements can coexist with either
answer about admission. The scalar upper allowance, not observation
resolution, decides the implication for these clocks. -/
theorem two_endpoints :
    (guarded keepOne).stage = (guarded allRanks).stage ∧
    (guarded keepOne).equation = (guarded allRanks).equation ∧
    (guarded keepOne).tends = (guarded allRanks).tends ∧
    (guarded keepOne).Conclusion ∧ ¬(guarded allRanks).Conclusion := by
  refine ⟨rfl,rfl,rfl,(full_classification keepOne).2.2.2.mpr ?_,
    fun h => ?_⟩
  · intro ε pos
    have l : Tendsto (fun k => 2 * (1/2:ℝ)^bits k) atTop (𝓝 0) := by
      have z := (tendsto_pow_atTop_nhds_zero_of_lt_one
        (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num)).comp ruler_grows
      simpa [Function.comp_def] using z.const_mul 2
    obtain ⟨k,lt⟩ := (l.eventually (gt_mem_nhds pos)).exists
    exact ⟨k,by rwa [(both_sizes k).1]⟩
  · obtain ⟨k,hk⟩ := (full_classification allRanks).2.2.2.mp h 18 (by norm_num)
    rw [(both_sizes k).2] at hk
    exact (not_lt.mpr (le_add_of_nonneg_right (by positivity))) hk

end
end D0.PhiTest
