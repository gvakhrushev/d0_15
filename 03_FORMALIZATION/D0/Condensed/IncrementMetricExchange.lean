import D0.Condensed.IncrementMetricExample

/-!
# Recovering the signed response law by testing old comparisons

At length n the raw apparatus is an arbitrary table on the finite words.
No compatibility, summability or superposition is assumed. Read half the
contrast with the exchanged word. Test an old contrast again after one
common reference letter on each edge of a tree of old words.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix Filter Topology

abbrev FieldOnArchive := ℕ → D0Continuum → Mat
abbrev Report := ∀ n, BinaryStage n → Sym4Vec

def score (R : Report) (n : ℕ) (x : D0Continuum) : Mat :=
  sym4OfVec (R n (fun i => beta x i.val))

def paired (R : Report) (n : ℕ) (x : D0Continuum) : Mat :=
  minkowski4 + (1/2 : ℝ) • (score R n x - score R n (opposite x))

theorem score_agree (R : Report) {n : ℕ} {x y : D0Continuum}
    (h : Agree n (beta x) (beta y)) : score R n x = score R n y :=
  congrArg (fun w => sym4OfVec (R n w)) (funext (fun i => h i.val i.isLt))

theorem paired_agree (R : Report) {n : ℕ} {x y : D0Continuum}
    (h : Agree n (beta x) (beta y)) : paired R n x = paired R n y := by
  have hf : Agree n (beta (opposite x)) (beta (opposite y)) := by
    intro i hi
    simp only [opposite, beta_embed, h i hi]
  rw [paired, paired, score_agree R h, score_agree R hf]

theorem paired_symm (R : Report) (n : ℕ) (x : D0Continuum) : (paired R n x).IsSymm :=
  minkowski4_isSymm.add (((sym4OfVec_isSymm _).sub (sym4OfVec_isSymm _)).smul _)

theorem paired_zero (R : Report) (x : D0Continuum) : paired R 0 x = minkowski4 := by
  have h : Agree 0 (beta x) (beta (opposite x)) := fun _ hi => (Nat.not_lt_zero _ hi).elim
  rw [paired, score_agree R h, sub_self, smul_zero, add_zero]

/-- The letter k and all later letters are reset to the reference. -/
def reset (x : D0Continuum) (k : ℕ) : D0Continuum :=
  embed fun i => if i < k then beta x i else true

theorem reset_reference {i k : ℕ} (x : D0Continuum) (h : k ≤ i) :
    beta (reset x k) i = true := by simp [reset, Nat.not_lt.mpr h]

/-- Removing repetitions gives one edge for each word other than the
reference word. Only the old contrast and its one-step repetition occur. -/
def Preserves (F : FieldOnArchive) : Prop :=
  ∀ n k, k < n → ∀ x,
    F (n+1) (reset x (k+1)) - F (n+1) (reset x k) =
      F n (reset x (k+1)) - F n (reset x k)

def step (F : FieldOnArchive) (n : ℕ) (x : D0Continuum) : Mat := F (n+1) x - F n x

def response (F : FieldOnArchive) (n : ℕ) : Mat := step F n allA

theorem step_reset {F : FieldOnArchive} (h : Preserves F) (n k : ℕ) (x : D0Continuum)
    (hk : k ≤ n) : step F n (reset x k) = response F n := by
  induction k with
  | zero => simp [reset, response, allA]
  | succ k ih =>
    exact (sub_eq_sub_iff_sub_eq_sub.mp (h n k hk x)).trans (ih (by omega))

theorem step_reference {R : Report} (h : Preserves (paired R)) (n : ℕ) (x : D0Continuum)
    (hx : beta x n = true) : step (paired R) n x = response (paired R) n := by
  have he : Agree (n+1) (beta x) (beta (reset x n)) := by
    intro i hi
    by_cases e : i < n
    · simp [reset, e]
    · have : i = n := by omega
      rw [this, hx, reset_reference x le_rfl]
  have he' : Agree n (beta x) (beta (reset x n)) := fun i hi => he i (by omega)
  rw [← step_reset h n n x le_rfl, step, step, paired_agree R he, paired_agree R he']

theorem step_opposite (R : Report) (n : ℕ) (x : D0Continuum) :
    step (paired R) n (opposite x) = -step (paired R) n x := by
  have he (m : ℕ) : score R m (opposite (opposite x)) = score R m x := by
    apply score_agree
    intro i _
    simp [opposite]
  simp only [step, paired, he, add_sub_add_left_eq_sub, ← smul_sub, ← smul_neg, neg_sub]
  congr 1
  abel

theorem step_law {R : Report} (h : Preserves (paired R)) (n : ℕ) (x : D0Continuum) :
    step (paired R) n x = changeAt (response (paired R)) x n := by
  cases e : beta x n with
  | true =>
    simpa [changeAt, sign, e] using step_reference h n x e
  | false =>
    have ht : beta (opposite x) n = true := by simp [opposite, e]
    have he := step_reference h n (opposite x) ht
    rw [step_opposite, neg_eq_iff_eq_neg] at he
    simpa [changeAt, sign, e] using he

theorem observed_step (A : ℕ → Mat) (n : ℕ) (x : D0Continuum) :
    step (observed A) n x = changeAt A x n := by
  rw [step, observed_succ, add_sub_cancel_left, changeAt]

theorem observed_preserves (A : ℕ → Mat) : Preserves (observed A) := by
  intro n k hk x
  apply sub_eq_sub_iff_sub_eq_sub.mpr
  change step (observed A) n _ = step (observed A) n _
  rw [observed_step, observed_step, changeAt, changeAt,
    reset_reference x hk, reset_reference x hk.le]

theorem observed_response (A : ℕ → Mat) : response (observed A) = A := by
  funext n
  rw [response, observed_step]
  simp [changeAt, allA, sign]

/-- The law is a consequence of comparisons of finite outputs. -/
theorem recover {R : Report} (h : Preserves (paired R)) :
    paired R = observed (response (paired R)) := by
  funext n x
  induction n with
  | zero => simp [paired_zero, observed, deviation]
  | succ n ih =>
    have he := (step_law h n x).trans (observed_step _ n x).symm
    unfold step at he
    rw [ih] at he
    exact sub_left_inj.mp he

theorem representation_iff (R : Report) :
    Preserves (paired R) ↔ ∃! A, (∀ i, (A i : Mat).IsSymm) ∧ paired R = observed A := by
  constructor
  · intro h
    refine ⟨response (paired R), ⟨fun i => (paired_symm R _ _).sub (paired_symm R _ _),
      recover h⟩, ?_⟩
    rintro A ⟨_, hA⟩
    rw [hA, observed_response]
  · rintro ⟨A, ⟨_, hA⟩, _⟩
    rw [hA]
    exact observed_preserves A

/-- The actual measured matrices factor through the restored coframe tower.
There is no response, budget, tail bound, metric or frame among the inputs. -/
theorem measured_limit {R : Report} (h : Preserves (paired R))
    (hp : ∀ n x, Pass (paired R n x)) :
    ∃ u : Data 1 (13/40) D0Continuum,
      (∀ n, u.stage n = paired R n) ∧
      (∀ n, ReadsAt (Records.stage n) (u.stage n)) ∧
      u.UniformTails ∧ TendstoUniformly (paired R) u.endpoint atTop ∧
      (∀ x, (u.endpoint x).IsSymm ∧ (u.endpoint x).det ≤ -(27/1600) ∧ Split (u.endpoint x)) ∧
      (∃ cf : CondensedLorentzianCoframe D0Continuum,
        ∀ x, coframeMetric (cf.e x) = u.endpoint x) ∧
      ∃! G : C(History, Mat), (∀ x, G (beta x) = u.endpoint x) ∧
        ∀ s, (G s).IsSymm ∧ (G s).det < 0 := by
  obtain ⟨A, ⟨hA, he⟩, _⟩ := (representation_iff R).mp h
  rw [he] at hp ⊢
  exact comparison_limit hA hp

/-- Supply a concrete finite table by evaluating the deviation at a
chosen continuation. Prefix locality will eliminate that choice. -/
def encode (D : FieldOnArchive) : Report :=
  fun n w => vecOfSym4 (D n (embed (fun i => if h : i < n then w ⟨i,h⟩ else true)))

theorem encode_paired (D : FieldOnArchive) (hs : ∀ n x, (D n x).IsSymm)
    (hp : ∀ n x y, Agree n (beta x) (beta y) → D n x = D n y)
    (ho : ∀ n x, D n (opposite x) = -D n x) :
    paired (encode D) = fun n x => minkowski4 + D n x := by
  have he (n : ℕ) (x : D0Continuum) : score (encode D) n x = D n x := by
    rw [score, encode, sym4OfVec_vecOfSym4 _ (hs _ _)]
    apply hp
    intro i hi
    simp [hi]
  funext n x
  rw [paired, he, he, ho, sub_neg_eq_add, ← two_smul ℝ, smul_smul,
    show (1/2:ℝ) * 2 = 1 by norm_num, one_smul]

theorem encode_observed {A : ℕ → Mat} (hs : ∀ i, (A i).IsSymm) :
    paired (encode (deviation A)) = observed A := by
  refine encode_paired _ (deviation_symm hs) ?_ ?_
  · intro n x y h
    apply Finset.sum_congr rfl
    intro i hi
    rw [changeAt, changeAt, h i (Finset.mem_range.mp hi)]
  · intro n x
    have h := opposite_read A n x
    rw [observed, sub_eq_add_neg] at h
    exact add_left_cancel h

/-- A concrete nonconstant infinite experiment passes both finite tests. -/
theorem example_tests :
    let R := encode (deviation signal)
    Preserves (paired R) ∧ (∀ n x, Pass (paired R n x)) ∧
      (∀ n, exampleData.stage n = paired R n) := by
  intro R
  rw [show paired R = observed signal from encode_observed signal_symm]
  exact ⟨observed_preserves _, signal_pass, fun n => funext fun x =>
    (example_stage n x).trans (observed_dyadic sample n x).symm⟩

end D0.Condensed.IncrementMetric.Archive
