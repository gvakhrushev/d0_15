import D0PhiGoldenVerdict

/-!
A verification protocol whose whole state space is the set of all finite
nonempty golden histories. A line gets exactly ONE integer per history:
the total length of the actual receipts at the paid negative probe.
Not even the release number has to be supplied to the comparator.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.M1Test
open D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility
noncomputable section

def tally (x : Path) (k : ℕ) : ℕ :=
  ∑ t : Fin (copies k), (trace (transaction (inputAt x k) k (0,0,false) t)).1.length

theorem tally_raw (x : Path) (k : ℕ) :
    (tally x k : ℝ) = goldenRead x k (0,0,false) ∧
    tally x k = copies k + stamp x k := by
  obtain ⟨h,e⟩ := golden_charge x k 0 0 false
  have raw : (tally x k : ℝ) = goldenRead x k (0,0,false) :=
    (congrArg (fun n : ℕ => (n : ℝ)) h).trans e.symm
  exact ⟨raw,by exact_mod_cast raw.trans (golden_count x k)⟩

theorem ordered_tally (x y : Path) {k j : ℕ} (lt : k < j) : tally x k < tally y j := by
  have e : 2*copies k ≤ copies j := by
    rw [copies,copies,mul_comm,← pow_succ]
    exact Nat.pow_le_pow_right (by decide) (by unfold bits; omega)
  rw [(tally_raw x k).2,(tally_raw y j).2]
  have := stamp_lt x k
  omega

theorem tally_iff (x y : Path) (k j : ℕ) :
    tally x k = tally y j ↔ k = j ∧ front (k+1) x = front (k+1) y := by
  constructor
  · intro e
    have h : k = j := le_antisymm
      (le_of_not_gt (fun g => (ordered_tally y x g).ne e.symm))
      (le_of_not_gt (fun g => (ordered_tally x y g).ne e))
    subst j
    rw [(tally_raw x k).2,(tally_raw y k).2] at e
    exact ⟨rfl,(stamp_front _ _ _).mp (Nat.add_left_cancel e)⟩
  · rintro ⟨rfl,h⟩
    rw [(tally_raw x k).2,(tally_raw y k).2,(stamp_front _ _ k).mpr h]

theorem tally_keeps (x y : Path) (k j : ℕ) (e : tally x k = tally y j) (m : ℕ)
    (early : m ≤ k) : tally x m = tally y m := by
  obtain ⟨_,a⟩ := (tally_iff x y k j).mp e
  exact (tally_iff x y m m).mpr ⟨rfl,funext fun i => congrFun a ⟨i.val,by omega⟩⟩

abbrev Written := (k : ℕ) × Word (k+1)
def written (x : Path) (k : ℕ) : Written := ⟨k,front (k+1) x⟩
def singleCount (w : Written) : ℕ := tally (stretch w.2) w.1

theorem written_exact (x : Path) (k : ℕ) :
    singleCount (written x k) = tally x k :=
  (tally_iff _ _ k k).mpr ⟨rfl,back x le_rfl⟩

theorem single_injective : Function.Injective singleCount := by
  rintro ⟨k,u⟩ ⟨j,v⟩ e
  obtain ⟨rfl,h⟩ := (tally_iff (stretch u) (stretch v) k j).mp e
  have eq : u = v := by
    funext i
    simpa [front,stretch,i.isLt] using congrFun h i
  rw [eq]

def chargeProtocol (C : Type) : VerificationProtocol where
  State := Written
  Record := ℕ
  Line := Bool
  Catalogue := C
  record := singleCount
  compare _ _ a b := decide (a ≠ b)

theorem charge_verifies (C : Type) [Nonempty C] : VerificationContract (chargeProtocol C) where
  state_nontrivial := ⟨written plainPath 0,written plainPath 1,by
    intro h
    exact Nat.zero_ne_one (congrArg Sigma.fst h)⟩
  line_nontrivial := ⟨false,true,by change (false:Bool) ≠ true; decide⟩
  catalogue_nonempty := ‹Nonempty C›
  correct := by
    intro _ _ x y
    change decide (singleCount x ≠ singleCount y) = decide (x ≠ y)
    simp [single_injective.eq_iff]
    rfl

def countPair (x y : Written × Written) :=
  (decide (singleCount x.1 ≠ singleCount x.2),decide (singleCount y.1 ≠ singleCount y.2))

theorem independent_counts (x y z : Written × Written) :
    (countPair x y).1 = (countPair x z).1 ∧
    (countPair x y).2 = (countPair z y).2 ∧
    (countPair x y).1 = decide (x.1 ≠ x.2) ∧ (countPair x y).2 = decide (y.1 ≠ y.2) := by
  simp [countPair,single_injective.eq_iff]

/-- The record map is specified on every finite word, before the two
lines give their answers. Only an equality test on integer sums is used. -/
theorem paid_words_failure (C : Type) [Nonempty C] :
    VerificationContract (chargeProtocol C) ∧
    (∀ line, M1ClassAdmissible (verificationCatalogueSystem (chargeProtocol C)) line) ∧
    (∀ x k, (chargeProtocol C).record (written x k) = tally x k) ∧
    (∀ x k, (tally x k : ℝ) = goldenRead x k (0,0,false)) ∧
    (∀ k, ∃ x y, tally x k = tally y k ∧ dist (goldPrice x) (goldPrice y) = p^(k+1)) ∧
    (∀ x, goldenClock.issued x) ∧
    (∀ x, goldenClock.stationary x ↔ x = plainPath) ∧
    goldenClock.Admission ∧ goldenClock.Work ∧ ¬goldenClock.Limits ∧ ¬goldenClock.Conclusion := by
  refine ⟨charge_verifies C,m1_as_verifiability_necessity (charge_verifies C),
    written_exact,fun x k => (tally_raw x k).1,?_,golden_failure.2.2.2.2.2.2⟩
  intro k
  obtain ⟨x,y,eq,dist⟩ := (gold_diameter k).2
  exact ⟨x,y,(tally_iff _ _ k k).mpr ⟨rfl,(stamp_front _ _ _).mp eq⟩,dist⟩

end
end D0.PhiTest
