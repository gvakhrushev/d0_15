import Three

/-! One measurable error per direction. The questions are set before the reader or its hidden variables. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

structure Probe (H : Type) where
  addr : Addr
  src : H
  dst : H

variable {H Ω : Type} {D : Device Addr H} {t p : ℝ} (A : Bench D t p)
    {h g : H} {i : Addr} {η : ℝ}

abbrev Reach : H → H → Prop := ReflTransGen (fun h g => ∃ a, Step A a h g)

theorem reach_next {s : H} (old : Reach A s h) (go : Follows A i h g) : Reach A s g := by
  induction go with
  | refl => exact old
  | tail _ last ih => exact ih.tail ⟨i,last⟩

def Allowed (s : H) (K : Finset Addr) (z : Probe H) :=
  z.addr ∈ K ∧ Reach A s z.src ∧ Follows A z.addr z.src z.dst

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ] (R : D.Protocol μ)

/-- Separate bounds on false positives and false negatives, as portions
of all trials. A bound on total mismatch implies both. -/
def Pass (η : ℝ) (z : Probe H) :=
  ∃ b : Addr → Prop, let B := {ω | b (R.result z.dst ω)}
                     let U := hit R z.src z.addr
                     μ.real (U \ B) ≤ η ∧ μ.real (B \ U) ≤ η

def Passes (η : ℝ) (L : List (Probe H)) := ∀ z ∈ L, Pass R η z

theorem compare_piece {M N B : Set Ω} (sub : M ⊆ B) (small : μ.real (B \ N) ≤ η) :
    μ.real M ≤ μ.real N + η := by
  have le : M ⊆ N ∪ (B \ N) := by
    intro x h
    by_cases q : x ∈ N
    · exact .inl q
    exact .inr ⟨sub h,q⟩
  exact (measureReal_mono le).trans
    ((measureReal_union_le _ _).trans (add_le_add le_rfl small))

def Margin (D : Device Addr H) (i : Addr) (g : H) (η : ℝ) :=
  1 + η < 2 * D.out g i ∨
  ∃ j, i ≠ j ∧ D.out g i + η < D.out g j ∧ 1 + η < 2 * D.out g i + D.out g j

theorem paid {E : Set Ω} (me : MeasurableSet E)
    (mass : D.out h i = D.out g i) (dec : Pass R η ⟨i,h,g⟩)
    (gap : Margin D i g η) :
    part R E g i ≤ part R E h i + η ∧ part R E h i ≤ part R E g i + η := by
  obtain ⟨test,l,r⟩ := dec
  let B := {ω | test (R.result g ω)}
  have lo : D.out g i ≤ μ.real B + η := by
    rw [← mass,← freq R]
    exact compare_piece (Set.Subset.refl _) l
  have hi : μ.real B ≤ D.out g i + η := by
    rw [← mass,← freq R]
    exact compare_piece (Set.Subset.refl _) r
  have incl : hit R g i ⊆ B := by
    have has : test i := by
      by_contra no
      have ne : B ⊆ (hit R g i)ᶜ := fun ω w e =>
        no ((show R.result g ω = i from e) ▸ (show test _ from w))
      have mi : MeasurableSet (hit R g i) := R.event _ _
      rcases gap with big | ⟨j,ij,large,big⟩
      · have bound := measureReal_mono (μ := μ) ne
        rw [measureReal_compl mi,probReal_univ,freq] at bound
        linarith
      have other : ¬ test j := by
        intro yes
        have sub : hit R g j ⊆ B := fun ω e =>
          show test (R.result g ω) from (show R.result g ω = j from e).symm ▸ yes
        have bound := measureReal_mono (μ := μ) sub
        rw [freq] at bound
        linarith
      have sub : B ⊆ (hit R g i ∪ hit R g j)ᶜ := by
        rintro ω w (e | e)
        · exact ne w e
        exact other ((show R.result g ω = j from e) ▸ (show test _ from w))
      have bound := measureReal_mono (μ := μ) sub
      have mj : MeasurableSet (hit R g j) := R.event _ _
      rw [measureReal_compl (mi.union mj),probReal_univ,
        measureReal_union (disjoint_hit R g ij) mj,freq,freq] at bound
      linarith
    exact fun ω w => show test (R.result g ω) from (show R.result g ω = i from w).symm ▸ has
  have first (F : Set Ω) : part R F g i ≤ part R F h i + η := by
    apply compare_piece (Set.Subset.refl _)
    apply le_trans _ (show μ.real (B \ hit R h i) ≤ η from r)
    refine measureReal_mono ?_
    exact fun ω e => ⟨incl e.1.2,fun y => e.2 ⟨e.1.1,y⟩⟩
  have sum (u : H) : part R E u i + part R Eᶜ u i = D.out u i := by
    have add := measureReal_inter_add_diff me (measure_ne_top μ (hit R u i))
    rw [Set.diff_eq,Set.inter_comm,Set.inter_comm (hit R u i),freq] at add
    exact add
  exact ⟨first E,by linarith [first Eᶜ,sum h,sum g]⟩

end D0Audit.Splitter.Board.Retention
