import ScaleBoundary

/-!
Keep the real processing debit at every cumulative deadline. The budget
for the old input is net of all actual operations. A debit is an upper
bound relative to that budget. No extra credit goes to the execution.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open D0.Origin.OneReader MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {P : VerificationProtocol} {D : ProspectiveDynamics}
  {x : Run D Ω} {Y : Ω → Ω} {p r k w : ℝ} {d L : ℕ}

def test (x : Run D Ω) (H : HistoryBook μ z) (P : VerificationProtocol)
    (ν : Measure R) (draw : R → List Bool) (d L : ℕ) (w : ℝ) :=
  let a := (H.frame d).send L
  ∃ t, fits_all d z L t ∧ Blind.samples a t μ ν draw ∧
    ∃ (slots : Ω → ℕ → ℝ) (q : Blind.Port a), q.sound t slots μ ν draw P ∧
      ∀ᵐ u ∂μ, ∀ i : ℕ, x.priceAt u 0 (d*steps L*(i+2)) ≤
        slots u i + ((price Zone.a (d*steps L):ℝ)-2) + w*(i+1:ℕ)

theorem free : test x H P ν draw d L 0 ↔ Blind.test x H P ν draw d L := by
  simp only [test,Blind.test,zero_mul,add_zero]

def tariff (a : Stream d Ω) (z : Zone) (L : ℕ) (w : ℝ) (y : Ω) := posted a z L y + w

omit [MeasurableSpace Ω] in
theorem ceiling_fee (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (a : Stream d Ω) (z : Zone) (y : Ω) : posted a z L y ≤ k*(d*steps L:ℕ)+79/10 := by
  have bound : OneReader.fee z L (a.collect (steps L) y) ≤ ceiling d L (a.loc y) + 2 := by
    unfold OneReader.fee; split <;> omega
  have cap : posted a z L y ≤ (ceiling d L (a.loc y):ℝ)+2 := by
    unfold posted; exact_mod_cast bound
  unfold ceiling at cap
  push_cast at cap
  linarith [(strict_gap h (a.loc y) _ (hi.trans_le (blocks hd hi))).1]

variable [IsProbabilityMeasure ν]

theorem shortfall (h : Scale p r k) (V : VerificationContract P)
    (old : x.Replay) (hd : 0 < d) (hi : 0 < L) (ok : test x H P ν draw d L w) :
    let a := (H.frame d).send L
    ∀ᵐ y ∂μ, ∃ n > 0, x.priceAt y 0 (d*steps L*n) + 1/2 <
      ∑ j ∈ Finset.range n, tariff (H.frame d) z L w (a.turn y j) := by
  obtain ⟨t,full,ready,slots,q,yes,cut⟩ := ok
  let N := d*steps L
  have big := hi.trans_le (blocks hd hi)
  intro a
  filter_upwards [Blind.exposed V ready yes,cut] with y fail budget
  obtain ⟨n,no⟩ := fail
  by_contra! all
  apply no
  apply load full
  intro j
  have cost := all (j+1) (by omega)
  simp only [tariff,Finset.sum_add_distrib,Finset.sum_const,Finset.card_range,nsmul_eq_mul] at cost
  have low := (Work.quoted_margin h old (N*(j+1)) big y).trans_le
    (add_le_add_left (x.covers y (N*(j+1)) N) _)
  have paid := budget j
  rw [show d*steps L*(j+2)=N*(j+1)+N by unfold N; ring,x.chain,zero_add] at paid
  unfold N at low paid
  dsimp only [a] at cost
  linarith [(strict_gap h Zone.a _ big).1]

/-- No stationarity, integrability, common shift or law of names is
needed for the first expensive-stop contradiction. -/
theorem event (h : Scale p r k) (V : VerificationContract P)
    (old : x.Replay) (hd : 0 < d) (hi : 0 < L) (ok : test x H P ν draw d L w) :
    ∀ᵐ y ∂μ, ∃ n > 0, x.priceAt y 0 (d*steps L*n) + 1/2 <
      (k*(d*steps L:ℕ)+79/10+w)*n := by
  filter_upwards [shortfall h V old hd hi ok] with y stop
  obtain ⟨n,pos,b⟩ := stop
  refine ⟨n,pos,b.trans_le ?_⟩
  let a := (H.frame d).send L
  have high := Finset.sum_le_sum (s:=Finset.range n) fun j _ =>
    add_le_add_left (ceiling_fee h hd hi (H.frame d) z (a.turn y j)) w
  simpa only [tariff,Finset.sum_const,Finset.card_range,nsmul_eq_mul,mul_comm] using high

variable [IsProbabilityMeasure μ]

theorem loss (h : Scale p r k) (V : VerificationContract P)
    (one : Instrument x H Y) (hd : 0 < d) (hi : 0 < L) (ok : test x H P ν draw d L w) :
    Integrable (starting x) μ ∧ k ≤ (∫ y, starting x y ∂μ) ∧
    (d*steps L:ℕ) * ((∫ y, starting x y ∂μ) - k) +
      L * μ.real (OneReader.reduced (H.frame d) z L) ≤ 79/10 + w := by
  have t : ((H.frame d).send L).T = Y^[d*steps L] := by
    unfold Stream.send
    simp only [one.time,Function.iterate_mul]
  have i := OneReader.integrable h hd hi (H.visible d) z
  have c : Integrable (tariff (H.frame d) z L w) μ := i.add (integrable_const w)
  have stop : ∀ᵐ y ∂μ, ∃ n > 0, x.priceAt y 0 (d*steps L*n) + 1/2 <
      chunk (Y^[d*steps L]) (delayed (H.frame d) (tariff (H.frame d) z L w) L) n y := by
    rw [← t]
    simp only [chunk,strip]
    exact shortfall h V one.signal.tests hd hi ok
  obtain ⟨cost,low,high⟩ := by_stops h one.signal (one.time d) hd hi stop c
  unfold tariff at high
  rw [integral_add i (integrable_const w),integral_const,probReal_univ,one_smul] at high
  refine ⟨cost,low,?_⟩
  linarith [OneReader.receipt h hd hi z (H.visible d)]

#print axioms D0.Origin.Debit.free
#print axioms D0.Origin.Debit.ceiling_fee
#print axioms D0.Origin.Debit.shortfall
#print axioms D0.Origin.Debit.event
#print axioms D0.Origin.Debit.loss
end D0.Origin.Debit
