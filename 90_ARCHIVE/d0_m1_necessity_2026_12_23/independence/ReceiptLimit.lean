import SignedPairs

/-! Start only one comparison with the two endpoints fixed. At the last
release ask about a calibrated signed pair. The received difference is
the product of the actual measured contrasts, including biases. -/
namespace D0.Independent
open Filter Topology Set
noncomputable section

namespace Meter
variable (m : Meter)

def finite := ∃ B : ℝ, 0 < B ∧ ∀ j, m.energy j ≤ B
def scale := ∃ δ : ℝ, 0 < δ ∧ ∀ j, δ ≤ |m.mark j| * (1+m.energy j)

def response (c : ℕ → ℝ) := ∃ k : ℕ, ∃ r : ℝ, 0 < r ∧ ∀ n : ℕ,
  r ≤ |(∏ i ∈ Finset.range n, c (i+k)) * m.mark (n+k)|

theorem alive {c : ℕ → ℝ} (k : ∀ n, |c n| ≤ 1) (h : m.response c) :
    Relay.remembers c ∧ m.finite := by
  obtain ⟨j,r,w,a⟩ := h
  constructor
  · apply (Relay.coherent c).mpr
    refine ⟨j,r,w,fun n => ?_⟩
    have b := a n
    rw [abs_mul] at b
    exact b.trans (mul_le_of_le_one_right (abs_nonneg _) (m.bounded _))
  obtain ⟨C,hc⟩ := ((finite_Iio j).image m.energy).bddAbove
  refine ⟨max C (4/r^2),lt_of_lt_of_le (by positivity) (le_max_right _ _),fun i => ?_⟩
  rcases lt_or_ge i j with b|b
  · exact (hc (mem_image_of_mem m.energy (mem_Iio.mpr b))).trans (le_max_left _ _)
  obtain ⟨n,e⟩ := Nat.exists_eq_add_of_le b
  rw [add_comm] at e
  subst i
  apply le_trans _ (le_max_right _ _)
  have d := a n
  rw [abs_mul,Finset.abs_prod] at d
  have g := d.trans (mul_le_of_le_one_left (abs_nonneg _)
    (Finset.prod_le_one (fun _ _ => abs_nonneg _) (fun i _ => k (i+j))))
  have square := pow_le_pow_left₀ w.le g 2
  rw [sq_abs] at square
  exact (le_div_iff₀' (by positivity : 0 < r^2)).mpr
    ((mul_le_mul_of_nonneg_right square (m.pos _)).trans (m.limits _))

theorem extend {c : ℕ → ℝ} (unit : m.scale) (bounded : m.finite)
    (h : Relay.remembers c) : m.response c := by
  obtain ⟨δ,d,u⟩ := unit
  obtain ⟨B,b,r⟩ := bounded
  obtain ⟨k,q,v,a⟩ := (Relay.coherent c).mp h
  refine ⟨k,q * (δ/(1+B)),by positivity,fun n => ?_⟩
  rw [abs_mul]
  refine mul_le_mul (a n) ?_ (by positivity) (abs_nonneg _)
  apply (div_le_iff₀ (by positivity : 0 < 1+B)).mpr
  exact (u _).trans
    (mul_le_mul_of_nonneg_left (add_le_add le_rfl (r _)) (abs_nonneg _))

end Meter

namespace Signal
variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)} (e : ∀ n, Layout (z n)) (m : Meter)

def retained :=
  ∃ (p : ∀ n, (z n).Plan) (f : ∀ n, (e n).Listener),
    m.response (fun n => (e n).coefficient (p n) (f n))

theorem consequence (a : retained e m) :
    Summable (fun n => (z n).load) ∧ m.finite := by
  obtain ⟨p,f,h⟩ := a
  obtain ⟨b,j⟩ := m.alive (fun i => ((e i).upper _ _).trans ((e i).limits _).2.1) h
  exact ⟨serial e p f b,j⟩

theorem equivalent (u : m.scale) :
    retained e m ↔ Summable (fun n => (z n).load) ∧ m.finite := by
  refine ⟨consequence e m,?_⟩
  rintro ⟨h,k⟩
  obtain ⟨p,f,w⟩ := (series e).mpr h
  exact ⟨p,f,m.extend u k (Flag.old w)⟩

end Signal
end
end D0.Independent
