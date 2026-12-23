import D0.Synthesis.WalkSceneRecognition
import D0.Foundation.VerificationCore

/-!
# Recovering a comparison graph from two readings

Use the verification kernel's equality of complete future profiles. Count
each unordered triangle six times. With exactly 7722 oriented closed walks,
either an interval for the number of edges or separate bounds for two-step
histories suffice. The latter work with any subset of the immediate returns.

The number of sites and the number of distinct profiles are both unknown.
The finite search is checked by the kernel. At zero fuel it rejects, so no
unprocessed case could supply the conclusion. There is no physical selection
of the readings or of the compared histories in this implication.
-/

namespace D0.Synthesis.VerifiedScene

open D0.Synthesis.WalkSceneRecognition

open Matrix Finset D0.Synthesis.OperatorSceneReconstruction
open scoped Classical

/- For a full comparison, each new row of multiplicity k adds k*n pairs
and k*e triples. The last multiplicity is determined by the triple count. -/
private def accepts (n e t : ℕ) : Bool := decide
  (t = 1287 → (330 ≤ e ∧ e ≤ 362 ∨ 10858 ≤ n*e ∧ (n-2)*e ≤ 12704) →
    n = 33 ∧ e = 359)

private def testSizes : ℕ → ℕ → ℕ → ℕ → ℕ → Bool
  | 0, _, _, _, _ => false
  | fuel+1, a, n, e, t =>
    let k := (1287-t)/e
    accepts n e t && accepts (n+k) (e+n*k) (t+e*k) &&
      if (n = 0 ∧ 1287 < a^3) ∨ 1287 < t+a*(2*e+n*a) then true
      else testSizes fuel (a+1) n e t && testSizes fuel a (n+a) (e+n*a) (t+e*a)

private lemma small_search : testSizes 37 1 0 0 0 = true := by decide +kernel

private def totals : ℕ → ℕ → ℕ → List ℕ → ℕ × ℕ × ℕ
  | n,e,t,[] => (n,e,t)
  | n,e,t,x::xs => totals (n+x) (e+n*x) (t+e*x) xs

private lemma more (xs : List ℕ) (n e t : ℕ) : t ≤ (totals n e t xs).2.2 := by
  induction xs generalizing n e t with
  | nil => exact le_rfl
  | cons x xs ih => exact le_trans (Nat.le_add_right ..) (ih (n+x) (e+n*x) (t+e*x))

private lemma prune {a n e t x y : ℕ} {zs : List ℕ} (ax : a ≤ x) (ay : a ≤ y)
    (az : ∀ z ∈ zs, a ≤ z) (empty : n = 0 → e = 0) (none : e = 0 → t = 0)
    (goal : (totals n e t (x::y::zs)).2.2 = 1287) :
    ¬ ((n = 0 ∧ 1287 < a^3) ∨ 1287 < t+a*(2*e+n*a)) := by
  simp only [totals] at goal
  rintro (⟨rfl,large⟩ | large)
  · cases zs with
    | nil => simp [totals, empty rfl, none (empty rfl)] at goal
    | cons z ws =>
      rw [totals] at goal
      have last := le_trans (more ws _ _ _) goal.le
      have lower : a^3 ≤ (e+0*x+(0+x)*y)*z := by
        rw [pow_succ, sq]
        exact Nat.mul_le_mul ((Nat.mul_le_mul (by omega) ay).trans (Nat.le_add_left ..))
          (az z (by simp))
      omega
  · have part := le_trans (more zs _ _ _) goal.le
    have p₁ := Nat.mul_le_mul_left e ax
    have p₂ := Nat.mul_le_mul (Nat.add_le_add_left (Nat.mul_le_mul_left n ax) e) ay
    nlinarith

/-- The finite computation covers every sorted list. A discarded branch
cannot reach 1287 triples even with the two smallest remaining classes. -/
private lemma covered (fuel a n e t : ℕ) (xs : List ℕ)
    (ok : testSizes fuel a n e t = true)
    (pos : 1 ≤ a) (sorted : xs.Pairwise (· ≤ ·)) (low : ∀ x ∈ xs, a ≤ x)
    (empty : n = 0 → e = 0) (none : e = 0 → t = 0) :
    let r := totals n e t xs
    accepts r.1 r.2.1 r.2.2 = true := by
  induction fuel generalizing a n e t xs with
  | zero => simp [testSizes] at ok
  | succ fuel ih =>
    simp only [testSizes, Bool.and_eq_true] at ok
    by_cases goal : (totals n e t xs).2.2 = 1287
    · match xs with
      | [] => exact ok.1.1
      | [x] =>
        have h : t + e*x = 1287 := goal
        have pe : 0 < e := by by_contra! he; simp [show e=0 by omega,none (by omega)] at h
        have eq : (1287-t)/e = x := by
          rw [← h, Nat.add_sub_cancel_left, Nat.mul_div_cancel_left _ pe]
        have p := ok.1.2
        rw [eq] at p
        exact p
      | x::y::zs =>
        have ax := low x (by simp)
        have ay := low y (by simp)
        have good := prune ax ay (fun z hz => low z (by simp [hz])) empty none goal
        rw [if_neg good, Bool.and_eq_true] at ok
        by_cases eq : a = x
        · subst x
          obtain ⟨head,tail⟩ := List.pairwise_cons.mp sorted
          refine ih a (n+a) (e+n*a) (t+e*a) (y::zs) ok.2.2 pos tail head (by omega) ?_
          intro zero
          rw [none (by omega), show e = 0 by omega]
          simp
        · have first := (List.pairwise_cons.mp sorted).1
          refine ih (a+1) n e t (x::y::zs) ok.2.1 (by omega) sorted ?_ empty none
          intro u hu
          rcases List.mem_cons.mp hu with rfl|h
          · omega
          · have := first u h; omega
    · simp [accepts,goal]

/-- Prefix invariants give the first three power sums of the class sizes. -/
private lemma statistics (xs : List ℕ) (n e t : ℕ) :
    let (N,E,T) := totals n e t xs
    (N : ℤ) = n + (xs.map (fun x : ℕ => (x:ℤ))).sum ∧
    (N:ℤ)^2 - 2*E = (n:ℤ)^2 - 2*e + (xs.map (fun x : ℕ => (x:ℤ)^2)).sum ∧
    (N:ℤ)^3 - 3*(N:ℤ)*E + 3*T =
      (n:ℤ)^3 - 3*(n:ℤ)*e + 3*t + (xs.map (fun x : ℕ => (x:ℤ)^3)).sum := by
  induction xs generalizing n e t with
  | nil => simp [totals]
  | cons x xs ih =>
    specialize ih (n+x) (e+n*x) (t+e*x)
    simp only [totals, List.map_cons, List.sum_cons]
    rcases aux : totals (n+x) (e+n*x) (t+e*x) xs with ⟨N,E,T⟩
    rw [aux] at ih
    dsimp only at ih ⊢
    push_cast at ih
    exact ⟨ih.1.trans (by ring), ih.2.1.trans (by ring), ih.2.2.trans (by ring)⟩

private lemma classify_sizes (ys : List ℕ) (hp : ∀ y ∈ ys, 1 ≤ y) :
    ∃ n e t : ℕ, accepts n e t = true ∧
    (n : ℤ) = (ys.map (fun x : ℕ => (x:ℤ))).sum ∧
    (n:ℤ)^2 - 2*e = (ys.map (fun x : ℕ => (x:ℤ)^2)).sum ∧
    (n:ℤ)^3 - 3*(n:ℤ)*e + 3*t = (ys.map (fun x : ℕ => (x:ℤ)^3)).sum := by
  let f := fun x y : ℕ => decide (x ≤ y)
  let xs := ys.mergeSort f
  have perm : xs.Perm ys := List.mergeSort_perm ys f
  have sorted : xs.Pairwise (· ≤ ·) := by
    have h := List.pairwise_mergeSort (le := f)
      (by simp [f]; omega) (by simp [f]; omega) ys
    simpa [f, xs] using h
  have h := covered 37 1 0 0 0 xs small_search le_rfl sorted
    (fun x hx => hp _ (perm.mem_iff.mp hx)) (by simp) (by simp)
  have m := statistics xs 0 0 0
  obtain ⟨n,e,t,k⟩ : ∃ n e t, totals 0 0 0 xs = (n,e,t) :=
    ⟨_,_,_, rfl⟩
  rw [k] at h m
  refine ⟨n,e,t,h,?_⟩
  simpa only [Nat.cast_zero, zero_pow (by decide : 2 ≠ 0), zero_pow (by decide : 3 ≠ 0),
    mul_zero, zero_mul, zero_add, sub_zero, (perm.map (fun x : ℕ => (x:ℤ))).sum_eq,
    (perm.map (fun x : ℕ => (x:ℤ)^2)).sum_eq, (perm.map (fun x : ℕ => (x:ℤ)^3)).sum_eq] using m

variable {V : Type*} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj]

/-- An edge means a disagreement for at least one allowed test. The whole
profile is the class label. Its individual entries need not be readable
together in a single execution. -/
theorem profile_readings {R : Type*} (f : V → R)
    (pair : ∀ x y, G.Adj x y ↔ f x ≠ f y)
    (c : loopCount G = 7722)
    (count : 660 ≤ stepCount G ∧ stepCount G ≤ 724 ∨
      14719 ≤ walkCount G ∧ walkCount G - stepCount G ≤ 16565) :
    Fintype.card V = 33 ∧ stepCount G = 718 ∧ walkCount G = 15708 := by
  let s := univ.image f
  let j := fun a => #{x | f x = a}
  have pos : ∀ r ∈ s.toList.map j, 1 ≤ r := by
    intro r hr
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hr
    obtain ⟨x,hx,rfl⟩ := mem_image.mp (mem_toList.mp ha)
    exact card_pos.mpr ⟨x, mem_filter.mpr ⟨hx,rfl⟩⟩
  have degree (x : V) : (j (f x) : ℤ) = Fintype.card V - (G.degree x : ℤ) := by
    have eq : ({y | ¬f y = f x} : Finset V) = G.neighborFinset x := by
      ext y
      simp only [mem_filter, mem_univ, true_and, G.mem_neighborFinset, pair, ne_eq, eq_comm]
    have h := card_filter_add_card_filter_not (s := univ) fun y => f y = f x
    rw [eq, card_univ] at h
    unfold j
    unfold SimpleGraph.degree
    omega
  have group (b : ℤ → ℤ) :
      ((s.toList.map j).map (fun k : ℕ => (k : ℤ) * b k)).sum =
        ∑ x, b (Fintype.card V - (G.degree x : ℤ)) := by
    rw [List.map_map, Finset.sum_map_toList, ← sum_fiberwise_of_maps_to
      (g := f) (t := s) (fun _ h => mem_image_of_mem f h)]
    refine sum_congr rfl fun a _ => ?_
    have byrow (x : V) (hx : x ∈ univ.filter (fun x => f x = a)) :
        b (Fintype.card V - (G.degree x : ℤ)) = b (j a) := by
      rw [← degree, (mem_filter.mp hx).2]
    rw [sum_congr rfl byrow, sum_const, nsmul_eq_mul]
    rfl
  obtain ⟨n,e,t,ok,m₁,m₂,m₃⟩ := classify_sizes _ pos
  have h₁ := group fun _ => 1
  simp only [mul_one, sum_const, card_univ, nsmul_eq_mul] at h₁
  have hn : n = Fintype.card V := by omega
  have h₂ := group id
  have h₃ := group fun r => r^2
  simp only [id_eq, ← sq, ← pow_succ', sum_sub_distrib, sum_const, card_univ,
    nsmul_eq_mul] at h₂ h₃
  have e₂ : 2*(e : ℤ) = stepCount G := by
    unfold stepCount
    rw [hn] at m₂
    linarith
  have hsq : ∑ x, (Fintype.card V - (G.degree x : ℤ))^2 =
      (Fintype.card V : ℤ)^3 - 2*(Fintype.card V : ℤ)*stepCount G + walkCount G := by
    simp only [sub_sq, sum_add_distrib, sum_sub_distrib, sum_const, nsmul_eq_mul,
      card_univ, ← mul_sum, stepCount, walkCount]
    ring
  have balance := profile_balance G f pair
  rw [c] at balance
  have triple : t = 1287 := by
    rw [hn] at m₃
    rw [hsq] at h₃
    have := congrArg (fun x : ℤ => (Fintype.card V : ℤ)*x) e₂
    dsimp only at this
    apply Int.ofNat_inj.mp
    norm_num
    linarith
  simp only [accepts, decide_eq_true_eq] at ok
  have valid : 330 ≤ e ∧ e ≤ 362 ∨ 10858 ≤ n*e ∧ (n-2)*e ≤ 12704 := by
    rcases count with pair | walks
    · left; omega
    right
    have m : 2*((n:ℤ)*e) = 2*walkCount G - 7722 := by
      rw [hn]
      linarith [congrArg (fun x : ℤ => (Fintype.card V : ℤ)*x) e₂]
    constructor
    · exact_mod_cast (show (10858:ℤ) ≤ n*e by omega)
    · by_cases h : n < 2
      · simp [show n-2 = 0 by omega]
      · zify
        rw [Nat.cast_sub (by omega : 2 ≤ n)]
        push_cast
        linarith
  obtain ⟨p,q⟩ := ok triple valid
  rw [← hn, p] at balance
  rw [q] at e₂
  norm_num at balance e₂
  omega

open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore

/-- Apply the comparison theorem to the very same states and readings.
Distinct sites may represent the same future profile. A comparison counts as
an edge exactly when the supplied verified protocol reports a difference. -/
theorem verified_scene {F : FutureExecution} (E : TheoryVerification F.futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) (history : V → F.State)
    (binding : ∀ x y, G.Adj x y ↔ E.protocol.compare l c
      (representedRecord E (history x)) (representedRecord E (history y)) = true)
    (loops : loopCount G = 7722)
    (count : 660 ≤ stepCount G ∧ stepCount G ≤ 724 ∨
      14719 ≤ walkCount G ∧ walkCount G - stepCount G ≤ 16565) :
    Fintype.card V = 33 ∧ stepCount G = 718 ∧ walkCount G = 15708 ∧
    ∃ z : V → Fin 3, Function.Surjective z ∧
      (∀ x y, G.Adj x y ↔ z x ≠ z y) ∧
      ({fibreSize z 0, fibreSize z 1, fibreSize z 2} : Multiset ℕ) = {9, 11, 13} ∧
      (∀ x y, z x = z y ↔ F.profile (history x) = F.profile (history y)) := by
  have pair (x y : V) : G.Adj x y ↔ F.profile (history x) ≠ F.profile (history y) :=
    (binding x y).trans (representedComparison_iff E l c _ _)
  obtain ⟨n,d,w⟩ := profile_readings G (fun x => F.profile (history x)) pair loops count
  obtain ⟨_,_,_,_,_,z,onto,hz,sizes,_⟩ :=
    walks_recover_scene G n.le loops.le (.inl (by omega))
  refine ⟨n,d,w,z,onto,hz,sizes,fun x y => ?_⟩
  exact not_iff_not.mp ((hz x y).symm.trans (pair x y))

end D0.Synthesis.VerifiedScene
