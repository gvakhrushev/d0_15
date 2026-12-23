import D0Switches

/-! Exactly what the old question costs if one checks the origin class
on the way to the working ranks. The original positions, both permutations
and both polarities are retained. No assertion about the equations of motion
is used to select the program. -/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0GRExecution

abbrev Zone (r : Reading) := Finset (Fin r.size)

/-- Only a representation of the count test. The physical device still
has all its last positions. -/
def narrow (r : Reading) (B : Zone r) : Reading :=
  {r with last := r.last ∩ B}

def localized (r : Reading) (B : Zone r) := r.left \ B = r.right \ B

def holds (r : Reading) (B : Zone r) (w : Plan r) :=
  B.image w.1 = B ∧ B.image w.2.1 = B

def checked (r : Reading) (B : Zone r) :=
  ∃ w : Plan r, exchanges r w ∧ holds r B w ∧ safe r w

theorem limited (r : Reading) (B : Zone r) (near : localized r B) (w : Plan r)
    (origin : holds r B w) (ok : safe r w) : (narrow r B).possible := by
  have agree (x) (hz : x ∉ r.last ∩ B) :
      x ∈ r.left.image w.1 ∩ B ↔ x ∈ r.right.image w.2.1 ∩ B := by
    by_cases b : x ∈ B
    · have h : x ∉ r.last := fun e => hz (Finset.mem_inter.mpr ⟨e,b⟩)
      simp only [Finset.mem_inter,same_outside r w ok x h]
    · simp [b]
  have ab := kept_count_bound _ _ _ agree
  have a : (r.left.image w.1 ∩ B).card = (r.left ∩ B).card := by
    rw [← origin.1,← Finset.image_inter _ _ w.1.injective,Finset.card_image_of_injective _ w.1.injective,
      origin.1]
  have b : (r.right.image w.2.1 ∩ B).card = (r.right ∩ B).card := by
    rw [← origin.2,← Finset.image_inter _ _ w.2.1.injective,Finset.card_image_of_injective _ w.2.1.injective,
      origin.2]
  rw [a,b] at ab
  have x := Finset.card_inter_add_card_sdiff r.left B
  have y := Finset.card_inter_add_card_sdiff r.right B
  rw [show r.left \ B = r.right \ B from near] at x
  rw [access,Reading.bound]
  simp only [narrow]
  omega

variable {n : ℕ}

/-- Two target sets of the requested sizes inside B, agreeing off Z.
Choosing them needs only the two tables available before the input. -/
theorem put_excess (B Z : Finset (Fin n)) {u v : ℕ}
    (ub : u ≤ B.card) (le : v ≤ u) (cap : u ≤ v + (Z ∩ B).card) :
    ∃ A C : Finset (Fin n), A ⊆ B ∧ C ⊆ B ∧ A.card = u ∧ C.card = v ∧
      ∀ x ∉ Z, x ∈ A ↔ x ∈ C := by
  obtain ⟨D,d,h⟩ := Finset.exists_subset_card_eq
    (show u-v ≤ (Z ∩ B).card by omega)
  have db := Finset.Subset.trans d Finset.inter_subset_right
  have room : v ≤ (B \ D).card := by
    rw [Finset.card_sdiff_of_subset db]
    omega
  obtain ⟨C,c,m⟩ := Finset.exists_subset_card_eq room
  have cb := Finset.Subset.trans c (Finset.sdiff_subset)
  have dis : Disjoint D C :=
    Finset.disjoint_left.mpr fun _ hd hc => (Finset.mem_sdiff.mp (c hc)).2 hd
  refine ⟨D ∪ C,C,Finset.union_subset db cb,cb,?_,m,?_⟩
  · rw [Finset.card_union_of_disjoint dis]
    omega
  · intro x hx
    have nd : x ∉ D := fun a => hx (Finset.mem_inter.mp (d a)).1
    simp [nd]

theorem put_both (B Z : Finset (Fin n)) {u v : ℕ}
    (ub : u ≤ B.card) (vb : v ≤ B.card)
    (uv : u ≤ v + (Z ∩ B).card) (vu : v ≤ u + (Z ∩ B).card) :
    ∃ A C : Finset (Fin n), A ⊆ B ∧ C ⊆ B ∧ A.card = u ∧ C.card = v ∧
      ∀ x ∉ Z, x ∈ A ↔ x ∈ C := by
  rcases le_total v u with h|h
  · exact put_excess B Z ub h uv
  obtain ⟨C,A,c,a,m,k,e⟩ := put_excess B Z vb h vu
  exact ⟨A,C,a,c,k,m,fun x z => (e x z).symm⟩

theorem in_place (X A B : Finset (Fin n)) (inside : A ⊆ B)
    (num : A.card = (X ∩ B).card) :
    ∃ p : Equiv.Perm (Fin n), Function.Involutive p ∧ B.image p = B ∧
      X.image p = A ∪ (X \ B) := by
  obtain ⟨p,i,a,fix⟩ := supported_exchange (X ∩ B) A num.symm
  have out (x) (b : x ∉ B) : p x = x :=
    fix x (fun y => b (Finset.mem_inter.mp y).2) (fun y => b (inside y))
  have keep : B.image p = B := by
    refine Finset.eq_of_subset_of_card_le ?_ (Finset.card_image_of_injective _ p.injective).symm.le
    rintro x y
    obtain ⟨v,hv,rfl⟩ := Finset.mem_image.mp y
    by_contra bn
    have eq : p v = v := p.injective (out (p v) bn)
    exact bn (by rwa [eq])
  have rest : (X \ B).image p = X \ B := by
    calc
      _ = (X \ B).image id := Finset.image_congr (fun x hx => out x (Finset.mem_sdiff.mp hx).2)
      _ = _ := Finset.image_id
  refine ⟨p,i,keep,?_⟩
  have spl : (X ∩ B) ∪ (X \ B) = X := by
    ext x
    simp only [Finset.mem_union, Finset.mem_inter, Finset.mem_sdiff]
    tauto
  calc
    _ = ((X ∩ B) ∪ (X \ B)).image p := by rw [spl]
    _ = _ := by rw [Finset.image_union,a,rest]

theorem cut_iff (r : Reading) (B : Zone r) (near : localized r B) :
    checked r B ↔ (narrow r B).possible := by
  constructor
  · rintro ⟨w,_,e,h⟩
    exact limited r B near w e h
  intro ok
  have x := Finset.card_inter_add_card_sdiff r.left B
  have y := Finset.card_inter_add_card_sdiff r.right B
  rw [show r.left \ B = r.right \ B from near] at x
  rw [access,Reading.bound] at ok
  simp only [narrow] at ok
  obtain ⟨A,C,a,c,u,v,agree⟩ := put_both B r.last
    (Finset.card_le_card (show r.left ∩ B ⊆ B from Finset.inter_subset_right))
    (Finset.card_le_card (show r.right ∩ B ⊆ B from Finset.inter_subset_right)) (by omega) (by omega)
  obtain ⟨p,ip,bp,hp⟩ := in_place r.left A B a u
  obtain ⟨q,iq,bq,hq⟩ := in_place r.right C B c v
  have same (i) (h : i ∉ r.last) : i ∈ r.left.image p ↔ i ∈ r.right.image q := by
    simp only [hp,hq,Finset.mem_union,agree i h,show r.left \ B = r.right \ B from near]
  let flipBit : Equiv.Perm Bool := ⟨Bool.not,Bool.not,by decide,by decide⟩
  refine ⟨(p,q,(fun i => if i ∈ r.left.image p then Equiv.refl Bool else flipBit)),
    ⟨ip,iq⟩,⟨bp,bq⟩,?_⟩
  intro i hi m
  by_cases h : i ∈ r.left.image p <;>
    simp [returnsLetter_iff,delivered,← same i hi,h,flipBit]

end D0.PhiTest
