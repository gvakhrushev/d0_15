import SameSwitch

/-! Seven extra steps, on an occupied third letter outside the
control. Coordinates C0,D0,C1,D1. All other arms are unchanged.
No blank auxiliary or sign gate is needed. -/
namespace D0.Independent.Echo.Oriented
open Frame.Word
noncomputable section

def select (a p : ℝ) (active : Bool) :=
  if active then top a p else plain a p

def drive (a p : ℝ) (rev active : Bool) (v : Four) : Four :=
  let (x,y,z,w) := v
  if rev then
    let (i,j,k) := select a p active (y,x,w)
    if active then (i,j,k,z) else (j,i,z,k)
  else
    let (i,j,k) := select a p active (x,y,z)
    if active then (j,i,w,k) else (i,j,k,w)

def signs (rev : Bool) : Device := (!rev,rev)

theorem eligible (rev : Bool) : keeps (signs rev) := by simp [criterion,signs]

theorem all (s : Device) (showing : keeps s) : ∃ rev, signs rev = s := by
  rw [criterion] at showing
  revert s
  decide +kernel

theorem lengths (n : ℕ) : (play (n+4,n+4,n+5)).1 ∧
    (play (n+4,n+4,n+5)).2 = (n+4,n+4,n+5) :=
  returns _ _ (Or.inl rfl)

variable (a p : ℝ) (square : a^2 = p) (root : p+p^2 = 1)
include square root in
theorem synthesized (rev : Bool) (v : Four) :
    drive a p rev false v = v ∧
    drive a p rev true v = (Frame.sign rev true * v.2.1, Frame.sign (!rev) true * v.1,
      Frame.sign rev true * v.2.2.2, Frame.sign (!rev) true * v.2.2.1) := by
  obtain ⟨x,y,z,w⟩ := v
  cases rev <;> simp [drive,select,Frame.sign,(Frame.Word.pair a p square root _ _ _).1,
    plain_id a p square root]

include square root in
theorem minus (rev : Bool) (v : Four) : drive a p rev true (drive a p rev true v) = -v := by
  rw [(synthesized a p square root rev _).2,(synthesized a p square root rev _).2]
  obtain ⟨x,y,z,w⟩ := v
  cases rev <;> simp [Frame.sign]

end
end D0.Independent.Echo.Oriented
