import D0Scale

/-!
Sharp rates for a sequence of the actual two-exchange tests. There are two
questions: the fields in the image, and smallness on *all* signed paid probes.
No Limits.count, stationarity, admission, or conclusion is an input here.
The analytic estimates and the existence of test histories are stated separately.
-/
namespace D0.Response
open D0.GRFinish Filter Topology
noncomputable section
variable {F : Family} {s : Mask}

/-- The same terminal block size for each question at a given issue, in
units of the local count scale. The last block was present without rewiring. -/
structure Schedule (F : Family) (s : Mask) where
  read : ∀ t k c i sign, Scale (F.question t k c i sign)
  base : ℕ → ℝ
  pos : ∀ k, 0 < base k
  blocks : ℕ → ℕ
  last : ∀ t k c i sign, ((F.question t k c i sign).last.card : ℝ) =
    base k * (read t k c i sign).unit
  count : ∀ t k c i sign, let q := F.question t k c i sign
    (q.last ∪ s q.size).card = blocks k * q.last.card

namespace Schedule
variable (P : Schedule F s)

def band (k : ℕ) := (P.blocks k : ℝ) * P.base k

include P in
theorem has_last (t : F.Tape) (k : ℕ) (c i sign) :
    0 < (F.question t k c i sign).last.card := by
  have h : 0 < ((F.question t k c i sign).last.card : ℝ) := by
    rw [P.last]
    exact mul_pos (P.pos k) (P.read t k c i sign).pos
  exact_mod_cast h

include P in
theorem size_pos (t : F.Tape) (k : ℕ) (c i sign) :
    0 < (F.question t k c i sign).size := by
  exact (P.has_last t k c i sign).trans_le (by
    simpa only [Fintype.card_fin] using Finset.card_le_univ (F.question t k c i sign).last)

theorem extends_base (t : F.Tape) (k : ℕ) : P.base k ≤ P.band k := by
  let q := F.question t k 0 0 false
  have h : q.last.card ≤ (q.last ∪ s q.size).card :=
    Finset.card_le_card Finset.subset_union_left
  have hh : (q.last ∪ s q.size).card = P.blocks k * q.last.card := P.count t k 0 0 false
  have hpos : 0 < q.last.card := P.has_last t k 0 0 false
  have b : 1 ≤ P.blocks k := by
    by_contra! no
    have zero : P.blocks k = 0 := by omega
    rw [hh,zero,zero_mul] at h
    omega
  exact le_mul_of_one_le_left (P.pos k).le (by exact_mod_cast b)

/-- A bound at *each* comparison, not on the signed average. -/
def within (t : F.Tape) (k : ℕ) (r : ℝ) :=
  ∀ c i sign, |(P.read t k c i sign).response| ≤ r

theorem test (t : F.Tape) (k : ℕ) :
    (∀ c i sign, (wired (F.question t k c i sign) s).returns) ↔
    P.within t k (P.band k) := by
  have eq (c i sign) :
      18 * (P.read t k c i sign).n ^ 12 * proportion (F.question t k c i sign) s =
        P.band k := by
    let q := F.question t k c i sign
    let z := P.read t k c i sign
    have hq : 0 < (q.size : ℝ) := by exact_mod_cast P.size_pos t k c i sign
    have u := z.pos
    have h : (q.size : ℝ) = 18*z.n^12*z.unit := z.slots
    have last : (q.last.card : ℝ) = P.base k * z.unit := P.last t k c i sign
    have m : (q.last ∪ s q.size).card = P.blocks k * q.last.card := P.count t k c i sign
    change 18*z.n^12*(((q.last ∪ s q.size).card : ℝ)/q.size) = (P.blocks k : ℝ)*P.base k
    rw [m, Nat.cast_mul, last, ← mul_div_assoc, div_eq_iff hq.ne', h]
    ring
  unfold within
  exact forall_congr' fun c => forall_congr' fun i => forall_congr' fun sign =>
    (price_band (P.read t k c i sign) s (P.size_pos t k c i sign)).trans (by rw [eq])

theorem issued_iff (t : F.Tape) :
    (route F s).issued t ↔ ∀ k, P.within t k (P.band k) :=
  forall_congr' (P.test t)

theorem relax (t : F.Tape) (k : ℕ) {a b : ℝ} (le : a ≤ b)
    (ha : P.within t k a) : P.within t k b :=
  fun c i sign => (ha c i sign).trans le

/-- Recovery uses only the original terminal block. -/
def Recovery :=
  ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧ ∀ k, P.within t k (P.base k)

theorem recover (r : P.Recovery) (x : F.Field) (h : F.solves x) :
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ (route F s).issued t := by
  obtain ⟨t,hl,tx,ok⟩ := r x h
  exact ⟨t,hl,tx,(P.issued_iff _).mpr fun k => P.relax _ _ (P.extends_base t k) (ok k)⟩

/-- Separation at the level of raw rows of a convergent tape. It concerns
every incorrect field, independently of whether a tape is issued. -/
def Gap := ∀ t x, F.tends t x → ¬ F.solves x →
  ∃ d : ℝ, 0 < d ∧ ∀ᶠ k in atTop, ¬ P.within t k d

/-- Small incorrect pp-waves, independent of any issuing rule. -/
def Waves := ∀ d : ℝ, 0 < d → ∃ t x, F.tends t x ∧ ¬ F.solves x ∧
  ∀ k, P.within t k (d + P.base k / 2)

def tight := ∀ d : ℝ, 0 < d → ∀ N, ∃ k ≥ N, P.band k < d

/-- No demand of stationarity is inserted in the set of issued limits. -/
theorem image_iff (r : P.Recovery) (gap : P.Gap) (waves : P.Waves) :
    (∀ x, F.solves x ↔ ∃ t, (route F s).issued t ∧ F.tends t x) ↔ P.tight := by
  constructor
  · intro image d pos N
    obtain ⟨seed,_,_,_,_⟩ := waves 1 one_pos
    by_contra! bounded
    have init : ∃ e : ℝ, 0 < e ∧ ∀ k, k < N → e ≤ P.band k := by
      clear bounded
      induction N with
      | zero => exact ⟨1, one_pos, by simp⟩
      | succ N ih =>
        obtain ⟨e,h,uh⟩ := ih
        refine ⟨min e (P.band N), lt_min h ((P.pos N).trans_le (P.extends_base seed N)), ?_⟩
        intro k kN
        rcases Nat.lt_succ_iff.mp kN |>.eq_or_lt with eq | lt
        · exact eq ▸ min_le_right _ _
        · exact (min_le_left _ _).trans (uh k lt)
    obtain ⟨e,ep,small⟩ := init
    obtain ⟨t,x,tx,bad,within'⟩ := waves (min d e/2) (half_pos (lt_min pos ep))
    apply bad
    refine (image x).mpr ⟨t,(P.issued_iff t).mpr fun k => ?_,tx⟩
    have bound : min d e ≤ P.band k := by
      rcases lt_or_ge k N with early | later
      · exact (min_le_right _ _).trans (small k early)
      · exact (min_le_left _ _).trans (bounded k later)
    exact P.relax t k (by linarith [P.extends_base t k] :
      min d e/2 + P.base k/2 ≤ P.band k) (within' k)
  · intro tight' x
    constructor
    · intro good
      obtain ⟨t,_,tx,held⟩ := P.recover r x good
      exact ⟨t,held,tx⟩
    · rintro ⟨t,held,tx⟩
      by_contra bad
      obtain ⟨d,pos,tail⟩ := gap t x tx bad
      obtain ⟨N,late⟩ := eventually_atTop.1 tail
      obtain ⟨k,kn,h⟩ := tight' d pos N
      exact late k kn (P.relax t k h.le ((P.issued_iff _).mp held k))

end Schedule
end
end D0.Response
