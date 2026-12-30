import TwoCounters

/-!
Compare two-step returns with the rest of the order frozen.
Only at the very end can a block of three be exchanged.
Test depths may skip arbitrarily many intervening lengths.
-/
noncomputable section
namespace D0.Bias.LocalMoves
open D0.ScenePrice Zone D0.Stationary D0.Far
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter

inductive Jump : Zone → Zone → Type
  | ab : Fin 11 → Jump a b
  | ac : Fin 13 → Jump a c
  | ba : Fin 9 → Jump b a
  | bc : Fin 13 → Jump b c
  | ca : Fin 9 → Jump c a
  | cb : Fin 11 → Jump c b

variable {d : ℕ} {s t : Zone}

def put : {s t : Zone} → Jump s t → Orders d t → Orders (d+1) s
  | _, _, .ab i, u => .inl (i,u)
  | _, _, .ac i, u => .inr (i,u)
  | _, _, .ba i, u => .inl (i,u)
  | _, _, .bc i, u => .inr (i,u)
  | _, _, .ca i, u => .inl (i,u)
  | _, _, .cb i, u => .inr (i,u)

def back : {s t : Zone} → Jump s t → Jump t s
  | _, _, .ab _ => .ba 0
  | _, _, .ac _ => .ca 0
  | _, _, .ba _ => .ab 0
  | _, _, .bc _ => .cb 0
  | _, _, .ca _ => .ac 0
  | _, _, .cb _ => .bc 0

theorem peel (u : Orders (d+1) s) : ∃ t, ∃ j : Jump s t, ∃ v : Orders d t, u = put j v := by
  cases s <;> cases u with
  | inl x => first | exact ⟨_,.ab x.1,x.2,rfl⟩ | exact ⟨_,.ba x.1,x.2,rfl⟩ |
      exact ⟨_,.ca x.1,x.2,rfl⟩
  | inr x => first | exact ⟨_,.ac x.1,x.2,rfl⟩ | exact ⟨_,.bc x.1,x.2,rfl⟩ |
      exact ⟨_,.cb x.1,x.2,rfl⟩

@[simp] theorem dest (j : Jump s t) (u : Orders d t) :
    arriving (d+1) s (put j u) = arriving d t u := by cases j <;> rfl

inductive Move : {d : ℕ} → {s : Zone} → Orders d s → Orders d s → Prop
  | last {d : ℕ} {s : Zone} {u v : Orders d s} (short : d ≤ 3)
      (same : arriving d s u = arriving d s v) : Move u v
  | swap {d : ℕ} {s t w : Zone} (j : Jump s t) (l : Jump s w) (u : Orders d s) :
      Move (put j (put (back j) u)) (put l (put (back l) u))
  | later {d : ℕ} {s t : Zone} (j : Jump s t) {u v : Orders d t} (e : Move u v) :
      Move (put j u) (put j v)

theorem endpoint {u v : Orders d s} (e : Move u v) : arriving d s u = arriving d s v := by
  induction e with
  | last _ h => exact h
  | swap => simp only [dest]
  | later _ _ ih => simpa only [dest] using ih

/-- In a long order, both choices of first edge can be followed by
the same return vertex and a common tail ending at the required zone. -/
theorem connected (f : Orders d s → ℝ) (flat : ∀ u v, Move u v → |f u - f v| ≤ 18)
    (u v : Orders d s) (same : arriving d s u = arriving d s v) :
    |f u - f v| ≤ 18 * (3:ℝ)^d := by
  induction d generalizing s with
  | zero => simpa using flat u v (.last (by decide) same)
  | succ n ih =>
    by_cases h : n+1 ≤ 3
    · exact (flat u v (.last h same)).trans
        (le_mul_of_one_le_right (by norm_num) (one_le_pow₀ (by norm_num)))
    obtain ⟨m,rfl⟩ : ∃ m, n=m+3 := ⟨n-3,by omega⟩
    obtain ⟨t,j,x,rfl⟩ := peel u
    obtain ⟨w,l,y,rfl⟩ := peel v
    simp only [dest] at same
    obtain ⟨p,hp⟩ := available m s (arriving (m+3) t x)
    have left := ih (s:=t) (fun z => f (put j z))
      (fun u v e => flat _ _ (.later j e)) x (put (back j) p) (by rw [dest,hp])
    have right := ih (s:=w) (fun z => f (put l z))
      (fun u v e => flat _ _ (.later l e)) y (put (back l) p) (by rw [dest,hp,same])
    have middle := flat _ _ (.swap j l p)
    have big : (1:ℝ) ≤ 3^(m+3) := one_le_pow₀ (by norm_num)
    rw [pow_succ]
    rw [abs_le] at left right middle ⊢
    constructor <;> linarith

theorem same_edges (p q : Zone) (e : p=q) :
    ∃ f : Orders 1 p ≃ Orders 1 q, ∀ x, arriving 1 p x = arriving 1 q (f x) := by
  subst q
  exact ⟨Equiv.refl _,fun _ => rfl⟩

theorem example_pair (m : ℕ) (s : Zone) :
    ∃ u v : Orders (m+2) s, u ≠ v ∧ Move u v := by
  let x := (number m s).symm ⟨0,D0.ScenePrice.nonempty m s⟩
  cases s with
  | a => exact ⟨_,_,Sum.inl_ne_inr,.swap (.ab 0) (.ac 0) x⟩
  | b => exact ⟨_,_,Sum.inl_ne_inr,.swap (.ba 0) (.bc 0) x⟩
  | c => exact ⟨_,_,Sum.inl_ne_inr,.swap (.ca 0) (.cb 0) x⟩

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}
  {H : HistoryBook μ s} {p r k : ℝ}

def Flat (H : HistoryBook μ s) (d : ℕ) (M C : ℝ) :=
  ∀ u v : Orders d s, arriving d s u = arriving d s v →
    |M * H.value d u - M * H.value d v| ≤ C

theorem shorter {M C : ℝ} (pos : 0 ≤ C) (high : Flat H (d+1) M C) :
    Flat H d M (24*C) := by
  intro u v e
  obtain ⟨f,eq⟩ := same_edges _ _ e
  rw [H.longer,H.longer d v,← Equiv.sum_comp f (fun y => H.value (d+1) (attach d s v y)),
    Finset.mul_sum,Finset.mul_sum,← Finset.sum_sub_distrib]
  apply le_trans (Finset.abs_sum_le_sum_abs _ _)
  apply le_trans (b := ∑ _ : Orders 1 (arriving d s u), C)
  · exact Finset.sum_le_sum fun i _ => high _ _ (by rw [complete,complete,eq])
  · have card (t : Zone) : Fintype.card (Orders 1 t) ≤ 24 := by
      rw [Fintype.card_congr (number 1 t), Fintype.card_fin]
      cases t <;> decide
    rw [Finset.sum_const,Finset.card_univ,nsmul_eq_mul]
    exact mul_le_mul_of_nonneg_right (by exact_mod_cast card _) pos

theorem down {M C : ℝ} (pos : 0 ≤ C) (m : ℕ) (high : Flat H (d+m) M C) :
    Flat H d M (24^m*C) := by
  induction m generalizing d with
  | zero => simpa using high
  | succ m ih =>
    rw [show d+m.succ=d+1+m by omega] at high
    simpa only [pow_succ',mul_assoc] using shorter (by positivity) (ih high)

/-- At each selected depth, one size per local pair suffices.
No fixed pair needs an unbounded sequence of trials. -/
def Layer (x : Run D Ω) (H : HistoryBook μ s) (P : VerificationProtocol) (d : ℕ) :=
  ∀ u v : Orders d s, u ≠ v → Move u v →
    ∃ L : ℕ, d*72^d ≤ L ∧ Exercise x H P u v L

def Sparse (x : Run D Ω) (H : HistoryBook μ s) (P : VerificationProtocol) : Prop :=
  ∃ᶠ n : ℕ in atTop, Layer x H P (n+2)

variable (h : Scale p r k) (V : VerificationContract P) (first : Instrument x H Y)
  (tests : Sparse x H P)

omit [IsProbabilityMeasure μ] in
theorem probes (h : Scale p r k) (first : Instrument x H Y) (tests : Sparse x H P) :
    Probes x μ P r k Y := by
  intro m
  obtain ⟨n,ok,le⟩ := (tests.and_eventually (eventually_ge_atTop m)).exists
  obtain ⟨u,v,ne,e⟩ := example_pair n s
  obtain ⟨L,big,test⟩ := ok u v ne e
  have hi : m < L := lt_of_lt_of_le (by
    exact lt_of_lt_of_le (show m < n+2 by omega)
      (Nat.le_mul_of_pos_right _ (by positivity))) big
  have lo : 0 < L := by omega
  exact ⟨n+2,L,by omega,lo,hi.trans_le (blocks (by omega) lo),H.frame (n+2),
    swap s u v,H.visible _,first.time _,performed h (endpoint e) (by omega) lo test⟩

include h V first

theorem local_bound (hd : 0 < d) (ok : Layer x H P d) :
    Flat H d (d*72^d) (18*3^d) := by
  apply connected (fun u => (d:ℝ)*72^d * H.value d u)
  intro u v e
  by_cases equal : u = v
  · simp [equal]
  obtain ⟨L,big,test⟩ := ok u v equal e
  have lo : 0 < L := lt_of_lt_of_le (by positivity) big
  have yes := offered h first.signal.tests (performed h (endpoint e) hd lo test)
  have b := Stream.margin h hd lo V (H.visible d) _ yes
  have c := contrast h (H.visible d) (endpoint e)
  rw [← mul_sub,abs_mul,abs_of_nonneg (by positivity : (0:ℝ) ≤ d*72^d)]
  apply le_trans (mul_le_mul_of_nonneg_right
    (by exact_mod_cast big : (d:ℝ)*72^d ≤ (L:ℝ)) (abs_nonneg _))
  unfold HistoryBook.value
  rw [← c,abs_mul,abs_of_pos (by norm_num : (0:ℝ)<2)]
  linarith

theorem small {q : ℕ} (le : q ≤ d) (hd : 0 < d) (ok : Layer x H P d)
    (u v : Orders q s) (same : arriving q s u = arriving q s v) :
    (d:ℝ)*|H.value q u - H.value q v| ≤ 18 := by
  have hi := local_bound h V first hd ok
  have low := down (d:=q) (M:=(d:ℝ)*72^d) (C:=18*3^d) (by positivity)
    (d-q) (by rwa [Nat.add_sub_of_le le] : Flat H (q+(d-q)) (d*72^d) (18*3^d)) u v same
  rw [← mul_sub,abs_mul,abs_of_nonneg (by positivity : (0:ℝ) ≤ d*72^d)] at low
  have cp := pow_le_pow_right₀ (by norm_num : (1:ℝ) ≤ 24) (Nat.sub_le d q)
  apply le_of_mul_le_mul_left _ (by positivity : (0:ℝ) < 72^d)
  calc
    _ = ((d:ℝ)*72^d) * |H.value q u - H.value q v| := by ring
    _ ≤ 24^(d-q)*(18*3^d) := low
    _ ≤ 24^d*(18*3^d) := mul_le_mul_of_nonneg_right cp (by positivity)
    _ = 72^d*18 := by rw [show (72:ℝ)=24*3 by norm_num,mul_pow]; ring

include tests

theorem fair : H.Fair := by
  intro n u v e
  by_contra no
  let delta := |H.value (n+2) u - H.value (n+2) v|
  have pos : 0 < delta := abs_pos.mpr (sub_ne_zero.mpr no)
  obtain ⟨j,hj⟩ := exists_nat_gt (18 / delta)
  obtain ⟨m,ok,big⟩ := (tests.and_eventually (eventually_ge_atTop (n+j))).exists
  have hi : 18 < (↑(m+2:ℕ):ℝ) * delta :=
    (div_lt_iff₀ pos).mp (hj.trans (Nat.cast_lt.mpr (by omega)))
  exact hi.not_ge (small h V first (by omega) (by omega) ok u v e)

theorem law (d : ℕ) (u : Orders d s) :
    μ.real ((H.frame d).named s u) =
      weight r d s u * μ.real ((H.frame d).atZone s) :=
  H.from_swaps h (fair h V first tests) d u

def link (h : Scale p r k) (first : Instrument x H Y) (tests : Sparse x H P) (d : ℕ) : Link x (H.frame d) μ P r k Y where
  signal := first.signal
  calibration := probes h first tests
  identify := first.identify d
  issued := first.issued d

variable (second : Instrument y H Z) (other : Probes y μ P r k Z)
include second other

theorem book (d : ℕ) (u : Orders d s) (active : 0 < μ.real ((H.frame d).atZone s)) :
    0 < μ.real ((H.frame d).named s u) ∧
    ∀ᵐ a ∂μ, a ∈ (H.frame d).named s u →
      first.identify d (x.here 0 a) (x.prefixAt 0 d a) = ⟨s,u⟩ ∧
      second.identify d (y.here 0 a) (y.prefixAt 0 d a) = ⟨s,u⟩ ∧
      Report p (H.frame d) μ s u (raw x a 0 d) (raw y a 0 d) :=
  paid h V (link h first tests d) ⟨second.signal,other,second.identify d,second.issued d⟩
    active (law h V first tests d u)

theorem with_offers (qx : Quotes x μ) (qy : Quotes y μ)
    (d : ℕ) (u : Orders d s) (active : 0 < μ.real ((H.frame d).atZone s)) :
    0 < μ.real ((H.frame d).named s u) ∧
    ∀ᵐ a ∂μ, a ∈ (H.frame d).named s u →
      Report p (H.frame d) μ s u (x.charge a 0 d) (y.charge a 0 d) ∧
      ∀ i j, ∀ᶠ n in atTop, ∃ l : ℕ, l ≤ 16 ∧
        x.HasRun a i (n+l) ∧ y.HasRun a j (n+l) :=
  offered_prices h V (link h first tests d) ⟨second.signal,other,second.identify d,second.issued d⟩
    active (law h V first tests d u) qx qy

#print axioms book
#print axioms with_offers
#print axioms endpoint
#print axioms connected
#print axioms example_pair
#print axioms shorter
#print axioms down
#print axioms probes
#print axioms local_bound
#print axioms small
#print axioms fair
#print axioms law
end D0.Bias.LocalMoves
