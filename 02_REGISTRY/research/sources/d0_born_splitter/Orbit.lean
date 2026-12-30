import Rotations
/-! Only two operations are required on each addressed pair. The topology
in this file is that of ordinary complex coordinates, not of instruction lists. -/
set_option autoImplicit false
noncomputable section
namespace D0Audit.Splitter
open Finset Set
variable {I H : Type} [DecidableEq I]

def put (a b : I) (z : I → ℂ) (u : ℂ × ℂ) (i : I) : ℂ :=
  if i = a then u.1 else if i = b then u.2 else z i

def act (a b : I) (g : ℂ × ℂ → ℂ × ℂ) (z : I → ℂ) :=
  put a b z (g (z a,z b))

theorem put_back (a b : I) (z : I → ℂ) : put a b z (z a,z b) = z := by
  funext j
  by_cases e : j = a
  · simp [put, e]
  simp only [put, if_neg e]
  split
  · next f => rw [f]
  · rfl

theorem act_put {a b : I} (ne : a ≠ b) (g : ℂ × ℂ → ℂ × ℂ) (z : I → ℂ) (u : ℂ × ℂ) :
    act a b g (put a b z u) = put a b z (g u) := by
  funext j
  by_cases e : j = a
  · simp [act, put, ne.symm, e]
  by_cases f : j = b <;> simp [act, put, ne.symm, e, f]

theorem continuous_put (a b : I) (z : I → ℂ) : Continuous (put a b z) := by
  apply continuous_pi
  intro j
  by_cases e : j = a
  · simpa only [put, if_pos e] using (continuous_fst : Continuous (fun u : ℂ × ℂ => u.1))
  by_cases f : j = b
  · simpa only [put, if_neg e, if_pos f] using
      (continuous_snd : Continuous (fun u : ℂ × ℂ => u.2))
  · simp only [put, if_neg e, if_neg f]
    exact continuous_const

theorem continuous_act (a b : I) {g : ℂ × ℂ → ℂ × ℂ} (c : Continuous g) :
    Continuous (act a b g) := by
  apply continuous_pi
  intro j
  unfold act put
  by_cases e : j = a
  · simp only [if_pos e]; fun_prop
  by_cases f : j = b
  · simp only [if_neg e, if_pos f]; fun_prop
  · simp only [if_neg e, if_neg f]; fun_prop

namespace Device
variable [Fintype I] (D : Device I H)

/-- An actual command has a successor on every history. The comparison
demanded of it only fixes the outputs away from the pair. -/
def AtPair (a b : I) (g : ℂ × ℂ → ℂ × ℂ) : Prop :=
  ∀ (h : H), ∃ w : H,
    D.amp w = act a b g (D.amp h) ∧ ∀ j, j ≠ a → j ≠ b → D.out w j = D.out h j

def Command (g : ℂ × ℂ → ℂ × ℂ) : Prop :=
  ∀ (h : H) (a b : I), a ≠ b → ∃ w : H,
    D.amp w = act a b g (D.amp h) ∧ ∀ j, j ≠ a → j ≠ b → D.out w j = D.out h j

structure Golden (t p : ℝ) : Prop where
  ht : 0 < t
  hp : 0 < p
  root : p + p^2 = 1
  square : t^2 = p
  gate : D.Command (mix t p)
  phase : D.Command J₂

def delivered (h : H) (A : Finset I) : Set (I → ℂ) :=
  {v | ∃ w : H, D.amp w = v ∧
     ∀ j ∉ A, D.amp w j = D.amp h j ∧ D.out w j = D.out h j}

omit [DecidableEq I] in
theorem initial (h : H) (A : Finset I) : D.amp h ∈ D.delivered h A :=
  ⟨h, rfl, fun _ _ => ⟨rfl,rfl⟩⟩

variable {D} {t p : ℝ} {a b : I} {h : H} {A : Finset I}

theorem AtPair.acts {g : ℂ × ℂ → ℂ × ℂ} (cmd : D.AtPair a b g) (c : Continuous g)
    (ha : a ∈ A) (hb : b ∈ A) (ne : a ≠ b) (z : I → ℂ) :
    MapsTo g (put a b z ⁻¹' closure (D.delivered h A))
      (put a b z ⁻¹' closure (D.delivered h A)) := by
  have step : MapsTo (act a b g) (D.delivered h A) (D.delivered h A) := by
    rintro _ ⟨w, rfl, past⟩
    obtain ⟨u, sig, old⟩ := cmd w
    refine ⟨u, sig, ?_⟩
    intro j hj
    have ia : j ≠ a := fun eq => hj (eq ▸ ha)
    have ib : j ≠ b := fun eq => hj (eq ▸ hb)
    refine ⟨?_, (old j ia ib).trans (past j hj).2⟩
    simp [sig, act, put, ia, ib, (past j hj).1]
  intro v hv
  change put a b z (g v) ∈ closure (D.delivered h A)
  rw [← act_put ne]
  exact step.closure (continuous_act a b c) hv

theorem Command.acts {g : ℂ × ℂ → ℂ × ℂ} (cmd : D.Command g) (c : Continuous g)
    (ha : a ∈ A) (hb : b ∈ A) (ne : a ≠ b) (z : I → ℂ) :
    MapsTo g (put a b z ⁻¹' closure (D.delivered h A))
      (put a b z ⁻¹' closure (D.delivered h A)) :=
  AtPair.acts (fun w => cmd w a b ne) c ha hb ne z

theorem Golden.fibre (G : D.Golden t p) (ha : a ∈ A) (hb : b ∈ A)
    (ne : a ≠ b) (z : I → ℂ) :
    Rotor.Stable (put a b z ⁻¹' closure (D.delivered h A)) t p :=
  ⟨isClosed_closure.preimage (continuous_put a b z),
    G.gate.acts (by unfold mix; fun_prop) ha hb ne z,
    G.phase.acts (by unfold J₂; fun_prop) ha hb ne z⟩

theorem Golden.replace (G : D.Golden t p) (ha : a ∈ A) (hb : b ∈ A)
    (ne : a ≠ b) (z : I → ℂ) (x y : ℂ)
    (equal : sq (z a) + sq (z b) = sq x + sq y) :
    z ∈ closure (D.delivered h A) ↔ put a b z (x,y) ∈ closure (D.delivered h A) := by
  have e := (G.fibre (h := h) ha hb ne z).sphere G.ht G.hp G.root G.square _ _ _ _ equal
  simpa only [Set.mem_preimage, put_back] using e

end Device
end D0Audit.Splitter
