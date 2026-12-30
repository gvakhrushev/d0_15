import D0.Condensed.TorusDecoder

/- Exchange -/
/-!
Anonymous substitutions in the D0 verification experiment.
A = true (one code tick), B = false (two code ticks).
The relation below may depend on every hidden field of a preparation.
-/
namespace D0.Condensed.Exchange

open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

inductive Edit where
  | split
  | swap
  | long
  deriving DecidableEq, Repr

def lhs : Edit → List Bool
  | .split => [true, true]
  | .swap => [true, false]
  | .long => [true, true, false]

def rhs : Edit → List Bool
  | .split => [false]
  | .swap => [false, true]
  | .long => [false, true, true]

theorem same_bill (e : Edit) :
    weightExp (lhs e) = weightExp (rhs e) ∧ weightExp (lhs e) ≤ 4 := by
  cases e <;> decide

abbrev Rel := History → History → Prop

def Full (F : Rel) : Prop := ∀ s, ∃ p, F s p

/-- No truth label, orientation, decoder, order or single-valuedness assumption.
Only a difference on a pair with an unchanged prefix, bill and continuation. -/
def Tests (F : Rel) (N : ℕ) : Prop :=
  ∀ (u : List Bool) (e : Edit) (s p q : History), weightExp u + 1 ≤ N →
    F (prepend u (prepend (lhs e) s)) p →
    F (prepend u (prepend (rhs e) s)) q →
    cut (weightExp u+1) p ≠ cut (weightExp u+1) q

theorem one {p q : History} : cut 1 p ≠ cut 1 q ↔ p 0 ≠ q 0 := by
  have a := cost_bounds (p 0)
  have b := cost_bounds (q 0)
  rw [cut_succ 0 p, cut_succ 0 q,
      show 0+1 - cost (p 0) = 0 by omega, show 0+1-cost (q 0) = 0 by omega]
  simp

theorem crowded {p q : History} (x : p 0 = false) (y : q 0 = false) :
    cut 2 p = cut 2 q := by
  rw [cut_succ 1, cut_succ 1 q, x, y, show 1+1-cost false = 0 by rfl, cut_zero, cut_zero]

theorem orientation {p q b : History}
    (u : p 0 ≠ b 0) (v : q 0 ≠ b 0) (w : cut 2 p ≠ cut 2 q) :
    p 0 = true ∧ q 0 = true ∧ b 0 = false := by
  have h : b 0 = false := by
    cases he : b 0
    · rfl
    · have x : p 0 = false := by cases h : p 0 <;> simp_all
      have y : q 0 = false := by cases h : q 0 <;> simp_all
      exact (w (crowded x y)).elim
  rw [h] at u v
  exact ⟨Bool.eq_true_of_not_eq_false u, Bool.eq_true_of_not_eq_false v, h⟩

theorem fork {F : Rel} {N : ℕ} (T : Tests F N) (n : 2 ≤ N)
    {s p q b : History}
    (hp : F (put true (put true (put true s))) p)
    (hq : F (put true (put false s)) q)
    (hb : F (put false (put true s)) b) :
    p 0 = true ∧ q 0 = true ∧ b 0 = false := by
  have u := one.mp (T [] .split (put true s) p b (by change 1 ≤ N; omega) hp hb)
  have v := one.mp (T [] .swap s q b (by change 1 ≤ N; omega) hq hb)
  have w : cut 2 p ≠ cut 2 q := T [true] .split s p q n hp hq
  exact orientation u v w

theorem force_head {F : Rel} {N : ℕ} (P : Full F) (T : Tests F N) (n : 2 ≤ N)
    {s w : History} (hw : F s w) : w 0 = s 0 := by
  have ba (t b : History) (hb : F (put false (put true t)) b) : b 0 = false := by
    obtain ⟨p,hp⟩ := P (put true (put true (put true t)))
    obtain ⟨q,hq⟩ := P (put true (put false t))
    exact (fork T n hp hq hb).2.2
  have aab (t p : History) (hp : F (put true (put true (put false t))) p) : p 0 = true := by
    obtain ⟨b,hb⟩ := P (put false (put true (put true t)))
    have e := one.mp (T [] .long t p b (by change 1 ≤ N; omega) hp hb)
    rw [ba _ _ hb] at e
    exact Bool.eq_true_of_not_eq_false e
  obtain ⟨a,s,rfl⟩ := split_history s
  obtain ⟨c,t,rfl⟩ := split_history s
  rw [put_zero]
  cases a <;> cases c
  · obtain ⟨p,hp⟩ := P (put true (put true (put false t)))
    have e := one.mp (T [] .split (put false t) p w (by change 1 ≤ N; omega) hp hw)
    rw [aab t p hp] at e
    cases he : w 0
    · rfl
    · exact (e he.symm).elim
  · exact ba _ _ hw
  · obtain ⟨p,hp⟩ := P (put true (put true (put true t)))
    obtain ⟨b,hb⟩ := P (put false (put true t))
    exact (fork T n hp hw hb).2.1
  · obtain ⟨d,t,rfl⟩ := split_history t
    cases d
    · exact aab _ _ hw
    · obtain ⟨q,hq⟩ := P (put true (put false t))
      obtain ⟨b,hb⟩ := P (put false (put true t))
      exact (fork T n hw hq hb).1

def below (F : Rel) (a : Bool) : Rel := fun s t => F (put a s) (put a t)

theorem below_full {F : Rel} {N : ℕ} (P : Full F) (T : Tests F N)
    (n : 2 ≤ N) (a : Bool) : Full (below F a) := by
  intro s
  obtain ⟨p,hp⟩ := P (put a s)
  have h : p 0 = a := force_head P T n hp
  refine ⟨drop p, ?_⟩
  unfold below
  rwa [show put a (drop p) = p from h ▸ put_drop p]

theorem below_tests {F : Rel} {N m : ℕ} (T : Tests F N)
    (a : Bool) (le : cost a + m ≤ N) : Tests (below F a) m := by
  intro u e s p q h hp hq eq
  apply T (a::u) e s (put a p) (put a q) (by rw [weight_cons]; omega) hp hq
  rw [cut_put, cut_put, weight_cons, show cost a + weightExp u + 1 - cost a =
    weightExp u + 1 by omega, eq]

/-- One tick of lookahead forces the entire visible law on the shorter budget. -/
theorem force_cut {F : Rel} (P : Full F) (n : ℕ) (T : Tests F (n+1))
    {s w : History} (h : F s w) : cut n w = cut n s := by
  induction n using Nat.strong_induction_on generalizing F s w with
  | h n ih =>
    cases n with
    | zero => simp
    | succ k =>
      have a := force_head P T (by omega) h
      rw [cut_succ, cut_succ k s, a]
      by_cases le : cost (s 0) ≤ k+1
      · have hw : below F (s 0) (drop s) (drop w) := by
          unfold below
          rw [put_drop, show put (s 0) (drop w) = w from a ▸ put_drop w]
          exact h
        exact congrArg (List.cons _) (ih _ (smaller k _) (below_full P T (by omega) _)
          (below_tests T (s 0) (by omega)) hw)
      · rw [show k+1-cost (s 0) = 0 by omega, cut_zero, cut_zero]

theorem force_stream {F : Rel} (P : Full F) (T : ∀ n, Tests F n)
    {s w : History} (h : F s w) : w = s := by
  funext j
  exact agree_of_cut (j+1) (2*(j+1)) le_rfl (force_cut P _ (T _) h) j (by omega)

end D0.Condensed.Exchange

/- Meter -/
/-!
Independent old and late comparisons, with neither a stationary charge
nor a postulated shift. X is the actual projective archive.
-/
namespace D0.Condensed.Exchange

open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

abbrev X := D0Continuum
abbrev Act := X → X
abbrev Charge := X → ℕ

def refFee (x : X) := cost (beta x 0)

def Due (a : Bool) (u : List Bool) := cost a + (weightExp u+1)

/-- The common amount both histories can show, not the identity of the slower branch. -/
def spare (d : Charge) (D : ℕ) (x y : X) := D - max (d x) (d y)

/-- Even a different yes/no discriminator for each pair is allowed. -/
def Separates (h : ℕ) (p q : History) : Prop :=
  ∃ ask : V h → Bool, ask (takeBits h (code p)) ≠ ask (takeBits h (code q))

theorem separates_iff {h : ℕ} {p q : History} :
    Separates h p q ↔ cut h p ≠ cut h q := by
  classical
  have he : cut h p = cut h q ↔ takeBits h (code p) = takeBits h (code q) := by
    simpa only [parse_code] using cut_iff (h := h) (code p) (code q)
  rw [ne_eq, he]
  constructor
  · rintro ⟨f,hf⟩ e
    exact hf (congrArg f e)
  · intro e
    refine ⟨fun v => decide (v = takeBits h (code q)), ?_⟩
    simp [e]

def Checks (U : Act) (d : Charge) (enabled : Edit → Prop) (clock : ℕ → Prop) : Prop :=
  ∀ (a : Bool) (u : List Bool) (e : Edit) (s : History) (x y : X),
    enabled e → clock (Due a u) →
    beta x = put a (prepend u (prepend (lhs e) s)) →
    beta y = put a (prepend u (prepend (rhs e) s)) →
    Separates (spare d (Due a u) x y) (beta (U x)) (beta (U y))

def Every (U : Act) (d : Charge) := Checks U d (fun _ => True) (fun _ => True)

/-- The retained old question uses the action's own successor and its own
charge. It never asks for beta x 1. This is only a two-observation protocol. -/
def old (U : Act) (d : Charge) (n : ℕ) (x : X) : Bool × Option Bool :=
  (beta x 0, if d x < n then some (beta (U x) 0) else none)

/-- One delayed comparison against any independently prepared reference.
The limited sender sends before seeing the reference. -/
def Receipt (U : Act) (d : Charge) (n : ℕ) : Prop :=
  ∃ (send : X → V n) (same : V n → X → Bool),
    ∀ x y, same (send x) y = true ↔ old U d n x = old U d n y

def Seen (U : Act) (a b : Bool) : Prop := ∃ x, beta x 0 = a ∧ beta (U x) 0 = b

def Visits (U : Act) := Seen U true false ∧ Seen U false true ∧ Seen U false false

variable {U : Act} {d : Charge} {n : ℕ}

theorem receipt_iff :
    Receipt U d n ↔ ∃ enc : X → Fin (count n),
      ∀ x y, enc x = enc y → old U d n x = old U d n y := by
  classical
  constructor
  · rintro ⟨send,c,h⟩
    refine ⟨fun x => blocks n (send x), fun x y e => ?_⟩
    have eq := (blocks n).injective e
    apply (h x y).mp
    rw [eq]
    exact (h y y).mpr rfl
  · rintro ⟨enc,sep⟩
    refine ⟨fun x => (blocks n).symm (enc x),
      fun v y => decide (∃ z, enc z = blocks n v ∧ old U d n z = old U d n y), ?_⟩
    intro x y
    rw [decide_eq_true_eq, Equiv.apply_symm_apply]
    constructor
    · rintro ⟨z,h,e⟩
      exact (sep z x h).symm.trans e
    · intro e
      exact ⟨x,rfl,e⟩

/-- Capacity two forces every equal first letter to have one old verdict. -/
theorem one_budget (H : Receipt U d 1) (x y : X) (eq : beta x 0 = beta y 0) :
    old U d 1 x = old U d 1 y := by
  obtain ⟨g,sep⟩ := receipt_iff.mp H
  have key : ∀ u v, g u = g v → beta u 0 = beta v 0 :=
    fun u v e => congrArg Prod.fst (sep u v e)
  let z := embed (put (!(beta x 0)) allA)
  have hz : beta z 0 ≠ beta x 0 := by simp [z]
  have a : g z ≠ g x := fun e => hz (key _ _ e)
  have b : g z ≠ g y := fun e => hz ((key _ _ e).trans eq.symm)
  apply sep
  change (g x : Fin 2) = g y
  have c : count 1 = 2 := by rfl
  omega

theorem three_budget (H : Receipt U d 2) {l r : X}
    (hl : beta l 0 = true) (hr : beta r 0 = true) (diff : old U d 2 l ≠ old U d 2 r)
    {x y : X} (hx : beta x 0 = false) (hy : beta y 0 = false) :
    old U d 2 x = old U d 2 y := by
  obtain ⟨g,sep⟩ := receipt_iff.mp H
  have key : ∀ u v, beta u 0 = true → beta v 0 = false → g u ≠ g v := by
    intro u v p q e
    have h : beta u 0 = beta v 0 := congrArg Prod.fst (sep _ _ e)
    exact Bool.false_ne_true (q.symm.trans (h.symm.trans p))
  have a := key _ _ hl hx
  have b := key _ _ hl hy
  have c := key _ _ hr hx
  have f := key _ _ hr hy
  have e : g l ≠ g r := fun z => diff (sep l r z)
  have h3 : count 2 = 3 := by rfl
  apply sep
  omega

theorem any_root (a : Bool) (x : X) (h : beta x 0 = a) :
    ∃ (e : Edit) (s : History) (p q : X), (x = p ∨ x = q) ∧
      beta p = put a (prepend (lhs e) s) ∧ beta q = put a (prepend (rhs e) s) := by
  have h0 : beta x = put a (drop (beta x)) := by rw [← h, put_drop]
  obtain ⟨b,t,ht⟩ := split_history (drop (beta x))
  rw [ht] at h0
  cases b
  · exact ⟨.split,t,embed (put a (put true (put true t))),x,.inr rfl,beta_embed _,h0⟩
  · obtain ⟨c,t,rfl⟩ := split_history t
    cases c
    · exact ⟨.swap,t,x,embed (put a (put false (put true t))),.inl rfl,h0,beta_embed _⟩
    · exact ⟨.split,t,x,embed (put a (put false t)),.inl rfl,h0,beta_embed _⟩

/-- An overcharge gives the same empty trace on an actual pair. -/
theorem price_upper {clock : ℕ → Prop}
    (C : Checks U d (fun _ => True) clock) (D : ∀ j ≤ 3, clock j) (x : X) :
    d x ≤ refFee x := by
  obtain ⟨e,s,p,q,h,hp,hq⟩ := any_root (beta x 0) x rfl
  have t : Due (beta x 0) [] ≤ 3 := by
    have := cost_bounds (beta x 0)
    unfold Due
    simp only [weightExp]
    omega
  have ne := separates_iff.mp (C _ [] e s p q trivial (D _ t) hp hq)
  have pos : 0 < spare d (Due (beta x 0) []) p q := by
    by_contra! z
    have eq := Nat.eq_zero_of_le_zero z
    apply ne
    rw [eq, cut_zero, cut_zero]
  simp only [spare, Due, weightExp] at pos
  unfold refFee
  rcases h with rfl|rfl <;> omega

theorem open_value {x y : X} (h : d x < n) (e : old U d n x = old U d n y) :
    beta (U y) 0 = beta (U x) 0 := by
  have ee := congrArg Prod.snd e
  simp only [old,if_pos h] at ee
  split at ee
  · exact (Option.some.inj ee).symm
  · contradiction

def rootA := embed (put true (put true (put false allA)))
def rootB := embed (put true (put false (put true allA)))

def RootPair (U : Act) (d : Charge) :=
    cut (2 - max (d rootA) (d rootB)) (beta (U rootA)) ≠
    cut (2 - max (d rootA) (d rootB)) (beta (U rootB))

theorem root_change {clock : ℕ → Prop} (C : Checks U d (fun _ => True) clock)
    (D : ∀ j ≤ 3, clock j) :
    RootPair U d :=
  separates_iff.mp (C true [] .swap allA rootA rootB trivial (D _ (by decide))
    (beta_embed _) (beta_embed _))

theorem price_A (upper : ∀ x, d x ≤ refFee x) (n : RootPair U d)
    (H : Receipt U d 1) (visit : Seen U true false)
    {x : X} (a : beta x 0 = true) : d x = 1 := by
  have le := upper x
  rw [refFee, a, show cost true = 1 by rfl] at le
  by_contra! ne
  have lo : d x < 1 := by omega
  have eq (y : X) (hy : beta y 0 = true) : beta (U y) 0 = beta (U x) 0 :=
    open_value lo (one_budget H x y (a.trans hy.symm))
  obtain ⟨z,hz,b⟩ := visit
  have forced : beta (U x) 0 = false := (eq z hz).symm.trans b
  apply n
  apply coarsen (Nat.sub_le 2 _)
  exact crowded ((eq rootA (by simp [rootA])).trans forced)
    ((eq rootB (by simp [rootB])).trans forced)

/-- No tariff rule is imposed. Even a discontinuous state-dependent charge is covered. -/
theorem price_by_pair (upper : ∀ x, d x ≤ refFee x) (n : RootPair U d)
    (h1 : Receipt U d 1) (h2 : Receipt U d 2) (v : Visits U) :
    d = refFee := by
  have left : beta rootA 0 = true := by simp [rootA]
  have right : beta rootB 0 = true := by simp [rootB]
  have a := price_A upper n h1 v.1 left
  have b := price_A upper n h1 v.1 right
  have pair := n
  unfold RootPair at n
  rw [a,b,max_self] at n
  have diff : old U d 2 rootA ≠ old U d 2 rootB := by
    intro e
    apply one.mp n
    exact (open_value (show d rootA < 2 by omega) e).symm
  funext x
  unfold refFee
  cases hx : beta x 0 with
  | true => exact price_A upper pair h1 v.1 hx
  | false =>
    have le := upper x
    rw [refFee, hx] at le
    change d x ≤ 2 at le
    change d x = 2
    by_contra! ne
    have lo : d x < 2 := by omega
    obtain ⟨y,hy,ey⟩ := v.2.1
    obtain ⟨z,hz,ez⟩ := v.2.2
    have same := fun {t : X} (ht : beta t 0 = false) =>
      open_value lo (three_budget h2 left right diff hx ht)
    exact Bool.false_ne_true (ez.symm.trans ((same hz).trans ((same hy).symm.trans ey)))

theorem price {clock : ℕ → Prop} (C : Checks U d (fun _ => True) clock)
    (D : ∀ j ≤ 3, clock j) (h1 : Receipt U d 1) (h2 : Receipt U d 2) (v : Visits U) :
    d = refFee := price_by_pair (price_upper C D) (root_change C D) h1 h2 v

end
end D0.Condensed.Exchange

/- Law -/
namespace D0.Condensed.Exchange

open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function
open D0.Foundation.EmpiricalTheoryFactorization

noncomputable section

variable {U : Act} {d : Charge}

def fibre (U : Act) (a : Bool) : Rel :=
  fun s p => ∃ x, beta x = put a s ∧ beta (U x) = p

theorem fibre_full (U : Act) (a : Bool) : Full (fibre U a) := by
  intro s
  exact ⟨_, embed (put a s), beta_embed _, rfl⟩

theorem ref_spare {a : Bool} {x y : X} {s t : History}
    (hx : beta x = put a s) (hy : beta y = put a t) (u : List Bool) :
    spare refFee (Due a u) x y = weightExp u + 1 := by
  simp only [spare, refFee, hx, hy, put_zero, max_self, Due, Nat.add_sub_cancel_left]

theorem fibre_tests {clock : ℕ → Prop} (C : Checks U refFee (fun _ => True) clock)
    (a : Bool) (n : ℕ) (D : ∀ j ≤ n, clock (cost a+j)) :
    Tests (fibre U a) n := by
  rintro u e s p q le ⟨x,hx,rfl⟩ ⟨y,hy,rfl⟩
  have z := separates_iff.mp (C _ _ _ _ _ _ trivial (D _ le) hx hy)
  rwa [ref_spare hx hy] at z

/-- The common first letter is paid before the local intervention is read. -/
theorem finite_law {H : ℕ} (h : 2 ≤ H)
    (C : Checks U d (fun _ => True) (fun j => j ≤ H+1))
    (h1 : Receipt U d 1) (h2 : Receipt U d 2) (v : Visits U) :
    d = refFee ∧ VisibleDeletion U H := by
  have e := price C (by intro j hj; omega) h1 h2 v
  subst d
  refine ⟨rfl, fun x => ?_⟩
  have f : fibre U (beta x 0) (drop (beta x)) (beta (U x)) :=
    ⟨x,(put_drop _).symm,rfl⟩
  apply force_cut (fibre_full U (beta x 0)) _ _ f
  apply fibre_tests C
  intro j hj
  have := cost_bounds (beta x 0)
  change cost (beta x 0) + j ≤ H+1
  omega

theorem forced (C : Every U d) (h1 : Receipt U d 1) (h2 : Receipt U d 2)
    (v : Visits U) : d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  have e := price C (fun _ _ => trivial) h1 h2 v
  subst d
  refine ⟨rfl, fun x => ?_⟩
  exact force_stream (fibre_full U (beta x 0))
    (fun n => fibre_tests C _ n (fun _ _ => trivial)) ⟨x, (put_drop _).symm, rfl⟩

theorem at_cut (u : List Bool) (s : History) :
    tape (prepend u s) (weightExp u) = !(s 0) := by
  rw [tape_prepend, ← encodeWord_length]
  generalize encodeWord u = t
  induction t with
  | nil => rfl
  | cons a t ih => exact ih

theorem changed (u : List Bool) (e : Edit) (s : History) :
    tape (prepend u (prepend (lhs e) s)) (weightExp u) = false ∧
    tape (prepend u (prepend (rhs e) s)) (weightExp u) = true := by
  rw [at_cut,at_cut]
  cases e <;> exact ⟨rfl,rfl⟩

theorem cut_ne_at {s t : History} {n : ℕ} (diff : tape s n ≠ tape t n) :
    cut (n+1) s ≠ cut (n+1) t :=
  fun eq => diff ((cut_eq_iff_tape _ _ _).mp eq n (by omega))

/-- One uniform detector suffices: compare whether the last paid
code letter is still unfinished. No order names are input. -/
theorem common_detector (L : ∀ x, beta (U x) = drop (beta x))
    (a : Bool) (u : List Bool) (e : Edit) (s : History) (x y : X)
    (hx : beta x = put a (prepend u (prepend (lhs e) s)))
    (hy : beta y = put a (prepend u (prepend (rhs e) s))) :
    weightExp (cut (weightExp u+1) (beta (U x))) = weightExp u+1 ∧
    weightExp (cut (weightExp u+1) (beta (U y))) = weightExp u+2 := by
  obtain ⟨i,j⟩ := changed u e s
  rw [L,L,hx,hy,drop_put,drop_put,cost_last,cost_last,i,j]
  simp

theorem checks_of_law (L : ∀ x, beta (U x) = drop (beta x)) : Every U refFee := by
  intro a u e s x y _ _ hx hy
  obtain ⟨i,j⟩ := common_detector L a u e s x y hx hy
  apply separates_iff.mpr
  rw [ref_spare hx hy]
  intro eq
  rw [eq] at i
  omega

theorem small_one (h : ∀ x y, beta x 0 = beta y 0 → old U d 1 x = old U d 1 y) :
    Receipt U d 1 := by
  apply receipt_iff.mpr
  refine ⟨fun x => (if beta x 0 then (0 : Fin 2) else (1 : Fin 2)), fun x y e => h x y ?_⟩
  cases a : beta x 0 <;> cases b : beta y 0 <;> simp_all

theorem small_two (a : ∀ x, beta x 0 = true → d x < 2)
    (b : ∀ x y, beta x 0 = false → beta y 0 = false → old U d 2 x = old U d 2 y) :
    Receipt U d 2 := by
  apply receipt_iff.mpr
  let label2 (x : X) : Fin 3 := if beta x 0 then (if beta (U x) 0 then 0 else 1) else 2
  refine ⟨label2, fun x y e => ?_⟩
  change label2 x = label2 y at e
  cases i : beta x 0 <;> cases j : beta y 0
  · exact b x y i j
  · cases k : beta (U y) 0 <;> simp [label2,i,j,k] at e
  · cases k : beta (U x) 0 <;> simp [label2,i,j,k] at e
  · have z : beta (U x) 0 = beta (U y) 0 := by
      cases k : beta (U x) 0 <;> cases l : beta (U y) 0 <;> simp_all [label2]
    simp [old,i,j,a x i,a y j,z]

theorem receipts (U : Act) : Receipt U refFee 1 ∧ Receipt U refFee 2 := by
  constructor
  · apply small_one
    intro x y e
    have hx : ¬ refFee x < 1 := Nat.not_lt.mpr (cost_bounds _).1
    have hy : ¬ refFee y < 1 := Nat.not_lt.mpr (cost_bounds _).1
    simp [old,hx,hy,e]
  · apply small_two
    · intro x hx
      simp [refFee,hx,cost]
    · intro x y hx hy
      simp [old,refFee,hx,hy,cost]

theorem law_seen (L : ∀ x, beta (U x) = drop (beta x)) (a b : Bool) : Seen U a b := by
  refine ⟨embed (put a (put b allA)), ?_, ?_⟩ <;> simp [L]

theorem criterion (U : Act) (d : Charge) :
    Every U d ∧ Receipt U d 1 ∧ Receipt U d 2 ∧ Visits U ↔
    d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  constructor
  · exact fun ⟨C,h1,h2,v⟩ => forced C h1 h2 v
  · rintro ⟨rfl,L⟩
    exact ⟨checks_of_law L,(receipts U).1,(receipts U).2,
      law_seen L _ _,law_seen L _ _,law_seen L _ _⟩

theorem realized : Every liftDrop refFee ∧ Receipt liftDrop refFee 1 ∧
    Receipt liftDrop refFee 2 ∧ Visits liftDrop := (criterion _ _).mpr ⟨rfl,liftDrop_law⟩

end
end D0.Condensed.Exchange

/- Application -/
/-! Consume the tests on the actual metered action. -/
namespace D0.Condensed.Exchange
open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore

noncomputable section

def machine (U : Act) (d : Charge) : FutureExecution where
  State := ℕ × X
  Action := Unit
  Test := Unit
  Outcome := Answer
  step _ p := match p with
    | (0,x) => (0,x)
    | (k+1,x) => (k+1-d x,U x)
  observe p _ := observe (p.1,beta p.2)

def billed (U : Act) (d : Charge) : ℕ → X → ℕ
  | 0, _ => 0
  | j+1,x => d x + billed U d j (U x)

def Passed (U : Act) (d : Charge) :=
  Every U d ∧ Receipt U d 1 ∧ Receipt U d 2 ∧ Visits U

variable {U : Act} {d : Charge}

theorem billed_history (P : Passed U d) (n : ℕ) (x : X) :
    billed U d (cut n (beta x)).length x = weightExp (cut n (beta x)) := by
  obtain ⟨fee,law⟩ := (criterion U d).mp P
  induction n using Nat.strong_induction_on generalizing x with
  | h n ih =>
    cases n with
    | zero => rw [cut_zero]; rfl
    | succ k =>
      have e := ih _ (smaller k (beta x 0)) (U x)
      rw [law] at e
      rw [cut_succ, List.length_cons, billed, e, weight_cons, fee]
      rfl

theorem bill_overhang (P : Passed U d) (n : ℕ) (x : X) :
    billed U d (cut (n+1) (beta x)).length x =
      n+1 + (if tape (beta x) n then 1 else 0) :=
  (billed_history P _ _).trans (cost_last n _)

theorem transferred (P : Passed U d) (h : ℕ) (x : X) (w : Commands) :
    (machine U d).profile (h,x) w () = target.profile (pack (h,beta x)) w () := by
  obtain ⟨fee,law⟩ := (criterion U d).mp P
  subst d
  exact archive_transfer law h x w

theorem compared (P : Passed U d) (h : ℕ) (x y : X)
    (E : TheoryVerification (machine U d).futureEmpiricalTheory)
    (l : E.protocol.Line) (c : E.protocol.Catalogue) :
    E.protocol.compare l c (representedRecord E (h,x)) (representedRecord E (h,y)) =
      true ↔ cut h (beta x) ≠ cut h (beta y) := by
  rw [representedComparison_iff]
  simp only [ne_eq, ← profile_eq_iff]
  have e (p : X) : (machine U d).profile (h,p) = source.profile (h,beta p) := by
    funext w t
    cases t
    rw [transferred P, transfer]
  rw [e,e]
  exact Iff.rfl

theorem memory (P : Passed U d) (h K : ℕ) :
    (∃ (b : X → Fin K) (read : Fin K → Commands → Answer),
      ∀ x w, read (b x) w = (machine U d).profile (h,x) w ()) ↔ Nat.fib (h+2) ≤ K := by
  simp_rw [transferred P]
  exact archive_memory_iff h K

def Measured (U : Act) (d : Charge) (h : ℕ) (ε : ℝ) (Tag : Type) : Prop :=
  ∃ (b : X → Tag) (read : Tag → ℝ → Commands → Answer),
    ∀ x y, |y - z (beta x)| ≤ ε → ∀ q, read (b x) y q = (machine U d).profile (h,x) q ()

def OnTorus {h : ℕ} {T : Type} (U : Act) (d : Charge) (b : V h → T)
    (R : Word → Torus2 → Prop) : Prop :=
  ∃ read : T → Torus2 → Commands → Answer, ∀ x w y, block h w = archiveBlock h x →
    R w y → ∀ q, read (b (archiveBlock h x)) y q = (machine U d).profile (h,x) q ()

theorem sharp (P : Passed U d) {h : ℕ} (hh : 5 ≤ h) (ε : ℝ) (he : 0 ≤ ε) (K : ℕ) :
    (Measured U d h ε (Fin K) ↔ ∀ y, (possible h ε y).ncard ≤ K) ∧
    (Measured U d h ε Bool ↔ 2*ε < r^(h+1)) ∧
    ((∃ b : V 4 → Fin K, OnTorus U d b Accurate) ↔ 6 ≤ K) ∧
    (OnTorus U d (tag (h := h)) (Error ε) ↔ 2*ε < r^(h+1)) := by
  obtain ⟨fee,law⟩ := (criterion U d).mp P
  subst d
  exact ⟨archive_label_budget (visible_of_shift law h) K ε he,
    archive_sharp_bit (visible_of_shift law h) (by omega) ε,
    archive_six (visible_of_shift law 4), archive_sharp_for_tag (visible_of_shift law h) hh he⟩

theorem exact_bit (P : Passed U d) {h : ℕ} (hh : 2 ≤ h) (ε : ℝ) :
    Measured U d h ε Bool ↔ 2*ε < r^(h+1) := by
  obtain ⟨fee,law⟩ := (criterion U d).mp P
  subst d
  exact archive_sharp_bit (visible_of_shift law h) hh ε

/-- The existing decoder diagram, for the very action and charge under test. -/
theorem metered_torus (P : Passed U d) {h : ℕ} (hh : 5 ≤ h) {ε : ℝ}
    (he : 0 ≤ ε) (safe : 2*ε < r^(h+1))
    (x : X) (w : Word) (y : Torus2) (hw : block h w = archiveBlock h x)
    (near : Near ε (torusCode w) y) (cmd : Commands) :
    wordReader.profile (unpack (decoder h (tag (archiveBlock h x)) y)) cmd () =
      (machine U d).profile (h,x) cmd () := by
  obtain ⟨fee,law⟩ := (criterion U d).mp P
  subst d
  exact noisy_archive (visible_of_shift law h) hh he safe x w y hw near cmd

theorem fixed_record (P : Passed U d) (err : ℕ → ℝ) (he : ∀ h, 0 ≤ err h) :
    (∃ K, ∃ b : X → Fin K, ∀ h, ∃ read : Fin K → Torus2 → Commands → Answer,
      ∀ x w y, raw w = beta x → Error (err h) w y →
        ∀ q, read (b x) y q = (machine U d).profile (h,x) q ()) ↔
      ∃ H, ∀ h ≥ H, err h = 0 := by
  obtain ⟨fee,law⟩ := (criterion U d).mp P
  subst d
  exact fixed_archive_iff (A := fun _ => U) (visible_of_shift law) he

/-- It is enough to see a single actual run, without reading a selected
full future after any specified input. -/
def Trace (U : Act) : Prop :=
  ∃ x, beta x 0 = true ∧ beta (U x) 0 = false ∧ beta (U (U x)) 0 = false ∧
     beta (U (U (U x))) 0 = true

theorem trace_visits (t : Trace U) : Visits U := by
  obtain ⟨x,e,f,g,h⟩ := t
  exact ⟨⟨x,e,f⟩, ⟨U (U x),g,h⟩, ⟨U x,f,g⟩⟩

theorem trace_iff (U : Act) (d : Charge) :
    Every U d ∧ Receipt U d 1 ∧ Receipt U d 2 ∧ Trace U ↔
    d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  constructor
  · exact fun ⟨C,h1,h2,t⟩ => forced C h1 h2 (trace_visits t)
  · rintro ⟨rfl,L⟩
    refine ⟨checks_of_law L,(receipts U).1,(receipts U).2,?_⟩
    refine ⟨embed (put true (put false (put false allA))), ?_⟩
    simp [L,allA]

end
end D0.Condensed.Exchange

/- ClockControls -/
namespace D0.Condensed.Exchange

open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

variable {U : Act} {d : Charge}

/-- Exact same old length with some ticks paid back as a fixed prefix.
This is an internal alternative, not a change to the external comparator. -/
def defer (p : Bool → List Bool) (x : X) :=
  embed (prepend (p (beta x 0)) (drop (beta x)))

def less (p : Bool → List Bool) (x : X) := cost (beta x 0) - weightExp (p (beta x 0))

theorem add_weight (p u : List Bool) : weightExp (p ++ u) = weightExp p + weightExp u := by
  induction p with
  | nil => simp [weightExp]
  | cons b p ih => rw [List.cons_append,weight_cons,weight_cons,ih,add_assoc]

theorem add_prefix (p u : List Bool) (s : History) :
    prepend (p ++ u) s = prepend p (prepend u s) := by
  induction p with
  | nil => rfl
  | cons b p ih => simp only [List.cons_append,prepend,ih]

theorem defer_pass (p : Bool → List Bool) (bound : ∀ a, weightExp (p a) ≤ cost a) :
    Every (defer p) (less p) := by
  intro a u e t x y _ _ hx hy
  apply separates_iff.mpr
  simp only [defer,less,spare,Due,hx,hy,beta_embed,drop_put,put_zero,max_self]
  have time : cost a + (weightExp u+1) - (cost a-weightExp (p a)) =
      weightExp (p a ++ u) + 1 := by
    rw [add_weight]
    have := bound a
    omega
  rw [time, ← add_prefix (p a) u, ← add_prefix (p a) u]
  apply cut_ne_at
  rw [(changed _ _ _).1, (changed _ _ _).2]
  decide

theorem cheap_pass (h : ∀ x, d x ≤ refFee x) (law : ∀ x, beta (U x) = drop (beta x)) :
    Every U d := by
  intro a u e t x y _ _ hx hy
  have l := h x
  have r := h y
  rw [refFee,hx,put_zero] at l
  rw [refFee,hy,put_zero] at r
  have le : weightExp u + 1 ≤ spare d (Due a u) x y := by unfold spare Due; omega
  have n := separates_iff.mp (checks_of_law law a u e t x y trivial trivial hx hy)
  rw [ref_spare hx hy] at n
  exact separates_iff.mpr fun eq => n (coarsen le eq)

def holdA (a : Bool) := if a then [true] else []
def holdB (a : Bool) := if a then [] else [false]
def tick (a : Bool) := if a then [] else [true]

def prep (a b : Bool) := embed (put a (put b allA))

theorem defer_seen (p : Bool → List Bool) (a b : Bool) (e : p a = []) : Seen (defer p) a b := by
  refine ⟨prep a b,?_,?_⟩ <;> simp [prep,defer,e,prepend]

theorem constant_seen (p : Bool → List Bool) (a b : Bool) (e : p a = [b]) :
    Seen (defer p) a b ∧ ¬ Seen (defer p) a (!b) := by
  constructor
  · refine ⟨prep a b,?_,?_⟩ <;> simp [prep,defer,e,prepend]
  · rintro ⟨x,hx,z⟩
    simp [defer,hx,e,prepend] at z

/-- No AB: a free self-loop on A. -/
theorem omit_AB :
    let U := defer holdA
    let d := less holdA
    Every U d ∧ Receipt U d 1 ∧ Receipt U d 2 ∧
    Seen U false true ∧ Seen U false false ∧ ¬ Seen U true false := by
  refine ⟨defer_pass _ (by intro a; cases a <;> decide),small_one ?_,small_two ?_ ?_,
    defer_seen _ _ _ rfl,defer_seen _ _ _ rfl,(constant_seen _ _ true rfl).2⟩
  · intro x y h
    cases b : beta y 0 <;> simp [old,less,defer,holdA,h,b,cost,weightExp,prepend]
  · intro x h; simp [less,holdA,h,cost,weightExp]
  · intro x y i j; simp [old,less,holdA,i,j,cost,weightExp]

/-- No BA: a free self-loop on B. -/
theorem omit_BA :
    let U := defer holdB
    let d := less holdB
    Every U d ∧ Receipt U d 1 ∧ Receipt U d 2 ∧
    Seen U true false ∧ Seen U false false ∧ ¬ Seen U false true := by
  refine ⟨defer_pass _ (by intro a; cases a <;> decide),small_one ?_,small_two ?_ ?_,
    defer_seen _ _ _ rfl,constant_seen _ _ false rfl⟩
  · intro x y h
    cases b : beta y 0 <;> simp [old,less,defer,holdB,h,b,cost,weightExp,prepend]
  · intro x h; simp [less,holdB,h,cost,weightExp]
  · intro x y i j; simp [old,less,defer,holdB,i,j,cost,weightExp,prepend]

/-- No BB: emit one code tick instead of one raw command. -/
theorem omit_BB :
    let U := defer tick
    let d := less tick
    Every U d ∧ Receipt U d 1 ∧ Receipt U d 2 ∧
    Seen U true false ∧ Seen U false true ∧ ¬ Seen U false false := by
  refine ⟨defer_pass _ (by intro a; cases a <;> decide),small_one ?_,small_two ?_ ?_,
    defer_seen _ _ _ rfl,constant_seen _ _ true rfl⟩
  · intro x y h
    cases b : beta y 0 <;> simp [old,less,tick,h,b,cost,weightExp]
  · intro x h; simp [less,tick,h,cost,weightExp]
  · intro x y i j; simp [old,less,defer,tick,i,j,cost,weightExp,prepend]

def unpaid (x : X) := if beta x 0 then 0 else 2
def early (_ : X) := 1

theorem visit_drop : Visits liftDrop := ⟨law_seen liftDrop_law _ _,law_seen liftDrop_law _ _,
  law_seen liftDrop_law _ _⟩

theorem omit_one : Every liftDrop unpaid ∧ Receipt liftDrop unpaid 2 ∧ Visits liftDrop ∧
    ¬ Receipt liftDrop unpaid 1 := by
  have h : Every liftDrop unpaid :=
    cheap_pass (by intro x; unfold unpaid refFee; cases beta x 0 <;> decide) liftDrop_law
  have r : Receipt liftDrop unpaid 2 := by
    apply small_two
    · intro x hx; simp [unpaid,hx]
    · intro x y hx hy; simp [old,unpaid,hx,hy]
  refine ⟨h,r,visit_drop,fun bad => ?_⟩
  have e := congrFun (forced h bad r visit_drop).1 (prep true true)
  simp [unpaid,refFee,prep,cost] at e

theorem omit_two : Every liftDrop early ∧ Receipt liftDrop early 1 ∧ Visits liftDrop ∧
    ¬ Receipt liftDrop early 2 := by
  have h : Every liftDrop early :=
    cheap_pass (by intro x; exact (cost_bounds _).1) liftDrop_law
  have r : Receipt liftDrop early 1 := small_one (by intro x y e; simp [old,e,early])
  refine ⟨h,r,visit_drop,fun bad => ?_⟩
  have e := congrFun (forced h r bad visit_drop).1 (prep false true)
  simp [early,refFee,prep,cost] at e

end
end D0.Condensed.Exchange

/- SwapControls -/
/-! Each omitted local comparison admits an internal substitute on all histories. -/
namespace D0.Condensed.Exchange

open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

/-- Alter just the initial bit of a coded future. The flag is itself local. -/
def flip (i : Edit) (v : History) : Bool :=
  match i with
  | .split => !v 0 && !v 1 && !v 2
  | .swap => !v 1 && !v 2 && v 3
  | .long => v 2

def marked (i : Edit) (v : History) : Bool :=
  if flip i v then !(v 0) else v 0

def modified (i : Edit) (s : History) : GoldenSFT :=
  ⟨put (marked i (tape s)) (drop (tape s)), by
    intro n
    cases n with
    | succ n => exact tape_golden s (n+1)
    | zero =>
      change marked i (tape s) = true → tape s 1 = false
      by_cases h : tape s 1 = true
      · have a : tape s 0 = false := by
          cases h0 : tape s 0
          · rfl
          · exact (Bool.false_ne_true ((tape_golden s 0 h0).symm.trans h)).elim
        have b : tape s 2 = false := tape_golden s 1 h
        cases i <;> simp [marked,flip,h,a,b]
      · exact fun _ => Bool.eq_false_iff.mpr h⟩

def rival (i : Edit) (x : X) :=
  embed (parse (modified i (drop (beta x))))

theorem rival_bits (i : Edit) (x : X) :
    tape (beta (rival i x)) =
    put (marked i (tape (drop (beta x)))) (drop (tape (drop (beta x)))) := by
  unfold rival
  rw [beta_embed,tape_parse]
  rfl

theorem rival_late (i : Edit) (x : X) (n : ℕ) :
    tape (beta (rival i x)) (n+1) = tape (drop (beta x)) (n+1) := by
  rw [rival_bits]
  rfl

theorem other_early {i e : Edit} (h : e ≠ i) (s : History) :
    marked i (tape (prepend (lhs e) s)) ≠ marked i (tape (prepend (rhs e) s)) := by
  cases i <;> cases e <;> first | exact (h rfl).elim | skip
  all_goals simp only [lhs,rhs,prepend,tape_A,tape_B,marked,flip,put]
  all_goals split_ifs <;> simp_all

theorem other_checks (i : Edit) :
    Checks (rival i) refFee (fun e => e ≠ i) (fun _ => True) := by
  intro a u e t x y he _ hx hy
  apply separates_iff.mpr
  rw [ref_spare hx hy]
  apply cut_ne_at
  by_cases d : weightExp u = 0
  · have nil : u = [] := by
      cases u with
      | nil => rfl
      | cons b u =>
        rw [weight_cons] at d
        have := cost_bounds b
        omega
    subst u
    rw [d,rival_bits,rival_bits,hx,hy,drop_put,drop_put,put_zero,put_zero]
    exact other_early he t
  · have late (x : X) :
        tape (beta (rival i x)) (weightExp u) = tape (drop (beta x)) (weightExp u) := by
      cases h : weightExp u
      · contradiction
      · exact rival_late _ _ _
    rw [late,late,hx,hy,drop_put,drop_put,(changed _ _ _).1,(changed _ _ _).2]
    decide

theorem rival_seen (i : Edit) (a b : Bool) : Seen (rival i) a b := by
  let t := if b then put true (put false allA) else put false allA
  refine ⟨embed (put a t),by simp,?_⟩
  have k := congrFun (rival_bits i (embed (put a t))) 0
  rw [beta_embed, drop_put, put_zero] at k
  change (!(beta (rival i (embed (put a t))) 0)) = marked i (tape t) at k
  suffices h : marked i (tape t) = (!b) from by simpa using congrArg Bool.not (k.trans h)
  cases b <;> cases i <;> rfl

/-- An explicit erased distinction at the root of the missing challenge. -/
def witness : Edit → History
  | .split => put true allA
  | .swap => put false allA
  | .long => allA

theorem lost (i : Edit) :
    let l := embed (put true (prepend (lhs i) (witness i)))
    let r := embed (put true (prepend (rhs i) (witness i)))
    cut 1 (beta (rival i l)) = cut 1 (beta (rival i r)) := by
  intro l r
  apply (cut_eq_iff_tape _ _ _).mpr
  intro j hj
  rw [show j = 0 by omega, rival_bits, rival_bits]
  dsimp only [l,r]
  rw [beta_embed,beta_embed,drop_put,drop_put,put_zero,put_zero]
  cases i <;> rfl

theorem independent_edit (i : Edit) :
    Checks (rival i) refFee (fun e => e ≠ i) (fun _ => True) ∧
    Receipt (rival i) refFee 1 ∧ Receipt (rival i) refFee 2 ∧ Visits (rival i) ∧
    ¬ Every (rival i) refFee := by
  refine ⟨other_checks i,(receipts _).1,(receipts _).2,
    ⟨rival_seen _ _ _,rival_seen _ _ _,rival_seen _ _ _⟩,fun C => ?_⟩
  have h := separates_iff.mp (C true [] i (witness i)
    (embed (put true (prepend (lhs i) (witness i))))
    (embed (put true (prepend (rhs i) (witness i)))) trivial trivial
    (beta_embed _) (beta_embed _))
  rw [ref_spare (beta_embed _) (beta_embed _)] at h
  exact h (lost i)

end
end D0.Condensed.Exchange

/- Width -/
namespace D0.Condensed.Exchange
open D0.Foundation D0.CondensedAnchor Records TorusDecoder

noncomputable section

lemma empty_of_zero (u : List Bool) (z : weightExp u = 0) : u = [] := by
  cases u with
  | nil => rfl
  | cons b u =>
    rw [weight_cons] at z
    have := cost_bounds b
    omega

lemma one_word (u : List Bool) (h : weightExp u = 1) : u = [true] := by
  cases u with
  | nil => contradiction
  | cons b u =>
    rw [weight_cons] at h
    cases b
    · change 2 + weightExp u = 1 at h
      omega
    · change 1 + weightExp u = 1 at h
      rw [empty_of_zero u (by omega)]

lemma two_words (u : List Bool) (h : weightExp u = 2) :
    u = [true,true] ∨ u = [false] := by
  cases u with
  | nil => contradiction
  | cons b u =>
    rw [weight_cons] at h
    cases b
    · change 2 + weightExp u = 2 at h
      right
      rw [empty_of_zero u (by omega)]
    · change 1 + weightExp u = 2 at h
      left
      rw [one_word u (by omega)]

/-- All equal-bill replacements of at most three ticks, starting at
the first changed letter (the common initial part is included in u). -/
theorem all_short (a : Bool) (u l r : List Bool) (s : History) (x y : X)
    (bill : weightExp (true :: l) = weightExp (false :: r))
    (short : weightExp (false :: r) ≤ 3)
    (hx : beta x = put a (prepend u (prepend (true :: l) s)))
    (hy : beta y = put a (prepend u (prepend (false :: r) s))) :
    Separates (spare refFee (Due a u) x y) (beta (rival .long x)) (beta (rival .long y)) := by
  rw [weight_cons,weight_cons] at bill
  rw [weight_cons] at short
  change 1 + weightExp l = 2 + weightExp r at bill
  change 2 + weightExp r ≤ 3 at short
  rcases (show weightExp r = 0 ∨ weightExp r = 1 by omega) with hz|hz
  · rw [empty_of_zero r hz] at hy
    rw [one_word l (by omega)] at hx
    exact other_checks .long a u .split s x y (by decide) trivial hx hy
  · rw [one_word r hz] at hy
    rcases two_words l (by omega) with p|p
    · rw [p] at hx
      exact other_checks .long a u .split (put true s) x y (by decide) trivial hx hy
    · rw [p] at hx
      exact other_checks .long a u .swap s x y (by decide) trivial hx hy

theorem back_and_forth (s : History) :
    parse (modified .long (parse (modified .long s))) = s := by
  apply tape_injective
  rw [tape_parse]
  change put (marked .long (tape (parse (modified .long s))))
    (drop (tape (parse (modified .long s)))) = tape s
  rw [tape_parse]
  change put (if tape s 2 then !(marked .long (tape s)) else marked .long (tape s))
    (drop (tape s)) = tape s
  cases h : tape s 2 <;> simp [marked,flip,h]

theorem long_swap (s : History) :
    parse (modified .long (put true (put true (put false s)))) = put false (put false s) := by
  apply tape_injective
  rw [tape_parse]
  change put (marked .long (tape (put true (put true (put false s)))))
    (drop (tape (put true (put true (put false s))))) = tape (put false (put false s))
  rw [tape_A,tape_A,tape_B,tape_B,tape_B,drop_put]
  rfl

theorem actual_error :
    let x := embed (put true (put true (put true (put false allA))))
    (archiveSource (rival .long)).profile (2,x) [()] () = some false ∧
    source.profile (2,beta x) [()] () = some true := by
  intro x
  have tx : beta x = put true (put true (put true (put false allA))) := beta_embed _
  have tr : beta (rival .long x) = put false (put false allA) := by
    rw [rival,beta_embed,tx,drop_put,long_swap]
  change observe (2-cost (beta x 0),beta (rival .long x)) = some false ∧
    observe (2-cost (beta x 0),drop (beta x)) = some true
  rw [tr,tx]
  exact ⟨rfl,rfl⟩

end
end D0.Condensed.Exchange

/- LastTick -/
namespace D0.Condensed.Exchange
open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

theorem finite_transfer {U : Act} {d : Charge} {H : ℕ} (h : 2 ≤ H)
    (C : Checks U d (fun _ => True) (fun j => j ≤ H+1))
    (h1 : Receipt U d 1) (h2 : Receipt U d 2) (v : Visits U) (n : ℕ) (le : n ≤ H)
    (x : X) (w : Commands) :
    (machine U d).profile (n,x) w () = target.profile (pack (n,beta x)) w () := by
  obtain ⟨fee,law⟩ := finite_law h C h1 h2 v
  subst d
  rw [transfer]
  exact (sameAnswers_iff U n).mpr (law.mono le) x w

def invertAt : ℕ → History → History
  | 0,s => put (!(s 0)) (drop s)
  | j+1,s => put (s 0) (invertAt j (drop s))

theorem twice (j : ℕ) (s : History) : invertAt j (invertAt j s) = s := by
  induction j generalizing s with
  | zero => simp [invertAt]
  | succ j ih => simp [invertAt,ih]

/-- Before there is time for one more letter, a reversal of the last
raw bit cannot destroy a required distinction. -/
theorem invert_reflect (j k : ℕ) (le : k ≤ j+1) {s t : History}
    (e : cut k (invertAt j s) = cut k (invertAt j t)) : cut k s = cut k t := by
  induction j generalizing k s t with
  | zero =>
    cases k with
    | zero => simp
    | succ k =>
      have hz : k = 0 := by omega
      subst k
      rw [invertAt,invertAt,cut_put,cut_put,List.cons.injEq] at e
      have eq : s 0 = t 0 := by simpa using congrArg Bool.not e.1
      rw [cut_succ,cut_succ 0 t,eq,show 0+1-cost (t 0) = 0 by
        have := cost_bounds (t 0); omega,cut_zero,cut_zero]
  | succ j ih =>
    cases k with
    | zero => simp
    | succ k =>
      rw [invertAt,invertAt,cut_put,cut_put,List.cons.injEq] at e
      obtain ⟨a,b⟩ := e
      rw [a] at b
      rw [cut_succ,cut_succ k t,a]
      have := cost_bounds (t 0)
      exact congrArg (List.cons _) (ih _ (by omega) b)

theorem invert_fails (n : ℕ) :
    cut (n+1) (invertAt n allA) ≠ cut (n+1) allA := by
  induction n with
  | zero => exact one.mpr (by decide)
  | succ n ih =>
    rw [invertAt,cut_put,cut_succ _ allA,show cost (allA 0) = 1 by rfl,
      Nat.add_sub_cancel,show drop allA = allA by rfl]
    exact fun e => ih (List.cons.inj e).2

def lastRival (j : ℕ) (x : X) := embed (invertAt j (drop (beta x)))

theorem last_seen (j : ℕ) (a b : Bool) : Seen (lastRival j) a b := by
  refine ⟨embed (put a (invertAt j (put b allA))), by simp,?_⟩
  simp [lastRival,twice]

theorem bounded_rival (n : ℕ) :
    Checks (lastRival n) refFee (fun _ => True) (fun j => j ≤ n+2) := by
  intro a u e t x y _ le hx hy
  apply separates_iff.mpr
  rw [ref_spare hx hy]
  simp only [lastRival,beta_embed]
  have p := separates_iff.mp (checks_of_law liftDrop_law a u e t x y trivial trivial hx hy)
  rw [ref_spare hx hy,liftDrop_law,liftDrop_law] at p
  change cost a + (weightExp u+1) ≤ n+2 at le
  have := cost_bounds a
  exact fun eq => p (invert_reflect n _ (by omega) eq)

/-- At every H ≥ 2, even all tests through H plus the receipts and
successor visits miss a wrong program answer at H. -/
theorem one_extra_tick (n : ℕ) :
    Checks (lastRival n) refFee (fun _ => True) (fun j => j ≤ n+2) ∧
    Receipt (lastRival n) refFee 1 ∧ Receipt (lastRival n) refFee 2 ∧
    Visits (lastRival n) ∧ ¬ SameAnswers (lastRival n) (n+2) := by
  refine ⟨bounded_rival n,(receipts _).1,(receipts _).2,
    ⟨last_seen _ _ _,last_seen _ _ _,last_seen _ _ _⟩,fun yes => ?_⟩
  have e := (sameAnswers_iff _ _).mp yes (embed allA)
  rw [lastRival,beta_embed,beta_embed,show cost (allA 0) = 1 by rfl,
      show n+2-1 = n+1 by omega,show drop allA = allA by rfl] at e
  exact invert_fails n e

end
end D0.Condensed.Exchange

/- Blind -/
namespace D0.Condensed.Exchange
open D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section
open scoped Classical

/-- A possibly randomized decision rule. The externally chosen arm is
balanced and not visible to the observer. -/
def Better (k : ℕ) (p q : History) (r : ℝ) : Prop :=
  ∃ vote : V k → ℝ, (∀ u, 0 ≤ vote u ∧ vote u ≤ 1) ∧
    r < (vote (takeBits k (code p)) + (1 - vote (takeBits k (code q)))) / 2

theorem chance (k : ℕ) (p q : History) :
    Better k p q (1/2) ↔ Separates k p q := by
  constructor
  · rintro ⟨vote,_,lt⟩
    have e : takeBits k (code p) ≠ takeBits k (code q) := by
      intro eq
      rw [eq] at lt
      linarith
    exact ⟨fun u => decide (u = takeBits k (code p)), by simp [Ne.symm e]⟩
  · rintro ⟨ask,h⟩
    refine ⟨fun u => if ask u = ask (takeBits k (code p)) then 1 else 0,?_,?_⟩
    · intro u
      by_cases h : ask u = ask (takeBits k (code p)) <;> simp [h]
    · simp only [if_pos, if_neg (Ne.symm h)]
      norm_num

theorem just_guess (k : ℕ) (p q : History) :
    ∃ vote : V k → ℝ, (∀ u, 0 ≤ vote u ∧ vote u ≤ 1) ∧
      (vote (takeBits k (code p)) + (1-vote (takeBits k (code q)))) / 2 = 1/2 :=
  ⟨fun _ => 0,fun _ => ⟨le_rfl,zero_le_one⟩,by norm_num⟩

/-- One extra retained raw bit suffices to counterfeit every challenge
even though the physical command skips a letter. -/
def skip (x : X) := liftDrop (liftDrop x)

def Extra (U : Act) (g : X → Bool) :=
  ∀ (a : Bool) (u : List Bool) (e : Edit) (s : History) (x y : X),
    beta x = put a (prepend u (prepend (lhs e) s)) →
    beta y = put a (prepend u (prepend (rhs e) s)) →
    ∃ ask : Bool × V (weightExp u+1) → Bool,
      ask (g x, takeBits (weightExp u+1) (code (beta (U x)))) ≠
      ask (g y, takeBits (weightExp u+1) (code (beta (U y))))

theorem skip_seen (a b : Bool) : Seen skip a b := by
  refine ⟨embed (put a (put true (put b allA))),by simp,?_⟩
  simp [skip,liftDrop_law]

theorem skip_extra : Extra skip (fun x => beta x 1) := by
  intro a u e t x y hx hy
  by_cases he : beta x 1 = beta y 1
  · have ne : Separates (weightExp u+1) (beta (skip x)) (beta (skip y)) := by
      apply separates_iff.mpr
      intro eq
      have h := separates_iff.mp (checks_of_law liftDrop_law a u e t x y trivial trivial hx hy)
      rw [ref_spare hx hy, liftDrop_law,liftDrop_law,cut_succ,cut_succ _ (drop (beta y))] at h
      simp only [skip,liftDrop_law] at eq
      change drop (beta x) 0 = drop (beta y) 0 at he
      rw [he] at h
      exact h (congrArg (List.cons _) (coarsen (Nat.sub_le _ _) eq))
    obtain ⟨q,hq⟩ := ne
    exact ⟨fun z => q z.2,hq⟩
  · exact ⟨Prod.fst,he⟩

theorem extra_fails :
    Receipt skip refFee 1 ∧ Receipt skip refFee 2 ∧ Visits skip ∧
    Extra skip (fun x => beta x 1) ∧ ¬ SameAnswers skip 2 := by
  refine ⟨(receipts _).1,(receipts _).2,⟨skip_seen _ _,skip_seen _ _,skip_seen _ _⟩,
    skip_extra,fun yes => ?_⟩
  have e := (sameAnswers_iff _ _).mp yes (embed (put true (put false allA)))
  simp only [skip,liftDrop_law,beta_embed,put_zero,drop_put] at e
  exact (one (p := allA) (q := put false allA)).mpr (by decide) e

end
end D0.Condensed.Exchange
