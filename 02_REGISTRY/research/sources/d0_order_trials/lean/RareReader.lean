import SecondMoment
import MixedTree

/-!
One fixed reader per known initial vertex. Its cheap set is chosen
before the observations. The same reader accepts all other packets.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.TwoPrices D0.JointTest D0.Stationary D0.OneReader
open scoped Classical

theorem double (b L : ℕ) : cap (b+L) ≤ cap b * 2^L := by
  induction L with
  | zero => simp
  | succ L ih =>
    rw [pow_succ,← mul_assoc,← Nat.add_assoc]
    apply le_trans _ (Nat.mul_le_mul_right 2 ih)
    cases b+L with
    | zero => decide
    | succ n =>
      rw [show n.succ+1=n+2 by omega,plus]
      have le : cap n ≤ cap (n+1) := Nat.fib_mono (by omega)
      omega

theorem tree {A : Type} [Fintype A] (S : Finset A) {L H : ℕ}
    (lo : 0 < L) (hi : L ≤ H)
    (who : 2 * Fintype.card A ≤ cap H)
    (many : 2 * (S.card * 2^L) ≤ cap H) :
    ∃ t : Ticket A, t.work ≤ H ∧ (∀ u, Fits (fun q => u = q) t H) ∧
      (∀ u ∈ S, Fits (fun q => u = q) t (H-L)) := by
  let b := H-L
  have bL : b+L=H := Nat.sub_add_cancel hi
  have z : 2*S.card ≤ cap b := by
    apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^L by positivity)
    rw [mul_assoc]
    exact many.trans (bL ▸ double b L : cap H ≤ cap b*2^L)
  have room : Fintype.card A + S.card*(cap L-1) ≤ cap (b+L) := by
    have p := (Nat.mul_le_mul_right (cap L) z).trans (D0.TwoPrices.prod b L)
    rw [bL, mul_assoc] at p
    have bnd := Nat.mul_le_mul_left S.card (Nat.sub_le (cap L) 1)
    rw [bL]
    omega
  obtain ⟨t,k,a,e⟩ := (criterion late_equality S b L lo).mpr ⟨by omega,room⟩
  rw [bL] at k a
  exact ⟨t,k,a,e⟩

def ceiling (d L : ℕ) (s : Zone) := price s (d*steps L)+6

def Reader {d : ℕ} (r : ℝ) (f : Feature d) (L : ℕ) (s : Zone)
    (t : Ticket (Packet d (steps L) s)) : Prop :=
  t.work ≤ ceiling d L s ∧
  (∀ u, Fits (fun q => u = q) t (ceiling d L s)) ∧
  (∀ u ∈ cheap r f L s, Fits (fun q => u = q) t (ceiling d L s-L))

theorem blocks {d L : ℕ} (hd : 0 < d) (lo : 0 < L) :
    L ≤ d * steps L := by
  apply le_trans _ (Nat.le_mul_of_pos_left _ hd)
  unfold steps
  apply le_trans _ (Nat.le_mul_of_pos_right _ (by positivity : 0 < 2^L))
  rw [sq]
  exact Nat.le_mul_of_pos_right L lo

variable {p r k : ℝ} {d L : ℕ} (h : Scale p r k)
include h

theorem headroom (n : ℕ) (s : Zone) :
    4*r^n ≤ (cap (price s n+6):ℝ) := by
  have m : 5 * entries n s ≤ cap (price s n+6) := by
    have e := D0.TwoPrices.prod 4 (price s n + 2)
    rw [show cap 4 = 5 by decide, show 4+(price s n+2) = price s n+6 by omega] at e
    exact le_trans (Nat.mul_le_mul_left 5 (D0.ScenePrice.fits s n)) e
  have mm : 5 * (entries n s:ℝ) ≤ (cap (price s n+6):ℝ) := by exact_mod_cast m
  linarith [(counts_est h n s).1]

theorem length (hd : 0 < d) (lo : 0 < L) (s : Zone) :
    L ≤ ceiling d L s ∧ (ceiling d L s:ℝ)+2 ≤ k*(d*steps L:ℕ)+8 := by
  have n := blocks hd lo
  have g := strict_gap h s _ (lo.trans_le n)
  have one := (strict_gap h s 1 (by decide)).1
  have fast : 1 ≤ k := by
    have v : (5:ℝ) ≤ price s 1 := by exact_mod_cast five s (by decide : 0<1)
    norm_num at one
    linarith
  have q : (d*steps L:ℕ) < (price s (d*steps L):ℝ)+2 :=
    lt_of_le_of_lt (le_mul_of_one_le_left (by positivity) fast) g.2
  unfold ceiling
  constructor
  · have v : d*steps L < price s (d*steps L)+2 := by exact_mod_cast q
    omega
  · rw [Nat.cast_add, Nat.cast_ofNat]; linarith [g.1]

theorem ready (f : Feature d) (hd : 0 < d) (lo : 0 < L) (s : Zone) :
    ∃ t, Reader r f L s t := by
  apply tree (cheap r f L s) lo (length h hd lo s).1
  · have x : 2*(Fintype.card (Packet d (steps L) s):ℝ) ≤ cap (ceiling d L s) := by
      unfold ceiling
      linarith [count_all h (steps L) d s,headroom h (d*steps L) s]
    exact_mod_cast x
  · have x : 2*(((cheap r f L s).card:ℝ)*2^L) ≤ cap (ceiling d L s) := by
      unfold ceiling
      linarith [count_rare h f lo s,headroom h (d*steps L) s]
    exact_mod_cast x

#print axioms double
#print axioms tree
#print axioms headroom
#print axioms length
#print axioms ready
end D0.Bias
