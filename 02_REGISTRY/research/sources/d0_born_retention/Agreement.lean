import Answers

/-! Two observers need not be told an old binary answer. Connectivity is required only within each answer. -/
set_option autoImplicit false
noncomputable section
open Relation Finset Filter Topology MeasureTheory
namespace D0Audit.Splitter.Board.Retention

abbrev Crossings := Bool → Addr → Addr → Prop

def Link (V : Crossings) (a : Bool) (i k : Addr) :=
  ∃ j, V a i j ∧ V a k j

def Connected (V : Crossings) :=
  ∀ a i j k l, V a i j → V a k l → ReflTransGen (Link V a) i k

theorem rectangle {V : Crossings}
    (all : ∀ a i j k l, V a i j → V a k l → V a k j) : Connected V :=
  fun a i j k l h g => .single ⟨j,h,all a i j k l h g⟩

variable {W : Type} {V : Crossings} {f g : Addr → W}

theorem constant_on (net : Connected V)
    (same : ∀ a i j, V a i j → f i = g j)
    {a : Bool} {i j k l : Addr} (x : V a i j) (y : V a k l) : f i = f k := by
  have path := net a i j k l x y
  clear y
  induction path with
  | refl => rfl
  | tail _ edge ih =>
    obtain ⟨r,old,new⟩ := edge
    exact (ih.trans (same _ _ _ old)).trans (same _ _ _ new).symm

def Nonconstant (V : Crossings) (f : Addr → W) :=
  ∃ a i j b k l, V a i j ∧ V b k l ∧ f i ≠ f k

/-- A common display of more than one value has an orientation on the
binary support. Its existence does not give a reader that orientation. -/
theorem agreement (net : Connected V)
    (same : ∀ a i j, V a i j → f i = g j) (diff : Nonconstant V f) :
    ∃ orient : W → Bool, ∀ a i j, V a i j → orient (f i) = a ∧ orient (g j) = a := by
  classical
  obtain ⟨a,i,j,b,k,l,x,y,ne⟩ := diff
  have ab : a ≠ b := by
    rintro rfl
    exact ne (constant_on net same x y)
  let read := fun w => if w = f i then a else b
  refine ⟨read,fun c u v z => ?_⟩
  rw [← same _ _ _ z,and_self]
  by_cases ca : c = a
  · subst c
    simp [read,constant_on net same z x]
  have cb : c = b := by cases a <;> cases b <;> cases c <;> simp_all
  subst c
  simp [read,constant_on net same z y,ne.symm]

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω}

/-- Drop only individual null pairs. The union is finite. -/
theorem support (bit0 : Ω → Bool) (later : Ω → Addr) :
    ∀ᵐ ω ∂μ, μ {v | bit0 v = bit0 ω ∧ later v = later ω} ≠ 0 := by
  have all (a : Bool) (i : Addr) :
      ∀ᵐ ω ∂μ, bit0 ω = a → later ω = i → μ {v | bit0 v = a ∧ later v = i} ≠ 0 := by
    by_cases small : μ {v | bit0 v = a ∧ later v = i} = 0
    · rw [ae_iff]
      apply measure_mono_null _ small
      intro ω hω
      simp at hω
      exact ⟨hω.1,hω.2.1⟩
    exact Eventually.of_forall (fun _ _ _ => small)
  have full := ae_all_iff.mpr (fun a => ae_all_iff.mpr (all a))
  filter_upwards [full] with ω ok
  exact ok _ _ rfl rfl

variable {H : Type} {D : Device Addr H}

/-- Apply to the two public settings h,g. The second private reader
covers every positive left-hand pair. The setting may select a new table. -/
theorem recovered (R : D.Protocol μ) (h g' : H) (i : Addr) (net : Connected V)
    (same : ∀ a u v, V a u v → f u = g v) (diff : Nonconstant V f)
    (cover : ∀ a u, μ {ω | decide (R.result h ω = i) = a ∧ R.result g' ω = u} ≠ 0 →
      ∃ v, V a u v) :
    ∃ test : Addr → Prop, hit R h i =ᵐ[μ] {ω | test (R.result g' ω)} := by
  obtain ⟨read,ok⟩ := agreement net same diff
  refine ⟨fun u => read (f u) = true,?_⟩
  filter_upwards [support (μ := μ) (fun ω => decide (R.result h ω = i))
    (R.result g')] with ω seen
  obtain ⟨v,pair⟩ := cover _ _ seen
  change (R.result h ω = i) = (read (f (R.result g' ω)) = true)
  rw [(ok _ _ _ pair).1,decide_eq_true_eq]

end D0Audit.Splitter.Board.Retention
