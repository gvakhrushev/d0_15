import PathLaw

/-!
For the named graph the calibrated comparison never becomes vacuous:
each zone is reached again with positive lower frequency on almost
every actual nested order. The constant here need not be sharp.
-/
noncomputable section
namespace D0.Origin.Sequence
open D0.ScenePrice D0.Bias D0.Stationary D0.Far MeasureTheory Filter
open scoped Classical Topology

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {s : Zone} {H : HistoryBook μ s} {p r k : ℝ}

theorem restore (d : ℕ) (s : Zone) (w : Orders (d+1) s) :
    attach d s (stripLast d s w).1 (stripLast d s w).2 = w := by
  induction d generalizing s with
  | zero => rfl
  | succ d ih =>
    cases s <;> cases w <;> simp only [stripLast,attach,ih]

theorem chain {M : (d : ℕ) → Orders d s → Prop} (init : M 0 ())
    (step : ∀ d u e, M d u → M (d+1) (attach d s u e)) : ∀ d u, M d u := by
  intro d
  induction d with
  | zero => intro u; exact init
  | succ d ih =>
    intro w
    rw [← restore d s w]
    exact step _ _ _ (ih _)

def visits (s z : Zone) : Process s :=
  readSum (fun d u _ => if arriving d s u = z then 1 else 0)

def land (s z : Zone) : Plan s where
  choose := fun _ _ => True
  ask := fun d u e => arriving 1 (arriving d s u) e = z

theorem chance (h : Scale p r k) (z : Zone) (e : Orders 1 z) : 1 ≤ 44 * weight r 1 z e := by
  have rp : 0 < r := by linarith [h.left]
  have ap := amp_pos h z
  unfold D0.Bias.weight
  rw [pow_one,← mul_div_assoc,le_div_iff₀ (mul_pos rp ap)]
  linarith only [mul_lt_mul_of_pos_right h.right ap,amp_close h z (arriving 1 z e),ap]

theorem hit (h : Scale p r k) (z : Zone) (d : ℕ) (u : Orders d s) (other : arriving d s u ≠ z) :
    1 ≤ 44 * (land s z).expect r d u := by
  obtain ⟨e,yes⟩ := adjacent _ z other
  refine (chance h _ e).trans (mul_le_mul_of_nonneg_left ?_ (by norm_num : (0:ℝ) ≤ 44))
  have live : (land s z).out d u e = 1 := if_pos yes
  calc
    _ = weight r 1 (arriving d s u) e * (land s z).out d u e := by rw [live,mul_one]
    _ ≤ _ := Finset.single_le_sum (f:=fun q => weight r 1 (arriving d s u) q * (land s z).out d u q)
      (fun q _ => mul_nonneg (weight_pos h _ _ q).le (by unfold Plan.out; split <;> norm_num))
        (Finset.mem_univ e)

theorem influx (h : Scale p r k) (s z : Zone) : ∀ (d : ℕ) (u : Orders d s),
    (land s z).calls d u = d ∧
    (d:ℝ) ≤ 44*(land s z).forecast r d u + visits s z d u ∧
    (land s z).actual d u + (if s=z then (1:ℝ) else 0) =
      visits s z d u + (if arriving d s u=z then (1:ℝ) else 0) := by
  apply chain
  · simp [Plan.calls,Plan.forecast,Plan.actual,visits,readSum,arriving]
  intro d u e ih
  have choose : (land s z).choose d u := trivial
  unfold Plan.calls Plan.forecast Plan.actual visits at *
  rw [push,push,push,push,if_pos choose,if_pos choose,if_pos choose,
    complete,Nat.cast_succ,ih.1]
  refine ⟨rfl,?_,?_⟩
  · split
    · linarith [ih.2.1,((land s z).normalized h d u).1]
    · rename_i other
      linarith [ih.2.1,hit h z d u other]
  · have eq : (land s z).out d u e =
        (if arriving 1 (arriving d s u) e = z then (1:ℝ) else 0) := rfl
    rw [eq]
    linarith [ih.2.2]

theorem returns (h : Scale p r k) (fair : H.Fair) (z : Zone) :
    ∀ᵐ y ∂μ, y ∈ (H.frame 0).named s () →
      ∃ N : ℕ, ∀ d ≥ N, ∀ u, y ∈ (H.frame d).named s u → (d:ℝ) ≤ 90*visits s z d u + 88 := by
  filter_upwards [(land s z).strong h fair] with y test
  intro start
  obtain ⟨N,_,good⟩ := test start (1/88) (by norm_num)
  refine ⟨N,fun d lo u yes => ?_⟩
  obtain ⟨calls,low,eq⟩ := influx h s z d u
  have bound := good d u yes (by rw [calls]; exact_mod_cast lo)
  rw [calls] at bound
  have high : (land s z).actual d u ≤ visits s z d u + 1 := by
    split_ifs at eq <;> linarith
  linarith [abs_le.mp bound]

#print axioms D0.Origin.Sequence.restore
#print axioms D0.Origin.Sequence.chain
#print axioms D0.Origin.Sequence.chance
#print axioms D0.Origin.Sequence.hit
#print axioms D0.Origin.Sequence.influx
#print axioms D0.Origin.Sequence.returns
end D0.Origin.Sequence
