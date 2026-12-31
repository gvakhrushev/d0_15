import Refund
import OneBlock

/-!
The signal carried across a cut may be many-to-many. Its values need
not be names. Test an arbitrary recoding of the earlier issued record
against every old continuation of that input. No decoder is assumed.
-/
noncomputable section
namespace D0.Origin.SameRun
open D0.ScenePrice D0.Far D0.Bias D0.Stationary D0.Bias.EdgeBill
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology Classical

variable {d K n : ℕ} {s : Zone} {p r k : ℝ} {E : Type}
  {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ s} {D D' : ProspectiveDynamics} {x : Run D Ω} {y : Run D' Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}

/-- Which traces are allowed by the actual earlier issue? -/
def allowed (I : Instrument x H Y) (B : Instrument y H Z)
    (R : Orders d s → E → Prop) (e : E) (q : Whole d s K n) :=
  {a | ∃ v, R v e ∧ a ∈ together I B v q}

omit [IsProbabilityMeasure μ] in
theorem allowed_iff (I : Instrument x H Y) (B : Instrument y H Z)
    (R : Orders d s → E → Prop) (e : E) (q : Whole d s K n) (a : Ω) :
    a ∈ allowed I B R e q ↔ a ∈ prior I q ∧ R q.1 e := by
  constructor
  · rintro ⟨v,compatible,case⟩
    obtain ⟨yes,eq⟩ := (same I B v q a).mp case
    exact ⟨yes,eq.symm ▸ compatible⟩
  · rintro ⟨yes,compatible⟩
    exact ⟨q.1,compatible,(same I B _ q a).mpr ⟨yes,rfl⟩⟩

def candidates (R : Orders d s → E → Prop) (e : E) :=
  Finset.univ.filter (fun u => R u e)

theorem listed (R : Orders d s → E → Prop) (e : E) (u : Orders d s) :
    u ∈ candidates R e ↔ R u e := by simp [candidates]

def reducedService (I : Instrument x H Y) (B : Instrument y H Z)
    (R : Orders d s → E → Prop) (e : E) (t : Zone) (K n : ℕ) :=
  Serves μ (allowed I B R e : Whole d s K n → Set Ω) (Orders n t × Orders n t)

variable (h : Scale p r k) (V : VerificationContract P)
    (first : Instrument x H Y) (tests : Trials x H P)
    (active : 0 < μ.real ((H.frame d).atZone s)) (second : Instrument y H Z)

include h V first tests active second

/-- Both directions allow arbitrary paid representations for each run,
with the same right-hand reader for any one received trace. -/
theorem union_cost (R : Orders d s → E → Prop) (e : E) (t : Zone) (K n w : ℕ) :
    reducedService first second R e t K n w ↔ charge (candidates R e) t K n ≤ w := by
  let A := candidates R e
  have sameId : ∀ a, Isolated id (original A K n a) := fun _ _ eq => eq
  have eq := reference_iff (original_injective A K n) id (Orders n t × Orders n t) w
  rw [and_iff_right sameId,old_test] at eq
  rw [← eq]
  constructor
  · rintro ⟨T,cap,good⟩
    refine ⟨T,cap,?_⟩
    intro v
    let q := original A K n v
    obtain ⟨a,yes,ok⟩ := Measure.exists_mem_of_measure_ne_zero_of_ae
      (possible h first (Trials.fair h V first tests) active q) (ae_restrict_of_ae good)
    exact ok q ((allowed_iff first second R e q a).mpr
      ⟨yes,(listed R e _).mp v.1.property⟩)
  · rintro ⟨T,cap,all⟩
    refine ⟨T,cap,ae_of_all μ ?_⟩
    intro a q yes
    have r := ((allowed_iff first second R e q a).mp yes).2
    exact all ⟨⟨q.1,(listed R e _).mpr r⟩,q.2⟩

/-- The observer does not need a preselected representative of the trace. -/
theorem forced (R : Orders d s → E → Prop) {e : E} {u : Orders d s}
    (hit : R u e) (t : Zone) (K n : ℕ) :
    reducedService first second R e t K n (old (arriving d s u) t K n) ↔
      ∀ v, R v e → v = u := by
  rw [union_cost h V first tests active second]
  constructor
  · intro fit v present
    have only := (matched ((listed R e u).mpr hit) (le_refl _)
      ((old_test _ _ _ _ _).mpr fit)).1
    have here := (listed R e v).mpr present
    rwa [only,Finset.mem_singleton] at here
  · intro sep
    have only : candidates R e = {u} := by
      ext v
      rw [listed,Finset.mem_singleton]
      exact ⟨sep v,fun eq => by rwa [eq]⟩
    rw [only,singleton]


/-- Retiring the direct record is harmless for every original deadline
iff the replacement still distinguishes the old issue. The preservation
test mentions neither a target price nor a test for source identity. -/
theorem preserves (R : Orders d s → E → Prop) {e : E} {u : Orders d s}
    (hit : R u e) (K n : ℕ) :
    (∀ w, cut first second u K n w →
      reducedService first second R e (arriving d s u) K n w) ↔ ∀ v, R v e → v = u := by
  let t := arriving d s u
  have exactBudget := forced h V first tests active second R hit t K n
  have ordinary := after h first (Trials.fair h V first tests) active second K n u t
  constructor
  · intro preserve
    exact exactBudget.mp (preserve _ ((ordinary _).mpr le_rfl))
  · intro sep w possible
    exact (union_cost h V first tests active second R e _ _ _ _).mpr
      (((union_cost h V first tests active second R e _ _ _ _).mp
        (exactBudget.mpr sep)).trans ((ordinary w).mp possible))

/-- Every safe amount loses at least one tick if even a single other
issued order can produce this record. There is no minimization in Safe. -/
theorem lost (R : Orders d s → E → Prop) {e : E} {u v : Orders d s}
    (hit : R u e) (other : R v e) (ne : v ≠ u) (K n : ℕ) {i : ℕ}
    (ok : Safe (full first u K n)
      (reducedService first second R e (arriving d s u) K n) i) :
    (i : ℝ) + 1 ≤ saved s (arriving d s u) (d+K) d n := by
  let t := arriving d s u
  let b := old s t (d+K) n
  let a := old t t K n
  let c := charge (candidates R e) t K n
  have miss : ¬ reducedService first second R e t K n a :=
    fun can => ne (((forced h V first tests active second R hit t K n).mp can) v other)
  have strict : a < c := lt_of_not_ge fun weak =>
    miss ((union_cost h V first tests active second R e t K n a).mpr weak)
  have enough : i+c ≤ b := (release (before h first (Trials.fair h V first tests) active K n t)
    (union_cost h V first tests active second R e t K n) i).mp ok
  rw [saved,diff,Nat.add_sub_cancel_left,le_sub_iff_add_le]
  exact_mod_cast (show i+1+a ≤ b by omega)

omit h V first tests active second in
theorem mean_loss {i j : ℕ → ℝ} {I J : ℝ} (gap : ∀ n, i n + 1 ≤ j n)
    (low : Tendsto (mean i) atTop (𝓝 I)) (high : Tendsto (mean j) atTop (𝓝 J)) :
    I + 1 ≤ J := by
  apply le_of_tendsto_of_tendsto (low.add_const 1) high
  filter_upwards [eventually_gt_atTop 0] with N pos
  have big : 0 < (N : ℝ) := by exact_mod_cast pos
  have sum : ledger i N + N ≤ ledger j N := by
    simpa [ledger,Finset.sum_add_distrib] using
      (Finset.sum_le_sum (s:=Finset.range N) (f:=fun n => i (n+1)+1)
       (g:=fun n => j (n+1)) (fun n _ => gap (n+1)))
  change ledger i N / N + 1 ≤ ledger j N / N
  have e := div_le_div_of_nonneg_right sum big.le
  rwa [add_div, div_self big.ne'] at e

/-- The independent reader can recover the full earlier issued order
exactly when the retained signal can support the uncut limiting credit.
The converse uses safety only. It assumes neither masks nor exactness
of the individual claims, nor that the physical process is optimal. -/
theorem retention_iff (R : Orders d s → E → Prop) {e : E} {u : Orders d s}
    (hit : R u e) (K : ℕ) :
    (∃ i : ℕ → ℕ,
      (∀ n, Safe (full first u K n)
        (reducedService first second R e (arriving d s u) K n) (i n)) ∧
      Tendsto (mean (fun n => (i n : ℝ))) atTop
        (𝓝 (-Real.logb p (observed (H.frame d) μ s u)))) ↔
    ∀ v, R v e → v = u := by
  constructor
  · rintro ⟨i,safe,high⟩ v received
    by_contra bad
    have cutLoss := fun n => lost h V first tests active second R hit received bad K n (safe n)
    have top := one_answer h s (arriving d s u) (show d ≤ d+K by omega)
    rw [(measured h active (Trials.law h V first tests d u)).2] at high
    have err := mean_loss cutLoss high top
    linarith
  · intro sep
    obtain ⟨i,exactAmount⟩ := (unique h V first tests active second u (d+K) (by omega)).exists
    refine ⟨i,?_,identified h V first tests active second u (by omega) exactAmount⟩
    intro n
    have equal := (preserves h V first tests active second R hit K n).mpr sep
    have table := exactAmount.2 n
    rw [Nat.add_sub_cancel_left] at table
    intro w works
    have kept := (table w).mp works
    exact ⟨kept.1,equal _ kept.2⟩

end D0.Origin.SameRun

#print axioms D0.Origin.SameRun.allowed_iff
#print axioms D0.Origin.SameRun.listed
#print axioms D0.Origin.SameRun.union_cost
#print axioms D0.Origin.SameRun.forced
#print axioms D0.Origin.SameRun.preserves
#print axioms D0.Origin.SameRun.lost
#print axioms D0.Origin.SameRun.mean_loss
#print axioms D0.Origin.SameRun.retention_iff
