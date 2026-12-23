import D0PhiScalar
import D0PhiWitness

/-!
The exact place where correctness can be invoked. A comparison of a
single pair of states is independent of how the verifiers implement it.
The post-assignment tests also have a verification contract, even when
their physical subjects differ. Nothing about the rate of the new test
is inferred from absence of an external catalogue alone.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
open D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility
noncomputable section
open scoped Classical

variable {n : ℕ}

def output (f : ℕ → Prop) (c : Bool) (w : Word n) :=
  if c then f (walk n w) else f (plain w)

/-- This is an application hypothesis about what the actual result
measures. The old pair may depend on the entire word w. -/
def oldSubject (P : VerificationProtocol) (n : ℕ) (f : ℕ → Prop) : Prop :=
  ∀ w : Word n, ∃ x y : P.State, ∀ c : Bool, ∃ (i : P.Line) (j : P.Catalogue),
    (P.compare i j (P.record x) (P.record y) = true ↔ output f c w)

theorem agreement_by_contradiction {P : VerificationProtocol} (v : VerificationContract P)
    {f : ℕ → Prop} (same : oldSubject P n f) : swapMass n f = 0 := by
  apply (swap_zero n f).mpr
  intro w
  obtain ⟨x,y,h⟩ := same w
  obtain ⟨i,a,old⟩ := h false
  obtain ⟨j,b,again⟩ := h true
  rw [v.correct] at old again
  by_contra bad
  exact bad (old.symm.trans again)

/-- The supplied application is exactly the interpretation of the
same answer on the two settings. All coordinates of the original
stage are retained. -/
theorem from_old_subject {P : VerificationProtocol} (v : VerificationContract P)
    {F : Family} {A V : ℝ} {J : ℕ} {l : Log}
    {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)
    (sep : separates l) (t : F.Tape)
    (same : ∀ k, oldSubject P (2*pairs l (J+k)) (result s t k)) :
    (compared s).issued t ∧ F.stationary t := by
  have eq := (one_exchange s t).mp (fun k => agreement_by_contradiction v (same k))
  refine ⟨eq,reproducible s sep t ?_⟩
  have h : ∀ k, conflict s t k = 0 := eq
  rw [funext h]
  exact tendsto_const_nhds

abbrev Marked (n : ℕ) := Bool × Word n × Bool

/-- The holder retains the executed assignments and a one-bit signal,
with the control. The supplied original word can be reconstructed. -/
def receipt (x : Marked n) : Marked n :=
  (x.1,if x.1 then assign _ x.2.1 else x.2.1,x.2.2)

theorem recoverable : Function.Injective (@receipt n) := by
  rintro ⟨a,w,u⟩ ⟨b,v,z⟩ h
  have same : a = b := congrArg Prod.fst h
  subst b
  cases a <;> simp [receipt,(assign_bijective n).1.eq_iff] at h ⊢ <;> exact h

def registered (n : ℕ) : VerificationProtocol where
  State := Marked n
  Record := Marked n
  Line := Bool
  Catalogue := Bool
  record := receipt
  compare i _ x y := if i then decide (x ≠ y) else decide (y ≠ x)

theorem register_ok (n : ℕ) : VerificationContract (registered n) where
  state_nontrivial := ⟨(false,(fun _ => false),false),(true,(fun _ => false),false),
    fun eq => Bool.false_ne_true (congrArg (fun u : Marked n => u.1) eq)⟩
  line_nontrivial := ⟨false,true,Bool.false_ne_true⟩
  catalogue_nonempty := ⟨false⟩
  correct := by
    intro i _ x y
    change Bool at i
    change Marked n at x y
    cases i <;> simp [registered,recoverable.eq_iff,ne_comm]

def actual (f : ℕ → Prop) (c : Bool) (w : Word n) : Marked n :=
  (c,w,decide (f (plain (if c then assign _ w else w))))

theorem both_truthful (f : ℕ → Prop) (w : Word n) (c i j : Bool) :
    (registered n).compare i j (receipt (c,w,false)) (receipt (actual f c w)) = true ↔
      output f c w := by
  change (registered n).compare i j ((registered n).record (c,w,false))
    ((registered n).record (actual f c w)) = true ↔ _
  rw [(register_ok n).correct]
  change decide ((c,w,false) ≠ actual f c w) = true ↔ output f c w
  cases c <;> simp [actual,output,actual_walk]

/-- The very same records separate every pair of infinite words,
even at a fixed choice of controller. -/
theorem registered_separates (c : Bool) (f : ℕ → ℕ → Prop) (x y : Path)
    (e : ∀ n, receipt (actual (f n) c (front (2*n) x)) =
      receipt (actual (f n) c (front (2*n) y))) : x = y := by
  funext i
  have hit := recoverable (e (i+1))
  have same : front (2*(i+1)) x = front (2*(i+1)) y :=
    congrArg (fun u : Marked _ => u.2.1) hit
  exact congrFun same ⟨i,by omega⟩

theorem different_subjects {P : VerificationProtocol} (v : VerificationContract P)
    (n : ℕ) (h : 5 ≤ n) : ¬ oldSubject P (2*n) (untilStep 4) := by
  intro claim
  obtain ⟨w,big,full⟩ := witnesses n 5 h
  have bad := ((swap_zero _ _).mp (agreement_by_contradiction v claim) w).mpr
    (by simp [untilStep,big])
  rw [untilStep,plain,full] at bad
  revert bad
  decide

/-- There is no defect of M1, word recovery, or the two comparisons.
Yet the raw discrepancy for the finite cutoff of the scalar example
tends to 2 p³ (1 - p⁹), strictly above 2 p⁵. -/
theorem registered_counterexample :
    separates readAll ∧
    (∀ n, VerificationContract (registered (2*n)) ∧
      ∀ i, M1ClassAdmissible (verificationCatalogueSystem (registered (2*n))) i) ∧
    (∀ n (w : Word (2*n)) (c i j : Bool),
      (registered (2*n)).compare i j (receipt (c,w,false))
        (receipt (actual (untilStep 4) c w)) = true ↔ output (untilStep 4) c w) ∧
    Tendsto (fun n => swapMass (2*n) (untilStep 4)) atTop (𝓝 (2*p^3*(1-p^9))) ∧
    2*p^5 < 2*p^3*(1-p^9) := by
  refine ⟨read_all,fun n => ⟨register_ok _,m1_as_verifiability_necessity (register_ok _)⟩,
    fun _ _ _ _ _ => both_truthful _ _ _ _ _,exchange_value 4,?_⟩
  have pos := p_pos
  have e : p^9 < p := by
    exact lt_of_le_of_lt (pow_le_pow_of_le_one pos.le p_bounds.2.le (by decide : (2:ℕ) ≤ 9))
      (by nlinarith [p_bounds.1,split])
  calc
    _ = 2*p^3*p^2 := by ring
    _ < _ := mul_lt_mul_of_pos_left (by linarith [split]) (by positivity)

end
end D0.PhiTest
