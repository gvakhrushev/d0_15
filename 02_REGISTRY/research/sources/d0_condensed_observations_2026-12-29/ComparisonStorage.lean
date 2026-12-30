import ComparisonOrigin

/-!
A short comparison leaves one record in the same carrier. Its decoder
recovers all old answers and distinguishes one spare outcome. No injection
of raw codes or end marker in the initial records is assumed.
-/

noncomputable section
namespace D0.ComparisonStorage

open D0.Foundation D0.Condensed D0.Condensed.Records
open D0.Foundation.EmpiricalTheoryFactorization
open D0.Foundation.VerifiabilityNecessity D0.Foundation.VerificationCore
open Filter Topology Function

variable {X Z : Type*}

/-- One continuation for each old state and one extra distinguishable
    result suffice. The choice of representative need not descend. -/
theorem infinite_records (P : X → Z) (J : X → X)
    (keeps : ∀ x y, P (J x) = P (J y) → P x = P y)
    (z : X) (extra : ∀ x, P z ≠ P (J x)) : (Set.range P).Infinite := by
  let f := fun n : ℕ => P (J^[n] z)
  have inj : Injective f := by
    intro i j
    induction i generalizing j with
    | zero =>
      cases j with
      | zero => exact fun _ => rfl
      | succ j =>
        intro h
        change P z = P (J^[j+1] z) at h
        rw [iterate_succ_apply'] at h
        exact False.elim (extra _ h)
    | succ i ih =>
      cases j with
      | zero =>
        intro h
        change P (J^[i+1] z) = P z at h
        rw [iterate_succ_apply'] at h
        exact False.elim (extra _ h.symm)
      | succ j =>
        intro h
        change P (J^[i+1] z) = P (J^[j+1] z) at h
        rw [iterate_succ_apply', iterate_succ_apply'] at h
        exact congrArg Nat.succ (ih (keeps _ _ h))
  apply (Set.infinite_range_of_injective inj).mono
  rintro _ ⟨i, rfl⟩
  exact ⟨J^[i] z, rfl⟩

/-- The two outcomes are the actual refuting bits for a *finite*
    question. Here both outcomes are supplied. Only one extra is needed above. -/
theorem short_deposit (P : X → Z) (append : X → Bool → X)
    (previous : X → Z) (answer : X → Bool) (x : X)
    (undo : ∀ y b, previous (append y b) = P y)
    (read : ∀ y b, answer (append y b) = b)
    (old : ∀ y z, P y = P z → previous y = previous z)
    (fresh : ∀ y z, P y = P z → answer y = answer z) :
    (Set.range P).Infinite := by
  refine infinite_records P (fun y => append y false) ?_ (append x true) ?_
  · intro y z e
    simpa only [undo] using old _ _ e
  · intro y e
    have h := fresh _ _ e
    rw [read, read] at h
    contradiction

/-- On a self-comparison at x, no one finite coordinate of the first
    party suffices, even if the second party is entirely fixed. -/
def Pending (P : D0Continuum → Z) (x : D0Continuum) : Prop :=
  ∀ n, ∃ y, archiveStageProj n y = archiveStageProj n x ∧ P y ≠ P x

theorem pending_iff (P : D0Continuum → Z) :
    (∃ x, Pending P x) ↔ ¬ CommonStage P := by
  constructor
  · rintro ⟨x, h⟩ ⟨n, g, hg⟩
    obtain ⟨y, e, ne⟩ := h n
    exact ne (by rw [← hg y, e, hg x])
  · contrapose!
    intro no
    apply archive_stage_of_local
    apply (IsLocallyConstant.iff_eventually_eq _).mpr
    intro x
    have h := no x
    unfold Pending at h
    push Not at h
    obtain ⟨n, hn⟩ := h
    have space := (isOpen_discrete ({archiveStageProj n x} : Set (ArchivePoints n))).preimage
      (archiveStageProj n).continuous
    filter_upwards [space.mem_nhds (show x ∈ _ from rfl)] with y hy
    exact hn y hy

theorem short_forces_pending (P : D0Continuum → Z) (J : D0Continuum → D0Continuum)
    (keeps : ∀ x y, P (J x) = P (J y) → P x = P y)
    (z : D0Continuum) (extra : ∀ x, P z ≠ P (J x)) :
    ∃ x, Pending P x := by
  rw [pending_iff]
  exact fun h => infinite_records P J keeps z extra h.local_read.range_finite

theorem exact_criterion (F : FutureExecution) [TopologicalSpace F.Outcome]
    [DiscreteTopology F.Outcome] (prep : D0Continuum → F.State)
    (reads : ∀ w t, Continuous fun x => F.profile (prep x) w t) :
    (∃ x, Pending (answers F prep) x) ↔ (Set.range (answers F prep)).Infinite := by
  rw [pending_iff]
  exact not_congr (future_criteria F prep reads).1

#print axioms short_forces_pending
#print axioms exact_criterion

/-- Query the *same* deposited bit with an arbitrary reference bit. -/
def reply (b x : Bool) : Bool := decide (b ≠ x)

theorem separates (b x y : Bool) : reply b x = reply b y ↔ x = y := by
  cases b <;> cases x <;> cases y <;> decide

/-- The current query is a finite comparison. Advancing keeps the new
    archive state available. No budget counter is used by this service. -/
def scan (U : D0Continuum → D0Continuum) : FutureExecution where
  State := D0Continuum
  Action := Unit
  Test := Bool
  Outcome := Bool
  step _ := U
  observe x b := reply b (beta x 0)

theorem observed (U : D0Continuum → D0Continuum) (x : D0Continuum) (w : List Unit) (b : Bool) :
    (scan U).profile x w b = reply b (actual U x w.length) := by
  induction w generalizing x with
  | nil => rfl
  | cons a w ih =>
    change (scan U).profile (U x) w b = reply b (actual U x (w.length+1))
    rw [ih, ← drop_actual]
    rfl

theorem all_answers (U : D0Continuum → D0Continuum) (x y : D0Continuum) :
    (scan U).profile x = (scan U).profile y ↔ actual U x = actual U y := by
  constructor
  · intro h
    funext n
    have g : reply false (actual U x (List.replicate n ()).length) =
        reply false (actual U y (List.replicate n ()).length) :=
      (observed U x _ _).symm.trans
        ((congrFun (congrFun h (List.replicate n ())) false).trans (observed U y _ _))
    rw [List.length_replicate] at g
    exact (separates false _ _).mp g
  · intro h
    funext w a
    rw [observed, observed, h]

theorem old_test {U : D0Continuum → D0Continuum} (ok : ∀ h, SameAnswers U h)
    (E : TheoryVerification (scan U).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue)
    (x y : D0Continuum) (commands : ℕ → Bool) :
    E.protocol.compare l c (representedRecord E x) (representedRecord E y) = true ↔
    ∃ n, reply (commands n) (beta x n) ≠ reply (commands n) (beta y n) := by
  have realized (z : D0Continuum) : actual U z = beta z := by
    funext n
    exact agree_of_cut (n+1) (2*(n+1)) le_rfl
      ((sameAnswers_iff_cut U _).mp (ok _) z) n (Nat.lt_succ_self _)
  rw [representedComparison_iff, ne_eq, all_answers, realized, realized]
  simp only [ne_eq, separates, funext_iff, not_forall]

theorem every_self (x : D0Continuum) : Pending beta x := by
  intro n
  obtain ⟨y, e, tail⟩ := ArchiveReadiness.full_tail x n (fun j => !(beta x j))
  refine ⟨y, e, fun h => ?_⟩
  have neq := tail n (stage_strict.id_le n)
  rw [h] at neq
  cases g : beta x n <;> rw [g] at neq <;> contradiction

def save (x : D0Continuum) (a : Bool) := embed (put a (beta x))

theorem save_read (x : D0Continuum) (a : Bool) : beta (save x a) 0 = a := by
  rw [save, beta_embed, put_zero]

theorem save_old {U : D0Continuum → D0Continuum} (ok : ∀ h, SameAnswers U h)
    (x : D0Continuum) (a : Bool) : beta (U (save x a)) = beta x := by
  rw [(all_budgets_iff U).mp ok, save, beta_embed, drop_put]

#print axioms old_test
#print axioms every_self
#print axioms save_old

/-- The witness can equally be recovered from its response and the
    original bit. The cost of a fixed yes/no code need not be the same. -/
theorem recover_command (b x : Bool) : reply (reply b x) x = b := by
  cases b <;> cases x <;> decide

theorem exact_time (b : ℕ → Bool) (x y : History) (N : ℕ) :
    (∀ n < N, reply (b n) (x n) = reply (b n) (y n)) ↔ Agree N x y := by
  simp only [separates, Agree]

/-- If the remaining work is measured against the same *single* order
    of height H, its shift is independent of the orientation. -/
theorem earned (H done d : ℕ) (live : done+d < H) :
    (H+1-done) - (H+1-(done+d)) = d := by omega

theorem asymmetric_charge (q : ℝ) : ¬ (q = r ∧ 1-q = r) := by
  rintro ⟨e, h⟩
  have f : r = 1/2 := by linarith
  have g := r_law
  rw [f] at g
  norm_num at g

#print axioms short_deposit
#print axioms exact_time
#print axioms asymmetric_charge

/-- Freeze the original x. The variable y is the copy presented for deposit,
    and may differ from x in just one old answer. A whole finite transcript,
    including stages of the updated canonical record, can be held fixed.
    The new result a is genuine in every one of these experiments. -/
theorem one_old_error {U : D0Continuum → D0Continuum} (ok : ∀ h, SameAnswers U h)
    {V : Type*} [TopologicalSpace V] [DiscreteTopology V]
    (seen : D0Continuum → V) (finite : Continuous seen)
    (x : D0Continuum) (a : Bool) :
    ∃ N, ∀ k ≥ N, ∃ y : D0Continuum,
      seen y = seen x ∧ beta (save y a) 0 = a ∧
      ∀ j, (beta (U (save y a)) j ≠ beta x j ↔ j = k) := by
  obtain ⟨n, read⟩ := archive_stage finite
  refine ⟨n, ?_⟩
  intro k hk
  let t : History := fun j => if j = k then !(beta x j) else beta x j
  have common : Agree k t (beta x) := fun j hj => if_neg (Nat.ne_of_lt hj)
  obtain ⟨y, eq, tape⟩ := (ArchiveReadiness.same_stage_iff x k t).mpr common
  obtain ⟨g, hg⟩ := read.mono (hk.trans (stage_strict.id_le k))
  refine ⟨y, (hg y).symm.trans ((congrArg g eq).trans (hg x)), save_read y a, ?_⟩
  intro j
  rw [save_old ok, tape]
  by_cases h : j = k
  · simp only [t, h, iff_true]
    cases beta x k <;> decide
  · simp only [t, if_neg h, ne_eq, not_true_eq_false, h]

/-- No terminal positive flag certified solely by those observations. -/
theorem no_finite_acceptance {U : D0Continuum → D0Continuum} (ok : ∀ h, SameAnswers U h)
    (x : D0Continuum) (a : Bool) (accept : D0Continuum → Bool)
    (finite : Continuous accept)
    (sound : ∀ (y : D0Continuum) (k : ℕ), beta (save y a) 0 = a →
      (∀ j, (beta (U (save y a)) j ≠ beta x j ↔ j = k)) → accept y = false) :
    accept x = false := by
  obtain ⟨N, keep⟩ := one_old_error ok accept finite x a
  obtain ⟨y, e, valid, wrong⟩ := keep N le_rfl
  exact e.symm.trans (sound y N valid wrong)

#print axioms one_old_error
#print axioms no_finite_acceptance

/-- An isolated wrong answer does not amount to a change of name at an
    endpoint. It necessarily changes the real coordinate as well. -/
theorem one_bit_ne (s t : History) (k : ℕ)
    (fault : ∀ j, (s j ≠ t j ↔ j = k)) : z s ≠ z t := by
  induction k generalizing s t with
  | zero =>
    have tails : drop s = drop t := by
      funext i
      exact by_contra (fun ne => Nat.succ_ne_zero i ((fault (i+1)).mp ne))
    have at0 := (fault 0).mpr rfl
    have strict : z (put true (drop t)) < z (put false (drop t)) := by
      rw [z_A, z_B]
      have gain : 0 < r-r^2 := by linarith [mul_lt_mul_of_pos_left r_lt r_pos]
      linarith [mul_le_of_le_one_right gain.le (z_le_one (drop t)), sq_pos_of_pos r_pos]
    have re : z (put (s 0) (drop t)) ≠ z (put (t 0) (drop t)) := by
      cases hs : s 0 <;> cases ht : t 0
      · exact False.elim (at0 (hs.trans ht.symm))
      · exact strict.ne'
      · exact strict.ne
      · exact False.elim (at0 (hs.trans ht.symm))
    rw [put_drop t, ← tails, put_drop s] at re
    exact re
  | succ k ih =>
    have same : s 0 = t 0 := by_contra fun h => (Nat.succ_ne_zero k) ((fault 0).mp h).symm
    have sub := ih (drop s) (drop t) (fun i => (fault (i+1)).trans ⟨Nat.succ.inj, congrArg Nat.succ⟩)
    have both : ∀ a, z (put a (drop s)) ≠ z (put a (drop t)) := by
      intro a
      cases a
      · rw [z_B, z_B]
        exact fun h => sub (mul_left_cancel₀ (pow_ne_zero 2 r_pos.ne') (add_left_cancel h))
      · rw [z_A, z_A]
        exact fun h => sub (mul_left_cancel₀ r_pos.ne' h)
    have e := both (s 0)
    rw [put_drop s, same, put_drop t] at e
    exact e

#print axioms one_bit_ne

end D0.ComparisonStorage
end
