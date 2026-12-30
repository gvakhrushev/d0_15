import D0.Condensed.TorusDecoderRegister
import Mathlib.Data.Fintype.BigOperators

/-!
# Cost of choosing the digital message before the budget is known

Every binary choice inserts seven coded positions. Words in opposite
subtrees share a permitted noisy report at the depth of the split.
Consequently d prescribed budgets already require 2^d fixed messages.
Each separate budget permits the usual six colours, including on this tree.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT D0.CondensedAnchor
open scoped goldenRatio

noncomputable section

variable {h n K : ℕ}

def tolerance (h : ℕ) : ℝ := if 5 ≤ h then (r/4)*r^h else 0

def chunk : Bool → List Bool
  | false => [true,false,false,false]
  | true => [false,true,true,true,true,true]

theorem chunk_cost (a : Bool) : weightExp (chunk a) = 7 := by cases a <;> decide

theorem chunk_append (u : List Bool) (a : Bool) :
    weightExp (u ++ chunk a) = weightExp u + 7 := by
  induction u with
  | nil => exact chunk_cost a
  | cons x u ih => rw [List.cons_append, weight_cons, ih, weight_cons, Nat.add_assoc]

theorem chunk_bit (u : List Bool) (a : Bool) (s : History) :
    tape (prepend u (prepend (chunk a) s)) (weightExp u) = a := by
  rw [tape_prepend, ← encodeWord_length, next_symbol]
  cases a <;> rfl

theorem chunk_edge (u : List Bool) (a : Bool) :
    z (prepend u (prepend (chunk a) (if a then allA else allB))) =
      z (prepend u (put false allA)) := by
  have eqA : put true allA = allA := by funext i; cases i <;> rfl
  have eqB : put false allB = allB := by funext i; cases i <;> rfl
  cases a <;> rw [cylinder_affine u, cylinder_affine u (put false allA)]
  all_goals simp only [chunk,prepend,Bool.false_eq_true,if_false,if_true,eqA,eqB,z_A,z_B,
    z_allA,z_allB]
  all_goals ring

/-- The same endpoint is an allowed report for *every* continuation on
either side, even through the chosen planar lift. -/
theorem chunk_near (u : List Bool) (hu : 4 ≤ weightExp u) (a : Bool) (s : History) :
    Error (tolerance (weightExp u + 1)) (fromRaw (prepend u (prepend (chunk a) s)))
      (torusCode (fromRaw (prepend u (put false allA)))) := by
  have hr := r_pos
  rw [Error, tolerance,if_pos (by omega)]
  apply zeroPast_near (by positivity)
  rw [← chunk_edge u a,← prepend_append,← prepend_append]
  let v := u ++ chunk a
  have mem (t : History) : z (prepend v t) ∈ Set.Icc (lo v) (hi v) := by
    rw [← cylinder_range]; exact ⟨t,rfl⟩
  apply delta_bound (mem s) (mem (if a then allA else allB))
  rw [hi_eq,add_sub_cancel_left,show weightExp v = weightExp u + 7 from chunk_append _ _]
  calc
    r ^ (weightExp u + 7) ≤ r ^ (weightExp u + 3) * (1/4) := by
      rw [show weightExp u + 7 = weightExp u + 3 + 4 by omega, pow_add _ _ 4]
      exact mul_le_mul_of_nonneg_left (by linarith [r4,r_bounds]) (pow_pos r_pos _).le
    _ = r * (r/4 * r^(weightExp u + 1)) := by rw [pow_add,pow_succ]; ring

def leaves : (n : ℕ) → (Fin n → Bool) → History
  | 0, _ => allA
  | n+1, a => prepend (chunk (a 0)) (leaves n (fun i => a i.succ))

def Supports (b : Word → Fin K) (h : ℕ) : Prop :=
  ∃ d : Fin K → Torus2 → V h, ∀ w y, Error (tolerance h) w y → d (b w) y = block h w

theorem split_forces {b : Word → Fin K} (u : List Bool) (hu : 4 ≤ weightExp u)
    (ok : Supports b (weightExp u + 1)) (a c : Bool) (s t : History)
    (eq : b (fromRaw (prepend u (prepend (chunk a) s))) =
          b (fromRaw (prepend u (prepend (chunk c) t)))) : a = c := by
  obtain ⟨d,hd⟩ := ok
  have x := hd _ _ (chunk_near u hu a s)
  have y := hd _ _ (chunk_near u hu c t)
  rw [eq] at x
  have cuts := (block_iff _ _).mp (x.symm.trans y)
  rw [raw_fromRaw,raw_fromRaw,cut_eq_iff_tape] at cuts
  have e := cuts (weightExp u) (by omega)
  rwa [chunk_bit,chunk_bit] at e

theorem tree_injective (b : Word → Fin K) (n : ℕ) (u : List Bool) (hu : 4 ≤ weightExp u)
    (ok : ∀ j < n, Supports b (weightExp u + 1 + 7*j)) :
    Function.Injective (fun a => b (fromRaw (prepend u (leaves n a)))) := by
  induction n generalizing u with
  | zero => exact fun _ _ _ => Subsingleton.elim _ _
  | succ n ih =>
    intro a c eq
    dsimp only [leaves] at eq
    have s0 : Supports b (weightExp u + 1) := by simpa using ok 0 (by omega)
    have first := split_forces u hu s0 _ _ _ _ eq
    rw [← first, ← prepend_append, ← prepend_append] at eq
    have rest : (fun i : Fin n => a i.succ) = (fun i : Fin n => c i.succ) := by
      apply ih (u ++ chunk (a 0)) (by rw [chunk_append]; omega) _ eq
      intro j hj
      rw [chunk_append,show weightExp u + 7 + 1 + 7*j = weightExp u + 1 + 7*(j+1) by omega]
      exact ok (j+1) (by omega)
    funext i
    refine Fin.cases first (fun j => congrFun rest j) i

theorem tree_budget {b : Word → Fin K} (ok : ∀ j < n, Supports b (5 + 7*j)) :
    2^n ≤ K := by
  have bound := tree_injective b n [true,true,true,true] (by decide) ok
  simpa using Fintype.card_le_of_injective _ bound

end

end D0.Condensed.TorusDecoder
