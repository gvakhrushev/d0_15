import Agreement

/-! No bound on a sign sum divided by the lattice spacing.
The same weighted pool is prepared before testing either setting. -/
namespace D0.Independent.Sample
open Filter Topology Set
noncomputable section

variable {X : Type} [NormedAddCommGroup X] (s : Sample X)

/-- The mean of max(1, |z|, |w|)^2 lies in this interval. -/
def size (m : ℕ → ℕ → ℝ) :=
  ∀ n l, 1 ≤ m n l ∧ m n l ≤ 1 + s.energy n + s.energy l

def alike (m : ℕ → ℕ → ℝ) (n l : ℕ) :=
  (3 + (s.energy n + s.energy l) / (2*m n l)) / 4

def mixed (m e : ℕ → ℕ → ℝ) (n l : ℕ) :=
  (3 - 2*e n l + s.product n l / m n l) / 4

def pooled (m e : ℕ → ℕ → ℝ) :=
  ∀ ε : ℝ, 0 < ε → ∃ᶠ n in atTop, ∀ᶠ l in atTop, s.alike m n l ≤ s.mixed m e n l + ε

variable {m e : ℕ → ℕ → ℝ}

theorem split (n l : ℕ) :
    8 * (s.alike m n l - s.mixed m e n l) = 4*e n l + s.difference n l / m n l := by
  unfold alike mixed product
  simp only [div_eq_mul_inv,mul_inv_rev]
  ring

theorem growth (n l : ℕ) : s.energy l ≤ 2 * (s.energy n + s.difference n l) := by
  have b : ‖s.u l‖ ≤ ‖s.u n‖ + dist (s.u n) (s.u l) := by
    simpa only [dist_zero_right,dist_comm (s.u l) (s.u n),add_comm]
      using dist_triangle (s.u l) (s.u n) 0
  have c := pow_le_pow_left₀ (norm_nonneg _) b 2
  unfold energy difference
  nlinarith only [s.pos n,s.pos l,c,sq_nonneg (‖s.u n‖ - dist (s.u n) (s.u l))]

theorem tight (w : s.size m) (pos : ∀ n l, 0 ≤ e n l) (k : s.pooled m e) :
    ∃ C : ℝ, 0 < C ∧ ∀ᶠ l in atTop, s.energy l ≤ C := by
  obtain ⟨n,h⟩ := (k (1/32) (by norm_num)).exists
  have a : 0 ≤ s.energy n := add_nonneg (sq_nonneg _) (s.pos n)
  refine ⟨1 + 5*s.energy n,by positivity,?_⟩
  filter_upwards [h] with l b
  have d : s.difference n l / m n l ≤ 1/4 := by
    linarith only [s.split (m := m) (e := e) n l,b,pos n l]
  have u := (div_le_iff₀ (zero_lt_one.trans_le (w n l).1)).mp d
  linarith only [u,(w n l).2,s.growth n l]

theorem pool_iff (w : s.size m) (pos : ∀ n l, 0 ≤ e n l) :
    s.pooled m e ↔ s.good e := by
  constructor
  · intro k δ hd
    obtain ⟨C,c,h⟩ := s.tight w pos k
    let B := 1 + C + C
    have p : 1 ≤ B := by unfold B; linarith
    have bp := zero_lt_one.trans_le p
    have f : 0 < δ / B / 16 := by positivity
    apply ((k _ f).and_eventually h).mono
    rintro n ⟨old,hn⟩
    filter_upwards [old,h] with l v hl
    have b : m n l ≤ B := (w n l).2.trans (add_le_add (add_le_add le_rfl hn) hl)
    have a : s.difference n l / B ≤ s.difference n l / m n l :=
      div_le_div_of_nonneg_left (s.nonneg n l) (zero_lt_one.trans_le (w n l).1) b
    have j : 4*e n l / B ≤ 4*e n l :=
      div_le_self (mul_nonneg (by norm_num) (pos _ _)) p
    apply (div_lt_div_iff_of_pos_right bp).mp
    rw [add_div]
    have q : 0 < δ / B := by positivity
    linarith only [s.split (m := m) (e := e) n l,v,a,j,q]
  intro k ε h
  apply (k ε h).mono
  intro n a
  filter_upwards [a] with l b
  have d := div_le_self (s.nonneg n l) (w n l).1
  linarith only [s.split (m := m) (e := e) n l,b,d,h]

end
end D0.Independent.Sample
