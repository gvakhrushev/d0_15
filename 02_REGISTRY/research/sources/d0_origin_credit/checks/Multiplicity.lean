import Fibres

/-!
Every layer of the actual named scene has primitive endpoint counts.
Thus a uniform loss of equally weighted names is impossible, even if the
retained records at different cuts are completely unrelated.
-/
noncomputable section
namespace D0.Origin
open D0.ScenePrice D0.ScenePrice.Zone D0.Stationary D0.Far D0.Bias
open scoped Classical

/-- Number of named paths, grouped only for this count by their final zone. -/
def ends (d : ℕ) (s t : Zone) : ℕ :=
  ∑ u : Orders d s, if arriving d s u = t then 1 else 0

theorem start (s t : Zone) : ends 0 s t = if s = t then 1 else 0 := by
  by_cases h : s = t
  · subst t
    simp [ends,arriving,Fintype.card_congr (number 0 s)]
    cases s <;> rfl
  · simp [ends,arriving,h]

def mix (m n : ℕ) (f g : Zone → ℕ) (x : Zone) := m*f x + n*g x

theorem split {α β τ : Type} [Fintype α] [Fintype β] [Fintype τ]
    {m n : ℕ} (e : τ ≃ ((Fin m × α) ⊕ (Fin n × β)))
    (f : τ → Zone) (x : α → Zone) (y : β → Zone)
    (l : ∀ i u, f (e.symm (.inl (i,u))) = x u)
    (g : ∀ i u, f (e.symm (.inr (i,u))) = y u) (t : Zone) :
    (∑ i, if f i = t then 1 else 0) =
      m*(∑ i, if x i = t then 1 else 0) + n*(∑ i, if y i = t then 1 else 0) := by
  rw [← Equiv.sum_comp e.symm (fun i => if f i = t then 1 else 0),
    Fintype.sum_sum_type,Fintype.sum_prod_type,Fintype.sum_prod_type]
  simp only [l,g,Finset.sum_const,Finset.card_univ,Fintype.card_fin,smul_eq_mul]

theorem frontA (d : ℕ) : ends (d+1) a = mix 11 13 (ends d b) (ends d c) := by
  funext t
  exact split (m:=11) (n:=13) (Equiv.refl (Orders (d+1) a)) (arriving (d+1) a)
    (arriving d b) (arriving d c) (by intros; rfl) (by intros; rfl) t
theorem frontB (d : ℕ) : ends (d+1) b = mix 9 13 (ends d a) (ends d c) := by
  funext t
  exact split (m:=9) (n:=13) (Equiv.refl (Orders (d+1) b)) (arriving (d+1) b)
    (arriving d a) (arriving d c) (by intros; rfl) (by intros; rfl) t
theorem frontC (d : ℕ) : ends (d+1) c = mix 9 11 (ends d a) (ends d b) := by
  funext t
  exact split (m:=9) (n:=11) (Equiv.refl (Orders (d+1) c)) (arriving (d+1) c)
    (arriving d a) (arriving d b) (by intros; rfl) (by intros; rfl) t

def advance (f : Zone → ℕ) : Zone → ℕ
  | a => 9*(f b+f c)
  | b => 11*(f a+f c)
  | c => 13*(f a+f b)

theorem distribute (m n : ℕ) (f g : Zone → ℕ) :
    advance (mix m n f g) = mix m n (advance f) (advance g) := by
  funext t
  cases t <;> simp only [mix,advance] <;> ring

theorem forward (d : ℕ) (s : Zone) : ends (d+1) s = advance (ends d s) := by
  induction d generalizing s with
  | zero =>
    funext t
    cases s <;> cases t <;> simp [frontA,frontB,frontC,mix,advance,start]
  | succ d ih =>
    cases s
    · rw [frontA,frontA,ih b,ih c,distribute]
    · rw [frontB,frontB,ih a,ih c,distribute]
    · rw [frontC,frontC,ih a,ih b,distribute]

theorem cubic (d : ℕ) (s t : Zone) :
    ends (d+3) s t = 359 * ends (d+1) s t + 2574 * ends d s t := by
  rw [forward (d+2),forward (d+1),forward d]
  cases t <;> simp only [advance] <;> ring

def Divides (x m d : ℕ) (s : Zone) := ∀ t, x ∣ m * ends d s t

theorem onwards {x m d : ℕ} {s : Zone} (h : Divides x m d s) :
    Divides x m (d+1) s := by
  intro t
  rw [forward]
  cases t <;> simp only [advance, mul_left_comm m, mul_add] <;>
    exact dvd_add (dvd_mul_of_dvd_right (h _) _) (dvd_mul_of_dvd_right (h _) _)

theorem combine {x m i j : ℕ} (h : x ∣ m*i) (g : x ∣ m*j) (cop : Nat.gcd i j = 1) :
    x ∣ m := by
  have q := Nat.dvd_gcd h g
  rw [Nat.gcd_mul_left,cop,mul_one] at q
  exact q

/-- A common divisor of the scaled counts divides the scale itself.
This argument includes composite divisors sharing a factor with 2574. -/
theorem primitive (d : ℕ) (s : Zone) (x m : ℕ) (h : Divides x m d s) : x ∣ m := by
  induction d generalizing m with
  | zero => simpa [start] using h s
  | succ d ih =>
    cases d with
    | zero =>
      cases s with
      | a =>
        exact combine (i:=11) (j:=13) (by simpa [frontA,mix,start] using h b)
          (by simpa [frontA,mix,start] using h c) (by decide)
      | b =>
        exact combine (i:=9) (j:=13) (by simpa [frontB,mix,start] using h a)
          (by simpa [frontB,mix,start] using h c) (by decide)
      | c =>
        exact combine (i:=9) (j:=11) (by simpa [frontC,mix,start] using h a)
          (by simpa [frontC,mix,start] using h b) (by decide)
    | succ d =>
      have h2 := onwards h
      have h3 := onwards h2
      have det : x ∣ m * 2574 := by
        apply ih
        intro t
        have hi := h3 t
        rw [cubic (d+1),mul_add,← mul_assoc m 2574] at hi
        exact (Nat.dvd_add_right (by rw [mul_left_comm]; exact dvd_mul_of_dvd_right (h t) _)).mp hi
      have mid : x ∣ m * 359 := by
        apply ih
        intro t
        have hi := h2 t
        rw [cubic d,mul_add,← mul_assoc m 359,← mul_assoc m 2574] at hi
        exact (Nat.dvd_add_left (dvd_mul_of_dvd_left det _)).mp hi
      exact combine mid det (by decide)

theorem only_one (d : ℕ) (s : Zone) (x : ℕ) (h : ∀ t, x ∣ ends d s t) : x = 1 :=
  Nat.eq_one_of_dvd_one (primitive d s x 1 (by intro t; simpa using h t))

end D0.Origin

namespace D0.Origin
open D0.ScenePrice D0.ScenePrice.Zone D0.Bias
open scoped Classical
variable {d : ℕ} {s : Zone}

/-- Unknown sets of old names left by complete permissible records.
Both the original order and the record may have many presentations. -/
abbrev Family (d : ℕ) (s : Zone) := Set (Finset (Orders d s))
def Covers (F : Family d s) := ∀ u, ∃ A ∈ F, u ∈ A

/-- Only a common refinement in the tested family is required.
No assumption that the records are single-valued or identify the source. -/
def Joins (F : Family d s) :=
  ∀ A ∈ F, ∀ B ∈ F, ∀ u ∈ A, u ∈ B → ∃ C ∈ F, u ∈ C ∧ C ⊆ A ∧ C ⊆ B

def Uniform (F : Family d s) (m : ℕ) :=
  ∀ A ∈ F, ∀ u ∈ A, A.card = m ∧ ∀ v ∈ A, arriving d s v = arriving d s u

theorem meet_eq {F : Family d s} {m : ℕ} (joins : Joins F) (sizes : Uniform F m)
    {A B : Finset (Orders d s)} (ha : A ∈ F) (hb : B ∈ F)
    {u : Orders d s} (ua : u ∈ A) (ub : u ∈ B) : A = B := by
  obtain ⟨C,hc,uc,ca,cb⟩ := joins A ha B hb u ua ub
  have ce := (sizes C hc u uc).1
  have ac := Finset.eq_of_subset_of_card_le ca ((sizes A ha u ua).1.trans ce.symm).le
  have bc := Finset.eq_of_subset_of_card_le cb ((sizes B hb u ub).1.trans ce.symm).le
  exact ac.symm.trans bc

/-- In each terminal zone the marked groups really partition the
*original* names. This is where the hypothesis on common tests is used. -/
theorem zone_divides {F : Family d s} {m : ℕ} (cover : Covers F)
    (joins : Joins F) (sizes : Uniform F m) (t : Zone) : m ∣ ends d s t := by
  choose f belongs member using cover
  let S := Finset.univ.filter (fun u : Orders d s => arriving d s u = t)
  have num : ends d s t = S.card := (Finset.card_filter _ _).symm
  rw [num, Finset.card_eq_sum_card_image f S]
  refine Finset.dvd_sum fun A ha => ?_
  obtain ⟨u,hu,rfl⟩ := Finset.mem_image.mp ha
  have last := (Finset.mem_filter.mp hu).2
  have z := sizes (f u) (belongs u) u (member u)
  have same : (S.filter fun v => f v = f u) = f u := by
    ext v
    constructor
    · intro hv
      rw [← (Finset.mem_filter.mp hv).2]
      exact member v
    · intro hv
      refine Finset.mem_filter.mpr ⟨Finset.mem_filter.mpr ⟨Finset.mem_univ _,
        (z.2 v hv).trans last⟩,?_⟩
      exact meet_eq joins sizes (belongs v) (belongs u) (member v) hv
  rw [same,z.1]

theorem rigidity {F : Family d s} {m : ℕ} (cover : Covers F)
    (joins : Joins F) (sizes : Uniform F m) :
    m = 1 ∧ ∀ A ∈ F, ∀ u ∈ A, A = {u} := by
  have one := only_one d s m (zone_divides cover joins sizes)
  refine ⟨one,fun A ha u hu => ?_⟩
  have h := (sizes A ha u hu).1.trans one
  exact (Finset.eq_of_subset_of_card_le (Finset.singleton_subset_iff.mpr hu)
    (by rw [Finset.card_singleton,h])).symm

/-- Any fixed family of observable replies, including a constant reply.
The key is not assumed to be a faithful account of the old order. -/
def group {R : Type*} (key : Orders d s → R) (u : Orders d s) :=
  Finset.univ.filter (fun v => key v = key u)

theorem groups {R : Type*} (key : Orders d s → R) :
    Covers (Set.range (group key)) ∧ Joins (Set.range (group key)) := by
  constructor
  · intro u
    exact ⟨group key u,⟨u,rfl⟩,by simp [group]⟩
  · rintro _ ⟨v,rfl⟩ _ ⟨w,rfl⟩ u hv hw
    have eq : key v = key w := ((Finset.mem_filter.mp hv).2).symm.trans
      (Finset.mem_filter.mp hw).2
    refine ⟨group key v,⟨v,rfl⟩,hv,Finset.Subset.refl _,?_⟩
    simp only [group,eq,Finset.Subset.refl]

end D0.Origin

#print axioms D0.Origin.start
#print axioms D0.Origin.split
#print axioms D0.Origin.frontA
#print axioms D0.Origin.frontB
#print axioms D0.Origin.frontC
#print axioms D0.Origin.distribute
#print axioms D0.Origin.forward
#print axioms D0.Origin.cubic
#print axioms D0.Origin.onwards
#print axioms D0.Origin.combine
#print axioms D0.Origin.primitive
#print axioms D0.Origin.only_one
#print axioms D0.Origin.meet_eq
#print axioms D0.Origin.zone_divides
#print axioms D0.Origin.rigidity
#print axioms D0.Origin.groups
