import Register

/-! Count only conclusive comparisons. A finite tag may be prepared
before the input. Its alphabet never grows on a refining sequence. -/
namespace D0.Independent.Volume
open Filter Topology
noncomputable section

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}

theorem lower (r : View p) {b : ℕ} (h : stable r b) : v.load * b < 1 := by
  have t := (Nat.mul_le_mul_right b (v.necessary p)).trans_lt ((cutoff r b).mp h)
  have pos : 0 < (v.base : ℝ) := by exact_mod_cast v.occupied
  rw [load,div_mul_eq_mul_div,div_lt_iff₀ pos,one_mul]
  exact_mod_cast t

theorem upper (h : ∀ i, (v.probe i).sorted (p i)) (r : View p) (b : ℕ) :
    stable r b ↔ v.load * b < 1 := by
  have pos : 0 < (v.base : ℝ) := by exact_mod_cast v.occupied
  rw [cutoff,v.exact p h,load,div_mul_eq_mul_div,div_lt_iff₀ pos,one_mul]
  exact_mod_cast Iff.rfl

/-- An actual returned branch may also include complete old memory and
arbitrary diagnostics on early appearances. Positivity need not be uniform. -/
def receipts {M : Type} {η : ℝ} (pos : 0 < η)
    (d : ∀ i, Recheck.Channel (p i) η M) (w : v.Slot → M) : View p where
  E := Bool × M
  out i s m := {y |
    let a := (d i.1).give (w i) i.2 s m
    y.1 = (p i.1).send i.2 s m ∧
      ((0 < a.prob ∧ y.2 = a.late) ∨ (a.prob < 1 ∧ y.2 = a.early))}
  bit _ := Prod.fst
  keep _ _ _ _ h := h.1
  live i s m := by
    let a := (d i.1).give (w i) i.2 s m
    rcases lt_or_ge 0 a.prob with h|h
    · exact ⟨(_,a.late),rfl,Or.inl ⟨h,rfl⟩⟩
    exact ⟨(_,a.early),rfl,Or.inr ⟨lt_of_le_of_lt h zero_lt_one,rfl⟩⟩
  shared i h := by
    have key := Recheck.Channel.twin i.2 false (Finset.mem_filter.mp h).2
    obtain ⟨l,e,k⟩ := (d i.1).same (w i) i.2 false key
    exact ⟨false,true,(_, _),⟨rfl,Or.inl ⟨pos.trans_le l,rfl⟩⟩,
      key,Or.inl ⟨(pos.trans_le l).trans_eq e,k⟩⟩

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  (a : ∀ n, Volume (J n) (y n))

def robust :=
  ∃ (u : ∀ n, (a n).Plan) (r : ∀ n, View (u n)), ∀ b : ℕ,
    ∀ᶠ n in atTop, stable (r n) b

theorem small (h : robust a) : Tendsto (fun n => (a n).load) atTop (𝓝 0) := by
  obtain ⟨_,r,ok⟩ := h
  refine Metric.tendsto_nhds.mpr fun ε he => ?_
  obtain ⟨b,hb⟩ := exists_nat_gt (1 / ε)
  have pos : 0 < (b : ℝ) := (by positivity : 0 < 1 / ε).trans hb
  filter_upwards [ok b] with n hn
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (show 0 ≤ (a n).load by unfold load; positivity)]
  apply lt_of_mul_lt_mul_right _ pos.le
  exact (lower (r n) hn).trans ((div_lt_iff₀' he).mp hb)

theorem one_plan (h : Tendsto (fun n => (a n).load) atTop (𝓝 0)) :
    ∃ u : ∀ n, (a n).Plan, ∀ b : ℕ, ∀ᶠ n in atTop, ∀ r : View (u n), stable r b := by
  choose u good using fun n i => ((a n).probe i).load
  refine ⟨u,fun b => ?_⟩
  have hn : Tendsto (fun n => (a n).load * b) atTop (𝓝 0) := by
    simpa only [zero_mul] using h.mul_const (b:ℝ)
  filter_upwards [hn.eventually (gt_mem_nhds zero_lt_one)] with n ok r
  exact (upper (good n) r b).mpr ok

theorem threshold : robust a ↔ Tendsto (fun n => (a n).load) atTop (𝓝 0) := by
  refine ⟨small a,fun h => ?_⟩
  obtain ⟨u,g⟩ := one_plan a h
  exact ⟨u,fun n => direct (u n),fun b => (g b).mono fun n k => k _⟩

end
end D0.Independent.Volume
