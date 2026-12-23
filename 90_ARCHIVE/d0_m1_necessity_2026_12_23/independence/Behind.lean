import LocalCode

/-! Expand the two hidden components of an actual permutation, before
normalizing anything on the visible side. y and z denote input coordinates
in the v,w basis. Only the a=c diagonal must have old a=b. -/
namespace D0.Independent.LocalCode
open scoped ComplexConjugate
open Finset
noncomputable section

structure Binary where
  v : Bool → ℂ
  w : Bool → ℂ
  live : ∀ a, v a ≠ 0

/-- At visible t, first (second) denotes the old letter on completing the
output by false (true). The weight is that of t in the released product,
before multiplying by the amplitude of the missing letter. -/
structure Row where
  b : Bool
  origin : Bool → Bool
  diag : origin b = b
  mass : ℝ
  pos : 0 < mass

namespace Row
variable (t : Row)

def shared := t.origin false ≠ t.origin true
instance : Decidable t.shared := inferInstanceAs (Decidable (t.origin false ≠ t.origin true))

theorem from_hidden (p : t.shared) (c : Bool) : t.origin c = c := by
  have h := t.diag
  unfold shared at p
  cases k : t.b <;> rw [k] at h <;> cases c <;> simp_all

theorem from_visible (p : ¬ t.shared) (c : Bool) : t.origin c = t.b := by
  have h := t.diag
  simp only [shared,ne_eq,not_not] at p
  cases k : t.b <;> rw [k] at h <;> cases c <;> simp_all

theorem fixed : (∀ c, t.origin c = t.b) ↔ ¬ t.shared :=
  ⟨fun h p => p ((h _).trans (h _).symm), t.from_visible⟩

def loss := if t.shared then t.mass^2 else 0

theorem nonneg : 0 ≤ t.loss := by
  unfold loss
  split
  · exact sq_nonneg _
  · exact le_rfl

theorem safe : t.loss = 0 ↔ ∀ c, t.origin c = t.b := by
  rw [t.fixed,loss]
  split
  · next h => simp [h,t.pos.ne']
  · next h => simp [h]

variable (f : Binary)

/-- Actual coefficient, obtained from v(a) w_fresh = mass(t) v(c). -/
def atWord (u y : ℂ) (c : Bool) :=
  (t.mass : ℂ) * f.v c / f.v (t.origin c) * (u * f.v (t.origin c) + y * f.w (t.origin c))

def partV (u y : ℂ) :=
  if t.shared then (t.mass : ℂ) * u
  else (t.mass : ℂ) / f.v t.b * (u * f.v t.b + y * f.w t.b)

def partW (y : ℂ) := if t.shared then (t.mass : ℂ) * y else 0

theorem coordinates (u y : ℂ) (c : Bool) :
    t.atWord f u y c = t.partV f u y * f.v c + t.partW y * f.w c := by
  unfold atWord partV partW
  by_cases p : t.shared
  · rw [if_pos p,if_pos p,t.from_hidden p,mul_div_cancel_right₀ _ (f.live c)]
    ring
  · rw [if_neg p,if_neg p,t.from_visible p,zero_mul,add_zero,div_eq_mul_inv,div_eq_mul_inv]
    ac_rfl

theorem ww (y z : ℂ) :
    t.partW z * conj (t.partW y) = t.loss * (z * conj y) := by
  unfold partW loss
  split <;> simp
  ring

theorem wv (y u z : ℂ) :
    t.partV f u z * conj (t.partW y) = t.loss * (u * conj y) := by
  unfold partV partW loss
  split <;> simp
  ring

end Row

variable {I T J : Type} [Fintype T] (r : I → T → Row)

def weight (i : I) : ℝ := ∑ t, (r i t).loss

theorem nonneg (i) : 0 ≤ weight r i := sum_nonneg fun _ _ => Row.nonneg _

theorem fixed (i) :
    weight r i = 0 ↔ ∀ t c, (r i t).origin c = (r i t).b := by
  simp only [weight,sum_eq_zero_iff_of_nonneg (fun t _ => (r i t).nonneg),
    mem_univ,forall_true_left,Row.safe]

variable [Fintype I] (f : Binary)

/-- Zero-error discrimination forces both cross terms to vanish. The
preparations are normalized and orthogonal on the old input. -/
structure Separate (u y : J → I → ℂ) : Prop where
  unit : ∀ j, test 1 (u j) (u j) + test 1 (y j) (y j) = 1
  off : ∀ j k, k ≠ j → test 1 (u j) (u k) + test 1 (y j) (y k) = 0
  ww : ∀ j k, k ≠ j →
    (∑ i, ∑ t, (r i t).partW (y k i) * conj ((r i t).partW (y j i))) = 0
  wv : ∀ j k, k ≠ j →
    (∑ i, ∑ t, (r i t).partV f (u k i) (y k i) * conj ((r i t).partW (y j i))) = 0

theorem compression {u y : J → I → ℂ} (h : Separate r f u y) :
    Orthogonal (weight r) u y := by
  refine ⟨nonneg r,h.unit,h.off,fun j k ne => ?_,fun j k ne => ?_⟩
  · simpa only [Row.ww,← sum_mul,← Complex.ofReal_sum,test,weight] using h.ww j k ne
  · simpa only [Row.wv,← sum_mul,← Complex.ofReal_sum,test,weight] using h.wv j k ne

end
end D0.Independent.LocalCode
