import Survival

/-! Every allowed menu gets its own optimal retention coefficient.
A quantitative bound on the available tests replaces a ban on recoding. -/
namespace D0.Independent
open D0.GRFinish
noncomputable section

namespace Sweep
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n))

structure Menu (e : ∀ n, Layout (z n)) where
  keep : ∀ n, (z n).Plan → ℝ
  lower : ∀ n p, (e n).available p ≤ keep n p
  upper : ∀ n p, keep n p ≤ 1-(1-(e n).available p)/4

namespace Menu
variable {e} (a : Menu e) (m : Meter)

def positive :=
  ∃ p : ∀ n, (z n).Plan, survives (fun n => a.keep n (p n)) m

theorem range (n : ℕ) (p : (z n).Plan) : 0 ≤ a.keep n p ∧ a.keep n p ≤ 1 :=
  ⟨((e n).limits p).1.trans (a.lower n p), (a.upper n p).trans (by
    linarith only [((e n).limits p).2.1])⟩

theorem forced (h : a.positive m) :
    Summable (fun n => (z n).load) ∧ m.finite := by
  obtain ⟨p,w⟩ := h
  rw [reliability m (fun n => (a.range _ _).1)] at w
  have norm (n) : |a.keep n (p n)| ≤ 1 := by
    rw [abs_of_nonneg (a.range _ _).1]
    exact (a.range _ _).2
  obtain ⟨s,g⟩ := m.alive (c := fun i => a.keep i (p i)) norm w
  let v := fun n => 1-a.keep n (p n)
  have nn (n) : 0 ≤ v n := sub_nonneg.mpr (a.range _ _).2
  have t : Summable v := Relay.necessary nn (fun n => by
    rw [abs_of_nonneg (a.range n _).1]; unfold v; linarith) s
  refine ⟨Signal.serial e p (fun n => (e n).decoder (p n)) ?_,g⟩
  refine Relay.enough (d := fun n => 4*v n) (fun n => mul_nonneg (by norm_num) (nn n))
    (fun n => ?_) (t.mul_left 4)
  rw [Layout.optimal]
  unfold v
  linarith only [a.upper n (p n)]

theorem exact (unit : m.scale) : a.positive m ↔
    Summable (fun n => (z n).load) ∧ m.finite := by
  refine ⟨a.forced m,?_⟩
  rintro ⟨s,w⟩
  choose p h using fun n i => ((z n).probe i).load
  refine ⟨p,(criterion m (fun n => a.range n (p n)) unit).mpr ⟨?_,w⟩⟩
  exact Summable.of_nonneg_of_le (fun n => sub_nonneg.mpr (a.range _ _).2)
    (fun n => (sub_le_sub_left (a.lower _ _) _).trans ((e n).cover _ (h n))) s

end Menu
end Sweep

namespace Registers
variable {F : Family} {d : Ledger F} (r : Registers d)
  (e : ∀ t n, Layout (r.a t n)) {X : Type} [NormedAddCommGroup X] [CompleteSpace X]
  (s : F.Tape → Sample X) (m : F.Tape → Meter) (u : ∀ t, Mesh (s t) (m t))
  (a : ∀ t, Sweep.Menu (e t))

def early (t : F.Tape) := (a t).positive (m t).mixed ∧ Summable (u t).gap

theorem early_force {t} (h : r.early e s m u a t) : r.repeatable t ∧ (s t).strong := by
  obtain ⟨w,b⟩ := (a t).forced _ h.1
  exact ⟨(Volume.threshold _).mpr w.tendsto_atTop_zero,(u t).converge b h.2⟩

variable (law : analytic (F := F) s)
  (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
    (m t).scale ∧ (m t).finite ∧ Summable (fun n => (r.a t n).load) ∧ Summable (u t).gap)

omit [CompleteSpace X] in
include lift in
theorem early_build {x : F.Field} (h : F.solves x) :
    ∃ t, F.liftCandidate t ∧ F.tends t x ∧ r.early e s m u a t := by
  obtain ⟨t,b,q,c,v,j,f⟩ := lift x h
  exact ⟨t,b,q,((a t).exact _ ((m t).mixed_scale c)).mpr ⟨j,v⟩,f⟩

include law lift in
theorem early_image (x : F.Field) :
    F.solves x ↔ ∃ t, F.tends t x ∧ r.early e s m u a t := by
  constructor
  · intro q
    obtain ⟨t,_,b,v⟩ := r.early_build e s m u a lift q
    exact ⟨t,b,v⟩
  rintro ⟨t,h,b⟩
  obtain ⟨q,y⟩ := r.early_force e s m u a b
  exact resolve (d := d) s law t x h y (r.force t q)

include law lift in
theorem early_finish
    (need : ∀ t, F.issued t → r.early e s m u a t)
    (allow : ∀ t, F.liftCandidate t → r.early e s m u a t → F.issued t)
    (curved : ∃ x, F.curved x ∧ F.solves x)
    (wrong : ∃ t x, F.tends t x ∧ ¬ F.solves x ∧ (s t).strong) :
    F.Conclusion := by
  refine r.support_finish s law (fun t h => r.early_force e s m u a (need t h)) ?_ curved wrong
  intro x q
  obtain ⟨t,b,h,k⟩ := r.early_build e s m u a lift q
  exact ⟨t,allow t b k,h⟩

end Registers
end
end D0.Independent
