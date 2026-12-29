import ContinuationArchive
import D0.Condensed.SectionChannels
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Two linear measurements, no auxiliary tag. The same action on sections
is used before and after passage from the D0 archive to programs.
The noise is a closed box on the two reported entries only.
-/

noncomputable section
namespace D0.SensorBridge

open D0.Condensed D0.Condensed.Records Filter Topology
open D0.Condensed.SectionOperator hiding cut

def rows : Coeff := fun i j => if i = j % 2 then 8 / ((j : ℝ) + 1) else 0

abbrev Probe (F : Family 1) := IsExtension zero_lt_one le_rfl rows F

def amp (j : ℕ) : ℝ := 8 / ((j : ℝ)+1)
def value (s : History) (i j : ℕ) : ℝ :=
  rows i j * (code s).toPLiquid1.seq j
def reading (F : Family 1) (s : History) (i : ℕ) : ℝ :=
  (F pt (LightLiquidSection.const pt (code s).toPLiquid1)).toFun () i

theorem measured {F : Family 1} (hf : Probe F) (s : History) (i : ℕ) :
    HasSum (value s i) (reading F s i) :=
  hf.hasSum (LightLiquidSection.const pt (code s).toPLiquid1) () i

theorem value_at (s : History) (i j : ℕ) : value s i j =
    if i = j % 2 then (if tape s j then amp j * r^j else 0) else 0 := by
  unfold value rows
  change _ * ((code s).bitReal j * PLiquidSeq.goldenInvReal^j) = _
  rw [r_liquid]
  simp only [GoldenSFT.bitReal, code, amp]
  split <;> split <;> simp_all

theorem amp_pos (j : ℕ) : 0 < amp j := by unfold amp; positivity

theorem amp_anti : Antitone amp := by
  intro a b h
  exact div_le_div_of_nonneg_left (by norm_num : (0 : ℝ) ≤ 8)
    (by positivity : (0 : ℝ) < (a : ℝ)+1) (add_le_add_left (Nat.cast_le.mpr h) _)

def hiWord (j : ℕ) : GoldenSFT :=
  ⟨fun n => decide (n = j), by
    intro n hn
    simp only [decide_eq_true_eq] at hn
    simp [hn]⟩

def loWord (j : ℕ) : GoldenSFT :=
  ⟨fun n => decide (j < n ∧ n % 2 = j % 2), by
    intro n hn
    simp only [decide_eq_true_eq] at hn
    simp only [decide_eq_false_iff_not]
    omega⟩

def hot (j : ℕ) := parse (hiWord j)
def cold (j : ℕ) := parse (loWord j)

theorem bit_hot (j n : ℕ) : tape (hot j) n = decide (n = j) := by
  rw [hot, tape_parse]; rfl

theorem bit_cold (j n : ℕ) :
    tape (cold j) n = decide (j < n ∧ n % 2 = j % 2) := by
  rw [cold, tape_parse]; rfl

def gap (F : Family 1) (j : ℕ) : ℝ :=
  reading F (hot j) (j%2) - reading F (cold j) (j%2)

/-- Both witnesses are genuine golden words. Their other channel agrees. -/
theorem other {F : Family 1} (hf : Probe F) {j i : ℕ} (hi : i ≠ j%2) :
    reading F (hot j) i = reading F (cold j) i := by
  have h : value (hot j) i = value (cold j) i := by
    funext n
    rw [value_at, value_at, bit_hot, bit_cold]
    by_cases e : i = n%2
    · have hne : n%2 ≠ j%2 := e ▸ hi
      have hnj : n ≠ j := by intro eq; subst n; exact hi e
      simp [hne, hnj]
    · simp [e]
  have hs := measured hf (hot j) i
  rw [h] at hs
  exact hs.unique (measured hf (cold j) i)

/-- A lower bound attained by hot and cold, without any certificate
about a sampled set of input words. -/
theorem extremes {F : Family 1} (hf : Probe F) (s t : History) (j : ℕ)
    (eq : Agree j (tape s) (tape t)) (hs : tape s j = true) (ht : tape t j = false) :
    gap F j ≤ reading F s (j%2) - reading F t (j%2) := by
  apply hasSum_le _ ((measured hf (hot j) (j%2)).sub (measured hf (cold j) (j%2)))
    ((measured hf s (j%2)).sub (measured hf t (j%2)))
  intro n
  simp only [value_at, bit_hot, bit_cold]
  rcases lt_trichotomy n j with h|h|h
  · simp [h.ne, (not_lt_of_ge h.le), eq n h]
  · subst n; simp [hs, ht]
  · by_cases e : j%2 = n%2
    · have hn := mul_nonneg (amp_pos n).le (pow_nonneg r_pos.le n)
      simp only [h.ne', decide_false, h, e, and_self, decide_true, if_true, if_false,
        Bool.false_eq_true]
      cases tape s n <;> cases tape t n <;> simp only [Bool.false_eq_true, if_false, if_true] <;> linarith
    · simp [e]

/-- After a one at j the later contributions on the same channel are
bounded geometrically. Finite even checkpoints suffice for the limit. -/
theorem gap_lower {F : Family 1} (hf : Probe F) (j : ℕ) :
    (1-r) * (amp j * r^j) ≤ gap F j := by
  let d := fun k => value (hot j) (j%2) k - value (cold j) (j%2) k
  have init : ∑ k ∈ Finset.range j, d k = 0 := by
    apply Finset.sum_eq_zero
    intro k hk
    have h := Finset.mem_range.mp hk
    simp [d, value_at, bit_hot, bit_cold, h.ne, not_lt_of_ge h.le]
  have part (m : ℕ) :
      (1-r) * (amp j*r^j) + amp j * r^(j+1+2*m) ≤
      ∑ k ∈ Finset.range (j+1+2*m), d k := by
    induction m with
    | zero =>
      simp only [mul_zero, add_zero, Finset.sum_range_succ, init, zero_add]
      have head : d j = amp j*r^j := by simp [d, value_at, bit_hot, bit_cold]
      rw [head, pow_succ]
      exact le_of_eq (by ring)
    | succ m ih =>
      let n := j+1+2*m
      have e : j%2 ≠ n%2 := by unfold n; omega
      have e' : j%2 = (n+1)%2 := by unfold n; omega
      have lt : j < n+1 := by unfold n; omega
      have h0 : d n = 0 := by simp [d, value_at, e]
      have h1 : d (n+1) = -(amp (n+1)*r^(n+1)) := by
        simp [d, value_at, bit_hot, bit_cold, lt.ne', lt, e']
      have id : r^n = r^(n+1) + r^(n+2) := by
        rw [pow_add _ _ 1, pow_one, pow_add _ _ 2, ← mul_add, r_law, mul_one]
      have ha := mul_le_mul_of_nonneg_right (amp_anti lt.le) (pow_nonneg r_pos.le (n+1))
      rw [show j+1+2*(m+1) = n+1+1 by unfold n; omega, Finset.sum_range_succ,
        Finset.sum_range_succ, h0, h1]
      change _ + amp j * r^(n+2) ≤ _
      change _ + amp j * r^n ≤ ∑ k ∈ Finset.range n, d k at ih
      rw [id, mul_add] at ih
      linarith
  have diverge : Tendsto (fun m : ℕ => j+1+2*m) atTop atTop :=
    tendsto_atTop_mono (f := fun n : ℕ => n) (fun m => by dsimp; omega) tendsto_id
  have hs : HasSum d (gap F j) :=
    (measured hf (hot j) _).sub (measured hf (cold j) _)
  refine ge_of_tendsto (hs.tendsto_sum_nat.comp diverge) (Eventually.of_forall ?_)
  intro m
  exact le_trans (le_add_of_nonneg_right
    (mul_nonneg (amp_pos j).le (pow_nonneg r_pos.le _))) (part m)

abbrev Pair := Fin 2 → ℝ

def within (F : Family 1) (ε : ℝ) (s : History) (a : Pair) : Prop :=
  ∀ i, |reading F s i.val - a i| ≤ ε

def Solves (F : Family 1) (h : ℕ) (ε : ℝ) : Prop :=
  ∃ g : Pair → Commands → Answer, ∀ (x : D0.Foundation.D0Continuum) a,
    within F ε (beta x) a → ∀ w, g a w = (archiveSource liftDrop).profile (h,x) w ()

/-- No hidden label or additional sample is supplied to the decoder. -/
theorem solves_iff {F : Family 1} (h : ℕ) (ε : ℝ) :
    Solves F h ε ↔ ∃ D : Pair → List Bool, ∀ s a, within F ε s a → D a = cut h s := by
  rw [sensor_iff]
  constructor
  · rintro ⟨g, hg⟩
    refine ⟨g, fun s a ha w => ?_⟩
    have hh := hg (embed s) a (by simpa only [beta_embed] using ha) w
    rwa [archive_transfer liftDrop_law, beta_embed] at hh
  · rintro ⟨g, hg⟩
    exact ⟨g, fun x a ha w => (hg _ a ha w).trans
      (archive_transfer liftDrop_law h x w).symm⟩

theorem first_diff {s t : History} {h : ℕ} (bad : cut h s ≠ cut h t) :
    ∃ j < h, Agree j (tape s) (tape t) ∧ tape s j ≠ tape t j := by
  classical
  have no : ¬Agree h (tape s) (tape t) := mt (cut_eq_iff_tape h s t).mpr bad
  unfold Agree at no
  push Not at no
  refine ⟨Nat.find no, (Nat.find_spec no).1, ?_, (Nat.find_spec no).2⟩
  intro k hk
  exact Classical.byContradiction fun hne => Nat.find_min no hk ⟨hk.trans (Nat.find_spec no).1, hne⟩

theorem fixed_noise_iff {F : Family 1} (hf : Probe F) (h : ℕ) {ε : ℝ} (he : 0 ≤ ε) :
    Solves F h ε ↔ ∀ j < h, 2 * ε < gap F j := by
  rw [solves_iff]
  constructor
  · rintro ⟨D, hd⟩ j hj
    by_contra! fail
    let a : Pair := fun i => (reading F (hot j) i.val + reading F (cold j) i.val)/2
    have gpos := (mul_nonneg (sub_nonneg.mpr r_lt.le)
      (mul_nonneg (amp_pos j).le (pow_nonneg r_pos.le j))).trans (gap_lower hf j)
    have ok : within F ε (hot j) a ∧ within F ε (cold j) a := by
      unfold gap at fail gpos
      constructor <;> intro i <;> dsimp only [a] <;>
        by_cases eq : i.val = j%2
      · rw [eq]; exact abs_le.mpr (by constructor <;> linarith)
      · have eq' := other hf eq
        exact abs_le.mpr (by constructor <;> linarith)
      · rw [eq]; exact abs_le.mpr (by constructor <;> linarith)
      · have eq' := other hf eq
        exact abs_le.mpr (by constructor <;> linarith)
    have eq := (cut_eq_iff_tape h _ _).mp ((hd _ a ok.1).symm.trans (hd _ a ok.2))
    have hn := eq j hj
    simp [bit_hot, bit_cold] at hn
  · intro bound
    have uniq : ∀ s t a, within F ε s a → within F ε t a → cut h s = cut h t := by
      intro s t a hs ht
      by_contra bad
      obtain ⟨j, hj, same, ne⟩ := first_diff bad
      let i : Fin 2 := ⟨j%2, by omega⟩
      have narrow : |reading F s (j%2) - reading F t (j%2)| ≤ 2*ε := by
        refine (abs_sub_le _ (a i) _).trans ?_
        rw [abs_sub_comm (a i), two_mul]
        exact add_le_add (hs i) (ht i)
      have b := abs_le.mp narrow
      have too := bound j hj
      cases x : tape s j <;> cases y : tape t j
      · exact ne (x.trans y.symm)
      · have sym : Agree j (tape t) (tape s) := fun k hk => (same k hk).symm
        linarith [extremes hf t s j sym y x]
      · linarith [extremes hf s t j same x y]
      · exact ne (x.trans y.symm)
    classical
    refine ⟨fun a => if q : ∃ s, within F ε s a then cut h (Classical.choose q) else [],
       fun s a ha => ?_⟩
    dsimp only
    have witnesses : ∃ t, within F ε t a := ⟨s, ha⟩
    rw [dif_pos witnesses]
    exact uniq _ s a (Classical.choose_spec witnesses) ha

theorem margin (n j : ℕ) (hj : j < n+1) :
    2 * (r^n / ((n : ℝ)+1)) < (1-r) * (amp j * r^j) := by
  have rn := pow_pos r_pos n
  have den : 0 < (n : ℝ)+1 := by positivity
  have jn : j ≤ n := by omega
  have small : r < 3/4 := by
    by_contra! h
    nlinarith [r_law, r_pos]
  have first : 2 * (r^n / ((n : ℝ)+1)) < (1-r) * (amp n * r^n) := by
    have a : 2 < (1-r) * 8 := by linarith
    apply lt_of_lt_of_eq (mul_lt_mul_of_pos_right a (div_pos rn den))
    unfold amp
    ring
  have mono := mul_le_mul (amp_anti jn) (pow_le_pow_of_le_one r_pos.le r_lt.le jn)
    rn.le (amp_pos j).le
  exact lt_of_lt_of_le first
    (mul_le_mul_of_nonneg_left mono (sub_nonneg.mpr r_lt.le))

/-- The declared schedule from #529 has slack at every nonempty cut.
This is one and the same extension on all probes and at all depths. -/
theorem schedule {F : Family 1} (hf : Probe F) (n : ℕ) :
    Solves F (n+1) (r^n / ((n : ℝ)+1)) := by
  have rn := pow_pos r_pos n
  refine (fixed_noise_iff hf _ (div_pos rn (by positivity)).le).mpr ?_
  exact fun j hj => (margin n j hj).trans_le (gap_lower hf j)

theorem one_instrument :
    ∃! F : Family 1, Probe F ∧
      (∀ h ε, 0 ≤ ε → (Solves F h ε ↔ ∀ j < h, 2 * ε < gap F j)) ∧
      ∀ n, Solves F (n+1) (r^n / ((n : ℝ)+1)) := by
  obtain ⟨F, hf, unique⟩ := (parity_channels (p := 1) zero_lt_one le_rfl).1
  exact ⟨F, ⟨hf, fun h _ he => fixed_noise_iff hf h he, schedule hf⟩,
    fun G hg => unique G hg.1⟩

/-- Leading part calculated from bits the decoder has already found. -/
def issued (b : ℕ → Bool) (j : ℕ) : ℝ :=
  ∑ k ∈ Finset.range j, if j%2 = k%2 then
    (if b k then amp k*r^k else 0) else 0

theorem before (s : History) (j : ℕ) :
    HasSum (fun n => if n < j then value s (j%2) n else 0) (issued (tape s) j) := by
  have h : HasSum (fun n => if n < j then value s (j%2) n else 0)
      (∑ n ∈ Finset.range j, if n < j then value s (j%2) n else 0) :=
    hasSum_sum_of_ne_finset_zero (fun n hn => if_neg (mt Finset.mem_range.mpr hn))
  convert h using 1
  symm
  unfold issued
  apply Finset.sum_congr rfl
  intro n hn
  rw [if_pos (Finset.mem_range.mp hn), value_at]

theorem hot_exact {F : Family 1} (hf : Probe F) (j : ℕ) :
    reading F (hot j) (j%2) = amp j * r^j := by
  apply (measured hf _ _).unique
  have h := hasSum_single (f := value (hot j) (j%2)) j (fun n hn => by
    simp [value_at, bit_hot, hn])
  have eq : value (hot j) (j%2) j = amp j*r^j := by simp [value_at, bit_hot]
  rwa [eq] at h

theorem bit_bound {F : Family 1} (hf : Probe F) (s : History) (j : ℕ) :
    let b := reading F s (j%2) - issued (tape s) j
    (tape s j = true → amp j*r^j ≤ b) ∧ (tape s j = false → b ≤ r*(amp j*r^j)) := by
  dsimp only
  constructor
  · intro on
    rw [le_sub_iff_add_le', ← hot_exact hf j]
    apply hasSum_le _ ((before s j).add (measured hf (hot j) (j%2))) (measured hf s (j%2))
    intro n
    have pos := mul_nonneg (amp_pos n).le (pow_nonneg r_pos.le n)
    rcases lt_trichotomy n j with lt|eq|gt
    · simp [lt, value_at, bit_hot, lt.ne]
    · subst n; simp [value_at, bit_hot, on]
    · have hn : value (hot j) (j%2) n = 0 := by simp [value_at, bit_hot, gt.ne']
      simp only [hn, not_lt_of_ge gt.le, ite_false, add_zero, value_at]
      split
      · split <;> linarith
      · exact le_rfl
  · intro off
    have cold_bound := gap_lower hf j
    unfold gap at cold_bound
    rw [hot_exact hf] at cold_bound
    have tail : reading F s (j%2) ≤ issued (tape s) j + reading F (cold j) (j%2) := by
      apply hasSum_le _ (measured hf s _) ((before s j).add (measured hf (cold j) _))
      intro n
      have pos := mul_nonneg (amp_pos n).le (pow_nonneg r_pos.le n)
      rcases lt_trichotomy n j with lt|eq|gt
      · simp [lt, value_at, bit_cold, not_lt_of_ge lt.le]
      · subst n; simp [value_at, off, bit_cold]
      · by_cases e : j%2 = n%2
        · simp only [not_lt_of_ge gt.le, ite_false, value_at, bit_cold, gt, e,
            and_self, decide_true, ite_true, zero_add]
          split <;> linarith
        · simp [value_at, e]
    linarith

/-- A finite sequence of comparisons. Positions not read yet are zero.
The next test consults only the issued prefix and one of the two readings. -/
def scan (a : Pair) : ℕ → ℕ → Bool
  | 0 => fun _ => false
  | j + 1 =>
    let b := scan a j
    fun i => if i = j then
        decide (issued b j + (1+r)*(amp j*r^j)/2 < a ⟨j%2, by omega⟩)
      else b i

theorem scan_correct {F : Family 1} (hf : Probe F) (s : History) (a : Pair)
    (n : ℕ) (ok : within F (r^n / ((n : ℝ)+1)) s a) (m : ℕ) (le : m ≤ n+1) :
    Agree m (scan a m) (tape s) := by
  induction m with
  | zero => apply agree_zero
  | succ j ih =>
    have pre := ih (by omega)
    have head : issued (scan a j) j = issued (tape s) j := by
      unfold issued
      apply Finset.sum_congr rfl
      intro k hk
      rw [pre k (Finset.mem_range.mp hk)]
    intro k hk
    rw [scan]
    dsimp only
    by_cases eq : k = j
    · subst k
      rw [if_pos rfl, head]
      have noise := abs_le.mp (ok ⟨j%2, by omega⟩)
      dsimp only at noise
      have gap' := margin n j (by omega)
      obtain ⟨on,off⟩ := bit_bound hf s j
      cases x : tape s j
      · apply decide_eq_false
        linarith [off x]
      · apply decide_eq_true
        linarith [on x]
    · rw [if_neg eq]
      exact pre k (by omega)

/-- Parse the h bits. A terminal one already determines the final B. -/
def unpack : ℕ → (ℕ → Bool) → List Bool
  | 0, _ => []
  | j + 1, b => if b 0 then false :: unpack (j-1) (fun k => b (k+2))
                 else true :: unpack j (fun k => b (k+1))
termination_by h _ => h

theorem unpack_correct (h : ℕ) (b : ℕ → Bool) (s : History) (ha : Agree h b (tape s)) :
    unpack h b = cut h s := by
  induction h using Nat.strong_induction_on generalizing s b with
  | h h ih =>
    cases h with
    | zero => rw [unpack, Records.cut_zero]
    | succ n =>
      obtain ⟨a, t, rfl⟩ := split_history s
      rw [cut_put, unpack, ha 0 (by omega)]
      cases a
      · rw [tape_B, put_zero, if_pos rfl, show n+1-cost false = n-1 by simp [cost]]
        rw [tape_B] at ha
        exact congrArg (List.cons false)
          (ih _ (by omega) _ _ (fun k hk => ha (k+2) (by omega)))
      · rw [tape_A, put_zero, if_neg (by decide), show n+1-cost true = n by simp [cost]]
        rw [tape_A] at ha
        exact congrArg (List.cons true)
          (ih _ (by omega) _ _ (fun k hk => ha (k+1) (by omega)))

/-- Application on the actual archive, with no choice of a compatible tape. -/
theorem read_archive {F : Family 1} (hf : Probe F) (n : ℕ)
    (x : D0.Foundation.D0Continuum) (a : Pair)
    (ok : within F (r^n / ((n : ℝ)+1)) (beta x) a) (w : Commands) :
    play (unpack (n+1) (scan a (n+1))) w =
      (archiveSource liftDrop).profile (n+1,x) w () := by
  rw [unpack_correct (n+1) _ _ (scan_correct hf _ a n ok (n+1) le_rfl),
      archive_transfer liftDrop_law, transfer, source_play]

/-- The extremal tail moves right by one place. Its weighted value
cannot fall faster than the leading coefficient. -/
theorem cold_shift {F : Family 1} (hf : Probe F) (j : ℕ) :
    (r * ((j:ℝ)+1)) * reading F (cold j) (j%2) ≤
      ((j:ℝ)+2) * reading F (cold (j+1)) ((j+1)%2) := by
  have hh := (hasSum_nat_add_iff' 1).mpr (measured hf (cold (j+1)) ((j+1)%2))
  have zero : value (cold (j+1)) ((j+1)%2) 0 = 0 := by
    simp [value_at, bit_cold]
  rw [Finset.sum_range_one, zero, sub_zero] at hh
  apply hasSum_le _ ((measured hf (cold j) (j%2)).mul_left _) (hh.mul_left _)
  intro n
  have e : (j+1)%2 = (n+1)%2 ↔ j%2 = n%2 := by omega
  have e' : (n+1)%2 = (j+1)%2 ↔ n%2 = j%2 := by omega
  simp only [value_at, bit_cold, e, e', Nat.add_lt_add_iff_right]
  by_cases eq : j%2 = n%2
  · by_cases hn : j < n
    · simp only [eq, if_true, hn, and_self, decide_true]
      have l : ((j:ℝ)+1)*amp n ≤ ((j:ℝ)+2)*amp (n+1) := by
        unfold amp
        rw [← mul_div_assoc, ← mul_div_assoc, Nat.cast_add, Nat.cast_one,
          div_le_div_iff₀ (by positivity) (by positivity)]
        have h : (j : ℝ) < (n : ℝ) := by exact_mod_cast hn
        nlinarith
      have lm := mul_le_mul_of_nonneg_right l (pow_nonneg r_pos.le (n+1))
      rw [pow_succ] at lm ⊢
      linarith only [lm]
    · simp [hn]
  · simp [eq]

theorem gap_decreases {F : Family 1} (hf : Probe F) : Antitone (gap F) := by
  apply antitone_nat_of_succ_le
  intro j
  have pos := (mul_nonneg (sub_nonneg.mpr r_lt.le)
    (mul_nonneg (amp_pos j).le (pow_nonneg r_pos.le j))).trans (gap_lower hf j)
  have head (n : ℕ) : ((n:ℝ)+1)*reading F (hot n) (n%2) = 8*r^n := by
    rw [hot_exact hf, ← mul_assoc, amp, mul_div_cancel₀ _ (by positivity)]
  have step : ((j:ℝ)+2)*gap F (j+1) ≤ (r*((j:ℝ)+1))*gap F j := by
    have h := head (j+1)
    rw [Nat.cast_add, Nat.cast_one, add_assoc, one_add_one_eq_two, pow_succ] at h
    unfold gap
    nlinarith only [h, cold_shift hf j, congrArg (r * ·) (head j)]
  apply le_of_mul_le_mul_left _ (show 0 < (j:ℝ)+2 by positivity)
  exact step.trans (mul_le_mul_of_nonneg_right
    (by nlinarith [r_lt, (Nat.cast_nonneg j : 0 ≤ (j:ℝ))]) pos)

theorem last_position {F : Family 1} (hf : Probe F) (n : ℕ) {ε : ℝ} (he : 0 ≤ ε) :
    Solves F (n+1) ε ↔ 2 * ε < gap F n := by
  rw [fixed_noise_iff hf _ he]
  exact ⟨fun h => h n (Nat.lt_succ_self _), fun h j hj =>
    h.trans_le (gap_decreases hf (Nat.le_of_lt_succ hj))⟩

/-- Dropping the known letters of the genuine archive is a map on the
archive itself. It does not extract a fresh measurement from an old one. -/
theorem residual (y : List Bool) (x : D0.Foundation.D0Continuum) (s : History)
    (hx : beta x = prepend y s) : beta (liftDrop^[y.length] x) = s := by
  induction y generalizing x with
  | nil => simpa [prepend] using hx
  | cons a y ih =>
    rw [List.length_cons, Function.iterate_succ_apply]
    exact ih (liftDrop x) (by rw [liftDrop_law, hx, prepend, drop_put])

/-- All the original commands, with y known at the cut. The only new
measurement is on the shifted archive, on the original two ports. -/
def OldAnswers (F : Family 1) (y : List Bool) (h : ℕ) (ε : ℝ) : Prop :=
  ∃ g : Pair → Commands → Answer, ∀ (x : D0.Foundation.D0Continuum) s a,
    beta x = prepend y s → within F ε (beta (liftDrop^[y.length] x)) a →
      ∀ w, g a w = (archiveSource liftDrop).profile (D0.CondensedAnchor.weightExp y+h,x) w ()

theorem old_iff (F : Family 1) (y : List Bool) (h : ℕ) (ε : ℝ) :
    OldAnswers F y h ε ↔ Solves F h ε := by
  rw [solves_iff]
  constructor
  · rintro ⟨g, hg⟩
    refine ⟨fun a => (Function.invFun play (g a)).drop y.length, ?_⟩
    intro s a ha
    obtain ⟨x, hx⟩ := D0.ContinuationArchive.realize y s
    have old : g a = play (y ++ cut h s) := by
      funext w
      rw [hg x s a hx (by rwa [residual y x s hx]) w,
        archive_source_profile liftDrop liftDrop_law, source_play,
        hx, D0.ContinuationArchive.join]
    dsimp only
    rw [old, Function.leftInverse_invFun play_injective (y ++ cut h s),
        List.drop_left]
  · rintro ⟨D, hD⟩
    refine ⟨fun a => play (y ++ D a), ?_⟩
    intro x s a hx ha w
    dsimp only
    rw [residual y x s hx] at ha
    rw [hD s a ha, archive_source_profile liftDrop liftDrop_law, source_play,
      hx, D0.ContinuationArchive.join]

def relativeGap (F : Family 1) (k : ℕ) : ℝ := gap F k / (8 * r^k)

/-- One measurement with input-equivalent error (8/6) p^(k+a).
This is a threshold for all old programs, before choosing a scan policy. -/
theorem gain_iff {F : Family 1} (hf : Probe F) (y : List Bool) (k a : ℕ) :
    OldAnswers F y (k+1) (8 / 6 * r^(k+a)) ↔ r^a < 3 * relativeGap F k := by
  have pos := pow_pos r_pos k
  have he : 0 ≤ 8 / 6 * r^(k+a) := by have := r_pos; positivity
  rw [old_iff, last_position hf _ he, relativeGap, ← mul_div_assoc,
      lt_div_iff₀ (by positivity), pow_add]
  constructor <;> intro h <;> linarith only [h]

#print axioms gain_iff
#print axioms fixed_noise_iff
#print axioms one_instrument
#print axioms read_archive
#print axioms last_position

end D0.SensorBridge
