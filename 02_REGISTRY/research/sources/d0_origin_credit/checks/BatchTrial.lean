import BatchInput

/-!
If a tagged answer met every original deadline, remove the redundant
start marks. Even a decision based on a partial group can be reproduced
using a finite old input long enough to finish the group. The bound
uses the actual cumulative net allowance at that later deadline.
-/
noncomputable section
namespace D0.Origin.Batch
open D0.ScenePrice D0.Bias D0.JointTest D0.Origin.Blind D0.Far
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {d L : ℕ} {a : Shipping d L Ω} {q : Port a}
  {t : Dictionary d L} {slots : Ω → ℕ → ℝ} {keep : ℕ → Bool}

structure Schedule where
  keep : ℕ → Bool
  due : ℕ → ℕ
  later : ∀ i, i ≤ due i
  ordered : Monotone due

def covers (f : Schedule) (slots nominal : ℕ → ℝ) :=
  ∀ i, nominal (f.due i) ≤ slots i + (saved f.keep (f.due i+1):ℝ)

theorem compressed (y : Ω) (f : Schedule) {m : ℕ} {nominal : ℕ → ℝ}
    (access : covers f (slots y) nominal) (present : a.Replay t y (f.due m) nominal) :
    ∃ head : List Bool, Written head ∧ ∀ rest,
      run q f.keep t slots y (head ++ rest) (m+1) = some (q.direct y (m+1),rest) := by
  obtain ⟨w,sent⟩ := present
  let v := fun i => trim (f.keep i) (w i)
  have data (i : ℕ) (le : i ≤ f.due m) := short (sent i le).2 (f.keep i)
  have cost (i : ℕ) (le : i ≤ m) : ((tape v (i+1)).length:ℝ) ≤ slots y i := by
    have size : (tape v (f.due i+1)).length + saved f.keep (f.due i+1) =
        (tape w (f.due i+1)).length := by
      rw [tape_length,tape_length,saved,← Finset.sum_add_distrib]
      refine Finset.sum_congr rfl fun j mem => ?_
      exact (data j ((Nat.le_of_lt_succ (Finset.mem_range.mp mem)).trans (f.ordered le))).2.1
    obtain ⟨suffix,eq⟩ := tape_before v (Nat.succ_le_succ (f.later i))
    have cap := (sent _ (f.ordered le)).1
    rw [← size,eq,List.length_append,Nat.cast_add,Nat.cast_add] at cap
    linarith [access i,Nat.cast_nonneg (α:=ℝ) suffix.length]
  refine ⟨tape v (m+1),Blind.list _ _ (fun i lt => (data i (by have := f.later m; omega)).1),?_⟩
  exact feeds q f.keep t slots y v _ fun i lt =>
    ⟨cost i (by omega),(data i (by have := f.later m; omega)).2.2⟩

variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} [IsProbabilityMeasure ν] {draw : R → List Bool}
  {P : VerificationProtocol} {z : Zone} {H : HistoryBook μ z}
  {D : ProspectiveDynamics} {x : Run D Ω}

theorem rejects (V : VerificationContract P) (ready : support ν draw) (f : Schedule)
    (ok : sound q f.keep t slots μ ν draw P) {nominal : Ω → ℕ → ℝ}
    (access : ∀ᵐ y ∂μ, covers f (slots y) (nominal y)) :
    ∀ᵐ y ∂μ, ∃ n, ¬ a.Replay t y n (nominal y) := by
  obtain ⟨l,r,diff,accept,reject⟩ := ok
  obtain ⟨line,line',_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  filter_upwards [accept,Measure.ae_ae_of_ae_prod reject,access] with y fresh old cap
  obtain ⟨m,yes⟩ := fresh
  refine ⟨f.due m,fun possible => ?_⟩
  obtain ⟨head,valid,again⟩ := compressed (q:=q) y f cap possible
  obtain ⟨seed,⟨rest,eq⟩,law⟩ := Measure.exists_mem_of_measure_ne_zero_of_ae (ready _ valid)
    (ae_restrict_of_ae old)
  have read := again rest
  rw [← eq] at read
  have conflict := law m _ _ _ read (yes line cat) line' cat
  rw [V.correct,V.correct,decide_eq_true diff,decide_eq_false (by simp)] at conflict
  cases conflict

def nominal (x : Run D Ω) (N : ℕ) (y : Ω) (i : ℕ) :=
  x.priceAt y 0 (N*(i+2))-((price Zone.a N:ℝ)-2)

def test (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) (d L : ℕ) :=
  let a := (H.frame d).send L
  ∃ t, OneReader.fits_all d z L t ∧ ∃ (f : Schedule) (q : Port a) (slots : Ω → ℕ → ℝ),
    sound q f.keep t slots μ ν draw P ∧
      ∀ᵐ y ∂μ, covers f (slots y) (nominal x (d*steps L) y)

theorem convert (V : VerificationContract P) (ready : support ν draw)
    (ok : test x H P ν draw d L) : OneReader.trial x H P d L := by
  obtain ⟨t,full,f,q,slots,yes,access⟩ := ok
  have knows (s) : Knows (t s) := fun w => ⟨_,(full s).2.1 w⟩
  obtain ⟨trial,eq⟩ := ((H.frame d).send L).makes t knows _ V (rejects V ready f yes access)
  refine ⟨t,full,trial,?_⟩
  rw [eq]
  exact ae_of_all _ fun y i => by unfold nominal; apply le_of_eq; ring

theorem series (V : VerificationContract P) (ready : support ν draw)
    (ok : ∀ n, ∃ d L, n < d ∧ n < L ∧ test x H P ν draw d L) : OneReader.program x H P := by
  intro n
  obtain ⟨d,L,hd,hi,yes⟩ := ok n
  exact ⟨d,L,hd,hi,convert V ready yes⟩

#print axioms D0.Origin.Batch.compressed
#print axioms D0.Origin.Batch.rejects
#print axioms D0.Origin.Batch.convert
#print axioms D0.Origin.Batch.series
end D0.Origin.Batch
