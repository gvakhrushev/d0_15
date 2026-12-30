import Overlap
import D0.Foundation.VerifiabilityNecessity

/-! Transfer one actual comparison from the D0 verification contract.
For each call the comparator receives two independently generated
labels, one per input, with a single public interpretation table.
It may not average additional repetitions before answering. -/
set_option autoImplicit false
noncomputable section
open D0.Foundation.VerifiabilityNecessity Finset MeasureTheory Filter Topology
namespace D0Audit.Splitter.Board
variable {H Ω : Type} {D : Device Addr H} {t p : ℝ}
    {P : VerificationProtocol} {code : Bool → P.State} {ε : ℝ}

/-- One comparison of a selected binary distinction on all verification
lines and catalogues. The writer and reader can depend on the tolerance,
but neither the table nor the comparator sees which preparations were made. -/
def Carries (D : Device Addr H) (P : VerificationProtocol) (code : Bool → P.State) (ε : ℝ) :=
  ∃ write : Bool → H, ∃ read : Addr → P.Record,
    ∀ l c (a b : Bool),
      error D (fun i j => P.compare l c (read i) (read j)) (write a) (write b)
        (P.compare l c (P.record (code a)) (P.record (code b))) ≤ ε

def CanKeep (D : Device Addr H) (P : VerificationProtocol) (code : Bool → P.State) :=
  ∀ ε : ℝ, 0 < ε → Carries D P code ε

theorem two_cases (V : VerificationContract P) (diff : code false ≠ code true)
    (pass : Carries D P code ε) :
    ∃ f h g, error D f h h false ≤ ε ∧ error D f h g true ≤ ε := by
  obtain ⟨line,_,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  obtain ⟨write,read,good⟩ := pass
  refine ⟨fun i j => P.compare line cat (read i) (read j), write false,write true, ?_,?_⟩
  · have same := good line cat false false
    rw [V.correct] at same
    simpa using same
  have other := good line cat false true
  rw [V.correct] at other
  simpa [diff] using other

theorem Carries.arbitrary_precision (pass : Carries D P code 0) : CanKeep D P code := by
  obtain ⟨w,r,good⟩ := pass
  exact fun _ pos => ⟨w,r,fun l c a b => (good l c a b).trans pos.le⟩

def miss (D : Device Addr H) (read : Addr → Bool) (h : H) (b : Bool) :=
  ∑ j, if read j = b then 0 else D.out h j

theorem union_bound {read : Addr → Bool} {a b answer : Bool} {f : Test}
    (sound : ∀ i j, read i = a → read j = b → f i j = answer) (D : Device Addr H)
    (h g : H) :
    error D f h g answer ≤ miss D read h a + miss D read g b := by
  have upper (i : Addr) : (∑ j, if f i j = answer then 0 else D.out g j) ≤ 1 := by
    rw [← D.one g]
    refine sum_le_sum fun j _ => ?_
    split
    · exact (D.prob _ _).1
    exact le_rfl
  have all : 0 ≤ miss D read g b := by
    refine sum_nonneg fun j _ => ?_
    split
    · exact le_rfl
    exact (D.prob _ _).1
  have aux : miss D read g b = ∑ i, D.out h i * miss D read g b := by
    rw [← sum_mul,D.one,one_mul]
  change _ ≤ (∑ i, if read i = a then 0 else D.out h i) + miss D read g b
  rw [aux,← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  by_cases ok : read i = a
  · rw [if_pos ok,zero_add]
    apply mul_le_mul_of_nonneg_left _ (D.prob h i).1
    refine sum_le_sum fun j _ => ?_
    by_cases good : read j = b
    · rw [if_pos (sound i j ok good),if_pos good]
    rw [if_neg good]
    split
    · exact (D.prob _ _).1
    exact le_rfl
  rw [if_neg ok]
  exact (mul_le_of_le_one_right (D.prob _ _).1 (upper i)).trans
    (le_add_of_nonneg_right (mul_nonneg (D.prob _ _).1 all))

theorem implement {write : Bool → H} {read : Addr → Bool}
    (ok : ∀ a, miss D read (write a) a ≤ ε/2) (P : VerificationProtocol)
    (code : Bool → P.State) : Carries D P code ε := by
  refine ⟨write,fun i => P.record (code (read i)),fun l c a b => ?_⟩
  refine le_trans (union_bound (read := read) (a := a) (b := b) ?_ D (write a) (write b)) ?_
  · intro i j hi hj
    simp only [hi,hj]
  linarith [ok a, ok b]

theorem exact_iff_disjoint (V : VerificationContract P) (diff : code false ≠ code true) :
    Carries D P code 0 ↔ ∃ h g, ∀ i, D.out h i = 0 ∨ D.out g i = 0 := by
  constructor
  · intro pass
    obtain ⟨f,h,g,first,second⟩ := two_cases V diff pass
    refine ⟨h,g,fun i => ?_⟩
    by_contra! both
    have a := lt_of_le_of_ne (D.prob h i).1 (Ne.symm both.1)
    have b := lt_of_le_of_ne (D.prob g i).1 (Ne.symm both.2)
    linarith [exact_collision D f h h g a b]
  rintro ⟨h,g,disjoint⟩
  classical
  let read := fun i => decide (D.out h i = 0)
  apply implement (write := fun b => if b then g else h) (read := read) _ P code
  intro a
  rw [zero_div]
  apply le_of_eq
  refine sum_eq_zero fun i _ => ?_
  cases a
  · by_cases hi : D.out h i = 0 <;> simp [read,hi]
  by_cases hi : D.out h i = 0
  · simp [read,hi]
  simp [read,hi,(disjoint i).resolve_left hi]

namespace Bench
variable (A : Bench D t p) {s : H}

include A in
theorem square_allows_check (initial : D.amp s = start)
    (law : ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) (P : VerificationProtocol)
    (code : Bool → P.State) : CanKeep D P code := by
  let B : BoardControl D t p := ⟨A,A.square_quiet law⟩
  let v : Vector := ![0,0,1,0]
  have mass : energy univ v = 1 := by simp [energy,v,Fin.sum_univ_four]
  obtain ⟨q,f,_⟩ := B.hold (D.actual s) 1 v (by rw [initial]; rfl) mass
  obtain ⟨seq,hz,_⟩ := f
  have lim : Tendsto (fun n => D.out (seq n) 0) atTop (𝓝 0) := by
    simp_rw [law]
    simpa [v] using (hz 0).norm.pow 2
  intro ε pos
  obtain ⟨n,hn⟩ := (lim.eventually (gt_mem_nhds (half_pos pos))).exists
  let read := fun i : Addr => decide (i ≠ 0)
  apply implement (write := fun b => if b then seq n else s) (read := read) _ P code
  intro a
  cases a
  · have zero : miss D read s false = 0 := by
      simp +decide [miss,read,Fin.sum_univ_four,law,initial,start]
    exact zero.le.trans (half_pos pos).le
  simpa +decide [miss,read,Fin.sum_univ_four] using hn.le

variable [MeasurableSpace Ω] {μ : Measure Ω} [IsProbabilityMeasure μ]

/-- A necessary and sufficient operational condition. No named probability,
ordering between labels or additional law for the raw response appears. -/
theorem square_iff_check (V : VerificationContract P) (diff : code false ≠ code true)
    (R : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : R.Finishes s) (secondRead : R.Finishes (A.mixed s)) :
    (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) ↔ ¬ A.Channel ∧ CanKeep D P code := by
  constructor
  · exact fun law => ⟨fun leak => A.channel_iff.mp leak (A.square_quiet law),
      A.square_allows_check initial law P code⟩
  rintro ⟨silent,bit⟩
  have quiet : A.Quiet := by by_contra bad; exact silent (A.channel_iff.mpr bad)
  let B : BoardControl D t p := ⟨A,quiet⟩
  have u := R.reads firstRead (B.regular initial).1
  have v := R.reads secondRead (B.regular initial).2
  apply B.by_comparison initial u v
  intro ε pos
  obtain ⟨f,h,g,first,second⟩ := two_cases V diff (bit _ (half_pos pos))
  exact ⟨f,h,h,g,by linarith⟩

/-- Exact verification requires disjoint signal supports somewhere in
the admitted preparations. There is no need to choose the decoder in advance. -/
theorem exact_boundary (V : VerificationContract P) (diff : code false ≠ code true)
    (R : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : R.Finishes s) (secondRead : R.Finishes (A.mixed s))
    (silent : ¬ A.Channel) :
    Carries D P code 0 ↔ (∀ h i, D.out h i = ‖D.amp h i‖ ^ 2) ∧
      (∃ h g, ∀ i, D.amp h i = 0 ∨ D.amp g i = 0) := by
  constructor
  · intro pass
    have law := (A.square_iff_check V diff R initial firstRead secondRead).mpr
      ⟨silent,pass.arbitrary_precision⟩
    obtain ⟨h,g,sep⟩ := (exact_iff_disjoint V diff).mp pass
    exact ⟨law,h,g,fun i => by simpa [law] using sep i⟩
  rintro ⟨law,h,g,sep⟩
  exact (exact_iff_disjoint V diff).mpr ⟨h,g,fun i => by simpa [law] using sep i⟩

/-- A second value of the internal bit can serve, provided it really
can be delivered to the preparation rather than merely named in a description. -/
theorem second_input (V : VerificationContract P) (diff : code false ≠ code true)
    (R : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : R.Finishes s) (secondRead : R.Finishes (A.mixed s))
    (silent : ¬ A.Channel) {g : H} (bit : D.amp g 0 = 0) :
    Carries D P code 0 ↔ ∀ h i, D.out h i = ‖D.amp h i‖ ^ 2 := by
  rw [A.exact_boundary V diff R initial firstRead secondRead silent]
  refine and_iff_left ?_
  refine ⟨s,g,fun i => ?_⟩
  by_cases eq : i = 0
  · exact Or.inr (eq ▸ bit)
  rw [BoardControl.basis initial,if_neg eq]
  exact Or.inl rfl

/-- On the unaugmented carrier the infimum zero is not attained.
Using a history register or a second initial record changes the task. -/
theorem no_exact_check (V : VerificationContract P) (diff : code false ≠ code true)
    (R : D.Protocol μ) (initial : D.amp s = start)
    (firstRead : R.Finishes s) (secondRead : R.Finishes (A.mixed s))
    (silent : ¬ A.Channel) (only : FromBlank D t p) : ¬ Carries D P code 0 := by
  intro exactOne
  have law := (A.square_iff_check V diff R initial firstRead secondRead).mpr
    ⟨silent,exactOne.arbitrary_precision⟩
  have pos (w : H) : 0 < D.out w 0 := by
    obtain ⟨l,proof⟩ := only w
    rw [law]
    exact Parity.never_dark A.root A.square proof
  obtain ⟨h,g,separate⟩ := (exact_iff_disjoint V diff).mp exactOne
  exact (separate 0).elim (pos h).ne' (pos g).ne'

end Bench
end D0Audit.Splitter.Board
