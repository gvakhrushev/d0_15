import D0.Condensed.IncrementMetricExchange

/-!
# All tests and reconstruction use one instrument

A kernel vector would give a divergent experiment reporting exactly the
background. This contradicts the proved convergence theorem for the tests.
Hence the ten actual measurements are complete. Both the tree comparisons
and the stages of the restored tower use only these numbers.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

theorem instrument_injective : Function.Injective instrument := by
  rw [← LinearMap.ker_eq_bot, LinearMap.ker_eq_bot']
  intro v hz
  by_contra hv
  obtain ⟨A, hs, he, x, hx⟩ := blind_direction instrument v hv hz
  have hp (n : ℕ) (y : D0Continuum) : Pass (observed A n y) := by
    have hg : (observed A n y).IsSymm := minkowski4_isSymm.add (deviation_symm hs n y)
    apply (pass_iff hg).mpr
    rw [he]
    exact (pass_iff minkowski4_isSymm).mp background_pass
  obtain ⟨u, h, _⟩ := comparison_limit hs hp
  apply hx
  refine ⟨u.endpoint x, fun i j => ?_⟩
  simp_rw [← h]
  exact u.tendsto_entry zero_lt_one le_rfl x i j

def detector : Sym4Vec ≃ₗ[ℝ] Sym4Vec :=
  LinearEquiv.ofBijective instrument
    ⟨instrument_injective, LinearMap.injective_iff_surjective.mp instrument_injective⟩

def restore (v : Sym4Vec) : Mat := sym4OfVec (detector.symm v)

def decode (R : Report) : Report := fun n w => detector.symm (R n w)

def values (R : Report) (n : ℕ) (x : D0Continuum) : Sym4Vec :=
  detector (vecOfSym4 minkowski4) + (1/2 : ℝ) •
    (R n (fun i => beta x i.val) - R n (fun i => beta (opposite x) i.val))

theorem restore_values (R : Report) (n : ℕ) (x : D0Continuum) :
    restore (values R n x) = paired (decode R) n x := by
  have ha (v w : Sym4Vec) : sym4OfVec (v+w) = sym4OfVec v + sym4OfVec w := by ext; rfl
  have hs (v w : Sym4Vec) : sym4OfVec (v-w) = sym4OfVec v - sym4OfVec w := by ext; rfl
  have hm (v : Sym4Vec) : sym4OfVec ((1/2 : ℝ) • v) = (1/2 : ℝ) • sym4OfVec v := by ext; rfl
  rw [restore, values, map_add, LinearEquiv.symm_apply_apply, map_smul, map_sub, ha,
    sym4OfVec_vecOfSym4 _ minkowski4_isSymm, hm, hs]
  rfl

theorem report_values (R : Report) (n : ℕ) (x : D0Continuum) :
    instrument (vecOfSym4 (paired (decode R) n x)) = values R n x := by
  rw [← restore_values, restore, vecOfSym4_sym4OfVec]
  exact detector.apply_symm_apply _

theorem restore_difference (v w : Sym4Vec) : restore (v - w) = restore v - restore w := by
  rw [restore, map_sub]
  ext; rfl

theorem restore_injective : Function.Injective restore := by
  intro v w h
  apply detector.symm.injective
  rw [← vecOfSym4_sym4OfVec (detector.symm v), ← vecOfSym4_sym4OfVec (detector.symm w)]
  exact congrArg vecOfSym4 h

/-- No access to an unmeasured entry or to an infinite object. -/
def Checks (R : Report) : Prop :=
  (∀ n k, k < n → ∀ x,
    values R (n+1) (reset x (k+1)) - values R (n+1) (reset x k) =
      values R n (reset x (k+1)) - values R n (reset x k)) ∧
  ∀ n x, accept (values R n x)

theorem checks_iff (R : Report) : Checks R ↔
    Preserves (paired (decode R)) ∧ (∀ n x, Pass (paired (decode R) n x)) := by
  apply and_congr
  · unfold Preserves
    refine forall_congr' fun n => forall_congr' fun k => forall_congr' fun _ =>
      forall_congr' fun x => ?_
    rw [← restore_injective.eq_iff, restore_difference, restore_difference]
    simp only [restore_values]
  · refine forall_congr' fun n => forall_congr' fun x => ?_
    rw [pass_iff (paired_symm _ _ _), report_values]

/-- The actual ten numerical readings are returned by the same restored
tower at *every* level of the experiment, before taking a limit. -/
theorem instrument_limit {R : Report} (h : Checks R) :
    ∃ u : Data 1 (13/40) D0Continuum,
      (∀ n x, u.stage n x = restore (values R n x)) ∧
      (∀ n x, instrument (vecOfSym4 (u.stage n x)) = values R n x) ∧
      u.UniformTails ∧ TendstoUniformly u.stage u.endpoint atTop ∧
      Continuous u.endpoint ∧
      (∀ x, (u.endpoint x).det ≤ -(27/1600) ∧ Split (u.endpoint x)) ∧
      ∃ cf : CondensedLorentzianCoframe D0Continuum,
        ∀ x, coframeMetric (cf.e x) = u.endpoint x := by
  obtain ⟨ht, hp⟩ := (checks_iff R).mp h
  obtain ⟨u, he, _, hu, hu', hg, hf, _⟩ := measured_limit ht hp
  refine ⟨u, ?_, ?_, hu, ?_, u.continuous_endpoint zero_lt_one le_rfl hu,
    fun x => (hg x).2, hf⟩
  · intro n x
    rw [he, restore_values]
  · intro n x
    rw [he, report_values]
  · rw [funext he]
    exact hu'

def record (R : Report) : Report := fun n w => detector (R n w)

theorem decode_record (R : Report) : decode (record R) = R := by
  funext n w
  exact detector.symm_apply_apply _

theorem example_instrument :
    let R := record (encode (deviation signal))
    Checks R ∧ ∀ n x, exampleData.stage n x = restore (values R n x) := by
  intro R
  have he : decode R = encode (deviation signal) := decode_record _
  rw [checks_iff, he]
  refine ⟨⟨example_tests.1, example_tests.2.1⟩, ?_⟩
  intro n x
  rw [restore_values, he, example_tests.2.2]

end D0.Condensed.IncrementMetric.Archive
