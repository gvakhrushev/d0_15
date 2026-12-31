import D0Live
import D0Conserved

/- LabWords -/
/-! A finite challenge schedule, with one prescribed program per trial. -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

def paid : ℕ → List (List Bool)
  | 0 => [[]]
  | 1 => [[true]]
  | n+2 => (paid (n+1)).map (true :: ·) ++ (paid n).map (false :: ·)

def before : ℕ → List (List Bool)
  | 0 => []
  | n+1 => before n ++ paid (n+1)

def binary : ℕ → List (List Bool)
  | 0 => [[]]
  | n+1 => (binary n).map (true :: ·) ++ (binary n).map (false :: ·)

theorem binary_iff (n : ℕ) (u : List Bool) : u ∈ binary n ↔ u.length = n := by
  induction n generalizing u with
  | zero => simp [binary]
  | succ n ih =>
    cases u with
    | nil => simp [binary]
    | cons c u => cases c <;> simp [binary,ih]

theorem binary_count (n : ℕ) : (binary n).length = 2^n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [binary,ih,pow_succ]; omega

theorem paid_iff (n : ℕ) (u : List Bool) : u ∈ paid n ↔ weightExp u = n := by
  induction n using Nat.strong_induction_on generalizing u with
  | h n ih =>
    match n with
    | 0 =>
      simp only [paid,List.mem_singleton]
      exact ⟨fun e => by rw [e]; rfl,empty_of_zero _⟩
    | 1 =>
      simp only [paid,List.mem_singleton]
      exact ⟨fun e => by rw [e]; rfl,one_word _⟩
    | k+2 =>
      cases u with
      | nil => simp [paid,weightExp]
      | cons c u =>
        have e := ih k (by omega) u
        have p := ih (k+1) (by omega) u
        cases c <;> simp [paid,p,e,cost] <;> omega

theorem paid_count (n : ℕ) : (paid n).length = Nat.fib (n+1) := by
  induction n using Nat.strong_induction_on with
  | h n ih =>
    match n with
    | 0 => rfl
    | 1 => rfl
    | k+2 =>
      rw [paid,List.length_append,List.length_map,List.length_map,ih _ (by omega),
        ih _ (by omega),Nat.fib_add_two (n:=k+1),add_comm]

theorem before_iff (n : ℕ) (u : List Bool) :
    u ∈ before n ↔ 0 < weightExp u ∧ weightExp u ≤ n := by
  induction n with
  | zero => simp [before]; omega
  | succ n ih => rw [before,List.mem_append,ih,paid_iff]; omega

theorem before_count (n : ℕ) : (before n).length + 2 = Nat.fib (n+3) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [before,List.length_append,paid_count,Nat.fib_add_two (n:=n+2)]
    change (before n).length + Nat.fib (n+2) + 2 = Nat.fib (n+2) + Nat.fib (n+3)
    omega

def moves := [Edit.split,Edit.swap,Edit.long]

theorem moves_all (e : Edit) : e ∈ moves := by
  cases e <;> simp [moves]

abbrev Mode (k : ℕ) := Fin k
abbrev WarmInput (k : ℕ) := Mode k × List Bool
abbrev Trial (k : ℕ) := List Bool × Edit × List Bool × Mode k × Mode k

def warm (k r : ℕ) : List (WarmInput k) := List.finRange k ×ˢ binary (r+2)
def trials (k r M : ℕ) : List (Trial k) :=
  before M ×ˢ (moves ×ˢ (binary r ×ˢ (List.finRange k ×ˢ List.finRange k)))

theorem schedule (k r M : ℕ) :
    (warm k r).length = k * 2^(r+2) ∧
    (trials k r M).length = 3*k*k*2^r*(Nat.fib (M+3)-2) := by
  have n : (before M).length = Nat.fib (M+3)-2 := by have := before_count M; omega
  simp only [warm,trials,List.length_product,List.length_finRange,binary_count,n,
    show moves.length = 3 by rfl]
  exact ⟨trivial,by ring⟩

theorem in_trials {k r M : ℕ} {u t : List Bool} {e : Edit} {a b : Mode k} :
    (u,e,t,a,b) ∈ trials k r M ↔
      (0 < weightExp u ∧ weightExp u ≤ M) ∧ t.length = r := by
  simp [trials,before_iff,binary_iff,moves_all]

end D0.Condensed.Exchange.Lab

/- LabData -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

abbrev Instrument (k : ℕ) := Mode k → List Bool → ℕ → ℕ → Answer

def once {k : ℕ} (f : Instrument k) (h : ℕ) (w : WarmInput k) := f w.1 w.2 h 1

def Trial.good {k : ℕ} (f : Instrument k) (x : Trial k) :=
  let (p,e,t,i,j) := x
  f i (p ++ lhs e ++ t) (weightExp p+1) p.length ≠
    f j (p ++ rhs e ++ t) (weightExp p+1) p.length

def Calibrate {k : ℕ} (r : ℕ) (f : Instrument k) :=
  (∀ x ∈ warm k r, ∀ y ∈ warm k r, once f 1 x = once f 1 y) ∧
  (∀ x ∈ warm k r, ∀ y ∈ warm k r, prepend x.2 allA 0 = true →
    prepend y.2 allA 0 = false → once f 2 x ≠ once f 2 y) ∧
  (∀ x ∈ warm k r, ∀ y ∈ warm k r, ∀ z ∈ warm k r,
    once f 3 x = once f 3 y ∨ once f 3 x = once f 3 z ∨ once f 3 y = once f 3 z)

def Experiment {k : ℕ} (r M : ℕ) (f : Instrument k) :=
  Calibrate r f ∧ ∀ x ∈ trials k r M, Trial.good f x

instance experimentDec {k : ℕ} (r M : ℕ) (f : Instrument k) : Decidable (Experiment r M f) := by
  unfold Experiment Calibrate Trial.good
  dsimp only
  infer_instance

def verify {k : ℕ} (r M : ℕ) (f : Instrument k) : Bool := decide (Experiment r M f)

theorem recorded {k : ℕ} (r M : ℕ) (f : Instrument k) :
    verify r M f = true ↔ Experiment r M f := decide_eq_true_iff

noncomputable section

structure Setup (k : ℕ) where
  mark : X → Mode k
  load : Mode k → List Bool → X
  input : ∀ z u, beta (load z u) = prepend u allA
  mark_load : ∀ z u, mark (load z u) = z

def basic : Setup 1 where
  mark _ := 0
  load _ u := embed (prepend u allA)
  input _ _ := beta_embed _
  mark_load _ _ := Subsingleton.elim _ _

/-- All 256 choices of the archive coordinate at stage 0 of the sparse
sequence can accompany any prepared finite word and a quiet continuation. -/
theorem load_exists (z : Sheet 0) (p : List Bool) :
    ∃ x, beta x = prepend p allA ∧ archiveStageProj (stage 0) x = z := by
  let x := sample 0 z
  obtain ⟨v,e,t⟩ := write_sample (n:=0) (m:=p.length) (Nat.zero_le _)
    x (prepend p allA) (agree_zero _ _) (constant_tail _)
  exact ⟨_,t,e.trans (sample_at _ _)⟩

def actual_setup : Setup 256 where
  mark := archiveStageProj (stage 0)
  load z u := (load_exists z u).choose
  input z u := (load_exists z u).choose_spec.1
  mark_load z u := (load_exists z u).choose_spec.2

variable {k r M : ℕ} {U : Act} {d : Charge} {S : Setup k}

def measure (S : Setup k) (U : Act) (d : Charge) : Instrument k :=
  fun z p h j => ask U d h (S.load z p) (List.replicate j ())

/-- Finite lookahead is independent of the number of residual relations.
The input mode may carry information that beta alone would lose. -/
structure Access (S : Setup k) (r : ℕ) (U : Act) (d : Charge) : Prop where
  price : ∀ x y, S.mark x = S.mark y → Agree (r+2) (beta x) (beta y) → capped d x = capped d y
  read : ∀ x y, S.mark x = S.mark y → ∀ j, Agree (j+1+r) (beta x) (beta y) →
    actual U x j = actual U y j

structure Front (S : Setup k) (r : ℕ) (U : Act) (d : Charge) : Prop where
  price : ∀ x y, S.mark x = S.mark y → Agree (r+2) (beta x) (beta y) → capped d x = capped d y
  out : ∀ x y, S.mark x = S.mark y → Agree (r+2) (beta x) (beta y) → beta (U x) 0 = beta (U y) 0

theorem access_front (A : Access S r U d) : Front S r U d :=
  ⟨A.price,fun x y marker e => A.read x y marker 1 (by rw [show 1+1+r = r+2 by omega]; exact e)⟩

theorem pulse_local (A : Front S r U d) {x y : X}
    (marker : S.mark x = S.mark y) (e : Agree (r+2) (beta x) (beta y)) {h : ℕ} (le : h ≤ 3) :
    pulse U d h x = pulse U d h y := by
  have price := A.price _ _ marker e
  unfold capped at price
  have same : d x < h ↔ d y < h := by omega
  have out := A.out _ _ marker e
  rw [emitted,emitted,out,if_congr same rfl rfl]

theorem warm_match (A : Front S r U d) (x : X) :
    ∃ v ∈ warm k r, prepend v.2 allA 0 = beta x 0 ∧
      ∀ h ≤ 3, pulse U d h x = once (measure S U d) h v := by
  obtain ⟨u,s,hu,eq⟩ := get_list (beta x) (r+2)
  have e : Agree (r+2) (beta x) (prepend u allA) := by rw [eq,← hu]; exact same_front _ _ _
  refine ⟨(S.mark x,u),by simp [warm,binary_iff,hu],(e 0 (by omega)).symm,?_⟩
  intro h le
  exact pulse_local (y:=S.load (S.mark x) u) A (S.mark_load _ _).symm
    (by rw [S.input]; exact e) le

theorem warm_works (A : Front S r U d) (c : Calibrate r (measure S U d)) :
    Fused U d ∧ Apart U d ∧ PairOnly U d := by
  obtain ⟨one,two,three⟩ := c
  refine ⟨?_,?_,?_⟩
  · intro x y
    obtain ⟨v,hv,_,a⟩ := warm_match A x
    obtain ⟨w,hw,_,b⟩ := warm_match A y
    rw [a _ (by decide),b _ (by decide)]
    exact one _ hv _ hw
  · intro x y left right
    obtain ⟨v,hv,i,a⟩ := warm_match A x
    obtain ⟨w,hw,j,b⟩ := warm_match A y
    rw [a _ (by decide),b _ (by decide)]
    exact two _ hv _ hw (i.trans left) (j.trans right)
  · intro x y z
    obtain ⟨v,hv,_,a⟩ := warm_match A x
    obtain ⟨w,hw,_,b⟩ := warm_match A y
    obtain ⟨p,hp,_,d⟩ := warm_match A z
    rw [a _ le_rfl,b _ le_rfl,d _ le_rfl]
    exact three _ hv _ hw _ hp

end
end D0.Condensed.Exchange.Lab

/- LabFit -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

noncomputable section

variable {k r M : ℕ} {U : Act} {d : Charge} {S : Setup k}

def pair (S : Setup k) (n : ℕ) (x y : X) :=
  S.mark x = S.mark y ∧ Agree n (beta x) (beta y)

lemma copy_arm {p l v : List Bool} {s : History} {x : X} (S : Setup k)
    (pos : 1 ≤ l.length) (hv : v.length = r)
    (hx : beta x = prepend p (prepend l (prepend v s))) :
    pair S (p.length+1+r) x (S.load (S.mark x) (p ++ l ++ v)) := by
  refine ⟨(S.mark_load _ _).symm,?_⟩
  rw [S.input,add_prefix,add_prefix,hx]
  intro i hi
  exact agree_front p (agree_front l (same_front v s allA)) i (by omega)

theorem copied (e : Experiment r M (measure S U d)) (p : List Bool)
    (time : 0 < weightExp p ∧ weightExp p ≤ M) (j : Edit) (s : History) (x y : X)
    (hx : beta x = prepend p (prepend (lhs j) s))
    (hy : beta y = prepend p (prepend (rhs j) s)) :
    ∃ u v, pair S (p.length+1+r) x u ∧ pair S (p.length+1+r) y v ∧
      ask U d (weightExp p+1) u (List.replicate p.length ()) ≠
      ask U d (weightExp p+1) v (List.replicate p.length ()) := by
  obtain ⟨z,t,len,rfl⟩ := get_list s r
  have n := e.2 (p,j,z,S.mark x,S.mark y) (in_trials.mpr ⟨time,len⟩)
  exact ⟨_,_,copy_arm S (by cases j <;> decide) len hx,
    copy_arm S (by cases j <;> decide) len hy,n⟩

theorem first_pair (A : Front S r U d) (e : Experiment r M (measure S U d)) (le : 2 ≤ M)
    (a : Bool) (x y : X) (hx : beta x = put a (put true (put false allA)))
    (hy : beta y = put a (put false (put true allA))) :
    pulse U d (cost a+1) x ≠ pulse U d (cost a+1) y := by
  have bounds := cost_bounds a
  obtain ⟨u,v,⟨i,p⟩,⟨j,q⟩,diff⟩ := copied e [a] (by
    rw [weight_cons]; change 0 < cost a + 0 ∧ cost a + 0 ≤ M; omega) .swap allA x y hx hy
  rw [show [a].length+1+r = r+2 by simp; omega] at p q
  rw [pulse_local A i p (by omega),pulse_local A j q (by omega)]
  exact diff

theorem price_result (A : Front S r U d) (e : Experiment r M (measure S U d)) (le : 2 ≤ M) :
    Fused U d ∧ Apart U d ∧ Opens U d ∧ PairOnly U d ∧ d = refFee := by
  obtain ⟨f,a,t⟩ := warm_works A e.1
  have b : Opens U d := by
    let x := embed (put false (put true (put false allA)))
    let y := embed (put false (put false (put true allA)))
    exact ⟨x,y,by simp [x],by simp [y],first_pair A e le false _ _ (beta_embed _) (beta_embed _)⟩
  have start : Relayed U d 2 rootA rootB :=
    ⟨[()],first_pair A e le true _ _ (beta_embed _) (beta_embed _)⟩
  exact ⟨f,a,b,t,from_first f a b t start⟩

theorem prefix_program (h : ℕ) (j : ℕ) {s t : History} (e : Agree (j+1) s t) :
    source.profile (h,s) (List.replicate j ()) () =
      source.profile (h,t) (List.replicate j ()) () := by
  induction j generalizing h s t with
  | zero =>
    cases h with
    | zero => rfl
    | succ n => exact congrArg some (e 0 (by omega))
  | succ j ih =>
    cases h with
    | zero => simp [source_play,play]
    | succ h =>
      rw [List.replicate_succ]
      change source.profile (h+1-cost (s 0),drop s) (List.replicate j ()) () =
        source.profile (h+1-cost (t 0),drop t) (List.replicate j ()) ()
      rw [e 0 (by omega)]
      exact ih _ (fun k hk => e (k+1) (by omega))

theorem measured_equal (A : Access S r U refFee) {x y : X} {j : ℕ}
    (e : pair S (j+1+r) x y) (h : ℕ) :
    ask U refFee h x (List.replicate j ()) = ask U refFee h y (List.replicate j ()) := by
  apply (actual_profile U h x _).trans
  apply Eq.trans _ (actual_profile U h y _).symm
  exact prefix_program _ _ (fun i hi => A.read x y e.1 i (fun p hp => e.2 p (by omega)))

theorem pass_to_all (A : Access S r U d) (e : Experiment r M (measure S U d)) (le : 2 ≤ M) :
    Limited U d (M+1) := by
  obtain ⟨f,a,b,t,fee⟩ := price_result (access_front A) e le
  subst d
  refine ⟨f,a,b,t,?_⟩
  intro l u i s x y h hx hy
  have bounds := cost_bounds l
  have time : 0 < weightExp (l::u) ∧ weightExp (l::u) ≤ M := by
    unfold Due at h
    rw [weight_cons]
    omega
  obtain ⟨p,q,ex,ey,ne⟩ := copied e (l::u) time i s x y hx hy
  refine ⟨List.replicate (l::u).length (),?_⟩
  rw [measured_equal A ex,measured_equal A ey,Due,← add_assoc,← weight_cons]
  exact ne

theorem truth (p : List Bool) (s : History) :
    source.profile (weightExp p+1,prepend p s) (List.replicate p.length ()) () = some (s 0) := by
  induction p with
  | nil => rfl
  | cons a p ih =>
    rw [List.length_cons,List.replicate_succ,prepend,weight_cons]
    change source.profile (cost a + weightExp p+1-cost a,prepend p s) (List.replicate p.length ()) () =
      some (s 0)
    rwa [show cost a + weightExp p+1-cost a = weightExp p+1 by omega]

end
end D0.Condensed.Exchange.Lab

/- LabConclusion -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

noncomputable section

variable {k r M m : ℕ} {U : Act} {d : Charge} {S : Setup k}

theorem measured_calibration (S : Setup k) (r : ℕ)
    (f : Fused U d) (a : Apart U d) (p : PairOnly U d) : Calibrate r (measure S U d) := by
  refine ⟨fun x _ y _ => f _ _,?_,fun x _ y _ z _ => p _ _ _⟩
  intro x _ y _ hx hy
  exact a (S.load x.1 x.2) (S.load y.1 y.2) (by rw [S.input]; exact hx) (by rw [S.input]; exact hy)

theorem good_trials (S : Setup k) (L : ∀ x, beta (U x) = drop (beta x))
    (x : Trial k) : Trial.good (measure S U refFee) x := by
  obtain ⟨p,e,s,i,j⟩ := x
  have seen (z : Mode k) (l : List Bool) :
      measure S U refFee z (p++l++s) (weightExp p+1) p.length =
        some (prepend l (prepend s allA) 0) := by
    apply (archive_source_profile U L _ (S.load z _) _).trans
    rw [S.input,add_prefix,add_prefix]
    exact truth _ _
  change measure S U refFee i (p++lhs e++s) (weightExp p+1) p.length ≠
      measure S U refFee j (p++rhs e++s) (weightExp p+1) p.length
  rw [seen,seen]
  cases e <;> exact fun h => Bool.false_ne_true (Option.some.inj h).symm

theorem honest (S : Setup k) (r M : ℕ) (law : ∀ x, beta (U x) = drop (beta x)) :
    verify r M (measure S U refFee) = true := by
  obtain ⟨f,a,_,p⟩ := fixed_calibration (U:=U) ⟨law_seen law _ _,law_seen law _ _⟩
  exact (recorded _ _ _).mpr ⟨measured_calibration S r f a p,fun x _ => good_trials S law x⟩

theorem finite_iff (A : Access S r U d) (B : Width U m) (hm : 1 ≤ m) :
    verify r (2*m) (measure S U d) = true ↔
      d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  constructor
  · exact fun ok => (memory_deadline B hm).mp (pass_to_all A ((recorded _ _ _).mp ok) (by omega))
  · rintro ⟨rfl,h⟩
    exact honest _ _ _ h

/-- Failures can equally be returned to the actual tester. -/
theorem finite_reject (A : Access S r U d) (B : Width U m) (hm : 1 ≤ m)
    {h : ℕ} {x : X} {w : Commands}
    (diff : ask U d h x w ≠ target.profile (pack (h,beta x)) w ()) :
    verify r (2*m) (measure S U d) = false := by
  apply Bool.eq_false_iff.mpr
  intro pass
  exact diff (transferred ((criterion _ _).mpr ((finite_iff A B hm).mp pass)) h x w)

theorem finite_pass (A : Access S r U d) (B : Width U m) (hm : 1 ≤ m)
    (pass : verify r (2*m) (measure S U d) = true) : Passed U d :=
  (criterion _ _).mpr ((finite_iff A B hm).mp pass)

theorem all_horizons (A : Access S r U d) (B : Width U m) (hm : 1 ≤ m)
    (pass : verify r (2*m) (measure S U d) = true) (h K : ℕ) :
    (∀ x w, ask U d h x w = target.profile (pack (h,beta x)) w ()) ∧
    ((∃ (b : X → Fin K) (read : Fin K → Commands → Answer),
       ∀ x w, read (b x) w = ask U d h x w) ↔ Nat.fib (h+2) ≤ K) := by
  have p := finite_pass A B hm pass
  exact ⟨transferred p h,memory p h K⟩

theorem direct_torus (A : Access S r U d) (B : Width U m) (hm : 1 ≤ m)
    (pass : verify r (2*m) (measure S U d) = true) {h : ℕ} (hh : 5 ≤ h)
    {ε : ℝ} (he : 0 ≤ ε) (safe : 2*ε < D0.Condensed.Records.r^(h+1)) (x : X) (w : Word) (y : Torus2)
    (hw : block h w = archiveBlock h x) (near : Near ε (torusCode w) y) (cmd : Commands) :
    wordReader.profile (unpack (decoder h (tag (archiveBlock h x)) y)) cmd () =
      ask U d h x cmd :=
  metered_torus (finite_pass A B hm pass) hh he safe x w y hw near cmd

theorem honest_trace (L : ∀ x, beta (U x) = drop (beta x)) (x : X) :
    actual U x = beta x := actual_correct (correct_relay L) x

theorem honest_access (S : Setup k) (r : ℕ) (L : ∀ x, beta (U x) = drop (beta x)) :
    Access S r U refFee := by
  constructor
  · intro x y _ e
    rw [true_cap,refFee,refFee,e 0 (by omega)]
  · intro x y _ j e
    rw [honest_trace L,honest_trace L]
    exact e j (by omega)

theorem at_prefix (p : List Bool) (s : History) (j : ℕ) :
    prepend p s (p.length+j) = s j := by
  induction p with
  | nil => simp [prepend]
  | cons a p ih =>
    rw [List.length_cons,Nat.succ_add,prepend]
    exact ih

theorem honest_memory (L : ∀ x, beta (U x) = drop (beta x)) : Width U 1 := by
  have eq (a : Bool) (u : List Bool) (s p : History) : paths U a u s p ↔ p = s := by
    rw [paths_iff]
    constructor
    · rintro ⟨x,hx,v⟩
      funext j
      rw [v,honest_trace L,hx]
      exact at_prefix _ _ _
    · intro same
      subst p
      refine ⟨embed (put a (prepend u s)),beta_embed _,fun j => ?_⟩
      rw [honest_trace L,beta_embed]
      exact (at_prefix _ _ _).symm
  refine ⟨fun _ _ => 0,fun a b u v _ => ?_⟩
  funext s p
  exact propext ((eq _ _ _ _).trans (eq _ _ _ _).symm)

theorem implemented :
    Access actual_setup 0 liftDrop refFee ∧ Width liftDrop 1 ∧
    verify 0 2 (measure actual_setup liftDrop refFee) = true :=
  ⟨honest_access _ _ liftDrop_law,honest_memory liftDrop_law,honest _ _ _ liftDrop_law⟩

end
end D0.Condensed.Exchange.Lab

/- LabSharp -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

noncomputable section

variable {k r M : ℕ}

theorem local_after (n : ℕ) {s t : History} (j : ℕ) (h : Agree (j+1) s t) :
    afterB n s j = afterB n t j := by
  induction j generalizing n s t with
  | zero => simp only [after_zero,h 0 (by omega)]
  | succ j ih =>
    change drop (afterB n s) j = drop (afterB n t) j
    rw [after_drop,after_drop,h 0 (by omega)]
    exact ih _ (fun p hp => h (p+1) (by omega))

theorem delay_access (S : Setup k) (n : ℕ) :
    Access S 0 (delay n) refFee := by
  constructor
  · intro x y _ e
    rw [true_cap,refFee,refFee,e 0 (by omega)]
  · intro x y _ j e
    rw [actual_delayed,actual_delayed,tune,tune]
    cases j with
    | zero => exact e 0 (by omega)
    | succ j => exact local_after _ _ (fun p hp => e (p+1) (by omega))

theorem after_preserved (n : ℕ) (u : List Bool) (s : History) (le : weightExp u ≤ 2*n) :
    afterB n (prepend u s) = prepend u (afterB (u.foldl spend n) s) := by
  induction u generalizing n with
  | nil => rfl
  | cons a u ih =>
    rw [weight_cons] at le
    have z : n ≠ 0 := by have := cost_bounds a; omega
    have cap : weightExp u ≤ 2*spend n a := by
      cases a <;> simp [spend,cost] at le ⊢ <;> omega
    rw [prepend,← put_drop (afterB n _),after_zero,if_neg z,after_drop,
      put_zero,drop_put,ih _ cap]
    rfl

theorem late_trial (n r : ℕ) (S : Setup k) (x : Trial k)
    (trial : x ∈ trials k r (2*n+1)) :
    Trial.good (measure S (delay n) refFee) x := by
  obtain ⟨p,e,t,i,j⟩ := x
  obtain ⟨⟨pos,cap⟩,_⟩ := in_trials.mp trial
  cases p with
  | nil => exact (Nat.not_lt_zero _ pos).elim
  | cons a u =>
    have le : weightExp u ≤ 2*n := by
      rw [weight_cons] at cap
      have := cost_bounds a
      omega
    let f := u.foldl spend n
    have seen (z : Mode k) (l : List Bool) :
        measure S (delay n) refFee z ((a::u)++l++t) (weightExp (a::u)+1) (a::u).length =
          some (afterB f (prepend l (prepend t allA)) 0) := by
      apply (actual_profile (delay n) _ (S.load z _) _).trans
      rw [actual_delayed,S.input,add_prefix,add_prefix,prepend,tune,
        drop_put,put_zero,after_preserved _ _ _ le]
      exact truth (a::u) _
    change measure S (delay n) refFee i ((a::u)++lhs e++t) _ _ ≠
      measure S (delay n) refFee j ((a::u)++rhs e++t) _ _
    rw [seen,seen,after_zero,after_zero]
    cases e <;> by_cases h : f = 0 <;> simp [lhs,rhs,prepend,h]

theorem still_passes (S : Setup k) (n r : ℕ) :
    verify r (2*n+1) (measure S (delay n) refFee) = true := by
  obtain ⟨f,a,_,t,_⟩ := delay_pass n
  exact (recorded _ _ _).mpr ⟨measured_calibration S _ f a t,late_trial n r S⟩

theorem finite_lower (S : Setup k) (n : ℕ) :
    Access S 0 (delay n) refFee ∧ Width (delay n) (n+1) ∧
      verify 0 (2*n+1) (measure S (delay n) refFee) = true ∧
      verify 0 (2*n+2) (measure S (delay n) refFee) = false := by
  have a := delay_access S n
  have w := delay_width n
  refine ⟨a,w,still_passes S _ _,Bool.eq_false_iff.mpr ?_⟩
  intro ok
  rw [show 2*n+2 = 2*(n+1) by omega] at ok
  have law := ((finite_iff a w (by omega)).mp ok).2
  exact (deadline_tight n).2.2 ((all_budgets_iff _).mpr law _)

end
end D0.Condensed.Exchange.Lab

/- LabRun -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

def emit (s : History) (h j : ℕ) : Answer :=
  match h,j with
  | 0,_ => none
  | _+1,0 => some (s 0)
  | n+1,l+1 => emit (drop s) (n+1-cost (s 0)) l

def straight (k : ℕ) : Instrument k := fun _ u => emit (prepend u allA)
def crooked (k n : ℕ) : Instrument k := fun _ u => emit (tune n (prepend u allA))

theorem emit_correct (s : History) (h j : ℕ) :
    emit s h j = source.profile (h,s) (List.replicate j ()) () := by
  induction j generalizing s h with
  | zero => cases h <;> rfl
  | succ j ih =>
    cases h with
    | zero => simp [emit,source_play,play]
    | succ h =>
      rw [emit,List.replicate_succ]
      exact ih _ _

theorem straight_real {k : ℕ} (S : Setup k) : straight k = measure S liftDrop refFee := by
  funext z u h j
  rw [straight,← S.input z u,emit_correct]
  exact (archive_source_profile _ liftDrop_law _ _ _).symm

theorem crooked_real {k : ℕ} (S : Setup k) (n : ℕ) :
    crooked k n = measure S (delay n) refFee := by
  funext z u h j
  rw [crooked,← S.input z u,emit_correct,← actual_delayed]
  exact (actual_profile _ _ _ _).symm

theorem observed_three :
    verify 0 6 (straight 1) = true ∧ verify 0 5 (crooked 1 2) = true ∧
      verify 0 6 (crooked 1 2) = false := by
  rw [straight_real basic,crooked_real basic]
  exact ⟨honest _ _ _ liftDrop_law,(finite_lower basic 2).2.2⟩

/- Small evaluations in addition to the proof on all inputs. -/
#guard verify 0 6 (straight 1)
#guard verify 0 5 (crooked 1 2)
#guard !(verify 0 6 (crooked 1 2))

end D0.Condensed.Exchange.Lab

/- Lookahead -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

noncomputable section

/-- Decide the first output using two possible positions in the input.
No choice of the positions depends on the particular execution. -/
def remote (i j : ℕ) (s : History) (k : ℕ) :=
  if s (k+i) = s (k+j) then s k else !(s k)

def watch (i j : ℕ) (x : X) : X :=
  embed (put (remote i j (beta x) 1) (drop (drop (beta x))))

theorem next_watch (i j : ℕ) (x : X) (p : ℕ) :
    beta (watch i j x) (p+1) = beta x (p+1+1) := by
  rw [watch,beta_embed]
  rfl

theorem observed (i j : ℕ) (x : X) (p : ℕ) :
    actual (watch i j) x (p+1) = remote i j (beta x) (p+1) := by
  induction p generalizing x with
  | zero =>
    change drop (actual (watch i j) x) 0 = _
    rw [drop_actual,actual_zero,watch,beta_embed,put_zero]
  | succ p ih =>
    change drop (actual (watch i j) x) (p+1) = _
    rw [drop_actual,ih]
    simp only [remote,Nat.succ_add,next_watch,Nat.add_succ]

theorem consistent_mode (i j : ℕ) : Width (watch i j) 1 := by
  have e (a : Bool) (u : List Bool) (s p : History) :
      paths (watch i j) a u s p ↔ p = remote i j s := by
    rw [paths_iff]
    have key (z : X) (h : beta z = put a (prepend u s)) (k : ℕ) :
        actual (watch i j) z (u.length+k+1) = remote i j s k := by
      rw [observed,remote,h,Nat.succ_add,Nat.succ_add]
      simp only [put,Nat.add_assoc,at_prefix,remote]
    constructor
    · rintro ⟨z,hz,eq⟩
      exact funext (fun k => (eq k).trans (key z hz k))
    · intro eq
      subst p
      exact ⟨embed (put a (prepend u s)),beta_embed _,fun k => (key _ (beta_embed _) k).symm⟩
  refine ⟨fun _ _ => 0,fun a b u v _ => ?_⟩
  funext s p
  exact propext ((e a u s p).trans (e b v s p).symm)

theorem stable_watch {k : ℕ} (S : Setup k) (i j : ℕ) :
    Access S (max i j) (watch i j) refFee := by
  constructor
  · intro x y _ e
    rw [true_cap,refFee,refFee,e 0 (by omega)]
  · intro x y _ n h
    cases n with
    | zero => exact h 0 (by omega)
    | succ n =>
      rw [observed,observed,remote,remote,h (n+1+i) (by omega),h (n+1+j) (by omega),
        h (n+1) (by omega)]

theorem continuous_watch (i j : ℕ) : Continuous (watch i j) := by
  apply continuous_embed.comp
  apply continuous_pi
  intro p
  cases p with
  | zero =>
    have h : IsLocallyConstant (fun s => remote i j s 1) := by
      apply local_of_prefix (max i j + 2)
      intro s t e
      rw [remote,remote,e (1+i) (by omega),e (1+j) (by omega),e 1 (by omega)]
    exact h.continuous.comp continuous_beta
  | succ n => exact (letter (n+1+1)).continuous_eval

theorem repeated_columns (S : Set X) (fin : S.Finite) (n : ℕ) :
    ∃ i j : ℕ, i ≠ j ∧ ∀ x ∈ S, ∀ p < n, beta x (p+1+i) = beta x (p+1+j) := by
  letI := fin.fintype
  let col : ℕ → (↥S → Fin n → Bool) := fun i x p => beta x.val (p.val+1+i)
  obtain ⟨i,j,ne,e⟩ := Finite.exists_ne_map_eq_of_infinite col
  exact ⟨i,j,ne,fun x hx p hp => congrFun (congrFun e ⟨x,hx⟩) ⟨p,hp⟩⟩

theorem probe_failure {i j : ℕ} (ne : i ≠ j) :
    ∃ x, pulse (watch i j) refFee 2 x ≠ source.profile (2,beta x) [()] () := by
  let s : History := fun k => decide (k ≠ 1+j)
  have a : s 0 = true := by simp [s]; omega
  have change : s (1+i) ≠ s (1+j) := by simp [s,ne]
  refine ⟨embed s,?_⟩
  have due : refFee (embed s) < 2 := by simp [refFee,a,cost]
  rw [active due,watch,beta_embed,beta_embed,put_zero,remote,if_neg change]
  change some (!(s 1)) ≠ observe (2-cost (s 0),drop s)
  rw [a]
  exact fun h => Bool.not_ne_self _ (Option.some.inj h)

theorem no_radius (S : Set X) (fin : S.Finite) (n : ℕ) :
    ∃ U : Act, Continuous U ∧ Width U 1 ∧ (∃ r, Access basic r U refFee) ∧
      (∀ x ∈ S, ∀ h, ∀ w : Commands, w.length ≤ n →
        ask U refFee h x w = source.profile (h,beta x) w ()) ∧
      ∃ x, pulse U refFee 2 x ≠ source.profile (2,beta x) [()] () := by
  obtain ⟨i,j,ne,hit⟩ := repeated_columns S fin n
  refine ⟨watch i j,continuous_watch i j,consistent_mode i j,⟨_,stable_watch _ _ _⟩,?_,
    probe_failure ne⟩
  intro x hx h w le
  have e : Agree (w.length+1) (actual (watch i j) x) (beta x) := by
    intro p hp
    cases p with
    | zero => rfl
    | succ p => rw [observed,remote,if_pos (hit _ hx p (by omega))]
  have rep : List.replicate w.length () = w := by
    clear le e
    induction w with
    | nil => rfl
    | cons a v ih => cases a; rw [List.length_cons,List.replicate_succ,ih]
  apply (actual_profile _ _ _ _).trans
  exact rep ▸ (show source.profile (h,actual (watch i j) x) (List.replicate w.length ()) () =
    source.profile (h,beta x) (List.replicate w.length ()) () from prefix_program h w.length e)

end
end D0.Condensed.Exchange.Lab

/- PriceDepth -/
namespace D0.Condensed.Exchange.Lab
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Function

noncomputable section

def surcharge (i j : ℕ) (x : X) :=
  if beta x (1+i) = beta x (1+j) then refFee x else 3

theorem smooth_surcharge (i j : ℕ) : Continuous (surcharge i j) := by
  have h : IsLocallyConstant (fun s : History => if s (1+i) = s (1+j) then cost (s 0) else 3) := by
    apply local_of_prefix (max i j + 2)
    intro s t e
    rw [e (1+i) (by omega),e (1+j) (by omega),e 0 (by omega)]
  exact h.continuous.comp continuous_beta

theorem bounded_surcharge (i j : ℕ) : Access basic (max i j) liftDrop (surcharge i j) := by
  refine ⟨?_,(honest_access basic _ liftDrop_law).read⟩
  intro x y _ e
  simp only [capped,surcharge,refFee,e (1+i) (by omega),e (1+j) (by omega),e 0 (by omega)]

theorem same_cost_run (i j : ℕ) (x : X) (h : ℕ) (w : Commands)
    (same : ∀ p < w.length, beta x (p+1+i) = beta x (p+1+j)) :
    ask liftDrop (surcharge i j) h x w = ask liftDrop refFee h x w := by
  induction w generalizing x h with
  | nil => rfl
  | cons a w ih =>
    cases a
    cases h with
    | zero => rw [empty,empty]
    | succ h =>
      have e : surcharge i j x = refFee x := if_pos (same 0 (by simp))
      rw [Live.advance,Live.advance,e]
      apply ih
      intro p hp
      rw [liftDrop_law]
      change beta x (p+1+i+1) = beta x (p+1+j+1)
      rw [show p+1+i+1 = p+1+1+i by omega,show p+1+j+1 = p+1+1+j by omega]
      exact same (p+1) (by simpa using hp)

/-- Even with the exact shift, no finite list of queries certifies the
price when its own (finite) observation radius is unknown. -/
theorem no_price_radius (S : Set X) (fin : S.Finite) (n : ℕ) :
    ∃ d : Charge, Continuous d ∧ Width liftDrop 1 ∧ (∃ r, Access basic r liftDrop d) ∧
      (∀ x ∈ S, ∀ h, ∀ w : Commands, w.length ≤ n →
        ask liftDrop d h x w = source.profile (h,beta x) w ()) ∧
      ∃ x, pulse liftDrop d 2 x ≠ source.profile (2,beta x) [()] () := by
  obtain ⟨i,j,ne,hit⟩ := repeated_columns S fin n
  refine ⟨surcharge i j,smooth_surcharge i j,honest_memory liftDrop_law,⟨_,bounded_surcharge _ _⟩,?_,?_⟩
  · intro x hx h w le
    rw [same_cost_run i j x h w (fun p hp => hit x hx p (hp.trans_le le))]
    exact archive_source_profile _ liftDrop_law _ _ _
  · let s : History := fun k => decide (k ≠ 1+j)
    have a : s 0 = true := by simp [s]; omega
    have change : s (1+i) ≠ s (1+j) := by simp [s,ne]
    have high : 2 ≤ surcharge i j (embed s) := by simp [surcharge,change]
    refine ⟨embed s,?_⟩
    rw [Live.silent high,beta_embed]
    change none ≠ observe (2-cost (s 0),drop s)
    rw [a]
    exact nofun

theorem undercount {k : ℕ} (S : Setup k) (n : ℕ) :
    Access S 0 (delay n) refFee ∧ ¬ Width (delay n) n ∧
    verify 0 (2*n) (measure S (delay n) refFee) = true ∧
    ¬ (∀ x, beta (delay n x) = drop (beta x)) := by
  refine ⟨delay_access _ _,fun w => ?_,?_,fun law => ?_⟩
  · have le := width_exact n w
    omega
  · obtain ⟨c,t⟩ := (recorded _ _ _).mp (still_passes S n 0)
    refine (recorded _ _ _).mpr ⟨c,?_⟩
    rintro ⟨p,e,s,i,j⟩ h
    obtain ⟨⟨pos,le⟩,l⟩ := in_trials.mp h
    exact t _ (in_trials.mpr ⟨⟨pos,by omega⟩,l⟩)
  · exact (deadline_tight n).2.2 ((all_budgets_iff _).mpr law _)

end
end D0.Condensed.Exchange.Lab
