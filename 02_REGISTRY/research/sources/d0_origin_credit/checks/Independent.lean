import Survival

/-!
An independent test of absolute calibration. The surviving frequencies
are computed from permitted orders and terminal zones, before consulting
a single old invoice. Neither law below assumes an absolute Info.
-/
noncomputable section
namespace D0.Origin.Ledger
open D0.Origin.Pruning D0.ScenePrice D0.Far D0.Bias D0.Stationary D0.Bias.EdgeBill
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology Classical

variable {d K : ℕ} {s : Zone} {p r k : ℝ}
variable (L : Ledger d s K) (h : Scale p r k) (hd : 0 < d) (big : L.large r)
    (X : Orders d s → ℕ → Row)
    (tally : ∀ u n, L.leftCount u n = Pruning.count (X u n)) (cuts : ∀ u, kept (X u))
include h hd big tally cuts

/-- Any positive empirical fraction can be checked, including a law
different from the unrestricted scene. No individual limit is postulated. -/
theorem frequency_iff (u : Orders d s) {q : ℝ} (pq : 0 < q) :
    Tendsto (mixAt r X u) atTop (𝓝 q) ↔
    Tendsto (mean (L.units u)) atTop (𝓝 (-Real.logb p q)) := by
  obtain ⟨_,rate,f,_,each⟩ := L.distribution h hd big X tally cuts
  obtain ⟨part,w⟩ := each u
  constructor
  · intro eq
    rw [tendsto_nhds_unique w eq] at part
    exact L.measured_price hd h u (rate u) pq part
  · intro eq
    have pos : 0 < f u := by
      obtain ⟨a,ha,sc⟩ := rate u
      have b := funext fun n => (L.verified hd u n).2.1
      have a' := funext fun n => (L.verified hd u n).2.2
      rw [units,b,a'] at eq
      exact Rare.positive h L.positive ha sc part eq
    have both := tendsto_nhds_unique (L.measured_price hd h u (rate u) pos part) eq
    have pp : 0 < p := by linarith [h.lo]
    have pn : p ≠ 1 := by linarith [h.lo]
    have exactQ := congrArg (fun y : ℝ => p ^ y) (neg_injective both)
    dsimp only at exactQ
    rw [Real.rpow_logb pp pn pos,Real.rpow_logb pp pn pq] at exactQ
    rwa [← exactQ]

/-- Only differences between independently measured invoices are required.
The existence of a finite limit at some name follows from the common pool. -/
theorem contrast
    (pairs : ∀ u v, Tendsto (fun N => mean (L.units u) N - mean (L.units v) N)
      atTop (𝓝 (J p r u - J p r v))) :
    ∀ u, Tendsto (mean (L.units u)) atTop (𝓝 (J p r u)) := by
  obtain ⟨_,rate,f,all,each⟩ := L.distribution h hd big X tally cuts
  obtain ⟨v,pv⟩ : ∃ v, 0 < f v := by
    by_contra! no
    have e : (∑ v, f v) ≤ 0 := Finset.sum_nonpos fun i _ => no i
    linarith
  have first := L.measured_price hd h v (rate v) pv (each v).1
  let δ := J p r v - (-Real.logb p (f v))
  have together (u) : Tendsto (mean (L.units u)) atTop (𝓝 (J p r u - δ)) := by
    have z := (pairs u v).add first
    simpa only [δ,sub_sub_eq_add_sub,sub_add_cancel,sub_add_eq_add_sub] using z
  have vanish := (L.recovery h hd big X tally cuts together).1
  exact fun u => by simpa only [vanish,sub_zero] using together u

/-- Move the very same restricted old population to the actual destination. -/
def transfer (u : Orders d s) := diff (L.before u) (priceOf L.allCount s)

omit h hd big tally cuts in
theorem cancel (u : Orders d s) (n : ℕ) :
    L.transfer u n - L.units u n = diff (L.after u) (priceOf L.allCount s) n := by
  unfold transfer units diff
  ring

theorem movement (u : Orders d s) :
    Tendsto (mean (L.transfer u)) atTop (𝓝 (2*potential p r s (arriving d s u))) := by
  obtain ⟨A,pos,rate⟩ := (L.distribution h hd big X tally cuts).1
  have price (z : Zone) := discrete h (div_pos pos (pow_pos (amp_pos h z) 2))
    (scale_count h (L.shared h rate z))
  let t := arriving d s u
  have gap := difference (irrational h) (price t) (price s)
  rw [Real.logb_div pos.ne' (pow_pos (amp_pos h t) 2).ne',
      Real.logb_div pos.ne' (pow_pos (amp_pos h s) 2).ne',Real.logb_pow,Real.logb_pow] at gap
  have b := funext fun n => (L.verified hd u n).2.1
  rw [transfer,b,← D0.Far.normalized h s (arriving d s u)]
  unfold priceOf
  convert gap using 2
  push_cast
  unfold t
  ring

section Application
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ s} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}
variable (V : VerificationContract P)
  (first : Instrument x H Y) (tests : LocalMoves.Sparse x H P)
  (active : 0 < μ.real ((H.frame d).atZone s))
  (second : Instrument y H Z) (other : Probes y μ P r k Z)

include V first tests active second other

/-- Read the local frequency from the observed preparation. Use only
the gross projection of the two actual instruments. The left side
contains no payment or assumed form of the net action. -/
theorem same_preparation (u : Orders d s) :
    let q := observed (H.frame d) μ s u
    let j := -Real.logb p q
    Tendsto (mixAt r X u) atTop (𝓝 q) ↔
      Tendsto (mean (L.units u)) atTop (𝓝 j) ∧
      ∀ᵐ a ∂μ, a ∈ (H.frame d).named s u →
        let gross := fun N => mean (raw x a 0 d) N + mean (raw y a 0 d) N +
          mean (L.transfer u) N
        Tendsto gross atTop (𝓝 (2*j)) ∧
        Tendsto (fun N => gross N - mean (L.units u) N) atTop (𝓝 j) := by
  obtain ⟨pos,valid⟩ := LocalMoves.book h V first tests second other d u active
  have good : 0 < observed (H.frame d) μ s u := div_pos pos active
  have iff := L.frequency_iff h hd big X tally cuts u good
  refine ⟨fun compare => ⟨iff.mp compare,?_⟩, fun ok => iff.mpr ok.1⟩
  filter_upwards [valid] with a ready
  intro here
  have oldGross := ((ready here).2.2 (d+K) (by omega)).1
  have replace := (oldGross.sub (full_move h s (arriving d s u) (d+K))).add
    (L.movement h hd big X tally cuts u)
  simp only [sub_add_cancel,add_sub_cancel_right] at replace
  have gross := replace
  have balance := gross.sub (iff.mp compare)
  rw [show ∀ j : ℝ, 2*j-j=j from fun j => by ring] at balance
  exact ⟨gross,balance⟩

end Application
end D0.Origin.Ledger

#print axioms D0.Origin.Ledger.frequency_iff
#print axioms D0.Origin.Ledger.contrast
#print axioms D0.Origin.Ledger.cancel
#print axioms D0.Origin.Ledger.movement
#print axioms D0.Origin.Ledger.same_preparation
