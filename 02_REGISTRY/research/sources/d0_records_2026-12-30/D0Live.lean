import D0Action

/- Live -/
/-! Only the answers returned by the actual command are read.
One may compare them for equality. The observer is not given a map from
result names to truth labels or any direct read of the successor archive. -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

def ask (U : Act) (d : Charge) (h : ℕ) (x : X) (w : Commands) : Answer :=
  (machine U d).profile (h,x) w ()

def pulse (U : Act) (d : Charge) (h : ℕ) (x : X) := ask U d h x [()]

def Fused (U : Act) (d : Charge) := ∀ x y, pulse U d 1 x = pulse U d 1 y

def Apart (U : Act) (d : Charge) :=
  ∀ x y, beta x 0 = true → beta y 0 = false → pulse U d 2 x ≠ pulse U d 2 y

def Opens (U : Act) (d : Charge) :=
  ∃ x y, beta x 0 = false ∧ beta y 0 = false ∧ pulse U d 3 x ≠ pulse U d 3 y

def PairOnly (U : Act) (d : Charge) :=
  ∀ x y z, pulse U d 3 x = pulse U d 3 y ∨ pulse U d 3 x = pulse U d 3 z ∨
    pulse U d 3 y = pulse U d 3 z

def Relayed (U : Act) (d : Charge) (n : ℕ) (x y : X) :=
  ∃ w : Commands, ask U d n x w ≠ ask U d n y w

def Challenges (U : Act) (d : Charge) (keep : Edit → Prop) :=
  ∀ (a : Bool) (u : List Bool) (e : Edit) (s : History) (x y : X),
    keep e →
    beta x = put a (prepend u (prepend (lhs e) s)) →
    beta y = put a (prepend u (prepend (rhs e) s)) →
    Relayed U d (Due a u) x y

def FullTest (U : Act) (d : Charge) := Challenges U d (fun _ => True)

def Bench (U : Act) (d : Charge) :=
  Fused U d ∧ Apart U d ∧ Opens U d ∧ PairOnly U d ∧ FullTest U d

variable {U : Act} {d : Charge}

theorem empty (U : Act) (d : Charge) (x : X) (w : Commands) : ask U d 0 x w = none := by
  induction w with
  | nil => rfl
  | cons _ _ ih => exact ih

theorem advance (U : Act) (d : Charge) (n : ℕ) (x : X) (w : Commands) :
    ask U d (n+1) x (()::w) = ask U d (n+1-d x) (U x) w := rfl

theorem emitted (U : Act) (d : Charge) (h : ℕ) (x : X) :
    pulse U d h x = if d x < h then some (beta (U x) 0) else none := by
  cases h with
  | zero => simp [pulse,empty]
  | succ n =>
    rw [pulse,advance]
    cases e : n+1-d x with
    | zero => rw [if_neg (by omega),empty]
    | succ k => rw [if_pos (by omega)]; rfl

theorem active {h : ℕ} {x : X} (le : d x < h) :
    pulse U d h x = some (beta (U x) 0) := by rw [emitted,if_pos le]

theorem silent {h : ℕ} {x : X} (le : h ≤ d x) :
    pulse U d h x = none := by rw [emitted,if_neg (by omega)]

theorem positive (f : Fused U d) (a : Apart U d) (x : X) : 1 ≤ d x := by
  by_contra! free
  have same (y : X) : pulse U d 2 y = pulse U d 1 x := by
    have e := f y x
    rw [active free,emitted] at e
    split at e
    · rw [active (by omega : d y < 2),active free,e]
    · contradiction
  exact a (prep true true) (prep false true) (by simp [prep]) (by simp [prep])
    ((same _).trans (same _).symm)

theorem exhausted (pos : ∀ x, 1 ≤ d x) (n : ℕ) (x : X) (w : Commands)
    (le : n ≤ w.length) : ask U d n x w = none := by
  induction w generalizing x n with
  | nil =>
    simp only [List.length_nil] at le
    rw [show n = 0 by omega,empty]
  | cons a w ih =>
    rw [List.length_cons] at le
    cases n with
    | zero => exact empty _ _ _ _
    | succ n =>
      cases a
      rw [advance]
      have := pos x
      exact ih _ _ (by omega)

theorem splitA (t : Relayed U d 2 rootA rootB) (pos : ∀ x, 1 ≤ d x) :
    pulse U d 2 rootA ≠ pulse U d 2 rootB := by
  obtain ⟨w,ne⟩ := t
  cases w with
  | nil =>
    change some (beta rootA 0) ≠ some (beta rootB 0) at ne
    simp [rootA,rootB] at ne
  | cons a w =>
    cases a
    cases w with
    | nil => exact ne
    | cons b w =>
      have e := exhausted (U:=U) pos 2 rootA (()::b::w) (by simp)
      exact (ne (e.trans (exhausted pos 2 rootB _ (by simp)).symm)).elim

theorem only_three {a b c e : Answer}
    (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (ae : a ≠ e) (be : b ≠ e) : c = e := by
  exact (show ∀ p q r s : Option Bool, p ≠ q → p ≠ r → q ≠ r → p ≠ s → q ≠ s → r = s by
    decide) _ _ _ _ ab ac bc ae be

theorem safeB (a : Apart U d) (b : Opens U d)
    (ne : pulse U d 2 rootA ≠ pulse U d 2 rootB) {x : X} (hx : beta x 0 = false) :
    2 ≤ d x := by
  have unique (z : X) (hz : beta z 0 = false) : pulse U d 2 x = pulse U d 2 z :=
    only_three ne (a _ _ (by simp [rootA]) hx) (a _ _ (by simp [rootB]) hx)
      (a _ _ (by simp [rootA]) hz) (a _ _ (by simp [rootB]) hz)
  by_contra! early
  have same (z : X) (hz : beta z 0 = false) : pulse U d 3 z = pulse U d 2 x := by
    have e := (unique z hz).symm
    rw [active early,emitted] at e
    split at e
    · rw [active (by omega : d z < 3),active early,e]
    · contradiction
  obtain ⟨y,z,hy,hz,diff⟩ := b
  exact diff ((same y hy).trans (same z hz).symm)

theorem from_first (f : Fused U d) (a : Apart U d) (b : Opens U d) (t : PairOnly U d)
    (c : Relayed U d 2 rootA rootB) : d = refFee := by
  have pos := positive f a
  have ne := splitA c pos
  have lo {x : X} (hx : beta x 0 = false) : 2 ≤ d x := safeB a b ne hx
  have ac (x : X) (hx : beta x 0 = true) : d x = 1 := by
    obtain ⟨y,_,hy,_,_⟩ := b
    have e := a _ _ hx hy
    have := pos x
    by_contra! wrong
    exact e ((silent (show 2 ≤ d x by omega)).trans (silent (lo hy)).symm)
  have aa := ac rootA (by simp [rootA])
  have ab := ac rootB (by simp [rootB])
  rw [active (by omega : d rootA < 2),active (by omega : d rootB < 2)] at ne
  funext x
  cases hx : beta x 0 with
  | true => rw [ac x hx,refFee,hx]; rfl
  | false =>
    have l := lo hx
    rw [refFee,hx]
    change d x = 2
    by_contra! wrong
    have z := t rootA rootB x
    rw [active (by omega : d rootA < 3),active (by omega : d rootB < 3),
      silent (by omega : 3 ≤ d x)] at z
    exact ne (z.resolve_right (by simp))

theorem live_price (P : Bench U d) : d = refFee := by
  obtain ⟨f,a,b,t,c⟩ := P
  exact from_first f a b t (c true [] .swap allA rootA rootB trivial (beta_embed _) (beta_embed _))

end
end D0.Condensed.Exchange.Live

/- Observable -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

theorem live_cut (U : Act) (h : ℕ) (x y : X) :
    Relayed U refFee h x y ↔ cut h (actual U x) ≠ cut h (actual U y) := by
  rw [ne_eq,← profile_eq_iff]
  have e (z : X) (w : Commands) : ask U refFee h z w = source.profile (h,actual U z) w () :=
    actual_profile U h z w
  constructor
  · rintro ⟨w,n⟩ eq
    rw [e,e,eq] at n
    contradiction
  · intro ne
    by_contra! bad
    apply ne
    funext w t
    cases t
    rw [← e,← e]
    exact not_ne_iff.mp (fun h => bad ⟨w,h⟩)

theorem residual (U : Act) (a : Bool) (u : List Bool) (x y : X)
    (hx : beta x 0 = a) (hy : beta y 0 = a) :
    Relayed U refFee (Due a u) x y ↔
      cut (weightExp u+1) (actual U (U x)) ≠ cut (weightExp u+1) (actual U (U y)) := by
  rw [live_cut,Due,Nat.add_succ,cut_succ,cut_succ _ (actual U y),
    actual_zero,actual_zero,hx,hy,drop_actual,drop_actual,ne_eq,List.cons.injEq,
    Nat.add_assoc, Nat.add_sub_cancel_left]
  simp

def exitF (U : Act) (a : Bool) : Rel :=
  fun s p => ∃ x, beta x = put a s ∧ actual U (U x) = p

theorem exit_full (U : Act) (a : Bool) : Full (exitF U a) := by
  intro s
  exact ⟨_,embed (put a s),beta_embed _,rfl⟩

theorem observations (U : Act) (h : FullTest U refFee) (a : Bool) (N : ℕ) :
    Tests (exitF U a) N := by
  rintro u e s p q _ ⟨x,hx,rfl⟩ ⟨y,hy,rfl⟩
  exact (residual U a u x y (by rw [hx,put_zero]) (by rw [hy,put_zero])).mp
    (h a u e s x y trivial hx hy)

theorem actual_correct {U : Act} (h : FullTest U refFee) (x : X) :
    actual U x = beta x := by
  have e : actual U (U x) = drop (beta x) :=
    force_stream (exit_full U (beta x 0)) (observations U h _) ⟨x,(put_drop _).symm,rfl⟩
  rw [← put_drop (actual U x),actual_zero,drop_actual,e,put_drop]

theorem live_shift {U : Act} (h : FullTest U refFee) (x : X) :
    beta (U x) = drop (beta x) := by
  rw [← actual_correct h (U x),← drop_actual,actual_correct h x]

theorem fixed_calibration {U : Act} (opened : Seen U false true ∧ Seen U false false) :
    Fused U refFee ∧ Apart U refFee ∧ Opens U refFee ∧ PairOnly U refFee := by
  have first (x : X) : pulse U refFee 1 x = none := silent (cost_bounds _).1
  have third (x : X) : pulse U refFee 3 x = some (beta (U x) 0) := by
    exact active (Nat.lt_succ_of_le (cost_bounds _).2)
  refine ⟨fun x y => (first x).trans (first y).symm,?_,?_,?_⟩
  · intro x y hx hy
    simp [emitted,refFee,hx,hy,cost]
  · obtain ⟨⟨x,hx,a⟩,⟨y,hy,b⟩⟩ := opened
    exact ⟨x,y,hx,hy,by simp [third,a,b]⟩
  · intro x y z
    rw [third,third,third]
    cases beta (U x) 0 <;> cases beta (U y) 0 <;> cases beta (U z) 0 <;> simp

theorem correct_relay {U : Act} (law : ∀ x, beta (U x) = drop (beta x)) :
    FullTest U refFee := by
  intro a u e s x y _ hx hy
  apply (live_cut _ _ _ _).mpr
  have eq (z : X) : cut (Due a u) (actual U z) = cut (Due a u) (beta z) :=
    (sameAnswers_iff_cut U _).mp ((sameAnswers_iff U _).mpr (visible_of_shift law _)) z
  rw [eq,eq,hx,hy,Due,Nat.add_succ,cut_put,cut_put,
    show cost a + weightExp u+1-cost a = weightExp u+1 by omega]
  intro h
  apply cut_ne_at (n:=weightExp u) _ (List.cons.inj h).2
  rw [(changed _ _ _).1,(changed _ _ _).2]
  decide

/-- The earlier budget checks, the complete visible action and every
program answer follow without an oracle for beta after the command. -/
theorem observations_iff (U : Act) (d : Charge) :
    Bench U d ↔ (d = refFee ∧ ∀ x, beta (U x) = drop (beta x)) := by
  constructor
  · intro h
    have e := live_price h
    subst d
    exact ⟨rfl,live_shift h.2.2.2.2⟩
  · rintro ⟨rfl,law⟩
    obtain ⟨a,b,c,h⟩ := fixed_calibration (U:=U) ⟨law_seen law _ _,law_seen law _ _⟩
    exact ⟨a,b,c,h,correct_relay law⟩

theorem unlock {U : Act} {d : Charge} (h : Bench U d) : Passed U d :=
  (criterion _ _).mpr ((observations_iff _ _).mp h)

end
end D0.Condensed.Exchange.Live

/- Relay -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

/-- The examples will work even if all possible tails at the first
disagreement, not only the three equal-price moves, are challenged. -/
def Earliest (U : Act) (d : Charge) :=
  ∀ (u : List Bool) (s t : History) (x y : X), s 0 ≠ t 0 →
    beta x = prepend u s → beta y = prepend u t → Relayed U d (weightExp u+1) x y

theorem implies_full {U : Act} {d : Charge} (h : Earliest U d) : FullTest U d := by
  intro a u e s x y _ hx hy
  rw [Due,← Nat.add_assoc,← weight_cons]
  apply h (a::u) (prepend (lhs e) s) (prepend (rhs e) s) _ _ _ hx hy
  cases e <;> exact Ne.symm Bool.false_ne_true

theorem cheap_answer {d : Charge} (cheap : ∀ x, d x ≤ refFee x)
    (u : List Bool) (s : History) (x : X) (h : ℕ) (hx : beta x = prepend u s)
    (time : weightExp u < h) :
    ask liftDrop d h x (List.replicate u.length ()) = some (s 0) := by
  induction u generalizing x h with
  | nil =>
    cases h with
    | zero => omega
    | succ n =>
      change some (beta x 0) = _
      rw [hx]; rfl
  | cons b u ih =>
    cases h with
    | zero => omega
    | succ n =>
      rw [List.length_cons,List.replicate_succ,advance]
      have p := cheap x
      rw [refFee,hx,prepend,put_zero] at p
      rw [weight_cons] at time
      exact ih _ _ (by rw [liftDrop_law,hx,prepend,drop_put]) (by omega)

theorem cheap_earliest {d : Charge} (cheap : ∀ x, d x ≤ refFee x) :
    Earliest liftDrop d := by
  intro u s t x y ne hx hy
  refine ⟨List.replicate u.length (),?_⟩
  rw [cheap_answer cheap u s x _ hx (by omega),cheap_answer cheap u t y _ hy (by omega)]
  exact fun e => ne (Option.some.inj e)

def Shortens (U : Act) (d : Charge) (a : Bool) (u : List Bool)
    (s t : History) (x y : X) :=
  (pulse U d (weightExp (a::u)+1) x ≠ pulse U d (weightExp (a::u)+1) y) ∨
  ∃ v : List Bool, weightExp v < weightExp (a::u) ∧ d x + weightExp v = weightExp (a::u) ∧
    d y = d x ∧ beta (U x) = prepend v s ∧ beta (U y) = prepend v t

def Reduces (U : Act) (d : Charge) :=
  ∀ (a : Bool) (u : List Bool) (s t : History) (x y : X), s 0 ≠ t 0 →
    beta x = put a (prepend u s) → beta y = put a (prepend u t) →
      Shortens U d a u s t x y

theorem earliest_of_reduces {U : Act} {d : Charge} (re : Reduces U d) :
    Earliest U d := by
  intro u s t x y diff hx hy
  generalize m : weightExp u = n
  induction n using Nat.strong_induction_on generalizing u x y with
  | h n ih =>
    cases u with
    | nil =>
      subst n
      refine ⟨[],?_⟩
      change some (beta x 0) ≠ some (beta y 0)
      rw [hx,hy]
      exact fun e => diff (Option.some.inj e)
    | cons a u =>
      rcases re a u s t x y diff hx hy with h|⟨v,le,fee,same,p,q⟩
      · subst n
        exact ⟨[()],h⟩
      rw [m] at le fee
      obtain ⟨w,ne⟩ := ih _ le v _ _ p q rfl
      refine ⟨()::w,?_⟩
      rw [advance,advance,same,show n+1-d x = weightExp v+1 by omega]
      exact ne

def compactFee (x : X) := if beta x 0 && beta x 1 then 2 else 1
def compact (x : X) :=
  let s := drop (beta x)
  embed (if beta x 0 then (if s 0 then drop s else s) else put true s)

def tileFee (x : X) := if !beta x 0 && !beta x 1 then 3 else refFee x
def tile (x : X) :=
  let s := drop (beta x)
  embed (if !beta x 0 && !s 0 then put true (drop s) else s)

theorem compact_reduces : Reduces compact compactFee := by
  intro a u s t x y diff hx hy
  cases a
  · right
    refine ⟨true::u,by simp [cost],?_,?_,?_,?_⟩ <;>
      simp [compact,compactFee,hx,hy,prepend,cost]
    omega
  · cases u with
    | nil =>
      left
      cases p : s 0 <;> cases q : t 0 <;>
        simp [emitted,compactFee,hx,hy,weightExp,prepend,put,p,q] at *
    | cons b u =>
      cases b
      · right
        refine ⟨false::u,by simp [cost],?_,?_,?_,?_⟩ <;>
          simp [compact,compactFee,hx,hy,prepend,cost,put]
      · right
        refine ⟨u,by simp [cost]; omega,?_,?_,?_,?_⟩ <;>
          simp [compact,compactFee,hx,hy,prepend,cost,put]
        omega

theorem tile_reduces : Reduces tile tileFee := by
  intro a u s t x y diff hx hy
  cases a
  · cases u with
    | nil =>
      left
      cases p : s 0 <;> cases q : t 0 <;>
        simp [emitted,tileFee,refFee,hx,hy,cost,weightExp,prepend,put,p,q] at *
    | cons b u =>
      right
      refine ⟨true::u,by cases b <;> simp [cost]; omega,?_,?_,?_,?_⟩ <;>
        cases b <;> simp [tile,tileFee,refFee,hx,hy,cost,prepend,put]
      omega
  · right
    refine ⟨u,by simp [cost],?_,?_,?_,?_⟩ <;>
      simp [tile,tileFee,refFee,hx,hy,cost]

end
end D0.Condensed.Exchange.Live

/- Clocks -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

theorem uniform_one {U : Act} {d : Charge} (p : ∀ x, 1 ≤ d x) : Fused U d :=
  fun x y => (silent (p x)).trans (silent (p y)).symm

theorem at_most_two {U : Act} {d : Charge} (p : ∀ x, d x ≤ 2) : PairOnly U d := by
  intro x y z
  rw [active (Nat.lt_succ_of_le (p x)),active (Nat.lt_succ_of_le (p y)),
    active (Nat.lt_succ_of_le (p z))]
  cases beta (U x) 0 <;> cases beta (U y) 0 <;> cases beta (U z) 0 <;> simp

theorem opens_shift {d : Charge} (p : ∀ x, d x ≤ 2) : Opens liftDrop d := by
  refine ⟨prep false true,prep false false,by simp [prep],by simp [prep],?_⟩
  rw [active (Nat.lt_succ_of_le (p _)),active (Nat.lt_succ_of_le (p _))]
  simp [prep,liftDrop_law]

theorem lose_one :
    ¬ Fused liftDrop unpaid ∧ Apart liftDrop unpaid ∧ Opens liftDrop unpaid ∧
      PairOnly liftDrop unpaid ∧ Earliest liftDrop unpaid := by
  have p (x : X) : unpaid x ≤ refFee x := by
    unfold unpaid refFee
    cases beta x 0 <;> decide
  have l (x : X) : unpaid x ≤ 2 := (p x).trans (cost_bounds _).2
  refine ⟨?_,?_,opens_shift l,at_most_two l,cheap_earliest p⟩
  · intro f
    have e := f (prep true true) (prep false true)
    simp [emitted,unpaid,prep] at e
  · intro x y a b
    simp [emitted,unpaid,a,b]

theorem lose_apart :
    Fused liftDrop early ∧ ¬ Apart liftDrop early ∧ Opens liftDrop early ∧
      PairOnly liftDrop early ∧ Earliest liftDrop early := by
  refine ⟨uniform_one (fun _ => le_rfl),?_,opens_shift (fun _ => Nat.le_succ 1),
    at_most_two (fun _ => Nat.le_succ 1),cheap_earliest (fun _ => (cost_bounds _).1)⟩
  intro bad
  apply bad (prep true true) (prep false true) (by simp [prep]) (by simp [prep])
  simp [emitted,early,prep,liftDrop_law]

theorem lose_open :
    Fused compact compactFee ∧ Apart compact compactFee ∧ ¬ Opens compact compactFee ∧
      PairOnly compact compactFee ∧ Earliest compact compactFee := by
  have rate (x : X) : 1 ≤ compactFee x ∧ compactFee x ≤ 2 := by
    unfold compactFee
    split <;> decide
  have always (x : X) (hx : beta x 0 = false) : beta (compact x) 0 = true := by
    simp [compact,hx]
  refine ⟨uniform_one (fun x => (rate x).1),?_,?_,at_most_two (fun x => (rate x).2),
    earliest_of_reduces compact_reduces⟩
  · intro x y p q
    rw [emitted,emitted,always _ q]
    cases e : beta x 1 <;> simp [compactFee,compact,p,q,e,drop]
  · rintro ⟨x,y,p,q,bad⟩
    apply bad
    rw [active (Nat.lt_succ_of_le (rate _).2),active (Nat.lt_succ_of_le (rate _).2),
      always _ p,always _ q]

theorem lose_pair :
    Fused tile tileFee ∧ Apart tile tileFee ∧ Opens tile tileFee ∧
      ¬ PairOnly tile tileFee ∧ Earliest tile tileFee := by
  have p (x : X) : 1 ≤ tileFee x := by
    unfold tileFee
    split
    · decide
    · exact (cost_bounds _).1
  have yes (b : Bool) : pulse tile tileFee 3 (prep true b) = some b := by
    simp [emitted,prep,tile,tileFee,refFee,cost]
  have x : pulse tile tileFee 3 (prep false true) = some true := by
    simp [emitted,prep,tile,tileFee,refFee,cost,put]
  have y : pulse tile tileFee 3 (prep false false) = none := by
    simp [emitted,prep,tileFee,put]
  refine ⟨uniform_one p,?_,⟨prep false true,prep false false,by simp [prep],
    by simp [prep],by rw [x,y]; decide⟩,?_,earliest_of_reduces tile_reduces⟩
  · intro u v i j
    cases h : beta v 1 <;> simp [emitted,tileFee,refFee,cost,i,j,h]
  · intro wrong
    have e := wrong (prep true true) (prep true false) (prep false false)
    simp [yes,y] at e

end
end D0.Condensed.Exchange.Live

/- Conjugacy -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

def left : Edit → List Bool
  | .split => [true,true,true,true]
  | .swap => [true,true,true,false]
  | .long => [true,true,false]

def right : Edit → List Bool
  | .split => [false,false]
  | .swap => [false,true,false]
  | .long => [false,false]

theorem same_charge (i : Edit) : weightExp (left i) = weightExp (right i) := by
  cases i <;> decide

def starts : List Bool → History → Bool
  | [],_ => true
  | b::u,s => (s 0 == b) && starts u (drop s)

def restOf : List Bool → History → History
  | [],s => s
  | _::u,s => restOf u (drop s)

theorem starts_true (p : List Bool) (s : History) :
    starts p (prepend p s) = true ∧ restOf p (prepend p s) = s := by
  induction p with
  | nil => exact ⟨rfl,rfl⟩
  | cons b p ih => simp [starts,prepend,restOf,ih]

theorem has_tail {p : List Bool} {s : History} (h : starts p s = true) :
    ∃ t, s = prepend p t := by
  induction p generalizing s with
  | nil => exact ⟨s,rfl⟩
  | cons b p ih =>
    obtain ⟨a,t,rfl⟩ := split_history s
    simp [starts] at h
    obtain ⟨t,rfl⟩ := ih h.2
    exact ⟨t,by rw [h.1]; rfl⟩

def change (i : Edit) (s : History) :=
  if starts (left i) s then prepend (right i) (restOf (left i) s)
  else if starts (right i) s then prepend (left i) (restOf (right i) s)
  else s

theorem flipL (i : Edit) (t : History) :
    change i (prepend (left i) t) = prepend (right i) t := by
  rw [change,(starts_true _ _).1,if_pos rfl,(starts_true _ _).2]

theorem flipR (i : Edit) (t : History) :
    change i (prepend (right i) t) = prepend (left i) t := by
  have h : starts (left i) (prepend (right i) t) = false := by cases i <;> rfl
  rw [change,h,if_neg Bool.false_ne_true,(starts_true _ _).1,if_pos rfl,(starts_true _ _).2]

theorem alternatives (i : Edit) (s : History) :
    (∃ t, s = prepend (left i) t) ∨ (∃ t, s = prepend (right i) t) ∨ change i s = s := by
  unfold change
  split
  · exact .inl (has_tail ‹_›)
  · split
    · exact .inr (.inl (has_tail ‹_›))
    · exact .inr (.inr rfl)

theorem involution (i : Edit) : Involutive (change i) := by
  intro s
  rcases alternatives i s with ⟨t,rfl⟩|⟨t,rfl⟩|same
  · rw [flipL,flipR]
  · rw [flipR,flipL]
  · rw [same,same]

def relabel (i : Edit) (s : History) := put (s 0) (change i (drop s))

theorem twice_relabel (i : Edit) (s : History) : relabel i (relabel i s) = s := by
  simp [relabel,show change i (change i (drop s)) = drop s from involution i _]

/-- Conjugate the one-step motion. The same action is applied at every
iteration, without a hidden flag for the first step. -/
def rivalAct (i : Edit) (x : X) := embed (relabel i (drop (relabel i (beta x))))

theorem trajectory (i : Edit) (x : X) :
    actual (rivalAct i) x = relabel i (beta x) := by
  funext k
  induction k generalizing x with
  | zero => rfl
  | succ k ih =>
    change drop (actual (rivalAct i) x) k = _
    rw [drop_actual,ih,rivalAct,beta_embed,twice_relabel]
    rfl

theorem residual_rival (i : Edit) (x : X) :
    actual (rivalAct i) (rivalAct i x) = change i (drop (beta x)) := by
  rw [← drop_actual,trajectory,relabel,drop_put]

theorem visit_rival (i : Edit) (a b : Bool) : Seen (rivalAct i) a b := by
  let x := embed (put a (change i (put b allA)))
  refine ⟨x,by simp [x],?_⟩
  rw [← actual_zero,residual_rival]
  simp [x,show change i (change i (put b allA)) = put b allA from involution i _]

theorem head_left (i : Edit) (s : History) : prepend (left i) s 0 = true := by
  cases i <;> rfl

theorem head_right (i : Edit) (s : History) : prepend (right i) s 0 = false := by
  cases i <;> rfl

theorem unchanged_prefix (u : List Bool) (s t : History) (h : ℕ) :
    cut h (prepend u s) = cut h (prepend u t) ↔ cut (h-weightExp u) s = cut (h-weightExp u) t := by
  induction u generalizing h with
  | nil => simp [prepend,weightExp]
  | cons a u ih =>
    cases h with
    | zero => simp
    | succ n =>
      rw [prepend,prepend,cut_put,cut_put,List.cons.injEq,weight_cons,← Nat.sub_sub]
      exact (and_iff_right rfl).trans (ih _)

theorem preserve_inside (i : Edit) {p q : History} {n : ℕ} (same : p 0 = q 0)
    (ne : cut n p ≠ cut n q) : cut n (change i p) ≠ cut n (change i q) := by
  have pos : 1 ≤ n := by
    cases n
    · simp at ne
    · omega
  intro eq
  have key := not_ne_iff.mp (fun h => (one.mpr h) (coarsen pos eq))
  rcases alternatives i p with ⟨s,rfl⟩|⟨s,rfl⟩|f <;>
    rcases alternatives i q with ⟨t,rfl⟩|⟨t,rfl⟩|g
  · rw [flipL,flipL,unchanged_prefix,← same_charge] at eq
    exact ne ((unchanged_prefix _ _ _ _).mpr eq)
  · simp [head_left,head_right] at same
  · rw [flipL,g,head_right,← same,head_left] at key
    contradiction
  · simp [head_left,head_right] at same
  · rw [flipR,flipR,unchanged_prefix,same_charge] at eq
    exact ne ((unchanged_prefix _ _ _ _).mpr eq)
  · rw [flipR,g,head_left,← same,head_right] at key
    contradiction
  · rw [f,flipL,head_right,same,head_left] at key
    contradiction
  · rw [f,flipR,head_left,same,head_right] at key
    contradiction
  · rw [f,g] at eq
    exact ne eq

theorem allow_rest (i e : Edit) (h : e ≠ i) (s : History) :
    change i (prepend (lhs e) s) 0 ≠ change i (prepend (rhs e) s) 0 := by
  cases i <;> cases e <;> first | exact (h rfl).elim | skip
  all_goals
    simp only [change,left,right,lhs,rhs,starts,prepend,drop_put,put_zero]
    split_ifs <;> simp_all

theorem except (i : Edit) :
    Challenges (rivalAct i) refFee (fun e => e ≠ i) := by
  intro a u e t x y ne hx hy
  apply (residual _ a u _ _ (by rw [hx,put_zero]) (by rw [hy,put_zero])).mpr
  rw [residual_rival,residual_rival,hx,hy,drop_put,drop_put]
  cases u with
  | nil => exact one.mpr (allow_rest i e ne _)
  | cons b u =>
    refine preserve_inside i ?_ ?_
    · rfl
    apply cut_ne_at
    rw [(changed _ _ _).1,(changed _ _ _).2]
    decide

theorem witness_error (i : Edit) :
    let x := embed (put true (prepend (left i) allA))
    pulse (rivalAct i) refFee 2 x = some false ∧
    source.profile (2,beta x) [()] () = some true := by
  intro x
  have e : beta x = put true (prepend (left i) allA) := beta_embed _
  constructor
  · rw [active (by rw [refFee,e,put_zero]; decide : refFee x < 2),
        ← actual_zero,residual_rival,e,drop_put,flipL,head_right]
  · change observe (2-cost (beta x 0),drop (beta x)) = some true
    rw [e,put_zero,drop_put]
    exact congrArg some (head_left _ _)

theorem indispensable (i : Edit) :
    Fused (rivalAct i) refFee ∧ Apart (rivalAct i) refFee ∧ Opens (rivalAct i) refFee ∧
    PairOnly (rivalAct i) refFee ∧ Challenges (rivalAct i) refFee (fun e => e ≠ i) ∧
    ¬ FullTest (rivalAct i) refFee := by
  obtain ⟨a,b,c,d⟩ := fixed_calibration (U:=rivalAct i) ⟨visit_rival i _ _,visit_rival i _ _⟩
  refine ⟨a,b,c,d,except i,fun P => ?_⟩
  let x := embed (put true (prepend (left i) allA))
  have e : pulse (rivalAct i) refFee 2 x = source.profile (2,beta x) [()] () :=
    archive_source_profile _ (live_shift P) _ _ _
  have wrong : some false = some true := (witness_error i).1.symm.trans (e.trans (witness_error i).2)
  contradiction

end
end D0.Condensed.Exchange.Live

/- FixedTime -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

/-- Tests without direct inspection of post-action states. -/
def Through (U : Act) (d : Charge) (M : ℕ) :=
  ∀ (a : Bool) (u : List Bool) (e : Edit) (s : History) (x y : X),
    Due a u ≤ M →
    beta x = put a (prepend u (prepend (lhs e) s)) →
    beta y = put a (prepend u (prepend (rhs e) s)) →
    Relayed U d (Due a u) x y

def Limited (U : Act) (d : Charge) (M : ℕ) :=
  Fused U d ∧ Apart U d ∧ Opens U d ∧ PairOnly U d ∧ Through U d M

variable {U : Act} {d : Charge} {H : ℕ}

theorem through_cut (c : Through U refFee (H+1)) (enough : 2 ≤ H) (x : X) :
    cut H (actual U x) = cut H (beta x) := by
  cases H with
  | zero => simp
  | succ k =>
    let a := beta x 0
    let n := k+1-cost a
    have t : Tests (exitF U a) (n+1) := by
      rintro u e s p q le ⟨x,hx,rfl⟩ ⟨y,hy,rfl⟩
      have lim : Due a u ≤ k+1+1 := by
        unfold Due
        unfold n at le
        have := cost_bounds a
        omega
      exact (residual U a u x y (by rw [hx,put_zero]) (by rw [hy,put_zero])).mp
        (c a u e s x y lim hx hy)
    rw [cut_succ,cut_succ k (beta x),actual_zero,drop_actual]
    exact congrArg (List.cons _) (force_cut (exit_full U a) n t ⟨x,(put_drop _).symm,rfl⟩)

theorem horizon (P : Limited U d (H+1)) (h : 2 ≤ H) :
    d = refFee ∧ VisibleDeletion U H ∧
    ∀ k ≤ H, ∀ x w, ask U d k x w = target.profile (pack (k,beta x)) w () := by
  obtain ⟨f,a,b,t,c⟩ := P
  have fee := from_first f a b t (c true [] .swap allA rootA rootB
    (by change 2 ≤ H+1; omega) (beta_embed _) (beta_embed _))
  subst d
  have e := (sameAnswers_iff U H).mp ((sameAnswers_iff_cut U H).mpr (through_cut c h))
  refine ⟨rfl,e,?_⟩
  intro k le x w
  rw [transfer]
  exact (sameAnswers_iff U k).mpr (e.mono le) _ _

theorem invert_first (n : ℕ) (s : History) : Agree n (invertAt n s) s := by
  induction n generalizing s with
  | zero => exact agree_zero _ _
  | succ n ih =>
    rw [invertAt]
    exact fun j hj => by
      cases j with
      | zero => rfl
      | succ j => exact ih (drop s) j (by omega)

theorem last_actual (n : ℕ) (x : X) :
    cut (n+1) (actual (lastRival n) x) = cut (n+1) (beta x) := by
  apply (sameAnswers_iff_cut _ _).mp _ x
  apply (sameAnswers_iff _ _).mpr
  intro y
  rw [lastRival,beta_embed]
  have le : n+1-cost (beta y 0) ≤ n := by have := cost_bounds (beta y 0); omega
  exact coarsen le (cut_of_agree _ (invert_first _ _))

theorem tight_time (n : ℕ) :
    Limited (lastRival n) refFee (n+2) ∧ ¬SameAnswers (lastRival n) (n+2) := by
  obtain ⟨f,a,b,p⟩ := fixed_calibration (U:=lastRival n)
    ⟨last_seen _ _ _,last_seen _ _ _⟩
  refine ⟨⟨f,a,b,p,?_⟩,(one_extra_tick n).2.2.2.2⟩
  intro l u e s x y le hx hy
  have z := separates_iff.mp (bounded_rival n l u e s x y trivial le hx hy)
  rw [ref_spare hx hy] at z
  have m : weightExp u+1 ≤ n+1 := by
    unfold Due at le
    have := cost_bounds l
    omega
  apply (residual _ l u x y (by rw [hx,put_zero]) (by rw [hy,put_zero])).mpr
  rw [coarsen m (last_actual _ _),coarsen m (last_actual _ _)]
  exact z

theorem timely_memory (P : Limited U d (H+1)) (h : 2 ≤ H) (K : ℕ) :
    (∃ (b : X → Fin K) (read : Fin K → Commands → Answer),
      ∀ x w, read (b x) w = ask U d H x w) ↔ Nat.fib (H+2) ≤ K := by
  simp_rw [(horizon P h).2.2 H le_rfl]
  exact archive_memory_iff H K

theorem timely_bit (P : Limited U d (H+1)) (h : 2 ≤ H) (ε : ℝ) :
    Measured U d H ε Bool ↔ 2*ε < r^(H+1) := by
  obtain ⟨e,z,_⟩ := horizon P h
  subst d
  exact archive_sharp_bit z h ε

theorem timely_torus (P : Limited U d (H+1)) (h : 5 ≤ H) {ε : ℝ} (he : 0 ≤ ε)
    (safe : 2*ε < r^(H+1))
    (x : X) (w : Word) (y : Torus2) (hw : block H w = archiveBlock H x)
    (near : Near ε (torusCode w) y) (cmd : Commands) :
    wordReader.profile (unpack (decoder H (tag (archiveBlock H x)) y)) cmd () =
      ask U d H x cmd := by
  obtain ⟨e,z,_⟩ := horizon P (by omega)
  subst d
  exact noisy_archive z h he safe x w y hw near cmd

end
end D0.Condensed.Exchange.Live

/- Comparison -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore

noncomputable section

variable {U : Act} {d : Charge}

theorem core_test (U : Act) (d : Charge) (h : ℕ) (x y : X)
    (E : TheoryVerification (machine U d).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) :
    E.protocol.compare l c (representedRecord E (h,x)) (representedRecord E (h,y)) = true ↔
      Relayed U d h x y := by
  rw [representedComparison_iff]
  constructor
  · intro n
    by_contra missing
    apply n
    funext w a
    cases a
    exact not_ne_iff.mp (fun e => missing ⟨w,e⟩)
  · rintro ⟨w,bad⟩ eq
    exact bad (congrFun (congrFun eq w) ())

/-- A fixed list of finitely many actual program readings is enough
for any pair and requires no knowledge of the initial raw suffix. -/
theorem finite_probe (f : Fused U d) (a : Apart U d) (h : ℕ) (x y : X) :
    Relayed U d h x y ↔ ∃ w : Commands, w.length < h ∧ ask U d h x w ≠ ask U d h y w := by
  constructor
  · rintro ⟨w,diff⟩
    refine ⟨w,?_,diff⟩
    by_contra! le
    exact diff ((exhausted (positive f a) h x w le).trans (exhausted (positive f a) h y w le).symm)
  · exact fun ⟨w,_,e⟩ => ⟨w,e⟩

/-- Measured by equalities on honest executions, before choosing a code. -/
def Refined (U : Act) (d : Charge) (h : ℕ) (x : X) :=
  ∃ y, beta y 0 = beta x 0 ∧ pulse U d h x ≠ pulse U d h y

theorem rise (f : Fused U d) (a : Apart U d) (b : Opens U d) (t : PairOnly U d)
    (c : Relayed U d 2 rootA rootB) (x : X) (h : ℕ) :
    Refined U d h x ↔ d x < h := by
  have fee := from_first f a b t c
  have common (y : X) (e : beta y 0 = beta x 0) : d y = d x := by
    rw [fee,refFee,refFee,e]
  have pair : ∃ p q, beta p 0 = beta x 0 ∧ beta q 0 = beta x 0 ∧
      beta (U p) 0 ≠ beta (U q) 0 := by
    cases i : beta x 0
    · obtain ⟨p,q,hp,hq,diff⟩ := b
      refine ⟨p,q,hp,hq,fun e => diff ?_⟩
      simp only [emitted,fee,refFee,hp,hq,e]
    · have diff := splitA c (positive f a)
      have hp : beta rootA 0 = true := by simp [rootA]
      have hq : beta rootB 0 = true := by simp [rootB]
      refine ⟨rootA,rootB,hp,hq,fun e => diff ?_⟩
      simp only [emitted,fee,refFee,hp,hq,e]
  constructor
  · rintro ⟨y,e,n⟩
    by_contra! le
    exact n ((silent le).trans (silent (le.trans_eq (common y e).symm)).symm)
  · intro le
    obtain ⟨p,q,hp,hq,n⟩ := pair
    have ne : pulse U d h p ≠ pulse U d h q := by
      rw [active ((common _ hp).trans_lt le),active ((common _ hq).trans_lt le)]
      exact fun e => n (Option.some.inj e)
    by_cases ep : pulse U d h x = pulse U d h p
    · exact ⟨q,hq,fun e => ne (ep.symm.trans e)⟩
    · exact ⟨p,hp,ep⟩

theorem comparison_stage {H : ℕ} (P : Limited U d (H+1)) (h : 2 ≤ H) (j : ℕ) :
    ReadsAt j (fun x w => ask U d H x w) ↔ stage H ≤ j := by
  obtain ⟨fee,law,_⟩ := horizon P h
  subst d
  cases H with
  | zero => omega
  | succ _ => exact visible_first_stage law _

theorem only_last_short {a : Bool} {u l r : List Bool} {s : History} {x y : X}
    (bill : weightExp (true :: l) = weightExp (false :: r))
    (short : weightExp (false :: r) ≤ 3)
    (hx : beta x = put a (prepend u (prepend (true :: l) s)))
    (hy : beta y = put a (prepend u (prepend (false :: r) s))) :
    Relayed (rivalAct .long) refFee (Due a u) x y := by
  rw [weight_cons,weight_cons] at bill
  rw [weight_cons] at short
  change 1 + weightExp l = 2 + weightExp r at bill
  change 2 + weightExp r ≤ 3 at short
  rcases (show weightExp r = 0 ∨ weightExp r = 1 by omega) with hz|hz
  · rw [empty_of_zero r hz] at hy
    rw [one_word l (by omega)] at hx
    exact except .long a u .split s x y (by decide) hx hy
  · rw [one_word r hz] at hy
    rcases two_words l (by omega) with p|p
    · rw [p] at hx
      exact except .long a u .split (put true s) x y (by decide) hx hy
    · rw [p] at hx
      exact except .long a u .swap s x y (by decide) hx hy

end
end D0.Condensed.Exchange.Live

/- Residual -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

/-- Count residual relations, not raw addresses or truth labels.
An arbitrary unreported output is discarded at every consumed letter. -/
def nextRel (F : Rel) (a : Bool) : Rel := fun s p => ∃ c, F (put a s) (put c p)
def paths (U : Act) (a : Bool) (u : List Bool) : Rel := u.foldl nextRel (exitF U a)

def Width (U : Act) (m : ℕ) :=
  ∃ number : Bool → List Bool → Fin m, ∀ a b u v,
    number a u = number b v → paths U a u = paths U b v

def Bad (F : Rel) := ∃ s p, F s p ∧ p 0 ≠ s 0

theorem state_extend (U : Act) (a : Bool) (u v : List Bool) :
    paths U a (u++v) = v.foldl nextRel (paths U a u) := List.foldl_append

theorem state_exact (F : Rel) (u : List Bool) (s p : History) :
    u.foldl nextRel F s p ↔ ∃ q, F (prepend u s) q ∧ ∀ j, p j = q (u.length+j) := by
  induction u generalizing F with
  | nil =>
    constructor
    · exact fun h => ⟨p,h,fun j => by simp⟩
    · rintro ⟨q,h,e⟩
      have eq : p = q := funext (fun j => by simpa using e j)
      exact eq.symm ▸ h
  | cons a u ih =>
    rw [List.foldl_cons,ih]
    constructor
    · rintro ⟨q,⟨b,h⟩,e⟩
      refine ⟨put b q,h,fun j => ?_⟩
      rw [e,List.length_cons,Nat.succ_add]
      rfl
    · rintro ⟨q,h,e⟩
      refine ⟨drop q,⟨q 0,?_⟩,fun j => ?_⟩
      · rwa [put_drop]
      · rw [e,List.length_cons,Nat.succ_add]
        rfl

theorem paths_iff (U : Act) (a : Bool) (u : List Bool) (s p : History) :
    paths U a u s p ↔ ∃ x, beta x = put a (prepend u s) ∧
      ∀ j, p j = actual U x (u.length+j+1) := by
  rw [paths,state_exact]
  constructor
  · rintro ⟨q,⟨x,hx,rfl⟩,h⟩
    exact ⟨x,hx,fun j => by rw [h,← drop_actual]; rfl⟩
  · rintro ⟨x,hx,h⟩
    exact ⟨_,⟨x,hx,rfl⟩,fun j => by rw [h,← drop_actual]; rfl⟩

theorem total_of_clean (U : Act) (ok : ∀ a u, ¬ Bad (paths U a u)) (x : X) :
    actual U x = beta x := by
  have all (a : Bool) (u : List Bool) (s p : History) (r : paths U a u s p) : p = s := by
    funext j
    induction j generalizing u s p with
    | zero => exact not_ne_iff.mp (fun ne => ok a u ⟨s,p,r,ne⟩)
    | succ j ih =>
      have ext : paths U a (u++[s 0]) (drop s) (drop p) := by
        rw [state_extend]
        change ∃ c, paths U a u (put (s 0) (drop s)) (put c (drop p))
        exact ⟨p 0,by rwa [put_drop,put_drop]⟩
      exact ih _ _ _ ext
  have e := all (beta x 0) [] (drop (beta x)) (actual U (U x)) ⟨x,(put_drop _).symm,rfl⟩
  rw [← put_drop (actual U x),actual_zero,drop_actual,e,put_drop]

theorem final_letter {s p : History} (u : List Bool) {h : ℕ} (le : weightExp u < h)
    (agree : cut h p = cut h (prepend u s)) : p u.length = s 0 := by
  induction u generalizing h p with
  | nil =>
    cases h with
    | zero => omega
    | succ n =>
      rw [prepend,cut_succ,cut_succ n s] at agree
      exact (List.cons.inj agree).1
  | cons a u ih =>
    rw [weight_cons] at le
    cases h with
    | zero => omega
    | succ n =>
      rw [prepend,cut_succ,cut_put,List.cons.injEq] at agree
      obtain ⟨e,q⟩ := agree
      rw [e] at q
      exact ih (by omega) q

theorem clean_short {U : Act} {h : ℕ}
    (agree : ∀ x, cut h (actual U x) = cut h (beta x)) {a : Bool} {u : List Bool}
    (le : cost a + weightExp u < h) : ¬ Bad (paths U a u) := by
  rintro ⟨s,p,r,n⟩
  obtain ⟨x,hx,eq⟩ := (paths_iff _ _ _ _ _).mp r
  exact n ((eq 0).trans (final_letter (a::u) (s:=s) le (by rw [agree,hx]; rfl)))

theorem take_strict (u : List Bool) {i j : ℕ} (lt : i < j) (le : j ≤ u.length) :
    weightExp (u.take i) < weightExp (u.take j) := by
  induction u generalizing i j with
  | nil => simp at le; omega
  | cons a u ih =>
    rw [List.length_cons] at le
    cases j with
    | zero => omega
    | succ j =>
      rw [List.take_succ_cons,weight_cons]
      cases i with
      | zero =>
        change 0 < _
        have := cost_bounds a
        omega
      | succ i =>
        rw [List.take_succ_cons,weight_cons]
        exact Nat.add_lt_add_left (ih (by omega) (by omega)) _

theorem upper_weight (u : List Bool) : weightExp u ≤ 2 * u.length := by
  induction u with
  | nil => exact Nat.le_refl _
  | cons a u ih =>
    rw [weight_cons,List.length_cons]
    have := cost_bounds a
    omega

end
end D0.Condensed.Exchange.Live

/- Pump -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section
open scoped Classical

variable {U : Act} {m : ℕ}

def FirstBad (U : Act) (a : Bool) (u : List Bool) :=
  Bad (paths U a u) ∧
    ∀ b v, Bad (paths U b v) → cost a + weightExp u ≤ cost b + weightExp v

theorem shortest {a : Bool} {u : List Bool} (bad : Bad (paths U a u)) :
    ∃ b v, FirstBad U b v := by
  let fails := fun n => ∃ b v, Bad (paths U b v) ∧ cost b + weightExp v = n
  have ex : ∃ n, fails n := ⟨_,a,u,bad,rfl⟩
  obtain ⟨b,v,h,eq⟩ := Nat.find_spec ex
  refine ⟨b,v,h,fun c w e => ?_⟩
  rw [eq]
  exact Nat.find_min' ex ⟨c,w,e,rfl⟩

theorem splice_out {a b : Bool} {u r : List Bool} {i : ℕ} (f : FirstBad U a u)
    (lt : cost b + weightExp r < cost a + weightExp (u.take i)) :
    paths U b r ≠ paths U a (u.take i) := by
  intro eq
  have e : paths U b (r ++ u.drop i) = paths U a u := by
    rw [state_extend,eq,← state_extend,List.take_append_drop]
  have le := f.2 b _ (e.symm ▸ f.1)
  have weight := add_weight (u.take i) (u.drop i)
  rw [List.take_append_drop] at weight
  rw [add_weight] at le
  omega

/-- If a cheapest bad path starts with the expensive symbol, not even
the other initial state can occur along it. This saves a full tick. -/
theorem short_witness (bound : Width U m) {a : Bool} {u : List Bool}
    (f : FirstBad U a u) : cost a + weightExp u < 2*m := by
  obtain ⟨g,det⟩ := bound
  let state : Fin (u.length+1) → Fin m := fun i => g a (u.take i.val)
  have sep {i j : Fin (u.length+1)} (h : i < j) : state i ≠ state j := by
    intro e
    have strict := take_strict u h (Nat.le_of_lt_succ j.isLt)
    exact splice_out (b:=a) (r:=u.take i.val) (i:=j.val) f
      (Nat.add_lt_add_left strict _) (det _ _ _ _ e)
  have inj : Injective state := by
    intro i j e
    rcases lt_trichotomy i j with l|r|l
    · exact (sep l e).elim
    · exact r
    · exact (sep l e.symm).elim
  have upper := upper_weight u
  cases a with
  | true =>
    have le := Fintype.card_le_of_injective state inj
    simp only [Fintype.card_fin] at le
    change 1 + weightExp u < _
    omega
  | false =>
    have miss : ¬ Surjective state := by
      intro onto
      obtain ⟨i,e⟩ := onto (g true [])
      have ne := splice_out (b:=true) (r:=[]) (i:=i.val) f
        (by change 1+0 < 2+_; omega)
      exact ne (det true false [] _ e.symm)
    have lt := Fintype.card_lt_of_injective_not_surjective state inj miss
    simp only [Fintype.card_fin] at lt
    change 2 + weightExp u < _
    omega

theorem all_time (bound : Width U m)
    (agree : ∀ x, cut (2*m) (actual U x) = cut (2*m) (beta x)) :
    ∀ x, beta (U x) = drop (beta x) := by
  have good (a : Bool) (u : List Bool) : ¬ Bad (paths U a u) := by
    intro bad
    obtain ⟨b,v,e⟩ := shortest bad
    exact clean_short agree (short_witness bound e) e.1
  intro x
  rw [← total_of_clean U good (U x),← drop_actual,total_of_clean U good x]

theorem memory_deadline {d : Charge} (bound : Width U m) (pos : 1 ≤ m) :
    Limited U d (2*m+1) ↔ (d = refFee ∧ ∀ x, beta (U x) = drop (beta x)) := by
  constructor
  · intro p
    obtain ⟨fee,visible,_⟩ := horizon p (by omega)
    exact ⟨fee,all_time bound ((sameAnswers_iff_cut U _).mp ((sameAnswers_iff _ _).mpr visible))⟩
  · intro h
    obtain ⟨f,a,b,t,c⟩ := (observations_iff _ _).mpr h
    exact ⟨f,a,b,t,fun i u e s x y _ => c i u e s x y trivial⟩

theorem unlimited {d : Charge} (bound : Width U m) (pos : 1 ≤ m)
    (p : Limited U d (2*m+1)) : Passed U d :=
  (criterion U d).mpr ((memory_deadline bound pos).mp p)

end
end D0.Condensed.Exchange.Live

/- Scarcity -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

def spend (n : ℕ) (a : Bool) := if a then n else n-1

/-- Reverse the alphabet strictly after the nth B. At zero, reverse
the entire alphabet. A counter from 0 through n suffices. -/
def afterB (n : ℕ) (s : History) : History
  | 0 => if n = 0 then !(s 0) else s 0
  | j+1 => afterB (spend n (s 0)) (drop s) j

theorem after_zero (n : ℕ) (s : History) :
    afterB n s 0 = if n = 0 then !(s 0) else s 0 := rfl

theorem after_drop (n : ℕ) (s : History) :
    drop (afterB n s) = afterB (spend n (s 0)) (drop s) := rfl

theorem after_twice (n : ℕ) (s : History) : afterB n (afterB n s) = s := by
  funext j
  induction j generalizing n s with
  | zero => by_cases e : n = 0 <;> simp [after_zero,e]
  | succ j ih =>
    have key : spend n (afterB n s 0) = spend n (s 0) := by
      by_cases e : n = 0
      · subst n; simp [spend]
      · simp [after_zero,e]
    change drop (afterB n (afterB n s)) j = drop s j
    rw [after_drop,key,after_drop]
    exact ih _ _

def tune (n : ℕ) (s : History) := put (s 0) (afterB n (drop s))
def delay (n : ℕ) (x : X) := embed (tune n (drop (tune n (beta x))))

theorem tune_twice (n : ℕ) (s : History) : tune n (tune n s) = s := by
  simp [tune,after_twice]

theorem actual_delayed (n : ℕ) (x : X) :
    actual (delay n) x = tune n (beta x) := by
  funext j
  induction j generalizing x with
  | zero => rfl
  | succ j ih =>
    change drop (actual (delay n) x) j = _
    rw [drop_actual,ih,delay,beta_embed,tune_twice]
    rfl

theorem delay_tail (n : ℕ) (x : X) :
    actual (delay n) (delay n x) = afterB n (drop (beta x)) := by
  rw [← drop_actual,actual_delayed,tune,drop_put]

theorem remaining (n : ℕ) (u : List Bool) :
    u.foldl spend n ≤ n := by
  induction u generalizing n with
  | nil => exact Nat.le_refl _
  | cons b u ih =>
    rw [List.foldl_cons]
    exact (ih _).trans (by cases b <;> simp [spend])

theorem after_word (n : ℕ) (u : List Bool) (s : History) (j : ℕ) :
    afterB n (prepend u s) (u.length+j) = afterB (u.foldl spend n) s j := by
  induction u generalizing n with
  | nil => simp [prepend]
  | cons b u ih =>
    rw [List.length_cons,Nat.succ_add,prepend,List.foldl_cons]
    exact ih _

theorem after_paths (n : ℕ) (a : Bool) (u : List Bool) (s p : History) :
    paths (delay n) a u s p ↔ p = afterB (u.foldl spend n) s := by
  rw [paths_iff]
  constructor
  · rintro ⟨x,hx,e⟩
    funext j
    rw [e,actual_delayed,hx,tune,drop_put,← after_word]
    rfl
  · rintro rfl
    refine ⟨embed (put a (prepend u s)),beta_embed _,fun j => ?_⟩
    rw [actual_delayed,beta_embed,tune,drop_put,← after_word]
    rfl

theorem delay_width (n : ℕ) : Width (delay n) (n+1) := by
  refine ⟨fun _ u => ⟨u.foldl spend n,Nat.lt_succ_of_le (remaining _ _)⟩,?_⟩
  intro a b u v e
  have eq : u.foldl spend n = v.foldl spend n := congrArg Fin.val e
  funext s p
  exact propext (by rw [after_paths,after_paths,eq])

theorem restore_short (h n : ℕ) (le : h ≤ 2*n+1) {s t : History}
    (e : cut h (afterB n s) = cut h (afterB n t)) : cut h s = cut h t := by
  induction h using Nat.strong_induction_on generalizing n s t with
  | h h ih =>
    cases h with
    | zero => simp
    | succ k =>
      rw [cut_succ,cut_succ k (afterB n t),after_drop,after_drop,List.cons.injEq] at e
      by_cases hn : n = 0
      · have eq : s 0 = t 0 := by simpa [after_zero,hn] using congrArg Bool.not e.1
        have : k = 0 := by omega
        subst k
        rw [cut_succ,cut_succ 0 t,eq,show 0+1-cost (t 0) = 0 by
          have := cost_bounds (t 0); omega,cut_zero,cut_zero]
      · simp only [after_zero,if_neg hn] at e
        obtain ⟨eq,tail⟩ := e
        rw [eq] at tail
        rw [cut_succ,cut_succ k t,eq]
        have bound : k+1-cost (t 0) ≤ 2*spend n (t 0)+1 := by
          cases t 0 <;> simp [spend,cost] <;> omega
        exact congrArg (List.cons _) (ih _ (smaller k _) _ bound tail)

theorem delay_pass (n : ℕ) : Limited (delay n) refFee (2*n+2) := by
  have seen (a b : Bool) : Seen (delay n) a b := by
    let x := embed (put a (afterB n (put b allA)))
    refine ⟨x,by simp [x],?_⟩
    rw [← actual_zero,delay_tail]
    simp [x,after_twice]
  obtain ⟨f,a,b,t⟩ := fixed_calibration (U:=delay n) ⟨seen _ _,seen _ _⟩
  refine ⟨f,a,b,t,?_⟩
  intro i u e s x y le hx hy
  rw [residual _ i u x y (by rw [hx,put_zero]) (by rw [hy,put_zero]),
    delay_tail,delay_tail,hx,hy,drop_put,drop_put]
  have k : weightExp u + 1 ≤ 2*n+1 := by
    unfold Due at le
    have := cost_bounds i
    omega
  intro eq
  apply cut_ne_at _ (restore_short _ _ k eq)
  rw [(changed _ _ _).1,(changed _ _ _).2]
  decide

theorem delayed_failure (n : ℕ) :
    ∃ s, cut (2*n+1) (afterB n s) ≠ cut (2*n+1) s := by
  induction n with
  | zero => exact ⟨allA,one.mpr (by decide)⟩
  | succ n ih =>
    obtain ⟨s,ne⟩ := ih
    refine ⟨put false s,fun e => ne ?_⟩
    rw [cut_succ,after_drop,after_zero,if_neg (Nat.succ_ne_zero n),
      put_zero,drop_put,cut_put,show spend (n+1) false = n by rfl,
      show 2*(n+1)+1-cost false = 2*n+1 by rw [show cost false = 2 by rfl]; omega] at e
    exact (List.cons.inj e).2

theorem deadline_tight (n : ℕ) :
    Width (delay n) (n+1) ∧ Limited (delay n) refFee (2*(n+1)) ∧
    ¬ SameAnswers (delay n) (2*(n+1)) := by
  rw [show 2*(n+1) = 2*n+2 by omega]
  refine ⟨delay_width _,delay_pass n,fun ok => ?_⟩
  obtain ⟨s,ne⟩ := delayed_failure n
  have e := (sameAnswers_iff_cut _ _).mp ok (embed (put true s))
  rw [actual_delayed,beta_embed,tune,drop_put,put_zero,cut_put,cut_put,
    show 2*n+1+1-cost true = 2*n+1 by rw [show cost true = 1 by rfl]; omega] at e
  exact ne (List.cons.inj e).2

end
end D0.Condensed.Exchange.Live

/- Milestone -/
namespace D0.Condensed.Exchange.Live
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

theorem fewer {U : Act} {d : Charge} {h k : ℕ} (p : Limited U d h) (le : k ≤ h) :
    Limited U d k := by
  obtain ⟨f,a,b,t,c⟩ := p
  exact ⟨f,a,b,t,fun i u e s x y l => c i u e s x y (l.trans le)⟩

theorem width_exact (n : ℕ) {k : ℕ} (w : Width (delay n) k) : n+1 ≤ k := by
  have pos : 1 ≤ k := by
    obtain ⟨g,_⟩ := w
    exact Nat.zero_lt_of_lt (g true []).isLt
  by_contra! low
  obtain ⟨_,p,ne⟩ := deadline_tight n
  have law := ((memory_deadline w pos).mp (fewer p (by omega))).2
  exact ne ((all_budgets_iff _).mpr law _)

theorem all_answers {m : ℕ} {d : Charge} {U : Act} (bound : Width U m) (pos : 1 ≤ m)
    (test : Limited U d (2*m+1)) (H K : ℕ) :
    (∀ x w, ask U d H x w = target.profile (pack (H,beta x)) w ()) ∧
    ((∃ (b : X → Fin K) (read : Fin K → Commands → Answer),
       ∀ x w, read (b x) w = ask U d H x w) ↔ Nat.fib (H+2) ≤ K) := by
  have h := unlimited bound pos test
  exact ⟨transferred h H,memory h H K⟩

theorem beyond_test {m : ℕ} {d : Charge} {U : Act} (bound : Width U m) (pos : 1 ≤ m)
    (test : Limited U d (2*m+1)) {H : ℕ} (hh : 5 ≤ H)
    {ε : ℝ} (he : 0 ≤ ε) (safe : 2*ε < r^(H+1)) (x : X) (w : Word) (y : Torus2)
    (hw : block H w = archiveBlock H x) (near : Near ε (torusCode w) y) (cmd : Commands) :
    wordReader.profile (unpack (decoder H (tag (archiveBlock H x)) y)) cmd () =
      ask U d H x cmd :=
  metered_torus (unlimited bound pos test) hh he safe x w y hw near cmd

end
end D0.Condensed.Exchange.Live
