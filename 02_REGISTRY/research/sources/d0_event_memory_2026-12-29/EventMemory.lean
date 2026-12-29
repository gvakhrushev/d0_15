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
end D0.EventMemory

#print axioms D0.EventMemory.Record.reuse
