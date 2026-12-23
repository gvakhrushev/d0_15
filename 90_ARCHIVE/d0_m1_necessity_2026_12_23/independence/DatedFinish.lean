import OneDate

/-! A physical section of the old detector, its weaker one-row
alternative, the actual program and both implications on a fixed tape. -/
namespace D0.Independent
open Filter Topology D0.GRFinish Paths
noncomputable section

namespace LocalCode
open Matrix
variable {X Y : Type} [Fintype X] [Fintype Y] [DecidableEq X]
    {L : Matrix Y X ℂ} {A : Matrix Y Y ℂ} {S : Matrix X X ℂ}

theorem dated (iso : Lᴴ * L = 1) (old : Lᴴ * A = S * Lᴴ)
    (response : Lᴴ * (Aᴴ * A) = (Sᴴ * S) * Lᴴ) (x : X) (y : Y)
    (kept : ∀ v, L y v = if v = x then 1 else 0)
    (z : X) : (A * L) y z = S x z := by
  rw [lift iso old (trace_old iso response)]
  simp only [Matrix.mul_apply,kept,ite_mul,one_mul,zero_mul]
  simp

end LocalCode

namespace Block.Circuit.Row
open Matrix
variable {I E : Type} {q : I → Reading} {b : Block q} {p : ∀ j, Order (q j)}
    {u : Block.Circuit b p} (r : Block.Circuit.Row u)

/-- The chosen old delay remains on its recorded date. Labels x,z
index the old row and the old input after the previous exchange.
The physical formula for that column uses its true end paths. -/
theorem compatible {X Y : Type} [Fintype X] [Fintype Y] [DecidableEq X]
    {L : Matrix Y X ℂ} {A : Matrix Y Y ℂ} {S : Matrix X X ℂ}
    (iso : Lᴴ * L = 1) (old : Lᴴ * A = S * Lᴴ)
    (response : Lᴴ * (Aᴴ * A) = (Sᴴ * S) * Lᴴ)
    (x z : X) (y : Y) (kept : ∀ v, L y v = if v = x then 1 else 0)
    (early : S x z = r.read b.old)
    (f : b.X → ℂ) (norm : Joint.total f ≤ 1)
    (last : (A * L) y z = Joint.coherent r.coeff f) :
    ∀ j, (p j).good := by
  apply r.determines f norm
  rw [← last,LocalCode.dated iso old response x y kept z,early,
    Complex.norm_real,Real.norm_eq_abs,sq_abs]

/-- The bound is sharp. When every comparison is correct the old
probability is attainable and the other contacts can use the root. -/
theorem attained : (∃ f : b.X → ℝ, Joint.total f = 1 ∧
    ‖Joint.coherent r.coeff f‖^2 = r.read b.old^2) ↔ ∀ j, (p j).good := by
  constructor
  · rintro ⟨f,h,k⟩
    exact r.determines f h.le k.ge
  intro g
  have stable := u.full.mpr g
  unfold Dated.stable at stable
  have eq := r.exact_capacity
  simp only [loss,stable,if_true,Finset.sum_const_zero,mul_zero,sub_zero,mul_one] at eq
  obtain ⟨f,n,k⟩ := Joint.sharp r.coeff (eq.symm ▸ sq_pos_of_ne_zero r.fixed)
  exact ⟨f,n,k.trans eq⟩

end Block.Circuit.Row

variable {F : Family} {d : Record F} {t : F.Tape} {c : Track d t} {n : ℕ}

namespace Track.Address
variable (a : Address c n)

/-- The probability need only be no smaller. The trace of all later
responses, access to c, and any measurement mid-run are absent. -/
structure FinalRow where
  E : Type
  [normed : NormedAddCommGroup E]
  [inner : InnerProductSpace ℝ E]
  channel : a.words.Circuit a.order
  row : channel.Row
  f : a.words.X → E
  pay : Joint.total f ≤ 1
  recorded : row.read a.words.old ^ 2 ≤ ‖Joint.coherent row.coeff f‖ ^ 2

attribute [instance] FinalRow.normed FinalRow.inner

theorem from_final (v : a.FinalRow) : a.answered :=
  (a.words.on_record _).mpr (v.row.determines v.f v.pay v.recorded)

end Track.Address

namespace Track.Releases
variable (u : Track.Releases c)

def kept_row := ∃ᶠ n in atTop, ∃ i, Nonempty ((u.address n i).FinalRow)

theorem return_of_kept (h : u.kept_row) : u.returns := by
  refine h.mono fun n q => ?_
  obtain ⟨i,⟨p⟩⟩ := q
  exact ⟨i,(u.address n i).from_final p⟩

/-- For each possible ordering the apparatus is specified on its
actual histories. The one-row and no-new-date tests are interchangeable
as existence tests. -/
abbrev Circuits := ∀ n (i : u.A n) (p : ∀ j, Order ((u.address n i).ask j).q),
    (u.address n i).words.Circuit p

def appears (v : u.Circuits) :=
  ∃ᶠ n in atTop, ∃ i p f, (v n i p).paid.old (u.address n i).words.old
    (f : Bool → (u.address n i).words.X → ℝ)

def every_date (v : u.Circuits) (p : Program) :=
  ∀ᶠ n in atTop, ∀ i, ∃ f,
    (v n i (fun j => p ((u.address n i).ask j).q)).paid.old
      (u.address n i).words.old (f : Bool → (u.address n i).words.X → ℝ)

theorem dated_tape (v : u.Circuits) (present : ∀ᶠ n in atTop, Nonempty (u.A n))
    (room : u.within) :
    ∃ p : Program, (u.appears v ↔ ∀ z, c.value z = 0) ∧
      ((∀ z, c.value z = 0) ↔ u.every_date v p) ∧
      (u.appears v → F.stationary t) := by
  have one : u.appears v ↔ u.sparse := by
    simp only [appears,sparse,Block.verified,Block.Circuit.test]
  have all (p : Program) : u.every_date v p ↔ u.permanent p := by
    simp only [every_date,permanent,Block.Circuit.test]
  simp only [one,all]
  exact u.same_tape present room

end Track.Releases

theorem dated_finish (d : Record F)
    (history : ∀ t, F.issued t → ∃ c : Track d t, ∃ u : Track.Releases c, u.kept_row)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound)
    (allow : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  refine one_return d ?_ curved wrong reduce recover allow
  intro t h
  obtain ⟨c,u,k⟩ := history t h
  exact ⟨c,u,u.return_of_kept k⟩

end
end D0.Independent
