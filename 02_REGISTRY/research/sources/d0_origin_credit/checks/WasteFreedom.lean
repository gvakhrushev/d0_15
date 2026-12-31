import WasteSignal

/-!
A full time of 345 for all 27-step continuations cannot be demanded at
every cut of the long experiment. The measured slope is strictly below
thirteen. Both affordability and its failure are independently visible.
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

variable (fund : Funded y f)

theorem always_ready_bound {M : ℕ}
    (yes : ∀ j ≥ M, admits (account fund) () (j+1) 27 345) (n : ℕ) :
    (13:ℝ)*n ≤ (account fund).priceAt () M n := by
  have growth : f M + 13*n ≤ f (M+n) := by
    induction n with
    | zero => simp
    | succ n ih =>
      have step := advance_tariff fund (M+n) (yes _ (by omega))
      have paid := paid_nat fund (M+n)
      rw [show M+n.succ=M+n+1 by omega]
      omega
  rw [amount,le_sub_iff_add_le']
  exact_mod_cast growth

theorem late_no (V : VerificationContract P) (ready : supplies emit)
    (live : tests (account fund) () P emit work F c) (M : ℕ) :
    ∃ j ≥ M, ¬ admits (account fund) () (j+1) 27 345 := by
  obtain ⟨p,r,h⟩ := D0.Stationary.roots
  by_contra! every
  have bound : 2 * Real.logb p r < 13 := by linarith [(D0.Far.bounds h).2]
  have tend := (rate h V ready (retained fund) live M).eventually (gt_mem_nhds bound)
  obtain ⟨n,less,pos⟩ := (tend.and (eventually_gt_atTop (0:ℕ))).exists
  exact (always_ready_bound fund every n).not_gt ((div_lt_iff₀ (by positivity : (0:ℝ) < n)).mp less)

theorem far_apart (base : Funded y (D0.Shared.joint s)) (d B : ℕ) :
    let b := internal_bill base 4
    let a := cut_bill b d
    let r := continues b d
    ∃ L, ∀ n ≥ L,
      (account r).priceAt () d n + B < (account a).priceAt () d n ∧
      (account a).priceAt () d n + B < (account b).priceAt () d n ∧
      ¬ servesRights b d n ∧ ¬ (account a).HasRun () d n := by
  intro b a r
  obtain ⟨L,big⟩ := repeated s d B
  refine ⟨L,fun n late => ?_⟩
  obtain ⟨first,last⟩ := two_gaps base d n
  specialize big n late
  have rise : (B:ℝ) < ↑(occasions s (d+n)-occasions s d:ℕ) :=
    Nat.cast_lt.mpr (by omega)
  have lo : (account r).priceAt () d n + B < (account a).priceAt () d n :=
    lt_of_lt_of_le (add_lt_add_right rise _) first
  have hi : (account a).priceAt () d n + B < (account b).priceAt () d n :=
    lt_of_lt_of_le (add_lt_add_right rise _) last
  refine ⟨lo,hi,?_,?_⟩
  · intro yes
    have eq : (account b).priceAt () d n = (account a).priceAt () d n :=
      (actual_price b d n).mp yes
    linarith [Nat.cast_nonneg (α:=ℝ) B]
  intro yes
  have paid : (account r).priceAt () d n = ((account b).quote d n ():ℝ) := by
    unfold r
    rw [amount,bill_at,← past _ _ _ _ le_rfl]
  rw [paid,correct_price yes,(menu_readings _ _).mp (cut_menu b d)] at lo
  unfold a at lo
  linarith [Nat.cast_nonneg (α:=ℝ) B]

#print axioms D0.Origin.Path.always_ready_bound
#print axioms D0.Origin.Path.late_no
#print axioms D0.Origin.Path.far_apart
end D0.Origin.Path
