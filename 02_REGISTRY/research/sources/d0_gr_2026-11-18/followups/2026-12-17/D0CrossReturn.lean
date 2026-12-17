import Std

/-!
Coherent prefix W, copied port B, actual inverse V = W*, then return
to the old space h = e + m. The two old classes have a retained
private bit. In the operator interpretation e,m,B are orthogonal
projections and x is self-adjoint. Only ring identities are needed.
-/

namespace D0CrossReturn

open Std Lean.Grind

variable {M : Type} [Ring M]

def ret (W V B : M) : M := V * B * W

def central (c : M) : Prop := ∀ Y : M, Y * c = c * Y

structure Split (e m : M) : Prop where
  ee : e * e = e
  mm : m * m = m
  em : e * m = 0
  me : m * e = 0

/-- The private bit keeps only the two diagonal blocks. -/
def pin (e m T : M) : M := e * T * e + m * T * m

def same (e m T : M) : M :=
  (e * T * e) * (e * T * e) + (m * T * m) * (m * T * m)

def wrong (e m T : M) : M :=
  (e * T * m) * (m * T * e) + (m * T * e) * (e * T * m)

def outside (e m T : M) : M :=
  e * T * (1 - (e + m)) * T * e + m * T * (1 - (e + m)) * T * m

variable {e m W V B T x q c : M}

theorem returns (hv : V * W = 1) (hw : W * V = 1) (hb : B * B = B) :
    ret W V B * ret W V B = ret W V B ∧
    ret W V (1 - B) = 1 - ret W V B ∧
    ret W V (1 - B) * ret W V (1 - B) = ret W V (1 - B) := by
  have h : ret W V B * ret W V B = ret W V B := by
    unfold ret
    simp only [← Semiring.mul_assoc]
    rw [Semiring.mul_assoc (V * B) W V, hw, Semiring.mul_one,
      Semiring.mul_assoc V B B, hb]
  have hc : ret W V (1 - B) = 1 - ret W V B := by
    simp only [ret, Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
      Semiring.mul_one, Ring.mul_neg, Ring.neg_mul, hv]
  refine ⟨h, hc, ?_⟩
  rw [hc]
  simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
    Semiring.mul_one, Semiring.one_mul, Ring.mul_neg, Ring.neg_mul, h]
  grind

theorem split_swap (s : Split e m) : Split m e := ⟨s.mm, s.ee, s.me, s.em⟩

theorem split_idem (s : Split e m) : (e + m) * (e + m) = e + m := by
  simp only [Semiring.left_distrib, Semiring.right_distrib, s.ee, s.mm, s.em, s.me]
  grind

theorem arrow_diag (s : Split e m) (hx : x = e * x * m + m * x * e) :
    e * x * e = 0 := by
  have h := congrArg (fun y => e * y * e) hx
  simp only [Semiring.left_distrib, Semiring.right_distrib, ← Semiring.mul_assoc,
    s.ee, s.em, Semiring.zero_mul] at h
  rw [Semiring.mul_assoc (e * x) m e, s.me, Semiring.mul_zero] at h
  grind

theorem arrow_square (s : Split e m) (hx : x = e * x * m + m * x * e) :
    x * x = wrong e m x := by
  have h : ∀ a b : M, b * a = 0 → (a * x * b) * (a * x * b) = 0 := by
    intro a b hz
    simp only [← Semiring.mul_assoc]
    rw [Semiring.mul_assoc (a * x) b a, hz, Semiring.mul_zero,
      Semiring.zero_mul, Semiring.zero_mul]
  calc
    x * x = (e * x * m + m * x * e) * (e * x * m + m * x * e) :=
      congrArg (fun y => y * y) hx
    _ = wrong e m x := by
      simp only [wrong, Semiring.left_distrib, Semiring.right_distrib,
        h e m s.me, h m e s.em]
      grind

/-- Both the diagonal class and the wrong-class return amplitude are
computed from the compression, without requiring h to reduce T. -/
theorem corners (s : Split e m) (hx : x = e * x * m + m * x * e)
    (hq : central q) (hc : central c)
    (ht : (e + m) * T * (e + m) = q * (e + m) + c * x) :
    e * T * e = q * e ∧ e * T * m = c * (e * x * m) := by
  have f (y : M) (hy : (e + m) * y = y) :
      e * T * y = q * (e * y) + c * (e * x * y) := by
    have h := congrArg (fun z => e * z * y) ht
    have he : e * (e + m) = e := by rw [Semiring.left_distrib, s.ee, s.em, Semiring.add_zero]
    change e * ((e + m) * T * (e + m)) * y = e * (q * (e + m) + c * x) * y at h
    rw [← Semiring.mul_assoc e, ← Semiring.mul_assoc e, he, Semiring.mul_assoc _ _ y,
      hy, Semiring.left_distrib e, ← Semiring.mul_assoc e q, hq e,
      ← Semiring.mul_assoc e c, hc e, Semiring.right_distrib, Semiring.mul_assoc _ (e + m) y,
      hy, Semiring.mul_assoc q, Semiring.mul_assoc c, Semiring.mul_assoc c] at h
    exact h
  have h₁ := f e (by rw [Semiring.right_distrib, s.ee, s.me, Semiring.add_zero])
  have h₂ := f m (by rw [Semiring.right_distrib, s.em, s.mm]; grind)
  rw [s.ee, arrow_diag s hx, Semiring.mul_zero, Semiring.add_zero] at h₁
  rw [s.em, Semiring.mul_zero] at h₂
  exact ⟨h₁, by grind⟩

/-- Exhaustive three-way partition after the inverse, including dirty wires. -/
theorem account (s : Split e m) (h : T * T = T) :
    same e m T + wrong e m T + outside e m T = pin e m T := by
  have row (a b : M) (ha : a * a = a) (hb : b * b = b) :
      (a * T * a) * (a * T * a) + (a * T * b) * (b * T * a) +
        a * T * (1 - (a + b)) * T * a = a * T * a := by
    have join (p : M) (hp : p * p = p) :
        (a * T * p) * (p * T * a) = a * T * p * T * a := by
      simp only [← Semiring.mul_assoc]
      rw [Semiring.mul_assoc (a * T) p p, hp]
    rw [join a ha, join b hb]
    simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
      Semiring.mul_one, Ring.mul_neg, Ring.neg_mul]
    rw [Semiring.mul_assoc a T T, h]
    grind
  have h₁ := row e m s.ee s.mm
  have h₂ := row m e s.mm s.ee
  rw [Semiring.add_comm m e] at h₂
  unfold same wrong outside pin
  grind

theorem scaled (hc : central c) (Y Z : M) :
    c * Y * (c * Z) = c * c * (Y * Z) := by
  rw [← Semiring.mul_assoc, Semiring.mul_assoc c Y c, hc Y,
    ← Semiring.mul_assoc, Semiring.mul_assoc (c * c)]

theorem branch (s : Split e m) (hx : x = e * x * m + m * x * e)
    (hq : central q) (hc : central c) (ht : T * T = T)
    (h : (e + m) * T * (e + m) = q * (e + m) + c * x) :
    pin e m T = q * (e + m) ∧
    same e m T = q * q * (e + m) ∧
    wrong e m T = c * c * (x * x) ∧
    outside e m T = q * (e + m) - q * q * (e + m) - c * c * (x * x) := by
  have h' : (m + e) * T * (m + e) = q * (m + e) + c * x := by
    rw [Semiring.add_comm m e, h]
  obtain ⟨hee, hem⟩ := corners s hx hq hc h
  obtain ⟨hmm, hme⟩ := corners (split_swap s) (by rw [Semiring.add_comm]; exact hx) hq hc h'
  have p : pin e m T = q * (e + m) := by rw [pin, hee, hmm, Semiring.left_distrib]
  have a : same e m T = q * q * (e + m) := by
    rw [same, hee, hmm, scaled hq, scaled hq, s.ee, s.mm, ← Semiring.left_distrib]
  have b : wrong e m T = c * c * (x * x) := by
    rw [wrong, hem, hme, scaled hc, scaled hc, ← Semiring.left_distrib, arrow_square s hx]
    rfl
  have ho := account s ht
  rw [p, a, b] at ho
  exact ⟨p, a, b, by grind⟩

/-- The actual command on the zero branch is V (I-B) W. On a copied
one we charge every return, on a copied zero only the wrong old class.
Outside returns on zero are retained in the complementary effect. -/
theorem cross_return (s : Split e m) (hx : x = e * x * m + m * x * e)
    (hq : central q) (hc : central c)
    (hv : V * W = 1) (hw : W * V = 1) (hb : B * B = B)
    (h : (e + m) * ret W V B * (e + m) = q * (e + m) + c * x) :
    let Y := ret W V B
    let N := ret W V (1 - B)
    (e + m) * N * (e + m) = (1 - q) * (e + m) + (-c) * x ∧
    pin e m Y = q * (e + m) ∧
    wrong e m Y = c * c * (x * x) ∧
    wrong e m N = c * c * (x * x) ∧
    outside e m N = outside e m Y ∧
    pin e m Y + wrong e m N = q * (e + m) + c * c * (x * x) ∧
    pin e m Y + wrong e m N + (same e m N + outside e m N) = e + m := by
  obtain ⟨hy, hN, hn⟩ := returns hv hw hb
  have hq' : central (1 - q) := by
    intro X
    simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
      Semiring.mul_one, Semiring.one_mul, Ring.mul_neg, Ring.neg_mul, hq X]
  have hc' : central (-c) := by
    intro X
    rw [Ring.mul_neg, Ring.neg_mul, hc X]
  have h' : (e + m) * ret W V (1 - B) * (e + m) = (1 - q) * (e + m) + (-c) * x := by
    rw [hN, Ring.sub_eq_add_neg, Semiring.left_distrib (e + m) 1, Semiring.mul_one, Ring.mul_neg,
      Semiring.right_distrib, split_idem s, Ring.neg_mul, h]
    rw [Ring.sub_eq_add_neg, Semiring.right_distrib, Semiring.one_mul, Ring.neg_mul,
      Ring.neg_mul]
    grind
  obtain ⟨py, _, wy, oy⟩ := branch s hx hq hc hy h
  obtain ⟨pn, _, wn, on₀⟩ := branch s hx hq' hc' hn h'
  have cc : (-c) * (-c) = c * c := by rw [Ring.neg_mul, Ring.mul_neg]; grind
  rw [cc] at wn on₀
  refine ⟨h', py, wy, wn, ?_, by rw [py, wn], ?_⟩
  · rw [on₀, oy]
    simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
      Semiring.one_mul, Semiring.mul_one, Ring.mul_neg, Ring.neg_mul]
    grind
  · have ha := account s hn
    rw [pn, Ring.sub_eq_add_neg 1 q, Semiring.right_distrib, Semiring.one_mul, Ring.neg_mul] at ha
    rw [py]
    grind

/-- Exact two-endpoint variation after the compression, with all settings
allowed to change at once. The last term is the quadratic remainder. -/
theorem variation (q q' c h x dx : M) :
    (q' * h + c * c * ((x + dx) * (x + dx))) - (q * h + c * c * (x * x)) =
      (q' - q) * h + c * c * (x * dx + dx * x) + c * c * (dx * dx) := by
  simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
    Ring.neg_mul]
  grind

section Scalar
variable {F : Type} [CommRing F] [LE F] [LT F] [LawfulOrderLT F]
  [IsLinearOrder F] [OrderedRing F]

/-- For a = 2 p^4 and c = p^5/4, even 32 c² is below a/2. -/
theorem golden_gap {p a c : F} (hp : 0 < p) (hg : p * p + p = 1)
    (ha : a = 2 * p ^ 4) (hc : 4 * c = p ^ 5) : 64 * c ^ 2 < a := by
  have hid : (a - 64 * c ^ 2) * (16 * p + 25) = 31 * a := by
    have hp4 : p ^ 4 = 2 - 3 * p := by clear hc ha; grind
    have hp5 : p ^ 5 = 5 * p - 3 := by clear hc ha; grind
    have hs : 64 * c ^ 2 = 4 * (4 * c) ^ 2 := by grind
    rw [hs, hc, hp5, ha, hp4]
    clear ha hc hp4 hp5 hs
    grind
  have p2 : 0 < p * p := OrderedRing.mul_pos hp hp
  have p4 := OrderedRing.mul_pos p2 p2
  have a0 : 0 < a := by grind
  by_cases ok : 64 * c ^ 2 < a
  · exact ok
  · have hn : 0 ≤ 64 * c ^ 2 - a := by grind
    have hd : 0 ≤ 16 * p + 25 := by grind
    have := OrderedRing.mul_nonneg hn hd
    grind

/-- r bounds the residual after dividing by the absolute trace of
the valuation derivative. g denotes the gradient norm. -/
theorem gain_bound {a c g r : F} (gap : 64 * c ^ 2 ≤ a) (hg : 0 ≤ g)
    (err : a * g ≤ r + 32 * c ^ 2 * g) : a * g ≤ 2 * r := by
  have := OrderedRing.mul_le_mul_of_nonneg_right gap hg
  grind

end Scalar

/-- A return outside the old space is not a class change. The final
bit a XOR wrong includes same1, outside1 and wrong0 only. -/
def xorPay (e m W V B : M) : M :=
  pin e m (ret W V B) - wrong e m (ret W V B) + wrong e m (ret W V (1 - B))

theorem xor_exact (s : Split e m) (hx : x = e * x * m + m * x * e)
    (hq : central q) (hc : central c)
    (hv : V * W = 1) (hw : W * V = 1) (hb : B * B = B)
    (h : (e + m) * ret W V B * (e + m) = q * (e + m) + c * x) :
    xorPay e m W V B = q * (e + m) := by
  obtain ⟨_, py, wy, wn, _, _, _⟩ := cross_return s hx hq hc hv hw hb h
  rw [xorPay, py, wy, wn]
  grind

/-- Successive cumulative effects for the ordered six atoms.
The second prefix plus wrong0 is precisely the XOR payment. -/
theorem cumulative (s : Split e m) (hx : x = e * x * m + m * x * e)
    (hq : central q) (hc : central c)
    (hv : V * W = 1) (hw : W * V = 1) (hb : B * B = B)
    (h : (e + m) * ret W V B * (e + m) = q * (e + m) + c * x) :
    let H := e + m
    let Y := ret W V B
    let N := ret W V (1 - B)
    let p₁ := same e m Y
    let p₂ := p₁ + outside e m Y
    let p₃ := p₂ + wrong e m Y
    let p₄ := p₃ + wrong e m N
    let p₅ := p₄ + outside e m N
    p₁ = q * q * H ∧
    p₂ = q * H - c * c * (x * x) ∧
    p₃ = q * H ∧
    p₄ = q * H + c * c * (x * x) ∧
    p₅ = (q + q - q * q) * H ∧
    p₅ + same e m N = H ∧
    p₂ + wrong e m N = xorPay e m W V B := by
  have hy := (returns hv hw hb).1
  obtain ⟨_, sy, _, oy⟩ := branch s hx hq hc hy h
  obtain ⟨_, py, wy, wn, oe, _, total⟩ := cross_return s hx hq hc hv hw hb h
  have paid := xor_exact s hx hq hc hv hw hb h
  have split : (q + q - q * q) * (e + m) = q * (e + m) + q * (e + m) - q * q * (e + m) := by
    rw [Ring.sub_eq_add_neg, Semiring.right_distrib, Ring.neg_mul,
      Semiring.right_distrib q q, Ring.sub_eq_add_neg]
  grind

/-- gamma is any normalization, for example the inverse secant step.
Both gates, port projectors, marks and coupling coefficients can change.
No inverse of gamma and no relation between the two marks is required. -/
theorem xor_difference {W' V' B' x' q' c' : M} (gamma : M)
    (s : Split e m) (hx : x = e * x * m + m * x * e)
    (hq : central q) (hc : central c)
    (hv : V * W = 1) (hw : W * V = 1) (hb : B * B = B)
    (h : (e + m) * ret W V B * (e + m) = q * (e + m) + c * x)
    (hx' : x' = e * x' * m + m * x' * e)
    (hq' : central q') (hc' : central c')
    (hv' : V' * W' = 1) (hw' : W' * V' = 1) (hb' : B' * B' = B')
    (h' : (e + m) * ret W' V' B' * (e + m) = q' * (e + m) + c' * x') :
    gamma * (xorPay e m W' V' B' - xorPay e m W V B) = gamma * (q' - q) * (e + m) := by
  rw [xor_exact s hx' hq' hc' hv' hw' hb' h', xor_exact s hx hq hc hv hw hb h,
    Semiring.mul_assoc gamma, Ring.sub_eq_add_neg q' q, Semiring.right_distrib,
    Ring.neg_mul, Ring.sub_eq_add_neg]

/-- For q = q₀ + a S the same finite difference recovers the signal
with its actual gain. The factors occur in their original order. -/
theorem affine_difference (gamma q₀ a Spos Sneg H : M) :
    gamma * ((q₀ + a * Spos) - (q₀ + a * Sneg)) * H =
      gamma * a * (Spos - Sneg) * H := by
  have h : (q₀ + a * Spos) - (q₀ + a * Sneg) = a * (Spos - Sneg) := by
    rw [Ring.sub_eq_add_neg Spos Sneg, Semiring.left_distrib, Ring.mul_neg]
    grind
  rw [h, Semiring.mul_assoc gamma a]

/-- The copied answer branches U,V have the same downstream test K.
Us and Vs stand for the adjoints, but even this interpretation is
unnecessary for the polynomial identity. -/
theorem unlabelled_defect (H U V Us Vs K : M) :
    H * (Vs * K * V - Us * K * U) * H =
      H * ((Us + Vs) * K * (U + V) - (Us + Vs) * K * U -
        Us * K * (U + V)) * H := by
  have h : Vs * K * V - Us * K * U =
      (Us + Vs) * K * (U + V) - (Us + Vs) * K * U - Us * K * (U + V) := by
    simp only [Semiring.left_distrib, Semiring.right_distrib]
    grind
  rw [h]

/-- On the old class, the sum of the two amplitudes never triggers
the wrong-class test. No invertibility of the continuation is used. -/
theorem unlabelled_cancel {H U V Us Vs K : M}
    (right : K * (U + V) * H = 0) (left : H * (Us + Vs) * K = 0) :
    H * Us * K * U * H = H * Vs * K * V * H := by
  have hl (X : M) : H * ((Us + Vs) * K * X) * H = 0 := by
    rw [← Semiring.mul_assoc H, ← Semiring.mul_assoc H, left,
      Semiring.zero_mul, Semiring.zero_mul]
  have hr : H * (Us * K * (U + V)) * H = 0 := by
    rw [Semiring.mul_assoc H, Semiring.mul_assoc (Us * K),
      Semiring.mul_assoc Us K, ← Semiring.mul_assoc K, right,
      Semiring.mul_zero, Semiring.mul_zero]
  have hd := unlabelled_defect H U V Us Vs K
  simp only [Ring.sub_eq_add_neg, Semiring.left_distrib H,
    Semiring.right_distrib _ _ H, Ring.mul_neg, Ring.neg_mul] at hd
  rw [hl, hl, hr] at hd
  simp only [← Semiring.mul_assoc] at hd
  grind

theorem unlabelled_xor {H U V Us Vs K : M}
    (right : K * (U + V) * H = 0) (left : H * (Us + Vs) * K = 0) :
    H * Us * U * H - H * Us * K * U * H + H * Vs * K * V * H =
      H * Us * U * H := by
  rw [unlabelled_cancel right left]
  grind

section FullCut

variable {P E : M}

def leak (P E : M) : M := P * (1 - E) * P

/-- The defect of the compression is the product of the two off-diagonal
blocks. In the orthogonal setting it is a Gram operator. -/
theorem defect (hp : P * P = P) (he : E * E = E) :
    leak P E - leak P E * leak P E = P * E * (1 - P) * E * P := by
  have f : leak P E = P - P * E * P := by
    rw [leak, Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.mul_one,
      Ring.mul_neg, Semiring.right_distrib, hp, Ring.neg_mul, Ring.sub_eq_add_neg]
  have left : P * (P * E * P) = P * E * P := by
    rw [← Semiring.mul_assoc, ← Semiring.mul_assoc, hp]
  have right : P * E * P * P = P * E * P := by
    rw [Semiring.mul_assoc, hp]
  have sq : P * E * P * (P * E * P) = P * E * P * E * P := by
    rw [← Semiring.mul_assoc, ← Semiring.mul_assoc, right]
  have off : P * E * (1 - P) * E * P = P * E * P - P * E * P * E * P := by
    simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.mul_one, Ring.mul_neg,
      Semiring.right_distrib, Ring.neg_mul]
    rw [Semiring.mul_assoc P E E, he]
  rw [f, off]
  simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
    Ring.neg_mul, Ring.mul_neg, hp, left, right, sq]
  grind

theorem full_defect {T V : M} (hv : V * T = 1) (ht : T * V = 1) (hp : P * P = P) :
    let E := V * P * T
    let F := P * (1 - E) * P
    E * E = E ∧ F - F * F = P * E * (1 - P) * E * P := by
  have he := (returns hv ht hp).1
  exact ⟨he, defect hp he⟩

theorem comm_blocks (hp : P * P = P) (E : M) :
    (P * E - E * P) * P = -((1 - P) * E * P) ∧
    P * (P * E - E * P) = P * E * (1 - P) := by
  simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
    Semiring.one_mul, Semiring.mul_one, Ring.mul_neg, Ring.neg_mul]
  rw [Semiring.mul_assoc E P P, hp, ← Semiring.mul_assoc P P E, hp, ← Semiring.mul_assoc P E P]
  grind

theorem commute_iff (hp : P * P = P) (E : M) :
    P * E = E * P ↔ (1 - P) * E * P = 0 ∧ P * E * (1 - P) = 0 := by
  constructor
  · intro h
    obtain ⟨a,b⟩ := comm_blocks hp E
    have hz : P * E - E * P = 0 := by grind
    rw [hz, Semiring.zero_mul] at a
    rw [hz, Semiring.mul_zero] at b
    grind
  · intro h
    simp only [Ring.sub_eq_add_neg, Semiring.left_distrib, Semiring.right_distrib,
      Semiring.one_mul, Semiring.mul_one, Ring.mul_neg, Ring.neg_mul] at h
    grind

end FullCut

section Spectrum

attribute [local instance] Semiring.natCast
variable {R : Type} [CommRing R]

/-- The spectrum is supplied by the stationary block decomposition.
The order chosen here groups equal eigenvalues. -/
def levels (n₀ n₁ k : Nat) (q : R) : List R :=
  List.replicate n₀ 0 ++ List.replicate n₁ 1 ++ List.replicate k q

def spectralSum (f : R → R) (xs : List R) : R := (xs.map f).sum

theorem sum_levels (f : R → R) (n₀ n₁ k : Nat) (q : R) :
    spectralSum f (levels n₀ n₁ k q) =
      (n₀ : R) * f 0 + (n₁ : R) * f 1 + (k : R) * f q := by
  have join (x y : List R) :
      spectralSum f (x ++ y) = spectralSum f x + spectralSum f y := by
    unfold spectralSum
    induction x with
    | nil => simp only [List.nil_append, List.map_nil, List.sum_nil]; grind
    | cons a x ih =>
      simp only [List.cons_append, List.map_cons, List.sum_cons, ih]
      grind
  have block (n : Nat) (u : R) :
      spectralSum f (List.replicate n u) = (n : R) * f u := by
    unfold spectralSum
    induction n with
    | zero => rw [Semiring.natCast_zero, Semiring.zero_mul]; rfl
    | succ n ih =>
      rw [List.replicate_succ, List.map_cons, List.sum_cons, ih, Semiring.natCast_succ]
      grind
  rw [levels, join, join, block, block, block]

theorem trace_defect (n₀ n₁ k : Nat) (q : R) :
    spectralSum (fun x => x) (levels n₀ n₁ k q) -
    spectralSum (fun x => x * x) (levels n₀ n₁ k q) = (k : R) * q * (1 - q) := by
  rw [sum_levels, sum_levels]
  grind

/-- A list of responses at the k moving eigenvalues can carry
unequal weights. The two stationary levels contribute zero. -/
theorem weighted_gain (w : List R) (a : R) :
    (w.map (fun u => a * u)).sum = a * w.sum := by
  induction w with
  | nil => rw [List.map_nil, List.sum_nil, Semiring.mul_zero]
  | cons u w ih => rw [List.map_cons, List.sum_cons, ih, List.sum_cons, Semiring.left_distrib]

variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

theorem gain_pos {w : List R} {a : R} (ha : 0 < a) (hk : w ≠ [])
    (hw : ∀ u ∈ w, 0 < u) : 0 < (w.map (fun u => a * u)).sum := by
  rw [weighted_gain]
  apply OrderedRing.mul_pos ha
  induction w with
  | nil => exact False.elim (hk rfl)
  | cons u w ih =>
    have hu := hw u (by simp)
    rw [List.sum_cons]
    by_cases he : w = []
    · rw [he, List.sum_nil, Semiring.add_zero]; exact hu
    · have hp := ih he (fun v hv => hw v (List.mem_cons_of_mem u hv))
      grind

theorem gain_ne_zero {w : List R} {a : R} (ha : a ≠ 0) (hk : w ≠ [])
    (hw : ∀ u ∈ w, 0 < u) : (w.map (fun u => a * u)).sum ≠ 0 := by
  by_cases h : 0 < a
  · have := gain_pos h hk hw
    grind
  · have neg : 0 < -a := by grind
    have g := gain_pos neg hk hw
    rw [weighted_gain, Ring.neg_mul] at g
    rw [weighted_gain]
    grind

/-- If a single scalar law has response r(q) on the moving block,
its directional price reads exactly k times that response. -/
theorem scalar_gain (n₀ n₁ : Nat) {k : Nat} (hk : 0 < k) (r : R → R)
    (q : R) (h₀ : r 0 = 0) (h₁ : r 1 = 0) (hm : 0 < r q) :
    spectralSum r (levels n₀ n₁ k q) = (k : R) * r q ∧
    0 < spectralSum r (levels n₀ n₁ k q) := by
  have pos : ∀ n : Nat, 0 < n → 0 < (n : R) := by
    intro n
    induction n with
    | zero => intro hn; omega
    | succ n ih =>
      intro _
      rw [Semiring.natCast_succ]
      by_cases h : 0 < n
      · have := ih h
        grind
      · have h0 : n = 0 := by omega
        rw [h0, Semiring.natCast_zero]
        grind
  rw [sum_levels, h₀, h₁, Semiring.mul_zero, Semiring.mul_zero]
  have h := OrderedRing.mul_pos (pos k hk) hm
  grind

end Spectrum

end D0CrossReturn
