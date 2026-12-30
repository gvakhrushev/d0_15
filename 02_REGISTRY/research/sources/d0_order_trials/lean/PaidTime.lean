import PriceSignal

/-!
One admitted old program has actual slots, after preparing, parsing
and reproducing the printed record. The allowed loss may grow up to
one packet minus two. This removes the clock upper bound as a premise.
-/
noncomputable section
namespace D0.Bias
open D0.Stationary D0.Far D0.Foundation.EndogenousActionQuantum
open D0.Foundation.VerifiabilityNecessity MeasureTheory Filter

variable {Ω : Type} {D : ProspectiveDynamics} {p r k : ℝ} {d L : ℕ}
  {Y : Ω → Ω} {s : Run D Ω} {b : Stream d Ω} {f : Feature d}

def chunk (Y : Ω → Ω) (w : Ω → ℝ) (N : ℕ) (y : Ω) :=
  ∑ j ∈ Finset.range N, w (Y^[j] y)

theorem concatenate (w : Ω → ℝ) (N i : ℕ) (y : Ω) :
    ∑ j ∈ Finset.range i, chunk Y w N ((Y^[N])^[j] y) = chunk Y w (N*i) y := by
  induction i with
  | zero => simp [chunk]
  | succ i ih =>
    rw [Finset.sum_range_succ, ih, Nat.mul_succ]
    unfold chunk
    rw [Finset.sum_range_add,← Function.iterate_mul]
    congr 1
    exact Finset.sum_congr rfl fun j _ => by rw [← Function.iterate_add_apply,add_comm j]

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {P : VerificationProtocol}

omit [IsProbabilityMeasure μ] in
theorem chunk_int {w : Ω → ℝ} (v : MeasurePreserving Y μ μ)
    (i : Integrable w μ) (N : ℕ) :
    Integrable (chunk Y w N) μ ∧
      (∫ y, chunk Y w N y ∂μ) = N * ∫ y, w y ∂μ := by
  have g : ∀ j ∈ Finset.range N, Integrable (fun y => w (Y^[j] y)) μ :=
    fun j _ => ((v.iterate j).integrable_comp i.1).mpr i
  refine ⟨integrable_finsetSum _ g, ?_⟩
  unfold chunk
  rw [integral_finsetSum _ g]
  simp only [shift (v.iterate _) i,Finset.sum_const,Finset.card_range,nsmul_eq_mul]

/-- Same cut, same charges. Condition on physical reproduction for one
particular reader, including all costs and any release of side information. -/
def Works (s : Run D Ω) (b : Stream d Ω) (μ : Measure Ω)
    (P : VerificationProtocol) (r k : ℝ) (f : Feature d) (L : ℕ) : Prop :=
  ∃ t : Dictionary d L, (∀ z, Reader r f L z (t z)) ∧
    ∃ z : Shipping.Trial P μ (b.send L) t,
      ∀ᵐ y ∂μ, ∀ i : ℕ, s.priceAt y 0 (d*steps L*(i+2)) -
        (Shipping.baseline k d L-2) ≤ z.slots y i

omit [IsProbabilityMeasure μ] in
theorem offered (h : Scale p r k) (trials : s.Replay)
    (yes : Works s b μ P r k f L) :
    b.Permitted μ P r k f L := by
  obtain ⟨t,ok,z,slots⟩ := yes
  refine ⟨t,ok,z,?_⟩
  filter_upwards [slots] with y hy
  intro i
  apply le_trans _ (hy i)
  have a := paid_floor s h trials y 0 (d*steps L*(i+2))
  unfold Shipping.baseline
  push_cast at a ⊢
  linarith

/-- Only the tested total length has to be unbounded. Depth,
dictionary, feature and scale can all change between trials. -/
def Probes (s : Run D Ω) (μ : Measure Ω) (P : VerificationProtocol)
    (r k : ℝ) (Y : Ω → Ω) : Prop :=
  ∀ m : ℕ, ∃ d L : ℕ, 0 < d ∧ 0 < L ∧ m < d*steps L ∧
    ∃ (a : Stream d Ω) (f : Feature d),
      a.Published μ ∧ a.jump = Y^[d] ∧ Works s a μ P r k f L

namespace Signal

theorem bound (h : Scale p r k) (hd : 0 < d) (hi : 0 < L)
    (v : Signal s Y μ) (V : VerificationContract P)
    (o : b.Published μ) (time : b.jump = Y^[d]) (yes : Works s b μ P r k f L)
    {w : Ω → ℝ} (i : Integrable w μ) (under : ∀ y, w y ≤ starting s y) :
    (d*steps L:ℕ) * (∫ y, w y ∂μ) ≤ Shipping.baseline k d L + 8 := by
  obtain ⟨t,ok,z,available⟩ := yes
  let N := d*steps L
  have a := chunk_int v.stable i N
  have deliver : ∀ᵐ y ∂μ, ∀ n : ℕ,
      ∑ j ∈ Finset.range (n+1), chunk Y w N ((b.send L).T^[j] y) ≤ z.slots y n := by
    filter_upwards [available] with y hy
    intro n
    have shiftT : (b.send L).T = Y^[N] := by
      unfold Stream.send N
      simp only [time, Function.iterate_mul]
    rw [shiftT,concatenate]
    have used : chunk Y w (N*(n+1)) y ≤ s.priceAt y 0 (N*(n+1)) := by
      rw [v.prices]
      simp only [zero_add]
      exact Finset.sum_le_sum fun j _ => under _
    apply le_trans used
    apply le_trans _ (hy n)
    rw [show d*steps L*(n+2) = N*(n+1)+N by unfold N; ring,s.chain,zero_add]
    have e := paid_floor s h v.tests y (N*(n+1)) N
    change _ ≤ _ - (k*N-2)
    linarith
  have low := (b.send L).allowance V z ok (o.stays.iterate _) (Stream.bill_int h hd hi o f)
    (chunk Y w N) a.1 deliver
  have point (y : Ω) : (b.send L).cost r f y ≤ Shipping.baseline k d L+8 := by
    have c := charge_le (r:=r) (f:=f) (b.collect (steps L) y)
    have e : (charge r f L (b.loc y) (b.collect (steps L) y):ℝ) ≤
        ceiling d L (b.loc y)+2 := by exact_mod_cast c
    exact e.trans (length h hd hi _).2
  have upper := integral_mono (Stream.bill_int h hd hi o f)
    (integrable_const (Shipping.baseline k d L + 8)) point
  rw [integral_const,probReal_univ,one_smul] at upper
  rw [a.2] at low
  exact low.trans upper

theorem limit (h : Scale p r k) (v : Signal s Y μ) (V : VerificationContract P)
    (tests : Probes s μ P r k Y)
    {w : Ω → ℝ} (i : Integrable w μ) (under : ∀ y, w y ≤ starting s y) :
    (∫ y, w y ∂μ) ≤ k := by
  by_contra! rich
  let u := (∫ y, w y ∂μ)-k
  have e : 0 < u := sub_pos.mpr rich
  obtain ⟨n,hi⟩ := exists_nat_gt (8/u)
  obtain ⟨j,L,hj,lo,big,a,feature,o,time,ready⟩ := tests n
  have high : 8 < (j*steps L:ℕ)*u := (div_lt_iff₀ e).mp (hi.trans (Nat.cast_lt.mpr big))
  have g := v.bound h hj lo V o time ready i under
  unfold Shipping.baseline at g
  unfold u at high
  linarith

#print axioms bound
#print axioms limit
end Signal
#print axioms offered
end D0.Bias
