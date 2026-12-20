import Mathlib.Data.Real.Basic
import Mathlib.LinearAlgebra.Prod
import Mathlib.Logic.Function.Iterate
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

namespace D0ForwardArchive

section
variable {K V : Type*} [Field K] [AddCommGroup V] [Module K V]
variable (w r : V ≃ₗ[K] V)

def clock (x : V × V) : V × V := (w x.2, r (w x.1))

def twice (x : V) : V := w (r (w x))

theorem archive_root (x : V) :
    clock w r (0, w.symm x) = (x, 0) := by
  simp [clock]

theorem miss_every_original (x : V) :
    (clock w r (x, 0)).1 = 0 := by
  simp [clock]

theorem even_orbit (x : V) (k : ℕ) :
    (clock w r)^[2*k] (x, 0) = ((twice w r)^[k] x, 0) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [Nat.mul_succ, Nat.add_comm, Function.iterate_add_apply, ih,
        Function.iterate_succ_apply']
    simp [clock, twice, Function.iterate_succ_apply']

theorem odd_orbit (x : V) (k : ℕ) :
    (clock w r)^[2*k+1] (x, 0) = (0, r (w ((twice w r)^[k] x))) := by
  rw [Function.iterate_succ_apply', even_orbit]
  simp [clock]

theorem right_even (x : V) (k : ℕ) :
    (clock w r)^[2*k] (0, x) = (0, (fun z => r (w (w z)))^[k] x) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [Nat.mul_succ, Nat.add_comm, Function.iterate_add_apply, ih,
        Function.iterate_succ_apply']
    simp [clock, Function.iterate_succ_apply']

theorem right_odd (x : V) (k : ℕ) :
    ((clock w r)^[2*k+1] (0, x)).2 = 0 := by
  rw [Function.iterate_succ_apply', right_even]
  simp [clock]

theorem odd_no_diagonal (x : V) (k : ℕ) :
    ((clock w r)^[2*k+1] (x, 0)).1 = 0 ∧
    ((clock w r)^[2*k+1] (0, x)).2 = 0 := by
  rw [odd_orbit]
  exact ⟨rfl, right_odd w r x k⟩

theorem complete_archive (x : V) (d : ℕ)
    (cyclic : ∀ f : V →ₗ[K] K, (∀ k < d, f ((twice w r)^[k] x) = 0) → f = 0)
    (F : (V × V) →ₗ[K] K) (vanish : ∀ k < 2*d, F ((clock w r)^[k] (x, 0)) = 0) :
    F = 0 := by
  have left : F.comp (LinearMap.inl K V V) = 0 := by
    apply cyclic
    intro k hk
    simpa only [even_orbit, LinearMap.comp_apply, LinearMap.inl_apply]
      using vanish (2*k) (by omega)
  have right : F.comp ((LinearMap.inr K V V).comp (r.toLinearMap.comp w.toLinearMap)) = 0 := by
    apply cyclic
    intro k hk
    simpa only [odd_orbit, LinearMap.comp_apply, LinearMap.inr_apply, LinearEquiv.coe_coe]
      using vanish (2*k+1) (by omega)
  apply LinearMap.ext
  rintro ⟨a,b⟩
  have ha : F (a,0) = 0 := LinearMap.congr_fun left a
  have hb := LinearMap.congr_fun right (w.symm (r.symm b))
  have h : F (0,b) = 0 := by simpa using hb
  rw [show (a,b) = (a,0)+(0,b) by simp, map_add, ha, h, zero_add]
  rfl

end

def code (b : ℕ) : List ℕ → ℕ
  | [] => 0
  | x :: xs => x + b * code b xs

theorem radix_head (b x y u v : ℕ) (xb : x < b) (yb : y < b)
    (h : x + b*u = y + b*v) : x = y ∧ u = v := by
  have he := congrArg (fun n => n % b) h
  simp only [Nat.add_mul_mod_self_left, Nat.mod_eq_of_lt xb, Nat.mod_eq_of_lt yb] at he
  subst y
  exact ⟨rfl, Nat.eq_of_mul_eq_mul_left (by omega) (Nat.add_left_cancel h)⟩

theorem radix_injective (b : ℕ) (xs ys : List ℕ) (len : xs.length = ys.length)
    (hx : ∀ x ∈ xs, x < b) (hy : ∀ y ∈ ys, y < b)
    (hc : code b xs = code b ys) : xs = ys := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp_all
  | cons x xs ih =>
    cases ys with
    | nil => simp at len
    | cons y ys =>
      have h := radix_head b x y (code b xs) (code b ys)
        (hx x (by simp)) (hy y (by simp)) hc
      rw [h.1, ih ys (by simpa using len) (fun t ht => hx t (by simp [ht]))
             (fun t ht => hy t (by simp [ht])) h.2]


theorem leading_dominates (B r t hi lo : ℝ)
    (p : 0 < B) (q : B^8 < r) (s : 0 < t)
    (head : r*t ≤ hi*(B^7)) (tail : lo ≤ B*t) :
    lo < hi := by
  have h : B*t*(B^7) < r*t := by
    calc
      _ = B^8*t := by ring
      _ < _ := mul_lt_mul_of_pos_right q s
  exact lt_of_le_of_lt tail (lt_of_mul_lt_mul_right (lt_of_lt_of_le h head) (by positivity))

theorem paired_lower (a b u v s : ℝ) (x : s*u ≤ a) (y : s*v ≤ b) :
    s*(u+v) ≤ a+b := by rw [mul_add]; exact add_le_add x y

theorem squared_minor (D B : ℝ) (h : 1 ≤ |D| * B^3) :
    1 ≤ D^2 * B^6 := by
  have hh : (1:ℝ)^2 ≤ (|D| * B^3)^2 := pow_le_pow_left₀ zero_le_one h 2
  rwa [one_pow, mul_pow, sq_abs, ← pow_mul] at hh

theorem heat_budget (a b r g u : ℝ) (hu : 0 < u) (hg : 0 < g)
    (hb : |a-b| ≤ r) : |(a-b)/(2*u*g)| ≤ r/(2*u*g) := by
  rw [abs_div, abs_of_pos (by positivity : 0 < 2*u*g)]
  exact div_le_div_of_nonneg_right hb (by positivity)


end D0ForwardArchive
