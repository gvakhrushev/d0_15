import MarkLaw

/-!
A verifier for a Boolean discount is strictly weaker than one
that can read the charges. The latter cannot have finite range in
even one cylinder of the names once the serial trials hold.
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

def pricesKnown (x : Run D Ω) (v : Ω) (F : ∀ d : ℕ, D0.Bias.Stream d ℕ) (σ : ℕ → S) :=
  ∀ {i j d}, σ i = σ j → item F d i = item F d j → x.priceAt v i d = x.priceAt v j d

theorem sum_replays (same : ∀ j < n, x.priceAt v (a+d*j) d = x.priceAt v i d) :
    x.priceAt v a (d*n) = (n:ℝ)*x.priceAt v i d := by
  induction n with
  | zero => simp [Run.priceAt,Run.sum]
  | succ n ih =>
    rw [Nat.mul_succ,x.chain,same n (Nat.lt_succ_self n),ih (fun j le => same j (by omega)),Nat.cast_succ]
    ring

theorem separates_ticks (h : Scale p r k) (pos : 0 < d) (x : Run D Ω) (v : Ω) (i : ℕ) :
    ∃ n : ℕ, 0 < n ∧ 3 < |(n:ℝ)*x.priceAt v i d - 2*k*(d*n:ℕ)| := by
  have irr : Irrational (2*k) := by
    simpa using (irrational h).natCast_mul (m:=2) (by decide)
  obtain ⟨b,eq⟩ := price_tick x v i d
  have ne : x.priceAt v i d ≠ 2*k*d := by rw [eq]; exact ((irr.mul_natCast pos.ne').ne_nat b).symm
  let e := x.priceAt v i d - 2*k*d
  have ep : 0 < |e| := abs_pos.mpr (sub_ne_zero.mpr ne)
  obtain ⟨n,big⟩ := exists_nat_gt (3/|e|)
  have hp : 0 < (n:ℝ) := lt_trans (by positivity) big
  refine ⟨n,Nat.cast_pos.mp hp,?_⟩
  rw [Nat.cast_mul,show (n:ℝ)*x.priceAt v i d-2*k*(d*(n:ℝ))=n*e by unfold e; ring,
    abs_mul,abs_of_pos hp]
  exact (div_lt_iff₀ ep).mp big

variable (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
  (rec : Record F) (fund : Funded y f) (live : tests (account fund) () P emit work F c)
  (same : causal F σ) (somewhere : finiteAt F σ)
include h V ready rec fund live same somewhere

theorem varying_loop (often : returnsTo F σ i) (pos : 0 < d)
    (back : σ (i+d) = σ i) (zone : (item F 0 (i+d)).1 = (item F 0 i).1) :
    ∃ b, σ b = σ i ∧ item F d b = item F d i ∧
      (account fund).priceAt () b d ≠ (account fund).priceAt () i d := by
  by_contra! fixed
  obtain ⟨n,np,large⟩ := separates_ticks h pos (account fund) () i
  obtain ⟨a,_,small,got⟩ :=
    revisit h V ready (retained fund) rec live same somewhere often back zone n 0
  have eq := sum_replays (n:=n) (a:=a) (d:=d)
    (fun j le => fixed _ (got j le).1 (got j le).2)
  have low := (quote_window h fund a (d*n) (Nat.mul_pos pos np)).1.trans_le
    ((account fund).covers () a (d*n))
  have high := quiet_max h fund small (Nat.mul_pos pos np) le_rfl
  rw [← eq] at large
  exact large.not_ge (abs_le.mpr ⟨by linarith,by linarith⟩)

theorem no_price_reader : ¬ pricesKnown (account fund) () F σ := by
  intro knows
  obtain ⟨i,q,ok⟩ := find_anchor h V ready (retained fund) rec live somewhere
  have often := back_home (home rec ok)
  obtain ⟨d,pos,back,zone⟩ := return_after often 0
  obtain ⟨_,eq,word,no⟩ := varying_loop h V ready rec fund live same somewhere often pos back zone
  exact no (knows eq word)

#print axioms D0.Origin.Path.sum_replays
#print axioms D0.Origin.Path.separates_ticks
#print axioms D0.Origin.Path.varying_loop
#print axioms D0.Origin.Path.no_price_reader
end D0.Origin.Path
