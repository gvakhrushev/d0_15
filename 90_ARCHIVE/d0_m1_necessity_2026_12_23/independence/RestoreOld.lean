import Vital

/-! The same limiting old answer in the reverse direction.
No symmetry of the two error probabilities is required. -/
namespace D0.Independent.TailTransfer
open Filter Topology Cut Guess
noncomputable section
open scoped Classical

abbrev BitSeries := Series (fun _ => Bool)
def code : Table (fun _ => Bool) := fun _ i => if i then 1 else 0

theorem valid_code (k) : valid (code k) := by
  intro x
  cases x <;> norm_num [code,Set.mem_Icc]

def sameNeutral (a : BitSeries) :=
  ∀ k (x y : Bool), ((a k).gate false).p x = ((a k).gate false).p y

theorem separate (g : Table (fun _ => Bool)) (near : same code g) :
    ∀ᶠ k in atTop, g k false ≠ g k true := by
  refine (near (1/3) (by norm_num)).mono fun k h eq => ?_
  have a := h false
  have b := h true
  simp only [code,Bool.false_eq_true,if_false,if_true,eq] at a b
  linarith only [(abs_lt.mp a).1,(abs_lt.mp b).2]

theorem trans {S : ℕ → Type} {f g h : Table S} (a : same f g) (b : same g h) : same f h := by
  intro ε e
  refine ((a _ (half_pos e)).and (b _ (half_pos e))).mono fun n t x => ?_
  exact (abs_sub_le _ (g n x) _).trans_lt
    ((add_lt_add (t.1 x) (t.2 x)).trans_eq (add_halves ε))

theorem recover (a : BitSeries) (off : sameNeutral a) {e : ℕ → ℝ} (s : Summable e)
    (test : ∀ k x, |code k x - view ((a k).gate true) (code (k+1)) x| ≤ e k) :
    ∃ f, essential a f ∧ same code f := by
  obtain ⟨f,h,t,_⟩ := keep (S := fun _ => Bool) (fun k => (a k).gate true)
    code e valid_code test s
  refine ⟨f,⟨h,?_⟩,t⟩
  rintro mask often ⟨g,w,b⟩
  obtain ⟨k,m,x⟩ := (often.and_eventually (separate g (trans t b))).exists
  apply x
  rw [w.step,neutral,if_pos m,view,view,off k false true]

theorem needed_of_essential {S : ℕ → Type} [∀ k, Fintype (S k)]
    {a : Series S} {f : Table S} (h : essential a f) : needed a f :=
  ⟨h.1,h.2 _ (Frequently.of_forall (fun _ => trivial))⟩

end
end D0.Independent.TailTransfer
