import Agreement

/-! The old side of the mixed experiment can be reprinted by any
precommitted map, independently for each pair of releases.
Its input is just the actual old sheet. -/
namespace D0.Independent.Printer
open MeasureTheory Filter Topology Set
noncomputable section

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} (f : Printer v)

theorem insensitive : ∀ᶠ j in atTop, ∀ h, f.word (Tail.exchange j h) = f.word h := by
  have cover (h : Old) : ∃ i : Old × ℕ, h ∈ PiNat.cylinder i.1 i.2 ∧
      PiNat.cylinder i.1 i.2 ⊆ f.word ⁻¹' {f.word h} := by
    have he := (isOpen_discrete {f.word h}).preimage f.finite
    obtain ⟨_,⟨w,m,rfl⟩,k,r⟩ := (PiNat.isTopologicalBasis_cylinders (fun _ => Bool))
      |>.exists_subset_of_mem_open (show h ∈ f.word ⁻¹' {f.word h} from rfl) he
    exact ⟨(w,m),k,r⟩
  choose t k r using cover
  let C := fun h => PiNat.cylinder (t h).1 (t h).2
  obtain ⟨u,hu⟩ := isCompact_univ.elim_finite_subcover C
    (fun _ => PiNat.isOpen_cylinder _ _ _) (fun h _ => mem_iUnion.mpr ⟨h,k h⟩)
  filter_upwards [eventually_ge_atTop (u.sup fun h => (t h).2)] with j hj h
  obtain ⟨a,b⟩ := mem_iUnion.mp (hu (mem_univ h))
  obtain ⟨d,m⟩ := mem_iUnion.mp b
  have le : (t a).2 ≤ j := (Finset.le_sup (f := fun h => (t h).2) d).trans hj
  have n : Tail.exchange j h ∈ C a := by
    refine PiNat.mem_cylinder_iff.mpr fun i hi => ?_
    exact (Tail.before h (by omega : i < 3*j)).trans ((PiNat.mem_cylinder_iff.mp m) i hi)
  exact (show f.word (Tail.exchange j h) = f.word a from r a n).trans
    (show f.word h = f.word a from r a m).symm

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (p : ∀ n, Printer (z n))

abbrev Reprint (z : ∀ n, Volume (J n) (y n)) := ∀ n l, Sheet (z n) → Sheet (z l)

variable (g : Reprint z) (μ : Measure Old) [IsProbabilityMeasure μ]

def errorAt (n l : ℕ) (h : Old) := Sheet.gap (z l) ((p l).word h) (g n l ((p n).word h))

def loss (μ : Measure Old) (n l : ℕ) := ∫ h, errorAt p g n l h ∂μ

omit [IsProbabilityMeasure μ] in
theorem loss_nonneg (n l : ℕ) : 0 ≤ loss p g μ n l :=
  integral_nonneg fun _ => by unfold errorAt Sheet.gap; positivity

theorem regular (n l : ℕ) : Continuous (errorAt p g n l) := by
  have c : Continuous fun b : Sheet (z l) × Sheet (z n) =>
      Sheet.gap (z l) b.1 (g n l b.2) := continuous_of_discreteTopology
  have both : Continuous fun h => ((p l).word h,(p n).word h) :=
    (p l).finite.prodMk (p n).finite
  simpa only [Function.comp_apply,errorAt,Function.comp_def] using c.comp both

theorem exchange_bound (inv : ∀ j, MeasurePreserving (Tail.exchange j) μ μ) (n : ℕ) :
    ∀ᶠ j in atTop, ∀ l, (p l).rate μ j ≤ 2 * loss p g μ n l := by
  filter_upwards [(p n).insensitive] with j early l
  let a := errorAt p g n l
  have i : Integrable a μ :=
    (regular p g n l).integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _)
  have d : Integrable (fun h => a (Tail.exchange j h)) μ :=
    ((regular p g n l).comp (Tail.continuous j)).integrable_of_hasCompactSupport
      (HasCompactSupport.of_compactSpace _)
  have c : Continuous fun b : Sheet (z l) × Sheet (z l) => Sheet.gap (z l) b.1 b.2 :=
    continuous_of_discreteTopology
  have b := c.comp ((p l).finite.prodMk ((p l).finite.comp (Tail.continuous j)))
  have t := (inv j).integral_comp' a
  rw [rate,loss,two_mul]
  change _ ≤ (∫ h, a h ∂μ) + ∫ h, a h ∂μ
  nth_rw 2 [← t]
  rw [← integral_add i d]
  refine integral_mono (b.integrable_of_hasCompactSupport (HasCompactSupport.of_compactSpace _))
    (i.add d) fun h => ?_
  change _ ≤ errorAt p g n l h + errorAt p g n l (Tail.exchange j h)
  unfold errorAt
  rw [early]
  exact Sheet.triangle _ _ _ _

variable {X : Type} [NormedAddCommGroup X] (s : Sample X)

theorem measured (inv : ∀ j, MeasurePreserving (Tail.exchange j) μ μ) {β : ℝ}
    (pos : 0 < β) (room : ∃ᶠ j in atTop, ∀ᶠ n in atTop, (p n).live μ j β)
    (score : s.good (loss p g μ)) :
    Tendsto (fun n => level (p n).plan) atTop (𝓝 0) := by
  refine Metric.tendsto_nhds.mpr fun ε he => ?_
  obtain ⟨n,k⟩ := s.close score (loss_nonneg p g μ) (by positivity : 0 < β*ε/2)
  obtain ⟨j,u,b⟩ := (room.and_eventually (exchange_bound p g μ inv n)).exists
  filter_upwards [u,k] with l ok w
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (show 0 ≤ level (p l).plan by
    unfold level; positivity)]
  apply lt_of_mul_lt_mul_left _ pos.le
  exact lt_of_le_of_lt (((p l).cost μ ok).trans (b l)) (by linarith [w.1])

end
end D0.Independent.Printer
