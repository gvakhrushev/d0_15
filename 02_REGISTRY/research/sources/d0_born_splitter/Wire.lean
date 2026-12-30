import Irrational

/-! Project the closed set of joint records to a single wire. A word
which ends on a given coordinate need not have a unique response. -/
set_option autoImplicit false
noncomputable section
open Filter Topology Finset
namespace D0Audit.Splitter.Device
variable {I H : Type} [Fintype I] {D : Device I H}
  {z : I → ℂ} {q : I → ℝ} {a b : I} {r y : ℝ}

def Wire (D : Device I H) (a : I) (r y : ℝ) : Prop :=
  ∃ z p, D.Frame z p ∧ sq (z a) = r ∧ p a = y

theorem Frame.wire (f : D.Frame z q) (a : I) : D.Wire a (sq (z a)) (q a) :=
  ⟨z,q,f,rfl,rfl⟩

theorem Wire.bounds (w : D.Wire a r y) :
    r ∈ Set.Icc (0:ℝ) 1 ∧ y ∈ Set.Icc (0:ℝ) 1 := by
  obtain ⟨z,p,f,rfl,rfl⟩ := w
  exact ⟨⟨sq_nonnegative _, (single_le_sum (f := fun i => sq (z i))
    (fun i _ => sq_nonnegative _) (mem_univ a)).trans_eq f.norm⟩, f.bound a⟩

theorem frame_iff : D.Frame z q ↔ (z, q) ∈ closure (Set.range (fun h => (D.amp h,D.out h))) := by
  rw [mem_closure_iff_seq_limit]
  constructor
  · rintro ⟨s, hz, hq⟩
    exact ⟨fun n => (D.amp (s n), D.out (s n)), fun n => ⟨s n,rfl⟩,
      (tendsto_pi_nhds.mpr hz).prodMk_nhds (tendsto_pi_nhds.mpr hq)⟩
  rintro ⟨w, mem, lim⟩
  choose h he using mem
  have eq : w = fun n => (D.amp (h n), D.out (h n)) := funext (fun n => (he n).symm)
  rw [eq] at lim
  have l := (continuous_fst.tendsto (z,q)).comp lim
  have r := (continuous_snd.tendsto (z,q)).comp lim
  exact ⟨h, tendsto_pi_nhds.mp l, tendsto_pi_nhds.mp r⟩

theorem compact_frames (D : Device I H) :
    IsCompact {v : (I → ℂ) × (I → ℝ) | D.Frame v.1 v.2} := by
  have eq : {v : (I → ℂ) × (I → ℝ) | D.Frame v.1 v.2} =
      closure (Set.range (fun h => (D.amp h,D.out h))) := by
    ext v
    exact frame_iff
  rw [eq]
  apply ((isCompact_closedBall (0 : I → ℂ) 1).prod
    (isCompact_Icc (a := (0 : I → ℝ)) (b := 1))).closure_of_subset
  apply Set.range_subset_iff.mpr
  intro h
  refine ⟨mem_closedBall_zero_iff.mpr ((pi_norm_le_iff_of_nonneg zero_le_one).mpr ?_),
    fun j => (D.prob h j).1, fun j => (D.prob h j).2⟩
  intro j
  simpa [D.unit h] using radius j (mem_univ j) (D.amp h)

theorem closed_wire (D : Device I H) (a : I) :
    IsClosed {v : ℝ × ℝ | D.Wire a v.1 v.2} := by
  let project (v : (I → ℂ) × (I → ℝ)) := (sq (v.1 a), v.2 a)
  have con : Continuous project := by unfold project sq; fun_prop
  have eq : {v : ℝ × ℝ | D.Wire a v.1 v.2} =
      project '' {v : (I → ℂ) × (I → ℝ) | D.Frame v.1 v.2} := by
    ext v
    constructor
    · rintro ⟨z,p,h,e,f⟩
      exact ⟨(z,p),h,Prod.ext e f⟩
    rintro ⟨⟨z,p⟩,h,rfl⟩
    exact ⟨z,p,h,rfl,rfl⟩
  rw [eq]
  exact ((compact_frames D).image con).isClosed

variable [DecidableEq I]

/-- At total power one on a, old empty coordinates suffice to recover
the entire probability, irrespective of the phase on a. -/
theorem Wire.endpoint (loc : D.Local) (room : 3 ≤ Fintype.card I)
    {h : H} (read : D.Reads h) (basis : ∀ j, D.amp h j = if j = a then 1 else 0)
    (w : D.Wire a 1 y) : y = D.out h a := by
  obtain ⟨z,p,f,one,rfl⟩ := w
  have off (j : I) (ja : j ≠ a) : p j = D.out h j := by
    have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({j,a} : Finset I))
      (f := fun k => sq (z k)) (fun k _ _ => sq_nonnegative _)
    have issue := small.trans_eq f.norm
    rw [sum_pair ja, one] at issue
    apply loc.restore f room read j
    rw [basis, if_neg ja]
    exact eq_zero_of_sq (by linarith [sq_nonnegative (z j)])
  simpa using sum_outside {a} (f.sum.trans (D.one h).symm)
    (fun j hj => off j (by simpa using hj))

/-- Keep wire a. Use the complement to set b and to hold the remainder
on a third wire, at the level of joint limits of finite words. -/
theorem Wire.prepare (loc : D.Local) (room : 3 ≤ Fintype.card I) (ne : a ≠ b)
    (w : D.Wire a r y) (v : ℂ) (fit : r + sq v ≤ 1) :
    ∃ z p, D.Frame z p ∧ sq (z a) = r ∧ p a = y ∧ z b = v := by
  obtain ⟨z,p,f,rfl,rfl⟩ := w
  obtain ⟨c,ca,cb⟩ := spare room a b
  let A := univ.erase a
  have size : 2 ≤ A.card := by
    simp [A, card_erase_of_mem]
    omega
  let u (i : I) := if i = a then z a else if i = b then v
    else if i = c then posAmp (1 - sq (z a) - sq v) else 0
  have out (j : I) (hj : j ∉ A) : z j = u j := by
    have ja : j = a := by simpa [A] using hj
    simp [u, ja]
  have mass : energy univ u = 1 := by
    have small : 0 ≤ 1 - sq (z a) - sq v := by linarith
    have e (i : I) : sq (u i) = (if i = a then sq (z a) else 0) +
        (if i = b then sq v else 0) + (if i = c then 1 - sq (z a) - sq v else 0) := by
      by_cases ia : i = a
      · simp [u,ia,ne,ca.symm]
      by_cases ib : i = b
      · simp [u,ib,ne.symm,cb.symm]
      by_cases ic : i = c <;> simp [u,ia,ib,ic,ca,cb,sq_posAmp small]
    simp [energy, e, sum_add_distrib]
  have eq : energy A z = energy A u :=
    sum_outside A (f.norm.trans mass.symm) (fun j hj => congrArg sq (out j hj))
  obtain ⟨m, fm, keep⟩ := loc.move f A size _ eq out
  exact ⟨u, m, fm, by simp [u], keep a (by simp [A]), by simp [u,ne.symm]⟩

end D0Audit.Splitter.Device
