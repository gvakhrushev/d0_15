import CalendarAudit

/-!
One preparation. No stationarity, measure, limit distribution, ergodicity
or random calibration tape. At one physical deadline a finite comparison
forces the observed cost near *every* competing cost for the same order.
-/
noncomputable section
namespace D0.Origin.Calendar
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω} {v : Ω}
  {p r k : ℝ} {N w d : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ}
  {P : VerificationProtocol} {z : Zone}

def checks (x : Run D Ω) (v : Ω) (P : VerificationProtocol)
    (z : Zone) (N w d : ℕ) :=
  ∃ (a : Stream d Ω) (t : Dictionary d d), OneReader.fits_all d z d t ∧
    ∃ (q : Blind.Port (a.send d)) (S : Ω → ℕ → ℝ),
      clean q t S N P v ∧ ∀ i, room x N w v i ≤ S v i

theorem stop (h : Scale p r k) (V : VerificationContract P) (old : x.Replay)
    (hd : 0 < d) (fit : fitsAt N w d) (yes : checks x v P z N w d) :
    ∃ n > 0, x.priceAt v 0 (width d*n) + 1/2 < (k*width d+79/10)*n := by
  obtain ⟨a,t,full,q,S,good,room⟩ := yes
  have ok (s) : Knows (t s) := fun u => ⟨_,(full s).2.1 u⟩
  have access (i) : Batch.nominal x (width d) v i ≤ timed N (width d) S v i +
      (Batch.saved (keep N (width d)) (i+1):ℝ) :=
    (earlier h old hd fit v i).trans (add_le_add_left (sub_le_sub (room _) le_rfl) _)
  obtain ⟨n,miss⟩ := direct V ok good access
  by_contra! all
  apply miss
  apply OneReader.load full
  intro i
  have cap := Finset.sum_le_sum (s:=Finset.range (i+1)) fun j _ =>
    Debit.ceiling_fee h hd hd a z ((a.send d).turn v j)
  rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul,mul_comm] at cap
  have low := (Work.quoted_margin h old (width d*(i+1)) (width_pos hd) v).trans_le
    (add_le_add_left (x.covers v (width d*(i+1)) (width d)) _)
  have spent := all (i+1) (by omega)
  unfold Batch.nominal
  rw [show width d*(i+2)=width d*(i+1)+width d by ring,x.chain,zero_add]
  rw [show d*steps d = width d by rfl] at cap
  linarith [(strict_gap h Zone.a _ (width_pos hd)).1]

def inspections (x : Run D Ω) (v : Ω) (P : VerificationProtocol)
    (z : Zone) (C : ℕ → Prop) (W F : ℕ → ℕ) :=
  ∀ N, C N →
    let d := level N (W N) F
    0 < d → checks x v P z N (W N+F d) d

theorem pointwise (h : Scale p r k) (V : VerificationContract P) (old : x.Replay)
    (small : scales C W) (live : inspections x v P z C W F) (M : ℕ) {ε : ℝ} (pos : 0 < ε) :
    ∃ n > M, ∀ b, makes x v 0 n b → x.priceAt v 0 n < b + ε*n := by
  obtain ⟨j,large⟩ := exists_nat_gt (10/ε)
  obtain ⟨N,_,mem,deep⟩ := expands small F (j+M)
  let d := level N (W N) F
  have hi : 0 < d := Nat.lt_of_le_of_lt (Nat.zero_le _) deep
  have clock := (show j+M < d from deep).trans_le (blocks hi hi)
  change j+M < width d at clock
  obtain ⟨n,more,fee⟩ := stop h V old hi (chosen N (W N) F hi) (live N mem hi)
  have longer : M < width d*n := (show M < width d by omega).trans_le
    (Nat.le_mul_of_pos_right _ more)
  refine ⟨_,longer,fun b yes => ?_⟩
  have low := Competition.floor h old (Nat.lt_of_le_of_lt (Nat.zero_le _) longer) yes
  have gain : 10 < ε*width d := by
    rw [mul_comm]
    exact (div_lt_iff₀ pos).mp (large.trans (Nat.cast_lt.mpr (by omega)))
  have big := mul_lt_mul_of_pos_right gain (show (0:ℝ) < n by positivity)
  have last : (1:ℝ) ≤ n := by exact_mod_cast more
  unfold d at *
  rw [Nat.cast_mul] at low ⊢
  linarith

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z}

theorem measured (live : series x H P C W F) : ∀ᵐ v ∂μ, inspections x v P z C W F := by
  apply ae_all_iff.mpr
  intro N
  by_cases mem : C N
  · by_cases hd : 0 < level N (W N) F
    · obtain ⟨t,full,q,S,good,room⟩ := live N mem hd
      filter_upwards [good,room] with v valid access
      exact fun _ _ => ⟨_,t,full,q,S,valid,access⟩
    exact ae_of_all _ fun _ _ pos => False.elim (hd pos)
  exact ae_of_all _ fun _ yes => False.elim (mem yes)

#print axioms D0.Origin.Calendar.stop
#print axioms D0.Origin.Calendar.pointwise
#print axioms D0.Origin.Calendar.measured
end D0.Origin.Calendar
