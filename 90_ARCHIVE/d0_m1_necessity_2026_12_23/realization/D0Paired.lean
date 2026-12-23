import D0Comparison

/-! Two observations of the same actual turn on already occupied records.
No bit is reset. An auxiliary spelling of the exchange uses a reversible XOR,
not a second clock, extra price, access to the later setting, or field input. -/
namespace D0.Response

abbrev Bits := Bool × Bool

def hit (b : Bool) (h : Bits) : Bits :=
  if b then (!h.1,h.2) else (h.1,!h.2)

def original : Turn Bits where
  act := hit
  again := by intro b h; cases b <;> simp [hit]
  visible := by decide
  distinct := by decide

def triple : Turn (Bits × Bool) where
  act b h := (hit b h.1,!h.2)
  again := by intro b h; cases b <;> simp [hit]
  visible := by decide
  distinct := by decide

def check3 (h : Bits × Bool) := (h.1.1 ^^ h.1.2) ^^ h.2

theorem eight_attained : Fintype.card (Bits × Bool) = 8 ∧ Varies check3 ∧
    ∀ b, Preserved triple check3 b := by
  refine ⟨by simp [Bits],?_,?_⟩
  · unfold Varies
    decide
  · unfold Preserved
    decide

abbrev Names := Bits × Bits

def both : Turn Names where
  act b h := (hit b h.1,hit b h.2)
  again := by intro b h; cases b <;> simp [hit]
  visible := by decide
  distinct := by decide

def slot (h : Bits) (m : Bool) := if m then h.2 else h.1

def direct (m : Bool) (h : Names) := slot h.1 m
def comparison (m : Bool) (h : Names) := slot h.1 m ^^ slot h.2 m

def shear (x : Names) : Names := (x.1,(comparison false x,comparison true x))

theorem shear_twice (x : Names) : shear (shear x) = x := by revert x; decide
theorem exact_port (m : Bool) (x : Names) :
    slot (shear x).1 m = direct m x ∧ slot (shear x).2 m = comparison m x := by
  cases m <;> exact ⟨rfl,rfl⟩

theorem direct_law (m b : Bool) : Preserved both (direct m) b ↔ b = m := by
  unfold Preserved
  revert m b
  decide

theorem common : Blind both comparison := by unfold Blind Preserved; decide

theorem sixteen_attained : Fintype.card Names = 16 ∧
    Function.Surjective (fun x => (comparison false x,comparison true x)) ∧
    Blind both comparison := by
  refine ⟨by simp [Names,Bits],?_,common⟩
  rintro ⟨a,b⟩
  exact ⟨((a,b),false,false),by simp [comparison,slot]⟩

/-- The changed joint output is detectable on *each* pair of marks, even
though their comparison is unchanged. -/
theorem detected (x : Names) :
    (both.act false x).1 ≠ (both.act true x).1 ∧
    (both.act false x).2 ≠ (both.act true x).2 :=
  ⟨original.distinct x.1, original.distinct x.2⟩

/-- A test that withholds a single copy of the command before the return
would distinguish the two experiments. Initial independent preparation
does not itself supply this operation. -/
def separate : Turn Names where
  act b h := (hit b h.1,h.2)
  again := by intro b h; cases b <;> simp [hit]
  visible := by decide
  distinct := by decide

theorem one_copy (m b : Bool) : Preserved separate (comparison m) b ↔ b = m := by
  unfold Preserved
  revert m b
  decide

/-- Disagreement at the same table entries still produces the two different
commands. These differ by a physical swap of the old letter under direct
control, and both preserve the letter under comparison control. -/
theorem conflict (m : Bool) :
    (¬ Old both (direct m) (!m)) ∧ Old both (comparison m) (!m) := by
  simp only [old_iff,direct_law]
  exact ⟨by cases m <;> decide,common _ _⟩

end D0.Response
