import Coherence

/-! Exact projection of answer probabilities is different from
certain decoding on each individual trial. Only the latter forces
eventually zero integer differences. -/
namespace D0.Independent.Cut
open Filter Topology
noncomputable section

theorem certain_iff (c : ℕ → Device) :
    (∃ p : Projected c, span (p.f 0) = 1) ↔ ∀ n, loss (c n).channel = 0 := by
  constructor
  · rintro ⟨p,w⟩
    exact p.certain w
  intro h
  let s := fun n => Classical.choice (split_exists (c n))
  have hi (n) : (s n).yes (s n).hi = 1 ∧ (s n).yes (s n).lo = 0 := by
    have w := (s n).diff
    rw [Device.keep,h,sub_zero] at w
    constructor <;> linarith only [w,((s n).valid (s n).hi).2,((s n).valid (s n).lo).1]
  have full : span (s 0).yes = 1 := by
    apply le_antisymm
    · obtain ⟨x,y,q⟩ := reaches (s 0).yes
      rw [q]
      linarith only [((s 0).valid x).2,((s 0).valid y).1]
    have v := gap (s 0).yes (s 0).hi (s 0).lo
    simpa only [(hi 0).1,(hi 0).2,sub_zero] using v
  let next (n) (y : (c n).Y) := if (s n).sign y then (s (n+1)).hi else (s (n+1)).lo
  refine ⟨⟨fun n => (s n).yes,fun n => (s n).valid,by
    change 0 < span (s 0).yes; rw [full]; norm_num,fun n => choose (next n),?_⟩,full⟩
  intro n
  rw [evaluate]
  have q : (s (n+1)).yes ∘ next n = fun y => if (s n).sign y then 1 else 0 := by
    ext y
    simp only [Function.comp_apply,next]
    split
    · exact (hi _).1
    exact (hi _).2
  rw [q]
  rfl

namespace Tests
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} {e : ∀ n, Layout (z n)} (a : Tests e)

def through := ∃ p : ∀ n, (z n).Plan, coherent (fun n => a.device n (p n))

theorem projected : a.through ↔ Summable (fun n => (z n).load) := by
  constructor
  · rintro ⟨p,h⟩
    have b := (recurring _).mp h
    apply Signal.serial e p (fun n => (e n).decoder (p n))
    refine Relay.enough (d := fun n => 4 * loss (a.device n (p n)).channel)
      (fun n => mul_nonneg (by norm_num) (limits _).1) (fun n => ?_) (b.mul_left 4)
    rw [Layout.optimal]
    have g := a.menu.upper n (p n)
    change 1 - loss (a.device n (p n)).channel ≤ _ at g
    linarith
  intro h
  choose p b using fun n i => ((z n).probe i).load
  refine ⟨p,(recurring _).mpr ?_⟩
  apply Summable.of_nonneg_of_le (fun _ => (limits _).1) _ h
  intro n
  obtain ⟨x,x',w⟩ := a.separate n (p n)
  exact ((least _ _ _).trans w).trans ((e n).cover _ (b n))

def certain := ∃ (p : ∀ n, (z n).Plan) (k : ℕ),
  ∃ q : Projected (fun n => a.device (n+k) (p (n+k))), span (q.f 0) = 1

theorem literal : a.certain ↔ ∀ᶠ n in atTop, (z n).load = 0 := by
  constructor
  · rintro ⟨p,k,q,w⟩
    refine eventually_atTop.mpr ⟨k,fun n m => ?_⟩
    obtain ⟨j,u⟩ := Nat.exists_eq_add_of_le m
    rw [add_comm] at u
    subst n
    have v := q.certain w j
    have g := a.menu.upper (j+k) (p (j+k))
    change 1 - loss (a.device (j+k) (p (j+k))).channel ≤ _ at g
    change loss (a.device (j+k) (p (j+k))).channel = 0 at v
    have b : (e (j+k)).available (p (j+k)) = 1 := by
      linarith only [g,v,((e (j+k)).limits (p (j+k))).2.1]
    have f := (e (j+k)).price (p (j+k))
    rw [b,one_mul,sub_self] at f
    exact le_antisymm f (by unfold Volume.load; positivity)
  intro h
  obtain ⟨k,v⟩ := eventually_atTop.mp h
  choose p b using fun n i => ((z n).probe i).load
  refine ⟨p,k,(certain_iff _).mpr ?_⟩
  intro j
  let n := j+k
  obtain ⟨x,x',w⟩ := a.separate n (p n)
  refine le_antisymm ?_ (limits _).1
  exact (((least _ _ _).trans w).trans ((e n).cover _ (b n))).trans_eq (v n (Nat.le_add_left _ _))

theorem incompatible {u : ℕ → ℝ} {g : ℝ} (pos : 0 < g)
    (h : Tendsto u atTop (𝓝 g)) (test : ∀ᶠ n in atTop, (z n).load = 0 → u n = 0) :
    ¬ a.certain := by
  intro s
  obtain ⟨n,k,w,x⟩ := ((h.eventually (lt_mem_nhds pos)).and
    ((a.literal.mp s).and test)).exists
  exact k.ne' (x w)

theorem terminal (m : Meter) (u : m.scale) :
    a.answers m ↔ a.through ∧ m.finite := by rw [a.exact m u,a.projected]

end Tests
end
end D0.Independent.Cut
