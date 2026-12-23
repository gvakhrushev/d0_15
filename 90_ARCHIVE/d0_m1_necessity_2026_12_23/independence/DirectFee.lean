import Anchor
import Socket

/-!
Two endpoints of each actual paid contact. The determinant uses the
power on P to Q, not the normalized product observed at the last issue.
Local and between-program splices take place only in comparison trials.
-/
namespace D0.Independent.Join
open D0.Independent.CommonCode D0.Independent.Fold
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] [DecidableEq I] {L : Law (PairName I)}

structure Step (L : Law (PairName I)) where
  enter : Cut L
  leave : Cut L
  earlier : Reference
  later : Reference

namespace Step
variable (s t : Step L)

def base := s.earlier.charge s.later

theorem positive : 0 < s.base := div_pos s.earlier.pos s.later.pos

def raw (x y : PairName I) := s.base * s.leave.head y / s.enter.head x

theorem real_edge {x y : PairName I} {a : ℝ}
    (move : s.enter.head x * (a / s.base) = s.leave.head y) :
    s.raw x y = a := by
  rw [raw,← move]
  field_simp [s.positive.ne',(s.enter.pos x).ne']

def fee (j : ℝ → ℝ) : Fee I :=
    fun a b => j (s.raw (b,b) (a,b))

def fixedFee (j : ℝ → ℝ) := s.fee j (fun _ => (false,true)) (fun _ => (true,false))

structure Uniform : Prop where
  before : Local s.enter
  after : Local s.leave

/-- Only the reference branch ever travels alone. It is open
at both sites. The two common crossings need no separate Q output. -/
structure Matched (v : Equiv.Perm (Word I)) : Prop where
  before : s.enter.Link t.enter (together v)
  after : s.leave.Link t.leave (together v)
  first : s.earlier.tested L t.earlier
  last : s.later.tested L t.later

theorem transported {v : Equiv.Perm (Word I)} (h : s.Matched t v)
    (x y : PairName I) :
    t.raw (together v x) (together v y) = s.raw x y := by
  simp only [raw,base,Cut.agrees h.before,Cut.agrees h.after,
    Reference.neighboring h.first h.last]

theorem move_fee {v : Equiv.Perm (Word I)} (h : s.Matched t v)
    (j : ℝ → ℝ) (a b : Word I) : t.fee j (v a) (v b) = s.fee j a b :=
  congrArg j (s.transported t h (b,b) (a,b))

theorem ordinary (h : s.Uniform) (j : ℝ → ℝ)
    (g : Equiv.Perm (Word I)) (hg : g ∈ wires I) (a b : Word I) :
    s.fee j (g a) (g b) = s.fee j a b := by
  simp only [fee,raw,insensitive _ h.before _ hg,insensitive _ h.after _ hg]

theorem sum_rate [Nonempty I] (h : s.Uniform) (j : ℝ → ℝ) :
    rate (s.fee j) (complete I) = Fintype.card (wires I) * s.fixedFee j := by
  rw [good_rate,orbit]
  have w (g : wires I) : s.fee j (g.val (fun _ => (false,true)))
      (g.val (fun _ => (true,false))) = s.fixedFee j :=
    s.ordinary h j g.val g.property _ _
  simp only [w,Finset.sum_const,Finset.card_univ,nsmul_eq_mul]

/-- On the first contact every pair was already active. -/
def opening (p : Equiv.Perm (Word I)) (j : ℝ → ℝ) :=
  ∑ a, ∑ b, if p a = b then (0:ℝ) else j (s.raw (a,b) (p a,b))

theorem open_eq (p q v : Equiv.Perm (Word I)) (h : s.Matched t v)
    (entry : ∀ a b, s.enter.head (v.symm (q.symm (v (p a))),b) = s.enter.head (a,b))
    (j : ℝ → ℝ) : s.opening p j = t.opening q j := by
  refine Fintype.sum_equiv (p.trans (v.trans q.symm)) _ _ fun a => ?_
  refine Fintype.sum_equiv v _ _ fun b => ?_
  have e := s.transported t h (v.symm (q.symm (v (p a))),b) (p a,b)
  change t.raw (v _,v b) (v (p a),v b) = _ at e
  rw [Equiv.apply_symm_apply] at e
  have f : s.raw (v.symm (q.symm (v (p a))),b) (p a,b) = s.raw (a,b) (p a,b) := by
    rw [raw,raw,entry]
  rw [f] at e
  simp only [Equiv.trans_apply,Equiv.apply_symm_apply,v.injective.eq_iff,e]

end Step
end
end D0.Independent.Join
