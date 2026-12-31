import EdgeBill
import Binding

/-!
Two measured integer frontiers at a cut. No assumption that a displayed
name is correct, that a particular ticket is shortest, or that measured
credits generate observation weights. The paid gross histories remain
the ones from the original local-move experiment.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Far D0.Bias D0.Stationary D0.Bias.EdgeBill
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology Classical

variable {d T n K : ℕ} {s : Zone} {p r k : ℝ}
variable {u : Orders d s}

def AtLimit (service : ℕ → Prop) (w : ℕ) :=
  service w ∧ (0 < w → ¬ service (w-1))

theorem boundary {service : ℕ → Prop} {q w : ℕ}
    (ok : ∀ b, service b ↔ q ≤ b) : AtLimit service w ↔ w = q := by
  simp only [AtLimit,ok]
  omega

/-- At the root there is no nonempty prefix to check. -/
def reduced (u : Orders d s) (A : Finset (Orders d s)) (x : Zone) (K n w : ℕ) :=
  if d = 0 then Addressable (Completions A K n) (Orders n x × Orders n x) w
  else ∃ z : Whole d s K n, z.1 ≠ u ∧
    Using (original A K n) (mask u z) (Orders n x × Orders n x) w

theorem feasible (A : Finset (Orders d s)) (ha : A.Nonempty) (u : Orders d s)
    (x : Zone) (K n w : ℕ) :
    reduced u A x K n w ↔ A = {u} ∧ charge A x K n ≤ w := by
  by_cases root : d = 0
  · subst d
    have only : ∀ v : Orders 0 s, v = u := by
      intro v
      exact @Subsingleton.elim Unit _ v u
    have one : A = {u} := by
      obtain ⟨v,hv⟩ := ha
      ext y
      rw [Finset.mem_singleton]
      exact ⟨fun _ => only y,fun e => by rwa [e,← only v]⟩
    rw [reduced,if_pos rfl,old_test,and_iff_right one]
  · have hd := Nat.pos_of_ne_zero root
    rw [reduced,if_neg root]
    constructor
    · rintro ⟨z,off,can⟩
      obtain ⟨names,price⟩ := (trial A hd off x w).mp can
      refine ⟨?_,price⟩
      obtain ⟨v,hv⟩ := ha
      ext y
      rw [Finset.mem_singleton]
      exact ⟨names y,fun e => by rwa [e,← names v hv]⟩
    · rintro ⟨rfl,price⟩
      obtain ⟨z,off⟩ := alternative hd u K n
      exact ⟨z,off,(trial _ hd off x w).mpr ⟨fun v hv => Finset.mem_singleton.mp hv,price⟩⟩

/-- What independent success and refusal on the two copies really test.
All variables are natural tick counts. The paid pair is identical. -/
def Check (u : Orders d s) (T n : ℕ) (A : Finset (Orders d s)) (b a : ℕ) :=
  let x := arriving d s u
  A.Nonempty ∧
    AtLimit (Addressable (Orders (3*n+T) s) (Orders n x × Orders n x)) b ∧
    AtLimit (reduced u A x (T-d) n) a

theorem check_iff {A : Finset (Orders d s)} {b a : ℕ} :
    Check u T n A b a ↔
    A = {u} ∧ b = old s (arriving d s u) T n ∧
      a = old (arriving d s u) (arriving d s u) (T-d) n := by
  let x := arriving d s u
  constructor
  · rintro ⟨ha,bef,aft⟩
    have one := ((feasible A ha u x (T-d) n a).mp aft.1).1
    refine ⟨one,(boundary (old_work s x T n)).mp bef,?_⟩
    have eq : ∀ w, reduced u A x (T-d) n w ↔ old x x (T-d) n ≤ w := by
      intro w
      rw [feasible A ha,and_iff_right one,one,singleton]
    exact (boundary eq).mp aft
  · rintro ⟨rfl,rfl,rfl⟩
    have ha := Finset.singleton_nonempty u
    refine ⟨ha,(boundary (old_work s x T n)).mpr rfl,?_⟩
    have eq : ∀ w, reduced u {u} x (T-d) n w ↔ old x x (T-d) n ≤ w := by
      intro w
      rw [feasible _ ha,and_iff_right rfl,singleton]
    exact (boundary eq).mpr rfl

/-- Possible old names can initially vary with the scale n. -/
structure Scan (u : Orders d s) (T : ℕ) where
  possible : ℕ → Finset (Orders d s)
  before : ℕ → ℕ
  after : ℕ → ℕ
  checked : ∀ n, Check u T n (possible n) (before n) (after n)

def credit (scan : Scan u T) := diff scan.before scan.after

theorem booked (scan : Scan u T) :
    (∀ n, scan.possible n = {u}) ∧ credit scan = saved s (arriving d s u) T d := by
  have eq n := check_iff.mp (scan.checked n)
  refine ⟨fun n => (eq n).1,?_⟩
  funext n
  simp only [credit,diff,saved,(eq n).2.1,(eq n).2.2]

theorem reading (h : Scale p r k) (endtime : d ≤ T) (scan : Scan u T) :
    Tendsto (mean (credit scan)) atTop (𝓝 (k*d + potential p r s (arriving d s u))) := by
  rw [(booked scan).2]
  exact one_answer h s _ endtime

variable {e : Orders 1 (arriving d s u)}

def delta (before : Scan u T) (after : Scan (D0.Bias.attach d s u e) T) (N : ℕ) :=
  mean (credit after) N - mean (credit before) N

theorem edge (h : Scale p r k) (time : d+1 ≤ T)
    (before : Scan u T) (after : Scan (D0.Bias.attach d s u e) T) :
    Tendsto (delta before after) atTop (𝓝 (stepPrice p r k (arriving d s u) e)) := by
  have info := (reading h time after).sub (reading h (by omega) before)
  rw [D0.Bias.complete,show k*↑(d+1:ℕ) + potential p r s (arriving 1 (arriving d s u) e) -
       (k*d + potential p r s (arriving d s u)) = stepPrice p r k (arriving d s u) e by
         unfold stepPrice potential
         push_cast
         ring] at info
  exact info

section Actual
variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ s} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}

variable (h : Scale p r k) (V : VerificationContract P)
  (first : Instrument x H Y) (tests : LocalMoves.Sparse x H P)
  (active : 0 < μ.real ((H.frame d).atZone s))
  (second : Instrument y H Z) (other : Probes y μ P r k Z)

include h V first tests active

/-- A conditional mean of the independently measured credits. -/
theorem entropy (time : d+1 ≤ T) (before : Scan u T)
    (next : ∀ f, Scan (D0.Bias.attach d s u f) T) :
    Tendsto (fun N => ∑ f, nextMass H u f * delta before (next f) N) atTop
      (𝓝 (-(∑ f, nextMass H u f * Real.logb p (nextMass H u f)))) := by
  rw [← (EdgeBill.normalized h V first tests u active).2.2]
  exact tendsto_finsetSum _ fun f _ => (edge h time before (next f)).const_mul _

include second other

/-- Only the gross projection of the original theorem is used. The
net increment follows from the new integer comparison in the same T. -/
theorem paid_edge (time : d+1 ≤ T)
    (before : Scan u T) (after : Scan (D0.Bias.attach d s u e) T) :
    0 < μ.real ((H.frame (d+1)).named s (D0.Bias.attach d s u e)) ∧
    ∀ᵐ a ∂μ, a ∈ (H.frame (d+1)).named s (D0.Bias.attach d s u e) →
      let z := arriving d s u
      let t := arriving 1 z e
      let gross := fun N => cost (raw x a 0) (raw y a 0) s t T (d+1) N -
        cost (raw x a 0) (raw y a 0) s z T d N
      let j := -Real.logb p (nextMass H u e)
      Tendsto gross atTop (𝓝 (2*j)) ∧ Tendsto (delta before after) atTop (𝓝 j) ∧
        Tendsto (fun N => gross N - delta before after N) atTop (𝓝 j) := by
  have act : 0 < μ.real ((H.frame (d+1)).atZone s) := by rw [H.same]; exact active
  refine ⟨(LocalMoves.book h V first tests second other (d+1)
    (D0.Bias.attach d s u e) act).1,?_⟩
  filter_upwards [EdgeBill.actual h V first tests u e active second other] with a measured
  intro present
  have gross := (measured present T time).1
  have info := edge h time before after
  have net := gross.sub info
  rw [show ∀ j : ℝ, 2*j-j=j from fun j => by ring] at net
  dsimp only
  rw [(EdgeBill.conditional h V first tests u e active).2,points h,Nat.cast_one,mul_one]
  exact ⟨gross,info,net⟩

end Actual
end D0.Origin

#print axioms D0.Origin.boundary
#print axioms D0.Origin.feasible
#print axioms D0.Origin.check_iff
#print axioms D0.Origin.booked
#print axioms D0.Origin.reading
#print axioms D0.Origin.edge
#print axioms D0.Origin.entropy
#print axioms D0.Origin.paid_edge
