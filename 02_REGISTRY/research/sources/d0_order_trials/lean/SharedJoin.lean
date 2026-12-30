import Shared

/-! The first three demand lengths, in both positions. -/
noncomputable section
namespace D0.Shared
open D0.ScenePrice
open Zone

def limit (x : Cell) : ℕ → ℕ
  | 1 => 12
  | 2 => 25
  | 3 => match x with
    | (.c,.c) => 37
    | _ => 38
  | _ => 0

def ratio (s : Zone) : ℕ → ℕ
  | 1 => 18
  | 2 => 410
  | 3 => match s with
    | .a => 9600
    | .b => 9600
    | .c => 9150
  | _ => 0

theorem short {n : ℕ} (lo : 0 < n) (hi : n < 4) (x : Cell) :
    fee x n ≤ limit x n := by
  apply at_most
  rcases x with ⟨s,t⟩
  have : n = 1 ∨ n = 2 ∨ n = 3 := by omega
  rcases this with rfl|rfl|rfl <;> cases s <;> cases t <;>
    norm_num [mass,entries,D0.Fourteen.counts,limit]

theorem scales {n b : ℕ} (lo : 0 < n) (hi : n < 4) (hb : b = 14 ∨ b = 15) (x : Cell) :
    Nat.fib (b+limit x n) ≤ (ratio x.1 n * ratio x.2 n) * Nat.fib b := by
  rcases x with ⟨s,t⟩
  have : n = 1 ∨ n = 2 ∨ n = 3 := by omega
  rcases this with rfl|rfl|rfl <;> rcases hb with rfl|rfl <;>
    cases s <;> cases t <;> norm_num [ratio,limit]

theorem scaled {n b : ℕ} (lo : 0 < n) (hi : n < 4) (hb : 14 ≤ b) (x : Cell) :
    Nat.fib (b+fee x n) ≤ (ratio x.1 n * ratio x.2 n) * Nat.fib b := by
  refine le_trans (Nat.fib_mono (Nat.add_le_add_left (short lo hi x) b)) ?_
  obtain ⟨i,rfl⟩ := Nat.exists_eq_add_of_le hb
  clear hb
  induction i using Nat.twoStepInduction with
  | zero => exact scales lo hi (by simp) x
  | one => exact scales lo hi (by simp) x
  | more i h g =>
    rw [← add_assoc 14 i 2,show 14+i+2+limit x n = 14+i+limit x n+2 by omega,
      Nat.fib_add_two, Nat.fib_add_two (n := 14+i),mul_add]
    rw [← add_assoc 14 i 1,show 14+i+1+limit x n = 14+i+limit x n+1 by omega] at g
    exact Nat.add_le_add h g

theorem left_factor {i : ℕ} (lo : 0 < i) (hi : i < 4) (s u : Zone) :
    ∀ j, 4 ≤ j → ratio s i * entries j u ≤ entries (i+j) s := by
  have : i = 1 ∨ i = 2 ∨ i = 3 := by omega
  apply propagate
  · rcases this with rfl|rfl|rfl <;> cases s <;> cases u <;> decide
  · rcases this with rfl|rfl|rfl <;> cases s <;> cases u <;> decide
  · rcases this with rfl|rfl|rfl <;> cases s <;> cases u <;> decide
  · intro j h g
    simpa only [one_mul] using
      right_step s u i (ratio s i) 1 j (by simpa only [one_mul] using h)
        (by simpa only [one_mul] using g)

theorem right_factor {j : ℕ} (lo : 0 < j) (hi : j < 4) (s u : Zone) (i : ℕ) :
    ratio u j * entries i s ≤ entries (i+j) s := by
  have : j = 1 ∨ j = 2 ∨ j = 3 := by omega
  have base : ∀ v, ratio u j ≤ entries j v := by
    intro v
    rcases this with rfl|rfl|rfl <;> cases u <;> cases v <;> decide
  have h := concatenate i j (50*ratio u j) (fun v => Nat.mul_le_mul_left _ (base v)) s
  rw [mul_comm (entries i s),mul_assoc] at h
  omega

theorem push {i j : ℕ} {x y : Cell} (lo : 0 < i) (hi : i < 4) (hj : 0 < j)
    {w : Cell} {n : ℕ}
    (bounds : ratio x.1 i * entries j y.1 ≤ entries n w.1 ∧
      ratio x.2 i * entries j y.2 ≤ entries n w.2) :
    fee x i + fee y j ≤ fee w n := by
  have upper := scaled (b := fee y j+2) lo hi (by have := twelve hj y; omega) x
  have gap := shortage hj y
  have both : (ratio x.1 i * ratio x.2 i) * mass y j ≤ mass w n := by
    unfold mass
    convert Nat.mul_le_mul bounds.1 bounds.2 using 1
    ring
  have pos : 0 < ratio x.1 i * ratio x.2 i := by
    rcases x with ⟨s,t⟩
    have : i = 1 ∨ i = 2 ∨ i = 3 := by omega
    rcases this with rfl|rfl|rfl <;> cases s <;> cases t <;> decide
  apply from_shortage
  rw [show fee x i+fee y j+2 = fee y j+2+fee x i by omega]
  exact lt_of_le_of_lt upper (lt_of_lt_of_le (Nat.mul_lt_mul_of_pos_left gap pos) both)

theorem join {i j : ℕ} (hi : 0 < i) (x y : Cell) :
    fee x i + fee y j ≤ fee x (i+j) := by
  by_cases zero : j = 0
  · simp [zero]
  have hj : 0 < j := by omega
  by_cases small : j < 4
  · rw [add_comm (fee x i)]
    exact push hj small hi ⟨right_factor hj small _ _ _,right_factor hj small _ _ _⟩
  have large : 4 ≤ j := by omega
  by_cases head : i < 4
  · exact push hi head hj ⟨left_factor hi head _ _ _ large,left_factor hi head _ _ _ large⟩
  exact main_bound (by omega) large _ _

/-- If the contract pays only even charges and three preparation units,
the minimum is obtained by dropping the low bit of the two-unit fee.
No restriction on a competitor's charge is inferred from a receipt. -/
def evenFee (x : Cell) (n : ℕ) := 2*(fee x n / 2)

theorem even_join {i j : ℕ} (hi : 0 < i) (x y : Cell) :
    evenFee x i + evenFee y j ≤ evenFee x (i+j) := by
  have h := join (j := j) hi x y
  unfold evenFee
  omega

theorem even_fits (x : Cell) (n : ℕ) :
    mass x n ≤ Nat.fib (evenFee x n + 4) := by
  apply (covers x n).trans
  apply Nat.fib_mono
  unfold evenFee
  omega

theorem even_min {n w : ℕ} (x : Cell)
    (ok : mass x n ≤ Nat.fib (2*w+4)) : evenFee x n ≤ 2*w := by
  have h : fee x n ≤ 2*w+1 := at_most ok
  unfold evenFee
  omega

#print axioms join
#print axioms even_join
#print axioms even_fits
#print axioms even_min
end D0.Shared
