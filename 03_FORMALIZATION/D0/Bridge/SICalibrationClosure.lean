import D0.Bridge.SICalibrationBoundary
import D0.Foundation.ObservableCompletionCanonicity

namespace D0.Bridge

structure DimensionlessCoreTraces where
  a0 : Real
  a2 : Real
  delta2V : Real
  dimensionless : Prop

structure ExternalSICalibration where
  H0 : Real
  GN : Real
  Lambda : Real
  c0 : Real
  c2 : Real
  units_declared : Prop

structure SIMacroscopicPhysics where
  H0 : Real
  GN : Real
  Lambda : Real
  action_value : Real

def calibratedAction
    (core : DimensionlessCoreTraces) (bridge : ExternalSICalibration) : Real :=
  bridge.c0 * core.a0 + bridge.c2 * core.a2

def derive_physical_observables
    (core : DimensionlessCoreTraces) (bridge : ExternalSICalibration) :
    SIMacroscopicPhysics where
  H0 := bridge.H0
  GN := bridge.GN
  Lambda := bridge.Lambda
  action_value := calibratedAction core bridge

inductive QuantityStatus where
  | DimensionlessCore
  | SICalibrated
  deriving DecidableEq, Repr

def coreTraceShapeStatus (_core : DimensionlessCoreTraces) : QuantityStatus :=
  QuantityStatus.DimensionlessCore

def siPhysicsStatus (_phys : SIMacroscopicPhysics) : QuantityStatus :=
  QuantityStatus.SICalibrated

/-! ## What can be read before the external SI numbers are supplied?

Keep *both* terms from the first interface in §08.39, even when their sum
vanishes. A reader may use the entire core, including delta2V, and both
coefficients. The three fields copied to the output are deliberately absent
from this input. Reading them would already supply the requested answer. -/

abbrev SITriple := ℝ × ℝ × ℝ

def SIMacroscopicPhysics.constants (p : SIMacroscopicPhysics) : SITriple :=
  (p.H0, p.GN, p.Lambda)

def ExternalSICalibration.constants (v : ExternalSICalibration) : SITriple :=
  (v.H0, v.GN, v.Lambda)

structure SIActionRecord where
  core : DimensionlessCoreTraces
  coefficients : SpectralBridgeCoefficients
  terms : ℝ × ℝ
  action : ℝ

def siActionRecord (c : DimensionlessCoreTraces) (v : ExternalSICalibration) :
    SIActionRecord :=
  let k : SpectralBridgeCoefficients := ⟨v.c0, v.c2⟩
  ⟨c, k, calibratedActionValues k ⟨c.a0, c.a2⟩, calibratedAction c v⟩

def fixedSIRecord (c : DimensionlessCoreTraces) (a b : ℝ) : SIActionRecord :=
  ⟨c, ⟨a, b⟩, (a * c.a0, b * c.a2), a * c.a0 + b * c.a2⟩

theorem si_action_record_eq (c : DimensionlessCoreTraces) (v : ExternalSICalibration) :
    siActionRecord c v = fixedSIRecord c v.c0 v.c2 := by
  rfl

/-- One function must recover the actual three outputs on every external
calibration of this core. Even the two scaled terms are available to it. -/
def CoreProducesSIConstants (c : DimensionlessCoreTraces) : Prop :=
  ∃ f : SIActionRecord → SITriple, ∀ v : ExternalSICalibration,
    f (siActionRecord c v) = (derive_physical_observables c v).constants

def SIPositive (z : SITriple) : Prop := 0 < z.1 ∧ 0 < z.2.1 ∧ 0 < z.2.2

/-- A stricter test class. One and the same proposition is declared and proved. -/
def declaredPositiveSI (a b : ℝ) (units : Prop) (v : ExternalSICalibration) : Prop :=
  v.c0 = a ∧ v.c2 = b ∧ v.units_declared = units ∧ v.units_declared ∧
    SIPositive v.constants

/-- Substitution from the interface audit, generalized to any common unit
declaration. Construction alone requires neither a proof nor positive numbers. -/
theorem free_SI (c : DimensionlessCoreTraces) (a b : ℝ) (units : Prop) (z : SITriple) :
    ∃ v : ExternalSICalibration, v.c0 = a ∧ v.c2 = b ∧ v.units_declared = units ∧
      siActionRecord c v = fixedSIRecord c a b ∧
      (derive_physical_observables c v).constants = z := by
  exact ⟨⟨z.1, z.2.1, z.2.2, a, b, units⟩, rfl, rfl, rfl, rfl, rfl⟩

theorem free_positive_SI (c : DimensionlessCoreTraces) (a b : ℝ)
    {units : Prop} (hu : units) (z : SITriple) (hz : SIPositive z) :
    ∃ v, declaredPositiveSI a b units v ∧ siActionRecord c v = fixedSIRecord c a b ∧
      (derive_physical_observables c v).constants = z := by
  obtain ⟨v, ha, hb, he, hr, ht⟩ := free_SI c a b units z
  change v.constants = z at ht
  exact ⟨v, ⟨ha, hb, he, he.symm ▸ hu, ht.symm ▸ hz⟩, hr, ht⟩

/-- An arbitrary reader must return two different answers on one record.
Removing either extra restriction preserves these counterexamples. -/
theorem no_SI_predictor (c : DimensionlessCoreTraces) (a b : ℝ)
    {units : Prop} (hu : units) (f : SIActionRecord → SITriple) :
    ¬ ∀ v, declaredPositiveSI a b units v →
      f (siActionRecord c v) = (derive_physical_observables c v).constants := by
  intro correct
  have recover (z : SITriple) (hz : SIPositive z) : f (fixedSIRecord c a b) = z := by
    obtain ⟨v, hv, hr, ht⟩ := free_positive_SI c a b hu z hz
    exact (congrArg f hr.symm).trans ((correct v hv).trans ht)
  have h₁ := recover (1, 1, 1) (by norm_num [SIPositive])
  have h₂ := recover (2, 2, 2) (by norm_num [SIPositive])
  have h := h₁.symm.trans h₂
  norm_num at h

theorem core_traces_are_dimensionless
    (core : DimensionlessCoreTraces) :
    coreTraceShapeStatus core = QuantityStatus.DimensionlessCore := by
  rfl

theorem calibration_changes_only_action_scaling
    (core1 core2 : DimensionlessCoreTraces)
    (bridge : ExternalSICalibration)
    (hcore : core1 = core2) :
    calibratedAction core1 bridge = calibratedAction core2 bridge := by
  subst hcore
  rfl

theorem calibration_changes_units_not_core_shape
    (core : DimensionlessCoreTraces)
    (_bridge1 _bridge2 : ExternalSICalibration) :
    core.a0 = core.a0 /\ core.a2 = core.a2 /\ core.delta2V = core.delta2V := by
  exact ⟨rfl, rfl, rfl⟩

theorem no_si_observable_without_external_calibration
    (core : DimensionlessCoreTraces) :
    Not (CoreProducesSIConstants core) := by
  rintro ⟨f, correct⟩
  exact no_SI_predictor core 1 1 True.intro f (fun v _ => correct v)

theorem h0_gn_lambda_are_not_core_observables
    (core : DimensionlessCoreTraces) :
    Not (CoreProducesSIConstants core) := by
  exact no_si_observable_without_external_calibration core

theorem si_observables_require_external_calibration
    (core : DimensionlessCoreTraces) (bridge : ExternalSICalibration) :
    siPhysicsStatus (derive_physical_observables core bridge) =
      QuantityStatus.SICalibrated := by
  rfl

/-! ## What extra observation suffices?

The allowed class may restrict the calibration further. Fix one observation
and its reading. The required comparison is of the output triples only.
No injectivity of the observation on whole calibrations is assumed. -/

open D0.Foundation D0.Foundation.ObservableCompletionCanonicity

def siFibre {R : Type} (allowed : ExternalSICalibration → Prop)
    (observe : ExternalSICalibration → R) (reading : R) (v : ExternalSICalibration) : Prop :=
  allowed v ∧ observe v = reading

def SIForced (c : DimensionlessCoreTraces) (fibre : ExternalSICalibration → Prop) : Prop :=
  ∃ z, M1Forced
    (CompletionForcesReadout fibre (fun v => (derive_physical_observables c v).constants)) z

theorem si_observation_criterion {R : Type} (c : DimensionlessCoreTraces)
    (allowed : ExternalSICalibration → Prop) (observe : ExternalSICalibration → R)
    (reading : R) (hex : ∃ v, siFibre allowed observe reading v) :
    SIForced c (siFibre allowed observe reading) ↔
      ∀ v w, siFibre allowed observe reading v → siFibre allowed observe reading w →
        (derive_physical_observables c v).constants =
          (derive_physical_observables c w).constants :=
  observable_canonicity_criterion _ _ hex

/-- On the empty class pairwise agreement is vacuous and every candidate
passes the universal test. Two such candidates contradict uniqueness. -/
theorem empty_si_fibre_not_forced (c : DimensionlessCoreTraces)
    (fibre : ExternalSICalibration → Prop) (empty : ¬ ∃ v, fibre v) :
    ¬ SIForced c fibre := by
  rintro ⟨z, hz⟩
  have all (t : SITriple) : t = z :=
    hz.unique t (fun v hv => (empty ⟨v, hv⟩).elim)
  have h := (all (0, 0, 0)).trans (all (1, 0, 0)).symm
  norm_num at h

/-- The coordinate withheld from an observer of two external numbers. -/
inductive SIField where
  | H0 | GN | Lambda

def SIField.otherTwo (i : SIField) (z : SITriple) : ℝ × ℝ :=
  match i with
  | .H0 => (z.2.1, z.2.2)
  | .GN => (z.1, z.2.2)
  | .Lambda => (z.1, z.2.1)

def SIField.vary (i : SIField) (z : SITriple) : SITriple :=
  match i with
  | .H0 => (z.1 + 1, z.2.1, z.2.2)
  | .GN => (z.1, z.2.1 + 1, z.2.2)
  | .Lambda => (z.1, z.2.1, z.2.2 + 1)

theorem SIField.vary_spec (i : SIField) (z : SITriple) (hz : SIPositive z) :
    SIPositive (i.vary z) ∧ i.otherTwo (i.vary z) = i.otherTwo z ∧ i.vary z ≠ z := by
  rcases z with ⟨x, y, t⟩
  change 0 < x ∧ 0 < y ∧ 0 < t at hz
  obtain ⟨hx, hy, ht⟩ := hz
  cases i <;> simp [SIPositive, vary, otherTwo, hx, hy, ht,
    add_pos hx zero_lt_one, add_pos hy zero_lt_one, add_pos ht zero_lt_one]

/-- Observing H0, GN and Lambda gives the answer directly. It supplies no
independent SI calibration method. -/
theorem all_SI_fields_force (c : DimensionlessCoreTraces)
    (allowed : ExternalSICalibration → Prop) (z : SITriple)
    (hex : ∃ v, siFibre allowed ExternalSICalibration.constants z v) :
    SIForced c (siFibre allowed ExternalSICalibration.constants z) := by
  apply (si_observation_criterion c _ _ _ hex).mpr
  exact fun _ _ hv hw => hv.2.trans hw.2.symm

/-- For each positive starting triple there is a collision at the *same*
observed value for any two fields, and hence also for a constant observation.
All three fields suffice on that same nonempty positive class. -/
theorem positive_SI_observation_controls (c : DimensionlessCoreTraces) (a b : ℝ)
    {units : Prop} (hu : units) (z : SITriple) (hz : SIPositive z) :
    let allowed := declaredPositiveSI a b units
    SIForced c (siFibre allowed ExternalSICalibration.constants z) ∧
    (¬ SIForced c (siFibre allowed (fun _ => ()) ())) ∧
      ∀ i : SIField, ¬ SIForced c
        (siFibre allowed (fun v => i.otherTwo v.constants) (i.otherTwo z)) := by
  obtain ⟨v, hv, _, hvz⟩ := free_positive_SI c a b hu z hz
  change v.constants = z at hvz
  have collision {R : Type} (read : SITriple → R) (i : SIField)
      (same : read (i.vary z) = read z) :
      ¬ SIForced c (siFibre (declaredPositiveSI a b units)
        (fun w => read w.constants) (read z)) := by
    obtain ⟨hp, _, hne⟩ := i.vary_spec z hz
    obtain ⟨w, hw, _, hwt⟩ := free_positive_SI c a b hu (i.vary z) hp
    change w.constants = i.vary z at hwt
    have at_v : siFibre (declaredPositiveSI a b units) (fun p => read p.constants)
        (read z) v := ⟨hv, congrArg read hvz⟩
    intro forced
    have agree := (si_observation_criterion c _ _ _ ⟨v, at_v⟩).mp forced
    exact hne (hwt.symm.trans ((agree w v ⟨hw, (congrArg read hwt).trans same⟩ at_v).trans hvz))
  exact ⟨all_SI_fields_force c _ z ⟨v, hv, hvz⟩, collision (fun _ => ()) .H0 rfl,
    fun i => collision i.otherTwo i (i.vary_spec z hz).2.1⟩

/-- Without the proof of declaration the two records can differ even when
the action inputs and all three numbers agree. -/
theorem SI_forced_without_unique_calibration (c : DimensionlessCoreTraces)
    (a b : ℝ) (z : SITriple) :
    let fibre := siFibre (fun v => v.c0 = a ∧ v.c2 = b) ExternalSICalibration.constants z
    SIForced c fibre ∧ ∃ v w, fibre v ∧ fibre w ∧ v ≠ w := by
  obtain ⟨v, hv₀, hv₂, hv, _, ht⟩ := free_SI c a b True z
  obtain ⟨w, hw₀, hw₂, hw, _, hs⟩ := free_SI c a b False z
  refine ⟨all_SI_fields_force c _ z ⟨v, ⟨hv₀, hv₂⟩, ht⟩,
    v, w, ⟨⟨hv₀, hv₂⟩, ht⟩, ⟨⟨hw₀, hw₂⟩, hs⟩, ?_⟩
  rintro rfl
  exact (hv.symm.trans hw).mp True.intro

end D0.Bridge
