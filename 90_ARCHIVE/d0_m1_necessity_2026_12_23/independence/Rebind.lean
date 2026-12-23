import Channels

/-! Fix two complete preparations before choosing an orientation.
A rank on which the two versions act differently can identify
their outputs even when most of the input register was empty. -/
namespace D0.Independent.Sweep
open scoped Classical
noncomputable section
variable {I : Type} [Fintype I]

def tap (i : I) : Tail I := fun j => if j = i then 1 else 0

theorem at_tap (i : I) (x : Tail I) : parity (tap i) x = x i := by
  simp [parity,tap,ite_mul]

/-- The wire reads just one coordinate or a sum of two coordinates. -/
def localTap (a : Tail I) := ∃ i, a = tap i ∨ ∃ j, a = tap i + tap j

theorem sharing {d z : Tail I} (hd : d ≠ 0) (hz : z ≠ 0) :
    ∃ a, localTap a ∧ parity a d = 1 ∧ parity a z = 1 := by
  obtain ⟨i,x⟩ := Function.ne_iff.mp hd
  obtain ⟨j,y⟩ := Function.ne_iff.mp hz
  have r : d i = 1 := (binary _).resolve_left x
  have s : z j = 1 := (binary _).resolve_left y
  rcases binary (z i) with u|u
  · rcases binary (d j) with v|v
    · exact ⟨_,⟨i,.inr ⟨j,rfl⟩⟩,by rw [parity_left,at_tap,at_tap,r,v,add_zero],
        by rw [parity_left,at_tap,at_tap,u,s,zero_add]⟩
    exact ⟨_,⟨j,.inl rfl⟩,by rw [at_tap,v],by rw [at_tap,s]⟩
  exact ⟨_,⟨i,.inl rfl⟩,by rw [at_tap,r],by rw [at_tap,u]⟩

def change (a w x : Tail I) := x + parity a x • w

theorem additive (a w x y : Tail I) :
    change a w (x+y) = change a w x + change a w y := by
  rw [change,change,change,parity_right,add_smul]
  abel

theorem undo {a w : Tail I} (q : parity a w = 0) (x : Tail I) :
    change a w (change a w x) = x := by
  show change a w (x + parity a x • w) = x
  rw [additive]
  rcases binary (parity a x) with u|u
  · rw [u,zero_smul,change,change,u,zero_smul,show parity a 0 = 0 by simp [parity]]
    simp
  rw [u,one_smul,change,change,q,u,one_smul,zero_smul,add_zero,add_assoc,double,add_zero]

theorem transpose {d z : Tail I} (hd : d ≠ 0) (hz : z ≠ 0) :
    ∃ a w, localTap a ∧ parity a w = 0 ∧
      ∀ x, change a w (change a w x+d) = x+z := by
  obtain ⟨a,v,q,k⟩ := sharing hd hz
  have m : parity a (d+z) = 0 := by rw [parity_right,q,k,twice]
  refine ⟨a,d+z,v,m,fun x => ?_⟩
  rw [additive,undo m,change,q,one_smul,← add_assoc d d z,double,zero_add]

theorem erasure {d x y : Tail I} (hd : d ≠ 0) (v : x ≠ y) :
    ∃ a w, localTap a ∧ parity a w = 0 ∧
      change a w (change a w x+d) = y ∧ change a w (change a w y+d) = x := by
  obtain ⟨a,w,u,q,r⟩ := transpose hd (mt (zero_iff x y).mp v)
  exact ⟨a,w,u,q,by rw [r,← add_assoc,double,zero_add],
    by rw [r,add_comm x y,← add_assoc,double,zero_add]⟩

/-- For target zero use the identity. For other targets the two
presentations are inverse, including on an arbitrary register value. -/
def aimed (d z : Tail I) := if d = 0 then 0 else if z = 0 then d else z

theorem realize (d z : Tail I) :
    ∃ a w, (a = 0 ∨ localTap a) ∧ parity a w = 0 ∧
      ∀ x, change a w (change a w x+d) = x+aimed d z := by
  by_cases h : d = 0
  · exact ⟨0,0,.inl rfl,by simp [parity],by simp [change,aimed,h]⟩
  by_cases k : z = 0
  · exact ⟨0,0,.inl rfl,by simp [parity],by simp [change,aimed,h,k]⟩
  obtain ⟨a,w,u,p,m⟩ := transpose h k
  exact ⟨a,w,.inr u,p,by simpa only [aimed,if_neg h,if_neg k] using m⟩

end
end D0.Independent.Sweep
