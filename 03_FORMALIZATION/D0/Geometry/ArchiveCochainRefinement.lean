import D0.Geometry.ArchiveCubicalDifferential
import D0.Geometry.ArchiveGradedRefinementChainMap
import D0.Geometry.ArchiveLaplacianRG
import D0.Geometry.ArchiveMetricMeasureHodgeLift
import D0.Geometry.ArchiveRefinementHodgeWeights

/-! Component-field refinement for the actual scaled forward differential.
See A4D_NATIVE_COCHAIN_REFINEMENT, §§1–2. A vertex is copied and a new
edge carries zero. Each occupied direction contributes one ratio of scales.
The earlier archive_graded_refinement_chain_map_owner counts sectors only. -/

namespace D0.Geometry.CochainRefinement

noncomputable section

variable {n : ℕ}

/-- Collapse the last point of the fine cycle onto zero in each role. -/
def project (n : ℕ) (y : ArchiveRolePhaseGroup (n+1)) : ArchiveRolePhaseGroup n :=
  fun r => ((y r).val : ZMod (archiveFibers n))

theorem project_fin (n : ℕ) (y : ArchiveRolePhaseGroup (n+1)) (r : Role) :
    project n y r = finZModEquiv n
      (archiveRGPhaseProjection n ((finZModEquiv (n+1)).symm (y r))) := by
  apply ZMod.val_injective
  rw [project, ZMod.val_natCast]
  rfl

private lemma shift (y : ArchiveRolePhaseGroup (n+1)) (r : Role) :
    project n (roleTranslatePlus (n+1) r y) =
      if (y r).val < archiveFibers n then roleTranslatePlus n r (project n y)
      else project n y := by
  have hl := ZMod.val_lt (y r)
  have step : (1 : ZMod (archiveFibers (n+1))).val = 1 := by
    exact (ZMod.val_one_eq_one_mod _).trans (Nat.mod_eq_of_lt (by unfold archiveFibers; omega))
  funext s
  by_cases hs : s = r
  · subst s
    simp only [roleTranslatePlus, roleTranslate, roleStep, project, Pi.add_apply, ite_apply,
      if_true, ZMod.val_add, step]
    split
    next h =>
      rw [Nat.mod_eq_of_lt (by unfold archiveFibers at *; omega)]
      simp
    next h =>
      have ht : (y r).val = archiveFibers n := by unfold archiveFibers at *; omega
      rw [ht, show archiveFibers n + 1 = archiveFibers (n+1) from rfl, Nat.mod_self]
      simp
  split <;> simp [roleTranslatePlus, roleTranslate, roleStep, project, hs]

/-- All edges in the occupied directions were already present on the coarse cycle. -/
def retained (n : ℕ) (y : ArchiveRolePhaseGroup (n+1)) (S : ArchiveFockState) : Prop :=
  ∀ r, S r = true → (y r).val < archiveFibers n

def ratio (n : ℕ) : ℝ := forwardDifferenceScale (n+1) / forwardDifferenceScale n

open scoped Classical in
def lift (n : ℕ) (ψ : ArchiveCochain n) : ArchiveCochain (n+1) :=
  fun p => if retained n p.1 p.2 then ratio n ^ fockDegree p.2 * ψ (project n p.1, p.2)
           else 0

open scoped Classical

private lemma block (r : Role) (S T : ArchiveFockState) (y : ArchiveRolePhaseGroup (n+1))
    (ψ : ArchiveCochain n) (h : carCreate r S T ≠ 0) :
    forwardDifference (n+1) r (fun z => lift n ψ (z,T)) y =
      if retained n y S then ratio n ^ fockDegree S *
        forwardDifference n r (fun x => ψ (x,T)) (project n y) else 0 := by
  classical
  have hs : S r = true ∧ T r = false ∧ ∀ s, s ≠ r → T s = S s := by
    by_contra hh
    exact h (if_neg hh)
  obtain ⟨hs, ht, eq⟩ := hs
  have deg : fockDegree S = fockDegree T + 1 := by
    have e : Finset.univ.filter (fun s => S s = true) =
        insert r (Finset.univ.filter (fun s => T s = true)) := by
      ext s
      by_cases he : s = r
      · simp [he, hs]
      simp [he, eq s he]
    unfold fockDegree
    rw [e, Finset.card_insert_of_notMem (by simp [ht])]
  have same : retained n (roleTranslatePlus (n+1) r y) T ↔ retained n y T := by
    have step (s) (hon : T s = true) : roleTranslatePlus (n+1) r y s = y s := by
      have he : s ≠ r := by
        intro e
        rw [e, ht] at hon
        contradiction
      simp [roleTranslatePlus, roleTranslate, roleStep, he]
    exact ⟨fun a s hp => (step s hp) ▸ a s hp, fun a s hp => (step s hp).symm ▸ a s hp⟩
  have more : retained n y S ↔ retained n y T ∧ (y r).val < archiveFibers n := by
    constructor
    · intro a
      refine ⟨fun s hst => ?_, a r hs⟩
      by_cases he : s = r
      · simp [he, ht] at hst
      exact a s ((eq s he).symm.trans hst)
    rintro ⟨a, b⟩ s hss
    by_cases he : s = r
    · exact he.symm ▸ b
    exact a s ((eq s he).trans hss)
  have scale : forwardDifferenceScale (n+1) = ratio n * forwardDifferenceScale n := by
    unfold ratio
    rw [div_mul_cancel₀]
    unfold forwardDifferenceScale archiveFibers
    positivity
  simp only [forwardDifference, lift, shift, same, more, deg, scale]
  split_ifs <;> first | ring1 | tauto

theorem dForward_lift (n : ℕ) (ψ : ArchiveCochain n) :
    dForward (n+1) (lift n ψ) = lift n (dForward n ψ) := by
  funext ⟨y,S⟩
  simp only [dForward, lift, forwardCreateDirection, Finset.mul_sum]
  split
  next a =>
    refine Finset.sum_congr rfl fun r _ => Finset.sum_congr rfl fun T _ => ?_
    by_cases h : carCreate r S T = 0
    · rw [h, zero_mul, zero_mul, mul_zero]
    have hh := block r S T y ψ h
    unfold lift at hh
    rw [hh, if_pos a, mul_left_comm]
  next a =>
    refine Finset.sum_eq_zero fun r _ => Finset.sum_eq_zero fun T _ => ?_
    by_cases h : carCreate r S T = 0
    · rw [h, zero_mul]
    have hh := block r S T y ψ h
    unfold lift at hh
    rw [hh, if_neg a, mul_zero]

/-! ## Counting measure and the degree factors -/

open scoped Matrix

abbrev Phase (n : ℕ) := ZMod (archiveFibers n)

/-- One sector, with per-edge scale a. Set a = 1 for integrated cochains. -/
def sector (n : ℕ) (a : ℝ) (S : ArchiveFockState) :
    Matrix (ArchiveRolePhaseGroup (n+1)) (ArchiveRolePhaseGroup n) ℝ :=
  fun y x => if retained n y S then
    if project n y = x then a ^ fockDegree S else 0
  else 0

theorem sector_lift (n : ℕ) (S : ArchiveFockState) (ψ : ArchiveCochain n)
    (y : ArchiveRolePhaseGroup (n+1)) :
    (sector n (ratio n) S *ᵥ (fun x => ψ (x,S))) y = lift n ψ (y,S) := by
  by_cases h : retained n y S <;> simp [Matrix.mulVec, dotProduct, sector, lift, h, ite_mul]

private lemma phase_sum (n : ℕ) (f : Phase (n+1) → ℝ) :
    (∑ z, f z) = (∑ i : Fin (archiveFibers n), f (finZModEquiv (n+1) (Fin.castSucc i))) +
       f (finZModEquiv (n+1) (Fin.last (archiveFibers n))) := by
  rw [← Equiv.sum_comp (finZModEquiv (n+1)) f]
  exact Fin.sum_univ_castSucc (fun i : Fin (archiveFibers n + 1) => f (finZModEquiv (n+1) i))

private def mask (n : ℕ) (b : Bool) (y : Phase (n+1)) (x : Phase n) : ℝ :=
  if (b = true → y.val < archiveFibers n) ∧ (y.val : Phase n) = x then 1 else 0

private lemma mask_sum (n : ℕ) (x : Phase n) (b : Bool) :
    (∑ y, mask n b y x) = 1 + if b = false ∧ x = 0 then 1 else 0 := by
  rw [phase_sum]
  have step (i : Fin (archiveFibers n)) :
      mask n b (finZModEquiv (n+1) (Fin.castSucc i)) x =
        if i = (finZModEquiv n).symm x then 1 else 0 := by
    have hi : (finZModEquiv (n+1) (Fin.castSucc i)).val = i.val := rfl
    have hv : (i.val : Phase n) = finZModEquiv n i := by
      apply ZMod.val_injective
      rw [ZMod.val_natCast, Nat.mod_eq_of_lt i.isLt]
      rfl
    simp [mask, hi, i.isLt, hv, Equiv.eq_symm_apply]
  have he : (finZModEquiv (n+1) (Fin.last (archiveFibers n))).val = archiveFibers n := rfl
  simp only [step, Finset.sum_ite_eq', Finset.mem_univ, if_true]
  cases b <;> simp [mask, he, Phase, eq_comm]

theorem gram (n : ℕ) (a : ℝ) (S : ArchiveFockState) (x z : ArchiveRolePhaseGroup n) :
    ((sector n a S)ᵀ * sector n a S) x z =
      if x = z then (a^2)^fockDegree S *
        ∏ r, (1 + if S r = false ∧ x r = 0 then (1:ℝ) else 0)
      else 0 := by
  rw [Matrix.mul_apply]
  by_cases hx : x = z
  · subst z
    rw [if_pos rfl]
    simp_rw [← mask_sum n]
    rw [Fintype.prod_sum (κ := fun _ : Role => Phase (n+1))
      (fun r y => mask n (S r) y (x r)), Finset.mul_sum]
    refine Finset.sum_congr rfl fun y _ => ?_
    simp only [Matrix.transpose_apply, sector, mask, Fintype.prod_boole, forall_and,
      ← funext_iff]
    unfold retained project
    rw [← pow_mul, mul_comm 2, pow_mul]
    split_ifs <;> first | ring1 | grind
  rw [if_neg hx]
  refine Finset.sum_eq_zero fun y _ => ?_
  simp only [Matrix.transpose_apply, sector]
  split_ifs <;> first | ring1 | grind

private lemma perRole (n : ℕ) (b : Bool) :
    (∑ i : Phase n, (1 + if b = false ∧ i = 0 then (1:ℝ) else 0)) =
      if b = true then (archiveFibers n : ℝ) else (archiveFibers n : ℝ) + 1 := by
  cases b <;> simp [Finset.sum_add_distrib, Phase, ZMod.card]

theorem sector_trace (n : ℕ) (a : ℝ) (S : ArchiveFockState) :
    ((sector n a S)ᵀ * sector n a S).trace =
      ∏ r, if S r = true then a^2 * (archiveFibers n : ℝ) else (archiveFibers n : ℝ) + 1 := by
  have deg : (a^2)^fockDegree S = ∏ r, if S r then a^2 else 1 := by
    simp [fockDegree, ← Finset.prod_filter]
  simp only [Matrix.trace, Matrix.diag_apply, gram, if_true, ← Finset.mul_sum, deg]
  rw [← Fintype.prod_sum (κ := fun _ : Role => Phase n)
    (fun r i => 1 + if S r = false ∧ i = 0 then (1:ℝ) else 0)]
  rw [← Finset.prod_mul_distrib]
  refine Finset.prod_congr rfl fun r _ => ?_
  rw [perRole]
  split <;> simp

/-- b = 1 counts sites. b = 1/L removes the occupied directions from each trace. -/
def totalTrace (n : ℕ) (a b : ℝ) :=
  ∑ S : ArchiveFockState, b ^ fockDegree S * ((sector n a S)ᵀ * sector n a S).trace

theorem trace_formula (n : ℕ) (a b : ℝ) :
    totalTrace n a b = ((archiveFibers n : ℝ) + 1 + b * (a^2 * archiveFibers n))^4 := by
  let f (_ : Role) (s : Bool) : ℝ :=
    if s then b * (a^2 * archiveFibers n) else (archiveFibers n : ℝ) + 1
  have h (S : ArchiveFockState) :
      b ^ fockDegree S * ((sector n a S)ᵀ * sector n a S).trace =
        ∏ r, f r (S r) := by
    have deg : b^fockDegree S = ∏ r, if S r then b else 1 := by
      simp [fockDegree, ← Finset.prod_filter]
    rw [sector_trace, deg, ← Finset.prod_mul_distrib]
    refine Finset.prod_congr rfl fun r _ => ?_
    cases S r <;> simp [f]
  simp only [totalTrace, h]
  rw [← Fintype.prod_sum (κ := fun _ : Role => Bool) f]
  simp [f, add_comm]

theorem first_traces :
    totalTrace 0 1 1 = 625 ∧
    totalTrace 0 1 (1/2) = (totalHodgeGramTraceSum : ℝ) ∧
    totalTrace 0 (ratio 0) 1 = 50625/16 := by
  norm_num [trace_formula, ratio, forwardDifferenceScale, archiveFibers,
    total_hodge_gram_trace_sum_eq]

/-- The metric-measure formula of §4 applied to the actual sector Gram.
The factors are those of the duplication map. No physical choice of lift
or metric follows from this identity. -/
def mass (x : ArchiveRolePhaseGroup n) (r : Role) : ℝ :=
  1 + if x r = 0 then 1 else 0

theorem gram_metric_measure (n : ℕ) (a : ℝ) (S : ArchiveFockState) (x : ArchiveRolePhaseGroup n) :
    let μ := ∏ r, mass x r
    let occupied := Finset.univ.filter (fun r => S r = true)
    ((sector n a S)ᵀ * sector n a S) x x =
      hodgeMetricMeasureWeight (fockDegree S) μ (∏ r ∈ occupied, a^2 * (μ / mass x r)) := by
  intro μ occupied
  have nz (r : Role) : mass x r ≠ 0 := by unfold mass; split <;> norm_num
  have all : μ ≠ 0 := Finset.prod_ne_zero_iff.mpr fun r _ => nz r
  have part : (∏ r ∈ occupied, mass x r) ≠ 0 := Finset.prod_ne_zero_iff.mpr fun r _ => nz r
  have remaining :
      (∏ r, (1 + if S r = false ∧ x r = 0 then (1:ℝ) else 0)) =
        μ / ∏ r ∈ occupied, mass x r := by
    apply (eq_div_iff part).mpr
    have hprod : (∏ r, (1 + if S r = false ∧ x r = 0 then (1:ℝ) else 0)) =
        ∏ r ∈ Finset.univ \ occupied, mass x r := by
      rw [Finset.sdiff_eq_filter, Finset.prod_filter]
      refine Finset.prod_congr rfl fun r _ => ?_
      cases h : S r <;> simp [occupied, h, mass]
    rw [hprod, Finset.prod_sdiff (Finset.subset_univ occupied)]
  have pow : μ ^ (1 - (occupied.card : ℤ)) * μ ^ occupied.card = μ := by
    rw [← zpow_natCast, ← zpow_add₀ all]
    simp
  rw [gram, if_pos rfl, remaining]
  change (a^2)^occupied.card * _ = μ ^ (1 - (occupied.card : ℤ)) * _
  rw [Finset.prod_mul_distrib, Finset.prod_div_distrib, Finset.prod_const, Finset.prod_const,
    mul_left_comm, ← mul_div_assoc (μ ^ (1 - (occupied.card : ℤ))), pow]

/-! ## A direct limit test -/

/-- Compose consecutive arrows. A single reduction modulo the initial
length would define a different map. -/
def extend (n : ℕ) (ψ : ArchiveCochain n) : (k : ℕ) → ArchiveCochain (n+k)
  | 0 => ψ
  | k+1 => lift (n+k) (extend n ψ k)

theorem dForward_extend (n : ℕ) (ψ : ArchiveCochain n) (k : ℕ) :
    dForward (n+k) (extend n ψ k) = extend n (dForward n ψ) k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    exact (dForward_lift (n+k) (extend n ψ k)).trans (congrArg (lift (n+k)) ih)

/-- Constant unit amplitude on a single oriented edge label. -/
def unitForm (n : ℕ) (r : Role) : ArchiveCochain n :=
  fun p => if p.2 = singletonFockState r then 1 else 0

theorem extended_unit (n k : ℕ) (r : Role) (x : ArchiveRolePhaseGroup (n+k)) :
    extend n (unitForm n r) k (x, singletonFockState r) =
      if (x r).val < archiveFibers n then
        (archiveFibers (n+k) : ℝ) / archiveFibers n else 0 := by
  induction k with
  | zero =>
    simp [extend, unitForm, ZMod.val_lt]
  | succ k ih =>
    have keep : retained (n+k) x (singletonFockState r) ↔ (x r).val < archiveFibers (n+k) := by
      simp [retained, singletonFockState, fockSingletonState]
    have deg : fockDegree (singletonFockState r) = 1 := by
      have h : Finset.univ.filter (fun s => singletonFockState r s = true) = {r} := by
        ext s
        simp [singletonFockState, fockSingletonState]
      rw [fockDegree, h, Finset.card_singleton]
    rw [extend]
    simp only [lift, keep, deg, pow_one, ih]
    split
    next h =>
      rw [project, ZMod.val_natCast, Nat.mod_eq_of_lt h]
      split
      · unfold ratio forwardDifferenceScale archiveFibers
        push_cast
        field_simp
        ring
      rw [mul_zero]
    next h =>
      rw [if_neg (by unfold archiveFibers at *; omega)]

/-- On doubling the side, the prolongation of the unit one-form differs
by one at every site from the newly sampled constant component. -/
theorem doubling_error (n : ℕ) (r : Role)
    (x : ArchiveRolePhaseGroup (n + archiveFibers n)) :
    |extend n (unitForm n r) (archiveFibers n) (x, singletonFockState r) - 1| = 1 := by
  have h : (archiveFibers (n + archiveFibers n) : ℝ) / archiveFibers n = 2 := by
    unfold archiveFibers
    push_cast
    field_simp
    ring
  rw [extended_unit, h]
  split <;> norm_num

end

end D0.Geometry.CochainRefinement
