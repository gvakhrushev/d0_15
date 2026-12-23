import Reproduce
import WeakRows

/-! Exact threshold for the mixed test with product preparations.
One prescribed orientation of an old exchange already has enough mass. -/
namespace D0.Independent
open MeasureTheory Filter Topology Set
noncomputable section

namespace Printer
variable (ν : Measure Bool) [IsProbabilityMeasure ν]

def positiveLetters := 0 < ν.real {false} * ν.real {true}

theorem old_pair (j : ℕ) :
    ∃ E : Set Old, MeasurableSet E ∧
      (Tail.law ν).real E = ν.real {false} * ν.real {true} ∧
      ∀ h ∈ E, h (3*j) ≠ Tail.exchange j h (3*j) := by
  let t : ℕ → Set Bool := fun i => if i = 3*j then {false} else {true}
  let b : Finset ℕ := {3*j,3*j+1}
  have m (i) (_ : i ∈ b) : MeasurableSet (t i) := Set.toFinite _ |>.measurableSet
  refine ⟨(↑b : Set ℕ).pi t,MeasurableSet.pi (Finset.countable_toSet _) m,?_,?_⟩
  · rw [measureReal_def,Tail.law,Measure.infinitePi_pi _ m]
    simp [t,b,ENNReal.toReal_mul,measureReal_def]
  intro h k
  have a : h (3*j) = false := by simpa [t] using k (3*j) (by simp [b])
  have c : h (3*j+1) = true := by simpa [t] using k (3*j+1) (by simp [b])
  have d : Tail.exchange j h (Tail.move j (3*j+1)) = h (3*j+1) :=
    MeasurableEquiv.piCongrLeft_apply_apply (Tail.move j) (β := fun _ => Bool) h (3*j+1)
  rw [Tail.move,Equiv.swap_apply_right,c] at d
  simp [a,d]

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)}
  {X : Type} [NormedAddCommGroup X]

theorem live_one (e : ∀ n, Layout (z n)) {u : ∀ n, (z n).Plan}
    (r : ∀ n, Volume.View (u n)) (h : Tendsto (fun n => level (u n)) atTop (𝓝 0))
    (j : ℕ) :
    ∀ᶠ n in atTop, (one (e n) (r n)).live (Tail.law ν) j (ν.real {false} * ν.real {true}) := by
  obtain ⟨E,m,d,k⟩ := old_pair ν j
  have b : Tendsto (fun n => level (u n) * 2^(3*j+1)) atTop (𝓝 0) := by
    simpa only [zero_mul] using h.mul_const ((2:ℝ)^(3*j+1))
  filter_upwards [b.eventually (gt_mem_nhds zero_lt_one)] with n l
  have pos : 0 < ((z n).base:ℝ) := by exact_mod_cast (z n).occupied
  rw [level,div_mul_eq_mul_div,div_lt_iff₀ pos,one_mul] at l
  have low : ((z n).blind (u n)).card + 1 ≤ (z n).base / 2^(3*j+1) :=
    (Nat.le_div_iff_mul_le (by positivity)).mpr (by exact_mod_cast l.le)
  refine ⟨E,m,d.ge,fun a ha => ((one (e n) (r n)).at_table _ _).mpr ?_⟩
  exact low.trans (different (k a ha))

def trial (z : ∀ n, Volume (J n) (y n)) (s : Sample X) :=
  ∃ (p : ∀ n, Printer (z n)) (g : Reprint z) (β : ℝ), 0 < β ∧
    (∃ᶠ j in atTop, ∀ᶠ n in atTop, (p n).live (Tail.law ν) j β) ∧
    s.good (loss p g (Tail.law ν))

theorem frequencies (s : Sample X) {m : ℕ → ℕ → ℝ} (w : s.size m) :
    trial ν z s ↔
    ∃ (p : ∀ n, Printer (z n)) (g : Reprint z) (β : ℝ), 0 < β ∧
      (∃ᶠ j in atTop, ∀ᶠ n in atTop, (p n).live (Tail.law ν) j β) ∧
      s.pooled m (loss p g (Tail.law ν)) := by
  constructor
  · rintro ⟨p,g,β,h,j,k⟩
    exact ⟨p,g,β,h,j,(s.pool_iff w (loss_nonneg p g _)).mpr k⟩
  rintro ⟨p,g,β,h,j,k⟩
  exact ⟨p,g,β,h,j,(s.pool_iff w (loss_nonneg p g _)).mp k⟩

theorem threshold [CompleteSpace X] (letters : positiveLetters ν)
    (s : Sample X) (e : ∀ n, Layout (z n)) :
    trial ν z s ↔ Volume.robust z ∧ grows z ∧ s.strong := by
  constructor
  · rintro ⟨p,g,β,h,j,k⟩
    have n := measured p g (Tail.law ν) s (Tail.preserves ν) h j k
    let r := fun i => (p i).view
    have w := (criterion e).mp ⟨_,finite_names e r,build e r n⟩
    exact ⟨w.1,w.2,s.converge k (loss_nonneg p g (Tail.law ν))⟩
  rintro ⟨h,room,strong⟩
  choose u sorted using fun n i => ((z n).probe i).load
  let r := fun n => Volume.direct (u n)
  have good : Tendsto (fun n => level (u n)) atTop (𝓝 0) := by
    have b := (Volume.small z h).add room
    simpa only [level,Volume.exact _ _ (sorted _),Nat.cast_add,Nat.cast_one,
      add_div,Volume.load,add_zero] using b
  exact ⟨_,recode e r,_,letters,Filter.Frequently.of_forall (live_one ν e r good),
    (s.reproduce strong (accurate e r room (Tail.law ν))).2⟩

end Printer
end
end D0.Independent
