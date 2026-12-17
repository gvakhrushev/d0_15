import Mathlib.LinearAlgebra.Span.Basic
import Mathlib.Algebra.Module.Submodule.LinearMap

/-!
An active return is a sum of words of first arrivals of the same total
length. The input and root sets can each contain many vectors. The proof
counts physical steps, including time in the archive, and never applies
a backwards transition.
-/

namespace D0ArchiveOrbit

variable {R V : Type*} [Semiring R] [AddCommMonoid V] [Module R V]

/-- A word of positive length first arrivals, starting at a decoded input. -/
inductive History (K : ℕ → V →ₗ[R] V) (L : Set V) : ℕ → V → Prop where
  | start {x : V} (h : x ∈ L) : History K L 0 x
  | step {n : ℕ} {x : V} (i : ℕ) (h : History K L n x) :
      History K L (n + (i + 1)) (K (i + 1) x)

def words (K : ℕ → V →ₗ[R] V) (L : Set V) (n : ℕ) : Submodule R V :=
  Submodule.span R {x | ∃ j ≤ n, History K L j x}

def orbit (A : ℕ → V →ₗ[R] V) (L : Set V) (n : ℕ) : Submodule R V :=
  Submodule.span R {x | ∃ j ≤ n, ∃ y ∈ L, A j y = x}

def Renewal (A K : ℕ → V →ₗ[R] V) : Prop :=
  A 0 = LinearMap.id ∧ ∀ n : ℕ,
    A (n + 1) = ∑ i ∈ Finset.range (n + 1), (A (n - i)).comp (K (i + 1))

variable {A K : ℕ → V →ₗ[R] V} {L W : Set V} {S T : Submodule R V}

theorem words_mono {m n : ℕ} (hmn : m ≤ n) : words K L m ≤ words K L n := by
  apply Submodule.span_le.mpr
  rintro x ⟨j, hj, h⟩
  exact Submodule.subset_span ⟨j, hj.trans hmn, h⟩

theorem arrival_mem {m : ℕ} {x : V} (i : ℕ) (hx : x ∈ words K L m) :
    K (i + 1) x ∈ words K L (m + (i + 1)) := by
  have h : words K L m ≤ (words K L (m + (i + 1))).comap (K (i + 1)) := by
    apply Submodule.span_le.mpr
    rintro y ⟨j, hj, hy⟩
    exact Submodule.subset_span ⟨j + (i + 1), Nat.add_le_add_right hj _, History.step i hy⟩
  exact h hx

/-- The renewal equation respects the exact budget of additional steps. -/
theorem return_mem (hr : Renewal A K) (j : ℕ) {m : ℕ} {x : V} (hx : x ∈ words K L m) :
    A j x ∈ words K L (m + j) := by
  induction j using Nat.strong_induction_on generalizing m x with
  | h j ih =>
    cases j with
    | zero => simpa only [hr.1, LinearMap.id_apply, Nat.add_zero] using hx
    | succ n =>
      rw [hr.2 n, LinearMap.sum_apply]
      apply Submodule.sum_mem
      intro i hi
      have hi' := Finset.mem_range.mp hi
      have he : m + (i + 1) + (n - i) = m + (n + 1) := by omega
      have h := ih (n - i) (by omega) (arrival_mem i hx)
      rw [he] at h
      exact h

theorem orbit_le (hr : Renewal A K) {m : ℕ} (hW : W ⊆ words K L m) (n : ℕ) :
    orbit A W n ≤ words K L (m + n) := by
  apply Submodule.span_le.mpr
  rintro x ⟨j, hj, y, hy, rfl⟩
  exact words_mono (Nat.add_le_add_left hj m) (return_mem hr j (hW hy))

/-- For root recovery and cyclicity at length D - 1 each, the length
budget on histories is (D - 1) + (D - 1). -/
theorem finite_orbit (hr : Renewal A K) {m n : ℕ}
    (root : W ⊆ orbit A L m) (cyclic : orbit A W n = ⊤) : words K L (m + n) = ⊤ := by
  have start : L ⊆ words K L 0 := fun _ hx =>
    Submodule.subset_span ⟨0, le_rfl, History.start hx⟩
  have h := orbit_le hr start m
  rw [Nat.zero_add] at h
  have hW : W ⊆ words K L m := fun _ hx => h (root hx)
  apply top_unique
  rw [← cyclic]
  exact orbit_le hr hW n

theorem sector_full (hr : Renewal A K) {m n : ℕ}
    (root : W ⊆ orbit A L m) (cyclic : orbit A W n = ⊤)
    (input : L ⊆ S) (stable : ∀ i : ℕ, ∀ x ∈ S, K (i + 1) x ∈ S) : S = ⊤ := by
  apply top_unique
  rw [← finite_orbit hr root cyclic]
  apply Submodule.span_le.mpr
  rintro x ⟨j, hj, h⟩
  clear hj
  induction h with
  | start hx => exact input hx
  | step i _ ih => exact stable i _ ih

/-- Disjointness alone suffices, so a second orthogonal answer is impossible. -/
theorem no_second_answer (hr : Renewal A K) {m n : ℕ}
    (root : W ⊆ orbit A L m) (cyclic : orbit A W n = ⊤)
    (input : L ⊆ S) (stable : ∀ i : ℕ, ∀ x ∈ S, K (i + 1) x ∈ S)
    (h : Disjoint S T) : T = ⊥ := by
  simpa [sector_full hr root cyclic input stable] using h

end D0ArchiveOrbit
