import Reference

/-!
A late challenge detects a wrong binding even if one wrong word would
fit in the spare slots. No new value is added to the reference alphabet.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.Far D0.Bias D0.Stationary Filter
open scoped Topology Classical
variable {d K n : ℕ} {s : Zone} {u : Orders d s}

abbrev Whole (d : ℕ) (s : Zone) (K n : ℕ) :=
  (v : Orders d s) × Orders (3*n+K) (arriving d s v)

def original (A : Finset (Orders d s)) (K n : ℕ) :
    Completions A K n → Whole d s K n :=
  fun a => ⟨a.1.val,a.2⟩

theorem original_injective (A : Finset (Orders d s)) (K n : ℕ) :
    Function.Injective (original A K n) := by
  rintro ⟨⟨a,ha⟩,x⟩ ⟨⟨b,hb⟩,y⟩ same
  change (Sigma.mk a x : Whole d s K n) = Sigma.mk b y at same
  cases same
  rfl

def completion (v : Orders d s) (K n : ℕ) : Whole d s K n :=
  ⟨v,(number _ _).symm ⟨0,D0.ScenePrice.nonempty _ _⟩⟩

/-- A third legal prefix exists, even at the very first handover. -/
theorem another (hd : 0 < d) (u v : Orders d s) :
    ∃ t : Orders d s, t ≠ u ∧ t ≠ v := by
  have little : ({u,v} : Finset (Orders d s)).card ≤ 2 :=
    (Finset.card_insert_le _ _).trans (by simp)
  have big : 2 < (Finset.univ : Finset (Orders d s)).card := by
    rw [Finset.card_univ, Fintype.card_congr (number _ _),Fintype.card_fin]
    exact lt_of_lt_of_le (by decide : 2 < 20) (twenty d s hd)
  obtain ⟨t,_,away⟩ := Finset.exists_mem_notMem_of_card_lt_card (lt_of_le_of_lt little big)
  exact ⟨t,by simpa using away⟩

theorem alternative (hd : 0 < d) (u : Orders d s) (K n : ℕ) :
    ∃ z : Whole d s K n, z.1 ≠ u := by
  obtain ⟨v,h,_⟩ := another hd u u
  exact ⟨completion v K n,h⟩

/-- The observer replaces all references outside the advertised block
by the very same, independently fixed, ordinary off-block reference. -/
def mask (u : Orders d s) (z q : Whole d s K n) : Whole d s K n :=
  if q.1 = u then q else z

theorem isolated_iff (hd : 0 < d) {z : Whole d s K n} (hz : z.1 ≠ u)
    (q : Whole d s K n) : Isolated (mask u z) q ↔ q.1 = u := by
  constructor
  · intro iso
    by_contra bad
    obtain ⟨v,off,ne⟩ := another hd u q.1
    have clash : mask u z (completion v K n) = mask u z q := by
      rw [mask,if_neg (show (completion v K n).1 ≠ u from off),mask,if_neg bad]
    exact ne (congrArg Sigma.fst (iso _ clash))
  · intro here a same
    by_cases other : a.1 = u
    · simpa [mask,here,other] using same
    · have e : z = q := by simpa [mask,here,other] using same
      exact (hz ((congrArg Sigma.fst e).trans here)).elim

/-- This version has no saturation, diagonal or free-tail hypothesis.
In particular one isolated wrong full order already rules out correctness. -/
theorem binding {A : Type} {name : A → Whole d s K n} (inj : Function.Injective name)
    (hd : 0 < d) {z : Whole d s K n} (hz : z.1 ≠ u) (U : Type) (w : ℕ) :
    Using name (mask u z) U w ↔ (∀ a, (name a).1 = u) ∧ Addressable A U w := by
  rw [reference_iff inj]
  simp only [isolated_iff hd hz]

/-- Specialization to the real family of complete tails and its paid pair.
The *same* right-hand reference reduction works for all legal old inputs. -/
theorem trial (A : Finset (Orders d s)) (hd : 0 < d)
    {z : Whole d s K n} (hz : z.1 ≠ u) (x : Zone) (w : ℕ) :
    Using (original A K n) (mask u z) (Orders n x × Orders n x) w ↔
      (∀ v ∈ A, v = u) ∧ charge A x K n ≤ w := by
  rw [binding (original_injective A K n) hd hz,old_test]
  apply and_congr_left'
  constructor
  · intro chk v hv
    exact chk ⟨⟨v,hv⟩,(completion v K n).2⟩
  · intro yes a
    exact yes a.1.val a.1.property

/-- Absolute calibration from the existing old service, with no fitted
probability law or presumed identity of the displayed name. -/
theorem bound_credit {p r k : ℝ} (h : Scale p r k)
    {A : Finset (Orders d s)} (ha : A.Nonempty) (hd : 0 < d)
    {z : Whole d s K n} (hz : z.1 ≠ u) {x : Zone} {w : ℕ}
    (ok : Using (original A K n) (mask u z) (Orders n x × Orders n x) w) :
    A = {u} ∧ charge A x K = old (arriving d s u) x K ∧
    Tendsto (mean (released A x K)) atTop
      (𝓝 (k*d + potential p r s (arriving d s u))) := by
  have exactName := ((trial A hd hz x w).mp ok).1
  obtain ⟨v,hv⟩ := ha
  have eq : A = {u} := by
    ext y
    rw [Finset.mem_singleton]
    exact ⟨exactName y,fun e => by rwa [e,← exactName v hv]⟩
  subst A
  refine ⟨rfl,singleton u x K,?_⟩
  have ans := saving h (Finset.singleton_nonempty u) x K
  simp only [mass,Finset.sum_singleton,points h] at ans
  exact ans

end D0.Origin

#print axioms D0.Origin.original_injective
#print axioms D0.Origin.another
#print axioms D0.Origin.alternative
#print axioms D0.Origin.isolated_iff
#print axioms D0.Origin.binding
#print axioms D0.Origin.trial
#print axioms D0.Origin.bound_credit
