import Reprice

/-!
The cost of joining two arbitrary stopping tests never exceeds the two
separate minima by more than two ticks. No restriction on the intermediate
zone. In particular a past with any number of paid cuts has this same
bound on its remaining surcharge over a fresh start.
-/
noncomputable section
namespace D0.ScenePrice
open Zone

theorem ratio_up (u t : Zone) (j : ℕ) : 4 * entries j t ≤ 5 * entries j u := by
  by_cases short : j < 2
  · have : j = 0 ∨ j = 1 := by omega
    rcases this with rfl|rfl <;> cases t <;> cases u <;> decide
  have := comparable t u j (by omega)
  omega

theorem join_upper_count (u : Zone) (j : ℕ) (s : Zone) (i : ℕ) :
    4 * entries (i+j) s ≤ 5 * entries i s * entries j u := by
  induction i generalizing s with
  | zero =>
    rw [Nat.zero_add,show entries 0 s = 1 by cases s <;> rfl, mul_one]
    exact ratio_up u s j
  | succ i ih =>
    have aa := ih a
    have bb := ih b
    have cc := ih c
    rw [Nat.succ_add]
    cases s <;> simp only [next_a,next_b,next_c] <;>
      linarith

theorem two_parts (i : ℕ) : Nat.fib (i+3) ≤ 2*Nat.fib (i+2) := by
  have := Nat.fib_mono (show i+1 ≤ i+2 by omega)
  rw [show i+3 = (i+1)+2 by omega,Nat.fib_add_two,show i+1+1=i+2 by omega]
  omega

theorem upper_cap (i j : ℕ) :
    5 * Nat.fib (i+3) * Nat.fib (j+3) ≤ 4 * Nat.fib (i+j+2+3) := by
  have h := Nat.mul_le_mul (two_parts i) (two_parts j)
  rw [show i+j+2+3 = i+2+(j+2)+1 by omega,Nat.fib_add (i+2) (j+2)]
  linarith

theorem join_upper (s u : Zone) (i j : ℕ) :
    price s (i+j) ≤ price s i + price u j + 2 := by
  have bound := (join_upper_count u j s i).trans
    ((Nat.mul_le_mul (Nat.mul_le_mul_left 5 (fits s i)) (fits u j)).trans
      (upper_cap _ _))
  exact minimal (by omega)

#print axioms join_upper

end D0.ScenePrice
namespace D0.Meter
open D0.ScenePrice

theorem every_restart (q : Tape) (u : Zone) (i j : ℕ) :
    later q (i+j) ≤ later q i + price u j + 2 := by
  obtain ⟨t,ht,eq⟩ := witness q.balance q.zone q.depth (i+j)
  rw [← Nat.add_assoc] at eq
  have a := from_cut q.balance q.zone q.depth ht i
  have b := join_upper (q.zone t) u (q.depth-t+i) j
  have c := settle q i
  have d := settle q (i+j)
  unfold Tape.now target at c d
  omega

theorem future_cap (q : Tape) (paid : solventAt q) (n : ℕ) :
    price (q.zone q.depth) n ≤ later q n ∧ later q n ≤ price (q.zone q.depth) n + 2 := by
  constructor
  · have h := supports_cross q.balance q.zone q.depth (le_refl _) n
    simpa [later] using h
  · have h := every_restart q (q.zone q.depth) 0 n
    simpa only [later, first_bill _ _ _ paid,zero_add] using h

#print axioms every_restart
#print axioms future_cap
end D0.Meter
