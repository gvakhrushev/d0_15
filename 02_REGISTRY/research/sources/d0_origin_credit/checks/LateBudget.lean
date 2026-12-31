import BestMean

/-!
From the old test to a repeatable budget on the generation account.
This does not convert a tape into a generator. At the certified stops
the tape's nominal budget pays for the *actual* generator, with room
left. Chaining the comparison needs no repeated opening allowance.
-/
noncomputable section
namespace D0.Origin.Competition
open D0.ScenePrice D0.Bias D0.Bias.EdgeBill D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology

variable {Ω : Type} {D : ProspectiveDynamics} {s : Run D Ω} {p r k : ℝ}
  {Y : Ω → Ω} {d L : ℕ} {a : Stream d Ω} {f : Feature d} {c : Ω → ℝ}

/-- The two already opened packets are skipped exactly once. -/
def delayed (a : Stream d Ω) (c : Ω → ℝ) (L : ℕ) (x : Ω) :=
  c ((a.send L).T ((a.send L).T x))

theorem strip (a : Stream d Ω) (c : Ω → ℝ) (L i : ℕ) (x : Ω) :
    delayed a c L ((a.send L).T^[i] x) =
      c ((a.send L).turn x i) := by
  unfold delayed Shipping.turn
  simp only [← Function.iterate_succ_apply',← Function.iterate_succ_apply]

theorem add_chunk (T : Ω → Ω) (w : Ω → ℝ) (x : Ω) (i j : ℕ) :
    chunk T w (i+j) x = chunk T w i x + chunk T w j (T^[i] x) := by
  unfold chunk
  rw [Finset.sum_range_add]
  congr 1
  exact Finset.sum_congr rfl fun l _ => by rw [← Function.iterate_add_apply,add_comm i]

variable [MeasurableSpace Ω] {μ : Measure Ω} {P : VerificationProtocol}

def usable (s : Run D Ω) (a : Stream d Ω) (μ : Measure Ω) (P : VerificationProtocol)
    (k : ℝ) (c : Ω → ℝ) (L : ℕ) :=
  ∃ t : Dictionary d L,
    (∀ x slots, (∀ i : ℕ, ∑ j ∈ Finset.range (i+1), c ((a.send L).turn x j) ≤ slots i) →
      ∀ n, (a.send L).Replay t x n slots) ∧
    ∃ trial : Shipping.Trial P μ (a.send L) t,
      ∀ᵐ y ∂μ, ∀ i : ℕ, s.priceAt y 0 (d*steps L*(i+2)) -
        (Shipping.baseline k d L-2) ≤ trial.slots y i

theorem usual (ok : Works s a μ P r k f L) : usable s a μ P k ((a.send L).cost r f) L := by
  obtain ⟨t,read,trial,slots⟩ := ok
  exact ⟨t,(a.send L).load read,trial,slots⟩

theorem breaks (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (same : a.jump = Y^[d]) (hd : 0 < d) (hi : 0 < L)
    (ok : usable s a μ P k c L) :
    ∀ᵐ x ∂μ, ∃ n > 0, s.priceAt x 0 (d*steps L*n) + 1/2 <
      chunk (Y^[d*steps L]) (delayed a c L) n x := by
  obtain ⟨t,full,trial,funded⟩ := ok
  let N := d*steps L
  have big : 0 < N := hi.trans_le (blocks hd hi)
  have shiftT : (a.send L).T = Y^[N] := by
    unfold Stream.send N
    simp only [same, Function.iterate_mul]
  filter_upwards [(a.send L).conflict V trial,funded] with x failed given
  obtain ⟨n,no⟩ := failed
  by_contra! fits
  apply no
  apply full x _
  intro j
  have budget := fits (j+1) (by omega)
  rw [← shiftT,chunk] at budget
  simp only [strip] at budget
  have low := (Work.quoted_margin h v.tests (N*(j+1)) big x).trans_le
    (add_le_add_left (s.covers x (N*(j+1)) N) _)
  have paid := given j
  rw [show d*steps L*(j+2)=N*(j+1)+N by unfold N; ring,s.chain,zero_add] at paid
  unfold Shipping.baseline at paid
  unfold N at low paid
  linarith

theorem past_every_bound (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (same : a.jump = Y^[d]) (hd : 0 < d) (hi : 0 < L)
    (ok : usable s a μ P k c L) :
    ∀ᵐ x ∂μ, ∀ M : ℕ, ∃ n ≥ M, s.priceAt x 0 (d*steps L*n) + (M:ℝ)/2 ≤
      chunk (Y^[d*steps L]) (delayed a c L) n x := by
  let N := d*steps L
  let T := Y^[N]
  let b := delayed a c L
  let g := rate s 0 N
  have theNext := breaks h V v same hd hi ok
  have future : ∀ᵐ x ∂μ, ∀ j : ℕ, ∃ n > 0, chunk T g n (T^[j] x) + 1/2 <
      chunk T b n (T^[j] x) := by
    apply ae_all_iff.mpr
    intro j
    filter_upwards [((v.stable.iterate N).iterate j).quasiMeasurePreserving.ae theNext] with x hit
    obtain ⟨n,positive,pay⟩ := hit
    exact ⟨n,positive,by unfold T g; rw [chunks v]; exact pay⟩
  filter_upwards [future] with x nextAt
  intro M
  induction M with
  | zero => exact ⟨0,le_rfl,by simp [chunk,v.prices]⟩
  | succ M ih =>
    obtain ⟨j,late,first⟩ := ih
    obtain ⟨n,pos,next⟩ := nextAt j
    refine ⟨j+n,by omega,?_⟩
    change s.priceAt x 0 (N*(j+n)) + _ ≤ chunk T b (j+n) x
    change s.priceAt x 0 (N*j) + _ ≤ chunk T b j x at first
    rw [← chunks v] at first ⊢
    change chunk T g j x + _ ≤ _ at first
    change chunk T g (j+n) x + _ ≤ _
    rw [add_chunk,add_chunk T b,Nat.cast_succ]
    linarith

/-- The budget needs no fresh grant, even on the first block. -/
theorem tariff (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (read : a.Published μ) (same : a.jump = Y^[d])
    (hd : 0 < d) (hi : 0 < L) (ok : usable s a μ P k c L) (int : Integrable c μ) :
    (∫ y, c y ∂μ) ∈ achievableMeans s μ Y 0 (d*steps L) := by
  have stable : MeasurePreserving (a.send L).T μ μ := read.stays.iterate _
  refine ⟨delayed a c L, ((stable.iterate 2).integrable_comp int.1).mpr int,?_,
    (shift (stable.iterate 2) int).symm⟩
  filter_upwards [past_every_bound h V v same hd hi ok] with y issue
  refine ⟨0,fun M => ?_⟩
  obtain ⟨n,big,pay⟩ := issue M
  exact ⟨n,big,_,paid s y 0 (d*steps L*n),by linarith [Nat.cast_nonneg (α:=ℝ) M]⟩

variable [IsProbabilityMeasure μ]

/-- Direct use of prospective minimality, with the actual budget
witness as the competing strategy. -/
theorem no_discount (h : Scale p r k) (V : VerificationContract P)
    (v : Signal s Y μ) (probes : Probes s μ P r k Y)
    (read : a.Published μ) (same : a.jump = Y^[d]) (hd : 0 < d) (hi : 0 < L)
    (ok : usable s a μ P k c L) (int : Integrable c μ) :
    Shipping.baseline k d L ≤ ∫ y, c y ∂μ := by
  have w := best h V v probes 0 (d*steps L)
  exact w.1.ge.trans (w.2.2 (tariff h V v read same hd hi ok int))

#print axioms D0.Origin.Competition.strip
#print axioms D0.Origin.Competition.add_chunk
#print axioms D0.Origin.Competition.usual
#print axioms D0.Origin.Competition.breaks
#print axioms D0.Origin.Competition.past_every_bound
#print axioms D0.Origin.Competition.tariff
#print axioms D0.Origin.Competition.no_discount
end D0.Origin.Competition
