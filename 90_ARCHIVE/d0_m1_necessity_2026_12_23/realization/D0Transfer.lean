import D0Origin

/-!
Condition C for two measured bills on *the same* physical directions.
Each bill is normalized by its own gain. No extra comparisons are allowed
to change the independent equations, projection or norm in this lemma.
-/
namespace D0.Response.Access.Origin
open D0GRExecution D0.GRFinish Filter Topology

/-- On the paid factorization T = U S, U injective and compatible
before pricing.  S is the attenuation, S squared is the power when U
is isometric and S is self-adjoint. The second relation is then forced
by the first. No inference from a *normalized* answer occurs here. -/
theorem raw_iff {X Y : Type} (P : Y → X) (U S : X → X) (V A : Y → Y)
    (inj : Function.Injective U) (plain : ∀ y, P (V y) = U (P y)) :
    (∀ y, P (V (A y)) = U (S (P y))) ↔ ∀ y, P (A y) = S (P y) := by
  constructor
  · intro h y
    exact inj ((plain (A y)).symm.trans (h y))
  · intro h y
    exact (plain (A y)).trans (congrArg U (h y))

theorem raw_power {X Y : Type} (P : Y → X) (U S : X → X) (V A : Y → Y)
    (inj : Function.Injective U) (plain : ∀ y, P (V y) = U (P y))
    (paid : ∀ y, P (V (A y)) = U (S (P y))) :
    ∀ y, P (A (A y)) = S (S (P y)) := by
  have h := (raw_iff P U S V A inj plain).mp paid
  exact fun y => (h (A y)).trans (congrArg S (h y))

/-- On a calibrated interval a single absolute total suffices if
all deviations have the same sign, e.g. unit reference and contraction.
A mixed sign change is explicitly tested in check_origin.py. -/
theorem saturated {I : Type} [Fintype I] (mass actual ref : I → ℝ)
    (pos : ∀ i, 0 < mass i) (cap : ∀ i, actual i ≤ ref i)
    (total : ∑ i, mass i * actual i = ∑ i, mass i * ref i) :
    ∀ i, actual i = ref i := by
  have zero : ∑ i, mass i * (ref i - actual i) = 0 := by
    simp only [mul_sub,Finset.sum_sub_distrib,total,sub_self]
  have each := (Finset.sum_eq_zero_iff_of_nonneg
    (fun i _ => mul_nonneg (pos i).le (sub_nonneg.mpr (cap i)))).mp zero
  intro i
  exact (sub_eq_zero.mp ((mul_eq_zero.mp (each i (Finset.mem_univ i))).resolve_left
    (pos i).ne')).symm

/-- The diagonal case on a full birth fibre. The weights in the
projection are nonzero, so the total gives raw coefficients and powers. -/
theorem fibre {I : Type} [Fintype I] (mass value ref : I → ℝ)
    (pos : ∀ i, 0 < mass i) (cap : ∀ i, value i ≤ ref i)
    (total : ∑ i, mass i * value i = ∑ i, mass i * ref i) (x : I → ℝ) :
    (∑ i, mass i * (value i * x i)) = (∑ i, mass i * (ref i * x i)) ∧
    (∑ i, mass i * (value i ^ 2 * x i)) = (∑ i, mass i * (ref i ^ 2 * x i)) := by
  rw [funext (saturated mass value ref pos cap total)]
  exact ⟨rfl,rfl⟩


variable (F : Family)

structure Bill where
  amount : ∀ t n, (F.stage t n).V →L[ℝ] ℝ
  gain : F.Tape → ℕ → ℝ

variable (b : Bill F)

noncomputable def revise : Family :=
  { F with stage := fun t n =>
    { F.stage t n with gain := b.gain t n, paid := b.amount t n } }

noncomputable def change (t : F.Tape) (n : ℕ) : (F.stage t n).V →L[ℝ] ℝ :=
  (b.gain t n)⁻¹ • b.amount t n - (F.stage t n).normalized

theorem triangle (t : F.Tape)
    (x y z : ∀ n, (F.stage t n).V →L[ℝ] ℝ)
    (xy : F.small t (fun n => x n - y n))
    (yz : F.small t (fun n => y n - z n)) :
    F.small t (fun n => x n - z n) := by
  unfold Family.small at *
  refine squeeze_zero (fun n => by positivity) (fun n => ?_)
    (by simpa only [add_zero] using xy.add yz)
  rw [← mul_add]
  apply mul_le_mul_of_nonneg_left _ (by positivity)
  simpa only [sub_add_sub_cancel] using norm_add_le (x n - y n) (y n - z n)

/-- Both directions. Repricing can also change the gain. The reference
bill must already have the full off-shell estimate on these directions. -/
theorem transfer_iff (base : F.Work) :
    (revise F b).Work ↔ (∀ t n, 0 < b.gain t n) ∧ ∀ t, F.small t (change F b t) := by
  constructor
  · intro newer
    refine ⟨newer.positive,fun t => ?_⟩
    refine triangle F t (fun n => (b.gain t n)⁻¹ • b.amount t n)
      (fun n => (F.stage t n).pull) (fun n => (F.stage t n).normalized) (newer.residual t) ?_
    unfold Family.small
    simp only [norm_sub_rev (F.stage t _).pull]
    exact base.residual t
  · rintro ⟨pos,ok⟩
    refine ⟨pos,base.right,fun t => ?_⟩
    exact triangle F t (fun n => (b.gain t n)⁻¹ • b.amount t n)
      (fun n => (F.stage t n).normalized) (fun n => (F.stage t n).pull)
      (ok t) (base.residual t)

/-- A common multiplicity for full work and gain, even tape- and
stage-dependent, costs no residual. This says nothing about an
uncounted operation or an extra independent direction. -/
theorem scaled (base : F.Work) (m : F.Tape → ℕ → ℝ)
    (pos : ∀ t n, 0 < m t n)
    (gain : ∀ t n, b.gain t n = m t n * (F.stage t n).gain)
    (full : ∀ t n, b.amount t n = m t n • (F.stage t n).paid) :
    (revise F b).Work := by
  apply (transfer_iff F b base).mpr
  refine ⟨fun t n => (gain t n).symm ▸ mul_pos (pos t n) (base.positive t n), fun t => ?_⟩
  have zero (n : ℕ) : change F b t n = 0 := by
    simp only [change,gain,full,smul_smul,Stage.normalized,mul_inv_rev, mul_assoc,
      inv_mul_cancel₀ (pos t n).ne',mul_one,sub_self]
  simp [Family.small,zero]

/-- Compose the *two* independent obligations. The same representation
and complete variation space must already have been identified. -/
theorem finish_transfer (s : Mask) (l : F.Limits) (w : F.Work)
    (pos : ∀ t n, 0 < b.gain t n)
    (err : ∀ t, F.small t (change F b t))
    (u : ∀ (t : F.Tape) (n : ℕ), Fin (F.extraCopies t n + 1) → Fin 74 → Bool → Plan)
    (required : ∀ t, F.issued t → ∀ n c i z,
      let a := F.question t n c i z
      offers a s (layout (u t n c i z)) ∧
        ∀ x ∈ s a.size, ¬ (u t n c i z a.size x).conflict)
    (allowed : ∀ t, F.liftCandidate t →
        (∀ n c i z, offers (F.question t n c i z) s (layout (u t n c i z))) → F.issued t) :
    (revise F b).Conclusion :=
  finish s (revise F b) ⟨l.inhabited,l.offShell,l.count,l.forward,l.backward⟩
    ((transfer_iff F b w).mpr ⟨pos,err⟩) u required allowed

end D0.Response.Access.Origin
