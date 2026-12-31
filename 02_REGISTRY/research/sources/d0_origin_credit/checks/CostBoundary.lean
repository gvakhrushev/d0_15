import NetPulse

/-!
Exact boundary for a class containing the two surcharge schedules.
A lack of efficiency is witnessed by the same clock and the same
instrument passing all prescribed scales on the original meter.
-/
noncomputable section
namespace D0.Origin.Debit
open D0.ScenePrice D0.Meter D0.Stationary D0.Far D0.Bias D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  [IsProbabilityMeasure μ] {ν : Measure R} {draw : R → List Bool}
  {z : Zone} {H : HistoryBook μ z} {P : VerificationProtocol} {Y : Ω → Ω}
  {p r k w : ℝ} {d L B u : ℕ} {C : ℕ → ℕ → Prop} {W : ℕ → ℕ → ℝ}

theorem pay (a : Pulse.Plan B Ω) (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) (ready : Blind.support ν draw)
    (hd : 0 < d) (hi : 0 < L) (period : 3*((d*steps L:ℕ):ℝ) ≤ B*(1+w:ℝ))
    (lo : u ≤ 3) (t : Dictionary d L) (known : ∀ s, Knows (t s)) :
    let b := (H.frame d).send L
    let slots := net (Pulse.line a h u) (d*steps L) w
    Blind.samples b t μ ν draw ∧ (Blind.monitor b t slots).sound t slots μ ν draw P := by
  intro b slots
  refine ⟨Blind.supply _ ready known,Blind.monitor_ok _ _ _ ν draw V known ?_⟩
  exact Blind.slack h _ (route _ L) (thin d L hd hi) _ known slots (funded a h period lo)

theorem survive (a : Pulse.Plan B Ω) (h : Scale p r k) (V : VerificationContract P)
    (thin : Supports H r) (ready : Blind.support ν draw)
    (hd : 0 < d) (hi : 0 < L) (period : 3*((d*steps L:ℕ):ℝ) ≤ B*(1+w:ℝ))
    (long : 3 ≤ B) (lo : u ≤ 3) : test (Pulse.line a h u) H P ν draw d L w := by
  let N := d*steps L
  let c := min w (N:ℝ)
  have allow : 3*((d*steps L:ℕ):ℝ) ≤ B*(1+c) := by
    have lb : (3:ℝ) ≤ B := by exact_mod_cast long
    unfold c N
    rw [← min_add_add_left,mul_min_of_nonneg _ _ (Nat.cast_nonneg _)]
    exact le_min period (by nlinarith [Nat.cast_nonneg (α:=ℝ) (d*steps L)])
  obtain ⟨t,full⟩ := OneReader.table h hd hi z
  obtain ⟨samples,sound⟩ := pay a h V thin ready hd hi allow lo t (fun s q => ⟨_,(full s).2.1 q⟩)
  refine ⟨t,full,samples,_,_,sound,ae_of_all _ fun y i => ?_⟩
  have cheap : c ≤ w := min_le_left _ _
  have lower : (5:ℝ) ≤ price Zone.a (d*steps L) := by
    exact_mod_cast five Zone.a (hi.trans_le (blocks hd hi))
  unfold net
  linarith [mul_le_mul_of_nonneg_right cheap (Nat.cast_nonneg (α:=ℝ) (i+1))]

variable [IsProbabilityMeasure ν]

theorem boundary (h : Scale p r k) (V : VerificationContract P) (thin : Supports H r)
    (ready : Blind.support ν draw) (pool : Scope.available h H Y) (nn : ∀ d L, 0 ≤ W d L) :
    dilutes C W ↔ ∀ s : Run device Ω, Instrument s H Y →
      passes s H P ν draw C W → Scope.efficient s μ Y := by
  constructor
  · exact fun small _ one live => (optimal h V one nn small live).2.1
  intro all
  by_contra small
  unfold dilutes at small
  push Not at small
  obtain ⟨n,upper⟩ := small
  obtain ⟨B,length,a,⟨one⟩⟩ := pool (3*n+3)
  have yes : Scope.efficient (Pulse.line a h 3) μ Y := by
    apply all _ one
    intro d L hd hi mem
    apply survive a h V thin ready hd hi _ (by omega) le_rfl
    have c : (3:ℝ)*n ≤ B := by exact_mod_cast (show 3*n ≤ B by omega)
    linarith [upper d L hd hi mem,mul_le_mul_of_nonneg_right c
      (show 0 ≤ 1 + W d L by linarith [nn d L])]
  obtain ⟨b,seen,saving,live⟩ := Pulse.discount h one.signal
  have eq := yes 0 B b seen (ae_of_all _ fun x => by linarith [saving x]) (ae_of_all _ live)
  obtain ⟨x,e⟩ := eq.exists
  change b x = rate _ _ _ x at e
  linarith [saving x]

#print axioms D0.Origin.Debit.pay
#print axioms D0.Origin.Debit.survive
#print axioms D0.Origin.Debit.boundary
end D0.Origin.Debit
