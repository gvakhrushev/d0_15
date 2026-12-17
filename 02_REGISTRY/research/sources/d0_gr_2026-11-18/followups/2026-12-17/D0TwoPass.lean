import Std

/-!
Two independent inputs with a common linear operator. The residuals are
B_X = D Y - lam X and B_Y = D X - lam Y. The order estimates below use
only the stated scalar consequences of the spectral and norm hypotheses.
-/

namespace D0TwoPass

open Std Lean.Grind

/-- L denotes scalar multiplication by lam. Only the indicated linear
identities for D and L are used. -/
theorem residuals {V : Type} [IntModule V] (D L : V → V) (X Y : V)
    (hd : D (X - Y) = D X - D Y) (hs : D (X + Y) = D X + D Y)
    (ld : L (X - Y) = L X - L Y) (ls : L (X + Y) = L X + L Y) :
    D (X - Y) + L (X - Y) = (D X - L Y) - (D Y - L X) ∧
    D (X + Y) - L (X + Y) = (D Y - L X) + (D X - L Y) := by
  grind

variable {R : Type} [CommRing R]

/-- Binary effect with common diagonal q and real off-diagonal d. -/
def effect (q d a b : R) : R := q * (a ^ 2 + b ^ 2) + 2 * a * b * d

/-- After two golden mixers, the two success components share one axis.
The remaining components are orthogonal to it and to one another.
Here g is the square root of p and fL, fR are squared failure norms. -/
theorem golden_interference {g p a b l r fL fR : R}
    (hg : g ^ 2 = p) (hL : (a * l) ^ 2 + fL = a ^ 2 + b ^ 2)
    (hR : (b * r) ^ 2 + fR = a ^ 2 + b ^ 2) :
    (p * g * (a * l) + g * p * (b * r)) ^ 2 + (p * g) ^ 2 * fL + (g * p) ^ 2 * fR =
      effect (2 * p ^ 3) (p ^ 3 * l * r) a b := by
  unfold effect
  have hweight : (p * g) ^ 2 = p ^ 3 := by grind
  grind

/-- The two basis labels have identical scores. Their normalized sum
and difference read q + d and q - d. -/
theorem polarization (q d : R) {u : R} (hu : u ^ 2 + u ^ 2 = 1) :
    effect q d 1 0 = q ∧ effect q d 0 1 = q ∧
    effect q d u u = q + d ∧ effect q d u (-u) = q - d := by
  unfold effect
  grind

/-- On the complementary output the overlap is the negative of d.
Preserving the two labels as distinguishable there forces d to vanish. -/
theorem distinct_after_zero {q d u : R} (hu : u ^ 2 + u ^ 2 = 1)
    (hzero : effect (1 - q) (-d) u u = 1 - q) : d = 0 := by
  rw [(polarization (1 - q) (-d) hu).2.2.1] at hzero
  grind

theorem product_variation (a b da db t : R) :
    (a + t * da) * (b + t * db) =
      a * b + t * (a * db + da * b) + t ^ 2 * da * db := by
  grind

/-- The two nonconstant eigenvalues of the arrow block give this
factor of the determinant. It depends on t only through its square. -/
theorem arrow_determinant (q c t z : R) :
    (1 - z * (q + c * t)) * (1 - z * (q - c * t)) =
      (1 - z * q) ^ 2 - (z * c) ^ 2 * t ^ 2 := by
  grind

theorem square_secant (x y : R) :
    x ^ 2 - y ^ 2 = (x - y) * (x + y) := by
  grind

theorem mode_residuals (d lam X Y : R) :
    (d + lam) * (X - Y) = (d * X - lam * Y) - (d * Y - lam * X) ∧
    (d - lam) * (X + Y) = (d * Y - lam * X) + (d * X - lam * Y) := by
  grind

/-- Each squared matrix element is unchanged on the two diagonals.
The linear overlap retains its sign. -/
theorem diagonal_score {s : R} (hs : s ^ 2 = 1) (p k t : R) :
    p * s + k * (s * t) ^ 2 = p * s + k * t ^ 2 := by
  grind

/-- Let k be the coefficient of the squared score F, f = F(X,X),
and t one coordinate of its first partial gradient at (X,X).
On Y = s X the bilinear derivative operator changes by the factor s.
The common multiplier is p s + 2 k f. The p terms cancel separately
in both projected gradients, even when s is negative. -/
theorem diagonal_gradients {s : R} (hs : s ^ 2 = 1) (p k x t f : R) :
    p * (s * x) + k * (s * (s * t)) - (p * s + 2 * k * f) * x =
      k * (t - 2 * f * x) ∧
    p * x + k * (s * t) - (p * s + 2 * k * f) * (s * x) =
      s * (k * (t - 2 * f * x)) := by
  grind

variable [LE R] [LT R] [LawfulOrderLT R] [IsLinearOrder R] [OrderedRing R]

theorem difference_mode {d lam : R} (x : R) (h : 0 ≤ lam * d) :
    lam ^ 2 * x ^ 2 ≤ (d + lam) ^ 2 * x ^ 2 := by
  have hd : 0 ≤ d ^ 2 := OrderedRing.sq_nonneg
  have he : lam ^ 2 ≤ (d + lam) ^ 2 := by grind
  exact OrderedRing.mul_le_mul_of_nonneg_right he OrderedRing.sq_nonneg

theorem sum_mode {d lam : R} (y : R) (h : lam * d ≤ 0) :
    lam ^ 2 * y ^ 2 ≤ (d - lam) ^ 2 * y ^ 2 := by
  have hd : 0 ≤ d ^ 2 := OrderedRing.sq_nonneg
  have he : lam ^ 2 ≤ (d - lam) ^ 2 := by grind
  exact OrderedRing.mul_le_mul_of_nonneg_right he OrderedRing.sq_nonneg

/-- For Z = X - Y, n is its norm, w the norm of B_Y - B_X,
and a the inner product of Z and D Z. The last hypothesis is
Cauchy-Schwarz applied after the residual identity. -/
theorem coercivity {lam delta n w a : R} (hn : 0 ≤ n) (hw : 0 ≤ w)
    (hD : -delta * n ^ 2 ≤ a) (hcs : a + lam * n ^ 2 ≤ n * w) :
    (lam - delta) * n ≤ w := by
  by_cases hz : n = 0
  · rwa [hz, Semiring.mul_zero]
  · have hp : 0 < n := by grind
    by_cases hb : (lam - delta) * n ≤ w
    · exact hb
    · have hlt : w < (lam - delta) * n := by grind
      have := OrderedRing.mul_lt_mul_of_pos_left hlt hp
      grind

/-- With a strictly positive gap, vanishing residual forces X = Y. -/
theorem alignment {lam delta n a : R} (hn : 0 ≤ n) (hgap : delta < lam)
    (hD : -delta * n ^ 2 ≤ a) (hzero : a + lam * n ^ 2 = 0) : n = 0 := by
  have hb := coercivity hn (w := 0) (by grind) hD (lam := lam) (by grind)
  by_cases hz : n = 0
  · exact hz
  · have hp : 0 < n := by grind
    have hg : 0 < lam - delta := by grind
    have := OrderedRing.mul_pos hg hp
    grind

/-- With a common lower bound alpha - 2 C for the form of D, use
Z = X - Y and the difference of residuals if lam is nonnegative,
or Z = X + Y and their sum if lam is nonpositive. In each implication
n, w and a refer to that choice of Z and the corresponding residual.
The shifted and unshifted bounds hold even at lam = 0. -/
theorem sign_split {alpha C lam n w a : R} (hn : 0 ≤ n) (hw : 0 ≤ w)
    (hD : (alpha - 2 * C) * n ^ 2 ≤ a) :
    (0 ≤ lam → a + lam * n ^ 2 ≤ n * w →
      (alpha - 2 * C + lam) * n ≤ w ∧ (alpha - 2 * C) * n ≤ w) ∧
    (lam ≤ 0 → a - lam * n ^ 2 ≤ n * w →
      (alpha - 2 * C - lam) * n ≤ w ∧ (alpha - 2 * C) * n ≤ w) := by
  have hd : -(2 * C - alpha) * n ^ 2 ≤ a := by grind
  constructor
  · intro h hc
    have := coercivity hn hw hd hc
    have := OrderedRing.mul_nonneg h hn
    grind
  · intro h hc
    have ht : a + (-lam) * n ^ 2 ≤ n * w := by grind
    have := coercivity hn hw hd ht
    have := OrderedRing.mul_nonneg (show 0 ≤ -lam by grind) hn
    grind

/-- Exact stationarity with lam nonpositive forces X = -Y. -/
theorem anti_alignment {alpha C lam n a : R} (hn : 0 ≤ n)
    (hgap : 2 * C < alpha) (hlam : lam ≤ 0)
    (hD : (alpha - 2 * C) * n ^ 2 ≤ a) (hzero : a - lam * n ^ 2 = 0) : n = 0 := by
  apply alignment (lam := -lam) (delta := 2 * C - alpha) (a := a) hn
  · grind
  · grind
  · grind

/-- Only an upper bound on b is needed to absorb the error. -/
theorem arrow_bound {a b e r : R} (ha : 0 ≤ a) (hb : 2 * b ≤ 1)
    (he : e ≤ a * b) (hr : a - e ≤ r) : a ≤ 2 * r := by
  have := OrderedRing.mul_le_mul_of_nonneg_left hb ha
  grind

theorem arrow_zero {a b e : R} (ha : 0 ≤ a) (hb : 2 * b ≤ 1)
    (he : e ≤ a * b) (hr : a - e ≤ 0) : a = 0 := by
  have := arrow_bound ha hb he hr
  grind

end D0TwoPass
