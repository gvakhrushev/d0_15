import D0.Condensed.IncrementMetricArchive

/-!
# Ten fixed comparisons on the stages

The clock is compared with a fixed fraction of its background value.
The other nine tests only ask for the sign on vectors of Minkowski square
one. Both orientations of a given response are obtained on the archive.
-/

noncomputable section

namespace D0.Condensed.IncrementMetric.Archive

open D0.Foundation Records Matrix SectionOperator

/-- In spatial plane (i,j) use coordinates (7,5s,5t). -/
def beam (i j : Fin 4) (s t : ℝ) : Vec :=
  Pi.single 0 7 + Pi.single i (5*s) + Pi.single j (5*t)

def q (G : Mat) (v : Vec) : ℝ := v ⬝ᵥ (G *ᵥ v)

def rays (G : Mat) (i j : Fin 4) (P : ℝ → Prop) : Prop :=
  P (q G (beam i j 1 1)) ∧ P (q G (beam i j 1 (-1))) ∧ P (q G (beam i j (-1) (-1)))

def nine (G : Mat) (P : ℝ → Prop) : Prop :=
  rays G 1 2 P ∧ rays G 2 3 P ∧ rays G 3 1 P

def Pass (G : Mat) : Prop := 4 * G 0 0 < -3 ∧ nine G (0 < ·)

theorem beam_eq {G : Mat} (hs : G.IsSymm) (i j : Fin 4) (s t : ℝ) :
    q G (beam i j s t) = 49*G 0 0 + 70*(s*G 0 i + t*G 0 j) +
      25*(s^2*G i i + t^2*G j j) + 50*s*t*G i j := by
  simp only [q, beam, add_dotProduct, single_dotProduct, mulVec, dotProduct_add, dotProduct_single]
  rw [hs.apply 0 i, hs.apply 0 j, hs.apply i j]
  ring

theorem background : nine minkowski4 (· = 1) := by
  simp only [nine, rays, beam_eq minkowski4_isSymm]
  norm_num [show minkowski4 0 0 = -1 by rfl, show minkowski4 1 1 = 1 by rfl,
    show minkowski4 2 2 = 1 by rfl, show minkowski4 3 3 = 1 by rfl,
    show minkowski4 0 1 = 0 by rfl, show minkowski4 0 2 = 0 by rfl,
    show minkowski4 0 3 = 0 by rfl, show minkowski4 1 2 = 0 by rfl,
    show minkowski4 2 3 = 0 by rfl, show minkowski4 3 1 = 0 by rfl]

theorem background_pass : Pass minkowski4 := by
  refine ⟨by norm_num [minkowski4, minkowskiDiag], ?_⟩
  unfold nine rays
  simp only [background.1.1, background.1.2.1, background.1.2.2, background.2.1.1,
    background.2.1.2.1, background.2.1.2.2, background.2.2.1, background.2.2.2.1,
    background.2.2.2.2, zero_lt_one, and_self]

theorem ray_bound {G : Mat} {v : Vec} (hη : q minkowski4 v = 1)
    (ha : 0 < q (minkowski4 + G) v) (hb : 0 < q (minkowski4 - G) v) : |q G v| ≤ 1 := by
  unfold q at *
  rw [add_mulVec, dotProduct_add, hη] at ha
  rw [sub_mulVec, dotProduct_sub, hη] at hb
  exact abs_le.mpr ⟨by linarith, by linarith⟩

lemma rays_bound {G : Mat} {i j : Fin 4} (hη : rays minkowski4 i j (· = 1))
    (ha : rays (minkowski4 + G) i j (0 < ·)) (hb : rays (minkowski4 - G) i j (0 < ·)) :
    rays G i j (fun x => |x| ≤ 1) :=
  ⟨ray_bound hη.1 ha.1 hb.1, ray_bound hη.2.1 ha.2.1 hb.2.1,
    ray_bound hη.2.2 ha.2.2 hb.2.2⟩

theorem compare_pair {G : Mat} (ha : Pass (minkowski4 + G)) (hb : Pass (minkowski4 - G)) :
    |G 0 0| ≤ 1/4 ∧ nine G (fun x => |x| ≤ 1) := by
  refine ⟨?_, rays_bound background.1 ha.2.1 hb.2.1,
    rays_bound background.2.1 ha.2.2.1 hb.2.2.1, rays_bound background.2.2 ha.2.2.2 hb.2.2.2⟩
  have h := ha.1
  have k := hb.1
  norm_num [minkowski4, minkowskiDiag] at h k
  rw [abs_le]
  constructor <;> linarith

/-- Invert the same three cyclic equations for each spatial index.
The right hand sides involve measured numbers only. -/
lemma cyclic {G : Mat} (hs : G.IsSymm) (i j k : Fin 4)
    (hx : rays G i j (fun x => |x| ≤ 1)) (hy : rays G j k (fun x => |x| ≤ 1))
    (hz : rays G k i (fun x => |x| ≤ 1)) :
    |280*G 0 i| ≤ 6 ∧ |200*G i j| ≤ 8 ∧ |200*G i i + 196*G 0 0| ≤ 16 := by
  let P := fun a b => q G (beam a b 1 1)
  let C := fun a b => q G (beam a b 1 (-1))
  let M := fun a b => q G (beam a b (-1) (-1))
  have ht : 280*G 0 i =
      P i j - M i j - P j k + M j k + P k i - M k i := by
    simp only [P, M, beam_eq hs]
    ring
  have hu : 200*G i j =
      P i j - 2*C i j + M i j - P j k + M j k + P k i - M k i := by
    simp only [P, C, M, beam_eq hs]
    ring
  have hd : 200*G i i + 196*G 0 0 =
      3*P i j + 2*C i j - M i j - P j k - 2*C j k - M j k -
        P k i + 2*C k i + 3*M k i := by
    simp only [P, C, M, beam_eq hs]
    ring
  change |P i j| ≤ 1 ∧ |C i j| ≤ 1 ∧ |M i j| ≤ 1 at hx
  change |P j k| ≤ 1 ∧ |C j k| ≤ 1 ∧ |M j k| ≤ 1 at hy
  change |P k i| ≤ 1 ∧ |C k i| ≤ 1 ∧ |M k i| ≤ 1 at hz
  rw [ht, hu, hd]
  simp only [abs_le] at hx hy hz ⊢
  and_intros <;> linarith only [hx, hy, hz]

theorem tests_bound {G : Mat} (hs : G.IsSymm)
    (ha : Pass (minkowski4 + G)) (hb : Pass (minkowski4 - G)) :
    ∀ i j, |G i j| ≤ 13/40 := by
  obtain ⟨ht, hx, hy, hz⟩ := compare_pair ha hb
  have a := cyclic hs 1 2 3 hx hy hz
  have b := cyclic hs 2 3 1 hy hz hx
  have c := cyclic hs 3 1 2 hz hx hy
  simp only [abs_le] at ht a b c
  intro i j
  have cases4 (k : Fin 4) : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 := by omega
  rcases cases4 i with rfl | rfl | rfl | rfl <;>
    rcases cases4 j with rfl | rfl | rfl | rfl <;>
    simp only [abs_le, hs.apply 0 1, hs.apply 0 2, hs.apply 0 3,
      hs.apply 1 2, hs.apply 2 3, hs.apply 3 1] <;>
    constructor <;> linarith only [ht, a, b, c]

/-- The variation bound is derived from finite comparisons. -/
theorem tests_budget {A : ℕ → Mat} (hs : ∀ i, (A i).IsSymm)
    (h : ∀ n x, Pass (observed A n x)) :
    ∀ i j, Bound 1 (13/40) (fun k => A k i j) := by
  apply (budget_iff _ _).mp
  intro n x i j
  have hneg := h n (opposite x)
  rw [opposite_read] at hneg
  rw [observed, add_apply, add_sub_cancel_left]
  exact tests_bound (deviation_symm hs n x) (h n x) hneg i j

end D0.Condensed.IncrementMetric.Archive
