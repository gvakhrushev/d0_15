import Sheet
import TailEvent

/-! A separability test with actual old inputs as representatives.
Only pairwise upper bounds are needed. There is no joint limit of
instruments and no uniformity in the source preparation. -/
namespace D0.Independent.Printer
open MeasureTheory Filter Topology Set
open scoped symmDiff Classical
noncomputable section

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (p : ∀ n, Printer (z n))

def apart (a b : Old) (n : ℕ) := Sheet.gap (z n) ((p n).word a) ((p n).word b)

def named := ∀ ε : ℝ, 0 < ε → ∃ id : Old → ℕ, ∀ a b, id a = id b →
  ∀ᶠ n in atTop, apart p a b n ≤ ε

theorem name_iff : named p ↔ copies p := by
  constructor
  · intro h ε pos
    obtain ⟨id,near⟩ := h ε pos
    let rep : ℕ → Old := fun j =>
      if e : ∃ a, id a = j then Classical.choose e else fun _ => false
    refine ⟨fun j n => (p n).word (rep j),fun a => ⟨id a,near a (rep (id a)) ?_⟩⟩
    have e : ∃ b, id b = id a := ⟨a,rfl⟩
    unfold rep
    rw [dif_pos e]
    exact (Classical.choose_spec e).symm
  intro h ε pos
  obtain ⟨q,close⟩ := h (ε/2) (half_pos pos)
  choose id good using close
  refine ⟨id,fun a b eq => ?_⟩
  filter_upwards [good a,good b] with n u v
  rw [eq] at u
  exact (Sheet.triangle _ _ _ (q (id b) n)).trans (by linarith)

abbrev Cylinder := Σ I : Finset ℕ, Set (I → Bool)

def whereTrue (s : Cylinder) : Set Tail.Tape :=
  cylinder s.1 s.2

theorem dense {μ : Measure Tail.Tape} [IsFiniteMeasure μ] {A : Set Tail.Tape}
    (h : MeasurableSet A) {ε : ℝ} (pos : 0 < ε) :
    ∃ s : Cylinder, μ.real (whereTrue s ∆ A) < ε := by
  obtain ⟨B,m,l⟩ := Tail.approx (μ := μ) h pos
  obtain ⟨I,T,_,rfl⟩ := (mem_measurableCylinders _).mp m
  exact ⟨⟨I,T⟩,l⟩

/-- The output event may depend arbitrarily on the old preparation.
The probability space concerns the test position, not that preparation. -/
theorem event (μ : Measure Tail.Tape) [IsFiniteMeasure μ]
    (A : Old → Set Tail.Tape) (meas : ∀ h, MeasurableSet (A h))
    (joint : ∀ a b, ∀ ε : ℝ, 0 < ε →
      ∀ᶠ n in atTop, apart p a b n ≤ μ.real (A a ∆ A b) + ε) :
    copies p := by
  apply (name_iff p).mp
  intro ε pos
  have e : 0 < ε/3 := by positivity
  choose near good using fun h => dense (μ := μ) (meas h) e
  obtain ⟨id,inj⟩ := Countable.exists_injective_nat Cylinder
  refine ⟨id ∘ near,fun a b eq => ?_⟩
  have same := inj (show id (near a) = id (near b) from eq)
  have u := good a
  rw [same,symmDiff_comm] at u
  have small := measureReal_symmDiff_le (μ := μ) (s := A a) (t := whereTrue (near b)) (A b)
  exact (joint a b _ e).mono fun _ h => by linarith [good b]

/-- A vertical comparison at each fixed input implies the horizontal
pair bound. Even the two divergent releases may use different devices. -/
theorem repeated (μ : Measure Tail.Tape) [IsFiniteMeasure μ]
    (A : Old → Set Tail.Tape) (meas : ∀ h, MeasurableSet (A h))
    (B : ℕ → Old → Set Tail.Tape)
    (matchCount : ∀ n a b, apart p a b n = μ.real (B n a ∆ B n b))
    (one : ∀ h, Tendsto (fun n => μ.real (B n h ∆ A h)) atTop (𝓝 0)) :
    copies p := by
  apply event p μ A meas
  intro a b ε pos
  filter_upwards [(one a).eventually (gt_mem_nhds (half_pos pos)),
    (one b).eventually (gt_mem_nhds (half_pos pos))] with n u v
  rw [matchCount]
  have g := measureReal_symmDiff_le (μ := μ) (s := B n a) (t := A a) (B n b)
  have k := measureReal_symmDiff_le (μ := μ) (s := A a) (t := A b) (B n b)
  rw [symmDiff_comm (A b)] at k
  linarith

end
end D0.Independent.Printer
