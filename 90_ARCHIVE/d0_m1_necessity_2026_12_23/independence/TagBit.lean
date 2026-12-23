import Detection

/-! The old Boolean mark is the address of one end of the comparison
window. The same draw, score and continuation can be used off and on. -/
namespace D0.Independent.TailTransfer
open Cut Guess Finset
noncomputable section
open scoped Classical

structure TagBit where
  U : Type
  [finite : Fintype U]
  p : U → ℝ
  pos : ∀ u, 0 ≤ p u
  unit : ∑ u, p u = 1
  score : U → ℝ
  radius : ℝ
  room : 0 < radius

attribute [instance] TagBit.finite
namespace TagBit
variable (b : TagBit)

def port : Offer Bool Bool where
  U := b.U
  law := ⟨fun _ => b.p, fun _ => b.pos, fun _ => b.unit⟩
  score _ := b.score
  radius := b.radius
  tag s x _ := if s then (if x then b.radius else -b.radius) else 0
  size s x _ := by cases s <;> cases x <;> simp [abs_of_pos b.room,b.room.le]
  send _ _ y := y

theorem off (x y : Bool) : (b.port.gate false).p x = (b.port.gate false).p y := rfl

theorem works (x : Bool) (u : b.port.U) (h : b.port.possible x u) :
    b.port.out true x u = x := by
  obtain ⟨l,r⟩ := h
  change -b.radius ≤ b.score u at l
  change b.score u < b.radius at r
  cases x
  · change decide (0 ≤ b.score u + -b.radius) = false
    exact decide_eq_false (by linarith)
  change decide (0 ≤ b.score u + b.radius) = true
  exact decide_eq_true (by linarith)

def error := 1-b.port.amount true

theorem test (k : ℕ) (x : Bool) :
    |code k x - view (b.port.gate true) (code (k+1)) x| ≤ b.error := by
  rw [b.port.see,error,← (b.port.law.unit x),Offer.amount]
  conv_lhs =>
    arg 1
    lhs
    rw [← one_mul (code k x),← b.port.law.unit x, sum_mul]
  rw [← sum_sub_distrib,← sum_sub_distrib]
  refine (abs_sum_le_sum_abs _ _).trans (sum_le_sum fun u _ => ?_)
  change |b.p u * code k x - b.p u * code (k+1) (b.port.out true x u)| ≤
    b.p u - (if b.port.possible x u then b.p u else 0)
  rw [← mul_sub,abs_mul,abs_of_nonneg (b.pos u)]
  split
  next h => simp [b.works x u h,code]
  rw [sub_zero]
  apply mul_le_of_le_one_right (b.pos u)
  cases x <;> cases (b.port.out true _ u) <;> norm_num [code]

theorem receive (a : ℕ → TagBit) (s : Summable fun k => (a k).error) :
    ∃ f, essential (fun k => (a k).port) f ∧ same code f :=
  recover _ (fun k => (a k).off) s (fun k => (a k).test k)

end TagBit
end
end D0.Independent.TailTransfer
