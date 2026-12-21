import D0.Synthesis.EquivariantMatrixStructure
import D0.Claims.Signature31Split
import D0.Spectral.TransportClosedForm
import D0.Spectral.TransportNotGolden

/-!
# Six independent rational parameters for the scene

Same-zone transpositions give the block form. Uniform lift of a
three-by-three matrix acts on the zone constants. A scalar in each
zone acts on its sum-zero vectors. The product law and unique recovery
identify all equivariant matrices. Commuting also with `Adj31` reduces
the visible block to `aI+bQ+cQ²` by cyclicity of the first coordinate.
No irreducibility or spectral approximation is needed for this count.
-/

namespace D0.Spectral.JointCommutant

open D0.Spectral.DarkArchiveStructure
open D0.Synthesis.EquivariantSeamNoGo (Equivariant zone_swap)
open D0.Synthesis.EquivariantMatrixStructure

abbrev ZoneVector := Fin 3 → ℚ
abbrev Small := Matrix (Fin 3) (Fin 3) ℚ
abbrev Full := Matrix (Fin 33) (Fin 33) ℚ

abbrev Q := D0.Spectral.TransportClosedForm.Q

/-- The coefficients of `Q`'s characteristic polynomial `λ³ − 359λ − 2574`, via trace, the sum of
principal `2×2` minors, and the determinant. -/
theorem Q_charpoly_coeffs :
    Matrix.trace Q = 0 ∧ Matrix.det Q = 2574 := by
  refine ⟨?_, ?_⟩
  · simp [Q, TransportClosedForm.Q, Matrix.trace_fin_three]
  · simp [Q, TransportClosedForm.Q, Matrix.det_fin_three]; norm_num

/-- The sum of principal `2×2` minors of `Q`, from the entries of its definition. -/
theorem Q_minor_sum :
    ((0 * 0 - 11 * 9) + (0 * 0 - 13 * 9) + (0 * 0 - 13 * 11) : ℤ) = -359 := by decide

/-- The characteristic polynomial as an integer cubic. -/
def charQ (x : ℤ) : ℤ := x ^ 3 - 359 * x - 2574

theorem charQ_at_zone_sizes :
    charQ 9 ≠ 0 ∧ charQ 11 ≠ 0 ∧ charQ 13 ≠ 0 := by
  refine ⟨by norm_num [charQ], by norm_num [charQ], by norm_num [charQ]⟩

theorem no_rational_root (q : ℚ) : q^3 - 359*q - 2574 ≠ 0 :=
  TransportNotGolden.transport_no_rational_root q

theorem Q_charpoly :
    Q.charpoly = Polynomial.X^3 - (Polynomial.C 359 * Polynomial.X + Polynomial.C 2574) := by
  simp [Matrix.charpoly, Matrix.charmatrix, Matrix.det_fin_three, Q, TransportClosedForm.Q, map_ofNat]
  ring

/-- Matrices commuting with a given operator. -/
def central {n : ℕ} (A : Matrix (Fin n) (Fin n) ℚ) :=
  LinearMap.ker (LinearMap.mulRight ℚ A - LinearMap.mulLeft ℚ A)

theorem mem_central {n : ℕ} {M A : Matrix (Fin n) (Fin n) ℚ} :
    M ∈ central A ↔ M * A = A * M := by
  simp [central, sub_eq_zero]

/-- The first column of this polynomial is
`(a+216c, 9b+117c, 9b+99c)`. -/
def poly : ZoneVector →ₗ[ℚ] Small where
  toFun p := p 0 • (1 : Small) + p 1 • Q + p 2 • (Q * Q)
  map_add' := by intros; simp only [Pi.add_apply, add_smul]; abel
  map_smul' := by intros; simp [smul_add, mul_smul]

def readColumn (B : Small) : ZoneVector :=
  let c := (B 1 0 - B 2 0) / 18
  ![B 0 0 - 216*c, B 2 0 / 9 - 11*c, c]

theorem poly_commutes (p : ZoneVector) : poly p * Q = Q * poly p := by
  simp [poly, add_mul, mul_add, mul_assoc]

private lemma last3 {α : Type} (x : α) (v : Fin 2 → α) :
    Matrix.vecCons x v 2 = v 1 := rfl

theorem read_poly (p : ZoneVector) : readColumn (poly p) = p := by
  funext i
  fin_cases i <;>
    norm_num [readColumn, poly, Q, TransportClosedForm.Q, Matrix.mul_apply, Fin.sum_univ_three, Matrix.one_apply, last3, show (2 : Fin 3) ≠ 0 by decide] <;> ring!

private lemma poly_col (B : Small) (i : Fin 3) : poly (readColumn B) i 0 = B i 0 := by
  fin_cases i <;>
    norm_num [readColumn, poly, Q, TransportClosedForm.Q, Matrix.mul_apply, Fin.sum_univ_three, Matrix.one_apply, last3, show (2 : Fin 3) ≠ 0 by decide] <;> ring!

/-- `e₀,Qe₀,Q²e₀` span. A matrix commuting with Q is determined by column zero. -/
private lemma vanish (B : Small) (h : B * Q = Q * B) (h0 : ∀ i, B i 0 = 0) :
    B = 0 := by
  have hsq : B * (Q * Q) = (Q * Q) * B := by rw [← mul_assoc, h, mul_assoc, h, mul_assoc]
  ext i j
  have u := congrArg (fun A : Small => A i 0) h
  have v := congrArg (fun A : Small => A i 0) hsq
  norm_num [Matrix.mul_apply, Fin.sum_univ_three, Q, TransportClosedForm.Q, h0, last3] at u v
  fin_cases j <;> simp [h0] <;> linarith

theorem visible_polynomial {B : Small} (h : B * Q = Q * B) :
    B = poly (readColumn B) := by
  apply sub_eq_zero.mp
  apply vanish
  · rw [sub_mul, mul_sub, h, poly_commutes]
  · intro i
    simp [poly_col]

theorem visible_range : central Q = LinearMap.range poly := by
  ext B
  rw [mem_central, LinearMap.mem_range]
  exact ⟨fun h => ⟨readColumn B, (visible_polynomial h).symm⟩,
    by rintro ⟨p, rfl⟩; exact poly_commutes p⟩

theorem visible_centraliser_dim : Module.finrank ℚ (central Q) = 3 := by
  rw [visible_range, LinearMap.finrank_range_of_inj (Function.LeftInverse.injective read_poly)]
  simp [ZoneVector]

/-- Each source column is distributed uniformly on its zone. -/
def size (z : Fin 3) : ℚ :=
  (Finset.univ.filter (fun w : Fin 33 => zone w = z)).card

lemma size_values : size = ![9, 11, 13] := by
  funext i
  fin_cases i <;> decide

lemma size_ne (z : Fin 3) : size z ≠ 0 := by
  rw [size_values]
  fin_cases z <;> decide

def spread : Small →ₗ[ℚ] Full where
  toFun B := Matrix.of fun u v => B (zone u) (zone v) / size (zone v)
  map_add' := by intros; ext; simp [add_div]
  map_smul' := by intros; ext; simp [mul_div_assoc]

theorem spread_entry (B : Small) (u v : Fin 33) :
    spread B u v = B (zone u) (zone v) / size (zone v) := rfl

theorem spread_mul (B C : Small) : spread B * spread C = spread (B * C) := by
  ext u v
  simp only [spread_entry, Matrix.mul_apply, Finset.sum_div]
  rw [← Finset.sum_fiberwise Finset.univ zone]
  refine Finset.sum_congr rfl (fun z _ => ?_)
  rw [Finset.sum_congr rfl (g := fun _ => B (zone u) z / size z * (C z (zone v) / size (zone v)))
    (fun w hw => by rw [(Finset.mem_filter.mp hw).2])]
  rw [Finset.sum_const, nsmul_eq_mul]
  change size z * _ = _
  field_simp [size_ne z, size_ne (zone v)]

def layer (d : ZoneVector) : Full := Matrix.diagonal (d ∘ zone)

theorem layer_spread (d : ZoneVector) (B : Small) :
    layer d * spread B = spread (Matrix.diagonal d * B) := by
  ext u v
  simp [layer, Matrix.diagonal_mul, spread_entry, mul_div_assoc]

theorem spread_layer (B : Small) (d : ZoneVector) :
    spread B * layer d = spread (B * Matrix.diagonal d) := by
  ext u v
  simp [layer, Matrix.mul_diagonal, spread_entry, div_mul_eq_mul_div]

theorem layer_product (d e : ZoneVector) : layer d * layer e = layer (d*e) := by
  simp [layer, Matrix.diagonal_mul_diagonal, Pi.mul_def, Function.comp_def]

/-- An arbitrary visible block and three zone-wise scalars on contrasts. -/
def assemble : (Small × ZoneVector) →ₗ[ℚ] Full where
  toFun v := spread (v.1 - Matrix.diagonal v.2) + layer v.2
  map_add' := by
    intro x y
    ext u v
    simp [spread_entry, layer, Matrix.diagonal_apply]
    split_ifs <;> ring
  map_smul' := by
    intro r x
    ext u v
    simp [spread_entry, layer, Matrix.diagonal_apply]
    split_ifs <;> ring

theorem assemble_pair (B : Small) (d : ZoneVector) :
    assemble (B,d) = spread (B - Matrix.diagonal d) + layer d := rfl

theorem assemble_mul (B C : Small) (d e : ZoneVector) :
    assemble (B,d) * assemble (C,e) = assemble (B*C,d*e) := by
  simp only [assemble_pair, add_mul, mul_add, spread_mul, spread_layer, layer_spread,
    layer_product, sub_mul, mul_sub, Matrix.diagonal_mul_diagonal, map_sub, Pi.mul_def]
  abel

theorem assemble_symm (B : Small) (d : ZoneVector) : Equivariant (assemble (B,d)) := by
  intro a b hab u v
  simp [assemble_pair, spread_entry, layer, Matrix.diagonal_apply, zone_swap a b hab]

theorem assemble_injective : Function.Injective assemble := by
  rintro ⟨B,d⟩ ⟨C,e⟩ h
  have hd : d = e := by
    funext z
    have hi := congrArg (fun M : Full => M (rep z) (rep z)) h
    have ho := congrArg (fun M : Full => M (rep z) (rep2 z)) h
    simp [assemble_pair, spread_entry, layer,
      rep_zone, rep2_zone, rep_ne_rep2] at hi ho
    linarith
  subst e
  have hB : B = C := by
    rw [assemble_pair, assemble_pair, add_left_inj] at h
    ext i j
    have := congrArg (fun M : Full => M (rep i) (rep j)) h
    simpa [spread_entry, rep_zone, div_left_inj' (size_ne j)] using this
  rw [hB]

theorem assemble_eq (M : Full) (h : Equivariant M) :
    ∃ B d, assemble (B,d) = M := by
  let d : ZoneVector := fun i => diagC M i - offC M i
  let B : Small := Matrix.of fun i j =>
    (if i = j then offC M i else crossC M i j) * size j
  refine ⟨B + Matrix.diagonal d, d, ?_⟩
  rw [assemble_pair, add_sub_cancel_right]
  ext u v
  rw [equivariant_normal_form M h u v]
  by_cases huv : u = v
  · subst v
    simp [layer, spread_entry, B, d, size_ne]
  · by_cases hz : zone u = zone v <;> simp [layer, spread_entry, B, huv, hz, size_ne]

def invariantSpace : Submodule ℚ Full where
  carrier := {M | Equivariant M}
  zero_mem' := by intro a b h u v; rfl
  add_mem' {M N} h k := by
    intro a b hab u v
    exact congrArg₂ (· + ·) (h a b hab u v) (k a b hab u v)
  smul_mem' r M h := by
    intro a b hab u v
    exact congrArg (r • ·) (h a b hab u v)

theorem invariant_range : invariantSpace = LinearMap.range assemble := by
  ext M
  change Equivariant M ↔ ∃ p, assemble p = M
  exact ⟨fun h => by obtain ⟨B,d,w⟩ := assemble_eq M h; exact ⟨(B,d),w⟩,
    by rintro ⟨⟨B,d⟩,rfl⟩; exact assemble_symm B d⟩

theorem invariant_dimension : Module.finrank ℚ invariantSpace = 12 := by
  rw [invariant_range, LinearMap.finrank_range_of_inj assemble_injective]
  simp [Module.finrank_prod, Small, Module.finrank_matrix, ZoneVector]

def adjacency : Full := D0.Claims.Adj31

theorem adjacency_assembled : adjacency = assemble (Q,0) := by
  have h : ∀ i j : Fin 3, (if j = i then (0 : ℚ) else 1) = Q i j / size j := by
    rw [size_values]
    intro i j
    fin_cases i <;> fin_cases j <;> norm_num [Q, TransportClosedForm.Q]
  ext u v
  change (if zone u = zone v then (0 : ℚ) else 1) = _
  simp [assemble_pair, layer, spread_entry, ← h, eq_comm]

def jointSpace : Submodule ℚ Full := invariantSpace ⊓ central adjacency

theorem commutes_iff (B : Small) (d : ZoneVector) :
    assemble (B,d) ∈ central adjacency ↔ B * Q = Q * B := by
  rw [mem_central, adjacency_assembled, assemble_mul, assemble_mul,
    assemble_injective.eq_iff]
  simp

def jointMap := poly.prodMap (LinearMap.id : ZoneVector →ₗ[ℚ] ZoneVector)

theorem joint_range : jointSpace = LinearMap.range (assemble.comp jointMap) := by
  ext M
  change (Equivariant M ∧ M ∈ central adjacency) ↔ ∃ p, assemble (jointMap p) = M
  constructor
  · rintro ⟨h,k⟩
    obtain ⟨B,d,rfl⟩ := assemble_eq M h
    exact ⟨(readColumn B, d), congrArg (fun T => assemble (T,d))
      (visible_polynomial ((commutes_iff B d).mp k)).symm⟩
  · rintro ⟨⟨p,d⟩,rfl⟩
    exact ⟨assemble_symm (poly p) d, (commutes_iff _ _).mpr (poly_commutes p)⟩

theorem joint_commutant_dimension : Module.finrank ℚ jointSpace = 6 := by
  have hi : Function.Injective jointMap :=
    (Function.LeftInverse.injective read_poly).prodMap Function.injective_id
  have hh : Function.Injective (assemble.comp jointMap) := fun _ _ h => hi (assemble_injective h)
  rw [joint_range, LinearMap.finrank_range_of_inj hh]
  simp [Module.finrank_prod, ZoneVector]

/-- On zone-constant vectors the visible block acts by B. -/
theorem assemble_on_zones (B : Small) (d : ZoneVector) :
    assemble (B,d) * D0.Claims.Cind31 = D0.Claims.Cind31 * B := by
  have h (T : Small) : spread T * D0.Claims.Cind31 = D0.Claims.Cind31 * T := by
    ext u j
    simp only [Matrix.mul_apply, spread_entry, D0.Claims.Cind31, Matrix.of_apply]
    change (∑ w, T (zone u) (zone w) / size (zone w) * (if zone w = j then 1 else 0)) =
      ∑ i, (if zone u = i then 1 else 0) * T i j
    simp only [mul_ite, mul_one, mul_zero, ← Finset.sum_filter, ite_mul, one_mul, zero_mul]
    rw [Finset.sum_congr rfl (g := fun _ => T (zone u) j / size j)
      (fun w hw => by rw [(Finset.mem_filter.mp hw).2])]
    rw [Finset.sum_const, nsmul_eq_mul, Finset.sum_filter]
    change size j * _ = _
    simp
    field_simp [size_ne j]
  have hD : layer d * D0.Claims.Cind31 = D0.Claims.Cind31 * Matrix.diagonal d := by
    ext u j
    rw [layer, Matrix.diagonal_mul, Matrix.mul_diagonal]
    change d (zone u) * (if zone u = j then 1 else 0) =
      (if zone u = j then 1 else 0) * d j
    by_cases hz : zone u = j <;> simp [hz]
  rw [assemble_pair, Matrix.add_mul, h, hD, Matrix.mul_sub, sub_add_cancel]

/-- On vectors with zero sum in every zone the scalars act independently. -/
theorem assemble_on_contrasts (B : Small) (d : ZoneVector)
    (v : Fin 33 → ℚ) (hv : ∀ z, zoneSum v z = 0) (u : Fin 33) :
    (assemble (B,d)).mulVec v u = d (zone u) * v u := by
  have h := archive_scalar_action _ (assemble_symm B d) v hv u
  refine h.trans ?_
  simp [diagC, offC, assemble_pair, layer, spread_entry, rep_zone, rep2_zone, rep_ne_rep2]

theorem archive_block_dims :
    (9 - 1 = 8) ∧ (11 - 1 = 10) ∧ (13 - 1 = 12) ∧ (8 + 10 + 12 = 30) := by
  refine ⟨by decide, by decide, by decide, by decide⟩

theorem joint_commutant :
    Module.finrank ℚ invariantSpace = 12 ∧
    Module.finrank ℚ jointSpace = 6 ∧
    Module.finrank ℚ (central Q) = 3 ∧
    jointSpace = LinearMap.range (assemble.comp jointMap) :=
  ⟨invariant_dimension, joint_commutant_dimension, visible_centraliser_dim, joint_range⟩

end D0.Spectral.JointCommutant
