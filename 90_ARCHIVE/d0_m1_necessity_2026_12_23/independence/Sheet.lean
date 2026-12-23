import Positive
import Mathlib.Topology.Baire.LocallyCompactRegular
import Mathlib.Topology.MetricSpace.PiNat

/-! The input is a coherent stream of earlier decisions. Each individual
printer uses a finite prefix. Its circuitry and output coordinates may
change arbitrarily with the release. -/
namespace D0.Independent
open Filter Topology Set
noncomputable section

abbrev Old := ℕ → Bool

variable {I : Type} [Fintype I] {x : I → ℝ} (v : Volume I x)

abbrev Sheet := Fin v.base → Bool

namespace Sheet

def gap (a b : Sheet v) : ℝ :=
  ((Volume.differs a b).card:ℝ) / v.base

theorem triangle (a b c : Sheet v) : gap v a b ≤ gap v a c + gap v b c := by
  unfold gap
  rw [← add_div]
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
  have sub : Volume.differs a b ⊆ Volume.differs a c ∪ Volume.differs b c := by
    intro r h
    simp only [Volume.differs,Finset.mem_filter,Finset.mem_univ,true_and,
      Finset.mem_union] at h ⊢
    by_cases e : a r = c r
    · exact Or.inr fun k => h (e.trans k.symm)
    exact Or.inl e
  exact_mod_cast (Finset.card_le_card sub).trans (Finset.card_union_le _ _)

end Sheet

structure Layout where
  L : ℕ
  order : v.Slot ≃ Fin L × Fin v.base

def Volume.layout {I : Type} [Fintype I] {x : I → ℝ} (u : Volume I x)
    (L : ℕ) (same : ∀ i, (u.probe i).L = L) : Layout u where
  L := L
  order := by
    apply Fintype.equivOfCardEq
    rw [Fintype.card_prod,Fintype.card_fin,Fintype.card_fin]
    simp only [Volume.Slot,Fintype.card_sigma,Fintype.card_fin,Volume.base,Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro i _
    simpa only [same] using (u.probe i).size

structure Printer where
  table : Layout v
  plan : v.Plan
  view : Volume.View plan
  word : Old → Sheet v
  finite : Continuous word

namespace Printer
variable {v} (f : Printer v)

def distinct (a b : Old) :=
  Volume.keeps f.view (f.word a) (f.word b) f.table.order

theorem at_table (a b : Old) :
    f.distinct a b ↔ (v.blind f.plan).card <
      (Volume.differs (f.word a) (f.word b)).card := Volume.pair_iff _ _ _ _

/-- The extra unit is essential even if there are no blind places. -/
def level (plan : v.Plan) : ℝ := (((v.blind plan).card+1 : ℕ):ℝ)/v.base

theorem obstruction {a b : Old} (h : f.distinct a b) :
    level f.plan ≤ Sheet.gap v (f.word a) (f.word b) := by
  apply div_le_div_of_nonneg_right _ (Nat.cast_nonneg _)
  exact Nat.cast_le.mpr ((f.at_table a b).mp h)

theorem closed (test : Set (Sheet v)) : IsClosed (f.word ⁻¹' test) :=
  (isClosed_discrete test).preimage f.finite

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (p : ∀ n, Printer (z n))

/-- Just one pair of extensions in each old cylinder. It may use a
different later position for each cylinder. Neither a uniform choice
nor recovery of the complete old word is required. -/
def branches :=
  ∀ (h : Old) (m : ℕ), ∃ a ∈ PiNat.cylinder h m, ∃ b ∈ PiNat.cylinder h m,
    ∀ᶠ n in atTop, (p n).distinct a b

/-- Countably many repeatable settings. Their table can change on every
release. The choice of setting and of the starting release need not be
continuous or even measurable functions of the old input. -/
def copies :=
  ∀ ε : ℝ, 0 < ε → ∃ q : ℕ → ∀ n, Sheet (z n),
    ∀ h : Old, ∃ j, ∀ᶠ n in atTop, Sheet.gap (z n) ((p n).word h) (q j n) ≤ ε

theorem limit (cover : copies p) (retained : branches p) :
    Tendsto (fun n => level (p n).plan) atTop (𝓝 0) := by
  refine Metric.tendsto_nhds.mpr fun ε pos => ?_
  obtain ⟨q,read⟩ := cover (ε/3) (by positivity)
  let E := fun j : ℕ × ℕ => ⋂ n, ⋂ (_ : j.2 ≤ n),
    (p n).word ⁻¹' {w | Sheet.gap (z n) w (q j.1 n) ≤ ε/3}
  have closedE (j) : IsClosed (E j) :=
    isClosed_iInter fun n => isClosed_iInter fun _ => (p n).closed _
  have all : ⋃ j, E j = univ := by
    apply eq_univ_of_forall
    intro h
    obtain ⟨j,u⟩ := read h
    obtain ⟨m,k⟩ := eventually_atTop.1 u
    exact mem_iUnion.mpr ⟨(j,m),mem_iInter.mpr fun n =>
      mem_iInter.mpr fun h => k n h⟩
  obtain ⟨j,h,hh⟩ := nonempty_interior_of_iUnion_of_closed closedE all
  obtain ⟨_,⟨w,m,rfl⟩,_,sub⟩ := (PiNat.isTopologicalBasis_cylinders (fun _ => Bool))
    |>.exists_subset_of_mem_open hh isOpen_interior
  obtain ⟨a,ha,b,hb,live⟩ := retained w m
  filter_upwards [eventually_ge_atTop j.2,live] with n hn h
  have est {u} (hu : u ∈ PiNat.cylinder w m) :
      Sheet.gap (z n) ((p n).word u) (q j.1 n) ≤ ε/3 :=
    mem_iInter.mp (mem_iInter.mp (show u ∈ E j from interior_subset (sub hu)) n) hn
  rw [Real.dist_eq,sub_zero,abs_of_nonneg (show 0 ≤ level (p n).plan by
    unfold level; positivity)]
  apply lt_of_le_of_lt ((p n).obstruction h)
  exact lt_of_le_of_lt (Sheet.triangle _ _ _ (q j.1 n)) (by linarith [est ha,est hb])

end Printer
end
end D0.Independent
