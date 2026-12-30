import Steering
import Instrument

/-! The physical comparison, including the internal preparation of the
second reference. No quadratic response or unrestricted gates in its inputs. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Device

variable {I H : Type} [Fintype I] [DecidableEq I] {D : Device I H} {t p : ℝ}

/-- Four addressed commands on the same input history. -/
structure Routing (D : Device I H) (t p : ℝ) where
  a : I
  b : I
  c : I
  ab : a ≠ b
  ac : a ≠ c
  bc : b ≠ c
  start : H
  one : H
  tie : H
  three : H
  finish : H
  initial : ∀ j, D.amp start j = if j = a then 1 else 0
  first : D.amp one = act a b (mix t p) (D.amp start)
  second : D.amp tie = act a c (mix t p) (D.amp one)
  third : D.amp three = act c b (mix t p) (D.amp tie)
  fourth : D.amp finish = act a b (mix t p) (D.amp three)

/-- The second reference does not require a second primitive source. -/
theorem Golden.route (G : D.Golden t p) {a b c : I} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : H) (basis : ∀ j, D.amp h j = if j = a then 1 else 0) :
    ∃ r : D.Routing t p, r.start = h ∧ r.a = a ∧ r.b = b ∧ r.c = c := by
  obtain ⟨s, hs, _⟩ := G.gate h a b ab
  obtain ⟨u, hu, _⟩ := G.gate s a c ac
  obtain ⟨v, hv, _⟩ := G.gate u c b bc.symm
  obtain ⟨w, hw, _⟩ := G.gate v a b ab
  exact ⟨⟨a,b,c,ab,ac,bc,h,s,u,v,w,basis,hs,hu,hv,hw⟩, rfl, rfl, rfl, rfl⟩

namespace Routing
variable (r : D.Routing t p)

theorem tied (G : D.Golden t p) :
    D.amp r.tie r.a = (p : ℂ) ∧ D.amp r.tie r.b = (p : ℂ) ∧
    D.amp r.tie r.c = (p : ℂ)*t := by
  have sqT : (t:ℂ)^2 = p := by exact_mod_cast G.square
  simp [r.second, r.first, act, put, mix, r.initial, r.ab.symm, r.ac.symm, r.bc,
    r.bc.symm, ← pow_two, sqT]

theorem routed (G : D.Golden t p) (j : I) :
    D.amp r.finish j = if j = r.b then 1 else 0 := by
  have sqT : (t:ℂ)^2 = p := by exact_mod_cast G.square
  have root : (p:ℂ) + (p:ℂ)^2 = 1 := by exact_mod_cast G.root
  obtain ⟨ha,hb,hc⟩ := r.tied G
  have va : D.amp r.three r.a = (p : ℂ) := by simp [r.third, act, put, r.ac, r.ab, ha]
  have vb : D.amp r.three r.b = (t : ℂ) := by
    simp [r.third, act, put, mix, r.bc, hb, hc]
    linear_combination (t:ℂ) * root
  have vc : D.amp r.three r.c = 0 := by
    simp [r.third, act, put, mix, hb, hc]
    linear_combination (p:ℂ) * sqT
  by_cases ja : j = r.a
  · simp [ja, r.fourth, act, put, mix, r.ab, va, vb, mul_comm]
  by_cases jb : j = r.b
  · simp [jb, r.fourth, act, put, mix, r.ab.symm, va, vb]
    linear_combination root + sqT
  have vz : D.amp r.three j = 0 := by
    by_cases jc : j = r.c
    · exact jc ▸ vc
    · simp [r.third, r.second, r.first, act, put, ja, jb, jc, r.initial]
  simp [r.fourth, act, put, ja, jb, vz]

def inputs (G : D.Golden t p) (first : D.Reads r.start) (last : D.Reads r.finish) :
    Inputs D :=
  ⟨r.a,r.b,r.c,r.ab,r.bc,r.ac,r.start,r.finish,r.initial,r.routed G,first,last⟩

/-- Even if a reference detector has a background, no other functional
dependence on the input is possible on a finitely readable stop. -/
theorem affine (G : D.Golden t p) (first : D.Reads r.start) (last : D.Reads r.finish)
    {u : H} (read : D.Reads u) (j : I) :
    D.out u j = (if j = r.a then D.out r.finish j else D.out r.start j) +
      (D.out r.start r.a - D.out r.finish r.a) * sq (D.amp u j) := by
  have e := (r.inputs G first last).affine G.localControl read j
  rw [Inputs.background] at e
  exact e

/-- The two bases alone suffice if the routed old question is answered. -/
theorem calibrated (G : D.Golden t p) (first : D.Reads r.start) (last : D.Reads r.finish)
    (yes : D.out r.start r.a = 1) (no : D.out r.finish r.a = 0)
    {u : H} (read : D.Reads u) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 :=
  (r.inputs G first last).calibrated G.localControl read yes no j

/-- Only compare the direction of a single tie at the second step.
No numerical probability is specified at any mixed input. -/
theorem square_from_one_comparison (G : D.Golden t p)
    (first : D.Reads r.start) (last : D.Reads r.finish) (mid : D.Reads r.tie)
    (yes : D.out r.start r.a = 1) (order : D.out r.tie r.a ≤ D.out r.tie r.b)
    {u : H} (read : D.Reads u) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 :=
  (r.inputs G first last).one_tie G.localControl read mid yes
    ((r.tied G).1.trans (r.tied G).2.1.symm) order j

end Routing

end D0Audit.Splitter.Device
