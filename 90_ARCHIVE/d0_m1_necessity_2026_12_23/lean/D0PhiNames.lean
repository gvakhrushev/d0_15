import D0PhiAddress
import D0M1Independence

/-! Concrete tower of paid addresses. The input includes an entire
binary suffix, and each bit has the equal-weight AB/BA implementation.
No inverse lookup table or distinguished infinite path is required. -/
namespace D0.PhiTest
open D0.GRFinish D0.M1Test Filter Topology

def encode : (d : ℕ) → (Fin d → Bool) → ℕ
  | 0,_ => 0
  | d+1,u => (u 0).toNat + 2*encode d (fun i => u i.succ)

theorem enc_lt (d : ℕ) (u : Fin d → Bool) : encode d u < 2^d := by
  induction d with
  | zero => simp [encode]
  | succ d ih =>
    rw [encode,pow_succ]
    specialize ih (fun i => u i.succ)
    cases u 0 <;> simp only [Bool.toNat_false,Bool.toNat_true] <;> omega

theorem enc_inj (d : ℕ) : Function.Injective (encode d) := by
  induction d with
  | zero => exact fun _ _ _ => Subsingleton.elim _ _
  | succ d ih =>
    intro u v eq
    rw [encode,encode] at eq
    have h : u 0 = v 0 := by
      cases a : u 0 <;> cases b : v 0 <;> simp [a,b] at eq ⊢ <;> omega
    rw [h] at eq
    have t : (fun i : Fin d => u i.succ) = (fun i => v i.succ) :=
      ih (by omega)
    funext i
    exact Fin.cases h (fun j => congrFun t j) i

def bits (k : ℕ) := 5 + 80*k
def copies (k : ℕ) := 2 ^ bits k

def tag (k : ℕ) (u : Fin (bits k) → Bool) : Fin (copies k) :=
  ⟨encode _ u,enc_lt _ _⟩

theorem tag_bijective (k : ℕ) : Function.Bijective (tag k) := by
  apply (Fintype.bijective_iff_injective_and_card (tag k)).mpr
  refine ⟨fun _ _ e => enc_inj _ (congrArg Fin.val e),?_⟩
  rw [Fintype.card_fin,Fintype.card_fun,Fintype.card_bool,Fintype.card_fin]
  rfl

def readAll : Log where
  size := copies
  depth := bits
  read k x := (tag k x).castSucc
  keep k x y e := by
    have h := (tag_bijective (k+1)).1 (Fin.castSucc_injective _ e)
    have u : front (bits k) x = front (bits k) y := by
      funext i
      exact congrFun h ⟨i.val, by unfold bits at *; omega⟩
    rw [u]

theorem read_all : separates readAll := by
  intro x y e
  funext i
  have h := (tag_bijective i).1 (Fin.castSucc_injective _ (e i))
  exact congrFun h ⟨i, by change i < 5+80*i; omega⟩

theorem tag_law (k : ℕ) (u : Fin (bits k) → Bool) :
    (∀ i, decodePair (code (u i)) = some (u i)) ∧
    ∏ i, (letterWeight p (code (u i)).1 * letterWeight p (code (u i)).2) =
      (p^3)^(bits k) := by
  refine ⟨fun i => (two_orders p (u i)).1,?_⟩
  simp only [(fun i => (two_orders p (u i)).2.1),Finset.prod_const,
    Finset.card_univ,Fintype.card_fin]

theorem copies_positive (k : ℕ) : 0 < copies k := by unfold copies; positivity

theorem many (k : ℕ) : 2 ≤ copies k := by
  have h : 1 ≤ bits k := by unfold bits; omega
  simpa [copies] using Nat.pow_le_pow_right (by decide : 0 < 2) h

theorem all_marks : Tendsto (fun k => (copies k : ℝ)) atTop atTop := by
  have h : Tendsto bits atTop atTop :=
    tendsto_atTop_mono (fun k => show k ≤ bits k by unfold bits; omega) tendsto_id
  simp only [copies,Nat.cast_pow,Nat.cast_ofNat]
  exact (tendsto_pow_atTop_atTop_of_one_lt (by norm_num : (1:ℝ) < 2)).comp h

def fieldSize (k : ℕ) := 4 ^ k
def ruler (k : ℕ) := (fieldSize k)^6
def threads (k : ℕ) := (ruler k)^2
def marks (k : ℕ) := 16 * threads k
def perRow (k : ℕ) := 18 * copies k
def middle (k : ℕ) := (marks k - 1) * perRow k
def slots (k : ℕ) := middle k + perRow k

theorem native_numbers (k : ℕ) :
    copies k = 32 * (fieldSize k)^40 ∧
    perRow k = 576 * (fieldSize k)^40 ∧
    slots k = marks k * perRow k ∧
    threads k = (fieldSize k)^12 := by
  have e : copies k = 32 * (fieldSize k)^40 := by
    rw [copies,bits,pow_add,fieldSize,show (4:ℕ) = 2^2 by decide,← pow_mul,← pow_mul]
    rw [show 2*(k*40) = 80*k by omega]
    rfl
  have z : 0 < marks k := by unfold marks threads ruler fieldSize; positivity
  refine ⟨e,?_,?_,?_⟩
  · rw [perRow,e]; ring
  · rw [slots,middle,← Nat.succ_mul,show (marks k - 1).succ = marks k by omega]
  · exact (pow_mul (fieldSize k) 6 2).symm

theorem unit_does_not_shrink (k : ℕ) :
    (16:ℝ) * perRow k / (16 * copies k) = 18 ∧
    (threads k : ℝ) / (ruler k : ℝ)^2 = 1 := by
  have t := copies_positive k
  have a : 0 < ruler k := by unfold ruler fieldSize; positivity
  constructor
  · rw [perRow,Nat.cast_mul,Nat.cast_ofNat]
    field_simp
  · rw [threads,Nat.cast_pow,div_self (by positivity)]

theorem tiny_slots :
    Tendsto (fun k => (perRow k : ℝ) / slots k) atTop (𝓝 0) ∧
    Tendsto (fun k => (16:ℝ) / (16 * copies k)) atTop (𝓝 0) := by
  have equal : (fun k => (perRow k : ℝ) / slots k) =
      (fun k => (16 * ((4:ℝ)^12)^k)⁻¹) := by
    funext k
    have pos : (0:ℝ) < perRow k := by exact_mod_cast
      (show 0 < perRow k by unfold perRow; have := copies_positive k; positivity)
    obtain ⟨_,_,s,t⟩ := native_numbers k
    rw [s,Nat.cast_mul,marks,t,fieldSize]
    push_cast
    rw [← pow_mul,← pow_mul, Nat.mul_comm k 12]
    field_simp
  have right : (fun k => (16:ℝ) / (16 * copies k)) = (fun k => (copies k : ℝ)⁻¹) := by
    funext k
    have := copies_positive k
    field_simp
  rw [equal,right]
  exact ⟨((tendsto_pow_atTop_atTop_of_one_lt
    (by norm_num : (1:ℝ) < 4^12)).const_mul_atTop (by norm_num : (0:ℝ)<16)).inv_tendsto_atTop,
    all_marks.inv_tendsto_atTop⟩

end D0.PhiTest
