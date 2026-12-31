import BatchMeter

/-!
One mark and one physical deadline for m consecutive packets. Recover
the complete continuation law by a fixed finite choice of m for each
tested reader. In particular, sublinear processing costs per batch
can be covered without positing a zero-cost checker.
-/
noncomputable section
namespace D0.Origin.Batch
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition D0.Origin.Blind
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

def mark (m i : ℕ) := decide (i%m = 0)

theorem erased {m : ℕ} (pos : 0 < m) (n : ℕ) : saved (mark m) (m*n) = 2*(m-1)*n := by
  induction n with
  | zero => simp [saved]
  | succ n ih =>
    rw [Nat.mul_succ,saved,Finset.sum_range_add]
    unfold saved at ih
    rw [ih,Nat.mul_succ]
    congr 1
    have eq (i : ℕ) (hi : i < m) : missing (mark m (m*n+i)) = if i=0 then 0 else 2 := by
      simp [missing,mark,Nat.mod_eq_of_lt hi]
    rw [Finset.sum_congr (s₂:=Finset.range m) rfl
      (fun i mem => eq i (Finset.mem_range.mp mem))]
    obtain ⟨k,rfl⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
    rw [Finset.sum_range_succ']
    simp [Nat.mul_comm]

def batch (m : ℕ) (pos : 0 < m) : Schedule where
  keep := mark m
  due i := m*(i/m) + (m-1)
  later i := by have := Nat.div_add_mod i m; have := Nat.mod_lt i pos; omega
  ordered _ _ le := Nat.add_le_add_right (Nat.mul_le_mul_left _ (Nat.div_le_div_right le)) _

theorem delay {m : ℕ} (pos : 0 < m) (i : ℕ) : (batch m pos).due i ≤ i+(m-1) :=
  Nat.add_le_add_right (Nat.mul_div_le i m) _

theorem length {m : ℕ} (pos : 0 < m) (i : ℕ) : (batch m pos).due i + 1 = m*(i/m+1) := by
  simp only [batch,Nat.mul_succ]
  omega

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} {draw : R → List Bool} {P : VerificationProtocol}
  {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω} {Y Z : Ω → Ω}
  {d L m : ℕ} {z : Zone} {H : HistoryBook μ z} {p r k : ℝ}

/-- The real total by group j includes the two opened packets just
once. j+1 batches are observed. A partial prefix is tested at the same
deadline as the rest of its group. -/
def grouped (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) (d L m : ℕ) (w : ℝ) :=
  let a := (H.frame d).send L
  ∃ t, OneReader.fits_all d z L t ∧ ∃ (q : Port a) (room : Ω → ℕ → ℝ),
    sound q (mark m) t (fun y i => room y (i/m)) μ ν draw P ∧
      ∀ᵐ y ∂μ, ∀ j : ℕ, x.priceAt y 0 (d*steps L*(m*(j+1)+1)) ≤
        room y j + ((price Zone.a (d*steps L):ℝ)-2) + w*(j+1:ℕ)

theorem funded {w : ℝ} (pos : 0 < m) (net : w ≤ 2*((m-1:ℕ):ℝ))
    (ok : grouped x H P ν draw d L m w) : Batch.test x H P ν draw d L := by
  obtain ⟨t,full,q,room,yes,access⟩ := ok
  refine ⟨t,full,batch m pos,q,_,yes,?_⟩
  filter_upwards [access] with y openAt
  intro i
  unfold nominal
  rw [show (batch m pos).due i+2=m*(i/m+1)+1 by rw [← length pos i],length pos i]
  change _ ≤ room y (i/m) + (saved (mark m) (m*(i/m+1)):ℝ)
  rw [erased pos,Nat.cast_mul,Nat.cast_mul,Nat.cast_ofNat]
  linarith [openAt (i/m),mul_le_mul_of_nonneg_right net (Nat.cast_nonneg (α:=ℝ) (i/m+1))]

def tests (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) :=
  ∀ n, ∃ d L, n < d ∧ n < L ∧ ∃ m, 0 < m ∧ ∃ w : ℝ, w ≤ 2*((m-1:ℕ):ℝ) ∧
    grouped x H P ν draw d L m w

variable [IsProbabilityMeasure ν]

theorem actual (V : VerificationContract P) (ready : support ν draw)
    (done : tests x H P ν draw) : OneReader.program x H P := by
  apply Batch.series V ready
  intro n
  obtain ⟨d,L,hd,hl,m,pos,w,net,ok⟩ := done n
  exact ⟨d,L,hd,hl,funded pos net ok⟩

variable [IsProbabilityMeasure μ]

theorem continuation (h : Scale p r k) (V : VerificationContract P) (ready : support ν draw)
    (one : Instrument x H Y) (l : tests x H P ν draw)
    (two : Instrument y H Z) (g : tests y H P ν draw)
    (active : 0 < μ.real ((H.frame 0).atZone z)) :
    (∀ i d, IsLeast (achievableMeans x μ Y i d) (∫ a, rate x i d a ∂μ)) ∧
    (∀ i d, IsLeast (achievableMeans y μ Z i d) (∫ a, rate y i d a ∂μ)) ∧
    (∀ᵐ a ∂μ, a ∈ (H.frame 0).atZone z → Sequence.history one two p r k a) ∧
    (∃ a, a ∈ (H.frame 0).atZone z ∧ Sequence.history one two p r k a) := by
  have left := actual V ready l
  have right := OneReader.probes h two (actual V ready g)
  exact ⟨fun i d => (best h V one.signal (OneReader.probes h one left) i d).2,
    fun i d => (best h V two.signal right i d).2,
    Sequence.continuation h V one (.inr left) two right active⟩

#print axioms D0.Origin.Batch.erased
#print axioms D0.Origin.Batch.delay
#print axioms D0.Origin.Batch.length
#print axioms D0.Origin.Batch.funded
#print axioms D0.Origin.Batch.actual
#print axioms D0.Origin.Batch.continuation
end D0.Origin.Batch
