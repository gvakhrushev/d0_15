import OneTable
import LateBudget

/-!
Charge a single reader including its two-tick marker, then submit the
same nominal tariff for the comparison on the old generation account.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

open D0.Origin.Competition D0.JointTest
variable {p r k : ℝ} {d L : ℕ} {z s : Zone} {t : Dictionary d L}

def fee (z : Zone) (L : ℕ) {d : ℕ} {s : Zone} (a : Packet d (steps L) s) :=
  if alarm z L a then ceiling d L s - L + 2 else ceiling d L s + 2

theorem tag (full : fits_all d z L t) (a : Packet d (steps L) s) :
    ∃ w : List Bool, w.length ≤ fee z L a ∧
      ∀ tail, tagged (t s) (w ++ tail) = some ((fun q => a = q),tail) := by
  have allowed : D0.OneReader.Fits (fun q => a=q) (t s) (fee z L a-2) := by
    unfold fee
    split
    · rename_i yes; rw [Nat.add_sub_cancel]; exact (full s).2.2 a yes
    · rw [Nat.add_sub_cancel]; exact (full s).2.1 a
  obtain ⟨w,hi,run⟩ := D0.Bias.path allowed
  have lo : 2 ≤ fee z L a := by unfold fee; split <;> omega
  exact ⟨true::false::w,by rw [List.length_cons,List.length_cons]; omega,by simp [tagged,run]⟩

variable {Ω : Type} {a : Stream d Ω} {D : ProspectiveDynamics} {x : Run D Ω}

def posted (a : Stream d Ω) (z : Zone) (L : ℕ) (y : Ω) := (fee z L (a.collect (steps L) y):ℝ)

theorem load (full : fits_all d z L t) (a : Stream d Ω) (y : Ω) (slots : ℕ → ℝ)
    (ok : ∀ i, ∑ j ∈ Finset.range (i+1), posted a z L ((a.send L).turn y j) ≤ slots i) :
    ∀ n, (a.send L).Replay t y n slots := by
  choose tapeWord cheap read using fun i => tag full ((a.send L).issue ((a.send L).turn y i))
  intro n
  refine ⟨tapeWord,fun i _ => ⟨?_,read i⟩⟩
  rw [tape_length,Nat.cast_sum]
  exact (Finset.sum_le_sum (fun j _ => Nat.cast_le.mpr (cheap j))).trans (ok i)

variable [MeasurableSpace Ω] {μ : Measure Ω} {P : VerificationProtocol} {H : HistoryBook μ z}

def trial (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) (d L : ℕ) :=
  ∃ t, fits_all d z L t ∧ ∃ test : Shipping.Trial P μ ((H.frame d).send L) t,
    ∀ᵐ y ∂μ, ∀ i : ℕ, x.priceAt y 0 (d*steps L*(i+2)) ≤
      test.slots y i + ((price Zone.a (d*steps L):ℝ)-2)

def program (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) :=
  ∀ n : ℕ, ∃ d L : ℕ, n < d ∧ n < L ∧ trial x H P d L

theorem admitted (h : Scale p r k) (hd : 0 < d) (hi : 0 < L) (done : trial x H P d L) :
    usable x (H.frame d) μ P k (posted (H.frame d) z L) L := by
  obtain ⟨t,full,test,ok⟩ := done
  refine ⟨t,load full _,test,?_⟩
  filter_upwards [ok] with y live
  intro i
  have lo := (strict_gap h .a _ (hi.trans_le (blocks hd hi))).1
  unfold Shipping.baseline
  linarith [live i]

/-- Even a constant feature is enough to recover the time test.
No pair of names for this use has to be selected from the data. -/
theorem probes (h : Scale p r k) {Y : Ω → Ω} (one : Instrument x H Y)
    (done : program x H P) : Probes x μ P r k Y := by
  intro n
  obtain ⟨d,L,hd,hi,t,full,test,ok⟩ := done n
  have pos : 0 < steps L := by
    unfold steps
    have : 0 < L := by omega
    positivity
  have upto := hi.trans_le (blocks (by omega : 0 < d) (by omega))
  let u := (number d z).symm ⟨0,D0.ScenePrice.nonempty d z⟩
  refine ⟨d,L,by omega,by omega,upto,H.frame d,swap z u u,H.visible d,one.time d,
    performed h rfl (by omega) (by omega) ⟨t,?_,test,ok⟩⟩
  intro j
  refine ⟨(full j).1,(full j).2.1,fun a bad => ?_⟩
  unfold testPair at bad
  omega

variable [IsProbabilityMeasure μ]

theorem integrable (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (read : a.Published μ) (z : Zone) : Integrable (posted a z L) μ := by
  have obs := Stream.visible read (m:=steps L) (fun s w => (fee z L w:ℝ))
  apply Integrable.of_bound obs.aestronglyMeasurable (Shipping.baseline k d L+8)
  apply ae_of_all
  intro y
  rw [Real.norm_eq_abs,abs_of_nonneg (Nat.cast_nonneg _)]
  have b : (fee z L (a.collect (steps L) y):ℝ) ≤ ceiling d L (a.loc y)+2 := by
    exact_mod_cast (show fee z L (a.collect (steps L) y) ≤ ceiling d L (a.loc y)+2 by
      unfold fee; split <;> omega)
  exact b.trans (D0.Bias.length h hd hi _).2

#print axioms D0.Origin.OneReader.tag
#print axioms D0.Origin.OneReader.load
#print axioms D0.Origin.OneReader.admitted
#print axioms D0.Origin.OneReader.probes
#print axioms D0.Origin.OneReader.integrable
end D0.Origin.OneReader
