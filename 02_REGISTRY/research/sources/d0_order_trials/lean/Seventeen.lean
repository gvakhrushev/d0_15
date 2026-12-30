import Fine
import Mathlib.Data.Finset.Max

/-!
Any seventeen consecutive lengths, arbitrary relative phase. A lower
bound for every competitor comes from a fresh late question. The upper
bound is checked only against the cost of the observed history.
-/
noncomputable section
namespace D0.Far
open D0.Stationary D0.ScenePrice D0.Spot

def narrow (z : ℤ) : Bool :=
  decide (min (6408*z) (6409*z) - 448 <
    1000 * (max (6408*z) (6409*z) / 1000))

def misses (i : Fin 17) :=
  Finset.univ.filter (fun j : Fin 17 => narrow ((j.val:ℤ) - i.val) = true)

theorem eight : ∀ i, (misses i).card ≤ 8 := by decide

theorem necessary {k : ℝ} (lo : 6.408 < k) (hi : k < 6.409)
    {z m : ℤ} (a : 0 ≤ k*z - m) (b : k*z - m < 0.448) : narrow z = true := by
  have h : min (6408*z) (6409*z) - 448 < 1000*m ∧
      1000*m ≤ max (6408*z) (6409*z) := by
    rcases le_total (0:ℤ) z with pos|neg
    · have p : (0:ℝ) ≤ z := by exact_mod_cast pos
      have x := mul_le_mul_of_nonneg_right lo.le p
      have y := mul_le_mul_of_nonneg_right hi.le p
      have l : 6408*(z:ℝ)-448 < 1000*m := by linarith
      have u : 1000*(m:ℝ) ≤ 6409*z := by linarith
      have ll : 6408*z-448 < 1000*m := by exact_mod_cast l
      have uu : 1000*m ≤ 6409*z := by exact_mod_cast u
      omega
    · have p : (z:ℝ) ≤ 0 := by exact_mod_cast neg
      have x := mul_le_mul_of_nonpos_right lo.le p
      have y := mul_le_mul_of_nonpos_right hi.le p
      have l : 6409*(z:ℝ)-448 < 1000*m := by linarith
      have u : 1000*(m:ℝ) ≤ 6408*z := by linarith
      have ll : 6409*z-448 < 1000*m := by exact_mod_cast l
      have uu : 1000*m ≤ 6408*z := by exact_mod_cast u
      omega
  unfold narrow
  rw [decide_eq_true_iff]
  omega

def offset (k : ℝ) (n : ℕ) (i : Fin 17) : ℝ := k*((n+i.val:ℕ):ℝ)+1/2000
def level (k : ℝ) (n : ℕ) (i : Fin 17) : ℕ := ⌊offset k n i⌋₊
def phase (k : ℝ) (n : ℕ) (i : Fin 17) : ℝ := offset k n i - level k n i

variable {p r k : ℝ} (h : Scale p r k)
include h

theorem nine (n : ℕ) (hn : 8 ≤ n) :
    ∃ F : Finset (Fin 17), 9 ≤ F.card ∧ ∀ j ∈ F, ∃ m : ℕ,
      (∀ s, Nat.fib (m+2) < entries (n+j.val) s) ∧
      k*((n+j.val:ℕ):ℝ)+1/2000 < (m:ℝ)+1 := by
  obtain ⟨lo,hi⟩ := bounds h
  obtain ⟨i,_,low⟩ := Finset.exists_min_image Finset.univ (phase k n) Finset.univ_nonempty
  refine ⟨Finset.univ \ misses i,?_,?_⟩
  · rw [Finset.card_sdiff_of_subset (Finset.subset_univ _),Finset.card_univ,Fintype.card_fin]
    have := eight i
    omega
  intro j hj
  have zero : 0 ≤ phase k n i := by
    have positive : 0 ≤ k := by linarith
    exact sub_nonneg.mpr (Nat.floor_le (by unfold offset; positivity))
  have above : 0.448 ≤ phase k n j := by
    by_contra! small
    have a : 0 ≤ phase k n j-phase k n i := sub_nonneg.mpr (low j (Finset.mem_univ _))
    have b : phase k n j-phase k n i < 0.448 := by linarith
    have diff : phase k n j-phase k n i =
        k*((((j.val:ℤ)-i.val):ℤ):ℝ) -
          ((((level k n j:ℤ)-level k n i):ℤ):ℝ) := by
      unfold phase offset
      push_cast
      ring
    rw [diff] at a b
    have incl : j ∈ misses i := Finset.mem_filter.mpr
      ⟨Finset.mem_univ _,necessary lo hi a b⟩
    exact (Finset.mem_sdiff.mp hj).2 incl
  have top : offset k n j < (level k n j:ℝ)+1 := Nat.lt_floor_add_one _
  have wide : 8 ≤ n+j.val := by omega
  have pos : (8:ℝ) ≤ ((n+j.val:ℕ):ℝ) := by exact_mod_cast wide
  have high : (10:ℝ) ≤ level k n j := by
    unfold offset at top
    nlinarith
  unfold phase offset at above
  refine ⟨level k n j,fun s => fine h s wide (by exact_mod_cast high) ?_,top⟩
  linarith

theorem common (n l : ℕ) (hn : 8 ≤ n) (hl : 8 ≤ l) :
    ∃ j : ℕ, j ≤ 16 ∧
    (∃ m : ℕ, (∀ s, Nat.fib (m+2) < entries (n+j) s) ∧
      k*((n+j:ℕ):ℝ)+1/2000 < (m:ℝ)+1) ∧
    (∃ m : ℕ, (∀ s, Nat.fib (m+2) < entries (l+j) s) ∧
      k*((l+j:ℕ):ℝ)+1/2000 < (m:ℝ)+1) := by
  obtain ⟨F,hf,a⟩ := nine h n hn
  obtain ⟨G,hg,b⟩ := nine h l hl
  have size : (F ∪ G).card ≤ 17 := by simpa using Finset.card_le_univ (F ∪ G)
  obtain ⟨j,f,g⟩ := D0.JointTest.nine_of_seventeen F G size hf hg
  exact ⟨j.val,Nat.le_of_lt_succ j.isLt,a j f,b j g⟩

#print axioms eight
#print axioms necessary
#print axioms nine
#print axioms common
end D0.Far
