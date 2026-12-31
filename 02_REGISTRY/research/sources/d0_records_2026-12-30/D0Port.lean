import D0Sensor

/- Skip -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

/-- Compute just the actual mode count. Evaluating the entire tower
would also construct the unrelated recursive capacity field. -/
def radix (i : ℕ) := (i+2)^4
theorem radix_eq (i : ℕ) : radix i = slots i := rfl

/-- The index of the first nontrivial residue step, counting downward. -/
def skipTo (v : ℕ) := Nat.sqrt (Nat.sqrt v) - 2

theorem fourth (v k : ℕ) : k ≤ Nat.sqrt (Nat.sqrt v) ↔ k^4 ≤ v := by
  rw [Nat.le_sqrt',Nat.le_sqrt',← pow_mul]

theorem jump {i v : ℕ} (hit : slots i ≤ v) :
    i ≤ skipTo v ∧ slots (skipTo v) ≤ v ∧ v < slots (skipTo v + 1) := by
  have e : i+2 ≤ Nat.sqrt (Nat.sqrt v) := (fourth _ _).mpr hit
  unfold skipTo
  refine ⟨by omega,?_,?_⟩
  · change (_+2)^4 ≤ _
    rw [← fourth]
    omega
  · change _ < (_+1+2)^4
    rw [← not_le,← fourth]
    omega

theorem decreases {i v : ℕ} (hit : slots i ≤ v) : v % slots (skipTo v) < v := by
  have pos : 0 < slots (skipTo v) := by change 0 < (_+2)^4; positivity
  exact (Nat.mod_lt _ pos).trans_le (jump hit).2.1

/-- Returns the requested lower value and the number of nontrivial
remainder operations. No traversal of the intervening empty levels. -/
def residue (i v : ℕ) : ℕ × ℕ :=
  if e : radix i ≤ v then
    let p := residue i (v % radix (skipTo v))
    (p.1,p.2+1)
  else (v,0)
termination_by v
decreasing_by exact decreases e

theorem residue_ok {i j : ℕ} (le : i ≤ j) (x : X) :
    (residue i (archiveStageProj j x).val).1 = (archiveStageProj i x).val := by
  induction j using Nat.strong_induction_on with
  | h j ih =>
    let v := (archiveStageProj j x).val
    have lt : v < slots j := (archiveStageProj j x).isLt
    rw [residue]
    split
    · rename_i hit
      obtain ⟨a,b,c⟩ := jump hit
      have step : skipTo v < j := more_slots.lt_iff_lt.mp (b.trans_lt lt)
      have through : (archiveStageProj (skipTo v) x).val = v % slots (skipTo v) := by
        have back := quiet step c (show (archiveStageProj j x).val = v from rfl)
        rw [← archiveStageProj_compat]
        exact congrArg (fun n => n % slots (skipTo v)) back
      change (residue i (v % slots (skipTo v))).1 = _
      rw [← through]
      exact ih _ step a
    · rename_i miss
      exact (quiet le (Nat.lt_of_not_ge miss) rfl).symm

theorem plain {i j v : ℕ} (e : v < slots j) :
    (residue i v).2 ≤ j-i := by
  rw [residue]
  split
  · rename_i hit
    have lt : skipTo v < j := more_slots.lt_iff_lt.mp ((jump hit).2.1.trans_lt e)
    have pos : 0 < slots (skipTo v) := by change 0 < (_+2)^4; positivity
    have prev := plain (i:=i) (Nat.mod_lt v pos)
    dsimp
    rw [radix_eq]
    have := (jump hit).1
    omega
  · simp
termination_by j
decreasing_by assumption

theorem half {v : ℕ} (big : slots 8 ≤ v) : 2*(v % slots (skipTo v)) < v := by
  obtain ⟨a,b,c⟩ := jump big
  have gap : 2*slots (skipTo v+1) ≤ 3*slots (skipTo v) := by
    generalize skipTo v = n at a ⊢
    obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le a
    change 2*(8+k+1+2)^4 ≤ 3*(8+k+2)^4
    ring_nf; omega
  have small : v < 2*slots (skipTo v) := by omega
  have e : v % slots (skipTo v) = v - slots (skipTo v) := by
    rw [Nat.mod_eq_sub_mod b,Nat.mod_eq_of_lt (by omega)]
  omega

/-- A bound in the number of bits of the input, not in the stage number.
This counts residue steps, not the bit complexity of a square root. -/
theorem work (i b v : ℕ) (len : v < 2^b) : (residue i v).2 ≤ b+8 := by
  induction b generalizing v with
  | zero =>
    have p := plain (i:=i) (j:=8) (len.trans_le (by decide))
    omega
  | succ b ih =>
    by_cases e : v < slots 8
    · have p := plain (i:=i) e
      omega
    rw [residue]
    split
    · rw [radix_eq]
      have p := half (Nat.le_of_not_gt e)
      rw [pow_succ] at len
      exact Nat.succ_le_succ (ih _ (by omega))
    · simp

end
end D0.Condensed.Exchange.Port

/- RawPorts -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

/-- An explicit second observable from an actual intermediate coordinate.
It is not an assumed value of the noncanonical past in the homeomorphism. -/
noncomputable def tap (x : X) (n : ℕ) : Bool :=
  decide ((archiveStageProj (inside n+1) x).val < slots (inside n))

theorem tapped (n : ℕ) (v : Sheet n) (b w : Bool) (x : X)
    (h : lower x (n+1) = push n v b (!w)) : tap x n = w := by
  obtain ⟨_,_,e⟩ := undo n v b (!w) x h
  rw [tap,e,middle]
  have lo : v.val < slots (inside n) := lt_of_lt_of_le
    (show v.val < slots (stage n) from v.isLt) (more_slots.monotone (space n).1)
  cases w <;> simp [lo]

def letters (m v : ℕ) : List Bool := List.ofFn fun i : Fin m =>
  decide ((residue (stage (i.val+1)) v).1 < radix (threshold i.val))

def extraBits (m v : ℕ) : List Bool := List.ofFn fun i : Fin m =>
  decide ((residue (inside i.val+1) v).1 < radix (inside i.val))

theorem letters_ok (m : ℕ) (x : X) :
    letters m (lower x m).val = prefixOf m (beta x) := by
  apply congrArg List.ofFn
  funext i
  rw [beta_at]
  exact congrArg (fun j => decide (j < slots (threshold i.val)))
    (residue_ok (stage_strict.monotone i.isLt) x)

theorem extra_ok (m : ℕ) (x : X) :
    extraBits m (lower x m).val = prefixOf m (tap x) := by
  apply congrArg List.ofFn
  funext i
  have h : inside i.val+1 ≤ stage m := by
    apply le_trans _ (stage_strict.monotone i.isLt)
    rw [stage_succ]
    exact (space _).2.1.trans (Nat.le_succ _)
  exact congrArg (fun j => decide (j < slots (inside i.val))) (residue_ok h x)

theorem tap_continuous : Continuous tap := by
  apply continuous_pi
  intro n
  let f := fun v : ArchivePoints (inside n+1) => decide (v.val < slots (inside n))
  exact (continuous_of_discreteTopology (f:=f)).comp (archiveStageProj _).continuous

def writePair (d : Triple) : (n : ℕ) → Sheet n
  | 0 => d.1
  | n+1 => push n (writePair d n) (d.2.1 n) (!(d.2.2 n))

def raw (d : Triple) : ℕ → ℕ
  | 0 => d.1.val
  | n+1 => raw d n + (if d.2.2 n then 0 else radix (inside n)) +
      (if d.2.1 n then 0 else radix (threshold n))

theorem raw_ok (d : Triple) (n : ℕ) : raw d n = (writePair d n).val := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [raw,ih,writePair,push,middle]
    cases d.2.2 n <;> rfl

theorem write_agree {d e : Triple} (n : ℕ) (z : d.1 = e.1)
    (a : Agree n d.2.1 e.2.1) (b : Agree n d.2.2 e.2.2) :
    writePair d n = writePair e n := by
  induction n with
  | zero => exact z
  | succ n ih =>
    rw [writePair,writePair,ih (fun i h => a i (by omega)) (fun i h => b i (by omega)),
      a n (by omega),b n (by omega)]

noncomputable def stepPoint (d : Triple) (n : ℕ) := sample n (writePair d n)

theorem write_lower (d : Triple) {i j n : ℕ} (low : i ≤ stage j) (le : j ≤ n) :
    archiveStageProj i (stepPoint d n) = archiveStageProj i (stepPoint d j) := by
  induction le with
  | refl => rfl
  | @step k le ih =>
    apply Eq.trans _ ih
    apply proj_back (low.trans (stage_strict.monotone le))
    have e : lower (stepPoint d (k+1)) (k+1) =
        push k (writePair d k) (d.2.1 k) (!(d.2.2 k)) := sample_at _ _
    exact (undo k _ _ _ _ e).1.trans (sample_at _ _).symm

noncomputable def loadPair (d : Triple) : X :=
  archiveHomeomorph.symm
    ⟨fun n => archiveStageProj n (stepPoint d n),by
      intro i
      rw [archiveStageProj_compat]
      exact write_lower d (stage_strict.id_le i) (Nat.le_succ _)⟩

theorem load_level (d : Triple) (n : ℕ) : lower (loadPair d) n = writePair d n := by
  change (archiveHomeomorph (loadPair d)).val (stage n) = _
  rw [loadPair,archiveHomeomorph.apply_symm_apply]
  exact (write_lower d (i:=stage n) (j:=n) le_rfl (stage_strict.id_le n)).trans (sample_at _ _)

@[simp] theorem load_mark (d : Triple) : mark (loadPair d) = d.1 := load_level d 0
@[simp] theorem load_beta (d : Triple) : beta (loadPair d) = d.2.1 := by
  funext i
  have e := load_level d (i+1)
  rw [writePair] at e
  exact (undo _ _ _ _ _ e).2.1

@[simp] theorem load_tap (d : Triple) : tap (loadPair d) = d.2.2 := by
  funext i
  have e := load_level d (i+1)
  rw [writePair] at e
  exact tapped _ _ _ _ _ e

theorem load_continuous : Continuous loadPair := by
  have e (n : ℕ) : Continuous (fun d => writePair d n) := by
    induction n with
    | zero => exact continuous_fst
    | succ n ih =>
      let g (a : Sheet n × Bool × Bool) := push n a.1 a.2.1 (!a.2.2)
      have t : Continuous (fun d : Triple => (writePair d n,d.2.1 n,d.2.2 n)) :=
        ih.prodMk (((continuous_apply n).comp continuous_snd.fst).prodMk
          ((continuous_apply n).comp continuous_snd.snd))
      exact (continuous_of_discreteTopology (f:=g)).comp t
  apply archiveHomeomorph.symm.continuous.comp
  apply Continuous.subtype_mk
  apply continuous_pi (A:=ArchivePoints)
  intro n
  let g := fun v : Sheet n => archiveStageProj n (sample n v)
  exact (continuous_of_discreteTopology (f:=g)).comp (e n)

end
end D0.Condensed.Exchange.Port

/- Drive -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

variable {U : Act} {h : ℕ}

/-- The second port and its image in the reversible reference model. -/
noncomputable def imageOf (x : X) := point (mark x,beta x,tap x)
@[simp] theorem image_first (x : X) : beta (imageOf x) = beta x := beta_point _
@[simp] theorem image_second (x : X) : Reversible.past (imageOf x) = tap x := past_point _
theorem on_all (x : X) : imageOf (loadPair (mark x,beta x,Reversible.past x)) = x := by
  simp only [imageOf,load_mark,load_beta,load_tap,assemble]

noncomputable def drive (x : X) :=
  loadPair (mark x,drop (beta x),put (beta x 0) (tap x))

def Forward (U : Act) : Prop := ∀ x, tap (U x) = put (beta x 0) (tap x)

theorem drive_first : Law drive := fun _ => load_beta _
theorem drive_second : Forward drive := fun _ => load_tap _

theorem drive_continuous : Continuous drive :=
  load_continuous.comp (continuous_mark.prodMk ((continuous_drop.comp continuous_beta).prodMk
    (put_cont ((continuous_apply 0).comp continuous_beta) tap_continuous)))

/-- The physical clock uses U. The lower value may change arbitrarily. -/
noncomputable def tick (U : Act) (q : Frame) : Frame :=
  if b : beta q.input 0 = false then
    if q.second then beginAt (U q.input) else ⟨q.input,true,fun _ => b⟩
  else beginAt (U q.input)

noncomputable def liftFrame (q : Frame) : Frame :=
  ⟨imageOf q.input,q.second,fun e => by rw [image_first,q.legal e]⟩

theorem compare_move (a : Law U) (b : Forward U) (x : X) :
    full (imageOf (U x)) = full (save false (imageOf x)) := by
  rw [full,full,visible,saved,image_first,image_second,image_first,image_second,a,b]
  rfl

theorem tick_word (a : Law U) (b : Forward U) (q : Frame) :
    view (liftFrame (tick U q)) = shift (view (liftFrame q)) := by
  rw [← single]
  by_cases f : beta q.input 0 = false
  · cases e : q.second <;>
      simp only [view,liftFrame,oneTick,tick,beginAt,image_first,f,↓reduceDIte,e,
        if_true,Bool.false_eq_true,if_false,compare_move a b]
  · have g : beta (imageOf q.input) 0 ≠ false := by simpa only [image_first] using f
    simp only [view,liftFrame,oneTick,tick,beginAt,dif_neg f,dif_neg g,
      Bool.false_eq_true,if_false,compare_move a b]

theorem measured (a : Law U) (b : Forward U) (x : X) (n : ℕ) :
    exposure n (imageOf x) = torusCode (view (liftFrame ((tick U)^[n] (beginAt x)))) := by
  rw [projected]
  apply congrArg torusCode
  induction n with
  | zero => rfl
  | succ n ih => rw [iterate_succ_apply',iterate_succ_apply',tick_word a b,ih]

def give (h : ℕ) (v : ℕ) := emit h (letters h v)

def gauge (h : ℕ) (hh : 4 ≤ h) (second : Bool) (v : ℕ) :=
  sense h hh second (letters (lengthAt h) v) (extraBits (lengthAt h) v)

theorem give_eq (h : ℕ) (x : X) :
    give h (lower x h).val = send h (imageOf x) := by
  rw [give,letters_ok,← emit_prefix,image_first]

theorem gauge_eq (hh : 4 ≤ h) (q : Frame) :
    gauge h hh q.second (lower q.input (lengthAt h)).val = recordAt h hh (liftFrame q) := by
  simp only [gauge,letters_ok,extra_ok,recordAt,liftFrame,stored,image_first,image_second]

theorem raw_read (hh : 4 ≤ h) (a : Law U) (b : Forward U) (x : X) (w : Commands) :
    let q := (tick U)^[whenRead h] (beginAt x)
    gridRead h (give h (lower x h).val)
      (gauge h hh q.second (lower q.input (lengthAt h)).val) w = some (ask U refFee h x w) := by
  let q := (tick U)^[whenRead h] (beginAt x)
  have eq : Near (r^(exponent h)/100) (exposure (whenRead h) (imageOf x))
      (torusCode (view (liftFrame q))) := (near_zero.mpr (measured a b x _)).mono (by positivity)
  have e := instrument_read hh a _ _ eq w
  have same : ask U refFee h (imageOf x) = ask U refFee h x := by
    rw [all_calls a,all_calls a,unpack_block,unpack_block,full,full,join_raw,join_raw,image_first]
  rw [emit_prefix,same] at e
  simp only [give_eq,gauge_eq]
  exact e

/-- A single concrete archive action, with its own observation and clock. -/
theorem concrete (hh : 4 ≤ h) (x : X) (w : Commands) :
    let q := (tick drive)^[whenRead h] (beginAt x)
    gridRead h (give h (lower x h).val)
      (gauge h hh q.second (lower q.input (lengthAt h)).val) w =
      some (ask drive refFee h x w) := raw_read hh drive_first drive_second x w

end
end D0.Condensed.Exchange.Port

/- Returns -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

variable {U : Act} {d : Charge}

/-- Swap the two readable streams for a fresh experiment. The same
calibrated device is used on this new preparation. -/
noncomputable def turn (x : X) := loadPair (mark x,tap x,beta x)
@[simp] theorem first_turn (x : X) : beta (turn x) = tap x := load_beta _
@[simp] theorem second_turn (x : X) : tap (turn x) = beta x := load_tap _

def Same (U : Act) (d : Charge) (x y : X) :=
  ∀ h w, ask U d h x w = ask U d h y w

/-- After a fresh reverse operation, all earlier reverse comparisons
are still available. The two tests start with the same fresh budget. -/
def Returns (U : Act) (d : Charge) :=
  ∀ x, Same U d (U (turn (U x))) (turn x)

/-- Independent recovery of the original first answer, from just the
two families of tests on the successor. No encoding is stipulated. -/
def Independent (U : Act) (d : Charge) :=
  ∀ x y, Same U d (U x) (U y) → Same U d (turn (U x)) (turn (U y)) →
    ask U d 1 x [] = ask U d 1 y []

/-- One reproducible orientation check per future and old record.
It uses the lower value zero and only the non-silence at budget two. -/
noncomputable def standard (s t : History) := loadPair (⟨0,by decide⟩,put true s,t)
def Short (U : Act) (d : Charge) :=
  ∀ s t, pulse U d 2 (turn (U (standard s t))) ≠ none

def RoundTrip (U : Act) (d : Charge) := Returns U d ∧ Independent U d ∧ Short U d

theorem same_iff (a : Law U) (x y : X) : Same U refFee x y ↔ beta x = beta y := by
  have eq (h : ℕ) (v : X) : ask U refFee h v = play (cut h (beta v)) := by
    rw [all_calls a,unpack_block,full,join_raw]
  constructor
  · intro e
    funext i
    have q := funext (e (2*(i+1)))
    rw [eq,eq] at q
    exact agree_of_cut _ _ le_rfl (play_injective q) i (by omega)
  · intro e h w
    rw [eq,eq,e]

theorem restore_iff (a : Law U) :
    Returns U refFee ↔ ∀ x, drop (tap (U x)) = tap x := by
  simp only [Returns,same_iff a,a _,first_turn]

theorem independent_iff (a : Law U) :
    Independent U refFee ↔
      ∀ x y, drop (beta x) = drop (beta y) → tap (U x) = tap (U y) →
        beta x 0 = beta y 0 := by
  have now (x : X) : ask U refFee 1 x [] = some (beta x 0) := rfl
  simp only [Independent,same_iff a,a _,first_turn,now,Option.some.injEq]

theorem short_iff (U : Act) :
    Short U refFee ↔ ∀ s t, tap (U (standard s t)) 0 = true := by
  have live (x : X) : pulse U refFee 2 (turn x) ≠ none ↔ tap x 0 = true := by
    rw [emitted,refFee,first_turn]
    cases tap x 0 <;> simp [cost]
  simp only [Short,live]

theorem equal_head {s t : History} (e : s 0 = t 0) (f : drop s = drop t) : s = t := by
  exact (put_drop s).symm.trans (by rw [e,f,put_drop])

/-- Fix the old second record and all the remaining answers. A missing B
would leave the same two post-experiment profiles as a prepared A. -/
theorem force_B (old : ∀ x, drop (tap (U x)) = tap x)
    (distinguish : ∀ x y, drop (beta x) = drop (beta y) → tap (U x) = tap (U y) →
        beta x 0 = beta y 0)
    (base : ∀ s t, tap (U (standard s t)) 0 = true)
    (x : X) (b : beta x 0 = false) : tap (U x) 0 = false := by
  by_contra bad
  have h := Bool.eq_true_of_not_eq_false bad
  let z := standard (drop (beta x)) (tap x)
  have e : tap (U x) = tap (U z) := by
    apply equal_head (h.trans (base _ _).symm)
    rw [old,old]
    simp only [standard,load_tap]
  have contradiction := distinguish x z (by simp [z,standard]) e
  simp [z,standard,b] at contradiction

/-- An uncalibrated A cannot hide a reversal on another internal state:
its B sibling is already forced by the previous contradiction. -/
theorem force_transfer (a : Law U) (pass : RoundTrip U refFee) : Forward U := by
  obtain ⟨o,i,p⟩ := pass
  have old := (restore_iff a).mp o
  have distinguish := (independent_iff a).mp i
  have B := force_B old distinguish ((short_iff U).mp p)
  intro x
  apply equal_head _ (old x)
  rw [put_zero]
  cases hx : beta x 0 with
  | false => exact B x hx
  | true =>
    by_contra bad
    have h := Bool.eq_false_of_not_eq_true bad
    let y := loadPair (mark x,put false (drop (beta x)),tap x)
    have b : beta y 0 = false := by simp [y]
    have e : tap (U x) = tap (U y) := by
      apply equal_head (h.trans (B _ b).symm)
      rw [old,old]
      simp only [y,load_tap]
    exact (Ne.symm Bool.false_ne_true) (hx.symm.trans ((distinguish x y (by simp [y]) e).trans b))

theorem comparisons_iff (a : Law U) : RoundTrip U refFee ↔ Forward U := by
  refine ⟨force_transfer a,fun b => ?_⟩
  refine ⟨(restore_iff a).mpr ?_,(independent_iff a).mpr ?_,(short_iff U).mpr ?_⟩
  · intro x; rw [b,drop_put]
  · intro x y _ eq; rw [b,b] at eq; exact congrFun eq 0
  · intro s t; rw [b,put_zero]; simp [standard]

/-- The tested law is consumed on the very same U and its physical tick. -/
theorem port_checked {k m l h : ℕ} {C : Wire.Board k m} {G : Wire.Gates k m l}
    {S : Lab.Setup k} {f : Lab.Instrument k} {L : List (Wire.Visit k)}
    (R : Wire.Runs S C G U d) (book : Wire.Packet S U d l L f)
    (pass : Wire.judge C l L f = true) (reverse : RoundTrip U d) (hh : 4 ≤ h)
    (x : X) (w : Commands) :
    let q := (tick U)^[whenRead h] (beginAt x)
    gridRead h (give h (lower x h).val)
      (gauge h hh q.second (lower q.input (lengthAt h)).val) w = some (ask U d h x w) := by
  obtain ⟨rfl,a⟩ := (criterion U d).mp (Wire.protocol R book pass)
  exact raw_read hh a (force_transfer a reverse) x w

end
end D0.Condensed.Exchange.Port

/- Obstructions -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

/-- All hostile controls are continuous, on the very same D0 archive. -/
noncomputable def forget (x : X) :=
  loadPair (mark x,drop (beta x),put (beta x 0) allA)
noncomputable def flipOld (x : X) :=
  loadPair (mark x,drop (beta x),put (!(beta x 0)) (tap x))

def flagMark (b : Bool) : Sheet 0 := ⟨b.toNat,by cases b <;> decide⟩
noncomputable def side (x : X) :=
  loadPair (flagMark (beta x 0),drop (beta x),put true (tap x))

theorem forget_law : Law forget := fun _ => load_beta _
theorem flip_law : Law flipOld := fun _ => load_beta _
theorem side_law : Law side := fun _ => load_beta _

theorem continuous_forget : Continuous forget :=
  load_continuous.comp (continuous_mark.prodMk ((continuous_drop.comp continuous_beta).prodMk
    (put_cont ((continuous_apply 0).comp continuous_beta) continuous_const)))

theorem continuous_flip : Continuous flipOld :=
  load_continuous.comp (continuous_mark.prodMk ((continuous_drop.comp continuous_beta).prodMk
    (put_cont ((continuous_of_discreteTopology (f:=Bool.not)).comp
      ((continuous_apply 0).comp continuous_beta)) tap_continuous)))

theorem continuous_side : Continuous side :=
  load_continuous.comp (((continuous_of_discreteTopology (f:=flagMark)).comp
    ((continuous_apply 0).comp continuous_beta)).prodMk
    ((continuous_drop.comp continuous_beta).prodMk (put_cont continuous_const tap_continuous)))

theorem without_return :
    Independent forget refFee ∧ Short forget refFee ∧ ¬ Returns forget refFee := by
  rw [independent_iff forget_law,short_iff,restore_iff forget_law]
  refine ⟨fun x y _ hit => ?_,?_,?_⟩
  · simpa only [forget,load_tap,put_zero] using congrFun hit 0
  · intro s t
    simp [forget,standard]
  · intro keep
    have e := congrFun (keep (standard allA allB)) 0
    simp [forget,standard,allA,allB] at e

theorem without_orientation :
    Returns flipOld refFee ∧ Independent flipOld refFee ∧ ¬ Short flipOld refFee := by
  rw [restore_iff flip_law,independent_iff flip_law,short_iff]
  refine ⟨?_,?_,?_⟩
  · intro x; simp [flipOld]
  · intro x y _ hit
    simpa [flipOld] using congrArg Bool.not (congrFun hit 0)
  · intro cost
    simpa [flipOld,standard] using cost allA allA

/-- A different decoding really exists. It changes the meaning of
the fresh reverse tariff test on the fixed old scale. -/
theorem reversed_alphabet (x : X) :
    (fun i => !(tap (flipOld x) i)) = put (beta x 0) (fun i => !(tap x i)) := by
  funext i
  cases i <;> simp [flipOld,put]

theorem without_independence :
    Returns side refFee ∧ Short side refFee ∧ ¬ Independent side refFee := by
  rw [restore_iff side_law,short_iff,independent_iff side_law]
  refine ⟨?_,?_,?_⟩
  · intro x; simp [side]
  · intro s t; simp [side]
  · intro ok
    let v := loadPair (flagMark false,put false allA,allA)
    have t := ok (standard allA allA) v (by simp [v,standard]) (by simp [side,v,standard])
    simp [standard,v] at t

theorem extra_internal (x : X) : decide ((mark (side x)).val = 1) = beta x 0 := by
  simp only [side,load_mark,flagMark]
  cases beta x 0 <;> rfl

theorem all_forward (U : Act) (a : Law U) :
    Passed U refFee ∧ ∀ x h w, ask U refFee h x w = ask drive refFee h x w :=
  ⟨(criterion _ _).mpr ⟨rfl,a⟩,indistinguishable a drive_first⟩

theorem hostile :
    (RoundTrip drive refFee ∧ Passed drive refFee) ∧
    (∀ V ∈ [forget,flipOld,side], Continuous V ∧ Passed V refFee ∧ ¬ Forward V ∧
      ∀ x h w, ask V refFee h x w = ask drive refFee h x w) := by
  refine ⟨⟨(comparisons_iff drive_first).mpr drive_second,(all_forward _ drive_first).1⟩,?_⟩
  intro V mem
  simp only [List.mem_cons,List.not_mem_nil,or_false] at mem
  rcases mem with rfl|rfl|rfl
  · have p := all_forward _ forget_law
    exact ⟨continuous_forget,p.1,
      fun e => without_return.2.2 (((comparisons_iff forget_law).mpr e).1),p.2⟩
  · have p := all_forward _ flip_law
    exact ⟨continuous_flip,p.1,
      fun e => without_orientation.2.2 (((comparisons_iff flip_law).mpr e).2.2),p.2⟩
  · have p := all_forward _ side_law
    exact ⟨continuous_side,p.1,
      fun e => without_independence.2.2 (((comparisons_iff side_law).mpr e).2.1),p.2⟩

end
end D0.Condensed.Exchange.Port

/- Access -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

variable {U : Act} {j h n K : ℕ} {ε : ℝ}

theorem lower_middle (d : Triple) (n : ℕ) :
    (archiveStageProj (threshold n) (loadPair d)).val =
      middle n (writePair d n) (!(d.2.2 n)) := by
  rw [← archiveStageProj_compat]
  change (archiveStageProj (threshold n+1) (loadPair d)).val % slots (threshold n) = _
  rw [← stage_succ]
  change (lower (loadPair d) (n+1)).val % slots (threshold n) = _
  have lt := ((fits n (writePair d n) (!(d.2.2 n))).1).trans_le (more_slots.monotone (space n).2.1)
  rw [load_level,writePair]
  cases d.2.1 n <;> simp [push,Nat.mod_eq_of_lt lt]

noncomputable def seam (n : ℕ) (b : Bool) : Triple :=
  (⟨0,by decide⟩,padA n (twin b),allA)

theorem same_below (n : ℕ) (le : j < stage (n+1)) :
    archiveStageProj j (loadPair (seam n true)) = archiveStageProj j (loadPair (seam n false)) := by
  rw [stage_succ] at le
  apply proj_back (Nat.le_of_lt_succ le)
  have pref (s t : History) (k : ℕ) : Agree k (padA k s) (padA k t) := by
    induction k with
    | zero => exact agree_zero _ _
    | succ k ih =>
      intro i fi
      cases i with
      | zero => rfl
      | succ i => exact ih i (by omega)
  have e := write_agree (d:=seam n true) (e:=seam n false) n rfl
    (pref _ _ n) (fun _ _ => rfl)
  apply Fin.ext
  rw [lower_middle,lower_middle,e]
  rfl

theorem same_orbit (n m : ℕ) :
    exposure m (imageOf (loadPair (seam n true))) =
      exposure m (imageOf (loadPair (seam n false))) := by
  rw [exposure,exposure]
  apply congrArg
  simp only [readout,full,image_first,image_second,load_beta,load_tap]
  apply (lattice_iff _ _).mpr
  refine ⟨0,0,?_,?_⟩
  · simp only [Int.cast_zero,mul_zero,add_zero,sub_eq_zero]
    apply mul_left_cancel₀ r_pos.ne'
    rw [← p_raw,← p_raw,join_raw,join_raw]
    simp only [seam,z_padA,twin_equal]
  · simp [rear,seam]

theorem distinct_answer (a : Law U) (n : ℕ) :
    ask U refFee (n+1) (loadPair (seam n true)) ≠
    ask U refFee (n+1) (loadPair (seam n false)) := by
  intro eq
  simp only [all_calls a,unpack_block,full,join_raw,load_beta] at eq
  have e := congrArg (rank (n+1)) (play_injective eq)
  change index (n+1) (padA n (twin true)) = index (n+1) (padA n (twin false)) at e
  simp [small_index] at e

/-- Even a complete exact torus trajectory and arbitrarily many tags
cannot compensate for one missing inverse-limit level at the source. -/
theorem necessary_stage {T : Type} (a : Law U)
    (b : X → T) (limited : ReadsAt j b)
    (read : T → (ℕ → Torus2) → Commands → Answer)
    (ok : ∀ x, read (b x) (fun i => exposure i (imageOf x)) = ask U refFee h x) (pos : 1 ≤ h) :
    stage h ≤ j := by
  cases h with
  | zero => omega
  | succ m =>
    by_contra! bad
    apply distinct_answer a m
    rw [← ok,← ok,read_equal limited (same_below m bad),funext (same_orbit m)]

end
end D0.Condensed.Exchange.Port

/- Joint -/
namespace D0.Condensed.Exchange.Port
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor
open scoped goldenRatio

section

variable {U : Act} {j h n K : ℕ} {ε : ℝ}

noncomputable def sight (U : Act) (n : ℕ) (x : X) :=
  torusCode (view (liftFrame ((tick U)^[n] (beginAt x))))

def AtDepth (U : Act) (d : Charge) (j h n : ℕ) (ε : ℝ) (K : ℕ) :=
  ∃ (b : X → Fin K) (read : Fin K → Torus2 → Commands → Answer),
    ReadsAt j b ∧ ∀ x y, Near ε (sight U n x) y → read (b x) y = ask U d h x

theorem same_image (a : Law U) (x : X) (h : ℕ) :
    ask U refFee h (imageOf x) = ask U refFee h x := by
  rw [all_calls a,all_calls a,unpack_block,unpack_block,full,full,join_raw,join_raw,image_first]

theorem lower_limits (a : Law U) (b : Forward U) (pos : 1 ≤ h) (he : 0 ≤ ε)
    (ok : AtDepth U refFee j h n ε K) : stage h ≤ j ∧ Timed U refFee h n ε K := by
  obtain ⟨tag,read,access,rule⟩ := ok
  constructor
  · apply necessary_stage a tag access (fun i path => read i (path n)) _ pos
    intro x
    apply rule
    exact (near_zero.mpr (measured a b x n).symm).mono he
  · let t (x : X) := loadPair (mark x,beta x,Reversible.past x)
    refine ⟨tag ∘ t,read,fun x y e w => ?_⟩
    have split : imageOf (t x) = x := on_all _
    have hit : Near ε (sight U n (t x)) y := by
      rw [sight,← measured a b,split]
      exact e
    have same := same_image a (t x) h
    rw [split] at same
    rw [comp_apply,rule _ _ hit,← same]

theorem sufficient_depth (a : Law U) (b : Forward U) (hh : 4 ≤ h) (delay : 2*n+2 ≤ h)
    (le : stage h ≤ j) (small : 2*ε < r^(h+1-n)) :
    AtDepth U refFee j h n ε 4 := by
  let e := (r^(h+1-n)-2*ε)/4
  have pos : 0 < e := by unfold e; linarith
  have safe : 2*(ε+e) < r^(h+1-n) := by unfold e; linarith
  choose g good using rational_near e pos
  refine ⟨fun x => give h (lower x h).val,
    fun i y w => (readAt h n i (g y) w).getD none,
    ReadsAt.mono (n:=stage h) ⟨fun v => give h v.val,fun _ => rfl⟩ le,?_⟩
  intro x y near
  rw [sight,← measured a b] at near
  funext w
  dsimp only
  rw [give_eq,read_exact a hh delay safe _ _ (near.add (good y)),same_image a]
  rfl

/-- Exact joint frontier for the actual action and one observed point.
The raw tag encoder is computable. An arbitrary real report in the
existence statement is approximated by a rational using choice. -/
theorem joint (a : Law U) (test : RoundTrip U refFee) (hh : 4 ≤ h)
    (delay : 2*n+2 ≤ h) (he : 0 ≤ ε) :
    AtDepth U refFee j h n ε 4 ↔ stage h ≤ j ∧ 2*ε < r^(h+1-n) := by
  have b := force_transfer a test
  constructor
  · intro ok
    obtain ⟨le,t⟩ := lower_limits a b (by omega) he ok
    exact ⟨le,(timing_limit a hh delay).mp t⟩
  · exact fun ⟨le,safe⟩ => sufficient_depth a b hh delay le safe

theorem two_bits_needed (a : Law U) (test : RoundTrip U refFee) (hh : 3 ≤ h)
    (he : 0 ≤ ε) (ok : AtDepth U refFee j h n ε K) : 4 ≤ K :=
  need_four a hh he (lower_limits a (force_transfer a test) (by omega) he ok).2

end
end D0.Condensed.Exchange.Port
