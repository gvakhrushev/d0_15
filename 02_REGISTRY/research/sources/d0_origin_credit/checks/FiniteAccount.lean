import FiniteAddress

/-!
Compare two depths of one history, preserving both original paid
clocks, the date and the absolute information credit. The constant
is uniform even when the two depths, the date and precision all vary.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open D0.Origin.Competition MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {s : Zone} {p r k : ℝ} {D E : ProspectiveDynamics}
  {x : Run D Ω} {y : Run E Ω} {Y Z : Ω → Ω} {a : Ω}

/-- One individual integer observation, before averaging. -/
def atom (x : Run D Ω) (y : Run E Ω) (a : Ω) (s t : Zone) (d T n : ℕ) :=
  raw x a 0 d n + raw y a 0 d n + moved s t T n - saved s t T d n

def invoice (x : Run D Ω) (y : Run E Ω) (a : Ω) (s t : Zone) (d T N : ℕ) :=
  cost (raw x a 0) (raw y a 0) s t T d N - mean (saved s t T d) N

theorem same (x : Run D Ω) (y : Run E Ω) (a : Ω) (s t : Zone) (d T N : ℕ) :
    mean (atom x y a s t d T) N = invoice x y a s t d T N := by
  unfold invoice cost D0.Far.mean D0.Far.ledger atom
  rw [Finset.sum_sub_distrib,Finset.sum_add_distrib,Finset.sum_add_distrib]
  ring

theorem splice (x : Run D Ω) (a : Ω) (d l n : ℕ) :
    raw x a 0 (d+l) n - raw x a 0 d n = x.priceAt a (n+d) l := by
  unfold raw
  rw [← x.chain,← x.chain,add_comm (d+l) n,add_comm d n,← add_assoc n d l,
    x.chain a 0 (n+d) l,zero_add (n+d)]
  ring

theorem cancel (x : Run D Ω) (y : Run E Ω) (a : Ω) (s z t : Zone) (d l T n : ℕ) :
    atom x y a s t (d+l) T n - atom x y a s z d T n =
      x.priceAt a (n+d) l + y.priceAt a (n+d) l +
      ((old t t (T-(d+l)) n:ℝ) - old z z (T-d) n) := by
  rw [← splice,← splice]
  unfold atom moved saved D0.Far.diff
  ring

variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem absolute (h : Scale p r k) (v : Signal x Y μ) (clock : Work.Clock x k Y a)
    (i l : ℕ) : |x.priceAt a i l - k*l| ≤ 16/11 := by
  rw [clock]
  have band (q : Ω) : 0 ≤ carry x k q ∧ carry x k q ≤ 16/11 :=
    ⟨(v.band h q).1,Work.reserve_cap h v q⟩
  exact abs_le.mpr (by constructor <;> linarith [band (Y^[i+l] a),band (Y^[i] a)])

theorem six_ticks (h : Scale p r k) (v : Signal x Y μ) (clock : Work.Clock x k Y a)
    (other : Signal y Z μ) (next : Work.Clock y k Z a)
    {d j T : ℕ} (lo : d ≤ j) (hi : j ≤ T) (u : Orders d s) (w : Orders j s) {n : ℕ} (pos : 0 < n) :
    |atom x y a s (arriving j s w) j T n - atom x y a s (arriving d s u) d T n -
      (Sequence.settled p r k s j w - Sequence.settled p r k s d u)| ≤ 6 := by
  obtain ⟨l,rfl⟩ := Nat.exists_eq_add_of_le lo
  let z := arriving d s u
  let t := arriving (d+l) s w
  have change : Sequence.settled p r k s (d+l) w - Sequence.settled p r k s d u =
      k*l + potential p r z t := by
    unfold Sequence.settled potential z t
    rw [Nat.cast_add]
    ring
  rw [cancel,change]
  have a1 := abs_le.mp (absolute h v clock (n+d) l)
  have a2 := abs_le.mp (absolute h other next (n+d) l)
  have b := abs_le.mp (endpoints h z t l (T-d) (by omega) pos)
  rw [Nat.sub_sub] at b
  have g := abs_le.mp (angle h z t)
  exact abs_le.mpr (by constructor <;> linarith)

theorem uniform (h : Scale p r k) (v : Signal x Y μ) (clock : Work.Clock x k Y a)
    (other : Signal y Z μ) (next : Work.Clock y k Z a)
    {d j T : ℕ} (lo : d ≤ j) (hi : j ≤ T) (u : Orders d s) (w : Orders j s) {N : ℕ} (pos : 0 < N) :
    |invoice x y a s (arriving j s w) j T N - invoice x y a s (arriving d s u) d T N -
      (Sequence.settled p r k s j w - Sequence.settled p r k s d u)| ≤ 6 := by
  let v0 := Sequence.settled p r k s j w - Sequence.settled p r k s d u
  let f (n : ℕ) := atom x y a s (arriving j s w) j T (n+1) - atom x y a s (arriving d s u) d T (n+1)
  have a1 (n : ℕ) : v0-6 ≤ f n ∧ f n ≤ v0+6 := by
    have b : |f n - v0| ≤ 6 := six_ticks h v clock other next lo hi u w (by omega)
    exact ⟨by linarith [abs_le.mp b],by linarith [abs_le.mp b]⟩
  have lower := Finset.sum_le_sum (s:=Finset.range N) (fun n _ => (a1 n).1)
  have upper := Finset.sum_le_sum (s:=Finset.range N) (fun n _ => (a1 n).2)
  simp only [Finset.sum_const,Finset.card_range,nsmul_eq_mul] at lower upper
  rw [← same,← same]
  unfold D0.Far.mean D0.Far.ledger
  rw [← sub_div,← Finset.sum_sub_distrib]
  change |(∑ n ∈ Finset.range N, f n) / N - v0| ≤ 6
  have den : 0 < (N:ℝ) := Nat.cast_pos.mpr pos
  rw [abs_le,le_sub_iff_add_le,sub_le_iff_le_add,le_div_iff₀ den,div_le_iff₀ den]
  constructor <;> linarith

#print axioms D0.Origin.Sequence.same
#print axioms D0.Origin.Sequence.splice
#print axioms D0.Origin.Sequence.cancel
#print axioms D0.Origin.Sequence.absolute
#print axioms D0.Origin.Sequence.six_ticks
#print axioms D0.Origin.Sequence.uniform
end D0.Origin.Sequence
