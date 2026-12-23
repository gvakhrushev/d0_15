import D0PhiTransport
import D0PhiReceipt

/-!
Resolution of a specified observable, not of a chosen list of addresses.
The theorem requires no separation of empirically irrelevant histories.
An observable which can be read exactly need not be a veto.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
open D0.M1Test D0.Foundation.VerifiabilityNecessity D0.Foundation.M1ClassAdmissibility
noncomputable section

variable {Y : Type} [MetricSpace Y]

def resolved (l : Log) (q : Path → Y) :=
  ∀ ε : ℝ, 0 < ε → ∀ᶠ k in atTop,
    ∀ x y, seen l k x = seen l k y → dist (q x) (q y) < ε

def distinguishes (l : Log) (q : Path → Y) :=
  ∀ x y, (∀ k, seen l k x = seen l k y) → q x = q y

theorem stage_continuous (l : Log) (k : ℕ) : Continuous (seen l k) :=
  (continuous_of_discreteTopology (f := l.read k)).comp (front_continuous _)

/-- Necessity AND sufficiency for unbounded observational resolution.
One common record per stage. Pointwise limits need not be continuous. -/
theorem resolution_iff (l : Log) (q : Path → Y) :
    resolved l q ↔ Continuous q ∧ distinguishes l q := by
  constructor
  · intro h
    constructor
    · rw [continuous_iff_continuousAt]
      intro x
      apply Metric.tendsto_nhds.2
      intro ε ep
      obtain ⟨k,hk⟩ := (h ε ep).exists
      have same : ∀ᶠ y in 𝓝 x, seen l k y = seen l k x :=
        (stage_continuous l k).continuousAt.eventually
          (show ∀ᶠ u in 𝓝 (seen l k x), u = seen l k x by simp [nhds_discrete])
      exact same.mono fun y e => hk y x e
    · intro x y e
      by_contra bad
      have pos := dist_pos.mpr bad
      obtain ⟨k,hk⟩ := (h _ pos).exists
      exact (lt_irrefl _) (hk x y (e k))
  · rintro ⟨c,h⟩ ε ep
    let bad := {z : Path × Path | ε ≤ dist (q z.1) (q z.2)}
    have compact : IsCompact bad :=
      (isClosed_le continuous_const ((c.comp continuous_fst).dist (c.comp continuous_snd))).isCompact
    let good (k : ℕ) := {z : Path × Path | seen l k z.1 ≠ seen l k z.2}
    have op (k : ℕ) : IsOpen (good k) :=
      (isClosed_eq ((stage_continuous l k).comp continuous_fst)
        ((stage_continuous l k).comp continuous_snd)).isOpen_compl
    have cover : bad ⊆ ⋃ k, good k := by
      intro z g
      refine Set.mem_iUnion.mpr ?_
      by_contra e
      have eq : q z.1 = q z.2 := h _ _ fun k => by
        by_contra ne
        exact e ⟨k,ne⟩
      change ε ≤ dist (q z.1) (q z.2) at g
      exact (not_lt.mpr g) (by rw [eq,dist_self]; exact ep)
    have mono : Monotone good :=
      fun _ _ ij z g e => g (old l ij z.1 z.2 e)
    obtain ⟨k,hk⟩ := compact.elim_directed_cover good op cover mono.directed_le
    filter_upwards [eventually_ge_atTop k] with j hj
    intro x y e
    exact lt_of_not_ge fun b => hk (show (x,y) ∈ bad from b) (old l hj x y e)

/-- It suffices for each finite receipt to give a number tending to the
right quantity along each history, provided the final quantity is continuous.
No uniform accuracy of those particular numerical approximants is claimed. -/
theorem observed_limit (l : Log) (q : Path → Y) (c : Continuous q)
    (u : ∀ k, Fin (l.size k+1) → Y)
    (truth : ∀ x, Tendsto (fun k => u k (seen l k x)) atTop (𝓝 (q x))) :
    resolved l q := by
  refine (resolution_iff _ _).mpr ⟨c,fun x y h => ?_⟩
  exact tendsto_nhds_unique ((truth x).congr (fun k => congrArg (u k) (h k))) (truth y)

/-- This actual reading is a signed difference of the old pulse counts.
It determines the entire normalized covector on every copy, not just
a pass/fail bit of the terminal switch. -/
def profile (x : Path) : Pair := (x 0,x 1)
def paidAnswer (x : Path) := amount wide (profile x)

theorem old_cost_exact (k : ℕ) (x : Path) :
    (detection (profile x) k (0,0,true) - detection (profile x) k (0,0,false)) /
      (copies k : ℝ) = paidAnswer x ∧
    (expanded (profile x) k).normalized =
      (component (paidAnswer x)).comp (D0.M1Test.project k) := by
  refine ⟨?_,(same_density _ _).trans (normalized _ _ _)⟩
  rw [all_pulses,all_pulses,(ledger_eq k _ _ true).1,(ledger_eq k _ _ false).1]
  have pos : 0 < (copies k : ℝ) := by exact_mod_cast copies_positive k
  rw [Nat.cast_mul,Nat.cast_mul,← sub_mul,mul_div_cancel_right₀ _ pos.ne']
  rfl

theorem exact_on_records (k : ℕ) (x y : Path) (e : seen readAll k x = seen readAll k y) :
    paidAnswer x = paidAnswer y := by
  have h : front (bits k) x = front (bits k) y :=
    (tag_bijective k).1 (Fin.castSucc_injective _ e)
  have h0 : x 0 = y 0 := congrFun h ⟨0,by unfold bits; omega⟩
  have h1 : x 1 = y 1 := congrFun h ⟨1,by unfold bits; omega⟩
  simp [paidAnswer,profile,h0,h1]

/-- An explicit failure of the proposed implication even after
granting perfect accuracy of the paid answer as an extra premise. -/
theorem perfect_is_not_zero :
    VerificationContract protocol ∧
    (∀ line, M1ClassAdmissible (verificationCatalogueSystem protocol) line) ∧
    separates readAll ∧ resolved readAll paidAnswer ∧
    openClock.Admission ∧ openClock.Work ∧
    (∃ x : Path, openClock.issued (profile x) ∧ paidAnswer x = -1 ∧
       ¬ openClock.stationary (profile x)) ∧ ¬openClock.Conclusion := by
  have accurate : resolved readAll paidAnswer := fun _ e => Eventually.of_forall
    fun k x y eq => by rw [exact_on_records k x y eq,dist_self]; exact e
  let x : Path := fun i => decide (i = 1)
  have pair : profile x = (false,true) := rfl
  refine ⟨valid,m1_as_verifiability_necessity valid,read_all,accurate,actual_open,
    full_bill,⟨x,?_,?_,?_⟩,still_open.2.2.2⟩
  · rw [pair]
    change deliver wide (false,true) = true
    decide
  · rw [paidAnswer,pair]
    norm_num [amount,contrast,ticks,wide,flag]
  · rw [pair]
    exact not_moving

end
end D0.PhiTest
