import SerialWriter

/-!
Use the fixed terminal question and the physical old-input test directly.
The forward result does not require a source of long counters or a law of
emitted words. The converse uses the same witnesses as the single bill.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}

variable {R : Type} {emit : R → List Bool} {work : Expenses Ω}
  [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T : Ω → Ω}

def protocol (emit : R → List Bool) (work : Expenses Ω) (x : Run D Ω)
    (H : HistoryBook μ z) (P : VerificationProtocol) (C : ℕ → Prop) (W F : ℕ → ℕ) :=
  ∀ N, C N →
    let d := Calendar.level N (W N) F
    0 < d → ∃ t u, OneReader.fits_all d z d t ∧ OneReader.fits_all d z d u ∧
      ∃ q : Observer ((H.frame d).send d), independent q work x μ emit N (W N+F d) t u P

theorem tested (V : VerificationContract P) (ready : supplies emit) :
    protocol emit work x H P C W F ↔ series work x H P C W F := by
  have pos (n) (hd : 0 < Calendar.level n (W n) F) : 0 < n :=
    lt_of_lt_of_le hd (Nat.findGreatest_le _)
  constructor
  · intro pass n mem _ hd
    obtain ⟨t,u,left,right,yes⟩ := pass n mem hd
    exact ⟨t,u,left,right,(criterion V ready (pos _ hd)
      (fun s b => ⟨_,(left s).2.1 b⟩) (fun s b => ⟨_,(right s).2.1 b⟩)).mp yes⟩
  · intro pass n mem _ hd
    obtain ⟨t,u,left,right,yes⟩ := pass n mem hd
    exact ⟨t,u,left,right,(criterion V ready (pos _ hd)
      (fun s b => ⟨_,(left s).2.1 b⟩) (fun s b => ⟨_,(right s).2.1 b⟩)).mpr yes⟩

open D0.Meter

theorem same_deadline (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    {s : Run device Ω} (fixed : s.goal = SingleBill.goal)
    (small : Calendar.scales C W) (pass : protocol emit work s H P C W F) :
    ∀ᵐ v ∂μ, ∀ M : ℕ, ∀ ε : ℝ, 0 < ε → ∃ n > M, ∀ b, makes s v 0 n b →
      s.priceAt v 0 n < b + ε*n :=
  cofinal h V (SingleBill.from_goal s fixed) small ((tested V ready).mp pass)

variable [IsProbabilityMeasure μ]

theorem physical_law (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    {s : Run device Ω} (one : Instrument s H T) (fixed : s.goal = SingleBill.goal)
    (small : Calendar.scales C W) (pass : protocol emit work s H P C W F)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.conclusion s H T (2*k) ∧
    (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → SingleBill.history one p r k v) ∧
    (∃ v, v ∈ (H.frame 0).atZone z ∧ SingleBill.history one p r k v) :=
  continuation h V one (SingleBill.from_goal s fixed) small ((tested V ready).mp pass) active

theorem guarantee (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (thin : Supports H r) (many : SingleBill.counters H T k) (F : ℕ → ℕ)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.scales C W ↔
      ∀ s : Run device Ω, ∀ one : Instrument s H T, s.goal = SingleBill.goal →
        protocol emit work s H P C W F → Calendar.conclusion s H T (2*k) ∧
        (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → SingleBill.history one p r k v) ∧
        (∃ v, v ∈ (H.frame 0).atZone z ∧ SingleBill.history one p r k v) := by
  simp_rw [tested V ready]
  exact boundary h V thin many F active

#print axioms D0.Origin.Serial.tested
#print axioms D0.Origin.Serial.same_deadline
#print axioms D0.Origin.Serial.physical_law
#print axioms D0.Origin.Serial.guarantee
end D0.Origin.Serial
