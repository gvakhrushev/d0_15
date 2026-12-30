import D0Lab

/- Ports -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

/- The state diagram and read radius govern ONE call to U, not the infinite
stream of replies to repeated calls. Later marks can change arbitrarily. -/

abbrev Window (s : ℕ) := Fin s → Bool
def front (n : ℕ) (x : History) : Window n := fun i => x i.val

structure Board (k m : ℕ) where
  init : Mode k → Bool → Fin m
  next : Mode k → Fin m → Bool → Fin m

abbrev Visit (k : ℕ) := Mode k × Bool × List Bool
def word {k : ℕ} (v : Visit k) := v.2.1 :: v.2.2
def depth {k : ℕ} (v : Visit k) := v.2.2.length
def path {k m : ℕ} (C : Board k m) (v : Visit k) :=
  v.2.2.foldl (C.next v.1) (C.init v.1 v.2.1)

structure Gates (k m r : ℕ) where
  signal : Mode k → Fin m → Window (r+1) → Bool
  fee : Mode k → Window (r+2) → Fin 4

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

def wired (C : Board k m) (G : Gates k m r) (v : Visit k) (s : History) : Bool :=
  G.signal v.1 (path C v) (front (r+1) s)

noncomputable section

structure Runs (S : Setup k) (C : Board k m) (G : Gates k m r) (U : Act) (d : Charge) : Prop where
  charge : ∀ x, capped d x = (G.fee (S.mark x) (front (r+2) (beta x))).val
  localOutput : ∀ x a u s, beta x = put a (prepend u s) →
    beta (U x) (List.length u) = wired C G (S.mark x,a,u) s

theorem front_eq {n : ℕ} {s t : History} (e : Agree n s t) : front n s = front n t :=
  funext fun i => e i i.isLt

theorem first_gate (one : Runs S C G U d) : Front S r U d := by
  constructor
  · intro x y z h
    rw [one.charge,one.charge,z,front_eq h]
  · intro x y z h
    have later : Agree (r+1) (drop (beta x)) (drop (beta y)) :=
      fun i hi => h (i+1) (by omega)
    have key (x : X) : beta (U x) 0 =
        wired C G (S.mark x,beta x 0,[]) (drop (beta x)) :=
      one.localOutput x _ [] _ (put_drop _).symm
    rw [key,key,z,h 0 (by omega),wired,wired,front_eq later]

def Early (U : Act) (n : ℕ) := ∀ x, Agree n (beta (U x)) (drop (beta x))

/-- If a discrepancy is first possible at index n in a single call,
the same symbol has to emerge in the stream after n+1 calls. -/
theorem trace_short {n : ℕ} (prior : Early U n) (x : X) :
    Agree (n+1) (actual U x) (beta x) := by
  intro j hj
  induction j generalizing x with
  | zero => rfl
  | succ j ih =>
    change drop (actual U x) j = _
    rw [drop_actual,ih _ (by omega)]
    exact prior x _ (by omega)

theorem factor (u : List Bool) (s t : History)
    (e : Agree u.length t (prepend u s)) :
    ∃ v, t = prepend u v ∧ v 0 = t u.length := by
  induction u generalizing t with
  | nil => exact ⟨t,rfl,rfl⟩
  | cons a u ih =>
    have h : Agree u.length (drop t) (prepend u s) := fun j hj =>
      e (j+1) (by simpa using hj)
    obtain ⟨v,f,g⟩ := ih _ h
    have start : t 0 = a := e 0 (by simp)
    exact ⟨v,by rw [prepend,← put_drop t,start,f],g⟩

theorem traced {z : Mode k} {a : Bool} {u : List Bool} (R : Runs S C G U d)
    (prior : Early U u.length) (x : X) (hx : S.mark x = z) (s : History)
    (h : beta x = put a (prepend u s)) :
    ∃ v, actual U x = prepend (a::u) v ∧ v 0 = wired C G (z,a,u) s := by
  have e : beta x = prepend (a::u) s := h
  obtain ⟨v,cut,head⟩ := factor (a::u) s (actual U x) (by rw [← e]; exact trace_short prior x)
  refine ⟨v,cut,head.trans ?_⟩
  change drop (actual U x) u.length = _
  rw [drop_actual,trace_short prior (U x) _ (by omega),R.localOutput _ _ _ _ h,hx]

end

end D0.Condensed.Exchange.Wire

/- Warming -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}


def Spread (f : Instrument k) (r : ℕ) (a : Bool) :=
  ∃ x ∈ warm k r, ∃ y ∈ warm k r,
    prepend x.2 allA 0 = a ∧ prepend y.2 allA 0 = a ∧
      once f (cost a+1) x ≠ once f (cost a+1) y

def Warm (f : Instrument k) (r : ℕ) :=
  Calibrate r f ∧ Spread f r true ∧ Spread f r false

noncomputable section

def Revealed (U : Act) (d : Charge) (a : Bool) :=
  ∃ x y, beta x 0 = a ∧ beta y 0 = a ∧ pulse U d (cost a+1) x ≠ pulse U d (cost a+1) y

theorem reveal {a : Bool} (h : Spread (measure S U d) r a) : Revealed U d a := by
  obtain ⟨x,_,y,_,hx,hy,ne⟩ := h
  exact ⟨S.load x.1 x.2,S.load y.1 y.2,by rw [S.input]; exact hx,by rw [S.input]; exact hy,ne⟩

theorem warming (A : Front S r U d) (w : Warm (measure S U d) r) : d = refFee := by
  obtain ⟨f,a,t⟩ := warm_works A w.1
  obtain ⟨u,v,hu,hv,ne⟩ := reveal w.2.1
  obtain ⟨b,c,hb,hc,diff⟩ := reveal w.2.2
  change pulse U d 2 u ≠ pulse U d 2 v at ne
  change pulse U d 3 b ≠ pulse U d 3 c at diff
  have lo (x : X) (hx : beta x 0 = false) : 2 ≤ d x := by
    have uniq (z : X) (hz : beta z 0 = false) : pulse U d 2 x = pulse U d 2 z :=
      only_three ne (a _ _ hu hx) (a _ _ hv hx) (a _ _ hu hz) (a _ _ hv hz)
    by_contra! early
    have locked (z : X) (hz : beta z 0 = false) : pulse U d 3 z = pulse U d 2 x := by
      have e := (uniq z hz).symm
      rw [active early,emitted] at e
      split at e
      · rw [active (by omega : d z < 3),active early,e]
      · contradiction
    exact diff ((locked _ hb).trans (locked _ hc).symm)
  have pay (x : X) (hx : beta x 0 = true) : d x = 1 := by
    have := positive f a x
    by_contra! wrong
    exact a _ _ hx hb ((Live.silent (by omega : 2 ≤ d x)).trans (Live.silent (lo b hb)).symm)
  have l := pay _ hu
  have z := pay _ hv
  rw [active (by omega : d u < 2),active (by omega : d v < 2)] at ne
  funext x
  cases hx : beta x 0 with
  | true => rw [pay _ hx,refFee,hx]; rfl
  | false =>
    have min := lo x hx
    rw [refFee,hx]
    change d x = 2
    by_contra! wrong
    have e := t u v x
    rw [active (by omega : d u < 3),active (by omega : d v < 3),
      Live.silent (by omega : 3 ≤ d x)] at e
    exact ne (e.resolve_right (by simp))

theorem warm_ok (S : Setup k) (r : ℕ) (law : ∀ x, beta (U x) = drop (beta x)) :
    Warm (measure S U refFee) r := by
  obtain ⟨f,a,_,t⟩ := fixed_calibration (U:=U) ⟨law_seen law _ _,law_seen law _ _⟩
  have each (c : Bool) : Spread (measure S U refFee) r c := by
    let x := embed (put c (put true allA))
    let y := embed (put c (put false allA))
    have home := access_front (honest_access S r law)
    obtain ⟨u,hu,i,p⟩ := warm_match home x
    obtain ⟨v,hv,j,q⟩ := warm_match home y
    have le := cost_bounds c
    refine ⟨u,hu,v,hv,i.trans (by simp [x]),j.trans (by simp [y]),?_⟩
    rw [← p _ (by omega),← q _ (by omega)]
    simp [emitted,law,x,y,refFee]
  exact ⟨measured_calibration S _ f a t,each _,each _⟩

end

end D0.Condensed.Exchange.Wire

/- TrialSet -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

def pivot (r : ℕ) (b : Bool) := b :: List.replicate r true
def windows (r : ℕ) := (binary (r+1)).erase (pivot r false)
def other (r : ℕ) (w : List Bool) := pivot r (!(prepend w allA 0))

/-- Every comparison just interchanges two portions of the same stock. -/
def swapOK (f : Instrument k) (z : Mode k) (p x y : List Bool) :=
  f z (p ++ (x++y)) (weightExp p+1) p.length ≠
    f z (p ++ (y++x)) (weightExp p+1) p.length

def AtVisit (f : Instrument k) (r : ℕ) (v : Visit k) :=
  (∀ w ∈ windows r, swapOK f v.1 (word v) w (other r w)) ∧
    swapOK f v.1 (word v ++ [true]) [true] [false]

def Report (f : Instrument k) (r : ℕ) (L : List (Visit k)) :=
  Warm f r ∧ ∀ v ∈ L, AtVisit f r v

instance decideReport (f : Instrument k) (r : ℕ) (L : List (Visit k)) :
    Decidable (Report f r L) := by
  unfold Report Warm Spread AtVisit swapOK Calibrate
  infer_instance

def check (f : Instrument k) (r : ℕ) (L : List (Visit k)) := decide (Report f r L)

theorem stock_same (p x y : List Bool) :
    List.Perm (p ++ (x++y)) (p ++ (y++x)) ∧
    weightExp (p ++ (x++y)) = weightExp (p ++ (y++x)) := by
  refine ⟨List.Perm.append_left _ List.perm_append_comm,?_⟩
  simp only [add_weight]
  omega

theorem pivot_length (r : ℕ) (b : Bool) : (pivot r b).length = r+1 := by simp [pivot]

theorem test_count (r : ℕ) (L : List (Visit k)) :
    L.length*((windows r).length+1) = L.length*2^(r+1) := by
  have mem := (binary_iff _ _).mpr (pivot_length r false)
  have pos : 0 < 2^(r+1) := by positivity
  rw [windows,List.length_erase_of_mem mem,binary_count,Nat.sub_add_cancel pos]

end D0.Condensed.Exchange.Wire

/- Shots -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

noncomputable section

/-- An actual preparation can be different at each run, even at each
budget. Its mode and the indicated finite prefix are the only input checks. -/
def Shots (S : Setup k) (U : Act) (d : Charge) (f : Instrument k) :=
  ∀ z w h j, ∃ x t, S.mark x = z ∧ beta x = prepend w t ∧
    f z w h j = ask U d h x (List.replicate j ())

theorem standard (S : Setup k) (U : Act) (d : Charge) : Shots S U d (measure S U d) :=
  fun z w _ _ => ⟨S.load z w,allA,S.mark_load _ _,S.input _ _,rfl⟩

variable {f g : Instrument k}

theorem once_same (A : Front S r U d) (sh : Shots S U d f)
    (w : WarmInput k) (hw : w ∈ warm k r) (h : ℕ) (le : h ≤ 3) :
    once f h w = once (measure S U d) h w := by
  obtain ⟨x,t,hx,raw,e⟩ := sh w.1 w.2 h 1
  have len : w.2.length = r+2 := by
    obtain ⟨z,w⟩ := w
    exact (binary_iff _ _).mp (List.mem_product.mp hw).2
  refine e.trans (pulse_local (y:=S.load w.1 w.2) A (hx.trans (S.mark_load _ _).symm) ?_ le)
  rw [S.input,raw,← len]
  exact same_front _ _ _

theorem warm_transfer
    (same : ∀ w ∈ warm k r, ∀ h ≤ 3, once f h w = once g h w)
    (e : Warm f r) : Warm g r := by
  have move (a : Bool) (q : Spread f r a) : Spread g r a := by
    obtain ⟨x,hx,y,hy,c,t,h⟩ := q
    have := cost_bounds a
    exact ⟨x,hx,y,hy,c,t,by rw [← same _ hx _ (by omega),← same _ hy _ (by omega)]; exact h⟩
  obtain ⟨⟨one,two,three⟩,a,b⟩ := e
  refine ⟨⟨?_,?_,?_⟩,move _ a,move _ b⟩
  · intro x hx y hy
    rw [← same _ hx _ (by decide),← same _ hy _ (by decide)]
    exact one _ hx _ hy
  · intro x hx y hy
    rw [← same _ hx _ (by decide),← same _ hy _ (by decide)]
    exact two _ hx _ hy
  · intro x hx y hy z hz
    rw [← same _ hx _ le_rfl,← same _ hy _ le_rfl,← same _ hz _ le_rfl]
    exact three _ hx _ hy _ hz

theorem good_shots (sh : Shots S U refFee f) (law : ∀ x, beta (U x) = drop (beta x))
    (L : List (Visit k)) (r : ℕ) : check f r L = true := by
  have same := once_same (access_front (honest_access S r law)) sh
  have fair := warm_transfer (fun w h n hn => (same w h n hn).symm) (warm_ok S r law)
  have key (z : Mode k) (p x y : List Bool) (ne : prepend x allA 0 ≠ prepend y allA 0)
      (hx : 1 ≤ x.length) (hy : 1 ≤ y.length) : swapOK f z p x y := by
    have arm (l v : List Bool) (h : 1 ≤ l.length) :
        f z (p ++ (l ++ v)) (weightExp p+1) p.length = some (prepend l allA 0) := by
      obtain ⟨w,t,_,hw,eq⟩ := sh z (p++(l++v)) (weightExp p+1) p.length
      apply eq.trans
      apply (archive_source_profile U law _ w _).trans
      rw [hw,add_prefix,add_prefix]
      exact (truth _ _).trans (congrArg some (same_front _ _ _ 0 h))
    rw [swapOK,arm _ _ hx,arm _ _ hy]
    exact fun h => ne (Option.some.inj h)
  refine decide_eq_true ⟨fair,fun v _ => ⟨?_,key _ _ _ _ (by decide) (by decide) (by decide)⟩⟩
  intro w hw
  have len := (binary_iff (r+1) w).mp (List.erase_subset hw)
  exact key _ _ _ _ (Bool.not_ne_self _).symm (by omega) (by rw [other,pivot_length]; omega)

end

end D0.Condensed.Exchange.Wire

/- Contrast -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k} {f : Instrument k}

noncomputable section

def out (C : Board k m) (G : Gates k m r) (v : Visit k) (w : List Bool) :=
  wired C G v (prepend w allA)

theorem outgoing (R : Runs S C G U refFee) (sh : Shots S U refFee f)
    (v : Visit k) (prior : Early U (depth v))
    (w l : List Bool) (len : w.length = r+1) :
    f v.1 (word v ++ (w++l)) (weightExp (word v)+1) (word v).length =
      some (out C G v w) := by
  rcases v with ⟨z,a,u⟩
  obtain ⟨x,t,m,raw,eq⟩ := sh z ((a::u) ++ (w++l)) (weightExp (a::u)+1) (a::u).length
  apply eq.trans
  rw [add_prefix,add_prefix,prepend] at raw
  obtain ⟨s,h,e⟩ := traced R prior x m _ raw
  have same : front (r+1) (prepend w (prepend l t)) = front (r+1) (prepend w allA) :=
    front_eq (by rw [← len]; exact same_front _ _ _)
  apply (actual_profile U (weightExp (a::u)+1) x _).trans
  rw [h]
  apply (truth _ _).trans
  rw [e,out,wired,wired,same]

theorem opposite (R : Runs S C G U refFee) (sh : Shots S U refFee f)
    (v : Visit k) (prior : Early U (depth v))
    (e : AtVisit f r v)
    (w : List Bool) (len : w.length = r+1) (ne : w ≠ pivot r false) :
    out C G v w ≠ out C G v (other r w) := by
  have h := e.1 w ((List.mem_erase_of_ne ne).mpr ((binary_iff _ _).mpr len))
  unfold swapOK at h
  rw [outgoing R sh v prior w _ len,outgoing R sh v prior (other r w) w (pivot_length r _)] at h
  exact fun eq => h (congrArg some eq)

theorem pivots_apart (R : Runs S C G U refFee) (sh : Shots S U refFee f)
    (v : Visit k) (prior : Early U (depth v))
    (e : AtVisit f r v) :
    out C G v (pivot r true) ≠ out C G v (pivot r false) :=
  opposite R sh v prior e (pivot r true) (pivot_length _ _) (by simp [pivot])

theorem two_options (R : Runs S C G U refFee) (sh : Shots S U refFee f)
    (v : Visit k) (prior : Early U (depth v))
    (e : AtVisit f r v) (s : History) :
    wired C G v s = out C G v (pivot r (s 0)) := by
  obtain ⟨w,t,len,h⟩ := get_list s (r+1)
  have same : Agree (r+1) s (prepend w allA) := by rw [h,← len]; exact same_front _ _ _
  have first := same 0 (by omega)
  have eq : wired C G v s = out C G v w := by rw [out,wired,wired,front_eq same]
  rw [eq,first]
  by_cases f : w = pivot r false
  · subst w
    rfl
  have ne := opposite R sh v prior e w len f
  have split := pivots_apart R sh v prior e
  unfold other at ne
  have unique : ∀ a b c : Bool, a ≠ c → b ≠ c → a = b := by decide
  cases b : prepend w allA 0 <;> rw [b] at ne
  · exact unique _ _ _ ne split.symm
  · exact unique _ _ _ ne split

end

end D0.Condensed.Exchange.Wire

/- Direction -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k} {f : Instrument k}

noncomputable section

theorem blocked (p : List Bool) (s : History) (h : s 0 = false) :
    source.profile (weightExp p+2,prepend p s) (List.replicate (p.length+1) ()) () = none := by
  induction p with
  | nil =>
    change observe (2-cost (s 0),drop s) = none
    rw [h]
    rfl
  | cons a p ih =>
    rw [List.length_cons,List.replicate_succ,weight_cons,prepend]
    change source.profile (cost a + weightExp p + 2 - cost a,prepend p s)
      (List.replicate (p.length+1) ()) () = none
    rwa [show cost a + weightExp p + 2 - cost a = weightExp p+2 by omega]

theorem silence (R : Runs S C G U refFee) (sh : Shots S U refFee f)
    (v : Visit k) (prior : Early U (depth v))
    (e : AtVisit f r v)
    (inverted : out C G v (pivot r true) = false) (l : List Bool) :
    f v.1 ((word v ++ [true]) ++ l)
      (weightExp (word v ++ [true])+1) (word v ++ [true]).length = none := by
  rcases v with ⟨z,a,u⟩
  obtain ⟨x,t,m,raw,eq⟩ := sh z (((a::u) ++ [true]) ++ l)
    (weightExp ((a::u)++[true])+1) ((a::u)++[true]).length
  apply eq.trans
  rw [add_prefix,add_prefix,prepend] at raw
  obtain ⟨s,h,hs⟩ := traced R prior x m _ raw
  have head : s 0 = false := hs.trans ((two_options R sh _ prior e _).trans inverted)
  apply (actual_profile U (weightExp ((a::u) ++ [true])+1) x _).trans
  rw [h,add_weight,show weightExp [true] = 1 by rfl]
  change source.profile (weightExp (a::u)+2,prepend (a::u) s)
    (List.replicate ((a::u)++[true]).length ()) () = none
  rw [List.length_append]
  exact blocked _ _ head

theorem forced_at (R : Runs S C G U refFee) (sh : Shots S U refFee f)
    (v : Visit k) (prior : Early U (depth v))
    (e : AtVisit f r v) (s : History) :
    wired C G v s = s 0 := by
  have a : out C G v (pivot r true) = true := by
    apply Bool.eq_true_of_not_eq_false
    intro bad
    exact e.2 ((silence R sh v prior e bad _).trans (silence R sh v prior e bad _).symm)
  have b := pivots_apart R sh v prior e
  rw [a] at b
  rw [two_options R sh v prior e]
  cases s 0
  · exact Bool.eq_false_of_not_eq_true b.symm
  · exact a

end

end D0.Condensed.Exchange.Wire

/- Reach -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k} {f : Instrument k}

variable {L : List (Visit k)}

def hits (C : Board k m) (L : List (Visit k)) (z : Mode k) (q : Fin m) (n : ℕ) :=
  ∃ v ∈ L, v.1 = z ∧ path C v = q ∧ depth v ≤ n

/-- The certificate uses initial states and successors of the submitted
visits only. Neither the output table nor the prices occur in it. -/
def Covers (C : Board k m) (L : List (Visit k)) :=
  (∀ z ∈ List.finRange k, ∀ a ∈ [true,false], hits C L z (C.init z a) 0) ∧
    (∀ v ∈ L, ∀ b ∈ [true,false],
      hits C L v.1 (C.next v.1 (path C v) b) (depth v+1))

instance decideCover (C : Board k m) (L : List (Visit k)) : Decidable (Covers C L) := by
  unfold Covers hits
  infer_instance

def judge (C : Board k m) (r : ℕ) (L : List (Visit k)) (f : Instrument k) :=
  decide (Covers C L) && check f r L

theorem cover_all (H : Covers C L) (z : Mode k) (a : Bool) (u : List Bool) :
    hits C L z (path C (z,a,u)) u.length := by
  have walk (q : Fin m) (n : ℕ) (h : hits C L z q n) (t : List Bool) :
      hits C L z (t.foldl (C.next z) q) (n+t.length) := by
    induction t generalizing q n with
    | nil => exact h
    | cons b t ih =>
      obtain ⟨v,hv,hz,he,le⟩ := h
      obtain ⟨w,hw,mz,mq,lt⟩ := H.2 v hv b (by cases b <;> simp)
      rw [List.foldl_cons,List.length_cons,show n+(t.length+1)=n+1+t.length by omega]
      refine ih _ _ ⟨w,hw,mz.trans hz,?_,by omega⟩
      rw [mq,hz,he]
  have start := H.1 z (by simp) a (by cases a <;> simp)
  simpa only [zero_add] using walk _ _ start u

theorem sufficient (H : ∀ z a u, hits C L z (path C (z,a,u)) u.length) :
    Covers C L := by
  refine ⟨fun z _ a _ => H z a [],?_⟩
  rintro ⟨z,a,u⟩ _ b _
  have t := H z a (u++[b])
  rw [path,List.foldl_append,List.length_append] at t
  exact t

noncomputable section

theorem success (R : Runs S C G U refFee) (sh : Shots S U refFee f) (H : Covers C L)
    (ok : ∀ v ∈ L, AtVisit f r v) :
    ∀ x, beta (U x) = drop (beta x) := by
  have all (n : ℕ) (x : X) : beta (U x) n = drop (beta x) n := by
    induction n using Nat.strong_induction_on generalizing x with
    | h n ih =>
      obtain ⟨u,s,len,e⟩ := get_list (drop (beta x)) n
      let a := beta x 0
      have raw : beta x = put a (prepend u s) := by rw [← e]; exact (put_drop _).symm
      obtain ⟨v,hv,mz,st,le⟩ := cover_all H (S.mark x) a u
      have prev : Early U (depth v) := fun y j hj => ih j (by omega) y
      have gate := forced_at R sh v prev (ok _ hv) s
      have same : wired C G v s = wired C G (S.mark x,a,u) s := by
        rw [wired,wired,mz,st]
      rw [← len,R.localOutput _ _ _ _ raw,← same,gate,e]
      simpa using (at_prefix u s 0).symm
  exact fun x => funext fun i => all i x

theorem authentic_iff (R : Runs S C G U d) (sh : Shots S U d f) (H : Covers C L) :
    check f r L = true ↔ d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  constructor
  · intro pass
    have report := of_decide_eq_true (show decide (Report f r L) = true from pass)
    have pay := warming (first_gate R) (warm_transfer (once_same (first_gate R) sh) report.1)
    subst d
    exact ⟨rfl,success R sh H report.2⟩
  · rintro ⟨rfl,h⟩
    exact good_shots sh h _ _

theorem diagram_iff (R : Runs S C G U d) (H : Covers C L) :
    check (measure S U d) r L = true ↔
      d = refFee ∧ ∀ x, beta (U x) = drop (beta x) :=
  authentic_iff R (standard _ _ _) H

theorem checked (R : Runs S C G U d) (sh : Shots S U d f)
    (pass : judge C r L f = true) : Passed U d := by
  obtain ⟨h,t⟩ := Bool.and_eq_true_iff.mp pass
  exact (criterion U d).mpr ((authentic_iff R sh (of_decide_eq_true h)).mp t)

end
end D0.Condensed.Exchange.Wire

/- Short -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

noncomputable section
open scoped Classical

def rankCost (a : Bool) (u : List Bool) := 2*u.length+cost a

def Short (C : Board k m) (z : Mode k) (a : Bool) (u : List Bool) :=
  ∀ b v, path C (z,b,v) = path C (z,a,u) → rankCost a u ≤ rankCost b v

theorem simplest (C : Board k m) (z : Mode k) (q : Fin m)
    (known : ∃ a u, path C (z,a,u) = q) :
    ∃ a u, path C (z,a,u) = q ∧ Short C z a u := by
  let choices (n : ℕ) := ∃ a u, path C (z,a,u) = q ∧ rankCost a u = n
  have ex : ∃ n, choices n := by
    obtain ⟨a,u,e⟩ := known
    exact ⟨_,a,u,e,rfl⟩
  obtain ⟨a,u,h,e⟩ := Nat.find_spec ex
  refine ⟨a,u,h,fun b v eq => ?_⟩
  rw [e]
  exact Nat.find_min' ex ⟨b,v,eq.trans h,rfl⟩

theorem simple_cost {z : Mode k} {a : Bool} {u : List Bool} (low : Short C z a u) :
    weightExp (a::u) < 2*m := by
  let f : Fin (u.length+1) → Fin m := fun i => path C (z,a,u.take i.val)
  have splice (b : Bool) (v : List Bool) (i : Fin (u.length+1))
      (e : path C (z,b,v) = f i) :
      2*i.val + cost a ≤ 2*v.length + cost b := by
    have eq : path C (z,b,v ++ u.drop i.val) = path C (z,a,u) := by
      change path C (z,b,v) = path C (z,a,u.take i.val) at e
      simp only [path] at e ⊢
      rw [List.foldl_append,e,← List.foldl_append,List.take_append_drop]
    have h := low b _ eq
    rw [rankCost,rankCost,List.length_append,List.length_drop] at h
    omega
  have inj : Injective f := by
    intro i j e
    have h := splice a (u.take i.val) j e
    have g := splice a (u.take j.val) i e.symm
    rw [List.length_take] at h g
    exact Fin.ext (by omega)
  have hi := upper_weight u
  rw [weight_cons]
  cases a with
  | true =>
    have h := Fintype.card_le_of_injective f inj
    simp only [Fintype.card_fin] at h
    change 1+_ < _
    omega
  | false =>
    have partialMap : ¬ Surjective f := by
      intro onto
      obtain ⟨i,h⟩ := onto (C.init z true)
      have j := splice true [] i h.symm
      change 2*i.val+2 ≤ 2*0+1 at j
      omega
    have h := Fintype.card_lt_of_injective_not_surjective f inj partialMap
    simp only [Fintype.card_fin] at h
    change 2+_ < _
    omega

/-- There is a route list with at most one useful entry per state and mode.
Unused slots can be filled by duplicates, then discarded. -/
theorem small_suite (C : Board k m) (hm : 1 ≤ m) :
    ∃ L : List (Visit k), L.length = k*m ∧ Covers C L ∧ ∀ v ∈ L, weightExp (word v) < 2*m := by
  have make (i : Mode k × Fin m) :
      ∃ v : Visit k, weightExp (word v) < 2*m ∧
        ∀ a u, path C (i.1,a,u) = i.2 →
          v.1 = i.1 ∧ path C v = i.2 ∧ depth v ≤ u.length := by
    by_cases e : ∃ a u, path C (i.1,a,u) = i.2
    · obtain ⟨b,w,h,min⟩ := simplest C i.1 i.2 e
      refine ⟨(i.1,b,w),simple_cost min,fun a u hu => ⟨rfl,h,?_⟩⟩
      have key := min a u (hu.trans h.symm)
      have := cost_bounds a
      have := cost_bounds b
      unfold rankCost at key
      change w.length ≤ u.length
      omega
    · refine ⟨(i.1,true,[]),?_,fun a u h => (e ⟨a,u,h⟩).elim⟩
      change 1 < 2*m
      omega
  choose pick hp spec using make
  let ids := List.finRange k ×ˢ List.finRange m
  refine ⟨ids.map pick,by simp [ids,List.length_product],sufficient ?_,?_⟩
  · intro z a u
    let i := (z,path C (z,a,u))
    exact ⟨pick i,List.mem_map.mpr ⟨i,by simp [i,ids],rfl⟩,spec i a u rfl⟩
  · intro v hv
    obtain ⟨i,_,rfl⟩ := List.mem_map.mp hv
    exact hp i

theorem one_budget {v : Visit k} (under : weightExp (word v) < 2*m) :
    weightExp (word v)+1 ≤ 2*m+1 ∧ weightExp (word v ++ [true])+1 ≤ 2*m+1 := by
  rw [add_weight,show weightExp [true] = 1 by rfl]
  omega

end

end D0.Condensed.Exchange.Wire

/- Build -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

def scan (C : Board k m) (G : Gates k m r) (z : Mode k) (q : Fin m) (s : History) :
    ℕ → Bool
  | 0 => G.signal z q (front (r+1) s)
  | i+1 => scan C G z (C.next z q (s 0)) (drop s) i

def rawStep (C : Board k m) (G : Gates k m r) (z : Mode k) (s : History) :=
  scan C G z (C.init z (s 0)) (drop s)

def rawFee (G : Gates k m r) (z : Mode k) (s : History) :=
  (G.fee z (front (r+2) s)).val

theorem scanned (C : Board k m) (G : Gates k m r) (z : Mode k) (q : Fin m)
    (u : List Bool) (s : History) :
    scan C G z q (prepend u s) u.length =
      G.signal z (u.foldl (C.next z) q) (front (r+1) s) := by
  induction u generalizing q with
  | nil => rfl
  | cons a u ih =>
    rw [List.length_cons,scan,prepend,put_zero,drop_put,List.foldl_cons]
    exact ih _

noncomputable section

def build (S : Setup k) (C : Board k m) (G : Gates k m r) (x : X) : X :=
  embed (rawStep C G (S.mark x) (beta x))
def pay (S : Setup k) (G : Gates k m r) (x : X) := rawFee G (S.mark x) (beta x)

/-- Every choice of gates has an implementation on the actual archive.
The output and price tables are free, including faulty ones. -/
theorem realized_board (S : Setup k) (C : Board k m) (G : Gates k m r) :
    Runs S C G (build S C G) (pay S G) := by
  constructor
  · intro x
    unfold capped pay rawFee
    exact min_eq_left (Nat.le_of_lt_succ (Fin.isLt _))
  · intro x a u s raw
    rw [build,beta_embed,raw,rawStep,put_zero,drop_put,scanned]
    rfl

end

/-- Test one canonical mode with actual repeated calls to the prepared board. -/
def execute (C : Board 1 m) (G : Gates 1 m r) (s : History) (h : ℕ) : ℕ → Answer
  | 0 => if h = 0 then none else some (s 0)
  | j+1 => if h = 0 then none else
    execute C G (rawStep C G 0 s) (h-rawFee G 0 s) j

def bench (C : Board 1 m) (G : Gates 1 m r) : Instrument 1 :=
  fun _ w => execute C G (prepend w allA)

noncomputable section

theorem execute_ask (C : Board 1 m) (G : Gates 1 m r) (x : X) (h j : ℕ) :
    execute C G (beta x) h j =
      ask (build basic C G) (pay basic G) h x (List.replicate j ()) := by
  induction j generalizing h x with
  | zero => cases h <;> rfl
  | succ j ih =>
    cases h with
    | zero => rw [Live.empty]; rfl
    | succ h =>
      rw [List.replicate_succ,Live.advance,← ih,execute,if_neg (by omega)]
      unfold build pay
      rw [beta_embed]
      rfl

theorem bench_ask (C : Board 1 m) (G : Gates 1 m r) :
    bench C G = measure basic (build basic C G) (pay basic G) := by
  funext z w h j
  rw [bench,← basic.input z w]
  exact execute_ask _ _ _ _ _

end

end D0.Condensed.Exchange.Wire

/- Rival -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

def counter (n : ℕ) : Board 1 (n+1) where
  init _ _ := ⟨n,by omega⟩
  next _ q b := ⟨spend q.val b,by unfold spend; split <;> omega⟩

def hardware (n : ℕ) (fault : Bool) : Gates 1 (n+1) 0 where
  signal _ q b := if fault && (q.val == 0) then !(b 0) else b 0
  fee _ b := ⟨cost (b 0),by have := cost_bounds (b 0); omega⟩

theorem counter_walk (n : ℕ) (z : Mode 1) (q : Fin (n+1)) (u : List Bool) :
    (u.foldl ((counter n).next z) q).val = u.foldl spend q.val := by
  induction u generalizing q with
  | nil => rfl
  | cons a u ih =>
    rw [List.foldl_cons,List.foldl_cons,ih]
    rfl

noncomputable section

def late (n : ℕ) (x : X) := embed (afterB n (drop (beta x)))

theorem good_board (n : ℕ) :
    Runs basic (counter n) (hardware n false) liftDrop refFee := by
  constructor
  · intro x
    rw [true_cap]
    rfl
  · intro x a u s raw
    rw [liftDrop_law,raw,drop_put]
    exact at_prefix u s 0

theorem bad_board (n : ℕ) :
    Runs basic (counter n) (hardware n true) (late n) refFee := by
  constructor
  · intro x
    rw [true_cap]
    rfl
  · intro x a u s raw
    rw [late,beta_embed,raw,drop_put]
    change afterB n (prepend u s) (u.length+0) = _
    rw [after_word,after_zero,wired,path,hardware]
    simp only [counter_walk,Bool.true_and,beq_iff_eq]
    rfl

theorem short_payment (n h : ℕ) (s : History) (le : h ≤ 2*n) :
    cut h (afterB n s) = cut h s := by
  induction h using Nat.strong_induction_on generalizing n s with
  | h h ih =>
    cases h with
    | zero => simp
    | succ j =>
      have nz : n ≠ 0 := by omega
      rw [cut_succ,cut_succ j s,after_zero,if_neg nz,after_drop]
      have small : j+1-cost (s 0) ≤ 2*spend n (s 0) := by
        cases s 0 <;> simp [cost,spend] <;> omega
      exact congrArg (List.cons _) (ih _ (smaller _ _) _ _ small)

theorem short_agreement (n h : ℕ) (le : h ≤ 2*n+1) :
    SameAnswers (late n) h := by
  apply (sameAnswers_iff _ _).mpr
  intro x
  rw [late,beta_embed]
  have := cost_bounds (beta x 0)
  exact short_payment n _ _ (by omega)

theorem at_limit (n : ℕ) : ¬ SameAnswers (late n) (2*(n+1)) := by
  intro ok
  obtain ⟨s,ne⟩ := delayed_failure n
  have e := (sameAnswers_iff _ _).mp ok (embed (put true s))
  rw [late,beta_embed,beta_embed,drop_put,put_zero,
    show 2*(n+1)-cost true = 2*n+1 by rw [show cost true = 1 by rfl]; omega] at e
  exact ne e

theorem last_open (n : ℕ) (p : List Bool) (positive : 0 < weightExp p) (cap : weightExp p ≤ 2*n+1) :
    ∃ b : Bool → Bool, Injective b ∧ ∀ t y, beta y = prepend p t →
      ask (late n) refFee (weightExp p+1) y (List.replicate p.length ()) = some (b (t 0)) := by
  cases p with
  | nil => exact (Nat.not_lt_zero _ positive).elim
  | cons a u =>
    have due := cost_bounds a
    rw [weight_cons] at cap
    have h : weightExp u ≤ 2*n := by omega
    refine ⟨fun v => if u.foldl spend n = 0 then !v else v,?_,?_⟩
    · intro i j e
      by_cases e0 : u.foldl spend n = 0 <;> simpa [e0] using e
    intro t y hy
    rw [List.length_cons,List.replicate_succ,Live.advance,weight_cons,refFee,hy,prepend,put_zero,
      show cost a+weightExp u+1-cost a = weightExp u+1 by omega]
    apply (short_agreement n (weightExp u+1) (by omega) (late n y) _).trans
    rw [late,beta_embed,hy,prepend,drop_put,after_preserved _ _ _ h]
    exact truth u _

end

end D0.Condensed.Exchange.Wire

/- Lower -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

noncomputable section

theorem warm_late (n : ℕ) : Warm (measure basic (late n) refFee) 0 := by
  have S (a b : Bool) : Seen (late n) a b := by
    let x := embed (put a (afterB n (put b allA)))
    exact ⟨x,by simp [x],by simp [late,x,after_twice]⟩
  obtain ⟨f,a,_,t⟩ := fixed_calibration (U:=late n) ⟨S _ _,S _ _⟩
  have each (c : Bool) : Spread (measure basic (late n) refFee) 0 c := by
    obtain ⟨x,x0,x1⟩ := S c true
    obtain ⟨y,y0,y1⟩ := S c false
    have home := first_gate (bad_board n)
    obtain ⟨u,hu,i,p⟩ := warm_match home x
    obtain ⟨v,hv,j,q⟩ := warm_match home y
    have le := cost_bounds c
    refine ⟨u,hu,v,hv,i.trans x0,j.trans y0,?_⟩
    rw [← p _ (by omega),← q _ (by omega)]
    simp [emitted,refFee,x0,y0,x1,y1]
  exact ⟨measured_calibration basic _ f a t,each _,each _⟩

theorem local_late (n : ℕ) (z : Mode 1) (p x y : List Bool)
    (pos : 0 < weightExp p) (cap : weightExp p ≤ 2*n+1)
    (ne : prepend (x++y) allA 0 ≠ prepend (y++x) allA 0) :
    swapOK (measure basic (late n) refFee) z p x y := by
  obtain ⟨b,inj,h⟩ := last_open n p pos cap
  have fact (t : List Bool) :
      measure basic (late n) refFee z (p++t) (weightExp p+1) p.length =
        some (b (prepend t allA 0)) :=
    h _ (basic.load z (p++t)) (by rw [basic.input,add_prefix])
  rw [swapOK,fact,fact]
  exact fun e => ne (inj (Option.some.inj e))

theorem trial_late (n : ℕ) (v : Visit 1) (cap : weightExp (word v) ≤ 2*n) :
    AtVisit (measure basic (late n) refFee) 0 v := by
  have hp : 0 < weightExp (word v) := by
    rw [word,weight_cons]
    have := cost_bounds v.2.1
    omega
  constructor
  · intro w hw
    have e : w = [true] := by
      change w ∈ [[true]] at hw
      exact List.mem_singleton.mp hw
    subst w
    exact local_late _ _ _ _ _ hp (by omega) (by decide)
  · have h : weightExp (word v ++ [true]) = weightExp (word v)+1 := by rw [add_weight]; rfl
    exact local_late _ _ _ _ _ (by omega) (by omega) (by decide)

/-- At each m=n+1, changing only the output gates preserves every
shorter paired verdict. A wrong program answer is already due at 2m. -/
theorem counterexample (n : ℕ) :
    Runs basic (counter n) (hardware n false) liftDrop refFee ∧
    Runs basic (counter n) (hardware n true) (late n) refFee ∧
    (∀ h ≤ 2*n+1, SameAnswers (late n) h) ∧
    (¬ SameAnswers (late n) (2*(n+1))) ∧
    (∀ L : List (Visit 1), (∀ v ∈ L, weightExp (word v)+2 ≤ 2*(n+1)) →
      check (measure basic (late n) refFee) 0 L = true) ∧
    (∀ L : List (Visit 1), Covers (counter n) L →
      check (measure basic (late n) refFee) 0 L = false) := by
  refine ⟨good_board n,bad_board n,short_agreement n,at_limit n,?_,?_⟩
  · intro L short
    apply decide_eq_true
    exact ⟨warm_late n,fun v hv => trial_late n v (by have := short v hv; omega)⟩
  · intro L covered
    apply Bool.eq_false_iff.mpr
    intro ok
    have law := ((diagram_iff (bad_board n) covered).mp ok).2
    exact at_limit n ((all_budgets_iff _).mpr law _)

end

end D0.Condensed.Exchange.Wire

/- Writer -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

/-- A natural number for the coordinate of a finite preparation.
The lifts use the actual sparse thresholds and no inverse-limit oracle. -/
def emitAt (n z : ℕ) : List Bool → ℕ
  | [] => z
  | b::u => emitAt (n+1) (z + if b then 0 else ((stage n + 2)^2+3)^4) u

def address (z : Mode 256) (p : List Bool) := emitAt 0 z.val p

#guard address 255 [true,false] == 255 + 403^4
#guard address 255 [false,true] == 255 + 19^4

noncomputable section

theorem write_at (n : ℕ) (z : Sheet n) (p : List Bool) :
    emitAt n z.val p < slots (stage (n+p.length)) ∧
    ∀ x, (archiveStageProj (stage (n+p.length)) x).val = emitAt n z.val p →
      archiveStageProj (stage n) x = z ∧
      ∀ i < p.length, beta x (n+i) = prepend p allA i := by
  induction p generalizing n with
  | nil =>
    exact ⟨z.isLt,fun _ e => ⟨Fin.ext e,fun i h => (Nat.not_lt_zero _ h).elim⟩⟩
  | cons a u ih =>
    let v := added n z a
    rw [List.length_cons,show n+(u.length+1) = n+1+u.length by omega]
    have same : emitAt n z.val (a::u) = emitAt (n+1) v.val u := by rw [emitAt]; rfl
    rw [same]
    obtain ⟨small,read⟩ := ih (n+1) v
    refine ⟨small,fun x hx => ?_⟩
    obtain ⟨e,t⟩ := read x hx
    obtain ⟨prior,letter⟩ := added_correct _ _ _ _ e
    refine ⟨prior,?_⟩
    intro i hi
    cases i with
    | zero => exact letter
    | succ j =>
      rw [show n+(j+1) = n+1+j by omega]
      exact t j (by omega)

theorem exists_address (z : Mode 256) (p : List Bool) :
    ∃ x, (archiveStageProj (stage p.length) x).val = address z p := by
  have e := (write_at 0 z p).1
  rw [zero_add] at e
  obtain ⟨x,hx⟩ := archive_coordinate_surjective (stage p.length) ⟨_,e⟩
  exact ⟨x,congrArg Fin.val hx⟩

theorem read_address {z : Mode 256} {p : List Bool} {x : X}
    (raw : (archiveStageProj (stage p.length) x).val = address z p) :
    actual_setup.mark x = z ∧ ∃ t, beta x = prepend p t := by
  have h := (write_at 0 z p).2
  rw [zero_add] at h
  obtain ⟨a,b⟩ := h x raw
  have ok : Agree p.length (beta x) (prepend p allA) :=
    fun i hi => by simpa only [zero_add] using b i hi
  obtain ⟨t,e,_⟩ := factor p allA _ ok
  exact ⟨a,t,e⟩

def AtAddress (U : Act) (d : Charge) (f : Instrument 256) :=
  ∀ z p h j, ∃ x, (archiveStageProj (stage p.length) x).val = address z p ∧
    f z p h j = ask U d h x (List.replicate j ())

theorem prepared {f : Instrument 256} (h : AtAddress U d f) :
    Shots actual_setup U d f := by
  intro z p n j
  obtain ⟨x,hx,e⟩ := h z p n j
  obtain ⟨a,t,b⟩ := read_address hx
  exact ⟨x,t,a,b,e⟩

theorem actual_samples (U : Act) (d : Charge) :
    ∃ f : Instrument 256, AtAddress U d f := by
  choose x h using exists_address
  exact ⟨fun z p t j => ask U d t (x z p) (List.replicate j ()),
    fun z p _ _ => ⟨x z p,h z p,rfl⟩⟩

end

end D0.Condensed.Exchange.Wire

/- Schedule -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

abbrev Request (k : ℕ) := Mode k × List Bool × ℕ × ℕ
abbrev PairCase (k : ℕ) := Mode k × List Bool × List Bool × List Bool

def asked (f : Instrument k) (q : Request k) := f q.1 q.2.1 q.2.2.1 q.2.2.2
def firstList (k r : ℕ) : List (Request k) :=
  (warm k r ×ˢ [1,2,3]).map fun (v,h) => (v.1,v.2,h,1)

def sides (v : Visit k) (r : ℕ) (s : Option (List Bool)) : PairCase k :=
  match s with
  | some w => (v.1,word v,w,other r w)
  | none => (v.1,word v ++ [true],[true],[false])

def agenda (r : ℕ) (L : List (Visit k)) : List (PairCase k) :=
  (L ×ˢ ((windows r).map some ++ [none])).map fun (v,s) => sides v r s

def leftQ (a : PairCase k) : Request k :=
  let (z,p,x,y) := a
  (z,p ++ (x++y),weightExp p+1,p.length)
def rightQ (a : PairCase k) : Request k :=
  let (z,p,x,y) := a
  (z,p ++ (y++x),weightExp p+1,p.length)

def plan (r : ℕ) (L : List (Visit k)) :=
  firstList k r ++ ((agenda r L).map leftQ ++ (agenda r L).map rightQ)

theorem calls (r : ℕ) (L : List (Visit k)) :
    (plan r L).length = 3*k*2^(r+2) + 2*L.length*2^(r+1) := by
  have size : (agenda r L).length = L.length*2^(r+1) := by
    unfold agenda
    simp only [List.length_map,List.length_product,List.length_append]
    exact test_count r L
  simp only [plan,List.length_append,List.length_map,size,firstList,List.length_product,
    (schedule k r 0).1,show ([1,2,3] : List ℕ).length = 3 by rfl]
  ring

variable {f g : Instrument k} {L : List (Visit k)}

theorem same_report (matchQ : ∀ q ∈ plan r L, asked f q = asked g q)
    (e : Report f r L) : Report g r L := by
  have same (w : WarmInput k) (hw : w ∈ warm k r) (h : ℕ) (hh : 1 ≤ h ∧ h ≤ 3) :
      once f h w = once g h w := by
    have t : h ∈ [1,2,3] := by simp; omega
    exact matchQ (w.1,w.2,h,1) (List.mem_append_left _ (List.mem_map.mpr
      ⟨(w,h),List.mem_product.mpr ⟨hw,t⟩,rfl⟩))
  have test (v : Visit k) (hv : v ∈ L) (c : Option (List Bool))
      (hc : c ∈ (windows r).map some ++ [none]) :
      asked f (leftQ (sides v r c)) ≠ asked f (rightQ (sides v r c)) →
      asked g (leftQ (sides v r c)) ≠ asked g (rightQ (sides v r c)) := by
    have h : sides v r c ∈ agenda r L :=
      List.mem_map.mpr ⟨(v,c),List.mem_product.mpr ⟨hv,hc⟩,rfl⟩
    rw [matchQ _ (List.mem_append_right _ (List.mem_append_left _ (List.mem_map_of_mem h))),
      matchQ _ (List.mem_append_right _ (List.mem_append_right _ (List.mem_map_of_mem h)))]
    exact id
  have run (a : Bool) (h : Spread f r a) : Spread g r a := by
    obtain ⟨x,hx,y,hy,b,c,d⟩ := h
    have := cost_bounds a
    exact ⟨x,hx,y,hy,b,c,by rw [← same _ hx _ (by omega),← same _ hy _ (by omega)]; exact d⟩
  obtain ⟨⟨⟨a,b,c⟩,one,two⟩,t⟩ := e
  refine ⟨⟨⟨?_,?_,?_⟩,run _ one,run _ two⟩,?_⟩
  · intro x hx y hy
    rw [← same _ hx _ (by decide),← same _ hy _ (by decide)]
    exact a _ hx _ hy
  · intro x hx y hy
    rw [← same _ hx _ (by decide),← same _ hy _ (by decide)]
    exact b _ hx _ hy
  · intro x hx y hy z hz
    rw [← same _ hx _ (by decide),← same _ hy _ (by decide),← same _ hz _ (by decide)]
    exact c _ hx _ hy _ hz
  · intro v hv
    refine ⟨fun w hw => ?_,test v hv none (by simp) (t _ hv).2⟩
    exact test v hv (some w) (List.mem_append_left _ (List.mem_map_of_mem hw)) ((t _ hv).1 w hw)

end D0.Condensed.Exchange.Wire

/- Packet -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

variable {f : Instrument k} {L : List (Visit k)}

def rename (π : ℕ → Equiv.Perm Answer) (f : Instrument k) : Instrument k :=
  fun z w h j => π h (f z w h j)

theorem blind (π : ℕ → Equiv.Perm Answer) (f : Instrument k) (r : ℕ) (L : List (Visit k)) :
    Report (rename π f) r L ↔ Report f r L := by
  simp only [Report,Warm,Spread,Calibrate,once,AtVisit,swapOK,rename,ne_eq,Equiv.apply_eq_iff_eq]

noncomputable section

/-- Evidence is required ONLY for the listed runs. At each common budget
all reply names can be permuted, including the name for no response. -/
def Packet (S : Setup k) (U : Act) (d : Charge) (r : ℕ) (L : List (Visit k))
    (f : Instrument k) := ∃ π : ℕ → Equiv.Perm Answer, ∀ q ∈ plan r L,
    ∃ x t, S.mark x = q.1 ∧ beta x = prepend q.2.1 t ∧
      asked f q = π q.2.2.1 (ask U d q.2.2.1 x (List.replicate q.2.2.2 ()))

theorem finite_board (R : Runs S C G U d) (H : Covers C L) (book : Packet S U d r L f) :
    check f r L = true ↔ d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  obtain ⟨π,h⟩ := book
  let g : Instrument k := fun z w b j =>
    if (z,w,b,j) ∈ plan r L then (π b).symm (f z w b j) else measure S U d z w b j
  have sh : Shots S U d g := by
    intro z w b j
    by_cases mem : (z,w,b,j) ∈ plan r L
    · obtain ⟨x,t,hx,hb,e⟩ := h (z,w,b,j) mem
      refine ⟨x,t,hx,hb,?_⟩
      change f z w b j = π b (ask U d b x (List.replicate j ())) at e
      simp only [g,if_pos mem,e,Equiv.symm_apply_apply]
    · simp only [g,if_neg mem]
      exact standard S U d z w b j
  have eq : ∀ q ∈ plan r L, asked (rename π g) q = asked f q := by
    rintro ⟨z,w,b,j⟩ hq
    simp only [asked,rename,g,if_pos hq,Equiv.apply_symm_apply]
  rw [← authentic_iff R sh H,check,check,decide_eq_true_iff,decide_eq_true_iff,← blind π g]
  exact ⟨same_report (fun q hq => (eq q hq).symm),same_report eq⟩

def AddressBook (U : Act) (d : Charge) (r : ℕ) (L : List (Visit 256)) (f : Instrument 256) :=
  ∃ π : ℕ → Equiv.Perm Answer, ∀ q ∈ plan r L,
    ∃ x, (archiveStageProj (stage q.2.1.length) x).val = address q.1 q.2.1 ∧
      asked f q = π q.2.2.1 (ask U d q.2.2.1 x (List.replicate q.2.2.2 ()))

theorem actual_book {L : List (Visit 256)} {f : Instrument 256} (e : AddressBook U d r L f) :
    Packet actual_setup U d r L f := by
  obtain ⟨π,h⟩ := e
  refine ⟨π,fun q hq => ?_⟩
  obtain ⟨x,hx,b⟩ := h q hq
  obtain ⟨m,t,s⟩ := read_address hx
  exact ⟨x,t,m,s,b⟩

theorem protocol (R : Runs S C G U d) (book : Packet S U d r L f)
    (pass : judge C r L f = true) : Passed U d := by
  obtain ⟨h,t⟩ := Bool.and_eq_true_iff.mp pass
  exact (criterion U d).mpr ((finite_board R (of_decide_eq_true h) book).mp t)

end

end D0.Condensed.Exchange.Wire

/- Result -/
namespace D0.Condensed.Exchange.Wire
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

variable {k m r : ℕ} {C : Board k m} {G : Gates k m r}
variable {U : Act} {d : Charge} {S : Setup k}

variable {f : Instrument k} {L : List (Visit k)}

/-- An actual finite list: both the price and the readout table stay out
of the suite constructor. -/
theorem size_bound (C : Board k m) (r : ℕ) (hm : 1 ≤ m) :
    ∃ L : List (Visit k), Covers C L ∧
    (plan r L).length = 3*k*2^(r+2) + 2*(k*m)*2^(r+1) ∧
    (∀ v ∈ L, weightExp (word v)+2 ≤ 2*m+1) ∧
    ∀ G : Gates k m r, ∀ (S : Setup k) (U : Act) (d : Charge) (f : Instrument k),
    Runs S C G U d → Packet S U d r L f →
      (judge C r L f = true ↔ d = refFee ∧ ∀ x, beta (U x) = drop (beta x)) := by
  obtain ⟨L,len,cover,slow⟩ := small_suite C hm
  refine ⟨L,cover,by rw [calls,len],fun v h => by have := slow v h; omega,?_⟩
  intro G S U d f R book
  rw [judge,decide_eq_true cover,Bool.true_and]
  exact finite_board R cover book

noncomputable section

theorem archive_law {C : Board 256 m} {G : Gates 256 m r} {L : List (Visit 256)}
    {f : Instrument 256} (R : Runs actual_setup C G U d) (book : AddressBook U d r L f)
    (pass : judge C r L f = true) (h K : ℕ) :
    (∀ x w, ask U d h x w = target.profile (pack (h,beta x)) w ()) ∧
    ((∃ (b : X → Fin K) (read : Fin K → Commands → Answer),
       ∀ x w, read (b x) w = ask U d h x w) ↔ Nat.fib (h+2) ≤ K) := by
  have p := protocol R (actual_book book) pass
  exact ⟨transferred p h,memory p h K⟩

theorem archive_torus (R : Runs S C G U d) (book : Packet S U d r L f)
    (pass : judge C r L f = true) {h : ℕ} (hh : 5 ≤ h)
    {ε : ℝ} (he : 0 ≤ ε) (safe : 2*ε < D0.Condensed.Records.r^(h+1)) (x : X)
    (w : Word) (y : Torus2) (hw : block h w = archiveBlock h x)
    (near : Near ε (torusCode w) y) (cmd : Commands) :
    wordReader.profile (unpack (decoder h (tag (archiveBlock h x)) y)) cmd () =
      ask U d h x cmd :=
  metered_torus (protocol R book pass) hh he safe x w y hw near cmd

theorem exact_threshold (R : Runs S C G U d) (book : Packet S U d r L f)
    (pass : judge C r L f = true) {h : ℕ} (hh : 5 ≤ h) (ε : ℝ) (he : 0 ≤ ε) :
    OnTorus U d (tag (h := h)) (Error ε) ↔ 2*ε < D0.Condensed.Records.r^(h+1) :=
  (sharp (protocol R book pass) hh ε he 0).2.2.2

theorem verified_address (C : Board 256 m) (G : Gates 256 m r) (L : List (Visit 256)) :
    ∃ f, AddressBook (build actual_setup C G) (pay actual_setup G) r L f := by
  obtain ⟨f,h⟩ := actual_samples (build actual_setup C G) (pay actual_setup G)
  refine ⟨f,fun _ => Equiv.refl _,?_⟩
  rintro ⟨z,p,b,j⟩ _
  exact h z p b j

end

def brief : List (Visit 1) := [(0,true,[]),(0,true,[false])]
def complete : List (Visit 1) := brief ++ [(0,true,[false,false])]
def witness : List Bool := [true,false,false,true,true,false]

theorem size_three : (plan 0 complete).length = 24 := by
  rw [calls]
  rfl

#guard judge (counter 2) 0 complete (bench (counter 2) (hardware 2 false))
#guard check (bench (counter 2) (hardware 2 true)) 0 brief
#guard !(judge (counter 2) 0 brief (bench (counter 2) (hardware 2 true)))
#guard !(judge (counter 2) 0 complete (bench (counter 2) (hardware 2 true)))
#guard bench (counter 2) (hardware 2 false) 0 witness 6 3 == some true
#guard bench (counter 2) (hardware 2 true) 0 witness 6 3 == some false
#guard bench (counter 2) (hardware 2 true) 0 witness 7 4 == none

end D0.Condensed.Exchange.Wire
