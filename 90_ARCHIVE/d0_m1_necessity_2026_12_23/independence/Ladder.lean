import History

/-! One fixed reader, independent of the field, detector prices and the
order of either version. At each rank it asks only one old question.
The block for j occupies the fraction 2^(-j-1) whenever it fits. -/
namespace D0.Independent.History
open Filter Topology
noncomputable section
open scoped Classical

def address {g : ℕ} (r : Fin g) :=
  Nat.findGreatest (fun j => (r.val+1)*2^j ≤ g) g

theorem block {g k j : ℕ} (card : k*2^(j+1) = g) (r : Fin g)
    (low : k ≤ r.val) (high : r.val < 2*k) : address r = j := by
  have ok : (r.val+1)*2^j ≤ g := by
    calc
      _ ≤ 2*k*2^j := Nat.mul_le_mul_right _ high
      _ = g := by rw [← card,pow_succ]; ring
  have small : j ≤ g := j.lt_two_pow_self.le.trans
    ((Nat.le_mul_of_pos_left _ (Nat.succ_pos _)).trans ok)
  refine Nat.findGreatest_eq_iff.mpr ⟨small,fun _ => ok,?_⟩
  intro n hn _ le
  have e : k*2^(j+1) < (r.val+1)*2^n :=
    (Nat.mul_lt_mul_of_pos_right (by omega : k < r.val+1) (by positivity)).trans_le
      (Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide) hn))
  exact (not_lt_of_ge (le.trans_eq card.symm)) e

def single (i : ℕ) : Ask := .test i (.halt false) (.halt true)

theorem chosen (i : ℕ) (h : Ask.History) : Ask.run h (single i) = h i := by
  simp [single,Ask.run]

theorem enough {g k j : ℕ} (card : k*2^(j+1) = g) (h : Ask.History) :
    k ≤ (Volume.differs (Ask.data (fun r : Fin g => single (address r)) h)
      (Ask.data (fun r => single (address r)) (Ask.change h j))).card := by
  have room : 2*k ≤ g := by
    rw [← card,pow_succ,mul_comm 2 k,← mul_assoc]
    exact Nat.mul_le_mul_right _ (Nat.le_mul_of_pos_right _ (by positivity))
  let a := fun i : Fin k => (⟨k+i.val,by omega⟩ : Fin g)
  have inj : Function.Injective a := by
    intro i t eq
    exact Fin.ext (Nat.add_left_cancel (congr_arg Fin.val eq))
  have b : (Finset.univ.image a).card = k := by
    rw [Finset.card_image_of_injective _ inj,Finset.card_univ,Fintype.card_fin]
  refine b.symm.trans_le (Finset.card_le_card ?_)
  intro i hi
  obtain ⟨z,_,e⟩ := Finset.mem_image.mp hi
  subst i
  have key := block card (a z) (by simp [a]) (by simp only [a];omega)
  simp [Volume.differs,Ask.data,chosen,key,Ask.change]

variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {p : v.Plan}

def reader (r : Volume.View p) (h : Ask.History) : History v where
  plan := p
  view := r
  index i := Volume.position i
  query _ z := single (address z)
  start := h

theorem one_read (r : Volume.View p) (h : Ask.History) :
    (reader r h).heavy 1 = 0 := by
  have ok {g : ℕ} (z : Fin g) : Ask.spent (fun i => single (address i)) h z = 1 := by
    simp [Ask.spent,single,Ask.uses]
  simp [heavy,reader,Ask.long,ok]

theorem old_bit (r : Volume.View p) (h : Ask.History) {j : ℕ}
    (ok : Volume.localRead r (j+1)) (i : I) : (reader r h).compare i j := by
  obtain ⟨c,read⟩ := ok i
  have e := (c.size_iff r).mp read
  rw [← c.size] at e
  apply ((reader r h).one i j).mpr
  exact ((Nat.mul_lt_mul_right (by positivity : 0 < 2^(j+1))).mp e).trans_le (enough c.size h)

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {a : ∀ n, Volume (J n) (y n)}

theorem converse (h : Ask.History) (u : Volume.continues a) :
    ∃ f : ∀ n, History (a n), finiteReading f ∧ retained f ∧
      ∀ n, (f n).start = h ∧ (f n).heavy 1 = 0 := by
  obtain ⟨_,r,g⟩ := u
  refine ⟨fun n => reader (r n) h,fun c => ⟨1,Eventually.of_forall fun n => ?_⟩,
    fun j => (g (j+1)).mono fun n b => old_bit (r n) h b,fun n => ⟨rfl,one_read _ _⟩⟩
  rw [one_read,zero_mul]
  exact (a n).occupied

end
end D0.Independent.History
