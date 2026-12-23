import Names

/-! A fixed finite restriction on the names of one experiment. The
remaining names retain all settings, one setting for the entire list.
In the clock, choose d binary places of a different surviving axis. -/
namespace D0.Independent.Volume
open D0.GRFinish
noncomputable section
open scoped Classical

variable {I : Type} [Fintype I] {x : I → ℝ} (v : Volume I x)

def row (i : I) : Volume Unit (fun _ => x i) :=
  ⟨fun _ => v.probe i,⟨()⟩⟩

variable {v} {p : v.Plan}

def part (p : v.Plan) (i : I) : (v.row i).Plan := fun _ => p i

def View.partAt (r : View p) (i : I) : View (part p i) where
  E := r.E
  out j := r.out ⟨i,j.2⟩
  bit j := r.bit ⟨i,j.2⟩
  keep _ := r.keep _
  live _ := r.live _
  shared j h := r.shared ⟨i,j.2⟩ (Finset.mem_filter.mpr
    ⟨Finset.mem_univ _,(Finset.mem_filter.mp h).2⟩)

def position (i : I) : (v.row i).Slot ≃
    Fin (v.probe i).L × Fin (v.probe i).q.last.card := by
  apply Fintype.equivOfCardEq
  simp [Slot,row,Fintype.card_sigma,(v.probe i).size]

/-- A specific cylinder, including the experimenter's original enumeration.
The prefix is fixed across all settings. The bit to be observed is not. -/
structure Strip {v : Volume I x} (i : I) (d : ℕ) where
  e : (v.row i).Slot ≃ Fin (v.probe i).L × Fin (v.probe i).q.last.card
  z : Finset (Fin (v.probe i).q.last.card)
  size : z.card * 2^d = (v.probe i).q.last.card

namespace Strip
variable {i : I} {d : ℕ}

theorem existsAt (dv : 2^d ∣ (v.probe i).q.last.card) : Nonempty (Strip (v := v) i d) := by
  obtain ⟨k,eq⟩ := dv
  have b : k ≤ (Finset.univ : Finset (Fin (v.probe i).q.last.card)).card := by
    rw [Finset.card_univ,Fintype.card_fin,eq]
    exact Nat.le_mul_of_pos_left _ (by positivity)
  obtain ⟨z,_,n⟩ := Finset.exists_subset_card_eq b
  exact ⟨⟨position i,z,by rw [n,mul_comm,← eq]⟩⟩

def reads (c : Strip (v := v) i d) (r : View p) := uniform (r.partAt i) c.e c.z

theorem size_iff (c : Strip (v := v) i d) (r : View p) :
    c.reads r ↔ (p i).blind.card * 2^d < (v.probe i).q.last.card := by
  rw [reads,cap,card]
  have eq : (∑ j : Unit, (part p i j).blind.card) = (p i).blind.card := by
    simp [part]
    rfl
  rw [eq,← Nat.mul_lt_mul_right (show 0 < 2^d by positivity),c.size]

end Strip

def localRead (r : View p) (d : ℕ) :=
  ∀ i, ∃ c : Strip (v := v) i d, c.reads r

theorem implies (r : View p) {d : ℕ} (h : localRead r d) : stable r (2^d) := by
  rw [cutoff,card,Finset.sum_mul,base]
  letI := v.live
  apply Finset.sum_lt_sum_of_nonempty Finset.univ_nonempty
  intro i _
  obtain ⟨c,k⟩ := h i
  exact (c.size_iff r).mp k

theorem exact_local (r : View p) (d : ℕ)
    (dv : ∀ i, 2^d ∣ (v.probe i).q.last.card)
    (ord : ∀ i, (v.probe i).sorted (p i)) :
    localRead r d ↔ ∀ i, |x i| * 2^d < (v.probe i).τ := by
  refine forall_congr' fun i => ?_
  let a := v.probe i
  let b : Pool (x i) := ⟨a,_,a.last,(Finset.card_le_univ _).trans_eq (Fintype.card_fin _)⟩
  have good (c : Strip (v := v) i d) :
      c.reads r ↔ |x i| * 2^d < a.τ := by
    have g : 0 < (a.q.last.card:ℝ) := by exact_mod_cast a.last
    rw [c.size_iff,← mul_lt_mul_iff_left₀ g,mul_right_comm,a.count,mul_assoc,
      mul_lt_mul_iff_right₀ a.pos]
    have eq : (p i).blind.card = Order.H a.q :=
      (congr_arg Finset.card (b.sorted_blind (p i) (ord i))).trans b.tail_card
    rw [eq]
    exact_mod_cast Iff.rfl
  obtain ⟨c⟩ := Strip.existsAt (dv i)
  exact ⟨fun ⟨z,k⟩ => (good z).mp k,fun k => ⟨c,(good c).mpr k⟩⟩

end
end D0.Independent.Volume
