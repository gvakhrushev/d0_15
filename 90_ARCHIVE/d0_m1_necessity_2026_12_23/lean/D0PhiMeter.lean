import D0PhiDigits

/-!
One extra tick on the negative side, channel zero, precisely at
tags below the recorded integer. Other channels still pay one tick
on both sides. A single reversible program, independent even of the
input path, returns the old bit in every comparison.
-/
namespace D0.PhiTest
open D0.GRFinish D0.Physical D0.Resolution D0.M1Test D0GRExecution

def amountAt (x : Path) (k : ℕ) : Fin (copies k) :=
  ⟨digits x (bits k),digits_lt x _⟩

def person (x : Path) {k : ℕ} (t : Fin (copies k)) : Pair :=
  (false,decide (t < amountAt x k))

def counts (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) : ℕ :=
  copies k + if i = 0 ∧ s = false then digits x (bits k) else 0

theorem tick_count (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    ∑ t : Fin (copies k), ticks wide (person x t) i s = counts x k i s := by
  have h (t : Fin (copies k)) :
      ticks wide (person x t) i s = 1 + if i = 0 ∧ s = false then
        (if t < amountAt x k then 1 else 0) else 0 := by
    cases s <;> by_cases e : i = 0 <;> by_cases z : t < amountAt x k <;>
      simp [ticks,wide,person,flag,e,z]
  simp only [h,Finset.sum_add_distrib,Finset.sum_const,Finset.card_univ,Fintype.card_fin,
    smul_eq_mul,mul_one,counts]
  by_cases e : i = 0 ∧ s = false
  · simp only [if_pos e,Finset.sum_boole]
    have eq : Finset.univ.filter (fun t => t < amountAt x k) = Finset.Iio (amountAt x k) :=
      Finset.ext fun _ => by simp
    rw [eq,Fin.card_Iio]
    rfl
  · simp [e]

theorem between_counts (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    copies k ≤ counts x k i s ∧ counts x k i s ≤ 2*copies k := by
  have h : digits x (bits k) < copies k := digits_lt _ _
  unfold counts
  split <;> omega

def stopAt (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) : Fin (slots k) :=
  ⟨counts x k i s,((between_counts x k i s).2.trans (wide_room k)).trans_lt (base k).isLt⟩

def measureAt (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) : Reading where
  size := slots k
  left := Finset.Iio (stopAt x k i s)
  right := Finset.Iio (stopAt x k i (!s))
  last := Finset.Ici (base k)

theorem measured_sizes (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    (measureAt x k i s).left.card = counts x k i s ∧
    (measureAt x k i s).right.card = counts x k i (!s) ∧
    (measureAt x k i s).last.card = perRow k :=
  ⟨Fin.card_Iio _,Fin.card_Iio _,(Fin.card_Ici (base k)).trans
    (show middle k + perRow k - middle k = perRow k by omega)⟩

theorem interval_switch (x : Path) (k : ℕ) (j : Fin (slots k)) (h : j.val < middle k)
    (i : Fin 74) (s : Bool) :
    relocate k j ∈ Finset.Iio (stopAt x k i s) ↔
      relocate k j ∈ Finset.Iio (place k false) := by
  rw [early_eq k j h false]
  obtain ⟨l,r⟩ := between_counts x k i s
  constructor
  · intro e
    apply (early_eq k j h true).mp
    have u := Finset.mem_Iio.mp e
    change (relocate k j).val < counts x k i s at u
    exact Finset.mem_Iio.mpr (u.trans_le r)
  · intro e
    have u := Finset.mem_Iio.mp ((early_eq k j h false).mpr e)
    change (relocate k j).val < (1 + false.toNat)*copies k at u
    simp only [Bool.toNat_false,add_zero,one_mul] at u
    exact Finset.mem_Iio.mpr (u.trans_le l)

def meterPlan (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) : Plan (measureAt x k i s) :=
  (relay k,relay k,twists k false)

theorem every_return (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    safe (measureAt x k i s) (meterPlan x k i s) := by
  intro j hj m
  change Fin (slots k) at j
  change j ∉ Finset.Ici (base k) at hj
  have h : j.val < middle k := lt_of_not_ge fun z => hj (Finset.mem_Ici.mpr z)
  change returnsLetter m (delivered ((Finset.Iio (stopAt x k i s)).image (relay k)) j
      (twists k false j m)) ∧
    returnsLetter m (delivered ((Finset.Iio (stopAt x k i (!s))).image (relay k)) j
      (twists k false j m))
  simp only [returnsLetter_iff,delivered,assigned,twists,interval_switch x k j h]
  by_cases y : relocate k j ∈ Finset.Iio (place k false) <;> simp [y]

theorem every_possible (x : Path) (k : ℕ) (i : Fin 74) (s : Bool) :
    (measureAt x k i s).possible :=
  (early_iff_old _ _ _).mpr ⟨relay k,relay k,twists k false,every_return x k i s⟩

end D0.PhiTest
