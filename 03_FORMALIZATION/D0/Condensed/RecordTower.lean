import D0.Condensed.RecordIntervals

/-!
# Exact image spaces and their limit

The maps of adjacent budgets preserve the real coordinate, and forget part
of the discrete evidence. The homeomorphism recovers the raw tape, not all
the fields of an archive thread.
-/

namespace D0.Condensed.Records

open Function Filter Topology
open scoped Topology

noncomputable section

def data (h : ℕ) (s : History) := (z s, label h s)

abbrev Y (h : ℕ) := ↥(Set.range (data h))

def record (h : ℕ) (s : History) : Y h := ⟨data h s, s, rfl⟩

theorem record_surj (h : ℕ) : Surjective (record h) := by
  rintro ⟨_, s, rfl⟩
  exact ⟨s, rfl⟩

theorem record_cont (h : ℕ) : Continuous (record h) :=
  (continuous_z.prodMk (label_local h).continuous).subtype_mk _

theorem record_eq_iff (h : ℕ) (s t : History) :
    record h s = record h t ↔ z s = z t ∧ cut h s = cut h t := by
  constructor
  · intro e
    have he : data h s = data h t := congrArg Subtype.val e
    exact ⟨congrArg Prod.fst he, exact_cut (congrArg Prod.fst he) (congrArg Prod.snd he)⟩
  · rintro ⟨he, hc⟩
    exact Subtype.ext (Prod.ext he (label_eq h hc))

theorem read_exists (h : ℕ) : ∃! f : Y h → List Bool, ∀ s, f (record h s) = cut h s :=
  two_verifier_equalizer_descent (record h) (record_surj h) (cut h)
    fun s t he => ((record_eq_iff h s t).mp he).2

def read (h : ℕ) : Y h → List Bool := (read_exists h).exists.choose

@[simp] theorem read_record (h : ℕ) (s : History) : read h (record h s) = cut h s :=
  (read_exists h).exists.choose_spec s

/-- Local constancy states continuity into the discrete word space without
installing a global topology instance on List. -/
theorem read_local (h : ℕ) : IsLocallyConstant (read h) := by
  have hq := (record_cont h).isClosedMap.isQuotientMap (record_cont h) (record_surj h)
  intro u
  apply hq.isCoinducing.isOpen_preimage.mp
  rw [← Set.preimage_comp, show read h ∘ record h = cut h from funext (read_record h)]
  exact cut_local h u

theorem read_continuous [TopologicalSpace (List Bool)] (h : ℕ) : Continuous (read h) :=
  (read_local h).continuous

theorem bond_exists (h : ℕ) :
    ∃! f : C(Y (h+1), Y h), ∀ s, f (record (h+1) s) = record h s := by
  apply (continuous_readout_iff _ (record_cont (h+1)) (record_surj _) _ (record_cont h)).mp
  intro s t he
  obtain ⟨hz, hc⟩ := (record_eq_iff _ _ _).mp he
  exact (record_eq_iff _ _ _).mpr ⟨hz, coarsen (Nat.le_succ h) hc⟩

def bond (h : ℕ) : C(Y (h+1), Y h) := (bond_exists h).exists.choose

@[simp] theorem bond_record (h : ℕ) (s : History) :
    bond h (record (h+1) s) = record h s := (bond_exists h).exists.choose_spec s

theorem bond_coordinate (h : ℕ) (y : Y (h+1)) : (bond h y).val.1 = y.val.1 := by
  obtain ⟨s, rfl⟩ := record_surj _ y
  rw [bond_record]
  rfl

theorem bond_onto (h : ℕ) : Surjective (bond h) := by
  intro y
  obtain ⟨s, rfl⟩ := record_surj h y
  exact ⟨_, bond_record h s⟩

abbrev Threads := {y : ∀ h : ℕ, Y h // ∀ h, bond h (y (h+1)) = y h}

def thread (s : History) : Threads := ⟨fun h => record h s, fun h => bond_record h s⟩

theorem continuous_thread : Continuous thread :=
  (continuous_pi (A := Y) record_cont).subtype_mk _

theorem thread_injective : Injective thread := by
  intro s t e
  apply tape_injective
  funext j
  have he : record (j+1) s = record (j+1) t :=
    congrArg (fun y : Threads => y.val (j+1)) e
  exact (cut_eq_iff_tape _ _ _).mp ((record_eq_iff _ _ _).mp he).2 j (by omega)

/-- Compactness realizes the entire thread at once, not merely each coordinate
on a possibly different input. -/
theorem thread_surjective : Surjective thread := by
  intro y
  let S (h : ℕ) : Set History := {s | record h s = y.val h}
  have hc (h : ℕ) : IsClosed (S h) := isClosed_eq (record_cont h) continuous_const
  have hs (h : ℕ) : (S h).Nonempty := record_surj h (y.val h)
  have hd (h : ℕ) : S (h+1) ⊆ S h := by
    intro s he
    change record (h+1) s = y.val (h+1) at he
    change record h s = y.val h
    rw [← bond_record h s, he, y.property h]
  obtain ⟨s, he⟩ := IsCompact.nonempty_iInter_of_sequence_nonempty_isCompact_isClosed
    S hd hs (hc 0).isCompact hc
  exact ⟨s, Subtype.ext (funext (Set.mem_iInter.mp he))⟩

def limitHomeo : History ≃ₜ Threads :=
  Continuous.homeoOfEquivCompactToT2
    (f := Equiv.ofBijective thread ⟨thread_injective, thread_surjective⟩) continuous_thread

@[simp] theorem limit_projection (s : History) (h : ℕ) :
    (limitHomeo s).val h = record h s := rfl

def threadMap : C(History, Threads) := ⟨limitHomeo, limitHomeo.continuous⟩

/-- Pullback of a family commutes with the limit and every finite reading.
This applies in particular to all LightProfinite probes. -/
theorem probe_naturality {T T' : Type*} [TopologicalSpace T] [TopologicalSpace T']
    (u : C(T', T)) (p : C(T, History)) (h : ℕ) :
    threadMap.comp (p.comp u) =
        (threadMap.comp p).comp u ∧
    ∀ t, read h ((limitHomeo ((p.comp u) t)).val h) = cut h (p (u t)) :=
  ⟨rfl, fun _ => read_record _ _⟩

def padA : ℕ → History → History
  | 0, s => s
  | n+1, s => put true (padA n s)

@[simp] theorem z_padA (n : ℕ) (s : History) : z (padA n s) = r ^ n * z s := by
  induction n with
  | zero => simp [padA]
  | succ n ih => rw [padA, z_A, ih, pow_succ', mul_assoc]

theorem same_cut_padA (n : ℕ) (s t : History) : cut n (padA n s) = cut n (padA n t) := by
  induction n with
  | zero => simp
  | succ n ih => simp only [padA, cut_put, cost, if_true, Nat.add_sub_cancel, ih]

theorem padA_next (n : ℕ) (s : History) : padA n s n = s 0 := by
  induction n with
  | zero => rfl
  | succ n ih => exact ih

theorem index_padA (n h : ℕ) (s : History) :
    index (h+n) (padA n s) = index h s := by
  induction n with
  | zero => rfl
  | succ n ih => rw [padA, ← Nat.add_assoc, index_A, ih]

def leftEnd (n : ℕ) := padA n (put true allB)
def rightEnd (n : ℕ) := padA n (put false allA)

theorem shared_endpoint (n : ℕ) :
    record n (leftEnd n) = record n (rightEnd n) ∧
    label (n+1) (leftEnd n) ≠ label (n+1) (rightEnd n) := by
  constructor
  · apply (record_eq_iff _ _ _).mpr
    exact ⟨by simp [leftEnd, rightEnd], same_cut_padA n _ _⟩
  · unfold label leftEnd rightEnd
    rw [Nat.add_comm n 1, index_padA, index_padA, index_A, index_B]
    simp [index, rank]

theorem no_reverse (n : ℕ) :
    ¬ ∃ up : Y n → Y (n+1), ∀ s, up (record n s) = record (n+1) s := by
  rintro ⟨up, hu⟩
  obtain ⟨he, hn⟩ := shared_endpoint n
  apply hn
  have hf := (hu _).symm.trans ((congrArg up he).trans (hu _))
  exact congrArg (fun p : Y (n+1) => p.val.2) hf

theorem tendsto_padA (s : History) : Tendsto (fun n => padA n s) atTop (𝓝 allA) := by
  apply tendsto_pi_nhds.mpr
  intro j
  have he : ∀ᶠ n : ℕ in atTop, allA j = padA n s j := by
    filter_upwards [eventually_ge_atTop (j+1)] with n hn
    have hh : ∀ k m : ℕ, k < m → padA m s k = true := by
      intro k
      induction k with
      | zero =>
        intro m hm
        cases m with
        | zero => omega
        | succ m => rfl
      | succ k ih =>
        intro m hm
        cases m with
        | zero => omega
        | succ m => exact ih m (by omega)
    exact (hh j n hn).symm
  exact tendsto_const_nhds.congr' he

/-- In fact local constancy at the single accumulation point suffices.
No cardinality assumption on the target of the fixed label is needed. -/
theorem no_fixed_register {K : Type*} (b : History → K)
    (hb : ∀ᶠ s in 𝓝 allA, b s = b allA) :
    ¬ Injective (fun s => (z s, b s)) := by
  intro hinj
  have hl := (tendsto_padA (put true allB)).eventually hb
  have hr := (tendsto_padA (put false allA)).eventually hb
  obtain ⟨n, h1, h2⟩ := (hl.and hr).exists
  have e : leftEnd n = rightEnd n := hinj
    (Prod.ext (by simp [leftEnd, rightEnd]) (h1.trans h2.symm))
  have bad := congrArg (fun s : History => s n) e
  simp [leftEnd, rightEnd, padA_next] at bad

theorem no_continuous_label {K : Type*} [TopologicalSpace K] [DiscreteTopology K]
    (b : History → K) (hb : Continuous b) : ¬ Injective (fun s => (z s, b s)) :=
  no_fixed_register b (((IsLocallyConstant.iff_continuous b).mpr hb).eventually_eq allA)

/-- Every two different histories eventually have different cuts. -/
theorem eventually_separated {s t : History} (h : s ≠ t) :
    ∀ᶠ n in atTop, cut n s ≠ cut n t := by
  obtain ⟨i, hi⟩ := Function.ne_iff.mp h
  filter_upwards [eventually_ge_atTop (2 * (i+1))] with n hn
  exact fun e => hi (agree_of_cut (i+1) n hn e i (by omega))

private theorem bool_pigeonhole (a b c : Bool) : a = b ∨ b = c ∨ a = c := by
  cases a <;> cases b <;> cases c <;> decide

/-- A coordinate has at most two preimages. Choose one budget separating
all three proposed histories and use the already proved exact decoder. -/
theorem z_fibre {s t u : History} (e : z s = z t) (e' : z t = z u) :
    s = t ∨ t = u ∨ s = u := by
  by_contra! hn
  obtain ⟨n, h1, h2, h3⟩ := ((eventually_separated hn.1).and
    ((eventually_separated hn.2.1).and (eventually_separated hn.2.2))).exists
  rcases bool_pigeonhole (label n s) (label n t) (label n u) with h | h | h
  · exact h1 (exact_cut e h)
  · exact h2 (exact_cut e' h)
  · exact h3 (exact_cut (e.trans e') h)

/- Without continuity, one fixed bit can label the two preimages. This
noncomputable selector is a countercontrol, not a finite-stage apparatus. -/
open scoped Classical in
def selectorBit (s : History) : Bool := decide (s = invFun z (z s))

theorem selector_injective : Injective (fun s => (z s, selectorBit s)) := by
  intro s t e
  have he : z s = z t := congrArg Prod.fst e
  have hb : selectorBit s = selectorBit t := congrArg Prod.snd e
  simp only [selectorBit, he, decide_eq_decide] at hb
  have hh : z t = z (invFun z (z t)) := (invFun_eq (f := z) ⟨t, rfl⟩).symm
  rcases z_fibre he hh with h | h | h
  · exact h
  · exact (hb.mpr h).trans h.symm
  · exact h.trans (hb.mp h).symm

theorem selector_discontinuous : ¬ Continuous selectorBit :=
  fun h => no_continuous_label selectorBit h selector_injective

end
end D0.Condensed.Records
