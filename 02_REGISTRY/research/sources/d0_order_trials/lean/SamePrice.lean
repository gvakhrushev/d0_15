import FarCost

/-! The service contribution to the cost at an interruption.
Use the same confirmed old address to correct the price once.
The two address limits remain explicit inputs from (64), (74), (75).
-/
noncomputable section
open Filter MeasureTheory
open scoped Topology
namespace D0.Far.Run
open D0.Foundation.EndogenousActionQuantum D0.ScenePrice D0.Spot D0.Stationary

variable {D : ProspectiveDynamics} {Ω : Type} (s : Run D Ω)

def charge (x : Ω) (i d n : ℕ) : ℝ :=
  s.priceAt x i d + s.quote (i+d) n x - s.quote i n x

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] {k C : ℝ}

/-- Every finite start and end in one observation. -/
theorem complete (law : Evidence s μ k C) :
    ∀ᵐ x ∂μ, ∀ i d : ℕ, Tendsto (mean (s.charge x i d)) atTop (𝓝 (k*d)) := by
  obtain ⟨H,high⟩ := law.upper
  filter_upwards [s.settle law, ae_all_iff.mpr high] with x ok hi
  intro i d
  let q := fun n => (s.quote i n x : ℝ)
  have lo (n : ℕ) : k*n-C ≤ q n := (s.data law).lower i n x
  have cap (n : ℕ) : q n ≤ k*n+(k*i+H-s.priceAt x 0 i) := by
    have a : s.priceAt x 0 (i+n) ≤ k*((i+n:ℕ):ℝ)+H := hi (i+n)
    rw [s.chain,zero_add,Nat.cast_add] at a
    exact le_trans (s.covers x i n) (by linarith)
  exact boundary (R:=fun n => (s.quote (i+d) n x:ℝ)) (paid:=s.priceAt x i d)
    lo cap (ok i d)

omit [MeasurableSpace Ω] in
/-- Discharge the universal floor from an actual question instead of
assuming an optimization principle or a bound on the Bellman deficit. -/
theorem receipt_floor {p r : ℝ} (h : Scale p r k) (all : s.Replay)
    (i n : ℕ) (x : Ω) (w : List D.Action) (live : D.executable (s.here i x) w)
    (goal : s.goal (s.here i x) n (D.run (s.here i x) w)) :
    k*n-2 ≤ D.totalPrice (s.here i x) w := by
  obtain ⟨z,pass⟩ := all i n x
  by_cases zero : n = 0
  · obtain ⟨t,e⟩ := s.clock i x w live
    rw [zero,e,Nat.cast_zero,mul_zero]
    linarith [Nat.cast_nonneg (α:=ℝ) t]
  have pos : 0 < n := Nat.pos_of_ne_zero zero
  have lower := excludes (edge z pos) (pass w live goal)
  linarith [(strict_gap h z n pos).2]

variable {D' : ProspectiveDynamics} (t : Run D' Ω)

/-- Two independently charged services. The probability law is common;
there is no probabilistic independence assumption. A is the extra
address cost difference, I the saving after confirmation. -/
theorem net {G : ℝ} (law : Evidence s μ k C) (law' : Evidence t μ k G) :
    ∀ᵐ x ∂μ, ∀ i d : ℕ, ∀ (A I : ℕ → ℝ) (V : ℝ),
      Tendsto (mean A) atTop (𝓝 (2*V)) →
      Tendsto (mean I) atTop (𝓝 (k*d+V)) →
      let work := fun N => mean (s.charge x i d) N + mean (t.charge x i d) N + mean A N
      Tendsto work atTop (𝓝 (2*(k*d+V))) ∧
      Tendsto (fun N => work N - mean I N) atTop (𝓝 (k*d+V)) := by
  filter_upwards [s.complete law,t.complete law'] with x f g
  intro i d A I V a b
  have h := ((f i d).add (g i d)).add a
  rw [show k*d+k*d+2*V=2*(k*d+V) by ring] at h
  exact ⟨h,by simpa only [show 2*(k*d+V)-(k*d+V)=k*d+V by ring] using h.sub b⟩

#print axioms complete
#print axioms receipt_floor
#print axioms net
end D0.Far.Run
