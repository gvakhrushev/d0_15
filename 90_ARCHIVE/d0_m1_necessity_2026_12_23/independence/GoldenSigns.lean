import SignReference

/-! A pair of words on occupied coordinates. Only the orientations
of five identical two-port rotations can differ. There are no
initialized auxiliary inputs, not even in the angular calculation. -/
namespace D0.Independent.Echo.Frame.Word
noncomputable section
abbrev Three := ℝ × ℝ × ℝ
abbrev Four := ℝ × ℝ × ℝ × ℝ

def left (a b : ℝ) (v : Three) : Three :=
  (a*v.1-b*v.2.1,b*v.1+a*v.2.1,v.2.2)

def right (a b : ℝ) (v : Three) : Three :=
  (v.1,a*v.2.1-b*v.2.2,b*v.2.1+a*v.2.2)

def outer (a b : ℝ) (v : Three) : Three :=
  (a*v.1-b*v.2.2,v.2.1,b*v.1+a*v.2.2)

def swap12 (v : Three) : Three := (v.2.1,v.1,v.2.2)
def swap23 (v : Three) : Three := (v.1,v.2.2,v.2.1)

def start (a p : ℝ) (v : Three) := outer a (-p) (left a p (right a p v))

def plain (a p : ℝ) (v : Three) :=
  swap23 (left a (-p) (outer a p (swap12 (start a p v))))

def top (a p : ℝ) (v : Three) :=
  swap23 (left a p (outer a p
    (swap12 (outer a p (left a (-p) (right a p v))))))

def bottom (a p : ℝ) (v : Three) :=
  swap23 (left a (-p) (outer a (-p)
    (swap12 (outer a p (left a p (right a (-p) v))))))

/-- Moving the diagonal signs with the swaps proves both identities,
even before using the golden relation. -/
theorem masks (a p x y z : ℝ) :
    top a p (x,y,z) = (let b := plain a p (x,-y,-z); (-b.1,-b.2.1,b.2.2)) ∧
    bottom a p (x,y,z) = (let b := plain a p (-x,-y,z); (-b.1,b.2.1,-b.2.2)) := by
  simp only [top,bottom,plain,start,left,right,outer,swap12,swap23,Prod.mk.injEq]
  refine ⟨⟨?_,?_,?_⟩,?_,?_,?_⟩ <;> ring

variable (a p : ℝ) (square : a^2 = p) (root : p+p^2 = 1)

include square root in
theorem half (x y z : ℝ) :
    start a p (x,y,z) = (p*x+a*z,p*x+p*y-a*p*z,-a*p*x+a*y+p^2*z) := by
  simp only [start,left,right,outer,Prod.mk.injEq]
  constructor
  · linear_combination (x-p*y)*square + a*z*root
  constructor
  · linear_combination y*square
  linear_combination z*square + (a*y-p*z)*root

include square root in
theorem plain_id (x y z : ℝ) : plain a p (x,y,z) = (x,y,z) := by
  have k : outer a p (swap12 (start a p (x,y,z))) = (a*x-p*z,p*x+a*z,y) := by
    rw [half a p square root]
    simp only [outer,swap12,Prod.mk.injEq]
    constructor
    · linear_combination (-p*z)*square + (a*x-p*z)*root
    refine ⟨trivial,?_⟩
    linear_combination (y-p*x)*square + y*root
  rw [plain,k]
  simp only [swap23,left,Prod.mk.injEq]
  constructor
  · linear_combination x*square+x*root
  refine ⟨trivial,?_⟩
  linear_combination z*square+z*root

include square root in
theorem pair (x y z : ℝ) :
    top a p (x,y,z) = (-x,y,-z) ∧ bottom a p (x,y,z) = (x,-y,-z) := by
  simpa only [plain_id a p square root,neg_neg] using masks a p x y z

/-- First (AB, BA, BB), then (AB, BA, AA). In both words the
first two full lengths agree. Each word restores all three lengths. -/
def join (f g : Three → Three) (v : Four) : Four :=
  let a := f (v.2.1,v.2.2.1,v.2.2.2)
  let b := g (a.1,a.2.1,v.1)
  (b.2.2,b.1,b.2.1,a.2.2)

def program (a p : ℝ) (minus : Bool) :=
  if minus then join (top a p) (bottom a p)
  else join (plain a p) (plain a p)

include square root in
theorem phases (x y z t : ℝ) :
    program a p false (x,y,z,t) = (x,y,z,t) ∧
    program a p true (x,y,z,t) = (-x,-y,-z,-t) := by
  simp [program,join,(pair a p square root _ _ _).1,
    (pair a p square root _ _ _).2,plain_id a p square root]

theorem forward (x y : ℝ) :
    (a*x-(-p)*y,(-p)*x+a*y) = Prod.swap (a*y-p*x,p*y+a*x) := by
  simp only [Prod.swap,Prod.mk.injEq]
  constructor <;> ring

end
end D0.Independent.Echo.Frame.Word
