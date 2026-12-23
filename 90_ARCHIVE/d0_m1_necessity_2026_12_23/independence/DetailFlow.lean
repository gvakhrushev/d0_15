import WorkFlow

/-! The passive return at an arbitrary binary birth. At this node the
two columns are (a,b) and (-b,a), and only the second row is delayed.
Use the very same tree for the ordinary inclusion and for its details. -/
namespace D0.Independent.Paths
noncomputable section

structure Letter where
  a : ℝ
  b : ℝ
  left : 0 < a
  right : 0 < b
  one : a^2+b^2 = 1

inductive Tree (X : Type)
  | leaf : X → Tree X
  | node : Letter → Tree X → Tree X → Tree X

namespace Tree
variable {X : Type} (v : X → ℝ)

def total : Tree X → ℝ
  | leaf x => (v x)^2
  | node _ l r => total l + total r

def coarse : Tree X → ℝ
  | leaf x => v x
  | node c l r => c.a * coarse l + c.b * coarse r

def loss : Tree X → ℝ
  | leaf _ => 0
  | node c l r => loss l + loss r + c.a^2 * (c.a * coarse v r - c.b * coarse v l)^2

def floor (d : ℝ) : Tree X → Prop
  | leaf _ => True
  | node c l r => d ≤ c.a^2 ∧ floor d l ∧ floor d r

def fromRoot : Tree X → ℝ → Prop
  | leaf x, z => v x = z
  | node c l r, z => fromRoot l (c.a*z) ∧ fromRoot r (c.b*z)

def distance : Tree X → ℝ → ℝ
  | leaf x, z => (v x-z)^2
  | node c l r, z => distance l (c.a*z) + distance r (c.b*z)

variable (t : Tree X)

theorem compare (z : ℝ) : t.distance v z = t.total v - 2*z*t.coarse v + z^2 := by
  induction t generalizing z with
  | leaf x => simp only [distance,total,coarse]; ring
  | node c l r a b =>
    rw [distance,a,b,total,coarse]
    linear_combination z^2*c.one

theorem detail (c : Letter) (x y : ℝ) :
    x^2+y^2 - (c.a*x+c.b*y)^2 = (c.a*y-c.b*x)^2 := by
  linear_combination -(x^2+y^2)*c.one

theorem control {d : ℝ} (h : t.floor d) :
    d*(t.total v - (t.coarse v)^2) ≤ t.loss v ∧
    t.loss v ≤ t.total v - (t.coarse v)^2 := by
  induction t with
  | leaf x => simp [total,loss,coarse]
  | node c l r a b =>
    obtain ⟨s,al,br⟩ := h
    obtain ⟨lo,hi⟩ := a al
    obtain ⟨lo',hi'⟩ := b br
    have k := detail c (l.coarse v) (r.coarse v)
    have u := mul_le_mul_of_nonneg_right s (sq_nonneg (c.a * r.coarse v - c.b * l.coarse v))
    have j : c.a^2 ≤ 1 := by linarith only [c.one,sq_nonneg c.b]
    have e := mul_le_of_le_one_left (sq_nonneg (c.a * r.coarse v - c.b * l.coarse v)) j
    rw [total,coarse,loss]
    constructor
    · linear_combination lo + lo' + d*k + u
    linear_combination hi + hi' - k + e

theorem valid : ∃ d : ℝ, 0 < d ∧ t.floor d := by
  suffices ∀ p > (0:ℝ), ∃ d : ℝ, 0 < d ∧ d ≤ p ∧ t.floor d by
    obtain ⟨d,u,_,h⟩ := this 1 one_pos
    exact ⟨d,u,h⟩
  have weak (a : Tree X) {d e : ℝ} (le : d ≤ e) (h : a.floor e) : a.floor d := by
    induction a with
    | leaf => trivial
    | node _ _ _ l r => exact ⟨le.trans h.1,l h.2.1,r h.2.2⟩
  induction t with
  | leaf => exact fun p h => ⟨p,h,le_rfl,trivial⟩
  | node c l r a b =>
    intro p h
    obtain ⟨s,u,w,z⟩ := a (min p (c.a^2)) (lt_min h (pow_pos c.left _))
    obtain ⟨d,g,i,j⟩ := b s u
    exact ⟨d,g,i.trans (w.trans (min_le_left _ _)),i.trans (w.trans (min_le_right _ _)),
      weak _ i z,j⟩

theorem nonneg : 0 ≤ t.loss v := by
  induction t with
  | leaf => exact le_rfl
  | node c l r a b => exact add_nonneg (add_nonneg a b) (mul_nonneg (sq_nonneg _) (sq_nonneg _))

theorem radius (h : ∀ x, 0 ≤ v x) : 0 ≤ t.coarse v := by
  induction t with
  | leaf x => exact h x
  | node c l r a b => exact add_nonneg (mul_nonneg c.left.le a) (mul_nonneg c.right.le b)

theorem weights (h : ∀ x, 0 ≤ v x) (e : t.total v = 1) {d : ℝ} (pos : 0 < d)
    (k : t.floor d) :
    d/2 * t.distance v 1 ≤ t.loss v ∧ t.loss v ≤ t.distance v 1 := by
  have a := t.radius v h
  obtain ⟨b,c⟩ := t.control v k
  have u : t.coarse v ≤ 1 := by nlinarith only [t.nonneg v,c,e]
  rw [t.compare,e]
  constructor
  · rw [e] at b
    nlinarith only [b,mul_nonneg pos.le (mul_nonneg a (sub_nonneg.mpr u))]
  nlinarith only [c,e,sq_nonneg (1-t.coarse v)]
end Tree
end
end D0.Independent.Paths
