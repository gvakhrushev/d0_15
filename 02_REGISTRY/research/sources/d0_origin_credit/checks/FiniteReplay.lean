import NativeRun

/-!
Independent finite lower bound on the size of a public test. The
arithmetic table below is checked at both Fibonacci neighbours, then
used only for the short witness histories of the lower bound.
-/
noncomputable section
namespace D0.Origin.FiniteReplay
open D0.ScenePrice D0.Meter D0.Foundation.EndogenousActionQuantum
open D0.Origin.MeterLaw
open Zone

def tariff (u : Zone) (n : ℕ) : ℕ :=
  let row : List ℕ := match u with
    | a => [0,6,12,19,25,31,38,44,51,57,63,70,76,83,89,95,102,108,115,121]
    | b => [0,6,12,18,25,31,38,44,50,57,63,70,76,82,89,95,102,108,115,121]
    | c => [0,5,12,18,25,31,38,44,50,57,63,70,76,82,89,95,102,108,114,121]
  row[n]?.getD 0

set_option maxHeartbeats 800000 in
theorem arithmetic (u : Zone) {i : ℕ} (length : i ≤ 19) : tariff u i = price u i := by
  by_cases empty : i = 0
  · subst i; rw [price_zero]; cases u <;> rfl
  have all : ∀ j : Fin 19, Nat.fib (tariff u (j.val+1)+2) < entries (j.val+1) u ∧
      entries (j.val+1) u ≤ Nat.fib (tariff u (j.val+1)+3) := by
    cases u <;> decide +kernel
  have hit := all ⟨i-1,by omega⟩
  dsimp only at hit
  rw [Nat.sub_add_cancel (by omega : 1 ≤ i)] at hit
  exact (exactly hit.1 hit.2).symm

local instance : DecidableEq Zone := by
  intro i j
  cases i <;> cases j <;> exact (by first | exact isTrue rfl | exact isFalse (by intro h; cases h))

structure Trace where
  zone : ℕ → Zone
  spent : ℕ → ℕ
  offer : ℕ → ℕ

def bill (t : Trace) (i j n : ℕ) := t.spent j + tariff (t.zone j) (i-j+n)

def valid (t : Trace) (n : ℕ) :=
  t.spent 0 = 0 ∧ ∀ i : Fin n,
    let d := i.val+1
    t.zone i.val ≠ t.zone d ∧ t.spent i.val ≤ t.spent d ∧ t.spent d ≤ t.spent i.val+7 ∧
    (∀ j : Fin (d+1), bill t d j.val 0 ≤ t.spent d ∧
      bill t d j.val 5 ≤ t.spent d + t.offer d) ∧
    (∃ j : Fin (d+1), bill t d j.val 5 = t.spent d + t.offer d)

instance (t : Trace) (n : ℕ) : Decidable (valid t n) := by
  unfold valid; dsimp only; infer_instance

def agrees (t : Trace) (n : ℕ) (q : Tape) :=
  q.depth = n ∧ ∀ i ≤ n, q.balance i = t.spent i ∧ q.zone i = t.zone i

def origin (t : Trace) := fresh (name (t.zone 0))

theorem realize {n : ℕ} {t : Trace} (length : n ≤ 14) (ok : valid t n) :
    ∃ w : List Move, device.executable (origin t) w ∧ bounded w ∧ agrees t n (finish (origin t) w) := by
  induction n with
  | zero =>
    refine ⟨[],trivial,fun _ e => False.elim (List.not_mem_nil e),rfl,?_⟩
    intro i hi
    obtain rfl := Nat.eq_zero_of_le_zero hi
    exact ⟨ok.1.symm,loc _⟩
  | succ n ih =>
    have prior : valid t n := ⟨ok.1,fun i => ok.2 ⟨i.val,by omega⟩⟩
    obtain ⟨w,go,cap,depth,old⟩ := ih (by omega) prior
    let q := finish (origin t) w
    let m : Move := (name (t.zone (n+1)),t.spent (n+1) - t.spent n)
    obtain ⟨edge,le,bound,test,_⟩ := ok.2 ⟨n,by omega⟩
    have size : q.depth = n := depth
    have step : q.now + m.2 = t.spent (n+1) := by
      unfold Tape.now; rw [size]
      change (finish (origin t) w).balance n + (t.spent (n+1)-t.spent n) = _
      rw [(old n le_rfl).1,Nat.add_sub_of_le le]
    have legal : permitted q m := by
      rw [equivalence,size,step]
      refine ⟨?_,fun j hj => ?_⟩
      · change (finish (origin t) w).zone n ≠ (name _).1
        rw [(old n le_rfl).2,loc]; exact edge
      · have a := (test ⟨j,by change j < n+1+1; omega⟩).1
        unfold bill at a
        simp only [Nat.add_zero] at a
        rw [arithmetic _ (by omega)] at a
        unfold q; rw [(old j hj).1,(old j hj).2]
        exact a
    refine ⟨w++[m],(device.executable_append (origin t) w [m]).mpr ⟨go,legal,trivial⟩,?_,?_⟩
    · intro l h
      rcases List.mem_append.mp h with earlier|last
      · exact cap l earlier
      rw [List.mem_singleton.mp last]
      exact Nat.sub_le_iff_le_add'.mpr bound
    · have endAt : finish (origin t) (w++[m]) = post q m :=
        device.run_append (origin t) w [m]
      rw [endAt]
      refine ⟨by simp [post,size],fun i hi => ?_⟩
      by_cases early : i ≤ n
      · simpa only [post,Tape.zone,size,if_pos early] using old i early
      · rw [show i=n+1 by omega]
        simp only [post,Tape.zone,size,if_neg (Nat.not_succ_le_self n),step]
        exact ⟨trivial,loc _⟩

theorem readout {n i : ℕ} {t : Trace} {q : Tape} (length : n ≤ 14)
    (ok : valid t n) (same : agrees t n q) (pos : 0 < i) (hi : i ≤ n) :
    q.zone i = t.zone i ∧ later (cut q i) 5 = t.offer i := by
  refine ⟨(same.2 i hi).2,?_⟩
  have field (j) (hj : j ≤ i) :
      (cut q i).balance j + price ((cut q i).zone j) ((cut q i).depth-j+5) =
        bill t i j 5 := by
    have e := same.2 j (hj.trans hi)
    simp only [cut,Tape.zone,bill,arithmetic (t.zone j) (by omega : i-j+5 ≤ 19)]
    exact congrArg₂ (· + ·) e.1 (congrArg (fun z => price z (i-j+5)) e.2)
  obtain ⟨j,rfl⟩ := Nat.exists_eq_succ_of_ne_zero pos.ne'
  obtain ⟨_,_,_,upper,⟨m,bind⟩⟩ := ok.2 ⟨j,by omega⟩
  have eq : target (cut q (j+1)) 5 = t.spent (j+1)+t.offer (j+1) := by
    apply le_antisymm
    · obtain ⟨b,hb,e⟩ := witness (cut q (j+1)).balance (cut q (j+1)).zone (j+1) 5
      exact e.trans_le ((field b hb).trans_le (upper ⟨b,by change b < j+1+1; omega⟩).2)
    · have a := from_cut (cut q (j+1)).balance (cut q (j+1)).zone (j+1)
        (Nat.le_of_lt_succ m.isLt) 5
      exact bind.ge.trans ((field m.val (Nat.le_of_lt_succ m.isLt)).ge.trans a)
  have now : (cut q (j+1)).now = t.spent (j+1) := (same.2 _ hi).1
  rw [← settle,now] at eq
  exact Nat.add_left_cancel eq

#print axioms D0.Origin.FiniteReplay.arithmetic
#print axioms D0.Origin.FiniteReplay.realize
#print axioms D0.Origin.FiniteReplay.readout
end D0.Origin.FiniteReplay
