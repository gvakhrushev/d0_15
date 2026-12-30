import Far

/-!
Only the marginals of step prices and of the quotes at a given length
need agree in mean across cuts. The upper price input is on the same
observed path. The lower bound is on *all* eligible continuations.
-/
noncomputable section
open MeasureTheory Filter
namespace D0.Far

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

structure History (μ : Measure Ω) (k C : ℝ) where
  cost : ℕ → Ω → ℕ
  quote : ℕ → ℕ → Ω → ℕ
  blank : ∀ i x, quote i 0 x = 0
  step : ∀ i n x, quote i (n+1) x ≤ cost i x + quote (i+1) n x
  lower : ∀ i n x, k*n-C ≤ (quote i n x : ℝ)
  costInt : ∀ i, Integrable (fun x => (cost i x : ℝ)) μ
  quoteInt : ∀ i n, Integrable (fun x => (quote i n x : ℝ)) μ
  same : ∀ i j, (∫ x, (cost i x : ℝ) ∂μ) = ∫ x, (cost j x : ℝ) ∂μ
  stable : ∀ i n, (∫ x, (quote (i+1) n x : ℝ) ∂μ) = ∫ x, (quote i n x : ℝ) ∂μ
  upper : ∃ H : ℝ, ∀ n : ℕ, ∀ᵐ x ∂μ, ∑ i ∈ Finset.range n, (cost i x : ℝ) ≤ k*n+H

variable {k C : ℝ} (s : History μ k C)

theorem native_mean (j : ℕ) : (∫ x, ((s.cost j x):ℝ) ∂μ) ≤ k := by
  obtain ⟨H,bnd⟩ := s.upper
  by_contra! high
  obtain ⟨n,hn⟩ := exists_nat_gt (H/((∫ x, (s.cost j x:ℝ) ∂μ) - k))
  have h := (div_lt_iff₀ (sub_pos.mpr high)).mp hn
  let f : ℕ → Ω → ℝ := fun i x => s.cost i x
  have integrable : ∀ i ∈ Finset.range n, Integrable (f i) μ := fun i _ => s.costInt i
  have a := integral_mono_ae (integrable_finsetSum _ integrable)
    (integrable_const (k*n+H)) (bnd n)
  rw [integral_finsetSum _ integrable, integral_const, probReal_univ, one_smul] at a
  have e : ∑ i ∈ Finset.range n, (∫ x, f i x ∂μ) =
      ∑ _i ∈ Finset.range n, (∫ x, (s.cost j x:ℝ) ∂μ) :=
    Finset.sum_congr rfl (fun i _ => s.same i j)
  rw [e,Finset.sum_const,Finset.card_range,nsmul_eq_mul] at a
  linarith

def atCut (i : ℕ) : Bills μ k C where
  paid := s.cost i
  before := s.quote i
  after := s.quote (i+1)
  blank := s.blank i
  step := s.step i
  lower := s.lower i
  paidInt := s.costInt i
  startInt := s.quoteInt i
  otherInt := s.quoteInt (i+1)
  pace := native_mean s i
  eqMean := s.stable i

def part (i d : ℕ) (x : Ω) := ∑ t ∈ Finset.range d, s.cost (i+t) x

/-- One null set suffices for all cuts and all durations. There is
no common deterministic bound on the last exceptional duration here. -/
theorem every_cut :
    ∀ᵐ x ∂μ, ∀ i d, ∀ᶠ n in atTop,
      part s i d x + s.quote (i+d) n x = s.quote i (d+n) x := by
  have good : ∀ᵐ x ∂μ, ∀ i, ∀ᶠ n in atTop,
      s.cost i x + s.quote (i+1) n x = s.quote i (n+1) x :=
    ae_all_iff.mpr (fun i => eventual (atCut s i))
  filter_upwards [good] with x ok
  intro i d
  induction d with
  | zero => simp [part]
  | succ d ih =>
    filter_upwards [ok (i+d), (tendsto_add_atTop_nat 1).eventually ih] with n today next
    unfold part at *
    rw [Finset.sum_range_succ,add_assoc,Nat.add_succ i d,today,Nat.succ_add d n,
      show (d+n).succ=d+(n+1) by omega]
    exact next

#print axioms native_mean
#print axioms atCut
#print axioms every_cut
end D0.Far
