import D0PhiOrder

/-! A single exchange of two initial letters, leaving every letter of
the test word unchanged. The proof neither prescribes a frequency of
experiments nor equates the uniform trace with the original masses. -/
namespace D0.PhiTest
open D0GRExecution
variable {n : ℕ}

theorem neutral_pair (w : Word n) (b : Bool) (zero : walk n w = 0) :
    walk (n+2) (sn (sn w b) false) = 0 := by
  simp [walk,sn,zero,fall]

/-- Choose m pairs AA and the remaining pairs BA. On the fixed rule
their net contribution is 2m. With feedback every pair returns to zero. -/
theorem witnesses (n m : ℕ) (h : m ≤ n) :
    ∃ w : Word (2*n), walk _ w = 0 ∧ signedOrder w = 2*(m:ℤ) := by
  induction n generalizing m with
  | zero =>
    have e : m = 0 := by omega
    exact ⟨fun _ => false,rfl,by simp [e,signedOrder,countB]⟩
  | succ n ih =>
    rw [Nat.mul_succ]
    cases m with
    | zero =>
      obtain ⟨w,u,v⟩ := ih 0 (Nat.zero_le _)
      exact ⟨sn (sn w true) false,neutral_pair _ _ u,by rw [signed_snoc,signed_snoc,v]; norm_num⟩
    | succ m =>
      obtain ⟨w,u,v⟩ := ih m (by omega)
      exact ⟨sn (sn w false) false,neutral_pair _ _ u,by
        rw [signed_snoc,signed_snoc,v]; simp; ring⟩

noncomputable section
open scoped Classical

def fixedYes (n : ℕ) (f : ℕ → Prop) :=
  ∑ w : Word n, weight w * tell f (plain w)

def swapMass (n : ℕ) (f : ℕ → Prop) :=
  2 * p^3 * ∑ w : Word n, weight w *
    if f (plain w) ↔ f (walk _ w) then (0:ℝ) else 1

theorem swap_zero (n : ℕ) (f : ℕ → Prop) :
    swapMass n f = 0 ↔ ∀ w : Word n, f (plain w) ↔ f (walk _ w) := by
  have pos := p_pos
  rw [swapMass,mul_eq_zero,or_iff_right (by positivity : (2:ℝ)*p^3 ≠ 0),
    Finset.sum_eq_zero_iff_of_nonneg]
  · simp [fun w : Word n => (positive_weight w).ne']
  · intro w _
    exact mul_nonneg (positive_weight w).le (by split <;> norm_num)

theorem plain_can (w : Word n) : can n (plain w) := by
  obtain ⟨v,rfl⟩ := (assign_bijective n).2 w
  rw [actual_walk]
  exact attainable n v

theorem exact_swap (n : ℕ) (f : ℕ → Prop) (eq : f 0) :
    swapMass (2*n) f = 0 ↔ mismatch (2*n) f = 0 := by
  have cover (z : ℕ) (h : can (2*n) z) : ∃ w : Word (2*n), walk _ w = 0 ∧ plain w = z := by
    obtain ⟨w,b,e⟩ := witnesses n (z/2) (by have := h.1; omega)
    refine ⟨w,b,?_⟩
    rw [plain,e]
    unfold can at h
    omega
  rw [swap_zero]
  constructor
  · intro same
    apply all_answer
    intro z hz
    obtain ⟨w,b,rfl⟩ := cover z hz
    exact (same w).mpr (by rwa [b])
  · intro h
    have g (z : ℕ) (hz : can (2*n) z) : f z := by
      obtain ⟨w,_,rfl⟩ := cover z hz
      obtain ⟨v,rfl⟩ := (assign_bijective _).2 w
      rw [actual_walk]
      exact (unanimous f eq).mp h v
    intro w
    exact iff_of_true (g _ (plain_can w)) (g _ (attainable _ w))

theorem swap_lower (n : ℕ) (f : ℕ → Prop) :
    2 * p^3 * (yes n f - fixedYes n f) ≤ swapMass n f := by
  have pos := p_pos
  apply mul_le_mul_of_nonneg_left _ (by positivity : (0:ℝ) ≤ 2*p^3)
  rw [fixedYes,yes,actual_average,← Finset.sum_sub_distrib]
  apply Finset.sum_le_sum
  intro w _
  rw [← mul_sub]
  refine mul_le_mul_of_nonneg_left ?_ (positive_weight w).le
  by_cases a : f (plain w) <;> by_cases b : f (walk _ w) <;> simp [a,b,tell]

/-- The bound on the first rule is the original estimate (Ск96),
now applied to exactly the same test words as the feedback rule. -/
theorem fixed_small (n K : ℕ) (f : ℕ → Prop) (bounded : ∀ w : Word n, f (plain w) → plain w ≤ K) :
    fixedYes n f ^ 2 * p^K ≤ (4*p^3)^n := by
  let ok := (Finset.univ : Finset (Word n)).filter fun w => f (plain w)
  have eq : fixedYes n f = ∑ w ∈ ok, p^(n + countB w) := by
    simp [fixedYes,ok,Finset.sum_filter,tell,inherited_mass]
  rw [eq]
  apply bounded_tally p p_pos p_bounds.2.le n K countB
  · exact (Finset.card_filter_le _ _).trans (by simp [Word])
  · intro w hw
    have g := bounded w (Finset.mem_filter.mp hw).2
    rw [plain,signedOrder] at g
    omega

end
end D0.PhiTest
