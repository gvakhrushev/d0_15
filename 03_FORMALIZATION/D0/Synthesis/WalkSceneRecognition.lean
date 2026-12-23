import D0.Synthesis.DenseOperatorSceneRigidity

/-!
# Recognizing the scene from short histories (Books 02 §02.34a and 06 §06.0)

`walks_recover_scene` replaces a rank hypothesis and the second spectral
moment by one-sided counts. On a simple graph the 17 missing walks may be
chosen adversarially. The endpoint test, the sites, and the allowed turn
convention all have to refer to the same graph.

* `total_gaps` counts triples with just one edge, oriented both ways.
* `step_bound` uses a local cut to exclude the next possible edge count.
* `many_triples` bounds the size of a connected component of the complement
  that contains an original edge. It forces two successive complete cuts.
* `force_rows` turns these cuts into the two readings of the existing
  `dense_operator_recovers_scene` theorem. No extra vertex labels are given.

An exact possible-disagreement comparison has zero gaps. `profile_balance`
is the input used in `VerifiedScene` to remove the cardinality bound as well.
-/

namespace D0.Synthesis.WalkSceneRecognition

open D0.Synthesis.DenseOperatorSceneRigidity

open Matrix Finset D0.Synthesis.OperatorSceneReconstruction
open scoped Classical
variable {V : Type*} [Fintype V] (G : SimpleGraph V) [DecidableRel G.Adj]

/-- Two successive steps with immediate returns included. -/
def walkCount : ℤ := ∑ x, (G.degree x : ℤ) ^ 2

private def bit (x y : V) : ℤ := if G.Adj x y then 1 else 0

/-- Ordered closed walks of length three. Each unoriented triangle contributes six. -/
def loopCount : ℤ := ∑ x, ∑ y, ∑ z, bit G x y * bit G y z * bit G z x

omit [Fintype V] in
private lemma flip (x y : V) : bit G x y = bit G y x := by
  simp only [bit, G.adj_comm x y]

private lemma row (x : V) : ∑ y, bit G x y = (G.degree x : ℤ) := by
  simpa [Matrix.mulVec, dotProduct, SimpleGraph.adjMatrix_apply, bit] using
    (SimpleGraph.adjMatrix_mulVec_const_apply (G := G) (v := x) (a := (1:ℤ)))

private lemma col (y : V) : ∑ x, bit G x y = (G.degree y : ℤ) := by
  simp_rw [fun x => flip G x y]
  exact row G y

/-- Oriented edges. Each gives one immediate return. -/
def stepCount : ℤ := ∑ x, (G.degree x : ℤ)

/-- A gap at x has first edge xy and both xz and yz missing. -/
private def gaps (x : V) : ℤ :=
  ∑ y, ∑ z, bit G x y * (1 - bit G x z) * (1 - bit G y z)

private lemma gaps_nonneg (x : V) : 0 ≤ gaps G x := by
  unfold gaps
  refine sum_nonneg fun y _ => sum_nonneg fun z _ => ?_
  unfold bit
  split_ifs <;> decide

private lemma total_gaps :
    ∑ x, gaps G x = Fintype.card V * stepCount G - 2 * walkCount G + loopCount G := by
  have expand (x y z : V) :
      bit G x y * (1-bit G x z) * (1-bit G y z) =
      bit G x y - bit G x y * bit G x z - bit G x y * bit G y z +
        bit G x y * bit G y z * bit G z x := by
    rw [flip G z x]
    ring
  have right : (∑ x, ∑ y, ∑ z, bit G x y * bit G y z) = walkCount G := by
    rw [sum_comm]
    simp only [← mul_sum, row, ← sum_mul, col, walkCount, sq]
  have left : (∑ x, ∑ y, ∑ z, bit G x y * bit G x z) = walkCount G := by
    simp only [← mul_sum, row, ← sum_mul, walkCount, sq]
  simp only [gaps, expand, sum_add_distrib, sum_sub_distrib, right, left]
  simp only [sum_const, card_univ, nsmul_eq_mul, ← mul_sum, row, stepCount, loopCount]
  ring

theorem loopCount_eq_trace :
    loopCount G = Matrix.trace (G.adjMatrix ℤ * G.adjMatrix ℤ * G.adjMatrix ℤ) := by
  simp only [loopCount, Matrix.trace, Matrix.diag, Matrix.mul_apply, SimpleGraph.adjMatrix_apply,
    Finset.sum_mul, bit]
  exact sum_congr rfl fun x _ => sum_comm

/-- Complete comparisons have no triples with exactly one edge. -/
theorem profile_balance {R : Type*} (f : V → R) (pair : ∀ x y, G.Adj x y ↔ f x ≠ f y) :
    Fintype.card V * stepCount G + loopCount G = 2 * walkCount G := by
  have clean (x : V) : gaps G x = 0 := by
    refine sum_eq_zero fun y _ => sum_eq_zero fun z _ => ?_
    simp only [bit, pair]
    split_ifs <;> first | norm_num; done | grind
  have balance := total_gaps G
  simp only [clean, sum_const_zero] at balance
  linarith

private lemma step_twice : stepCount G = 2 * (G.edgeFinset.card : ℤ) := by
  unfold stepCount
  exact_mod_cast G.sum_degrees_eq_twice_card_edges

/-! ## Upper bound for the number of edges -/

private def arcs (s t : Finset V) : ℤ := ∑ x ∈ s, ∑ y ∈ t, bit G x y

private def holes (s t : Finset V) : ℤ := ∑ x ∈ s, ∑ y ∈ t, (1 - bit G x y)

private def loops (s t u : Finset V) : ℤ :=
  ∑ x ∈ s, ∑ y ∈ t, ∑ z ∈ u, bit G x y * bit G y z * bit G z x

omit [Fintype V] in
private lemma holes_swap (s t : Finset V) : holes G s t = holes G t s := by
  unfold holes
  rw [sum_comm]
  exact sum_congr rfl fun y _ => sum_congr rfl fun x _ => by rw [flip G x y]

private lemma gaps_eq_holes (v : V) :
    gaps G v = holes G (G.neighborFinset v) (G.neighborFinset v)ᶜ := by
  have aux (x y : V) :
      bit G v x * (1 - bit G v y) * (1 - bit G x y) =
      if x ∈ G.neighborFinset v then
        (if y ∈ (G.neighborFinset v)ᶜ then 1 - bit G x y else 0) else 0 := by
    by_cases a : G.Adj v x <;> by_cases b : G.Adj v y <;> simp [bit, a, b]
  simp only [gaps, aux, ← ite_sum_zero, sum_ite_mem, univ_inter, holes]

private lemma split_steps (s : Finset V) :
    stepCount G = arcs G s s + arcs G sᶜ sᶜ + 2 * (#s * (#sᶜ : ℤ) - holes G s sᶜ) := by
  have h (t u : Finset V) : arcs G t u = #t * (#u : ℤ) - holes G t u := by
    simp only [arcs, holes, sum_sub_distrib, sum_const, nsmul_eq_mul, mul_one]
    ring
  have htotal : stepCount G = arcs G s s + arcs G s sᶜ + (arcs G sᶜ s + arcs G sᶜ sᶜ) := by
    simp only [stepCount, arcs, ← sum_add_distrib, sum_add_sum_compl, row]
  rw [htotal, h s sᶜ, h sᶜ s, holes_swap G sᶜ s]
  ring

omit [Fintype V] in
private lemma rotate (s t u : Finset V) : loops G s t u = loops G t u s := by
  unfold loops
  rw [sum_comm]
  refine sum_congr rfl fun y _ => ?_
  rw [sum_comm]
  exact sum_congr rfl fun z _ => sum_congr rfl fun x _ => by ring

private lemma split_loops (s : Finset V) :
    3 * (loops G s s sᶜ + loops G sᶜ sᶜ s) ≤ loopCount G := by
  have eq : loopCount G = loops G s s s + loops G s s sᶜ + (loops G s sᶜ s + loops G s sᶜ sᶜ) +
      (loops G sᶜ s s + loops G sᶜ s sᶜ + (loops G sᶜ sᶜ s + loops G sᶜ sᶜ sᶜ)) := by
    simp only [loopCount, loops, ← sum_add_distrib, sum_add_sum_compl]
  have pos (t : Finset V) : 0 ≤ loops G t t t := by
    refine sum_nonneg fun x _ => sum_nonneg fun y _ => sum_nonneg fun z _ => ?_
    unfold bit
    split_ifs <;> decide
  linarith [pos s, pos sᶜ, rotate G s s sᶜ, rotate G s sᶜ s,
    rotate G sᶜ sᶜ s, rotate G sᶜ s sᶜ]

omit [Fintype V] in
/-- A missing crossing can spoil at most k internal edges at its endpoint.
The factor two counts the two orders of each such edge. -/
private lemma close_internal (s t : Finset V) (k : ℤ)
    (h : ∀ x ∈ s, ∑ y ∈ s, bit G x y ≤ k) :
    #t * arcs G s s - 2 * k * holes G s t ≤ loops G s s t := by
  let loss := fun x y z => bit G x y * (1 - bit G x z)
  have aux (x y z : V) : bit G x y - loss x y z - loss y x z ≤
      bit G x y * bit G y z * bit G z x := by
    unfold loss
    rw [flip G y x, flip G z x]
    unfold bit
    split_ifs <;> decide
  have total : (∑ x ∈ s, ∑ y ∈ s, ∑ z ∈ t, loss x y z) ≤ k * holes G s t := by
    unfold holes
    rw [mul_sum]
    refine sum_le_sum fun x hx => ?_
    rw [sum_comm, mul_sum]
    refine sum_le_sum fun z _ => ?_
    simp only [loss, ← sum_mul]
    apply mul_le_mul_of_nonneg_right (h x hx)
    unfold bit
    split <;> decide
  have other : (∑ x ∈ s, ∑ y ∈ s, ∑ z ∈ t, loss y x z) ≤ k * holes G s t := by
    rw [sum_comm]
    exact total
  have bound := sum_le_sum (s := s) fun x _ => sum_le_sum (s := s) fun y _ =>
    sum_le_sum (s := t) fun z _ => aux x y z
  simp only [sum_sub_distrib, sum_const, nsmul_eq_mul, ← mul_sum] at bound
  unfold arcs loops
  linarith

omit [Fintype V] in
private lemma degree_in (s : Finset V) (x : V) (hx : x ∈ s) :
    ∑ y ∈ s, bit G x y ≤ (#s : ℤ) - 1 := by
  have h := sum_le_card_nsmul (s.erase x) (bit G x) 1 fun y _ => by
    unfold bit
    split <;> decide
  rw [sum_erase_eq_sub hx, card_erase_of_mem hx, nsmul_eq_mul,
    Nat.cast_sub (card_pos.mpr ⟨x, hx⟩)] at h
  simpa [show bit G x x = 0 by simp [bit]] using h

omit [Fintype V] in
private lemma arcs_nonneg (s : Finset V) (x : V) : 0 ≤ ∑ y ∈ s, bit G x y :=
  sum_nonneg fun _ _ => by unfold bit; split <;> decide

/-- With at least 360 edges a nearly full cut forces more than 1287 triangles. -/
private lemma cut_forces_loops (hn : Fintype.card V = 33)
    (he : 720 ≤ stepCount G) (v : V)
    (hc : G.degree v = 21 ∧ gaps G v = 0 ∨ G.degree v = 22 ∧ gaps G v ≤ 1) :
    7722 < loopCount G := by
  let s := G.neighborFinset v
  have h := split_steps G s
  have h₁ := close_internal G s sᶜ (#s - 1) (degree_in G s)
  have h₂ := close_internal G sᶜ s (arcs G sᶜ sᶜ) fun x hx =>
    single_le_sum (fun y _ => arcs_nonneg G sᶜ y) hx
  have h₃ : 0 ≤ arcs G sᶜ sᶜ := sum_nonneg fun y _ => arcs_nonneg G sᶜ y
  have h₄ := split_loops G s
  rw [holes_swap G sᶜ s] at h₂
  have hg : holes G s sᶜ = gaps G v := (gaps_eq_holes G v).symm
  have hs : #s = G.degree v := G.card_neighborFinset_eq_degree v
  have hp := gaps_nonneg G v
  rcases hc with ⟨d, a⟩ | ⟨d, a⟩
  · norm_num [card_compl, hn, hs, d, hg, a] at h h₁ h₂
    linarith
  · norm_num [card_compl, hn, hs, d, hg] at h h₁ h₂
    nlinarith [mul_nonneg h₃ (sub_nonneg.mpr a)]

private def costAt (x : V) : ℤ :=
  2 * (G.degree x - 22 : ℤ)^2 + (G.degree x - 22 : ℤ) + gaps G x

private lemma cost_sum :
    ∑ x, costAt G x = (Fintype.card V - 87 : ℤ) * stepCount G +
      946 * Fintype.card V + loopCount G := by
  have eq (x : V) : costAt G x =
      2 * (G.degree x : ℤ)^2 - 87 * G.degree x + 946 + gaps G x := by
    unfold costAt; ring
  simp only [eq, sum_add_distrib, sum_sub_distrib, ← mul_sum, sum_const, nsmul_eq_mul,
    card_univ, total_gaps, stepCount, walkCount]
  ring

/-- Count missing crossings locally to rule out the next even value. -/
private lemma step_bound (hn : Fintype.card V ≤ 33) (hc : loopCount G ≤ 7722) :
    stepCount G ≤ 718 := by
  have even := step_twice G
  by_contra! h
  have hd : 720 ≤ stepCount G := by omega
  have low : 0 ≤ ∑ x, costAt G x := by
    refine sum_nonneg fun x _ => ?_
    have h := gaps_nonneg G x
    unfold costAt
    rcases le_or_gt 22 (G.degree x) with hx | hx
    · nlinarith [sq_nonneg (G.degree x - 22 : ℤ)]
    · nlinarith [show (G.degree x : ℤ) ≤ 21 by omega]
  have eq := cost_sum G
  have high : (∑ x, costAt G x) ≤ (Fintype.card V : ℤ) * 1666 - 54918 := by
    have neg : (Fintype.card V : ℤ) - 87 ≤ 0 := by omega
    linarith [mul_le_mul_of_nonpos_left hd neg]
  have size : Fintype.card V = 33 := by omega
  have ex : ∃ v, costAt G v < 2 := by
    by_contra! bad
    have b := sum_le_sum (s := univ) fun x _ => bad x
    simp only [sum_const, card_univ, nsmul_eq_mul] at b
    omega
  obtain ⟨v, hv⟩ := ex
  have non := gaps_nonneg G v
  unfold costAt at hv
  apply (not_lt.mpr hc)
  apply cut_forces_loops G size hd v
  have a : 21 ≤ G.degree v := by
    by_contra! w
    nlinarith [show (G.degree v : ℤ) ≤ 20 by omega]
  have b : G.degree v ≤ 22 := by
    by_contra! w
    nlinarith [show (23:ℤ) ≤ G.degree v by omega]
  interval_cases g : G.degree v <;> norm_num [g] at hv ⊢ <;> omega

/-! ## Two complete cuts from the single-edge triples -/

/-- A division of a set into two nonempty sets with every crossing present. -/
private def splitInto (s a b : Finset V) : Prop :=
  a.Nonempty ∧ b.Nonempty ∧ Disjoint a b ∧ a ∪ b = s ∧
  ∀ x ∈ a, ∀ y ∈ b, G.Adj x y

private def hasEdge (s : Finset V) : Prop := ∃ x ∈ s, ∃ y ∈ s, G.Adj x y

/-- Every Boolean test that agrees across missing edges is constant on s. -/
private def linked (s : Finset V) : Prop := ∀ f : V → Prop,
  (∀ x ∈ s, ∀ y ∈ s, ¬ G.Adj x y → (f x ↔ f y)) →
  ∀ x ∈ s, ∀ y ∈ s, f x ↔ f y

private def triples (s t : Finset V) : Finset (V × V × V) :=
  (s ×ˢ t ×ˢ t).filter fun p => G.Adj p.1 p.2.1 ∧ ¬ G.Adj p.1 p.2.2 ∧ ¬ G.Adj p.2.1 p.2.2

private lemma triples_le (s : Finset V) :
    (#(triples G s s) : ℤ) ≤ ∑ x ∈ s, gaps G x := by
  have h : triples G s s ⊆ triples G s univ := by
    intro p hp
    simp [triples] at hp ⊢
    tauto
  have eq : (#(triples G s univ) : ℤ) = ∑ x ∈ s, gaps G x := by
    unfold triples
    rw [← sum_boole]
    simp only [sum_product, gaps]
    refine sum_congr rfl fun x _ => sum_congr rfl fun y _ => sum_congr rfl fun z _ => ?_
    unfold bit
    split_ifs <;> first | norm_num; done | tauto
  rw [← eq]
  exact_mod_cast card_le_card h

omit [Fintype V] in
private lemma two_more (s : Finset V) (x y z v : V)
    (edge : G.Adj x y) (a : ¬ G.Adj x z) (b : ¬ G.Adj y z)
    (hx : x ∈ insert v s) (hy : y ∈ insert v s) (hz : z ∈ insert v s)
    (new : x = v ∨ z = v) (hv : v ∉ s) :
    #(triples G s s) + 2 ≤ #(triples G (insert v s) (insert v s)) := by
  let t := triples G s s
  have no (i j : V) (h : i = x ∨ j = x) : (i,j,z) ∉ t := by
    simp [t,triples]
    grind
  have hne : y ≠ x := edge.ne.symm
  have sub : insert (y,x,z) (insert (x,y,z) t) ⊆ triples G (insert v s) (insert v s) := by
    intro p hp
    rcases mem_insert.mp hp with rfl | hp
    · simp [triples, hx, hy, hz, edge.symm, a, b]
    rcases mem_insert.mp hp with rfl | hp
    · simp [triples, hx, hy, hz, edge, a, b]
    · simp [t,triples] at hp ⊢
      tauto
  have count := card_le_card sub
  have ext : (y,x,z) ∉ insert (x,y,z) t := by
    simp only [mem_insert, Prod.mk.injEq]
    exact not_or.mpr ⟨fun e => hne e.1, no y x (Or.inr rfl)⟩
  rw [card_insert_of_notMem ext, card_insert_of_notMem (no x y (Or.inl rfl))] at count
  exact count

omit [Fintype V] [DecidableRel G.Adj] in
private lemma unlinked (s : Finset V) (h : ¬ linked G s) :
    ∃ a b, splitInto G s a b := by
  classical
  unfold linked at h
  push Not at h
  obtain ⟨f, agree, x, hx, y, hy, diff⟩ := h
  let a := s.filter f
  let b := s.filter (fun z => ¬ f z)
  have both : a.Nonempty ∧ b.Nonempty := by
    by_cases c : f x
    · exact ⟨⟨x, mem_filter.mpr ⟨hx,c⟩⟩, ⟨y, mem_filter.mpr ⟨hy, by tauto⟩⟩⟩
    · exact ⟨⟨y, mem_filter.mpr ⟨hy,by tauto⟩⟩, ⟨x, mem_filter.mpr ⟨hx,c⟩⟩⟩
  refine ⟨a, b, both.1, both.2, ?_, ?_, ?_⟩
  · simp [a,b,Finset.disjoint_left]
    tauto
  · ext z
    simp only [a,b,mem_union,mem_filter]
    tauto
  · intro u hu v hv
    by_contra h
    exact (mem_filter.mp hv).2 ((agree u (mem_filter.mp hu).1 v (mem_filter.mp hv).1 h).mp
      (mem_filter.mp hu).2)

omit [Fintype V] [DecidableRel G.Adj] in
private lemma add_link (s : Finset V) (x y : V) (hy : y ∈ s) (hn : ¬ G.Adj x y)
    (h : linked G s) : linked G (insert x s) := by
  intro f agree
  have same := h f (fun a ha b hb => agree a (mem_insert_of_mem ha) b (mem_insert_of_mem hb))
  have eq (z : V) (hz : z ∈ insert x s) : f z ↔ f y := by
    rcases mem_insert.mp hz with rfl | h'
    · exact agree _ hz y (mem_insert_of_mem hy) hn
    · exact same _ h' _ hy
  exact fun a ha b hb => (eq a ha).trans (eq b hb).symm

omit [Fintype V] [DecidableRel G.Adj] in
private lemma change_test {s : Finset V} (h : linked G s) (f : V → Prop)
    {a b : V} (ha : a ∈ s) (hb : b ∈ s) (yes : f a) (no : ¬f b) :
    ∃ x ∈ s, ∃ y ∈ s, ¬G.Adj x y ∧ f x ∧ ¬f y := by
  by_contra! none
  apply no
  refine (h f ?_ a ha b hb).mp yes
  intro u hu v hv miss
  exact ⟨none u hu v hv miss, none v hv u hu (mt (G.adj_comm v u).mp miss)⟩

/-- In a set with connected complement and an edge, at least n−2 triples
have just one edge. Start with three sites and grow along missing edges. -/
private lemma many_triples {s : Finset V} (h : linked G s) (e : hasEdge G s) :
    2 * (#s : ℤ) - 4 ≤ ∑ x ∈ s, gaps G x := by
  let good (u : Finset V) := linked G u ∧ hasEdge G u ∧ 2 * #u ≤ #(triples G u u) + 4
  let candidates := s.powerset.filter good
  have start : candidates.Nonempty := by
    obtain ⟨x,hx,y,hy,xy⟩ := e
    obtain ⟨u,hu,v,hv,no,a,b⟩ :=
      change_test G h (G.Adj x) hy hx xy (by simp)
    have neq : v ∉ ({x,u} : Finset V) := by
      simp only [mem_insert,mem_singleton]
      rintro (rfl|rfl)
      · exact no a.symm
      · exact b a
    have step := two_more G {x,u} x u v v a b no (by simp) (by simp)
      (by simp) (Or.inr rfl) neq
    refine ⟨insert v {x,u}, mem_filter.mpr ⟨mem_powerset.mpr ?_, ?_, ?_, ?_⟩⟩
    · exact insert_subset hv (insert_subset hx (singleton_subset_iff.mpr hu))
    · intro f agree
      have fx := agree x (by simp) v (by simp) b
      have fu := agree u (by simp) v (by simp) no
      intro i hi j hj
      simp only [mem_insert,mem_singleton] at hi hj
      grind
    · exact ⟨x, by simp, u, by simp, a⟩
    · rw [card_insert_of_notMem neq, card_insert_of_notMem (by simpa using a.ne),
        card_singleton]
      omega
  obtain ⟨u,hu,maximal⟩ := exists_max_image candidates card start
  obtain ⟨sub, conn, edge, bound⟩ := mem_filter.mp hu
  replace sub := mem_powerset.mp sub
  suffices s ⊆ u by
    have := card_le_card this
    have := triples_le G u
    have := sum_le_sum_of_subset_of_nonneg sub (fun x _ _ => gaps_nonneg G x)
    omega
  intro b hb
  by_contra miss
  obtain ⟨p,hp,q,hq,pq⟩ := edge
  obtain ⟨y,_,v,hv,no,hy,out⟩ := change_test G h (· ∈ u) (sub hp) hb hp miss
  have vy : ¬G.Adj v y := mt (G.adj_comm v y).mp no
  have more : #(triples G u u) + 2 ≤ #(triples G (insert v u) (insert v u)) := by
    by_cases ex : ∃ z ∈ u, G.Adj v z
    · obtain ⟨z,hz,vz⟩ := ex
      obtain ⟨i,hi,j,hj,n,vi,vj⟩ := change_test G conn (G.Adj v) hz hy vz vy
      exact two_more G u v i j v vi vj n (mem_insert_self ..) (mem_insert_of_mem hi)
        (mem_insert_of_mem hj) (Or.inl rfl) out
    · push Not at ex
      exact two_more G u p q v v pq (mt (G.adj_comm p v).mp (ex p hp))
        (mt (G.adj_comm q v).mp (ex q hq)) (mem_insert_of_mem hp)
        (mem_insert_of_mem hq) (mem_insert_self ..) (Or.inr rfl) out
  have bigger : insert v u ∈ candidates := by
    refine mem_filter.mpr ⟨mem_powerset.mpr (insert_subset hv sub),
      add_link G u v y hy vy conn, ⟨p,mem_insert_of_mem hp,q,mem_insert_of_mem hq,pq⟩, ?_⟩
    rw [card_insert_of_notMem out]
    omega
  have m := maximal _ bigger
  rw [card_insert_of_notMem out] at m
  omega

/-! ## Sizes and rows -/

/-- Every crossing of this nonempty set is an edge. -/
private def part (s : Finset V) : Prop :=
  s.Nonempty ∧ ∀ x ∈ s, ∀ y ∉ s, G.Adj x y

omit [Fintype V] [DecidableRel G.Adj] in
private lemma subparts {s a b : Finset V} (ps : part G s) (cut : splitInto G s a b) :
    part G a ∧ part G b := by
  obtain ⟨na, nb, dis, rfl, cross⟩ := cut
  refine ⟨⟨na, ?_⟩, ⟨nb, ?_⟩⟩
  · intro x hx y hy
    by_cases h : y ∈ b
    · exact cross x hx y h
    exact ps.2 x (mem_union_left _ hx) y (by simp [hy,h])
  · intro x hx y hy
    by_cases h : y ∈ a
    · exact (cross y h x hx).symm
    exact ps.2 x (mem_union_right _ hx) y (by simp [hy,h])

private def weightAt (c : ℤ) (x : V) : ℤ := (G.degree x - c : ℤ) * (G.degree x - c - 1 : ℤ)

private lemma weight_nonneg (c : ℤ) (x : V) : 0 ≤ weightAt G c x := by
  unfold weightAt
  rcases le_or_gt (G.degree x : ℤ) c with h|h
  · exact mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  · exact mul_nonneg (by omega) (by omega)

private lemma weight_sum (hn : Fintype.card V = 33) (he : stepCount G = 718)
    (hw : walkCount G ≤ 15708) (c : ℤ) :
    ∑ x, weightAt G c x ≤ 15708 - (2*c+1)*718 + (c^2+c)*33 := by
  have aux (x : V) : weightAt G c x =
      (G.degree x : ℤ)^2 - (2*c+1) * G.degree x + (c^2+c) := by unfold weightAt; ring
  simp only [aux, sum_add_distrib, sum_sub_distrib, ← mul_sum, sum_const, nsmul_eq_mul,
    card_univ, hn]
  unfold stepCount at he
  unfold walkCount at hw
  rw [he]
  push_cast
  linarith

private lemma part_degree (hn : Fintype.card V = 33) {s : Finset V} (ps : part G s)
    (x : V) (hx : x ∈ s) : 33 ≤ #s + G.degree x := by
  have h : sᶜ ⊆ G.neighborFinset x :=
    fun y hy => (G.mem_neighborFinset x y).mpr (ps.2 x hx y (mem_compl.mp hy))
  have t := card_le_card h
  have k := card_compl_add_card s
  unfold SimpleGraph.degree
  omega

private lemma part_small (hn : Fintype.card V = 33) {s : Finset V}
    (hw : ∑ x, weightAt G 21 x ≤ 80) (no : ¬ hasEdge G s) : #s ≤ 13 := by
  by_contra! large
  have lower (x : V) (hx : x ∈ s) : 6 ≤ weightAt G 21 x := by
    have h : G.neighborFinset x ⊆ sᶜ := by
      intro y hy
      exact mem_compl.mpr fun a => no ⟨x,hx,y,a,(G.mem_neighborFinset x y).mp hy⟩
    have t := card_le_card h
    have k := card_compl_add_card s
    have b : (G.degree x : ℤ) ≤ 19 := by unfold SimpleGraph.degree; omega
    unfold weightAt
    nlinarith
  have bound := (sum_le_sum lower).trans
    (sum_le_sum_of_subset_of_nonneg (subset_univ s) (fun y _ _ => weight_nonneg G 21 y))
  simp only [sum_const, nsmul_eq_mul] at bound
  omega

private lemma part_large (hn : Fintype.card V = 33) {s : Finset V} (ps : part G s)
    (hw : ∑ x, weightAt G 21 x ≤ 80) : 9 ≤ #s := by
  by_contra! small
  have lower (x : V) (hx : x ∈ s) :
      (12 - #s : ℤ) * (11 - #s : ℤ) ≤ weightAt G 21 x := by
    have h := part_degree G hn ps x hx
    unfold weightAt
    exact mul_le_mul (by omega) (by omega) (by omega) (by omega)
  have bound := (sum_le_sum lower).trans
    (sum_le_sum_of_subset_of_nonneg (subset_univ s) (fun y _ _ => weight_nonneg G 21 y))
  simp only [sum_const, nsmul_eq_mul] at bound
  have pos := card_pos.mpr ps.1
  interval_cases a : #s <;> norm_num [a] at bound <;> omega

private lemma three_parts (hn : Fintype.card V = 33) (hw : ∑ x, weightAt G 21 x ≤ 80)
    (count : ∑ x, gaps G x ≤ 34) :
    ∃ a b c, splitInto G univ (a ∪ b) c ∧ splitInto G (a ∪ b) a b := by
  have first : ¬ linked G univ := by
    intro l
    by_cases has : hasEdge G univ
    · have h := many_triples G l has
      rw [card_univ, hn] at h
      norm_num at h
      omega
    · have h := part_small G hn hw has
      rw [card_univ] at h
      omega
  obtain ⟨a,b,cut⟩ := unlinked G univ first
  obtain ⟨na,nb,dis,all,cross⟩ := cut
  by_cases la : linked G a
  · by_cases lb : linked G b
    · have total := card_union_of_disjoint dis
      rw [all, card_univ, hn] at total
      have joint : ∑ x ∈ a, gaps G x + ∑ x ∈ b, gaps G x ≤ 34 := by
        rw [← sum_union dis, all]; exact count
      have side (s : Finset V) (l : linked G s) :
          2 * (#s : ℤ) - 4 ≤ ∑ x ∈ s, gaps G x ∨ #s ≤ 13 := by
        by_cases e : hasEdge G s
        · exact Or.inl (many_triples G l e)
        · exact Or.inr (part_small G hn hw e)
      have nz (s : Finset V) : 0 ≤ ∑ x ∈ s, gaps G x := sum_nonneg fun x _ => gaps_nonneg G x
      have := nz a
      have := nz b
      have := side a la
      have := side b lb
      omega
    · obtain ⟨u,v,h⟩ := unlinked G b lb
      have eq := h.2.2.2.1
      refine ⟨u,v,a,?_,by rw [eq]; exact h⟩
      rw [eq]
      exact ⟨nb,na,dis.symm,(union_comm ..).trans all,fun x hx y hy => (cross y hy x hx).symm⟩
  · obtain ⟨u,v,h⟩ := unlinked G a la
    have eq := h.2.2.2.1
    refine ⟨u,v,b,?_,by rw [eq]; exact h⟩
    rw [eq]
    exact ⟨na,nb,dis,all,cross⟩

/-- A part of size nine cannot be paired with one of size nine or ten. -/
private lemma two_parts (hn : Fintype.card V = 33)
    (hw : ∑ x, weightAt G 20 x ≤ 130) {s t : Finset V}
    (ps : part G s) (pt : part G t) (dis : Disjoint s t)
    (hs : 9 ≤ #s) (ht : 9 ≤ #t) : 20 ≤ #s + #t := by
  by_contra! small
  have lower (u : Finset V) (p : part G u) (h : #u ≤ 10) :
      #u * (13 - #u : ℤ) * (12 - #u : ℤ) ≤ ∑ x ∈ u, weightAt G 20 x := by
    have low (x : V) (hx : x ∈ u) :
        (13 - #u : ℤ) * (12 - #u : ℤ) ≤ weightAt G 20 x := by
      have := part_degree G hn p x hx
      unfold weightAt
      exact mul_le_mul (by omega) (by omega) (by omega) (by omega)
    simpa only [sum_const, nsmul_eq_mul, mul_assoc] using sum_le_sum low
  have h := add_le_add (lower s ps (by omega)) (lower t pt (by omega))
  rw [← sum_union dis] at h
  have high := h.trans ((sum_le_sum_of_subset_of_nonneg (subset_univ (s ∪ t))
    (fun x _ _ => weight_nonneg G 20 x)).trans hw)
  rcases (show #s = 9 ∨ #s = 10 by omega) with a | a <;>
    rcases (show #t = 9 ∨ #t = 10 by omega) with b | b <;> norm_num [a,b] at high
  omega

private def stepsFor (n : ℤ) : ℤ := n * (33-n)
private def walksFor (n : ℤ) : ℤ := n * (33-n)^2

private lemma size_bound {a b c : ℤ} (ha : 9 ≤ a) (hb : 9 ≤ b) (hc : 9 ≤ c)
    (hu : a + b + c = 33) (h₁ : a ≤ 13) (h₂ : b ≤ 13) (h₃ : c ≤ 13) :
    718 ≤ stepsFor a + stepsFor b + stepsFor c ∧
    (stepsFor a + stepsFor b + stepsFor c = 718 →
      walksFor a + walksFor b + walksFor c = 15708) := by
  have k : ∀ a b : Fin 5, let x : ℤ := a.val + 9; let y : ℤ := b.val + 9
      let z := 33-x-y
      9 ≤ z → z ≤ 13 → 718 ≤ stepsFor x + stepsFor y + stepsFor z ∧
        (stepsFor x + stepsFor y + stepsFor z = 718 →
          walksFor x + walksFor y + walksFor z = 15708) := by decide
  specialize k ⟨(a-9).toNat, by omega⟩ ⟨(b-9).toNat, by omega⟩
  dsimp only at k
  rw [show (↑(a-9).toNat : ℤ) + 9 = a by omega, show (↑(b-9).toNat : ℤ) + 9 = b by omega,
    show 33-a-b = c by omega] at k
  exact k hc h₃

private lemma part_steps (hn : Fintype.card V = 33) {s : Finset V} (ps : part G s) :
    stepsFor #s ≤ ∑ x ∈ s, (G.degree x : ℤ) ∧
    (stepsFor #s = ∑ x ∈ s, (G.degree x : ℤ) →
      (∑ x ∈ s, (G.degree x : ℤ)^2) = walksFor #s ∧
      ∀ x ∈ s, ∀ y ∈ s, G.neighborFinset x = G.neighborFinset y) := by
  have low (x : V) (hx : x ∈ s) : 33 - #s ≤ (G.degree x : ℤ) := by
    have := part_degree G hn ps x hx
    omega
  refine ⟨by simpa only [sum_const, nsmul_eq_mul, stepsFor] using sum_le_sum low, ?_⟩
  intro e
  have deg := (sum_eq_sum_iff_of_le low).mp (by
    simpa only [sum_const, nsmul_eq_mul, stepsFor] using e)
  have eq (x : V) (hx : x ∈ s) : sᶜ = G.neighborFinset x := by
    refine eq_of_subset_of_card_le (fun y hy => (G.mem_neighborFinset x y).mpr
      (ps.2 x hx y (mem_compl.mp hy))) ?_
    have := deg x hx
    have := card_compl_add_card s
    rw [G.card_neighborFinset_eq_degree]
    omega
  refine ⟨?_, fun x hx y hy => (eq x hx).symm.trans (eq y hy)⟩
  rw [sum_congr rfl (fun x hx => congrArg (fun z : ℤ => z^2) (deg x hx).symm)]
  simp only [sum_const, nsmul_eq_mul, walksFor]

private lemma force_rows (hn : Fintype.card V = 33) (he : stepCount G = 718)
    (hw : walkCount G ≤ 15708) (count : ∑ x, gaps G x ≤ 34) :
    walkCount G = 15708 ∧ (G.adjMatrix ℚ).rank ≤ 3 := by
  have p : ∑ x, weightAt G 21 x ≤ 80 := by simpa using weight_sum G hn he hw 21
  have q : ∑ x, weightAt G 20 x ≤ 130 := by simpa using weight_sum G hn he hw 20
  obtain ⟨a,b,c,cut,inside⟩ := three_parts G hn p count
  have full : part G univ :=
    ⟨univ_nonempty_iff.mpr (Fintype.card_pos_iff.mp (by omega)), by simp⟩
  obtain ⟨ab,pc⟩ := subparts G full cut
  obtain ⟨pa,pb⟩ := subparts G ab inside
  have all := cut.2.2.2.1
  have dis := cut.2.2.1
  have dbl := inside.2.2.1
  have n : #a + #b + #c = 33 := by
    rw [← card_union_of_disjoint dbl, ← card_union_of_disjoint dis, all, card_univ, hn]
  have sa := part_large G hn pa p
  have sb := part_large G hn pb p
  have sc := part_large G hn pc p
  have := two_parts G hn q pa pb dbl sa sb
  have := two_parts G hn q pa pc (disjoint_union_left.mp dis).1 sa sc
  have := two_parts G hn q pb pc (disjoint_union_left.mp dis).2 sb sc
  have low := size_bound (a := #a) (b := #b) (c := #c) (by omega) (by omega) (by omega)
    (by omega) (by omega) (by omega) (by omega)
  have ea := part_steps G hn pa
  have eb := part_steps G hn pb
  have ec := part_steps G hn pc
  unfold stepCount at he
  rw [← all, sum_union dis, sum_union dbl] at he
  obtain ⟨wa,ra⟩ := ea.2 (by omega)
  obtain ⟨wb,rb⟩ := eb.2 (by omega)
  obtain ⟨wc,rc⟩ := ec.2 (by omega)
  constructor
  · unfold walkCount
    rw [← all, sum_union dis, sum_union dbl, wa, wb, wc]
    exact low.2 (by omega)
  · obtain ⟨x,hx⟩ := pa.1
    obtain ⟨y,hy⟩ := pb.1
    obtain ⟨z,hz⟩ := pc.1
    let t : Fin 3 → V := ![x,y,z]
    have cover (v : V) : ∃ i, G.neighborFinset v = G.neighborFinset (t i) := by
      have mem : v ∈ a ∪ b ∪ c := all.symm ▸ mem_univ v
      simp only [mem_union] at mem
      rcases mem with (m|m)|m
      · exact ⟨0,ra v m x hx⟩
      · exact ⟨1,rb v m y hy⟩
      · exact ⟨2,rc v m z hz⟩
    choose pick eq using cover
    let B := (G.adjMatrix ℚ).submatrix t id
    have h : G.adjMatrix ℚ = B.submatrix pick id := by
      ext i j
      simp only [B, submatrix_apply, id_eq, SimpleGraph.adjMatrix_apply,
        ← G.mem_neighborFinset, eq i]
    rw [h]
    exact (B.rank_submatrix_le pick id).trans (B.rank_le_card_height.trans (by simp))

/-- On any simple graph a lower bound on observed distinct walks and upper
bounds on sites and triangles recover the full scene. Up to 17 ordered
walks may be unobserved. At 18 the example in Book 02 defeats both tests. -/
theorem walks_recover_scene (hn : Fintype.card V ≤ 33) (hc : loopCount G ≤ 7722)
    (hw : 15691 ≤ walkCount G ∨ 14973 ≤ walkCount G - stepCount G) :
    Fintype.card V = 33 ∧ stepCount G = 718 ∧ walkCount G = 15708 ∧ loopCount G = 7722 ∧
    (G.adjMatrix ℚ).rank ≤ 3 ∧
    ∃ z : V → Fin 3, Function.Surjective z ∧
      (∀ x y, G.Adj x y ↔ z x ≠ z y) ∧
      ({fibreSize z 0, fibreSize z 1, fibreSize z 2} : Multiset ℕ) = {9, 11, 13} ∧
      (∀ x y, z x = z y ↔ G.neighborFinset x = G.neighborFinset y) := by
  have step := step_bound G hn hc
  have eq := total_gaps G
  have nn : 0 ≤ ∑ x, gaps G x := sum_nonneg fun x _ => gaps_nonneg G x
  have hp : 0 ≤ stepCount G := sum_nonneg fun x _ => Int.natCast_nonneg _
  have even := step_twice G
  have upper := mul_le_mul_of_nonneg_right
    (show (Fintype.card V : ℤ) ≤ 33 by omega) hp
  have e : stepCount G = 718 := by omega
  rw [e] at eq
  have size : Fintype.card V = 33 := by omega
  obtain ⟨w,hr⟩ := force_rows G size e (by omega) (by omega)
  have c : loopCount G = 7722 := by omega
  have h₂ : (G.adjMatrix ℚ * G.adjMatrix ℚ).trace = 718 := by
    simp only [Matrix.trace, Matrix.diag, G.adjMatrix_mul_self_apply_self]
    unfold stepCount at e
    exact_mod_cast e
  obtain ⟨z, onto, hz, count, rows, _⟩ :=
    dense_operator_recovers_scene _ (G.isAdjMatrix_adjMatrix ℚ) hr size h₂
  refine ⟨size, e, w, c, hr, z, onto, ?_, count, ?_⟩
  · intro x y
    have h := hz x y
    simp only [SimpleGraph.adjMatrix_apply] at h
    by_cases a : G.Adj x y <;> by_cases b : z x = z y <;> simp [a, b] at h ⊢
  · intro x y
    rw [rows]
    simp only [funext_iff, Finset.ext_iff, SimpleGraph.mem_neighborFinset,
      SimpleGraph.adjMatrix_apply]
    exact forall_congr' fun i => by
      by_cases a : G.Adj x i <;> by_cases b : G.Adj y i <;> simp [a, b]

end D0.Synthesis.WalkSceneRecognition
