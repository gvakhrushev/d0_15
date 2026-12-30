import Sampler

/-! A nonempty model on exactly the finite preparations. This model
witnesses consistency. No step of the forward implication imports it. -/
set_option autoImplicit false
noncomputable section
open Finset Real
namespace D0Audit.Splitter
variable {I : Type} [Fintype I] [DecidableEq I] {t p : ℝ} {a b : I}

theorem pair_unit (ne : a ≠ b) (g : ℂ × ℂ → ℂ × ℂ)
    (keep : ∀ x y, sq (g (x,y)).1 + sq (g (x,y)).2 = sq x + sq y) (z : I → ℂ) :
    energy univ (act a b g z) = energy univ z := by
  unfold energy
  rw [← sum_add_sum_compl {a,b}, ← sum_add_sum_compl {a,b} (fun j => sq (z j))]
  congr 1
  · simp [ne, act, put, ne.symm, keep]
  apply sum_congr rfl
  intro i hi
  simp only [mem_compl, mem_insert, mem_singleton, not_or] at hi
  simp [act, put, hi.1, hi.2]

theorem mix_unit (unit : t^2 + p^2 = 1) (x y : ℂ) :
    sq (mix t p (x,y)).1 + sq (mix t p (x,y)).2 = sq x + sq y := by
  simp [sq, mix, Complex.sq_norm, Complex.normSq_apply]
  linear_combination (x.re^2 + x.im^2 + y.re^2 + y.im^2) * unit

theorem Made.unit {z : I → ℂ} (w : Made t p a z) (norm : t^2 + p^2 = 1) :
    energy univ z = 1 := by
  induction w with
  | basis => simp [energy, apply_ite sq]
  | gate _ ne ih => exact (pair_unit ne _ (mix_unit norm) _).trans ih
  | phase _ ne ih =>
    exact (pair_unit ne J₂ (by intro x y; simp [J₂, sq]) _).trans ih

abbrev Signals (t p : ℝ) (a : I) := {z : I → ℂ // Made t p a z}

def exampleDevice (a : I) (norm : t^2 + p^2 = 1) : Device I (Signals t p a) where
  amp := fun z => z.val
  out := fun z i => sq (z.val i)
  unit := fun z => z.property.unit norm
  prob := fun z j => ⟨sq_nonnegative _, (single_le_sum (f := fun i => sq (z.val i))
    (fun i _ => sq_nonnegative (z.val i)) (mem_univ j)).trans_eq (z.property.unit norm)⟩
  one := fun z => z.property.unit norm

theorem example_command (a : I) (norm : t^2 + p^2 = 1) (g : ℂ × ℂ → ℂ × ℂ)
    (run : ∀ {z}, Made t p a z → ∀ {b c : I}, b ≠ c → Made t p a (act b c g z)) :
    (exampleDevice a norm).Command g := by
  intro h b c bc
  refine ⟨⟨_,run h.property bc⟩,rfl,?_⟩
  intro i ib ic
  change sq ((act b c g h.val) i) = sq (h.val i)
  simp [act, put, ib, ic]

theorem realized {a b c : I} (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    ∃ (t p : ℝ) (D : Device I (Signals t p a)) (r : D.Routing t p),
      D.Golden t p ∧ D.Honors (allot I) ∧ Full (allot I) (D.amp r.start) ∧
      Full (allot I) (D.amp r.tie) ∧ D.out r.start r.a = 1 ∧
      D.out r.tie r.a ≤ D.out r.tie r.b := by
  let p := goldenRatio - 1
  let t := Real.sqrt p
  have hp : 0 < p := sub_pos.mpr one_lt_goldenRatio
  have root : p + p^2 = 1 := by unfold p; nlinarith [goldenRatio_sq]
  have square : t^2 = p := Real.sq_sqrt hp.le
  have norm : t^2+p^2 = 1 := by rw [square,root]
  let D := exampleDevice a norm
  have G : D.Golden t p :=
    ⟨Real.sqrt_pos.mpr hp,hp,root,square,
      example_command a norm _ (fun w _ _ h => w.gate h),
      example_command a norm _ (fun w _ _ h => w.phase h)⟩
  let start : Signals t p a := ⟨_,Made.basis⟩
  obtain ⟨r, _, _, _, _⟩ := G.route ab ac bc start (fun _ => rfl)
  have law (u : Signals t p a) (j : I) : D.out u j = ‖D.amp u j‖ ^ 2 := rfl
  exact ⟨t,p,D,r,G,fun w n i => paid_le n w.val i,settle (D.unit _),settle (D.unit _),
    (r.two_records_iff G |>.mp law).1,(r.two_records_iff G |>.mp law).2.1⟩

end D0Audit.Splitter
