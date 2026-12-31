import Fourteen

/-!
The two prepared units are available once in a stopping test.
No superadditivity of the price or selection principle is assumed.
-/
noncomputable section
namespace D0.ScenePrice
open D0.Fourteen D0.JointTest
open D0.Foundation.EndogenousActionQuantum

inductive Zone | a | b | c
open Zone

def entries (n : ℕ) : Zone → ℕ
  | a => (counts n).1
  | b => (counts n).2.1
  | c => (counts n).2.2

theorem next_a (n : ℕ) : entries (n+1) a = 11*entries n b + 13*entries n c := rfl
theorem next_b (n : ℕ) : entries (n+1) b = 9*entries n a + 13*entries n c := rfl
theorem next_c (n : ℕ) : entries (n+1) c = 9*entries n a + 11*entries n b := rfl

theorem step_three (n : ℕ) (s : Zone) :
    entries (n+3) s = 359*entries (n+1) s + 2574*entries n s := by
  cases s <;> simp only [next_a, next_b, next_c] <;> ring

theorem three (P : ℕ → Prop) (h2 : P 2) (h3 : P 3) (h4 : P 4)
    (step : ∀ n, 2 ≤ n → P n → P (n+1) → P (n+3)) :
    ∀ n, 2 ≤ n → P n := by
  suffices h : ∀ n, P (n+2) ∧ P (n+3) ∧ P (n+4) by
    intro n hn
    simpa [Nat.sub_add_cancel hn] using (h (n-2)).1
  intro n
  induction n with
  | zero => exact ⟨h2,h3,h4⟩
  | succ n ih => exact ⟨ih.2.1, ih.2.2, step (n+2) (by omega) ih.1 ih.2.1⟩

theorem comparable (s t : Zone) : ∀ n, 2 ≤ n →
    43*entries n s ≤ 50*entries n t := by
  apply three
  · cases s <;> cases t <;> decide
  · cases s <;> cases t <;> decide
  · cases s <;> cases t <;> decide
  · intro n _ h k
    rw [step_three, step_three]
    omega

theorem nonempty (n : ℕ) (s : Zone) : 1 ≤ entries n s := by
  induction n generalizing s with
  | zero => cases s <;> decide
  | succ n ih =>
    have ha := ih a
    have hb := ih b
    have hc := ih c
    cases s <;> simp only [next_a, next_b, next_c] <;> omega

theorem twenty (n : ℕ) (s : Zone) (hn : 0 < n) : 20 ≤ entries n s := by
  obtain ⟨n, rfl⟩ := Nat.exists_eq_succ_of_ne_zero hn.ne'
  have ha := nonempty n a
  have hb := nonempty n b
  have hc := nonempty n c
  cases s <;> simp only [next_a, next_b, next_c] <;> omega

theorem available (n : ℕ) (s : Zone) : ∃ c, entries n s ≤ Nat.fib (c+3) := by
  refine ⟨entries n s+2, ?_⟩
  exact le_trans (by omega : entries n s ≤ entries n s+2+3)
    (Nat.le_fib_self (by omega))

def price (s : Zone) (n : ℕ) := Nat.find (available n s)

theorem fits (s : Zone) (n : ℕ) :
    entries n s ≤ Nat.fib (price s n + 3) := Nat.find_spec (available n s)

theorem minimal {n b : ℕ} {s : Zone} (h : entries n s ≤ Nat.fib (b+3)) :
    price s n ≤ b := Nat.find_min' (available n s) h

@[simp] theorem price_zero (s : Zone) : price s 0 = 0 := by
  apply Nat.eq_zero_of_le_zero
  apply minimal
  cases s <;> decide

theorem five {n : ℕ} (s : Zone) (hn : 0 < n) : 5 ≤ price s n := by
  by_contra! h
  have low := (fits s n).trans (Nat.fib_mono (show price s n + 3 ≤ 7 by omega))
  have := twenty n s hn
  norm_num at low
  omega

theorem edge {n : ℕ} (s : Zone) (hn : 0 < n) :
    Nat.fib (price s n + 2) < entries n s := by
  by_contra! h
  have lt := five s hn
  rw [show price s n + 2 = (price s n - 1)+3 by omega] at h
  have := minimal h
  omega

theorem product_aux : ∀ i j : ℕ, 50*Nat.fib (i+j+12) ≤
    43*Nat.fib (i+7)*Nat.fib (j+7) := by
  have x : ∀ i, (50*Nat.fib (i+12) ≤ 43*Nat.fib (i+7)*Nat.fib 7) ∧
      (50*Nat.fib (i+13) ≤ 43*Nat.fib (i+7)*Nat.fib 8) := by
    intro i
    induction i using Nat.twoStepInduction with
    | zero => norm_num
    | one => norm_num
    | more i ih ih' =>
      rw [show (i+2)+12 = (i+12)+2 by omega, Nat.fib_add_two (n := i+12),
          show (i+2)+13 = (i+13)+2 by omega, Nat.fib_add_two (n := i+13),
          show (i+2)+7 = (i+7)+2 by omega, Nat.fib_add_two (n := i+7)]
      constructor
      · simpa only [Nat.mul_add, Nat.add_mul] using Nat.add_le_add ih.1 ih'.1
      · simpa only [Nat.mul_add, Nat.add_mul] using Nat.add_le_add ih.2 ih'.2
  intro i j
  induction j using Nat.twoStepInduction with
  | zero => exact (x i).1
  | one => exact (x i).2
  | more j ih ih' =>
    rw [show i+(j+2)+12 = (i+j+12)+2 by omega, Nat.fib_add_two (n := i+j+12),
        show j+2+7 = (j+7)+2 by omega, Nat.fib_add_two (n := j+7), Nat.mul_add]
    rw [Nat.mul_add (43*Nat.fib _)]
    exact Nat.add_le_add ih ih'

theorem fib_product {r q : ℕ} (a : 5 ≤ r) (b : 5 ≤ q) :
    50*Nat.fib (r+q+2) ≤ 43*Nat.fib (r+2)*Nat.fib (q+2) := by
  simpa only [show r-5+(q-5)+12 = r+q+2 by omega,
    show r-5+7 = r+2 by omega, show q-5+7 = q+2 by omega]
    using product_aux (r-5) (q-5)

theorem across {j : ℕ} (hj : 0 < j) (u t : Zone) :
    43 * Nat.fib (price u j+2) ≤ 50 * entries j t := by
  by_cases small : j = 1
  · subst j
    have p : price u 1 ≤ 6 := by apply minimal; cases u <;> decide
    have hq := Nat.fib_mono (show price u 1+2 ≤ 8 by omega)
    have := twenty 1 t (by decide)
    norm_num at hq
    omega
  · have hh := edge u hj
    have := comparable u t j (by omega)
    omega

theorem concatenate (i j w : ℕ) (lower : ∀ v, w ≤ 50*entries j v) (s : Zone) :
    entries i s * w ≤ 50*entries (i+j) s := by
  induction i generalizing s with
  | zero =>
    rw [Nat.zero_add]
    have unit : entries 0 s = 1 := by cases s <;> rfl
    rw [unit, one_mul]
    exact lower s
  | succ i ih =>
    have ha := ih a
    have hb := ih b
    have hc := ih c
    rw [Nat.succ_add]
    cases s <;> simp only [next_a,next_b,next_c, Nat.add_mul, Nat.mul_assoc] <;> omega

theorem join {i j : ℕ} (s u : Zone) (hi : 0 < i) :
    price s i + price u j ≤ price s (i+j) := by
  by_cases hj : j = 0
  · simp [hj]
  have hp : 0 < j := by omega
  have h : 0 < Nat.fib (price u j+2) := Nat.fib_pos.mpr (by omega)
  have result : 50 * Nat.fib (price s i + price u j + 2) < 50 * entries (i+j) s := by
    calc
      _ ≤ _ := fib_product (five s hi) (five u hp)
      _ = Nat.fib (price s i + 2) * (43 * Nat.fib (price u j + 2)) := by ring
      _ < entries i s * (43 * Nat.fib (price u j + 2)) :=
        Nat.mul_lt_mul_of_pos_right (edge s hi) (by positivity)
      _ ≤ _ := concatenate i j _ (across hp u) s
  by_contra! cheaper
  have hcut := (fits s (i+j)).trans (Nat.fib_mono
    (show price s (i+j)+3 ≤ price s i + price u j + 2 by omega))
  omega

#print axioms comparable
#print axioms minimal
#print axioms edge
#print axioms fib_product
#print axioms join

end D0.ScenePrice
