import SharedMatch

/-!
An exact scale boundary for the single physical bill and the fixed
two-question terminal goal on Meter.device. Counter availability and
word bounds are used only to construct executions, not to infer the law.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}
open D0.Meter D0.JointTest
variable {B u : ℕ} (a : Pulse.Plan B Ω)
variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}
variable [IsProbabilityMeasure μ] {a}

def counters (H : HistoryBook μ z) (T : Ω → Ω) (k : ℝ) :=
  ∀ m : ℕ, ∃ B ≥ m, ∃ a : Pulse.Plan B Ω, Nonempty (Source a H T k)

theorem realized (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) (given : Source a H T k)
    (small : Calendar.scales C W) (F : ℕ → ℕ)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    let x := run a h 0
    x.goal = goal ∧ retest x ∧ series x H P C W F ∧ Calendar.conclusion x H T (2*k) ∧
      (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → history (instrument h given 0) p r k v) ∧
      (∃ v, v ∈ (H.frame 0).atZone z ∧ history (instrument h given 0) p r k v) := by
  have live : series (run a h 0) H P C W F := normal a h V thin
  have old := checked a h 0
  exact ⟨rfl,old,live,continuation h V (instrument h given 0) old small live active⟩

theorem wasted (h : Scale p r k) (given : Source a H T k) :
    ¬ Scope.efficient (run a h 6) μ T := by
  intro yes
  obtain ⟨b,seen,save,works⟩ := discount h given
  have no := yes 0 B b seen (ae_of_all _ fun v => by linarith [save v]) (ae_of_all _ works)
  obtain ⟨v,eq⟩ := no.exists
  change b v = rate _ _ _ v at eq
  linarith [save v]

theorem counter (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) (many : counters H T k) (no : ¬ Calendar.scales C W) :
    ∃ B, 0 < B ∧ ∃ a : Pulse.Plan B Ω, Nonempty (Source a H T k) ∧
      (∀ F, series (run a h 6) H P C W F ∧ series (run a h 5) H P C W F) ∧
      ¬ Scope.efficient (run a h 6) μ T := by
  unfold Calendar.scales at no
  push Not at no
  obtain ⟨m,limit⟩ := no
  obtain ⟨B,high,a,⟨given⟩⟩ := many (6*m+1)
  have period (n : ℕ) (hn : 2 ≤ n) (ok : C n) : 6*n ≤ B*(1+2*W n) := by
    calc
      _ ≤ 6*(m*(1+W n)) := Nat.mul_le_mul_left 6 (limit n hn ok)
      _ = (6*m)*(1+W n) := by ring
      _ ≤ _ := Nat.mul_le_mul (by omega) (by omega)
  refine ⟨B,by omega,a,⟨given⟩,fun _ =>
    ⟨slow a h V thin period le_rfl,slow a h V thin period (by decide)⟩,?_⟩
  exact wasted h given

theorem boundary (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (many : counters H T k) (F : ℕ → ℕ) (active : 0 < μ.real ((H.frame 0).atZone z)) :
    Calendar.scales C W ↔
      ∀ x : Run device Ω, ∀ one : Instrument x H T, x.goal = goal →
        series x H P C W F → Calendar.conclusion x H T (2*k) ∧
        (∀ᵐ v ∂μ, v ∈ (H.frame 0).atZone z → history one p r k v) ∧
        (∃ v, v ∈ (H.frame 0).atZone z ∧ history one p r k v) := by
  constructor
  · exact fun small x one fixed live => continuation h V one (from_goal x fixed) small live active
  intro every
  by_contra no
  obtain ⟨_,_,_,⟨given⟩,live,bad⟩ := counter h V thin many no
  exact bad (every _ (instrument h given 6) rfl (live F).1).1.1

#print axioms D0.Origin.SingleBill.realized
#print axioms D0.Origin.SingleBill.wasted
#print axioms D0.Origin.SingleBill.counter
#print axioms D0.Origin.SingleBill.boundary
end D0.Origin.SingleBill
