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

/-! A delayed comparison at the *actual* aperture. Long resumes need only
one private replacement at the last paid position. No controller bound,
posterior or early knowledge of a comparison word is used. -/

private theorem allA_cut (n : ℕ) : cut n allA = List.replicate n true := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [cut_succ, show drop allA = allA by rfl, show allA 0 = true by rfl,
      show n+1-cost true = n by simp [cost], ih, List.replicate_succ]

private theorem allA_price (n : ℕ) :
    D0.CondensedAnchor.weightExp (List.replicate n true) = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [List.replicate_succ, weight_cons, ih, show cost true = 1 by rfl]
    omega

/-- The original archive coordinate (not only a model cut) can stay
unchanged. Even just the test against all A must separate at n+1. -/
theorem last_sign (n : ℕ) :
    ∃ y : D0Continuum,
      archiveStageProj (stage n) y = archiveStageProj (stage n) (embed allA) ∧
      cut n (beta y) = cut n (beta (embed allA)) ∧
      cut (n+1) (beta y) ≠ cut (n+1) (beta (embed allA)) := by
  let t : History := fun j => if j = n then false else true
  have he : Agree n t allA := fun j hj => if_neg (Nat.ne_of_lt hj)
  obtain ⟨y, eq, old⟩ := (ArchiveReadiness.same_stage_iff (embed allA) n t).mpr
    (by rw [beta_embed]; exact he)
  have same := cut_of_agree n he
  refine ⟨y, eq, ?_, ?_⟩
  · rw [old, beta_embed, same]
  · rw [old, beta_embed, cut_refine, cut_refine, same, allA_cut, allA_price]
    simp [t, allA]

variable {U : D0Continuum → D0Continuum}
  (ok : ∀ h, SameAnswers U h)
  (E : TheoryVerification (archiveSource U).futureEmpiricalTheory)
  (l : E.protocol.Line) (c : E.protocol.Catalogue)

include ok in
theorem head_floor (n L : ℕ) {R : Type*}
    (possible : D0Continuum → R → Prop) (judge : R → Bool)
    (locality : ∀ x y, cut n (beta x) = cut n (beta y) →
      ∃ r, possible x r ∧ possible y r)
    (late : ∀ x r, possible x r → judge r =
      E.protocol.compare l c (representedRecord E (L,x))
        (representedRecord E (L,embed allA))) :
    L ≤ n := by
  by_contra! small
  obtain ⟨y, _, pre, diff⟩ := last_sign n
  obtain ⟨r, hy, hx⟩ := locality _ _ pre
  have neq : (archiveSource U).profile (L,y) ≠ (archiveSource U).profile (L,embed allA) := by
    intro eq
    have same := (representedRecord_eq_iff E _ _).mpr eq
    exact diff (coarsen small ((archive_verified ((all_budgets_iff U).mp ok) E L _ _).mp same))
  have contradiction := (representedComparison_iff E l c _ _).mpr neq
  rw [← late y r hy, late _ _ hx] at contradiction
  exact ((representedComparison_iff E l c _ _).mp contradiction) rfl

include ok in
/-- The paid observation of a single comparison after closing the source
determines all n signs, even if the last B is still missing its final zero.
This constructs a mathematical decoder only on realizable inputs. -/
theorem recover_exposed (n : ℕ) {R : Type*}
    (possible : D0Continuum → R → Prop) (judge : R → D0Continuum → Bool)
    (late : ∀ x r, possible x r → ∀ z, judge r z =
      E.protocol.compare l c (representedRecord E (n,x)) (representedRecord E (n,z))) :
    ∃ read : R → History, ∀ x r, possible x r → Agree n (read r) (tape (beta x)) := by
  classical
  let read (r : R) := if h : ∃ x, possible x r then tape (beta h.choose) else allA
  refine ⟨read, fun x r hr => ?_⟩
  have h : ∃ y, possible y r := ⟨x, hr⟩
  dsimp only [read]
  rw [dif_pos h]
  apply (cut_eq_iff_tape n _ _).mp
  apply (archive_verified ((all_budgets_iff U).mp ok) E n _ _).mp
  apply (representedRecord_eq_iff E _ _).mpr
  by_contra neq
  have bad := (representedComparison_iff E l c _ _).mpr neq
  rw [← late _ _ h.choose_spec, late x r hr] at bad
  exact ((representedComparison_iff E l c _ _).mp bad) rfl

include ok in
/-- The head may respond to the old data. A single realized state suffices
if every extension of its exposed prefix can reach the same state. At
most the forced zero of the current B can still be unpaid. -/
theorem local_floor (x : D0Continuum) (n L : ℕ) {R : Type*}
    (possible : D0Continuum → R → Prop) (judge : R → D0Continuum → Bool)
    (late : ∀ y r, possible y r → ∀ z, judge r z =
      E.protocol.compare l c (representedRecord E (L,y)) (representedRecord E (L,z)))
    (r : R) (locality : ∀ y, cut n (beta y) = cut n (beta x) → possible y r) :
    L ≤ D0.CondensedAnchor.weightExp (cut n (beta x)) ∧ L ≤ n + 1 := by
  obtain ⟨read, works⟩ := recover_exposed ok E l c L possible judge late
  let u := cut n (beta x)
  let next (a : Bool) := embed (prepend u (put a allA))
  have admitted (a : Bool) : possible (next a) r := by
    apply locality
    rw [show beta (next a) = prepend u (put a allA) from beta_embed _]
    exact cut_prepend n (beta x) _
  have same : cut L (beta (next true)) = cut L (beta (next false)) :=
    (cut_eq_iff_tape L _ _).mpr fun j hj =>
      (works _ _ (admitted true) j hj).symm.trans (works _ _ (admitted false) j hj)
  suffices le : L ≤ D0.CondensedAnchor.weightExp u from
    ⟨le, le.trans (cut_weight _ _).2⟩
  by_contra! short
  have clash := coarsen (Nat.succ_le_of_lt short) same
  dsimp only [next] at clash
  rw [beta_embed, beta_embed, Nat.succ_eq_add_one,
      ContinuationArchive.join, ContinuationArchive.join] at clash
  have bad := List.append_cancel_left clash
  rw [cut_put, cut_put, List.cons.injEq] at bad
  exact Bool.false_ne_true bad.1.symm

/-- One ordinary, causally appended impulse suffices. If a missing zero
was the only reason the first cut was known, the extension cannot expose
the next requested distinction. -/
theorem one_more (s : History) (n t L : ℕ) (moves : n ≤ t) (speed : t ≤ n+1)
    (old : L ≤ D0.CondensedAnchor.weightExp (cut n s))
    (next : L+1 ≤ D0.CondensedAnchor.weightExp (cut t s)) :
    L ≤ n := by
  by_contra! late
  have crossed : D0.CondensedAnchor.weightExp (cut n s) ≠ n := by omega
  have same : cut t s = cut n s := by
    rcases (show t = n ∨ t = n+1 by omega) with e|e
    · rw [e]
    · rw [e, cut_refine, if_neg crossed]
  rw [same] at next
  have bound := (cut_weight n s).2
  omega

#print axioms local_floor
#print axioms one_more

#print axioms last_sign
#print axioms head_floor
#print axioms recover_exposed

include ok in
/-- Comparing two *different* budgets. The old programs alone may agree
before and after the last compulsory zero. -/
theorem cross_cut (x y : D0Continuum) (h k : ℕ) :
    representedRecord E (h,x) = representedRecord E (k,y) ↔
      cut h (beta x) = cut k (beta y) := by
  rw [representedRecord_eq_iff]
  have law := (all_budgets_iff U).mp ok
  constructor
  · intro eq
    apply play_injective
    funext w
    rw [← source_play, ← source_play, ← archive_source_profile U law,
      ← archive_source_profile U law, eq]
  · intro eq
    funext w t
    cases t
    rw [archive_source_profile U law, archive_source_profile U law,
      source_play, source_play, eq]

def owes (s : History) (h : ℕ) : Bool :=
  decide (h < D0.CondensedAnchor.weightExp (cut h s))

include ok in
theorem paid_record (x y : D0Continuum) (h k : ℕ) :
    (representedRecord E (h,x) = representedRecord E (k,y) ∧
      owes (beta x) h = owes (beta y) k) ↔
    h = k ∧ cut h (beta x) = cut k (beta y) := by
  rw [cross_cut ok E]
  constructor
  · rintro ⟨eq, debt⟩
    refine ⟨?_, eq⟩
    have a := cut_weight h (beta x)
    have b := cut_weight k (beta y)
    rw [eq] at a
    unfold owes at debt
    rw [eq] at debt
    by_cases v : k < D0.CondensedAnchor.weightExp (cut k (beta y))
    · simp [v] at debt
      omega
    · simp [v] at debt
      omega
  · rintro ⟨rfl, eq⟩
    exact ⟨eq, by unfold owes; rw [eq]⟩

include ok in
theorem one_bit_needed :
    representedRecord E (1,embed allB) = representedRecord E (2,embed allB) ∧
    owes (beta (embed allB)) 1 ≠ owes (beta (embed allB)) 2 := by
  rw [cross_cut ok E, beta_embed]
  have first : cut 1 allB = [false] := by
    rw [cut_succ, show 0+1-cost (allB 0) = 0 by decide, cut_zero]
    rfl
  have second : cut 2 allB = [false] := by
    rw [cut_succ, show 1+1-cost (allB 0) = 0 by decide, cut_zero]
    rfl
  unfold owes
  rw [first, second]
  constructor <;> decide

#print axioms cross_cut
#print axioms paid_record
#print axioms one_bit_needed

include ok in
/-- For one fixed old address, any number of possible physical outcomes
is allowed at each duration. The bill descends to the same paid data
exactly when all pulses have advanced the old head. -/
theorem charge_iff (x : D0Continuum) (a L R base : ℕ)
    (run : ℕ → ℕ → Prop) (available : ∀ j ≤ R, ∃ n, run j n)
    (bounds : ∀ j ≤ R, ∀ n, run j n → L ≤ n ∧ n ≤ L+j) :
    (∀ i ≤ R, ∀ j ≤ R, ∀ n k, run i n → run j k →
      representedRecord E (a+n,x) = representedRecord E (a+k,x) →
      owes (beta x) (a+n) = owes (beta x) (a+k) → base+2*L+i = base+2*L+j) ↔
    ∀ j ≤ R, ∀ n, run j n → n = L+j := by
  constructor
  · intro same j
    induction j using Nat.strong_induction_on with
    | h j ih =>
      intro hj n hn
      have lim := bounds j hj n hn
      by_contra wrong
      let i := n-L
      have hi : i < j := by dsimp [i]; omega
      obtain ⟨k, hk⟩ := available i (by omega)
      have eq := ih i hi (by omega) k hk
      have e : k = n := by dsimp [i] at eq; omega
      rw [e] at hk
      have := same i (by omega) j hj n n hk hn rfl rfl
      omega
  · intro all i hi j hj n k hn hk recEq phaseEq
    have pos := ((paid_record ok E x x (a+n) (a+k)).mp ⟨recEq,phaseEq⟩).1
    have := all i hi n hn
    have := all j hj k hk
    omega

#print axioms charge_iff

end D0.ComparisonStorage
end
