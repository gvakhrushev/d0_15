import D0PhiAssay

/-! Same paid preparation. Keep *all* the word labels in the finite
question rather than selecting a convenient displacement or a field.
The actual number of copies must already have been counted in the bill. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution Filter Topology

noncomputable section
variable {F : Family} {A V : ℝ} {J : ℕ} {l : Log}
  {a : Sequence F (fun _ => 0) V} (s : Assay a A J l)

abbrev Names (F : Family) (l : Log) (J : ℕ) (t : F.Tape) (k : ℕ) :=
  Fin (F.extraCopies t k + 1) × Word (2 * pairs l (J+k))

def unwrap (F : Family) (l : Log) (J : ℕ) (t : F.Tape) (k : ℕ) :
    Fin (Fintype.card (Names F l J t k) - 1 + 1) ≃ Names F l J t k :=
  (finCongr (Nat.sub_add_cancel (Fintype.card_pos : 0 < Fintype.card
    (Names F l J t k)))).trans (Fintype.equivFin _).symm

/-- The two answers have to agree at a given level. Neither the sign
of a common answer nor agreement *between* levels is part of the rule. -/
def compared : Family :=
  { F with
    issued := fun t => ∀ k, conflict s t k = 0
    extraCopies := fun t k => Fintype.card (Names F l J t k) - 1
    question := fun t k c i r =>
      let u := unwrap F l J t k c
      s.test t k (u.1,i,r) (walk _ u.2) }

theorem reads_every (t : F.Tape) :
    (compared s).tests t Reading.possible ↔ ∀ k w, result s t k (walk (2*pairs l (J+k)) w) := by
  constructor
  · intro h k w i
    obtain ⟨c,hc⟩ := (unwrap F l J t k).surjective (i.1,w)
    have z := h k c i.2.1 i.2.2
    simp only [compared,hc] at z
    exact z
  · intro h k c i r
    let u := unwrap F l J t k c
    exact h k u.2 (u.1,i,r)

theorem compared_issued (t : F.Tape) :
    (compared s).issued t ↔ (compared s).tests t Reading.possible :=
  ((forall_congr' fun k => unanimous _ (balance_pass s t k))).trans (reads_every s t).symm

theorem compared_admission : (compared s).Admission :=
  ⟨fun t => (compared_issued s t).mp,fun t _ => (compared_issued s t).mpr⟩

theorem pair_budget (l : Log) {j z : ℕ} (h : can (2*pairs l j) z) :
    (z:ℝ) + 1 ≤ 3 * 2^j := by
  have u := slow l j
  have v := Nat.one_le_pow j 2 (by decide)
  exact_mod_cast (by have := h.1; omega : z + 1 ≤ 3 * 2^j)

theorem afford (t : F.Tape) (k : ℕ) (nonneg : 0 ≤ A)
    (mesh : 2^(J+k) * (3 * A * standardMesh J k) ≤ V)
    (good : ∀ i, unitBill a t k i ≤ A * standardMesh J k) : conflict s t k = 0 := by
  apply all_answer
  intro z hit i
  rw [assay_iff]
  have e := (abs_le.mp (s.linear t k i z hit)).2
  have v : 0 ≤ standardMesh J k := by unfold standardMesh; positivity
  calc
    _ ≤ ((z:ℝ)+1) * (A * standardMesh J k) := by
      have h := mul_le_mul_of_nonneg_left (good i) (Nat.cast_nonneg (α := ℝ) z)
      linarith
    _ ≤ (3 * 2^(J+k)) * (A * standardMesh J k) :=
      mul_le_mul_of_nonneg_right (pair_budget l hit) (mul_nonneg nonneg v)
    _ = 2^(J+k) * (3 * A * standardMesh J k) := by ring
    _ ≤ V := mesh

theorem agreement_execution (chart : ChartData F) (sep : separates l) (nonneg : 0 ≤ A)
    (mesh : ∀ k, 2^(J+k) * (3 * A * standardMesh J k) ≤ V)
    (samples : ∀ x, (∀ i u, chart.E x i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      ∀ k i, unitBill a t k i ≤ A * standardMesh J k) :
    (compared s).Limits ∧ (compared s).Admission ∧
    (compared s).Work ∧ (compared s).Conclusion := by
  have paid := work a
  have w : (compared s).Work := ⟨paid.positive,paid.right,paid.residual⟩
  have lim : (compared s).Limits := by
    refine ⟨?_,?_,?_,?_,?_⟩
    · obtain ⟨x,h,z⟩ := chart.curved
      exact ⟨x,h,fun i => (chart.names x i).mpr (z i)⟩
    · obtain ⟨t,x,i,u,tx,bad⟩ := chart.probe
      exact ⟨t,x,tx,fun sol => bad ((chart.names x i).mp (sol i) u)⟩
    · intro t h
      have ok : ∀ k, conflict s t k = 0 :=
        (compared_issued s t).mpr (((compared s).capacity t).mpr h)
      exact (F.transfer paid t).mp
        (reproducible s sep t (by rw [funext ok]; exact tendsto_const_nhds))
    · intro t x tx small
      exact (eliminate chart t x tx small).2
    · intro x sol
      obtain ⟨t,h,tx,e⟩ := samples x (fun i => (chart.names x i).mp (sol i))
      exact ⟨t,h,tx,((compared s).capacity t).mp
        ((compared_issued s t).mp (fun k => afford s t k nonneg (mesh k) (e k)))⟩
  exact ⟨lim,compared_admission s,w,(compared s).sameFamily lim (compared_admission s) w⟩

/-- The same mesh bound as the existing regular construction, applied
only to estimate the *number of pairs*. Here T/M² stays exactly one. -/
theorem start_agreement (A V : ℝ) (v : 0 < V) (pos : 0 ≤ A) :
    ∃ J, ∀ k : ℕ, 2^(J+k) * (3 * A * standardMesh J k) ≤ V := by
  obtain ⟨J,b,e,h⟩ := start_334 V (3*A) v (by positivity)
  exact ⟨J,fun k => by simpa only [usual_width,e,h] using b.budget k⟩

end
end D0.PhiTest
