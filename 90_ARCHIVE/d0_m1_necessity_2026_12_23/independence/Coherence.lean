import CutFinish

/-! The old question is the same at every horizon. Even for biased
finite transmissions a deterministic relabelling at each interface
suffices. The answer probabilities themselves need not be binary. -/
namespace D0.Independent.Cut
open Guess
open scoped Classical
noncomputable section

variable (c : ℕ → Device)

/-- A choice of *one* continuation, with no horizon argument. -/
structure Projected (c : ℕ → Device) where
  f : ∀ n, (c n).X → ℝ
  valid : ∀ n x, f n x ∈ Set.Icc (0:ℝ) 1
  onset : 0 < span (f 0)
  update : ∀ n, Law (c n).Y (c (n+1)).X
  same : ∀ n, f n = view (c n).channel (view (update n) (f (n+1)))

namespace Projected
variable {c} (p : Projected c)

theorem bound (n) : span (p.f n) ≤ 1 := by
  obtain ⟨x,y,q⟩ := reaches (p.f n)
  rw [q]
  linarith only [(p.valid n x).2,(p.valid n y).1]

theorem shrink (n) : span (p.f n) ≤ (c n).keep*span (p.f (n+1)) := by
  rw [p.same n]
  exact (contract _ _).trans (mul_le_mul_of_nonneg_left (ordinary _ _) (c n).bound.1)

theorem grows (n) : span (p.f 0) ≤ span (p.f n) := by
  induction n with
  | zero => exact le_rfl
  | succ n h =>
    exact h.trans ((p.shrink n).trans (mul_le_of_le_one_left (positive _) (c n).bound.2))

theorem certain (h : span (p.f 0) = 1) (n) : loss (c n).channel = 0 := by
  have q := (p.grows n).trans ((p.shrink n).trans
    (mul_le_of_le_one_right (c n).bound.1 (p.bound _)))
  unfold Device.keep at q
  linarith only [h,q,(limits (c n).channel).1]

include p in
theorem short : Summable (fun n => loss (c n).channel) := by
  have g := p.onset
  apply summable_of_sum_range_le (fun n => (limits (c n).channel).1) (c := 1/span (p.f 0))
  intro n
  have s (k) : (∑ i ∈ Finset.range k, loss (c i).channel)*span (p.f 0) ≤
      span (p.f k) - span (p.f 0) := by
    induction k with
    | zero => simp
    | succ k ih =>
      rw [Finset.sum_range_succ,add_mul]
      have v := p.shrink k
      unfold Device.keep at v
      linarith only [ih,v,mul_le_mul_of_nonneg_left (p.grows (k+1)) (limits (c k).channel).1]
  exact (le_div_iff₀ g).mpr ((s n).trans (by linarith only [g,p.bound n]))

end Projected

/-- r in [0,1] is the yes probability for one fixed classification
of the actual output. -/
structure Split (d : Device) where
  sign : d.Y → Bool
  hi : d.X
  lo : d.X
  full :
    view d.channel (fun y => if sign y then 1 else 0) hi -
    view d.channel (fun y => if sign y then 1 else 0) lo = d.keep

theorem split_exists (d : Device) : Nonempty (Split d) := by
  obtain ⟨g,h⟩ := achieve d.channel (mark 1).f
  rw [marked,abs_one,mul_one,evaluate] at h
  obtain ⟨x,y,q⟩ := reaches (view d.channel ((mark 1).f ∘ g))
  refine ⟨⟨g,x,y,?_⟩⟩
  rw [q] at h
  simpa only [mark,Function.comp_def,abs_one] using h

namespace Split
variable {d : Device} (s : Split d)
def yes := view d.channel (fun y => if s.sign y then 1 else 0)

theorem valid (x) : s.yes x ∈ Set.Icc (0:ℝ) 1 := by
  unfold yes view
  dsimp only
  constructor
  · exact Finset.sum_nonneg (fun y _ =>
      mul_nonneg (d.channel.pos _ _) (by split <;> norm_num))
  apply le_trans _ (le_of_eq (d.channel.unit x))
  exact Finset.sum_le_sum fun i _ => mul_le_of_le_one_right
    (d.channel.pos _ _) (by split <;> norm_num)

theorem diff : s.yes s.hi - s.yes s.lo = d.keep := s.full

theorem affine (a b : ℝ) :
    view d.channel (fun y => if s.sign y then a+b else a) =
      fun x => a + s.yes x*b := by
  ext x
  have t (y) :
      d.channel.p x y * (if s.sign y then a+b else a) =
        d.channel.p x y * a + (d.channel.p x y * (if s.sign y then 1 else 0))*b := by
    split <;> ring
  simp_rw [view,t,Finset.sum_add_distrib,← Finset.sum_mul,d.channel.unit,one_mul]
  rfl

end Split

variable {c} (s : ∀ n, Split (c n)) (d : ℕ → ℝ)

def origin : ℕ → ℝ
  | 0 => 1/2
  | n+1 => origin n - (s n).yes (s n).lo * d (n+1)

def response (n) (x : (c n).X) := origin s d (n+1)+(s n).yes x*d (n+1)

variable (zero : 0 < d 0) (room : ∀ n, 0 ≤ d n ∧ d n ≤ 1/2)
  (step : ∀ n, d n = (c n).keep * d (n+1))

include room step in
theorem inside (n) : 1/2 - d n ≤ origin s d n ∧ origin s d n ≤ 1/2 := by
  induction n with
  | zero => rw [origin]; exact ⟨sub_le_self _ (room _).1,le_rfl⟩
  | succ n h =>
    rw [origin]
    obtain ⟨u,v⟩ := (s n).valid (s n).lo
    have k := step n
    rw [← (s n).diff] at k
    constructor
    · linarith only [h.1,k,mul_le_of_le_one_left (room (n+1)).1 ((s n).valid (s n).hi).2]
    exact (sub_le_self _ (mul_nonneg u (room _).1)).trans h.2

theorem low (n) : response s d n (s n).lo = origin s d n := by
  rw [response,origin,sub_add_cancel]

include step in
theorem high (n) : response s d n (s n).hi = origin s d n + d n := by
  have k := step n
  rw [← (s n).diff] at k
  rw [response,origin]
  linarith only [k]

include s zero room step in
theorem build : Nonempty (Projected c) := by
  let next (n) (y : (c n).Y) := if (s n).sign y then (s (n+1)).hi else (s (n+1)).lo
  refine ⟨⟨response s d,?_,?_,fun n => choose (next n),?_⟩⟩
  · intro n x
    have u := inside s d room step (n+1)
    have b := (s n).valid x
    unfold response
    exact ⟨add_nonneg (by linarith [u.1,(room (n+1)).2])
      (mul_nonneg b.1 (room _).1),
      by linarith only [u.2,mul_le_of_le_one_left (room (n+1)).1 b.2,(room (n+1)).2]⟩
  · refine lt_of_lt_of_le ?_ (gap _ (s 0).hi (s 0).lo)
    rw [low,high s d step]
    linarith only [zero]
  intro n
  rw [evaluate]
  have q : response s d (n+1) ∘ next n = fun y =>
      if (s n).sign y then origin s d (n+1)+d (n+1) else origin s d (n+1) := by
    ext y
    simp only [Function.comp_apply,next]
    split
    · exact high s d step _
    exact low s d _
  rw [q,(s n).affine]
  rfl

def coherent (c : ℕ → Device) := ∃ k : ℕ, Nonempty (Projected (fun n => c (n+k)))

theorem recurring (series : ℕ → Device) :
    coherent series ↔ Summable (fun n => loss (series n).channel) := by
  constructor
  · rintro ⟨k,⟨p⟩⟩
    exact (summable_nat_add_iff k).mp p.short
  intro h
  obtain ⟨k,u,g,v,t⟩ := Relay.enough (a := fun n => (series n).keep)
    (fun n => (limits (series n).channel).1) (fun _ => le_rfl) h
  let d := fun n => |u n|/2
  let s := fun n => Classical.choice (split_exists (series (n+k)))
  refine ⟨k,build (c := fun n => series (n+k)) s d (half_pos (abs_pos.mpr g))
    (fun n => ⟨by unfold d; positivity,div_le_div_of_nonneg_right (v _) (by norm_num)⟩) ?_⟩
  intro n
  unfold d
  rw [t n,abs_mul,abs_of_nonneg (series (n+k)).bound.1,mul_div_assoc]

end
end D0.Independent.Cut
