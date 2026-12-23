import PublicOrigin

/-! Reuse one private memory, of fixed finite size, throughout the
refinement. A later mistake can cancel an earlier one on an individual
path. For every old path at least one inactive next word suffices. -/
namespace D0.Independent.Echo
open D0.GRFinish Filter Topology
noncomputable section

variable {J : ℕ → Type} {q : ∀ n, J n → Reading}
abbrev Tables (q : ∀ n, J n → Reading) := ∀ n j, Order (q n j)

structure History (q : ∀ n, J n → Reading) where
  X : ℕ → Type
  [words : ∀ n, Fintype (X n)]
  parent : ∀ n, X (n+1) → X n
  hit : ∀ n, X (n+1) → Hit (q n)
  empty : ∀ n x, ∃ y, parent n y = x ∧ (hit n y).enabled = false
  visit : ∀ n j i, ∀ hi : i ∉ (q n j).last, ∀ s m, ∃ y h,
    hit n y = ⟨j,i,s,m,h,true,true,fun _ => hi⟩
  w : ∀ n, X n → ℝ
  live : ∀ n x, w n x ≠ 0
  total : ∀ n, ∑ x, w n x ^ 2 = 1

attribute [instance] History.words

namespace History
variable {H : Type} [Fintype H] [DecidableEq H]
  (r : History q) (p : Tables q) (m : Memory H) (h : H) (s : Gate)

def state : ∀ n, r.X n → H
  | 0, _ => h
  | n+1, y =>
      m.test (state n (r.parent n y)) (first (r.hit n y)) (last (r.hit n y) (p n))

def clear (n : ℕ) := ∀ x, r.state p m h n x = h

omit [Fintype H] [DecidableEq H] in
theorem previous (n : ℕ) (later : r.clear p m h (n+1)) : r.clear p m h n := by
  intro x
  obtain ⟨y,same,off⟩ := r.empty n x
  have k := later y
  rw [state,Memory.test,first,last,off,same] at k
  simpa only [Bool.false_and,m.undo] using k

omit [Fintype H] [DecidableEq H] in
theorem back {n l : ℕ} (le : n ≤ l) (ok : r.clear p m h l) : r.clear p m h n := by
  induction le with
  | refl => exact ok
  | step _ ih => exact ih (r.previous p m h _ ok)

def reading (n : ℕ) (t : Observer (r.X n)) :=
  (delivery (r.state p m h n) h 1 (fun x => r.w n x)).loss s t

def repeats := ∃ᶠ n in atTop, ∃ t, r.reading p m h s n t ≤ 0

theorem all (seen : m.sees h) (ok : r.repeats p m h s) :
    ∀ n j, (p n j).good := by
  have intact (n : ℕ) : r.clear p m h n := by
    obtain ⟨l,e,late⟩ := (ok.and_eventually (eventually_ge_atTop n)).exists
    exact r.back p m h late ((criterion s (r.w l) (r.total l) (r.live l) _ h).mp e)
  intro n j i hi ver a
  obtain ⟨y,_,eq⟩ := r.visit n j i hi ver a
  have k := intact (n+1) y
  rw [state,intact n,Memory.difference,controls] at k
  have e := k.resolve_right (not_not.mpr seen)
  rw [eq] at e
  exact e rfl rfl

omit [DecidableEq H] in
theorem same (ok : ∀ n j, (p n j).good) (n : ℕ) : r.clear p m h n := by
  induction n with
  | zero => exact fun _ => rfl
  | succ n ih =>
    intro y
    rw [state,ih,Memory.difference,controls]
    exact Or.inl (fun yes _ => ok _ _ _ ((r.hit n y).inside yes) _ _)

theorem origin (ok : ∀ n j, (p n j).good) (n : ℕ) :
    r.reading p m h s n (oldReader s (r.w n) (r.total n)) = 0 :=
  accept s (r.w n) (r.total n) _ h (r.same p m h ok n)

theorem works (ok : ∀ n j, (p n j).good) : r.repeats p m h s :=
  (Eventually.of_forall fun n => ⟨_,(r.origin p m h s ok n).le⟩).frequently

theorem iff_tables (seen : m.sees h) :
    (∃ p, r.repeats p m h s) ↔ ∀ n j, (q n j).possible := by
  constructor
  · rintro ⟨p,e⟩ n j
    exact (order_iff _).mp ⟨_,r.all p m h s seen e n j⟩
  · intro fits
    obtain ⟨prog,ready⟩ := common_program
    exact ⟨fun n j => prog (q n j),r.works _ m h s (fun n j => ready _ (fits n j))⟩

end History
end
end D0.Independent.Echo
