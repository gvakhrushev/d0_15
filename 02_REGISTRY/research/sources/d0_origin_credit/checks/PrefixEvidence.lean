import OneService

/-!
The tested prefixes are exactly those observed on the actual shorter
history, even though the reader processes full words of length d.
-/
noncomputable section
namespace D0.Origin.OneReader
open D0.ScenePrice D0.Bias D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Classical Topology

variable {p r k : ℝ} {z : Zone} {d q : ℕ} {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω}
  {H : HistoryBook μ z}

theorem same_start (H : HistoryBook μ z) (d q : ℕ) :
    (H.frame d).atZone z = (H.frame q).atZone z := by
  have start (n : ℕ) : (H.frame n).atZone z = (H.frame 0).atZone z := by
    induction n with
    | zero => rfl
    | succ n ih => exact (H.same n).trans ih
  exact (start d).trans (start q).symm

theorem identify (H : HistoryBook μ z) (hi : q ≤ d) (u : Orders q z) (y : Ω) :
    head z q d ((H.frame d).loc y) ((H.frame d).run y) = some u ↔
      y ∈ (H.frame q).named z u := by
  obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le' hi
  by_cases hit : y ∈ (H.frame (n+q)).atZone z
  · have named : ∃ w : Parts n q z, y ∈ (H.frame (n+q)).named z (orderEquiv n q z w) := by
      have here : (H.frame (n+q)).loc y = z := hit
      have item (a : Item (n+q)) (loc : a.1 = z) :
          ∃ w : Parts n q z, a = ⟨z,orderEquiv n q z w⟩ := by
        obtain ⟨s,w⟩ := a
        change s=z at loc
        subst s
        exact ⟨(orderEquiv n q z).symm w,by rw [Equiv.apply_symm_apply]⟩
      exact item ⟨(H.frame (n+q)).loc y,(H.frame (n+q)).run y⟩ here
    obtain ⟨w,done⟩ := named
    have short := SameRun.inherited H w done
    have e := congrArg (fun x : Item (n+q) => head z q (n+q) x.1 x.2) (show
      (⟨(H.frame (n+q)).loc y,(H.frame (n+q)).run y⟩ : Item (n+q)) =
        ⟨z,orderEquiv n q z w⟩ from done)
    dsimp only at e
    rw [e,whole,Option.some.injEq]
    constructor
    · rintro rfl; exact short
    intro b
    have e₁ : (⟨(H.frame q).loc y,(H.frame q).run y⟩ : Item q) = ⟨z,w.1⟩ := short
    have e₂ : (⟨(H.frame q).loc y,(H.frame q).run y⟩ : Item q) = ⟨z,u⟩ := b
    exact eq_of_heq (Sigma.mk.inj (e₁.symm.trans e₂)).2
  · have notloc : (H.frame (n+q)).loc y ≠ z := hit
    rw [head,dif_neg notloc]
    refine iff_of_false (by simp) ?_
    intro short
    have equal : (⟨(H.frame q).loc y,(H.frame q).run y⟩ : Item q) = ⟨z,u⟩ := short
    apply hit
    rw [same_start H (n+q) q]
    exact congrArg Sigma.fst equal

variable [IsProbabilityMeasure μ]

theorem contrast (h : Scale p r k) (H : HistoryBook μ z) (hi : q ≤ d)
    {u v : Orders q z} (eq : arriving q z u = arriving q z v) :
    let b := H.frame d
    (∫ y, (b.single r (mark d z u) y - b.single r (mark d z v) y) ∂μ) =
      H.value q u - H.value q v := by
  dsimp only
  have one (w : Orders q z) : MeasurableSet ((H.frame q).named z w) :=
    (H.visible q).localSet 1 (fun t a => (⟨t,a.1⟩ : Item q) = ⟨z,w⟩)
  have both (y : Ω) : (H.frame d).single r (mark d z u) y - (H.frame d).single r (mark d z v) y =
      ((H.frame q).named z u).indicator (fun _ => (1:ℝ)) y -
      ((H.frame q).named z v).indicator (fun _ => (1:ℝ)) y := by
    unfold Stream.single D0.Bias.score
    rw [common h eq hi,sub_sub_sub_cancel_right]
    simp only [mark,identify H hi,Set.indicator]
  simp only [both]
  rw [integral_sub ((integrable_const _).indicator (one u)) ((integrable_const _).indicator (one v)),
    integral_indicator_const _ (one u),integral_indicator_const _ (one v)]
  simp only [smul_eq_mul,mul_one,HistoryBook.value]

#print axioms D0.Origin.OneReader.same_start
#print axioms D0.Origin.OneReader.identify
#print axioms D0.Origin.OneReader.contrast
end D0.Origin.OneReader
