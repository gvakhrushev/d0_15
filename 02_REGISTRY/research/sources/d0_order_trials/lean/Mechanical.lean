import ChoiceFree

/-!
Inputs to the comparison. No real-valued probability model is loaded
into any decoder. The prescribed sets, prices and delay allowances use
counts of ordinary orders, their endpoints, and integer clocks.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice Zone D0.Stationary D0.Far D0.OneReader D0.JointTest
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {z : Zone} {p r k : ℝ} {P : VerificationProtocol} {d L : ℕ}
  {D : ProspectiveDynamics} {x : Run D Ω} {H : HistoryBook μ z}

def testPair (z : Zone) (u v : Orders d z) (L : ℕ)
    (s : Zone) (a : Packet d (steps L) s) : Prop :=
  2*steps L + L*occurrences z u (steps L) s a ≤ L*occurrences z v (steps L) s a ∨
  2*steps L + L*occurrences z v (steps L) s a ≤ L*occurrences z u (steps L) s a

def Tables (z : Zone) (u v : Orders d z) (L : ℕ) (t : Dictionary d L) : Prop :=
  ∀ s, (t s).work ≤ ceiling d L s ∧
    (∀ a, Fits (fun q => a = q) (t s) (ceiling d L s)) ∧
    (∀ a, testPair z u v L s a → Fits (fun q => a = q) (t s) (ceiling d L s-L))

theorem reads (h : Scale p r k) {u v : Orders d z} (same : arriving d z u = arriving d z v)
    (L : ℕ) (t : Dictionary d L) :
    Tables z u v L t ↔ ∀ s, Reader r (swap z u v) L s (t s) := by
  simp only [Tables,testPair,Reader,raw_dictionary h same]

theorem exists_tables (h : Scale p r k) {u v : Orders d z}
    (same : arriving d z u = arriving d z v) (hd : 0 < d) (hi : 0 < L) :
    ∃ t, Tables z u v L t := by
  choose t a using fun s => ready h (swap z u v) hd hi s
  exact ⟨t,(reads h same L t).mpr a⟩

/-- Two opening groups. Test the usable old slots after all paid
processing. The subtracted allowance is measured by a disjoint reference
reader. No observation is selected by its future probability. -/
def Exercise (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (u v : Orders d z) (L : ℕ) : Prop :=
  ∃ t, Tables z u v L t ∧ ∃ trial : Shipping.Trial P μ ((H.frame d).send L) t,
    ∀ᵐ y ∂μ, ∀ i : ℕ, x.priceAt y 0 (d*steps L*(i+2)) ≤
      trial.slots y i + ((price Zone.a (d*steps L):ℝ)-2)

omit [IsProbabilityMeasure μ] in
theorem performed (h : Scale p r k) {u v : Orders d z} (same : arriving d z u = arriving d z v)
    (hd : 0 < d) (hi : 0 < L) (run : Exercise x H P u v L) :
    Works x (H.frame d) μ P r k (swap z u v) L := by
  obtain ⟨t,q,test,slots⟩ := run
  refine ⟨t,(reads h same L t).mp q,test,?_⟩
  filter_upwards [slots] with y hy
  intro i
  have lo := (strict_gap h .a _ (hi.trans_le (blocks hd hi))).1
  unfold Shipping.baseline
  linarith [hy i]

def Program (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) : Prop :=
  ∀ n t, ∃ v : Orders (n+2) z, arriving (n+2) z v = t ∧
    ∀ u : Orders (n+2) z, u ≠ v → arriving (n+2) z u = t →
      ∃ᶠ L in atTop, Exercise x H P u v L

def Sample (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) : Prop :=
  ∃ d, 0 < d ∧ ∃ u v : Orders d z,
    arriving d z u = arriving d z v ∧ ∃ᶠ L in atTop, Exercise x H P u v L

theorem pair (z : Zone) :
    ∃ u v : Orders 2 z, u ≠ v ∧ arriving 2 z u = z ∧ arriving 2 z v = z := by
  cases z with
  | a => exact ⟨.inl (0,.inl (0,())), .inl (1,.inl (0,())),by simp [Orders],rfl,rfl⟩
  | b => exact ⟨.inl (0,.inl (0,())), .inl (1,.inl (0,())),by simp [Orders],rfl,rfl⟩
  | c => exact ⟨.inl (0,.inr (0,())), .inl (1,.inr (0,())),by simp [Orders],rfl,rfl⟩

omit [IsProbabilityMeasure μ] in
theorem sample (q : Program x H P) : Sample x H P := by
  obtain ⟨v,hv,a⟩ := q 0 z
  obtain ⟨w,u,ne,e,l⟩ := pair z
  by_cases same : w=v
  · exact ⟨2,by decide,u,v,l.trans hv.symm,a u (by rw [← same]; exact Ne.symm ne) l⟩
  · exact ⟨2,by decide,w,v,e.trans hv.symm,a w same e⟩

omit [IsProbabilityMeasure μ] in
theorem exchanges (h : Scale p r k) (old : x.Replay) (q : Program x H P) :
    H.Exchanges P r k := by
  intro n t
  obtain ⟨v,hv,ok⟩ := q n t
  refine ⟨v,hv,?_⟩
  intro u ne l
  apply ((ok u ne l).and_eventually (eventually_gt_atTop 0)).mono
  intro L a
  exact offered h old (performed h (l.trans hv.symm) (by omega) a.2 a.1)

structure Instrument (x : Run D Ω) (H : HistoryBook μ z) (Y : Ω → Ω) where
  signal : Signal x Y μ
  time : ∀ d, (H.frame d).jump = Y^[d]
  identify : (d : ℕ) → D.State → List D.Action → Item d
  issued : ∀ d y, identify d (x.here 0 y) (x.prefixAt 0 d y) =
    ⟨(H.frame d).loc y,(H.frame d).run y⟩

def Instrument.link {Y : Ω → Ω} (a : Instrument x H Y)
    (h : Scale p r k) (q : Sample x H P) (n : ℕ) :
    Link x (H.frame n) μ P r k Y where
  signal := a.signal
  identify := a.identify n
  issued := a.issued n
  calibration := by
    obtain ⟨d,hd,u,v,same,run⟩ := q
    intro m
    obtain ⟨L,exercise,long⟩ := (run.and_eventually (eventually_gt_atTop m)).exists
    have lo : 0 < L := by omega
    exact ⟨d,L,hd,lo,long.trans_le (blocks hd lo),H.frame d,swap z u v,
      H.visible d,a.time d,performed h same hd lo exercise⟩

#print axioms reads
#print axioms exists_tables
#print axioms performed
#print axioms pair
#print axioms sample
#print axioms exchanges
#print axioms Instrument.link
end D0.Bias
