import D0PhiGrowing

/-!
Complete classification of the very same growing-price model under a
change only of the obligation on the working rank. Include the two
raw tables in one prescribed group. All other ranks are paid as before.
An arbitrary group works. No locality, symmetry or growth is assumed.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test Filter Topology
noncomputable section

structure Grouping where
  zone : ∀ k, Finset (Fin (slots k))
  includes : ∀ k, Finset.Iio (place k true) ⊆ zone k

variable (b : Grouping)

def roomLeft (k : ℕ) := (Finset.Ici (base k) ∩ b.zone k).card

theorem in_group (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    Finset.Iio (stopAt x k i s) ⊆ b.zone k := by
  intro j hj
  have u := Finset.mem_Iio.mp hj
  change j.val < counts x k i s at u
  exact b.includes k (Finset.mem_Iio.mpr (u.trans_le (between_counts x k i s).2))

theorem group_local (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    localized (measureAt x k i s) (b.zone k) :=
  (Finset.sdiff_eq_empty_iff_subset.mpr (in_group b x k i s)).trans
    (Finset.sdiff_eq_empty_iff_subset.mpr (in_group b x k i (!s))).symm

def guards : Blocks growing where
  zone _ k _ := b.zone k
  near x k u := group_local b x k u.2.1 u.2.2

def guarded := atOrigin (guards b)

theorem room_test (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    checked (measureAt x k i s) (b.zone k) ↔
      (i = 0 → digits x (bits k) ≤ roomLeft b k) := by
  rw [cut_iff _ _ (group_local b x k i s),access,Reading.bound]
  obtain ⟨p,q,_⟩ := measured_sizes x k i s
  simp only [narrow,p,q]
  change (counts x k i s ≤ counts x k i (!s) + roomLeft b k ∧
          counts x k i (!s) ≤ counts x k i s + roomLeft b k) ↔ _
  cases s <;> by_cases hi : i = 0 <;> simp [counts,hi] <;> omega

theorem exact_permission (x : Path) :
    (guarded b).issued x ↔ ∀ k, digits x (bits k) ≤ roomLeft b k := by
  constructor
  · intro h k
    exact (room_test b x k 0 true).mp (h k (0,0,true)) rfl
  · intro h k i
    exact (room_test b x k i.2.1 i.2.2).mpr (fun _ => h k)

def aperture (k : ℕ) : ℝ := ((roomLeft b k : ℝ)+1) / (copies k : ℝ)
def fine := ∀ ε : ℝ, 0 < ε → ∃ k, aperture b k < ε

theorem aperture_pos (k : ℕ) : 0 < aperture b k := by
  have a := copies_positive k
  unfold aperture
  positivity

theorem need_small (x : Path) (ok : (guarded b).issued x) (k : ℕ) :
    priceFraction x ≤ aperture b k := by
  apply (price_interval x (bits k)).2.trans
  rw [upper,aperture,copies,Nat.cast_pow,Nat.cast_ofNat]
  exact div_le_div_of_nonneg_right
    (add_le_add_left (by exact_mod_cast (exact_permission b x).mp ok k) _)
    (by positivity)

theorem can_stay (x : Path) (ok : ∀ k, priceFraction x < aperture b k) :
    (guarded b).issued x := by
  rw [exact_permission]
  intro k
  have e := (price_interval x (bits k)).1.trans_lt (ok k)
  rw [lower,aperture,copies,Nat.cast_pow,Nat.cast_ofNat,
    div_lt_div_iff_of_pos_right (by positivity)] at e
  exact Nat.le_of_lt_succ (by exact_mod_cast e)

theorem no_issue (n : ℕ) (x : Path) (wrong : digits x (bits n) > roomLeft b n) :
    ¬ (guarded b).issued x := fun ok => (not_le.mpr wrong) ((exact_permission b x).mp ok n)

theorem zero_if_fine (small : fine b) (x : Path) (ok : (guarded b).issued x) :
    priceFraction x = 0 := by
  apply le_antisymm
  · by_contra! pos
    obtain ⟨k,hk⟩ := small _ pos
    exact (need_small b x ok k).not_gt hk
  · exact le_trans (by unfold lower; positivity) (price_interval x 0).1

/-- For any positive floor, even an unspecified one, a path with a
sufficiently late first B passes every level of the original schedule. -/
theorem survives_if_bounded (bad : ¬fine b) :
    ∃ x : Path, (guarded b).issued x ∧ 0 < priceFraction x := by
  unfold fine at bad
  push Not at bad
  obtain ⟨δ,pos,all⟩ := bad
  have endpt := (tendsto_pow_atTop_nhds_zero_of_lt_one
    (by norm_num : (0:ℝ) ≤ 1/2) (by norm_num)).comp ruler_grows
  obtain ⟨k,late⟩ := (endpt.eventually (gt_mem_nhds pos)).exists
  refine ⟨after k,can_stay b _ (fun j => ?_),?_⟩
  · rw [actual_gap]
    exact lt_of_lt_of_le late (all j)
  · rw [actual_gap]; positivity

/-- No cutoff has been added to the field equation. This exact test of
logical resolvability still has the original binary price records. -/
theorem fine_iff_stationary :
    fine b ↔ ∀ x, (guarded b).issued x → (guarded b).stationary x := by
  constructor
  · intro h x ok
    exact (exactly_stationary x).mpr ((all_zero x).mp (zero_if_fine b h x ok))
  · intro credit
    by_contra h
    obtain ⟨x,ok,wrong⟩ := survives_if_bounded b h
    exact wrong.ne' ((all_zero x).mpr ((exactly_stationary x).mp (credit x ok)))

def keepOne : Grouping where
  zone := localBlock
  includes k := before_base k true

def allRanks : Grouping where
  zone _ := Finset.univ
  includes _ := Finset.subset_univ _

theorem both_sizes (k : ℕ) :
    aperture keepOne k = 2 * (1/2:ℝ)^bits k ∧
    aperture allRanks k = 18 + (1/2:ℝ)^bits k := by
  have h : roomLeft keepOne k = 1 := inside_card k false true true
  have e : roomLeft allRanks k = perRow k := by
    simp only [roomLeft,allRanks,Finset.inter_univ]
    exact (measured_sizes (fun _ => false) k 0 true).2.2
  rw [aperture,aperture,h,e,perRow,copies,Nat.cast_mul,Nat.cast_pow,div_pow]
  push_cast
  constructor <;> field_simp <;> ring

end
end D0.PhiTest
