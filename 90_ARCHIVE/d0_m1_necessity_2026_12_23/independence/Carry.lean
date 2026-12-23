import Recheck
import Intervals

/-! Transport one old orientation to a later end. The decoder may
change with the length, and can use everything saved at that end.
The upper bound even permits arbitrary bounded functions of the
conditional memory state. The matching lower bound uses just one bit. -/
namespace D0.Independent.Recheck
open D0.GRFinish
noncomputable section

variable {M : Type} {q : Reading} {p : Order q} {η : ℝ}

namespace Channel
variable (d : Channel p η M)

theorem read_scale (u : Output M) (f : M → ℝ) (c : ℝ) :
    u.read (fun w => c*f w) = c*u.read f := by
  simp only [Output.read]
  ring

/-- Retain only the cumulative sign of the delivered polarities.
Here f is the previous sign, and g is the newly displayed sign. -/
theorem one_bit (f g : M → ℝ)
    (keep : ∀ w i s m, (d.give w i s m).read g = Order.spin (p.send i s m)*f w)
    (z : Finset (Fin q.size)) (c : ℝ) (w : M) :
    d.step z (fun v => c*g v) w = c * p.gain z * f w := by
  have e (i : Fin q.size) :
      d.split (fun v => c*g v) w i = c * p.signal i false * f w := by
    simp only [split,gap,read_scale,keep,Order.signal,Bool.not_false,Bool.not_true,
      Order.opposite]
    cases p.send i false false <;> cases p.send i true false <;>
      norm_num [Order.spin] <;> ring
  simp only [step,e,Order.gain,← Finset.sum_mul,← Finset.mul_sum]
  ring

end Channel

variable {x : ℕ → ℝ} {a : ∀ n, Pool (x n)} {p : ∀ n, Order (a n).q}

structure Run (p : ∀ n, Order (a n).q) (η : ℝ) (M : Type) where
  unit : η ≤ 1
  pos : 0 < η
  issue : ∀ n, Channel (p n) η M

namespace Run
variable (d : Run p η M) (z : ∀ n, (a n).Group)

def factor (p : ∀ n, Order (a n).q) (η : ℝ) (z : ∀ n, (a n).Group) (n : ℕ) := Channel.factor (p n) η (z n).val

theorem factor_nn (n : ℕ) (h : η ≤ 1) :
    0 ≤ factor p η z n :=
  Channel.factor_nonnegative _ ((a n).occupied.trans_eq (z n).property.symm) h

/-- Conditional expectation of an arbitrary final statistic multiplied by
the product of the orientation signs. The right-end sign supplies precisely
this statistic for a comparison of the two possible left ends. -/
def segment (k : ℕ) : ℕ → (M → ℝ) → M → ℝ
  | 0, f => f
  | n+1, f => segment k n ((d.issue (n+k)).step (z (n+k)).val f)

theorem size (k n : ℕ) (f : M → ℝ) (c : ℝ) (h : ∀ w, |f w| ≤ c) (w : M) :
    |d.segment z k n f w| ≤ (∏ i ∈ Finset.range n, factor p η z (i+k)) * c := by
  induction n generalizing f c with
  | zero => simpa [segment] using h w
  | succ n ih =>
    rw [segment, Finset.prod_range_succ, mul_assoc]
    exact ih _ _ ((d.issue (n+k)).contract _
      ((a (n+k)).occupied.trans_eq (z (n+k)).property.symm) h)

def test :=
  ∃ k : ℕ, ∃ b : ℝ, 0 < b ∧ ∀ n : ℕ, ∃ (f : M → ℝ) (w : M),
    (∀ v, |f v| ≤ 1) ∧ b ≤ |d.segment z k n f w|

def audible := ∀ z, d.test z

theorem finite (ok : d.test z) : Relay.finite_tests (factor p η z) := by
  obtain ⟨k,b,pos,h⟩ := ok
  refine ⟨k,b,pos,fun n => ?_⟩
  obtain ⟨f,w,wk,e⟩ := h n
  have l := e.trans (d.size z k n f 1 wk w)
  rw [mul_one] at l
  exact l.trans (le_abs_self _)

/-- The rate at which blind ranks have an indistinguishable component
is bounded below on the actual branch. No conjectured lower bound on
a precision threshold or success probability of the decoder occurs. -/
theorem necessary (ok : d.audible) : Summable fun n => (a n).floorLoss := by
  choose b low _ using fun n => (a n).worst (p n)
  have nn (i : ℕ) := mul_nonneg d.pos.le (a i).bounds.1
  have lim (i : ℕ) : |factor p η b i| ≤ 1-η*(a i).floorLoss := by
    rw [abs_of_nonneg (factor_nn b i d.unit)]
    exact sub_le_sub_left (mul_le_mul_of_nonneg_left (low i) d.pos.le) _
  have r := Relay.necessary nn lim ((Relay.coherent _).mpr (d.finite b (ok b)))
  simpa only [← mul_assoc,inv_mul_cancel₀ d.pos.ne',one_mul] using r.mul_left η⁻¹

structure Display (d : Run p η M) where
  start : M
  read : ℕ → M → ℝ
  sign : ∀ n w, |read n w| = 1
  keep : ∀ n w i s m, ((d.issue n).give w i s m).read (read (n+1)) =
    Order.spin ((p n).send i s m)*read n w

theorem trace (r : d.Display) (k n : ℕ) (c : ℝ) (w : M) :
    d.segment z k n (fun v => c*r.read (n+k) v) w =
      c * (∏ i ∈ Finset.range n, (p (i+k)).gain (z (i+k)).val) * r.read k w := by
  induction n generalizing c with
  | zero => simp [segment]
  | succ n ih =>
    rw [segment, Nat.succ_add]
    rw [show (d.issue (n+k)).step (z (n+k)).val (fun v => c*r.read (n+k+1) v) =
      (fun v => c*(p (n+k)).gain (z (n+k)).val*r.read (n+k) v)
        from funext ((d.issue (n+k)).one_bit _ _ (r.keep (n+k)) _ c)]
    rw [ih,Finset.prod_range_succ]
    ring

theorem enough (r : d.Display) (h : Relay.survives a p) : d.audible := by
  intro t
  obtain ⟨k,b,pos,m⟩ := (Relay.coherent _).mp ((Relay.old_question _).mp (h t))
  refine ⟨k,b,pos,fun n => ⟨(fun v => 1*r.read (n+k) v),r.start,
    fun v => by simp [r.sign],?_⟩⟩
  rw [d.trace t r,one_mul,abs_mul,r.sign,mul_one]
  exact m n

end Run
end
end D0.Independent.Recheck
