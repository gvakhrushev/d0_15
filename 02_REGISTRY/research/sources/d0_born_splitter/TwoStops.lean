import Wire

/-!
Two stops, independent of the input to be tested. There is no
readout hypothesis at the tested input, or at any of the intermediate
transfers. No second basis preparation is used.
-/
set_option autoImplicit false
noncomputable section
open Finset Real
namespace D0Audit.Splitter.Device
variable {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H} {t p : ℝ}
  {a b : I} {s v : H} {z : I → ℂ} {q : I → ℝ} {C : ℝ}

/-- The first redistribution keeps a, the second keeps a reserve c.
In particular, a need not be directly connected to b. -/
theorem Hold.shift (loc : D.Hold) (room : 3 ≤ Fintype.card I) (ne : a ≠ b)
    (start : D.Reads s) (mid : D.Reads v)
    (basis : ∀ j, D.amp s j = if j = a then 1 else 0) :
    Shift (D.Wire a) (sq (D.amp v b)) (D.out v b - D.out s b) where
  pos := sq_nonnegative _
  up := by
    intro r y w fit
    obtain ⟨u,k,d,m,f,g,hb,wb,wa,total⟩ :=
      w.exchange loc room ne start basis (D.amp v b) 0 fit
        (add_nonneg w.bounds.1.1 (sq_nonnegative (D.amp v b))) (by rw [sq_zero,add_zero])
    have yb := loc.restore f mid b hb
    have blank := loc.restore g start b (by rw [wb,basis,if_neg ne.symm])
    exact ⟨d,m,g,wa,by linarith⟩
  down := by
    intro r y w fit
    obtain ⟨u,k,d,m,f,g,hb,wb,wa,total⟩ :=
      w.exchange loc room ne start basis 0 (D.amp v b) (by simpa using w.bounds.1.2)
        (sub_nonneg.mpr fit) (by rw [sq_zero, add_zero, sub_add_cancel])
    have blank := loc.restore f start b (by rw [hb,basis,if_neg ne.symm])
    have yb := loc.restore g mid b wb
    exact ⟨d,m,g,wa,by linarith⟩

/-- Keep j, send the entire complement to a and recover all other
reports on their original dark signals. -/
theorem Hold.from_first (loc : D.Hold) (room : 3 ≤ Fintype.card I)
    (read : D.Reads s) (basis : ∀ j, D.amp s j = if j = a then 1 else 0)
    (first : ∀ {r y}, D.Wire a r y → y = D.out s a - C + C*r)
    (f : D.Frame z q) (j : I) :
    q j = (if j = a then D.out s a - C else D.out s j) + C * sq (z j) := by
  by_cases ja : j = a
  · simpa [ja] using first (f.wire a)
  obtain ⟨c,cj,ca⟩ := spare room j a
  let u := place j a c (z j) (posAmp (1-sq (z j))) 0
  have small : 0 ≤ 1 - sq (z j) := sub_nonneg.mpr (f.wire j).bounds.1.2
  have mass : energy univ u = 1 := by
    unfold u
    rw [placed ja cj ca, sq_posAmp small,sq_zero]
    ring
  obtain ⟨m,g,key⟩ := loc f j u (by simp [u,place]) mass
  have keep (i : I) (hi : i ∉ ({j,a} : Finset I)) : m i = D.out s i := by
    simp only [mem_insert,mem_singleton,not_or] at hi
    exact loc.restore g read i (by simp [basis,u,place,hi.1,hi.2])
  have add := sum_outside {j,a} (g.sum.trans (D.one s).symm) keep
  rw [sum_pair ja,sum_pair ja,key] at add
  have new := first (g.wire a)
  simp [u,place,Ne.symm ja,sq_posAmp small] at new
  rw [if_neg ja]
  linarith

theorem irrational_share (hp : 0 < p) (root : p+p^2 = 1) : Irrational (p^2) := by
  have eq : p = goldenRatio - 1 := by
    have h : (p - (goldenRatio - 1)) * (p + goldenRatio) = 0 := by
      nlinarith [goldenRatio_sq]
    exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_right (add_pos hp goldenRatio_pos).ne')
  rintro ⟨q', e⟩
  apply goldenRatio_irrational
  refine ⟨2-q', ?_⟩
  push_cast
  linarith

namespace Routing
variable (r : D.Routing t p)

include r in
theorem room : 3 ≤ Fintype.card I := by
  have c := card_le_card (subset_univ ({r.a,r.b,r.c} : Finset I))
  simpa [r.ab, r.ac, r.bc] using c

/-- This coefficient is measured from two differences in the stop
records. Its sign has not yet been specified. -/
def gain : ℝ :=
  2 * (D.out r.tie r.b - D.out r.start r.b) + (D.out r.tie r.c - D.out r.start r.c)

theorem step_size (G : D.Golden t p) :
    sq (D.amp r.tie r.b) = p^2 ∧ sq (D.amp r.tie r.c) = 1 - p^2 - p^2 := by
  rw [(r.tied G).2.1, (r.tied G).2.2]
  simp only [sq, norm_mul, Complex.norm_real, Real.norm_eq_abs, sq_abs, mul_pow, G.square]
  constructor
  · trivial
  · linear_combination (p+1) * G.root

theorem two_stops_first (G : D.Golden t p) (start : D.Reads r.start) (mid : D.Reads r.tie)
    {x y : ℝ} (w : D.Wire r.a x y) :
    y = D.out r.start r.a - r.gain + r.gain*x := by
  have B := (G.localControl.hold r.room).shift r.room r.ab start mid r.initial
  have C' := (G.localControl.hold r.room).shift r.room r.ac start mid r.initial
  rw [(r.step_size G).1] at B
  rw [(r.step_size G).2] at C'
  have back : Shift (D.Wire r.a) (1 - p^2)
      (r.gain - (D.out r.tie r.b - D.out r.start r.b)) := by
    unfold gain
    convert B.add C' using 1 <;> ring
  exact B.forced back (fun f => f.bounds) (D.closed_wire r.a)
    (irrational_share G.hp G.root)
    (fun f => f.endpoint (G.localControl.hold r.room) start r.initial) w

/-- In particular the conclusion holds simultaneously in every possible
joint limit, at all phases, even with arbitrary internal history. -/
theorem two_stops_affine (G : D.Golden t p) (start : D.Reads r.start) (mid : D.Reads r.tie)
    (f : D.Frame z q) (j : I) :
    q j = (if j = r.a then D.out r.start r.a - r.gain else D.out r.start j)
        + r.gain * sq (z j) :=
  (G.localControl.hold r.room).from_first r.room start r.initial (r.two_stops_first G start mid) f j

theorem two_stops_gain (G : D.Golden t p) (start : D.Reads r.start) (mid : D.Reads r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b) :
    r.gain = 1 := by
  have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({r.a,r.b} : Finset I))
    (f := D.out r.start) (fun k _ _ => (D.prob _ k).1)
  rw [D.one, sum_pair r.ab, yes] at small
  have eq := (r.tied G).1.trans (r.tied G).2.1.symm
  rw [r.two_stops_affine G start mid (D.actual r.tie) r.a,
    r.two_stops_affine G start mid (D.actual r.tie) r.b, eq, if_pos rfl, if_neg r.ab.symm] at order
  have B := (G.localControl.hold r.room).shift r.room r.ab start mid r.initial
  have cut := B.down ((D.actual r.tie).wire r.a) (by rw [eq])
  rw [eq, sub_self] at cut
  have zero := r.two_stops_first G start mid cut
  linarith [cut.bounds.2.1]

theorem two_stops_square (G : D.Golden t p) (start : D.Reads r.start) (mid : D.Reads r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (f : D.Frame z q) (j : I) : q j = ‖z j‖ ^ 2 := by
  rw [r.two_stops_affine G start mid f, r.two_stops_gain G start mid yes order]
  by_cases ja : j = r.a
  · simp [ja,yes,sq]
  have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({j,r.a} : Finset I))
    (f := D.out r.start) (fun k _ _ => (D.prob _ k).1)
  rw [D.one, sum_pair ja, yes] at small
  have zero : D.out r.start j = 0 := by linarith [(D.prob r.start j).1]
  simp [ja,zero,sq]

/-- The target execution has no readout, regularity or coding hypothesis. -/
theorem universal (G : D.Golden t p) (start : D.Reads r.start) (mid : D.Reads r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    (u : H) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 :=
  r.two_stops_square G start mid yes order (D.actual u) j

end Routing
end D0Audit.Splitter.Device
