import D0Paid

/- Patch -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

/-- The jump tap is read at a definite intermediate coordinate. -/
theorem past_same {x y : X} {n : ℕ} (e : lower x n = lower y n) :
    Agree n (tap x) (tap y) := by
  intro i hi
  have h : inside i+1 ≤ stage n := by
    apply le_trans _ (stage_strict.monotone hi)
    rw [stage_succ]
    exact (space _).2.1.trans (Nat.le_succ _)
  rw [tap,tap,proj_back h e]

/-- Both streams can be continued by B beyond any actual level.
All the hidden fields through that level are kept. -/
noncomputable def fill (m : ℕ) (x : X) : (n : ℕ) → Sheet n
  | 0 => lower x 0
  | n+1 => if n < m then lower x (n+1) else push n (fill m x n) false true

theorem same_fill (m : ℕ) (x : X) {n : ℕ} (h : n ≤ m) : fill m x n = lower x n := by
  cases n with
  | zero => rfl
  | succ n => rw [fill,if_pos (show n < m from h)]

noncomputable def approx (m : ℕ) (x : X) (n : ℕ) := sample n (fill m x n)

theorem kept_fill (m : ℕ) (x : X) (n : ℕ) :
    lower (approx m x (n+1)) n = fill m x n := by
  have e : lower (approx m x (n+1)) (n+1) = fill m x (n+1) := sample_at _ _
  rw [fill] at e
  split at e
  · rename_i h
    rw [same_fill _ _ h.le]
    exact proj_back (stage_strict.monotone (Nat.le_succ _)) e
  · exact (undo _ _ _ _ _ e).1

theorem fixed_fill (m : ℕ) (x : X) {i n j : ℕ} (hi : i ≤ stage n) (le : n ≤ j) :
    archiveStageProj i (approx m x j) = archiveStageProj i (approx m x n) := by
  induction le with
  | refl => rfl
  | @step k le ih =>
    apply Eq.trans _ ih
    apply proj_back (hi.trans (stage_strict.monotone le))
    exact (kept_fill m x k).trans (sample_at _ _).symm

noncomputable def closeB (m : ℕ) (x : X) : X :=
  archiveHomeomorph.symm
    ⟨fun n => archiveStageProj n (approx m x n),by
      intro i
      rw [archiveStageProj_compat]
      exact fixed_fill m x (stage_strict.id_le i) (Nat.le_succ _)⟩

theorem closed_level (m : ℕ) (x : X) (n : ℕ) : lower (closeB m x) n = fill m x n := by
  change (archiveHomeomorph (closeB m x)).val (stage n) = _
  rw [closeB,archiveHomeomorph.apply_symm_apply]
  exact (fixed_fill m x (i:=stage n) (n:=n) le_rfl (stage_strict.id_le n)).trans
    (sample_at _ _)

theorem kept_level (m : ℕ) (x : X) : lower (closeB m x) m = lower x m :=
  (closed_level m x m).trans (same_fill m x le_rfl)

theorem forced {m i : ℕ} (x : X) (h : m ≤ i) :
    beta (closeB m x) i = false ∧ tap (closeB m x) i = false := by
  have e := closed_level m x (i+1)
  rw [fill,if_neg (by omega)] at e
  exact ⟨(undo _ _ _ _ _ e).2.1,tapped _ _ _ _ _ e⟩

end
end D0.Condensed.Exchange.Depth

/- WindowLaw -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}

/-- No requirement on the newly written bit. -/
def Focus (m : ℕ) (U : Act) :=
  ∀ x i, i < m → beta (U x) i = beta x (i+1) ∧ tap (U x) (i+1) = tap x i

theorem low_focus (a : Focus m U) (h : Hole x (2*n+1+3)) :
    Thin 6 (closeB m (U x)) (2*n+1+1) := by
  intro p low ne
  obtain ⟨j,rfl|rfl⟩ := parity p
  · rw [Layers.future]
    rcases lt_or_ge j m with e|e
    · rw [same_prefix (kept_level _ _) _ e,(a _ _ e).1,← Layers.future,h]
      omega
    · exact (forced _ e).1
  · rw [older]
    rcases lt_or_ge (j+1) m with e|e
    · rw [past_same (kept_level _ _) _ e,(a _ j (by omega)).2]
      cases j with
      | zero => omega
      | succ j => rw [← older,h]; omega
    · exact (forced _ e).2

theorem high_focus (a : Focus m U) (h : Hole (U x) (2*n+3)) :
    Thin 6 (closeB m x) (2*n+1) := by
  intro p low ne
  obtain ⟨j,rfl|rfl⟩ := parity p
  · rw [Layers.future]
    rcases lt_or_ge j m with e|e
    · rw [same_prefix (kept_level _ _) _ e]
      cases j with
      | zero => omega
      | succ j =>
        rw [← (a x j (by omega)).1,← Layers.future,h]
        omega
    · exact (forced _ e).1
  · rw [older]
    rcases lt_or_ge (j+1) m with e|e
    · rw [past_same (kept_level _ _) _ e,← (a x _ e).2,← older,h]
      omega
    · exact (forced _ e).2

end
end D0.Condensed.Exchange.Depth

/- Squeeze -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}


theorem bottleneck {A : Type} [Fintype A] (p : ℕ) (start : 6 ≤ p) (v : A → X)
    (thin : ∀ i, Thin 6 (closeB m (v i)) (p+1)) (d : ℕ)
    (big : d * Fintype.card (Keys 6 p) ≤ Fintype.card A) :
    ∃ g : Fin d → A, Injective g ∧ ∀ i j, lower (v (g i)) m = lower (v (g j)) m := by
  have one : Nonempty (Keys 6 p) := ⟨key _ _ baseline⟩
  obtain ⟨g,ig,eq⟩ := crowd (fun i => key 6 p (closeB m (v i))) big
  refine ⟨g,ig,fun i j => ?_⟩
  have f := determined le_rfl start (thin _) (thin _) (eq i j)
  rw [← kept_level m (v (g i)),← kept_level m (v (g j)),f]

/-- Even at a single finite horizon this many inputs must have the
same full successor reading through stage m. -/
theorem squeeze (a : Focus m U) (s : ℕ) :
    ∃ f : Fin (limit s+1) → X,
      Injective (fun i => archiveStageProj (threshold (8+s)) (f i)) ∧
      (∀ i, beta (f i) = spike (8+s) ∧ tap (f i) = allB) ∧
      ∀ i j, lower (U (f i)) m = lower (U (f j)) m := by
  obtain ⟨u,r,h⟩ := large_class (by omega) (two_ratios s).1
  obtain ⟨g,ig,eq⟩ := bottleneck (2*(6+s)+1) (by omega) (U ∘ u)
    (fun i => low_focus a (h i).1.1) (limit s+1) (by simp)
  refine ⟨u ∘ g,?_,?_,eq⟩
  · intro i j e
    apply ig
    apply r
    apply finite_witness (h (g i)).2 (h (g j)).2
    rw [show 2*(6+s)+1+2+1 = 2*(8+s) by omega,even]
    exact e
  · intro i
    have k := (h (g i)).1
    rw [show 2*(6+s)+1+3=2*(8+s) by omega] at k
    exact single_letter k.1 k.2

/-- The opposite direction needs only surjectivity of U.
There is no assumption of causality, topology or a finite circuit. -/
theorem expand (a : Focus m U) (ontoU : Surjective U) (s : ℕ) :
    ∃ f : Fin (limit s+1) → X,
      Injective (fun i => archiveStageProj (inside (8+s)) (U (f i))) ∧
      (∀ i, beta (U (f i)) = allB ∧ tap (U (f i)) = spike (8+s)) ∧
      ∀ i j, lower (f i) m = lower (f j) m := by
  obtain ⟨u,r,h⟩ := large_class (by omega) (two_ratios s).2
  choose v hv using fun i => ontoU (u i)
  obtain ⟨g,ig,eq⟩ := bottleneck (2*(6+s)) (by omega) v
    (fun i => high_focus (n:=6+s) a (by rw [hv]; exact (h i).1.1)) (limit s+1) (by simp)
  refine ⟨v ∘ g,?_,?_,eq⟩
  · intro i j e
    simp only [comp_apply,hv] at e
    apply ig
    apply r
    apply finite_witness (h (g i)).2 (h (g j)).2
    rw [show 2*(6+s)+2+1 = 2*(7+s)+1 by omega,odd,show 7+s+1=8+s by omega]
    exact e
  · intro i
    simp only [comp_apply,hv]
    have k := (h (g i)).1
    rw [show 2*(6+s)+3=2*(7+s)+1 by omega] at k
    have t := single_old k.1 k.2
    rwa [show 7+s+1=8+s by omega] at t

end
end D0.Condensed.Exchange.Depth

/- LawBudget -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}

variable {R : Rig} {H price : ℕ}

theorem last_visible {h i : ℕ} {s t : History} (hbig : 2*i < h) (e : cut h s = cut h t) :
    s i = t i := by
  induction i generalizing s t h with
  | zero =>
    cases h with
    | zero => omega
    | succ h => rw [cut_succ,cut_succ h t] at e; exact (List.cons.inj e).1
  | succ i ih =>
    cases h with
    | zero => omega
    | succ h =>
      rw [cut_succ,cut_succ h t,List.cons.injEq] at e
      obtain ⟨f,g⟩ := e
      rw [f] at g
      have := cost_bounds (t 0)
      exact ih (by omega : 2*i < h+1-cost (t 0)) g

theorem measured (pass : Suite R price H) (wide : 2*m+3+price ≤ H) :
    Focus m (R.move true) := by
  intro x i hi
  have eq := after_one pass le_rfl x true
  dsimp only at eq
  have e := necessary drive_first (price:=price) (h:=H-refFee x)
    (x:=R.move true x) (y:=drive x) (funext fun w => by
       rw [← model_eq,← model_eq]; exact congrFun eq w)
  have lo : refFee x ≤ 2 := (cost_bounds _).2
  rw [drive_first _,drive_second _] at e
  exact ⟨last_visible (by omega : 2*i < H-refFee x) e.1,
    last_visible (by omega : 2*(i+1) < H-refFee x-price) e.2⟩

/-- Reduction at one step with no restriction on zero cost switches. -/
theorem suffice (bill : Bill R price H)
    (ok : ∀ c x, let j := H-(model price).pay c x
      store price (j,R.move c x) = store price (j,(model price).move c x)) :
    Suite R price H := by
  apply suite_iff.mpr
  intro h le x
  funext w
  induction w generalizing x h with
  | nil => rfl
  | cons c w ih =>
    rw [Paid.cons,Paid.cons,balance bill _ _ le]
    rw [ih _ ((Nat.sub_le _ _).trans le),model_eq,model_eq,
      ← transfer drive_first drive_second,← transfer drive_first drive_second,
      keep (ok c x) (Nat.sub_le_sub_right le _)]

noncomputable def cheap (price H : ℕ) (x : X) :=
  loadPair (mark x,drop (beta x),finiteStream (cut (H-refFee x-price) (put (beta x 0) (tap x))))

noncomputable def rivalRig (price H : ℕ) : Rig :=
  ⟨fun c => if c then cheap price H else turn, (model price).pay⟩

theorem cheap_law (price H : ℕ) : Law (cheap price H) := fun _ => load_beta _

theorem cheap_cont (price H : ℕ) : Continuous (cheap price H) := by
  let g := fun b : Bool => fun x : X => finiteStream (cut (H-cost b-price) (put b (tap x)))
  have cg (b : Bool) : Continuous (g b) := by
    have ins : Continuous (fun x : X => put b (tap x)) := put_cont continuous_const tap_continuous
    exact (((cut_local (H-cost b-price)).comp_continuous ins).comp finiteStream).continuous
  have c := continuous_switch (fun x : X => beta x 0) g ((continuous_apply 0).comp continuous_beta) cg
  exact load_continuous.comp (continuous_mark.prodMk
    ((continuous_drop.comp continuous_beta).prodMk c))

theorem cheap_old (price H : ℕ) (x : X) : tap (cheap price H x) =
    finiteStream (cut (H-refFee x-price) (put (beta x 0) (tap x))) :=
  load_tap _

theorem cheap_store (price H : ℕ) (x : X) :
    store price (H-refFee x,cheap price H x) = store price (H-refFee x,drive x) := by
  simp only [store,cheap_law _ _ _,cheap_old,drive_first _,drive_second _]
  rw [finiteStream,cut_prepend]

theorem cheap_pass (price H : ℕ) : Suite (rivalRig price H) price H := by
  have v : Bill (rivalRig price H) price H := by simp only [Bill,rivalRig,implies_true]
  refine suffice v ?_
  intro c x
  cases c <;> simp only [rivalRig,model,if_true,Bool.false_eq_true,if_false]
  exact cheap_store _ _ _

theorem late_B (m : ℕ) :
    finiteStream (cut (2*m) allB) m = true := by
  induction m with
  | zero => rw [Nat.mul_zero,cut_zero]; rfl
  | succ m ih =>
    rw [show 2*(m+1)=2*m+1+1 by omega,cut_succ]
    have feeB : cost (allB 0) = 2 := rfl
    rw [feeB,show 2*m+1+1-2=2*m by omega]
    exact ih

theorem sharp_price (m price : ℕ) :
    (∀ R, Suite R price (2*(m+1)+3+price) → Focus (m+1) (R.move true)) ∧
      ∃ R, Suite R price (2*(m+1)+2+price) ∧ Law (R.move true) ∧ Continuous (R.move true) ∧ ¬Focus (m+1) (R.move true) := by
  refine ⟨fun _ pass => measured pass le_rfl,⟨_,cheap_pass _ _,cheap_law _ _,cheap_cont _ _,?_⟩⟩
  intro ok
  have e := (ok baseline m (by omega)).2
  change tap (cheap price (2*(m+1)+2+price) baseline) (m+1) = tap baseline m at e
  simp only [cheap,load_tap,baseline,refFee,load_beta] at e
  rw [show cost (allB 0) = 2 by rfl,show 2*(m+1)+2+price-2-price=2*(m+1) by omega,
    show put (allB 0) allB = allB from put_drop allB,late_B] at e
  contradiction

end
end D0.Condensed.Exchange.Depth

/- Beyond -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}

variable {R : Rig} {price H : ℕ}

def Bounded (f : X → X) (j l K : ℕ) :=
  ∃ (word : X → Fin K) (read : ArchivePoints j → Fin K → ArchivePoints l),
    ∀ x, read (archiveStageProj j x) (word x) = archiveStageProj l (f x)

theorem plain_bound {j l K : ℕ} (pos : 0 < K) (a : ReadsAt j (archiveStageProj l ∘ U)) :
    Bounded U j l K := by
  obtain ⟨r,e⟩ := a
  exact ⟨fun _ => ⟨0,pos⟩,fun v _ => r v,e⟩

theorem spill {j l K : ℕ} {f : Fin (K+1) → X}
    (big : Injective (fun i => archiveStageProj l (U (f i))))
    (same : ∀ i t, archiveStageProj j (f i) = archiveStageProj j (f t)) :
    ¬ Bounded U j l K := by
  rintro ⟨word,read,e⟩
  have sep : Injective (word ∘ f) := by
    intro i t h
    apply big
    change archiveStageProj l (U (f i)) = archiveStageProj l (U (f t))
    rw [← e,← e,same i t,show word (f i) = word (f t) from h]
  have := Fintype.card_le_of_injective _ sep
  simp only [Fintype.card_fin] at this
  omega

theorem forward_cost (a : Focus m U) (ontoU : Surjective U) (s : ℕ) :
    ¬Bounded U (stage m) (inside (8+s)) (limit s) := by
  obtain ⟨f,d,_,e⟩ := expand a ontoU s
  exact spill d e

theorem reverse_cost (a : Focus m U) {V : Act} (inv : LeftInverse V U) (s : ℕ) :
    ¬Bounded V (stage m) (threshold (8+s)) (limit s) := by
  obtain ⟨f,d,_,e⟩ := squeeze a s
  exact spill (f:=U ∘ f) (by simpa only [comp_apply,inv _] using d) e

/-- A finite budget obstruction to microscopic reversibility. -/
theorem finite_barrier (pass : Suite R price H) (wide : 2*m+3+price ≤ H) (s : ℕ) :
    (Bounded (R.move true) (stage m) (inside (8+s)) (limit s) →
        ¬Surjective (R.move true)) ∧
    (∀ V, Bounded V (stage m) (threshold (8+s)) (limit s) →
        ¬LeftInverse V (R.move true)) :=
  ⟨fun b ontoU => forward_cost (measured pass wide) ontoU s b,
    fun _ b inv => reverse_cost (measured pass wide) inv s b⟩

/-- Fixed input radius for even ONE hidden output gives a finite
test without requiring continuity of the whole operation. -/
theorem finite_stop {j : ℕ} (a : ReadsAt j (archiveStageProj (inside 8) ∘ R.move true))
    (enough : j ≤ stage m) (pass : Suite R price (2*m+3+price)) :
    ¬Surjective (R.move true) :=
  (finite_barrier pass le_rfl 0).1 (plain_bound (by decide) (a.mono enough))

end
end D0.Condensed.Exchange.Depth

/- Splice -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

def after (m : ℕ) (t : History) : History := fun i => t (m+i)
def splice {m : ℕ} (a : Wire.Window m) (s : History) : History :=
  fun i => if h : i < m then a ⟨i,h⟩ else s (i-m)

variable {m n : ℕ}

@[simp] theorem at_start (a : Wire.Window m) (s : History) :
    Wire.front m (splice a s) = a := by
  funext i
  simp [Wire.front,splice]

@[simp] theorem at_end (a : Wire.Window m) (s : History) :
    after m (splice a s) = s := by
  funext i
  simp [after,splice]

@[simp] theorem split_join (n : ℕ) (t : History) :
    splice (Wire.front n t) (after n t) = t := by
  funext i
  unfold splice
  split
  · rfl
  · rw [after,Nat.add_sub_of_le (by omega)]

theorem front_cont (m : ℕ) : Continuous (Wire.front m) :=
  continuous_pi fun _ => continuous_apply _

theorem after_cont (m : ℕ) : Continuous (after m) :=
  continuous_pi fun _ => continuous_apply _

theorem splice_cont (m : ℕ) :
    Continuous (fun p : Wire.Window m × History => splice p.1 p.2) := by
  refine continuous_pi fun i => ?_
  by_cases h : i < m
  · simp only [splice,dif_pos h]
    exact (continuous_apply _).comp continuous_fst
  · simp only [splice,dif_neg h]
    exact (continuous_apply (i-m)).comp continuous_snd

theorem prefix_dependency (f : History → Wire.Window m) (c : Continuous f) :
    ∃ n, ∀ s t, Wire.front n s = Wire.front n t → f s = f t := by
  obtain ⟨n,h⟩ := archive_stage (c.comp continuous_beta)
  refine ⟨n,fun s t e => ?_⟩
  let x : Triple := (⟨0,by decide⟩,s,allA)
  let y : Triple := (⟨0,by decide⟩,t,allA)
  have a : lower (loadPair x) n = lower (loadPair y) n := by
    rw [load_level,load_level]
    exact write_agree n rfl (fun i hi => congrFun e ⟨i,hi⟩) (fun _ _ => rfl)
  have eq := read_equal (h.mono (stage_strict.id_le _)) a
  simpa only [comp_apply,load_beta] using eq

end
end D0.Condensed.Exchange.Depth

/- Cylinders -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

noncomputable section

variable {m n : ℕ}

abbrev Cell (f : Wire.Window n → Wire.Window m) (v : Wire.Window m) :=
  {u : Wire.Window n // f u = v}

variable {f : Wire.Window n → Wire.Window m}

def indexCell (ontoF : Surjective f) (v : Wire.Window m) :
    Cell f v ≃ Fin (Fintype.card (Cell f v) - 1 + 1) := by
  have hit : Nonempty (Cell f v) := (ontoF v).elim fun x h => ⟨⟨x,h⟩⟩
  have h := Fintype.card_pos (α:=Cell f v)
  exact Fintype.equivFinOfCardEq (by omega)

def cylinder (ontoF : Surjective f) (v : Wire.Window m) (s : History) : History :=
  let y := pop (Fintype.card (Cell f v)-1) s
  splice ((indexCell ontoF v).symm y.1).val y.2

theorem cylinder_cont (a : Surjective f) (v : Wire.Window m) :
    Continuous (cylinder a v) := by
  let b := fun i => ((indexCell a v).symm i).val
  have e := continuous_pop (Fintype.card (Cell f v) - 1)
  exact (splice_cont n).comp (((continuous_of_discreteTopology (f:=b)).comp e.fst).prodMk e.snd)

theorem cylinder_value (a : Surjective f) (v : Wire.Window m) (s : History) :
    f (Wire.front n (cylinder a v s)) = v := by
  simp only [cylinder,at_start]
  exact ((indexCell a v).symm (pop (Fintype.card (Cell f v)-1) s).1).property

theorem cylinder_injective (a : Surjective f) (v : Wire.Window m) : Injective (cylinder a v) := by
  intro s t h
  let k := Fintype.card (Cell f v)-1
  have u := congrArg (Wire.front n) h
  have e := congrArg (after n) h
  simp only [cylinder,at_start,at_end] at u e
  have same := (indexCell a v).symm.injective (Subtype.ext u)
  have p : pop k s = pop k t := Prod.ext same e
  exact (seal_pop k s).symm.trans (by rw [p,seal_pop])

theorem cylinder_range (a : Surjective f) (s : History) :
    ∃ t, cylinder a (f (Wire.front n s)) t = s := by
  let v := f (Wire.front n s)
  let w : Cell f v := ⟨Wire.front n s,rfl⟩
  refine ⟨wrapBits _ (indexCell a v w) (after n s),?_⟩
  change cylinder a v _ = _
  simp only [cylinder,pop_seal,Equiv.symm_apply_apply,w,split_join]

def scatter (a : Surjective f) (s : History) :=
  cylinder a (Wire.front m s) (after m s)

theorem scatter_cont (a : Surjective f) : Continuous (scatter a) :=
  continuous_switch (Wire.front m) (fun v => cylinder a v ∘ after m)
    (front_cont m) (fun v => (cylinder_cont a v).comp (after_cont m))

theorem scatter_bij (a : Surjective f) : Bijective (scatter a) := by
  constructor
  · intro s t h
    have same := congrArg (f ∘ Wire.front n) h
    simp only [comp_apply,scatter,cylinder_value] at same
    rw [scatter,scatter,same] at h
    have e := cylinder_injective _ _ h
    exact (split_join m s).symm.trans (by rw [same,e,split_join])
  · intro s
    obtain ⟨t,e⟩ := cylinder_range a s
    exact ⟨splice (f (Wire.front n s)) t,by rw [scatter,at_start,at_end,e]⟩

/-- A continuous finite observation with every value realized can be
made the initial digits by a homeomorphism of the full bit stream. -/
theorem retile (g : History → Wire.Window m) (c : Continuous g) (a : Surjective g) :
    ∃ e : History ≃ₜ History, ∀ s, Wire.front m (e s) = g s := by
  obtain ⟨k,dep⟩ := prefix_dependency g c
  let table := fun u : Wire.Window k => g (splice u allA)
  have valT (s : History) : g s = table (Wire.front k s) :=
    dep _ _ (by rw [at_start])
  have fullT : Surjective table := by
    intro y
    obtain ⟨s,rfl⟩ := a y
    exact ⟨_,(valT s).symm⟩
  let d : History ≃ₜ History := Continuous.homeoOfEquivCompactToT2
    (f:=Equiv.ofBijective (scatter fullT) (scatter_bij fullT)) (scatter_cont fullT)
  refine ⟨d.symm,fun s => ?_⟩
  obtain ⟨t,rfl⟩ := d.surjective s
  rw [d.symm_apply_apply,valT]
  exact (cylinder_value _ _ _).symm
end

end
end D0.Condensed.Exchange.Depth

/- Chart -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

noncomputable section

abbrev Base (m : ℕ) := Sheet 0 × Wire.Window m
variable {m : ℕ}

def address (m : ℕ) (d : Triple) : Base m := (d.1,Wire.front m d.2.1)
def signalAt (b : Base m) (t : History) :=
  Wire.front m (tap (point (b.1,splice b.2 allA,t)))

theorem signal_cont (b : Base m) : Continuous (signalAt b) :=
  (front_cont _).comp (tap_continuous.comp (continuous_point.comp
    (continuous_const.prodMk (continuous_const.prodMk continuous_id))))

theorem signal_onto (b : Base m) : Surjective (signalAt b) := by
  intro v
  let x := loadPair (b.1,splice b.2 allA,splice v allA)
  refine ⟨Reversible.past x,?_⟩
  have hit := assemble x
  have a : mark x = b.1 := load_mark _
  have s : beta x = splice b.2 allA := load_beta _
  have t : tap x = splice v allA := load_tap _
  rw [a,s] at hit
  rw [signalAt,hit,t,at_start]

theorem level_prefix (z : Sheet 0) (s u t : History) (h : Agree m s u) :
    levels (z,s,t) m = levels (z,u,t) m := by
  induction m with
  | zero => rfl
  | succ n ih =>
    simp only [levels,h n (by omega),ih (fun i e => h _ (by omega))]

theorem signal_actual (m : ℕ) (d : Triple) :
    signalAt (address m d) d.2.2 = Wire.front m (tap (point d)) := by
  obtain ⟨z,s,t⟩ := d
  let e := splice (Wire.front m s) allA
  have a : Agree m e s := by
    intro i hi
    simp [e,splice,hi,Wire.front]
  have same : lower (point (z,e,t)) m = lower (point (z,s,t)) m := by
    rw [lower,lower,level_point,level_point,level_prefix z e s t a]
  exact Wire.front_eq (past_same same)

def tile (b : Base m) : History ≃ₜ History :=
  (retile _ (signal_cont b) (signal_onto b)).choose

def changePast (e : Base m → History ≃ₜ History) (d : Triple) : Triple :=
  (d.1,d.2.1,e (address m d) d.2.2)

theorem change_cont (e : Base m → History ≃ₜ History) : Continuous (changePast e) := by
  have a : Continuous (address m) := continuous_fst.prodMk ((front_cont _).comp continuous_snd.fst)
  have c := continuous_switch (address m) (fun b => fun d : Triple => e b d.2.2) a
    (fun b => (e b).continuous.comp continuous_snd.snd)
  exact continuous_fst.prodMk (continuous_snd.fst.prodMk c)

/-- Complete reversible coordinates with the exact first stream and
the *actual* second reading in the first m places. -/
def chart (m : ℕ) : X ≃ₜ Triple :=
  entire.symm.trans
    { toFun := changePast (m:=m) tile
      invFun := changePast (m:=m) (fun b => (tile b).symm)
      left_inv := by intro d; simp [changePast,address]
      right_inv := by intro d; simp [changePast,address]
      continuous_toFun := change_cont _
      continuous_invFun := change_cont _ }

theorem main_stream (m : ℕ) (x : X) : (chart m x).2.1 = beta x := by
  obtain ⟨d,rfl⟩ := point_surjective x
  change (entire.symm (point d)).2.1 = _
  rw [of_point,beta_point]

theorem old_stream (m : ℕ) (x : X) : Agree m (chart m x).2.2 (tap x) := by
  obtain ⟨d,rfl⟩ := point_surjective x
  change Agree m (changePast (m:=m) tile (entire.symm (point d))).2.2 _
  rw [of_point]
  have e := (retile _ (signal_cont (address m d)) (signal_onto _)).choose_spec d.2.2
  rw [signal_actual] at e
  exact fun i hi => congrFun e ⟨i,hi⟩

end

end
end D0.Condensed.Exchange.Depth

/- Reflection -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

noncomputable section

def reflect (d : Triple) : Triple := (d.1,d.2.2,d.2.1)
def slide (d : Triple) : Triple := (d.1,drop d.2.1,put (d.2.1 0) d.2.2)

def mirror : Triple ≃ₜ Triple :=
  { toFun := reflect
    invFun := reflect
    left_inv := fun _ => rfl
    right_inv := fun _ => rfl
    continuous_toFun := continuous_fst.prodMk (continuous_snd.snd.prodMk continuous_snd.fst)
    continuous_invFun := continuous_fst.prodMk (continuous_snd.snd.prodMk continuous_snd.fst) }

def rotate : Triple ≃ₜ Triple :=
  { toFun := slide
    invFun := reflect ∘ slide ∘ reflect
    left_inv := by intro d; simp [reflect,slide]
    right_inv := by intro d; simp [reflect,slide]
    continuous_toFun := continuous_fst.prodMk ((continuous_drop.comp continuous_snd.fst).prodMk
      (put_cont ((continuous_apply 0).comp continuous_snd.fst) continuous_snd.snd))
    continuous_invFun := continuous_fst.prodMk
      ((put_cont ((continuous_apply 0).comp continuous_snd.snd) continuous_snd.fst).prodMk
        (continuous_drop.comp continuous_snd.snd)) }

def lift (m : ℕ) (E : Triple ≃ₜ Triple) : X ≃ₜ X :=
  ((chart m).trans E).trans (chart m).symm

def ahead (m : ℕ) := lift m rotate
def flipSide (m : ℕ) := lift m mirror

theorem carried (m : ℕ) (E : Triple ≃ₜ Triple) (x : X) :
    chart m (lift m E x) = E (chart m x) := (chart m).apply_symm_apply _

theorem mirror_twice (m : ℕ) (x : X) : flipSide m (flipSide m x) = x := by
  apply (chart m).injective
  rw [flipSide,carried,carried]
  rfl

theorem reverse_word (m : ℕ) (x : X) :
    flipSide m (ahead m (flipSide m x)) = (ahead m).symm x := by
  apply (chart m).injective
  rw [flipSide,ahead,carried,carried,carried]
  exact ((chart m).apply_symm_apply (rotate.symm (chart m x))).symm

theorem exact_all (m : ℕ) : Law (ahead m) := by
  intro x
  rw [← main_stream m,← main_stream m x,ahead,carried]
  rfl

theorem old_step (m : ℕ) (x : X) :
    Agree m (tap (ahead m x)) (put (beta x 0) (tap x)) := by
  intro i hi
  rw [← old_stream m _ _ hi,ahead,carried]
  change put ((chart m x).2.1 0) (chart m x).2.2 i = _
  rw [main_stream]
  cases i with
  | zero => rfl
  | succ i => exact old_stream m x i (by omega)

theorem both_sides (m : ℕ) (x : X) :
    Agree m (beta (flipSide m x)) (tap x) ∧ Agree m (tap (flipSide m x)) (beta x) := by
  constructor
  · rw [← main_stream m,flipSide,carried]
    exact old_stream m x
  · intro i hi
    rw [← old_stream m _ _ hi,flipSide,carried]
    exact congrFun (main_stream m x) i

/-- There is even a common invariant lower field on both operations. -/
theorem same_mark (m : ℕ) (x : X) :
    mark (ahead m x) = mark x ∧ mark (flipSide m x) = mark x := by
  have q (y : X) : mark y = (chart m y).1 := by
    obtain ⟨d,rfl⟩ := point_surjective y
    change mark (point d) = (entire.symm (point d)).1
    rw [of_point,mark_point]
  rw [q,q x,q (flipSide m x),ahead,flipSide,carried,carried]
  exact ⟨rfl,rfl⟩

end

end
end D0.Condensed.Exchange.Depth

/- Camouflage -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m H price : ℕ}

noncomputable def twin (F S : X ≃ₜ X) (price : ℕ) : Rig where
  move c := if c then (F : Act) else (S : Act)
  pay := (model price).pay

theorem exact_trial (small : H ≤ m+price) :
    Suite (twin (ahead m) (flipSide m) price) price H := by
  have b : Bill (twin (ahead m) (flipSide m) price) price H :=
    by simp only [Bill,twin,implies_true]
  refine suffice b ?_
  intro c x
  have old := cut_of_agree m (old_step m x)
  have u := cut_of_agree m (both_sides m x).1
  have v := cut_of_agree m (both_sides m x).2
  cases c <;> simp only [twin,model,if_true,Bool.false_eq_true,if_false,store,Prod.mk.injEq,
    first_turn,second_turn,drive_first _,drive_second _,exact_all _ _]
  · exact ⟨trivial,coarsen (by omega) u,coarsen (by omega) v⟩
  · exact ⟨trivial,trivial,coarsen (by omega : H-refFee x-price ≤ m) old⟩

/-- One reversible pair for every price with a large enough switch fee.
No restriction on the length of programs or on the preparation. -/
theorem disguise (m : ℕ) :
    ∃ F S : X ≃ₜ X, Law F ∧
      (∀ x, mark (F x) = mark x ∧ mark (S x) = mark x) ∧
      (∀ x, S (S x) = x) ∧ (∀ x, S (F (S x)) = F.symm x) ∧
      (∀ price H, H ≤ m+price → Correct (twin F S price) price H) ∧
      (∀ price, ∃ H, ¬ Suite (twin F S price) price H) := by
  refine ⟨ahead m,flipSide m,exact_all m,same_mark m,mirror_twice m,reverse_word m,
    fun p _ small => suite_iff.mp (exact_trial small),?_⟩
  intro p
  by_contra! yes
  exact (irreversibility yes 0).2 (ahead m).surjective

/-- A fixed homeomorphism cannot do this for arbitrarily large
horizons. Its own reading radius supplies the stopping test. -/
theorem exposure (F S : X ≃ₜ X) :
    ∃ m, ∀ price, ¬Suite (twin F S price) price (2*m+3+price) := by
  obtain ⟨j,e⟩ := archive_stage ((archiveStageProj (inside 8)).continuous.comp F.continuous)
  refine ⟨j,fun p pass => ?_⟩
  have eq : (twin F S p).move true = F := by simp [twin]
  have e' : ReadsAt j (archiveStageProj (inside 8) ∘ (twin F S p).move true) := by rw [eq]; exact e
  exact finite_stop e' (stage_strict.id_le j) pass (eq.symm ▸ F.surjective)

theorem pair_cost {F : X ≃ₜ X} (p : Focus m F) :
    (∀ s, ¬Bounded F (stage m) (inside (8+s)) (limit s)) ∧
    (∀ s, ¬Bounded F.symm (stage m) (threshold (8+s)) (limit s)) :=
  ⟨forward_cost p F.surjective,reverse_cost p (V:=F.symm) F.left_inv⟩

theorem match_depth (m : ℕ) : Focus m (ahead (m+1)) := by
  intro x i hi
  have e := old_step (m+1) x (i+1) (by omega)
  rw [exact_all (m+1) x]
  exact ⟨rfl,e⟩

theorem radii (m : ℕ) :
    (∀ s, ¬Bounded (ahead (m+1)) (stage m) (inside (8+s)) (limit s)) ∧
    (∀ s, ¬Bounded (ahead (m+1)).symm (stage m) (threshold (8+s)) (limit s)) := pair_cost (F:=ahead (m+1)) (match_depth m)

end
end D0.Condensed.Exchange.Depth

/- LocalCost -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}


theorem lowest {j l : ℕ} (pos : 0 < n) (high : stage n ≤ l)
    (step : ∀ x, Agree n (beta (U x)) (drop (beta x)))
    (read : ReadsAt j (archiveStageProj l ∘ U)) : stage (n+1) ≤ j := by
  by_contra! early
  rw [stage_succ] at early
  obtain ⟨x,y,same,p,q⟩ := last_lift n
  have prev := same_prefix (proj_back (before_threshold n).le same)
  have eq : archiveStageProj l (U x) = archiveStageProj l (U y) :=
    read_equal (read.mono (Nat.le_of_lt_succ early)) same
  have next := same_prefix (proj_back high eq)
  have both : Agree (n+1) (beta x) (beta y) := by
    intro i hi
    cases i with
    | zero => exact prev 0 pos
    | succ i =>
      have a : i < n := by omega
      exact ((step x i a).symm.trans (next i a)).trans (step y i a)
  rw [source_play,cut_of_agree _ both,← source_play,q] at p
  exact Bool.false_ne_true (Option.some.inj p)

theorem before_tap (d : Triple) (n : ℕ) :
    (archiveStageProj (inside n) (loadPair d)).val = (writePair d n).val := by
  have h := load_level d (n+1)
  rw [writePair] at h
  have mid := (undo _ _ _ _ _ h).2.2
  rw [← archiveStageProj_compat]
  change (archiveStageProj (inside n+1) (loadPair d)).val % slots (inside n) = _
  rw [mid]
  have sm : (writePair d n).val < slots (inside n) :=
    lt_of_lt_of_le (show (writePair d n).val < slots (stage n) from (writePair d n).isLt)
      (more_slots.monotone (space n).1)
  cases b : d.2.2 n <;> simp [middle,Nat.mod_eq_of_lt sm]

theorem direct (n : ℕ) : ReadsAt (stage (n+1)) (archiveStageProj (inside n) ∘ drive) := by
  obtain ⟨g,e,_⟩ := two_verifier_equalizer_descent (archiveStageProj (stage (n+1)))
    (archive_coordinate_surjective _) (archiveStageProj (inside n) ∘ drive) (by
      intro x y same
      have a := same_prefix same
      have b := past_same same
      have z : mark x = mark y := proj_back (stage_strict.monotone (Nat.zero_le _)) same
      apply Fin.ext
      simp only [comp_apply,drive,before_tap]
      apply congrArg Fin.val
      refine write_agree n z (fun i h => a (i+1) (by omega)) ?_
      intro i hi
      cases i with
      | zero => exact a _ (by omega)
      | succ i => exact b i (by omega))
  exact ⟨g,e⟩

theorem least_access (pos : 0 < n) (j : ℕ) :
    ReadsAt j (archiveStageProj (inside n) ∘ drive) ↔ stage (n+1) ≤ j :=
  ⟨lowest pos (space n).1 (fun x _ _ => congrFun (drive_first x) _),(direct n).mono⟩

theorem tested_access {R : Rig} {price : ℕ} {j : ℕ} (s : ℕ)
    (test : Suite R price (2*(8+s+1)+3+price))
    (read : ReadsAt j (archiveStageProj (inside (8+s)) ∘ R.move true))
    (near : j ≤ stage (8+s+1)) :
    j = stage (8+s+1) ∧ ¬Surjective (R.move true) := by
  have t := measured test le_rfl
  exact ⟨le_antisymm near (lowest (by omega) (space (8+s)).1
    (fun x i h => (t x i (by omega)).1) read),
    (finite_barrier test le_rfl s).1 (plain_bound (by unfold limit; positivity) (read.mono near))⟩

end
end D0.Condensed.Exchange.Depth

/- Deficit -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}

variable {s K : ℕ}

abbrev Field (s : ℕ) := ArchivePoints (inside (8+s))
abbrev OldKeys (s : ℕ) := Keys 6 (2*(6+s))
def width (s : ℕ) := radix (site 6) * (site (2*(6+s)+2)+1)

theorem size_keys (s : ℕ) : Fintype.card (OldKeys s) = width s := by
  simp [OldKeys,Keys,width]

/-- Only finitely many bits are fixed. The next press and all later
digits are completely unrestricted in this counting argument. -/
def Pattern (m s : ℕ) (y : X) :=
  Agree m (beta y) allB ∧ Agree (m+1) (tap y) (spike (8+s))

def Shows (m s : ℕ) (U : Act) (v : Field s) :=
  ∃ x, Pattern m s (U x) ∧ archiveStageProj (inside (8+s)) (U x) = v

def Offered (s : ℕ) (v : Field s) :=
  ∃ y, beta y = allB ∧ tap y = spike (8+s) ∧ archiveStageProj (inside (8+s)) y = v

abbrev Supply (s : ℕ) := {v : Field s // Offered s v}

abbrev Display (m s : ℕ) (U : Act) := {v : Field s // Shows m s U v}

theorem narrow_input (a : Focus m U) (b : Pattern m s (U x)) :
    Thin 6 (closeB m x) (2*(6+s)+1) := by
  intro p low ne
  obtain ⟨j,rfl|rfl⟩ := parity p
  · rw [Layers.future]
    rcases lt_or_ge j m with e|e
    · rw [same_prefix (kept_level _ _) _ e]
      cases j with
      | zero => omega
      | succ j =>
        rw [← (a x j (by omega)).1,b.1 j (by omega)]
        rfl
    · exact (forced _ e).1
  · rw [older]
    rcases lt_or_ge (j+1) m with e|e
    · rw [past_same (kept_level _ _) _ e,← (a x _ e).2,b.2 _ (by omega)]
      simp [spike,show j+1+1 ≠ 8+s by omega]
    · exact (forced _ e).2

/-- Minimum size of the control set with that pattern. -/
theorem available (s : ℕ) [Fintype (Supply s)] :
    (limit s+1) * width s ≤ Fintype.card (Supply s) := by
  obtain ⟨u,r,h⟩ := large_class (by omega) (two_ratios s).2
  have good (i) : beta (u i) = allB ∧ tap (u i) = spike (8+s) := by
    have k := (h i).1
    rw [show 2*(6+s)+3=2*(7+s)+1 by omega] at k
    have t := single_old k.1 k.2
    rw [show 7+s+1=8+s by omega] at t
    exact t
  let see := fun i => (⟨archiveStageProj (inside (8+s)) (u i),u i,(good i).1,(good i).2,rfl⟩ : Supply s)
  have distinct : Injective see := by
    intro i j e
    apply r
    apply finite_witness (h i).2 (h j).2
    rw [show 2*(6+s)+2+1 = 2*(7+s)+1 by omega,odd,show 7+s+1=8+s by omega]
    exact congrArg Subtype.val e
  have t := Fintype.card_le_of_injective _ distinct
  rw [Fintype.card_prod,Fintype.card_fin] at t
  rw [← size_keys]
  exact t

theorem accessible (a : Focus m U) (b : Bounded U (stage m) (inside (8+s)) K)
    [Fintype (Display m s U)] : Fintype.card (Display m s U) ≤ K * width s := by
  obtain ⟨tag,read,ok⟩ := b
  choose v pat shown using fun i : Display m s U => i.property
  let f := fun i => (tag (v i),key 6 (2*(6+s)) (closeB m (v i)))
  have inj : Injective f := by
    intro i j e
    have t : tag (v i) = tag (v j) := congrArg Prod.fst e
    have keyeq := congrArg Prod.snd e
    have eq := determined le_rfl (by omega : 6 ≤ 2*(6+s))
      (narrow_input a (pat i)) (narrow_input a (pat j)) keyeq
    have levels : archiveStageProj (stage m) (v i) = archiveStageProj (stage m) (v j) :=
      (kept_level m (v i)).symm.trans
        ((congrArg (fun u => lower u m) eq).trans (kept_level m (v j)))
    apply Subtype.ext
    rw [← shown i,← shown j,← ok,← ok,t,levels]
  have bound := Fintype.card_le_of_injective _ inj
  rw [Fintype.card_prod,Fintype.card_fin] at bound
  rw [← size_keys]
  exact bound

end
end D0.Condensed.Exchange.Depth

/- FiniteAbsence -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {m n : ℕ} {U : Act} {x : X}

variable {s K : ℕ}

/-- A lower bound for the number of missing *finite answers*. -/
theorem deficit (a : Focus m U) (b : Bounded U (stage m) (inside (8+s)) K) :
    ∃ f : Fin ((limit s+1-K)*width s) → Field s, Injective f ∧
      ∀ i, Offered s (f i) ∧ ¬Shows m s U (f i) := by
  classical
  let incl := fun i : Supply s => Shows m s U i.val
  let g := fun i : {i // incl i} => (⟨i.val.val,i.property⟩ : Display m s U)
  have inj : Injective g :=
    fun _ _ h => Subtype.ext (Subtype.ext (congrArg (fun t : Display m s U => t.val) h))
  have count := (Fintype.card_le_of_injective _ inj).trans (accessible a b)
  have enough : Fintype.card (Fin ((limit s+1-K)*width s)) ≤
      Fintype.card {i // ¬incl i} := by
    rw [Fintype.card_fin,Fintype.card_subtype_compl,Nat.sub_mul]
    have := available s
    omega
  obtain ⟨v⟩ := Embedding.nonempty_of_card_le enough
  refine ⟨fun i => (v i).val.val,?_,fun i => ⟨(v i).val.property,(v i).property⟩⟩
  exact fun i j e => v.injective (Subtype.ext (Subtype.ext e))

def depth (m s : ℕ) := max (inside (8+s)) (inside m+1)

theorem window_depth (i : ℕ) (h : i ≤ m) : inside i+1 ≤ depth m s := by
  rcases h.eq_or_lt with eq|lt
  · rw [eq]
    exact le_max_right _ _
  · have j : inside i+1 ≤ stage (i+1) := by
      rw [stage_succ]
      exact (space _).2.1.trans (Nat.le_succ _)
    exact j.trans ((stage_strict.monotone lt).trans
      ((space m).1.trans ((Nat.le_succ _).trans (le_max_right _ _))))

theorem finite_pattern {y : X} (e : archiveStageProj (depth m s) x = archiveStageProj (depth m s) y)
    (a : Pattern m s y) : Pattern m s x := by
  have l : stage m ≤ depth m s :=
    (space m).1.trans ((Nat.le_succ _).trans (le_max_right _ _))
  exact ⟨fun i h => (same_prefix (proj_back l e) _ h).trans (a.1 i h),
    fun i h => by rw [tap,proj_back (window_depth i (by omega)) e]; exact a.2 i h⟩

theorem missing_numbers (a : Focus m U) (b : Bounded U (stage m) (inside (8+s)) K) :
    ∃ f : Fin ((limit s+1-K)*width s) → X,
      Injective (fun i => archiveStageProj (inside (8+s)) (f i)) ∧
      ∀ i, beta (f i) = allB ∧ tap (f i) = spike (8+s) ∧
        ∀ x, archiveStageProj (depth m s) (U x) ≠ archiveStageProj (depth m s) (f i) := by
  obtain ⟨v,r,p⟩ := deficit a b
  choose f z t e using fun i => (p i).1
  refine ⟨f,fun i j h => r ((e i).symm.trans (h.trans (e j))),fun i => ⟨z i,t i,?_⟩⟩
  intro x h
  have q : Pattern m s (f i) := ⟨fun j _ => congrFun (z i) j,fun j _ => congrFun (t i) j⟩
  exact (p i).2 ⟨x,finite_pattern h q,(proj_back (le_max_left _ _) h).trans (e i)⟩

end
end D0.Condensed.Exchange.Depth

/- AbsentAnswers -/
namespace D0.Condensed.Exchange.Depth
open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Function Reversible TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Paid Layers
open D0.Foundation.EmpiricalTheoryFactorization D0.Foundation.VerifiabilityNecessity
open D0.Foundation.VerificationCore D0.Foundation.TheoryTransfer
open scoped goldenRatio

section

variable {R : Rig} {s price H K m : ℕ}

noncomputable def seed (s : ℕ) : X :=
  loadPair (⟨0,by decide⟩, allB, spike (7+s))

theorem predicted (s : ℕ) :
    beta (drive (seed s)) = allB ∧ tap (drive (seed s)) = spike (8+s) := by
  rw [drive_first _,drive_second _,seed,load_beta,load_tap]
  refine ⟨rfl,?_⟩
  funext i
  cases i with
  | zero => simp [spike,allB]; omega
  | succ n =>
    change spike (7+s) n = spike (8+s) (n+1)
    simp [spike,show 8+s=7+s+1 by omega]

theorem present_answer (pass : Suite R price H) (s : ℕ) {y : X}
    (z : beta y = allB) (t : tap y = spike (8+s)) (w : Program) :
    live R H (seed s) (true::w) = live R (H-2) y w := by
  rw [suite_iff.mp pass H le_rfl,suite_iff.mp pass (H-2) (Nat.sub_le _ _),Paid.cons]
  have fee : (model price).pay true (seed s) = 2 := by
    simp only [model,if_true,refFee,seed,load_beta]; rfl
  rw [fee,model_eq,model_eq]
  apply congrFun
  apply (exact_pair drive_first drive_second _ _ _ _).mpr
  simp only [model,if_true]
  rw [(predicted s).1,(predicted s).2,z,t]
  exact ⟨rfl,rfl⟩

/-- The very same observable answer profile occurs after one real
press. Nevertheless, many finite coordinate values cannot occur. -/
def Gap (R : Rig) (H m s d : ℕ) :=
  ∃ f : Fin d → X,
    Injective (fun i => archiveStageProj (inside (8+s)) (f i)) ∧
    ∀ i, beta (f i) = allB ∧ tap (f i) = spike (8+s) ∧
      (∀ w, live R H (seed s) (true::w) = live R (H-2) (f i) w) ∧
      ∀ x, archiveStageProj (depth m s) (R.move true x) ≠ archiveStageProj (depth m s) (f i)

theorem restrict_witness {A B : Type*} {l d : ℕ} {v : A → B} {P Q : A → Prop}
    (le : d ≤ l) (imp : ∀ x, P x → Q x)
    (ex : ∃ f : Fin l → A, Injective (fun i => v (f i)) ∧ ∀ i, P (f i)) :
    ∃ f : Fin d → A, Injective (fun i => v (f i)) ∧ ∀ i, Q (f i) := by
  obtain ⟨f,r,h⟩ := ex
  have inj : Injective (Fin.castLE le) :=
    fun _ _ e => Fin.ext (congrArg (fun i : Fin l => i.val) e)
  exact ⟨fun i => f (Fin.castLE le i),r.comp inj,fun i => imp _ (h _)⟩

theorem witnessed (pass : Suite R price H) (long : 2*m+3+price ≤ H)
    (b : Bounded (R.move true) (stage m) (inside (8+s)) K)
    {d : ℕ} (small : d ≤ (limit s+1-K)*width s) :
    Gap R H m s d := by
  unfold Gap
  refine restrict_witness (A:=X) (B:=Field s) (v:=archiveStageProj (inside (8+s)))
    (P:=fun y => beta y = allB ∧ tap y = spike (8+s) ∧
      ∀ x, archiveStageProj (depth m s) (R.move true x) ≠ archiveStageProj (depth m s) y)
    (Q:=fun y => beta y = allB ∧ tap y = spike (8+s) ∧
      (∀ w, live R H (seed s) (true::w) = live R (H-2) y w) ∧
      ∀ x, archiveStageProj (depth m s) (R.move true x) ≠ archiveStageProj (depth m s) y)
    small ?_ (missing_numbers (measured pass long) b)
  rintro y ⟨z,t,u⟩
  exact ⟨z,t,present_answer pass s z t,u⟩

theorem min_width : 2^692 ≤ width 0 := by
  rw [show 692=173*4 by rfl,pow_mul]
  decide

theorem at_22 (pass : Suite R 1 22) :
    ((∃ (tag : X → Fin K) (read : Fin K → Program → Answer),
        ∀ x, read (tag x) = live R 22 x) ↔ 1328767776 ≤ K) ∧
    (Bounded (R.move true) (stage 9) (inside 8) (2^136) → Gap R 22 9 0 (2^692)) ∧
    (ReadsAt (stage 9) (archiveStageProj (inside 8) ∘ R.move true) → Gap R 22 9 0 (2^828)) := by
  constructor
  · rw [certified_size pass le_rfl]
    have v : Nat.fib (22+2) * Nat.fib (22-1+2) = 1328767776 := by decide
    rw [v]
  constructor
  · intro b
    apply witnessed pass (m:=9) (s:=0) (by decide) b
    rw [show limit 0+1-2^136=1 by decide,one_mul]
    exact min_width
  · intro t
    apply witnessed pass (m:=9) (s:=0) (by decide) (plain_bound (show 0 < 1 by decide) t)
    rw [show 828=136+692 by rfl,pow_add, Nat.add_sub_cancel]
    exact Nat.mul_le_mul_left _ min_width

theorem actual_application :
    ReadsAt (stage 9) (archiveStageProj (inside 8) ∘ drive) ∧
    (∀ j, ReadsAt j (archiveStageProj (inside 8) ∘ drive) → stage 9 ≤ j) ∧
    Gap (model 1) 22 9 0 (2^828) := by
  have test : Suite (model 1) 1 22 := suite_iff.mpr (fun _ _ _ => rfl)
  have same : (model 1).move true = drive := by simp [model]
  exact ⟨direct 8,fun j => (least_access (n:=8) (by decide) j).mp,
    (at_22 (K:=1) test).2.2 (by rw [same]; exact direct _)⟩

end
end D0.Condensed.Exchange.Depth
