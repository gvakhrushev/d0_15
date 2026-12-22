import Mathlib.Tactic

/-! Extremal ambiguity of a physical count when an observer reports
    the same function of the successful old addresses for every predicate.
    The common minimum has already been subtracted from K. -/

noncomputable section
namespace D0.Origin
open Finset

variable {I U R : Type} [Fintype I] [DecidableEq I]

def hit (x : I → U) (s : Set U) : Finset I := by
  classical
  exact univ.filter (fun i => x i ∈ s)

omit [DecidableEq I] in
@[simp] theorem mem_hit {x : I → U} {s : Set U} {i : I} :
    i ∈ hit x s ↔ x i ∈ s := by
  classical
  simp [hit]

def Same (w : Finset I → R) (x y : I → U) : Prop :=
  ∀ s : Set U, w (hit x s) = w (hit y s)

def Mask (w : Finset I → R) (a b : Finset I) : Prop :=
  w a = w b ∧ w aᶜ = w bᶜ

-- The mask can be tested before any prices have been assigned.
theorem predicate_mask {w : Finset I → R} {x y : I → U}
    (h : Same w x y) (s : Set U) : Mask w (hit x s) (hit y s) := by
  have hc (z : I → U) : hit z sᶜ = (hit z s)ᶜ := by ext; simp
  exact ⟨h s, by simpa only [hc] using h sᶜ⟩

def total (K : U → ℕ) (x : I → U) : ℤ := ∑ i, (K (x i) : ℤ)

omit [DecidableEq I] in
theorem layers {K : U → ℕ} {B : ℕ} (hK : ∀ u, K u ≤ B) (x : I → U) :
    total K x = ∑ j ∈ range B, ((hit x {u | j < K u}).card : ℤ) := by
  classical
  have h (k : ℕ) (hk : k ≤ B) :
      (k : ℤ) = ∑ j ∈ range B, if j < k then (1 : ℤ) else 0 := by
    have e : (range B).filter (fun j => j < k) = range k := by
      ext j
      simp only [mem_filter, mem_range]
      omega
    rw [← sum_filter, e]
    simp
  unfold total
  simp_rw [fun i => h (K (x i)) (hK (x i))]
  rw [sum_comm]
  refine sum_congr rfl ?_
  intro j _
  have e : univ.filter (fun i => j < K (x i)) = hit x {u | j < K u} := by
    ext i
    simp
  rw [← sum_filter, e]
  simp

theorem upper {w : Finset I → R} {x y : I → U} {K : U → ℕ} {B d : ℕ}
    (hK : ∀ u, K u ≤ B) (hx : Same w x y)
    (hd : ∀ a b, Mask w a b → (a.card : ℤ) - b.card ≤ d) :
    total K x - total K y ≤ (d : ℤ) * B := by
  rw [layers hK x, layers hK y, ← sum_sub_distrib]
  calc
    _ ≤ ∑ _j ∈ range B, (d : ℤ) := by
      exact sum_le_sum fun j _ => hd _ _ (predicate_mask hx {u | j < K u})
    _ = _ := by simp [mul_comm]

def assign (a : Finset I) (hi lo : U) (i : I) := if i ∈ a then hi else lo

theorem binary {w : Finset I → R} {a b : Finset I} (hw : Mask w a b)
    (hi lo : U) : Same w (assign a hi lo) (assign b hi lo) := by
  classical
  intro s
  have e (z : Finset I) : hit (assign z hi lo) s =
      (if hi ∈ s then (if lo ∈ s then univ else z)
       else (if lo ∈ s then zᶜ else ∅)) := by
    ext i
    by_cases h : i ∈ z <;> by_cases h₁ : hi ∈ s <;> by_cases h₂ : lo ∈ s <;>
      simp [assign, h, h₁, h₂]
  rw [e, e]
  split_ifs <;> first | rfl | exact hw.1 | exact hw.2

theorem sharp {w : Finset I → R} {a b : Finset I} {K : U → ℕ} {B : ℕ}
    (hw : Mask w a b) {hi lo : U} (hhi : K hi = B) (hlo : K lo = 0) :
    ∃ x y : I → U, Same w x y ∧
      total K x - total K y = ((a.card : ℤ) - b.card) * B := by
  have e (s : Finset I) : total K (assign s hi lo) = (s.card : ℤ) * B := by
    have step (i : I) : (K (assign s hi lo i) : ℤ) =
        if i ∈ s then (B : ℤ) else 0 := by
      by_cases h : i ∈ s <;> simp [assign, h, hhi, hlo]
    unfold total
    simp_rw [step]
    rw [← sum_filter]
    simp
  exact ⟨_, _, binary hw hi lo, by rw [e, e, sub_mul]⟩

theorem exact_spread {w : Finset I → R} {K : U → ℕ} {B d : ℕ}
    (hK : ∀ u, K u ≤ B) {hi lo : U} (hhi : K hi = B) (hlo : K lo = 0)
    (hd : ∀ a b, Mask w a b → (a.card : ℤ) - b.card ≤ d)
    (att : ∃ a b, Mask w a b ∧ (a.card : ℤ) - b.card = d) :
    IsGreatest {n : ℤ | ∃ x y, Same w x y ∧ n = total K x - total K y}
      ((d : ℤ) * B) := by
  obtain ⟨a, b, hw, e⟩ := att
  obtain ⟨x, y, same, h⟩ := sharp hw hhi hlo
  constructor
  · exact ⟨x, y, same, by rw [h, e]⟩
  · rintro _ ⟨x', y', hx, rfl⟩
    exact upper hK hx hd

-- Exact preservation of just one nonconstant total already forces
-- preservation of the cardinalities of all masks, independently of K.
theorem criterion {w : Finset I → R} {K : U → ℕ} {B : ℕ}
    (hK : ∀ u, K u ≤ B) {hi lo : U} (hhi : K hi = B) (hlo : K lo = 0)
    (hb : B ≠ 0) :
    (∀ x y : I → U, Same w x y → total K x = total K y) ↔
    (∀ a b, Mask w a b → a.card = b.card) := by
  constructor
  · intro h a b m
    obtain ⟨x, y, hx, he⟩ := sharp m hhi hlo
    rw [h x y hx, sub_self, eq_comm, mul_eq_zero] at he
    have hn : (B : ℤ) ≠ 0 := by exact_mod_cast hb
    have := he.resolve_right hn
    omega
  · intro h x y hx
    have hd : ∀ a b, Mask w a b → (a.card : ℤ) - b.card ≤ ((0 : ℕ) : ℤ) := by
      intro a b hm
      simp [h a b hm]
    have h1 := upper hK hx hd
    have h2 := upper hK (show Same w y x from fun s => (hx s).symm) hd
    simp only [Nat.cast_zero, zero_mul] at h1 h2
    omega

-- The spatial part of the limiting price at a flat spatial slice with
-- lapse N. The differential-geometric identification is in CLOSURE_RU.md.
abbrev Tensor := Fin 3 → Fin 3 → ℝ
def tr3 (q : Tensor) := q 0 0 + q 1 1 + q 2 2
def response (h : Tensor) : Tensor :=
  fun i j => h i j - (if i = j then tr3 h else 0)
def hessian (q : Tensor) : Tensor :=
  fun i j => q i j - (if i = j then tr3 q / 2 else 0)

theorem arbitrary_response (q : Tensor) : response (hessian q) = q := by
  funext i j
  by_cases h : i = j <;> simp [response, hessian, tr3, h]
  ring

theorem recover_hessian (h : Tensor) : hessian (response h) = h := by
  funext i j
  by_cases e : i = j <;> simp [response, hessian, tr3, e]
  ring

#print axioms exact_spread
#print axioms criterion
#print axioms arbitrary_response
#print axioms recover_hessian
end D0.Origin
