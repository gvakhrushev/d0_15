import PathCredit

/-!
Insert the unique refund in the Book 03 increment. Work and both
prices are evaluated at one terminal date. The probability assigned to
a specific next name is obtained independently from the actual counts.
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

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (old : SingleBill.retest x) (rec : Record F) (live : tests x v P emit work F c)
include h V ready old rec live

open D0.Bias.EdgeBill

theorem prices (read : Reading x v F) (a : Orders d z) (e : Orders 1 (arriving d z a))
    (m : ℕ) :
    let T := d+1+m
    let t := arriving d z a
    let u := arriving 1 t e
    let J := stepPrice p r k t e
    ∃ i j, returns read a T i ∧ returns read (D0.Bias.attach d z a e) T j ∧
      Tendsto (SingleBill.gross x v z t u T d) atTop (𝓝 (2*J)) ∧
      Tendsto (SameRun.increment i j) atTop (𝓝 J) ∧
      Tendsto (fun n => SingleBill.gross x v z t u T d n - SameRun.increment i j n) atTop (𝓝 J) := by
  let T := d+1+m
  let t := arriving d z a
  let u := arriving 1 t e
  let J := stepPrice p r k t e
  have first : d ≤ T := by unfold T; omega
  have last : d+1 ≤ T := by unfold T; omega
  obtain ⟨i,hi,_,_,one⟩ := refund h V ready old rec live read a first
  obtain ⟨j,hj,_,_,two⟩ := refund h V ready old rec live read (D0.Bias.attach d z a e) last
  rw [D0.Bias.complete] at two
  have credit : Tendsto (SameRun.increment i j) atTop (𝓝 J) := by
    unfold SameRun.increment
    rw [one,two]
    have lim := (one_answer h z u last).sub (one_answer h z t first)
    rw [show k*↑(d+1:ℕ) + potential p r z u - (k*d + potential p r z t) = J by
      unfold J stepPrice potential u
      push_cast
      ring] at lim
    exact lim
  have net : Tendsto (fun n => SingleBill.gross x v z t u T d n - SameRun.increment i j n)
      atTop (𝓝 J) := by
    have lin (n : ℕ) : SingleBill.gross x v z t u T d n - SameRun.increment i j n =
        x.priceAt v (d+1) n / (n:ℝ) + Competition.offset t u m n := by
      unfold SameRun.increment
      rw [one,two]
      exact SingleBill.window x v z t u d m n
    simp_rw [lin]
    have amount := (rate h V ready old live (d+1)).add (offset_limit h t u m)
    rw [show 2*k+(potential p r t u-k) = J by unfold J stepPrice u; ring] at amount
    exact amount
  have gross := net.add credit
  change Tendsto (fun n => SingleBill.gross x v z t u T d n - SameRun.increment i j n +
    SameRun.increment i j n) atTop (𝓝 (J+J)) at gross
  simp only [sub_add_cancel,← two_mul] at gross
  exact ⟨i,j,hi,hj,gross,credit,net⟩

theorem law_and_cost (read : Reading x v F) (a : Orders d z) (e : Orders 1 (arriving d z a))
    (m : ℕ) :
    let T := d+1+m
    let t := arriving d z a
    let u := arriving 1 t e
    let J := stepPrice p r k t e
    Tendsto (fun n => empirical F z (D0.Bias.attach d z a e) n / empirical F z a n)
      atTop (𝓝 (p ^ (-J))) ∧
    ∃ i j, returns read a T i ∧ returns read (D0.Bias.attach d z a e) T j ∧
      Tendsto (SingleBill.gross x v z t u T d) atTop (𝓝 (2*J)) ∧
      Tendsto (SameRun.increment i j) atTop (𝓝 J) ∧
      Tendsto (fun n => SingleBill.gross x v z t u T d n - SameRun.increment i j n) atTop (𝓝 J) :=
  ⟨law h V ready old rec live a e,prices h V ready old rec live read a e m⟩

#print axioms D0.Origin.Path.prices
#print axioms D0.Origin.Path.law_and_cost
end D0.Origin.Path
