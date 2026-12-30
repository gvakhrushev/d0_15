import D0Reversible

/- Join -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

open TwoSidedGoldenSFT

/-- The previous codeword always ended in a zero. In reverse time
the remaining past is again the ordinary golden code. -/
theorem back_ok (t : History) : IsGoldenWord (put false (tape t)) := by
  intro n
  cases n with
  | zero => exact fun h => (Bool.false_ne_true h).elim
  | succ j => exact tape_golden t j

def join (s t : History) : Word :=
  mkTwoSided (tape s) (put false (tape t)) (tape_golden s) (back_ok t)
    (fun h => (Bool.false_ne_true h).elim)

theorem join_front (s t : History) : future (join s t) = code s := by
  apply Subtype.ext
  funext j
  simp [future,join,mkTwoSided,code]

theorem join_back (s t : History) : TorusDecoder.past (join s t) = put false (tape t) := by
  funext j
  have neg : ¬ (0 : ℤ) ≤ -(j+1 : ℤ) := by omega
  have eq : (-(-(↑j+1) : ℤ)-1).toNat = j := by omega
  simp only [TorusDecoder.past,join,mkTwoSided,neg,if_false,eq]

theorem join_prev (s t : History) : (join s t).val (-1) = false := by
  have h := congrFun (join_back s t) 0
  simpa [TorusDecoder.past] using h

theorem join_raw (s t : History) : raw (join s t) = s := by rw [raw,join_front,parse_code]

theorem both_sides {w v : Word} (a : future w = future v)
    (b : TorusDecoder.past w = TorusDecoder.past v) : w = v := by
  apply Subtype.ext
  funext j
  cases j with
  | ofNat i => exact congrArg (fun q : GoldenSFT => q.val i) a
  | negSucc i =>
    have e := congrFun b i
    unfold TorusDecoder.past at e
    simpa only [show -(↑i+1 : ℤ) = Int.negSucc i by omega] using e

theorem join_unique {s t v r : History} (e : join s t = join v r) : s = v ∧ t = r := by
  have a := congrArg raw e
  rw [join_raw,join_raw] at a
  have b := congrArg (fun w => drop (TorusDecoder.past w)) e
  simp only [join_back,drop_put] at b
  exact ⟨a,tape_injective b⟩

def backwards (w : Word) : History :=
  parse ⟨drop (TorusDecoder.past w),fun i => past_admissible w (i+1)⟩

theorem at_boundary {w : Word} (b : w.val (-1) = false) : join (raw w) (backwards w) = w := by
  apply both_sides
  · rw [join_front,code_raw]
  · have h : TorusDecoder.past w 0 = false := by simpa [TorusDecoder.past] using b
    rw [join_back,backwards,tape_parse]
    exact (congrArg (fun a => put a (drop (TorusDecoder.past w))) h.symm).trans (put_drop _)

theorem move_back (w : Word) :
    TorusDecoder.past (shift w) = put (w.val 0) (TorusDecoder.past w) := by
  funext i
  cases i with
  | zero => simp [TorusDecoder.past,shift]
  | succ n =>
    change w.val (-((↑(n+1 : ℕ) : ℤ)+1)+1) = w.val (-(n+1 : ℤ))
    exact congrArg w.val (by omega)

theorem front_bit (s t : History) : (join s t).val 0 = !(s 0) :=
  congrArg (fun u : GoldenSFT => u.val 0) (join_front s t)

theorem advance_A (s t : History) :
    shift (join (put true s) t) = join s (put true t) := by
  apply both_sides
  · rw [future_shift,join_front,join_front,shift_A]
  · rw [move_back,front_bit,put_zero,join_back,join_back,tape_A]; rfl

theorem advance_B (s t : History) :
    shift (shift (join (put false s) t)) = join s (put false t) := by
  apply both_sides
  · rw [future_shift,future_shift,join_front,join_front,shift_B,shift_A]
  · have mid : (shift (join (put false s) t)).val 0 = false := by
      have e := future_shift (join (put false s) t)
      rw [join_front,shift_B] at e
      exact congrArg (fun u : GoldenSFT => u.val 0) e
    rw [move_back,mid,move_back,front_bit,put_zero,join_back,join_back,tape_B]; rfl

def full (x : X) := join (beta x) (past x)

theorem forward_word (x : X) :
    shift^[refFee x] (full x) = full (save false x) := by
  rw [full,refFee,full,visible,saved]
  obtain ⟨a,s,h⟩ := split_history (beta x)
  rw [h,drop_put,put_zero]
  cases a
  · exact advance_B s _
  · exact advance_A s _

theorem map_clock (x : X) : torusCatMap^[refFee x] (torusCode (full x)) =
    torusCode (full (save false x)) := by
  rw [← forward_word]
  generalize refFee x = n
  induction n with
  | zero => rfl
  | succ n ih => rw [iterate_succ_apply',iterate_succ_apply',ih,torusCatMap_torusCode]

end
end D0.Condensed.Exchange.Reversible

/- Frame -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

open TwoSidedGoldenSFT

/-- Every code tick is either a command boundary or the second tick of B. -/
structure Frame where
  input : X
  second : Bool
  legal : second = true → beta input 0 = false

def beginAt (x : X) : Frame := ⟨x,false,by simp⟩
def view (q : Frame) : Word := if q.second then shift (full q.input) else full q.input

theorem prev_view (q : Frame) : (view q).val (-1) = q.second := by
  cases h : q.second
  · rw [view,h,if_neg Bool.false_ne_true]
    exact join_prev _ _
  · rw [view,h,if_pos rfl]
    change (join (beta q.input) (past q.input)).val 0 = true
    rw [front_bit,q.legal h]; rfl

def align (w : Word) := if w.val (-1) then shiftInv w else w

theorem align_prev (w : Word) : (align w).val (-1) = false := by
  unfold align
  split
  · rename_i h
    exact prev_zero (shiftInv w) h
  · rename_i h
    exact Bool.eq_false_of_not_eq_true h

theorem align_view (q : Frame) : align (view q) = full q.input := by
  rw [align,prev_view,view]
  cases q.second <;> simp [shiftInv_shift]

def restore (z : Sheet 0) (w : Word) := point (z,raw (align w),backwards (align w))

def enter (z : Sheet 0) (w : Word) : Frame where
  input := restore z w
  second := w.val (-1)
  legal := by
    intro h
    rw [restore,beta_point]
    change raw (align w) 0 = false
    rw [align,if_pos h,raw,parse_decompose,put_zero]
    change (!(w.val (-1))) = false
    rw [h]; rfl

theorem view_enter (z : Sheet 0) (w : Word) : view (enter z w) = w := by
  have aligned : full (restore z w) = align w := by
    rw [full,restore,beta_point,past_point]
    exact at_boundary (align_prev w)
  change (if w.val (-1) then shift (full (restore z w)) else full (restore z w)) = w
  rw [aligned,align]
  cases w.val (-1) <;> simp [shift_shiftInv]

theorem frame_unique {q v : Frame} (z : mark q.input = mark v.input)
    (eq : view q = view v) : q = v := by
  have mid := (prev_view q).symm.trans ((congrArg (fun w : Word => w.val (-1)) eq).trans (prev_view v))
  have front := (align_view q).symm.trans ((congrArg align eq).trans (align_view v))
  obtain ⟨a,b⟩ := join_unique front
  have same : q.input = v.input := (assemble q.input).symm.trans (by rw [z,a,b,assemble])
  cases q
  cases v
  simp only at same mid
  congr

def frameEquiv : Frame ≃ Sheet 0 × Word where
  toFun q := (mark q.input,view q)
  invFun p := enter p.1 p.2
  left_inv _ := frame_unique (mark_point _) (view_enter _ _)
  right_inv _ := Prod.ext (mark_point _) (view_enter _ _)

def oneTick (q : Frame) : Frame :=
  if b : beta q.input 0 = false then
    if q.second then beginAt (save false q.input) else ⟨q.input,true,fun _ => b⟩
  else beginAt (save false q.input)

theorem single (q : Frame) : view (oneTick q) = shift (view q) := by
  have e := forward_word q.input
  unfold refFee at e
  unfold oneTick
  split
  · rename_i b
    rw [b] at e
    cases c : q.second
    · simp [view,c]
    · simpa only [view,beginAt,c,Bool.false_eq_true,↓reduceIte] using
        (show full (save false q.input) = shift (shift (full q.input)) from e.symm)
  · rename_i b
    have f := Bool.eq_true_of_not_eq_false b
    have no := Bool.eq_false_of_not_eq_true (fun h => b (q.legal h))
    rw [f] at e
    simpa only [view,beginAt,no,Bool.false_eq_true,↓reduceIte] using
      (show full (save false q.input) = shift (full q.input) from e.symm)

theorem onto_torus (z : Sheet 0) (y : Torus2) :
    ∃ q, mark q.input = z ∧ torusCode (view q) = y := by
  obtain ⟨w,rfl⟩ := torusCode_surjective y
  exact ⟨enter z w,mark_point _,by rw [view_enter]⟩

theorem real_time (q : Frame) (n : ℕ) :
    torusCode (view (oneTick^[n] q)) = torusCatMap^[n] (torusCode (view q)) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [iterate_succ_apply',single,iterate_succ_apply' torusCatMap,← ih,torusCatMap_torusCode]

end
end D0.Condensed.Exchange.Reversible

/- Phase -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

open TwoSidedGoldenSFT

def correct (inside : Bool) (s : History) :=
  if inside then put false (drop s) else s

theorem origin (q : Frame) : correct q.second (raw (view q)) = beta q.input := by
  rw [correct,view]
  cases e : q.second with
  | false => exact join_raw _ _
  | true =>
    have front : beta q.input = put false (drop (beta q.input)) := by
      have h := put_drop (beta q.input)
      rw [q.legal e] at h
      exact h.symm
    simp only [↓reduceIte,full,raw,future_shift,join_front]
    conv => lhs; rw [front,shift_B,parse_code,drop_put]
    exact front.symm

theorem origin_cut {h : ℕ} {s t : History} (e : cut h s = cut h t) (p : Bool) :
    cut h (correct p s) = cut h (correct p t) := by
  cases p with
  | false => exact e
  | true =>
    cases h with
    | zero => simp
    | succ n =>
      rw [cut_succ,cut_succ n t,List.cons.injEq] at e
      obtain ⟨a,b⟩ := e
      rw [← a] at b
      change cut (n+1) (put false _) = cut (n+1) (put false _)
      rw [cut_put,cut_put]
      have hc : cost (s 0) ≤ cost false := (cost_bounds _).2
      exact congrArg (List.cons _) (coarsen (Nat.sub_le_sub_left hc _) b)

def recenter {h : ℕ} (p : Bool) (v : V h) := cut h (correct p (parse (extend v)))

theorem align_cut (q : Frame) (h : ℕ) :
    recenter q.second (block h (view q)) = cut h (beta q.input) := by
  have e : cut h (parse (extend (block h (view q)))) = cut h (raw (view q)) :=
    unpack_block (view q)
  exact (origin_cut e q.second).trans (congrArg (cut h) (origin q))

def program (h : ℕ) (p : Bool) (i : Fin 6) (y : Torus2) (w : Commands) : Answer :=
  play (recenter p (decoder h i y)) w

theorem decode_any {U : Act} (a : Law U) (h : ℕ) (q : Frame) (y : Torus2)
    (good : Allowed h (view q) y) (w : Commands) :
    program h q.second (tag (block h (view q))) y w = ask U refFee h q.input w := by
  rw [program,decode_allowed h _ _ good,align_cut,← source_play]
  exact (archive_source_profile _ a _ _ _).symm

theorem decode_all {U : Act} (a : Law U) {h : ℕ} (hh : 5 ≤ h) {ε : ℝ}
    (he : 0 ≤ ε) (safe : 2*ε < r^(h+1)) (q : Frame) (y : Torus2)
    (near : Near ε (torusCode (view q)) y) (w : Commands) :
    program h q.second (tag (block h (view q))) y w = ask U refFee h q.input w := by
  rw [program,decode_noisy hh he safe _ _ near,align_cut,← source_play]
  exact (archive_source_profile _ a _ _ _).symm

theorem ambiguity (z : Sheet 0) :
    ∃ q v : Frame, mark q.input = z ∧ mark v.input = z ∧
      (∀ h, level h (view q) = level h (view v)) ∧
      beta q.input 0 = true ∧ beta v.input 0 = false := by
  obtain ⟨w,v,a,b,_,same⟩ := past_ambiguity
  refine ⟨enter z w,enter z v,mark_point _,mark_point _,?_,?_,(enter z v).legal b⟩
  · intro h
    rw [view_enter,view_enter]
    exact same h
  · have e := origin (enter z w)
    rw [view_enter,correct,show (enter z w).second = false from a,if_neg Bool.false_ne_true,
      raw,((levels_iff _ _).mp same).2,parse_decompose] at e
    have u : v.val 0 = false := by simpa using v.property (-1) b
    rw [← e,put_zero]
    change (!(v.val 0)) = true
    rw [u]; rfl

/-- A further bit is necessary even with the entire tower of readings,
the lower coordinate, and exact torus data. It suffices with one level. -/
theorem phase_minimum {U : Act} (a : Law U) {h : ℕ} (pos : 0 < h) (K : ℕ) :
    (∃ (b : Frame → Fin K)
       (d : Sheet 0 → Fin K → ((j : ℕ) → Level j) → Commands → Answer),
       ∀ q w, d (mark q.input) (b q) (fun j => level j (view q)) w =
         ask U refFee h q.input w) ↔ 2 ≤ K := by
  constructor
  · rintro ⟨b,d,p⟩
    obtain ⟨q,v,hq,hv,same,x,y⟩ := ambiguity ⟨0,by decide⟩
    by_contra! le
    have e : b q = b v := Fin.ext (by omega)
    have eq := p q []
    rw [hq,← hv,e,funext same,p] at eq
    cases h with
    | zero => omega
    | succ n =>
      change some (beta v.input 0) = some (beta q.input 0) at eq
      rw [x,y] at eq
      contradiction
  · intro le
    let f (p : Bool) : Fin K := ⟨p.toNat,by cases p <;> simp <;> omega⟩
    refine ⟨fun q => f q.second,
      fun _ i u => program h (decide (i.val=1)) (u h).val.1 (u h).val.2,fun q w => ?_⟩
    have id (p : Bool) : decide ((f p).val=1) = p := by cases p <;> rfl
    simp only [id]
    exact decode_any a h q (torusCode (view q)) (exact_allowed h _) w

end
end D0.Condensed.Exchange.Reversible

/- NewSharp -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

open TwoSidedGoldenSFT
open scoped goldenRatio

theorem positive_prev {w : Word} (nonneg : 0 ≤ negCoord w) : w.val (-1) = false := by
  by_contra! notZero
  have b : (shiftInv w).val 0 = true := Bool.eq_true_of_not_eq_false notZero
  have old := (q_mem (shiftInv w)).1
  rw [b,leftQ,if_pos rfl] at old
  have e := negCoord_shift (shiftInv w)
  rw [shift_shiftInv,show bit (shiftInv w) 0 = 1 by simp [bit,b]] at e
  have lo : 0 < 1 + negCoord (shiftInv w) := by linarith [r_law,r_pos]
  change negCoord w = -r*1 + -r*negCoord (shiftInv w) at e
  linarith [mul_pos r_pos lo]

/-- Retain the needed seam information in the witness from TorusDecoderSharp.
The two ranks are both realized at genuine command boundaries. -/
theorem aligned_pair {h : ℕ} (hh : 5 ≤ h) :
    ∃ w v : Word, w.val (-1) = false ∧ v.val (-1) = false ∧
      block h w ≠ block h v ∧ tag (block h w) = tag (block h v) ∧
      Near (r^(h+1)) (torusCode w) (torusCode v) := by
  obtain ⟨w,hw,hqw⟩ := raw_exists (padA h allB) le_rfl r_pos.le
  obtain ⟨v,hv,hqv⟩ := raw_exists (padA (h-2) splitR) (pow_pos r_pos (h+2)).le
    (by simpa only [pow_one] using
      pow_le_pow_of_le_one r_pos.le r_lt.le (show 1 ≤ h+2 by omega))
  have iw : idx (block h w) = 0 := by
    rw [idx_block,hw]
    simpa only [zero_add,index_zero] using index_padA h 0 allB
  have iv : idx (block h v) = 2 := by
    rw [idx_block,hv]
    have e := index_padA (h-2) 2 splitR
    rw [show 2+(h-2) = h by omega,splitR,index_B,index_allA] at e
    rw [splitR,e]
    decide
  obtain ⟨x,y,ix,iy,eq,_⟩ := sharp_pair hh
  have col : tag (block h w) = tag (block h v) := by
    rw [idx_inj (iw.trans ix.symm),idx_inj (iv.trans iy.symm),eq]
  have mismatch : block h w ≠ block h v := by
    intro e
    rw [e,iv] at iw
    contradiction
  refine ⟨w,v,positive_prev hqw.ge,positive_prev (by rw [hqv]; positivity),mismatch,col,?_⟩
  have pw : posCoord w = r^(h-1) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw,hw,z_padA,z_allB,mul_one,← pow_succ',Nat.sub_add_cancel (by omega)]
  have pv : posCoord v = r^(h-2) := by
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw,hv,z_padA,splitR,z_B,z_allA]
    ring
  apply Near.symm
  apply diagonal (pow_pos r_pos _).le
  · rw [show r+1 = φ by linarith [r_phi],scale_p,pv,pw,show h-1 = h-2+1 by omega,pow_succ]
    conv => rhs; rw [show h = h-2+2 by omega,pow_add]
    linear_combination -(r^(h-2)) * r_law
  · rw [hqv,hqw,sub_zero,← r_phi]
    exact pow_succ' _ _

theorem return_block (q : Frame) (e : q.second = false) (h : ℕ) :
    cut h (beta q.input) = cut h (raw (view q)) := by
  rw [← origin q,correct,e,if_neg Bool.false_ne_true]

/-- Phase information fixes the unknown origin but does not improve
the worst-case error threshold of the registered six-label rule. -/
theorem phase_threshold {U : Act} (a : Law U) {h : ℕ} (hh : 5 ≤ h)
    {ε : ℝ} (he : 0 ≤ ε) :
    (∃ read : Bool → Fin 6 → Torus2 → Commands → Answer, ∀ (q : Frame) y,
      Near ε (torusCode (view q)) y → ∀ w,
      read q.second (tag (block h (view q))) y w = ask U refFee h q.input w) ↔
        2*ε < r^(h+1) := by
  constructor
  · rintro ⟨read,spec⟩
    by_contra! ge
    obtain ⟨w,v,hw,hv,diff,same,n⟩ := aligned_pair hh
    obtain ⟨y,wy,vy⟩ := midpoint_iff.mp (n.mono ge)
    let z : Sheet 0 := ⟨0,by decide⟩
    have convert (u : Word) (b : u.val (-1) = false) (hy : Near ε (torusCode u) y) :
        read false (tag (block h u)) y = play (cut h (raw u)) := by
      funext cmd
      let frame := enter z u
      have seen : view frame = u := view_enter _ _
      have first : frame.second = false := b
      have out := spec frame y (by rw [seen]; exact hy) cmd
      have e := (archive_source_profile U a h frame.input cmd).trans (source_play _ _ _)
      rw [return_block frame first,seen] at e
      rw [first,seen] at out
      exact out.trans e
    apply diff
    apply (block_iff _ _).mpr
    apply play_injective
    rw [← convert w hw wy,← convert v hv vy,same]
  · exact fun lt => ⟨program h,decode_all a hh he lt⟩

end
end D0.Condensed.Exchange.Reversible

/- Complete -/
namespace D0.Condensed.Exchange.Reversible
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Live Lab Function

noncomputable section

open TwoSidedGoldenSFT

theorem finish_letter (x : X) :
    oneTick^[refFee x] (beginAt x) = beginAt (save false x) := by
  by_cases e : beta x 0 = false
  · have fee : refFee x = 2 := by rw [refFee,e]; rfl
    rw [fee]
    change oneTick (oneTick (beginAt x)) = _
    simp [oneTick,beginAt,e]
  · have fee : refFee x = 1 := by rw [refFee,Bool.eq_true_of_not_eq_false e]; rfl
    rw [fee]
    change oneTick (beginAt x) = _
    simp [oneTick,beginAt,e]

theorem after_commands (x : X) (j : ℕ) :
    oneTick^[billed (save false) refFee j x] (beginAt x) =
      beginAt ((save false)^[j] x) := by
  induction j generalizing x with
  | zero => rfl
  | succ j ih =>
    rw [billed,add_comm,iterate_add_apply,finish_letter,ih,iterate_succ_apply]

theorem bit_shift (w : Word) (k : ℤ) (n : ℕ) :
    (shift^[n] w).val k = w.val (k+n) := by
  induction n generalizing k with
  | zero => simp
  | succ n ih =>
    rw [iterate_succ_apply']
    change (shift^[n] w).val (k+1) = _
    rw [ih]
    exact congrArg w.val (by omega)

theorem word_clock (q : Frame) (n : ℕ) : view (oneTick^[n] q) = shift^[n] (view q) := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [iterate_succ_apply',single,ih,iterate_succ_apply']

/-- The final debt bit is the phase at the actual deadline. -/
theorem deadline_bit (x : X) (h : ℕ) :
    (oneTick^[h] (beginAt x)).second = flag h x := by
  rw [← prev_view,word_clock,bit_shift]
  cases h with
  | zero => simpa using prev_view (beginAt x)
  | succ n =>
    rw [show (-1 : ℤ) + ↑(n+1 : ℕ) = n by omega]
    exact congrArg (fun u : GoldenSFT => u.val n) (join_front (beta x) (past x))

theorem exact_clock (x : X) (h : ℕ) :
    oneTick^[(flag h x).toNat] (oneTick^[h] (beginAt x)) =
      beginAt (endpoint (save false) h x) := by
  have done := after_commands x (steps h x)
  rw [paid_all (visible false),add_comm,iterate_add_apply] at done
  rw [endpoint]
  cases e : flag h x <;> rw [e] at done <;> exact done

theorem torus_endpoint (x : X) (h : ℕ) :
    torusCatMap^[(flag h x).toNat] (torusCatMap^[h] (torusCode (full x))) =
      torusCode (full (endpoint (save false) h x)) := by
  change torusCatMap^[(flag h x).toNat] (torusCatMap^[h] (torusCode (view (beginAt x)))) = _
  rw [← real_time,← real_time,exact_clock]
  rfl

/-- Consume the finite comparison protocol. Its result applies regardless
of the microscopic implementation. The phase, tag and noisy point belong
to one and the same actual run. -/
theorem read_checked {k m l h : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Setup k} {U : Act} {d : Charge} {f : Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (hh : 5 ≤ h)
    {ε : ℝ} (he : 0 ≤ ε) (safe : 2*ε < r^(h+1)) (q : Frame) (y : Torus2)
    (obs : Near ε (torusCode (view q)) y) (w : Commands) :
    program h q.second (tag (block h (view q))) y w = ask U d h q.input w := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol R book pass)
  exact decode_all a hh he safe _ _ obs _

end
end D0.Condensed.Exchange.Reversible
