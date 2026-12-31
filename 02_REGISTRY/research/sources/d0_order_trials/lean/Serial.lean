import OldDrift

/-!
One finite address per packet. The tag 10 and the two alternative
letters 0 and 10 are charged by the number of individual signs.
The reader has no packet-length argument, mode bit or access to the suffix.
-/
noncomputable section
namespace D0.Bias
open D0.ScenePrice D0.JointTest D0.OneReader
open scoped Classical

variable {A : Type}

def parse : Ticket A → List Bool → Option ((A → Prop) × List Bool)
  | .stop f, w => some (f,w)
  | .fork t _, false :: w => parse t w
  | .fork _ t, true :: false :: w => parse t w
  | .fork _ _, _ => none

def tagged (t : Ticket A) : List Bool → Option ((A → Prop) × List Bool)
  | true :: false :: w => parse t w
  | _ => none

theorem path {g : A → Prop} {t : Ticket A} {n : ℕ} (legal : Fits g t n) :
    ∃ w : List Bool, w.length ≤ n ∧ ∀ tail, parse t (w ++ tail) = some (g,tail) := by
  induction t generalizing n with
  | stop f =>
    have e : f = g := funext fun q => propext (legal q)
    exact ⟨[],Nat.zero_le _,by simp [parse,e]⟩
  | fork t u left right =>
    rcases legal with ⟨e,a⟩ | ⟨e,a⟩
    · obtain ⟨w,hi,ok⟩ := left a
      exact ⟨false::w,by rw [List.length_cons]; omega,by simp [parse,ok]⟩
    · obtain ⟨w,hi,ok⟩ := right a
      exact ⟨true::false::w,by rw [List.length_cons,List.length_cons]; omega,
        by simp [parse,ok]⟩

variable {d L : ℕ} {s : Zone} {r : ℝ} {f : Feature d}

def charge (r : ℝ) (f : Feature d) (L : ℕ) (s : Zone) (u : Packet d (steps L) s) : ℕ :=
  if u ∈ cheap r f L s then ceiling d L s-L+2 else ceiling d L s+2

theorem charge_le (u : Packet d (steps L) s) :
    charge r f L s u ≤ ceiling d L s+2 := by
  unfold charge; split <;> omega

theorem address {t : Ticket (Packet d (steps L) s)} (h : Reader r f L s t)
    (u : Packet d (steps L) s) :
    ∃ w : List Bool, w.length ≤ charge r f L s u ∧
      ∀ tail, tagged t (w ++ tail) = some ((fun q => u = q),tail) := by
  have p : Fits (fun q => u = q) t (charge r f L s u-2) := by
    unfold charge
    split
    · rename_i hx; rw [Nat.add_sub_cancel]; exact h.2.2 u hx
    · rw [Nat.add_sub_cancel]; exact h.2.1 u
  obtain ⟨w,a,b⟩ := path p
  have lo : 2 ≤ charge r f L s u := by unfold charge; split <;> omega
  exact ⟨true::false::w,by rw [List.length_cons,List.length_cons]; omega,by simp [tagged,b]⟩

def tape (w : ℕ → List Bool) (n : ℕ) :=
  ((List.range n).map w).flatten

theorem tape_step (w : ℕ → List Bool) (n : ℕ) :
    tape w (n+1) = tape w n ++ w n := by
  simp [tape,List.range_succ]

theorem tape_length (w : ℕ → List Bool) (n : ℕ) :
    (tape w n).length = ∑ i ∈ Finset.range n, (w i).length := by
  induction n with
  | zero => simp [tape]
  | succ n ih => rw [tape_step,List.length_append,ih,Finset.sum_range_succ]

theorem tape_before (w : ℕ → List Bool) {m n : ℕ} (le : m ≤ n) :
    ∃ tail, tape w n = tape w m ++ tail := by
  induction le with
  | refl => exact ⟨[],by simp⟩
  | step _ ih =>
    obtain ⟨z,h⟩ := ih
    exact ⟨z ++ _,by rw [tape_step,h,List.append_assoc]⟩

#print axioms path
#print axioms address
#print axioms tape_length
#print axioms tape_before
end D0.Bias
