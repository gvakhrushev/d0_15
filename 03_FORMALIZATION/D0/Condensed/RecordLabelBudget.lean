import D0.Condensed.RecordNoise
import Mathlib.Data.Nat.ModEq
import Mathlib.Data.Set.Card

/-!
# Exact label budget at arbitrary precision

For any K (including zero), the test counts different cut answers.
Necessity quantifies over all encoders on the full tape.
The rank modulo K realizes the upper bound without seeing the noise.
-/

namespace D0.Condensed.Records

open Function

noncomputable section

def possible (h : ℕ) (ε y : ℝ) : Set (List Bool) :=
  cut h '' {s | |y - z s| ≤ ε}

theorem finite_possible (h : ℕ) (ε y : ℝ) : (possible h ε y).Finite :=
  (cut_local h).range_finite.subset (Set.image_subset_range _ _)

def CanLabel (h K : ℕ) (ε : ℝ) : Prop :=
  ∃ (b : History → Fin K) (D : Fin K → ℝ → List Bool),
    ∀ s y, |y - z s| ≤ ε → D (b s) y = cut h s

theorem occupancy_bound {h K : ℕ} {ε : ℝ} (ok : CanLabel h K ε) (y : ℝ) :
    (possible h ε y).ncard ≤ K := by
  obtain ⟨b, D, hd⟩ := ok
  have hs : possible h ε y ⊆ (fun i => D i y) '' (Set.univ : Set (Fin K)) := by
    rintro _ ⟨s, he, rfl⟩
    exact ⟨b s, Set.mem_univ _, hd s y he⟩
  calc
    _ ≤ ((fun i => D i y) '' (Set.univ : Set (Fin K))).ncard := Set.ncard_le_ncard hs
    _ ≤ (Set.univ : Set (Fin K)).ncard := Set.ncard_image_le
    _ = K := by simp [Nat.card_eq_fintype_card]

/-- All intermediate ranks fit the same closed reading. -/
theorem possible_between {h : ℕ} {ε y : ℝ} {s t : History}
    (hs : |y - z s| ≤ ε) (ht : |y - z t| ≤ ε)
    (u : History) (hl : index h s ≤ index h u) (hr : index h u ≤ index h t) :
    cut h u ∈ possible h ε y := by
  have hc : Compatible h ε (label h u) y (cut h u) := by
    refine ⟨⟨u,rfl⟩, rfl, ?_, ?_⟩
    · linarith [ordered_left hr, (abs_le.mp ht).1]
    · linarith [ordered_right hl, (abs_le.mp hs).2]
  obtain ⟨v, hv, _, he⟩ := (compatible_iff ((abs_nonneg _).trans hs) _ _).mp hc
  exact ⟨v, he, hv⟩

def residue (h K : ℕ) (pos : 0 < K) (s : History) : Fin K :=
  ⟨index h s % K, Nat.mod_lt _ pos⟩

private theorem crowd {h K : ℕ} {ε y : ℝ} {s t : History}
    (hs : |y - z s| ≤ ε) (ht : |y - z t| ≤ ε)
    (gap : index h s + K ≤ index h t) :
    K + 1 ≤ (possible h ε y).ncard := by
  have he (i : Fin (K+1)) : ∃ u, index h u = index h s + i.val :=
    index_onto h _ (by have := index_lt h t; omega)
  choose u hu using he
  let f := fun i => cut h (u i)
  have sub : Set.range f ⊆ possible h ε y := by
    rintro _ ⟨i, rfl⟩
    exact possible_between hs ht (u i) (by rw [hu]; omega) (by rw [hu]; omega)
  have hi : Injective f := by
    intro i j e
    have heq := (index_eq_iff h (u i) (u j)).mpr e
    rw [hu, hu, Nat.add_left_cancel_iff] at heq
    exact Fin.ext heq
  have H := Set.ncard_le_ncard sub (finite_possible _ _ _)
  simpa only [Set.ncard_range_of_injective hi, Nat.card_eq_fintype_card, Fintype.card_fin] using H

theorem residue_unique {h K : ℕ} (pos : 0 < K) {ε y : ℝ}
    (size : (possible h ε y).ncard ≤ K) {s t : History}
    (hs : |y - z s| ≤ ε) (ht : |y - z t| ≤ ε) (he : residue h K pos s = residue h K pos t) :
    cut h s = cut h t := by
  have hmod : Nat.ModEq K (index h s) (index h t) := congrArg Fin.val he
  rcases lt_trichotomy (index h s) (index h t) with lt | eq | gt
  · have hd := Nat.le_of_dvd (Nat.sub_pos_of_lt lt) ((Nat.modEq_iff_dvd' lt.le).mp hmod)
    have := crowd (h := h) (K := K) hs ht (by omega)
    omega
  · exact (index_eq_iff _ _ _).mp eq
  · have hd := Nat.le_of_dvd (Nat.sub_pos_of_lt gt) ((Nat.modEq_iff_dvd' gt.le).mp hmod.symm)
    have := crowd (h := h) (K := K) ht hs (by omega)
    omega

open scoped Classical in
def residueRead (h K : ℕ) (ε : ℝ) (b : Fin K) (y : ℝ) : List Bool :=
  if ex : ∃ u ∈ possible h ε y, rank h u % K = b.val then ex.choose else []

theorem label_budget (h K : ℕ) (ε : ℝ) (he : 0 ≤ ε) :
    CanLabel h K ε ↔ ∀ y, (possible h ε y).ncard ≤ K := by
  refine ⟨occupancy_bound, fun H => ?_⟩
  have h0 : cut h allA ∈ possible h ε (z allA) :=
    ⟨allA, by change |z allA - z allA| ≤ ε; simpa using he, rfl⟩
  have hp : 0 < K := lt_of_lt_of_le
    (Nat.pos_of_ne_zero (Set.ncard_ne_zero_of_mem h0 (finite_possible _ _ _))) (H _)
  refine ⟨residue h K hp, residueRead h K ε, fun s y hs => ?_⟩
  have ex : ∃ u ∈ possible h ε y, rank h u % K = (residue h K hp s).val :=
    ⟨cut h s, ⟨s, hs, rfl⟩, rfl⟩
  rw [residueRead, dif_pos ex]
  obtain ⟨t, ht, hu⟩ := ex.choose_spec.1
  rw [← hu]
  apply residue_unique hp (H y) ht hs
  apply Fin.ext
  change rank h (cut h t) % K = _
  rw [hu]
  exact ex.choose_spec.2

end
end D0.Condensed.Records
