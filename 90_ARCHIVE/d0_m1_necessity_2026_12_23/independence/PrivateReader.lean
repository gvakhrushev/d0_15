import PrivateLine
import OneDate

/-! Distinguish two old preparations at one final reader. Even an
arbitrary positive homogeneous test must incur a loss on the part in
which the other holder has a private mark orthogonal to the old mark.
Refusal is counted in the loss. -/
namespace D0.Independent.Echo
open Finset
noncomputable section

variable {X H : Type} [Fintype X] [Fintype H] [DecidableEq H]

abbrev Menu (X : Type) := Option X → ℂ

def energy (f : Menu X) := ∑ i, ‖f i‖^2

theorem scaled (s : ℝ) (f : Menu X) : energy (s • f) = s^2*energy f := by
  simp only [energy,Pi.smul_apply,norm_smul,mul_pow,Real.norm_eq_abs,sq_abs,mul_sum]

/-- Upper bound on a receiver's freedom. The outcome zero is accepted
with this weight. All inconclusive outcomes can be assigned to one.
The construction for the converse below uses a genuine projection. -/
structure Observer (X : Type) [Fintype X] where
  yes : Menu X → ℝ
  pos : ∀ f, 0 ≤ yes f
  sub : ∀ f, yes f ≤ energy f
  scale : ∀ (t : ℝ) f, yes (t • f) = t^2*yes f

structure Gate where
  a : ℝ
  b : ℝ
  pos : 0 < b
  ordered : b^2 ≤ a^2
  one : a^2+b^2 = 1

structure Packet (X H : Type) where
  h : H
  e : ℂ
  amp : X → ℂ
  branch : H → X → ℂ

namespace Packet
variable (r : Packet X H) (s : Gate) (t : Observer X)

def column (j : H) (u v : ℝ) : Menu X
  | none => if j = r.h then u • r.e else 0
  | some x => v • (r.amp x * r.branch j x)

def error (j : H) :=
  energy (r.column j s.a s.b) - t.yes (r.column j s.a s.b) +
    t.yes (r.column j (-s.b) s.a)

def loss := ∑ j, r.error s t j

omit [Fintype H] in
theorem nonneg (j : H) : 0 ≤ r.error s t j :=
  add_nonneg (sub_nonneg.mpr (t.sub _)) (t.pos _)

def away (j : H) := ∑ x, ‖r.amp x * r.branch j x‖^2

def leaked := ∑ j, if j = r.h then 0 else r.away j

omit [Fintype H] in
theorem from_other {j : H} (ne : j ≠ r.h) :
    s.b^2 * r.away j ≤ r.error s t j := by
  let z := r.column j 0 1
  have atZ (a b : ℝ) : r.column j a b = b • z := by
    funext x
    cases x <;> simp [column,ne,z]
  have norm : energy z = r.away j := by
    simp [energy,Fintype.sum_option,z,column,ne,away]
  rw [error,atZ,atZ (-s.b),scaled,t.scale,t.scale,norm]
  linarith only [mul_le_mul_of_nonneg_right s.ordered (t.pos z)]

theorem floor : s.b^2 * r.leaked ≤ r.loss s t := by
  rw [leaked,loss,mul_sum]
  refine sum_le_sum fun j _ => ?_
  split
  · rw [mul_zero]
    exact r.nonneg s t j
  · exact r.from_other s t (by assumption)

theorem paid (ok : r.loss s t ≤ 0) {j : H} (ne : j ≠ r.h)
    (x : X) (live : r.amp x ≠ 0) : r.branch j x = 0 := by
  have n := s.pos
  have z : r.error s t j ≤ 0 :=
    (single_le_sum (s := univ) (f := r.error s t) (fun k _ => r.nonneg s t k)
      (mem_univ j)).trans ok
  have bound := le_of_mul_le_mul_left
    (show s.b^2 * r.away j ≤ s.b^2 * 0 by rw [mul_zero]; exact (r.from_other s t ne).trans z)
    (sq_pos_of_pos n)
  have each : ‖r.amp x * r.branch j x‖^2 ≤ 0 :=
    (single_le_sum (s := univ) (f := fun y => ‖r.amp y * r.branch j y‖^2)
      (fun _ _ => sq_nonneg _) (mem_univ x)).trans bound
  exact (mul_eq_zero.mp (norm_eq_zero.mp
    (sq_eq_zero_iff.mp (le_antisymm each (sq_nonneg _))))).resolve_left live

end Packet

def delivery (f : X → H) (h : H) (e : ℂ) (amp : X → ℂ) : Packet X H :=
  ⟨h,e,amp,fun j x => if f x = j then 1 else 0⟩

theorem necessary (f : X → H) (h : H) (e : ℂ) (amp : X → ℂ)
    (live : ∀ x, amp x ≠ 0) (s : Gate) (t : Observer X)
    (ok : (delivery f h e amp).loss s t ≤ 0) : ∀ x, f x = h := by
  intro x
  by_contra bad
  have none := (delivery f h e amp).paid s t ok (j := f x) bad x (live x)
  simp [delivery] at none

end
end D0.Independent.Echo
