import D0PhiGoldenClock

/-!
Dichotomy on the actual golden cylinders. If the terminal allowance
has a positive floor, a whole cylinder of positive original mass
passes forever with nonvanishing price. No special infinite input is
needed, and the full sequence of previous answers is retained.
-/
namespace D0.PhiTest
open D0.GRFinish D0.M1Test Filter Topology
open D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility
noncomputable section

theorem stamp_test (b : Grouping) (x : Path) :
    (goldTest b).issued x ↔ ∀ k, basePrice x (k+1) < aperture b k := by
  rw [golden_permission]
  apply forall_congr'
  intro k
  have h : (0:ℝ) < copies k := by exact_mod_cast copies_positive k
  rw [aperture,lt_div_iff₀ h,← Nat.cast_one (R := ℝ),← Nat.cast_add,
    ← Nat.floor_lt (mul_nonneg (gold_unit x _).1 h.le),Nat.lt_succ_iff]
  rfl

theorem zero_address (x : Path) : goldPrice x = 0 ↔ x = plainPath := by
  constructor
  · intro h
    funext i
    change x i = false
    by_contra! ne
    have bit : x i = true := by cases e : x i <;> simp_all
    have e := (gold_interval x (i+1)).1
    rw [h,(gold_step _ _).1,bit,if_pos rfl] at e
    exact (add_pos_of_nonneg_of_pos (gold_unit x i).1 (mul_pos (mass_live x i) p_pos)).not_ge e
  · rintro rfl
    exact all_plain

theorem gold_only (b : Grouping) (h : fine b) (x : Path) :
    (goldTest b).issued x ↔ x = plainPath := by
  refine ⟨fun ok => (zero_address x).mp ((gold_stationary x).mp
    ((gold_test_iff b).mpr h _ ok)),?_⟩
  rintro rfl
  exact low_accepted b _ fun k => all_plain.trans_lt (aperture_pos b k)

/-- A fixed prefix, chosen before either verifier receives an extension.
All its continuations pass. Their limiting prices are uniformly positive. -/
theorem positive_cylinder (b : Grouping) (bad : ¬fine b) :
    ∃ r, 0 < mass (goldenTail r) (r+1) ∧
      ∀ x, front (r+1) x = front (r+1) (goldenTail r) →
        (goldTest b).issued x ∧ ¬ (goldTest b).stationary x ∧
        p^(r+1) ≤ goldPrice x ∧ goldPrice x ≤ p^r := by
  unfold fine at bad
  push Not at bad
  obtain ⟨ε,pos,bound⟩ := bad
  obtain ⟨r,h⟩ := ((tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2).eventually
    (gt_mem_nhds pos)).exists
  refine ⟨r,mass_live _ _,?_⟩
  intro x eq
  have e : front r x = front r plainPath := by
    funext i
    have step := congrFun eq i.castSucc
    simpa [front,plainPath,goldenTail,i.isLt.not_ge] using step
  have bit : x r = true := by
    have step := congrFun eq (Fin.last r)
    simpa [front,goldenTail] using step
  obtain ⟨lo,hi⟩ := gold_front x plainPath e
  rw [topPrice,lo,topPrice,(plain_value r).1,(plain_value r).2,zero_add,zero_add] at hi
  have low := (gold_interval x (r+1)).1
  rw [(gold_step x r).1,bit,if_pos rfl,lo,hi,(plain_value r).1,zero_add,← pow_succ] at low
  have high := (gold_interval x r).2
  rw [topPrice,lo,hi,(plain_value r).1,zero_add] at high
  exact ⟨low_accepted b x (fun k => high.trans_lt (h.trans_le (bound k))),
    fun st => (lt_of_lt_of_le (pow_pos p_pos _) low).ne' ((gold_stationary x).mp st),low,high⟩

theorem nonzero_reading (x : Path) (k : ℕ) :
    0 < stamp x k ↔ front (k+1) x ≠ front (k+1) plainPath := by
  have h : stamp plainPath k = 0 := by simp [stamp,(plain_value _).1]
  rw [Nat.pos_iff_ne_zero,← h,ne_eq,stamp_front]

/-- Finite, unconditional weight. All words are physically answerable
on the unrestricted clock. A nonzero count certifies nonstationarity
for every continuation of any word in this sum. -/
theorem nonzero_mass (k : ℕ) :
    (∑ w : Word (k+1), if 0 < stamp (stretch w) k then weight w else 0) = 1-p^(k+1) := by
  let z : Word (k+1) := fun _ => false
  have hit (w : Word (k+1)) : 0 < stamp (stretch w) k ↔ w ≠ z := by
    have same : front (k+1) (stretch w) = w := by funext i; simp [front,stretch,i.isLt]
    rw [nonzero_reading,same]
    rfl
  have hz : weight z = p^(k+1) := by simp [weight,z,letterWeight]
  simp_rw [hit]
  rw [← unit_mass (k+1),← hz,← Finset.sum_erase_eq_sub (Finset.mem_univ z)]
  rw [← Finset.sum_filter]
  congr 1
  ext w
  simp

/-- The verification contract ranges over the lists of the same actual
transactions as golden_charge. It does not assert two physical
apparatus realizations in nature. -/
theorem golden_failure :
    VerificationContract protocol ∧
    (∀ line, M1ClassAdmissible (verificationCatalogueSystem protocol) line) ∧
    separates goldenLog ∧ resolved goldenLog goldPrice ∧
    (∀ k x y, goldenRead x k (0,0,false) = goldenRead y k (0,0,false) ↔
      front (k+1) x = front (k+1) y) ∧
    (∀ k, ∃ x y, goldenRead x k (0,0,false) = goldenRead y k (0,0,false) ∧
      dist (goldPrice x) (goldPrice y) = p^(k+1)) ∧
    (∀ x, goldenClock.issued x) ∧
    (∀ x, goldenClock.stationary x ↔ x = plainPath) ∧
    goldenClock.Admission ∧ goldenClock.Work ∧ ¬goldenClock.Limits ∧ ¬goldenClock.Conclusion := by
  have bad : ¬goldenClock.Conclusion := by
    intro h
    have e := (gold_stationary _).mp (h.2.1 _ (golden_returns (goldenTail 1)))
    rw [late_value,pow_one] at e
    exact p_pos.ne' e
  refine ⟨valid,m1_as_verifiability_necessity valid,golden_separation.1,golden_separation.2,
    fun k x y => (only_paid_record k x y).1.trans (only_paid_record k x y).2,
    fun k => (true_gold_diameter k).2,golden_returns,
    fun x => (gold_stationary x).trans (zero_address x),golden_admission,golden_work,
    fun l => bad (goldenClock.sameFamily l golden_admission golden_work),bad⟩

end
end D0.PhiTest
