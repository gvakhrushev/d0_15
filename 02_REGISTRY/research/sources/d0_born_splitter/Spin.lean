import Address
import D0.Representation.OrderMemoryReadout
import D0.Representation.GoldenCoherentMemory

/-! The actual quaternion matrices and recording gate from the books.
Each conditional pair consists of X,Y or Y,X on the same retained bit.
The intermediate spin can leave the complex slice. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter.Board
open Matrix D0.Representation
variable {t p : ℝ}

abbrev Spin := ℂ × ℂ
abbrev Scene := Addr → Spin

def raw (v : Spin) : Addr → ℝ := ![v.1.re,v.1.im,v.2.re,-v.2.im]

def readSpin (s : Addr → ℝ) : Spin :=
  (⟨s 0,s 1⟩,⟨s 2,-s 3⟩)

def fromBook (j : Fin 8) (v : Spin) : Spin :=
  readSpin (((OrderMemoryReadout.spin j).map (Rat.castHom ℝ)).mulVec (raw v))

theorem spinX (v : Spin) : fromBook 2 v = (Complex.I*v.1,-Complex.I*v.2) := by
  apply Prod.ext <;> apply Complex.ext <;>
    simp [fromBook,OrderMemoryReadout.spin,OrderMemoryReadout.left,raw,readSpin,
      Matrix.mulVec,dotProduct,Fin.sum_univ_four]

theorem spinY (v : Spin) : fromBook 4 v = (-v.2,v.1) := by
  apply Prod.ext <;> apply Complex.ext <;>
    simp [fromBook,OrderMemoryReadout.spin,OrderMemoryReadout.left,raw,readSpin,
      Matrix.mulVec,dotProduct,Fin.sum_univ_four]

theorem full_recording (t p : ℝ) (z : Vector) :
    ((GoldenCoherentMemory.fullStep t p).map (Complex.ofRealHom)).mulVec z =
      run t p [.M,.W] z := by
  apply vector_eq <;>
    simp +decide [GoldenCoherentMemory.fullStep,run,op,parallel,Equiv.swap_apply_def,
      Matrix.mulVec,dotProduct,Fin.sum_univ_four] <;> ring

def slice (z : Vector) : Scene := fun i => (z i,0)

theorem slice_inj : Function.Injective slice :=
  fun _ _ h => funext fun i => congrArg Prod.fst (congrFun h i)

inductive Letter
  | mixArms
  | record
  | localI
  | commonJ
  | first
  | second
  deriving DecidableEq

open Letter

def useI (k : Addr) (v : Spin) := if high k then fromBook 2 v else v

def bit : Addr → Bool := ![false,true,false,true]

def tick (t p : ℝ) : Letter → Scene → Scene
  | mixArms => fun z k => (parallel t p (fun i => (z i).1) k,
      parallel t p (fun i => (z i).2) k)
  | record => fun z => z ∘ Equiv.swap 2 3
  | localI => fun z k => useI k (z k)
  | commonJ => fun z k => fromBook 4 (z k)
  | first => fun z k => if bit k then fromBook 4 (z k) else useI k (z k)
  | second => fun z k => if bit k then useI k (z k) else fromBook 4 (z k)

def play (t p : ℝ) : List Letter → Scene → Scene
  | [], z => z
  | u :: l, z => play t p l (tick t p u z)

theorem play_append (a b : List Letter) (z : Scene) :
    play t p (a ++ b) z = play t p b (play t p a z) := by
  induction a generalizing z with
  | nil => rfl
  | cons _ _ ih => exact ih _

def expand : Op → List Letter
  | .M => [mixArms]
  | .X => [localI]
  | .W => [record]
  | .O false false => [first,second,localI,commonJ]
  | .O true false => [localI,first,second,commonJ]
  | .O false true => [commonJ,first,second]
  | .O true true => [first,second,commonJ]

theorem restriction (u : Op) (z : Vector) :
    play t p (expand u) (slice z) = slice (op t p u z) := by
  cases u with
  | M =>
    funext k
    fin_cases k <;> simp [expand,play,tick,slice,op,parallel]
  | W => rfl
  | X =>
    funext k
    fin_cases k <;> simp +decide [expand,play,tick,slice,useI,spinX,field,op]
  | O s f =>
    cases s <;> cases f <;> funext k <;> fin_cases k <;>
      simp +decide [expand,play,tick,slice,useI,spinX,spinY,op,mark,field,
        ← mul_assoc,Complex.I_mul_I]

theorem restricted_word (w : List Op) (z : Vector) :
    play t p (w.flatMap expand) (slice z) = slice (run t p w z) := by
  induction w generalizing z with
  | nil => rfl
  | cons u w ih => rw [List.flatMap_cons,play_append,restriction,run,ih]

theorem length_bound : ∀ (i j : Addr) (imag : Bool), high i ≠ high j →
    ((program i j imag).flatMap expand).length ≤ 12 := by decide

/-- The mixed pairs only need one axis: the second axis will
be transferred through the remaining straight edge on each triple. -/
def needed (i j : Addr) (imag : Bool) := imag = false ∨ bit i = bit j

theorem short_bound : ∀ (i j : Addr) (imag : Bool), high i ≠ high j →
    (imag = false ∨ bit i = bit j) →
    ((program i j imag).flatMap expand).length = (if bit i = bit j then 10 else 12) := by decide

def partner : Addr → Addr := ![2,3,0,1]

theorem path : ∀ k : Addr,
    partner (mate k) ≠ k ∧ mate k ≠ partner (mate k) ∧
    bit (mate k) = bit (partner (mate k)) ∧ high (mate k) ≠ high (partner (mate k)) :=
  by decide

def J₁ (v : ℂ × ℂ) := (Complex.I*v.1,v.2)

theorem recover_axis {K : Set (ℂ × ℂ)} (b : Bool)
    (spin : Set.MapsTo J₁ K K) (go : Set.MapsTo (twice t (if b then -p else p)) K K) :
    Set.MapsTo (crossTurn (twice t (-p))) K K := by
  intro v hv
  cases b
  · have same : crossTurn (twice t (-p)) v = J₁ (twice t p (J₁ (J₁ (J₁ v)))) := by
      apply Prod.ext <;> simp [crossTurn,J₁,J₂,twice,mix] <;> ring_nf <;> simp
    rw [same]
    exact spin (go (spin (spin (spin hv))))
  have same : crossTurn (twice t (-p)) v = J₁ (J₁ (J₁ (twice t (-p) (J₁ v)))) := by
    apply Prod.ext <;> simp [crossTurn,J₁,J₂,twice,mix] <;> ring_nf <;> simp
  rw [same]
  exact spin (spin (spin (go (spin hv))))

end D0Audit.Splitter.Board
