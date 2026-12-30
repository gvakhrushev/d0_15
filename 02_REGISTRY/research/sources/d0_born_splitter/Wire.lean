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

/-- Only the complement of a single fixed address needs to be
controllable. The preserved probability is part of the record. -/
def Hold (D : Device I H) : Prop :=
  ∀ ⦃u t⦄, D.Frame u t → ∀ (k : I) (v : I → ℂ), v k = u k →
    energy univ v = 1 → ∃ q, D.Frame v q ∧ q k = t k

theorem hold_of_erase (loc : ∀ i : I, D.OnSet (univ.erase i)) : D.Hold := by
  intro u t f k v fixed mass
  let A := univ.erase k
  have out : ∀ j ∉ A, u j = v j := by simpa [A] using fixed.symm
  have eq : energy A u = energy A v :=
    sum_outside A (f.norm.trans mass.symm) (fun j hj => congrArg sq (out j hj))
  obtain ⟨q, g, keep⟩ := (loc k).move f _ eq out
  exact ⟨q,g,keep k (by simp)⟩

theorem Local.hold (loc : D.Local) (room : 3 ≤ Fintype.card I) : D.Hold :=
  hold_of_erase fun k => loc (univ.erase k) (by simp [card_erase_of_mem]; omega)

omit [DecidableEq I] in
theorem Hold.restore (loc : D.Hold) (f : D.Frame z q) {h : H}
    (read : D.Reads h) (i : I) (old : z i = D.amp h i) : q i = D.out h i := by
  obtain ⟨m,g,same⟩ := loc f i _ old.symm (D.unit h)
  exact same.symm.trans (congrFun (read.unique g) i)

/-- At total power one on a, old empty coordinates suffice to recover
the entire probability, irrespective of the phase on a. -/
theorem Wire.endpoint (loc : D.Hold)
    {h : H} (read : D.Reads h) (basis : ∀ j, D.amp h j = if j = a then 1 else 0)
    (w : D.Wire a 1 y) : y = D.out h a := by
  obtain ⟨z,p,f,one,rfl⟩ := w
  have off (j : I) (ja : j ≠ a) : p j = D.out h j := by
    have small := sum_le_sum_of_subset_of_nonneg (subset_univ ({j,a} : Finset I))
      (f := fun k => sq (z k)) (fun k _ _ => sq_nonnegative _)
    have issue := small.trans_eq f.norm
    rw [sum_pair ja, one] at issue
    apply loc.restore f read j
    rw [basis, if_neg ja]
    exact eq_zero_of_sq (by linarith [sq_nonnegative (z j)])
  simpa using sum_outside {a} (f.sum.trans (D.one h).symm)
    (fun j hj => off j (by simpa using hj))

/-- A three-entry target. A fourth or later address, if present, is dark. -/
def place (a b c : I) (x v u : ℂ) (i : I) :=
  if i = a then x else if i = b then v else if i = c then u else 0

theorem placed {c : I} (ab : a ≠ b) (ca : c ≠ a) (cb : c ≠ b)
    (x v u : ℂ) : energy univ (place a b c x v u) = sq x + sq v + sq u := by
  have e (i : I) : sq (place a b c x v u i) = (if i = a then sq x else 0) +
      (if i = b then sq v else 0) + (if i = c then sq u else 0) := by
    by_cases ia : i = a
    · simp [place,ia,ab,ca.symm]
    by_cases ib : i = b
    · simp [place,ib,ab.symm,cb.symm]
    by_cases ic : i = c <;> simp [place,ia,ib,ic,ca,cb]
  simp [energy, e, sum_add_distrib]

/-- First keep a and set b. Then keep the reserve c. All remaining
entries recover their old reports by restoring a dark signal. -/
theorem Wire.exchange (loc : D.Hold) (room : 3 ≤ Fintype.card I) (ab : a ≠ b)
    {s : H} (atStart : D.Reads s) (basis : ∀ j, D.amp s j = if j = a then 1 else 0)
    (w : D.Wire a r y) (v t : ℂ) (fit : r + sq v ≤ 1) {l : ℝ} (pos : 0 ≤ l)
    (same : r + sq v = l + sq t) :
    ∃ z q u m, D.Frame z q ∧ D.Frame u m ∧ z b = v ∧ u b = t ∧
      sq (u a) = l ∧ m a + m b = y + q b := by
  obtain ⟨z,q,f,rfl,rfl⟩ := w
  obtain ⟨c,ca,cb⟩ := spare room a b
  let r := posAmp (1 - (sq (z a) + sq v))
  have hr : sq r = 1 - (sq (z a) + sq v) := sq_posAmp (by linarith)
  let u := place a b c (z a) v r
  let d := place a b c (posAmp l) t r
  have first : energy univ u = 1 := by unfold u; rw [placed ab ca cb,hr]; ring
  have next : energy univ d = 1 := by
    unfold d
    rw [placed ab ca cb,hr,sq_posAmp pos,same]
    ring
  obtain ⟨k,g,ak⟩ := loc f a u (by simp [u,place]) first
  obtain ⟨m,h,cm⟩ := loc g c d (by simp [d,u,place,ca,cb]) next
  refine ⟨u,k,d,m,g,h,by simp [u,place,ab.symm],by simp [d,place,ab.symm],
    by simp [d,place,sq_posAmp pos],?_⟩
  have keep (i : I) (hi : i ∉ ({a,b} : Finset I)) : m i = k i := by
    by_cases ic : i = c
    · exact ic ▸ cm
    simp only [mem_insert,mem_singleton,not_or] at hi
    rw [loc.restore h atStart i (by simp [d,place,hi.1,hi.2,ic,basis]),
      loc.restore g atStart i (by simp [u,place,hi.1,hi.2,ic,basis])]
  simpa [ab,ak] using sum_outside {a,b} (h.sum.trans g.sum.symm) keep

end D0Audit.Splitter.Device
