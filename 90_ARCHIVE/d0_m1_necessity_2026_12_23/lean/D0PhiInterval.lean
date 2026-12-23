import D0PhiCriterion

/-!
Use the actual two unequal golden daughters at EVERY split. The order
AB/BA of equal-weight pairs is no longer the price coordinate. Nothing is
conditioned on a thin set of infinite inputs. Closed intervals may share
an endpoint. The prefix records still distinguish both addresses there.
-/
namespace D0.PhiTest
open Filter Topology D0.M1Test
noncomputable section

def basePrice (x : Path) : ℕ → ℝ
  | 0 => 0
  | n+1 => basePrice x n + if x n then mass x n * p else 0

def topPrice (x : Path) (n : ℕ) := basePrice x n + mass x n
def goldPrice (x : Path) := ⨆ n, basePrice x n

theorem mass_live (x : Path) (n : ℕ) : 0 < mass x n := by
  have := p_pos
  exact lt_of_lt_of_le (by positivity) (mass_bounds x n).1

theorem gold_step (x : Path) (n : ℕ) :
    basePrice x (n+1) = (if x n then basePrice x n + mass x n * p else basePrice x n) ∧
    topPrice x (n+1) = (if x n then topPrice x n else basePrice x n + mass x n * p) := by
  have total := both_children (mass x n)
  cases h : x n <;> simp [basePrice,topPrice,h,mass_step,letterWeight] at total ⊢
  linarith

theorem gold_nested (x : Path) :
    Monotone (basePrice x) ∧ Antitone (topPrice x) := by
  constructor
  · apply monotone_nat_of_le_succ
    intro i
    rw [basePrice]
    split
    · exact le_add_of_nonneg_right (mul_nonneg (mass_live x i).le p_pos.le)
    · simp
  · apply antitone_nat_of_succ_le
    intro i
    rw [(gold_step x i).2]
    split
    · exact le_rfl
    · exact add_le_add_right (mul_le_of_le_one_right (mass_live x i).le p_bounds.2.le) _

theorem gold_unit (x : Path) (n : ℕ) :
    0 ≤ basePrice x n ∧ basePrice x n < topPrice x n ∧ topPrice x n ≤ 1 := by
  have ht := gold_nested x
  exact ⟨by simpa [basePrice] using ht.1 (Nat.zero_le n),
    lt_add_of_pos_right _ (mass_live x n),
    by simpa [topPrice,basePrice,mass] using ht.2 (Nat.zero_le n)⟩

theorem gold_interval (x : Path) (n : ℕ) :
    basePrice x n ≤ goldPrice x ∧ goldPrice x ≤ topPrice x n := by
  have b (j : ℕ) : basePrice x j ≤ topPrice x n := by
    apply ((gold_nested x).1 (le_max_left j n)).trans
    exact (gold_unit x (max j n)).2.1.le.trans ((gold_nested x).2 (le_max_right j n))
  exact ⟨le_ciSup (show BddAbove (Set.range (basePrice x)) from
    ⟨topPrice x n,by rintro _ ⟨i,rfl⟩; exact b i⟩) n,ciSup_le b⟩

theorem base_converges (x : Path) : Tendsto (basePrice x) atTop (𝓝 (goldPrice x)) :=
  tendsto_atTop_ciSup (gold_nested x).1
    ⟨1,by rintro _ ⟨n,rfl⟩; exact (gold_unit x n).2.1.le.trans (gold_unit x n).2.2⟩

theorem top_converges (x : Path) : Tendsto (topPrice x) atTop (𝓝 (goldPrice x)) := by
  simpa [topPrice,Pi.add_def] using (base_converges x).add (mass_shrinks x)

theorem gold_front {n : ℕ} (x y : Path) (eq : front n x = front n y) :
    basePrice x n = basePrice y n ∧ topPrice x n = topPrice y n := by
  induction n with
  | zero => simp [basePrice,topPrice,mass]
  | succ n ih =>
    obtain ⟨lo,hi⟩ := ih (funext fun i => congrFun eq i.castSucc)
    have m : mass x n = mass y n := by unfold topPrice at hi; linarith
    have bit : x n = y n := congrFun eq (Fin.last n)
    rw [(gold_step x n).1,(gold_step y n).1,(gold_step x n).2,(gold_step y n).2,
      lo,hi,m,bit]
    exact ⟨rfl,rfl⟩

theorem gold_separate {n : ℕ} (x y : Path) (ne : front n x ≠ front n y) :
    topPrice x n ≤ basePrice y n ∨ topPrice y n ≤ basePrice x n := by
  induction n with
  | zero => exact (ne (Subsingleton.elim _ _)).elim
  | succ n ih =>
    by_cases h : front n x = front n y
    · have d : x n ≠ y n := by
        intro e
        apply ne
        funext i
        rcases lt_or_eq_of_le (Nat.le_of_lt_succ i.isLt) with u|u
        · exact congrFun h ⟨i.val,u⟩
        · simp [front,u,e]
      obtain ⟨lo,hi⟩ := gold_front x y h
      have m : mass x n = mass y n := by unfold topPrice at hi; linarith
      rw [(gold_step x n).1,(gold_step y n).1,(gold_step x n).2,(gold_step y n).2,
        lo,hi,m]
      cases a : x n <;> cases b : y n <;> simp [a,b] at d ⊢
    · rcases ih h with u|u
      · exact Or.inl (((gold_nested x).2 (Nat.le_succ n)).trans
          (u.trans ((gold_nested y).1 (Nat.le_succ n))))
      · exact Or.inr (((gold_nested y).2 (Nat.le_succ n)).trans
          (u.trans ((gold_nested x).1 (Nat.le_succ n))))

def plainPath : Path := fun _ => false
def goldenTail (r : ℕ) : Path := fun i => decide (r ≤ i)

theorem plain_value (n : ℕ) : basePrice plainPath n = 0 ∧ mass plainPath n = p^n := by
  induction n with
  | zero => simp [basePrice,mass]
  | succ n ih =>
    rw [basePrice,mass_step,ih.1,ih.2]
    simp [plainPath,letterWeight,pow_succ]

theorem all_plain : goldPrice plainPath = 0 :=
  tendsto_nhds_unique (base_converges plainPath)
    (tendsto_const_nhds.congr fun n => (plain_value n).1.symm)

theorem late_value (r : ℕ) : goldPrice (goldenTail r) = p^r := by
  have e : front r (goldenTail r) = front r plainPath := by
    funext i
    simp [front,plainPath,goldenTail,i.isLt.not_ge]
  have h : ∀ n ≥ r, topPrice (goldenTail r) n = p^r := by
    intro n a
    induction n, a using Nat.le_induction with
    | base => rw [(gold_front _ _ e).2,topPrice,(plain_value r).1,(plain_value r).2,zero_add]
    | succ n b ih => simp [(gold_step _ n).2,show goldenTail r n = true by simp [goldenTail,b],ih]
  exact tendsto_nhds_unique (top_converges _)
    (tendsto_const_nhds.congr' ((eventually_atTop.mpr ⟨r,h⟩).mono fun _ u => u.symm))

end
end D0.PhiTest
