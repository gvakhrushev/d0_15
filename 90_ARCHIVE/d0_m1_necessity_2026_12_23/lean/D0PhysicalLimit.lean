import D0PaidPanel
import D0Switches

/-!
Two limits on the same tapes. A weak test can have any fixed finite norm.
The 32 internal rows are tested before eliminating the internal section.
The input for the other direction is a consistency bound on rounded fields,
without any decision about allocation, admission or stationarity.
-/
namespace D0.Physical
open D0.GRFinish D0.Resolution Filter Topology

noncomputable section

def observed (s : ℕ → Stage) (z : ℝ) : Prop :=
  ∃ (v : ∀ k, (s k).W) (B : ℝ), (∀ᶠ k in atTop, ‖v k‖ ≤ B) ∧
    Tendsto (fun k => (s k).source (v k)) atTop (𝓝 z)

theorem vanishes {s : ℕ → Stage} {z : ℝ} (o : observed s z)
    (h : Tendsto (fun k => ‖(s k).source‖) atTop (𝓝 0)) : z = 0 := by
  obtain ⟨v,B,unit,lim⟩ := o
  apply tendsto_nhds_unique lim
  rw [tendsto_iff_norm_sub_tendsto_zero]
  simp only [sub_zero]
  have hi : Tendsto (fun k => ‖(s k).source‖ * B) atTop (𝓝 0) := by
    simpa using h.mul_const B
  refine tendsto_of_tendsto_of_tendsto_of_le_of_le' tendsto_const_nhds hi
    (Eventually.of_forall fun _ => norm_nonneg _) ?_
  filter_upwards [unit] with k b
  exact ((s k).source.le_opNorm (v k)).trans (mul_le_mul_of_nonneg_left b (norm_nonneg _))

/-- The section Y consists of the common-domain functions X,s₀,s₁ of (Ск39).
Pairings are integrated against tests. Separation of the zero section is
enough. No global inverse of the nonlinear field equations is required. -/
structure ChartData (F : Family) where
  Point : Type
  Test : Type
  Y : F.Tape → F.Field → Point → Fin 32 → ℝ
  internal : F.Field → (Point → Fin 32 → ℝ) → Fin 32 → Test → ℝ
  separates : ∀ x y, (∀ i u, internal x y i u = 0) → y = 0
  E : F.Field → Fin 42 → Test → ℝ
  correction : F.Field → (Point → Fin 32 → ℝ) → Fin 42 → Test → ℝ
  zero : ∀ x i u, correction x 0 i u = 0
  names : ∀ x i, F.equation x i ↔ ∀ u, E x i u = 0
  auxiliary : ∀ t x, F.tends t x → ∀ i u, observed (F.stage t) (internal x (Y t x) i u)
  joint : ∀ t x, F.tends t x → ∀ i u, observed (F.stage t)
    (E x i u + correction x (Y t x) i u)
  curved : ∃ x, F.curved x ∧ ∀ i u, E x i u = 0
  probe : ∃ t x i u, F.tends t x ∧ E x i u ≠ 0

variable {F : Family} {q : ℕ → ℕ} {C : ℝ}

theorem eliminate (a : ChartData F) (t : F.Tape) (x : F.Field) (tx : F.tends t x)
    (h : Tendsto (fun k => ‖(F.stage t k).source‖) atTop (𝓝 0)) :
    a.Y t x = 0 ∧ F.solves x := by
  have y := a.separates x (a.Y t x) (fun i u => vanishes (a.auxiliary t x tx i u) h)
  refine ⟨y,fun i => (a.names x i).mpr fun u => ?_⟩
  have e := vanishes (a.joint t x tx i u) h
  rwa [y,a.zero,add_zero] at e

/-- The mesh and its budget are set for the regular class. The small error
of each *signed* raw difference uses rounded data on the solution section.
No finite-level exact zero or single preferred discretization is required. -/
structure Mesh (q : ℕ → ℕ) (C : ℝ) where
  go : Tendsto (fun k => width (q k)) atTop atTop
  positive : 0 < C
  h : ℕ → ℝ
  A : ℝ
  budget : ∀ k, width (q k) * (A * h k) ≤ C

def sampling (p : Sequence F q C) (a : ChartData F) (b : Mesh q C) :=
  ∀ x, (∀ i u, a.E x i u = 0) → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    ∀ k i, let r := p.panels t k
           |r.dK i / r.U - r.signed i| + |r.signed i| ≤ b.A * b.h k

theorem limits (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) : F.Limits := by
  have z (t : F.Tape) (k : ℕ) (c i s) : 0 < (F.question t k c i s).last.card :=
    (p.panels t k).places (c,i,s)
  constructor
  · obtain ⟨x,h,e⟩ := a.curved
    exact ⟨x,h,fun i => (a.names x i).mpr (e i)⟩
  · obtain ⟨t,x,i,u,tx,bad⟩ := a.probe
    exact ⟨t,x,tx,fun sol => bad ((a.names x i).mp (sol i) u)⟩
  · intro t pass
    exact (F.transfer (work p) t).mp (counted_stationary F b.go b.positive t (z t)
      (measured p t) ((F.capacity t).mpr pass))
  · intro t x tx h
    exact (eliminate a t x tx h).2
  · intro x sol
    obtain ⟨t,ok,tx,err⟩ := lift x (fun i => (a.names x i).mp (sol i))
    refine ⟨t,ok,tx,(F.capacity t).mp ?_⟩
    intro k c i s
    apply (score_iff C b.positive (q k) _ (z t k c i s)).mpr
    apply le_trans _ (b.budget k)
    apply mul_le_mul_of_nonneg_left _ (width_pos _).le
    let j : Index F t k := (c,i,s)
    let r := p.panels t k
    apply le_trans (magnitude r j).symm.le
    apply le_trans _ (err k j)
    simpa only [sub_add_cancel] using
      (abs_add_le (r.dK j / r.U - r.signed j) (r.signed j))

/-- This is the original sameFamily endpoint. The implementation is defined
by the two-switch test, not by an equation or a stationary-action selector.
The explicit remaining input types are printed in the audit. -/
theorem compiled (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) (lib : Library) :
    (served F lib).Limits ∧ (served F lib).Admission ∧ (served F lib).Work ∧
      (served F lib).Conclusion := by
  have l := limits p a b lift
  have w := work p
  have h : (served F lib).Limits := ⟨l.inhabited,l.offShell,l.count,l.forward,l.backward⟩
  have g : (served F lib).Work := ⟨w.positive,w.right,w.residual⟩
  exact ⟨h,admission F lib,g,(served F lib).sameFamily h (admission F lib) g⟩

/-- Retaining a separately supplied physical Family requires checking that
the actual issuer implements the stated program on all prepared tapes. -/
theorem same_execution (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) (lib : Library)
    (actual : ∀ t, F.issued t ↔ F.tests t (runs lib)) :
    F.Limits ∧ F.Admission ∧ F.Work ∧ F.Conclusion := by
  have h : served F lib = F := by
    have e : (fun t => F.tests t (runs lib)) = F.issued :=
      funext fun t => propext (actual t).symm
    unfold served
    rw [e]
  simpa only [h] using compiled p a b lift lib

def standardWidth (J k : ℕ) := 2^(J+k) - 1
def standardMesh (J k : ℕ) := (1/4:ℝ)^(J+k)

theorem usual_width (J k : ℕ) : width (standardWidth J k) = 2^(J+k) := by
  unfold width standardWidth
  have pos : 1 ≤ (2:ℕ)^(J+k) := Nat.one_le_pow _ _ (by decide)
  rw [Nat.cast_sub pos,Nat.cast_one,Nat.cast_pow,Nat.cast_ofNat,sub_add_cancel]

theorem start_334 (C A : ℝ) (pos : 0 < C) (large : 0 ≤ A) :
    ∃ J : ℕ, ∃ b : Mesh (standardWidth J) C, b.A = A ∧ b.h = standardMesh J := by
  have lim : Tendsto (fun j : ℕ => A * (1/2:ℝ)^j) atTop (𝓝 0) := by
    simpa using (tendsto_pow_atTop_nhds_zero_of_lt_one
      (r := (1/2 : ℝ)) (by norm_num) (by norm_num)).const_mul A
  obtain ⟨J,hJ⟩ := (lim.eventually (gt_mem_nhds pos)).exists
  have go : Tendsto (fun k => width (standardWidth J k)) atTop atTop := by
    simp only [usual_width]
    exact (tendsto_pow_atTop_atTop_of_one_lt (by norm_num : (1:ℝ) < 2)).comp
      (tendsto_atTop_mono (fun k => show k ≤ J+k by omega) tendsto_id)
  refine ⟨J,⟨go,pos,standardMesh J,A,?_⟩,rfl,rfl⟩
  intro k
  rw [usual_width,standardMesh]
  calc
    _ = A * (1/2:ℝ)^(J+k) := by
      rw [mul_left_comm,← mul_pow]
      norm_num
    _ ≤ A * (1/2:ℝ)^J :=
      mul_le_mul_of_nonneg_left (pow_le_pow_of_le_one (by norm_num) (by norm_num) (by omega)) large
    _ ≤ C := hJ.le


/-- The physically available plans can depend on the complete preparation
and on the signed address. No plan can depend on the pending submission.
The actual operation at different addresses must be jointly realizable. -/
abbrev Menus (G : Family) :=
  ∀ (t : G.Tape) (k : ℕ) (i : Index G t k), List (Plan (ask G t k i))

def supplied (m : Menus F) (t : F.Tape) :=
  ∀ k i, (select (ask F t k i) (m t k i)).isSome = true

theorem provides (m : Menus F) (t : F.Tape) :
    supplied m t ↔ ∀ k i, ∃ p ∈ m t k i, safe (ask F t k i) p := by
  simp only [supplied,selected]

theorem enough (m : Menus F) (t : F.Tape) (ok : supplied m t) : F.available t := by
  intro k c i s
  obtain ⟨p,_,h⟩ := (provides m t).mp ok k (c,i,s)
  apply (D0GRExecution.early_iff_old _ _ _).mpr
  exact ⟨p.1,p.2.1,p.2.2,h⟩

/-- The only requirement on physical choices for Admission is successful
implementation on every address of every candidate that passes all checks. -/
theorem actual_admission (m : Menus F) (actual : ∀ t, F.issued t ↔ supplied m t) :
    F.Admission ↔ ∀ t, F.least t → ∀ k i, ∃ p ∈ m t k i, safe (ask F t k i) p := by
  constructor
  · intro a t h
    exact (provides m t).mp ((actual t).mp (a.allowed t h.1 h.2))
  · intro h
    exact ⟨fun t p => enough m t ((actual t).mp p),
      fun t c p => (actual t).mpr ((provides m t).mpr (h t ⟨c,p⟩))⟩

theorem physical_coverage (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) :
    (∀ I, (F.give I).Admission → (F.give I).Conclusion) ∧ F.coverage :=
  (F.all_admissions (work p)).mp (limits p a b lift)

/-- Exact distinction between coverage of every candidate and coverage of
its limiting field. In the latter, a different issued tape can suffice. -/
theorem actual_endpoint (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) (m : Menus F) (actual : ∀ t, F.issued t ↔ supplied m t) :
    F.Conclusion ↔ ∀ x, F.image F.least x → F.image (supplied m) x := by
  have l := limits p a b lift
  have w := work p
  rw [F.exact_admission l w]
  constructor
  · rintro ⟨_,h⟩ x ⟨t,ok,tx⟩
    obtain ⟨u,y,ux⟩ := h x ⟨t,ok.2,tx⟩
    exact ⟨u,(actual u).mp y,ux⟩
  · intro cover
    refine ⟨fun t y => l.count t ((F.capacity t).mp (enough m t ((actual t).mp y))),?_⟩
    intro x hx
    obtain ⟨t,c,tx,z⟩ := l.backward x ((F.images l w.right x).1.mp hx)
    obtain ⟨u,h,ux⟩ := cover x ⟨t,⟨c,(F.capacity t).mpr z⟩,tx⟩
    exact ⟨u,(actual u).mpr h,ux⟩

/-- A direct application on the actual Family with a sufficient menu.
No exhaustive enumeration or decision by the field equation is required. -/
theorem restricted_execution (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) (m : Menus F) (actual : ∀ t, F.issued t ↔ supplied m t)
    (choices : ∀ t, F.least t → ∀ k i, ∃ plan ∈ m t k i, safe (ask F t k i) plan) :
    F.Limits ∧ F.Admission ∧ F.Work ∧ F.Conclusion := by
  have adm := (actual_admission m actual).mpr choices
  have l := limits p a b lift
  have w := work p
  exact ⟨l,adm,w,F.sameFamily l adm w⟩


/-- A sufficient interface that does not refer to the successful answer,
a matching of the two real tables, the price or a field equation. -/
def independent_relays (m : Menus F) :=
  ∀ t k i, let r := ask F t k i
           ∃ P Q : Relays r.size, reaches P ∧ reaches Q ∧
             ∀ w : Plan r, P w.1 → Q w.2.1 → w ∈ m t k i

theorem relay_execution (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) (m : Menus F) (actual : ∀ t, F.issued t ↔ supplied m t)
    (wire : independent_relays m) :
    F.Limits ∧ F.Admission ∧ F.Work ∧ F.Conclusion := by
  apply restricted_execution p a b lift m actual
  rintro t pass k ⟨c,i,s⟩
  obtain ⟨P,Q,l,r,together⟩ := wire t k (c,i,s)
  obtain ⟨w,x,y,z⟩ := remap _ P Q l r (pass.2 k c i s)
  exact ⟨w,together w x y,z⟩

theorem exchange_execution (p : Sequence F q C) (a : ChartData F) (b : Mesh q C)
    (lift : sampling p a b) (m : Menus F) (actual : ∀ t, F.issued t ↔ supplied m t)
    (wire : ∀ t k i w, exchanges (ask F t k i) w → w ∈ m t k i) :
    F.Limits ∧ F.Admission ∧ F.Work ∧ F.Conclusion := by
  apply relay_execution p a b lift m actual
  intro t k i
  exact ⟨_,_,one_layer _,one_layer _,fun w x y => wire t k i w ⟨x,y⟩⟩

end
end D0.Physical
