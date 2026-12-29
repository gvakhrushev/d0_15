import Mathlib.NumberTheory.ArithmeticFunction.Misc
import Mathlib.Tactic

namespace D0

theorem totient_44 : Nat.totient 44 = 20 := by decide

theorem totient_710 : Nat.totient 710 = 280 := by
  rw [show 710 = 10 * 71 by rfl, Nat.totient_mul (show Nat.Coprime 10 71 by decide)]
  decide

end D0
