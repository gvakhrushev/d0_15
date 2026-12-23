import Repeat

/-! An explicit countable family of finite old preparations. The bound
holds for every size of table, not only for exact dyadic blocks. -/
namespace D0.Independent.Printer
open Filter Topology Set History
noncomputable section
variable {I : Type} [Fintype I] {x : I → ℝ} {v : Volume I x} {plan : v.Plan}

def one (e : Layout v) (r : Volume.View plan) : Printer v where
  table := e
  plan := plan
  view := r
  word h j := h (address j)
  finite := continuous_pi fun j => continuous_apply (address j)

theorem later {g m : ℕ} {a b : Old} (same : ∀ i < m, a i = b i) :
    (Volume.differs (fun j : Fin g => a (address j)) (fun j => b (address j))).card *
      2^m ≤ g := by
  let u := Volume.differs (fun j : Fin g => a (address j)) (fun j => b (address j))
  have inc : Set.MapsTo Fin.val (↑u : Set (Fin g))
      (↑(Finset.range (g / 2^m)) : Set ℕ) := by
    intro j hj
    have d : a (address j) ≠ b (address j) := (Finset.mem_filter.mp hj).2
    have big : m ≤ address j := le_of_not_gt fun h => d (same _ h)
    have place : (j.val+1)*2^address j ≤ g :=
      Nat.findGreatest_spec (P := fun i => (j.val+1)*2^i ≤ g) (Nat.zero_le g)
        (by simp)
    apply Finset.mem_range.mpr
    exact (Nat.le_div_iff_mul_le (by positivity)).mpr
      ((Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide) big)).trans place)
  have card := Finset.card_le_card_of_injOn _ inc Fin.val_injective.injOn
  rw [Finset.card_range] at card
  exact (Nat.le_div_iff_mul_le (by positivity)).mp card

theorem bound (e : Layout v) (r : Volume.View plan) {m : ℕ} {a b : Old}
    (same : ∀ i < m, a i = b i) :
    Sheet.gap v ((one e r).word a) ((one e r).word b) * 2^m ≤ 1 := by
  have pos : 0 < (v.base:ℝ) := by exact_mod_cast v.occupied
  rw [Sheet.gap,div_mul_eq_mul_div,div_le_iff₀ pos,one_mul]
  exact_mod_cast later (g := v.base) same

variable {J : ℕ → Type} [∀ n, Fintype (J n)] {y : ∀ n, J n → ℝ}
  {z : ∀ n, Volume (J n) (y n)}

theorem finite_names (e : ∀ n, Layout (z n)) {u : ∀ n, (z n).Plan} (r : ∀ n, Volume.View (u n)) :
    copies (fun n => one (e n) (r n)) := by
  apply (name_iff _).mp
  intro ε pos
  obtain ⟨m,hm⟩ := pow_unbounded_of_one_lt (1/ε) (show (1:ℝ) < 2 by norm_num)
  obtain ⟨id,inj⟩ := Countable.exists_injective_nat (Fin m → Bool)
  refine ⟨fun h => id (fun j => h j.val),fun a b eq => Eventually.of_forall fun n => ?_⟩
  have same : ∀ i < m, a i = b i := fun i h => congrFun (inj eq) ⟨i,h⟩
  apply le_of_mul_le_mul_right _ (by positivity : (0:ℝ) < 2^m)
  exact (bound (e n) (r n) same).trans ((div_lt_iff₀' pos).mp hm).le

def possible (z : ∀ n, Volume (J n) (y n)) :=
  ∃ p : ∀ n, Printer (z n), copies p ∧ branches p

theorem fraction {g j : ℕ} (a : Old) :
    g / 2^(j+1) ≤ (Volume.differs (fun r : Fin g => a (address r))
      (fun r => Ask.change a j (address r))).card := by
  let k := g / 2^(j+1)
  have fit : k * 2^(j+1) ≤ g := Nat.div_mul_le_self _ _
  have room : 2*k ≤ g := by
    calc
      _ ≤ 2*k*2^j := Nat.le_mul_of_pos_right _ (by positivity)
      _ = k * 2^(j+1) := by rw [pow_succ]; ring
      _ ≤ g := fit
  let t := fun i : Fin k => (⟨k+i.val,by omega⟩ : Fin g)
  have inj : Function.Injective t :=
    fun _ _ eq => Fin.ext (Nat.add_left_cancel (congr_arg Fin.val eq))
  have card : (Finset.univ.image t).card = k := by
    rw [Finset.card_image_of_injective _ inj,Finset.card_univ,Fintype.card_fin]
  refine card.symm.trans_le (Finset.card_le_card ?_)
  intro r hr
  obtain ⟨i,_,rfl⟩ := Finset.mem_image.mp hr
  have ok : ((t i).val+1)*2^j ≤ g := calc
    _ ≤ 2*k*2^j := Nat.mul_le_mul_right _ (by simp only [t];omega)
    _ = k*2^(j+1) := by rw [pow_succ]; ring
    _ ≤ g := fit
  have small : j ≤ g := j.lt_two_pow_self.le.trans
    ((Nat.le_mul_of_pos_left _ (Nat.succ_pos _)).trans ok)
  have addr : address (t i) = j := by
    refine Nat.findGreatest_eq_iff.mpr ⟨small,fun _ => ok,?_⟩
    intro n hn _ l
    have q : (t i).val+1 ≤ k := (Nat.le_div_iff_mul_le (by positivity)).mpr
      ((Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide) hn)).trans l)
    simp only [t] at q
    omega
  simp [Volume.differs,addr,Ask.change]

theorem build (e : ∀ n, Layout (z n)) {u : ∀ n, (z n).Plan} (r : ∀ n, Volume.View (u n))
    (h : Tendsto (fun n => level (u n)) atTop (𝓝 0)) :
    branches (fun n => one (e n) (r n)) := by
  intro a j
  refine ⟨a,PiNat.self_mem_cylinder _ _,Ask.change a j,PiNat.update_mem_cylinder _ _ _,?_⟩
  have b : Tendsto (fun n => level (u n) * 2^(j+1)) atTop (𝓝 0) := by
    simpa only [zero_mul] using h.mul_const ((2:ℝ)^(j+1))
  filter_upwards [b.eventually (gt_mem_nhds zero_lt_one)] with n l
  have pos : 0 < ((z n).base:ℝ) := by exact_mod_cast (z n).occupied
  rw [level,div_mul_eq_mul_div,div_lt_iff₀ pos,one_mul] at l
  have exactBound : ((z n).blind (u n)).card + 1 ≤ (z n).base / 2^(j+1) :=
    (Nat.le_div_iff_mul_le (by positivity)).mpr (by exact_mod_cast l.le)
  exact ((one (e n) (r n)).at_table _ _).mpr (exactBound.trans (fraction a))

/-- Exact threshold for the actual physical plan, including arbitrary
receipts satisfying the shared outcome test. -/
theorem sharp (e : ∀ n, Layout (z n)) {u : ∀ n, (z n).Plan} (r : ∀ n, Volume.View (u n)) :
    (∃ p : ∀ n, Printer (z n), (∀ n, (p n).plan = u n) ∧ copies p ∧ branches p) ↔
    Tendsto (fun n => level (u n)) atTop (𝓝 0) := by
  constructor
  · rintro ⟨p,s,k,h⟩
    simpa only [s] using limit p k h
  intro h
  exact ⟨_,fun _ => rfl,finite_names e r,build e r h⟩

def grows (z : ∀ n, Volume (J n) (y n)) :=
  Tendsto (fun n => 1/((z n).base:ℝ)) atTop (𝓝 0)

def standard (e : ∀ n, Layout (z n)) :=
  ∃ u : ∀ n, (z n).Plan, (∀ n i, ((z n).probe i).sorted (u n i)) ∧
    ∀ r : ∀ n, Volume.View (u n), branches (fun n => one (e n) (r n))

theorem install (e : ∀ n, Layout (z n)) (h : Volume.robust z) (w : grows z) :
    standard e := by
  choose u sorted using fun n i => ((z n).probe i).load
  have good : Tendsto (fun n => level (u n)) atTop (𝓝 0) := by
    have g := (Volume.small z h).add w
    simpa only [level,Volume.exact _ _ (sorted _),Nat.cast_add,Nat.cast_one,
      add_div,Volume.load,add_zero] using g
  exact ⟨u,sorted,fun r => build e r good⟩

theorem any (e : ∀ n, Layout (z n)) (s : standard e) : possible z := by
  obtain ⟨u,_,h⟩ := s
  let r := fun n => Volume.direct (u n)
  exact ⟨_,finite_names e r,h r⟩

theorem criterion (e : ∀ n, Layout (z n)) :
    possible z ↔ Volume.robust z ∧ grows z := by
  constructor
  · rintro ⟨p,k,h⟩
    have g := limit p k h
    rw [Volume.threshold]
    constructor
    · refine squeeze_zero (fun n => by unfold Volume.load; positivity) (fun n => ?_) g
      apply div_le_div_of_nonneg_right _ (by positivity)
      exact Nat.cast_le.mpr (le_trans ((z n).necessary _) (Nat.le_succ _))
    refine squeeze_zero (fun _ => by positivity) (fun n => ?_) g
    apply div_le_div_of_nonneg_right _ (by positivity)
    exact_mod_cast Nat.succ_pos _
  rintro ⟨h,w⟩
  exact any e (install e h w)

end
end D0.Independent.Printer
