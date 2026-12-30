import Plan

/-! A finite list of allowed tests works simultaneously against all implementations of the stipulated law. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

variable {H : Type} {D : Device Addr H} {t p η δ : ℝ} (A : Bench D t p)
    (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) {s : H}

def cost (η δ : ℝ) : ℕ → ℝ
  | 0 => η
  | m+1 => 2*cost η δ m + 2*η + δ

theorem cost_formula (η δ : ℝ) (m : ℕ) :
    cost η δ m = (3*2^m-2)*η + (2^m-1)*δ := by
  induction m with
  | zero => simp [cost]; ring
  | succ m ih => rw [cost,ih,pow_succ]; ring

def ListFor (K : Finset Addr) (s : H) (n : ℕ) (η δ : ℝ)
    (m : ℕ) (i : Addr) (h : H) :=
  ∃ L : List (Probe H), L.length + 2 ≤ 3*2^m ∧ (Reach A s h → ∀ z ∈ L, Allowed A s K z) ∧
    ∀ (Ω : Type) [MeasurableSpace Ω] (μ : Measure Ω) [IsProbabilityMeasure μ]
      (R : D.Protocol μ), Passes R η L →
      ∀ E : Set Ω, MeasurableSet E → E ⊆ R.stopped s n ∩ hit R s 0 →
      part R E h i ≤ cost η δ m

theorem cheap (K : Finset Addr) (s : H) (n : ℕ) (nonneg : 0 ≤ η) (delta : 0 < δ)
    (m : ℕ) (i : Addr) (h : H) (small : D.out h i ≤ η) :
    ListFor A K s n η δ m i h := by
  have one : 1 ≤ 2^m := Nat.one_le_two_pow
  refine ⟨[],by simp; omega,by simp,?_⟩
  intro Ω inst μ prob R _ E _ _
  refine (part_bounds R E h i).2.trans (small.trans ?_)
  rw [cost_formula]
  have a : (1:ℝ) ≤ 2^m := one_le_pow₀ (by norm_num)
  nlinarith [mul_nonneg (sub_nonneg.mpr a) delta.le]

include law in
theorem build_list (K : Finset Addr) (init : D.amp s = start) (n : ℕ)
    (nonneg : 0 ≤ η) (delta : 0 < δ) (k : Addr) (hk : k ∈ K) (m : ℕ) :
    ∀ i j : Addr, i ∈ K → j ∈ K → i ≠ k → j ≠ k → i ≠ j → i ≠ 0 → j ≠ 0 →
    ∀ h : H, D.out h i < 2^m * halfCell n ^ 2 → 2*D.out h i + η < 1 →
      ListFor A K s n η δ m i h := by
  induction m with
  | zero =>
    intro i j hi _ _ _ _ i0 _ h tiny low
    by_cases live : η < D.out h i
    · rw [pow_zero,one_mul] at tiny
      obtain ⟨g,seq,margin,cell⟩ := end_probe A law init h i0 n live low tiny
      refine ⟨[⟨i,h,g⟩],by simp,?_,?_⟩
      · intro here z mem
        obtain rfl := List.mem_singleton.mp mem
        exact ⟨hi,here,seq⟩
      intro Ω inst μ prob R all E me good
      have ok := all ⟨i,h,g⟩ (by simp)
      have move := (paid R me (unchanged law seq).symm ok margin).2
      have none : E ∩ hit R g i = ∅ := by
        apply Set.eq_empty_of_forall_notMem
        rintro ω ⟨e,w⟩
        exact i0 ((show R.result g ω = i from w).symm.trans
          ((R.same_trial cell (good e).1).trans (good e).2))
      simpa [part,none,cost] using move
    exact cheap A K s n nonneg delta _ _ _ (not_lt.mp live)
  | succ m ih =>
    intro i j hi hj ik jk ij i0 j0 h tiny low
    by_cases live : η < D.out h i
    · let b := min (2^m * halfCell n ^ 2) ((1-η)/2)
      have room : D.out h i / 2 < b := by
        rw [pow_succ] at tiny
        exact lt_min (by linarith) (by linarith)
      obtain ⟨v,g,fst,snd,mi,mk,li,lj,res⟩ :=
        fork_probe A law ik jk ij live low room delta
      obtain ⟨ti,ui⟩ := lt_min_iff.mp li
      obtain ⟨tj,uj⟩ := lt_min_iff.mp lj
      obtain ⟨L,ll,al,l⟩ := ih i j hi hj ik jk ij i0 j0 g ti (by linarith)
      obtain ⟨M,lm,am,r⟩ := ih j i hj hi jk ik ij.symm j0 i0 g tj (by linarith)
      refine ⟨⟨i,h,v⟩ :: ⟨k,v,g⟩ :: (L ++ M),?_,?_,?_⟩
      · simp only [List.length_cons,List.length_append,pow_succ]
        omega
      · intro here z mem
        have first := reach_next A here fst
        have next := reach_next A first snd
        simp only [List.mem_cons,List.mem_append] at mem
        rcases mem with rfl | rfl | e | e
        · exact ⟨hi,here,fst⟩
        · exact ⟨hk,first,snd⟩
        · exact al next _ e
        exact am next _ e
      intro Ω inst μ prob R all E me good
      have ok := all ⟨i,h,v⟩ (by simp)
      have yes := all ⟨k,v,g⟩ (by simp)
      have left := l Ω μ R (fun z e => all z (by simp [e])) E me good
      have right := r Ω μ R (fun z e => all z (by simp [e])) E me good
      have x := (paid R me (unchanged law fst).symm ok mi).2
      have y := (paid R me (unchanged law snd).symm yes mk).1
      have keep := sum_three (part R E v) (fun a => (part_bounds R E v a).1) ik jk ij
      rw [part_sum R E me] at keep
      rw [cost]
      linarith only [x,y,keep,(part_bounds R E v j).1,
        slack R me g ik jk ij,res,left,right]
    exact cheap A K s n nonneg delta _ _ _ (not_lt.mp live)

end D0Audit.Splitter.Board.Retention
