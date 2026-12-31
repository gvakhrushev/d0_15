import PulseRun

/-!
Two paid ticks at the last mark already erase the *effect on offers*
of any older constraint. This uses the actual 16/11 bound twice.
A third tick leaves every future action available at the same cost.
-/
noncomputable section
namespace D0.Origin.Pulse
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Origin.MeterLaw
open D0.Foundation.EndogenousActionQuantum

variable {Ω : Type} {p r k : ℝ} {B : ℕ} (a : Plan B Ω)

theorem bridge (h : Scale p r k) (s t : Zone) (j n : ℕ) :
    price s (j+n) ≤ price s j + 2 + price t n := by
  by_cases z : j+n=0
  · simp [z]
  have b (u : Zone) (m : ℕ) : k*m ≤ (price u m:ℝ)+16/11 := by
    by_cases blank : m=0
    · rw [blank,Nat.cast_zero,mul_zero]; positivity
    exact (Work.margin h u (Nat.pos_of_ne_zero blank)).le
  have hi := (strict_gap h s (j+n) (Nat.pos_of_ne_zero z)).1
  rw [Nat.cast_add] at hi
  have eq : (price s (j+n):ℝ) < price s j + 3 + (price t n:ℝ) := by
    linarith [b s j,b t n]
  have goal : price s (j+n) < price s j + 3 + price t n := by exact_mod_cast eq
  omega

theorem maximizer (h : Scale p r k) (x : Ω) (i n : ℕ) :
    ∃ j ≤ i, hits a x j = hits a x i ∧
      target (state a k 2 x i) n = total a k 2 x j + price (a.v x j).1 (i-j+n) := by
  let z := fun j => (a.v x j).1
  have real (u : ℕ) (t : ℕ) (le : t ≤ i) :
      total a k u x t + price (z t) (i-t+n) ≤ target (state a k u x i) n := by
    simpa only [state,D0.Stationary.tape,Tape.zone,min_eq_left le,z] using
      from_cut (state a k u x i).balance (state a k u x i).zone i le n
  obtain ⟨j,le,eq⟩ := witness (state a k 2 x i).balance (state a k 2 x i).zone i n
  have hit : target (state a k 2 x i) n = total a k 2 x j + price (z j) (i-j+n) := by
    simpa only [target,state,D0.Stationary.tape,Tape.zone,min_eq_left le,z] using eq
  rcases (grows a x le).eq_or_lt with same|lt
  · exact ⟨j,le,same,hit⟩
  refine ⟨i,le_rfl,rfl,le_antisymm ?_ (real 2 i le_rfl)⟩
  have low := solvent a h 0 x i j le
  have higher := bridge h (z j) (z i) (i-j) n
  rw [hit,Nat.sub_self,Nat.zero_add]
  simp only [total,z,Nat.zero_mul,add_zero] at low higher ⊢
  omega

theorem compare (h : Scale p r k) (x : Ω) (i : ℕ) :
    Match (state a k 3 x i) (state a k 2 x i) (hits a x i) := by
  refine ⟨rfl,fun _ => rfl,?_,fun n => ?_⟩
  · simp only [state,D0.Stationary.tape,Tape.now,min_self,total]; omega
  apply le_antisymm
  · obtain ⟨j,le,eq⟩ := witness (state a k 3 x i).balance (state a k 3 x i).zone i n
    have goal := from_cut (state a k 2 x i).balance (state a k 2 x i).zone i le n
    have count := grows a x le
    simp only [target,state,D0.Stationary.tape,Tape.zone,min_eq_left le,total] at eq goal ⊢
    omega
  · obtain ⟨j,le,e,eq⟩ := maximizer a h x i n
    have goal := from_cut (state a k 3 x i).balance (state a k 3 x i).zone i le n
    rw [eq]
    simp only [target,state,D0.Stationary.tape,Tape.zone,min_eq_left le,total] at goal ⊢
    omega

theorem repeatable (h : Scale p r k) (x : Ω) (n : ℕ) :
    (line a h 3).here 0 x = (line a h 2).here 0 x ∧
    (line a h 3).priceAt x 0 (B*n) = (line a h 2).priceAt x 0 (B*n) + n ∧
    ∀ i (w : List Move),
      (device.executable ((line a h 3).here i x) w ↔ device.executable ((line a h 2).here i x) w) ∧
      device.totalPrice ((line a h 3).here i x) w = device.totalPrice ((line a h 2).here i x) w ∧
      Match (finish ((line a h 3).here i x) w) (finish ((line a h 2).here i x) w) (hits a x i) := by
  refine ⟨?_,?_,fun i => all_lists (compare a h x i)⟩
  · change state a k 3 x 0 = state a k 2 x 0
    simp [state,D0.Stationary.tape,zero]
  · rw [ledger,ledger,total,total,many]
    push_cast
    ring

#print axioms D0.Origin.Pulse.bridge
#print axioms D0.Origin.Pulse.maximizer
#print axioms D0.Origin.Pulse.compare
#print axioms D0.Origin.Pulse.repeatable
end D0.Origin.Pulse
