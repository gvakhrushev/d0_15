import Pair

/-! A query can be adaptive, with arbitrary repetition and dependence
on the old address. Count distinct old input positions encountered on
just one reference preparation. A precomputed answer must include the
old positions inspected to prepare it. -/
namespace D0.Independent
noncomputable section
open scoped Classical

inductive Ask where
  | halt (value : Bool)
  | test (i : ℕ) (left right : Ask)

namespace Ask

abbrev History := ℕ → Bool

def run (h : History) : Ask → Bool
  | halt x => x
  | test j l r => if h j then run h r else run h l

def uses (h : History) : Ask → Finset ℕ
  | halt _ => ∅
  | test j l r => insert j (if h j then uses h r else uses h l)

def change (h : History) (j : ℕ) := Function.update h j (!h j)

theorem same {h k : History} (a : Ask) (equal : ∀ i ∈ uses h a, h i = k i) :
    run h a = run k a := by
  induction a with
  | halt => rfl
  | test j l r ih il =>
    have e := equal j (by simp [uses])
    rw [run,run,← e]
    split
    next t => exact il fun i hi => equal i (by simp [uses,t,hi])
    next t => exact ih fun i hi => equal i (by simp [uses,t,hi])

theorem used (a : Ask) (h : History) (j : ℕ) (diff : run h a ≠ run (change h j) a) :
    j ∈ uses h a := by
  by_contra missed
  apply diff
  apply same
  intro i hi
  have n : i ≠ j := fun eq => missed (eq ▸ hi)
  simp [change,n]

variable {R : Type} [Fintype R] (q : R → Ask) (h : History)

def data (w : History) := fun r => run w (q r)
def spent (r : R) := (uses h (q r)).card
def long (m : ℕ) := Finset.univ.filter (fun r => m < spent q h r)

theorem count (b m : ℕ) :
    ∑ j ∈ Finset.range b,
        (Volume.differs (data q h) (data q (change h j))).card ≤
      Fintype.card R * m + (long q h m).card * b := by
  let hit := fun j r => data q h r ≠ data q (change h j) r
  have le (r) : ((Finset.range b).filter fun i => hit i r).card ≤
      m + (if r ∈ long q h m then b else 0) := by
    split
    next =>
      have k := Finset.card_le_card (Finset.filter_subset (fun i => hit i r) (Finset.range b))
      rw [Finset.card_range] at k
      omega
    next e =>
      simp [long] at e
      rw [add_zero]
      exact (Finset.card_le_card (show (Finset.range b).filter (fun i => hit i r) ⊆
        uses h (q r) from fun i hi => used _ _ _ (Finset.mem_filter.mp hi).2)).trans e
  have swap :
      (∑ j ∈ Finset.range b, (Volume.differs (data q h) (data q (change h j))).card) =
      ∑ r, ((Finset.range b).filter fun i => hit i r).card := by
    simp only [Volume.differs,Finset.card_filter]
    rw [Finset.sum_comm]
  rw [swap]
  refine (Finset.sum_le_sum (fun i _ => le i)).trans_eq ?_
  rw [Finset.sum_add_distrib,← Finset.sum_filter]
  simp

end Ask
end
end D0.Independent
