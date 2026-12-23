import WireBill
import OneCode

/-!
Compare two cuts at matching names. The splice may be a paid permutation.
Checking the end records on the original and crossed runs, and either
diagnostic accounting rule, propagates the relative power *before*
the join. No prealigned record amplitudes are assumed.
-/
namespace D0.Independent.Join
open D0.Independent.Fold D0.Independent.CommonCode
noncomputable section
variable {X : Type} [Fintype X] {L : Law X}

namespace Cut

def via (u : Cut L) (g : Equiv.Perm X) : Cut L where
  head x := u.head (g x)
  tail x := u.tail (g x)
  pos x := u.pos (g x)
  endpos x := u.endpos (g x)
  direct := (L.test _).mpr fun x => u.intact (g x)

inductive Link (u v : Cut L) (g : Equiv.Perm X) : Prop
  | pay (c : Connection L) (energy : c.limit)
      (go : u.forwards (v.via g) (c.power true))
      (back : (v.via g).forwards u (c.power false))
  | order (w r : X → ℝ) (sign : ∀ x, 0 ≤ (w x-1)*(r x-1))
      (go : u.forwards (v.via g) w) (back : (v.via g).forwards u r)

theorem agrees {u v : Cut L} {g : Equiv.Perm X} (test : u.Link v g) (x : X) :
    v.head (g x) = u.head x := by
  have e : u.head = (v.via g).head := by
    cases test with
    | pay c budget go back => exact (c.neutral _ _ go back budget).1
    | order w r sign go back => exact ((u.no_opposite _ go back).mp sign)
  exact (congrFun e x).symm

theorem reciprocal_link (u v : Cut L) (g : Equiv.Perm X) (w : X → ℝ)
    (go : u.forwards (v.via g) w) (back : (v.via g).forwards u w) :
    u.Link v g :=
  .order w w (fun _ => mul_self_nonneg _) go back

theorem chain {n : ℕ} (d : ℕ → Cut L) (x : ℕ → X)
    (cable : ℕ → Equiv.Perm X)
    (tested : ∀ i < n, (d i).Link (d (i+1)) (cable i))
    (carry : ∀ i < n, cable i (x i) = x (i+1)) :
    (d n).head (x n) = (d 0).head (x 0) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [← carry n (by omega),agrees (tested n (by omega))]
    exact ih (fun i hi => tested i (by omega)) (fun i hi => carry i (by omega))

end Cut

abbrev PairName (I : Type) := Word I × Word I

variable {I : Type}

def together (g : Equiv.Perm (Word I)) : Equiv.Perm (PairName I) :=
  Equiv.prodCongr g g

variable [Fintype I] [DecidableEq I] {Ω : Law (PairName I)}

/-- The common-code gates keep every waiting pair waiting and
every admitted pair admitted. Receipt is checked on both sides. -/
structure Local (d : Cut Ω) : Prop where
  one : ∀ i r, d.Link d (together (plain i r))
  star : ∀ i r, d.Link d (together (row i r))

theorem insensitive (d : Cut Ω) (h : Local d) (g : Equiv.Perm (Word I)) (hg : g ∈ wires I)
    (a b : Word I) : d.head (g a,g b) = d.head (a,b) := by
  have e : ∀ t ∈ wires I, ∀ a b, d.head (t a,t b) = d.head (a,b) := by
    intro t ht
    induction ht using Subgroup.closure_induction with
    | mem u hu =>
      intro x y
      rcases hu with ⟨k,r,rfl⟩|⟨k,r,rfl⟩
      · exact Cut.agrees (h.one k r) (x,y)
      · exact Cut.agrees (h.star k r) (x,y)
    | one => exact fun _ _ => rfl
    | mul s t _ _ hs ht =>
      intro x y
      rw [Equiv.Perm.mul_apply,Equiv.Perm.mul_apply,hs,ht]
    | inv t _ ht =>
      intro x y
      simpa using (ht (t.symm x) (t.symm y)).symm
  exact e g hg a b

end
end D0.Independent.Join
