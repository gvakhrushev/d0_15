import Packets

/-! Non-uniform costs on the actual versions. Each rank can use its
own orientation before the choice. All occupied ranks, including
the last ones, count in the permutation. -/
namespace D0.Independent.Order
open D0.GRFinish D0GRExecution Finset
noncomputable section
variable {r : Reading} (c : Fin r.size → Bool → ℝ)

def sideCost (p : Order r) (i : Fin r.size) (s : Bool) :=
  if p.send i s false then c i s else 0
def fee (p : Order r) (i : Fin r.size) := p.sideCost c i false + p.sideCost c i true
def charge (p : Order r) := ∑ i, p.fee c i
def low (i : Fin r.size) := min (c i false) (c i true)

theorem error_eq (p : Order r) (i : Fin r.size) (s m : Bool) :
    p.send i s m ≠ m ↔ p.send i s false = true := by
  cases m <;> simp [opposite]

/-- Even if only one message is detectable, correctness for that
message on this version fixes the other one too. -/
theorem all_messages (p : Order r) (i : Fin r.size) (s m : Bool)
    (fixed : p.send i s m = m) (k : Bool) : p.send i s k = k :=
  Classical.byContradiction fun bad => (p.error_eq i s m).mpr ((p.error_eq i s k).mp bad) fixed

variable (nonneg : ∀ i s, 0 ≤ c i s)
include nonneg in
theorem free (p : Order r) (i : Fin r.size) : 0 ≤ p.fee c i := by
  unfold fee sideCost
  split_ifs <;> have a := nonneg i true <;> have b := nonneg i false <;> linarith

theorem necessary (p : Order r) (i : Fin r.size) (h : i ∈ p.blind) :
    low c i ≤ p.fee c i := by
  rw [blind_iff] at h
  unfold low fee sideCost
  cases a : p.send i false false <;> cases b : p.send i true false <;>
    simp [a,b] at h ⊢

include nonneg in
theorem subset (p : Order r) : ∃ D : Finset (Fin r.size), D.card = H r ∧
    (∑ i ∈ D, low c i) ≤ p.charge c := by
  obtain ⟨D,sub,n⟩ := exists_subset_card_eq p.variation
  refine ⟨D,n,(sum_le_sum fun i hi => p.necessary c i (sub hi)).trans ?_⟩
  exact sum_le_sum_of_subset_of_nonneg (subset_univ D) (fun i _ _ => p.free c nonneg i)

def cover (r : Reading) (Z : Finset (Fin r.size)) : Reading := {r with last := Z}

theorem enough (D : Finset (Fin r.size)) (n : H r ≤ D.card) : (cover r D).possible := by
  rw [Reading.possible,first_reading_iff]
  simp only [cover]
  unfold H at n
  omega

/-- Preserve the costlier version, with the choice made in advance
and independently at every rank. -/
def put (p : Order r) (i : Fin r.size) :=
  if c i false ≤ c i true then p.send i true false else p.send i false false

def orient (p : Order r) : Order r :=
  ⟨p.first,p.second,fun i => Equiv.trans
    (if put c p i then (⟨Bool.not,Bool.not,by decide,by decide⟩ : Equiv.Perm Bool)
      else Equiv.refl Bool) (p.write i)⟩

theorem sent (p : Order r) (i : Fin r.size) (s : Bool) :
    (p.orient c).send i s false = p.send i s (put c p i) := by
  cases k : put c p i <;> simp [send,orient,k]

include nonneg in
theorem cheaper (p : Order r) (i : Fin r.size) : (p.orient c).fee c i ≤ low c i := by
  have x := nonneg i false
  have y := nonneg i true
  simp only [fee,sideCost,sent,low,put]
  by_cases e : c i false ≤ c i true
  · simp only [if_pos e,min_eq_left e]
    cases a : p.send i true false <;> simp [opposite,a] <;> split <;> first | exact le_rfl | exact x
  simp only [if_neg e,min_eq_right (le_of_not_ge e)]
  cases a : p.send i false false <;> simp [opposite,a] <;> split <;> first | exact le_rfl | exact y

include nonneg in
theorem place (D : Finset (Fin r.size)) (n : H r ≤ D.card) :
    ∃ p : Order r, p.charge c ≤ ∑ i ∈ D, low c i := by
  obtain ⟨v,good⟩ := (order_iff _).mpr (enough D n)
  let p : Order r := ⟨v.first,v.second,v.write⟩
  have fixed (i : Fin r.size) (out : i ∉ D) (s m : Bool) : p.send i s m = m :=
    good i out s m
  refine ⟨p.orient c,?_⟩
  have same : ∑ i ∈ D, (p.orient c).fee c i = (p.orient c).charge c := by
    refine sum_subset (subset_univ _) fun i _ h => ?_
    simp [fee,sideCost,sent,put,fixed i h]
  rw [← same]
  exact sum_le_sum (fun i _ => p.cheaper c nonneg i)

include nonneg in
theorem exact_budget (d : ℝ) :
    (∃ p : Order r, p.charge c ≤ d) ↔
      ∃ D : Finset (Fin r.size), D.card = H r ∧ (∑ i ∈ D, low c i) ≤ d := by
  constructor
  · rintro ⟨p,h⟩
    obtain ⟨D,n,e⟩ := p.subset c nonneg
    exact ⟨D,n,e.trans h⟩
  rintro ⟨D,n,h⟩
  obtain ⟨p,e⟩ := place c nonneg D n.ge
  exact ⟨p,e.trans h⟩

end
end D0.Independent.Order
namespace D0.Independent.Order
open D0.GRFinish D0GRExecution Finset
noncomputable section
open scoped Classical
variable {r : Reading} (c : Fin r.size → Bool → ℝ)

def dark := univ.filter fun i => low c i = 0

theorem zero_budget (nonneg : ∀ i s, 0 ≤ c i s) :
    (∃ p : Order r, p.charge c ≤ 0) ↔ H r ≤ (dark c).card := by
  rw [exact_budget c nonneg]
  constructor
  · rintro ⟨D,n,e⟩
    have sub : D ⊆ dark c := by
      intro i member
      have lower (j) : 0 ≤ low c j := le_min (nonneg j false) (nonneg j true)
      have k := single_le_sum (f := low c) (fun j _ => lower j) member
      exact mem_filter.mpr ⟨mem_univ _,le_antisymm (k.trans e) (lower _)⟩
    exact n ▸ card_le_card sub
  intro h
  obtain ⟨D,sub,n⟩ := exists_subset_card_eq h
  exact ⟨D,n,(sum_eq_zero (fun _ hi => (mem_filter.mp (sub hi)).2)).le⟩

end
end D0.Independent.Order
