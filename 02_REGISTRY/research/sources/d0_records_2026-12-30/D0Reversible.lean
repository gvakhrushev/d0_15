import D0Wire

/- Children -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

/- A second choice before each original threshold. Both choices preserve
the complete lower coordinate; neither changes the required raw letter. -/
def inside : ℕ → ℕ
  | 0 => 6
  | n+1 => (stage n+2)^3

theorem space (n : ℕ) : stage n ≤ inside n ∧ inside n+1 ≤ threshold n ∧
    slots (stage n) + slots (inside n) ≤ slots (inside n+1) ∧
    slots (stage n) + slots (inside n) + slots (threshold n) ≤ slots (stage (n+1)) := by
  cases n with
  | zero => decide
  | succ k =>
    let l := stage k + 2
    change l^2+2 ≤ l^3 ∧ l^3+1 ≤ (l^2+4)^2+1 ∧
      (l^2+4)^4+(l^3+2)^4 ≤ (l^3+3)^4 ∧
      (l^2+4)^4+(l^3+2)^4+((l^2+4)^2+3)^4 ≤ ((l^2+4)^2+4)^4
    dsimp only [l]
    constructor
    · ring_nf; omega
    constructor
    · ring_nf; omega
    constructor <;> ring_nf <;> omega

def middle (n : ℕ) (v : Sheet n) (w : Bool) : ℕ :=
  v.val + if w then slots (inside n) else 0

theorem fits (n : ℕ) (v : Sheet n) (w : Bool) :
    middle n v w < slots (inside n+1) ∧
    middle n v w + slots (threshold n) < slots (stage (n+1)) := by
  have a : v.val < slots (stage n) := v.isLt
  obtain ⟨_,_,h,j⟩ := space n
  cases w <;> simp [middle] <;> omega

def push (n : ℕ) (v : Sheet n) (b w : Bool) : Sheet (n+1) :=
  ⟨middle n v w + if b then 0 else slots (threshold n),by
    change _ < slots (stage (n+1))
    have := (fits n v w).2
    cases b <;> simp <;> omega⟩

theorem undo (n : ℕ) (v : Sheet n) (b w : Bool) (x : X)
    (h : archiveStageProj (stage (n+1)) x = push n v b w) :
    archiveStageProj (stage n) x = v ∧ beta x n = b ∧
      (archiveStageProj (inside n+1) x).val = middle n v w := by
  have sm := (fits n v w).1
  have mid := sm.trans_le (more_slots.monotone (space n).2.1)
  have back : (archiveStageProj (threshold n) x).val = middle n v w := by
    rw [← archiveStageProj_compat]
    change (archiveStageProj (threshold n+1) x).val % slots (threshold n) = _
    rw [← stage_succ,h]
    cases b <;> simp [push,Nat.mod_eq_of_lt mid]
  have hidden := quiet (space n).2.1 sm back
  refine ⟨?_,?_,hidden⟩
  · have lo := more_slots.monotone (space n).1
    have lt := lt_of_lt_of_le (show v.val < slots (stage n) from v.isLt) lo
    apply Fin.ext
    apply quiet (space n).1 v.isLt
    rw [← archiveStageProj_compat]
    change (archiveStageProj (inside n+1) x).val % slots (inside n) = v.val
    rw [hidden]
    cases w <;> simp [middle,Nat.mod_eq_of_lt lt]
  · rw [beta_at,h]
    cases b <;> simp [push,mid]

def parent (n : ℕ) (v : Sheet (n+1)) := archiveStageProj (stage n) (sample (n+1) v)
def symbol (n : ℕ) (v : Sheet (n+1)) := beta (sample (n+1) v) n
abbrev Child (n : ℕ) (v : Sheet n) (b : Bool) :=
  { w : Sheet (n+1) // parent n w = v ∧ symbol n w = b }

def branches (n : ℕ) (v : Sheet n) (b w : Bool) : Child n v b := by
  have h := undo n v b w _ (sample_at _ _)
  exact ⟨push n v b w,h.1,h.2.1⟩

theorem two (n : ℕ) (v : Sheet n) (b : Bool) :
    2 ≤ Fintype.card (Child n v b) := by
  have inj : Injective (branches n v b) := by
    intro x y e
    have eq : push n v b x = push n v b y := congrArg Subtype.val e
    have p : 0 < slots (inside n) :=
      Nat.zero_lt_of_lt (lt_of_lt_of_le (show v.val < slots (stage n) from v.isLt)
        (more_slots.monotone (space n).1))
    have key := congrArg Fin.val eq
    cases x <;> cases y <;> simp [push,middle] at key ⊢ <;> omega
  simpa using Fintype.card_le_of_injective _ inj

end
end D0.Condensed.Exchange.Reversible

/- Unary -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

/- A complete prefix code for an arbitrary finite set of alternatives.
The last leaf needs no terminator. At least one bit is consumed when
there are two or more alternatives. -/
def pop : (n : ℕ) → History → Fin (n+1) × History
  | 0,s => (0,s)
  | n+1,s =>
    if s 0 then (0,drop s) else ((pop n (drop s)).1.succ,(pop n (drop s)).2)

def wrapBits : (n : ℕ) → Fin (n+1) → History → History
  | 0,_,s => s
  | n+1,i,s => Fin.cases (put true s) (fun j => put false (wrapBits n j s)) i

theorem pop_seal (n : ℕ) (i : Fin (n+1)) (s : History) : pop n (wrapBits n i s) = (i,s) := by
  induction n with
  | zero =>
    rw [show i = 0 from Fin.ext (by omega)]
    rfl
  | succ n ih =>
    cases i using Fin.cases with
    | zero => simp [wrapBits,pop]
    | succ i => simp [wrapBits,pop,ih]

theorem seal_pop (n : ℕ) (s : History) : wrapBits n (pop n s).1 (pop n s).2 = s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    obtain ⟨b,t,rfl⟩ := split_history s
    cases b <;> simp [pop,wrapBits,ih]

theorem grows (n j : ℕ) (i : Fin (n+1)) {s t : History} (e : Agree j s t) :
    Agree (j+min n 1) (wrapBits n i s) (wrapBits n i t) := by
  induction n with
  | zero => exact e
  | succ n ih =>
    rw [show min (n+1) 1 = 1 by omega]
    cases i using Fin.cases with
    | zero => exact (agree_put _ _ _ _ _).mpr ⟨rfl,e⟩
    | succ i =>
      have h : Agree j (wrapBits n i s) (wrapBits n i t) := fun k hk => ih i k (by omega)
      exact (agree_put _ _ _ _ _).mpr ⟨rfl,h⟩

theorem continuous_switch {A B D : Type} [TopologicalSpace A] [TopologicalSpace B]
    [DiscreteTopology B] [TopologicalSpace D] (b : A → B) (g : B → A → D)
    (base : Continuous b) (cont : ∀ i, Continuous (g i)) :
    Continuous (fun x => g (b x) x) := by
  rw [continuous_iff_continuousAt]
  intro x
  apply (cont (b x)).continuousAt.congr
  filter_upwards [((IsLocallyConstant.iff_continuous b).mpr base).eventually_eq x] with y hy
  rw [hy]

theorem continuous_pop (n : ℕ) : Continuous (pop n) := by
  induction n with
  | zero => exact continuous_const.prodMk continuous_id
  | succ n ih =>
    let g (b : Bool) (s : History) : Fin (n+2) × History :=
      if b then (0,drop s) else ((pop n (drop s)).1.succ,(pop n (drop s)).2)
    apply continuous_switch (fun s : History => s 0) g (continuous_apply _)
    intro b
    cases b with
    | true => exact continuous_const.prodMk continuous_drop
    | false =>
      have t := ih.comp continuous_drop
      exact ((continuous_of_discreteTopology (f:=Fin.succ)).comp t.fst).prodMk t.snd

variable {A : Type} [Fintype A]

def numbering (h : 2 ≤ Fintype.card A) : A ≃ Fin (Fintype.card A - 1 + 1) :=
  Fintype.equivFinOfCardEq (by omega)

def takeChild (h : 2 ≤ Fintype.card A) (s : History) : A × History :=
  ((numbering h).symm (pop (Fintype.card A - 1) s).1,(pop (Fintype.card A - 1) s).2)

def storeChild (h : 2 ≤ Fintype.card A) (a : A) (s : History) :=
  wrapBits (Fintype.card A - 1) (numbering h a) s

theorem consume (h : 2 ≤ Fintype.card A) (a : A) (s : History) :
    takeChild h (storeChild h a s) = (a,s) := by
  simp [takeChild,storeChild,pop_seal]

theorem recover (h : 2 ≤ Fintype.card A) (s : History) :
    storeChild h (takeChild h s).1 (takeChild h s).2 = s := by
  simp [storeChild,takeChild,seal_pop]

theorem extra (h : 2 ≤ Fintype.card A) (a : A) {s t : History} {j : ℕ}
    (e : Agree j s t) : Agree (j+1) (storeChild h a s) (storeChild h a t) := by
  have g := grows _ _ (numbering h a) e
  rwa [show min (Fintype.card A-1) 1 = 1 by omega] at g

theorem continuous_take [TopologicalSpace A] (h : 2 ≤ Fintype.card A) :
    Continuous (takeChild h) := by
  have c := continuous_pop (Fintype.card A - 1)
  exact ((continuous_of_discreteTopology (f:=(numbering h).symm)).comp c.fst).prodMk c.snd

end
end D0.Condensed.Exchange.Reversible

/- Forward -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

abbrev Triple := Sheet 0 × History × History

def advanceChild (n : ℕ) (v : Sheet n) (b : Bool) (t : History) : Sheet (n+1) × History :=
  ((takeChild (two n v b) t).1.val,(takeChild (two n v b) t).2)

def levels (d : Triple) : (n : ℕ) → Sheet n × History
  | 0 => (d.1,d.2.2)
  | n+1 => advanceChild n (levels d n).1 (d.2.1 n) (levels d n).2

theorem coherent (d : Triple) (n : ℕ) :
    parent n (levels d (n+1)).1 = (levels d n).1 ∧
    symbol n (levels d (n+1)).1 = d.2.1 n :=
  (takeChild (two n (levels d n).1 (d.2.1 n)) (levels d n).2).1.property

theorem levels_continuous (n : ℕ) : Continuous (fun d => levels d n) := by
  induction n with
  | zero => exact continuous_fst.prodMk continuous_snd.snd
  | succ n ih =>
    let b := fun d : Triple => ((levels d n).1,d.2.1 n)
    let g := fun a : Sheet n × Bool => fun d : Triple => advanceChild n a.1 a.2 (levels d n).2
    apply continuous_switch b g
    · exact ih.fst.prodMk ((continuous_apply n).comp continuous_snd.fst)
    · intro i
      have f := (continuous_take (two n i.1 i.2)).comp ih.snd
      exact (continuous_subtype_val.comp f.fst).prodMk f.snd

def partialPoint (d : Triple) (n : ℕ) := sample n (levels d n).1

theorem stable (d : Triple) {i m n : ℕ} (h : i ≤ stage m) (le : m ≤ n) :
    archiveStageProj i (partialPoint d n) = archiveStageProj i (partialPoint d m) := by
  induction le with
  | refl => rfl
  | @step k le ih =>
    apply Eq.trans _ ih
    apply proj_back (h.trans (stage_strict.monotone le))
    exact (coherent d k).1.trans (sample_at k (levels d k).1).symm

def point (d : Triple) : X :=
  archiveHomeomorph.symm
    ⟨fun n => archiveStageProj n (partialPoint d n),by
      intro i
      rw [archiveStageProj_compat]
      exact stable d (stage_strict.id_le i) (Nat.le_succ _)⟩

theorem project_point (d : Triple) (i : ℕ) :
    archiveStageProj i (point d) = archiveStageProj i (partialPoint d i) := by
  change (archiveHomeomorph (point d)).val i = _
  rw [point,archiveHomeomorph.apply_symm_apply]

theorem level_point (d : Triple) (n : ℕ) :
    archiveStageProj (stage n) (point d) = (levels d n).1 := by
  rw [project_point,stable d (i:=stage n) (m:=n) le_rfl (stage_strict.id_le n)]
  exact sample_at _ _

theorem first_point (d : Triple) : actual_setup.mark (point d) = d.1 :=
  level_point d 0

theorem beta_point (d : Triple) : beta (point d) = d.2.1 := by
  funext n
  have equal : archiveStageProj (stage (n+1)) (point d) =
      archiveStageProj (stage (n+1)) (partialPoint d (n+1)) :=
    (level_point d _).trans (sample_at _ _).symm
  exact (same_prefix equal n (Nat.lt_succ_self n)).trans (coherent d n).2

theorem continuous_point : Continuous point := by
  apply archiveHomeomorph.symm.continuous.comp
  apply Continuous.subtype_mk
  apply continuous_pi (A := ArchivePoints)
  intro j
  let f := fun v : Sheet j => archiveStageProj j (sample j v)
  exact (continuous_of_discreteTopology (f:=f)).comp (levels_continuous j).fst

theorem same_levels {d e : Triple} (eq : point d = point e) (n : ℕ) :
    (levels d n).1 = (levels e n).1 := by
  rw [← level_point,← level_point,eq]

theorem lift_unique (n : ℕ) (v : Sheet n) (b : Bool) (s t : History) {j : ℕ}
    (eq : (advanceChild n v b s).1 = (advanceChild n v b t).1)
    (a : Agree j (advanceChild n v b s).2 (advanceChild n v b t).2) : Agree (j+1) s t := by
  let h := two n v b
  have c : (takeChild h s).1 = (takeChild h t).1 := Subtype.ext eq
  change Agree j (takeChild h s).2 (takeChild h t).2 at a
  have g := extra h (takeChild h s).1 a
  rw [recover, c,recover] at g
  exact g

theorem point_injective : Injective point := by
  intro d e eq
  have low : d.1 = e.1 := same_levels eq 0
  have stream : d.2.1 = e.2.1 := by rw [← beta_point,← beta_point,eq]
  have old (n j : ℕ) : Agree j (levels d n).2 (levels e n).2 := by
    induction j generalizing n with
    | zero => exact agree_zero _ _
    | succ j ih =>
      have m := same_levels eq (n+1)
      have h := ih (n+1)
      simp only [levels,stream,same_levels eq n] at m h
      exact lift_unique n _ _ _ _ m h
  have past : d.2.2 = e.2.2 := funext fun j => old 0 (j+1) j (by omega)
  exact Prod.ext low (Prod.ext stream past)

end
end D0.Condensed.Exchange.Reversible

/- Split -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

def lower (x : X) (n : ℕ) := archiveStageProj (stage n) x

def realChild (x : X) (n : ℕ) : Child n (lower x n) (beta x n) := by
  have h : archiveStageProj (stage (n+1)) (sample _ (lower x (n+1))) =
      archiveStageProj (stage (n+1)) x := sample_at _ _
  exact ⟨lower x (n+1),proj_back (stage_strict.monotone (Nat.le_succ _)) h,
    same_prefix h n (Nat.lt_succ_self _)⟩

def withPast (x : X) (t : History) : Triple := (lower x 0,beta x,t)

theorem prefix_exists (x : X) (n : ℕ) (t : History) :
    ∃ s, levels (withPast x s) n = (lower x n,t) := by
  induction n generalizing t with
  | zero => exact ⟨t,rfl⟩
  | succ n ih =>
    let saved := storeChild (two n _ _) (realChild x n) t
    obtain ⟨s,e⟩ := ih saved
    refine ⟨s,?_⟩
    rw [levels,e]
    change advanceChild n (lower x n) (beta x n) saved = _
    simp only [advanceChild,saved,consume]
    rfl

theorem sparse_unique {x y : X} (e : ∀ i, lower x i = lower y i) : x = y := by
  apply archiveHomeomorph.injective
  apply Subtype.ext
  funext i
  exact proj_back (stage_strict.id_le i) (e i)

theorem point_surjective : Surjective point := by
  intro x
  let fiber (n : ℕ) := {t : History | lower (point (withPast x t)) n = lower x n}
  have down {i j : ℕ} (le : i ≤ j) : fiber j ⊆ fiber i :=
    fun _ h => proj_back (stage_strict.monotone le) h
  have tower : Directed (· ⊇ ·) fiber :=
    fun i j => ⟨max i j,down (le_max_left _ _),down (le_max_right _ _)⟩
  have hit (n : ℕ) : (fiber n).Nonempty := by
    obtain ⟨s,e⟩ := prefix_exists x n allA
    exact ⟨s,(level_point _ _).trans (congrArg Prod.fst e)⟩
  have closed (n : ℕ) : IsClosed (fiber n) := by
    have hw : Continuous (withPast x) := continuous_const.prodMk (continuous_const.prodMk continuous_id)
    exact isClosed_eq ((archiveStageProj _).continuous.comp (continuous_point.comp hw)) continuous_const
  obtain ⟨t,h⟩ := IsCompact.nonempty_iInter_of_directed_nonempty_isCompact_isClosed fiber
    tower hit (fun i => (closed i).isCompact) closed
  exact ⟨withPast x t,sparse_unique (Set.mem_iInter.mp h)⟩

def entire : Triple ≃ₜ X :=
  Continuous.homeoOfEquivCompactToT2
    (f:=Equiv.ofBijective point ⟨point_injective,point_surjective⟩) continuous_point

def past (x : X) := (entire.symm x).2.2
def mark (x : X) := lower x 0

@[simp] theorem of_point (d : Triple) : entire.symm (point d) = d :=
  entire.symm_apply_apply d

@[simp] theorem past_point (d : Triple) : past (point d) = d.2.2 := by rw [past,of_point]
@[simp] theorem mark_point (d : Triple) : mark (point d) = d.1 := first_point d

theorem assemble (x : X) : point (mark x,beta x,past x) = x := by
  obtain ⟨d,rfl⟩ := point_surjective x
  rw [mark_point,beta_point,past_point]

theorem continuous_past : Continuous past := entire.symm.continuous.snd.snd

theorem old_bit {x y : X} (j : ℕ)
    (e : lower x (j+1) = lower y (j+1)) : past x j = past y j := by
  suffices a : ∀ n i, n+i ≤ j+1 →
      Agree i (levels (mark x,beta x,past x) n).2 (levels (mark y,beta y,past y) n).2 from
    a 0 (j+1) (by omega) j (by omega)
  have same (k : ℕ) (le : k ≤ j+1) :
      (levels (mark x,beta x,past x) k).1 = (levels (mark y,beta y,past y) k).1 := by
    rw [← level_point,← level_point,assemble,assemble]
    exact proj_back (stage_strict.monotone le) e
  intro n i le
  induction i generalizing n with
  | zero => exact agree_zero _ _
  | succ i ih =>
    have eq := same (n+1) (by omega)
    have hb : beta x n = beta y n := same_prefix e n (by omega)
    have a := ih (n+1) (by omega)
    simp only [levels,hb,same n (by omega)] at eq a
    exact lift_unique n _ _ _ _ eq a

end
end D0.Condensed.Exchange.Reversible

/- Choices -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

/- One public action, different microscopic laws. Each preserves the
same old coordinate. The extra phase, when used, occupies a past bit. -/
def stash (phase b : Bool) (s : History) : History :=
  if phase then put (!(s 0)) (put b (drop s)) else put b s

def fetch (phase : Bool) (s : History) : Bool × History :=
  if phase then (s 1,put (!(s 0)) (drop (drop s))) else (s 0,drop s)

theorem fetch_stash (p b : Bool) (s : History) : fetch p (stash p b s) = (b,s) := by
  cases p
  · rfl
  · change (b,put (!(!(s 0))) (drop s)) = (b,s)
    simp

theorem stash_fetch (p : Bool) (s : History) : stash p (fetch p s).1 (fetch p s).2 = s := by
  cases p
  · exact put_drop _
  · change put (!(!(s 0))) (put (drop s 0) (drop (drop s))) = s
    simp

def save (p : Bool) (x : X) :=
  point (mark x,drop (beta x),stash p (beta x 0) (past x))

def rewind (p : Bool) (x : X) :=
  point (mark x,put (fetch p (past x)).1 (beta x),(fetch p (past x)).2)

def erase (x : X) := point (mark x,drop (beta x),past x)

@[simp] theorem visible (p : Bool) (x : X) : beta (save p x) = drop (beta x) := beta_point _
@[simp] theorem loss (x : X) : beta (erase x) = drop (beta x) := beta_point _
@[simp] theorem preserved (p : Bool) (x : X) : mark (save p x) = mark x := mark_point _
@[simp] theorem kept (x : X) : mark (erase x) = mark x := mark_point _
@[simp] theorem saved (p : Bool) (x : X) : past (save p x) = stash p (beta x 0) (past x) :=
  past_point _

theorem undo_save (p : Bool) (x : X) : rewind p (save p x) = x := by
  rw [rewind,preserved,saved,visible,fetch_stash]
  exact (congrArg (fun s => point (mark x,s,past x)) (put_drop (beta x))).trans (assemble x)

theorem save_undo (p : Bool) (x : X) : save p (rewind p x) = x := by
  simp only [save,rewind,mark_point,past_point,beta_point,drop_put,put_zero,stash_fetch,assemble]

theorem put_cont {A : Type} [TopologicalSpace A] {f : A → Bool} {s : A → History}
    (hf : Continuous f) (hs : Continuous s) : Continuous (fun a => put (f a) (s a)) := by
  apply continuous_pi
  intro i
  cases i with
  | zero => exact hf
  | succ i => exact (continuous_apply _).comp hs

theorem continuous_mark : Continuous mark := (archiveStageProj (stage 0)).continuous

theorem continuous_save (p : Bool) : Continuous (save p) := by
  apply continuous_point.comp
  apply continuous_mark.prodMk
  apply (continuous_drop.comp continuous_beta).prodMk
  have hb := (continuous_apply 0).comp continuous_beta
  cases p with
  | false => exact put_cont hb continuous_past
  | true =>
    have inv := (continuous_of_discreteTopology (f:=Bool.not)).comp
      ((continuous_apply 0).comp continuous_past)
    exact put_cont inv (put_cont hb (continuous_drop.comp continuous_past))

def motion (p : Bool) : X ≃ₜ X :=
  Continuous.homeoOfEquivCompactToT2
    (f:={toFun:=save p,invFun:=rewind p,left_inv:=undo_save p,right_inv:=save_undo p})
    (continuous_save p)

theorem continuous_erase : Continuous erase :=
  continuous_point.comp
    (continuous_mark.prodMk ((continuous_drop.comp continuous_beta).prodMk continuous_past))

def Law (U : Act) := ∀ x, beta (U x) = drop (beta x)

theorem indistinguishable {U V : Act} (a : Law U) (b : Law V) (x : X) (h : ℕ)
    (w : Commands) : ask U refFee h x w = ask V refFee h x w :=
  (archive_source_profile _ a _ _ _).trans (archive_source_profile _ b _ _ _).symm

theorem visible_runs {U : Act} (a : Law U) {k m r : ℕ} (S : Setup k) (C : Wire.Board k m) :
    ∃ G : Wire.Gates k m r, Wire.Runs S C G U refFee := by
  let G : Wire.Gates k m r :=
    ⟨fun _ _ w => w ⟨0,by omega⟩,fun _ w => ⟨cost (w ⟨0,by omega⟩), by
      have := cost_bounds (w ⟨0,by omega⟩)
      omega⟩⟩
  refine ⟨G,fun x => ?_,fun x b u s e => ?_⟩
  · rw [true_cap]
    rfl
  · rw [a,e,drop_put]
    exact at_prefix u s 0

theorem same_diagram (p : Bool) {k m r : ℕ} (S : Setup k) (C : Wire.Board k m) :
    ∃ G : Wire.Gates k m r, Wire.Runs S C G (save p) refFee ∧ Wire.Runs S C G erase refFee := by
  obtain ⟨G,h⟩ := visible_runs (r:=r) (visible p) S C
  refine ⟨G,h,h.charge,fun x a u s e => ?_⟩
  rw [loss,← visible p]
  exact h.localOutput x a u s e

end
end D0.Condensed.Exchange.Reversible

/- End -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

/- The observer receives the stopped archive, the initial budget and
a finite tag. The actual number of successful commands is not reported. -/
def steps (h : ℕ) (x : X) := (cut h (beta x)).length
def endpoint (U : Act) (h : ℕ) (x : X) := U^[steps h x] x

variable {U : Act}

theorem end_step (a : Law U) (n : ℕ) (x : X) :
    endpoint U (n+1) x = endpoint U (n+1-refFee x) (U x) := by
  rw [endpoint,steps,cut_succ,List.length_cons,iterate_succ_apply,endpoint,steps,a]
  rfl

theorem exhausted_run (a : Law U) (h j : ℕ) (enough : h ≤ j) (x : X) :
    (machine U refFee).run (List.replicate j ()) (h,x) = (0,endpoint U h x) := by
  induction j generalizing h x with
  | zero =>
    obtain rfl := Nat.eq_zero_of_le_zero enough
    rw [endpoint,steps,cut_zero]
    rfl
  | succ j ih =>
    rw [List.replicate_succ]
    cases h with
    | zero => exact ih 0 (Nat.zero_le _) _
    | succ h =>
      rw [end_step a]
      have : 1 ≤ refFee x := (cost_bounds _).1
      exact ih _ (by omega : h+1-refFee x ≤ j) _

def Rebuild {T : Type} (U : Act) (h : ℕ) (b : X → T) :=
  ∃ f : X → T → X, ∀ x, f (endpoint U h x) (b x) = x

def Capacity (U : Act) (h K : ℕ) := ∃ b : X → Fin K, Rebuild U h b
def Permanent {T : Type} (U : Act) (b : X → T) := ∀ h, Rebuild U h b

theorem rebuild_iff {T : Type} {b : X → T} {h : ℕ} :
    Rebuild U h b ↔ ∀ x y, endpoint U h x = endpoint U h y → b x = b y → x = y := by
  constructor
  · rintro ⟨f,hf⟩ x y e t
    exact (hf x).symm.trans (by rw [e,t,hf])
  · intro e
    let F : X → X × T := fun x => (endpoint U h x,b x)
    have i : Injective F := fun x y h => e x y (congrArg Prod.fst h) (congrArg Prod.snd h)
    letI : Nonempty X := ⟨embed allA⟩
    exact ⟨fun y t => invFun F (y,t),leftInverse_invFun i⟩

theorem bill_split (U : Act) (n m : ℕ) (x : X) :
    billed U refFee (n+m) x = billed U refFee n x + billed U refFee m (U^[n] x) := by
  induction n generalizing x with
  | zero => simp [billed]
  | succ n ih =>
    rw [Nat.succ_add,billed,ih,billed,iterate_succ_apply,add_assoc]

theorem bill_min (U : Act) (n : ℕ) (x : X) : n ≤ billed U refFee n x := by
  induction n generalizing x with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    rw [billed]
    have h : 1 ≤ refFee x := (cost_bounds _).1
    have := ih (U x)
    omega

theorem amounts (a : Law U) (h : ℕ) (x : X) :
    h ≤ billed U refFee (steps h x) x ∧ billed U refFee (steps h x) x ≤ h+1 := by
  have ok := (criterion U refFee).mpr ⟨rfl,a⟩
  rw [steps,billed_history ok]
  exact cut_weight h _

theorem on_A (h : ℕ) : weightExp (cut h allA) = h := by
  induction h with
  | zero => rw [cut_zero]; rfl
  | succ n ih =>
    rw [cut_succ,weight_cons,show cost (allA 0) = 1 by rfl,show drop allA = allA by rfl,
      Nat.add_sub_cancel,ih,add_comm]

def Edge (U : Act) (x y : X) :=
  U x = y ∧ beta x 0 = true ∧ beta x ≠ allA

theorem ordered (a : Law U) (inj : Injective U) {x y : X} {h : ℕ}
    (e : endpoint U h x = endpoint U h y) (le : steps h y ≤ steps h x) :
    x = y ∨ (Edge U x y ∧ billed U refFee (steps h x) x = h+1 ∧
      billed U refFee (steps h y) y = h) := by
  let k := steps h x - steps h y
  have count : steps h x = k+steps h y := by unfold k; omega
  have hit : U^[k] x = y := by
    unfold endpoint at e
    rw [count,add_comm,iterate_add_apply] at e
    exact (inj.iterate _) e
  have lo := bill_min U k x
  have diff : billed U refFee (steps h x) x =
      billed U refFee k x + billed U refFee (steps h y) y := by rw [count,bill_split,hit]
  have hx := amounts a h x
  have hy := amounts a h y
  by_cases z : k = 0
  · left
    rwa [z,iterate_zero_apply] at hit
  have one : k = 1 := by omega
  have fee : refFee x = 1 := by
    have p : billed U refFee k x = 1 := by omega
    rw [one,billed,billed,add_zero] at p
    exact p
  have start : beta x 0 = true := by
    unfold refFee at fee
    cases e : beta x 0
    · rw [e] at fee
      contradiction
    · rfl
  have notA : beta x ≠ allA := by
    intro same
    have cap : billed U refFee (steps h x) x = h+1 := by omega
    rw [steps,billed_history ((criterion U refFee).mpr ⟨rfl,a⟩),same,on_A] at cap
    omega
  exact Or.inr ⟨⟨by rw [one] at hit; exact hit,start,notA⟩,by omega,by omega⟩

end
end D0.Condensed.Exchange.Reversible

/- Collision -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

def FirstB (s : History) (n : ℕ) := s n = false ∧ ∀ i < n, s i = true

theorem first_exists (s : History) (h : s ≠ allA) : ∃ n, FirstB s n := by
  have ex : ∃ n, s n = false := by
    by_contra! no
    exact h (funext fun n => Bool.eq_true_of_not_eq_false (no n))
  exact ⟨Nat.find ex,Nat.find_spec ex,fun i hi =>
    Bool.eq_true_of_not_eq_false (Nat.find_min ex hi)⟩

theorem first_unique {s : History} {i j : ℕ} (a : FirstB s i) (b : FirstB s j) : i = j := by
  rcases lt_trichotomy i j with h|h|h
  · exact (Bool.false_ne_true (a.1.symm.trans (b.2 _ h))).elim
  · exact h
  · exact (Bool.false_ne_true (b.1.symm.trans (a.2 _ h))).elim

theorem first_tail {s : History} {n : ℕ} (B : FirstB s (n+1)) : FirstB (drop s) n :=
  ⟨B.1,fun i h => B.2 (i+1) (by omega)⟩

theorem two_lengths {n : ℕ} {s : History} (B : FirstB s n) :
    (cut (n+1) s).length = n+1 ∧ (cut (n+2) s).length = n+1 := by
  induction n generalizing s with
  | zero =>
    rw [cut_succ,cut_succ 1 s,B.1,show cost false = 2 by rfl]
    rw [show 0+1-2 = 0 by rfl,cut_zero]
    exact ⟨rfl,rfl⟩
  | succ n ih =>
    obtain ⟨x,y⟩ := ih (first_tail B)
    rw [cut_succ,cut_succ (n+1+1) s,B.2 0 (by omega),show cost true = 1 by rfl,
      Nat.add_sub_cancel,Nat.add_sub_cancel,List.length_cons,List.length_cons,x,y]
    simp

variable {U : Act} {T : Type}

theorem raw_distinct {s : History} {n : ℕ} (B : FirstB s (n+1)) : s ≠ drop s := by
  intro h
  have v := first_tail B
  have e : FirstB s n := h.symm ▸ v
  have := first_unique B e
  omega

/-- A collision is caused by the final codeword straddling the
stopping boundary. Both states lie on the same repeated command path. -/
theorem meet (a : Law U) (x : X) (n : ℕ) (B : FirstB (beta x) (n+1)) :
    x ≠ U x ∧ endpoint U (n+2) x = endpoint U (n+2) (U x) := by
  have ne : x ≠ U x := fun eq => raw_distinct B ((congrArg beta eq).trans (a x))
  refine ⟨ne,?_⟩
  rw [endpoint,endpoint,steps,steps,a,(two_lengths B).1,(two_lengths (first_tail B)).2,
    iterate_succ_apply]

theorem permanent_iff (a : Law U) (inj : Injective U) (b : X → T) :
    Permanent U b ↔ ∀ x, beta x 0 = true → beta x ≠ allA → b x ≠ b (U x) := by
  constructor
  · intro p x head late eq
    obtain ⟨n,h⟩ := first_exists _ late
    cases n with
    | zero => exact Bool.false_ne_true (h.1.symm.trans head)
    | succ n =>
      obtain ⟨ne,endEq⟩ := meet a x n h
      exact ne (rebuild_iff.mp (p _) _ _ endEq eq)
  · intro separate h
    have half {x y : X} (same : endpoint U h x = endpoint U h y)
        (tagEq : b x = b y) (le : steps h y ≤ steps h x) : x = y := by
      rcases ordered a inj same le with e|⟨⟨rfl,start,diff⟩,_⟩
      · exact e
      · exact (separate x start diff tagEq).elim
    apply rebuild_iff.mpr
    intro x y eq hx
    rcases le_total (steps h y) (steps h x) with l|l
    · exact half eq hx l
    · exact (half eq.symm hx.symm l).symm

open scoped Classical in
def fixedBit (x : X) : Bool :=
  if h : beta x ≠ allA then decide ((first_exists _ h).choose % 2 = 1) else false

theorem bit_at (x : X) (n : ℕ) (h : FirstB (beta x) n) :
    fixedBit x = decide (n % 2 = 1) := by
  have ne : beta x ≠ allA := fun e =>
    Bool.false_ne_true (h.1.symm.trans (congrFun e n))
  rw [fixedBit,dif_pos ne,first_unique (first_exists _ ne).choose_spec h]

theorem fixed_enough (a : Law U) (inj : Injective U) : Permanent U fixedBit := by
  apply (permanent_iff a inj _).mpr
  intro x start ne
  obtain ⟨n,h⟩ := first_exists _ ne
  cases n with
  | zero => exact (Bool.false_ne_true (h.1.symm.trans start)).elim
  | succ n =>
    have tail : FirstB (beta (U x)) n := by rw [a]; exact first_tail h
    rw [bit_at x _ h,bit_at _ _ tail]
    simp only [ne_eq,decide_eq_decide]
    omega

end
end D0.Condensed.Exchange.Reversible

/- Size -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

variable {U : Act}

/-- At a stated budget the real overhang of the final codeword is
sufficient. This is a finite-stage bit, with no search for a future B. -/
def flag (h : ℕ) (x : X) : Bool :=
  match h with
  | 0 => false
  | n+1 => tape (beta x) n

theorem finite_flag (h : ℕ) : ReadsAt (stage h) (flag h) := by
  cases h with
  | zero => exact ⟨fun _ => false,fun _ => rfl⟩
  | succ n =>
    exact read_of_prefix _ (f:=fun s => tape s n) (fun s t h =>
      (cut_eq_iff_tape _ _ _).mp (cut_of_agree _ h) n (by omega))

theorem paid_all (a : Law U) (h : ℕ) (x : X) :
    billed U refFee (steps h x) x = h + if flag h x then 1 else 0 := by
  cases h with
  | zero => rw [steps,cut_zero]; rfl
  | succ n => exact bill_overhang ((criterion _ _).mpr ⟨rfl,a⟩) n x

theorem flag_enough (a : Law U) (inj : Injective U) (h : ℕ) :
    Rebuild U h (flag h) := by
  have half {x y : X} (e : endpoint U h x = endpoint U h y) (bit : flag h x = flag h y)
      (le : steps h y ≤ steps h x) : x = y := by
    rcases ordered a inj e le with eq|⟨_,hx,hy⟩
    · exact eq
    · rw [paid_all a,bit,← paid_all a,hy] at hx
      omega
  apply rebuild_iff.mpr
  intro x y e same
  rcases le_total (steps h y) (steps h x) with l|l
  · exact half e same l
  · exact (half e.symm same.symm l).symm

def lateB (n : ℕ) : History := fun j => decide (j ≠ n)
theorem lateB_at (n : ℕ) : FirstB (lateB n) n :=
  ⟨by simp [lateB],fun _ h => decide_eq_true (Nat.ne_of_lt h)⟩

theorem need_two (a : Law U) (n : ℕ) {K : ℕ} (ok : Capacity U (n+2) K) : 2 ≤ K := by
  let x := embed (lateB (n+1))
  have b : FirstB (beta x) (n+1) := by unfold x; rw [beta_embed]; exact lateB_at _
  obtain ⟨ne,e⟩ := meet a x n b
  obtain ⟨c,p⟩ := ok
  have apart : c x ≠ c (U x) := fun q => ne (rebuild_iff.mp p _ _ e q)
  by_contra! low
  exact apart (Fin.ext (by omega))

theorem budget_minimum (a : Law U) (inj : Injective U) (h K : ℕ) :
    Capacity U h K ↔ (if h < 2 then 1 else 2) ≤ K := by
  constructor
  · intro ok
    split
    · obtain ⟨b,_⟩ := ok
      exact Nat.zero_lt_of_lt (b (embed allA)).isLt
    · rename_i later
      obtain ⟨n,rfl⟩ := Nat.exists_eq_add_of_le (Nat.le_of_not_gt later)
      rw [add_comm] at ok
      exact need_two a _ ok
  · intro le
    split at le
    · rename_i early
      refine ⟨fun _ => ⟨0,le⟩,rebuild_iff.mpr ?_⟩
      intro x y e _
      match h with
      | 0 => rw [endpoint,endpoint,steps,steps,cut_zero,cut_zero] at e; exact e
      | 1 =>
        have step (z : X) : steps 1 z = 1 := by
          have := cost_bounds (beta z 0)
          rw [steps,cut_succ,show 0+1-cost (beta z 0) = 0 by omega,cut_zero]
          rfl
        rw [endpoint,endpoint,step,step] at e
        exact inj e
      | _+2 => omega
    · let f := Fintype.equivFin Bool
      have size : Fintype.card Bool ≤ K := by simpa using le
      refine ⟨fun x => Fin.castLE size (f (flag h x)),rebuild_iff.mpr ?_⟩
      intro x y same e
      exact rebuild_iff.mp (flag_enough a inj h) _ _ same (f.injective (Fin.ext (congrArg (fun a : Fin K => a.val) e)))

/-- For the erasing law the final complete archive carries exactly the
unconsumed visible suffix and the unchanged lower and past coordinates. -/
theorem erasing (u : List Bool) (z : Sheet 0) (s t : History) :
    erase^[u.length] (point (z,prepend u s,t)) = point (z,s,t) := by
  induction u with
  | nil => rfl
  | cons b u ih =>
    rw [List.length_cons,iterate_succ_apply,prepend]
    have e : erase (point (z,put b (prepend u s),t)) = point (z,prepend u s,t) := by
      simp [erase,beta_point]
    rwa [e]

theorem pull (h : ℕ) (x : X) :
    point (mark (endpoint erase h x),prepend (cut h (beta x)) (beta (endpoint erase h x)),
      past (endpoint erase h x)) = x := by
  obtain ⟨t,e⟩ := cut_prefix h (beta x)
  have z : endpoint erase h x = point (mark x,t,past x) := by
    have y : x = point (mark x,prepend (cut h (beta x)) t,past x) :=
      (assemble x).symm.trans (congrArg (fun u => point (mark x,u,past x)) e)
    exact (congrArg (erase^[(cut h (beta x)).length]) y).trans (erasing _ _ _ _)
  simp only [z,mark_point,beta_point,past_point,← e,assemble]

theorem erase_minimum (h K : ℕ) : Capacity erase h K ↔ Nat.fib (h+2) ≤ K := by
  let token (x : X) : Fin (count h) := cutEquiv h ⟨_,beta x,rfl⟩
  constructor
  · rintro ⟨b,p⟩
    let z : Sheet 0 := ⟨0,by decide⟩
    let row (i : Fin (count h)) :=
      point (z,prepend ((cutEquiv h).symm i).val allA,allA)
    have info (i : Fin (count h)) : cut h (beta (row i)) = ((cutEquiv h).symm i).val := by
      unfold row
      rw [beta_point]
      change cut h (prepend _ allA) = _
      generalize (cutEquiv h).symm i = v
      obtain ⟨_,s,rfl⟩ := v
      exact cut_prepend _ _ _
    have done (i : Fin (count h)) : endpoint erase h (row i) = point (z,allA,allA) := by
      rw [endpoint,steps,info]
      exact erasing _ _ _ _
    have inj : Injective (b ∘ row) := by
      intro i j e
      have eq := rebuild_iff.mp p _ _ ((done i).trans (done j).symm) e
      apply (cutEquiv h).symm.injective
      apply Subtype.ext
      rw [← info,← info,eq]
    simpa only [Fintype.card_fin] using Fintype.card_le_of_injective _ inj
  · intro le
    refine ⟨fun x => Fin.castLE le (token x),rebuild_iff.mpr ?_⟩
    intro x y same t
    have eq : token x = token y := Fin.ext (congrArg (fun a : Fin K => a.val) t)
    have ok : cut h (beta x) = cut h (beta y) :=
      congrArg Subtype.val ((cutEquiv h).injective eq)
    exact (pull h x).symm.trans (by rw [same,ok,pull])

end
end D0.Condensed.Exchange.Reversible

/- Static -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

open Filter Topology

theorem no_continuous_backup {T : Type} [TopologicalSpace T] [DiscreteTopology T]
    (b : X → T) (hb : Continuous b) : ¬ Permanent (save false) b := by
  intro ok
  have separate := (permanent_iff (visible false) (motion false).injective b).mp ok
  let z : Sheet 0 := ⟨0,by decide⟩
  let f := fun s : History => b (point (z,s,allA))
  have cont : Continuous f := hb.comp (continuous_point.comp
    (continuous_const.prodMk (continuous_id.prodMk continuous_const)))
  have atA := ((IsLocallyConstant.iff_continuous f).mpr cont).eventually_eq allA
  have near := (tendsto_padA (put false allA)).eventually atA
  obtain ⟨N,hN⟩ := eventually_atTop.1 near
  let s := padA N (put false allA)
  let x := point (z,put true s,allA)
  have start : beta x 0 = true := by simp [x,beta_point]
  have late : beta x ≠ allA := by
    intro e
    have wrong : s N = true := by
      have eq := congrFun e (N+1)
      simp only [x,beta_point] at eq
      exact eq
    rw [show s N = false from padA_next _ _] at wrong
    exact Bool.false_ne_true wrong
  have eq : save false x = point (z,s,allA) := by
    simp only [save,x,mark_point,beta_point,past_point,drop_put,put_zero,stash,if_neg Bool.false_ne_true]
    have yes : put true allA = allA := put_drop allA
    rw [yes]
  apply separate _ start late
  rw [eq]
  exact (hN (N+1) (Nat.le_succ _)).trans (hN N le_rfl).symm

def phaseBit (x : X) := past x 0

theorem phase_finite : ReadsAt (stage 1) phaseBit :=
  ⟨fun v => phaseBit (sample 1 v),fun _ => old_bit 0 (sample_at _ _)⟩

theorem phase_continuous : Continuous phaseBit := (continuous_apply _).comp continuous_past

theorem phase_suffices : Permanent (save true) phaseBit := by
  apply (permanent_iff (visible true) (motion true).injective _).mpr
  intro x _ _
  rw [phaseBit,phaseBit,saved]
  exact (Bool.not_ne_self _).symm

theorem count_lower (n : ℕ) : n+1 ≤ count n := by
  induction n with
  | zero => decide
  | succ n ih =>
    have pos : 1 ≤ count (n-1) := Nat.fib_pos.mpr (by omega)
    rw [count_succ]
    omega

theorem no_fixed_erase (K : ℕ) (b : X → Fin K) : ¬ Permanent erase b := by
  intro ok
  have h : count K ≤ K := (erase_minimum K _).mp ⟨b,ok K⟩
  have := count_lower K
  omega

theorem three_laws (h K : ℕ) (large : 2 ≤ h) :
    (∀ p x t w, ask (save p) refFee t x w = ask erase refFee t x w) ∧
    (Capacity erase h K ↔ Nat.fib (h+2) ≤ K) ∧
    (∀ p, Capacity (save p) h K ↔ 2 ≤ K) ∧
    Permanent (save false) fixedBit ∧
    (∀ b : X → Fin K, Continuous b → ¬ Permanent (save false) b) ∧
    (Permanent (save true) phaseBit ∧ ReadsAt (stage 1) phaseBit) := by
  refine ⟨fun p => indistinguishable (visible p) loss,erase_minimum _ _,?_,
    fixed_enough (visible _) (motion false).injective,no_continuous_backup,
    phase_suffices,phase_finite⟩
  exact fun p => by rw [budget_minimum (visible p) (motion p).injective,if_neg (by omega)]

end
end D0.Condensed.Exchange.Reversible
