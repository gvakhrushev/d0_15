import StopStrict

/-!
Finite positive and negative certificates for a shifted price cap.
A block of three consecutive population ratios and two consecutive
Fibonacci ratios controls the entire infinite rectangle beyond it.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far Filter
open scoped Classical Topology

variable {p r k x y : ℝ} {s t : Zone} {l j n b : ℕ}

open D0.Shared

def crossCheck (s t : Zone) (l j n q : ℕ) :=
  (entries (l+n) s)^2 * Nat.fib (q+3) ≤ (entries n t)^2 * Nat.fib (q+3+j)

def blockOK (s t : Zone) (l j b : ℕ) :=
  ∀ i ≤ 2, ∀ d ≤ 1, crossCheck s t l j (b+i) (b+d)

def upperReceipt (s t : Zone) (l j b : ℕ) :=
  (∀ n < b, joint s (l+n) ≤ j+joint t n) ∧ blockOK s t l j b

private theorem cross_term {x y u v a b : ℕ} (h : x^2*a ≤ y^2*b) (g : u^2*a ≤ v^2*b) :
    (359*x+2574*u)^2*a ≤ (359*y+2574*v)^2*b := by
  have sq : (x*u*a)^2 ≤ (y*v*b)^2 := by
    convert Nat.mul_le_mul h g using 1 <;> ring
  have prod := (Nat.pow_le_pow_iff_left (by decide : 2 ≠ 0)).mp sq
  linarith only [h,g,prod]

private theorem step_rows (ok : blockOK s t l j b) (q : ℕ) (small : q ≤ 1) (i : ℕ) :
    crossCheck s t l j (b+i) (b+q) := by
  induction i using Nat.strong_induction_on with
  | h i ih =>
    by_cases start : i ≤ 2
    · exact ok i start q small
    obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le' (show 3 ≤ i by omega)
    have a := ih i (by omega)
    have u := ih (i+1) (by omega)
    unfold crossCheck at a u ⊢
    rw [← add_assoc b i 1,← add_assoc l (b+i) 1] at u
    rw [← add_assoc b i 3,← add_assoc l (b+i) 3,step_three (l+(b+i)) s,step_three (b+i) t]
    exact cross_term u a

theorem large_table (ok : blockOK s t l j b) (n q : ℕ) (hn : b ≤ n) (hq : b ≤ q) :
    crossCheck s t l j n q := by
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le hn
  obtain ⟨u,rfl⟩ := Nat.exists_eq_add_of_le hq
  clear hq
  induction u using Nat.twoStepInduction with
  | zero => exact step_rows ok 0 (by decide) i
  | one => exact step_rows ok 1 (by decide) i
  | more u a c =>
    have row (w : ℕ) : Nat.fib (b+(u+2)+3+w) =
        Nat.fib (b+u+3+w) + Nat.fib (b+(u+1)+3+w) := by
      rw [show b+(u+2)+3+w=b+u+3+w+2 by omega,Nat.fib_add_two,
        show b+(u+1)+3+w=b+u+3+w+1 by omega]
    have plain : Nat.fib (b+(u+2)+3) = Nat.fib (b+u+3)+Nat.fib (b+(u+1)+3) :=
      row 0
    unfold crossCheck at a c ⊢
    rw [row j,plain,Nat.mul_add,Nat.mul_add]
    exact add_le_add a c

theorem upper_safe (ok : upperReceipt s t l j b) : capped s t l j := by
  intro n
  rcases lt_or_ge n b with small|late
  · exact ok.1 n small
  have cap := large_table ok.2 n (joint t n) late (late.trans (joint_high t n))
  unfold crossCheck at cap
  have paid : (entries n t)^2 ≤ Nat.fib (joint t n+3) := by
    rw [pow_two]; exact covers (t,t) n
  have gt : 0 < (entries n t)^2 := pow_pos (D0.ScenePrice.nonempty n t) _
  have enough := (Nat.mul_le_mul_left ((entries (l+n) s)^2) paid).trans cap
  rw [mul_comm _ ((entries n t)^2),show joint t n+3+j = j+joint t n+3 by omega] at enough
  have lo := Nat.le_of_mul_le_mul_left enough gt
  rw [pow_two] at lo
  exact D0.Shared.at_most lo

#print axioms D0.Origin.Path.large_table
#print axioms D0.Origin.Path.upper_safe
end D0.Origin.Path
