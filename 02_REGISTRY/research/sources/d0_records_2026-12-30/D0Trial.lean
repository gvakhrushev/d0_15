import D0Port

/- Socket -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

abbrev Letter := Bool × Bool
abbrev Window (w : ℕ) := Fin w → Letter
abbrev Row (k : ℕ) := Fin k × Bool × List Letter

/-- Public wiring of one command. The old lower value can be
fully distinguished or read through any supplied quotient. -/
structure Board (k m : ℕ) where
  mode : Sheet 0 → Fin k
  seed : Fin k → Sheet 0
  realizes : ∀ z, mode (seed z) = z
  start : Fin k → Bool → Fin m
  step : Fin m → Letter → Fin m

/-- Unobserved Boolean values. No correctness property on either gate. -/
structure Outputs (k m w : ℕ) where
  first : Fin k → Bool → Window w → Bool
  later : Fin m → Window (w+1) → Bool

variable {U : Act} {k m w : ℕ} {C : Board k m} {G : Outputs k m w}

def path (C : Board k m) (v : Row k) :=
  v.2.2.foldl C.step (C.start v.1 v.2.1)

noncomputable def feed (x : X) (j : ℕ) : Letter := (beta x (j+1),tap x j)
noncomputable def startOf (C : Board k m) (x : X) := C.mode (mark x)
noncomputable def row (C : Board k m) (x : X) (n : ℕ) : Row k :=
  (startOf C x,beta x 0,List.ofFn fun i : Fin n => feed x i.val)
noncomputable def look (w : ℕ) (x : X) (n : ℕ) : Window w :=
  fun i => feed x (n+i.val)

/-- Bounded memory and anticipation in the second output of U. -/
structure Fits (C : Board k m) (G : Outputs k m w) (U : Act) : Prop where
  initial : ∀ x, tap (U x) 0 = G.first (startOf C x) (beta x 0) (look w x 0)
  stream : ∀ x i, tap (U x) (i+1) = G.later (path C (row C x i)) (look (w+1) x i)

/-- With an unrestricted input this trial can be launched at every
archive. Only the requested equality is recorded. -/
noncomputable def probe (U : Act) (d : Charge) (j : ℕ) (x : X) :=
  ask U d (2*j+1) x (List.replicate j ())

theorem live_probe (a : Law U) (x : X) (h j : ℕ) (budget : 2*j < h) :
    ask U refFee h x (List.replicate j ()) = some (beta x j) := by
  induction j generalizing x h with
  | zero =>
    cases h with
    | zero => omega
    | succ h => rfl
  | succ j ih =>
    cases h with
    | zero => omega
    | succ h =>
      have e : refFee x ≤ 2 := (cost_bounds _).2
      rw [List.replicate_succ,Live.advance,ih _ _ (by omega),a]
      rfl

theorem now (a : Law U) (j : ℕ) (x : X) : probe U refFee j x = some (beta x j) :=
  live_probe a _ _ _ (by omega)

def Match (U : Act) (d : Charge) (j : ℕ) (x : X) :=
  probe U d j (U (turn (U x))) = probe U d j (turn x)

theorem observe (a : Law U) (j : ℕ) (x : X) :
    Match U refFee j x ↔ tap (U x) (j+1) = tap x j := by
  rw [Match,now a,now a,a,first_turn,first_turn]
  exact ⟨Option.some.inj,congrArg some⟩

end
end D0.Condensed.Exchange.Trial

/- Prep -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

def listStream (u : List Letter) (i : ℕ) : Letter := u[i]?.getD (true,true)
def settings (C : Board k m) (v : Row k) (t : Window w) : Triple :=
  let p := listStream (v.2.2 ++ List.ofFn t)
  (C.seed v.1,put v.2.1 (fun i => (p i).1),fun i => (p i).2)

noncomputable def prepare (C : Board k m) (v : Row k) (t : Window w) :=
  loadPair (settings C v t)

theorem input (C : Board k m) (v : Row k) (t : Window w) (i : ℕ) :
    feed (prepare C v t) i = listStream (v.2.2 ++ List.ofFn t) i := by
  simp only [feed,prepare,load_beta,load_tap,settings]
  rfl

theorem position (C : Board k m) (v : Row k) (t : Window w) :
    row C (prepare C v t) v.2.2.length = v := by
  rcases v with ⟨z,a,p⟩
  have h : (List.ofFn fun i : Fin p.length => feed (prepare C (z,a,p) t) i.val) = p := by
    apply List.ext_getElem
    · simp
    intro i f g
    rw [List.getElem_ofFn,input]
    change listStream (p ++ List.ofFn t) i = _
    rw [listStream,List.getElem?_append_left g,List.getElem?_eq_getElem g]
    rfl
  rw [row,h]
  simp [startOf,prepare,settings,C.realizes]

theorem context (C : Board k m) (v : Row k) (t : Window w) :
    look w (prepare C v t) v.2.2.length = t := by
  funext i
  simp [look,input,listStream]

theorem make_ready (C : Board k m) (z : Fin k) (a : Bool) (t : Window w) :
    startOf C (prepare C (z,a,[]) t) = z ∧ beta (prepare C (z,a,[]) t) 0 = a ∧
    look w (prepare C (z,a,[]) t) 0 = t := by
  refine ⟨?_,?_,context C (z,a,[]) t⟩ <;> simp [startOf,prepare,settings,C.realizes]

def HeadAt (C : Board k m) (x : X) (z : Fin k) (a : Bool) (t : Window w) :=
  startOf C x = z ∧ beta x 0 = a ∧ look w x 0 = t

def TailAt (C : Board k m) (x : X) (v : Row k) (t : Window (w+1)) :=
  path C (row C x v.2.2.length) = path C v ∧ look (w+1) x v.2.2.length = t

theorem ready_tail (C : Board k m) (v : Row k) (t : Window (w+1)) :
    TailAt C (prepare C v t) v t :=
  ⟨congrArg (path C) (position _ _ _),context _ _ _⟩

end
end D0.Condensed.Exchange.Trial

/- Traversal -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

def reaches (C : Board k m) (L : List (Row k)) (q : Fin m) :=
  ∃ v ∈ L, path C v = q
def Covers (C : Board k m) (L : List (Row k)) :=
  (∀ z : Fin k, ∀ b : Bool, reaches C L (C.start z b)) ∧
  (∀ v ∈ L, ∀ c : Letter, reaches C L (C.step (path C v) c))

instance cover_dec (C : Board k m) (L : List (Row k)) : Decidable (Covers C L) := by
  unfold Covers reaches
  infer_instance

theorem reaches_iff {L : List (Row k)} : Covers C L ↔ ∀ u, reaches C L (path C u) := by
  constructor
  · intro cover
    have step : ∀ (p : List Letter) (q : Fin m), reaches C L q → reaches C L (p.foldl C.step q) := by
      intro p
      induction p with
      | nil => exact fun _ h => h
      | cons b p ih =>
        rintro q ⟨v,hv,rfl⟩
        exact ih (C.step _ b) (cover.2 v hv b)
    intro u
    exact step _ _ (cover.1 _ _)
  · intro full
    refine ⟨fun z b => full (z,b,[]),?_⟩
    rintro ⟨z,b,p⟩ _ c
    simpa [path,List.foldl_append] using full (z,b,p++[c])

open Classical in
theorem shortest (C : Board k m) (v : Row k) :
    ∃ u, path C u = path C v ∧ u.2.2.length < m := by
  let choice (n : ℕ) := ∃ p : List Letter, path C (v.1,v.2.1,p) = path C v ∧ p.length = n
  have ex : ∃ n, choice n := ⟨_,v.2.2,rfl,rfl⟩
  obtain ⟨p,e,l⟩ := Nat.find_spec ex
  let f : Fin (p.length + 1) → Fin m := fun i => path C (v.1,v.2.1,p.take i.val)
  have order (i j : Fin (p.length+1)) (t : f i = f j) : j.val ≤ i.val := by
    have key : path C (v.1,v.2.1,p.take i.val ++ p.drop j.val) = path C v := by
      apply Eq.trans _ e
      simp only [f,path] at t ⊢
      rw [List.foldl_append,t,← List.foldl_append,List.take_append_drop]
    have h := Nat.find_min' ex (show choice _ from ⟨_,key,rfl⟩)
    rw [List.length_append,List.length_take,List.length_drop] at h
    omega
  have inj : Injective f := fun i j e => Fin.ext (le_antisymm (order j i e.symm) (order i j e))
  have h := Fintype.card_le_of_injective f inj
  simp only [Fintype.card_fin] at h
  exact ⟨(v.1,v.2.1,p),e,h⟩

end
end D0.Condensed.Exchange.Trial

/- Plan -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

/-- A useful list exists with no repeated test of a reached state.
A missing state can be omitted rather than filled with dummy data. -/
theorem compact_plan (C : Board k m) :
    ∃ L : List (Row k), L.length ≤ m ∧ L.length = Nat.card {q : Fin m // ∃ v, path C v = q} ∧
      Covers C L ∧ (L.map (path C)).Nodup ∧
      ∀ v ∈ L, 2*v.2.2.length+1 ≤ 2*m-1 := by
  classical
  let I := {q : Fin m // ∃ v, path C v = q}
  have select (q : I) : ∃ v, path C v = q.val ∧ v.2.2.length < m := by
    obtain ⟨u,t⟩ := q.property
    obtain ⟨v,f,g⟩ := shortest C u
    exact ⟨v,f.trans t,g⟩
  choose pick hp small using select
  let ids : List I := Finset.univ.toList
  refine ⟨ids.map pick,?_,?_,reaches_iff.mpr ?_,?_,?_⟩
  · have h := Fintype.card_le_of_injective (fun q : I => q.val) Subtype.val_injective
    simpa [ids] using h
  · simp [ids,Nat.card_eq_fintype_card,I]
  · intro u
    let q : I := ⟨path C u,u,rfl⟩
    exact ⟨pick q,List.mem_map.mpr ⟨q,by simp [ids],rfl⟩,hp q⟩
  · have inj : Injective ((path C) ∘ pick) := by
      intro x y e
      exact Subtype.ext ((hp x).symm.trans (e.trans (hp y)))
    rw [List.map_map]
    exact (Finset.nodup_toList _).map inj
  · intro v h
    obtain ⟨q,_,rfl⟩ := List.mem_map.mp h
    have := small q
    omega

def zeroMode (C : Board k m) := C.mode ⟨0,by decide⟩
def blank (w : ℕ) : Window w := fun _ => (true,true)

/-- Only the signs of comparisons are kept. The same short A is used
once, then each initial letter is contrasted with an opposite anchor. -/
structure Log (k w : ℕ) where
  short : Bool
  apart : Fin k → Bool → Window w → Bool
  equal : Row k → Window (w+1) → Bool

abbrev Head (k w : ℕ) := Fin k × Bool × Window w
def root (C : Board k m) (w : ℕ) : Head k w := (zeroMode C,true,blank w)
def Green (C : Board k m) (L : List (Row k)) (f : Log k w) :=
  f.short = true ∧ (∀ z b t, (z,b,t) ≠ root C w → f.apart z b t = true) ∧
  ∀ v ∈ L, ∀ t, f.equal v t = true

instance green_dec (C : Board k m) (L : List (Row k)) (f : Log k w) : Decidable (Green C L f) := by
  unfold Green
  infer_instance

def check (C : Board k m) (L : List (Row k)) (f : Log k w) :=
  decide (Covers C L) && decide (Green C L f)

def Cheap (U : Act) (d : Charge) (x : X) := pulse U d 2 (turn (U x)) ≠ none

def Contrast (U : Act) (d : Charge) (x y : X) :=
  ask U d 1 (turn (U x)) [] ≠ ask U d 1 (turn (U y)) []

/-- Only the tested cells are authenticated. The two initial
preparations may have arbitrary, independent further continuations. -/
structure Evidence (C : Board k m) (U : Act) (d : Charge) (L : List (Row k))
    (f : Log k w) : Prop where
  orientation : ∃ x, HeadAt C x (zeroMode C) true (blank w) ∧ (f.short = true ↔ Cheap U d x)
  crossing : ∀ z a t, (z,a,t) ≠ root C w → ∃ x y, HeadAt C x z a t ∧ HeadAt C y (zeroMode C) (!a) (blank w) ∧
    (f.apart z a t = true ↔ Contrast U d x y)
  old : ∀ v ∈ L, ∀ t, ∃ x, TailAt C x v t ∧ (f.equal v t = true ↔ Match U d v.2.2.length x)

end
end D0.Condensed.Exchange.Trial

/- TrialData -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

variable {L : List (Row k)} {f : Log k w}

noncomputable def measure (C : Board k m) (U : Act) (d : Charge) (w : ℕ) : Log k w := by
  classical
  let base := fun a => prepare C (zeroMode C,a,[]) (blank w)
  exact ⟨decide (Cheap U d (base true)),
    fun z a t => decide (Contrast U d (prepare C (z,a,[]) t) (base (!a))),
    fun v t => decide (Match U d v.2.2.length (prepare C v t))⟩

theorem realizable (C : Board k m) (U : Act) (d : Charge) (L : List (Row k)) (w : ℕ) :
    Evidence C U d L (measure C U d w) := by
  refine ⟨⟨_,make_ready C _ _ _,?_⟩,fun z b t _ => ⟨_,_,make_ready C _ _ _,make_ready C _ _ _,?_⟩,
    fun v _ t => ⟨_,ready_tail C _ _,?_⟩⟩ <;> simp [measure]

theorem short_data (fit : Fits C G U) (e : Evidence C U refFee L f) :
    f.short = true ↔ G.first (zeroMode C) true (blank w) = true := by
  obtain ⟨x,⟨j,h,s⟩,ok⟩ := e.orientation
  rw [ok,Cheap,emitted,refFee,first_turn,fit.initial,j,h,s]
  cases G.first (zeroMode C) true (blank w) <;> simp [cost]

theorem first_data (fit : Fits C G U) (e : Evidence C U refFee L f)
    (z : Fin k) (a : Bool) (t : Window w) (need : (z,a,t) ≠ root C w) :
    f.apart z a t = true ↔ G.first z a t ≠ G.first (zeroMode C) (!a) (blank w) := by
  obtain ⟨x,y,⟨p,q,r⟩,⟨u,v,l⟩,ok⟩ := e.crossing z a t need
  have now (x : X) : ask U refFee 1 (turn (U x)) [] = some (tap (U x) 0) := by
    change some (beta (turn (U x)) 0) = _
    rw [first_turn]
  rw [ok,Contrast,now,now,fit.initial,fit.initial,p,q,r,u,v,l,ne_eq,Option.some.injEq]

theorem tail_data (a : Law U) (fit : Fits C G U) (e : Evidence C U refFee L f)
    {v : Row k} (mem : v ∈ L) (t : Window (w+1)) :
    f.equal v t = true ↔ G.later (path C v) t = (t 0).2 := by
  obtain ⟨x,⟨p,q⟩,ok⟩ := e.old v mem t
  have old : tap x v.2.2.length = (t 0).2 := by
    rw [← q]
    rfl
  rw [ok,observe a,fit.stream,p,q,old]

end
end D0.Condensed.Exchange.Trial

/- ReverseTest -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

variable {L : List (Row k)} {f : Log k w}

theorem force_initial (fit : Fits C G U) (e : Evidence C U refFee L f) (yes : Green C L f)
    (z : Fin k) (a : Bool) (t : Window w) : G.first z a t = a := by
  have A := (short_data fit e).mp yes.1
  have B (y : Fin k) (u : Window w) : G.first y false u = false := by
    by_contra bad
    have eq := Bool.eq_true_of_not_eq_false bad
    have need : (y,false,u) ≠ root C w := by simp [root]
    exact (first_data fit e y false u need).mp (yes.2.1 y false u need) (eq.trans A.symm)
  cases a with
  | false => exact B z t
  | true =>
    by_cases r : (z,true,t) = root C w
    · simp only [root,Prod.mk.injEq,true_and] at r
      rw [r.1,r.2,A]
    by_contra bad
    have eq := Bool.eq_false_of_not_eq_true bad
    exact (first_data fit e z true t r).mp (yes.2.1 z true t r) (eq.trans (B _ _).symm)

theorem from_rows (a : Law U) (fit : Fits C G U) (e : Evidence C U refFee L f)
    (pass : check C L f = true) : Forward U := by
  simp only [check,Bool.and_eq_true,decide_eq_true_eq] at pass
  intro x
  funext j
  cases j with
  | zero => rw [fit.initial,force_initial fit e pass.2,put_zero]
  | succ j =>
    obtain ⟨v,mem,h⟩ := reaches_iff.mp pass.1 (row C x j)
    have eq := (tail_data a fit e mem (look (w+1) x j)).mp (pass.2.2.2 _ mem _)
    rw [fit.stream,← h,eq]
    rfl

theorem no_false_alarm (a : Law U) (e : Evidence C U refFee L f)
    (cover : Covers C L) (law : Forward U) : check C L f = true := by
  simp only [check,Bool.and_eq_true,decide_eq_true_eq]
  refine ⟨cover,?_,?_,?_⟩
  · obtain ⟨x,⟨_,b,_⟩,ok⟩ := e.orientation
    rw [ok,Cheap,emitted,refFee,first_turn,law,put_zero,b]
    simp [cost]
  · intro z b t need
    obtain ⟨x,y,⟨_,i,_⟩,⟨_,j,_⟩,ok⟩ := e.crossing z b t need
    rw [ok,Contrast]
    change some (beta (turn (U x)) 0) ≠ some (beta (turn (U y)) 0)
    rw [first_turn,first_turn,law,law,put_zero,put_zero,i,j]
    cases b <;> decide
  · intro v hv t
    obtain ⟨x,_,ok⟩ := e.old v hv t
    rw [ok,observe a,law]
    rfl

theorem finite_iff (a : Law U) (fit : Fits C G U) (e : Evidence C U refFee L f)
    (cover : Covers C L) : check C L f = true ↔ RoundTrip U refFee := by
  rw [comparisons_iff a]
  exact ⟨from_rows a fit e,no_false_alarm a e cover⟩

end
end D0.Condensed.Exchange.Trial

/- Reachable -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

abbrev Reached (C : Board k m) := {q : Fin m // ∃ v, path C v = q}
noncomputable instance finite_reached (C : Board k m) : Fintype (Reached C) := by
  classical
  exact Fintype.ofFinite _

def coord (C : Board k m) (v : Row k) : Reached C := ⟨path C v,v,rfl⟩
noncomputable def route (C : Board k m) (q : Reached C) := Classical.choose q.property

theorem coord_route (q : Reached C) : coord C (route C q) = q :=
  Subtype.ext (Classical.choose_spec q.property)

abbrev Cell (C : Board k m) (w : ℕ) := Head k w ⊕ (Reached C × Window (w+1))

def wanted : Cell C w → Bool
  | .inl h => h.2.1
  | .inr y => (y.2 0).2

def output (G : Outputs k m w) : Cell C w → Bool
  | .inl h => G.first h.1 h.2.1 h.2.2
  | .inr y => G.later y.1.val y.2

/-- Even a single gate value is available as a fresh actual answer.
Its anonymous comparison with a reference is the elementary test here. -/
noncomputable def readCell (U : Act) (d : Charge) : Cell C w → Answer
  | .inl h => ask U d 1 (turn (U (prepare C (h.1,h.2.1,[]) h.2.2))) []
  | .inr y =>
    let v := route C y.1
    probe U d v.2.2.length (U (turn (U (prepare C v y.2))))

theorem cell_answer (a : Law U) (fit : Fits C G U) (i : Cell C w) :
    readCell U refFee i = some (output G i) := by
  rcases i with h | ⟨q,t⟩
  · obtain ⟨j,b,v⟩ := make_ready C h.1 h.2.1 h.2.2
    change some (beta (turn (U (prepare C (h.1,h.2.1,[]) h.2.2))) 0) = some _
    rw [first_turn,fit.initial,j,b,v]
    rfl
  · have f : path C (route C q) = q.val := Classical.choose_spec q.property
    simp only [readCell,now a,a _,first_turn,drop,fit.stream,position,context,f,output]

theorem cells_iff (fit : Fits C G U) :
    Forward U ↔ (output G : Cell C w → Bool) = wanted := by
  constructor
  · intro forward
    funext i
    rcases i with h | ⟨q,t⟩
    · obtain ⟨j,b,v⟩ := make_ready C h.1 h.2.1 h.2.2
      have hit := fit.initial (prepare C (h.1,h.2.1,[]) h.2.2)
      rw [forward,put_zero,j,b,v] at hit
      exact hit.symm
    · let v := route C q
      have f : path C v = q.val := Classical.choose_spec q.property
      have hit := fit.stream (prepare C v t) v.2.2.length
      have bit : tap (prepare C v t) v.2.2.length = (t 0).2 := by
        conv => rhs; rw [← context C v t]
        rfl
      rw [forward,position,context,f] at hit
      change tap (prepare C v t) v.2.2.length = _ at hit
      rw [bit] at hit
      exact hit.symm
  · intro all x
    funext n
    cases n with
    | zero =>
      rw [fit.initial,put_zero]
      exact congrFun all (.inl (startOf C x,beta x 0,look w x 0))
    | succ n =>
      rw [fit.stream]
      exact congrFun all (.inr (coord C (row C x n),look (w+1) x n))

end
end D0.Condensed.Exchange.Trial

/- Freedom -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

/-- Any Boolean assignment at the reachable cells is realized by a
continuous action on the original archive with the same forward tariff. -/
noncomputable def install (C : Board k m) (G : Outputs k m w) (x : X) :=
  loadPair (mark x,drop (beta x),
    put (G.first (startOf C x) (beta x 0) (look w x 0))
      (fun i => G.later (path C (row C x i)) (look (w+1) x i)))

theorem installed (C : Board k m) (G : Outputs k m w) :
    Law (install C G) ∧ Fits C G (install C G) := by
  refine ⟨fun x => load_beta _,⟨?_,?_⟩⟩
  · intro x; rw [install,load_tap]; rfl
  · intro x i; rw [install,load_tap]; rfl

theorem look_cont (l n : ℕ) : Continuous (fun x => look l x n) := by
  apply continuous_pi
  intro i
  exact (((continuous_apply (n+i.val+1)).comp continuous_beta).prodMk
    ((continuous_apply (n+i.val)).comp tap_continuous))

theorem install_cont (C : Board k m) (G : Outputs k m w) : Continuous (install C G) := by
  have begin : Continuous (fun x => (startOf C x,beta x 0)) :=
    ((continuous_of_discreteTopology (f:=C.mode)).comp continuous_mark).prodMk
      ((continuous_apply 0).comp continuous_beta)
  have initial : Continuous (fun x => G.first (startOf C x) (beta x 0) (look w x 0)) := by
    let F := fun p : (Fin k × Bool) × Window w => G.first p.1.1 p.1.2 p.2
    exact (continuous_of_discreteTopology (f:=F)).comp (begin.prodMk (look_cont w 0))
  have past : Continuous (fun x i => G.later (path C (row C x i)) (look (w+1) x i)) := by
    apply continuous_pi
    intro i
    let F := fun p : ((Fin k × Bool) × Window i) × Window (w+1) =>
      G.later (path C (p.1.1.1,p.1.1.2,List.ofFn p.1.2)) p.2
    have e (x : X) : look i x 0 = (fun j : Fin i => feed x j.val) := by funext j; simp [look]
    have t := (continuous_of_discreteTopology (f:=F)).comp
      ((begin.prodMk (look_cont i 0)).prodMk (look_cont (w+1) i))
    simpa only [Function.comp_def,F,e,row] using t
  exact load_continuous.comp (continuous_mark.prodMk ((continuous_drop.comp continuous_beta).prodMk
    (put_cont initial past)))

noncomputable def program (g : Cell C w → Bool) : Outputs k m w where
  first z b t := g (.inl (z,b,t))
  later q t := by
    classical
    exact if p : ∃ v, path C v = q then g (.inr (⟨q,p⟩,t)) else false

theorem programmed (g : Cell C w → Bool) : (output (program g) : Cell C w → Bool) = g := by
  funext i
  rcases i with h | ⟨q,t⟩
  · rfl
  · simp only [output,program,dif_pos q.property]

end
end D0.Condensed.Exchange.Trial

/- Parity -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

/-- One test compares two cell answers, or a cell against a fixed
prepared A. The lower bound permits arbitrary cross-cell pairs. -/
abbrev Comparison (D : Type) := Option D × Option D

section
variable {D : Type} {n : ℕ}

def bit (g : D → Bool) : Option D → Bool
  | .none => true
  | .some i => g i

def equalSign (g : D → Bool) (p : Comparison D) := bit g p.1 == bit g p.2

def change (a b g : D → Bool) : D → Bool := fun i => xor (xor (a i) (b i)) (g i)

theorem change_bit (a b g : D → Bool) (x : Option D) :
    bit (change a b g) x = xor (xor (bit a x) (bit b x)) (bit g x) := by
  cases x <;> rfl

theorem parity (a b g : D → Bool) (p : Comparison D) (e : equalSign a p = equalSign b p) :
    equalSign (change a b g) p = equalSign g p := by
  unfold equalSign at *
  rw [change_bit,change_bit]
  revert e
  generalize bit a p.1 = a₁
  generalize bit a p.2 = a₂
  generalize bit b p.1 = b₁
  generalize bit b p.2 = b₂
  generalize bit g p.1 = g₁
  generalize bit g p.2 = g₂
  revert a₁ a₂ b₁ b₂ g₁ g₂
  decide

/-- Use only the comparisons performed along the successful path.
We need no assumption on the tests following a failed comparison. -/
theorem blind_spot [Fintype D] (tests : Fin n → Comparison D) (g : D → Bool)
    (few : n < Fintype.card D) :
    ∃ t, t ≠ g ∧ ∀ i, equalSign t (tests i) = equalSign g (tests i) := by
  classical
  let record := fun f : D → Bool => fun i => equalSign f (tests i)
  have no : ¬ Injective record := by
    intro inj
    have size := Fintype.card_le_of_injective record inj
    have less : 2^n < (2:ℕ)^Fintype.card D := Nat.pow_lt_pow_right (by decide) few
    simp only [Fintype.card_fun,Fintype.card_bool,Fintype.card_fin] at size
    exact less.not_ge size
  unfold Injective at no
  push Not at no
  obtain ⟨a,b,e,ne⟩ := no
  refine ⟨change a b g,?_,fun i => parity _ _ _ _ (congrFun e i)⟩
  intro diff
  apply ne
  funext i
  have h := congrFun diff i
  simp only [change] at h
  cases s : a i <;> cases u : b i <;> cases v : g i <;> simp_all only [Bool.xor_false,
    Bool.xor_true, Bool.not_true, Bool.not_false, Bool.false_eq_true, Bool.true_eq_false]

end

end
end D0.Condensed.Exchange.Trial

/- ExactTrials -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

/-- Measurement of one comparison uses only public answers. -/
noncomputable def readOne (U : Act) : Option (Cell C w) → Answer
  | .none => ask U refFee 1 (Port.standard allA allA) []
  | .some i => readCell U refFee i

noncomputable def report (U : Act) (p : Comparison (Cell C w)) :=
  readOne U p.1 == readOne U p.2

theorem reported (a : Law U) (fit : Fits C G U) (p : Comparison (Cell C w)) :
    report U p = equalSign wanted p ↔ equalSign (output G) p = equalSign wanted p := by
  have datum (s : Option (Cell C w)) : readOne U s = some (bit (output G) s) := by
    cases s with
    | none =>
      change some (beta (Port.standard allA allA) 0) = some true
      simp [Port.standard]
    | some i => exact cell_answer a fit i
  have lift (x y : Bool) : (some x == some y) = (x == y) := by cases x <;> cases y <;> rfl
  rw [report,datum,datum,lift]
  rfl

noncomputable def minimum (C : Board k m) (w : ℕ) := 2*k*4^w + Fintype.card (Reached C)*4^(w+1)

theorem dimension (C : Board k m) (w : ℕ) : Fintype.card (Cell C w) = minimum C w := by
  simp only [minimum,Cell,Head,Window,Letter,Fintype.card_sum,Fintype.card_prod,
    Fintype.card_bool,Fintype.card_fin,Fintype.card_fun]
  ring

theorem bad_device {n : ℕ} (tests : Fin n → Comparison (Cell C w)) (few : n < minimum C w) :
    ∃ (V : Act) (F : Outputs k m w), Continuous V ∧ Law V ∧ Fits C F V ∧
      (∀ x h u, ask V refFee h x u = ask drive refFee h x u) ∧
      (∀ i, report V (tests i) = equalSign wanted (tests i)) ∧ ¬ RoundTrip V refFee := by
  rw [← dimension] at few
  obtain ⟨g,wrong,hidden⟩ := blind_spot tests wanted few
  let G := program g
  obtain ⟨a,fit⟩ := installed C G
  refine ⟨install C G,G,install_cont _ _,a,fit,(all_forward _ a).2,?_,?_⟩
  · intro i
    apply (reported a fit _).mpr
    rw [show (output G : Cell C w → Bool) = g from programmed g]
    exact hidden _
  · rw [comparisons_iff a,cells_iff fit,show (output G : Cell C w → Bool) = g from programmed g]
    exact wrong

def Complete (C : Board k m) (w : ℕ) (n : ℕ) :=
  ∃ tests : Fin n → Comparison (Cell C w),
    ∀ (U : Act) (G : Outputs k m w), Continuous U → Law U → Fits C G U →
      ((∀ i, report U (tests i) = equalSign wanted (tests i)) ↔ RoundTrip U refFee)

/-- Sharp number of pair comparisons. This counts comparisons,
not all programs, physical work, gates or archive bits. -/
theorem exact_count (C : Board k m) (w n : ℕ) :
    Complete C w n ↔ minimum C w ≤ n := by
  classical
  constructor
  · rintro ⟨tests,yes⟩
    by_contra! few
    obtain ⟨V,F,c,a,fit,_,hidden,bad⟩ := bad_device tests few
    exact bad ((yes V F c a fit).mp hidden)
  · intro large
    rw [← dimension] at large
    let inject : Cell C w → Fin n := Fin.castLE large ∘ Fintype.equivFin (Cell C w)
    have inj : Injective inject := by
      intro i j e
      apply (Fintype.equivFin _).injective
      exact Fin.ext (congrArg (fun z : Fin n => z.val) e)
    have one : Nonempty (Cell C w) := ⟨.inl (root C w)⟩
    let pick : Fin n → Cell C w := Function.invFun inject
    refine ⟨fun i => (some (pick i),none),?_⟩
    intro U G _ a fit
    simp only [reported a fit,comparisons_iff a,cells_iff fit]
    constructor
    · intro ok
      funext u
      have e := ok (inject u)
      have p : pick (inject u) = u := leftInverse_invFun inj _
      simp only [equalSign,bit,p] at e
      cases h : output G u <;> cases j : wanted u <;> simp_all
    · intro eq i
      rw [eq]

end
end D0.Condensed.Exchange.Trial

/- Fault -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

def timer (n : ℕ) : Board 1 (n+1) where
  mode _ := 0
  seed _ := ⟨0,by decide⟩
  realizes := by intro z; exact Subsingleton.elim _ _
  start _ _ := ⟨n,by omega⟩
  step q c := ⟨spend q.val c.2,by unfold spend; split <;> omega⟩

def faulty (n : ℕ) : Outputs 1 (n+1) 0 where
  first _ a _ := a
  later q t := if q.val = 0 then !(t 0).2 else (t 0).2

noncomputable def late (n : ℕ) := install (timer n) (faulty n)
theorem late_law (n : ℕ) : Law (late n) := (installed _ _).1
theorem late_fit (n : ℕ) : Fits (timer n) (faulty n) (late n) := (installed _ _).2

theorem timer_walk (n : ℕ) (q : Fin (n+1)) (u : List Letter) :
    (u.foldl (timer n).step q).val = (u.map Prod.snd).foldl spend q.val := by
  induction u generalizing q with
  | nil => rfl
  | cons c u ih =>
    rw [List.foldl_cons,List.map_cons,List.foldl_cons,ih]
    rfl

theorem timer_at (n j : ℕ) (x : X) :
    (path (timer n) (row (timer n) x j)).val = (prefixOf j (tap x)).foldl spend n := by
  simp only [path,row,timer_walk,List.map_ofFn]
  rfl

theorem countdown (n j : ℕ) (s : History) :
    afterB n s j = if (prefixOf j s).foldl spend n = 0 then !(s j) else s j := by
  induction j generalizing n s with
  | zero => simp [prefixOf,after_zero]
  | succ j ih =>
    rw [prefix_cons,List.foldl_cons]
    exact ih _ _

theorem changed (n : ℕ) (x : X) :
    tap (late n x) = put (beta x 0) (afterB n (tap x)) := by
  funext j
  cases j with
  | zero => rw [(late_fit n).initial]; rfl
  | succ i =>
    simp only [(late_fit n).stream,faulty,timer_at]
    exact (countdown n i (tap x)).symm

theorem just_too_soon (n h : ℕ) (small : h ≤ 2*n) (s : History) :
    cut h (afterB n s) = cut h s := by
  induction h using Nat.strong_induction_on generalizing n s with
  | h h ih =>
    cases h with
    | zero => simp
    | succ j =>
      rw [cut_succ,cut_succ j s,after_zero,if_neg (by omega),after_drop]
      apply congrArg (List.cons _)
      apply ih _ (smaller j _) _
      cases s 0 <;> simp [cost,spend] <;> omega

theorem all_late (n : ℕ) : afterB n allB n = true := by
  induction n with
  | zero => rfl
  | succ n ih => exact ih

end
end D0.Condensed.Exchange.Trial

/- Deadline -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

def Prior (U : Act) (h : ℕ) :=
  ∀ x i, i ≤ h → ask U refFee i (U (turn (U x))) = ask U refFee i (turn x)

theorem prior_ok (a : Law U) (fit : Fits C G U) (p : Prior U (2*m-1)) :
    Returns U refFee := by
  obtain ⟨L,_,_,cover,_,limit⟩ := compact_plan C
  rw [restore_iff a]
  intro x
  funext j
  obtain ⟨v,hv,s⟩ := reaches_iff.mp cover (row C x j)
  let t := look (w+1) x j
  let y := prepare C v t
  have e : Match U refFee v.2.2.length y := congrFun (p y _ (limit _ hv)) _
  have eq := (observe a _ _).mp e
  have prev : tap y v.2.2.length = (t 0).2 := by
    conv => rhs; rw [← context C v t]
    rfl
  rw [fit.stream,prev] at eq
  obtain ⟨state,win⟩ := ready_tail C v t
  rw [state,win,s] at eq
  change tap (U x) (j+1) = tap x j
  rw [fit.stream]
  exact eq

theorem just_missed (n : ℕ) :
    Continuous (late n) ∧ Law (late n) ∧ Fits (timer n) (faulty n) (late n) ∧
    Independent (late n) refFee ∧ Short (late n) refFee ∧ Prior (late n) (2*n) ∧
    ¬ Match (late n) refFee n (Port.standard allA allB) ∧ ¬ Returns (late n) refFee := by
  have fail : ¬ Match (late n) refFee n (Port.standard allA allB) := by
    rw [observe (late_law n),changed]
    change afterB n (tap (Port.standard allA allB)) n ≠ tap (Port.standard allA allB) n
    simp only [Port.standard,load_tap,all_late]
    exact Ne.symm Bool.false_ne_true
  refine ⟨install_cont _ _,late_law n,late_fit n,?_,?_,?_,fail,?_⟩
  · rw [independent_iff (late_law n)]
    intro x y _ e
    rw [changed,changed] at e
    exact congrFun e 0
  · rw [short_iff]
    intro s t
    simp [changed,Port.standard]
  · intro x i le
    rw [all_calls (late_law n),all_calls (late_law n),unpack_block,unpack_block,
      full,full,join_raw,join_raw,late_law,first_turn,first_turn,changed,drop_put,just_too_soon _ _ le]
  · intro keep
    exact fail (keep _ _ _)

theorem worst_budget (n h : ℕ) :
    (∀ (k w : ℕ) (C : Board k (n+1)) (G : Outputs k (n+1) w) (U : Act),
      Continuous U → Law U → Fits C G U → Independent U refFee → Short U refFee →
      Prior U h → Returns U refFee) ↔ 2*n+1 ≤ h := by
  constructor
  · intro enough
    by_contra! small
    obtain ⟨c,a,r,i,s,p,_,bad⟩ := just_missed n
    exact bad (enough _ _ _ _ _ c a r i s (fun x j f => p _ _ (by omega)))
  · intro bound k w C G U _ a fit _ _ pass
    exact prior_ok a fit (fun x j f => pass _ _ (by omega))

end
end D0.Condensed.Exchange.Trial

/- Unseen -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

theorem outside (S : List X) : ∃ t : Window S.length, ∀ x ∈ S, look S.length x 0 ≠ t := by
  let t : Window S.length := fun i => (!(look S.length (S.get i) 0 i).1,true)
  refine ⟨t,?_⟩
  intro x mem eq
  obtain ⟨i,hit⟩ := List.mem_iff_get.mp mem
  have p := congrArg Prod.fst (congrFun eq i)
  simp only [t,hit] at p
  simp at p

def twist (t : Window w) : Outputs 1 1 w where
  first _ a u := if u = t then !a else a
  later _ u := (u 0).2

noncomputable def bend (t : Window w) := install (timer 0) (twist t)

theorem bend_law (t : Window w) : Law (bend t) := (installed _ _).1
theorem bend_second (t : Window w) (x : X) :
    tap (bend t x) = put (if look w x 0 = t then !(beta x 0) else beta x 0) (tap x) := by
  rw [bend,install,load_tap]
  rfl

/-- Even full successor states on an arbitrary finite set of command
inputs cannot justify the anticipation bound. The obstruction preserves
every forward profile, all old returns, and the distinction of inputs. -/
theorem no_horizon (S : List X) :
    ∃ (G : Outputs 1 1 S.length) (V : Act), Continuous V ∧ Law V ∧ Fits (timer 0) G V ∧
      Returns V refFee ∧ Independent V refFee ∧ ¬ Short V refFee ∧
      (∀ x ∈ S, V x = drive x) ∧ (∀ x h u, ask V refFee h x u = ask drive refFee h x u) := by
  obtain ⟨t,miss⟩ := outside S
  have a := bend_law t
  refine ⟨twist t,bend t,install_cont _ _,a,(installed _ _).2,?_,?_,?_,?_,(all_forward _ a).2⟩
  · rw [restore_iff a]
    intro x; rw [bend_second,drop_put]
  · rw [independent_iff a]
    intro x y f b
    rw [bend_second,bend_second] at b
    have e : tap x = tap y := by simpa only [drop_put] using congrArg drop b
    have key : look S.length x 0 = look S.length y 0 := by
      funext i
      change (drop (beta x) _,tap x _) = (drop (beta y) _,tap y _)
      rw [f,e]
    have d := congrFun b 0
    rw [put_zero,put_zero,key] at d
    split at d <;> simpa using d
  · rw [short_iff]
    intro ok
    let x := prepare (timer 0) (0,true,[]) t
    have eq : Port.standard (drop (beta x)) (tap x) = x := by
      simp [Port.standard,x,prepare,settings,timer]
    have p := ok (drop (beta x)) (tap x)
    obtain ⟨_,i,j⟩ := make_ready (timer 0) 0 true t
    change beta x 0 = true at i
    change look S.length x 0 = t at j
    rw [eq,bend_second,put_zero,i,if_pos j] at p
    contradiction
  · intro x mem
    simp only [bend,install,twist,if_neg (miss x mem)]
    rfl

end
end D0.Condensed.Exchange.Trial

/- BothWays -/
namespace D0.Condensed.Exchange.Trial
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port
open scoped goldenRatio

section

variable {k m w : ℕ} {C : Board k m} {G : Outputs k m w} {U : Act} {d : Charge}

/-- One orientation test, one contrast for every other initial input,
one equality at each scheduled state and continuation. -/
def comparisons (k w : ℕ) (L : List (Row k)) := 1 + (2*k*4^w - 1) + L.length*4^(w+1)

theorem optimal_plan (C : Board k m) (w : ℕ) :
    ∃ L : List (Row k), Covers C L ∧ (L.map (path C)).Nodup ∧
      comparisons k w L = minimum C w ∧ (∀ v ∈ L, 2*v.2.2.length+1 ≤ 2*m-1) ∧
      ∀ (U : Act) (G : Outputs k m w) (f : Log k w), Law U → Fits C G U →
        Evidence C U refFee L f → (check C L f = true ↔ RoundTrip U refFee) := by
  obtain ⟨L,_,len,cover,clean,early⟩ := compact_plan C
  refine ⟨L,cover,clean,?_,early,fun _ _ _ a fit e => finite_iff a fit e cover⟩
  have pos : 0 < k := Nat.zero_lt_of_lt (zeroMode C).isLt
  have p : 0 < 2*k*4^w := by positivity
  change L.length = Nat.card (Reached C) at len
  rw [Nat.card_eq_fintype_card] at len
  rw [comparisons,minimum,len]
  omega

variable {k' m' l : ℕ} {A : Wire.Board k' m'} {B : Wire.Gates k' m' l}
  {S : Lab.Setup k'} {b : Lab.Instrument k'} {P : List (Wire.Visit k')}
  {L : List (Row k)} {f : Log k w}

theorem two_checks (front : Wire.Runs S A B U d) (first : Wire.Packet S U d l P b)
    (win : Wire.judge A l P b = true) (back : Fits C G U) (second : Evidence C U d L f)
    (pass : check C L f = true) :
    d = refFee ∧ Law U ∧ RoundTrip U d := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol front first win)
  exact ⟨rfl,a,(comparisons_iff a).mpr (from_rows a back second pass)⟩

/-- No universal requirement of old returns or orientation is left in
this application. The independent inputs are the two implementations,
the authentic test packets, and the permission to make the experiments. -/
theorem on_device (front : Wire.Runs S A B U d) (first : Wire.Packet S U d l P b)
    (win : Wire.judge A l P b = true) (back : Fits C G U) (second : Evidence C U d L f)
    (pass : check C L f = true) {h : ℕ} (hh : 4 ≤ h) :
    (∀ (x : X) (p : Commands), let q := (Port.tick U)^[whenRead h] (beginAt x)
      gridRead h (give h (lower x h).val)
        (gauge h hh q.second (lower q.input (lengthAt h)).val) p = some (ask U d h x p)) ∧
    ∀ j n ε, 2*n+2 ≤ h → 0 ≤ ε →
      (AtDepth U d j h n ε 4 ↔ stage h ≤ j ∧ 2*ε < r^(h+1-n)) := by
  obtain ⟨rfl,a,t⟩ := two_checks front first win back second pass
  exact ⟨raw_read hh a (force_transfer a t),fun _ _ _ => joint a t hh⟩

def faithful : Outputs 1 1 0 where
  first _ b _ := b
  later _ t := (t 0).2

theorem drive_fit : Fits (timer 0) faithful drive := by
  constructor
  · intro x; rw [drive_second]; rfl
  · intro x i; rw [drive_second]; rfl

def once : List (Row 1) := [(0,true,[])]
theorem covers_once : Covers (timer 0) once := by
  have hit (q : Fin 1) : reaches (timer 0) once q :=
    ⟨(0,true,[]),by simp [once],@Subsingleton.elim (Fin 1) _ _ _⟩
  exact ⟨fun _ _ => hit _,fun _ _ _ => hit _⟩

theorem six : comparisons 1 0 once = 6 ∧
    check (timer 0) once (measure (timer 0) drive refFee 0) = true ∧
    ∀ n, Complete (timer 0) 0 n ↔ 6 ≤ n := by
  refine ⟨rfl,no_false_alarm drive_first (realizable _ _ _ _ _) covers_once drive_second,fun n => ?_⟩
  have eq : Fintype.card (Reached (timer 0)) = 1 := Fintype.card_eq_one_iff.mpr
    ⟨coord (timer 0) (0,true,[]),fun _ => Subtype.ext (@Subsingleton.elim (Fin 1) _ _ _)⟩
  rw [exact_count,minimum,eq]
  norm_num

end
end D0.Condensed.Exchange.Trial
