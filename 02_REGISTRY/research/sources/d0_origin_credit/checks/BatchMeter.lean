import BatchTrial

/-!
Implement an admissible checker with the same flat parser and actual
net slots. The virtual number below is internal arithmetic in the
checker. It does not appear in the physical old-input deadline.
-/
noncomputable section
namespace D0.Origin.Batch
open D0.ScenePrice D0.Bias D0.JointTest D0.Origin.Blind D0.Far D0.Stationary
open D0.Foundation.VerifiabilityNecessity D0.Foundation.EndogenousActionQuantum
open MeasureTheory Filter

variable {Ω R : Type} {d L : ℕ} {a : Shipping d L Ω}
  {t : Dictionary d L} {slots : Ω → ℕ → ℝ} {keep : ℕ → Bool}

def added (keep : ℕ → Bool) (slots : Ω → ℕ → ℝ) (y : Ω) (i : ℕ) :=
  slots y i + (saved keep (i+1):ℝ)

theorem consumes {A : Type} {T : Ticket A} {w v : List Bool} {g : A → Prop} {b : Bool}
    (done : read b T w = some (g,v)) : v.length ≤ w.length := by
  cases b
  · obtain ⟨u,_,e,_⟩ := Blind.parts (t:=T) (w:=w) (g:=g) (v:=v) done
    rw [e,List.length_append]; omega
  · obtain ⟨u,_,e,_⟩ := Blind.extract (t:=T) (w:=w) (g:=g) (v:=v) done
    rw [e,List.length_append]; omega

def count (a : Shipping d L Ω) (keep : ℕ → Bool) (t : Dictionary d L)
    (slots : Ω → ℕ → ℝ) := monitor a t (added keep slots)

theorem valid (y : Ω) (w : List Bool) (n : ℕ) {s : ℕ × Prop} {v : List Bool}
    (sent : run (count a keep t slots) keep t slots y w n = some (s,v)) :
    s.1 + v.length ≤ w.length + saved keep n ∧ v.length ≤ w.length ∧ s.2 := by
  induction n generalizing s v with
  | zero =>
    rw [run] at sent
    obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj sent)
    exact ⟨by simp [count,monitor,saved],le_rfl,trivial⟩
  | succ n ih =>
    rw [run] at sent
    cases prev : run (count a keep t slots) keep t slots y w n with
    | none => simp [prev] at sent
    | some pair =>
      obtain ⟨q,u⟩ := pair
      have earlier := ih prev
      cases got : read (keep n) (t (a.loc (a.turn y n))) u with
      | none => simp [prev,got] at sent
      | some pair =>
        obtain ⟨f,tail⟩ := pair
        simp only [prev,Option.bind_eq_bind,Option.bind_some,got] at sent
        split at sent
        · rename_i ontime
          obtain ⟨rfl,rfl⟩ := Prod.mk.inj (Option.some.inj sent)
          have size := pay _ got
          have shorter := (consumes got).trans earlier.2.1
          have plus : saved keep (n+1) = saved keep n + missing (keep n) :=
            Finset.sum_range_succ _ _
          have total : q.1 + amount (t (a.loc (a.turn y n))) f + tail.length ≤
              w.length + saved keep (n+1) := by omega
          have eq : ((q.1 + amount (t (a.loc (a.turn y n))) f:ℕ):ℝ) ≤
              ((w.length-tail.length:ℕ):ℝ) + (saved keep (n+1):ℝ) := by
            exact_mod_cast (show q.1 + amount (t (a.loc (a.turn y n))) f ≤
              w.length-tail.length + saved keep (n+1) by omega)
          exact ⟨total,shorter,earlier.2.2,eq.trans (add_le_add_left ontime _)⟩
        · contradiction

variable [MeasurableSpace Ω] [MeasurableSpace R] {μ : Measure Ω}
  {ν : Measure R} {draw : R → List Bool} {P : VerificationProtocol}
  {z : Zone} {H : HistoryBook μ z} {D : ProspectiveDynamics} {x : Run D Ω}
  {p r k : ℝ}

theorem checker (V : VerificationContract P) (known : ∀ s, Knows (t s))
    (finish : ∀ᵐ y ∂μ, ∃ n, ¬ a.Replay t y n (added keep slots y)) :
    sound (count a keep t slots) keep t slots μ ν draw P := by
  obtain ⟨l,r,diff⟩ := V.state_nontrivial.exists_pair_ne
  refine ⟨l,r,diff,?_,?_⟩
  · filter_upwards [finish] with y done
    obtain ⟨n,no⟩ := done
    exact ⟨n,fun line cat => by rw [V.correct,decide_eq_false (by simp)]; exact stopped _ _ _ known y n no⟩
  · refine ae_of_all _ fun z n s v b sent check => ?_
    have good := (valid _ _ _ sent).2.2
    have none : (count a keep t slots).check n s = Option.none := if_pos good
    rw [none] at check
    contradiction

variable [IsProbabilityMeasure μ]

/-- Any bounded delay. The delay and marker schedule may depend on
the chosen trial but cannot be selected from the future record. -/
theorem example_test (h : Scale p r k) (V : VerificationContract P)
    (upper : ∀ y n, x.priceAt y 0 n ≤ k*n+2) (thin : Supports H r)
    (f : Schedule) {b : ℕ} (bound : ∀ i, f.due i ≤ i+b)
    (hd : 0 < d) (hi : 0 < L) :
    let s := fun y i => nominal x (d*steps L) y (f.due i) - (saved f.keep (f.due i+1):ℝ)
    ∃ t, OneReader.fits_all d z L t ∧
      sound (count ((H.frame d).send L) f.keep t s) f.keep t s μ ν draw P := by
  dsimp only
  obtain ⟨t,full⟩ := OneReader.table h hd hi z
  have known (s) : Knows (t s) := fun u => ⟨_,(full s).2.1 u⟩
  let N := d*steps L
  let slots := fun y i => nominal x N y (f.due i) - (saved f.keep (f.due i+1):ℝ)
  let a := (H.frame d).send L
  have high (y i) : added f.keep slots y i ≤ k*(d*steps L:ℕ)*(i+1:ℕ)+(k*N*(b+1:ℕ)+4) := by
    have room := upper y (N*(f.due i+2))
    have le : saved f.keep (i+1) ≤ saved f.keep (f.due i+1) :=
      Finset.sum_le_sum_of_subset (Finset.range_mono (Nat.succ_le_succ (f.later i)))
    have cmp : ((f.due i):ℝ) ≤ i+(b:ℝ) := by exact_mod_cast bound i
    have kp : 0 ≤ k*N := mul_nonneg (D0.Bias.strict h).le (Nat.cast_nonneg _)
    unfold added slots nominal
    push_cast at room ⊢
    rw [← Nat.cast_mul d (steps L)]
    change _ ≤ k*(N:ℝ)*((i:ℝ)+1)+(k*N*((b:ℝ)+1)+4)
    linarith [(show (saved f.keep (i+1):ℝ) ≤ saved f.keep (f.due i+1) by exact_mod_cast le),Nat.cast_nonneg (α:=ℝ) (price Zone.a N),
      mul_le_mul_of_nonneg_left cmp kp]
  have ends := a.ends (route _ L) t known _ h (by norm_num : (0:ℝ) ≤ 2) (thin d L hd hi) high
  exact ⟨t,full,checker V known ends⟩

#print axioms D0.Origin.Batch.consumes
#print axioms D0.Origin.Batch.valid
#print axioms D0.Origin.Batch.checker
#print axioms D0.Origin.Batch.example_test
end D0.Origin.Batch
