import ChargeLocalization
import Mathlib.NumberTheory.FLT.Three
import D0.Foundation.ObservableCompletionCanonicity

/-!
Book 04 §04.11. ChargeLocalization is the unchanged audit lemma.
Here the proposed state array and the detector are arguments, so two tests
of different charges really can be required to use the same preparation.
-/

namespace D0Audit.Charge.Application

open D0.Bridge D0.Spectral.DarkArchiveStructure
open D0.Matter.HyperchargeBLDirectionBridge
open D0.Matter.HyperchargeAnomalyVariety (AnomalyFree sixCharges sixCharges_free_iff)
open D0.Foundation D0.Foundation.ObservableCompletionCanonicity

abbrev Charges := Fin 6 → ℚ
abbrev States := Fin 6 → Fin 33 → ℚ
abbrev Probe := (Fin 3 → ℚ) → ℚ

def first : Probe := fun p => p 0

def InKernel (s : States) : Prop :=
  ∀ u, ∑ w, adj u w * s 5 w = 0

noncomputable def measured (s : States) (r : Probe) : Charges :=
  fun i => r (zoneSum (s i))

/-- Keep the actual consumer type, including its assignment of field labels. -/
def Fits (s : States) (r : Probe) (X : Charges) : Prop :=
  ∃ h : KernelChargeLocalizationAssumption X, h.state = s ∧ h.read = r

theorem fits_iff (s : States) (r : Probe) (X : Charges) :
    Fits s r X ↔ InKernel s ∧ r 0 = 0 ∧ X = measured s r := by
  constructor
  · rintro ⟨h, rfl, rfl⟩
    exact ⟨h.kernel, h.zero, funext h.represents⟩
  · rintro ⟨hk, hz, rfl⟩
    exact ⟨⟨s, r, hz, fun _ => rfl, hk⟩, rfl, rfl⟩

/-- The two witnesses may even have different states with the same labelled profiles. -/
theorem same_data {X Z : Charges}
    (u : KernelChargeLocalizationAssumption X) (v : KernelChargeLocalizationAssumption Z)
    (hs : ∀ i, zoneSum (u.state i) = zoneSum (v.state i)) (hr : u.read = v.read) :
    X = Z := by
  funext i
  rw [u.represents i, v.represents i, hs i, hr]

theorem fixed_readout (s : States) (r : Probe) (hk : InKernel s) (hz : r 0 = 0) :
    M1Forced (CompletionForcesReadout (Fits s r) id) (measured s r) := by
  exact constant_readout_m1_forced (Fits s r) id (measured s r)
    ((fits_iff ..).mpr ⟨hk, hz, rfl⟩) (fun _ h => ((fits_iff ..).mp h).2.2)

/-- The precise free-state question, still with one fixed linear detector. -/
def Free (X : Charges) : Prop := ∃ s, LinearIndependent ℚ s ∧ Fits s first X

theorem free_witness (X : Charges) :
    Free X ↔ ∃ h : KernelChargeLocalizationAssumption X,
      LinearIndependent ℚ h.state ∧ h.read = first := by
  constructor
  · rintro ⟨_, hi, h, rfl, hr⟩
    exact ⟨h, hi, hr⟩
  · rintro ⟨h, hi, hr⟩
    exact ⟨h.state, hi, h, rfl, hr⟩

theorem free_iff (X : Charges) : Free X ↔ X 5 = 0 :=
  (free_witness X).trans (independent_localization_iff_neutral X)

theorem free_plane (a b : ℚ) : Free (combo a b) ↔ b = 0 :=
  (free_witness _).trans (on_chosen_plane a b)

/-- Actual substitution, keeping all hypotheses of the registered implication. -/
theorem consume {s : States} {r : Probe} {a b : ℚ}
    (ok : Fits s r (combo a b)) :
    b = 0 ∧ combo a b = (fun i => a * Yhc i) := by
  obtain ⟨h, _, _⟩ := ok
  exact hypercharge_of_zone_localization a b h

theorem fifth_reading (a b : ℚ) : combo a b 4 = a + b := by
  norm_num [combo, Yhc, bMinusL, D0.Matter.HyperchargeAnomalyVariety.Y,
    D0.Matter.HyperchargeFlowLattice.bMinusL]

theorem coefficients {s : States} {r : Probe} {a b : ℚ}
    (ok : Fits s r (combo a b)) :
    b = 0 ∧ a = measured s r 4 := by
  obtain ⟨hb, _⟩ := consume ok
  have h := congrFun ((fits_iff ..).mp ok).2.2 4
  rw [fifth_reading, hb, add_zero] at h
  exact ⟨hb, h⟩

/-- Predetermined data may disagree with the other four coordinates. -/
theorem fixed_plane (s : States) (r : Probe) (a b : ℚ) :
    Fits s r (combo a b) ↔ InKernel s ∧ r 0 = 0 ∧ b = 0 ∧ a = measured s r 4 ∧
      (∀ i, measured s r i = measured s r 4 * Yhc i) := by
  constructor
  · intro h
    obtain ⟨hk, hz, he⟩ := (fits_iff ..).mp h
    obtain ⟨hb, ha⟩ := coefficients h
    refine ⟨hk, hz, hb, ha, ?_⟩
    intro i
    rw [← ha, ← he, (consume h).2]
  · rintro ⟨hk, hz, rfl, rfl, hp⟩
    apply (fits_iff ..).mpr
    refine ⟨hk, hz, ?_⟩
    funext i
    simpa [combo] using (hp i).symm

theorem selected (s : States) (r : Probe) (a b : ℚ)
    (ok : Fits s r (combo a b)) (doublets : a + 2 * b = 1) :
    combo a b = Yhc := by
  obtain ⟨hb, he⟩ := consume ok
  have ha : a = 1 := by linear_combination doublets - 2 * hb
  rw [he, ha]
  funext i
  exact one_mul _

/- What is forced on the chosen plane by the existential reading alone? -/
def allowed (ab : ℚ × ℚ) : Prop := Free (combo ab.1 ab.2)

theorem free_b_forced :
    M1Forced (CompletionForcesReadout allowed Prod.snd) 0 :=
  constant_readout_m1_forced allowed Prod.snd (1, 0)
    ((free_plane 1 0).mpr rfl) (fun pair h => (free_plane pair.1 pair.2).mp h)

theorem free_a_not_forced :
    ¬ ∃ a, M1Forced (CompletionForcesReadout allowed Prod.fst) a :=
  distinct_readouts_no_m1_forced allowed Prod.fst (a := (1, 0)) (b := (2, 0))
    ((free_plane ..).mpr rfl) ((free_plane ..).mpr rfl) (by norm_num)

theorem no_single_preparation :
    ¬ ∃ (s : States) (r : Probe), ∀ a : ℚ, Fits s r (combo a 0) := by
  rintro ⟨s, r, all⟩
  have h := (coefficients (all 1)).2.trans (coefficients (all 2)).2.symm
  norm_num at h

/-- Changing the calibration absorbs the missing scale even with all six states fixed. -/
def gain (c : ℚ) : Probe := fun p => c * p 0

theorem single_sample (c a b : ℚ) :
    Fits (tagged Yhc) (gain c) (combo a b) ↔ a = c ∧ b = 0 := by
  have read : measured (tagged Yhc) (gain c) = (fun i => c * Yhc i) := by
    funext i
    simp [measured, gain, profile]
  constructor
  · intro ok
    obtain ⟨hb, ha⟩ := coefficients ok
    rw [read] at ha
    exact ⟨by simpa [Yhc, D0.Matter.HyperchargeAnomalyVariety.Y] using ha, hb⟩
  · rintro ⟨rfl, rfl⟩
    apply (fits_iff ..).mpr
    refine ⟨(realize Yhc (by rfl)).kernel, by simp [gain], ?_⟩
    rw [read]
    funext i
    simp [combo]

theorem single_sample_first (a b : ℚ) :
    Fits (tagged Yhc) first (combo a b) ↔ a = 1 ∧ b = 0 := by
  have h : gain 1 = first := by funext p; simp [gain, first]
  rw [← h, single_sample]

theorem two_neutral_candidates :
    LinearIndependent ℚ (tagged Yhc) ∧
    Free (combo 1 0) ∧ Free (combo 2 0) ∧
    Fits (tagged Yhc) first (combo 1 0) ∧ ¬ Fits (tagged Yhc) first (combo 2 0) := by
  refine ⟨tagged_independent _, ?_⟩
  norm_num [free_plane, single_sample_first]


/-- The same doublets and even the same unordered charges within each
    singlet pair. The kernel state must retain its label. -/
def alt := combo (-1) 1

theorem normalized_alternative :
    AnomalyFree alt ∧ alt 0 = Yhc 0 ∧ alt 3 = Yhc 3 ∧
    alt 1 = Yhc 2 ∧ alt 2 = Yhc 1 ∧ alt 4 = Yhc 5 ∧ alt 5 = Yhc 4 ∧
    ¬ Free alt ∧ ¬ Fits (tagged Yhc) first alt := by
  refine ⟨combo_anomaly_free .., ?_⟩
  rw [show Free alt ↔ (1 : ℚ) = 0 from free_plane (-1) 1,
      show Fits (tagged Yhc) first alt ↔ (-1 : ℚ) = 1 ∧ (1 : ℚ) = 0 from
        single_sample_first (-1) 1]
  norm_num [alt, combo, Yhc, bMinusL, D0.Matter.HyperchargeAnomalyVariety.Y,
    D0.Matter.HyperchargeFlowLattice.bMinusL]

/-- The neutral anomaly-free assignment obtained by swapping just the quark
    singlets. No point of the chosen plane fits all six readings. -/
def swapped := sixCharges (1/6) (1/2) (1/2)

theorem outside_plane :
    AnomalyFree swapped ∧ swapped 0 = Yhc 0 ∧ swapped 3 = Yhc 3 ∧
    LinearIndependent ℚ (tagged swapped) ∧ Fits (tagged swapped) first swapped ∧
    ¬ ∃ a b, Fits (tagged swapped) first (combo a b) := by
  have hk : swapped 5 = 0 := by norm_num [swapped, sixCharges]
  have fit : Fits (tagged swapped) first swapped :=
    ⟨realize swapped hk, rfl, rfl⟩
  refine ⟨(sixCharges_free_iff ..).mpr (Or.inr (Or.inl rfl)), ?_, ?_,
    tagged_independent _, fit, ?_⟩
  · norm_num [swapped, sixCharges, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y]
  · norm_num [swapped, sixCharges, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y]
  rintro ⟨a, b, ok⟩
  obtain ⟨hb, ha⟩ := coefficients ok
  have eq := ((fits_iff ..).mp fit).2.2
  rw [← eq] at ha
  have h1 := congrFun (((fits_iff ..).mp ok).2.2.trans eq.symm) 1
  rw [hb, ha] at h1
  norm_num [combo, swapped, sixCharges, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y] at h1


/- Weakening the actual hypotheses, one at a time. -/

/-- Only the sixth comparison, the zero reading and equality at the detector
    are needed. No linearity or independence is required. -/
theorem one_reading {s : States} {r : Probe} {a b : ℚ}
    (rep : combo a b 5 = measured s r 5) (hz : r 0 = 0)
    (same : r (zoneSum (s 5)) = r 0) :
    b = 0 ∧ combo a b = (fun i => a * Yhc i) :=
  hypercharge_bl_direction_bridge a b (rep.trans (same.trans hz))

/-- Kernel membership is exact for uniform neutrality over *all* such probes. -/
theorem uniform (s : States) :
    InKernel s ↔ ∀ r : Probe, r 0 = 0 → measured s r 5 = 0 := by
  rw [InKernel, kernel_iff_balanced]
  constructor
  · intro hz r hr
    have he : zoneSum (s 5) = 0 := funext hz
    rw [measured, he, hr]
  · intro h z
    exact h (fun p => p z) rfl

theorem alt_charged : alt 5 = 1 := nu_charge_eq_b _ _

/-- Remove the kernel test. -/
theorem drop_kernel :
    LinearIndependent ℚ (tagged alt) ∧ first 0 = 0 ∧
    alt = measured (tagged alt) first ∧ ¬ InKernel (tagged alt) := by
  have h : alt = measured (tagged alt) first := by
    funext i
    simp [measured, first, profile]
  refine ⟨tagged_independent _, rfl, h, ?_⟩
  intro hk
  have no := (uniform _).mp hk first rfl
  rw [← h, alt_charged] at no
  contradiction

def shifted : Probe := fun p => p 0 + 1

/-- Remove zero preservation, retaining one common affine probe. -/
theorem drop_zero :
    ∃ s : States, LinearIndependent ℚ s ∧ InKernel s ∧
      alt = measured s shifted ∧ shifted 0 ≠ 0 := by
  let x : Charges := fun i => alt i - 1
  have h : x 5 = 0 := by simp [x, alt_charged]
  refine ⟨tagged x, tagged_independent x, (realize x h).kernel, ?_, by norm_num [shifted]⟩
  funext i
  simp [measured, shifted, profile, x]

/-- Remove only the sixth equality. All five other comparisons hold. -/
theorem drop_sixth :
    ∃ s : States, LinearIndependent ℚ s ∧ InKernel s ∧ first 0 = 0 ∧
      (∀ i, i ≠ 5 → alt i = measured s first i) ∧ alt 5 ≠ measured s first 5 := by
  let x : Charges := fun i => if i = 5 then 0 else alt i
  refine ⟨tagged x, tagged_independent x, (realize x (by simp [x])).kernel, rfl, ?_, ?_⟩
  · intro i hi
    simp [measured, first, profile, x, hi]
  · simp [measured, first, profile, x, alt_charged]

/-- Only the second zone changes. The first probe misses the extra unit. -/
def spill (i : Fin 6) (w : Fin 33) : ℚ :=
  tagged Yhc i w + if w = 9 then (if i = 5 then 1 else 0) else 0

theorem spill_profile (i : Fin 6) (z : Fin 3) :
    zoneSum (spill i) z =
      (if z = 0 then Yhc i else 0) + if (1 : Fin 3) = z then (if i = 5 then 1 else 0) else 0 := by
  rw [← profile]
  have hz : zone 9 = 1 := rfl
  unfold zoneSum spill
  rw [Finset.sum_add_distrib, Finset.sum_ite_eq']
  simp [hz]

theorem first_is_weaker :
    LinearIndependent ℚ spill ∧ Yhc = measured spill first ∧ ¬ InKernel spill := by
  refine ⟨?_, ?_, ?_⟩
  · rw [Fintype.linearIndependent_iff]
    intro c hc i
    have h := congrFun hc (mark i)
    have h9 : mark i ≠ 9 := by
      intro eq
      have he : i.val + 1 = 9 := congrArg Fin.val eq
      omega
    have hm (j : Fin 6) : mark i = mark j ↔ i = j := mark_inj.eq_iff
    simp [Finset.sum_apply, spill, h9, tagged, mark_pos, hm] at h
    exact h
  · funext i
    simp [measured, first, spill_profile]
  · intro hk
    have bad := (kernel_iff_balanced _).mp hk 1
    norm_num [spill_profile] at bad

/- Only one new comparison is needed to test the choice of nonzero branch.
   Apply the existing all-six-field classification before choosing a plane. -/

/-- The zero-doublet plane is excluded by the strict sign comparison itself. -/
theorem sign_iff {X : Charges} (hf : AnomalyFree X) (hn : X 5 = 0) :
    X 0 * X 1 < 0 ↔ X 0 ≠ 0 ∧ X = combo (6 * X 0) 0 := by
  constructor
  · intro hs
    obtain ⟨q, t, s, rfl, h⟩ :=
      (D0.Matter.HyperchargeAnomalyVariety.six_field_classification _).mp hf
    change 3 * q - s = 0 at hn
    change q * (-q + t) < 0 at hs
    have hq : q ≠ 0 := by intro eq; rw [eq, zero_mul] at hs; exact lt_irrefl _ hs
    refine ⟨hq, ?_⟩
    rcases h with h0 | hsame | hother
    · exact (hq h0).elim
    · exfalso
      have ht : t = 3*q := by linarith
      rw [ht] at hs
      nlinarith [sq_nonneg q]
    · change sixCharges q t s = combo (6 * q) 0
      rw [combo_eq_sixCharges]
      congr 1 <;> linarith
  · rintro ⟨hq, he⟩
    have h1 : X 1 = -4 * X 0 := by
      have h := congrFun he 1
      norm_num [combo, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y] at h
      linarith
    rw [h1]
    nlinarith [sq_pos_of_ne_zero hq]

/-- Only the labelled outputs 0, 1 and 5 enter the test. -/
theorem three_readings {s : States} {r : Probe} {X : Charges}
    (hf : AnomalyFree X) (h0 : X 0 = measured s r 0)
    (h1 : X 1 = measured s r 1) (h5 : X 5 = measured s r 5)
    (hk : InKernel s) (hz : r 0 = 0) :
    measured s r 0 * measured s r 1 < 0 ↔ X 0 ≠ 0 ∧ X = combo (6 * X 0) 0 := by
  rw [← h0, ← h1]
  exact sign_iff hf (h5.trans ((uniform _).mp hk r hz))

/-- Consume the registered witness without adding a plane parameter. -/
theorem sign_test {s : States} {r : Probe} {X : Charges}
    (hf : AnomalyFree X) (fit : Fits s r X) :
    measured s r 0 * measured s r 1 < 0 ↔ X 0 ≠ 0 ∧ X = combo (6 * X 0) 0 := by
  obtain ⟨hk, hz, he⟩ := (fits_iff ..).mp fit
  exact three_readings hf (congrFun he 0) (congrFun he 1) (congrFun he 5) hk hz

/-- With the observed doublet, the sign is equivalent to the labelled answer. -/
theorem calibrated {s : States} {r : Probe} {X : Charges}
    (hf : AnomalyFree X) (fit : Fits s r X) (hq : X 0 = 1 / 6) :
    measured s r 0 * measured s r 1 < 0 ↔ X = Yhc := by
  rw [sign_test hf fit, hq]
  have hc : combo (6 * (1 / 6)) 0 = Yhc := by funext i; norm_num [combo]
  rw [hc]
  norm_num

/-- A sign by itself does not remove B−L, even at fixed doublets. -/
theorem sign_without_neutrality :
    ∃ X, AnomalyFree X ∧ X 0 = Yhc 0 ∧ X 3 = Yhc 3 ∧ X 0 * X 1 < 0 ∧ X 5 ≠ 0 := by
  refine ⟨combo (1/3) (1/3), combo_anomaly_free .., ?_⟩
  norm_num [combo, Yhc, bMinusL, D0.Matter.HyperchargeAnomalyVariety.Y,
    D0.Matter.HyperchargeFlowLattice.bMinusL]

/- Which tests are independent after a neutral sixth reading?
   The carrier in the consumer is rational. This step uses it essentially. -/

theorem rational_cube {x y z : ℚ} (h : x^3 + y^3 = z^3) : x + y = z := by
  have inj : Function.Injective (fun x : ℚ => x ^ 3) := Odd.pow_injective (by decide : Odd 3)
  by_cases hx : x = 0
  · rw [hx, zero_add]
    exact inj (by simpa [hx] using h)
  by_cases hy : y = 0
  · rw [hy, add_zero]
    exact inj (by simpa [hy] using h)
  by_cases hz : z = 0
  · have e : x = -y := by
      apply inj
      change x ^ 3 = (-y)^3
      rw [hz] at h
      linarith
    rw [e, neg_add_cancel, hz]
  exact ((fermatLastTheoremFor_iff_rat.mp fermatLastTheoremThree) x y z hx hy hz h).elim

/-- Recover the gravitational equation before calling the six-field classification. -/
theorem neutral_anomalies {X : Charges} (hn : X 5 = 0) :
    AnomalyFree X ↔ su2 X = 0 ∧ su3 X = 0 ∧ cubic X = 0 := by
  refine ⟨fun h => h.2, ?_⟩
  rintro ⟨h2, h3, hc⟩
  refine ⟨?_, h2, h3, hc⟩
  change 3 * X 0 + X 3 = 0 at h2
  change 2 * X 0 + X 1 + X 2 = 0 at h3
  have hl : X 3 = -3 * X 0 := by linarith
  have hd : X 2 = -2 * X 0 - X 1 := by linarith
  have sum : (4 * X 0 + X 1)^3 + (2 * X 0 - X 1)^3 = (X 4)^3 := by
    norm_num [cubic, D0.Matter.HyperchargeFlowLattice.cubicSum,
      D0.Matter.HyperchargeFlowLattice.mult, hn, hd, hl] at hc
    linarith
  have he := rational_cube sum
  norm_num [D0.Matter.HyperchargeFlowLattice.gravSum,
    D0.Matter.HyperchargeFlowLattice.mult, hn, hd, hl]
  linarith

/-- Every such candidate can be localized with independent states.
    No carrier or readout is assumed to select the labels in advance. -/
def Candidate (X : Charges) : Prop :=
  su2 X = 0 ∧ su3 X = 0 ∧ cubic X = 0 ∧ X 0 = 1/6 ∧ Free X

theorem candidates (X : Charges) : Candidate X ↔ X = Yhc ∨ X = swapped := by
  constructor
  · rintro ⟨h2, h3, hc, hq, free⟩
    have hn := (free_iff X).mp free
    have hf := (neutral_anomalies hn).mpr ⟨h2, h3, hc⟩
    obtain ⟨q, t, s, rfl, h⟩ :=
      (D0.Matter.HyperchargeAnomalyVariety.six_field_classification _).mp hf
    change q = 1/6 at hq
    change 3*q-s = 0 at hn
    have hs : s = 1/2 := by linarith
    rcases h with h0 | hsame | hother
    · exfalso
      linarith
    · right
      rw [← hsame, hq, hs]
      rfl
    · left
      have ht : t = -1/2 := by linarith
      rw [hq, ht, hs]
      funext i
      fin_cases i <;> norm_num [sixCharges, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y]
  · rintro (rfl | rfl)
    · obtain ⟨_, h2, h3, hc⟩ := Y_anomaly_free
      exact ⟨h2, h3, hc, rfl, (free_iff _).mpr rfl⟩
    · obtain ⟨_, h2, h3, hc⟩ := outside_plane.1
      exact ⟨h2, h3, hc, rfl, (free_iff _).mpr (by norm_num [swapped, sixCharges])⟩

/-- A criterion for any proposed retained record, including a constant or an
    unordered record. Physical access to a separating observation is extra. -/
theorem separates_iff {O : Type} (observe : Charges → O) :
    (∀ X Z, Candidate X → Candidate Z → observe X = observe Z → X = Z) ↔
    observe Yhc ≠ observe swapped := by
  constructor
  · intro all_same eq
    have h := all_same Yhc swapped ((candidates _).mpr (.inl rfl))
      ((candidates _).mpr (.inr rfl)) eq
    have bad := congrFun h 1
    norm_num [swapped, sixCharges, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y] at bad
  · intro diff X Z hx hz eq
    rcases (candidates X).mp hx with rfl | rfl <;> rcases (candidates Z).mp hz with rfl | rfl
    · rfl
    · exact (diff eq).elim
    · exact (diff eq.symm).elim
    · rfl

/-- Feed the weaker input directly to the proof for an actual fixed detector. -/
theorem calibrated_reduced {s : States} {r : Probe} {X : Charges}
    (h2 : su2 X = 0) (h3 : su3 X = 0) (hc : cubic X = 0)
    (fit : Fits s r X) (hq : X 0 = 1/6) :
    measured s r 1 < 0 ↔ X = Yhc := by
  obtain ⟨hk, hz, he⟩ := (fits_iff ..).mp fit
  have hn := (congrFun he 5).trans ((uniform _).mp hk r hz)
  have hf := (neutral_anomalies hn).mpr ⟨h2, h3, hc⟩
  rw [← calibrated hf fit hq, ← congrFun he 0, hq]
  constructor <;> intro h <;> linarith


/-- Condition on the actual retained record. The fibre is inhabited by X.
    This is the M1 question for the *labelled array*, not for its total. -/
theorem record_canonicity {O : Type} (observe : Charges → O) :
    (∀ X, Candidate X → M1Forced
      (CompletionForcesReadout (fun Z => Candidate Z ∧ observe Z = observe X) id) X) ↔
    observe Yhc ≠ observe swapped := by
  rw [← separates_iff]
  constructor
  · intro canonical X Z hx hz eq
    exact (canonical Z hz).forced X ⟨hx, eq⟩
  · intro sep X hx
    exact constant_readout_m1_forced _ id X ⟨hx, rfl⟩
      (fun Z h => sep Z X h.1 hx h.2)

/-- Reusing the doublet and neutral singlet readings leaves both completions. -/
theorem three_values_insufficient :
    ¬ ∃ out, M1Forced (CompletionForcesReadout
      (fun X => Candidate X ∧ X 3 = Yhc 3 ∧ X 5 = 0) id) out := by
  apply distinct_readouts_no_m1_forced _ id (a := Yhc) (b := swapped)
  · exact ⟨(candidates _).mpr (.inl rfl), rfl, rfl⟩
  · exact ⟨(candidates _).mpr (.inr rfl), outside_plane.2.2.1,
      by norm_num [swapped, sixCharges]⟩
  · intro h
    have e := congrFun h 1
    norm_num [swapped, sixCharges, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y] at e

def negativeFirstSinglet (X : Charges) : Bool := decide (X 1 < 0)

/-- A one-bit observation which meets the separation test. -/
theorem sign_record (X : Charges) (hx : Candidate X) :
    M1Forced (CompletionForcesReadout
      (fun Z => Candidate Z ∧ negativeFirstSinglet Z = negativeFirstSinglet X) id) X :=
  (record_canonicity negativeFirstSinglet).mpr (by
    norm_num [negativeFirstSinglet, Yhc, D0.Matter.HyperchargeAnomalyVariety.Y,
      swapped, sixCharges]) X hx

end D0Audit.Charge.Application
