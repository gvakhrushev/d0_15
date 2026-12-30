import Reader
import Three

/-! Replace the silent-channel test in the actual comparison criterion. One law serves all questions. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

open D0.Foundation.VerifiabilityNecessity

variable {H : Type} {D : Device Addr H} {t p : ℝ} (A : Bench D t p)
    {s : H} {P : VerificationProtocol} {code : Bool → P.State}

/-- For each task there may be another reader. No change to D.out or to A.
One reader for the task must work at every prefix and continuation. -/
def Offers (s : H) (K : Finset Addr) : Prop :=
  ∃ (Ω : Type) (_ : MeasurableSpace Ω) (μ : Measure Ω), IsProbabilityMeasure μ ∧
    ∃ R : D.Protocol μ, R.Finishes s ∧ R.Finishes (A.mixed s) ∧ ∀ i ∈ K, Same R A i

def Pairs (s : H) := ∀ i j : Addr, i ≠ j → Offers A s {i,j}

def Singles (s : H) := ∀ i : Addr, Offers A s {i}

theorem covered_pairs (s : H) (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) : Pairs A s := by
  intro i j ij
  obtain ⟨R,all,l,r⟩ := two law A ij
  refine ⟨ℝ,inferInstance,uniform,probUniform,R,all _,all _,?_⟩
  intro a ha
  simp only [mem_insert,mem_singleton] at ha
  rcases ha with rfl | rfl
  · exact l
  exact r

theorem single_of_pairs (all : Pairs A s) : Singles A s := by
  intro i
  obtain ⟨Ω,m,μ,prob,R,f,g,ok⟩ := all i (mate i) (centre i).1.symm
  refine ⟨Ω,m,μ,prob,R,f,g,fun j hj => ok j ?_⟩
  exact mem_insert.mpr (.inl (mem_singleton.mp hj))

theorem quiet (all : Singles A s) : A.Quiet := by
  intro h i j edge b use k ki kj
  obtain ⟨Ω,m,μ,_,R,_,_,ok⟩ := all k
  have step : Step A k h (A.block h i j b) := ⟨i,j,b,edge,use,ki,kj,rfl⟩
  rw [← freq R,← freq R]
  exact measureReal_congr (ok k (by simp) _ _ (.single step)).symm

theorem silent (all : Singles A s) : ¬ A.Channel :=
  fun leak => A.channel_iff.mp leak (quiet A all)

theorem square_of_single (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) (all : Singles A s) (bit : CanKeep D P code) :
    ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2 := by
  obtain ⟨Ω,m,μ,prob,R,f,g,_⟩ := all 0
  letI : IsProbabilityMeasure μ := prob
  exact (A.square_iff_check V diff R init f g).mpr ⟨silent A all,bit⟩

theorem square_iff_single (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) :
    (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) ↔ Singles A s ∧ CanKeep D P code :=
  ⟨fun law => ⟨single_of_pairs A (covered_pairs A s law),A.square_allows_check init law P code⟩,
    fun h => square_of_single A V diff init h.1 h.2⟩

theorem square_iff_pairs (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) :
    (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) ↔ Pairs A s ∧ CanKeep D P code :=
  ⟨fun law => ⟨covered_pairs A s law,A.square_allows_check init law P code⟩,
    fun h => square_of_single A V diff init (single_of_pairs A h.1) h.2⟩

/-- A single installed reader for three is already too much under the
pair condition and comparison, even giving the third party free decoders. -/
theorem third_excluded (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) (all : Singles A s) (bit : CanKeep D P code)
    {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
    (R : D.Protocol μ) {i j k : Addr} (ri : Recover R A i) (rj : Recover R A j)
    (rk : Recover R A k) (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k) :
    μ (⋃ n, R.stopped s n) = 0 :=
  three_zero A (square_of_single A V diff init all bit) R init ri rj rk ij ik jk

theorem zero_threshold (V : VerificationContract P) (diff : code false ≠ code true)
    (init : D.amp s = start) (all : Singles A s) (only : FromBlank D t p) :
    ¬ Carries D P code 0 := by
  obtain ⟨Ω,m,μ,prob,R,f,g,_⟩ := all 0
  letI : IsProbabilityMeasure μ := prob
  exact A.no_exact_check V diff R init f g (silent A all) only

end D0Audit.Splitter.Board.Retention
