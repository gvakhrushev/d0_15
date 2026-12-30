import D0Trial
open D0.Condensed.Exchange.Trial

-- One lower mode, one state, no anticipation. Six independent gates.
def wires (i : ℕ) : Log 1 0 where
  short := !(i.testBit 0)
  apart _ _ _ := i.testBit 0 == i.testBit 1
  equal _ t := !(i.testBit (2 + 2*(t 0).1.toNat + (t 0).2.toNat))

#eval (List.range 64).filter (fun i => check (timer 0) once (wires i))
#eval check (timer 0) [] (wires 0)
#eval check (timer 1) once (wires 0)
#eval check (timer 1) (once ++ [(0,true,[(true,false)])]) (wires 0)
#eval check (timer 1) (once ++ [(0,true,[(true,false)])])
  {wires 0 with equal := fun v _ => (path (timer 1) v).val != 0}
