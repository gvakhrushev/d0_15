import D0Holder

/-!
Independent repetition and a joint mixed test are different operations.
Here crossed calls must return the old letter at that same deadline.
This file does not assert existence, price, or necessity of a new port.
-/
namespace D0.Response
open D0.GRFinish D0GRExecution

def splitTurn (u : Bool) : Turn Names where
  act b h := (hit b h.1, hit (b ^^ u) h.2)
  again b := by intro x; simp [show ∀ a w, hit a (hit a w) = w by decide]
  visible b h eq := original.visible b h.1 (congrArg Prod.fst eq)
  distinct h eq := original.distinct h.1 (congrArg Prod.fst eq)

/-- Two independently delivered commands. In the formula for splitTurn the
second one equals v because u XOR (u XOR v) = v. -/
def Together (d : Names → Bool) (u v : Bool) := Old (splitTurn (u ^^ v)) d u

theorem legs (u v : Bool) (h : Names) :
    (splitTurn (u ^^ v)).act u h = (hit u h.1,hit v h.2) := by
  cases u <;> cases v <;> rfl

theorem mixed_read (q : Bool → Bool → Bool)
    (rename : ∀ a b, q (!a) (!b) = q a b)
    (live : ∃ a b c d, q a b ≠ q c d) (m u v : Bool) :
    Together (fun h => q (slot h.1 m) (slot h.2 m)) u v ↔ u = v := by
  rw [Together, simultaneous _ q rename live]
  simp only [legs]
  revert m u v
  decide

theorem diagonal (m u v : Bool) : Together (comparison m) u v ↔ u = v :=
  mixed_read (· ^^ ·) (by decide) (by decide) m u v

theorem direct_cross (m u v : Bool) : Together (direct m) u v ↔ u = m := by
  rw [Together, old_iff,Preserved]
  simp only [legs]
  revert m u v
  decide

/-- The two apparatuses can each be correct on each common version.
One mixed input, at this address, is then necessary and sufficient
to test equality across versions by the same old exchange. -/
theorem three (m : Bool) (x y : Bool → Bool)
    (aligned : ∀ a, Together (comparison m) (x a) (y a)) (i j : Bool) (diff : i ≠ j) :
    Together (comparison m) (x i) (y j) ↔ x false = x true := by
  simp only [diagonal] at *
  rw [← aligned j]
  cases i <;> cases j <;> simp_all [eq_comm]

def minus (s k : Mask) : Mask := fun n => s n \ k n

variable (q : Reading) (s k : Mask)

/-- Same-version tests, and one additional mixed input where specified by
k. The earlier polarity and both permutations are fixed across all three. -/
def crossed :=
  ∃ (p r : Equiv.Perm (Fin q.size)) (w : Fin q.size → Equiv.Perm Bool),
    ∀ x m, let a := delivered (q.left.image p) x (w x m)
            let b := delivered (q.right.image r) x (w x m)
            let d := port q s x m
            Old both d a ∧ Old both d b ∧ (x ∈ k q.size → Together d a b)

theorem crossed_iff :
    crossed q s k ↔ (wired q (minus s k)).returns := by
  constructor
  · rintro ⟨p,r,w,h⟩
    apply (wired _ _).realize (wire_ok _ _)
    have agree : ∀ x ∉ q.last ∪ minus s k q.size, x ∈ q.left.image p ↔ x ∈ q.right.image r := by
      intro x before
      simp only [Finset.mem_union,minus,Finset.mem_sdiff,not_or] at before
      obtain ⟨no,cut⟩ := before
      obtain ⟨left,right,tryOne⟩ := h x false
      have eq : delivered (q.left.image p) x (w x false) =
          delivered (q.right.image r) x (w x false) := by
        by_cases extra : x ∈ s q.size
        · have use : x ∈ k q.size := by by_contra absent; exact cut ⟨extra,absent⟩
          simpa only [port,no,extra,if_false,if_true,diagonal] using tryOne use
        · simp only [old_iff,port,no,extra,if_false,direct_law] at left right
          exact left.trans right.symm
      by_cases a : x ∈ q.left.image p <;> by_cases b : x ∈ q.right.image r <;>
        simp [delivered,a,b] at eq ⊢
    simpa only [masked,Reading.bound,Finset.card_image_of_injective _ p.injective,
      Finset.card_image_of_injective _ r.injective] using
      kept_count_bound (q.left.image p) (q.right.image r)
        (q.last ∪ minus s k q.size) agree
  · intro issued
    have got := (wired _ _).bound issued
    obtain ⟨p,r,w,ok⟩ := (old_comparison_iff q.left q.right (q.last ∪ minus s k q.size)).mpr got
    refine ⟨p,r,w,?_⟩
    intro x m
    dsimp only
    by_cases last : x ∈ q.last
    · simp [port,last,Together,old_iff,Preserved]
    by_cases extra : x ∈ s q.size
    · simp only [port,last,extra,if_false,if_true,old_iff,diagonal]
      refine ⟨common m _,common m _,?_⟩
      intro checked
      have active : x ∉ q.last ∪ minus s k q.size := by simp [minus,last,checked]
      obtain ⟨a,b⟩ := ok x active m
      exact ((returnsLetter_iff _ _).mp a).trans ((returnsLetter_iff _ _).mp b).symm
    · have active : x ∉ q.last ∪ minus s k q.size := by simp [minus,last,extra]
      obtain ⟨a,b⟩ := ok x active m
      simp only [returnsLetter_iff] at a b
      simp [port,last,extra,a,b,old_iff,direct_law,direct_cross]

theorem same_rank : crossed q s s ↔ q.bound := by
  have zero : minus s s = none := by funext n; simp [minus,none]
  rw [crossed_iff,zero,original_test]

/-- One crossed operation on each paired inner rank reinstates the
original count at every comparison, conditional on the paid application. -/
theorem crossed_finish (F : Family) (l : F.Limits) (w : F.Work)
    (physical : ∀ t, F.issued t ↔ ∀ n c i z, crossed (F.question t n c i z) s s) :
    F.Conclusion := by
  have eq (t : F.Tape) : F.issued t ↔ F.tests t Reading.bound :=
    (physical t).trans (forall_congr' fun n => forall_congr' fun c =>
      forall_congr' fun i => forall_congr' fun z => same_rank _ s)
  exact F.sameFamily l
    ⟨fun t ht => (F.capacity t).mpr ((eq t).mp ht),
     fun t _ ht => (eq t).mpr ((F.capacity t).mp ht)⟩ w

/-- Each run has its own chosen submission, preparation, visible evidence,
two local outputs and actual first handover. A second run is free to use
different values of all three inputs. The coordinates are local to each run. -/
abbrev Trial := Bool × Names × Bool × Bool

def trials (m : Bool) (B : Bool → Bool) (input : Bool → Trial) (i : Bool) :=
  let (version,seed,old,new) := input i
  let value := B version
  (both.act value seed, pair both (comparison m) (fun _ => value) seed (old,new))

theorem no_influence (m : Bool) (B : Bool → Bool) (x y : Bool → Trial) (i : Bool)
    (same : x i = y i) : trials m B x i = trials m B y i := by
  simp only [trials,same]

theorem own_report (m : Bool) (B : Bool → Bool) (x : Bool → Trial) (i j : Bool) :
    (trials m B x i).2.1 = (x i).2.2.1 ∧
    report j (x i).2.1 (trials m B x i).1 = B (x i).1 := by
  exact ⟨(old_iff _ _ _).mpr (common m _) _ _, report_actual _ _ _⟩

/-- At every later issue a paid question separates the two policies. All
four pairs of submissions are possible on separate repetitions. Requiring
one crossed handover on the affected ranks makes admission impossible. -/
theorem separate_not_crossed {F : Family} {u : Mask} (P : Schedule F u)
    (t : F.Tape) (e : Example P t) (r : ℕ) (late : r ≠ 0) :
    ∃ c i sign, let a := F.question t r c i sign
                (wired a u).returns ∧ ¬ crossed a u u ∧
                ∀ p v w, ∃ x ∉ a.last, ∀ m,
                  let B := fun y : Bool => delivered
                    (if y then a.right.image (v : Equiv.Perm (Fin a.size))
                     else a.left.image (p : Equiv.Perm (Fin a.size))) x
                     ((w : Fin a.size → Equiv.Perm Bool) x m)
                  B false ≠ B true ∧ ¬ Together (comparison m) (B false) (B true) ∧
                  ∀ (launch : Bool → Trial) l j,
                    (trials m B launch l).2.1 = (launch l).2.2.1 ∧
                    report j (launch l).2.1 (trials m B launch l).1 = B (launch l).1 := by
  obtain ⟨c,i,sign,bad,held,_⟩ := repeated P t e r late
  refine ⟨c,i,sign,held,(same_rank _ _).not.mpr bad,?_⟩
  intro p v w
  obtain ⟨x,hx,visible⟩ := recorded _ bad p v w
  refine ⟨x,hx,?_⟩
  intro m
  dsimp only
  have diff : delivered ((F.question t r c i sign).left.image p) x (w x m) ≠
      delivered ((F.question t r c i sign).right.image v) x (w x m) := by
    intro same
    have ne := (visible m ((false,false),(false,false))).1
    rw [same] at ne
    exact ne rfl
  exact ⟨diff,(diagonal _ _ _).not.mpr diff,own_report _ _⟩


end D0.Response
