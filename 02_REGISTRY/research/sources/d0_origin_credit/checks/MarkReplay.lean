import MarkReach

/-!
Finite repetitions occur on the single actual path, with the
specified controller memory and small balances on the whole span.
No physical reset or concatenation of alternative payments is used.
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

open D0.Meter
variable {y : ℕ → Vertex} {f g : ℕ → ℕ}
open D0.Foundation.M1ClassAdmissibility
variable {b₀ a₀ : Run device Unit} {H U : ℕ → ℕ}
variable {S : Type} {σ : ℕ → S} {a l t₀ : ℕ}

theorem enough_room (j n d : ℕ) (less : j < n) : d+d*j ≤ d*n := by
  rw [Nat.add_comm,← Nat.mul_succ]
  exact Nat.mul_le_mul_left _ less

theorem carry_state (same : causal F σ) (back : σ (i+d) = σ i)
    (start : σ a = σ i)
    (repeatAt : ∀ j < n, item F d (a+d*j) = item F d i) :
    ∀ j ≤ n, σ (a+d*j) = σ i := by
  intro j
  induction j with
  | zero => simpa using start
  | succ j ih =>
    intro le
    rw [Nat.mul_succ,← Nat.add_assoc]
    exact (same (ih (by omega)) (repeatAt j le)).trans back

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

theorem copies (zone : (item F 0 (i+d)).1 = (item F 0 i).1) (n : ℕ) :
    ∃ a, (item F 0 a).1 = (item F 0 i).1 ∧
      ∀ j < n, item F d (a+d*j) = item F d i := by
  induction n with
  | zero => exact ⟨i,rfl,by simp⟩
  | succ n ih =>
    obtain ⟨b,atHome,span⟩ := ih
    obtain ⟨w,ok⟩ := splice rec (zone.trans atHome.symm) (d*n)
    obtain ⟨a,hit,_⟩ := smooth_copy h V ready old rec live w 0
    obtain ⟨first,rest⟩ := ok a hit
    refine ⟨a,congrArg Sigma.fst (shrink rec (Nat.zero_le d) first),?_⟩
    intro j small
    cases j with
    | zero => simpa using first
    | succ j =>
      have before : j < n := by omega
      rw [show a+d*(j+1)=a+d+d*j by ring]
      exact (query rec (enough_room j n d before) rest).trans (span j before)

theorem revisit (same : causal F σ) (somewhere : finiteAt F σ) (often : returnsTo F σ i)
    (back : σ (i+d) = σ i) (zone : (item F 0 (i+d)).1 = (item F 0 i).1) (n M : ℕ) :
    ∃ a ≥ M, quiet x v a (d*n) ∧
      ∀ j < n, σ (a+d*j) = σ i ∧ item F d (a+d*j) = item F d i := by
  obtain ⟨b,q,chosen⟩ := find_anchor h V ready old rec live somewhere
  obtain ⟨l,atHome,steps⟩ := copies h V ready old rec live zone n
  obtain ⟨a,late,word,start,small⟩ :=
    visit h V ready old rec live same chosen often l atHome (d*n) M (d*n)
  have all (j) (lt : j < n) : item F d (a+d*j) = item F d i :=
    (query rec (enough_room j n d lt) word).trans (steps j lt)
  exact ⟨_,late,small,fun j lt => ⟨carry_state same back start all j lt.le,all j lt⟩⟩

#print axioms D0.Origin.Path.enough_room
#print axioms D0.Origin.Path.carry_state
#print axioms D0.Origin.Path.copies
#print axioms D0.Origin.Path.revisit
end D0.Origin.Path
