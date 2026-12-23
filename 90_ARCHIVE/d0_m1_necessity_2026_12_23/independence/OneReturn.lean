import Presence
import Recurrence

/-!
At arbitrarily fine scales *some* old address has a conclusive current
mark on *some* old hit. All other marks and the other addresses may
refuse. Uniform comparisons of the actual copies are required in (Ск67).
There is no inference that individual missed discrete tests were correct.
-/
namespace D0.Independent
open Filter Topology D0.GRFinish
noncomputable section

variable {F : Family} {d : Record F} {t : F.Tape}

namespace Track

/-- One old B address. Its continuations contain a question for each
slot below. Its actual program has both versions for every question. -/
structure Address (c : Track d t) (n : ℕ) where
  J : Type
  slot : J → (d.stage t n).I
  ask : ∀ j, Probe ((d.stage t n).x (slot j))
  words : Block (fun j => (ask j).q)
  order : ∀ j, Order (ask j).q

namespace Address
variable {c : Track d t} {n : ℕ} (a : Address c n)

def answered := Nonempty (Mark a.words.port (a.words.current a.order))

theorem all_rows (h : a.answered) (j : a.J) :
    |(d.stage t n).x (a.slot j)| ≤ (a.ask j).τ := by
  apply (a.ask j).small
  apply (order_iff _).mp
  exact ⟨a.order j, ((a.words.on_record a.order).mp h) j⟩

end Address

/-- Geometry and resolution are uniform over the issued addresses.
The index of the successful address is not chosen as a field estimator. -/
structure Releases (c : Track d t) where
  A : ℕ → Type
  address : ∀ n, A n → Address c n
  tolerance : ℕ → ℝ
  refine : Tendsto tolerance atTop (𝓝 0)
  scale : ∀ n a j, c.unit n ((address n a).slot j) * ((address n a).ask j).τ ≤ tolerance n
  mesh : ∀ k, ∀ᶠ n in atTop, ∀ a : A n, ∃ j, c.place n ((address n a).slot j) ∈ c.box k

namespace Releases
variable {c : Track d t} (u : Releases c)

/-- Arbitrarily late success. No rate, frequency, specified old name or
specified new word, no question about the value of a at any deadline. -/
def returns := ∃ᶠ n in atTop, ∃ a, (u.address n a).answered

theorem all_zero (r : u.returns) : ∀ z, c.value z = 0 := by
  apply c.vanishes u.tolerance u.refine
  intro k
  apply (r.and_eventually (u.mesh k)).mono
  rintro n ⟨⟨a,ok⟩,fine⟩
  obtain ⟨j,here⟩ := fine a
  exact ⟨(u.address n a).slot j,here,
    (mul_le_mul_of_nonneg_left ((u.address n a).all_rows ok j)
      (c.positive _ _).le).trans (u.scale n a j)⟩

theorem stationary (r : u.returns) : F.stationary t :=
  c.paid (u.all_zero r)

/-- Testable obstruction. Past some issue a nonzero field row prevents
every old address from a conclusive joint return, even with refusals. -/
theorem eventual_failure (z : c.Z) (nz : c.value z ≠ 0) :
    ∀ᶠ n in atTop, ∀ a, ¬ (u.address n a).answered := by
  have no : ¬ u.returns := fun h => nz (u.all_zero h z)
  simpa only [returns,not_frequently,not_exists] using no

end Releases
end Track

/-- Only a common historical response is used in the forward direction.
The physical availability of such a response remains a stated premise. -/
theorem one_return (d : Record F)
    (history : ∀ t, F.issued t → ∃ c : Track d t, ∃ u : Track.Releases c, u.returns)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x)
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (recover : ∀ x, F.solves x →
      ∃ t, F.liftCandidate t ∧ F.tends t x ∧ F.tests t Reading.bound)
    (allow : ∀ t, F.liftCandidate t → F.tests t Reading.possible → F.issued t) :
    F.Conclusion := by
  refine assemble d ?_ curved wrong reduce recover allow
  intro t h
  obtain ⟨_,u,r⟩ := history t h
  exact u.stationary r

end
end D0.Independent
