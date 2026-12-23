import Minimax

/-!
A complete retained state can carry arbitrary old memory. Early
receipts can give away even the entire preparation. A common delayed
branch only has to be present on pairs giving the same actual B.
The hidden orientation is not an extra input to the state transition.
-/
namespace D0.Independent.Recheck
open D0.GRFinish
noncomputable section

structure Output (M : Type) where
  prob : ℝ
  nn : 0 ≤ prob
  le : prob ≤ 1
  early : M
  late : M

variable {M : Type}

def Output.read (u : Output M) (f : M → ℝ) :=
  u.prob * f u.late + (1-u.prob) * f u.early

theorem Output.unit (u : Output M) {f : M → ℝ} {c : ℝ}
    (h : ∀ w, |f w| ≤ c) : |u.read f| ≤ c := by
  apply (abs_add_le _ _).trans
  rw [abs_mul,abs_mul,abs_of_nonneg u.nn,abs_of_nonneg (sub_nonneg.mpr u.le)]
  linarith only [mul_le_mul_of_nonneg_left (h u.late) u.nn,
    mul_le_mul_of_nonneg_left (h u.early) (sub_nonneg.mpr u.le)]

theorem Output.common (u v : Output M) {f : M → ℝ} {c η : ℝ}
    (h : ∀ w, |f w| ≤ c) (low : η ≤ u.prob) (time : u.prob = v.prob)
    (one : u.late = v.late) : |u.read f - v.read f| ≤ 2*(1-η)*c := by
  have pos := le_trans (abs_nonneg _) (h u.early)
  rw [read,read,← time,one,add_sub_add_left_eq_sub,← mul_sub,abs_mul,
    abs_of_nonneg (sub_nonneg.mpr u.le)]
  have z := (abs_sub _ _).trans (add_le_add (h u.early) (h v.early))
  linarith only [mul_le_mul_of_nonneg_left z (sub_nonneg.mpr u.le),
    mul_le_mul_of_nonneg_right low pos]

variable {q : Reading} {p : Order q} {η : ℝ}

structure Channel (p : Order q) (η : ℝ) (M : Type) where
  give : M → Fin q.size → Bool → Bool → Output M
  same : ∀ w i s, p.send i s false = p.send i (!s) true →
    let u := give w i s false
    let v := give w i (!s) true
    η ≤ u.prob ∧ u.prob = v.prob ∧ u.late = v.late

namespace Channel
variable (d : Channel p η M)

/-- Signed difference on the two equal-weight versions. The input
orientation m changes sign between the paired terms. -/
def gap (f : M → ℝ) (w : M) (i : Fin q.size) (s : Bool) :=
  (d.give w i s false).read f - (d.give w i (!s) true).read f

def split (f : M → ℝ) (w : M) (i : Fin q.size) :=
  (d.gap f w i false + d.gap f w i true)/4

def step (z : Finset (Fin q.size)) (f : M → ℝ) (w : M) :=
  (∑ i ∈ z, d.split f w i) / z.card

def factor (p : Order q) (η : ℝ) (z : Finset (Fin q.size)) := 1-η*p.loss z

theorem twin (i : Fin q.size) (s : Bool) (h : i ∈ p.blind) :
    p.send i s false = p.send i (!s) true := by
  rw [p.blind_iff] at h
  rw [p.opposite]
  cases s <;> simp only [Bool.not_false,Bool.not_true] <;> revert h <;>
    cases p.send i false false <;> cases p.send i true false <;> decide

theorem one {f : M → ℝ} {c : ℝ} (h : ∀ w, |f w| ≤ c)
    (w : M) (i : Fin q.size) :
    |d.split f w i| ≤ c - (if i ∈ p.blind then η*c else 0) := by
  have part (s : Bool) : |d.gap f w i s| ≤ 2*(c - (if i ∈ p.blind then η*c else 0)) := by
    split
    next eq =>
      obtain ⟨k,e,l⟩ := d.same w i s (twin i s eq)
      rw [gap]
      apply (Output.common _ _ h k e l).trans_eq
      ring
    next =>
      unfold gap
      apply (abs_sub _ _).trans
      linarith only [(d.give w i s false).unit h,(d.give w i (!s) true).unit h]
  unfold split
  rw [abs_div,abs_of_pos (show (0:ℝ) < 4 by norm_num),div_le_iff₀ (by norm_num : (0:ℝ) < 4)]
  apply (abs_add_le _ _).trans
  linarith only [part false,part true]

theorem contract (z : Finset (Fin q.size)) (pos : 0 < z.card)
    {f : M → ℝ} {c : ℝ} (h : ∀ w, |f w| ≤ c) (w : M) :
    |d.step z f w| ≤ factor p η z * c := by
  have k : 0 < (z.card:ℝ) := by exact_mod_cast pos
  rw [step,abs_div,abs_of_pos k,div_le_iff₀ k]
  apply (Finset.abs_sum_le_sum_abs _ _).trans
  refine (Finset.sum_le_sum (fun i _ => d.one h w i)).trans_eq ?_
  have e : z.filter (fun i => i ∈ p.blind) = z ∩ p.blind := by ext; simp
  rw [Finset.sum_sub_distrib,← Finset.sum_filter,e]
  simp only [Finset.sum_const,nsmul_eq_mul,factor,Order.loss]
  field_simp

theorem factor_nonnegative (z : Finset (Fin q.size)) (pos : 0 < z.card)
    (h : η ≤ 1) : 0 ≤ factor p η z := by
  have e := (abs_nonneg _).trans (p.contract z pos)
  exact sub_nonneg.mpr ((mul_le_of_le_one_left (p.nonneg z) h).trans (by linarith))

end Channel
end
end D0.Independent.Recheck
