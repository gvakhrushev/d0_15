import NoPeriod
import FarCost
import Mathlib.Topology.Instances.AddCircle.DenseSubgroup

/-!
Compute the **difference** of measured prices by comparing actual
integers at shifted lengths. There is no integration over an unobserved
phase, and there is no rounding of a time average.
-/
noncomputable section
namespace D0.Far
open Filter
open scoped Topology

theorem at_distance {k lo hi : ℝ} (h : Irrational k) (small : lo < hi) :
    ∃ (a b : ℕ) (m : ℤ), lo < k*b - k*a + m ∧ k*b - k*a + m < hi := by
  have dense : Dense (AddSubgroup.closure {k,(1:ℝ)} : Set ℝ) :=
    dense_addSubgroupClosure_pair_iff.mpr (by simpa using h)
  obtain ⟨w,rep,left,right⟩ := dense.exists_between small
  have decomp : ∃ (a b : ℕ) (m : ℤ), w = k*b - k*a + m := by
    clear left right
    change w ∈ AddSubgroup.closure {k,(1:ℝ)} at rep
    induction rep using AddSubgroup.closure_induction with
    | mem x hx =>
      rcases (show x=k ∨ x=1 from by simpa using hx) with rfl|rfl
      · exact ⟨0,1,0,by simp⟩
      · exact ⟨0,0,1,by simp⟩
    | zero => exact ⟨0,0,0,by simp⟩
    | add x y _ _ p q =>
      obtain ⟨a,b,m,rfl⟩ := p
      obtain ⟨c,d,n,rfl⟩ := q
      exact ⟨a+c,b+d,m+n,by push_cast;ring⟩
    | neg x _ p =>
      obtain ⟨a,b,m,rfl⟩ := p
      exact ⟨b,a,-m,by push_cast;ring⟩
  obtain ⟨a,b,m,rfl⟩ := decomp
  exact ⟨a,b,m,left,right⟩

def Rounded (k w : ℝ) (P : ℕ → ℕ) : Prop :=
  ∀ ε : ℝ, 0 < ε → ∀ᶠ n in atTop,
    k*n+w-ε ≤ (P n:ℝ) ∧ (P n:ℝ) ≤ k*n+w+1+ε

variable {k u v : ℝ} {P Q : ℕ → ℕ}

def diff (P Q : ℕ → ℕ) (n : ℕ) : ℝ := P n - (Q n:ℝ)
def jump (P : ℕ → ℕ) (a n : ℕ) : ℝ := P (n+a) - (P n:ℝ)

theorem ordered (hp : Rounded k u P) (hq : Rounded k v Q)
    {a b : ℕ} {m : ℤ} (h : u-v < k*b-k*a+m) :
    ∀ᶠ n in atTop, (P (n+a):ℝ) - (Q (n+b):ℝ) ≤ (m:ℝ) := by
  let ε : ℝ := (k*b-k*a+m-(u-v))/3
  have ep : 0 < ε := by unfold ε;linarith
  filter_upwards [(tendsto_add_atTop_nat a).eventually (hp ε ep),
    (tendsto_add_atTop_nat b).eventually (hq ε ep)] with n p q
  have step : (P (n+a):ℝ) - (Q (n+b):ℝ) < (m:ℝ)+1 := by
    dsimp [ε] at p q
    push_cast at p q
    linarith
  have bound : (P (n+a):ℤ) - Q (n+b) < m+1 := by exact_mod_cast step
  exact_mod_cast (show (P (n+a):ℤ) - Q (n+b) ≤ m by omega)

theorem shifted (hp : Rounded k u P) (a : ℕ) :
    Tendsto (mean (jump P a)) atTop (𝓝 (k*a)) := by
  obtain ⟨T,cap⟩ := eventually_atTop.1 (hp 1 (by norm_num))
  let z : ℕ → ℝ := fun n => |(P n : ℝ) - k*n|
  let M := max (∑ n ∈ Finset.range T, z n) (|u|+2)
  have both (n : ℕ) : z n ≤ M := by
    rcases lt_or_ge n T with h|h
    · apply le_max_of_le_left
      exact Finset.single_le_sum (f:=z) (fun _ _ => abs_nonneg _) (Finset.mem_range.mpr h)
    · apply le_max_of_le_right
      exact abs_le.mpr ⟨by linarith [(cap n h).1,neg_le_abs u],
        by linarith [(cap n h).2,le_abs_self u]⟩
  have lo (n : ℕ) : k*n-M ≤ (P n:ℝ) := by linarith [(abs_le.mp (both n)).1]
  have hi (n : ℕ) : (P n:ℝ) ≤ k*n+M := by linarith [(abs_le.mp (both n)).2]
  have h := boundary (k:=k) (paid:=0) (d:=a) (Q:=fun n => (P n:ℝ))
    (R:=fun n => P (n+a)) lo hi (Eventually.of_forall fun n => by simp [add_comm])
  simpa only [jump,zero_add] using h

theorem below {f g : ℕ → ℝ} {a b : ℝ}
    (le : ∀ᶠ n in atTop, f n ≤ g n)
    (lim : Tendsto (mean g) atTop (𝓝 a)) (lt : a < b) :
    ∀ᶠ n in atTop, mean f n < b := by
  obtain ⟨t,ok⟩ := eventually_atTop.1 le
  let c := ledger f t - ledger g t
  have almost := lim.add (tendsto_const_div_atTop_nhds_zero_nat c)
  rw [add_zero] at almost
  filter_upwards [eventually_ge_atTop t,almost.eventually (gt_mem_nhds lt)] with n ht h
  have bound : ledger f n ≤ ledger g n + c := by
    clear h
    induction n, ht using Nat.le_induction with
    | base => unfold c;linarith
    | succ n ge ih =>
      unfold ledger at *
      rw [Finset.sum_range_succ,Finset.sum_range_succ]
      linarith [ok (n+1) (by omega)]
  apply lt_of_le_of_lt _ h
  unfold mean
  rw [← add_div]
  exact div_le_div_of_nonneg_right bound (by positivity)

theorem price_limit (irr : Irrational k) (hp : Rounded k u P) (hq : Rounded k v Q)
    {w : ℝ} (target : u-v < w) : ∀ᶠ n in atTop, mean (diff P Q) n < w := by
  obtain ⟨a,b,m,lo,hi⟩ := at_distance irr target
  let f := fun n => jump Q b n - jump P a n + (m:ℝ)
  have cap : ∀ᶠ n in atTop, diff P Q n ≤ f n := by
    filter_upwards [ordered hp hq lo] with n h
    unfold diff f jump
    linarith
  have ev : Tendsto (mean f) atTop (𝓝 (k*b-k*a+m)) := by
    apply (((shifted hq b).sub (shifted hp a)).add (tendsto_const_nhds (x:=(m:ℝ)))).congr'
    filter_upwards [eventually_gt_atTop 0] with n hn
    simp only [mean,ledger,f,Finset.sum_add_distrib,Finset.sum_sub_distrib,
      Finset.sum_const,Finset.card_range,nsmul_eq_mul]
    have nz : (n:ℝ) ≠ 0 := by positivity
    field_simp
  exact below cap ev hi

theorem difference (irr : Irrational k) (hp : Rounded k u P) (hq : Rounded k v Q) :
    Tendsto (mean (diff P Q)) atTop (𝓝 (u-v)) := by
  apply tendsto_order.mpr
  refine ⟨?_,fun _ h => price_limit irr hp hq h⟩
  intro t ht
  filter_upwards [price_limit irr hq hp (w:=-t) (by linarith)] with n h
  have neg : mean (diff Q P) n = -mean (diff P Q) n := by
    simp only [mean,ledger,diff,Finset.sum_sub_distrib]
    ring
  linarith

#print axioms at_distance
#print axioms ordered
#print axioms shifted
#print axioms below
#print axioms price_limit
#print axioms difference
end D0.Far
