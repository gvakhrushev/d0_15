import D0.Foundation.ContinuumAsInverseLimit
import D0.Geometry.ArchiveFlatProductBondingNoGo

/-!
# D0-ARCHIVE-TWO-LIMIT-SEPARATION-001

The coordinate address limit is countable. The flattened record limit
carries every binary sequence. These statements concern addresses alone,
without field values or a prescribed measure. Separately, a connected
family cannot have a continuous faithful encoding into exact records. The same
obstruction applies to pointwise recovery through continuously chosen records.
It says nothing about discontinuous encoders or real-valued data kept alongside.
-/

namespace D0.Geometry.ArchiveTwoLimitSeparation

open D0 D0.Foundation Filter
open D0.Geometry.ArchiveFlatProductBondingNoGo

theorem record_limit_inhabited : DefinesProfiniteObject archiveProfiniteSystem :=
  archive_tower_defines_profinite_object

/-- Cardinality of the level-0 record object: 16 points. -/
theorem record_level_zero_points : Fintype.card (ArchivePoints 0) = 16 := by
  change (archiveTower 0).modes = 16
  rfl

/-- Cardinality of the level-0 role-phase product: 16 points. -/
theorem product_level_zero_points : Fintype.card (ArchiveRolePhasePoint 0) = 16 := by
  rw [archiveRolePhasePoint_card_eq_archiveModes]
  rfl

theorem archive_two_limit_separation_owner :
    DefinesProfiniteObject archiveProfiniteSystem ∧
    (flatZeroFiber.card = 6) ∧
    (productZeroFiberCard = 16) ∧
    (flatZeroFiber.card ≠ productZeroFiberCard) :=
  ⟨record_limit_inhabited,
   card_flat_zero_fiber,
   product_zero_fiber_card_eq_sixteen,
   flat_ne_product_fiber_card⟩

/-- The address at each level is a point, not a field on the points. -/
abbrev RoleThreads :=
  {s : ∀ n, ArchiveRolePhasePoint n // ∀ n, archiveRolePhaseProjection n (s (n+1)) = s n}

private theorem role_stabilizes (s : RoleThreads) (r : Role) :
    ∃ m : ℕ, ∀ᶠ n in atTop, (s.val n r).val = m := by
  by_cases h : ∀ n, (s.val n r).val = 0
  · exact ⟨0, Eventually.of_forall h⟩
  push Not at h
  obtain ⟨i, hi⟩ := h
  refine ⟨(s.val i r).val, eventually_atTop.2 ⟨i, ?_⟩⟩
  intro n hn
  induction hn with
  | refl => rfl
  | @step n _ ih =>
    have hp : (s.val (n+1) r).val % (n+2) = (s.val n r).val :=
      congrArg Fin.val (congrFun (s.property n) r)
    have hl : (s.val (n+1) r).val < n + 3 := (s.val (n+1) r).isLt
    have hlt : (s.val (n+1) r).val < n + 2 := by
      by_contra! h
      rw [show (s.val (n+1) r).val = n + 2 by omega, Nat.mod_self, ih] at hp
      exact hi hp.symm
    rwa [Nat.mod_eq_of_lt hlt, ih] at hp

/-- Positive labels have a unique lift. Four eventually constant labels
determine every earlier coordinate by the actual projections. -/
theorem role_threads_countable : Countable RoleThreads := by
  choose code hc using role_stabilizes
  have hi : Function.Injective code := by
    intro s t h
    apply Subtype.ext
    funext n r
    obtain ⟨k, hs, ht, hn⟩ := ((hc s r).and ((hc t r).and (eventually_ge_atTop n))).exists
    have e : s.val k r = t.val k r := Fin.ext (by rw [hs, ht, h])
    induction hn using Nat.decreasingInduction with
    | self => exact e
    | of_succ j _ ih =>
      rw [← s.property j, ← t.property j]
      exact congrArg (archiveRGPhaseProjection j) ih
  exact hi.countable

/-! Use the sparse levels of A4D_NATIVE_ARCHIVE_RECORD_BRIDGE, §2.
Keep all intermediate reductions. One reduction by the final modulus
would in general be a different map. -/
namespace BinaryArchive

open scoped Classical
noncomputable section

private def start : ℕ → ℕ
  | 0 => 2
  | k+1 => (start k + 2)^2 + 2

private def cut (k : ℕ) := (start k + 2)^2 + 1

private theorem gap (k : ℕ) : start k < cut k := by
  unfold cut
  nlinarith

private theorem start_mono : StrictMono start := strictMono_nat_of_lt_succ fun k =>
  (gap k).trans (show cut k < start (k+1) from Nat.lt_succ_self _)

private theorem cut_mono : StrictMono cut := by
  intro i j h
  exact lt_of_lt_of_le (Nat.lt_succ_self (cut i)) (le_trans
    (show start (i+1) ≤ start j from start_mono.monotone h) (gap j).le)

private abbrev M (n : ℕ) := (archiveTower n).modes

private theorem room (k : ℕ) : M (start k) + M (cut k) ≤ M (cut k + 1) := by
  let l := start k + 2
  change l^4 + (l^2 + 3)^4 ≤ (l^2 + 4)^4
  calc
    _ ≤ l^4 + (l^2 + 3)^4 + (4*l^6 + 41*l^4 + 148*l^2 + 175) := Nat.le_add_right _ _
    _ = _ := by ring

/-- At a selected transition a set bit picks the second lift. -/
private def index (s : Set ℕ) : ℕ → ℕ
  | 0 => 0
  | n+1 => index s n + if ∃ k ∈ s, cut k = n then M n else 0

private theorem quiet (s : Set ℕ) (k : ℕ) :
    index s (cut k) = index s (start k) := by
  suffices ∀ n, start k ≤ n → n ≤ cut k → index s n = index s (start k) from
    this _ (gap k).le le_rfl
  intro n hn
  induction hn with
  | refl => exact fun _ => rfl
  | @step n hn ih =>
    intro h
    have empty : ¬∃ j ∈ s, cut j = n := by
      rintro ⟨j, _, rfl⟩
      rcases lt_or_ge j k with hj | hj
      · exact (Nat.lt_irrefl _ : ¬cut j < cut j)
          (lt_of_lt_of_le (Nat.lt_succ_self (cut j)) ((start_mono.monotone hj).trans hn))
      · exact (Nat.not_lt_of_ge (cut_mono.monotone hj)) h
    rw [index, if_neg empty, add_zero]
    exact ih (Nat.le_of_succ_le h)

private theorem fits (s : Set ℕ) (n : ℕ) : index s n < M n := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    cases n with
    | zero => change 0 < 16; decide
    | succ n =>
      rw [index]
      split
      · next h =>
        obtain ⟨k, _, rfl⟩ := h
        rw [quiet]
        exact lt_of_lt_of_le (Nat.add_lt_add_right
          (ih (start k) (Nat.lt_succ_of_lt (gap k))) _) (room k)
      · rw [add_zero]
        exact (ih n (Nat.lt_succ_self n)).trans (spectral_modes_strictly_increase n)

def write (s : Set ℕ) : ArchiveThreads :=
  ⟨fun n => ⟨index s n, fits s n⟩, by
    intro n
    apply Fin.ext
    change index s (n+1) % M n = index s n
    rw [index]
    split <;> simp [Nat.mod_eq_of_lt (fits s n)]⟩

def read (x : ArchiveThreads) : Set ℕ :=
  {k | M (cut k) ≤ (x.val (cut k + 1)).val}

theorem read_write : Function.LeftInverse read write := by
  intro s
  ext k
  change M (cut k) ≤ index s (cut k + 1) ↔ k ∈ s
  rw [index]
  simp only [cut_mono.injective.eq_iff, exists_eq_right]
  split
  · next h => exact iff_of_true (Nat.le_add_left _ _) h
  · next h => exact iff_of_false (by rw [add_zero]; exact Nat.not_le_of_lt (fits s _)) h

end
end BinaryArchive

theorem record_limit_uncountable : Uncountable D0Continuum := by
  haveI : Uncountable (Set ℕ) := by
    constructor
    intro h
    obtain ⟨f, hf⟩ := exists_injective_nat (Set ℕ)
    exact Function.cantor_injective f hf
  exact (archiveHomeomorph.symm.injective.comp BinaryArchive.read_write.injective).uncountable

/-- This excludes even a set-theoretic identification of the two thread spaces. -/
theorem no_address_surjection (q : RoleThreads → D0Continuum) : ¬ Function.Surjective q := by
  haveI := role_threads_countable
  haveI := record_limit_uncountable
  exact fun h => not_countable h.countable

theorem no_record_injection (q : D0Continuum → RoleThreads) : ¬ Function.Injective q := by
  haveI := role_threads_countable
  haveI := record_limit_uncountable
  exact fun h => not_countable h.countable

variable {X Y : Type*} [TopologicalSpace X] [PreconnectedSpace X]

theorem continuous_record_constant {encode : X → D0Continuum}
    (hc : Continuous encode) (x y : X) : encode x = encode y :=
  (isPreconnected_range hc).subsingleton (Set.mem_range_self x) (Set.mem_range_self y)

/-- In particular no connected space is homeomorphic to this record limit. -/
theorem no_connected_record_homeomorph (e : X ≃ₜ D0Continuum) : False := by
  haveI := archive_nontrivial
  obtain ⟨u, v, huv⟩ := exists_pair_ne D0Continuum
  exact huv (by simpa using continuous_record_constant e.continuous (e.symm u) (e.symm v))

/-- Each encoder must be continuous in the parameter. Neither continuity of
the decoder nor uniformity of convergence is assumed. -/
theorem continuous_record_recovery_constant
    [TopologicalSpace Y] [T2Space Y] {R : ℕ → Type*}
    [∀ n, TopologicalSpace (R n)] [∀ n, TotallyDisconnectedSpace (R n)]
    (encode : ∀ n, X → R n) (decode : ∀ n, R n → Y)
    (hc : ∀ n, Continuous (encode n)) {observable : X → Y}
    (hrecover : ∀ x, Tendsto (fun n => decode n (encode n x)) atTop (nhds (observable x)))
    (x y : X) : observable x = observable y := by
  have he (n : ℕ) : encode n x = encode n y :=
    (isPreconnected_range (hc n)).subsingleton (Set.mem_range_self x) (Set.mem_range_self y)
  apply tendsto_nhds_unique (hrecover x)
  simp_rw [he]
  exact hrecover y

/-- Uniform approximation from just the record, allowing discontinuous
encoders. Use the common physical response metric at each level. The proof
chooses one input per occupied fibre, without implementing a physical decoder. -/
theorem uniform_record_recovery_iff
    {E R V : ℕ → Type*} [∀ n, Nonempty (E n)] [∀ n, PseudoMetricSpace (V n)]
    (record : ∀ n, E n → R n) (response : ∀ n, E n → V n) :
    (∃ read : ∀ n, R n → V n, ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop,
      ∀ x, dist (response n x) (read n (record n x)) < ε) ↔
    ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop,
      ∀ x y, record n x = record n y → dist (response n x) (response n y) < ε := by
  constructor
  · rintro ⟨read, hr⟩ ε he
    filter_upwards [hr (ε / 2) (half_pos he)] with n h
    intro x y hxy
    have hx := h x
    rw [hxy] at hx
    exact (dist_triangle_right _ _ _).trans_lt (by
      simpa only [add_halves] using add_lt_add hx (h y))
  · intro h
    refine ⟨fun n r => response n (Function.invFun (record n) r), ?_⟩
    intro ε he
    filter_upwards [h ε he] with n hn
    intro x
    exact hn x _ (Function.invFun_eq ⟨x, rfl⟩).symm

end D0.Geometry.ArchiveTwoLimitSeparation
