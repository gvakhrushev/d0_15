import Continue

noncomputable section
namespace D0.ScenePrice
open Zone

theorem growth (i : ℕ) (s : Zone) :
    20*entries i s ≤ entries (i+1) s ∧ entries (i+1) s ≤ 24*entries i s := by
  induction i generalizing s with
  | zero => cases s <;> decide
  | succ i ih =>
    have ha := ih a
    have hb := ih b
    have hc := ih c
    cases s <;> simp only [next_a,next_b,next_c] at * <;> omega

theorem six_seven (i : ℕ) : Nat.fib (i+13) ≤ 20*Nat.fib (i+7) ∧
    24*Nat.fib (i+8) ≤ Nat.fib (i+15) := by
  induction i using Nat.twoStepInduction with
  | zero => norm_num
  | one => norm_num
  | more i h k =>
    rw [show i+2+13 = i+13+2 by omega, Nat.fib_add_two (n:=i+13),
      show i+2+7 = i+7+2 by omega, Nat.fib_add_two (n:=i+7),
      show i+2+8 = i+8+2 by omega, Nat.fib_add_two (n:=i+8),
      show i+2+15 = i+15+2 by omega, Nat.fib_add_two (n:=i+15)]
    rw [show i+1+13 = i+13+1 by omega,show i+1+7 = i+7+1 by omega,
      show i+1+8 = i+8+1 by omega,show i+1+15 = i+15+1 by omega] at k
    omega

theorem ticks {i : ℕ} (hi : 0 < i) (s : Zone) :
    price s i + 6 ≤ price s (i+1) ∧ price s (i+1) ≤ price s i + 7 := by
  have five' := five s hi
  have est := six_seven (price s i - 5)
  rw [show price s i-5+13 = price s i+8 by omega,
      show price s i-5+7 = price s i+2 by omega,
      show price s i-5+8 = price s i+3 by omega,
      show price s i-5+15 = price s i+7+3 by omega] at est
  have x := growth i s
  have old := edge s hi
  have current := fits s i
  constructor
  · by_contra! cheap
    have small := (fits s (i+1)).trans (Nat.fib_mono
      (show price s (i+1)+3 ≤ price s i+8 by omega))
    omega
  · apply minimal
    omega

theorem first : price a 1 = 6 ∧ price b 1 = 6 ∧ price c 1 = 5 := by
  have a6 : price a 1 ≤ 6 := minimal (by decide)
  have b6 : price b 1 ≤ 6 := minimal (by decide)
  have c5 : price c 1 ≤ 5 := minimal (by decide)
  have c' := five (n := 1) c (by decide)
  have l : ∀ s, 21 < entries 1 s → 6 ≤ price s 1 := by
    intro s hs
    by_contra! cheap
    have h := (fits s 1).trans (Nat.fib_mono (show price s 1 + 3 ≤ 8 by omega))
    norm_num at h
    omega
  exact ⟨le_antisymm a6 (l a (by decide)), le_antisymm b6 (l b (by decide)),
    le_antisymm c5 c'⟩

/-- No long or zero payment is hidden in a restart. -/
theorem restart_ticks (A : ℕ → ℕ) (z : ℕ → Zone) (d i : ℕ) :
    required A z d i + (if i = 0 then 5 else 6) ≤ required A z d (i+1) ∧
    required A z d (i+1) ≤ required A z d i + 7 := by
  have bounds : ∀ (s : Zone) (k : ℕ), i ≤ k →
      price s k + (if i = 0 then 5 else 6) ≤ price s (k+1) ∧ price s (k+1) ≤ price s k + 7 := by
    intro s k h
    by_cases hk : k = 0
    · have : i = 0 := by omega
      cases s <;> simp [hk,this,first.1,first.2.1,first.2.2]
    · have := ticks (Nat.pos_of_ne_zero hk) s
      split <;> omega
  constructor
  · obtain ⟨t,ht,e⟩ := witness A z d i
    have x := from_cut A z d ht (i+1)
    rw [← add_assoc] at x
    have := bounds (z t) (d-t+i) (by omega)
    omega
  · obtain ⟨t,ht,e⟩ := witness A z d (i+1)
    have x := from_cut A z d ht i
    rw [← add_assoc] at e
    have := bounds (z t) (d-t+i) (by omega)
    omega

#print axioms growth
#print axioms ticks
#print axioms first
#print axioms restart_ticks
end D0.ScenePrice
