import Verifier
import Mathlib.MeasureTheory.Integral.Bochner.Set

/-! Observe actual successive orders. Only the observed order process
requires a shift with invariant law. No stationarity of the hidden machine.
The segment length d is fixed for this one test. -/
noncomputable section
namespace D0.Bias
open D0.Foundation.VerifiabilityNecessity D0.ScenePrice D0.Stationary
open MeasureTheory Filter
open scoped Classical

variable {d m L : ℕ} {p r k : ℝ} {Ω : Type}

structure Stream (d : ℕ) (Ω : Type) where
  loc : Ω → Zone
  run : (y : Ω) → Orders d (loc y)
  jump : Ω → Ω
  link : ∀ y, loc (jump y) = arriving d (loc y) (run y)

namespace Stream
variable (b : Stream d Ω)

def collect : (m : ℕ) → (y : Ω) → Packet d m (b.loc y)
  | 0, _ => ()
  | m+1,y => ⟨b.run y, (b.link y) ▸ collect m (b.jump y)⟩

def send (L : ℕ) : Shipping d L Ω :=
  ⟨b.jump^[steps L],b.loc,b.collect (steps L)⟩

def read (r : ℝ) (f : Feature d) (m : ℕ) (y : Ω) :=
  tally r f m (b.loc y) (b.collect m y)

def single (r : ℝ) (f : Feature d) (y : Ω) := score r f (b.loc y) (b.run y)

theorem cast_tail (r : ℝ) (f : Feature d) {s t : Zone} (a : s=t)
    (u : Packet d m s) :
    tally r f m t (a ▸ u) = tally r f m s u := by
  subst t
  rfl

theorem peel_read (r : ℝ) (f : Feature d) (m : ℕ) (y : Ω) :
    b.read r f (m+1) y = b.single r f y + b.read r f m (b.jump y) := by
  unfold read single
  rw [collect,tally]
  exact congrArg _ (cast_tail r f (b.link y) (b.collect m (b.jump y)))

def atZone (s : Zone) : Set Ω := {y | b.loc y = s}

def named (s : Zone) (u : Orders d s) : Set Ω :=
  {y | (⟨b.loc y,b.run y⟩ : (t : Zone) × Orders d t) = ⟨s,u⟩}

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

structure Published (μ : Measure Ω) : Prop where
  stays : MeasurePreserving b.jump μ μ
  localSet : ∀ m (H : (s : Zone) → Packet d m s → Prop),
    MeasurableSet {y | H (b.loc y) (b.collect m y)}

variable {b}

omit [IsProbabilityMeasure μ] in
theorem visible (v : b.Published μ) (g : (s : Zone) → Packet d m s → ℝ) :
    Measurable (fun y => g (b.loc y) (b.collect m y)) :=
  fun o _ => v.localSet m (fun s u => g s u ∈ o)

theorem bill_int (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (v : b.Published μ) (f : Feature d) :
    Integrable ((b.send L).cost r f) μ := by
  have a := visible v (m:=steps L) (fun s u => (charge r f L s u:ℝ))
  apply Integrable.of_bound a.aestronglyMeasurable (Shipping.baseline k d L+8)
  apply ae_of_all
  intro y
  rw [Real.norm_eq_abs,abs_of_nonneg (by positivity)]
  have bound := charge_le (r:=r) (f:=f) (b.collect (steps L) y)
  exact le_trans (by exact_mod_cast bound :
      (charge r f L (b.loc y) (b.collect (steps L) y):ℝ) ≤ ceiling d L (b.loc y)+2)
    (length h hd hi (b.loc y)).2

theorem read_int (h : Scale p r k) (v : b.Published μ) (f : Feature d) (m : ℕ) :
    Integrable (b.read r f m) μ := by
  apply Integrable.of_bound (visible v (tally r f m)).aestronglyMeasurable m
  exact ae_of_all μ fun y => by rw [Real.norm_eq_abs]; exact tally_max h f m _ _

theorem once (h : Scale p r k) (v : b.Published μ) (f : Feature d) :
    Integrable (b.single r f) μ := by
  have e : b.read r f 1 = b.single r f := funext fun y => by
    rw [peel_read]; simp [read,tally]
  rw [← e]; exact read_int h v f 1

theorem linear (h : Scale p r k) (v : b.Published μ) (f : Feature d) (m : ℕ) :
    (∫ y, b.read r f m y ∂μ) = m * ∫ y, b.single r f y ∂μ := by
  induction m with
  | zero => simp [read,tally]
  | succ m ih =>
    have i := read_int h v f m
    have j : Integrable (fun y => b.read r f m (b.jump y)) μ :=
      (v.stays.integrable_comp i.1).mpr i
    simp only [peel_read]
    rw [integral_add (once h v f) j,shift v.stays i,ih,Nat.cast_succ]; ring

#print axioms peel_read
#print axioms bill_int
#print axioms read_int
#print axioms once
#print axioms linear

end Stream
end D0.Bias
