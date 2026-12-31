import TailBoundary

/-!
A control independent of SharpPrices. The reading of the actual
price fits on EVERY measured step, but genuine discounts for the
original task remain on a certified set of density 1/100.
-/
noncomputable section
namespace D0.Origin.Path
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Meter D0.Shared Filter Serial
open scoped Classical Topology

variable {p r k : ℝ} {i j n l d t M N c : ℕ} {s u : Zone}
  {y : ℕ → Vertex} {f : ℕ → ℕ} {F : ∀ d, D0.Bias.Stream d ℕ}
  {P : VerificationProtocol} {R : Type} {emit : R → List Bool} {work : Expenses ℕ}

open D0.Origin.SingleBill D0.Foundation.M1ClassAdmissibility

theorem favourable (h : Scale p r k) (u : Zone) :
    0 ≤ potential p r .a u := by
  cases u with
  | a => simp [potential]
  | b => linarith [(tariff_spacing h (s:=.a) (u:=.b) (by norm_num [size])).1]
  | c => linarith [(tariff_spacing h (s:=.a) (u:=.c) (by norm_num [size])).1]

theorem band_flat (h : Scale p r k) (start : (y 0).1 = .a) (choice : within_band k f)
    (edge : ∀ i, (y i).1 ≠ (y (i+1)).1) (i : ℕ) :
    highMark p r k y f i = 0 := by
  have kp := D0.Bias.strict h
  induction i with
  | zero => exact (drift_zero (any_choice h edge choice)).1
  | succ i ih =>
    rw [highMark,ih,max_eq_left]
    have paid : (f (i+1):ℝ) ≤ 2*k*(i+1:ℕ) :=
      (Nat.cast_le.mpr (choice (i+1)).2).trans (Nat.floor_le (by positivity))
    unfold height twiceInfo
    rw [start]
    linarith [favourable h (y (i+1)).1]

theorem tested_band (h : Scale p r k) (rec : Record F) (al : alignedAt F) (light : diffuse F r)
    (choice : within_band k f) :
    testedOn (account (any_choice h (legal rec) choice)) F := by
  have scales : aligned F := fun m => ⟨m+1,by omega,al _⟩
  have all : acceptsAll (account (any_choice h (legal rec) choice)) F :=
    fun {_} v {_} _ _ => band_passes h v rec light choice
  exact ⟨all,fun cost => probes h scales (all checks spell cost).2.2.2⟩

theorem everywhere_still_cheaper (h : Scale p r k) :
    VerificationContract archive ∧
    (∀ l, M1ClassAdmissible (verificationCatalogueSystem archive) l) ∧ supplies spell ∧
    ∃ F : ∀ d, D0.Bias.Stream d ℕ, ∃ rec : Record F,
    ∃ fund : Funded (routeOf F) (high k), testedOn (account fund) F ∧
      (∀ work i, fitsHere p fund rec archive spell work i) ∧
      (∀ i d, PaidWindow p r k fund i d) ∧
      Tendsto (mean (loose k)) atTop (𝓝 (1/100)) ∧
      (∀ i, low k (i+1) < high k (i+1) →
        testedOn (account (any_choice h (legal rec) (cut_choice k i))) F ∧
        cheaper (account fund) () i 1) ∧
      ∀ M, ∃ i ≥ M, ¬ (account fund).HasRun () i 1 := by
  obtain ⟨F,rec,al,light,start,_⟩ := begins_with h (z:=.a) (q:=0) ()
  let fund := any_choice h (legal rec) (top_choice k)
  have all := tested_band h rec al light (top_choice k)
  have good := band_flat h start (top_choice k) (legal rec)
  have fixed (i d) : stableSpan p r k (routeOf F) (high k) i d := (good (i+d)).trans (good i).symm
  have ok := extends_all Serial.internal.1
  refine ⟨checks,independent_lines,ok,F,rec,fund,all,fun work i => ?_,
    fun i d => (paid_criterion h fund i d).mpr (fixed _ _),fraction h,
    fun i yes => ⟨tested_band h rec al light (cut_choice k i),discount h (legal rec) i yes⟩,
    violations h (legal rec)⟩
  exact (fits_here_iff h fund rec checks ok (all.2 work) i).mpr (fixed _ _)

#print axioms D0.Origin.Path.favourable
#print axioms D0.Origin.Path.band_flat
#print axioms D0.Origin.Path.tested_band
#print axioms D0.Origin.Path.everywhere_still_cheaper
end D0.Origin.Path
