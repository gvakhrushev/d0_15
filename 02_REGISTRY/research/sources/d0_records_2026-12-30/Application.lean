import D0Advice

/- The published modules above are unchanged. Discharge the three inputs of
   Receiver.ready22 directly and transfer its whole profile to the tested rig. -/
namespace D0.Condensed.Exchange.Application

open D0 D0.Foundation D0.CondensedAnchor Records TorusDecoder Reversible
open TwoSidedGoldenSFT Four Live Aligned Device Timing Sensor Port Palette Receiver Gauge
open scoped goldenRatio

theorem direct22 {R : Paid.Rig} (pass : Paid.Suite R 1 22) (x : X) :
    let data := fastPacket 22 21 (lower x 25).val
    data.1 = scanTag 22 21 (lower x 22).val ∧
    Near (totalError 24) (Palette.report x) (represented (onGrid data.2)) ∧
    2 * totalError 24 < r ^ 24 ∧
    solve 1 22 21 data.1 (onGrid data.2) = Paid.live R 22 x ∧
    ∀ (t : Reading) (ε : ℝ), Normal t → 2 * ε < r ^ 24 →
      Near ε (Palette.report x) (represented t) → solve 1 22 21 data.1 t = Paid.live R 22 x := by
  rw [fastPacket_ok]
  let data := packet 22 21 (lower x 25).val
  have tag : data.1 = scanTag 22 21 (lower x 22).val := sample_tag 22 21 x
  have near : Near (totalError 24) (Palette.report x) (represented (onGrid data.2)) :=
    physical (k := 24) (by decide) x
  have small := grid_margin (k := 24) (by decide)
  have valid (t : Reading) (ε : ℝ) (norm : Normal t) (bound : 2 * ε < r ^ 24)
      (obs : Near ε (Palette.report x) (represented t)) :
      solve 1 22 21 data.1 t = Paid.live R 22 x := by
    rw [tag, Paid.suite_iff.mp pass 22 le_rfl x]
    exact Receiver.ready22 norm bound obs
  exact ⟨tag, near, small, valid _ _ (in_range data.2) small near, valid⟩

end D0.Condensed.Exchange.Application
