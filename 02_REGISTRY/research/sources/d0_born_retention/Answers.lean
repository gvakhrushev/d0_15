import Route

/-! One later label as evidence. The decoding subset may depend on all the public settings. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H Ω : Type} {D : Device Addr H} {t p : ℝ} {A : Bench D t p}
    [MeasurableSpace Ω] {μ : Measure Ω} (R : D.Protocol μ)

def hit (h : H) (i : Addr) := {ω | R.result h ω = i}

def Same (A : Bench D t p) (i : Addr) :=
  ∀ h g, Follows A i h g → hit R h i =ᵐ[μ] hit R g i

def Recover (A : Bench D t p) (i : Addr) :=
  ∀ h g, Follows A i h g → ∃ test : Addr → Prop,
    hit R h i =ᵐ[μ] {ω | test (R.result g ω)}

theorem same_recovers {i : Addr} (ok : Same R A i) : Recover R A i :=
  fun h g seq => ⟨fun j => j = i,ok h g seq⟩

theorem disjoint_hit (g : H) {i j : Addr} (ne : i ≠ j) :
    Disjoint (hit R g i) (hit R g j) :=
  Set.disjoint_left.mpr fun _ l r => ne (Eq.trans (Eq.symm l) r)

theorem freq (h : H) (i : Addr) : μ.real (hit R h i) = D.out h i := (R.law h i).symm

variable [IsProbabilityMeasure μ]

/-- If i is more than half the mass, or a single other atom is too large
to use and the rest too small, relabelling cannot change the event. -/
theorem forced (h g : H) (i : Addr) (mass : D.out h i = D.out g i)
    (dec : ∃ test : Addr → Prop, hit R h i =ᵐ[μ] {ω | test (R.result g ω)})
    (major : 1/2 < D.out g i ∨ ∃ j, i ≠ j ∧ D.out g i < D.out g j ∧
       1 < 2 * D.out g i + D.out g j) :
    hit R h i =ᵐ[μ] hit R g i := by
  obtain ⟨test,eq⟩ := dec
  let B := {ω | test (R.result g ω)}
  have amount : μ.real B = D.out g i :=
    (measureReal_congr eq.symm).trans ((freq R _ _).trans mass)
  have isa : test i := by
    by_contra no
    have least (ω : Ω) (w : ω ∈ B) : R.result g ω ≠ i := fun e => no (e ▸ (show test _ from w))
    rcases major with large | ⟨j,ij,gt,gap⟩
    · have sub : B ⊆ (hit R g i)ᶜ := fun ω hw => least ω hw
      have bound := measureReal_mono (μ := μ) sub
      rw [measureReal_compl (show MeasurableSet (hit R g i) from R.event g i),probReal_univ,
        freq,amount] at bound
      linarith
    have other : ¬ test j := by
      intro ok
      have sub : hit R g j ⊆ B := fun ω e => show test (R.result g ω) from
        (show R.result g ω = j from e).symm ▸ ok
      have bound := measureReal_mono (μ := μ) sub
      rw [freq,amount] at bound
      exact not_le_of_gt gt bound
    have sub : B ⊆ (hit R g i ∪ hit R g j)ᶜ := by
      intro ω w pair
      rcases pair with e | e
      · exact least ω w e
      exact other ((show R.result g ω = j from e) ▸ (show test (R.result g ω) from w))
    have bound := measureReal_mono (μ := μ) sub
    have mi : MeasurableSet (hit R g i) := R.event g i
    have mj : MeasurableSet (hit R g j) := R.event g j
    rw [measureReal_compl (mi.union mj),probReal_univ,measureReal_union (disjoint_hit R g ij) mj,
      freq,freq,amount] at bound
    linarith
  have sub : hit R g i ⊆ B := fun ω e => show test (R.result g ω) from
    (show R.result g ω = i from e).symm ▸ isa
  have he : μ B ≤ μ (hit R g i) := by
    apply (ENNReal.toReal_le_toReal (measure_ne_top μ _) (measure_ne_top μ _)).mp
    change μ.real B ≤ μ.real (hit R g i)
    rw [amount,freq]
  exact eq.trans (ae_eq_of_subset_of_measure_ge sub he
    (R.event _ _).nullMeasurableSet (measure_ne_top μ _)).symm

/-- Restrict the original joint experiment, not the marginal law in a new run. -/
def part (E : Set Ω) (h : H) (i : Addr) := μ.real (E ∩ hit R h i)

theorem part_sum (E : Set Ω) (me : MeasurableSet E) (h : H) :
    ∑ i, part R E h i = μ.real E := by
  let f := fun i => E ∩ hit R h i
  have cover : (⋃ i, f i) = E := by
    ext ω
    exact ⟨fun e => (Set.mem_iUnion.mp e).elim (fun _ w => w.1),
      fun e => Set.mem_iUnion.mpr ⟨R.result h ω,e,rfl⟩⟩
  rw [← cover]
  conv_lhs => rw [cover]
  exact (measureReal_iUnion_fintype (μ := μ) (f := f)
    (fun _ _ ne => (disjoint_hit R h ne).mono Set.inter_subset_right Set.inter_subset_right)
    (fun i => me.inter (R.event h i))).symm

theorem part_bounds (E : Set Ω) (h : H) (i : Addr) : part R E h i ∈ Set.Icc 0 (D.out h i) := by
  rw [← freq R]
  exact ⟨measureReal_nonneg,measureReal_mono Set.inter_subset_right⟩

omit [IsProbabilityMeasure μ] in
theorem part_eq {h g : H} (E : Set Ω) {i : Addr} (same : hit R h i =ᵐ[μ] hit R g i) :
    part R E h i = part R E g i := by
  apply measureReal_congr
  filter_upwards [same] with ω eq
  exact propext (and_congr_right (fun _ => iff_of_eq eq))

end D0Audit.Splitter.Board.Retention
