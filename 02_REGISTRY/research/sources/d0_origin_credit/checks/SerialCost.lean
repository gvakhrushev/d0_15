import SerialTape

/-!
No minimum is required from either source. We construct a possible old
input by spelling the issued answers with shortest ordinary spellings.
The length is computed by parsing, including the intervening marks.
-/
noncomputable section
namespace D0.Origin.Serial
open D0.ScenePrice D0.Bias D0.Stationary D0.Far D0.JointTest D0.Origin.Competition
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter
open scoped Classical

variable {Ω : Type} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ} {N w d j : ℕ} {C : ℕ → Prop} {W F : ℕ → ℕ} {P : VerificationProtocol}
  {z : Zone} {a : Shipping d d Ω} {t u : Dictionary d d}
variable {work : Expenses Ω}


def notice (a : Shipping d d Ω) (t : Dictionary d d) (v : Ω) (i : ℕ) :=
  Blind.amount (t (a.loc (a.turn v i))) (fun b => a.issue (a.turn v i)=b)

def sumAt (a : Shipping d d Ω) (t u : Dictionary d d) (v : Ω) (m : ℕ) :=
  ∑ i ∈ Finset.range m, (notice a t v i + notice a u v i)

def available (work : Expenses Ω) (x : Run D Ω) (N w d : ℕ) (v : Ω) (i : ℕ) :=
  free x N w v (Calendar.frame N (Calendar.width d) i) +
    (Batch.saved (Calendar.keep N (Calendar.width d)) (i+1):ℝ) - (work.total N d v (i+1):ℝ)

def missed (work : Expenses Ω) (a : Shipping d d Ω) (x : Run D Ω) (N w : ℕ)
    (t u : Dictionary d d) (v : Ω) :=
  ∃ i, available work x N w d v i < sumAt a t u v (i+1)

theorem spelling {A : Type} {l r : Ticket A} (first : Knows l) (second : Knows r)
    (b : Bool) (g h : A) :
    ∃ bits, Blind.Written bits ∧
      bits.length + Batch.missing b + 2 =
        Blind.amount l (fun f => g=f) + Blind.amount r (fun f => h=f) ∧
      ∀ rest, parsePair b l r (bits ++ rest) = some ((fun f => g=f),(fun f => h=f),rest) := by
  obtain ⟨v,p,left⟩ := least_word first g
  obtain ⟨w,q,right⟩ := least_word second h
  obtain ⟨ok,le,read⟩ := Batch.short left b
  obtain ⟨yes,ri,more⟩ := Batch.short right false
  refine ⟨_,Blind.join ok yes,?_,?_⟩
  · rw [List.length_append,Blind.actual first g,Blind.actual second h]
    change (Batch.trim false w).length + 2 = w.length at ri
    omega
  · intro tail
    rw [List.append_assoc]
    simp [parsePair,read,more]

theorem universal_copy (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (v : Ω) (n : ℕ)
    (onTime : ∀ i < n, (sumAt a t u v (i+1):ℝ) ≤ available work x N w d v i) :
    ∃ h, Blind.Written h ∧ ∀ (q : Observer a) rest,
      run work q x N w t u v (h ++ rest) n = some (fresh q v n,rest) := by
  let f := Calendar.keep N (Calendar.width d)
  choose b good len parse using fun i => spelling (left _) (right _) (f i)
    (a.issue (a.turn v i)) (a.issue (a.turn v i))
  refine ⟨_,Blind.list b n (fun i _ => good i),fun q => feeds q v b n ?_ (fun i _ => parse i)⟩
  intro i before
  have count : (tape b (i+1)).length + Batch.saved f (i+1) + 2*(i+1) =
      sumAt a t u v (i+1) := by
    unfold sumAt notice Batch.saved
    rw [tape_length]
    have eq := Finset.sum_congr (s₁:=Finset.range (i+1)) rfl (fun j _ => len j)
    rw [Finset.sum_add_distrib,Finset.sum_add_distrib,Finset.sum_const,Finset.card_range,smul_eq_mul,
      mul_comm _ 2] at eq
    exact eq
  rw [affordable pos]
  have paid : (sumAt a t u v (i+1):ℝ) ≤ available work x N w d v i :=
    onTime i before
  rw [← count] at paid
  unfold available at paid
  unfold f at paid
  rw [Nat.cast_add,Nat.cast_add] at paid
  rw [Nat.cast_add,Nat.cast_add]
  linarith

theorem imitates_until (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (q : Observer a) (v : Ω) (n : ℕ)
    (onTime : ∀ i < n, (sumAt a t u v (i+1):ℝ) ≤ available work x N w d v i) :
    ∃ h, Blind.Written h ∧ ∀ rest, run work q x N w t u v (h ++ rest) n = some (fresh q v n,rest) := by
  obtain ⟨h,ok,copy⟩ := universal_copy pos left right v n onTime
  exact ⟨h,ok,copy q⟩

theorem imitates (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (q : Observer a) (v : Ω) (n : ℕ) (onTime : ¬ missed work a x N w t u v) :
    ∃ h, Blind.Written h ∧ ∀ rest, run work q x N w t u v (h ++ rest) n = some (fresh q v n,rest) :=
  imitates_until pos left right q v n (fun i _ => le_of_not_gt (fun late => onTime ⟨i,late⟩))

theorem necessary {q : Observer a} {v : Ω} (V : VerificationContract P)
    (pos : 0 < N) (left : ∀ s, Knows (t s)) (right : ∀ s, Knows (u s))
    (correct : clean work q x N w t u P v) : missed work a x N w t u v := by
  by_contra no
  obtain ⟨l,r,diff,⟨i,yes⟩,deny⟩ := correct
  obtain ⟨line,other,_⟩ := V.line_nontrivial.exists_pair_ne
  obtain ⟨cat⟩ := V.catalogue_nonempty
  obtain ⟨h,ok,all⟩ := imitates pos left right q v (i+1) no
  have same := all []
  rw [List.append_nil] at same
  have bad := deny h ok _ _ _ _ same (yes line cat) other cat
  rw [V.correct,V.correct,decide_eq_true diff,decide_eq_false (by simp)] at bad
  cases bad

#print axioms D0.Origin.Serial.spelling
#print axioms D0.Origin.Serial.universal_copy
#print axioms D0.Origin.Serial.imitates_until
#print axioms D0.Origin.Serial.imitates
#print axioms D0.Origin.Serial.necessary
end D0.Origin.Serial
