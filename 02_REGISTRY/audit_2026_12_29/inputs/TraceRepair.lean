import D0.Geometry.EdgeStiffnessOrigin

/- Replace the premise h_transparent by the actual necessary and sufficient
   condition. The proof below never uses the published conditional lemma. -/
namespace D0Audit
open D0.Geometry D0.Matter Matrix
variable {n : Type} [Fintype n] [DecidableEq n]

theorem projection_adjoint (H M : Matrix n n ℝ) :
    trace (H * symmOffDiagPart M) = trace (symmOffDiagPart H * M) := by
  let f := fun i j => H i j * symmOffDiagPart M j i - symmOffDiagPart H i j * M j i
  have h : ∀ i j, f i j = -f j i := by
    intro i j
    by_cases a : i = j
    · subst j; simp [f, symmOffDiagPart]
    · simp only [f, symmOffDiagPart, if_neg a, if_neg (Ne.symm a)]
      ring
  have total : (∑ i, ∑ j, f i j) = -∑ i, ∑ j, f i j := by
    calc
      _ = ∑ i, ∑ j, -f j i := by
        exact Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => h i j))
      _ = _ := by simp only [Finset.sum_neg_distrib]; rw [Finset.sum_comm]
  have hsum : (∑ i, ∑ j, f i j) = 0 := by linarith
  apply sub_eq_zero.mp
  simpa only [f, Matrix.trace, Matrix.diag_apply, Matrix.mul_apply,
    Finset.sum_sub_distrib] using hsum

theorem projection_iff (H : Matrix n n ℝ) :
    (∀ M, trace (H * symmOffDiagPart M) = trace (H * M)) ↔ isSymmOffDiag H := by
  have eq : (∀ M, trace (H * symmOffDiagPart M) = trace (H * M)) ↔
      symmOffDiagPart H = H := by
    simp_rw [projection_adjoint H, Matrix.ext_iff_trace_mul_right]
  rw [eq]
  constructor
  · intro hp
    exact hp ▸ symmOffDiagPart_is_symmOffDiag H
  · rintro ⟨hs,hd⟩
    ext i j
    by_cases hij : i = j
    · subst j; simp [symmOffDiagPart,hd]
    · have hji : H j i = H i j := congr_fun (congr_fun hs i) j
      simp only [symmOffDiagPart, if_neg hij, hji]
      ring

theorem edge_energy (B H : Matrix n n ℝ) (h : isSymmOffDiag H) :
    trace (H * edgeStiffness (capacityCore B) H) =
      trace ((H * B).transpose * (H * B)) := by
  let P := capacityCore B
  have cyclic : trace (H * (P * H)) = trace (H * (H * P)) :=
    trace_mul_cycle' H P H
  have first : trace (H * (H * P)) = trace ((H * B).transpose * (H * B)) := by
    unfold P capacityCore
    rw [Matrix.transpose_mul, h.1, Matrix.mul_assoc B.transpose H (H * B), trace_mul_comm B.transpose]
    simp only [Matrix.mul_assoc]
  change trace (H * ((1/2 : ℝ) • symmOffDiagPart (H * P + P * H))) = _
  rw [Matrix.mul_smul, Matrix.trace_smul, (projection_iff H).mpr h,
      Matrix.mul_add, Matrix.trace_add, cyclic, first, smul_eq_mul]
  ring

theorem edge_energy_nonneg (B H : Matrix n n ℝ) (h : isSymmOffDiag H) :
    0 ≤ trace (H * edgeStiffness (capacityCore B) H) := by
  rw [edge_energy B H h]
  exact D0.Matter.trace_transpose_mul_self_nonnegative (H * B)

theorem edge_energy_zero_iff (B H : Matrix n n ℝ) (h : isSymmOffDiag H) :
    trace (H * edgeStiffness (capacityCore B) H) = 0 ↔ H * B = 0 := by
  rw [edge_energy B H h]
  exact D0.Geometry.trace_transpose_mul_self_eq_zero_iff _

#print axioms projection_iff
#print axioms edge_energy
#print axioms edge_energy_nonneg
#print axioms edge_energy_zero_iff
end D0Audit
