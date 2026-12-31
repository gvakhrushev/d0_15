import PathFrequency
import PathGap

/-!
A single delay estimate is enough: no collection of discounted offers
of positive lower density can be honoured at even an unbounded sequence
of comparable dates. The leading orders can overlap.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open Filter
open scoped Classical Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d i j n K L M c b : ℕ} {P : VerificationProtocol}
  {t u : Dictionary d d} {z z' : Zone}

open Serial
variable {R : Type} {emit : R → List Bool} {A : Stream d ℕ} {work : Expenses ℕ}

variable {F : ∀ d : ℕ, D0.Bias.Stream d ℕ} {s : Zone} {g q : ℕ}

def frequent (f : ℕ → ℝ) :=
  ∃ α > (0:ℝ), ∀ᶠ n : ℕ in atTop, α*n ≤ ∑ j ∈ Finset.range n, f j

def usableTogether (x : Run D Ω) (v : Ω) (i d : ℕ) (f : ℕ → ℝ) :=
  ∃ C : ℕ, ∀ M : ℕ, ∃ n ≥ M, ∃ L ≥ n, L ≤ C*n ∧
    ∀ j < n, f j ≤ 0 ∨ ∃ m ≤ d, ∃ s, i+j+m+s=L ∧ offer x v (i+j) m s (f j)

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (live : tests x v P emit work F c)
include h V ready old live

theorem no_density (i d : ℕ) (f : ℕ → ℝ) (freq : frequent f) :
    ¬ usableTogether x v i d f := by
  obtain ⟨α,pos,often⟩ := freq
  rintro ⟨C,reach⟩
  let ε := α/((d:ℝ)*C+1)
  have paid : 0 < ε := by unfold ε; positivity
  have slope : (d:ℝ)*C*ε < α := by
    have eq : (d*C+1:ℝ)*ε = α := mul_div_cancel₀ _ (by positivity)
    linarith
  obtain ⟨M,large⟩ := eventually_atTop.1
    (often.and ((rivals h V ready old live 0 ε paid).and (eventually_gt_atTop (0:ℕ))))
  obtain ⟨n,high,L,late,bound,offers⟩ := reach M
  have lo := (large n high).1
  have one := (large n high).2.2
  have used := (large L (high.trans late)).2.1 _ (quoted x v 0 L)
  have upper := aggregate _ _ _ _ _ offers
  have small : balance x v L 0 ≤ ε*L := by
    rw [balance,Nat.sub_zero]; linarith
  have less : (L:ℝ) ≤ C*(n:ℝ) := by exact_mod_cast bound
  have final := (lo.trans upper).trans (mul_le_mul_of_nonneg_left
    (small.trans (mul_le_mul_of_nonneg_left less paid.le)) (Nat.cast_nonneg _))
  linarith [mul_lt_mul_of_pos_right slope (Nat.cast_pos.mpr one : 0 < (n:ℝ))]

variable (rec : Record F)
include rec

theorem frequent_word (a : Orders q z) : frequent (occurs F z a) := by
  have pos := mul_pos (weight_pos h q z a) (normalized h z)
  refine ⟨_,half_pos pos,?_⟩
  have high := (entire h V ready old rec live a).eventually (lt_mem_nhds (half_lt_self pos))
  filter_upwards [high,eventually_gt_atTop (0:ℕ)] with n more hn
  exact ((lt_div_iff₀ (by positivity : 0 < (n:ℝ))).mp more).le

def cheaper (x : Run D Ω) (v : Ω) (i d : ℕ) :=
  ∃ a, makes x v i d a ∧ a < x.priceAt v i d

/-- A positive answer has a finite certificate in the observed names.
The certificate can start in the past, and no fixed memory bound is
required. It need not identify a common rival action. -/
def readable (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (i d : ℕ) :=
  cheaper x v i d → ∃ q j t, t+j=i ∧
    ∀ l, item F q l = item F q j → cheaper x v (t+l) d

#print axioms D0.Origin.Path.no_density
#print axioms D0.Origin.Path.frequent_word
end D0.Origin.Path
