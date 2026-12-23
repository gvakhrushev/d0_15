import OriginFrame

/-! A different positive payment on every signed name of each copy
cannot hide the contrast. No normalization or prior calibration of
these raw transfers is assumed. -/
namespace D0.Independent.Echo.Frame
open Finset
open scoped RealInnerProductSpace
noncomputable section

theorem Read.orth {Z : Type} [Fintype Z] {v : Bool → Bool → Z → ℝ} (m : Read v)
    (ok : ∀ s j, m.out s j (!j) = 0) (s t : Bool) :
    common (v s false) (v t true) = 0 := by
  have h := ok s false
  have k := ok t true
  rw [← m.gram]
  simp only [Bool.not_true,Bool.not_false] at h k
  rw [h,k,inner_zero_right,inner_zero_left,zero_add]

variable {X : Type} [Fintype X]

/-- γ and f may be different at the two implementations.
They denote amplitudes before optional common normalization. -/
structure Bill (X : Type) where
  γ : Bool → ℝ
  f : Bool → X → ℝ
  paid : ∀ i x, 0 < f i x
  root : ∀ i, 0 < γ i

namespace Bill
variable (b : Bill X) (g : Gate) (d : X → Bool) (r : Reference)

def send (s : Bool) := rolled d (b.f s) s

def openInput (s j : Bool) :=
  if j then basis (-g.b*b.γ s) g.a (b.send d s)
  else basis (g.a*b.γ s) g.b (b.send d s)

def packet (s j : Bool) (x : Option X × r.I) :=
  b.openInput g d s j x.1 * r.state s x.2

variable (m : Read (b.packet g d r))
  (ok : ∀ s j, m.out s j (!j) = 0)

theorem visible (s t : Bool) : common (r.state s) (r.state t) ≠ 0 := by
  have same (i : Bool) : common (r.state i) (r.state i) = 1 := by
    simp only [common,← pow_two,r.unit]
  cases s <;> cases t
  · exact (same _).symm ▸ one_ne_zero
  · exact r.seen
  · rw [show common (r.state true) (r.state false) = r.visibility from
      sum_congr rfl fun _ _ => mul_comm _ _]
    exact r.seen
  · exact (same _).symm ▸ one_ne_zero

include ok in
theorem measured (s t : Bool) :
    common (b.send d s) (b.send d t) = b.γ s*b.γ t := by
  have p : common (b.openInput g d s false) (b.openInput g d t true) *
      common (r.state s) (r.state t) = 0 := by
    rw [← m.orth ok s t]
    unfold common
    rw [Fintype.sum_prod_type,sum_mul]
    refine sum_congr rfl fun i _ => ?_
    rw [mul_sum]
    refine sum_congr rfl fun j _ => ?_
    unfold packet
    ring
  have a := (mul_eq_zero.mp p).resolve_right (visible r s t)
  simp only [openInput,Bool.false_eq_true,↓reduceIte,inner_basis] at a
  have nz : g.a ≠ 0 := by
    intro z
    have e := g.ordered
    rw [z] at e
    nlinarith only [e,sq_pos_of_pos g.pos]
  apply mul_left_cancel₀ (mul_ne_zero nz g.pos.ne')
  linarith only [a]

include ok in
theorem same_ratio (x : X) :
    b.γ true*b.send d false x = b.γ false*b.send d true x := by
  let u := b.send d false
  let v := b.send d true
  have eq : (∑ i, (b.γ true*u i-b.γ false*v i)^2) =
      b.γ true^2 * common u u - 2*b.γ true*b.γ false*common u v +
        b.γ false^2 * common v v := by
    simp only [common,mul_sum,← sum_sub_distrib,← sum_add_distrib]
    exact sum_congr rfl fun i _ => by ring
  have all := b.measured g d r m ok
  unfold u v at eq
  rw [all,all,all] at eq
  apply sub_eq_zero.mp
  apply sq_eq_zero_iff.mp
  apply le_antisymm _ (sq_nonneg _)
  exact (single_le_sum (s := univ) (f := fun i =>
    (b.γ true*b.send d false i-b.γ false*b.send d true i)^2)
    (fun i _ => sq_nonneg _) (mem_univ x)).trans_eq (eq.trans (by ring))

include ok in
theorem no_flip (x : X) : d x ≠ true := by
  intro h
  have a := b.same_ratio g d r m ok x
  simp [send,rolled,h,sign] at a
  linarith only [a,mul_pos (b.root true) (b.paid false x),
    mul_pos (b.root false) (b.paid true x)]

end Bill
end
end D0.Independent.Echo.Frame
namespace D0.Independent.Echo
open D0.GRFinish Frame
noncomputable section

namespace Issue
variable {I : Type} {q : I → Reading} (b : Issue q) (d : Contact) (s : Gate)

/-- Existing deployments may charge an entirely different positive
amount for the two implementations. Accuracy is on this actual data. -/
def actual := ∃ p, ∃ B : Frame.Bill b.X, ∃ r : Reference,
  ∃ m : Read (B.packet s (b.toRun.flags d p) r), ∀ i j, m.out i j (!j) = 0

theorem fromBill (h : b.actual d s) : b.acceptsBoth d s := by
  obtain ⟨p,B,r,m,ok⟩ := h
  exact ⟨p,(Frame.iff_none _ _ _ b.unit b.live).mpr (B.no_flip _ _ r m ok)⟩

end Issue

theorem Use.positive (F : Family) (d : Contact) (s : Gate) (u : Use.Application F)
    (limits : F.Limits) (work : F.Work)
    (take : ∀ t, F.issued t → ∀ n, (u t n).actual d s)
    (issue : ∀ t, F.liftCandidate t → (∀ n, (u t n).acceptsBoth d s) → F.issued t) :
    F.Conclusion :=
  Use.replacements F d s u limits work
    (fun t ht n => (u t n).fromBill d s (take t ht n)) issue

end
end D0.Independent.Echo
