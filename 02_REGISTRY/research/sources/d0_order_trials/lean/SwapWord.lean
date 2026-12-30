import SameHistory

/-!
No probability guess in the decoder. Mark two same-length orders
with the same terminal zone. A packet receives the short price exactly
when the difference of their integer counts is large, in either direction.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.Stationary D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical

variable {d L : ℕ} {s : Zone} {p r k : ℝ} {u v : Orders d s}

def swap (s : Zone) (u v : Orders d s) : Feature d where
  count t a := (1 + (one s u).count t a - (one s v).count t a)/2
  small t a := by
    obtain ⟨l,h⟩ := (one s u).small t a
    obtain ⟨l',h'⟩ := (one s v).small t a
    constructor <;> linarith

def occurrences (s : Zone) (u : Orders d s) : (m : ℕ) → (t : Zone) → Packet d m t → ℕ
  | 0,_,_ => 0
  | m+1,t,a =>
    (if (⟨t,a.1⟩ : Item d) = ⟨s,u⟩ then 1 else 0) +
      occurrences s u m (arriving d t a.1) a.2

theorem swap_mean (h : Scale p r k) (s t : Zone) (u v : Orders d s) :
    forecast r (swap s u v) t =
      (1 + forecast r (one s u) t - forecast r (one s v) t)/2 := by
  simp only [forecast,swap, ← mul_div_assoc,mul_sub,mul_add,mul_one,← Finset.sum_div,
    Finset.sum_sub_distrib,Finset.sum_add_distrib,weight_sum h]

theorem swap_centered (h : Scale p r k)
    (eq : arriving d s u = arriving d s v) (t : Zone) :
    forecast r (swap s u v) t = 1/2 := by
  rw [swap_mean h, target, target]
  unfold weight
  rw [eq]
  ring

theorem compare_counts (h : Scale p r k)
    (eq : arriving d s u = arriving d s v)
    (m : ℕ) (t : Zone) (a : Packet d m t) :
    2*tally r (swap s u v) m t a =
      (occurrences s u m t a:ℝ) - occurrences s v m t a := by
  induction m generalizing t with
  | zero => simp [tally,occurrences]
  | succ m ih =>
    rw [occurrences,occurrences,tally,mul_add,ih,score,swap_centered h eq]
    simp only [swap,one,Nat.cast_add,Nat.cast_ite,Nat.cast_one,Nat.cast_zero]
    ring

/-- The test implemented by an integer comparison. No r, p or k on
the right-hand side. It is also independent of the measured law. -/
theorem raw_dictionary (h : Scale p r k) (eq : arriving d s u = arriving d s v)
    (t : Zone) (a : Packet d (steps L) t) :
    a ∈ cheap r (swap s u v) L t ↔
      2*steps L + L*occurrences s u (steps L) t a ≤ L*occurrences s v (steps L) t a ∨
      2*steps L + L*occurrences s v (steps L) t a ≤ L*occurrences s u (steps L) t a := by
  let m := steps L
  let X := occurrences s u m t a
  let Y := occurrences s v m t a
  simp only [cheap,Finset.mem_filter, Finset.mem_univ,true_and]
  have e : 2*|tally r (swap s u v) m t a| = |(X:ℝ)-Y| := by
    rw [← compare_counts h eq,abs_mul,abs_of_pos (by norm_num : (0:ℝ)<2)]
  have j : (m:ℝ) ≤ L*|tally r (swap s u v) m t a| ↔
      2*(m:ℝ) + L*X ≤ L*Y ∨ 2*(m:ℝ) + L*Y ≤ L*X := by
    rw [show (m:ℝ) ≤ L*|tally r (swap s u v) m t a| ↔
       2*(m:ℝ) ≤ L*|(X:ℝ)-Y| by rw [← e]; constructor <;> intro h' <;> linarith,
       ← abs_of_nonneg (Nat.cast_nonneg L (α:=ℝ)),← abs_mul,le_abs,abs_of_nonneg (Nat.cast_nonneg L (α:=ℝ))]
    constructor <;> rintro (h'|h')
    · right; linarith
    · left; linarith
    · right; linarith
    · left; linarith
  rw [j]
  exact_mod_cast (Iff.rfl :
    (2*m + L*X ≤ L*Y ∨ 2*m+L*Y ≤ L*X) ↔ (2*m + L*X ≤ L*Y ∨ 2*m+L*Y ≤ L*X))

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {b : Stream d Ω} {P : VerificationProtocol}

theorem contrast (h : Scale p r k) (o : b.Published μ)
    (eq : arriving d s u = arriving d s v) :
    2*(∫ y, b.single r (swap s u v) y ∂μ) =
      μ.real (b.named s u) - μ.real (b.named s v) := by
  have e (y : Ω) : 2*b.single r (swap s u v) y =
      b.single r (one s u) y - b.single r (one s v) y := by
    unfold Stream.single score
    rw [swap_mean h]
    simp only [swap]
    ring
  rw [← integral_const_mul]
  simp only [e]
  rw [integral_sub (Stream.once h o _) (Stream.once h o _),Stream.atom o,Stream.atom o]
  unfold weight
  rw [eq]; ring

theorem equal_routes (h : Scale p r k) (hd : 0 < d) (V : VerificationContract P)
    (o : b.Published μ) (eq : arriving d s u = arriving d s v)
    (ads : ∃ᶠ L in atTop, b.Permitted μ P r k (swap s u v) L) :
    μ.real (b.named s u) = μ.real (b.named s v) := by
  by_contra no
  let e := |μ.real (b.named s u) - μ.real (b.named s v)|
  have pos : 0 < e := abs_pos.mpr (sub_ne_zero.mpr no)
  obtain ⟨n,hi⟩ := exists_nat_gt (18/e)
  obtain ⟨L,l,big⟩ := (ads.and_eventually (eventually_gt_atTop n)).exists
  have lt : 18 < (L:ℝ)*e := (div_lt_iff₀ pos).mp (hi.trans (Nat.cast_lt.mpr big))
  have j := Stream.margin h hd (by omega) V o _ l
  unfold e at lt
  rw [← contrast h o eq, abs_mul,abs_of_pos (by norm_num : (0:ℝ)<2)] at lt
  linarith

#print axioms swap_centered
#print axioms compare_counts
#print axioms raw_dictionary
#print axioms contrast
#print axioms equal_routes
end D0.Bias
