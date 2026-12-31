import NamedFive

/-!
At a five-step price above 31 a previous cut already pays for every
later term of the new zone. This removes the need to retain the zone
in that case, and to request a budget of 33 in any case.
-/
noncomputable section
namespace D0.Origin.MeterLaw
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open Zone

theorem widest (s : Zone) (i : ℕ) : entries i s ≤ entries i a := by
  by_cases early : i < 2
  · interval_cases i <;> cases s <;> decide
  suffices ∀ j, 2 ≤ j → entries j s ≤ entries j a from this i (by omega)
  apply three
  · cases s <;> decide
  · cases s <;> decide
  · cases s <;> decide
  · intro n _ first next
    rw [step_three,step_three]
    omega

theorem first_count (z : Zone) (j : ℕ) :
    entries 1 z * entries (j+5) a ≤ 5600000 * entries (1+j) z := by
  by_cases short : j < 2
  · interval_cases j <;> cases z <;> decide
  suffices ∀ n, 2 ≤ n → entries 1 z * entries (n+5) a ≤ 5600000 * entries (1+n) z from
    this j (by omega)
  apply three
  · cases z <;> decide
  · cases z <;> decide
  · cases z <;> decide
  · intro n _ h k
    rw [show n+3+5=n+5+3 by omega,show 1+(n+3)=1+n+3 by omega,
      step_three (n+5),step_three (1+n)]
    rw [show n+1+5=n+5+1 by omega,show 1+(n+1)=1+n+1 by omega] at k
    linarith only [h,k]

theorem product (m j : ℕ) (z u : Zone) (pos : 0 < m) :
    entries m z * entries (5+j) u ≤ 5600000 * entries (m+j) z := by
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le pos
  induction i generalizing z with
  | zero =>
    rw [Nat.add_zero,add_comm 5 j]
    exact (Nat.mul_le_mul_left _ (widest u _)).trans (first_count z j)
  | succ i ih =>
    rw [← add_assoc,show 1+i+1+j=1+i+j+1 by omega]
    have aa := ih a (by omega)
    have bb := ih b (by omega)
    have cc := ih c (by omega)
    cases z <;> simp only [next_a,next_b,next_c] <;> linarith only [aa,bb,cc]

theorem fib_product (i j : ℕ) :
    5600000 * Nat.fib (i+j+6) ≤ Nat.fib (i+7) * Nat.fib (j+33) := by
  have base (v : ℕ) (small : v ≤ 1) (n : ℕ) :
      5600000 * Nat.fib (v+n+6) ≤ Nat.fib (v+7) * Nat.fib (n+33) := by
    induction n using Nat.twoStepInduction with
    | zero => interval_cases v <;> norm_num
    | one => interval_cases v <;> norm_num
    | more n a b =>
      rw [show v+(n+2)+6=v+n+6+2 by omega,show n+2+33=n+33+2 by omega,
        Nat.fib_add_two (n:=v+n+6),Nat.fib_add_two (n:=n+33)]
      rw [show v+(n+1)+6=v+n+6+1 by omega,show n+1+33=n+33+1 by omega] at b
      linarith only [a,b]
  induction i using Nat.twoStepInduction with
  | zero => exact base 0 (by decide) _
  | one => exact base 1 (by decide) _
  | more n a b =>
    rw [show n+2+j+6=n+j+6+2 by omega,show n+2+7=n+7+2 by omega,
      Nat.fib_add_two (n:=n+j+6),Nat.fib_add_two (n:=n+7)]
    rw [show n+1+j+6=n+j+6+1 by omega,show n+1+7=n+7+1 by omega] at b
    linarith only [a,b]

/-- Compare the original windows with no stationarity assumption. -/
theorem extend_five (z u : Zone) {m : ℕ} (pos : 0 < m) (j : ℕ) :
    price z m + price u (5+j) ≤ price z (m+j) + 32 := by
  have a := D0.ScenePrice.edge z pos
  have b := D0.ScenePrice.edge u (by omega : 0 < 5+j)
  have less := Nat.mul_lt_mul_of_lt_of_lt a b
  have work := less.trans_le (product m j z u pos)
  have first := five z pos
  have next := (prices u).2.1.ge.trans (price_mono u (by omega : 5 ≤ 5+j))
  obtain ⟨i,hi⟩ := Nat.exists_eq_add_of_le first
  obtain ⟨l,hl⟩ := Nat.exists_eq_add_of_le next
  have cap := fib_product i l
  rw [hi,hl,show 5+i+2=i+7 by omega,show 31+l+2=l+33 by omega] at work
  have few := Nat.lt_of_mul_lt_mul_left (cap.trans_lt work)
  have small := Work.lower_nat (i:=i+l+4) z (n:=m+j) few
  omega

theorem earlier {q : Tape} {l : Move} (cost : 32 ≤ later (post q l) 5)
    (u : Zone) (j : ℕ) :
    (post q l).now + price u (5+j) ≤ target q (1+(5+j)) := by
  have old := update q l 5
  rw [← settle (post q l),← post_now,(prices _).2.1] at old
  have burden : (post q l).now+32 ≤ target q (1+5) := by omega
  obtain ⟨i,hi,e⟩ := witness q.balance q.zone q.depth (1+5)
  unfold target at burden ⊢
  rw [e] at burden
  have rise := extend_five (q.zone i) u (by omega : 0 < q.depth-i+(1+5)) j
  rw [show q.depth-i+(1+5)+j=q.depth-i+(1+(5+j)) by omega] at rise
  have bound := from_cut q.balance q.zone q.depth hi (1+(5+j))
  omega

#print axioms D0.Origin.MeterLaw.widest
#print axioms D0.Origin.MeterLaw.first_count
#print axioms D0.Origin.MeterLaw.product
#print axioms D0.Origin.MeterLaw.fib_product
#print axioms D0.Origin.MeterLaw.extend_five
#print axioms D0.Origin.MeterLaw.earlier
end D0.Origin.MeterLaw
