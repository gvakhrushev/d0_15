import Repack

/-!
One transcript for two independently chosen orders, with one two-tick
allowance. Their starting zones can differ. Count answers, not devices.
-/
noncomputable section
namespace D0.Shared
open D0.ScenePrice
open D0.JointTest
open Zone

abbrev Cell := Zone × Zone
def mass (x : Cell) (n : ℕ) := entries n x.1 * entries n x.2

theorem funded (x : Cell) (n : ℕ) : ∃ w, mass x n ≤ Nat.fib (w+3) :=
  ⟨mass x n+2,le_trans (by omega : mass x n ≤ mass x n+2+3)
    (Nat.le_fib_self (by omega))⟩

def fee (x : Cell) (n : ℕ) : ℕ := Nat.find (funded x n)
theorem covers (x : Cell) (n : ℕ) : mass x n ≤ Nat.fib (fee x n + 3) :=
  Nat.find_spec (funded x n)

theorem at_most {x : Cell} {n k : ℕ} (h : mass x n ≤ Nat.fib (k+3)) :
    fee x n ≤ k := Nat.find_min' (funded x n) h

@[simp] theorem empty (x : Cell) : fee x 0 = 0 := by
  apply Nat.eq_zero_of_le_zero
  apply at_most
  rcases x with ⟨s,t⟩
  cases s <;> cases t <;> decide

theorem twelve {i : ℕ} (hi : 0 < i) (x : Cell) : 12 ≤ fee x i := by
  by_contra! cheap
  have small := (covers x i).trans (Nat.fib_mono (show fee x i+3 ≤ 14 by omega))
  have high : 20*20 ≤ mass x i := Nat.mul_le_mul (twenty i _ hi) (twenty i _ hi)
  norm_num at small
  omega

theorem shortage {i : ℕ} (hi : 0 < i) (x : Cell) :
    Nat.fib (fee x i + 2) < mass x i := by
  by_contra! h
  have p := twelve hi x
  rw [show fee x i+2 = (fee x i-1)+3 by omega] at h
  have := at_most h
  omega

theorem from_shortage {i k : ℕ} {x : Cell} (h : Nat.fib (k+2) < mass x i) :
    k ≤ fee x i := by
  by_contra! cheap
  exact h.not_ge ((covers x i).trans (Nat.fib_mono (by omega)))

abbrev Both (x : Cell) (n : ℕ) := Orders n x.1 × Orders n x.2
def index (x : Cell) (n : ℕ) : Both x n ≃ Fin (mass x n) :=
  (Equiv.prodCongr (number n x.1) (number n x.2)).trans finProdFinEquiv

/-- A single answer on a side selected *after* the record was lodged. -/
def question (x : Cell) (n : ℕ) (w : Both x n) :
    (Orders n x.1 ⊕ Orders n x.2) → Prop
  | .inl i => w.1 = i
  | .inr j => w.2 = j

theorem distinct (x : Cell) (n : ℕ) : Separates (question x n) := by
  intro a b eq
  exact Prod.ext ((eq (.inl b.1)).mpr rfl) ((eq (.inr b.2)).mpr rfl)

theorem packing (x : Cell) (n w : ℕ) :
    (∃ T : Ticket (Orders n x.1 ⊕ Orders n x.2),
      T.work ≤ w ∧ T.covers (question x n)) ↔ mass x n ≤ Nat.fib (w+1) := by
  constructor
  · rintro ⟨T,cost,all⟩
    letI : Fintype (Both x n) := Fintype.ofEquiv _ (index x n).symm
    have h := (T.lower (distinct x n) all).trans (Nat.fib_mono (Nat.succ_le_succ cost))
    rwa [Fintype.card_congr (index x n),Fintype.card_fin] at h
  · intro ok
    let f := fun i => if hi : i < mass x n then
        question x n ((index x n).symm ⟨i,hi⟩) else fun _ => False
    obtain ⟨T,cost,all⟩ := full_tree w f
    refine ⟨T,cost,?_⟩
    intro z
    refine ⟨_,all (index x n z).val (lt_of_lt_of_le (Fin.isLt _) ok),?_⟩
    intro q
    simp [f]

/-- Remove the four startup cases before using the common recursion. -/
theorem propagate (P : ℕ → Prop) (h4 : P 4) (h5 : P 5) (h6 : P 6)
    (step : ∀ n, P n → P (n+1) → P (n+3)) : ∀ n, 4 ≤ n → P n := by
  suffices h : ∀ i, P (i+4) ∧ P (i+5) ∧ P (i+6) by
    intro n hn
    simpa only [Nat.sub_add_cancel hn] using (h (n-4)).1
  intro i
  induction i with
  | zero => exact ⟨h4,h5,h6⟩
  | succ i ih => exact ⟨ih.2.1,ih.2.2,step (i+4) ih.1 ih.2.1⟩

theorem right_step (s u : Zone) (i k l j : ℕ)
    (h : k * entries j u ≤ l * entries (i+j) s)
    (g : k * entries (j+1) u ≤ l * entries (i+(j+1)) s) :
    k * entries (j+3) u ≤ l * entries (i+(j+3)) s := by
  rw [← add_assoc] at g
  rw [← add_assoc i j 3,step_three j u,step_three (i+j) s]
  calc
    _ = 359*(k*entries (j+1) u) + 2574*(k*entries j u) := by ring
    _ ≤ 359*(l*entries (i+j+1) s) + 2574*(l*entries (i+j) s) := by omega
    _ = _ := by ring

theorem bases (s u : Zone) (i : ℕ) (h : i = 4 ∨ i = 5 ∨ i = 6) :
    ∀ j, 4 ≤ j → (93*entries i s)*entries j u ≤ 100*entries (i+j) s := by
  apply propagate
  · rcases h with rfl|rfl|rfl <;> cases s <;> cases u <;> decide
  · rcases h with rfl|rfl|rfl <;> cases s <;> cases u <;> decide
  · rcases h with rfl|rfl|rfl <;> cases s <;> cases u <;> decide
  · exact right_step _ _ _ _ _

theorem estimate (s u : Zone) {j : ℕ} (hj : 4 ≤ j) :
    ∀ i, 4 ≤ i → (93*entries i s)*entries j u ≤ 100*entries (i+j) s := by
  apply propagate
  · exact bases _ _ 4 (by simp) j hj
  · exact bases _ _ 5 (by simp) j hj
  · exact bases _ _ 6 (by simp) j hj
  · intro i old next
    rw [step_three i s, show i+3+j = i+j+3 by omega, step_three (i+j) s]
    rw [show i+1+j=i+j+1 by omega] at next
    calc
      _ = 359*(93*entries (i+1) s*entries j u) + 2574*(93*entries i s*entries j u) := by ring
      _ ≤ _ := by
        rw [Nat.mul_add]
        omega

theorem main_bound {i j : ℕ} (hi : 4 ≤ i) (hj : 4 ≤ j) (x y : Cell) :
    fee x i + fee y j ≤ fee x (i+j) := by
  have a := estimate x.1 y.1 hj i hi
  have b := estimate x.2 y.2 hj i hi
  have m : 8649*(mass x i * mass y j) ≤ 10000*mass x (i+j) := by
    unfold mass
    convert Nat.mul_le_mul a b using 1 <;> ring
  have p := shortage (i := i) (by omega) x
  have q := shortage (i := j) (by omega) y
  have r := fib_product (r := fee x i) (q := fee y j)
    (by have := twelve (i := i) (by omega) x; omega)
    (by have := twelve (i := j) (by omega) y; omega)
  rw [mul_assoc] at r
  have pq := Nat.mul_lt_mul_of_lt_of_le p q.le (by omega)
  apply from_shortage
  omega

#print axioms packing
#print axioms estimate
#print axioms main_bound
end D0.Shared
