import Diameter

/-! A series of arbitrary finite transmissions. Already existing memory
can have any size, and it can be recoded stochastically at each cut.
No route from the old preparation to the future may omit a cut. -/
namespace D0.Independent.Cut
open Guess
noncomputable section

structure Device where
  X : Type
  Y : Type
  [inFinite : Fintype X]
  [inSome : Nonempty X]
  [outFinite : Fintype Y]
  [outSome : Nonempty Y]
  channel : Law X Y

attribute [instance] Device.inFinite Device.outFinite Device.inSome Device.outSome

structure Question where
  X : Type
  [finite : Fintype X]
  [some : Nonempty X]
  f : X → ℝ

attribute [instance] Question.finite Question.some

def mark (b : ℝ) : Question where
  X := Bool
  f i := if i then |b| else 0

theorem marked (b : ℝ) : span (mark b).f = |b| := by
  have high := gap (mark b).f true false
  obtain ⟨x,y,h⟩ := reaches (mark b).f
  refine le_antisymm ?_ (by simpa [mark] using high)
  rw [h]
  change Bool at x y
  cases x <;> cases y <;> simp [mark]

def Device.keep (c : Device) := 1-loss c.channel

theorem Device.bound (c : Device) : 0 ≤ c.keep ∧ c.keep ≤ 1 :=
  ⟨sub_nonneg.mpr (limits _).2,sub_le_self _ (limits _).1⟩

def send (c : Device) (q : Question) (a : Law c.Y q.X) : Question where
  X := c.X
  f := view c.channel (view a q.f)

inductive Runs (base : Question) : List Device → Question → Prop where
  | final : Runs base [] base
  | step {s : List Device} {q : Question} (h : Runs base s q)
      (c : Device) (a : Law c.Y q.X) : Runs base (c::s) (send c q a)

variable {q t : Question} {s : List Device}

theorem upper (h : Runs t s q) :
    span q.f ≤ (s.map Device.keep).prod * span t.f := by
  induction h with
  | final => simp
  | @step s q h c a ih =>
    rw [List.map_cons,List.prod_cons,mul_assoc]
    exact (contract c.channel _).trans
      (mul_le_mul_of_nonneg_left ((ordinary a _).trans ih) c.bound.1)

theorem attain (b : Question) (l : List Device) :
    ∃ u, Runs b l u ∧ span u.f = (l.map Device.keep).prod * span b.f := by
  induction l with
  | nil => exact ⟨b,.final,by simp⟩
  | cons c s ih =>
    obtain ⟨u,h,v⟩ := ih
    obtain ⟨g,k⟩ := achieve c.channel u.f
    refine ⟨_,h.step c (choose g),?_⟩
    rw [List.map_cons,List.prod_cons,mul_assoc,← v]
    exact k

def chain (c : ℕ → Device) (k n : ℕ) :=
  (List.range n).map (fun i => c (i+k))

theorem product (c : ℕ → Device) (k n : ℕ) :
    ((chain c k n).map Device.keep).prod = ∏ i ∈ Finset.range n, (c (i+k)).keep := by
  induction n with
  | zero => simp [chain]
  | succ n ih =>
    rw [Finset.prod_range_succ,← ih]
    simp [chain,List.range_succ]

/-- The start, response and direction have to be verified on the same
full transmissions. Here any two initial preparations can be chosen. -/
def retained (c : ℕ → Device) (m : Meter) :=
  ∃ k : ℕ, ∃ δ : ℝ, 0 < δ ∧ ∀ n : ℕ,
    ∃ u, Runs (mark (m.mark (n+k))) (chain c k n) u ∧
      ∃ x y, δ ≤ u.f x - u.f y

theorem criterion (c : ℕ → Device) (m : Meter) :
    retained c m ↔ m.response (fun n => (c n).keep) := by
  have v (k n : ℕ) : |(∏ i ∈ Finset.range n, (c (i+k)).keep) * m.mark (n+k)| =
      ((chain c k n).map Device.keep).prod * span (mark (m.mark (n+k))).f := by
    rw [product,marked,abs_mul,abs_of_nonneg (Finset.prod_nonneg
      (fun i _ => (c (i+k)).bound.1))]
  constructor
  · rintro ⟨k,δ,h,g⟩
    refine ⟨k,δ,h,fun n => ?_⟩
    obtain ⟨u,a,x,y,q⟩ := g n
    exact (q.trans ((gap _ _ _).trans (upper a))).trans_eq (v k n).symm
  rintro ⟨k,δ,h,g⟩
  refine ⟨k,δ,h,fun n => ?_⟩
  obtain ⟨u,a,w⟩ := attain (mark (m.mark (n+k))) (chain c k n)
  obtain ⟨x,y,d⟩ := reaches u.f
  exact ⟨u,a,x,y,(g n).trans_eq ((v k n).trans (w.symm.trans d))⟩

end
end D0.Independent.Cut
