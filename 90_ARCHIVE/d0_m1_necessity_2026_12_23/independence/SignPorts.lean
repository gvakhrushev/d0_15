import GoldenSigns
import SignedBill

/-! Lengths on the added calibrated rotations, before and after a
whole block. Each mixing stage has two predecessors on its two
ports. Its arrows are not separate prefix messages. -/
namespace D0.Independent.Echo.Frame.Word
noncomputable section

def fits (l r : ℕ) := l+1=r ∨ r+1=l

def charged (i j k : ℕ) := ∃ c : ℕ, 0 < c ∧ 2*c=k+i+j

theorem deterministic (i : ℕ) (h : 0 < i) : charged i i 0 :=
  ⟨i,h,by omega⟩

theorem rotation (l r : ℕ) (lr : fits l r) :
    charged l r 1 ∧ charged r l 1 ∧ charged l l 2 ∧ charged r r 2 := by
  unfold fits at lr
  unfold charged
  refine ⟨⟨max l r,?_,?_⟩,⟨max l r,?_,?_⟩,⟨l+1,?_,?_⟩,⟨r+1,?_,?_⟩⟩ <;> omega

abbrev Names := ℕ × ℕ × ℕ

def play (t : Names) : Prop × Names :=
  let (i,j,k) := t
  let (u,v,w) := (i,k,j)
  let (a,b,c) := (v,u,w)
  let (d,e,f) := (c,b,a)
  let (l,m,n) := (e,d,f)
  let (x,y,z) := (n,m,l)
  let (r,s,t) := (y,x,z)
  (fits j k ∧ fits u v ∧ fits a c ∧ fits l n ∧ fits x y, r,t,s)

theorem returns (l r : ℕ) (h : fits l r) :
    (play (l,l,r)).1 ∧ (play (l,l,r)).2 = (l,l,r) := by
  have sym : fits r l := Or.symm h
  simp only [play,h,sym,and_self]

theorem lengths (n : ℕ) :
    play (n+3,n+3,n+4) = (True,n+3,n+3,n+4) ∧
    play (n+3,n+3,n+2) = (True,n+3,n+3,n+2) := by
  constructor
  · have h := returns (n+3) (n+4) (Or.inl rfl)
    exact Prod.ext (eq_true h.1) h.2
  · have h := returns (n+3) (n+2) (Or.inr rfl)
    exact Prod.ext (eq_true h.1) h.2

def swap (u : Bool) (v : Four) :=
  if u then (v.1,v.2.2.1,v.2.1,v.2.2.2) else v

def driven (a p : ℝ) (s u : Bool) (v : Four) :=
  swap u (program a p (s && u) v)

theorem driven_sign (a p : ℝ) (square : a^2 = p) (root : p+p^2 = 1)
    (s u : Bool) (v : Four) :
    driven a p s u v = sign s u • swap u v := by
  obtain ⟨x,y,z,t⟩ := v
  obtain ⟨plus,minus⟩ := phases a p square root x y z t
  cases s <;> cases u <;> simp [driven,swap,sign,plus,minus]

/-- Reversed as the adjoint in the second call. The payload
permutation itself is self inverse. -/
theorem restored (a p : ℝ) (square : a^2 = p) (root : p+p^2 = 1)
    (s u : Bool) (v : Four) :
    driven a p s u (driven a p s u v) = v := by
  rw [driven_sign a p square root,driven_sign a p square root]
  obtain ⟨x,y,z,t⟩ := v
  cases s <;> cases u <;> simp [sign,swap]

end
end D0.Independent.Echo.Frame.Word
