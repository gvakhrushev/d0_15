import D0Action

/- Extension -/
/-!
Realize a balanced supply of letters without changing anything detectable
at an earlier archive coordinate. Every adjacent projection is used.
-/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

abbrev slots (n : ℕ) := (archiveTower n).modes

theorem more_slots : StrictMono slots := strictMono_nat_of_lt_succ spectral_modes_strictly_increase

theorem proj_back {i j : ℕ} {x y : X} (h : i ≤ j)
    (eq : archiveStageProj j x = archiveStageProj j y) :
    archiveStageProj i x = archiveStageProj i y := by
  induction h with
  | refl => exact eq
  | @step k _ ih =>
    apply ih
    rw [← archiveStageProj_compat,← archiveStageProj_compat k y,eq]

theorem read_equal {m : ℕ} {Z : Type*} {f : X → Z}
    (r : ReadsAt m f) {x y : X} (e : archiveStageProj m x = archiveStageProj m y) :
    f x = f y := by
  obtain ⟨g,hg⟩ := r
  exact (hg x).symm.trans ((congrArg g e).trans (hg y))

theorem same_prefix {k : ℕ} {x y : X}
    (e : archiveStageProj (stage k) x = archiveStageProj (stage k) y) :
    Agree k (beta x) (beta y) :=
  fun j hj => congrFun (read_equal (prefix_stage k) e) ⟨j,hj⟩

theorem quiet {i j r : ℕ} {x : X} (le : i ≤ j) (small : r < slots i)
    (e : (archiveStageProj j x).val = r) : (archiveStageProj i x).val = r := by
  induction le with
  | refl => exact e
  | @step k le ih =>
    apply ih
    rw [← archiveStageProj_compat]
    change (archiveStageProj (k+1) x).val % slots k = r
    rw [e,Nat.mod_eq_of_lt (lt_of_lt_of_le small (more_slots.monotone le))]

theorem both_fit (k : ℕ) : slots (stage k) + slots (threshold k) ≤ slots (stage (k+1)) := by
  let l := stage k + 2
  change l^4 + (l^2 + 3)^4 ≤ (l^2 + 4)^4
  calc
    _ ≤ l^4 + (l^2 + 3)^4 + (4*l^6 + 41*l^4 + 148*l^2 + 175) := Nat.le_add_right _ _
    _ = _ := by ring

def added (k : ℕ) (v : ArchivePoints (stage k)) (b : Bool) :
    ArchivePoints (stage (k+1)) :=
  ⟨v.val + (if b then 0 else slots (threshold k)), by
    have h : v.val < slots (stage k) := v.isLt
    change _ < slots (stage (k+1))
    have := both_fit k
    cases b <;> simp only [Bool.false_eq_true,↓reduceIte] <;> omega⟩

theorem beta_at (k : ℕ) (x : X) :
    beta x k = decide ((archiveStageProj (stage (k+1)) x).val < slots (threshold k)) := by
  rw [stage_succ]
  rfl

theorem added_correct (k : ℕ) (v : ArchivePoints (stage k)) (b : Bool) (y : X)
    (e : archiveStageProj (stage (k+1)) y = added k v b) :
    archiveStageProj (stage k) y = v ∧ beta y k = b := by
  have small : v.val < slots (stage k) := v.isLt
  have sm := small.trans (more_slots (before_threshold k))
  constructor
  · apply Fin.ext
    apply quiet (before_threshold k).le small
    rw [← archiveStageProj_compat]
    change (archiveStageProj (threshold k+1) y).val % slots (threshold k) = v.val
    rw [← stage_succ,e]
    cases b <;> simp [added,Nat.mod_eq_of_lt sm]
  · rw [beta_at,e]
    cases b <;> simp [added,sm]

theorem extend_one (k : ℕ) (b : Bool) (x : X) :
    ∃ y, archiveStageProj (stage k) y = archiveStageProj (stage k) x ∧ beta y k = b := by
  obtain ⟨y,hy⟩ := archive_coordinate_surjective _ (added k (archiveStageProj (stage k) x) b)
  exact ⟨y,added_correct _ _ _ y hy⟩

def project (n : ℕ) (v : ArchivePoints n) (i : ℕ) : ArchivePoints i :=
  if h : n ≤ i then ⟨v.val, lt_of_lt_of_le v.isLt (more_slots.monotone h)⟩ else
    archiveStageProj i ((archive_coordinate_surjective n) v).choose

theorem project_at (n : ℕ) (v : ArchivePoints n) :
    project n v n = v := by simp [project]

theorem project_down (n : ℕ) (v : ArchivePoints n) (i : ℕ) (h : i ≤ n) :
    project n v i = archiveStageProj i ((archive_coordinate_surjective n) v).choose := by
  rcases h.eq_or_lt with h|h
  · subst i
    rw [project_at]
    exact ((archive_coordinate_surjective n v).choose_spec).symm
  · simp [project,h.not_ge]

theorem project_compat (n : ℕ) (v : ArchivePoints n) (i : ℕ) :
    archiveProjection i (project n v (i+1)) = project n v i := by
  rcases lt_or_ge i n with h|h
  · rw [project_down _ _ _ h,project_down _ _ _ h.le,archiveStageProj_compat]
  · apply Fin.ext
    change (project n v (i+1)).val % slots i = (project n v i).val
    simp only [project,dif_pos h,dif_pos (Nat.le_succ_of_le h)]
    exact Nat.mod_eq_of_lt (lt_of_lt_of_le v.isLt (more_slots.monotone h))

def sample (m : ℕ) (v : ArchivePoints (stage m)) :=
  archiveHomeomorph.symm ⟨project _ v,project_compat _ v⟩

theorem sample_proj (m : ℕ) (v : ArchivePoints (stage m)) (i : ℕ) :
    archiveStageProj i (sample m v) = project _ v i := by
  change (archiveHomeomorph (sample m v)).val i = _
  rw [sample,archiveHomeomorph.apply_symm_apply]

theorem sample_at (m : ℕ) (v : ArchivePoints (stage m)) :
    archiveStageProj (stage m) (sample m v) = v :=
  (sample_proj _ _ _).trans (project_at _ _)

theorem sample_tail (m : ℕ) (v : ArchivePoints (stage m)) (j : ℕ) (h : m ≤ j) :
    beta (sample m v) j = true := by
  rw [beta_at,sample_proj,decide_eq_true_eq]
  simp only [project,dif_pos (stage_strict.monotone (Nat.le_succ_of_le h))]
  exact lt_of_lt_of_le v.isLt (more_slots.monotone
    ((stage_strict.monotone h).trans (before_threshold j).le))

/-- A prescribed finite sequence can be written above *any* complete
lower coordinate. No factorization of the action through beta is assumed. -/
theorem fill {n m : ℕ} (le : n ≤ m) (x : X) (s : History) (eq : Agree n (beta x) s) :
    ∃ y, archiveStageProj (stage n) y = archiveStageProj (stage n) x ∧ Agree m (beta y) s := by
  induction le with
  | refl => exact ⟨x,rfl,eq⟩
  | @step k h ih =>
    obtain ⟨z,hz,ok⟩ := ih
    obtain ⟨y,e,b⟩ := extend_one k (s k) z
    refine ⟨y,(proj_back (stage_strict.monotone h) e).trans hz,?_⟩
    intro j hj
    rcases lt_or_eq_of_le (Nat.le_of_lt_succ hj) with l|r
    · exact (same_prefix e _ l).trans (ok _ l)
    · exact r.symm ▸ b

theorem write_sample {n m : ℕ} (le : n ≤ m) (x : X) (s : History)
    (eq : Agree n (beta x) s) (tail : ∀ j ≥ m, s j = true) :
    ∃ v, archiveStageProj (stage n) (sample m v) = archiveStageProj (stage n) x ∧
      beta (sample m v) = s := by
  obtain ⟨y,hy,ok⟩ := fill le x s eq
  let v := archiveStageProj (stage m) y
  have e : archiveStageProj (stage m) (sample m v) = archiveStageProj (stage m) y := sample_at _ _
  refine ⟨v,(proj_back (stage_strict.monotone le) e).trans hy,?_⟩
  funext i
  rcases lt_or_ge i m with l|r
  · exact (same_prefix e _ l).trans (ok i l)
  · exact (sample_tail _ _ _ r).trans (tail i r).symm

end
end D0.Condensed.Exchange

/- Balance -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

def row (a b : Bool) (u v w : List Bool) :=
  a :: (u ++ (b :: (v ++ ((!b) :: w))))

def ballast (a : Bool) (u v w : List Bool) := (row a true u v w).map Bool.not

def order (a b : Bool) (u v w : List Bool) := row a b u v w ++ ballast a u v w

lemma row_length (a b : Bool) (u v w : List Bool) :
    (row a b u v w).length = u.length + v.length + w.length + 3 := by
  simp only [row,List.length_cons,List.length_append]
  omega

theorem other_arm (a : Bool) (u v w : List Bool) :
    (row a false u v w).Perm (row a true u v w) := by
  apply List.Perm.cons
  apply List.Perm.append_left
  exact (List.perm_middle.cons false).trans
    ((List.Perm.swap _ _ _).trans (List.perm_middle.symm.cons true))

lemma complement_count (w : List Bool) (b : Bool) :
    (w ++ w.map Bool.not).count b = w.length := by
  rw [List.count_append]
  induction w with
  | nil => rfl
  | cons c w ih =>
    cases c <;> cases b <;> simp at * <;> omega

theorem inventory (a b : Bool) (u v w : List Bool) (n : ℕ)
    (h : u.length + v.length + w.length + 3 = n) :
    (order a b u v w).length = 2*n ∧
    (∀ c, (order a b u v w).count c = n) ∧ weightExp (order a b u v w) = 3*n := by
  have same : (order a b u v w).Perm (order a true u v w) := by
    cases b
    · exact (other_arm a u v w).append_right _
    · exact List.Perm.refl _
  have count (c : Bool) : (order a b u v w).count c = n := by
    rw [same.count_eq c]
    exact (complement_count _ _).trans ((row_length _ _ _ _ _).trans h)
  have total (p : List Bool) : weightExp p = p.count true + 2 * p.count false := by
    induction p with
    | nil => rfl
    | cons b p ih =>
      cases b <;> simp [cost,ih] <;> omega
  refine ⟨?_,count,?_⟩
  · simp only [order,ballast,List.length_append,List.length_map,row_length,h]
    omega
  · rw [total, count,count]
    omega

def inOrder (a b : Bool) (u v w : List Bool) := prepend (order a b u v w) allA

/-- A single finite inventory, two positions exchanged. They must be
adjacent or include the final slot of the editable part. -/
def Campaign (U : Act) (d : Charge) (L H : ℕ) : Prop :=
  ∀ (a : Bool) (u v w : List Bool), u.length + v.length + w.length + 3 = L+1 →
    (v = [] ∨ w = []) → weightExp u + 1 ≤ H → ∀ x y : ArchivePoints (stage (2*(L+1))),
    beta (sample _ x) = inOrder a true u v w →
    beta (sample _ y) = inOrder a false u v w →
    Separates (spare d (Due a u) (sample _ x) (sample _ y))
      (beta (U (sample _ x))) (beta (U (sample _ y)))

theorem order_form (a b : Bool) (u v w : List Bool) :
    inOrder a b u v w = put a (prepend u (put b (prepend v
      (put (!b) (prepend w (prepend (ballast a u v w) allA)))))) := by
  simp only [inOrder,order,row,add_prefix,prepend]

theorem model_campaign {U : Act} (law : ∀ x, beta (U x) = drop (beta x)) (L H : ℕ) :
    Campaign U refFee L H := by
  intro a u v w _ _ _ x y hx hy
  rw [order_form] at hx hy
  apply separates_iff.mpr
  rw [ref_spare hx hy,law,law,hx,hy,drop_put,drop_put]
  apply cut_ne_at
  rw [at_cut,at_cut]
  simp

end
end D0.Condensed.Exchange

/- Bridge -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

inductive Change where
  | single
  | adjacent

def extra : Change → ℕ
  | .single => 0
  | .adjacent => 1

def rest (b : Bool) : Change → History → History
  | .single,s => s
  | .adjacent,s => put (!b) s

def side (a b : Bool) (u : List Bool) (c : Change) (s : History) :=
  put a (prepend u (put b (rest b c s)))

lemma get_list (s : History) (m : ℕ) : ∃ (v : List Bool) (t : History),
    v.length = m ∧ s = prepend v t := by
  induction m generalizing s with
  | zero => exact ⟨[],s,rfl,rfl⟩
  | succ m ih =>
    obtain ⟨a,t,rfl⟩ := split_history s
    obtain ⟨v,r,h,p⟩ := ih t
    exact ⟨a::v,r,by simp [h],by rw [p]; rfl⟩

lemma agree_front (u : List Bool) {s t : History} {j : ℕ} (e : Agree j s t) :
    Agree (u.length+j) (prepend u s) (prepend u t) := by
  induction u with
  | nil => simpa [prepend]
  | cons a u ih =>
    rw [List.length_cons, Nat.succ_add]
    exact (agree_put _ _ _ _ _).mpr ⟨rfl,ih⟩

lemma same_front (u : List Bool) (s t : History) :
    Agree u.length (prepend u s) (prepend u t) := agree_front u (agree_zero s t)

lemma constant_tail (u : List Bool) (j : ℕ) (h : u.length ≤ j) :
    prepend u allA j = true := by
  induction u generalizing j with
  | nil => rfl
  | cons a u ih =>
    rw [List.length_cons] at h
    cases j with
    | zero => omega
    | succ j => exact ih j (by omega)

theorem design {L : ℕ} (a : Bool) (u : List Bool) (c : Change) (s : History)
    (le : u.length + 2 + extra c ≤ L) :
    ∃ v w : List Bool, u.length + v.length + w.length + 3 = L+1 ∧
      (v = [] ∨ w = []) ∧ ∀ b, Agree L (side a b u c s) (inOrder a b u v w) := by
  cases c
  · change u.length+2+0 ≤ L at le
    obtain ⟨v,t,hv,rfl⟩ := get_list s (L - (u.length+2))
    refine ⟨v,[],by simp only [List.length_nil]; omega,.inr rfl,?_⟩
    intro b
    rw [order_form,show L = u.length+(v.length+1)+1 by omega]
    apply (agree_put _ _ _ _ _).mpr
    refine ⟨rfl,agree_front u ?_⟩
    exact (agree_put _ _ _ _ _).mpr ⟨rfl,same_front v _ _⟩
  · change u.length+2+1 ≤ L at le
    obtain ⟨p,t,hp,rfl⟩ := get_list s (L - (u.length+3))
    refine ⟨[],p ++ [true],by simp only [List.length_nil,List.length_append,List.length_cons]; omega,.inl rfl,?_⟩
    intro b
    rw [order_form,add_prefix p,show L = u.length+(p.length+1+1)+1 by omega]
    apply (agree_put _ _ _ _ _).mpr
    refine ⟨rfl,agree_front u ?_⟩
    apply (agree_put _ _ _ _ _).mpr
    exact ⟨rfl,(agree_put _ _ _ _ _).mpr ⟨rfl,same_front p _ _⟩⟩

theorem on_sheet {L : ℕ} {a b : Bool} {u v w : List Bool} {x : X}
    (size : u.length+v.length+w.length+3 = L+1)
    (eq : Agree L (beta x) (inOrder a b u v w)) :
    ∃ z, archiveStageProj (stage L) (sample (2*(L+1)) z) = archiveStageProj (stage L) x ∧
      beta (sample (2*(L+1)) z) = inOrder a b u v w :=
  write_sample (by omega) x _ eq fun j hj =>
    constant_tail _ _ ((inventory a b u v w _ size).1.le.trans hj)

end
end D0.Condensed.Exchange

/- SampleChecks -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

/-- Only one fee predicate has to settle at this stage. Its value
is unspecified. No names of the future answers are prescribed. -/
def Screen (U : Act) (d : Charge) (L H : ℕ) :=
  ReadsAt (stage L) (fun x => (decide (d x ≤ refFee x),cut H (beta (U x))))

variable {U : Act} {d : Charge} {L H : ℕ}

theorem matched (C : Campaign U d L H) {a : Bool} {u : List Bool}
    {c : Change} {s : History} {x y : X} (length : u.length+2+extra c ≤ L) (clock : weightExp u + 1 ≤ H)
    (hx : beta x = side a true u c s)
    (hy : beta y = side a false u c s) :
    ∃ p q, archiveStageProj (stage L) p = archiveStageProj (stage L) x ∧
      archiveStageProj (stage L) q = archiveStageProj (stage L) y ∧
      beta p 0 = a ∧ beta q 0 = a ∧
      cut (spare d (Due a u) p q) (beta (U p)) ≠ cut (spare d (Due a u) p q) (beta (U q)) := by
  obtain ⟨v,w,size,mode,h⟩ := design a u c s length
  obtain ⟨i,ei,hi⟩ := on_sheet (x := x) (a := a) (b := true) size (hx ▸ h true)
  obtain ⟨j,ej,hj⟩ := on_sheet (x := y) (a := a) (b := false) size (hy ▸ h false)
  refine ⟨sample _ i,sample _ j,ei,ej,?_,?_,separates_iff.mp (C a u v w size mode clock i j hi hj)⟩
  · rw [hi,order_form,put_zero]
  · rw [hj,order_form,put_zero]

theorem pair_bound (C : Campaign U d L H) (S : Screen U d L H) (h : 2 ≤ L) (pos : 1 ≤ H)
    {a : Bool} {s : History} {x y : X}
    (hx : beta x = put a (put true s)) (hy : beta y = put a (put false s)) :
    d x ≤ refFee x ∧ d y ≤ refFee y := by
  obtain ⟨p,q,ep,eq,hp,hq,n⟩ := matched (a:=a) (u:=[]) (c:=.single) (s:=s) C h pos hx hy
  have pos : 0 < spare d (Due a []) p q := by
    by_contra! z
    exact n (by rw [Nat.eq_zero_of_le_zero z,cut_zero,cut_zero])
  simp only [spare,Due,weightExp] at pos
  have l : d p ≤ refFee p := by rw [refFee,hp]; omega
  have r : d q ≤ refFee q := by rw [refFee,hq]; omega
  have fl := congrArg Prod.fst (read_equal S ep)
  have fr := congrArg Prod.fst (read_equal S eq)
  simp only [l,r,decide_true,true_eq_decide_iff] at fl fr
  exact ⟨fl,fr⟩

theorem upper_finite (C : Campaign U d L H) (S : Screen U d L H) (h : 2 ≤ L) (pos : 1 ≤ H) (x : X) :
    d x ≤ refFee x := by
  obtain ⟨a,s,ha⟩ := split_history (beta x)
  obtain ⟨b,t,rfl⟩ := split_history s
  cases b
  · exact (pair_bound C S h pos (beta_embed (put a (put true t))) ha).2
  · exact (pair_bound C S h pos ha (beta_embed (put a (put false t)))).1

theorem levelA (r : Receipt U d 1) (upper : ∀ x, d x ≤ refFee x)
    {x y : X} (hx : beta x 0 = true) (hy : beta y 0 = true) : d x = d y := by
  have l := upper x
  have m := upper y
  rw [refFee,hx] at l
  rw [refFee,hy] at m
  change d x ≤ 1 at l
  change d y ≤ 1 at m
  have e := congrArg Prod.snd (one_budget r x y (hx.trans hy.symm))
  by_contra! ne
  rcases lt_or_gt_of_ne ne with h|h
  · simp [old,show d x < 1 by omega,show ¬ d y < 1 by omega] at e
  · simp [old,show d y < 1 by omega,show ¬ d x < 1 by omega] at e

theorem price_finite (C : Campaign U d L H) (S : Screen U d L H)
    (hl : 3 ≤ L) (hh : 2 ≤ H)
    (r : Receipt U d 1) (t : Receipt U d 2) (v : Visits U) : d = refFee := by
  have upper := upper_finite C S (by omega) (by omega)
  apply price_by_pair upper _ r t v
  obtain ⟨p,q,ep,eq,hp,hq,n⟩ := matched (a:=true) (u:=[]) (c:=.adjacent) (s:=allA)
    (x:=rootA) (y:=rootB) C hl (show 1 ≤ H by omega) (beta_embed _) (beta_embed _)
  rw [spare,levelA r upper hp (show beta rootA 0 = true by simp [rootA]),
    levelA r upper hq (show beta rootB 0 = true by simp [rootB])] at n
  have l := congrArg Prod.snd (read_equal S ep)
  have m := congrArg Prod.snd (read_equal S eq)
  let j := 2 - max (d rootA) (d rootB)
  have le : j ≤ H := (Nat.sub_le _ _).trans hh
  intro bad
  exact n ((coarsen le l).trans (bad.trans (coarsen le m).symm))

theorem screened {a : Bool} {u : List Bool} {c : Change} {s : History} {x y : X}
    (C : Campaign U refFee L H) (S : Screen U refFee L H)
    (len : u.length+2+extra c ≤ L) (le : weightExp u + 1 ≤ H)
    (hx : beta x = side a true u c s) (hy : beta y = side a false u c s) :
    cut (weightExp u+1) (beta (U x)) ≠ cut (weightExp u+1) (beta (U y)) := by
  obtain ⟨p,q,ep,eq,hp,hq,n⟩ := matched C len le hx hy
  simp only [spare,Due,refFee,hp,hq,max_self,Nat.add_sub_cancel_left] at n
  exact fun e => n ((coarsen le (congrArg Prod.snd (read_equal S ep))).trans
    (e.trans (coarsen le (congrArg Prod.snd (read_equal S eq))).symm))

end
end D0.Condensed.Exchange

/- Rigidity -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

def Cross (F : Rel) (N : ℕ) :=
  ∀ (u : List Bool) (c : Change) (s p q : History), weightExp u+1+extra c ≤ N →
    F (prepend u (put true (rest true c s))) p →
    F (prepend u (put false (rest false c s))) q →
    cut (weightExp u+1) p ≠ cut (weightExp u+1) q

theorem forks {F : Rel} {N : ℕ} (T : Cross F N) (h : 2 ≤ N) {p q z s : History}
    (hp : F (put true (put true s)) p)
    (hq : F (put true (put false s)) q)
    (hz : F (put false (put true s)) z) :
    p 0 = true ∧ q 0 = true ∧ z 0 = false :=
  orientation (one.mp (T [] .single (put true s) p z (by change 1 ≤ N; omega) hp hz))
    (one.mp (T [] .adjacent s q z h hq hz)) (T [true] .single s p q h hp hq)

theorem anchored {F : Rel} {N : ℕ} (P : Full F) (T : Cross F N)
    (h : 2 ≤ N) {s w : History} (hw : F s w) : w 0 = s 0 := by
  obtain ⟨a,r,rfl⟩ := split_history s
  obtain ⟨b,t,rfl⟩ := split_history r
  obtain ⟨p,hp⟩ := P (put true (put true t))
  obtain ⟨q,hq⟩ := P (put true (put false t))
  obtain ⟨z,hz⟩ := P (put false (put true t))
  rw [put_zero]
  cases a <;> cases b
  · have eq := (forks T h hp hq hz).2.1
    have n := one.mp (T [] .single (put false t) q w (by change 1 ≤ N; omega) hq hw)
    exact Bool.eq_false_iff.mpr (fun e => n (eq.trans e.symm))
  · exact (forks T h hp hq hw).2.2
  · exact (forks T h hp hw hz).2.1
  · exact (forks T h hw hq hz).1

theorem cross_cut {F : Rel} (P : Full F) (n : ℕ) (T : Cross F (n+1))
    {s w : History} (hw : F s w) : cut n w = cut n s := by
  induction n using Nat.strong_induction_on generalizing F s w with
  | h n ih =>
    cases n with
    | zero => simp
    | succ k =>
      have a := anchored P T (by omega) hw
      rw [cut_succ,cut_succ k s,a]
      by_cases enough : cost (s 0) ≤ k+1
      · have full : Full (below F (s 0)) := by
          intro t
          obtain ⟨p,hp⟩ := P (put (s 0) t)
          have e : p 0 = s 0 := anchored (s:=put (s 0) t) P T (by omega) hp
          refine ⟨drop p,?_⟩
          unfold below
          rwa [show put (s 0) (drop p) = p from e ▸ put_drop p]
        have low : below F (s 0) (drop s) (drop w) := by
          unfold below
          rw [put_drop,show put (s 0) (drop w) = w from a ▸ put_drop w]
          exact hw
        apply congrArg (List.cons _)
        refine ih _ (smaller k _) full ?_ low
        intro u c v p q le hp hq e
        apply T (s 0 :: u) c v (put (s 0) p) (put (s 0) q)
          (by rw [weight_cons]; omega) hp hq
        rw [cut_put,cut_put,weight_cons,
          show cost (s 0)+weightExp u+1-cost (s 0) = weightExp u+1 by omega,e]
      · rw [show k+1-cost (s 0) = 0 by omega,cut_zero,cut_zero]

theorem count_le (u : List Bool) : u.length ≤ weightExp u := by
  induction u with
  | nil => exact Nat.zero_le _
  | cons a u ih =>
    have := cost_bounds a
    rw [List.length_cons,weight_cons]
    omega

variable {U : Act} {d : Charge} {L H : ℕ}

theorem campaign_cross (C : Campaign U refFee L H) (S : Screen U refFee L H)
    (le : H+1 ≤ L) (a : Bool) : Cross (fibre U a) H := by
  rintro u c s p q n ⟨x,hx,rfl⟩ ⟨y,hy,rfl⟩
  have := count_le u
  exact screened (a:=a) (u:=u) (c:=c) (s:=s) C S (by omega) (by omega) hx hy

theorem campaign_law (C : Campaign U d L H) (S : Screen U d L H)
    (wide : H+1 ≤ L) (h : 2 ≤ H) (r : Receipt U d 1) (t : Receipt U d 2) (v : Visits U) :
    d = refFee ∧ ∀ x, cut (H-1) (beta (U x)) = cut (H-1) (drop (beta x)) := by
  have e := price_finite C S (by omega) h r t v
  subst d
  refine ⟨rfl,fun x => ?_⟩
  have f : fibre U (beta x 0) (drop (beta x)) (beta (U x)) := ⟨x,(put_drop _).symm,rfl⟩
  have T := campaign_cross C S wide (beta x 0)
  exact cross_cut (fibre_full _ _) (H-1) (by rwa [show H-1+1 = H by omega]) f

theorem campaign_programs (C : Campaign U d L H) (S : Screen U d L H)
    (wide : H+1 ≤ L) (h : 2 ≤ H) (r : Receipt U d 1) (t : Receipt U d 2) (v : Visits U) :
    d = refFee ∧ VisibleDeletion U H ∧ ∀ k ≤ H, ∀ x w,
      (machine U d).profile (k,x) w () = target.profile (pack (k,beta x)) w () := by
  obtain ⟨fee,law⟩ := campaign_law C S wide h r t v
  subst d
  have ok : VisibleDeletion U H := fun x =>
    coarsen (Nat.sub_le_sub_left (cost_bounds _).1 H) (law x)
  refine ⟨rfl,ok,?_⟩
  intro k le x w
  rw [transfer]
  exact (sameAnswers_iff U k).mpr (ok.mono le) x w

end
end D0.Condensed.Exchange

/- Catalogue -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

abbrev Sheet (L : ℕ) := ArchivePoints (stage L)

/-- The first raw letter, three possible release comparisons and
the metered H-bit observation after one payment. -/
structure Entry (H : ℕ) where
  first : Bool
  fee : Fin 4
  kept : V H

abbrev Table (L H : ℕ) := Sheet L → Entry H

def Entry.next {H : ℕ} (e : Entry H) : Bool :=
  if h : 0 < H then !(e.kept.val ⟨0,h⟩) else true

def Entry.old {H : ℕ} (e : Entry H) (n : ℕ) : Bool × Option Bool :=
  (e.first,if e.fee.val < n then some e.next else none)

def Small {L H : ℕ} (T : Table L H) (n : ℕ) : Prop :=
  ∃ g : Sheet L → Fin (count n), ∀ x y, g x = g y → (T x).old n = (T y).old n

def Hit {L H : ℕ} (T : Table L H) (a b : Bool) : Prop :=
  ∃ x, (T x).first = a ∧ (T x).next = b

def Win {H : ℕ} (D : ℕ) (p q : Entry H) : Prop :=
  ∃ i : Fin H, i.val < D - max p.fee.val q.fee.val ∧ p.kept.val i ≠ q.kept.val i

noncomputable section

def capped (d : Charge) (x : X) := min (d x) 3

def cell (U : Act) (d : Charge) (H : ℕ) (x : X) : Entry H :=
  ⟨beta x 0,⟨capped d x, Nat.lt_succ_of_le (min_le_right _ _)⟩,archiveBlock H (U x)⟩

/-- This is a finite-depth input contract on the actual accessible
quantities, with no constraints on the contents of the table. -/
def Faithful {L H : ℕ} (U : Act) (d : Charge) (T : Table L H) :=
  ∀ x, T (archiveStageProj (stage L) x) = cell U d H x

variable {U : Act} {d : Charge} {H L : ℕ} {T : Table L H}

theorem read_cell (F : Faithful U d T) (v : Sheet L) :
    T v = cell U d H (sample L v) := by
  have h := F (sample L v)
  rwa [sample_at] at h

theorem cell_next (U : Act) (d : Charge) (x : X) (h : 1 ≤ H) :
    (cell U d H x).next = beta (U x) 0 := by
  rw [Entry.next,dif_pos (show 0 < H from h)]
  exact Bool.not_not _

theorem small_exact (F : Faithful U d T) (h : 1 ≤ H) (n : ℕ) :
    Small T n ↔ Receipt U (capped d) n := by
  have e (x : X) : (cell U d H x).old n = old U (capped d) n x := by
    rw [Entry.old,cell_next U d x h]
    rfl
  rw [receipt_iff]
  constructor
  · rintro ⟨g,sep⟩
    refine ⟨fun x => g (archiveStageProj (stage L) x),fun x y eq => ?_⟩
    have p := sep _ _ eq
    rwa [F,F,e,e] at p
  · rintro ⟨g,sep⟩
    refine ⟨fun i => g (sample L i),fun i j eq => ?_⟩
    rw [read_cell F,read_cell F,e,e]
    exact sep _ _ eq

theorem hit_exact (F : Faithful U d T) (h : 1 ≤ H) (a b : Bool) :
    Hit T a b ↔ Seen U a b := by
  constructor
  · rintro ⟨i,e,f⟩
    rw [read_cell F] at e f
    rw [cell_next U d _ h] at f
    exact ⟨sample L i,e,f⟩
  · rintro ⟨x,e,f⟩
    refine ⟨archiveStageProj (stage L) x,?_⟩
    rw [F,cell_next U d x h]
    exact ⟨e,f⟩

theorem screen_of_table (F : Faithful U d T) : Screen U (capped d) L H := by
  refine ⟨fun v => (decide ((T v).fee.val ≤ cost (T v).first),unpack (T v).kept),?_⟩
  intro x
  dsimp only
  rw [F]
  exact Prod.ext rfl (archive_unpack H (U x))

theorem uncap (e : capped d = refFee) : d = refFee := by
  funext x
  have eq := congrFun e x
  unfold capped refFee at *
  have := cost_bounds (beta x 0)
  omega

theorem win_cut {x y : X} {D : ℕ} (h : Win D (cell U d H x) (cell U d H y)) :
    cut (spare (capped d) D x y) (beta (U x)) ≠ cut (spare (capped d) D x y) (beta (U y)) := by
  rintro e
  obtain ⟨i,le,diff⟩ := h
  exact diff ((cut_eq_iff_tape _ _ _).mp e i.val le)

end
end D0.Condensed.Exchange

/- Trials -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

def rewind {L : ℕ} (v : Sheet L) : ℕ → ℕ
  | 0 => v.val
  | k+1 => rewind v k % slots (stage L - (k+1))

def inputBit {L : ℕ} (v : Sheet L) (j : ℕ) :=
  decide (rewind v (stage L - stage (j+1)) < slots (threshold j))

theorem rewind_proj (L : ℕ) (x : X) (k : ℕ) (h : k ≤ stage L) :
    rewind (archiveStageProj (stage L) x) k = (archiveStageProj (stage L-k) x).val := by
  induction k with
  | zero => rfl
  | succ k ih =>
    rw [rewind,ih (by omega),← archiveStageProj_compat (stage L-(k+1))]
    change _ = (archiveStageProj (stage L-(k+1)+1) x).val % slots (stage L-(k+1))
    rw [show stage L-(k+1)+1 = stage L-k by omega]

theorem input_at (L : ℕ) (x : X) (j : ℕ) (h : j < L) :
    inputBit (archiveStageProj (stage L) x) j = beta x j := by
  rw [inputBit,rewind_proj _ _ _ (Nat.sub_le _ _),Nat.sub_sub_self (stage_strict.monotone h),beta_at]

def menus : ℕ → List (List Bool)
  | 0 => [[]]
  | L+1 => [] :: ((menus L).map (true :: ·) ++ (menus L).map (false :: ·))

theorem contains {L : ℕ} {u : List Bool} (le : u.length ≤ L) : u ∈ menus L := by
  induction L generalizing u with
  | zero =>
    rw [List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero le)]
    simp [menus]
  | succ n ih =>
    cases u with
    | nil => simp [menus]
    | cons a u =>
      have h := ih (u:=u) (by rw [List.length_cons] at le; omega)
      cases a <;> simp [menus,h]

def matchesInput {L : ℕ} (v : Sheet L) (w : History) :=
  ∀ j : Fin L, inputBit v j.val = w j.val

def Contests {L H : ℕ} (T : Table L H) :=
  ∀ a : Bool, ∀ u ∈ menus L, ∀ v ∈ menus L, ∀ w ∈ menus L,
    u.length + v.length + w.length + 3 = L+1 → (v = [] ∨ w = []) →
    weightExp u + 1 ≤ H → ∀ x y : Sheet L,
    matchesInput x (inOrder a true u v w) → matchesInput y (inOrder a false u v w) →
    Win (Due a u) (T x) (T y)

def winners {L H : ℕ} (T : Table L H) (n : ℕ) :=
  Finset.univ.image (fun v => (T v).old n)

def Pass {L H : ℕ} (T : Table L H) :=
  Contests T ∧ (winners T 1).card ≤ count 1 ∧ (winners T 2).card ≤ count 2 ∧
    Hit T true false ∧ Hit T false true ∧ Hit T false false

instance table_decision {L H : ℕ} (T : Table L H) : Decidable (Pass T) := by
  unfold Pass Contests matchesInput Win Hit
  infer_instance

def verifyTable {L H : ℕ} (T : Table L H) : Bool := decide (Pass T)

theorem verify_iff {L H : ℕ} (T : Table L H) : verifyTable T = true ↔ Pass T :=
  decide_eq_true_iff

variable {L H : ℕ} {T : Table L H} {U : Act} {d : Charge}

theorem old_capacity (T : Table L H) (n : ℕ) :
    (winners T n).card ≤ count n ↔ Small T n := by
  classical
  constructor
  · intro bound
    let c (x : Sheet L) : ↥(winners T n) :=
      ⟨(T x).old n,Finset.mem_image.mpr ⟨x,Finset.mem_univ _,rfl⟩⟩
    have le : Fintype.card ↥(winners T n) ≤ count n := by simpa using bound
    refine ⟨fun x => Fin.castLE le (Fintype.equivFin _ (c x)),?_⟩
    intro x y eq
    have ve := congrArg Fin.val eq
    have h : c x = c y := (Fintype.equivFin _).injective (Fin.ext ve)
    exact congrArg Subtype.val h
  · rintro ⟨g,sep⟩
    have elem (z : ↥(winners T n)) : ∃ x, (T x).old n = z.val := by
      obtain ⟨x,_,hx⟩ := Finset.mem_image.mp z.property
      exact ⟨x,hx⟩
    choose i hi using elem
    have inject : Injective (fun z => g (i z)) := by
      intro x y e
      exact Subtype.ext ((hi x).symm.trans ((sep _ _ e).trans (hi y)))
    simpa using Fintype.card_le_of_injective _ inject

theorem matches_proj (x : X) (L : ℕ) (w : History) :
    matchesInput (archiveStageProj (stage L) x) w ↔ Agree L (beta x) w := by
  constructor
  · intro h i hi
    exact (input_at _ _ _ hi).symm.trans (h ⟨i,hi⟩)
  · intro h i
    exact (input_at _ _ _ i.isLt).trans (h _ i.isLt)

theorem by_table (T : Table L H) (F : Faithful U d T) (C : Contests T) :
    Campaign U (capped d) L H := by
  intro a u v w size mode clock i j hi hj
  let p := sample _ i
  let q := sample _ j
  have e := C a u (contains (by omega)) v (contains (by omega)) w (contains (by omega))
    size mode clock (archiveStageProj (stage L) p) (archiveStageProj (stage L) q)
    ((matches_proj _ _ _).mpr (by unfold p; rw [hi]; exact fun _ _ => rfl))
    ((matches_proj _ _ _).mpr (by unfold q; rw [hj]; exact fun _ _ => rfl))
  rw [F,F] at e
  exact separates_iff.mpr (win_cut e)

end D0.Condensed.Exchange

/- Exact -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

variable {U : Act} {d : Charge} {H L : ℕ} {T : Table L H}

/-- Every low-coordinate arm actually occurs in the fixed balanced
inventory, with the full hidden coordinate intact. -/
theorem run_arm {a b : Bool} {u v w : List Bool} {x : Sheet L}
    (size : u.length+v.length+w.length+3 = L+1)
    (active : matchesInput x (inOrder a b u v w)) :
    ∃ z, archiveStageProj (stage L) (sample (2*(L+1)) z) = x ∧
      beta (sample (2*(L+1)) z) = inOrder a b u v w := by
  have e : matchesInput (archiveStageProj (stage L) (sample L x)) (inOrder a b u v w) := by
    rwa [sample_at]
  obtain ⟨z,p,q⟩ := on_sheet size ((matches_proj _ _ _).mp e)
  exact ⟨z,p.trans (sample_at _ _),q⟩

theorem true_cap : capped refFee = refFee := by
  funext x
  exact min_eq_left (le_trans (cost_bounds _).2 (by decide))

theorem true_contests (F : Faithful U refFee T)
    (law : ∀ x, beta (U x) = drop (beta x)) : Contests T := by
  intro a u _ v _ w _ size _ time x y hx hy
  obtain ⟨i,ei,pi⟩ := run_arm size hx
  obtain ⟨j,ej,pj⟩ := run_arm size hy
  rw [← ei,← ej,F,F]
  rw [order_form] at pi pj
  refine ⟨⟨weightExp u,time⟩,?_,?_⟩
  · change weightExp u < spare (capped refFee) (Due a u) _ _
    rw [true_cap,ref_spare pi pj]
    exact Nat.lt_succ_self _
  · change tape (beta (U (sample _ i))) (weightExp u) ≠
      tape (beta (U (sample _ j))) (weightExp u)
    rw [law,law,pi,pj,drop_put,drop_put,at_cut,at_cut]
    simp

theorem true_pass (F : Faithful U refFee T) (h : 1 ≤ H)
    (law : ∀ x, beta (U x) = drop (beta x)) : Pass T := by
  unfold Pass
  rw [old_capacity,old_capacity,small_exact F h,small_exact F h,true_cap,
    hit_exact F h,hit_exact F h,hit_exact F h]
  exact ⟨true_contests F law,(receipts _).1,(receipts _).2,law_seen law _ _,
    law_seen law _ _,law_seen law _ _⟩

theorem table_sound (F : Faithful U d T) (P : verifyTable T = true)
    (wide : H+1 ≤ L) (h : 2 ≤ H) :
    d = refFee ∧ VisibleDeletion U H ∧ ∀ k ≤ H, ∀ x w,
      (machine U d).profile (k,x) w () = target.profile (pack (k,beta x)) w () := by
  have ok := (verify_iff T).mp P
  have pos : 1 ≤ H := by omega
  unfold Pass at ok
  rw [old_capacity,old_capacity,small_exact F pos,small_exact F pos,
    hit_exact F pos,hit_exact F pos,hit_exact F pos] at ok
  obtain ⟨c,r,t,v⟩ := ok
  obtain ⟨fee,z,e⟩ := campaign_programs (by_table T F c) (screen_of_table F) wide h r t v
  have orig := uncap fee
  rw [fee] at e
  rw [orig]
  exact ⟨rfl,z,e⟩

theorem actual_table (U : Act) (law : ∀ x, beta (U x) = drop (beta x))
    {L H : ℕ} (wide : H+1 ≤ L) :
    ∃ T : Table L H, Faithful U refFee T := by
  refine ⟨fun v => cell U refFee H (sample L v),fun x => ?_⟩
  let y := sample L (archiveStageProj (stage L) x)
  have p : Agree L (beta y) (beta x) := same_prefix (sample_at _ _)
  have a := p 0 (by omega)
  have g : archiveBlock H (U y) = archiveBlock H (U x) := by
    unfold archiveBlock
    rw [← cut_iff,parse_code,parse_code,law,law]
    exact cut_of_agree _ (fun j hj => p (j+1) (by omega))
  change cell U refFee H y = cell U refFee H x
  simp only [cell,g,true_cap,refFee,a]

def Audited (U : Act) (d : Charge) :=
  ∀ H : ℕ, 2 ≤ H → ∃ L ≥ H+1, ∃ T : Table L H, Faithful U d T ∧ verifyTable T = true

/-- The action and the charge follow from finite, computable verdicts
plus the physical correctness of the measured tables. Conversely the
true action always admits the fixed choice L = H+1. -/
theorem closed (U : Act) (d : Charge) :
    Audited U d ↔ (d = refFee ∧ ∀ x, beta (U x) = drop (beta x)) := by
  constructor
  · intro ok
    have every (H : ℕ) (h : 2 ≤ H) : d = refFee ∧ VisibleDeletion U H := by
      obtain ⟨_,wide,T,F,P⟩ := ok H h
      obtain ⟨fee,v,_⟩ := table_sound F P wide h
      exact ⟨fee,v⟩
    refine ⟨(every 2 le_rfl).1,(all_budgets_iff U).mp ?_⟩
    intro h
    exact (sameAnswers_iff U h).mpr ((every (h+2) (by omega)).2.mono (by omega))
  · rintro ⟨rfl,law⟩ H h
    obtain ⟨T,F⟩ := actual_table U law (L:=H+1) (H:=H) le_rfl
    exact ⟨H+1,le_rfl,T,F,(verify_iff T).mpr (true_pass F (by omega) law)⟩

theorem table_enters (P : Audited U d) : Passed U d :=
  (criterion U d).mpr ((closed U d).mp P)

theorem finite_torus (F : Faithful U d T) (P : verifyTable T = true)
    (wide : H+1 ≤ L) (h : 5 ≤ H) {ε : ℝ} (he : 0 ≤ ε)
    (safe : 2*ε < r^(H+1))
    (x : X) (w : Word) (y : Torus2) (hw : block H w = archiveBlock H x)
    (near : Near ε (torusCode w) y) (cmd : Commands) :
    wordReader.profile (unpack (decoder H (tag (archiveBlock H x)) y)) cmd () =
      (machine U d).profile (H,x) cmd () := by
  obtain ⟨e,law,_⟩ := table_sound F P wide (by omega)
  subst d
  exact noisy_archive law h he safe x w y hw near cmd

end
end D0.Condensed.Exchange

/- Hidden -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function
open D0.Geometry.ArchiveTwoLimitSeparation

noncomputable section

def silent (k : ℕ) := (stage k + 2)^2

theorem quiet_zone (k : ℕ) : stage k < silent k := by
  unfold silent
  nlinarith

theorem never_write (j k : ℕ) : threshold j ≠ silent k := by
  intro h
  rcases lt_or_ge j k with l|r
  · have e := stage_strict.monotone l
    have b : threshold j + 1 ≤ stage k := by rwa [← stage_succ]
    have := quiet_zone k
    omega
  · have a := stage_strict.monotone (Nat.succ_le_succ r)
    rw [stage_succ,stage_succ] at a
    have e : threshold k = silent k + 1 := rfl
    omega

open scoped Classical in
theorem next_pos (b : Set ℕ) (n : ℕ) :
    ((BinaryArchive.write b).val (n+1)).val = ((BinaryArchive.write b).val n).val +
      if ∃ j ∈ b, threshold j = n then slots n else 0 := by rfl'

/-- A check on the actual canonical writer at an unused transition. -/
theorem canonical_small (s : History) (k : ℕ) :
    (archiveStageProj (silent k+1) (embed s)).val < slots (silent k) := by
  change ((archiveHomeomorph (embed s)).val (silent k+1)).val < _
  rw [embed,archiveHomeomorph.apply_symm_apply,next_pos]
  rw [if_neg (by rintro ⟨j,_,h⟩; exact never_write j k h),add_zero]
  exact Fin.isLt _

theorem free_slot (k : ℕ) : slots (stage k) + slots (silent k) ≤ slots (silent k+1) := by
  let t := stage k + 2
  change t^4 + (t^2 + 2)^4 ≤ (t^2 + 3)^4
  calc
    _ ≤ t^4 + (t^2 + 2)^4 + (4*t^6 + 29*t^4 + 76*t^2 + 65) := Nat.le_add_right _ _
    _ = _ := by ring

def Cover (S : Set X) : Prop :=
  ∀ n, ∀ x : X, ∃ y ∈ S, archiveStageProj n y = archiveStageProj n x

/-- Every missed cylinder contains a smaller cylinder never entered by
*any* properly written canonical history, even for arbitrary later answers. -/
theorem missed {S : Set X} (h : ¬ Cover S) :
    ∃ m, ∃ b : ArchivePoints m, (∀ x ∈ S, archiveStageProj m x ≠ b) ∧
      (∀ t, archiveStageProj m (embed t) ≠ b) := by
  unfold Cover at h
  push Not at h
  obtain ⟨n,x,absent⟩ := h
  let q := silent n
  let v := archiveStageProj (stage n) x
  have sv : v.val < slots (stage n) := v.isLt
  have sm := sv.trans (more_slots (quiet_zone n))
  let b : ArchivePoints (q+1) :=
    ⟨v.val + slots q,lt_of_lt_of_le (Nat.add_lt_add_right sv _) (free_slot n)⟩
  refine ⟨q+1,b,?_,?_⟩
  · intro y hy eq
    apply absent y hy
    apply proj_back (stage_strict.id_le n)
    apply Fin.ext
    apply quiet (quiet_zone n).le sv
    rw [← archiveStageProj_compat]
    change (archiveStageProj (q+1) y).val % slots q = v.val
    rw [eq]
    change (v.val+slots q) % slots q = v.val
    rw [Nat.add_mod_right,Nat.mod_eq_of_lt sm]
  · intro t e
    have p : (archiveStageProj (q+1) (embed t)).val < slots q := canonical_small _ _
    rw [e] at p
    exact (Nat.not_lt_of_ge (Nat.le_add_left (slots q) v.val)) p

end
end D0.Condensed.Exchange

/- AuditRange -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section

def bend {m : ℕ} (b : ArchivePoints m) (x : X) : X :=
  embed (fun j => if archiveStageProj m x = b ∧ j = 0 then !(beta x (j+1)) else beta x (j+1))

theorem continuous_bend {m : ℕ} (b : ArchivePoints m) : Continuous (bend b) := by
  apply continuous_embed.comp
  apply continuous_pi
  intro j
  let g := fun p : ArchivePoints m × Bool => if p.1 = b ∧ j = 0 then !p.2 else p.2
  have hg : Continuous g := continuous_of_discreteTopology
  exact hg.comp ((archiveStageProj m).continuous.prodMk ((letter (j+1)).continuous_eval))

theorem bend_outside {m : ℕ} {b : ArchivePoints m} {x : X}
    (h : archiveStageProj m x ≠ b) : bend b x = liftDrop x := by
  simp [bend,h,liftDrop]
  rfl

def ExactOn (U : Act) (d : Charge) (S : Set X) :=
  ∀ x ∈ S, ∀ h w, (machine U d).profile (h,x) w () = source.profile (h,beta x) w ()

theorem agrees_forever {U : Act} {S : Set X}
    (start : ∀ x ∈ S, U x = liftDrop x) (later : ∀ s, U (embed s) = liftDrop (embed s)) :
    ExactOn U refFee S := by
  have all (x : X) (e : U x = liftDrop x) (h : ℕ) (w : Commands) :
      (archiveSource U).profile (h,x) w () = source.profile (h,beta x) w () := by
    induction w generalizing x h with
    | nil => rfl
    | cons a w ih =>
      cases h with
      | zero => exact ih x e 0
      | succ n =>
        change (archiveSource U).profile (n+1-cost (beta x 0),U x) w () =
          source.profile (n+1-cost (beta x 0),drop (beta x)) w ()
        rw [e,ih (liftDrop x) (later _),liftDrop_law]
  exact fun x hx => all x (start x hx)

theorem bend_mistake {m : ℕ} (b : ArchivePoints m) :
    ∃ x : X, (machine (bend b) refFee).profile (3,x) [()] () ≠ source.profile (3,beta x) [()] () := by
  obtain ⟨x,ex⟩ := archive_coordinate_surjective m b
  change archiveStageProj m x = b at ex
  refine ⟨x,?_⟩
  change observe (3-cost (beta x 0),beta (bend b x)) ≠ observe (3-cost (beta x 0),drop (beta x))
  have e : beta (bend b x) 0 = !(beta x 1) := by simp [bend,ex]
  cases h : beta x 0 <;> simp [cost,observe,e,drop]

theorem absent_alternative {S : Set X} (h : ¬ Cover S) :
    ∃ U, Continuous U ∧ Visits U ∧ Receipt U refFee 1 ∧ Receipt U refFee 2 ∧
      (∀ x ∈ S, U x = liftDrop x) ∧ (∀ t, U (embed t) = liftDrop (embed t)) ∧
      ExactOn U refFee S ∧
      ∃ x : X, (machine U refFee).profile (3,x) [()] () ≠ source.profile (3,beta x) [()] () := by
  obtain ⟨m,b,s,t⟩ := missed h
  have start := fun x hx => bend_outside (s x hx)
  have later := fun a => bend_outside (t a)
  have seen (a c : Bool) : Seen (bend b) a c := by
    refine ⟨embed (put a (put c allA)),by simp,?_⟩
    rw [later,liftDrop_law,beta_embed,drop_put,put_zero]
  exact ⟨_,continuous_bend b,⟨seen _ _,seen _ _,seen _ _⟩,(receipts _).1,(receipts _).2,
    start,later,agrees_forever start later,bend_mistake b⟩

theorem cover_functions {S : Set X} (cover : Cover S) {Z : Type*}
    {g f : X → Z} (a : CommonStage g) (b : CommonStage f)
    (e : ∀ x ∈ S, g x = f x) : g = f := by
  obtain ⟨m,hm⟩ := a
  obtain ⟨n,hn⟩ := b
  funext x
  obtain ⟨y,hy,key⟩ := cover (max m n) x
  exact (read_equal (hm.mono (le_max_left _ _)) key).symm.trans
    ((e y hy).trans (read_equal (hn.mono (le_max_right _ _)) key))

theorem release {U : Act} {d : Charge} {x : X} (n : ℕ) :
    (machine U d).profile (n+1,x) [()] () = none ↔ n+1 ≤ d x := by
  change observe (n+1-d x,beta (U x)) = none ↔ _
  rw [← Nat.sub_eq_zero_iff_le]
  cases (n+1-d x) <;> simp [observe]

theorem exact_fee {U : Act} {d : Charge} {S : Set X} (e : ExactOn U d S)
    {x : X} (hx : x ∈ S) : d x = refFee x := by
  have r (n : ℕ) : n+1 ≤ d x ↔ n+1 ≤ refFee x := by
    rw [← release (U:=U),← release (U:=liftDrop),e _ hx]
    rw [show (machine liftDrop refFee).profile (n+1,x) [()] () =
      source.profile (n+1,beta x) [()] () from archive_source_profile _ liftDrop_law _ _ _]
    rfl
  have := r (d x)
  have := r (refFee x)
  omega

theorem exact_stream {U : Act} {S : Set X} (e : ExactOn U refFee S)
    {x : X} (hx : x ∈ S) : actual U x = beta x := by
  funext j
  apply agree_of_cut (j+1) (2*(j+1)) le_rfl _ j (by omega)
  apply (profile_eq_iff _ _ _).mp
  funext w u
  cases u
  exact (actual_profile U _ _ w).symm.trans (e x hx _ _)

theorem covered_exact {S : Set X} (cover : Cover S) {U : Act} {d : Charge}
    (cu : Continuous U) (cd : Continuous (capped d)) (e : ExactOn U d S) :
    d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  have fee : d = refFee := by
    apply uncap
    have c : Continuous refFee := continuous_of_discreteTopology.comp (letter 0).continuous_eval
    apply cover_functions cover (archive_stage cd) (archive_stage c)
    intro x hx
    rw [capped,exact_fee e hx]
    exact min_eq_left ((cost_bounds _).2.trans (by decide))
  subst d
  have all (x : X) : actual U x = beta x := by
    funext j
    have a : Continuous (fun y => actual U y j) := (letter 0).continuous_eval.comp (cu.iterate j)
    exact congrFun (cover_functions cover (archive_stage a)
      (archive_stage (show Continuous (fun y => beta y j) from (letter j).continuous_eval))
      (fun y hy => congrFun (exact_stream e hy) j)) x
  refine ⟨rfl,fun x => ?_⟩
  rw [← all x, drop_actual,all]

theorem cover_iff (S : Set X) :
    Cover S ↔ ∀ U d, Continuous U → Continuous (capped d) → ExactOn U d S →
      d = refFee ∧ ∀ x, beta (U x) = drop (beta x) := by
  constructor
  · exact fun ok _ _ => covered_exact ok
  · intro test
    by_contra missing
    obtain ⟨U,cu,_,_,_,_,_,onS,x,bad⟩ := absent_alternative missing
    have cd : Continuous (capped refFee) := by
      rw [true_cap]
      exact continuous_of_discreteTopology.comp (letter 0).continuous_eval
    exact bad (archive_source_profile U (test U _ cu cd onS).2 3 x [()])

end
end D0.Condensed.Exchange

/- Sparse -/
namespace D0.Condensed.Exchange
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function

noncomputable section
open scoped Classical

theorem no_finite_cover {S : Set X} (fin : S.Finite) : ¬ Cover S := by
  intro cover
  letI := fin.fintype
  let n := Fintype.card S + 1
  let f : S → ArchivePoints n := fun x => archiveStageProj n x
  have onto : Surjective f := by
    intro v
    obtain ⟨x,hx⟩ := archive_coordinate_surjective n v
    obtain ⟨y,hy,e⟩ := cover n x
    exact ⟨⟨y,hy⟩,e.trans hx⟩
  have bound := Fintype.card_le_of_surjective f onto
  rw [Fintype.card_fin] at bound
  exact (Nat.not_lt_of_ge bound) ((Nat.lt_succ_self _).trans_le (more_slots.id_le n))

def Chosen : Set X := { x | ∃ m, ∃ v : Sheet m, x = sample m v }

theorem complete_family : Cover Chosen := by
  intro n x
  let v := archiveStageProj (stage n) x
  exact ⟨sample n v, ⟨n,v,rfl⟩,proj_back (stage_strict.id_le n) (sample_at n v)⟩

def Dries (x : X) := ∃ m : ℕ, ∀ j ≥ m, beta x j = true

theorem dries_sample {x : X} (h : x ∈ Chosen) : Dries x := by
  obtain ⟨m,v,rfl⟩ := h
  exact ⟨m,sample_tail _ _⟩

theorem dries_next {x : X} (h : Dries x) : Dries (liftDrop x) := by
  obtain ⟨m,h⟩ := h
  refine ⟨m,fun j hj => ?_⟩
  rw [liftDrop_law]
  exact h (j+1) (by omega)

theorem dries_ne {x : X} (h : Dries x) : beta x ≠ allB := by
  obtain ⟨m,h⟩ := h
  intro e
  exact Bool.false_ne_true ((congrFun e m).symm.trans (h m le_rfl))

def rare (x : X) := if beta x = allB then embed allA else liftDrop x
def rare_price (x : X) := if beta x = allB then 3 else refFee x

theorem invisible {U : Act} {d : Charge}
    (action : ∀ x, Dries x → U x = liftDrop x) (paid : ∀ x, Dries x → d x = refFee x) :
    ExactOn U d Chosen := by
  have all : ∀ x, Dries x → ∀ h w,
      (machine U d).profile (h,x) w () = source.profile (h,beta x) w () := by
    intro x hx h w
    induction w generalizing x h with
    | nil => rfl
    | cons a w ih =>
      cases h with
      | zero => exact ih x hx 0
      | succ n =>
        change (machine U d).profile (n+1-d x,U x) w () =
          source.profile (n+1-cost (beta x 0),drop (beta x)) w ()
        rw [paid x hx,action x hx,ih _ (dries_next hx),liftDrop_law]
        rfl
  exact fun x h => all x (dries_sample h)

/-- Every finite depth, not just a fixed finite test list, can be passed
if either the action or the price may change only at the unobserved limit. -/
theorem limits_matter :
    Cover Chosen ∧ ExactOn rare refFee Chosen ∧ ExactOn liftDrop rare_price Chosen ∧
    (machine rare refFee).profile (3,embed allB) [()] () = some true ∧
    (machine liftDrop rare_price).profile (3,embed allB) [()] () = none ∧
    source.profile (3,beta (embed allB)) [()] () = some false := by
  refine ⟨complete_family,
    invisible (fun _ h => if_neg (dries_ne h)) (fun _ _ => rfl),
    invisible (fun _ _ => rfl) (fun _ h => if_neg (dries_ne h)),?_,?_,?_⟩
  · change observe (3-refFee (embed allB),beta (rare (embed allB))) = some true
    rw [refFee,rare,beta_embed,if_pos rfl,beta_embed]
    rfl
  · change observe (3-rare_price (embed allB),beta (liftDrop (embed allB))) = none
    rw [rare_price,beta_embed,if_pos rfl]
    rfl
  · rw [beta_embed]
    rfl

theorem real_coverage {U : Act} {d : Charge} (cu : Continuous U) (cd : Continuous (capped d)) :
    ExactOn U d Chosen ↔ Audited U d := by
  rw [closed]
  constructor
  · exact covered_exact complete_family cu cd
  · rintro ⟨rfl,law⟩ x _ h w
    exact archive_source_profile _ law h x w

end
end D0.Condensed.Exchange
