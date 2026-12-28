/-!
# ASSUMP-ADLER-WEISS

A concrete coding must address boundary ambiguity. Finite equivalence
and topological conjugacy impose different requirements. This result
pairs supplied witnesses and constructs neither map. See Book 01 §01.21.4.

Note: The constructive hyperbolic eigenbasis of `T_φ`, the golden SFT
(`GoldenSFT`, word count `F_{n+2}`), and the `PLiquidSeq 1` symbolic coding
with exact shift law `codePartial_shift` are formalized separately in
`D0.Condensed.GoldenMarkovPartition`.
-/

namespace D0.Bridge

namespace BridgeAssumption

structure AdlerWeissPartition where
  d0GoldenEntropyBothSides : Prop
  adlerWeissMarkovAndFiniteEquivalence : Prop
  d0Witness : d0GoldenEntropyBothSides
  cited : adlerWeissMarkovAndFiniteEquivalence

end BridgeAssumption

abbrev AdlerWeissPartition := BridgeAssumption.AdlerWeissPartition

theorem adler_weiss_partition_conditional (h : AdlerWeissPartition) :
    h.d0GoldenEntropyBothSides ∧ h.adlerWeissMarkovAndFiniteEquivalence :=
  ⟨h.d0Witness, h.cited⟩

end D0.Bridge
