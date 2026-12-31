import PairedClocks

/-!
The precise quantifier on packet size for forcing the use of recurring
savings. The reverse implication requires a class of physical clocks
containing the explicit counterexamples, independently of the test set.
The forward direction needs neither that class nor an input word law.
-/
noncomputable section
namespace D0.Origin.Scope
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} [IsProbabilityMeasure ν] {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {P : VerificationProtocol} {D : ProspectiveDynamics}
  {x : Run D Ω} {Y : Ω → Ω} {C : ℕ → ℕ → Prop} {p r k : ℝ}

def unbounded (C : ℕ → ℕ → Prop) :=
  ∀ n, ∃ d L, 0 < d ∧ 0 < L ∧ C d L ∧ n < d*steps L

def plain (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) (d L : ℕ) :=
  let a := (H.frame d).send L
  ∃ t : Dictionary d L, (∀ s, (t s).work ≤ ceiling d L s ∧
      ∀ w, D0.OneReader.Fits (fun b => w=b) (t s) (ceiling d L s)) ∧
    Blind.samples a t μ ν draw ∧
    ∃ (slots : Ω → ℕ → ℝ) (q : Blind.Port a), q.sound t slots μ ν draw P ∧
      ∀ᵐ y ∂μ, ∀ i : ℕ, x.priceAt y 0 (d*steps L*(i+2)) ≤
        slots y i + ((price Zone.a (d*steps L):ℝ)-2)

omit [IsProbabilityMeasure ν] in
theorem forget {d L : ℕ} (ok : Blind.test x H P ν draw d L) : plain x H P ν draw d L := by
  obtain ⟨t,all,ready,tail⟩ := ok
  exact ⟨t,fun s => ⟨(all s).1,(all s).2.1⟩,ready,tail⟩

theorem sufficient (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (big : unbounded C)
    (pass : ∀ d L, 0 < d → 0 < L → C d L → plain x H P ν draw d L) :
    Probes x μ P r k Y := by
  intro n
  obtain ⟨d,L,hd,hi,mem,above⟩ := big n
  obtain ⟨t,full,ready,slots,q,yes,cut⟩ := pass d L hd hi mem
  obtain ⟨trial,eq⟩ := Blind.recover V ready yes (fun s w => ⟨_,(full s).2 w⟩)
  let u := (number d z).symm ⟨0,D0.ScenePrice.nonempty d z⟩
  refine ⟨d,L,hd,hi,above,H.frame d,swap z u u,H.visible d,one.time d,
    performed h rfl hd hi ⟨t,?_,trial,by rw [eq]; exact cut⟩⟩
  intro s
  refine ⟨(full s).1,(full s).2,fun w fail => ?_⟩
  unfold testPair at fail
  have m : 0 < steps L := by unfold steps; positivity
  omega

/-- A property of the admitted experiment, not an optimization axiom. -/
def efficient (s : Run D Ω) (μ : Measure Ω) (Y : Ω → Ω) :=
  ∀ i d (b : Ω → ℝ), Measurable b → b ≤ᵐ[μ] rate s i d →
    (∀ᵐ x ∂μ, reusable s Y i d b x) → b =ᵐ[μ] rate s i d

variable [IsProbabilityMeasure μ]

theorem works (h : Scale p r k) (V : VerificationContract P) (one : Instrument x H Y)
    (big : unbounded C)
    (pass : ∀ d L, 0 < d → 0 < L → C d L → plain x H P ν draw d L) :
    efficient x μ Y ∧ ∀ i d, (∫ y, rate x i d y ∂μ) = k*d ∧
      IsLeast (achievableMeans x μ Y i d) (∫ y, rate x i d y ∂μ) := by
  have trial := sufficient h V one big pass
  exact ⟨fun _ _ _ => exhausted h V one.signal trial,best h V one.signal trial⟩

/-- The clock class can contain, for example, binary periods with
the uniform adding counter. It is only needed to disprove a universal
claim. Each of the two costs is implemented on the original device. -/
def available (h : Scale p r k) (H : HistoryBook μ z) (Y : Ω → Ω) :=
  ∀ m : ℕ, ∃ B ≥ m, ∃ a : Pulse.Plan B Ω, Nonempty (Instrument (Pulse.line a h 3) H Y)

theorem boundary (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (ready : Blind.support ν draw) (pool : available h H Y) :
    unbounded C ↔ ∀ s : Run device Ω, Instrument s H Y →
      (∀ d L, 0 < d → 0 < L → C d L → Blind.test s H P ν draw d L) → efficient s μ Y := by
  constructor
  · intro big s one pass
    exact (works h V one big (fun d L hd hi mem => forget (pass d L hd hi mem))).1
  intro all
  by_contra! small
  unfold unbounded at small
  push Not at small
  obtain ⟨n,upper⟩ := small
  obtain ⟨B,length,a,⟨one⟩⟩ := pool (3*n)
  have yes : efficient (Pulse.line a h 3) μ Y := by
    apply all _ one
    intro d L hd hi mem
    exact Pulse.bounded a h V thin hd hi
      ((Nat.mul_le_mul_left 3 (upper d L hd hi mem)).trans length) ready le_rfl
  obtain ⟨b,seen,saving,live⟩ := Pulse.discount h one.signal
  have eq := yes 0 B b seen (ae_of_all _ fun x => by linarith [saving x]) (ae_of_all _ live)
  obtain ⟨x,e⟩ := eq.exists
  change b x = rate _ _ _ x at e
  linarith [saving x]

#print axioms D0.Origin.Scope.forget
#print axioms D0.Origin.Scope.sufficient
#print axioms D0.Origin.Scope.works
#print axioms D0.Origin.Scope.boundary
end D0.Origin.Scope
