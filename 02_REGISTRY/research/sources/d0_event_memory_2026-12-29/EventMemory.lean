import D0.Phi

/-!
The binary step of the event-memory argument. The two readings may be
correlated. Only the states following a permitted split need be retained.
-/
namespace D0.EventMemory
noncomputable section
open Finset

def answers (a b c : ℝ) : Finset ℝ := {a,b,c,1-a,1-b,1-c}

private lemma noHalf {b c : ℝ} (hb : 0 < b) (hc : 0 < c)
    (hs : 1/2 + b + c = 1) (h : (answers (1/2) b c).card = 4) : False := by
  have e : (1:ℝ)-1/2 = 1/2 := by norm_num
  by_cases hbc : b = c
  · subst c
    have he : answers (1/2) b b = {1/2,b,1-b} := by
      ext z
      simp only [answers, mem_insert, mem_singleton, e]
      grind
    rw [he] at h
    have h1 := card_insert_le ((1:ℝ)/2) ({b,1-b} : Finset ℝ)
    have h2 := card_insert_le b ({1-b} : Finset ℝ)
    rw [card_singleton] at h2
    omega
  · have he : answers (1/2) b c = {1/2,b,c,1-b,1-c} := by
      ext z
      simp only [answers, mem_insert, mem_singleton, e]
      grind
    rw [he] at h
    iterate 4
      rw [card_insert_of_notMem (by simp only [mem_insert, mem_singleton]; grind)] at h
    simp at h

private lemma collision {a b c : ℝ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c)
    (hs : a+b+c = 1) (h : (answers a b c).card = 4) :
    a ≠ 1/2 ∧ (a = b ∨ a = c ∨ b = c) := by
  have h1 : a ≠ 1/2 := by rintro rfl; exact noHalf hb hc hs h
  have h2 : b ≠ 1/2 := by
    rintro rfl
    apply noHalf ha hc (by linarith)
    convert h using 2
    ext z
    simp only [answers, mem_insert, mem_singleton]
    grind
  have h3 : c ≠ 1/2 := by
    rintro rfl
    apply noHalf ha hb (by linarith)
    convert h using 2
    ext z
    simp only [answers, mem_insert, mem_singleton]
    grind
  refine ⟨h1, ?_⟩
  by_contra! hn
  obtain ⟨h4,h5,h6⟩ := hn
  unfold answers at h
  iterate 5
    rw [card_insert_of_notMem (by simp only [mem_insert, mem_singleton]; grind)] at h
  simp at h


/-- x and y are the larger marginal weights. r is the intersection of the
two larger outcomes. z is the larger conditional weight at the second position
after the first split. Neither the choice of branch nor its orientation is fixed. -/
def Gate (x y r z : ℝ) : Prop :=
  ∃ u v : ℝ, ((u = x ∧ v = r) ∨ (u = 1-x ∧ v = y-r)) ∧
    (answers (1-u) v (u-v)).card = 4 ∧ (v = u*z ∨ v = u*(1-z))

private lemma untied {x y r z : ℝ} (hx : 1/2 ≤ x) (hu : x < 1)
    (hr : 0 < r) (ha : r < x) (hb : r < y) (hd : x+y-1 < r)
    (g : Gate x y r z) : 1/2 < x := by
  obtain ⟨u,v,e,h,_⟩ := g
  rcases e with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;>
    have hn := (collision (by linarith) (by linarith) (by linarith) (by ring) h).1 <;>
    exact lt_of_le_of_ne hx (by intro he; apply hn; linarith)

private lemma forced {x y r z : ℝ} (hx : 1/2 < x) (hu : x < 1)
    (hr : 0 < r) (ha : r < x) (hb : r < y) (hd : x+y-1 < r)
    (hz : 1/2 < z) (g : Gate x y r z) :
    (r = 1-x ∨ r = 2*x-1) ∧ (r = x*z ∨ r = x*(1-z)) := by
  obtain ⟨u,v,e,h,w⟩ := g
  have hpos : 0 < u := by rcases e with ⟨rfl,_⟩ | ⟨rfl,_⟩ <;> linarith
  have ha' : 0 < 1-u ∧ 0 < v ∧ 0 < u-v := by
    rcases e with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ <;> exact ⟨by linarith,by linarith,by linarith⟩
  have neq : v ≠ u-v := by
    rcases w with w|w <;> intro hv <;> nlinarith [mul_pos hpos (sub_pos.mpr hz)]
  have cases' := (collision ha'.1 ha'.2.1 ha'.2.2 (by ring) h).2
  rcases cases' with a|b|c
  · rcases e with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
    · exact ⟨Or.inl (by linarith), w⟩
    · linarith
  · rcases e with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
    · exact ⟨Or.inr (by linarith), w⟩
    · linarith
  · exact (neq c).elim

/-- The hypotheses are local. A split keeps the same conditioned record
for all subsequent questions at that branch. -/
structure Record (S : Type) where
  live : S → ℕ → Prop
  more : ∀ s n, ∃ i, n < i ∧ live s i
  weight : S → ℕ → ℝ
  bounds : ∀ s i, live s i → 1/2 ≤ weight s i ∧ weight s i < 1
  retain : S → ℕ → S
  keep : ∀ s i j, live s i → live s j → i ≠ j → live (retain s i) j
  pair : ∀ s i j, live s i → live s j → i ≠ j →
    ∃ r : ℝ, 0 < r ∧ r < weight s i ∧ r < weight s j ∧ weight s i + weight s j - 1 < r ∧
      Gate (weight s i) (weight s j) r (weight (retain s i) j) ∧
      Gate (weight s j) (weight s i) r (weight (retain s j) i)

variable {S : Type} (D : Record S)
namespace Record

theorem bias (s : S) {i : ℕ} (hi : D.live s i) : 1/2 < D.weight s i := by
  obtain ⟨j,hj,hj'⟩ := D.more s i
  obtain ⟨r,hr,ha,hb,hd,g,_⟩ := D.pair s i j hi hj' (ne_of_lt hj)
  exact untied (D.bounds s i hi).1 (D.bounds s i hi).2 hr ha hb hd g

/-- A pair has equal weights below 2/3 or a unique larger one above 2/3.
The second heavier label survives conditioning on the first heavier label
whenever the first weight is at least as large. -/
theorem ordered (s : S) {i j : ℕ} (hi : D.live s i) (hj : D.live s j)
    (hne : i ≠ j) (h : D.weight s j ≤ D.weight s i) :
    ((D.weight s i = D.weight s j ∧ D.weight s i < 2/3) ∨
     (2/3 < D.weight s i ∧ D.weight s j = 2*(1-D.weight s i))) ∧
    D.weight s i * D.weight (D.retain s i) j = 1-D.weight s j := by
  obtain ⟨r,hr,ha,hb,hd,g,g'⟩ := D.pair s i j hi hj hne
  have hx := D.bias s hi
  have hz := D.bias _ (D.keep s i j hi hj hne)
  obtain ⟨e,w⟩ := forced hx (D.bounds s i hi).2 hr ha hb hd hz g
  have f := (forced (D.bias s hj) (D.bounds s j hj).2 hr hb ha (by linarith)
    (D.bias _ (D.keep s j i hj hi (Ne.symm hne))) g').1
  have he : r = 1-D.weight s j := by rcases f with f|f <;> linarith
  have hl : D.weight s i / 2 < r := by rcases e with e|e <;> linarith
  constructor
  · rcases e with e|e
    · exact Or.inl ⟨by linarith,by linarith⟩
    · exact Or.inr ⟨by linarith,by linarith⟩
  · rcases w with w|w
    · exact w.symm.trans he
    · nlinarith [mul_pos (show 0 < D.weight s i by linarith) (sub_pos.mpr hz)]


/-- An unbounded set of live positions with one common heavier mass. -/
def Many (s : S) (x : ℝ) : Prop := ∀ n : ℕ, ∃ i, n < i ∧ D.live s i ∧ D.weight s i = x

theorem advance {s : S} {x : ℝ} (h : D.Many s x) :
    1/2 < x ∧ x < 2/3 ∧ ∃ s' y, D.Many s' y ∧ x*y = 1-x := by
  obtain ⟨i,_,hi,ei⟩ := h 0
  obtain ⟨j,hij,hj,ej⟩ := h i
  have eh := D.ordered s hi hj (ne_of_lt hij) (by linarith)
  have hl : x < 2/3 := by rcases eh.1 with ⟨_,f⟩|⟨_,f⟩ <;> linarith
  have hu : 1/2 < x := ei ▸ D.bias s hi
  have hp : 0 < x := by linarith
  refine ⟨hu, hl, D.retain s i, (1-x)/x, ?_, by field_simp⟩
  intro n
  obtain ⟨k,hk,hk',ek⟩ := h (max n i)
  have hik := ne_of_lt (lt_of_le_of_lt (le_max_right n i) hk)
  refine ⟨k,lt_of_le_of_lt (le_max_left n i) hk,D.keep s i k hi hk' hik,?_⟩
  have e := (D.ordered s hi hk' hik (by linarith)).2
  rw [ei,ek] at e
  exact (eq_div_iff hp.ne').mpr (by linarith)

private lemma pRange : 1/2 < p ∧ p < 2/3 := by
  have h := p_positive
  have e := p_unit_closure
  constructor
  · by_contra! hn
    nlinarith
  · by_contra! hn
    nlinarith

theorem homogeneous {s : S} {x : ℝ} (h : D.Many s x) : x = p := by
  have bd : ∀ (n : ℕ) (t : S) (u : ℝ), D.Many t u → (n+1:ℝ)*|u-p| ≤ 2 := by
    intro n
    induction n with
    | zero =>
      intro t u hu
      obtain ⟨l,r,_⟩ := D.advance hu
      norm_num
      exact abs_le.mpr ⟨by linarith [pRange.2],by linarith [pRange.1]⟩
    | succ n ih =>
      intro t u hu
      obtain ⟨l,r,t',v,hv,e⟩ := D.advance hu
      have eq : u*(v-p) = (1+p)*(p-u) := by nlinarith [p_unit_closure]
      have he := congrArg abs eq
      rw [abs_mul,abs_mul,abs_of_pos (show 0 < u by linarith),
        abs_of_pos (show 0 < 1+p by linarith [p_positive]),abs_sub_comm p u] at he
      have diff : 2*|u-p| ≤ |v-p| := by
        nlinarith [mul_nonneg (show 0 ≤ 2/3 - u by linarith) (abs_nonneg (v-p)),
          mul_nonneg (show 0 ≤ p - 1/2 by linarith [pRange.1]) (abs_nonneg (u-p)),
          abs_nonneg (u-p)]
      push_cast
      nlinarith [ih t' v hv, mul_nonneg (Nat.cast_nonneg (α := ℝ) n)
        (sub_nonneg.mpr diff),abs_nonneg (u-p)]
  by_contra hn
  have hp := abs_pos.mpr (sub_ne_zero.mpr hn)
  obtain ⟨n,hn'⟩ := exists_nat_gt (2 / |x-p|)
  have ht := (div_lt_iff₀ hp).mp hn'
  linarith [bd n s x h]

theorem noLarge (s : S) {i : ℕ} (hi : D.live s i) : D.weight s i ≤ 2/3 := by
  by_contra! h
  have w : ∀ j, i < j → D.live s j →
      D.weight s j = 2*(1-D.weight s i) ∧
      D.weight s i * D.weight (D.retain s i) j = 1-D.weight s j := by
    intro j hij hj
    rcases le_total (D.weight s j) (D.weight s i) with he | he
    · obtain ⟨a,b⟩ := D.ordered s hi hj (ne_of_lt hij) he
      exact ⟨by rcases a with ⟨_,f⟩|⟨_,f⟩ <;> linarith,b⟩
    · have a := (D.ordered s hj hi (ne_of_gt hij) he).1
      rcases a with ⟨_,f⟩|⟨_,f⟩ <;> linarith
  have m : D.Many s (2*(1-D.weight s i)) := by
    intro n
    obtain ⟨j,hj,hj'⟩ := D.more s (max n i)
    exact ⟨j,lt_of_le_of_lt (le_max_left n i) hj,hj',
      (w j (lt_of_le_of_lt (le_max_right n i) hj) hj').1⟩
  have e := D.homogeneous m
  have hp : 0 < D.weight s i := by linarith
  have m' : D.Many (D.retain s i) ((1-p)/D.weight s i) := by
    intro n
    obtain ⟨j,hj,hj'⟩ := D.more s (max n i)
    have hij := lt_of_le_of_lt (le_max_right n i) hj
    obtain ⟨a,b⟩ := w j hij hj'
    exact ⟨j,lt_of_le_of_lt (le_max_left n i) hj,D.keep s i j hi hj' (ne_of_lt hij),
      (eq_div_iff hp.ne').mpr (by linarith)⟩
  have eq := (div_eq_iff hp.ne').mp (D.homogeneous m')
  have hpi : p < D.weight s i := by linarith [pRange.2]
  nlinarith [p_unit_closure, mul_lt_mul_of_pos_left hpi p_positive]

theorem golden (s : S) {i : ℕ} (hi : D.live s i) : D.weight s i = p := by
  apply D.homogeneous (s := s)
  intro n
  obtain ⟨j,hj,hj'⟩ := D.more s (max n i)
  have hij := lt_of_le_of_lt (le_max_right n i) hj
  refine ⟨j,lt_of_le_of_lt (le_max_left n i) hj,hj',?_⟩
  rcases le_total (D.weight s j) (D.weight s i) with h|h
  · rcases (D.ordered s hi hj' (ne_of_lt hij) h).1 with ⟨e,_⟩ | ⟨e,_⟩
    · exact e.symm
    · linarith [D.noLarge s hi]
  · rcases (D.ordered s hj' hi (ne_of_gt hij) h).1 with ⟨e,_⟩ | ⟨e,_⟩
    · exact e
    · linarith [D.noLarge s hj']

theorem reuse (s : S) {i : ℕ} (hi : D.live s i) :
    (fun z => D.weight s i * z) '' splitMasses (D.weight s i) = splitMasses (D.weight s i) :=
  (heavy_branch_iff_golden (D.bounds s i hi).1 (D.bounds s i hi).2).mpr (D.golden s hi)

end Record
end

noncomputable section
namespace Birth
open Filter Topology

/-- A compares equal twice, B first differs at the second read,
C differs already at the first read. True codes agreement. -/
inductive Test | A | B | C
  deriving DecidableEq, Fintype

open Test
def one : Test → Bool | C => false | _ => true
def both : Test → Bool | A => true | _ => false
def keep (u v : Test) : Bool := xor (one u) (decide (u ≠ B ∧ v = B))

/-- Keep a granted first read at the delayed difference. The competitor
'both' sends the actual extended answers. The same comparisons pass. -/
theorem same_comparison : ∀ u v : Test,
    (xor (keep u v) (keep v u) = xor (both u) (both v)) ∧
    (xor (one u) (one v) = xor (both u) (both v) →
       keep u v = one u ∧ keep v u = one v) ∧
    (keep u v ≠ one u → v = B) := by decide

/-- Alter no bit when the old comparison works. Otherwise exactly
one edit is possible on each side of the choice. Only BC affects the mean. -/
def cost (x y : Bool) := (xor x y).toNat
theorem choices : ∀ (u v : Test) (i j : Bool),
    xor i j = xor (both u) (both v) →
    cost i (one u) + cost j (one v) ≤ 1 →
    (i.toNat + j.toNat = (keep u v).toNat + (keep v u).toNat ∨
     ((u = B ∧ v = C ∨ u = C ∧ v = B) ∧ i = false ∧ j = false)) := by
  intro u v i j
  cases u <;> cases v <;> cases i <;> cases j <;> decide

def step (x y r : ℝ) := x + x*(1-y)*((1-2*r)*(1-x)-x*y)

/-- The six unordered pairs, weighted by their product frequencies.
r counts the fraction of BC pairs sent to two L codes. -/
theorem count (x y r : ℝ) :
    let a := x*y
    let b := x*(1-y)
    let c := 1-x
    a^2 + a*b + a*c + b^2 + 2*(1-r)*b*c = step x y r := by
  dsimp [step]
  ring

theorem interior {x y r : ℝ} (hx : 0 < x ∧ x < 1) (hy : 0 < y ∧ y < 1)
    (hr : 0 ≤ r ∧ r ≤ 1) : 0 < step x y r ∧ step x y r < 1 := by
  have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
  have hc := sub_pos.mpr hx.2
  have hxy := mul_pos hx.1 hy.1
  have h1 : 0 < 1-x*(1-y) := by linarith
  constructor
  · rw [← count]
    have := sub_nonneg.mpr hr.2
    positivity
  · have := mul_pos h1 hc
    unfold step
    linarith [mul_pos hb hxy, mul_nonneg hr.1 (mul_pos hb hc).le]

/-- A scalar estimate used separately at each prefix. No uniform mixing
rate over prefixes is required. -/
theorem eventual_bound (e l : ℕ → ℝ) (N : ℕ) {d a b : ℝ}
    (hd : 0 < d) (gap : a < b)
    (h : ∀ n ≥ N, 0 ≤ e n ∧ d ≤ l n ∧ l n ≤ 1 ∧
      e (n+1) ≤ (1-l n)*e n + l n*a) :
    ∃ M, ∀ n ≥ M, e n ≤ b := by
  have hit : ∃ n ≥ N, e n ≤ b := by
    by_contra! hn
    have drop : ∀ k : ℕ, e (N+k) ≤ e N - k*(d*(b-a)) := by
      intro k
      induction k with
      | zero => simp
      | succ k ih =>
        obtain ⟨_,hl,_,ht⟩ := h (N+k) (by omega)
        have he := hn (N+k) (by omega)
        rw [← Nat.add_assoc, Nat.cast_succ]
        linarith [mul_le_mul hl (show b-a ≤ e (N+k)-a by linarith)
          (sub_nonneg.mpr gap.le) (hd.le.trans hl)]
    obtain ⟨k,hk⟩ := exists_nat_gt (e N / (d*(b-a)))
    have := (div_lt_iff₀ (mul_pos hd (sub_pos.mpr gap))).mp hk
    linarith [drop k, (h (N+k) (by omega)).1]
  obtain ⟨M,hm,he⟩ := hit
  refine ⟨M,fun n hn => ?_⟩
  induction n, hn using Nat.le_induction with
  | base => exact he
  | succ n hn ih =>
    obtain ⟨_,hl,hu,ht⟩ := h n (hm.trans hn)
    linarith [mul_le_mul_of_nonneg_left ih (sub_nonneg.mpr hu),
      mul_le_mul_of_nonneg_left gap.le (hd.le.trans hl)]

variable {S : Type*}

/-- At an arbitrary history s, next s appends an agreement. Conditional
frequencies need not agree across histories or across times. -/
structure Run (next : S → S) (x r : S → ℕ → ℝ) : Prop where
  initial : ∀ s, 0 < x s 0 ∧ x s 0 < 1
  fraction : ∀ s n, 0 ≤ r s n ∧ r s n ≤ 1
  update : ∀ s n, x s (n+1) = step (x s n) (x (next s) n) (r s n)

namespace Run
variable {next : S → S} {x r : S → ℕ → ℝ}
variable (D : Run next x r)
include D

theorem inside (s : S) (n : ℕ) : 0 < x s n ∧ x s n < 1 := by
  induction n generalizing s with
  | zero => exact D.initial s
  | succ n ih =>
    rw [D.update]
    exact interior (ih _) (ih _) (D.fraction _ _)

theorem floor (hr : ∀ s, Tendsto (r s) atTop (𝓝 0)) (s : S) :
    ∃ a > 0, ∃ N, ∀ n ≥ N, a ≤ x s n := by
  obtain ⟨N,hN⟩ := eventually_atTop.mp ((hr s).eventually
    (gt_mem_nhds (show (0:ℝ) < 1/4 by norm_num)))
  let a := min (x s N) (1/3)
  have ha : 0 < a := lt_min (D.inside s N).1 (by norm_num)
  refine ⟨a,ha,N,fun n hn => ?_⟩
  induction n, hn using Nat.le_induction with
  | base => exact min_le_left _ _
  | succ n hn ih =>
    have hx := D.inside s n
    have hy := D.inside (next s) n
    have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
    have ht : 0 ≤ 1-x s n*(1-x (next s) n)*(1/2+x (next s) n) := by
      linarith [mul_nonneg hx.1.le (sq_nonneg (x (next s) n - 1/4)), hx.2]
    have h1 : r s n < 1/4 := hN n hn
    have hl : 0 ≤ 1/2 - (1/2 + x (next s) n)*a := by
      linarith [show a ≤ 1/3 from min_le_right _ _, mul_le_mul_of_nonneg_right hy.2.le ha.le]
    rw [D.update,step]
    linarith [mul_nonneg (sub_nonneg.mpr ih) ht, mul_nonneg hb.le hl,
      mul_nonneg (sub_nonneg.mpr h1.le) (mul_pos hb (sub_pos.mpr hx.2)).le]

theorem ceiling (hr : ∀ s, Tendsto (r s) atTop (𝓝 0)) (s : S) :
    ∃ a > 0, ∃ N, ∀ n ≥ N, a ≤ 1 - x s n := by
  obtain ⟨m,hm,N,hN⟩ := D.floor hr (next s)
  let a := min (1 - x s N) (m/2)
  have ha : 0 < a := lt_min (sub_pos.mpr (D.inside s N).2) (by linarith)
  refine ⟨a,ha,N,fun n hn => ?_⟩
  induction n, hn using Nat.le_induction with
  | base => exact min_le_left _ _
  | succ n hn ih =>
    have hx := D.inside s n
    have hy := D.inside (next s) n
    have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
    have ht : 0 ≤ 1-x s n*(1-x (next s) n)*(1+x (next s) n) := by
      linarith [mul_nonneg hx.1.le (sq_nonneg (x (next s) n)), hx.2]
    have hl : 0 ≤ x (next s) n - (1+x (next s) n)*a := by
      linarith [show a ≤ m/2 from min_le_right _ _, hN n hn,
        mul_le_mul_of_nonneg_right hy.2.le ha.le]
    rw [D.update,step]
    linarith [mul_nonneg (sub_nonneg.mpr ih) ht, mul_nonneg hb.le hl,
      mul_nonneg (D.fraction s n).1 (mul_pos hb (sub_pos.mpr hx.2)).le]


omit D in
theorem contraction {z y t u : ℝ}
    (hz : 0 < z ∧ z < 1) (hy : 0 < y ∧ y < 1)
    (ht : 0 ≤ t) (hu : |y-p| ≤ u) :
    let l := z*(1-y)*(1+y)
    |step z y t - p| ≤ (1-l)*|z-p| + l*(p*u + 2*t) := by
  let b := z*(1-y)
  let l := b*(1+y)
  have hb : 0 < b := mul_pos hz.1 (sub_pos.mpr hy.2)
  have hbl : b ≤ l := by unfold l; linarith [mul_pos hb hy.1]
  have hl : l ≤ 1 := by
    unfold l b
    linarith [mul_nonneg hz.1.le (sq_nonneg y), hz.2]
  have ident : step z y t - p =
      (1-l)*(z-p) - b*p*(y-p) - 2*b*t*(1-z) := by
    unfold step l b
    linarith [congrArg (fun v : ℝ => z*(1-y)*v) p_unit_closure]
  change |step z y t - p| ≤ (1-l)*|z-p| + l*(p*u + 2*t)
  rw [ident]
  have h1 := mul_le_mul_of_nonneg_left (le_abs_self (z-p)) (sub_nonneg.mpr hl)
  have h2 := mul_le_mul_of_nonneg_left (neg_le_abs (z-p)) (sub_nonneg.mpr hl)
  have h3 := mul_le_mul_of_nonneg_left ((le_abs_self (y-p)).trans hu)
    (mul_pos hb p_positive).le
  have h4 := mul_le_mul_of_nonneg_left ((neg_le_abs (y-p)).trans hu)
    (mul_pos hb p_positive).le
  have h5 := mul_le_mul_of_nonneg_right hbl
    (show 0 ≤ p*u + 2*t by have := (abs_nonneg _).trans hu; have := p_positive; positivity)
  have h6 := mul_nonneg (mul_nonneg hb.le ht) hz.1.le
  have h7 := mul_nonneg (mul_nonneg hb.le ht) (sub_nonneg.mpr hz.2.le)
  exact abs_le.mpr ⟨by linarith,by linarith⟩

theorem bound (hr : ∀ s, Tendsto (r s) atTop (𝓝 0))
    (k : ℕ) (s : S) :
    ∃ N, ∀ n ≥ N, |x s n - p| ≤ ((3:ℝ)/4)^k := by
  have hp : 0 < p := p_positive
  have hp' : p < 3/4 := by
    by_contra! h
    nlinarith [p_unit_closure]
  induction k generalizing s with
  | zero =>
    refine ⟨0, fun n _ => ?_⟩
    rw [pow_zero]
    have := D.inside s n
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  | succ k ih =>
    let u := ((3:ℝ)/4)^k
    let c := (3/4-p)*u/4
    have hu : 0 < u := by unfold u; positivity
    have hc : 0 < c := by unfold c; have := sub_pos.mpr hp'; positivity
    obtain ⟨N,hN⟩ := ih (next s)
    obtain ⟨A,hA,NA,hNA⟩ := D.floor hr s
    obtain ⟨B,hB,NB,hNB⟩ := D.ceiling hr (next s)
    obtain ⟨M,hM⟩ := eventually_atTop.mp ((hr s).eventually (gt_mem_nhds hc))
    refine eventual_bound (fun n => |x s n - p|)
      (fun n => x s n*(1-x (next s) n)*(1+x (next s) n)) (N+NA+NB+M)
      (a := p*u + 2*c) (mul_pos hA hB) ?_ ?_
    · rw [pow_succ]
      change p*u + 2*c < u*(3/4)
      unfold c
      linarith [mul_pos (sub_pos.mpr hp') hu]
    intro n hn
    have hx := D.inside s n
    have hy := D.inside (next s) n
    have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
    have hc' : r s n < c := hM n (by omega)
    refine ⟨abs_nonneg _, ?_, ?_, ?_⟩
    · linarith [mul_le_mul (hNA n (by omega)) (hNB n (by omega)) hB.le hx.1.le,
        mul_pos hb hy.1]
    · linarith [mul_nonneg hx.1.le (sq_nonneg (x (next s) n)), hx.2]
    · dsimp only
      rw [D.update]
      exact (contraction hx hy (D.fraction s n).1 (hN n (by omega))).trans
        (add_le_add le_rfl (mul_le_mul_of_nonneg_left
          (add_le_add le_rfl (mul_le_mul_of_nonneg_left hc'.le (by norm_num)))
          (mul_pos hb (by linarith)).le))

theorem converges (hr : ∀ s, Tendsto (r s) atTop (𝓝 0)) (s : S) :
    Tendsto (x s) atTop (𝓝 p) := by
  apply Metric.tendsto_atTop.mpr
  intro ε hε
  obtain ⟨k,hk⟩ := exists_pow_lt_of_lt_one hε (show (3:ℝ)/4 < 1 by norm_num)
  obtain ⟨N,hN⟩ := D.bound hr k s
  exact ⟨N,fun n hn => by rw [Real.dist_eq]; exact lt_of_le_of_lt (hN n hn) hk⟩


theorem necessary (hx : ∀ s, Tendsto (x s) atTop (𝓝 p)) (s : S) :
    Tendsto (r s) atTop (𝓝 0) := by
  have hp := p_positive
  have ht : p < 1 := by nlinarith [p_unit_closure, sq_pos_of_pos hp]
  have hnext : Tendsto (fun n => x s (n+1)) atTop (𝓝 p) :=
    (hx s).comp (tendsto_add_atTop_nat 1)
  have h := hx s
  have k := hx (next s)
  have i : Tendsto (fun _ : ℕ => (1:ℝ)) atTop (𝓝 1) := tendsto_const_nhds
  have j : Tendsto (fun _ : ℕ => (2:ℝ)) atTop (𝓝 2) := tendsto_const_nhds
  have lim := ((h.sub hnext).add ((h.mul (i.sub k)).mul ((i.sub h).sub (h.mul k)))).div
    (((j.mul h).mul (i.sub k)).mul (i.sub h))
    (by have := sub_pos.mpr ht; positivity)
  have he : (p-p+p*(1-p)*(1-p-p*p))/(2*p*(1-p)*(1-p)) = 0 := by
    rw [show 1-p-p*p=0 by linarith [p_unit_closure]]
    ring
  rw [he] at lim
  refine lim.congr' (Eventually.of_forall fun n => ?_)
  dsimp
  have h0 := (D.inside s n).1
  have h1 := sub_pos.mpr (D.inside s n).2
  have h2 := sub_pos.mpr (D.inside (next s) n).2
  rw [D.update,step]
  apply (div_eq_iff (by positivity)).mpr
  ring

theorem iff_limit :
    (∀ s, Tendsto (x s) atTop (𝓝 p)) ↔ ∀ s, Tendsto (r s) atTop (𝓝 0) :=
  ⟨D.necessary,D.converges⟩

theorem reuse (hr : ∀ s, Tendsto (r s) atTop (𝓝 0)) (s : S) {z : ℝ}
    (hz : Tendsto (x s) atTop (𝓝 z)) :
    (fun v => z*v) '' splitMasses z = splitMasses z := by
  have he := tendsto_nhds_unique hz (D.converges hr s)
  subst z
  apply (heavy_branch_iff_golden _ _).mpr rfl
  · by_contra! hn
    nlinarith [p_unit_closure,p_positive]
  · nlinarith [p_unit_closure,sq_pos_of_pos p_positive]


theorem collapse (hr : ∀ s n, r s n = 1) (s : S) :
    Tendsto (x s) atTop (𝓝 0) := by
  have recu : ∀ w n, x w (n+1) =
      x w n - x w n*(1-x (next w) n)*(1-x w n*(1-x (next w) n)) := by
    intro w n
    rw [D.update,hr,step]
    ring
  have anti : ∀ w, Antitone (x w) := by
    intro w
    apply antitone_nat_of_succ_le
    intro n
    have hw := D.inside w n
    have hy := D.inside (next w) n
    rw [recu]
    exact sub_le_self _ (mul_nonneg (mul_pos hw.1 (sub_pos.mpr hy.2)).le
      (by linarith [mul_pos hw.1 hy.1]))
  let l := fun n => (1-x (next s) n)*(1-x s n*(1-x (next s) n))
  let d := (1-x (next s) 0)*(1-x s 0)
  have hd : 0 < d := mul_pos (sub_pos.mpr (D.inside _ _).2) (sub_pos.mpr (D.inside _ _).2)
  have hlo : ∀ n, d ≤ l n := by
    intro n
    have hx := D.inside s n
    have hy := D.inside (next s) n
    apply mul_le_mul _ _ (sub_pos.mpr (D.inside s 0).2).le (sub_pos.mpr hy.2).le
    · exact sub_le_sub_left (anti _ (Nat.zero_le n)) _
    · linarith [anti s (Nat.zero_le n), mul_pos hx.1 hy.1]
  apply Metric.tendsto_atTop.mpr
  intro ε hε
  have est : ∀ n ≥ 0, 0 ≤ x s n ∧ d ≤ l n ∧ l n ≤ 1 ∧
      x s (n+1) ≤ (1-l n)*x s n + l n*0 := by
    intro n _
    have hx := D.inside s n
    have hy := D.inside (next s) n
    refine ⟨hx.1.le,hlo n,?_,?_⟩
    · unfold l
      linarith [mul_pos hx.1 (sq_pos_of_pos (sub_pos.mpr hy.2)),hy.1]
    · rw [recu]
      unfold l
      exact le_of_eq (by ring)
  obtain ⟨M,hm⟩ := eventual_bound (x s) l 0 hd (half_pos hε) est
  refine ⟨M,fun n hn => ?_⟩
  rw [Real.dist_eq, sub_zero, abs_of_pos (D.inside s n).1]
  exact lt_of_le_of_lt (hm n hn) (half_lt_self hε)

theorem deterministic (same : (∀ s n, r s n = 0) ∨ (∀ s n, r s n = 1))
    (live : ∃ s, ¬ Tendsto (x s) atTop (𝓝 0)) :
    ∀ s, Tendsto (x s) atTop (𝓝 p) := by
  rcases same with h|h
  · exact D.converges (fun s => by simp only [funext (h s)]; exact tendsto_const_nhds)
  · obtain ⟨s,hs⟩ := live
    exact False.elim (hs (D.collapse h s))

omit D in
theorem fair :
    Run (fun _ : Unit => ()) (fun _ _ => 1/2) (fun _ _ => 1/4) := by
  constructor <;> intros <;> norm_num [step]


end Run

/-- Store the previous history newest first. Future letters are consumed
in reading order. -/
def word (q : List Bool → ℕ → ℝ) (t : ℕ) (w : List Bool) : List Bool → ℝ
  | [] => 1
  | b :: s => (if b then q w t else 1 - q w t) * word q t (b :: w) s

def lengthOf : List Bool → ℕ
  | [] => 0
  | b :: s => (if b then 1 else 2) + lengthOf s

theorem joint {x r : List Bool → ℕ → ℝ}
    (D : Run (fun w => true :: w) x r)
    (hr : ∀ s, Tendsto (r s) atTop (𝓝 0)) (w v : List Bool) :
    Tendsto (fun t => word x t w v) atTop (𝓝 (p ^ lengthOf v)) := by
  induction v generalizing w with
  | nil => simp only [lengthOf, pow_zero, word]; exact tendsto_const_nhds
  | cons b s ih =>
    rw [lengthOf,pow_add]
    have h := D.converges hr w
    cases b
    · have k : Tendsto (fun t => 1 - x w t) atTop (𝓝 (p^2)) := by
        rw [show p^2 = 1-p by linarith [p_unit_closure]]
        exact tendsto_const_nhds.sub h
      exact k.mul (ih _)
    · simp only [↓reduceIte,pow_one]
      exact h.mul (ih _)



namespace Previous

def before (u v : Test) := xor (one u) (one v)
def after (u v : Test) := xor (both u) (both v)
def mark (u v : Test) := before u v && after u v

theorem origin : ∀ u v : Test, mark u v = true ↔
    (u = A ∧ v = C) ∨ (u = C ∧ v = A) := by decide

/-- Correct delivery needs fresh information when the initial bits agree.
The comparison alone cannot preserve the old equal pair within one edit. -/
theorem channels :
    (¬ ∃ f : Bool → Bool → Bool, ∀ u v, f (one u) (one v) = after u v) ∧
    (¬ ∃ g : Bool → Bool × Bool, ∀ u v,
      cost (g (after u v)).1 (one u) + cost (g (after u v)).2 (one v) ≤ 1 ∧
      xor (g (after u v)).1 (g (after u v)).2 = after u v) := by
  constructor
  · rintro ⟨f,h⟩
    exact Bool.false_ne_true ((h A A).symm.trans (h A B))
  · rintro ⟨g,h⟩
    have hh := h A A
    have ll := h C C
    have no : ∀ a b : Bool, cost a true + cost b true ≤ 1 →
        cost a false + cost b false ≤ 1 → xor a b ≠ false := by decide
    exact no (g false).1 (g false).2 hh.1 ll.1 hh.2

/-- Only the mark of the input that stopped at the first L is queried. -/
def output (u v : Test) (i j : Bool) : Bool :=
  if (u == B && v == C && j) || (u == C && v == B && i) then false else keep u v

theorem valid : ∀ (u v : Test) (i j : Bool),
    xor (output u v i j) (output v u j i) = after u v ∧
    cost (output u v i j) (one u) + cost (output v u j i) (one v) ≤ 1 ∧
    (mark u v = true → (output u v i j).toNat + (output v u j i).toNat = 1) := by
  intro u v i j
  cases u <;> cases v <;> cases i <;> cases j <;> decide

def send (x y m : ℝ) := x + x*(1-y)*(1-x-x*y-2*m)
def saved (x y : ℝ) := x*(1-x)*y

theorem as_step {x : ℝ} (hx : x < 1) (y m : ℝ) :
    send x y m = step x y (m/(1-x)) := by
  unfold send step
  have h := div_mul_cancel₀ m (sub_pos.mpr hx).ne'
  linear_combination 2*x*(1-y)*h

theorem issue {x y m : ℝ} (hx : 0 < x ∧ x < 1) (hy : 0 < y ∧ y < 1)
    (hm : 0 ≤ m ∧ m ≤ 1-x) :
    (0 < send x y m ∧ send x y m < 1) ∧
    (0 ≤ saved x y ∧ saved x y ≤ 1 - send x y m) ∧ saved x y ≤ 1/4 := by
  have hc := sub_pos.mpr hx.2
  have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
  have ha := mul_pos hx.1 hy.1
  have hxc := mul_pos hx.1 hc
  refine ⟨?_, ⟨(mul_pos hxc hy.1).le, ?_⟩, ?_⟩
  · rw [as_step hx.2]
    exact interior hx hy ⟨div_nonneg hm.1 hc.le,(div_le_one hc).mpr hm.2⟩
  · unfold send saved
    linarith [sq_nonneg (1-x), mul_pos ha hb, mul_nonneg hb.le hm.1]
  · unfold saved
    linarith [sq_nonneg (x-1/2),mul_le_mul_of_nonneg_left hy.2.le hxc.le]

variable {W : Type*}

/-- The two marginal weights are the H mass and the mass of marked L.
The initial bits have no parent. -/
structure Tape (next : W → W) (x m : W → ℕ → ℝ) : Prop where
  start : ∀ w, 0 < x w 0 ∧ x w 0 < 1
  empty : ∀ w, m w 0 = 0
  transfer : ∀ w t, x w (t+1) = send (x w t) (x (next w) t) (m w t)
  record : ∀ w t, m w (t+1) = saved (x w t) (x (next w) t)

def build (next : W → W) (q : W → ℝ) : ℕ → W → ℝ × ℝ
  | 0, w => (q w,0)
  | n+1, w =>
    let u := build next q n w
    let y := (build next q n (next w)).1
    (send u.1 y u.2, saved u.1 y)

theorem exists_tape (next : W → W) (q : W → ℝ) (hq : ∀ w, 0 < q w ∧ q w < 1) :
    ∃ x m, Tape next x m ∧ ∀ w, x w 0 = q w := by
  refine ⟨fun w n => (build next q n w).1, fun w n => (build next q n w).2,
    ⟨?_,?_,?_,?_⟩,?_⟩
  · exact hq
  all_goals intros; rfl

def rate (x m : W → ℕ → ℝ) (w : W) (n : ℕ) := m w n/(1-x w n)

namespace Tape
variable {next : W → W} {x m : W → ℕ → ℝ}
variable (T : Tape next x m)
include T

theorem state (w : W) (n : ℕ) :
    (0 < x w n ∧ x w n < 1) ∧ (0 ≤ m w n ∧ m w n ≤ 1 - x w n) ∧ m w n ≤ 1/4 := by
  induction n generalizing w with
  | zero =>
    rw [T.empty]
    exact ⟨T.start w, ⟨le_rfl, (sub_pos.mpr (T.start w).2).le⟩,by norm_num⟩
  | succ n ih =>
    rw [T.transfer,T.record]
    exact issue (ih w).1 (ih (next w)).1 (ih w).2.1

theorem runs : Run next x (rate x m) where
  initial := T.start
  fraction w n := by
    obtain ⟨hx,hm,_⟩ := T.state w n
    have hc := sub_pos.mpr hx.2
    exact ⟨div_nonneg hm.1 hc.le,(div_le_one hc).mpr hm.2⟩
  update w n := (T.transfer w n).trans (as_step (T.state w n).1.2 _ _)

theorem lower (w : W) : ∃ a > 0, ∀ t, a ≤ x w t := by
  let a := min (x w 0) (1/4)
  have ha : 0 < a := lt_min (T.start w).1 (by norm_num)
  refine ⟨a,ha,fun n => ?_⟩
  induction n with
  | zero => exact min_le_left _ _
  | succ n ih =>
    obtain ⟨hx,_,hm⟩ := T.state w n
    have hy := (T.state (next w) n).1
    have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
    have ht : 0 ≤ 1-x w n*(1-x (next w) n)*(1+x (next w) n) := by
      linarith [mul_nonneg hx.1.le (sq_nonneg (x (next w) n)), hx.2]
    have hl : 0 ≤ 1-2*m w n-(1+x (next w) n)*a := by
      linarith [show a ≤ 1/4 from min_le_right _ _,mul_le_mul_of_nonneg_right hy.2.le ha.le]
    rw [T.transfer,send]
    linarith [mul_nonneg (sub_nonneg.mpr ih) ht,mul_nonneg hb.le hl]

theorem upper (w : W) : ∃ a > 0, ∀ t, a ≤ 1 - x w t := by
  obtain ⟨b,hb,hb'⟩ := T.lower (next w)
  let a := min (1-x w 0) (b/2)
  have ha : 0 < a := lt_min (sub_pos.mpr (T.start w).2) (by linarith)
  refine ⟨a,ha,fun n => ?_⟩
  induction n with
  | zero => exact min_le_left _ _
  | succ n ih =>
    obtain ⟨hx,hm,_⟩ := T.state w n
    have hy := (T.state (next w) n).1
    have he := mul_pos hx.1 (sub_pos.mpr hy.2)
    have ht : 0 ≤ 1-x w n*(1-x (next w) n)*(1+x (next w) n) := by
      linarith [mul_nonneg hx.1.le (sq_nonneg (x (next w) n)), hx.2]
    have hl : 0 ≤ x (next w) n - (1+x (next w) n)*a := by
      linarith [show a ≤ b/2 from min_le_right _ _,hb' n,
        mul_le_mul_of_nonneg_right hy.2.le ha.le]
    rw [T.transfer,send]
    linarith [mul_nonneg (sub_nonneg.mpr ih) ht,mul_nonneg he.le hl,mul_nonneg he.le hm.1]


def speed (q : W → ℕ → ℝ) (child : W → W) (w : W) (n : ℕ) :=
  q w n*(1-q (child w) n)*(1+q (child w) n)

theorem bounds (w : W) :
    ∃ d > 0, ∀ n, d ≤ speed x next w n ∧ speed x next w n ≤ 1 := by
  obtain ⟨a,ha,h1⟩ := T.lower w
  obtain ⟨b,hb,h2⟩ := T.upper (next w)
  refine ⟨a*b,mul_pos ha hb, fun n => ?_⟩
  have hx := (T.state w n).1
  have hy := (T.state (next w) n).1
  have ht := mul_pos hx.1 (sub_pos.mpr hy.2)
  unfold speed
  constructor
  · linarith [mul_le_mul (h1 n) (h2 n) hb.le hx.1.le, mul_pos ht hy.1]
  · linarith [mul_nonneg hx.1.le (sq_nonneg (x (next w) n)), hx.2]

theorem away (w : W) : ∃ N, ∀ n ≥ N, 1/5 ≤ x w n := by
  obtain ⟨d,hd,h⟩ := T.bounds w
  have est : ∀ n ≥ 0, 0 ≤ 1-x w n ∧ d ≤ speed x next w n ∧ speed x next w n ≤ 1 ∧
      1-x w (n+1) ≤ (1-speed x next w n)*(1-x w n) + speed x next w n*(3/4) := by
    intro n _
    obtain ⟨hx,_,hm⟩ := T.state w n
    have hy := (T.state (next w) n).1
    refine ⟨(sub_pos.mpr hx.2).le,(h n).1,(h n).2,?_⟩
    rw [T.transfer,send]
    unfold speed
    linarith [mul_nonneg (mul_pos hx.1 (sub_pos.mpr hy.2)).le
      (show 0 ≤ 3/4 - x (next w) n / 4 - 2*m w n by linarith)]
  obtain ⟨N,hN⟩ := eventual_bound _ _ _ hd (show (3:ℝ)/4 < 4/5 by norm_num) est
  exact ⟨N,fun n hn => by linarith [hN n hn]⟩

omit T in
theorem lag {z v u : ℝ} (hz : 0 < z ∧ z < 1) (he : |z-1/2| ≤ u)
    (hv : |v-1/2| ≤ u) : |2*saved z v - 1/4| ≤ 5/8*u := by
  have h := mul_pos hz.1 (sub_pos.mpr hz.2)
  have hu := (abs_nonneg _).trans he
  have aux : 2*z*(1-z)+|z-1/2| ≤ 5/8 := by
    rcases le_total (z-1/2) 0 with h0|h0
    · rw [abs_of_nonpos h0]; nlinarith [sq_nonneg (z-1/4)]
    · rw [abs_of_nonneg h0]; nlinarith [sq_nonneg (z-3/4)]
  have id : 2*saved z v - 1/4 =
      2*z*(1-z)*(v-1/2) - (z-1/2)*(z-1/2) := by unfold saved; ring
  rw [id]
  apply (abs_sub _ _).trans
  rw [abs_mul,abs_of_pos (show 0 < 2*z*(1-z) by linarith),abs_mul]
  linarith [mul_le_mul_of_nonneg_right aux hu,mul_le_mul_of_nonneg_left he (abs_nonneg (z-1/2)),
    mul_le_mul_of_nonneg_left hv h.le]

omit T in
theorem estimate {a b c u : ℝ} (ha : 0 < a ∧ a < 1) (hb : 1/5 ≤ b ∧ b < 1)
    (hy : |b-1/2| ≤ u) (hm : |2*c-1/4| ≤ 5/8*u) :
    let l := a*(1-b)*(1+b)
    |send a b c - 1/2| ≤ (1-l)*|a-1/2| + l*(15/16*u) := by
  let l := a*(1-b)*(1+b)
  have hu := (abs_nonneg _).trans hy
  have ht := mul_pos ha.1 (sub_pos.mpr hb.2)
  have hl : l ≤ 1 := by
    unfold l
    linarith [mul_nonneg ha.1.le (sq_nonneg b), ha.2]
  have e : send a b c - 1/2 =
      (1-l)*(a-1/2) - a*(1-b)*((b-1/2)/2 + (2*c-1/4)) := by
    unfold l send
    ring
  have bound : |(b-1/2)/2 + (2*c-1/4)| ≤ (1+b)*(15/16*u) := by
    obtain ⟨h₁,h₂⟩ := abs_le.mp hy
    obtain ⟨h₃,h₄⟩ := abs_le.mp hm
    have := mul_nonneg (sub_nonneg.mpr hb.1) hu
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  change |send a b c - 1/2| ≤ (1-l)*|a-1/2| + l*(15/16*u)
  rw [e]
  apply (abs_sub _ _).trans
  rw [abs_mul, abs_of_nonneg (sub_nonneg.mpr hl),abs_mul,abs_of_pos ht]
  apply add_le_add le_rfl
  unfold l
  rw [mul_assoc (a*(1-b))]
  exact mul_le_mul_of_nonneg_left bound ht.le


theorem shrinking (k : ℕ) (w : W) :
    ∃ N, ∀ n ≥ N, |x w n - 1/2| ≤ ((31:ℝ)/32)^k := by
  induction k generalizing w with
  | zero =>
    refine ⟨0,fun n _ => ?_⟩
    rw [pow_zero]
    have := (T.state w n).1
    exact abs_le.mpr ⟨by linarith,by linarith⟩
  | succ k ih =>
    let u := ((31:ℝ)/32)^k
    have hu : 0 < u := by unfold u; positivity
    obtain ⟨d,hd,h⟩ := T.bounds w
    obtain ⟨A,hA⟩ := ih w
    obtain ⟨B,hB⟩ := ih (next w)
    obtain ⟨C,hC⟩ := T.away (next w)
    refine eventual_bound (fun n => |x w n - 1/2|) (speed x next w) (A+B+C+1)
      (a := 15/16*u) hd ?_ ?_
    · rw [pow_succ]
      change 15/16*u < u*(31/32)
      linarith
    rintro (_|n) hn
    · omega
    refine ⟨abs_nonneg _, (h _).1,(h _).2,?_⟩
    dsimp only
    rw [T.transfer,T.record]
    exact estimate (T.state w _).1 ⟨hC _ (by omega),(T.state (next w) _).1.2⟩
      (hB _ (by omega)) (lag (T.state w n).1 (hA n (by omega)) (hB n (by omega)))

theorem fair_limit (w : W) : Tendsto (x w) atTop (𝓝 (1/2)) := by
  apply Metric.tendsto_atTop.mpr
  intro ε hε
  obtain ⟨k,hk⟩ := exists_pow_lt_of_lt_one hε (show (31:ℝ)/32 < 1 by norm_num)
  obtain ⟨N,hN⟩ := T.shrinking k w
  exact ⟨N,fun n hn => by rw [Real.dist_eq]; exact lt_of_le_of_lt (hN n hn) hk⟩

theorem quarter (w : W) : Tendsto (rate x m w) atTop (𝓝 (1/4)) := by
  have a := T.fair_limit w
  have b := T.fair_limit (next w)
  have c : Tendsto (fun _ : ℕ => (1:ℝ)) atTop (𝓝 1) := tendsto_const_nhds
  have savedLimit : Tendsto (m w) atTop (𝓝 (1/8)) := by
    rw [← tendsto_add_atTop_iff_nat 1]
    simp only [T.record,saved]
    convert (a.mul (c.sub a)).mul b using 2
    norm_num
  unfold rate
  convert savedLimit.div (c.sub a) (by norm_num) using 2
  norm_num

end Tape

theorem all_words {x m : List Bool → ℕ → ℝ}
    (T : Tape (fun w => true :: w) x m) (w v : List Bool) :
    Tendsto (fun t => word x t w v) atTop (𝓝 ((1/2:ℝ)^v.length)) := by
  induction v generalizing w with
  | nil => simp only [List.length_nil,pow_zero,word]; exact tendsto_const_nhds
  | cons b v ih =>
    rw [List.length_cons,pow_succ']
    have h := T.fair_limit w
    cases b
    · have k : Tendsto (fun t => 1 - x w t) atTop (𝓝 (1/2)) := by
        convert (show Tendsto (fun _ : ℕ => (1:ℝ)) atTop (𝓝 1) from
          tendsto_const_nhds).sub h using 2
        norm_num
      exact k.mul (ih _)
    · exact h.mul (ih _)


/-- u and v are the two conditional frequencies of LL, for BC and CB.
Only the provenance varies between replays of the same ordered case. -/
def disagreement (u v : ℝ) := u*(1-u) + v*(1-v)
def gain (x y z : ℝ) := z - x + (x*y)*(x*(1-y))

theorem gain_eq (x y r : ℝ) :
    gain x y (step x y r) = (1-2*r)*(x*(1-y))*(1-x) := by
  unfold gain step
  ring

theorem audit {x y u v r : ℝ} (hx : 0 < x ∧ x < 1) (hy : 0 < y ∧ y < 1)
    (hu : 0 ≤ u ∧ u ≤ 1) (hv : 0 ≤ v ∧ v ≤ 1) (hr : r = (u+v)/2) :
    2*r*gain x y (step x y r) ≤ disagreement u v ∧
    0 ≤ disagreement u v ∧ disagreement u v ≤ 2*r := by
  have hb := mul_pos hx.1 (sub_pos.mpr hy.2)
  have hc := sub_pos.mpr hx.2
  have hd : 0 ≤ disagreement u v :=
    add_nonneg (mul_nonneg hu.1 (sub_nonneg.mpr hu.2)) (mul_nonneg hv.1 (sub_nonneg.mpr hv.2))
  have ha : 2*r*(1-2*r) ≤ disagreement u v := by
    rw [hr,disagreement]
    linarith [mul_nonneg hu.1 hv.1]
  have hbc : x*(1-y)*(1-x) ≤ 1 := by
    linarith [mul_pos hb hx.1,mul_pos hx.1 hy.1,hx.2]
  refine ⟨?_,hd,?_⟩
  · rw [gain_eq]
    linarith [mul_le_mul_of_nonneg_right ha (mul_pos hb hc).le,
      mul_le_mul_of_nonneg_left hbc hd]
  · rw [hr,disagreement]
    linarith [sq_nonneg u,sq_nonneg v]

theorem test_iff {next : W → W} {x r u v : W → ℕ → ℝ} (D : Run next x r)
    (orders : ∀ w t, (0 ≤ u w t ∧ u w t ≤ 1) ∧ (0 ≤ v w t ∧ v w t ≤ 1) ∧
      r w t = (u w t + v w t)/2) :
    (∀ w, Tendsto (x w) atTop (𝓝 p)) ↔
    ∀ w, Tendsto (fun n => disagreement (u w n) (v w n)) atTop (𝓝 0) ∧
      ∃ d > 0, ∀ᶠ n in atTop, d ≤ gain (x w n) (x (next w) n) (x w (n+1)) := by
  have obs (w : W) (n : ℕ) :
      2*r w n*gain (x w n) (x (next w) n) (x w (n+1)) ≤ disagreement (u w n) (v w n) ∧
      0 ≤ disagreement (u w n) (v w n) ∧ disagreement (u w n) (v w n) ≤ 2*r w n := by
    rw [D.update]
    obtain ⟨hu,hv,hr⟩ := orders w n
    exact audit (D.inside w n) (D.inside (next w) n) hu hv hr
  constructor
  · intro hx w
    have hr := D.necessary hx w
    constructor
    · apply Metric.tendsto_atTop.mpr
      intro ε hε
      obtain ⟨N,hN⟩ := Metric.tendsto_atTop.mp hr _ (half_pos hε)
      refine ⟨N,fun n hn => ?_⟩
      have ht := hN n hn
      rw [Real.dist_eq,sub_zero,abs_of_nonneg (D.fraction w n).1] at ht
      rw [Real.dist_eq,sub_zero,abs_of_nonneg (obs w n).2.1]
      linarith [(obs w n).2.2]
    · have h := hx w
      have k := hx (next w)
      have c : Tendsto (fun _ : ℕ => (1:ℝ)) atTop (𝓝 1) := tendsto_const_nhds
      have j : Tendsto (fun n => x w (n+1)) atTop (𝓝 p) :=
        h.comp (tendsto_add_atTop_nat 1)
      have g := (j.sub h).add ((h.mul k).mul (h.mul (c.sub k)))
      have h1 : p < 1 := by nlinarith [p_unit_closure,sq_pos_of_pos p_positive]
      have hp := p_positive
      have pg : 0 < p-p+p*p*(p*(1-p)) := by
        rw [sub_self,zero_add]
        have := sub_pos.mpr h1
        positivity
      refine ⟨_,half_pos pg,?_⟩
      exact (g.eventually (lt_mem_nhds (half_lt_self pg))).mono fun _ hh => le_of_lt hh
  · intro test
    apply D.converges
    intro w
    obtain ⟨hd,δ,hδ,he⟩ := test w
    apply Metric.tendsto_atTop.mpr
    intro ε hε
    obtain ⟨N,hN⟩ := Metric.tendsto_atTop.mp hd (2*ε*δ) (by positivity)
    obtain ⟨M,hM⟩ := eventually_atTop.mp he
    refine ⟨N+M,fun n hn => ?_⟩
    have ht := hN n (by omega)
    rw [Real.dist_eq,sub_zero,abs_of_nonneg (obs w n).2.1] at ht
    rw [Real.dist_eq,sub_zero,abs_of_nonneg (D.fraction w n).1]
    by_contra! hh
    have h := mul_le_mul hh (hM n (by omega)) hδ.le (D.fraction w n).1
    linarith [(obs w n).1]

end Previous


end Birth

end
end D0.EventMemory

#print axioms D0.EventMemory.Record.reuse
#print axioms D0.EventMemory.Birth.same_comparison
#print axioms D0.EventMemory.Birth.choices
#print axioms D0.EventMemory.Birth.count
#print axioms D0.EventMemory.Birth.interior
#print axioms D0.EventMemory.Birth.eventual_bound
#print axioms D0.EventMemory.Birth.Run.inside
#print axioms D0.EventMemory.Birth.Run.floor
#print axioms D0.EventMemory.Birth.Run.ceiling
#print axioms D0.EventMemory.Birth.Run.contraction
#print axioms D0.EventMemory.Birth.Run.bound
#print axioms D0.EventMemory.Birth.Run.converges
#print axioms D0.EventMemory.Birth.Run.necessary
#print axioms D0.EventMemory.Birth.Run.iff_limit
#print axioms D0.EventMemory.Birth.Run.reuse
#print axioms D0.EventMemory.Birth.Run.collapse
#print axioms D0.EventMemory.Birth.Run.deterministic
#print axioms D0.EventMemory.Birth.Run.fair
#print axioms D0.EventMemory.Birth.joint
#print axioms D0.EventMemory.Birth.Previous.origin
#print axioms D0.EventMemory.Birth.Previous.channels
#print axioms D0.EventMemory.Birth.Previous.valid
#print axioms D0.EventMemory.Birth.Previous.as_step
#print axioms D0.EventMemory.Birth.Previous.issue
#print axioms D0.EventMemory.Birth.Previous.exists_tape
#print axioms D0.EventMemory.Birth.Previous.Tape.state
#print axioms D0.EventMemory.Birth.Previous.Tape.runs
#print axioms D0.EventMemory.Birth.Previous.Tape.lower
#print axioms D0.EventMemory.Birth.Previous.Tape.upper
#print axioms D0.EventMemory.Birth.Previous.Tape.bounds
#print axioms D0.EventMemory.Birth.Previous.Tape.away
#print axioms D0.EventMemory.Birth.Previous.Tape.lag
#print axioms D0.EventMemory.Birth.Previous.Tape.estimate
#print axioms D0.EventMemory.Birth.Previous.Tape.shrinking
#print axioms D0.EventMemory.Birth.Previous.Tape.fair_limit
#print axioms D0.EventMemory.Birth.Previous.Tape.quarter
#print axioms D0.EventMemory.Birth.Previous.all_words
#print axioms D0.EventMemory.Birth.Previous.gain_eq
#print axioms D0.EventMemory.Birth.Previous.audit
#print axioms D0.EventMemory.Birth.Previous.test_iff
