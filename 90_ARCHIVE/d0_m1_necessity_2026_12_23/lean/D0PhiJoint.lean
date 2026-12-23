import D0PhiNatural
import D0PhiNames

/-! A projectively compatible relabeling on a product of old registers.
These signatures test the address mechanism. They are not determinants
of a chosen metric. Both branches have positive counts. -/
namespace D0.PhiTest
open D0.M1Test

abbrev Word (n : ℕ) := Fin n → Bool
abbrev Seat (d e z : ℕ) := Twin (Word d) (Word e × Word z × Fin 576)

def ones (n : ℕ) : Word n := fun _ => true

variable {d e z : ℕ}

def lastSeat (i : Seat d e z) := i.1.2 = ones d ∧ i.2.1 = ones e
def firstSeat (i : Seat d e z) := i.1.1 = ones d ∧ i.2.1 = ones e

def mask (a : Finset (Fin 576)) (i : Seat d e z) :=
  firstSeat i ∧ i.2.2.2 ∈ a

def scatter (d e z : ℕ) (a : Finset (Fin 576)) : Finset (Seat d e z) :=
  ({ones d} ×ˢ (Finset.univ : Finset (Word d))) ×ˢ
    ({ones e} ×ˢ ((Finset.univ : Finset (Word z)) ×ˢ a))

theorem membership (a : Finset (Fin 576)) (i : Seat d e z) :
    i ∈ scatter d e z a ↔ mask a i := by
  simp only [scatter,Finset.mem_product,Finset.mem_singleton,Finset.mem_univ,true_and,
    and_true,mask,firstSeat,and_assoc]

theorem scatter_count (d e z : ℕ) (a : Finset (Fin 576)) :
    (scatter d e z a).card = a.card * 2^(d+z) := by
  simp [scatter,pow_add]
  ring

theorem pair_correct (a b : Finset (Fin 576)) (i : Seat d e z)
    (before : ¬lastSeat i) :
    (cross i ∈ scatter d e z a ↔ cross i ∈ scatter d e z b) := by
  simp only [membership,mask]
  have h : ¬firstSeat (cross i) := before
  simp [h]

theorem every_origin (a b : Finset (Fin 576)) (l : Fin 576)
    (ha : l ∉ a) (hb : l ∈ b) (x : Word d) (e z : ℕ) :
    ∃ i : Seat d e z, i.1.1 = x ∧ lastSeat i ∧ (cross i).1.1 = ones d ∧
      cross i ∉ scatter d e z a ∧ cross i ∈ scatter d e z b := by
  refine ⟨((x,ones d),ones e,ones z,l),rfl,⟨rfl,rfl⟩,rfl,?_⟩
  simp [membership,mask,cross,firstSeat,ha,hb]

def clip (h : d ≤ e) (v : Word e) : Word d := fun i => v (Fin.castLE h i)

theorem clip_ones {i j : ℕ} (h : i ≤ j) : clip h (ones j) = ones i := rfl

def down {D E Z : ℕ} (x : d ≤ D) (y : e ≤ E) (u : z ≤ Z) :
    Seat D E Z → Seat d e z :=
  Prod.map (Prod.map (clip x) (clip x)) (Prod.map (clip y) (Prod.map (clip u) id))

theorem old_seats {D E Z : ℕ} (x : d ≤ D) (y : e ≤ E) (u : z ≤ Z)
    (a : Finset (Fin 576)) (i : Seat D E Z) :
    down x y u (cross i) = cross (down x y u i) ∧
    (lastSeat i → lastSeat (down x y u i)) ∧
    (i ∈ scatter D E Z a → down x y u i ∈ scatter d e z a) := by
  refine ⟨rfl,?_,?_⟩
  · rintro ⟨h,k⟩
    simp [lastSeat,down,h,k,clip_ones]
  · rw [membership,membership]
    rintro ⟨⟨h,k⟩,t⟩
    simp [mask,firstSeat,down,h,k,t,clip_ones]

def startBits (k : ℕ) := 8*k-12
def tailBits (k : ℕ) := 16*k+16
def auxBits (k : ℕ) := 72*k+12

/-- The two subdivisions have exactly the native multiplicities for
T = M^2, after removing the common positive factor q D₂. -/
theorem exact_axes {k : ℕ} (h : 3 ≤ k) :
    (2:ℕ)^(startBits k) = (fieldSize k / 8)^4 ∧
    2^(startBits k + tailBits k) = marks k ∧
    2^(startBits k + auxBits k) = (fieldSize k)^40 := by
  have u : fieldSize k = 2^(2*k) := by rw [fieldSize,show (4:ℕ) = 2^2 by decide,← pow_mul]
  have v : fieldSize k = 2^(2*k-3)*8 := by
    rw [u,show (8:ℕ) = 2^3 by decide,← pow_add,show 2*k-3+3 = 2*k by omega]
  refine ⟨?_,?_,?_⟩
  · rw [v,Nat.mul_div_cancel _ (by decide : 0 < 8),← pow_mul]
    congr 1
    unfold startBits
    omega
  · rw [marks,(native_numbers k).2.2.2,u,show (16:ℕ) = 2^4 by decide,← pow_mul,← pow_add]
    congr 1
    unfold startBits tailBits
    omega
  · rw [u,← pow_mul]
    congr 1
    unfold startBits auxBits
    omega

/-- One fixed nonzero normalized price difference, including absolute
positive counts on both sides. The change is invisible at all early marks. -/
theorem joint_gap {k : ℕ} (h : 3 ≤ k) :
    let a := Finset.Iio (⟨32,by decide⟩ : Fin 576)
    let b := Finset.Iio (⟨64,by decide⟩ : Fin 576)
    let n := startBits k
    let m := tailBits k
    let l := auxBits k
    (scatter n m l a).card = copies k ∧ (scatter n m l b).card = 2*copies k ∧
    (∀ i : Seat n m l, ¬lastSeat i →
      (cross i ∈ scatter n m l a ↔ cross i ∈ scatter n m l b)) ∧
    (∀ x : Word n, ∃ i : Seat n m l, i.1.1 = x ∧ lastSeat i ∧
        (cross i).1.1 = ones n ∧ cross i ∉ scatter n m l a ∧ cross i ∈ scatter n m l b) := by
  refine ⟨?_,?_,pair_correct _ _,fun x => every_origin _ _ ⟨32,by decide⟩
    (by decide) (by decide) x _ _⟩
  · rw [scatter_count,Fin.card_Iio,(exact_axes h).2.2,(native_numbers k).1]
  · rw [scatter_count,Fin.card_Iio,(exact_axes h).2.2,(native_numbers k).1]
    norm_num
    ring

end D0.PhiTest
