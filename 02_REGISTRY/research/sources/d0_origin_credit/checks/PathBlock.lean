import PathShift

/-!
The same pair of dictionaries tests two starting zones. Count their
discounts together. The decisions can depend on the entire prefix.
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

def flag (A : Stream d ℕ) (z : Zone) (i : ℕ) : ℝ :=
  (OneReader.reduced A z d).indicator (1 : ℕ → ℝ) i

def flags (A : Stream d ℕ) (i : ℕ) := flag A .a i + flag A .b i

theorem bounds (A : Stream d ℕ) (z : Zone) (i : ℕ) : 0 ≤ flag A z i ∧ flag A z i ≤ 1 := by
  simp only [flag,Set.indicator_apply,Pi.one_apply]
  split <;> constructor <;> norm_num

theorem count_bounds (A : Stream d ℕ) (i : ℕ) : 0 ≤ flags A i ∧ flags A i ≤ 2 := by
  unfold flags
  constructor <;> linarith [(bounds A .a i).1,(bounds A .b i).1,(bounds A .a i).2,(bounds A .b i).2]

theorem two_fees (h : Scale p r k) (hd : 0 < d) (jump : ∀ i, A.jump i = i+d)
    (left : OneReader.fits_all d .a d t) (right : OneReader.fits_all d .b d u) (i m : ℕ) :
    (sumAt (A.send d) t u i m:ℝ) +
      d * ∑ j ∈ Finset.range m, flags A (i+Calendar.width d*(j+2)) ≤
      (2*k*Calendar.width d + 79/5)*m := by
  rw [sumAt,Nat.cast_sum,Finset.mul_sum,← Finset.sum_add_distrib]
  have add (j : ℕ) : ((notice (A.send d) t i j + notice (A.send d) u i j:ℕ):ℝ) +
      d * flags A (i+Calendar.width d*(j+2)) ≤ 2*k*Calendar.width d + 79/5 := by
    rw [Nat.cast_add,← packet A jump]
    have low (z : Zone) : OneReader.posted A z d ((A.send d).turn i j) +
        d * flag A z ((A.send d).turn i j) ≤ k*Calendar.width d + 79/10 :=
      OneReader.packet_cost h hd hd A z _
    unfold flags
    linarith [low .a,low .b,Serial.fee left A i j,Serial.fee right A i j]
  refine (Finset.sum_le_sum (s:=Finset.range m) (fun j _ => add j)).trans ?_
  rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul,mul_comm]

/-- An observation, with no target work or target law in its statement.
The waiting time in pairs is measured on the actual order clock. -/
structure Probe (x : Run D Ω) (v : Ω) (P : VerificationProtocol) (emit : R → List Bool)
    (work : Expenses ℕ) (A : Stream d ℕ) (N w c b : ℕ) : Prop where
  depth : 0 < d
  fit : Calendar.fitsAt N w d
  jump : ∀ i, A.jump i = i+d
  observed : ∃ t u, OneReader.fits_all d .a d t ∧ OneReader.fits_all d .b d u ∧
    ∃ (q : Observer (A.send d)) (limit : ℕ → ℕ), ∀ i,
      Calendar.width d * limit i ≤ b + c*i ∧ byTime q work (cuts x v) emit N w t u P i (limit i)

theorem block (h : Scale p r k) (V : VerificationContract P) (ready : supplies emit)
    (old : SingleBill.retest x) (pass : Probe x v P emit work A N w c b) (i : ℕ) :
    ∃ m : ℕ, 0 < m ∧ Calendar.width d*m ≤ b+c*i ∧
      x.priceAt v i (Calendar.width d*m) + 16/55 +
        d * ∑ j ∈ Finset.range m, flags A (i+Calendar.width d*(j+2)) <
      (2*k*Calendar.width d + 79/5 + work.limit)*m := by
  have pos := lt_of_lt_of_le (Calendar.width_pos pass.depth) (Calendar.afford pass.fit pass.depth).1
  obtain ⟨t,u,left,right,q,limit,ok⟩ := pass.observed
  obtain ⟨steps,good⟩ := ok i
  obtain ⟨j,early,miss⟩ := before V ready pos (fun s a => ⟨_,(left s).2.1 a⟩)
    (fun s a => ⟨_,(right s).2.1 a⟩) good
  have pay := Serial.transfer (work:=work) h (same_goal old v) pass.depth pass.fit i j
  rw [same_work,Nat.add_zero] at pay
  have extra : (work.total N d i (j+1):ℝ) ≤ (work.limit:ℝ)*(j+1:ℕ) := by
    exact_mod_cast work.bounded N d i (j+1)
  refine ⟨j+1,Nat.succ_pos _,(Nat.mul_le_mul_left _ early).trans steps,?_⟩
  linarith [two_fees h pass.depth pass.jump left right i (j+1)]

#print axioms D0.Origin.Path.bounds
#print axioms D0.Origin.Path.count_bounds
#print axioms D0.Origin.Path.two_fees
#print axioms D0.Origin.Path.block
end D0.Origin.Path
