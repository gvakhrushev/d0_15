import Resume

/-!
Stationary increments versus least cost at every finite stop.
Only finite-window events are used. P may be outer probability.
Neither independence nor ergodicity nor stationarity of hidden states.
-/
noncomputable section
namespace D0.Stationary
open D0.ScenePrice
open D0.Meter
open D0.Foundation.EndogenousActionQuantum

variable {Ω : Type*} (E : Ω → ℕ → ℝ) (P : Set Ω → ℝ)

/-- A drawdown smaller than m tenths at the end of this finite window. -/
def low (start n m : ℕ) : Set Ω :=
  {x | ∀ j ≤ n, E x (start+j) - E x (start+n) < (m : ℝ) / 10}

structure Law : Prop where
  unit : P Set.univ = 1
  mono : ∀ S T, S ⊆ T → P S ≤ P T
  sub : ∀ S T, P (S ∪ T) ≤ P S + P T
  shift : ∀ s n m, P (low E s n m) = P (low E 0 n m)

variable {E P}

def block (E : Ω → ℕ → ℝ) (n m len : ℕ) : Set Ω :=
  {x | ∃ i ≤ len, x ∈ low E i n m}

theorem union_bound (law : Law E P) (n m len : ℕ) :
    P (block E n m len) ≤ ((len:ℝ)+1) * P (low E 0 n m) := by
  induction len with
  | zero =>
    have sub : block E n m 0 ⊆ low E 0 n m := by
      rintro x ⟨i,le,ok⟩
      simpa [Nat.eq_zero_of_le_zero le] using ok
    simpa using law.mono _ _ sub
  | succ l ih =>
    have sub : block E n m (l+1) ⊆ block E n m l ∪ low E (l+1) n m := by
      rintro x ⟨i,le,ok⟩
      rcases eq_or_lt_of_le le with e|lt
      · exact .inr (e ▸ ok)
      · exact .inl ⟨i,Nat.lt_succ_iff.mp lt,ok⟩
    have t := (law.mono _ _ sub).trans (law.sub _ _)
    rw [law.shift (l+1)] at t
    push_cast
    linarith

/-- Peel off a backward excursion of at least one tenth. -/
theorem peel (n l m : ℕ) :
    low E 0 (n+l) (m+1) ⊆ low E n l 1 ∪ block E n m l := by
  intro x hx
  by_cases h : x ∈ low E n l 1
  · exact .inl h
  · change ¬ ∀ i ≤ l, E x (n+i) - E x (n+l) < ((1:ℕ):ℝ)/10 at h
    push Not at h
    obtain ⟨i,hi,diff⟩ := h
    refine .inr ⟨i,hi,?_⟩
    intro t ht
    have bound := hx (i+t) (by omega)
    rw [zero_add,zero_add] at bound
    rw [add_comm i n]
    push_cast at *
    linarith

theorem propagate (law : Law E P)
    (small : ∀ a : ℝ, 0 < a → ∃ n, P (low E 0 n 1) < a)
    (m : ℕ) : ∀ a : ℝ, 0 < a → ∃ n, P (low E 0 n (m+1)) < a := by
  induction m with
  | zero => exact small
  | succ m ih =>
    intro a ha
    obtain ⟨l,hl⟩ := small (a/2) (by positivity)
    obtain ⟨n,hn⟩ := ih (a/2/(l+1:ℝ)) (by positivity)
    have t := (law.mono _ _ (peel (E := E) n l (m+1))).trans (law.sub _ _)
    rw [law.shift n] at t
    have estimate := union_bound law n (m+1) l
    have price := (lt_div_iff₀ (show (0:ℝ)<l+1 by positivity)).mp hn
    exact ⟨n+l, by linarith⟩

theorem recurrent (law : Law E P)
    (limit : ∀ x i j, i ≤ j → E x i - E x j ≤ 2) :
    ∃ c : ℝ, 0 < c ∧ ∀ n, c ≤ P (low E 0 n 1) := by
  by_contra! h
  obtain ⟨n,t⟩ := propagate law h 20 1 (by norm_num)
  have all : Set.univ ⊆ low E 0 n 21 := by
    intro x _ i hi
    have u := limit x i n hi
    rw [zero_add,zero_add]
    norm_num
    linarith
  have p := law.mono _ _ all
  rw [law.unit] at p
  exact t.not_ge p

def Gap (k : ℝ) : Prop :=
  ∀ s n, 0 < n → (price s n : ℝ) + 1/10 < k*n ∧ k*n < (price s n : ℝ)+2

def excess (A : Ω → ℕ → ℕ) (k : ℝ) (x : Ω) (i : ℕ) : ℝ := A x i - k*i

variable {k : ℝ} {A : Ω → ℕ → ℕ} {z : Ω → ℕ → Zone}

theorem drawdown (gap : Gap k) (funded : ∀ x j, Solvent (A x) (z x) j)
    (x : Ω) (i j : ℕ) (h : i ≤ j) :
    excess A k x i - excess A k x j ≤ 2 := by
  by_cases e : i = j
  · rw [e,sub_self]
    norm_num
  have bound := (gap (z x i) (j-i) (by omega)).2
  rw [Nat.cast_sub h] at bound
  have p : (A x i : ℝ) + price (z x i) (j-i) ≤ A x j := by
    exact_mod_cast funded x j i h
  unfold excess
  linarith

/-- All earlier starts lose against the same target date. -/
theorem cheaper {x : Ω} {n d : ℕ} (gap : Gap k) (hd : d < n)
    (hits : x ∈ low (excess A k) 0 n 1) (z' : ℕ → Zone) :
    required (A x) z' d (n-d) < A x n := by
  obtain ⟨t,ht,e⟩ := witness (A x) z' d (n-d)
  rw [e,show d-t+(n-d) = n-t by omega]
  have small := hits t (by omega)
  rw [zero_add,zero_add] at small
  have slack := (gap (z' t) (n-t) (by omega)).1
  rw [Nat.cast_sub (show t ≤ n by omega)] at slack
  unfold excess at small
  push_cast at small
  have cost : (A x t : ℝ) + price (z' t) (n-t) < A x n := by linarith
  exact_mod_cast cost

theorem obstruction (gap : Gap k) (funded : ∀ x j, Solvent (A x) (z x) j)
    (law : Law (excess A k) P) :
    ∃ c : ℝ, 0 < c ∧ ∀ n, c ≤ P {x | ∀ d < n,
      A x d + bill (A x) (z x) d (n-d) < A x n} := by
  obtain ⟨c,pos,freq⟩ := recurrent law (drawdown gap funded)
  refine ⟨c,pos,fun n => (freq n).trans (law.mono _ _ ?_)⟩
  intro x hx d hd
  rw [account]
  exact cheaper gap hd hx _

#print axioms peel
#print axioms recurrent
#print axioms drawdown
#print axioms cheaper
#print axioms obstruction

end D0.Stationary
