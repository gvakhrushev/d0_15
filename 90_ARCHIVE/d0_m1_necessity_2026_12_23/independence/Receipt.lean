import Switches

/-!
Classical stopping on the old e arm and at g, before the passive completion.
All failures are included, with a single denominator per experiment.
-/
namespace D0.Independent
open D0GRExecution D0.GRFinish
noncomputable section

/-- Compare the *same* old event under two choices of receipt. Both one-sided
bounds are necessary in this argument. The true e arm cannot amplify. -/
theorem timings (u v z g : ℝ) (hu : 0 < u) (hv : 0 < v) (h : u + v = 1)
    (hz : 0 < z) (hg : 0 < g) (passive : g ≤ 1) :
    u / (u + v*z) ≤ u ∧ u*g / (u*g + v*z) ≥ u ↔ z = 1 ∧ g = 1 := by
  constructor
  · rintro ⟨a,b⟩
    have aa := (div_le_iff₀ (by positivity : 0 < u+v*z)).mp a
    have bb := (le_div_iff₀ (by positivity : 0 < u*g+v*z)).mp b
    have one := le_of_mul_le_mul_left (show u*1 ≤ u*(u+v*z) by simpa using aa) hu
    have two := le_of_mul_le_mul_left bb hu
    have lo := le_of_mul_le_mul_left (show v*1 ≤ v*z by linarith) hv
    have hi := le_of_mul_le_mul_left (show v*z ≤ v*g by nlinarith [congrArg (· * g) h]) hv
    exact ⟨le_antisymm (hi.trans passive) lo, le_antisymm passive (lo.trans hi)⟩
  · rintro ⟨rfl,rfl⟩
    simp [h]

/-- Each date has a real booked e coefficient (its squared magnitude). -/
structure Bill where
  X : Type
  T : Type
  [names : Fintype X]
  [dates : Fintype T]
  μ : X → ℝ
  support : ∀ x, 0 < μ x
  total : ∑ x, μ x = 1
  r : T → X → ℝ
  s : T → X → ℝ
  u : T → X → ℝ
  power : T → X → ℝ
  gross : ∀ t x, 0 < r t x
  code : ∀ t, ∑ x, r t x ≤ 1
  start : ∀ t x, μ x ≤ s t x
  finish : ∀ t x, μ x ≤ u t x
  charge : ∀ t x, power t x = r t x ^ 2 / (s t x * u t x)
  f : X → ℝ
  path : ∀ x, f x ^ 2 = ∏ t, power t x
  e : T → ℝ
  moving : ∀ t, 0 < e t ∧ e t ≤ 1
  a : ℝ
  b : ℝ
  left : 0 < a
  right : 0 < b
  full : a + b = 1

attribute [instance] Bill.names Bill.dates

namespace Bill

variable (d : Bill)

def Z := ∑ x, d.μ x * d.f x ^ 2
def clock := ∏ t, d.e t
def early := d.a / (d.a + d.b * d.Z)
def late := d.a * d.clock / (d.a * d.clock + d.b * d.Z)

def calibrated := (∀ t, d.e t = 1) ∧
  ∀ t x, d.r t x = d.μ x ∧ d.s t x = d.μ x ∧ d.u t x = d.μ x

theorem positive : 0 < d.Z := by
  haveI : Nonempty d.X := by
    by_contra! no
    have eq := d.total
    simp at eq
  apply Finset.sum_pos (s := Finset.univ) _ Finset.univ_nonempty
  intro x _
  apply mul_pos (d.support x)
  rw [d.path]
  refine Finset.prod_pos fun t _ => ?_
  rw [d.charge]
  exact div_pos (pow_pos (d.gross t x) _) (mul_pos
    ((d.support x).trans_le (d.start t x)) ((d.support x).trans_le (d.finish t x)))

theorem readings :
    d.early ≤ d.a ∧ d.a ≤ d.late ↔ d.Z = 1 ∧ d.clock = 1 :=
  timings _ _ _ _ d.left d.right d.full d.positive
    (Finset.prod_pos fun t _ => (d.moving t).1)
    (Finset.prod_le_one (fun t _ => (d.moving t).1.le) (fun t _ => (d.moving t).2))

theorem individual (e : d.clock = 1) : ∀ t, d.e t = 1 := by
  intro t
  have h := Finset.prod_le_prod_of_subset_of_le_one
    (show ({t} : Finset d.T) ⊆ Finset.univ by simp)
    (f := d.e) (fun i _ => (d.moving i).1.le) (fun i _ _ => (d.moving i).2)
  rw [Finset.prod_singleton, show ∏ i, d.e i = 1 from e] at h
  exact le_antisymm (d.moving t).2 h

theorem no_discount (ok : ∀ x, 1 ≤ d.f x ^ 2) :
    ∀ t x, d.r t x = d.μ x ∧ d.s t x = d.μ x ∧ d.u t x = d.μ x := by
  refine passive_bill d.μ d.r d.s d.u d.power d.support d.total d.gross
    d.code d.start d.finish d.charge (fun _ => 1) (fun _ => one_pos) ?_ (by simp)
  exact fun x => (ok x).trans_eq (d.path x)

theorem path_unit (ok : ∀ t x, d.r t x = d.μ x ∧ d.s t x = d.μ x ∧ d.u t x = d.μ x)
    (x : d.X) : d.f x ^ 2 = 1 := by
  rw [d.path]
  apply Finset.prod_eq_one
  intro t _
  obtain ⟨r,s,u⟩ := ok t x
  rw [d.charge,r,s,u,pow_two,div_self (mul_pos (d.support x) (d.support x)).ne']

/-- Literal visits need no interference validation. For a code satisfying
only the aggregate bound an independent in-phase reading q = 1 suffices.
The proof then forces the unresolved energy to vanish as well. -/
theorem tariff (stop : d.early ≤ d.a) (last : d.a ≤ d.late)
    (test : (∀ t x, d.r t x ≤ d.μ x) ∨ (∑ x, d.μ x * d.f x) = 1) :
    d.calibrated := by
  obtain ⟨z,e⟩ := d.readings.mp ⟨stop,last⟩
  refine ⟨d.individual e, ?_⟩
  apply paid_whole d.μ d.r d.s d.u d.power d.support d.total d.gross
      d.code d.start d.finish d.charge d.f d.path (le_of_eq z.symm)
  rcases test with literal | q
  · exact Or.inr literal
  · exact Or.inl (by rw [q,one_pow]; exact le_of_eq z)

theorem calibrated_readings (paid : d.calibrated) :
    d.early = d.a ∧ d.late = d.a := by
  simp [early,late,Z,clock,paid.1,d.path_unit paid.2,d.total,d.full]

end Bill

/-- Compare the same mismatch on the two records. Even before calibration
the two errors have the same sign. No prior independence of the letters
is needed for this comparison. g is the full power of e. -/
theorem mismatch (u v z g y r : ℝ)
    (hu : 0 < u) (hv : 0 < v) (hz : 0 < z)
    (hg : 0 < g) (bound : g ≤ 1) (hy : 0 < y) (hr : 0 ≤ r) :
    let late := v*y/(u*g+v*z)
    let stop := v*(y-r)/(u+v*z)
    late - stop = v*r/(u+v*z) + u*v*y*(1-g)/((u*g+v*z)*(u+v*z)) ∧
    (late ≤ stop ↔ r = 0 ∧ g = 1) := by
  dsimp only
  have e : v*y/(u*g+v*z)-v*(y-r)/(u+v*z) =
      v*r/(u+v*z) + u*v*y*(1-g)/((u*g+v*z)*(u+v*z)) := by
    have h₁ : 0 < u*g+v*z := by positivity
    have h₂ : 0 < u+v*z := by positivity
    field_simp
    ring
  refine ⟨e, ?_⟩
  rw [← sub_nonpos, e]
  have h₀ : 0 ≤ 1-g := sub_nonneg.mpr bound
  constructor
  · intro h
    have e₁ : 0 ≤ v*r/(u+v*z) := by positivity
    have e₂ : 0 ≤ u*v*y*(1-g)/((u*g+v*z)*(u+v*z)) := by positivity
    have z₁ := le_antisymm (show v*r/(u+v*z) ≤ 0 by linarith) e₁
    have z₂ := le_antisymm (show u*v*y*(1-g)/((u*g+v*z)*(u+v*z)) ≤ 0 by linarith) e₂
    have h₁ : 0 < u*g+v*z := by positivity
    have h₂ : 0 < u+v*z := by positivity
    simp [div_eq_zero_iff,h₁.ne',h₂.ne',hu.ne',hv.ne',hy.ne'] at z₁ z₂
    exact ⟨z₁, (sub_eq_zero.mp z₂).symm⟩
  · rintro ⟨rfl,rfl⟩
    simp

end
end D0.Independent
