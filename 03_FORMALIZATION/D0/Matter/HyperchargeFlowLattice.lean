import Mathlib.Tactic

/-!
# D0-HYPERCHARGE-FLOW-LATTICE-001

The connected-graph formulas give incidence rank 32 and cycle rank 327.
This file evaluates those formulas and checks the B−L witnesses.
`vp_hypercharge_graph_flow_owner.py` checks the actual matrix with a unit
minor and exhibits two readouts of a common current. Physical selection
remains open in D0-HYPERCHARGE-GRAPH-FLOW-OWNER-001.
-/

namespace D0.Matter.HyperchargeFlowLattice

/-- Zone sizes of the complete tripartite carrier `K(9,11,13)`. -/
def n9 : Nat := 9
def n11 : Nat := 11
def n13 : Nat := 13

/-- Vertex count `V = 9 + 11 + 13 = 33`. -/
def vertexCount : Nat := n9 + n11 + n13

/-- Edge count of the complete tripartite graph: every cross-zone pair, i.e.
`E = n9·n11 + n9·n13 + n11·n13 = 99 + 117 + 143 = 359`. -/
def edgeCount : Nat := n9 * n11 + n9 * n13 + n11 * n13

/-- Cycle rank (first Betti number) of a connected graph `= E − V + 1`. This is the dimension of the
divergence-free edge-current lattice `ker(B)`, since `rank(B) = V − 1` on a connected graph. -/
def cycleDim : Nat := edgeCount - vertexCount + 1

theorem vertexCount_eq : vertexCount = 33 := by decide

/-- The edge count is `359` (a nontrivial finite identity: `99 + 117 + 143`). -/
theorem edgeCount_eq : edgeCount = 359 := by decide

/-- Cycle count using the connected-graph formula. -/
theorem cycleDim_eq : cycleDim = 327 := by decide

/-- Incidence count assuming connectedness. -/
def incidenceRank : Nat := vertexCount - 1

theorem incidenceRank_eq : incidenceRank = 32 := by decide

/-- Check that the two counts sum to the number of edges. -/
theorem rank_nullity_split : incidenceRank + cycleDim = edgeCount := by decide

/-! ## A second solution with denominator 3. See `HyperchargeAnomalyVariety` for the full locus. -/

/-- `B−L` charges of the one generation (left-handed Weyl convention), in the field order
`(q, u^c, d^c, ℓ, e^c, ν^c)`. Note the denominators are all `3` or `1`. -/
def bMinusL : Fin 6 → ℚ
  | 0 => 1 / 3    -- q_L  (×6 : colour 3 × doublet 2)
  | 1 => -1 / 3   -- u^c  (×3 : colour)
  | 2 => -1 / 3   -- d^c  (×3 : colour)
  | 3 => -1       -- ℓ_L  (×2 : doublet)
  | 4 => 1        -- e^c
  | 5 => 1        -- ν^c

/-- Field multiplicities `(6, 3, 3, 2, 1, 1)` for the one generation. -/
def mult : Fin 6 → ℚ
  | 0 => 6
  | 1 => 3
  | 2 => 3
  | 3 => 2
  | 4 => 1
  | 5 => 1

/-- Gravitational·U(1) anomaly sum for a charge row `X`: `Σ mult_i · X_i`. -/
def gravSum (X : Fin 6 → ℚ) : ℚ :=
  mult 0 * X 0 + mult 1 * X 1 + mult 2 * X 2 + mult 3 * X 3 + mult 4 * X 4 + mult 5 * X 5

/-- Cubic U(1)³ anomaly sum for a charge row `X`: `Σ mult_i · X_i^3`. -/
def cubicSum (X : Fin 6 → ℚ) : ℚ :=
  mult 0 * (X 0)^3 + mult 1 * (X 1)^3 + mult 2 * (X 2)^3 + mult 3 * (X 3)^3
    + mult 4 * (X 4)^3 + mult 5 * (X 5)^3

/-- **`B−L` is gravitational-anomaly-free.** `Σ mult_i · (B−L)_i = 0`. -/
theorem bMinusL_grav_free : gravSum bMinusL = 0 := by
  norm_num [gravSum, bMinusL, mult]

/-- **`B−L` is cubic-anomaly-free.** `Σ mult_i · (B−L)_i^3 = 0`. -/
theorem bMinusL_cubic_free : cubicSum bMinusL = 0 := by
  norm_num [cubicSum, bMinusL, mult]

/-- **`B−L` has denominator 3, not 6.** The quark quantum is `1/3`: scaling by `3` lands on the integer
`1`, and `1/3` is itself not an integer — so the `B−L` lattice is `(1/3)ℤ`, denominator `3`. This is the
quantitative form of "anomaly-freedom does not force denominator 6": `B−L` is anomaly-free yet its
denominator is `3`. -/
theorem bMinusL_denominator_three :
    3 * bMinusL 0 = 1 ∧ ¬ ∃ k : ℤ, bMinusL 0 = (k : ℚ) := by
  refine ⟨by norm_num [bMinusL], ?_⟩
  rintro ⟨k, hk⟩
  simp only [bMinusL] at hk
  -- 1/3 = k  ⇒  1 = 3k, impossible over ℤ
  have h3 : (1 : ℚ) = 3 * (k : ℚ) := by linarith
  have hz : (1 : ℤ) = 3 * k := by exact_mod_cast h3
  omega

/-- The quark and lepton-singlet charges would give incompatible proportionality factors. -/
theorem Y_and_BminusL_independent :
    ¬ ∃ c : ℚ, (1 / 6 : ℚ) = c * bMinusL 0 ∧ (1 : ℚ) = c * bMinusL 4 := by
  rintro ⟨c, hq, he⟩
  simp only [bMinusL] at hq he
  -- from the quark entry: c = 1/2; from the singlet: c = 1; contradiction
  have hc1 : c = 1 / 2 := by linarith
  have hc2 : c = 1 := by linarith
  rw [hc1] at hc2; norm_num at hc2

/-- Graph counts, two B−L sums, the quark denominator and independence from Y. -/
theorem hypercharge_flow_lattice_closed :
    vertexCount = 33
      ∧ edgeCount = 359
      ∧ cycleDim = 327
      ∧ incidenceRank + cycleDim = edgeCount
      ∧ gravSum bMinusL = 0
      ∧ cubicSum bMinusL = 0
      ∧ (3 * bMinusL 0 = 1 ∧ ¬ ∃ k : ℤ, bMinusL 0 = (k : ℚ))
      ∧ ¬ ∃ c : ℚ, (1 / 6 : ℚ) = c * bMinusL 0 ∧ (1 : ℚ) = c * bMinusL 4 :=
  ⟨vertexCount_eq, edgeCount_eq, cycleDim_eq, rank_nullity_split,
   bMinusL_grav_free, bMinusL_cubic_free, bMinusL_denominator_three, Y_and_BminusL_independent⟩

end D0.Matter.HyperchargeFlowLattice
