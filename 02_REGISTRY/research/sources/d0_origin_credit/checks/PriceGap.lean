import WindowBill
import Continuation

/-!
Finite comparison for the original issued target. No rival is required
to preserve intermediate offers, to be stationary, to realize a limiting
clock, or to finish at the time of the observed process.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D E : ProspectiveDynamics} {p r k : ℝ} {Y Z : Ω → Ω}
  {s : Run D Ω} {t : Run E Ω} {x : Ω} {i N : ℕ}

def makes (s : Run D Ω) (x : Ω) (i N : ℕ) (a : ℝ) :=
  ∃ w, D.executable (s.here i x) w ∧
    s.goal (s.here i x) N (D.run (s.here i x) w) ∧ D.totalPrice (s.here i x) w = a

theorem quoted (s : Run D Ω) (x : Ω) (i N : ℕ) : makes s x i N (s.quote i N x) :=
  s.quoted i N x

theorem paid (s : Run D Ω) (x : Ω) (i N : ℕ) : makes s x i N (s.priceAt x i N) :=
  ⟨_,(s.observed i N x).1,by rw [(s.observed i N x).2.1]; exact (s.observed i N x).2.2,rfl⟩

theorem least {a : ℝ} (yes : makes s x i N a) : (s.quote i N x:ℝ) ≤ a := by
  obtain ⟨w,ok,ans,rfl⟩ := yes
  exact s.against i N x w ok ans

theorem exact_minimum (s : Run D Ω) (t : Run E Ω) (x : Ω) (z u : Zone) (i m N : ℕ) :
    IsLeast {w : ℝ | ∃ a b, makes s x i N a ∧ makes t x i N b ∧ w = bill z u m N a b}
      (bill z u m N (s.quote i N x) (t.quote i N x)) := by
  refine ⟨⟨_,_,quoted s x i N,quoted t x i N,rfl⟩,?_⟩
  rintro w ⟨a,b,one,two,rfl⟩
  unfold bill
  exact add_le_add_left (div_le_div_of_nonneg_right (add_le_add (least one) (least two))
    (Nat.cast_nonneg N)) _

theorem floor {a : ℝ} (h : Scale p r k) (replay : s.Replay)
    (pos : 0 < N) (ok : makes s x i N a) : k*N < a + 16/11 :=
  lt_of_lt_of_le (Work.quoted_margin h replay i pos x) (by linarith [least ok])

variable [MeasurableSpace Ω] {μ : Measure Ω}

theorem charged (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (i N : ℕ) : s.priceAt x i N ≤ k*N + 16/11 := by
  rw [clock]
  linarith [Work.reserve_cap h v (Y^[i+N] x),(v.band h (Y^[i] x)).1]

theorem two_ticks (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (i N : ℕ) : s.priceAt x i N ≤ (s.quote i N x:ℝ) + 2 := by
  by_cases zero : N = 0
  · subst N
    simp [Run.priceAt,s.sum]
    positivity
  have lo := Work.quoted_margin h v.tests i (Nat.pos_of_ne_zero zero) x
  have hi := charged h v clock i N
  obtain ⟨a,eq⟩ := s.clock i x _ (s.observed i N x).1
  change s.priceAt x i N = a at eq
  have old : a < s.quote i N x + 3 := by
    exact_mod_cast (show (a:ℝ) < (s.quote i N x:ℝ) + 3 by linarith)
  rw [eq]
  exact_mod_cast (show a ≤ s.quote i N x + 2 by omega)

/-- Exact comparison for the original two paid orders, including
a cheaper rival disclosed after seeing the outcome and the scale. -/
theorem saving (h : Scale p r k) (v : Signal s Y μ) (clock : Work.Clock s k Y x)
    (other : Signal t Z μ) (next : Work.Clock t k Z x)
    (o z u : Zone) (d m N : ℕ) :
    let C := panel s t x o z u d m N
    let L := bill z u m N (s.quote (d+1) N x) (t.quote (d+1) N x)
    L ≤ C ∧ C ≤ L + 4/(N:ℝ) ∧
      ∀ a b, makes s x (d+1) N a → makes t x (d+1) N b → C ≤ bill z u m N a b + 4/(N:ℝ) := by
  dsimp only
  have lo := exact_minimum s t x z u (d+1) m N
  have hi : panel s t x o z u d m N ≤
      bill z u m N (s.quote (d+1) N x) (t.quote (d+1) N x) + 4/(N:ℝ) := by
    rw [account]
    unfold bill
    rw [add_right_comm _ (offset ..),← add_div]
    exact add_le_add_left (div_le_div_of_nonneg_right (by
      linarith [two_ticks h v clock (d+1) N,two_ticks h other next (d+1) N])
      (Nat.cast_nonneg N)) _
  exact ⟨lo.2 ⟨_,_,paid s x (d+1) N,paid t x (d+1) N,account ..⟩,hi,fun a b l g =>
    hi.trans (add_le_add_left (lo.2 ⟨a,b,l,g,rfl⟩) _)⟩

#print axioms D0.Origin.Competition.quoted
#print axioms D0.Origin.Competition.paid
#print axioms D0.Origin.Competition.least
#print axioms D0.Origin.Competition.exact_minimum
#print axioms D0.Origin.Competition.floor
#print axioms D0.Origin.Competition.charged
#print axioms D0.Origin.Competition.two_ticks
#print axioms D0.Origin.Competition.saving
end D0.Origin.Competition
