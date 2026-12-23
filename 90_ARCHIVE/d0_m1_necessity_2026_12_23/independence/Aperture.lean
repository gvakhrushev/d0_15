import Cylinder
import Reissue

/-! An unbounded family of fixed old finite preparations. One common
observable must survive across settings on a cofinal tail, within each
individual physical address and direction. -/
namespace D0.Independent.Volume
open Filter Topology
noncomputable section

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}

theorem limited (r : View p) {d : ℕ} (h : localRead r d) (i : I) :
    |x i| * 2^d < (v.probe i).τ := by
  obtain ⟨c,ok⟩ := h i
  have low := (Nat.mul_le_mul_right (2^d) (p i).variation).trans_lt
    ((c.size_iff r).mp ok)
  have g : 0 < ((v.probe i).q.last.card:ℝ) := by exact_mod_cast (v.probe i).last
  rw [← mul_lt_mul_iff_left₀ g,mul_right_comm,(v.probe i).count,mul_assoc,
    mul_lt_mul_iff_right₀ (v.probe i).pos]
  exact_mod_cast low

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  (a : ∀ n, Volume (J n) (y n))

def continues :=
  ∃ (u : ∀ n, (a n).Plan) (r : ∀ n, View (u n)), ∀ d : ℕ,
    ∀ᶠ n in atTop, localRead (r n) d

theorem from_local (h : continues a) : robust a := by
  obtain ⟨u,r,k⟩ := h
  refine ⟨u,r,fun b => ?_⟩
  obtain ⟨d,hd⟩ := pow_unbounded_of_one_lt b (show 1 < (2:ℕ) by decide)
  filter_upwards [k d] with n good
  rw [cutoff]
  exact (Nat.mul_le_mul_left _ hd.le).trans_lt ((cutoff (r n) _).mp (implies _ good))

def fine := ∀ d : ℕ, ∀ᶠ n in atTop, ∀ i, 2^d ∣ ((a n).probe i).q.last.card

theorem question (space : fine a) : continues a ↔
    ∀ d : ℕ, ∀ᶠ n in atTop, ∀ i, |y n i| * 2^d < ((a n).probe i).τ := by
  constructor
  · rintro ⟨_,_,ok⟩ d
    exact (ok d).mono fun _ h => limited _ h
  intro small
  choose u good using fun n i => ((a n).probe i).load
  refine ⟨u,fun n => direct (u n),fun d => ?_⟩
  filter_upwards [space d,small d] with n bits k
  exact (exact_local _ d bits (good n)).mpr k

theorem constant (space : fine a) {τ : ℝ} (pos : 0 < τ)
    (fixed : ∀ n i, ((a n).probe i).τ = τ) :
    continues a ↔ ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop, ∀ i, |y n i| < ε := by
  rw [question a space]
  constructor
  · intro h ε he
    obtain ⟨d,hd⟩ := pow_unbounded_of_one_lt (τ/ε) (show (1:ℝ) < 2 by norm_num)
    filter_upwards [h d] with n h' i
    have f := h' i
    rw [fixed] at f
    apply lt_of_mul_lt_mul_right _ (show (0:ℝ) ≤ 2^d by positivity)
    exact f.trans ((div_lt_iff₀' he).mp hd)
  intro h d
  filter_upwards [h (τ/2^d) (by positivity)] with n h' i
  rw [fixed]
  exact (lt_div_iff₀ (by positivity : (0:ℝ) < 2^d)).mp (h' i)

end
end D0.Independent.Volume

namespace D0.Independent.Registers
open D0.GRFinish Filter Topology
noncomputable section

variable {F : Family} {d : Ledger F} (r : Registers d)

theorem local_price (t : F.Tape) (h : Volume.continues (r.a t)) :
    F.stationary t := r.force t (Volume.from_local _ h)

theorem local_image
    (reduce : ∀ t x, F.tends t x →
      Tendsto (fun n => ‖(F.stage t n).source‖) atTop (𝓝 0) → F.solves x)
    (lift : ∀ x, F.solves x → ∃ t, F.liftCandidate t ∧ F.tends t x ∧
      Volume.fine (r.a t) ∧ (∀ n i, ((r.a t n).probe i).τ = 18) ∧
      ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop, ∀ i, |(d.p t n).x i| < ε)
    (x : F.Field) : F.solves x ↔ ∃ t, F.tends t x ∧ Volume.continues (r.a t) := by
  constructor
  · intro h
    obtain ⟨t,_,v,f,k,a⟩ := lift x h
    exact ⟨t,v,(Volume.constant _ f (by norm_num) k).mpr a⟩
  rintro ⟨t,v,u⟩
  exact reduce t x v (F.recoverSource d.work t (r.local_price t u))

end
end D0.Independent.Registers
