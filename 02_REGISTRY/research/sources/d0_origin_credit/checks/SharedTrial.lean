import SharedFloor

/-!
One actual aggregate meter. The old input is still one ordinary
word test. Its service guarantee is relative to physical expenditure,
not to the limiting rate. No hypothetical second run is introduced.
-/
noncomputable section
namespace D0.Origin.SingleBill
open D0.ScenePrice D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N K w d i n : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone}

theorem stop (h : Scale p r k) (V : VerificationContract P) (old : retest x)
    (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    {a : Stream d Ω} {t : Dictionary d d} (full : OneReader.fits_all d z d t)
    {q : Blind.Port (a.send d)} {v : Ω} {S : Ω → ℕ → ℝ}
    (valid : Calendar.clean q t S N P v) (line : ∀ j, room x N w v j ≤ 2*S v j+1) :
    ∃ n > 0, x.priceAt v 0 (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted a z d ((a.send d).turn v j) := by
  let K := Calendar.width d
  let B (i : ℕ) := Calendar.timed N K S v i + (Batch.saved (Calendar.keep N K) (i+1):ℝ)
  have ok (s) : Knows (t s) := fun u => ⟨_,(full s).2.1 u⟩
  obtain ⟨n,miss⟩ := Calendar.direct V ok valid (T:=B) (fun _ => le_rfl)
  by_contra! all
  apply miss
  apply OneReader.load full
  intro i
  have fee := transfer h old hd fit v i
  have cap := line (Calendar.frame N K i)
  dsimp only at fee
  unfold B Calendar.timed
  unfold K at cap ⊢
  linarith [all (i+1) (Nat.succ_pos _)]

variable [MeasurableSpace Ω] {μ : Measure Ω} {H : HistoryBook μ z} {T U : Ω → Ω}

def audit (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol) (N w d : ℕ) :=
  let a := (H.frame d).send d
  ∃ t, OneReader.fits_all d z d t ∧ ∃ (q : Blind.Port a) (S : Ω → ℕ → ℝ),
    (∀ᵐ v ∂μ, Calendar.clean q t S N P v) ∧ ∀ᵐ v ∂μ, ∀ j, room x N w v j ≤ 2*S v j+1

def series (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (C : ℕ → Prop) (W F : ℕ → ℕ) :=
  ∀ N, C N →
    let d := Calendar.level N (W N) F
    0 < d → audit x H P N (W N+F d) d

theorem stops (h : Scale p r k) (V : VerificationContract P)
    (old : retest x) (hd : 0 < d) (fit : Calendar.fitsAt N w d)
    (pass : audit x H P N w d) :
    ∀ᵐ v ∂μ, ∃ n > 0, x.priceAt v 0 (Calendar.width d*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted (H.frame d) z d
        (((H.frame d).send d).turn v j) := by
  obtain ⟨t,full,q,S,valid,line⟩ := pass
  filter_upwards [valid,line] with v good available
  exact stop h V old hd fit full good available

/-- Same finite deadline against all alternatives. Its proof is
pathwise. The measure is used just to intersect countably many tests. -/
theorem cofinal (h : Scale p r k) (V : VerificationContract P) (old : retest x)
    (small : Calendar.scales C W) (live : series x H P C W F) :
    ∀ᵐ v ∂μ, ∀ M : ℕ, ∀ ε : ℝ, 0 < ε → ∃ n > M, ∀ b, makes x v 0 n b →
      x.priceAt v 0 n < b + ε*n := by
  choose N _ mem large using Calendar.expands small F
  let depth m := Calendar.level (N m) (W (N m)) F
  have pos (m) : 0 < depth m := Nat.zero_lt_of_lt (large m)
  have each : ∀ᵐ v ∂μ, ∀ m : ℕ, ∃ n > 0, x.priceAt v 0 (Calendar.width (depth m)*n) + 16/55 <
      2 * ∑ j ∈ Finset.range n, OneReader.posted (H.frame (depth m)) z (depth m)
        (((H.frame (depth m)).send (depth m)).turn v j) :=
    ae_all_iff.mpr fun m => stops h V old (pos m) (Calendar.chosen _ _ _ (pos m))
      (live _ (mem m) (pos m))
  filter_upwards [each] with v yes
  intro M ε free
  obtain ⟨j,big⟩ := exists_nat_gt (19/ε)
  let m := j+M
  let d := depth m
  have hd : 0 < d := pos m
  let K := Calendar.width d
  have after : m < K := (large m).trans_le (blocks hd hd)
  obtain ⟨n,more,hit⟩ := yes m
  have long : M < K*n := lt_of_lt_of_le (show M < K by unfold m at after; omega)
    (Nat.le_mul_of_pos_right K more)
  refine ⟨K*n,long,fun b possible => ?_⟩
  have low := (low h old v 0 (K*n)).trans_le (add_le_add_left (least possible) _)
  have ceiling := Finset.sum_le_sum (s:=Finset.range n) fun i _ =>
    Debit.ceiling_fee h hd hd (H.frame d) z (((H.frame d).send d).turn v i)
  rw [Finset.sum_const,Finset.card_range,nsmul_eq_mul] at ceiling
  have gain : (19:ℝ) < K*ε := (div_lt_iff₀ free).mp
    (big.trans (Nat.cast_lt.mpr (show j < K by unfold m at after; omega)))
  have one : (1:ℝ) ≤ n := by exact_mod_cast more
  change x.priceAt v 0 (K*n) + 16/55 < 2 * ∑ i ∈ Finset.range n,
    OneReader.posted (H.frame d) z d (((H.frame d).send d).turn v i) at hit
  change (∑ i ∈ Finset.range n, OneReader.posted (H.frame d) z d
    (((H.frame d).send d).turn v i)) ≤ (n:ℝ)*(k*K+79/10) at ceiling
  rw [Nat.cast_mul] at low ⊢
  linarith [mul_lt_mul_of_pos_right gain (Nat.cast_pos.mpr more)]

#print axioms D0.Origin.SingleBill.stop
#print axioms D0.Origin.SingleBill.stops
#print axioms D0.Origin.SingleBill.cofinal
end D0.Origin.SingleBill
