import D0.Condensed.TorusDecoderGroups
import Mathlib.Tactic.FinCases

/-!
# The decisive horizon four

A certificate consists of translations for pairs of closed rectangles.
The rectangle theorem supplies two actual words for each pair. There is
no demand for simultaneous intersection of six cylinders at one point.
-/

namespace D0.Condensed.TorusDecoder

open Records TwoSidedGoldenSFT
open scoped goldenRatio

variable {h : ℕ}

/-- A coincidence for this pair of blocks, with arbitrary admissible pasts. -/
def Collide (a b : V h) : Prop :=
  ∃ w v, block h w = a ∧ block h v = b ∧ torusCode w = torusCode v

theorem Collide.symm {a b : V h} (e : Collide a b) : Collide b a := by
  obtain ⟨w,v,hw,hv,eq⟩ := e
  exact ⟨v,w,hv,hw,eq.symm⟩

def Meets (a b c d x : ℝ) : Prop := c ≤ b+x ∧ a+x ≤ d

theorem overlap {a b c d x : ℝ} (ab : a ≤ b) (cd : c ≤ d) (m : Meets a b c d x) :
    ∃ p, p ∈ Set.Icc a b ∧ p+x ∈ Set.Icc c d := by
  refine ⟨max a (c-x), ⟨le_max_left _ _, max_le ab (by linarith [m.1])⟩, ?_, ?_⟩
  · linarith [le_max_right a (c-x)]
  · exact (le_sub_iff_add_le.mp (max_le (by linarith [m.2]) (by linarith)))

theorem box_nonempty (v : V h) : leftP v ≤ rightP v ∧ leftQ (firstBit v) ≤ r := by
  refine ⟨le_add_of_nonneg_right (pow_pos r_pos _).le, ?_⟩
  unfold leftQ
  split <;> linarith [r_pos, sq_nonneg r]

theorem collide_of_meets (hh : 0 < h) (a b : V h) (m n : ℤ)
    (hp : Meets (leftP a) (rightP a) (leftP b) (rightP b) (r*m+n))
    (hq : Meets (leftQ (firstBit a)) r (leftQ (firstBit b)) r (φ*m-n)) : Collide a b := by
  obtain ⟨p,pa,pb⟩ := overlap (box_nonempty a).1 (box_nonempty b).1 hp
  obtain ⟨q,qa,qb⟩ := overlap (box_nonempty a).2 (box_nonempty b).2 hq
  obtain ⟨w,hw,hpw,hqw⟩ := (rect_iff hh a p q).mpr ⟨pa,qa⟩
  obtain ⟨v,hv,hpv,hqv⟩ := (rect_iff hh b _ _).mpr ⟨pb,qb⟩
  refine ⟨w,v,hw,hv,?_⟩
  symm
  exact (lattice_iff v w).mpr ⟨m,n,by rw [hpw,hpv]; ring,by rw [hqw,hqv]; ring⟩

/-- 0000, 0001, 0010, 0100, 0101, 1000, 1001, 1010. -/
def row : ℕ → History
  | 0 => allA
  | 1 => put true (put true (put true (put false allA)))
  | 2 => put true (put true (put false allA))
  | 3 => put true (put false allA)
  | 4 => put true (put false (put false allA))
  | 5 => put false allA
  | 6 => put false (put true (put false allA))
  | _ => put false (put false allA)

def entry (i : Fin 8) := takeBits 4 (code (row i.val))

theorem idx_entry (i : Fin 8) : idx (entry i) = i.val := by
  rw [entry, idx_take, parse_code]
  fin_cases i <;> norm_num [row, index_A, index_B, index_allA] <;> decide

theorem bits_entry (i : Fin 8) :
    (entry i).val 0 = decide (5 ≤ i.val) ∧
    (entry i).val 1 = decide (i.val = 3 ∨ i.val = 4) ∧
    (entry i).val 2 = decide (i.val = 2 ∨ i.val = 7) ∧
    (entry i).val 3 = decide (i.val = 1 ∨ i.val = 4 ∨ i.val = 6) ∧
    firstBit (entry i) = (entry i).val 0 ∧ lastBit (entry i) = (entry i).val 3 := by
  fin_cases i <;> decide

noncomputable def edge : ℕ → ℝ
  | 0 => 0
  | 1 => 2*r-1
  | 2 => 1-r
  | 3 => r
  | 4 => 3*r-1
  | 5 => 1
  | 6 => 2*r
  | 7 => 2-r
  | _ => 1+r

theorem entry_box (i : Fin 8) :
    leftP (entry i) = edge i.val ∧ rightP (entry i) = edge (i.val+1) ∧
    leftQ (firstBit (entry i)) = (if 5 ≤ i.val then r-1 else -1) := by
  obtain ⟨a,b,c,d,u,v⟩ := bits_entry i
  rw [rightP, leftP_sum, Fin.sum_univ_four, u, v, a, b, c, d, leftQ]
  have powers := And.intro r2 (And.intro r3 r4)
  norm_num at powers
  fin_cases i <;> norm_num [edge] <;> repeat' first | apply And.intro | linarith only [powers]

theorem bounds_four (w : Word) (i : Fin 8) (e : idx (block 4 w) = i.val) :
    posCoord w ∈ Set.Icc (edge i.val) (edge (i.val+1)) ∧
    negCoord w ∈ Set.Icc (if 5 ≤ i.val then r-1 else -1) r := by
  have he : block 4 w = entry i := idx_inj (e.trans (idx_entry i).symm)
  have box := box_mem (by decide : 0 < 4) w
  rwa [he, Box, (entry_box i).1, (entry_box i).2.1, (entry_box i).2.2] at box

/-- Exact shifts for j minus i, where 0 ≤ i < j < 6. -/
def witness4 (i j : ℕ) : ℤ × ℤ :=
  if i+1 = j then (0,0) else if i+4 ≤ j then (0,1) else (1,0)

def vertex (i : Fin 6) : Fin 8 := ⟨i.val, by omega⟩

theorem clique_lt (i j : Fin 6) (hij : i < j) : Collide (entry (vertex i)) (entry (vertex j)) := by
  let k := witness4 i.val j.val
  apply collide_of_meets (by decide) _ _ k.1 k.2
  · rw [(entry_box _).1, (entry_box _).2.1, (entry_box _).1, (entry_box _).2.1]
    dsimp only [vertex, k]
    have hr := r_bounds
    norm_num at hr
    fin_cases i <;> fin_cases j
    all_goals first | exact absurd hij (by decide) | norm_num [Meets, witness4, edge]
    all_goals first | apply And.intro <;> linarith | linarith
  · rw [(entry_box _).2.2, (entry_box _).2.2]
    dsimp only [vertex, k]
    have hr := r_bounds
    have he := r_phi
    norm_num at hr he
    fin_cases i <;> fin_cases j
    all_goals first | exact absurd hij (by decide) | norm_num [Meets, witness4]
    all_goals first | apply And.intro <;> linarith | linarith

def clique (i : Fin 6) : V 4 := entry (vertex i)

theorem clique_inj : Function.Injective clique := by
  intro i j e
  apply Fin.ext
  have h := congrArg idx e
  rw [clique, clique, idx_entry, idx_entry] at h
  exact h

theorem clique_pair {i j : Fin 6} (ne : i ≠ j) : Collide (clique i) (clique j) := by
  rcases lt_or_gt_of_ne ne with e | e
  · exact clique_lt _ _ e
  · exact (clique_lt _ _ e).symm

/-- The two repeated colours correspond to (4,6) and (5,7). -/
theorem repeat_bounds {w v : Word} (lt : idx (block 4 w) < idx (block 4 v))
    (eq : tag (block 4 w) = tag (block 4 v)) :
    Inside (posCoord v - posCoord w) (negCoord v - negCoord w) ∧
    r^5 ≤ |posCoord v - posCoord w| := by
  have ht := congrArg Fin.val eq
  simp only [tag, tagNat, lt_irrefl, if_false, if_true] at ht
  have hw : idx (block 4 w) < 8 := (idx_lt _).trans_le (by decide)
  have hv : idx (block 4 v) < 8 := (idx_lt _).trans_le (by decide)
  have cases : (idx (block 4 w) = 4 ∧ idx (block 4 v) = 6) ∨
      (idx (block 4 w) = 5 ∧ idx (block 4 v) = 7) := by
    split_ifs at ht <;> omega
  have hr := r_bounds
  have hs := r5
  have lower := le_abs_self (posCoord v - posCoord w)
  rcases cases with ⟨a,b⟩ | ⟨a,b⟩
  · have x := bounds_four w 4 a
    have y := bounds_four v 6 b
    norm_num [Set.mem_Icc, edge] at x y hr hs
    exact ⟨Or.inl (by norm_num [abs_le]; constructor <;> linarith), by norm_num; linarith⟩
  · have x := bounds_four w 5 a
    have y := bounds_four v 7 b
    norm_num [Set.mem_Icc, edge] at x y hr hs
    exact ⟨Or.inr ⟨by norm_num [abs_le]; constructor <;> linarith,
      by rw [abs_le]; constructor <;> linarith⟩, by norm_num; linarith⟩

theorem four_unique {w v : Word} (eq : tag (block 4 w) = tag (block 4 v))
    (e : torusCode w = torusCode v) : block 4 w = block 4 v := by
  have impossible {a b : Word} (lt : idx (block 4 a) < idx (block 4 b))
      (he : tag (block 4 a) = tag (block 4 b)) (ht : torusCode b = torusCode a) : False := by
    obtain ⟨inside,gap⟩ := repeat_bounds lt he
    exact separate inside gap le_rfl (by rw [mul_zero]; exact pow_pos r_pos _)
      (by rw [mul_zero]; exact (pow_pos r_pos _).le) (near_zero.mpr ht)
  rcases lt_trichotomy (idx (block 4 w)) (idx (block 4 v)) with a | a | a
  · exact (impossible a eq e.symm).elim
  · exact idx_inj a
  · exact (impossible a eq.symm e).elim


end D0.Condensed.TorusDecoder
