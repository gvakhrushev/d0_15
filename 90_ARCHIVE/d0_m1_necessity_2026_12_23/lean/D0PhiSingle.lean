import D0PhiQuestion

/-! Test the proposed extra requirement in both directions. The bare
existential oldSubject is exactly as strong as the finite admission
test. A single implementation can also be used throughout. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
open D0.Foundation.VerifiabilityNecessity
noncomputable section
open scoped Classical

theorem subject_iff {P : VerificationProtocol} (v : VerificationContract P)
    (n : ℕ) (f : ℕ → Prop) : oldSubject P n f ↔ swapMass n f = 0 := by
  refine ⟨agreement_by_contradiction v,?_⟩
  intro h w
  obtain ⟨x,y,ne⟩ := v.state_nontrivial.exists_pair_ne
  obtain ⟨i,_,_⟩ := v.line_nontrivial.exists_pair_ne
  obtain ⟨j⟩ := v.catalogue_nonempty
  have both := (swap_zero n f).mp h w
  by_cases g : f (plain w)
  · refine ⟨x,y,fun c => ⟨i,j,?_⟩⟩
    rw [v.correct]
    cases c <;> simp [ne,output,g,both.mp g]
  · refine ⟨x,x,fun c => ⟨i,j,?_⟩⟩
    rw [v.correct]
    cases c <;> simp [output,g,mt both.mpr g]

theorem rejection_le (n b : ℕ) (f : ℕ → Prop)
    (ok : ∀ z, can n z → z ≤ b → f z) :
    1 - yes n f ≤ p^b := by
  have h : 1 ≤ yes n f + tailMass n (b+1) := by
    rw [yes,tailMass,← avg_add]
    apply avg_lower
    intro z c
    by_cases e : b+1 ≤ z
    · simp only [above,if_pos e,tell]; split <;> norm_num
    · simp [above,e,tell,ok z c (by omega)]
  linarith [geometric_tail n b]

variable {F : Family} {V A : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

theorem subject_is_issue {P : VerificationProtocol} (v : VerificationContract P)
    (t : F.Tape) :
    (∀ k, oldSubject P (2*pairs l (J+k)) (result s t k)) ↔ (compared s).issued t := by
  rw [← one_exchange s t]
  exact forall_congr' fun k => subject_iff v _ _

def refused (t : F.Tape) (k : ℕ) := 1 - yes (2*pairs l (J+k)) (result s t k)

theorem refusal_unit (t : F.Tape) (k : ℕ) :
    0 ≤ refused s t k ∧ refused s t k ≤ 1 := by
  unfold refused
  constructor <;> linarith [(yes_bounds (2*pairs l (J+k)) (result s t k)).1,
    (yes_bounds (2*pairs l (J+k)) (result s t k)).2]

theorem conflict_upper (t : F.Tape) (k : ℕ) :
    0 ≤ conflict s t k ∧ conflict s t k ≤ 2 * refused s t k := by
  have h := yes_bounds (2*pairs l (J+k)) (result s t k)
  change 0 ≤ 2 * _ * refused s t k ∧ 2 * _ * refused s t k ≤ _
  have u := (refusal_unit s t k).1
  exact ⟨mul_nonneg (mul_nonneg (by norm_num) h.1) u,
    mul_le_mul_of_nonneg_right (by linarith [h.2]) u⟩

theorem rare_conflict (t : F.Tape) (rare : Tendsto (refused s t) atTop (𝓝 0)) :
    Tendsto (conflict s t) atTop (𝓝 0) := by
  apply squeeze_zero (fun k => (conflict_upper s t k).1) (fun k => (conflict_upper s t k).2)
  simpa using rare.const_mul 2

theorem small_refusal (t : F.Tape) (v : 0 < V)
    (tiny : Tendsto (peak V 0 F t) atTop (𝓝 0)) :
    Tendsto (refused s t) atTop (𝓝 0) := by
  have mesh : Tendsto (fun k => A * standardMesh J k) atTop (𝓝 0) := by
    have e := ((tendsto_pow_atTop_nhds_zero_of_lt_one
      (by norm_num : (0:ℝ) ≤ 1/4) (by norm_num)).comp
      (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)).const_mul A
    simpa [Function.comp_def,standardMesh] using e
  apply Metric.tendsto_nhds.2
  intro ε pos
  obtain ⟨b,small⟩ := ((tendsto_pow_atTop_nhds_zero_of_lt_one p_pos.le p_bounds.2).eventually
    (gt_mem_nhds pos)).exists
  have close : Tendsto (fun k => (b:ℝ) * peak V 0 F t k + A * standardMesh J k)
      atTop (𝓝 0) := by simpa using (tiny.const_mul (b:ℝ)).add mesh
  filter_upwards [close.eventually (gt_mem_nhds v)] with k near
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (refusal_unit s t k).1]
  refine lt_of_le_of_lt (rejection_le _ b _ ?_) small
  intro z canZ le i
  rw [assay_iff]
  have h := (abs_le.mp (s.linear t k i z canZ)).2
  have u : (z:ℝ) * unitBill a t k i ≤ b * peak V 0 F t k :=
    mul_le_mul (by exact_mod_cast le) (below_peak _ i) (abs_nonneg _) (Nat.cast_nonneg _)
  linarith

/-- For two independent input words of ONE method this is an
equivalence, without a prescribed approximation rate. -/
theorem same_rule_iff (sep : separates l) (t : F.Tape) (v : 0 < V) :
    Tendsto (conflict s t) atTop (𝓝 0) ↔ Tendsto (peak V 0 F t) atTop (𝓝 0) :=
  ⟨agreement_limit s sep t,fun h => rare_conflict s t (small_refusal s t v h)⟩

end
end D0.PhiTest
