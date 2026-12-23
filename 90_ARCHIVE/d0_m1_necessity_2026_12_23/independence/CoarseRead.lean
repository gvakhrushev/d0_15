import Affinity
import OneRoot
import ExtraName

/-! No predetermined output or error-free result. Compare the overlap
of the two laws, with all rejections included. For a common prefix
launch the visible comparison restricts each prefix used by the launch. -/
namespace D0.Independent
open scoped RealInnerProductSpace ComplexConjugate
open LocalCode D0.GRFinish Filter Topology Finset
noncomputable section

variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t}
  {u : Track.Releases c} {n : ℕ} (p : FirstPort u n)

theorem Track.Address.laws (a : Track.Address c n) {J E : Type}
    [Fintype J] [NormedAddCommGroup E] [InnerProductSpace ℝ E]
    (m : a.words.X → ℝ) (live : ∀ x, 0 < m x) {s : ℝ} (overlap : s ≠ 0)
    (r : Bright.Experiment J E s (a.bill m a.words.fresh) (a.bill m a.other))
    (ok : r.value^2 ≤ s^2) : a.answered :=
  a.safe m live (r.marginal overlap ok)

namespace LocalCode
variable {I T : Type} [Fintype I] [Fintype T] (r : I → T → Row)

/-- The w-v element comes from the permuted amplitudes. -/
theorem source_cross (f : Binary) (x : I → ℂ) (t : ℝ) :
    (∑ i, ∑ z, ((r i z).partV f (x i) 0 * conj ((r i z).partW (t * x i))).re) =
      t * ∑ i, Complex.normSq (x i) * weight r i := by
  have step (i : I) (z : T) :
      ((r i z).partV f (x i) 0 * conj ((r i z).partW (t * x i))).re =
        t * (Complex.normSq (x i) * (r i z).loss) := by
    rw [Row.wv,map_mul,Complex.conj_ofReal,mul_left_comm (x i),Complex.mul_conj]
    simp only [← Complex.ofReal_mul,Complex.ofReal_re]
    ac_rfl
  simp only [step,← mul_sum,weight]

end LocalCode

/-- Old common prefix, then v or s v+t w. In the hidden v,w frame the
two total inner products are s and t times the mean weight. No assumption
that the second preparation uses a named old prefix or a pure letter. -/
structure FirstPort.Two where
  E : Type
  [normed : NormedAddCommGroup E]
  [ip : InnerProductSpace ℝ E]
  J : Type
  [finite : Fintype J]
  frame : Binary
  x : p.I → ℂ
  total : (∑ i, Complex.normSq (x i)) = 1
  s : ℝ
  t : ℝ
  apart : t ≠ 0
  a : J → E
  b : J → E
  e : J → E
  one : (∑ j, ⟪a j,b j⟫) = s
  other : (∑ j, ⟪a j,e j⟫) = ∑ i, ∑ z,
    ((p.r i z).partV frame (x i) 0 * conj ((p.r i z).partW (t * x i))).re

attribute [instance] FirstPort.Two.normed FirstPort.Two.ip FirstPort.Two.finite

namespace FirstPort.Two
variable {p} (z : p.Two)

def m (i : p.I) := Complex.normSq (z.x i)
def loss := ∑ i, z.m i * weight p.r i
def measured := Bright.affinity z.a z.b z.e

theorem excess : z.s^2 + (z.t * z.loss)^2 ≤ z.measured^2 := by
  have b := Bright.two z.a z.b z.e
  rwa [z.one,z.other,source_cross] at b

theorem each (ok : z.measured^2 ≤ z.s^2) :
    ∀ i, 0 < z.m i → weight p.r i = 0 := by
  have zero : (z.t * z.loss)^2 = 0 :=
    le_antisymm (by linarith only [ok,z.excess]) (sq_nonneg _)
  have gone := (mul_eq_zero.mp (sq_eq_zero_iff.mp zero)).resolve_left z.apart
  unfold loss m at gone
  rw [sum_eq_zero_iff_of_nonneg fun i _ =>
    mul_nonneg (Complex.normSq_nonneg (z.x i)) (nonneg p.r i)] at gone
  exact fun i live => (mul_eq_zero.mp (gone i (mem_univ _))).resolve_left live.ne'

theorem witness (ok : z.measured^2 ≤ z.s^2) :
    ∃ i, (u.address n i).answered := by
  have live : ∃ i, 0 < z.m i := by
    by_contra! h
    have k : (∑ i, z.m i) ≤ 0 := sum_nonpos fun i _ => h i
    unfold m at k
    rw [z.total] at k
    exact one_pos.not_ge k
  obtain ⟨i,h⟩ := live
  exact ⟨p.index i,p.good u i (z.each ok i h)⟩

end FirstPort.Two

def Track.Releases.distinguishes (r : Track.Releases c) :=
  ∃ᶠ m in atTop, ∃ z : FirstPort r m, ∃ w : z.Two, w.measured^2 ≤ w.s^2

theorem Track.Releases.distinguish (h : u.distinguishes) : u.returns := by
  refine h.mono ?_
  rintro m ⟨_,w,h⟩
  exact w.witness h

theorem Track.Releases.strict (z : c.Z) (nz : c.value z ≠ 0) :
    ∀ᶠ m in atTop, ∀ w : FirstPort u m, ∀ q : w.Two, q.s^2 < q.measured^2 := by
  refine (u.eventual_failure z nz).mono fun m late w q => lt_of_not_ge ?_
  intro ok
  obtain ⟨i,here⟩ := q.witness ok
  exact late i here

end
end D0.Independent
