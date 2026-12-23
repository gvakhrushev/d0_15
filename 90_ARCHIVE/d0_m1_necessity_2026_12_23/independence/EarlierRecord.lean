import Frequencies

/-! A record exists before the choice of the last public reading.
The old reading can be noisy and its single output has a measured
sum of powers on the signed inputs. All refusals count as misses.
No bound is imposed on the dimensions of the two output sectors. -/
namespace D0.Independent.Echo
open Finset Joint
open scoped RealInnerProductSpace
noncomputable section

namespace TwoRows
variable {X E : Type} [Fintype X] [NormedAddCommGroup E] [InnerProductSpace ℝ E]

theorem estimate (a b c d : E) :
    (⟪a,c⟫ - ⟪b,d⟫)^2 ≤ (‖a‖^2+‖b‖^2)*(‖c‖^2+‖d‖^2) := by
  have h := (abs_sub _ _).trans (add_le_add (abs_real_inner_le_norm a c)
    (abs_real_inner_le_norm b d))
  rw [← sq_abs]
  apply (pow_le_pow_left₀ (abs_nonneg _) h 2).trans
  nlinarith only [sq_nonneg (‖a‖*‖d‖-‖b‖*‖c‖)]

theorem cauchy (z : X → ℝ) (h : X → E) :
    ‖coherent z h‖^2 ≤ (∑ i, z i^2) * total h := by
  have c := sum_mul_sq_le_sq_mul_sq univ (fun i => |z i|) (fun i => ‖h i‖)
  simp only [sq_abs] at c
  have a := norm_sum_le univ (fun i => z i • h i)
  simp only [norm_smul,Real.norm_eq_abs] at a
  exact (pow_le_pow_left₀ (norm_nonneg _) a 2).trans c

theorem off (w z : X → ℝ) (unit : ∑ i, w i^2 = 1)
    (orth : ∑ i, z i * w i = 0) (h : X → E) :
    ‖coherent z h‖^2 ≤ (∑ i, z i^2) * deficit w h := by
  have s : coherent z (fun i => h i - w i • coherent w h) = coherent z h := by
    simp only [coherent,smul_sub,← mul_smul,Finset.sum_sub_distrib,
      ← Finset.sum_smul,orth,zero_smul,sub_zero]
  rw [← defect w unit]
  exact s ▸ cauchy z (fun i => h i - w i • coherent w h)

theorem add (f g : X → ℝ) (h : X → E) :
    coherent (f+g) h = coherent f h + coherent g h := by
  simp only [coherent,Pi.add_apply,add_smul,sum_add_distrib]

end TwoRows

/-- The first index denotes the old outcome. The second is an arbitrary
earlier yes/no event, with no assumed accuracy or orientation. -/
structure Late (X : Type) [Fintype X] where
  E : Type
  [n : NormedAddCommGroup E]
  [i : InnerProductSpace ℝ E]
  row : Bool → Bool → X → E
  full : ∀ f : X → ℝ,
    (∑ a : Bool, ∑ b : Bool, ‖coherent f (row a b)‖^2) = ∑ x, f x^2

attribute [instance] Late.n Late.i

namespace Late
variable {X : Type} [Fintype X] (t : Late X)

def mass (a : Bool) (f : X → ℝ) :=
  ‖coherent f (t.row a true)‖^2+‖coherent f (t.row a false)‖^2

def history (b : Bool) (f : X → ℝ) :=
  ‖coherent f (t.row true b)‖^2+‖coherent f (t.row false b)‖^2

def totalOK := total (t.row true true)+total (t.row true false)

def bias (a : Bool) (w z : X → ℝ) :=
  ⟪coherent w (t.row a true),coherent z (t.row a true)⟫ -
  ⟪coherent w (t.row a false),coherent z (t.row a false)⟫

theorem both (f : X → ℝ) : t.mass true f+t.mass false f = ∑ x, f x^2 := by
  simpa only [Fintype.sum_bool,mass] using t.full f

theorem earlier (f : X → ℝ) : t.history true f+t.history false f = ∑ x, f x^2 := by
  have h := t.both f
  unfold mass at h
  unfold history
  linarith only [h]

theorem positive (a : Bool) (f : X → ℝ) : 0 ≤ t.mass a f :=
  add_nonneg (sq_nonneg _) (sq_nonneg _)

theorem bounded (a : Bool) (w z : X → ℝ) :
    (t.bias a w z)^2 ≤ t.mass a w * t.mass a z := TwoRows.estimate _ _ _ _

theorem left (w z : X → ℝ) (unit : ∑ x, w x^2 = 1)
    (orth : ∑ x, z x * w x = 0) :
    t.mass true z ≤ (∑ x, z x^2) * (t.totalOK - t.mass true w) := by
  have k := add_le_add (TwoRows.off w z unit orth (t.row true true))
    (TwoRows.off w z unit orth (t.row true false))
  unfold deficit at k
  unfold totalOK mass
  linarith only [k]

end Late
end
end D0.Independent.Echo

/-! When the last reading can instead resolve the signed name,
an earlier event has a diagonal effect. The earlier output may be
noisy, need not carry a correct answer and can have false positives.
The two final readings are alternatives on distinct repetitions. -/
namespace D0.Independent.Echo
open Finset Joint
open scoped RealInnerProductSpace
noncomputable section

namespace Late
variable {X : Type} [Fintype X] (t : Late X)

def diagonal (p : X → ℝ) := ∀ f : X → ℝ,
    t.history true f = ∑ x, f x ^ 2 * p x

def dual (f : X → ℝ) := t.history true f - t.history false f

theorem sign (p : X → ℝ) (ok : t.diagonal p) (f : X → ℝ) :
    t.dual f = ∑ x, f x ^ 2 * (2*p x-1) := by
  have e := t.earlier f
  rw [ok f] at e
  unfold dual
  rw [ok f]
  have h : (∑ x, f x ^ 2 * (2*p x-1)) =
      2*(∑ x, f x ^ 2 * p x) - ∑ x, f x ^ 2 := by
    rw [mul_sum,← sum_sub_distrib]
    exact sum_congr rfl fun i _ => by ring
  linarith only [h,e]

theorem cross (p : X → ℝ) (ok : t.diagonal p) (w z : X → ℝ) :
    t.bias true w z + t.bias false w z = ∑ x, z x*w x*(2*p x-1) := by
  have a : t.dual (w+z) = t.dual w + t.dual z +
      2*(t.bias true w z + t.bias false w z) := by
    simp only [dual,history,bias,TwoRows.add,norm_add_sq_real]
    ring
  simp only [t.sign p ok] at a
  have b : (∑ x, (w+z) x ^ 2 * (2*p x-1)) =
      (∑ x, w x ^ 2 * (2*p x-1)) + (∑ x, z x ^ 2 * (2*p x-1)) +
      2*(∑ x, z x*w x*(2*p x-1)) := by
    rw [mul_sum,← sum_add_distrib,← sum_add_distrib]
    exact sum_congr rfl fun i _ => by rw [Pi.add_apply]; ring
  linarith only [a,b]

end Late

/-- Only the event of interest is needed in the signed-reading setting.
The two responses in 'same' agree before conditioning on the chosen
late setting, with the same physical preparation in both experiments. -/
structure Choice (X : Type) [Fintype X] extends Late X where
  labels : X → X → E
  signed : ∀ i j, i ≠ j → labels i j = 0
  same : ∀ f : X → ℝ,
    toLate.history true f = ∑ i, ‖coherent f (labels i)‖^2

namespace Choice
variable {X : Type} [Fintype X] (t : Choice X)

def rate (i : X) := ‖t.labels i i‖^2

theorem first : t.toLate.diagonal t.rate := by
  intro f
  rw [t.same]
  refine sum_congr rfl fun i _ => ?_
  have n : coherent f (t.labels i) = f i • t.labels i i := by
    unfold coherent
    exact sum_eq_single_of_mem i (mem_univ i) fun j _ ne => by
      rw [t.signed i j (Ne.symm ne),smul_zero]
  rw [n,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs]
  rfl

end Choice
end
end D0.Independent.Echo

/-! A sharp budget for the variation in a previous yes rate. The
public capacity is the measured sum of powers of the old output.
There is no accuracy requirement on the prior yes rate. -/
namespace D0.Independent.Echo
open Finset Joint
noncomputable section

namespace Prior
variable {X : Type} [Fintype X] (w p : X → ℝ)

def mean := ∑ i, w i^2 * p i
def residual (i : X) := w i * (p i - mean w p)
def spread := ∑ i, residual w p i ^ 2

theorem nonneg : 0 ≤ spread w p := sum_nonneg fun _ _ => sq_nonneg _

theorem orth (unit : ∑ i, w i^2 = 1) :
    ∑ i, residual w p i * w i = 0 := by
  calc
    _ = (∑ i, w i^2*p i) - (∑ i, w i^2) * mean w p := by
      rw [sum_mul,← sum_sub_distrib]
      exact sum_congr rfl fun i _ => by unfold residual; ring
    _ = 0 := by rw [unit,one_mul]; exact sub_self _

theorem signal (unit : ∑ i, w i^2 = 1) :
    ∑ i, residual w p i * w i * (2*p i-1) = 2*spread w p := by
  calc
    _ = 2*spread w p + (∑ i, residual w p i * w i) * (2*mean w p-1) := by
      rw [spread,mul_sum,sum_mul,← sum_add_distrib]
      exact sum_congr rfl fun i _ => by unfold residual; ring
    _ = _ := by rw [orth w p unit,zero_mul,add_zero]

theorem stable (live : ∀ i, w i ≠ 0) (zero : spread w p ≤ 0) (i : X) :
    p i = mean w p := by
  have h := le_antisymm zero (nonneg w p)
  rw [spread,sum_eq_zero_iff_of_nonneg (fun _ _ => sq_nonneg _)] at h
  have k := sq_eq_zero_iff.mp (h i (mem_univ i))
  exact sub_eq_zero.mp ((mul_eq_zero.mp k).resolve_left (live i))

/-- Purely scalar step. θ is the old output power on the unnormalized
orthogonal contrast column. V is the squared norm of that column. -/
theorem scalar (V θ ε τ a b : ℝ) (pos : 0 ≤ V) (err : 0 ≤ ε) (small : ε ≤ 1/2)
    (pay : 0 ≤ τ) (hit : θ ≤ V*(ε+τ))
    (good : a^2 ≤ (1-ε)*θ) (bad : b^2 ≤ ε*(V-θ))
    (contrast : a+b = 2*V) :
    V ≤ ε*(1-ε)+τ/2*(1-2*ε) := by
  rcases pos.eq_or_lt with eq|lt
  · rw [← eq]
    exact add_nonneg (mul_nonneg err (by linarith only [small]))
      (mul_nonneg (by positivity) (by linarith only [small]))
  apply le_of_mul_le_mul_left _ lt
  have tr := mul_le_mul_of_nonneg_left hit (show 0 ≤ 1-2*ε by linarith only [small])
  nlinarith only [tr,good,bad,congrArg (fun x => x^2) contrast,sq_nonneg (a-b)]

end Prior

namespace Late
open Prior
variable {X : Type} [Fintype X] (t : Late X) (w p : X → ℝ)

theorem variance (unit : ∑ i, w i^2 = 1) (onWord : t.diagonal p)
    (τ : ℝ) (pos : 0 ≤ τ) (capacity : t.totalOK ≤ 1+τ)
    (small : t.mass false w ≤ 1/2) :
    spread w p ≤ t.mass false w * (1-t.mass false w)+τ/2*(1-2*t.mass false w) := by
  let z := residual w p
  have active : t.mass true w = 1 - t.mass false w := by
    linarith only [t.both w,unit]
  have off : t.mass false z = spread w p - t.mass true z := by
    rw [spread]
    exact eq_sub_of_add_eq' (t.both z)
  have h : t.mass true z ≤ spread w p * (t.mass false w+τ) := by
    apply (t.left w z unit (orth w p unit)).trans
    exact mul_le_mul_of_nonneg_left (by linarith only [capacity,active]) (nonneg w p)
  apply scalar _ _ _ τ (t.bias true w z) (t.bias false w z)
    (nonneg w p) (t.positive false w) small pos h
  · rw [← active]
    exact t.bounded true w z
  · rw [← off]
    exact t.bounded false w z
  · rw [t.cross p onWord]
    exact signal w p unit

end Late

namespace Choice
open Prior
variable {X : Type} [Fintype X] (t : Choice X) (w : X → ℝ)

theorem rigid (unit : ∑ i, w i^2 = 1) (live : ∀ i, w i ≠ 0)
    (capacity : t.totalOK ≤ 1) (hit : t.mass false w = 0) (i j : X) :
    t.rate i = t.rate j := by
  have h := t.toLate.variance w t.rate unit t.first 0 le_rfl
    (by simpa only [add_zero]) (by rw [hit]; norm_num)
  have zero : spread w t.rate ≤ 0 := by simpa [hit] using h
  exact (stable w t.rate live zero i).trans (stable w t.rate live zero j).symm

end Choice
end
end D0.Independent.Echo

/-! A local replacement for the ability to read a full signed name.
Only the rate of a previous event is checked on a phase reversal. -/
namespace D0.Independent.Echo
open D0.Foundation.EmpiricalTheoryFactorization D0GRExecution D0.GRFinish
open Finset Joint
noncomputable section

namespace Late
variable {X : Type} [Fintype X] (t : Late X)

def onName (i : X) := ‖t.row true true i‖^2+‖t.row false true i‖^2

def flip [DecidableEq X] (w : X → ℝ) (i j : X) :=
  w j - if j = i then 2*w i else 0

theorem changed [DecidableEq X] (w : X → ℝ) (i : X) (a b : Bool) :
    coherent (flip w i) (t.row a b) = coherent w (t.row a b) - (2*w i) • t.row a b i := by
  simp [coherent,flip,sub_smul,sum_sub_distrib,ite_smul]

theorem alignment (w : X → ℝ) (unit : ∑ i, w i^2 = 1)
    (cap : t.totalOK ≤ 1) (exactOld : t.mass false w = 0) :
    ∀ i, t.row true true i = w i • coherent w (t.row true true) := by
  have a := t.both w
  rw [exactOld,unit] at a
  have d := Joint.nonneg w unit (t.row true false)
  apply aligned w unit
  unfold totalOK at cap
  unfold mass at a
  unfold deficit at d ⊢
  linarith only [cap,d,a]

theorem checkPhase [DecidableEq X] (w : X → ℝ) (unit : ∑ i, w i^2 = 1)
    (cap : t.totalOK ≤ 1) (exactOld : t.mass false w = 0) (i : X) :
    t.history true (flip w i) - t.history true w =
    4*w i^2*(t.onName i-t.history true w) := by
  have eq := t.alignment w unit cap exactOld i
  unfold mass at exactOld
  have n : coherent w (t.row false true) = 0 := norm_eq_zero.mp (sq_eq_zero_iff.mp
    ((add_eq_zero_iff_of_nonneg (sq_nonneg _) (sq_nonneg _)).mp exactOld).1)
  have k (v : t.E) (z : ℝ) : v - z • v = (1-z) • v := by rw [sub_smul,one_smul]
  simp only [history,t.changed,onName,n,eq,← mul_smul,zero_sub,norm_neg,
    k, norm_smul,Real.norm_eq_abs,sq_abs,mul_pow,norm_zero]
  ring

end Late
end
end D0.Independent.Echo
