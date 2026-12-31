import Admitted

/-!
Extract both domains from the original history book. Full equality
with an ordinary independent right input suffices. The ability to
preprocess that input is a prediction, not a premise in this file.
-/
noncomputable section
namespace D0.Origin.SameRun
open D0.ScenePrice D0.ScenePrice.Zone D0.Far D0.Bias D0.Stationary D0.Bias.EdgeBill
open D0.Foundation.EndogenousActionQuantum D0.Foundation.VerifiabilityNecessity
open MeasureTheory Filter
open scoped Topology Classical

variable {m d K n : ℕ} {s : Zone} {p r k : ℝ}

/-- Strip the last edge of an arbitrary old order. -/
theorem detach (m : ℕ) (s : Zone) (v : Orders (m+1) s) :
    ∃ u : Orders m s, ∃ e, v = D0.Bias.attach m s u e := by
  induction m generalizing s with
  | zero => exact ⟨(),v,rfl⟩
  | succ m ih =>
    cases s <;> cases v with
    | inl i =>
      obtain ⟨u,e,eq⟩ := ih _ i.2
      exact ⟨.inl (i.1,u),e,by rw [D0.Bias.attach,← eq]⟩
    | inr i =>
      obtain ⟨u,e,eq⟩ := ih _ i.2
      exact ⟨.inr (i.1,u),e,by rw [D0.Bias.attach,← eq]⟩

def Consistent (s : Zone) (W : (j : ℕ) → Orders j s → Prop) :=
  ∀ j u e, W (j+1) (D0.Bias.attach j s u e) → W j u

theorem root (W : (j : ℕ) → Orders j s → Prop) (drop : Consistent s W)
    (m : ℕ) (v : Orders m s) (yes : W m v) : W 0 () := by
  induction m with
  | zero => exact yes
  | succ m ih =>
    obtain ⟨u,e,rfl⟩ := detach m s v
    exact ih _ (drop m u e yes)

/-- A suffix may be arbitrarily long. No relation between the two
records is added to the existing one-edge consistency condition. -/
theorem initial (W : (j : ℕ) → Orders j s → Prop) (drop : Consistent s W)
    (u : Orders d s) (t : Orders m (arriving d s u))
    (yes : W (m+d) (appendTail m d s u t)) : W d u := by
  induction d generalizing s with
  | zero => exact root W drop m t yes
  | succ d ih =>
    cases s <;> cases u with
    | inl i =>
      exact ih (fun j q => W (j+1) (.inl (i.1,q)))
        (fun j q e => drop (j+1) (.inl (i.1,q)) e) i.2 t yes
    | inr i =>
      exact ih (fun j q => W (j+1) (.inr (i.1,q)))
        (fun j q e => drop (j+1) (.inr (i.1,q)) e) i.2 t yes

variable {Ω : Type} [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]
  {H : HistoryBook μ s} {D E : ProspectiveDynamics} {x : Run D Ω} {y : Run E Ω}
  {Y Z : Ω → Ω} {P : VerificationProtocol}

omit [IsProbabilityMeasure μ] in
theorem inherited (H : HistoryBook μ s) (q : Parts m d s) :
    (H.frame (m+d)).named s (orderEquiv m d s q) ⊆ (H.frame d).named s q.1 := by
  intro a done
  apply initial (fun j v => a ∈ (H.frame j).named s v) _ q.1 q.2 done
  intro j v e atNext
  rw [H.extend]
  exact Set.mem_iUnion.mpr ⟨e,atNext⟩


/-- The item actually read from the initial state and action list. -/
def read (I : Instrument x H Y) (j : ℕ) (u : Orders j s) : Set Ω :=
  {a | I.identify j (x.here 0 a) (x.prefixAt 0 j a) = ⟨s,u⟩}

omit [IsProbabilityMeasure μ] in
theorem actual (I : Instrument x H Y) (j : ℕ) (u : Orders j s) :
    read I j u = (H.frame j).named s u := by
  ext a
  simp only [read,Stream.named,Set.mem_setOf_eq,I.issued]

def prior (I : Instrument x H Y) (q : Whole d s K n) : Set Ω :=
  read I (3*n+K+d) (orderEquiv (3*n+K) d s q)

def together (I : Instrument x H Y) (B : Instrument y H Z)
    (u : Orders d s) (q : Whole d s K n) := prior I q ∩ read B d u

omit [IsProbabilityMeasure μ] in
/-- No access to a separately installed prefix key. The two reports
are at different depths of the same execution. -/
theorem same (I : Instrument x H Y) (B : Instrument y H Z)
    (u : Orders d s) (q : Whole d s K n) (a : Ω) :
    a ∈ together I B u q ↔ a ∈ prior I q ∧ q.1 = u := by
  rw [together,prior,actual,actual,Set.mem_inter_iff]
  have ht := @inherited (3*n+K) d s Ω _ μ H q
  constructor
  · rintro ⟨e,f⟩
    have both : (⟨s,q.1⟩ : Item d) = ⟨s,u⟩ := Eq.trans (Eq.symm (ht e)) f
    exact ⟨e,by simpa using both⟩
  · rintro ⟨e,rfl⟩
    exact ⟨e,ht e⟩

omit [IsProbabilityMeasure μ] in
/-- The *original* predicate at an actual leaf survives the test.
No recompilation of the reader and no new branch are required. -/
theorem unchanged (I : Instrument x H Y) (B : Instrument y H Z)
    (u : Orders d s) (q z : Whole d s K n) (hz : z.1 ≠ u)
    {a : Ω} (yes : a ∈ together I B u q)
    (f : Whole d s K n → Prop) (ok : ∀ r, f r ↔ q = r) (r : Whole d s K n) :
    f (mask u z r) ↔ f r := by
  have here := ((same I B u q a).mp yes).2
  rw [ok,ok]
  by_cases eq : r.1 = u
  · rw [mask,if_pos eq]
  · have no : q ≠ z := fun e => hz ((congrArg Sigma.fst e.symm).trans here)
    have ne : q ≠ r := fun e => eq ((congrArg Sigma.fst e.symm).trans here)
    rw [mask,if_neg eq]
    simp only [no,ne]

/-- Each execution may select its own old slot and leaf. The reader
sees only those paid inputs and the ordinary arbitrary late reference.
Almost sure service is enough even when no uniform encoder is supplied. -/
def Serves {Q : Type} (μ : Measure Ω) (events : Q → Set Ω) (U : Type) (w : ℕ) :=
  ∃ T : U → D0.JointTest.Ticket Q, (∀ j, (T j).work ≤ w) ∧
    ∀ᵐ a ∂μ, ∀ q, a ∈ events q →
      ∃ j, ∃ f ∈ (T j).outputs, ∀ r, f r ↔ q = r

omit [IsProbabilityMeasure μ] in
theorem serve_iff {Q : Type} (events : Q → Set Ω) (S : Finset Q)
    (pos : ∀ q ∈ S, μ (events q) ≠ 0)
    (only : ∀ a q, a ∈ events q → q ∈ S)
    (U : Type) (w : ℕ) :
    Serves μ events U w ↔ Addressable {q // q ∈ S} U w := by
  have yes : ∀ q : {a // a ∈ S}, Isolated id q.val := fun _ _ eq => eq
  have cor := reference_iff (name:=fun q : {a // a ∈ S} => q.val)
    Subtype.val_injective id U w
  rw [and_iff_right yes] at cor
  rw [← cor]
  constructor
  · rintro ⟨T,cap,ae⟩
    refine ⟨T,cap,?_⟩
    intro q
    obtain ⟨a,inEvent,ok⟩ := Measure.exists_mem_of_measure_ne_zero_of_ae
      (pos q.val q.property) (ae_restrict_of_ae ae)
    exact ok q.val inEvent
  · rintro ⟨T,cap,all⟩
    exact ⟨T,cap,ae_of_all μ fun a q occurs => all ⟨q,only a q occurs⟩⟩


variable (h : Scale p r k) (V : VerificationContract P)
    (first : Instrument x H Y) (tests : LocalMoves.Sparse x H P)
    (active : 0 < μ.real ((H.frame d).atZone s)) (second : Instrument y H Z)

include h V first tests active

theorem possible (q : Whole d s K n) : μ (prior first q) ≠ 0 := by
  have keep (j : ℕ) : (H.frame j).atZone s = (H.frame 0).atZone s := by
    induction j with
    | zero => rfl
    | succ j ih => exact (H.same j).trans ih
  have start : 0 < μ.real ((H.frame (3*n+K+d)).atZone s) := by
    rw [keep,← keep d]
    exact active
  have pos := (measured h start (LocalMoves.law h V first tests (3*n+K+d)
    (orderEquiv (3*n+K) d s q))).1
  rw [prior,actual]
  intro zero
  simp [Measure.real,zero] at pos

/-- Domain of the first experiment comes from the long action lists. -/
theorem before (K n : ℕ) (t : Zone) (w : ℕ) :
    Serves μ (prior first : Whole d s K n → Set Ω) (Orders n t × Orders n t) w ↔
      old s t (d+K) n ≤ w := by
  have card : (Finset.univ : Finset (Whole d s K n)).card = entries (3*n+(d+K)) s := by
    rw [Finset.card_univ,Fintype.card_congr (orderEquiv (3*n+K) d s),
      Fintype.card_congr (number _ _),Fintype.card_fin]
    congr 1
    omega
  rw [serve_iff _ Finset.univ (fun q _ => possible h V first tests active q)
    (fun _ _ _ => Finset.mem_univ _),frontier,card]
  rfl

include second

/-- Same event, as identified by the second instrument at the earlier cut.
Full support and the exclusion of every wrong prefix are both conclusions. -/
theorem overlap (u : Orders d s) (q : Whole d s K n) :
    μ (together first second u q) ≠ 0 ↔ q.1 = u := by
  by_cases eq : q.1 = u
  · have e : together first second u q = prior first q := by
      ext a
      rw [same,and_iff_left eq]
    rw [e]
    exact iff_of_true (possible h V first tests active q) eq
  · have e : together first second u q = ∅ := by
      ext a
      simp only [same,eq,and_false,Set.notMem_empty]
    simp [eq,e]

/-- No masked right input, hypothesis about a reported minimum, or
initial pool of prefixes occurs in this equivalence. -/
theorem after (K n : ℕ) (u : Orders d s) (t : Zone) (w : ℕ) :
    Serves μ (together first second u : Whole d s K n → Set Ω)
      (Orders n t × Orders n t) w ↔ old (arriving d s u) t K n ≤ w := by
  let f := fun v : Orders (3*n+K) (arriving d s u) => (⟨u,v⟩ : Whole d s K n)
  have inj : Function.Injective f := by
    intro a b eq
    exact eq_of_heq (Sigma.mk.inj eq).2
  let S := Finset.univ.image f
  have mem (q : Whole d s K n) : q ∈ S ↔ q.1 = u := by
    constructor
    · intro yes
      obtain ⟨a,_,rfl⟩ := Finset.mem_image.mp yes
      rfl
    · rcases q with ⟨a,b⟩
      intro eq
      change a = u at eq
      subst a
      exact Finset.mem_image.mpr ⟨b,Finset.mem_univ _,rfl⟩
  have count : S.card = entries (3*n+K) (arriving d s u) := by
    unfold S
    rw [Finset.card_image_of_injective _ inj, Finset.card_univ,
      Fintype.card_congr (number _ _),Fintype.card_fin]
  rw [serve_iff _ S (fun q yes => (overlap h V first tests active second u q).mpr
      ((mem q).mp yes))
    (fun a q yes => (mem q).mpr ((same first second u q a).mp yes).2),frontier,count]
  rfl


end D0.Origin.SameRun

#print axioms D0.Origin.SameRun.detach
#print axioms D0.Origin.SameRun.root
#print axioms D0.Origin.SameRun.initial
#print axioms D0.Origin.SameRun.inherited
#print axioms D0.Origin.SameRun.actual
#print axioms D0.Origin.SameRun.same
#print axioms D0.Origin.SameRun.unchanged
#print axioms D0.Origin.SameRun.serve_iff
#print axioms D0.Origin.SameRun.possible
#print axioms D0.Origin.SameRun.before
#print axioms D0.Origin.SameRun.overlap
#print axioms D0.Origin.SameRun.after
