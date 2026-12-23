import D0PhiRepeat
import D0PhiLimit

/-!
Use two opposed orders for every pair already registered at a signed
coordinate. The old one-step bill and the new inquiries are separate data.
A query at displacement z is still a single comparison with the original
number of last marks. This is not z disjoint copies of the test.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology
noncomputable section

def pairs (l : Log) (j : ℕ) := count l j + 1

theorem slow (l : Log) (j : ℕ) : pairs l j ≤ 2^j := by
  have h : j+1 ≤ 2^j := by
    induction j with
    | zero => decide
    | succ j ih => rw [pow_succ]; omega
  exact (Nat.succ_le_succ (bounded l j)).trans h

theorem unbounded_pairs (l : Log) (sep : separates l) (J : ℕ) :
    Tendsto (fun k => 2 * pairs l (J+k)) atTop atTop := by
  have h := ((count_iff l).mp sep).comp
    (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)
  exact tendsto_atTop_mono (fun k => show count l (J+k) ≤ 2 * pairs l (J+k) by
    unfold pairs; omega) h

variable {F : Family} {V A : ℝ} {J : ℕ} {l : Log}

/-- Finite charge per elementary displacement for the already paid panel. -/
def unitBill (a : Sequence F (fun _ => 0) V) (t : F.Tape) (k : ℕ)
    (i : Index F t k) := |(a.panels t k).dK i / (a.panels t k).U|

/-- Exact unscaled change at z steps, still in units of the ONE-step meter. -/
def cost (a : Sequence F (fun _ => 0) V) (t : F.Tape) (k : ℕ) (r : Reading) :=
  16 * |(r.left.card : ℝ) - r.right.card| / (a.panels t k).U

/-- Shared data, including an explicit finite error hypothesis. No
agreement between trials or field equation is required here. -/
structure Assay (a : Sequence F (fun _ => 0) V) (A : ℝ) (J : ℕ) (l : Log) where
  test : ∀ t k, Index F t k → ℕ → Reading
  last : ∀ t k i z, 16 * ((test t k i z).last.card : ℝ) / (a.panels t k).U = V
  same : ∀ t k i, (test t k i 0).left.card = (test t k i 0).right.card
  linear : ∀ t k i z, can (2*pairs l (J+k)) z →
    |cost a t k (test t k i z) - z * unitBill a t k i| ≤ A * standardMesh J k

variable {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

def result (t : F.Tape) (k z : ℕ) := ∀ i, (s.test t k i z).possible

theorem balance_pass (t : F.Tape) (k : ℕ) : result s t k 0 := by
  intro i
  rw [access,Reading.bound,s.same]
  omega

theorem assay_iff (t : F.Tape) (k z : ℕ) (i : Index F t k) :
    (s.test t k i z).possible ↔ cost a t k (s.test t k i z) ≤ V := by
  rw [gap,cost]
  conv_rhs => rhs; rw [← s.last t k i z]
  rw [div_le_div_iff_of_pos_right (a.panels t k).posU]
  exact (mul_le_mul_iff_right₀ (by norm_num : (0:ℝ) < 16)).symm

def conflict (t : F.Tape) (k : ℕ) := mismatch (2 * pairs l (J+k)) (result s t k)

/-- If the two weighted answers almost agree then even the worst signed
coordinate is small. The common answer is not specified in advance. -/
theorem finite_pressure (t : F.Tape) (k b : ℕ) (enough : b ≤ 2*pairs l (J+k))
    (small : conflict s t k < 2 * p^2 * (p^2)^b) (i : Index F t k) :
    b * unitBill a t k i ≤ V + A * standardMesh J k := by
  obtain ⟨w,big,ok⟩ := large_test _ (balance_pass s t k) enough small
  have h := (abs_le.mp (s.linear t k i _ (attainable _ w))).1
  have bound := (assay_iff s t k _ i).mp (ok i)
  refine (mul_le_mul_of_nonneg_right (by exact_mod_cast big : (b:ℝ) ≤ walk _ w)
    (show 0 ≤ unitBill a t k i from abs_nonneg _)).trans ?_
  linarith

theorem peak_nonneg (a : Sequence F (fun _ => 0) V) (t : F.Tape) (k : ℕ) :
    0 ≤ peak V 0 F t k := by
  let i : Index F t k := (0,0,false)
  exact le_trans ((abs_nonneg _).trans (magnitude (a.panels t k) i).le)
    (Finset.le_sup' (s := Finset.univ) (fun j : Index F t k =>
      score V 0 (ask F t k j)) (Finset.mem_univ i))

theorem peak_from_pressure (a : Sequence F (fun _ => 0) V) (t : F.Tape) (A : ℝ) (J : ℕ)
    (force : ∀ b : ℕ, ∀ᶠ k in atTop, ∀ i : Index F t k,
      b * unitBill a t k i ≤ V + A * standardMesh J k) :
    Tendsto (peak V 0 F t) atTop (𝓝 0) := by
  have mesh : Tendsto (fun k => A * standardMesh J k) atTop (𝓝 0) := by
    have q := (tendsto_pow_atTop_nhds_zero_of_lt_one
      (by norm_num : (0:ℝ) ≤ 1/4) (by norm_num : (1/4:ℝ) < 1)).comp
        (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)
    simpa [Function.comp_def,standardMesh] using q.const_mul A
  apply Metric.tendsto_nhds.2
  intro ε ep
  obtain ⟨b,large⟩ := exists_nat_gt ((V+1)/ε)
  filter_upwards [force b,mesh.eventually (gt_mem_nhds
    (show (0:ℝ) < 1 by norm_num))] with k ok h
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (peak_nonneg a t k),peak,Finset.sup'_lt_iff]
  intro i _
  have e := ok i
  rw [← magnitude (a.panels t k) i]
  by_contra! bad
  have g : (b:ℝ)*ε ≤ b * unitBill a t k i :=
    mul_le_mul_of_nonneg_left bad (by positivity)
  have u := (div_lt_iff₀ ep).mp large
  linarith

theorem agreement_limit (sep : separates l) (t : F.Tape)
    (agrees : Tendsto (conflict s t) atTop (𝓝 0)) :
    Tendsto (peak V 0 F t) atTop (𝓝 0) := by
  apply peak_from_pressure a t A J
  intro b
  have pos := p_pos
  filter_upwards [(unbounded_pairs l sep J).eventually (eventually_ge_atTop b),
    agrees.eventually (gt_mem_nhds (show 0 < 2 * p^2 * (p^2)^b by positivity))] with k enough ok
  exact finite_pressure s t k b enough ok

theorem reproducible (sep : separates l) (t : F.Tape)
    (agrees : Tendsto (conflict s t) atTop (𝓝 0)) : F.stationary t := by
  apply stationary_from_bound a t (agreement_limit s sep t agrees)
  exact Eventually.of_forall fun k i => le_trans (magnitude (a.panels t k) i).le
    (Finset.le_sup' (s := Finset.univ) (fun j : Index F t k =>
      score V 0 (ask F t k j)) (Finset.mem_univ i))

end
end D0.PhiTest
